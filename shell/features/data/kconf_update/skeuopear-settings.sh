#!/bin/sh
# kconf_update script (skeuopear-settings.upd): the migration itself is /usr/libexec/skeuopear/settings-migrate (also run
# by experiments-sync, whichever comes first at login; it marks skeuopearrc [Migration] Settings=1). Never fails a login.
/usr/libexec/skeuopear/settings-migrate || true
exit 0
