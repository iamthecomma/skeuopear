#!/usr/bin/env python3
"""The hand-over between the Plasma Dock panel and the standalone Dock (macdock) — MOD-REGISTRY §6, D4.

    handover.py enter    record the Plasma Dock panel (the left panel holding the Task Manager) with every widget and
                         setting, carry its launchers and Launchpad's arrangement into macdockrc (once), take the
                         panel away, start macdock
    handover.py leave    stop macdock and put the Plasma Dock panel back exactly as recorded (its widgets, their
                         settings and shortcuts, size, place, visibility)
    handover.py status   what is there now (JSON)
    handover.py desktop-icons [on|off]
                         the desktop's icons and the new Dock (user, D2 answer a: "shift icons one column right while
                         D5 is on, and back"). Plasma lays the desktop's icon grid from the screen's left edge (it counts
                         only its own panels), so without the Plasma Dock its first column lies under our Dock. With on/off
                         it only records what is wanted (enter/leave do that); without, it brings Plasma's saved icon
                         positions in line: one column right (the last column's icons go to the nearest free place,
                         remembered), or back. Plasma reads those positions only when plasmashell starts and writes its
                         own over them while it runs, so this runs just BEFORE plasmashell starts: install.sh adds it to
                         plasma-plasmashell.service as ExecStartPre (a new login, or a shell restart). While shifted, a
                         new file Plasma drops into the first column is moved out of it at the next start.

The companion session script (fedora-mac-desktop session/) runs `enter` when a theme with feature D5 on is entered or D5 is
switched on, and `leave` when the theme is left or D5 switched off. Nothing needs a restart: Plasma's scripting API
removes and recreates the panel live. Paths follow $XDG_CONFIG_HOME / $XDG_STATE_HOME, so tools/steps can run it in
the nested test session. Record: $XDG_STATE_HOME/macdock/plasma-dock.json (kept until `leave` has rebuilt the panel).
"""
import json
import os
import shutil
import signal
import subprocess
import sys
import time
from pathlib import Path

HOME = Path.home()
CONFIG = Path(os.environ.get("XDG_CONFIG_HOME") or HOME / ".config")
STATE_DIR = Path(os.environ.get("XDG_STATE_HOME") or HOME / ".local/state") / "macdock"
RECORD = STATE_DIR / "plasma-dock.json"
ICONS_STATE = STATE_DIR / "desktop-icons.json"
# install.sh puts `desktop-icons` before every start of plasmashell
DROPIN = CONFIG / "systemd/user/plasma-plasmashell.service.d/macdock-desktop-icons.conf"
APPLETSRC = CONFIG / "plasma-org.kde.plasma.desktop-appletsrc"
BIN = os.environ.get("MACDOCK_BIN") or shutil.which("macdock") or str(HOME / ".local/bin/macdock")
UNIT = "macdock.service"


def log(*a):
    print("macdock-handover:", *a, file=sys.stderr, flush=True)


def plasma(js):
    try:
        r = subprocess.run(["qdbus-qt6", "org.kde.plasmashell", "/PlasmaShell", "org.kde.PlasmaShell.evaluateScript", js],
                           capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired) as e:
        log("plasmashell script failed:", e)
        return None
    if r.returncode:
        log("plasmashell script failed:", r.stderr.strip())
        return None
    return r.stdout.strip()


# the Plasma Dock: the panel on the left edge holding the Task Manager (the companion's panels_read uses the same test)
FIND = ("function dockPanel(){var f=null;panels().forEach(function(p){if(!f&&p.location==='left'"
        "&&p.widgets('org.kde.plasma.icontasks').length>0)f=p;});return f;}")

# everything that makes the panel: its own settings and, in order, each widget with all its config groups (two levels,
# what Plasma widgets use) and its global shortcut
DUMP = FIND + """
// (configKeys / configGroups follow currentConfigGroup: copy them before descending)
function groups(w, path, out, depth){
  w.currentConfigGroup = path;
  var keys = Array.prototype.slice.call(w.configKeys), sub = Array.prototype.slice.call(w.configGroups), vals = {};
  for (var i = 0; i < keys.length; ++i) vals[keys[i]] = w.readConfig(keys[i]);
  if (keys.length) out.push({path: path.slice(), values: vals});
  if (depth < 2) for (var j = 0; j < sub.length; ++j) groups(w, path.concat([sub[j]]), out, depth + 1);
}
var p = dockPanel();
if (!p) { print("null"); } else {
  // the panel's own order (its AppletOrder), not the order widgets were created in
  p.currentConfigGroup = ["General"];
  var order = String(p.readConfig("AppletOrder") || "").split(";");
  var ws = p.widgets(), list = [];
  ws.sort(function(a, b){ var x = order.indexOf(String(a.id)), y = order.indexOf(String(b.id));
                          return (x < 0 ? 1e6 + a.id : x) - (y < 0 ? 1e6 + b.id : y); });
  for (var i = 0; i < ws.length; ++i) {
    var w = ws[i], cfg = [];
    groups(w, [], cfg, 0);
    list.push({type: w.type, shortcut: w.globalShortcut || "", config: cfg});
  }
  print(JSON.stringify({id: p.id, location: p.location, height: p.height, alignment: p.alignment, hiding: p.hiding,
                        lengthMode: p.lengthMode, minimumLength: p.minimumLength, maximumLength: p.maximumLength,
                        offset: p.offset, floating: p.floating, screen: p.screen, widgets: list}));
}
"""


def dock_panel():
    out = plasma(DUMP)
    if not out:
        return None
    try:
        return json.loads(out.splitlines()[-1])
    except ValueError:
        log("unexpected answer:", out[:200])
        return None


def macdock_running():
    return subprocess.run(["pgrep", "-x", "macdock"], capture_output=True).returncode == 0


def unit_exists():
    r = subprocess.run(["systemctl", "--user", "cat", UNIT], capture_output=True)
    return r.returncode == 0


def start_macdock():
    if macdock_running():
        return
    if unit_exists():
        subprocess.run(["systemctl", "--user", "start", UNIT])
        log("macdock started (", UNIT, ")")
        return
    if not os.access(BIN, os.X_OK):
        log("macdock is not installed:", BIN)
        return
    subprocess.Popen([BIN], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                     start_new_session=True)
    log("macdock started")


def stop_macdock():
    if unit_exists():
        subprocess.run(["systemctl", "--user", "stop", UNIT])
    out = subprocess.run(["pgrep", "-x", "macdock"], capture_output=True, text=True).stdout.split()
    for pid in out:
        try:
            os.kill(int(pid), signal.SIGTERM)
        except (ProcessLookupError, ValueError):
            pass
    for _ in range(30):
        if not macdock_running():
            break
        time.sleep(0.1)


def enter():
    icons_want(True)
    rec = dock_panel()
    if rec:
        STATE_DIR.mkdir(parents=True, exist_ok=True)
        tmp = RECORD.with_suffix(".tmp")
        tmp.write_text(json.dumps(rec, indent=1))
        os.replace(tmp, RECORD)
        # the launchers and Launchpad's arrangement, while the panel still holds them (no-op if already carried over)
        if os.access(BIN, os.X_OK):
            subprocess.run([BIN, "--import"], capture_output=True)
        # its widgets' global shortcuts go first (Launchpad's Meta+F4 is macdock's now; the record keeps them for `leave`)
        out = plasma(FIND + "var p=dockPanel();if(p){p.widgets().forEach(function(w){if(w.globalShortcut)w.globalShortcut='';});"
                     "p.remove();print('removed');}")
        log("Plasma Dock panel recorded and", "removed" if out and "removed" in out else "NOT removed")
    elif RECORD.exists():
        log("no Plasma Dock panel (already handed over)")
    else:
        log("no Plasma Dock panel and no record: nothing to hand over")
    start_macdock()


RESTORE = FIND + """
var r = %s;
if (dockPanel()) { print("present"); } else {
  var p = new Panel("org.kde.panel");
  p.location = r.location;
  if (r.screen !== undefined && r.screen >= 0 && r.screen < screenCount) p.screen = r.screen;
  p.height = r.height;
  p.alignment = r.alignment;
  p.lengthMode = r.lengthMode;
  if (r.lengthMode === "custom") { p.minimumLength = r.minimumLength; p.maximumLength = r.maximumLength; }
  p.offset = r.offset;
  p.hiding = r.hiding;
  p.floating = r.floating;
  // A widget reads some settings only when it starts (the Task Manager its launchers: written later they show only
  // after a shell restart). So each widget's settings are written first, under the id Plasma will give it: ids
  // count up by one from the widget made just before (a throw-away spacer gives the first one), and an applet's
  // settings live in its panel's [Applets][<id>] group. If the id guessed wrong, they are written afterwards.
  var last = -1, spacer = null;
  function preWrite(id, d) {
    for (var j = 0; j < d.config.length; ++j) {
      var g = d.config[j];
      p.currentConfigGroup = ["Applets", String(id), "Configuration"].concat(g.path);
      for (var k in g.values) p.writeConfig(k, g.values[k]);
    }
  }
  spacer = p.addWidget("org.kde.plasma.panelspacer");
  if (spacer) last = spacer.id;
  var guessed = 0, missed = 0;
  for (var i = 0; i < r.widgets.length; ++i) {
    var d = r.widgets[i];
    if (last >= 0) preWrite(last + 1, d);
    var w = p.addWidget(d.type);
    if (!w) continue;
    if (w.id !== last + 1) {
      ++missed;
      for (var j = 0; j < d.config.length; ++j) {
        var g = d.config[j];
        w.currentConfigGroup = g.path;
        for (var k in g.values) w.writeConfig(k, g.values[k]);
      }
      w.reloadConfig();
    } else {
      ++guessed;
    }
    if (d.shortcut) w.globalShortcut = d.shortcut;
    last = w.id;
  }
  if (spacer) spacer.remove();
  print("ids guessed " + guessed + ", missed " + missed);
  print("restored");
}
"""


def leave():
    icons_want(False)
    stop_macdock()
    if not RECORD.exists():
        log("no record: the Plasma Dock panel was never handed over")
        return
    rec = json.loads(RECORD.read_text())
    out = plasma(RESTORE % json.dumps(rec))
    if out and ("restored" in out or "present" in out):
        RECORD.rename(RECORD.with_name("plasma-dock.restored.json"))     # kept for a look, replaced next time
        log("Plasma Dock panel", "put back" if "restored" in out else "already there", "|", " ".join(out.split()))
    else:
        log("Plasma Dock panel NOT put back; the record stays:", RECORD)


def status():
    rec = dock_panel()
    print(json.dumps({"plasmaDock": bool(rec), "widgets": [w["type"] for w in rec["widgets"]] if rec else [],
                      "macdock": macdock_running(), "record": RECORD.exists()}, indent=1))


# ---- the desktop's icons (Plasma's folder view, "positions" in the desktop containment's [General]) ----
# positions = {"<w>x<h>": [rows, perRow, name, row, column, name, row, column, ...]} (Plasma 6.8 Positioner: header
# numStripes/perStripe, then name/stripe/pos; on the desktop a stripe is a row); changedPositions = {name: ["<res>,…",
# row, column]} (where the user put an icon, restored on resolutions not yet seen).

def icons_state():
    try:
        return json.loads(ICONS_STATE.read_text())
    except (OSError, ValueError):
        return {"wanted": False, "applied": False, "relocated": {}}


def icons_save(st):
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    tmp = ICONS_STATE.with_suffix(".tmp")
    tmp.write_text(json.dumps(st, indent=1))
    os.replace(tmp, ICONS_STATE)


def icons_want(on):
    st = icons_state()
    st["wanted"] = bool(on)
    icons_save(st)


def desktop_dir():
    try:
        d = subprocess.run(["xdg-user-dir", "DESKTOP"], capture_output=True, text=True, timeout=5).stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        d = ""
    return Path(d or HOME / "Desktop")


def kread(group, key):
    args = ["kreadconfig6", "--file", str(APPLETSRC)]
    for g in group:
        args += ["--group", g]
    return subprocess.run(args + ["--key", key], capture_output=True, text=True).stdout.rstrip("\n")


def kwrite(group, key, value):
    args = ["kwriteconfig6", "--file", str(APPLETSRC)]
    for g in group:
        args += ["--group", g]
    subprocess.run(args + ["--key", key, value], check=True)


def desktop_groups():
    """[Containments][N][General] groups of desktop containments that hold icon positions"""
    import re
    try:
        text = APPLETSRC.read_text()
    except OSError:
        return []
    ids = re.findall(r"^\[Containments\]\[(\d+)\]\[General\]$", text, re.M)
    return [["Containments", i, "General"] for i in ids if kread(["Containments", i, "General"], "positions")]


def free_slot(taken, rows, per, start_row, cols):
    """the nearest free (row, column) among `cols`, from start_row downwards, then upwards"""
    order = list(range(start_row, rows + 2)) + list(range(start_row - 1, -1, -1))
    for r in order:
        for c in cols:
            if (r, c) not in taken:
                return r, c
    return None


def shift_list(lst, how, relocated, exists):
    """one resolution's positions list → the new list; `relocated` {name: [row, col, newRow, newCol]} is read/updated"""
    rows, per = int(lst[0]), int(lst[1])
    items = [[lst[i], int(lst[i + 1]), int(lst[i + 2])] for i in range(2, len(lst) - 2, 3)]
    real = [it for it in items if exists(it[0])]
    if how == "right":
        taken = {(r, c + 1) for _, r, c in real if c + 1 < per}
        for it in items:
            name, r, c = it
            if c + 1 < per:
                it[2] = c + 1
            elif not exists(name):
                relocated[name] = [r, c, r, c]      # a file no longer there: left as it is, put back exactly
            else:
                slot = free_slot(taken, rows, per, r, range(per - 1, 0, -1))
                if slot:
                    taken.add(slot)
                    relocated[name] = [r, c, slot[0], slot[1]]
                    it[1], it[2] = slot
                    rows = max(rows, slot[0] + 1)
    elif how == "left":
        # anything Plasma put in the first column meanwhile (it was under the Dock) is found a place first
        stay = [it for it in real if it[2] == 0]
        taken = {(r, c - 1) for _, r, c in real if c >= 1}
        for it in items:
            if it[2] >= 1:
                it[2] -= 1
        for it in stay:
            slot = free_slot(taken, rows, per, 0, range(per))
            if slot:
                taken.add(slot)
                it[1], it[2] = slot
        # the last column's icons back where they were, if that place is still free and they were not moved since
        for it in items:
            rec = relocated.pop(it[0], None)
            if rec and not exists(it[0]):
                it[1], it[2] = rec[0], rec[1]
            elif rec and [it[1], it[2]] == [rec[2], rec[3] - 1] and (rec[0], rec[1]) not in taken:
                taken.discard((it[1], it[2]))
                it[1], it[2] = rec[0], rec[1]
                taken.add((it[1], it[2]))
    elif how == "repair":
        taken = {(r, c) for _, r, c in real}
        for it in real:
            if it[2] == 0:
                taken.discard((it[1], 0))
                slot = free_slot(taken, rows, per, it[1], range(1, per))
                if slot:
                    taken.add(slot)
                    it[1], it[2] = slot
                    rows = max(rows, slot[0] + 1)
                else:
                    taken.add((it[1], 0))
    out = [str(rows), str(per)]
    for name, r, c in items:
        out += [name, str(r), str(c)]
    return out


def desktop_icons(arg=None):
    if arg == "pending":
        # exit 0 while the icons still sit one column right (a move back is still to come at plasmashell's next start)
        sys.exit(0 if icons_state().get("applied") else 1)
    if arg == "uninstall":
        # install.sh --remove while shifted: the move back happens at the next start, then this step removes itself
        st = icons_state()
        st["uninstall"] = True
        icons_save(st)
        return
    if arg in ("on", "off"):
        icons_want(arg == "on")
        log("desktop icons:", "will move one column right" if arg == "on" else "will move back", "at the next start of plasmashell")
        return
    st = icons_state()
    how = ("right" if not st.get("applied") else "repair") if st.get("wanted") else ("left" if st.get("applied") else None)
    if not how:
        return
    desk = desktop_dir()

    def exists(name):
        return name.startswith("desktop:/") and (desk / name[len("desktop:/"):]).exists()

    relocated = st.setdefault("relocated", {})
    done = 0
    for g in desktop_groups():
        try:
            pos = json.loads(kread(g, "positions").replace("\\,", ","))
        except ValueError:
            log("desktop icons: unreadable positions in", g)
            continue
        for res, lst in pos.items():
            if isinstance(lst, list) and len(lst) >= 2:
                pos[res] = shift_list(lst, how, relocated.setdefault(f"{g[1]}/{res}", {}), exists)
        kwrite(g, "positions", json.dumps(pos, separators=(",", ":"), ensure_ascii=False))
        # where the user put icons by hand (restored on resolutions Plasma has not shown yet): the same column move
        try:
            changed = json.loads(kread(g, "changedPositions") or "{}")
        except ValueError:
            changed = {}
        if how in ("right", "left") and changed:
            for name, v in changed.items():
                if isinstance(v, list) and len(v) == 3:
                    v[2] = str(int(v[2]) + 1) if how == "right" else str(max(0, int(v[2]) - 1))
            kwrite(g, "changedPositions", json.dumps(changed, separators=(",", ":"), ensure_ascii=False))
        done += 1
    relocated = {k: v for k, v in relocated.items() if v}
    st["relocated"] = relocated
    if how == "right":
        st["applied"] = True
    elif how == "left":
        st["applied"] = False
    icons_save(st)
    log(f"desktop icons: {how} in {done} desktop(s)")
    if how == "left" and st.get("uninstall"):
        # the last piece of `install.sh --remove`: this step and its script go now that the icons are back
        here = Path(__file__).resolve()
        for f in (DROPIN, ICONS_STATE, here if here.parent == HOME / ".local/bin" else None):
            if f:
                f.unlink(missing_ok=True)
        log("desktop icons: back in place; macdock's last files removed")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "status"
    if cmd == "desktop-icons":
        desktop_icons(sys.argv[2] if len(sys.argv) > 2 else None)
    else:
        {"enter": enter, "leave": leave, "status": status}.get(cmd, status)()
