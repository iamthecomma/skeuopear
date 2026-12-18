# macdock — the standalone Dock

The Mac Dock as a program of its own (docs/MOD-REGISTRY.md §6): no Plasma panel, no patched Task Manager.
Started 2026-11-25 by the overnight session D1 (D0 spike + D1 "the Dock itself" + the user's 2026-11-25 asks).
D2 (same night) added Launchpad inside the Dock, Pearluminium's Launchpad on the wooden table, and the hand-over
(switch D5). **Not installed**: the Plasma Dock is still the live one until macdock/install.sh runs and D5 is switched on.

## What it is

| Part | File | How |
|---|---|---|
| Window | `src/dockwindow.*` | Wayland layer-shell surface (layer-shell-qt), anchored left/top/bottom, exclusive zone 49 px (the Plasma Dock's thickness, so windows keep their places). One size for life: nothing resizes at login or when apps come and go. Clicks only where something is drawn (input region). KWin already puts it below the menu bar. |
| Windows | `src/windowtracker.*` | KWin's `org_kde_plasma_window_management` (v16) and `org_kde_plasma_activation_feedback`, generated with Qt's wayland scanner. KWin hands them only to a program whose `.desktop` file asks (`X-KDE-Wayland-Interfaces`, `Exec` = the binary's full path): `install.sh` writes it. |
| Apps | `src/appresolver.*` | window → installed app: app id = desktop name, StartupWMClass, last part of a reverse-DNS id, executable name, then the systemd unit the process runs in (`app-…-<id>-….scope`). |
| Places | `src/dockmodel.*` | pinned launchers (`~/.config/macdockrc`, imported once from the Plasma Dock's Task Manager, Launchpad first), running apps after them. Launch = KIO `ApplicationLauncherJob`. |
| Launch light | `dockmodel.cpp` + `qml/Light.qml` | breathes (render-thread OpacityAnimator, sine 1.6 s) from the click **until a new window of that app appears** — no time limit while the process lives. Ends with a notice beside the icon when the app quits without a window ("… quit without opening a window"), cannot be started ("… could not be opened"), or still has no window after 2 minutes ("… is running but has not opened a window"). Launches by others (Launchpad, KRunner) breathe too (KWin's feedback; 60 s bound). No bounce (the user's choice). |
| Downloads | `src/folderwatch.*`, `qml/StackIcon.qml`, `qml/StackPopup.qml` | the Mac's Downloads stack beside the Trash: a pile of the 3 newest (pictures as small prints) or the folder icon (right click › Display as); click → grid popup to its right, newest first ("Date Added" = change time), click an item to open it, "Open in Files ›". inotify, no polling; unfinished downloads (.part, .crdownload) left out. |
| Trash | `qml/TrashIcon.qml`, `art/trash-{empty,full}.svg` | the theme's own Trash (one meaning, one icon): the rattan (wicker) basket, drawing b — the theme's pick (DECIDED "Dock Trash = wicker basket", SC1), copied from `generators/vendor/picks/drafts/icons/trash/b.svg` + `trash-full/b.svg` (a new pick there = copy the two files again). The older wire-mesh basket a (pack XI1) was replaced by that pick; the Dock kept it by mistake until 2026-12-18 (L7). Papers when full; click opens it, drop files to trash them, right click Open / Empty Trash. After an engraved divider. |
| Look | `qml/Main.qml`, `qml/Skin.qml`, `src/skinoverlay.*` | slab on the left or right edge (skeuopearrc `[Dock] Position`, live; also the Dock's own menu: right click on the divider › Position on Screen; `--edge bottom` only for tests: user 2026-12-18, never bottom), rounded on the open side, centred under the menu bar; one padding model: the same 8 px between the icons and the slab on every side (sides and both ends). Skins drawn in code: `skeuopear` (smoked glass, bright edge; the default) and `pearluminium` (graphite, brushed), chosen from the global theme, macdockrc `[General] skin` or `--skin`. A skin folder from elsewhere (`~/.local/share/skeuopear/skins/<name>/dock/dock.json` or `$SKEUOPEAR_SKIN`) may recolour a code skin and bring Launchpad pictures; nothing of it is built into the program. |
| Launchpad | `src/launchpadhost.*`, `qml/launchpad/`, `data/org.skeuopear.launchpad.desktop` | moved in from the widget (launchpad/package): apps from KDE's menu tree (KService), arrangement + removed apps in `macdockrc [Launchpad]` (imported once from the widget, same ids), a full-screen layer-shell overlay made at start (opens at once), Meta+F4 (KGlobalAccel component `macdock`), D-Bus `org.skeuopear.macdock /Launchpad toggle` (the .desktop entry uses it), Qt menus, "Keep in Dock", "Add to Launchpad" list in the background menu. The Dock stays above it: a KWin script lifts the Dock whenever Launchpad appears, is activated or is restacked (a click inside it, e.g. on the search field, raised it over the Dock: C4 2026-12-18; KWin 6.8 scripts have no workspace.stackingOrderChanged, each window's own signal is used). Close box and folder band are drawn in code unless the skin folder brings pictures (`art`: closeBox, folderBand). Ids an older install used are renamed through the skin folder's `renamedIds` (macdockrc launchers rewritten once). |
| Wooden table | `qml/launchpad/TableBack.qml`, `TableFront.qml`, `src/chipprovider.*`, `art/make_table_art.py` | Pearluminium's Launchpad (DECISIONS 2026-11-25 Q4, redone 2026-11-25 after the D2 answers, session XD1): the desktop's picture sinks away into soft dark, and a felt cover is pulled down over it from the top edge by its wooden front, which lands along the bottom with a small bump. Open: felt to the top, left and right edges; the only wood is that front (44 px, a routed finger groove). One lamp above the upper left: a light pool on the felt (`art/pear/lamp.png`), every chip lit and shadowed from it. Chips: round, one per app, coloured from the app's own icon (`image://chip/<icon>`: the palette's main hue, its tone kept away from the icon's edge by luminance, light tones calmed to clay), the icon fitted inside the face by where it really has paint (never cropped), drawn once per app in a loader thread. Wood + felt: Atelier › Materials › In Apps › Launchpad table (`~/.config/macdock/skin.json`, read at every opening; a material tile is tiled at half its 2x size, a picture is cropped), else walnut "Three planks" + green felt at 2x (`art/pear/*@2x.png`). No 3D, no blur at run time; ~0.53 s in, ~0.43 s out, all render-thread Animators. `macdock --chip-sheet OUT.png FELT.png ICON…` draws chips for a look. |
| Hand-over | `handover.py` (installed as `macdock-handover`) | switch D5: `enter` records the Plasma Dock panel (every widget, every setting, shortcuts) in `$XDG_STATE_HOME/macdock/plasma-dock.json`, carries launchers + Launchpad over, clears its widgets' shortcuts, removes it, starts `macdock.service`; `leave` stops it and rebuilds the panel live — the Task Manager's pinned apps too (its settings are written under the applet id Plasma will give it, so it reads them when it starts; no shell restart). Desktop icons (D2 answer a): `desktop-icons` moves Plasma's saved icon places one column right while D5 is on and back when off, run as `ExecStartPre` of plasma-plasmashell.service (install.sh's drop-in; Plasma reads those places only when it starts); the last column's icons go to the nearest free place and come back exactly; a new file Plasma drops under the Dock is moved out at the next start. |
| Motion | `qml/DockItem.qml` | a place opens/closes with its icon (280 ms OutCubic); a crowded Dock re-fits continuously in the same motion; icons snapped to whole pixels. Drag to reorder (the other icons slide aside: render-thread YAnimator, 240 ms OutCubic, only while dragging; L11 2026-12-18); drag off to remove. An app dragged in from Kickoff, KRunner, Spotlight or Dolphin (its `.desktop` URL) is kept where it is let go (a bar marks the gap when the URLs are known before the drop); files dropped on an icon open with that app (C6 2026-12-18). Any launcher can keep an app in the Dock over D-Bus: `org.skeuopear.macdock /Launchpad org.skeuopear.macdock.Launchpad.keepInDock <app> <bool>`, `isInDock <app>` (C7). Minimise target set per window (Genie lands in the icon: checked). |

## Build, test, install

    macdock/build.sh                       # in localhost/macdock-build:44 (Containerfile); checks layer-shell symbols vs this Mac
    macdock/tools/nested.sh macdock/tools/steps/interact.sh OUT   # invisible nested Plasma without the Plasma Dock
    TEST_APPS=1 …                          # adds a 9 s slow app and an app that quits without a window
    macdock/install.sh [--remove]          # NOT run yet; then `mac-appearance features on D5` hands over
    KEEP_PLASMA_DOCK=1 macdock/tools/nested.sh macdock/tools/steps/handover.sh OUT   # hand-over both ways, nested
    SKIN=pearluminium … tools/steps/table.sh OUT    # the wooden table, frames of opening and closing
    python3 macdock/tools/framestrip.py OUT/02-open STEM   # frames → time-stamped strip + GIF + measured timing

Steps helpers: `dock`, `on click|rclick|move <app id|stack|trash>`, `frames NAME SECS [X Y W H]`, `shot NAME`.

## Known limits (for D2–D4)

- Desktop icons: plasmashell lays them from the screen's left edge (it counts only its own panels). Solved at every start
  of plasmashell by `macdock-handover desktop-icons` (one column right while D5 is on); during a session a NEW file that
  Plasma puts in the first column sits under the Dock until the next login or shell restart.
- Meta+F4 could not be checked nested (the nested config also gives KWin's "Switch to Desktop 4" Meta+F4, and the
  virtual key opens neither the widget nor macdock there); kglobalaccel lists the key as macdock's.
- The table's motion was judged in frame captures of a software-rendered nested session (~35 fps); smoothness on the
  HD 4000 is to be confirmed on the real desktop.
- A folder's open band on the table uses our own felt (not yet the felt picked in Atelier).
- Memory/CPU measured only nested (software GL): idle 0 CPU; ~11 % of a core while a light breathes; PSS 158 MB of
  which ~118 MB is llvmpipe. Real numbers on the GPU at D4. A smaller per-frame area (labels/popup in their own small
  surface) is the first optimisation if needed.
- An app dragged in from elsewhere (Launchpad, Kickoff, Dolphin) opens a gap where it will land: the places from there slide one place along and the slab grows (FEAT1, 240 ms OutCubic), as on the Mac.
- Dragging an icon off the Dock removes it (40 px past the edge, a small puff); its place stays open while it is
  dragged (the Mac closes it at once).
- One Qt-private call (QPlatformNativeInterface → wl_surface, for the minimise target).
