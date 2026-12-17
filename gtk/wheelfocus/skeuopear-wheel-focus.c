// SPDX-FileCopyrightText: 2026 Skeuopear contributors
// SPDX-License-Identifier: GPL-3.0-or-later
/* R3W: GTK 3 module (GTK_MODULES=skeuopear-wheel-focus, set in /usr/lib/environment.d/60-skeuopear.conf).
   The mouse wheel changes a GtkScale/GtkRange (not a scroll bar), GtkSpinButton or GtkComboBox only when the
   keyboard focus is in it (= after a click); otherwise the scroll event is left unhandled and GTK passes it to
   the parent, so the GtkScrolledWindow under the control scrolls. Same rule as our Qt style (skeuopearrc
   [Input] WheelNeedsFocus; false turns this module off too, read once at start).
   How: the classes' scroll_event vfunc is wrapped at module init (before most classes exist, so subclasses
   such as GtkScale copy the wrapper); a class that was already initialised with the original is patched too.
   GTK 4 has no modules; Flatpak apps do not see host modules (see gtk/README.md). */
#include <gtk/gtk.h>
#include <string.h>

typedef gboolean (*ScrollFn)(GtkWidget *, GdkEventScroll *);
static ScrollFn orig_range, orig_spin, orig_combo;

static gboolean focus_inside(GtkWidget *w)
{
    GtkWidget *top = gtk_widget_get_toplevel(w);
    if (!GTK_IS_WINDOW(top))
        return TRUE; // no window to ask (embedded): keep stock behaviour
    GtkWidget *f = gtk_window_get_focus(GTK_WINDOW(top));
    return f && (f == w || gtk_widget_is_ancestor(f, w));
}

#define WRAP(name, orig, skip)                                                                   \
    static gboolean name(GtkWidget *w, GdkEventScroll *e)                                        \
    {                                                                                            \
        if (!(skip) && !focus_inside(w))                                                         \
            return FALSE; /* not clicked yet: unhandled -> the parent (scrolled window) gets it */ \
        return orig ? orig(w, e) : FALSE;                                                        \
    }
WRAP(range_scroll, orig_range, GTK_IS_SCROLLBAR(w)) // scroll bars keep the wheel
WRAP(spin_scroll, orig_spin, FALSE)
WRAP(combo_scroll, orig_combo, FALSE)

static void patch(GType type, ScrollFn *orig, ScrollFn wrapper)
{
    GtkWidgetClass *klass = g_type_class_ref(type);
    *orig = klass->scroll_event;
    klass->scroll_event = wrapper;
    // subclasses initialised before us copied the original: give them the wrapper as well
    guint n = 0;
    GType *kids = g_type_children(type, &n);
    for (guint i = 0; i < n; i++) {
        GtkWidgetClass *k = g_type_class_peek(kids[i]);
        if (k && k->scroll_event == *orig)
            k->scroll_event = wrapper;
    }
    g_free(kids);
}

static gboolean wanted(void)
{
    // skeuopearrc [Input] WheelNeedsFocus: user file first, then the system ones (KConfig cascade)
    gchar *path = g_build_filename(g_get_user_config_dir(), "skeuopearrc", NULL);
    const gchar *const *sys = g_get_system_config_dirs();
    gboolean on = TRUE, found = FALSE;
    for (int i = -1; !found && (i < 0 || sys[i]); i++) {
        gchar *p = i < 0 ? g_strdup(path) : g_build_filename(sys[i], "skeuopearrc", NULL);
        GKeyFile *kf = g_key_file_new();
        if (g_key_file_load_from_file(kf, p, G_KEY_FILE_NONE, NULL)) {
            gchar *v = g_key_file_get_value(kf, "Input", "WheelNeedsFocus", NULL);
            if (v) {
                found = TRUE;
                on = g_ascii_strcasecmp(g_strstrip(v), "false") != 0;
                g_free(v);
            }
        }
        g_key_file_free(kf);
        g_free(p);
    }
    g_free(path);
    return on;
}

G_MODULE_EXPORT void gtk_module_init(gint *argc, gchar ***argv)
{
    (void)argc;
    (void)argv;
    if (!wanted())
        return;
    patch(GTK_TYPE_RANGE, &orig_range, range_scroll);
    patch(GTK_TYPE_SPIN_BUTTON, &orig_spin, spin_scroll);
    patch(GTK_TYPE_COMBO_BOX, &orig_combo, combo_scroll);
}

G_MODULE_EXPORT const gchar *g_module_check_init(GModule *module)
{
    g_module_make_resident(module); // vfuncs point into us: never unload
    return NULL;
}
