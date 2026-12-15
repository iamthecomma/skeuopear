"""Sound theme (freedesktop sound-theme spec): every sound the user approved in Theme Drafts (picked .wav), as Ogg Vorbis
under each name the part covers. Owner: round SKEUOPEAR. Never: Apple sounds (the drafts are synthesised in
tools/drafts/sounds.py)."""
import subprocess

ORDER = 50
PURPOSE = "sounds (approved drafts, Ogg Vorbis)"


def build(ctx):
    rel = f"sounds/{ctx.id}"
    d = ctx.build / rel / "stereo"; d.mkdir(parents=True, exist_ok=True)
    n = 0
    for p in ctx.picks.of_kind("sound"):
        got = ctx.picks.approved(p)
        if got is None:
            ctx.notes.append(f"sound {p['part']}: not approved, inherits the default theme")
            continue
        first = d / f"{p['names'][0]}.oga"
        # bitexact: ffmpeg's Ogg muxer otherwise draws a random stream serial number on every run (and the encoder tag
        # names ffmpeg's version), so two builds of one commit differed in bytes with the same audio and Atelier's
        # `ownlook why` never vouched for sounds/Skeuopear (round SKEUOPEAR SV4 FOUND, fixed by SW; guard test_repro.py)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(got[1]), "-map_metadata", "-1", "-fflags", "+bitexact",
                        "-flags:a", "+bitexact", "-c:a", "libvorbis", "-q:a", "5", "-f", "ogg", str(first)], check=True)
        for other in p["names"][1:]:
            (d / f"{other}.oga").write_bytes(first.read_bytes())
        n += 1
    (ctx.build / rel / "index.theme").write_text(
        f"[Sound Theme]\nName={ctx.name}\nComment=Skeuopear's own sounds ({ctx.license})\nInherits=freedesktop\nDirectories=stereo\n\n"
        "[stereo]\nOutputProfile=stereo\n")
    ctx.notes.append(f"sounds: {n} approved")
    ctx.defaults.append(("[kdeglobals][Sounds]", {"Theme": ctx.id}))
    return [rel]
