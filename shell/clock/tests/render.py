#!/usr/bin/env python3
"""Offscreen shots of the clock popup (CalendarPopup.qml) with the REAL D-Bus plugin (AgendaClient) talking to the
REAL Assistente service (assistente-claude linux/bin/assistente-agenda) on a private session bus, fed made-up events.

    dbus-run-session -- python3 shell/clock/tests/render.py --plugin shell/clock/build/bin \
        --assistente ~/src/assistente-claude --out /tmp/shots [--state full|empty|offline|absent] [--h24]

No user data is read: the service gets a scratch ASSISTENTE_HOME and a scratch bridge folder (ASSISTENTE_PONTE).
Prints one JSON line per shot ({state, png, rows, status}); exit 1 when the popup's state is not the one asked for.
"""
from __future__ import annotations
import argparse, datetime as dt, json, os, subprocess, sys, tempfile, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
UI = HERE.parent / "package" / "contents" / "ui"


def bridge_md(today: dt.date, empty_today: bool) -> str:
    d = lambda n: (today + dt.timedelta(days=n)).isoformat()
    ev = [] if empty_today else [
        ("Academia", d(0), "08:00", "", "aca1"), ("Ligar para o contador", d(0), "11:00", "", "lig1"),
        ("Dentista", d(0), "15:30", " · lembretes: 15:15", "den1"), ("Jantar em família", d(0), "19:00", "", "jan1"),
        ("Remédio", d(0), "22:30", " · alarmes: 22:30", "rem1")]
    ev += [("Acordar", d(1), "06:30", " · alarmes: 06:20, 06:25, 06:30", "aco1"),
           ("Revisão do carro", d(1), "10:00", "", "rev1"), ("Aula de inglês", d(2), "14:00", "", "aul1"),
           ("Aniversário da Ana", d(4), "20:00", "", "ani1"), ("Reunião na escola", d(6), "09:00", "", "reu1")]
    lines = [f"- **{t}** — {day} {hm}{extra} · id `{i}`" for t, day, hm, extra, i in ev]
    stamp = (dt.datetime.combine(today, dt.time(14, 17))).isoformat()
    return f"# Estado do app Assistente\n\nAtualizado: {stamp} (fuso UTC).\n\n## Eventos e alarmes\n" + "\n".join(lines) + "\n\n## Notas\n"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--plugin", required=True, help="QML import dir holding org/skeuopear/clock/private")
    ap.add_argument("--assistente", help="assistente-claude checkout (absent: no service on the bus)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--state", default="full", choices=["full", "empty", "offline", "absent"])
    ap.add_argument("--h24", action="store_true", help="24 h locale (en_GB) instead of 12 h (en_US)")
    ap.add_argument("--now", default="14:20", help="the popup's clock (HH:MM today)")
    a = ap.parse_args()
    if "DBUS_SESSION_BUS_ADDRESS" not in os.environ:
        sys.exit("run inside dbus-run-session")
    os.environ["LANG"] = os.environ["LC_ALL"] = "en_GB.UTF-8" if a.h24 else "en_US.UTF-8"
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    os.environ.setdefault("QT_QPA_PLATFORMTHEME", "kde")          # Kirigami colours/fonts from kdeglobals
    os.environ["QT_NO_XDG_DESKTOP_PORTAL"] = "1"                  # no portals started on the private bus
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix="clockshot-"))
    today = dt.date.today()
    svc = None
    if a.state != "absent":
        bridge = tmp / "Assistente"; (bridge / "entrada").mkdir(parents=True)
        (bridge / "estado.md").write_text(bridge_md(today, a.state == "empty"), encoding="utf-8")
        env = dict(os.environ, ASSISTENTE_HOME=str(tmp / "home"), ASSISTENTE_PONTE=str(bridge), ASSISTENTE_NO_AGENDA_BUS="1")
        svc = subprocess.Popen([str(Path(a.assistente) / "linux/bin/assistente-agenda")], env=env)
        time.sleep(2.0)                                     # first read of the bridge
        if a.state == "offline":
            bridge.rename(tmp / "gone")                     # the Drive mount goes away

    from PySide6.QtCore import QObject, QTimer, QUrl, Slot
    from PySide6.QtGui import QGuiApplication
    from PySide6.QtQuick import QQuickView

    class I18n(QObject):                                    # Plasma gives applets i18n(); a bare view does not
        def _fill(self, s, args):
            for n, v in enumerate(args, 1):
                s = s.replace(f"%{n}", str(int(v)) if isinstance(v, float) and v.is_integer() else str(v))
            return s
        @Slot(str, result=str)
        @Slot(str, "QVariant", result=str)
        @Slot(str, "QVariant", "QVariant", result=str)
        def i18n(self, s, *args): return self._fill(s, args)

        @Slot(str, str, result=str)
        @Slot(str, str, "QVariant", result=str)
        @Slot(str, str, "QVariant", "QVariant", result=str)
        def i18nc(self, c, s, *args): return self._fill(s, args)

    app = QGuiApplication(sys.argv)
    hh, mm = map(int, a.now.split(":"))
    qml = tmp / "Shot.qml"
    qml.write_text(f"""
import QtQuick
import org.kde.kirigami as Kirigami
import org.skeuopear.clock.private as Clock
import "file://{UI}" as Ui
Rectangle {{
    width: 300 + 24; height: 590 + 24
    color: "#1c1c1c"
    property string st: client.state
    property int nrows: (client.rows || []).length
    property string statusJson: JSON.stringify(client.status)
    Clock.AgendaClient {{ id: client }}
    Rectangle {{                       // stands in for the Plasma dialog frame (tokens: popup bg/edge/radius)
        x: 12; y: 12; width: 300; height: 590; radius: 6
        color: "#242424"; border.color: "#040404"
        Ui.CalendarPopup {{
            anchors.fill: parent
            agenda: client
            now: new Date({today.year}, {today.month - 1}, {today.day}, {hh}, {mm})
            use12h: Qt.locale().timeFormat(Locale.ShortFormat).toLowerCase().indexOf("a") >= 0
            expanded: true
        }}
    }}
}}
""")
    view = QQuickView()
    view.engine().addImportPath(a.plugin)
    i18n = I18n()
    view.rootContext().setContextObject(i18n)
    view.setSource(QUrl.fromLocalFile(str(qml)))
    if view.status() != QQuickView.Ready:
        for e in view.errors():
            print(e.toString(), file=sys.stderr)
        return 2
    view.show()
    shot = out / f"clock-{a.state}-{'24h' if a.h24 else '12h'}.png"
    result = {}

    def grab():
        try:
            root = view.rootObject()
            view.grabWindow().save(str(shot))
            result.update(state=root.property("st"), png=str(shot), rows=root.property("nrows"),
                          status=json.loads(root.property("statusJson") or "{}"))
        finally:
            app.quit()
    QTimer.singleShot(4000 if a.state == "offline" else 2500, grab)
    app.exec()
    if svc:
        svc.terminate(); svc.wait(5)
    print(json.dumps(result, default=str))
    want = {"full": "ok", "empty": "ok", "offline": "offline", "absent": "absent"}[a.state]
    return 0 if result.get("state") == want else 1


if __name__ == "__main__":
    sys.exit(main())
