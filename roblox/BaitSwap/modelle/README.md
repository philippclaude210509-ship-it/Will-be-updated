# Bait & Swap · fertige 3D-Modelle

Klötzchen-Modelle, Block für Block nach den Vorlagen gebaut. Die Quelle ist `roblox/WiesenTiere/blender`. Die Farben jedes Klötzchens stammen aus Vorder-, Seiten- und Rückansicht der Vorlage.

| Ordner | Tiere |
|---|---|
| `welt1/` · Wiese | Wiesen-Schaf, Wiesen-Hase, Wiesen-Biene, Wiesen-Frosch |
| `welt2/` · Wald | Moos-Fuchs, Pilz-Dachs, Rinden-Hirsch, Wald-Eule |
| `welt3/` · Kristall-Bach | Quarz-Schildkröte, Saphir-Otter, Kiesel-Krabbe, Prisma-Reiher |
| `welt4/` · Dünen-Canyon | SandScorpion, CactusArmadillo, DuneJackal, SunFalcon |
| `welt5/` · Schattensumpf | MireNewt, WispToad, ShadowAlligator, SwampBasilisk |
| `welt6/` · Lavaschlucht | EmberSalamander, AshScorpion, MagmaGolem, EmberPhoenixChick |
| `welt7/` · Frostgipfel | IcePenguin, SnowLeopard, GlacierMammoth, PolarWyvern |
| `welt8/` · Uhrwerk-Ruinen | GearOwl, BrassAutomatonStag, SpringLynx, ClockworkGriffin |
| `welt9/` · Leerenriss | RiftShadowWolf, AetherManticore, StarChimera, GalaxyColossus (nach den Skizzen, siehe unten) |
| `welt10/` · Kern-Heiligtum | SanctumWarden, VoidSerpent, AstralLeviathan, OmegaTitan |
| `atelier/` | 3D-Ansicht (`index.html`) mit eigener Bühne je Welt, Varianten, Animationen (Idle, Bewegung, Spezial) und Farb-Config. Daneben liegen die Modelle als glTF (`.json`). |

**Import in Roblox Studio:** die `.glb`-Datei mit dem 3D-Importer laden. Jedes Gelenk ist ein eigenes MeshPart mit derselben Pixel-Textur:
- Koerper, Kopf, Maul
- OhrR/L, BeinVR/VL/HR/HL, Schwanz
- Vögel: FluegelR/L, Schnabel
- Krabbe: SchereR/L, AugeR/L, Bein1R–4L
- Reiher: Hals
- Skorpione: SchereR/L, Bein1R–4L, Schwanz, Schwanz2 … Stachel
- Mammut: Ruessel, Ruessel2 · Wyvern/Schlange: Hals, HornR/L
- Golem/Titan/Koloss: ArmR/L (Koloss mit HandR/L), BeinR/L
- Uhrwerk-Tiere: Schluessel (Aufzieh-Schlüssel) · Hirsch: GeweihR/L
- Leviathan: FlosseR/L, BauchflosseR/L · Irrlicht-Kröte: Flamme

**Welt 9:** Für diese Welt gibt es keine Vorlagen. Die vier Modelle entstehen mit `skizze_export.py` aus den Skizzen in `../kreaturen/zone09_void.py`: `python3 skizze_export.py zone09_void welt9 atelier`. Ihre Gelenke sind schon als Baum verschachtelt.

**Drehpunkte:** `pivot_fix.py` hat in den Kopien hier bei 17 Modellen der Welten 5–8 und 10 Drehpunkte, die seitlich neben der Mitte lagen, auf die Mittelachse gesetzt (Kopf, Maul, Schwanz). Sonst würde der Kopf beim Drehen eiern. Die Quelldateien in `roblox/WiesenTiere/export` sind unverändert. Beim Sand-Skorpion sind die Beinnamen L/R getauscht, damit R wie bei allen anderen auf der rechten Seite liegt.

1 Block entspricht 0,25 Studs. Die Modelle schauen nach −Z.
