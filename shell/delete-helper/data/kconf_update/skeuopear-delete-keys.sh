#!/bin/sh
# kconf_update script (skeuopear-delete-keys.upd), run once per account by kded6 at the next login after the image update.
# In ~/.local/share/kxmlgui5/dolphin/dolphinui.rc (only if the user has one) it adds to <ActionProperties> the entries
# the image's file has: deletefile -> no key, edit_cut -> Ctrl+X only, servicemenu_skeuopear-delete.desktop::delete ->
# Shift+Del (merge_action_props.py --keep: a shortcut the user already set for one of those names wins). Never fails the login.
rc="${XDG_DATA_HOME:-$HOME/.local/share}/kxmlgui5/dolphin/dolphinui.rc"
[ -f "$rc" ] || exit 0
command -v python3 >/dev/null 2>&1 || exit 0
cp -p "$rc" "$rc.bak-skeuopear-delete" 2>/dev/null
here=$(dirname "$0"); [ -f "$here/merge_action_props.py" ] || here=/usr/share/kconf_update
python3 "$here/merge_action_props.py" "$rc" --keep 'deletefile|shortcut=' 'edit_cut|shortcut=Ctrl+X' \
    'servicemenu_skeuopear-delete.desktop::delete|shortcut=Shift+Del' || exit 0exit 0
