#!/usr/bin/env python3
"""R1K2: one GTK window (gtk3 | gtk4 | adw) with a client-side header bar; prints what theme/layout GTK resolved."""
import sys
kind = sys.argv[1]
print("start", kind, flush=True)
import gi
if kind == "gtk3":
    gi.require_version("Gtk", "3.0"); from gi.repository import Gtk
    s = Gtk.Settings.get_default()
    w = Gtk.Window(); hb = Gtk.HeaderBar(); hb.set_show_close_button(True); hb.set_title("GTK 3 header bar"); w.set_titlebar(hb)
    w.add(Gtk.Label(label="GTK 3 client-side header bar")); w.set_default_size(460, 160); w.connect("destroy", Gtk.main_quit); w.show_all()
    print("gtk3 theme=%s layout=%s dark=%s modules=%s" % (s.props.gtk_theme_name, s.props.gtk_decoration_layout,
          s.props.gtk_application_prefer_dark_theme, s.props.gtk_modules), flush=True)
    Gtk.main()
else:
    gi.require_version("Gtk", "4.0"); from gi.repository import Gtk, GLib
    if kind == "adw":
        gi.require_version("Adw", "1"); from gi.repository import Adw
        app = Adw.Application(application_id="org.r1k2.AdwProbe")
    else:
        app = Gtk.Application(application_id="org.r1k2.Gtk4Probe")
    def act(a):
        s = Gtk.Settings.get_default()
        if kind == "adw":
            w = Adw.ApplicationWindow(application=a); box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
            hb = Adw.HeaderBar(); hb.set_title_widget(Gtk.Label(label="libadwaita window")); box.append(hb)
            b = Gtk.Button(label="Suggested"); b.add_css_class("suggested-action"); b.set_margin_top(30); b.set_halign(Gtk.Align.CENTER)
            box.append(b); w.set_content(box); sm = Adw.StyleManager.get_default()
            extra = " adw-dark=%s accent=%s" % (sm.props.dark, getattr(sm.props, "accent_color_rgba", None) and sm.props.accent_color_rgba.to_string())
        else:
            w = Gtk.ApplicationWindow(application=a); hb = Gtk.HeaderBar(); w.set_titlebar(hb); w.set_title("GTK 4 header bar")
            w.set_child(Gtk.Label(label="GTK 4 client-side header bar")); extra = ""
        w.set_default_size(460, 160); w.present()
        print("%s theme=%s layout=%s%s" % (kind, s.props.gtk_theme_name, s.props.gtk_decoration_layout, extra), flush=True)
    app.connect("activate", act); app.run([])
