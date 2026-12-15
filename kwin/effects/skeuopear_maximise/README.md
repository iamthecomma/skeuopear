# skeuopear_maximise — maximise "complete" (C++ KWin effect)

Review 2 R2-5 (user 2026-12-15): maximise = **complete**: while the frame grows (or shrinks on restore) the old layout
fades out and the new one appears, **both at scale 1**. Contents never stretch (user 2026-12-12), not even before the
app has drawn its new size.

Ladder rung 2 (our plugin), but on KWin's **internal** C++ API: it must be rebuilt for every KWin release.

## Why C++
A KWin script can shape only one layer with its shader: `CrossFadePrevious` draws the live window unshaped (plan
`status/RUN2/R2K-maximise-complete.md`). This effect draws both layers itself, on one quad = union(old, new frame) + shadow:
- **live** (`shaders/live.frag`, from skeuopear_zoom's zoom.frag): the window rendered to our texture every frame; the
  frame V moves old → new (OutCubic), title bar nine-sliced, body at scale 1 anchored top-left, the app's background
  colour where the app has drawn nothing (median of 5 bottom-row pixels), own soft shadow;
- **old** (`shaders/old.frag`): a snapshot taken at `windowMaximizedStateAboutToChange`, its body at scale 1 anchored
  to V's top-left, only inside V's body, cut edges feathered 24 px, opacity 1 → 0 (gone at 70 % of the time).

The animation starts at the frame-geometry change that follows (Wayland: only once the app committed its new size),
so until then the window is painted untouched. Durations 200 ms (maximise) / 176 ms (restore) = Mac timing × 0.8 (RUN 1
FINAL), through `animationTime()`: the global speed (`kdeglobals [KDE] AnimationDurationFactor`, the try desk) scales it.

## Version gate and fallback
- KWin refuses a plugin whose IID names another plugin version (`EffectPluginFactory6.8.4`).
- `MaximiseEffect::supported()` refuses when `QCoreApplication::applicationVersion()` ≠ the KWin version it was built
  for (`SKEUOPEAR_KWIN_VERSION`, default = the found KWin), e.g. a distro rebuild.
- Not loaded → `skeuopear_zoom` sees `effects.isEffectLoaded("skeuopear_maximise") == false` and animates maximise
  itself (shader-only B': new layout fades in, old disappears at once). Loaded → skeuopear_zoom leaves maximise to it.

## Build
In the image: `image/components.txt` (built FROM the base image on its own Qt/KWin, deps `image/build-deps.txt`).
By hand on Kinoite (no kwin-devel on the host): a Fedora container pinned to the host — Qt from the base repo
(`dnf --disablerepo=updates`, Qt must not be newer than KWin's), kwin-devel headers of the same KWin version, linked
against the host's `libkwin.so.6.x` copied in (`Containerfile.host-pinned` here: copy the host libkwin next to it, `podman build`).

    cmake -S kwin/effects/skeuopear_maximise -B build -G Ninja -DKDE_INSTALL_PLUGINDIR=lib64/qt6/plugins && cmake --build build
    # -> build/bin/kwin/effects/plugins/skeuopear_maximise.so   (test: QT_PLUGIN_PATH=<dir holding kwin/effects/plugins>)

Test options: `-DSKEUOPEAR_KWIN_VERSION=6.8.3` (own refusal) · `-DSKEUOPEAR_TEST_FAKE_IID=ON` (KWin's refusal).

## Proof
`tests/motion/steps/r2z.sh` (Dolphin + Konsole, maximise/restore ×2, every painted frame) in the nested KWin
(`tests/motion/tools/nested.sh`), `tests/motion/tools/noscale.py` (best-matching scale of a text crop per frame).
Results: plan `status/RUN2/R2Z.md`.
