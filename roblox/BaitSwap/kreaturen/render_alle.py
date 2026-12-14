"""Rendert alle Skizzen: python3 render_alle.py [zonennummer ...] [--nur Name]"""
import importlib
import os
import sys
import time

sys.path.insert(0, os.path.dirname(__file__))
from skizze import blatt, uebersicht  # noqa: E402

ZONEN = [
    ("zone01_wiese", "01_Meadow"),
    ("zone02_wald", "02_Mossy_Forest"),
    ("zone03_bach", "03_Crystal_Creek"),
    ("zone04_wueste", "04_Dune_Canyon"),
    ("zone05_sumpf", "05_Shadow_Swamp"),
    ("zone06_lava", "06_Lava_Gorge"),
    ("zone07_frost", "07_Frost_Peak"),
    ("zone08_uhrwerk", "08_Clockwork_Ruins"),
    ("zone09_void", "09_Void_Rift"),
    ("zone10_sanctum", "10_Core_Sanctum"),
]
OUT = os.path.join(os.path.dirname(__file__), "..", "skizzen")


def main():
    args = sys.argv[1:]
    nur = None
    if "--nur" in args:
        i = args.index("--nur")
        nur = args[i + 1]
        args = args[:i] + args[i + 2:]
    wahl = {int(a) for a in args} if args else None
    alle = []
    for n, (mod, ordner) in enumerate(ZONEN, 1):
        if wahl and n not in wahl:
            continue
        try:
            m = importlib.import_module(mod)
        except ModuleNotFoundError:
            continue
        d = os.path.join(OUT, ordner)
        os.makedirs(d, exist_ok=True)
        ks = []
        for f in m.ALLE:
            k = f()
            if nur and k.name != nur:
                continue
            t = time.time()
            blatt(k, os.path.join(d, k.name.replace(" ", "_") + ".png"))
            print(f"{k.name:24s} {time.time()-t:5.1f}s  {k.hi[0]-k.lo[0]:g}x{k.hi[1]-k.lo[1]:g}x{k.hi[2]-k.lo[2]:g}")
            ks.append(k)
        if ks and not nur:
            uebersicht(ks, os.path.join(d, "00_Zone_Uebersicht.png"), m.ZONE)
            alle += ks
    if not wahl and not nur and alle:
        uebersicht(alle, os.path.join(OUT, "00_Alle_40_Kreaturen.png"), "Bait & Swap – alle Kreaturen", spalten=8, maxw=4000)


if __name__ == "__main__":
    main()
