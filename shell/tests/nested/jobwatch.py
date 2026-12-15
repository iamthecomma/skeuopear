#!/usr/bin/env python3
"""R1I item 4 probe: own org.kde.JobViewServer (V2, what Plasma's job tracker owns) in a session WITHOUT plasmashell and
log every KIO job any app reports (Dolphin's trash/delete jobs included): no hook in Dolphin, only the public job-tracker
D-Bus API KIO already calls. jobwatch.py LOGFILE   (runs until killed; nested sessions only — it would steal Plasma's).
Each line: time  view  event  json."""
import sys, json, time
import dbus, dbus.service
from dbus.mainloop.glib import DBusGMainLoop
from gi.repository import GLib

DBusGMainLoop(set_as_default=True)
bus = dbus.SessionBus()
log = open(sys.argv[1], "a", buffering=1)
t0 = time.time()

def w(view, ev, data):
    log.write(f"{time.time()-t0:8.3f} {view} {ev} {json.dumps(data, default=str)}\n")

def plain(v):
    if isinstance(v, dbus.Dictionary): return {str(k): plain(x) for k, x in v.items()}
    if isinstance(v, (dbus.Array, list)): return [plain(x) for x in v]
    if isinstance(v, (dbus.String, dbus.ObjectPath)): return str(v)
    if isinstance(v, dbus.Boolean): return bool(v)
    if isinstance(v, (dbus.Int32, dbus.UInt32, dbus.Int64, dbus.UInt64, dbus.Byte, dbus.Int16, dbus.UInt16)): return int(v)
    if isinstance(v, dbus.Double): return float(v)
    return v

class View(dbus.service.Object):
    def __init__(self, n):
        self.n = n; super().__init__(bus, f"/JobViewServer/JobView_{n}")
    @dbus.service.method("org.kde.JobViewV3", in_signature="a{sv}")
    def update(self, props): w(self.n, "update", plain(props))
    @dbus.service.method("org.kde.JobViewV3", in_signature="usa{sv}")
    def terminate(self, code, msg, hints): w(self.n, "terminate", {"code": int(code), "msg": str(msg), "hints": plain(hints)})
    @dbus.service.signal("org.kde.JobViewV3", signature="")
    def cancelRequested(self): pass
    @dbus.service.signal("org.kde.JobViewV3", signature="")
    def suspendRequested(self): pass
    @dbus.service.signal("org.kde.JobViewV3", signature="")
    def resumeRequested(self): pass

class Server(dbus.service.Object):
    n = 0; views = []
    @dbus.service.method("org.kde.JobViewServerV2", in_signature="sia{sv}", out_signature="o")
    def requestView(self, desktop, caps, hints):
        Server.n += 1; v = View(Server.n); Server.views.append(v)
        w(Server.n, "requestView", {"desktopEntry": str(desktop), "caps": int(caps), "hints": plain(hints)})
        return dbus.ObjectPath(f"/JobViewServer/JobView_{Server.n}")

names = [dbus.service.BusName(n, bus) for n in ("org.kde.JobViewServer", "org.kde.kuiserver")]
Server(bus, "/JobViewServer")
w(0, "ready", {"names": ["org.kde.JobViewServer", "org.kde.kuiserver"]})
GLib.MainLoop().run()
