# Skeuopear

[![image](https://github.com/iamthecomma/skeuopear/actions/workflows/image.yml/badge.svg?branch=main)](https://github.com/iamthecomma/skeuopear/actions/workflows/image.yml)

A skeuomorphic desktop for KDE Plasma 6, shipped as a bootable system image (bootc, built FROM Fedora Kinoite).
Brushed metal, glass, linen and leather — drawn from scratch: every picture, control, pointer and sound here is original.

Licence: GPL-3.0-or-later (`LICENSE`). Status: **pre-alpha, layout only** — nothing here is installable yet.

## Principles
1. **One source.** `design/tokens.json` generates every output; nothing is hand-edited downstream.
2. **Lowest rung first.** 0 stock setting → 1 data read by a stock engine → 2 our plugin on a public API → 3 our own
   program. Never patch or copy stock code, never hook internals.
3. **System defaults, not user files.** Everything ships in the image (`/usr/share`, `/etc/xdg`, `environment.d`,
   policies); a fresh user gets the full look. Every improvement is a new image; old images stay bootable.
4. **One engine, many skins.** Skins are data (tokens, art, fonts); see `skins/`.
5. **C++ for what draws or stays running.** JS/QML only where that is the stable public API (KWin scripts and simple
   effects, plasmoids). Python only at build time (`generators/`).
6. **Animations never stretch window contents.**
7. **Original art only.** No third-party trade dress, no copied artwork; a check runs before every commit and release.

## Layout
| Folder | Layer |
|---|---|
| `design/` | tokens: colours, sizes, radii, gradients, shadows, materials (the public skin's data) |
| `generators/` | build-time Python that turns tokens + drawings into theme files |
| `frame/` | window decoration (KDecoration3) + frame recipes |
| `style/` | widget style (QStyle) |
| `qtquick/` | Qt Quick Controls style |
| `scroll/` | shared scroll physics |
| `kwin/scripts/`, `kwin/effects/` | window behaviour, tiling; Skeuopear Motion |
| `shell/` | dock + Launchpad, Spotlight, desktop icons, Quick Look, delete helper, key remapper, features widget |
| `plasma/`, `gtk/`, `boot/` | Plasma style/colours/sounds, GTK, Plymouth/SDDM/lock |
| `integration/` | app-family recipes, browser policies, Flatpak extension |
| `image/` | Containerfile and system defaults |
| `tests/` | offscreen galleries, nested-KWin checks, fresh-user check |
| `skins/` | where other skins plug in |
