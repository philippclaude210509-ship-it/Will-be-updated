# Tiere für Polar Sweep (Welt 1 und Welt 2)

Acht Tiere, Block für Block nach deinen Vorlagen (`vorlagen/`) nachgebaut:

- **Welt 1:** Wiesen-Schaf, Wiesen-Hase, Wiesen-Biene, Wiesen-Frosch
- **Welt 2:** Moos-Fuchs, Pilz-Dachs, Rinden-Hirsch, Wald-Eule

Jedes Tier besteht aus einzelnen Klötzchen. Die Farben jedes Klötzchens stammen direkt aus der Vorder-, Seiten- bzw. Rückansicht der Vorlage, mit 2 × 2 Farbfeldern pro Blockseite. Augen und Augenlichter sind als ganze Pixel gesetzt.

![Vergleich Welt 1](vorschau/Alle_Vergleich.png)

![Vergleich Welt 2](vorschau/Welt2_Vergleich.png)

In jedem Paar zeigt die obere Reihe deine Vorlage und die untere Reihe das 3D-Modell.

## Welche Datei nehme ich?

Alles liegt im Ordner `export/`.

| Datei | Wofür |
|---|---|
| `WiesenSchaf.fbx` (usw.) | **Diese nehmen.** Ein MeshPart mit eingebauter Textur. |
| `WiesenSchaf.glb` | Dasselbe Modell im glTF-Format, falls die FBX-Datei Probleme macht. |
| `WiesenSchaf_Textur.png` | Die Textur, nur als Notlösung (siehe unten). |

| Tier | Klötzchen | Dreiecke | Größe in Studs (B × H × L) |
|---|---|---|---|
| Schaf | 2364 | 308 | 3,5 × 5,25 × 5,5 |
| Hase | 2286 | 314 | 3,5 × 6,5 × 5,75 |
| Biene | 858 + 2 Flügel | 176 | 3,65 × 3,4 × 4,5 |
| Frosch | 3669 | 406 | 6,25 × 5 × 5 |
| Moos-Fuchs | 3602 | 546 | 4 × 6,75 × 9,5 |
| Pilz-Dachs | 8997 | 572 | 6,25 × 6,25 × 10,75 |
| Rinden-Hirsch | 3291 + Geweihäste | 570 | 5,5 × 9,75 × 7,75 |
| Wald-Eule | 5862 + Schwanzfedern | 642 | 5,6 × 7,75 × 6,1 |

**Hinweise zu Welt 2:**
- Der Fuchs sitzt in deiner Vorderansicht, steht aber in der Seiten- und Schrägansicht. Ich habe ihn stehend gebaut. Gesicht und Brust stammen aus der Vorderansicht.
- Die Geweihäste des Hirsches und die Schwanzfedern der Eule sind schräge Balken statt Treppenstufen, so wie in den Vorlagen.
- Die Eule sitzt auf ihrem Ast. Der Ast gehört zum Modell.

Gleich gefärbte, aneinanderliegende Flächen sind zusammengefasst. Deshalb hat jedes Tier nur wenige Hundert Dreiecke und läuft auch auf dem Handy flüssig.

## Vom Handy auf den PC

1. Öffne am PC github.com und dein Repository **will-be-updated**.
2. Stell oben den Branch auf `claude/modest-fermi-okwdmx`.
3. Lade **`WiesenTiere_fuer_Studio.zip`** herunter (Download ⤓) und entpacke die Datei.

## In Roblox Studio einbauen

1. Wähle **Home → Import 3D** und dann `export/WiesenSchaf.fbx`.
2. Klick auf **Import**.
3. Setz beim MeshPart `Anchored = true`, wenn das Tier stehen bleiben soll.
4. Wiederhol das für die anderen Tiere.
5. Die Größe änderst du mit dem Scale-Werkzeug oder im Script mit `Model:ScaleTo(…)`.

Die Tiere schauen nach vorne (LookVector). Der Drehpunkt liegt unten in der Mitte.

**Wenn etwas nicht stimmt:**
- **Das Tier schaut rückwärts:** Dreh es um 180°.
- **Das Tier ist grau:** Lade die passende `_Textur.png` hoch und trag ihre ID beim MeshPart unter `TextureID` ein.

## Modelle ändern

- `blender/voxdefs.py`: Die Tiere als Blöcke. Dazu gehören je Tier das Rastermaß der Vorlage und die Lage der Ansichten.
- `blender/voxmodel.py`: Klötzchen-Gitter und die Farbübernahme aus den Vorlagen.
- `blender/build_vox.py`: Export (FBX, GLB) und Vergleichsbilder.

So baust du neu:

```
pip install bpy pillow numpy
python3 blender/build_vox.py export --compare
```
