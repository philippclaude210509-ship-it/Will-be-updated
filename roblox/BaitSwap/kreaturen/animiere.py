"""Rendert Animations-GIFs: python3 animiere.py [zonennummer ...] [--nur Name]
Ausgabe: ../skizzen/<Zone>/animation/<Name>.gif und 00_Zone_Animation.gif"""
import importlib
import os
import sys
import time
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image  # noqa: E402
from render_alle import ZONEN, OUT  # noqa: E402
from animation import bilder, gif  # noqa: E402
from skizze import BG  # noqa: E402


def arbeit(args):
    mod, i, pfad = args
    m = importlib.import_module(mod)
    k = m.ALLE[i]()
    t = time.time()
    fr = bilder(k)
    gif(fr, pfad)
    print(f"{k.name:24s} {time.time()-t:5.1f}s  {len(fr)} Bilder", flush=True)
    return [f.resize((f.width // 2 * 2 // 2, f.height // 2)) if False else f for f in fr]


def main():
    args = sys.argv[1:]
    nur = None
    if "--nur" in args:
        i = args.index("--nur")
        nur = args[i + 1]
        args = args[:i] + args[i + 2:]
    wahl = {int(a) for a in args} if args else None
    for n, (mod, ordner) in enumerate(ZONEN, 1):
        if wahl and n not in wahl:
            continue
        m = importlib.import_module(mod)
        d = os.path.join(OUT, ordner, "animation")
        os.makedirs(d, exist_ok=True)
        jobs = []
        for i, f in enumerate(m.ALLE):
            name = f().name
            if nur and name != nur:
                continue
            jobs.append((mod, i, os.path.join(d, name.replace(" ", "_") + ".gif")))
        with Pool(min(4, len(jobs))) as pool:
            alle = pool.map(arbeit, jobs)
        if len(alle) > 1:
            sk = 0.62
            klein = [[f.resize((int(f.width * sk), int(f.height * sk)), Image.LANCZOS) for f in fr] for fr in alle]
            W = sum(fr[0].width for fr in klein)
            H = max(fr[0].height for fr in klein)
            zf = []
            for j in range(len(klein[0])):
                c = Image.new("RGB", (W, H), BG)
                x = 0
                for fr in klein:
                    c.paste(fr[j], (x, H - fr[j].height))
                    x += fr[j].width
                zf.append(c)
            gif(zf, os.path.join(d, "00_Zone_Animation.gif"))


if __name__ == "__main__":
    main()
