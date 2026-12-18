# skeuopear-keys — design

**What.** A Mac keyboard behaves like macOS on Plasma 6 Wayland. ⌘ (KEY_LEFTMETA/RIGHTMETA) does what Ctrl does in
apps; Ctrl stays "Mac Control"; ⌥ = Alt. Pipeline: grabbed keyboards (evdev) → `skk::Engine` (pure, `src/rules.cpp`)
→ one uinput clone. Focused app: desktop-file id from a KWin script (`data/focus.js` → D-Bus `setFocus`).
Rules are data (`data/rules.json`): any ⌘+key not listed becomes `cmdAs`+key (Ctrl); extra held modifiers carry over
(⌘⇧Z = Ctrl+Shift+Z, ⌘⇧← = Shift+Home). Lookup: app exact → default exact → app ⌘+key(+extras) → default → cmdAs.

| Pressed | Sent | Pressed | Sent |
|---|---|---|---|
| ⌘C ⌘V ⌘Q ⌘W ⌘T ⌘Z … | Ctrl+key | ⌘Space | Meta+Space (Spotlight) |
| ⌘Tab (Tab Tab…), ⌘` | Alt+Tab, Alt+` (Alt held until ⌘ is up) | ⌘← ⌘→ / ⌘↑ ⌘↓ | Home End / Ctrl+Home Ctrl+End |
| ⌘M ⌘H / ⌘, | Meta+PgDown (minimise) / Ctrl+Shift+, | ⌘⌃Q ⌘⌃Space ⌘⇧3 ⌘⇧4 | Meta+L, Meta+., Shift+Print, Meta+Shift+Print |
| Dolphin ⌘⌫ ⌘↑ ⌘↓ ⌘I | Delete (Trash), Alt+Up, Return, Alt+Return | raw apps (games, VMs, RDP) | untouched, ⌘ = Meta |

**Terminal rule.** In terminals (Konsole, Yakuake, kitty, …) `cmdAs` is Ctrl+Shift: ⌘C/⌘V = Ctrl+Shift+C/V, ⌘T/⌘W/⌘Q =
Ctrl+Shift+T/W/Q (never a bare Ctrl+Q = XOFF), ⌘1…9 = Alt+1…9 (tabs), ⌘⌫ = Ctrl+U, ⌘=/⌘- = Ctrl+=/Ctrl+-. A real Ctrl+C
stays Ctrl+C (interrupt) because Ctrl always passes through.

**Hard cases (decided; tests/test_rules.cpp).** A lone ⌘ tap emits nothing (no launcher on Meta tap; Spotlight is ⌘Space;
raw apps still get it). Output modifiers stay down while ⌘ is held, then sync back to the physically held ones. Focus
change while ⌘ is held: the next key uses the new app's rule (Shift added/dropped). Each output key keeps what it was
pressed as, so its repeat (value 2) and release follow it across focus changes; ⌘'s own repeats are dropped. Switch flip,
unplug or exit release all we pressed; keys still held become stale. A keyboard is grabbed only once all its keys are up.

**Switch.** ONE switch for keys and menu labels: `skeuopearrc [Keys] MacKeys` (Mac Features; image default true in
`data/xdg/skeuopearrc`), read live (file watched). The old `enabled` in `skeuopear/keys.conf` counts only when MacKeys is absent.
`false` = every key passes untouched. While ⌘ is really remapped (switch on, rules loaded, ≥ 1 keyboard grabbed) the daemon
writes `$XDG_RUNTIME_DIR/skeuopear-keys/labels` (`labelRules()`, rules.h: per-app cmdAs + reverse map, + its pid); the widget
style (`style/src/skeuopearmackeys.cpp`) draws menu shortcuts as the keys the user presses, per app, only from that file
(Konsole Ctrl+Shift+C → ⌘C, Ctrl+C → ⌃C; Configure Ctrl+Shift+, → ⌘,). No file / dead pid → stock Ctrl/Alt text.

**Risks.** Secure input: we see every keystroke (never logged); group input gives every user process keylogger access.
Games/VMs/RDP want raw keys → `raw` apps (a game without a desktop file gets default rules). ⌘+mouse is not remapped
(⌘-click ≠ Ctrl-click; Meta+drag is gone). Lone Meta: Plasma's launcher-on-Meta is gone (a raw → normal focus change
while ⌘ is held leaks one Meta tap). Repeat is the compositor's own; on a crash the kernel ungrabs, the clone's keys are
released. Plasma's Meta shortcuts (Meta+E/D/W/V, arrows, 1…9) are unreachable from ⌘: map ⌘⌃key → Meta+key in
`rules.json`, never onto Ctrl+key/Alt+Tab combos apps use. Generic ⌘→Ctrl can hit Plasma Ctrl shortcuts (Ctrl+F1…F4,
Ctrl+Esc). Combined keyboard+touchpad nodes are not grabbed.

**Access (image, no root step).** `data/70-skeuopear-keys.rules` tags keyboards and /dev/uinput `uaccess` (logind ACL for
the active seat's user; no group input, no /etc/group edit); `data/uinput.conf` loads uinput; the user unit ships enabled
(`image/rootfs/.../plasma-workspace.target.wants/skeuopear-keys.service`). Takes effect from the next boot + login.
