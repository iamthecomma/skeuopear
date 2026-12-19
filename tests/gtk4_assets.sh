#!/bin/bash
# GTK title-bar buttons over three logins: kded6 (offscreen, private bus) + /usr/libexec/skeuopear/gtk4-assets (what
# skeuopear-gtk4-assets.service runs): gtkconfig renders our frame's buttons into ~/.config/gtk-3.0/assets, GTK 4 gets a
# copy and both get our hover layer. Fails when any url("assets/…") points at a missing file after login 1, after login 2
# (INTEG1: the old gtk-4.0 symlink let gtkconfig empty gtk-3.0 here) or after repairing an old account; when assets is
# a symlink; when the layer is not imported; when a no-op run changes a file. Run as the test user inside the image: gtk4_assets.sh OUT
set -u
OUT=${1:?outdir}; mkdir -p "$OUT"; C=${XDG_CONFIG_HOME:-$HOME/.config}
export XDG_RUNTIME_DIR=$(mktemp -d) QT_QPA_PLATFORM=offscreen QT_FORCE_STDERR_LOGGING=1; chmod 700 "$XDG_RUNTIME_DIR"
export DBUS_SESSION_BUS_ADDRESS=unix:path=/nonexistent/bus   # runs outside a login never reach a real kded6
# only gtkconfig in kded6 (test-account config): all modules on a bare container bus respawn obex/kwallet until no
# thread can start (CI 2026-12-15); what is tested — gtkconfig from the image defaults — is unchanged
mkdir -p "$C"; for m in /usr/lib64/qt6/plugins/kf6/kded/*.so; do n=$(basename "$m" .so); [ "$n" = gtkconfig ] && continue
  printf '[Module-%s]\nautoload=false\n' "$n"; done > "$C/kded6rc"
G4A=${GTK4_ASSETS:-/usr/libexec/skeuopear/gtk4-assets}   # GTK4_ASSETS / SKEUOPEAR_GTK_DIR: a repo copy (local runs)
login() {   # one login: kded6 (gtkconfig renders at its start) + our user unit's script, as the session does
  dbus-run-session -- bash -c '
    kded6 > "$0/kded-$2.log" 2>&1 & K=$!
    for i in $(seq 60); do gdbus introspect --session --dest org.kde.kded6 --object-path /GtkConfig >/dev/null 2>&1 && break; sleep 0.5; done
    sleep 1; "$1"; echo "gtk4-assets (login $2): rc=$?"
    sleep 2; kill $K; wait $K 2>/dev/null' "$OUT" "$G4A" "$1"
}
check() {   # $1 = label; every url("assets/...") of both window_decorations.css resolves, our layer is imported
  for g in gtk-3.0 gtk-4.0; do
    css=$C/$g/window_decorations.css
    if [ ! -s "$css" ]; then echo "$1 $g: no window_decorations.css"; fail=1; continue; fi
    refs=$(grep -o 'url("assets/[^"]*")' "$css" | sed 's/url("//; s/")//' | sort -u)
    miss=0; for r in $refs; do [ -s "$C/$g/$r" ] || miss=$((miss+1)); done
    echo "$1 $g: $(echo "$refs" | grep -c .) images referenced, $miss missing, assets=$(readlink "$C/$g/assets" || echo dir)"
    [ -z "$refs" ] && { echo "$1 $g: CSS references no images"; fail=1; }
    [ "$miss" = 0 ] || fail=1
    [ -L "$C/$g/assets" ] && { echo "$1 $g: assets is a symlink (gtkconfig empties gtk-3.0 through it)"; fail=1; }
    if [ -s "$C/$g/skeuopear-titlebuttons.css" ] && head -1 "$C/$g/gtk.css" | grep -qxF "@import 'skeuopear-titlebuttons.css';"; then
      echo "$1 $g: hover layer imported (line 1 of gtk.css)"; else echo "$1 $g: hover layer MISSING"; fail=1; fi
  done
}
fail=0
login 1; check login1
"$G4A"   # second run, as the .path unit does after our own writes: must change nothing
s1=$(cd "$C" && find gtk-3.0 gtk-4.0 -type f -exec md5sum {} + | sort | md5sum)
"$G4A"; s2=$(cd "$C" && find gtk-3.0 gtk-4.0 -type f -exec md5sum {} + | sort | md5sum)
[ "$s1" = "$s2" ] && echo "idempotent: a run with nothing to do changed no file" || { echo "NOT idempotent"; fail=1; }
login 2; check login2   # 2nd login: gtkconfig renders again over the existing folders (the symlink bug emptied them here)
# an account from before INTEG1 (his 2015): gtk-4.0/assets -> ../gtk-3.0/assets and gtk-3.0/assets emptied by it
rm -rf "$C/gtk-4.0/assets"; rm -f "$C"/gtk-3.0/assets/*; ln -s ../gtk-3.0/assets "$C/gtk-4.0/assets"
"$G4A"; echo "old-account repair without kded: rc=$? (render impossible: must not hang or fail)"
login 3; check repaired
cp -rL "$C/gtk-4.0/assets" "$OUT/gtk4-assets" 2>/dev/null; cp "$C"/gtk-4.0/window_decorations.css "$OUT/" 2>/dev/null
chmod -R a+rX "$OUT" 2>/dev/null   # gtkconfig writes 0600 files; the CI runner uploads them as another user
exit $fail
