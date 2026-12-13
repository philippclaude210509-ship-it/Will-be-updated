# Wiesen-Tiere für Polar Sweep (Welt 1)

Vier Tiere, Block für Block nach deinen Vorlagen (`vorlagen/`) nachgebaut:

- Wiesen-Schaf
- Wiesen-Hase
- Wiesen-Biene
- Wiesen-Frosch

Jedes Tier besteht aus einzelnen Klötzchen. Die Farben jedes Klötzchens stammen direkt aus der Vorder-, Seiten- bzw. Rückansicht der Vorlage, mit 2 × 2 Farbfeldern pro Blockseite. Augen und Augenlichter sind als ganze Pixel gesetzt.

![Vergleich](vorschau/Alle_Vergleich.png)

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
