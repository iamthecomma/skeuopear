# Skins

One engine, several skins. A skin is data only — tokens, art, fonts — never code. The code reads the active skin
through one path (`SKEUOPEAR_SKIN`, default: this repository's own `design/` + `art/`).

    <skin>/
      skin.json          id, name, version, base skin it overrides
      design/tokens.json same keys as ../design/tokens.json (a missing key falls back to the base skin)
      art/               pictures and sounds (rendered PNG + @2x, SVG fallback)
      fonts/             font files the skin ships (licence next to each)

- `skeuopear` (this repository) is the public skin: GPL-3.0-or-later, original art only.
- Other skins live in their own repositories and are checked out into `skins/<id>/` (ignored by git here) or pointed to
  with `SKEUOPEAR_SKIN`. A skin whose art is not free to share is never committed here, never published, and never
  built by public CI.
