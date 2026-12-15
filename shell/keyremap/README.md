# Key remapper

C++ context-aware remapper (evdev/uinput + focused app from KWin); terminals keep Ctrl; one switch reverts keys and menu symbols.

Ladder rung: 3 (0 stock setting · 1 data read by a stock engine · 2 our plugin on a public API · 3 our own program).

Status: prototype written, NOT built or run yet: `skeuopear-keys` daemon (src/main.cpp), pure rules engine (src/rules.cpp, data/rules.json), KWin focus script, udev/systemd files, `test_rules` (61 table cases + 10 load/parser/lookup/property checks); see DESIGN.md.
