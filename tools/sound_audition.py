#!/usr/bin/env python3
r"""A page to choose sounds by ear: every pick in Editor/SoundPicks.cs with a play button, and candidates beside the
ones still in question.

    python tools/sound_audition.py [--library D:\GameDev\Sound] [--out Builds/Checks/sounds.html]

Open the page in a browser on this PC (it plays the files straight from the sound library; nothing is copied). Each
row has a number: answer with "Click: 14, 22" and the picks are changed to those. Picking by file name took five
rounds; this is the lesson (docs/lessons.md).
"""
import argparse
import glob
import html
import os
import re
import wave

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PICKS = os.path.join(ROOT, "Assets", "Game", "Editor", "SoundPicks.cs")
USFX = "_SoundLibraries/Universal Sound FX/"
OV = "ovanisound/"
# candidates by sound id: (folder under the library, a filter in the file name or "", shortest and longest seconds)
CANDIDATES = {
    "Click": [(USFX + "BUTTONS", "", 0.03, 0.5), (USFX + "USER_INTERFACES/Clicks_Taps", "", 0.05, 0.4),
              (USFX + "USER_INTERFACES/Switches", "", 0.03, 0.5), (USFX + "USER_INTERFACES/Mechanical", "", 0.03, 0.5),
              (OV + "UI & Menus Sound FX Pack Vol. 3/UI & Menus Sound FX Pack Vol. 3/UI", "", 0.03, 0.6)],
    "Select": [(USFX + "USER_INTERFACES/Toggles", "", 0.03, 0.5), (OV + "UI & Menus Sound FX Pack Vol. 3/UI & Menus Sound FX Pack Vol. 3/Light", "", 0.03, 0.6)],
    "Down": [(OV + "Foley Impacts Vol. 1/Foley Impacts Vol. 1/Exaggerated Impacts", "", 0.3, 1.5),
             (OV + "Foley Impacts Vol. 1/Foley Impacts Vol. 1/Falls", "", 0.3, 1.6),
             (USFX + "EXPLOSIONS/Short", "", 0.3, 1.0)],
    "Hit": [(OV + "Foley Impacts Vol. 1/Foley Impacts Vol. 1/Punches", "", 0.1, 1.0)],
}
MAX_PER_FOLDER = 28


def seconds(path):
    try:
        w = wave.open(path)
        return w.getnframes() / w.getframerate()
    except Exception:
        return 0.0


def picks():
    s = open(PICKS, encoding="utf-8").read()
    consts = dict(re.findall(r'private const string (\w+) = ([^;]+);', s))

    def value(expr):
        out = ""
        for part in [p.strip() for p in expr.split("+")]:
            out += part.strip('@"') if part.startswith(('"', '@"')) else value(consts[part])
        return out

    rows = []
    body = s[s.index("private static readonly Pick[] Picks ="):s.index("// ---------------------------------------------------------------- music")]
    for m in re.finditer(r'new Pick\("(\w+)", ([\d.]+)f, P\(([^,]+(?: \+ "[^"]*")?), ((?:"[^"]+"(?:, )?)+)\)\)', body):
        prefix = value(m.group(3))
        rows.append((m.group(1), [prefix + f for f in re.findall(r'"([^"]+)"', m.group(4))]))
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--library", default=r"D:\GameDev\Sound")
    ap.add_argument("--out", default=os.path.join(ROOT, "Builds", "Checks", "sounds.html"))
    a = ap.parse_args()

    def url(rel):
        return "file:///" + os.path.join(a.library, rel).replace("\\", "/").replace(" ", "%20").replace("&", "%26")

    n = 0
    parts = ["<!doctype html><meta charset='utf-8'><title>Five Bells: sounds by ear</title>",
             "<style>body{font:16px system-ui;background:#10121c;color:#eceef4;max-width:900px;margin:24px auto;padding:0 16px}"
             "h2{color:#ffd966;margin:28px 0 6px}h3{color:#96a0b8;font-size:14px;margin:14px 0 4px;font-weight:600}"
             ".r{display:flex;align-items:center;gap:10px;padding:3px 0}.n{width:38px;color:#ffd966;text-align:right}"
             ".f{flex:1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.d{color:#96a0b8;width:54px}"
             "button{font:15px system-ui;padding:5px 14px;border-radius:6px;border:1px solid #4a5273;background:#232842;color:#eceef4;cursor:pointer}"
             "button:hover{background:#2e3558}.now{background:#1a2a22;border-radius:6px;padding:2px 8px}</style>",
             "<h1>Sounds by ear</h1><p>Press a row to hear it. Answer with the numbers, e.g. <b>Click: 14, 22</b>. "
             "Rows marked <b>in the game</b> are what plays today.</p>",
             "<script>let a;function p(u){if(a)a.pause();a=new Audio(u);a.play()}</script>"]

    def row(rel, now=False):
        nonlocal n
        n += 1
        full = os.path.join(a.library, rel)
        d = seconds(full)
        parts.append(f"<div class='r{' now' if now else ''}'><span class='n'>{n}</span><button onclick=\"p('{url(rel)}')\">play</button>"
                     f"<span class='d'>{d:.2f}s</span><span class='f'>{html.escape(os.path.basename(rel))}{' &nbsp; <b>in the game</b>' if now else ''}</span></div>")

    for sid, files in picks():
        parts.append(f"<h2>{sid}</h2>")
        for f in files:
            row(f, True)
        for folder, flt, lo, hi in CANDIDATES.get(sid, []):
            found = []
            for f in sorted(glob.glob(os.path.join(a.library, folder, "*.wav"))):
                rel = os.path.relpath(f, a.library).replace("\\", "/")
                if rel in files or (flt and flt.lower() not in os.path.basename(f).lower()):
                    continue
                if lo <= seconds(f) <= hi:
                    found.append(rel)
            if not found:
                continue
            parts.append(f"<h3>Candidates: {html.escape(folder.split('/')[-1])}</h3>")
            for rel in found[:MAX_PER_FOLDER]:
                row(rel)
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    open(a.out, "w", encoding="utf-8").write("\n".join(parts))
    print(a.out, n, "rows")


if __name__ == "__main__":
    main()
