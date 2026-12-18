#!/usr/bin/env python3
"""Nested tests only: stands in for the Dock's org.skeuopear.macdock /Launchpad on the nested session bus.
Every call appends "<method> <args> <time>" to the file given as argv[1] (toggle, and LPAD1's SetProgress/Commit/Cancel)."""
import sys, time
from gi.repository import Gio, GLib
XML = """<node><interface name="org.skeuopear.macdock.Launchpad"><method name="toggle"/>
<method name="SetProgress"><arg type="d" direction="in"/></method><method name="Commit"/><method name="Cancel"/></interface></node>"""
log = sys.argv[1]
def call(conn, sender, path, iface, method, params, inv):
    with open(log, "a") as f: f.write(f"{method} {' '.join(str(v) for v in params.unpack())} {time.time():.3f}\n")
    inv.return_value(None)
def acquired(conn, name):
    conn.register_object("/Launchpad", Gio.DBusNodeInfo.new_for_xml(XML).interfaces[0], call, None, None)
Gio.bus_own_name(Gio.BusType.SESSION, "org.skeuopear.macdock", Gio.BusNameOwnerFlags.NONE, acquired, None, None)
GLib.MainLoop().run()
