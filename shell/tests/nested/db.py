#!/usr/bin/env python3
"""Tiny qdbus stand-in for the nested session (no qdbus6 on the host): db.py [SERVICE [PATH [METHOD ARGS...]]]
METHOD is 'iface.Method' (fully qualified). With no METHOD it lists children + interfaces' methods of PATH."""
import sys, dbus
import xml.etree.ElementTree as ET
bus = dbus.SessionBus()
a = sys.argv[1:]
if not a:
    print("\n".join(sorted(str(n) for n in bus.list_names() if not n.startswith(":")))); sys.exit()
if len(a) == 1:
    def walk(p):
        x = ET.fromstring(bus.get_object(a[0], p).Introspect(dbus_interface="org.freedesktop.DBus.Introspectable"))
        print(p)
        for n in x.findall("node"):
            walk((p.rstrip("/") + "/" + n.get("name")))
    walk("/"); sys.exit()
obj = bus.get_object(a[0], a[1])
if len(a) == 2:
    x = ET.fromstring(obj.Introspect(dbus_interface="org.freedesktop.DBus.Introspectable"))
    for i in x.findall("interface"):
        for m in i.findall("method"):
            print(f"{i.get('name')}.{m.get('name')}({', '.join(g.get('type') for g in m.findall('arg') if g.get('direction') != 'out')})")
    sys.exit()
iface, meth = a[2].rsplit(".", 1)
args = [dbus.Array(v.split(","), signature="s") if v.startswith("as:") is False and False else v for v in a[3:]]
args = [dbus.Array(v[3:].split(","), signature="s") if v.startswith("as:") else v for v in a[3:]]
r = getattr(dbus.Interface(obj, iface), meth)(*args)
print(r if not isinstance(r, (list, dbus.Array)) else "\n".join(map(str, r)))
