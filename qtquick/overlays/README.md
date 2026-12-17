# QML overlays (R3W: the wheel changes a control only after it was clicked)

| File in the image | What | Ours |
|---|---|---|
| `org/kde/skeuopear/{SpinBox,ComboBox}.qml` | our Qt Quick Controls style (Kirigami/KDE apps) | wrappers of org.kde.desktop's: `wheelEnabled: activeFocus`, StrongFocus |
| `org/kde/skeuopear/Slider.qml` | same style | copy of org.kde.desktop's Slider.qml (its wheel is a MouseArea, QTBUG-93081) + gate |
| `org/kde/plasma/components/{Slider,SpinBox,ComboBox}.qml` | Plasma (panel popups, applets) | copies of libplasma's + gate, installed over the base's; that `qmldir` loses its `prefer` line |

Every change is marked `Skeuopear R3W`; setting: `WheelPolicy.needsFocus` (org.kde.skeuopear.scroll) = skeuopearrc
`[Input] WheelNeedsFocus`. Cost of the qmldir edit: Plasma components load from disk (JIT + disk cache) instead of
the plugin's ahead-of-time compiled copies.

**When the image build stops at "R3W QML drift gate"** (Fedora updated libplasma or qqc2-desktop-style):
1. copy the base's new file over ours (path in the message), keep the upstream licence header;
2. re-apply the `Skeuopear R3W` lines (`git show <old commit> -- <file>` shows them);
3. `sha256sum` the base's new original into `UPSTREAM.sha256` (path relative to `/usr/lib64/qt6/qml`).
