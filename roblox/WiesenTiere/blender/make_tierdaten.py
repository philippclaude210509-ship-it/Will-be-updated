"""
Schreibt roblox_scripts/PolarTiere/TierDaten.lua aus den Gelenk-Tabellen, die build_vox.py
in <ausgabe>/_rig/*.json ablegt.

Aufruf:  python3 make_tierdaten.py <ausgabe-ordner>
"""

import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "roblox_scripts", "PolarTiere", "TierDaten.lua")

# Zusätzliche Einstellungen je Tier (Studs pro Sekunde beim normalen Laufen)
EXTRA = {
    "WiesenSchaf": dict(tempo=6), "WiesenHase": dict(tempo=9), "WiesenBiene": dict(tempo=7),
    "WiesenFrosch": dict(tempo=6), "MoosFuchs": dict(tempo=9), "PilzDachs": dict(tempo=6),
    "RindenHirsch": dict(tempo=9), "WaldEule": dict(tempo=4), "QuarzSchildkroete": dict(tempo=3),
    "SaphirOtter": dict(tempo=7), "KieselKrabbe": dict(tempo=5, seitwaerts=True), "PrismaReiher": dict(tempo=5),
    "DuneJackal": dict(tempo=10), "CactusArmadillo": dict(tempo=6), "SunFalcon": dict(tempo=4),
    "SandScorpion": dict(tempo=6),
    # Sumpf
    "MireNewt": dict(tempo=5), "WispToad": dict(tempo=6), "ShadowAlligator": dict(tempo=5), "SwampBasilisk": dict(tempo=8),
    # Vulkan
    "EmberSalamander": dict(tempo=6), "AshScorpion": dict(tempo=6), "MagmaGolem": dict(tempo=4), "EmberPhoenixChick": dict(tempo=4),
    # Eis
    "IcePenguin": dict(tempo=4), "SnowLeopard": dict(tempo=10), "GlacierMammoth": dict(tempo=4), "PolarWyvern": dict(tempo=6),
    # Uhrwerk
    "GearOwl": dict(tempo=4), "BrassAutomatonStag": dict(tempo=8), "SpringLynx": dict(tempo=9), "ClockworkGriffin": dict(tempo=7),
    # Heiligtum / Leere
    "SanctumWarden": dict(tempo=7), "VoidSerpent": dict(tempo=6), "OmegaTitan": dict(tempo=4), "AstralLeviathan": dict(tempo=5),
}
REIHENFOLGE = list(EXTRA)


def v(p):
    return "V(%s, %s, %s)" % tuple(("%.4f" % x).rstrip("0").rstrip(".") or "0" for x in p)


def main():
    rigs = {}
    for p in glob.glob(os.path.join(sys.argv[1], "_rig", "*.json")):
        with open(p) as fh:
            r = json.load(fh)
        rigs[r["name"]] = r
    alt = {}
    if os.path.exists(OUT):  # vorhandene Tiere behalten, wenn nur einzelne neu gebaut wurden
        with open(OUT) as fh:
            name, block = None, []
            for ln in fh.read().split("\n"):
                if name is None and ln.startswith("\t") and not ln.startswith("\t\t") and ln.endswith(" = {"):
                    name, block = ln.strip()[:-4], [ln]
                elif name is not None:
                    block.append(ln)
                    if ln == "\t},":
                        alt[name], name = block, None
    lines = ["-- Gelenk-Tabelle der Polar-Sweep-Tiere.",
             "-- Automatisch erzeugt von blender/make_tierdaten.py: bitte nicht von Hand ändern.",
             "-- Maße in Studs, Ursprung = Mitte unten des Tiers, vorne = -Z, oben = +Y.",
             "-- typ: vierbeiner | zweibeiner | huepfer | vogel | insekt | achtbeiner | schlange | fisch",
             "-- fliegt: kann abheben und landen (Vögel, Greif, Wächter; nicht der Pinguin)",
             "", "local V = Vector3.new", "", "return {"]
    for name in REIHENFOLGE:
        if name not in rigs:
            lines += alt.get(name, [])
            continue
        r, ex = rigs[name], EXTRA.get(name, {})
        lines.append(f"\t{name} = {{")
        lines.append(f'\t\ttyp = "{r["typ"]}",')
        lines.append(f'\t\ttempo = {ex.get("tempo", 6)},')
        if "fliegt" in r:
            lines.append(f'\t\tfliegt = {"true" if r["fliegt"] else "false"},')
        if ex.get("seitwaerts"):
            lines.append("\t\tseitwaerts = true,")
        lines.append("\t\tteile = {")
        for t in r["teile"]:
            lines.append(f'\t\t\t{{ name = "{t["name"]}", eltern = "{t["eltern"]}", gelenk = {v(t["gelenk"])}, '
                         f'mitte = {v(t["mitte"])}, groesse = {v(t["groesse"])}, phase = {t["phase"]:g} }},')
        lines.append("\t\t},")
        lines.append("\t},")
    lines.append("}")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as fh:
        fh.write("\n".join(lines) + "\n")
    print(f"TierDaten.lua: {len([n for n in REIHENFOLGE if n in rigs or n in alt])} Tiere "
          f"({len([n for n in REIHENFOLGE if n in rigs])} neu erzeugt)")


if __name__ == "__main__":
    main()
