#!/bin/bash
# GTK title-bar buttons for a fresh user: KDE's gtkconfig (kded6, offscreen, private bus) renders our frame's buttons
# into ~/.config/gtk-3.0/assets from the image defaults alone; /usr/libexec/skeuopear/gtk4-assets (run at login and on
# every re-render by skeuopear-gtk4-assets.{service,path}) gives GTK 4 the same images. Fails when any url("assets/…")
# in either window_decorations.css points at a missing file. Run as the test user inside the image: gtk4_assets.sh OUT
set -u
OUT=${1:?outdir}; mkdir -p "$OUT"; C=${XDG_CONFIG_HOME:-$HOME/.config}
export XDG_RUNTIME_DIR=$(mktemp -d) QT_QPA_PLATFORM=offscreen QT_FORCE_STDERR_LOGGING=1; chmod 700 "$XDG_RUNTIME_DIR"
# only gtkconfig in kded6 (test-account config): all modules on a bare container bus respawn obex/kwallet until no
# thread can start (CI 2026-12-15); what is tested — gtkconfig from the image defaults — is unchanged
mkdir -p "$C"; for m in /usr/lib64/qt6/plugins/kf6/kded/*.so; do n=$(basename "$m" .so); [ "$n" = gtkconfig ] && continue
  printf '[Module-%s]\nautoload=false\n' "$n"; done > "$C/kded6rc"
dbus-run-session -- bash -c '
  kded6 > "$0/kded.log" 2>&1 & K=$!
  for i in $(seq 60); do [ -n "$(ls "$1/gtk-3.0/assets" 2>/dev/null)" ] && [ -s "$1/gtk-4.0/window_decorations.css" ] && break; sleep 0.5; done
  sleep 2; kill $K; wait $K 2>/dev/null' "$OUT" "$C"
/usr/libexec/skeuopear/gtk4-assets
fail=0
for g in gtk-3.0 gtk-4.0; do
  css=$C/$g/window_decorations.css
  if [ ! -s "$css" ]; then echo "$g: no window_decorations.css"; fail=1; continue; fi
  refs=$(grep -o 'url("assets/[^"]*")' "$css" | sed 's/url("//; s/")//' | sort -u)
  miss=0; for r in $refs; do [ -s "$C/$g/$r" ] || miss=$((miss+1)); done
  echo "$g: $(echo "$refs" | grep -c .) images referenced, $miss missing, assets=$(readlink "$C/$g/assets" || echo dir)"
  [ -z "$refs" ] && { echo "$g: CSS references no images"; fail=1; }
  [ "$miss" = 0 ] || fail=1
done
cp -rL "$C/gtk-4.0/assets" "$OUT/gtk4-assets" 2>/dev/null; cp "$C"/gtk-4.0/window_decorations.css "$OUT/" 2>/dev/null
exit $fail
