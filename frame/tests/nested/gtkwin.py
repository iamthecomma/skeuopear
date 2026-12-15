#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Skeuopear contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""R1D: a GTK 3 window with a client-side header bar (title-bar buttons come from KDE's gtkconfig assets)."""
import os
os.environ.setdefault("GTK_MODULES", "window-decorations-gtk-module")  # what gtk-modules in settings.ini does on the real desktop
os.environ.setdefault("GTK_THEME", "Breeze:dark")
import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gtk
w = Gtk.Window(); hb = Gtk.HeaderBar(); hb.set_show_close_button(True); hb.set_decoration_layout("close,minimize,maximize:"); hb.set_title("GTK 3 window"); w.set_titlebar(hb)
w.set_title("GTK 3 window"); w.add(Gtk.Label(label="GTK 3 header bar: buttons drawn by the Skeuopear frame plugin via gtkconfig"))
w.set_default_size(520, 200); w.connect("destroy", Gtk.main_quit); w.show_all(); Gtk.main()
