# Bait & Swap · fertige 3D-Modelle

Klötzchen-Modelle, Block für Block nach den Vorlagen gebaut. Die Quelle ist `roblox/WiesenTiere/blender`. Die Farben jedes Klötzchens stammen aus Vorder-, Seiten- und Rückansicht der Vorlage.

| Ordner | Tiere |
|---|---|
| `welt1/` · Wiese | Wiesen-Schaf, Wiesen-Hase, Wiesen-Biene, Wiesen-Frosch |
| `welt2/` · Wald | Moos-Fuchs, Pilz-Dachs, Rinden-Hirsch, Wald-Eule |
| `welt3/` · Kristall-Bach | Quarz-Schildkröte, Saphir-Otter, Kiesel-Krabbe, Prisma-Reiher |
| `atelier/` | 3D-Ansicht (`index.html`) mit eigener Bühne je Welt, Varianten, Animationen (Idle, Bewegung, Spezial) und Farb-Config. Daneben liegen die Modelle als glTF (`.json`). |

**Import in Roblox Studio:** die `.glb`-Datei mit dem 3D-Importer laden. Jedes Gelenk ist ein eigenes MeshPart mit derselben Pixel-Textur:
- Koerper, Kopf, Maul
- OhrR/L, BeinVR/VL/HR/HL, Schwanz
- Vögel: FluegelR/L, Schnabel
- Krabbe: SchereR/L, AugeR/L, Bein1R–4L
- Reiher: Hals

1 Block entspricht 0,25 Studs. Die Modelle schauen nach −Z.
