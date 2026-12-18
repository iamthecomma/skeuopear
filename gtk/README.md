# GTK

GTK3: generated CSS. GTK4/libadwaita: thin layer (colours, title bar, buttons). Title-bar buttons painted by our frame where KDE supports it.

Ladder rung: 1 (0 stock setting · 1 data read by a stock engine · 2 our plugin on a public API · 3 our own program).

## Title-bar buttons (INTEG1 2026-12-18)
- Images: KDE gtkconfig renders our frame's buttons into `~/.config/gtk-3.0/assets` (theme Breeze only).
  `/usr/libexec/skeuopear/gtk4-assets` (user unit `skeuopear-gtk4-assets.{path,service}`) sets Breeze for a fresh account,
  keeps `gtk-4.0/assets` a real folder (a symlink there let gtkconfig 6.8 empty gtk-3.0's images at every 2nd login),
  asks gtkconfig to render again when the images are gone, and installs our layer below.
- Layer `titlebuttons/gtk-{3,4}.0.css` -> `~/.config/gtk-X/skeuopear-titlebuttons.css`, first `@import` of that gtk.css:
  all three symbols while the pointer is on any bead (Mac). GTK 4/libadwaita: `windowcontrols:hover` + our beads (GTK 4
  had none before). GTK 3: the module `wheelfocus/` (GTK_MODULES) marks the box `skeuopear-hover` and loads the layer
  above kde-gtk-config's decoration provider. Flatpak GTK apps: no host modules -> one-bead hover.
- Update-safe: only per-user files the stock engines read (gtk.css imports) + our module on GTK's public API; a KDE or
  GTK update that changes gtkconfig's file names leaves stock buttons, nothing breaks. Test: `tests/gtk4_assets.sh`.

Status: title-bar layer shipped; GTK 3 colours generated CSS not yet (Breeze + gtkconfig colours).
