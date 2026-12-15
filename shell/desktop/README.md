# Desktop icons

C++ desktop-icons program with Quick Look on Space.

Ladder rung: 3 (0 stock setting · 1 data read by a stock engine · 2 our plugin on a public API · 3 our own program).

Status: prototype written, NOT built or run yet (2026-12-15). `src/` + `CMakeLists.txt` -> binary `skeuopear-desktop`:
icons column from the top right (layer-shell LayerBottom, KCoreDirLister live, KIO previews, positions in
`~/.config/skeuopear-desktoprc` [Positions]), Quick Look on Space as a dark panel without a title bar (LayerOverlay),
D-Bus `org.skeuopear.Desktop /Desktop Preview(as)`, test hook `--shot OUT.png [--select NAME] [--no-layer-shell]`.
Build: `shell/build.sh desktop`.
