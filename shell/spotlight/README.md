# Spotlight

C++ search window in the centre of the screen on KF6 KRunner; Meta+Space everywhere.

Ladder rung: 3 (0 stock setting · 1 data read by a stock engine · 2 our plugin on a public API · 3 our own program).

Status: prototype written, not built yet — `skeuopear-search` (src/, CMakeLists.txt, data/skeuopear-search.desktop):
centred layer-shell panel (720×460, dark smoked glass), grouped results list + preview pane (KIO thumbnails),
KGlobalAccel `skeuopear-search`/`toggle` = Meta+Space, D-Bus `org.skeuopear.Search` `/Search` `Toggle()` `Query(s)`,
`--shot OUT.png QUERY`, `--no-layer-shell`.
