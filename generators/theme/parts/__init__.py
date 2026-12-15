"""One module per theme part. tools/build.py runs every module here, in ORDER.
Contract of a part module:
    ORDER: int                      lower runs first; lnf (the global theme package) is last, it gathers the others' defaults
    def build(ctx) -> list[str]     writes under ctx.build and returns the top-level paths it made, relative to ctx.build.
                                    'x/y' installs to ~/.local/share/x/y; '_config/x/y' installs to ~/.config/x/y.
                                    May append ('[file][Group]' or '[Group]', {key: value}) to ctx.defaults for the lnf package.
    PURPOSE: str                    one line for the build's report
A part reads tokens only through ctx.T (a missing token is an error) and drafts only through ctx.picks.
"""
import importlib, pkgutil


def all_parts():
    mods = [importlib.import_module(f"{__name__}.{m.name}") for m in pkgutil.iter_modules(__path__) if not m.name.startswith("_")]
    for m in mods:
        assert hasattr(m, "build") and hasattr(m, "ORDER") and hasattr(m, "PURPOSE"), f"{m.__name__} breaks the part contract"
    return sorted(mods, key=lambda m: (m.ORDER, m.__name__))
