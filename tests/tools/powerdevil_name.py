#!/usr/bin/env python3
"""Own the session-bus name org.kde.Solid.PowerManagement with NO methods, in a nested test session only.
Why: the tray loads Plasma's stock battery applet only while that name is on the bus (its metadata's
X-Plasma-DBusActivationService). The real PowerDevil is never started in a test: on the real system bus it could dim the
real backlight or suspend the machine. The stock applet reads batteries from Solid/UPower itself, so its popup still
shows the real battery; its PowerDevil-backed parts (profiles, inhibitions) stay empty."""
import gi
gi.require_version("Gio", "2.0")
from gi.repository import Gio, GLib

Gio.bus_own_name(Gio.BusType.SESSION, "org.kde.Solid.PowerManagement", Gio.BusNameOwnerFlags.NONE,
                 None, lambda *a: print("powerdevil_name: owned", flush=True), lambda *a: print("powerdevil_name: lost", flush=True))
GLib.MainLoop().run()
