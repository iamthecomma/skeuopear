# Key remapper

C++ context-aware remapper (evdev/uinput + focused app from KWin); terminals keep Ctrl; one switch reverts keys and menu symbols.

Ladder rung: 3 (0 stock setting · 1 data read by a stock engine · 2 our plugin on a public API · 3 our own program).

Status: built into the image, ON for every account (KEYS1 2026-12-18): `skeuopear-keys` daemon (src/main.cpp), pure rules
engine (src/rules.cpp, data/rules.json), KWin focus script, udev/systemd files; `test_rules` (78 checks) runs in the image
build. The ONE switch is `skeuopearrc [Keys] MacKeys`; menus show ⌘ only while it remaps (label file, see DESIGN.md). Not yet
tried on a real keyboard (status/RUN2/keyboard-test-list.md).
