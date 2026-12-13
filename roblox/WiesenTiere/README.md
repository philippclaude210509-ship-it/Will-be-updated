# Tiere für Polar Sweep (Welt 1 bis 4)

Sechzehn Tiere, Block für Block nach deinen Vorlagen (`vorlagen/`) nachgebaut:

- **Welt 1:** Wiesen-Schaf, Wiesen-Hase, Wiesen-Biene, Wiesen-Frosch
- **Welt 2:** Moos-Fuchs, Pilz-Dachs, Rinden-Hirsch, Wald-Eule
- **Welt 3:** Quarz-Schildkröte, Saphir-Otter, Kiesel-Krabbe, Prisma-Reiher
- **Welt 4 (Wüste):** Sand Scorpion, Cactus Armadillo, Dune Jackal, Sun Falcon

Jedes Tier besteht aus einzelnen Klötzchen. Die Farben jedes Klötzchens stammen direkt aus der Vorder-, Seiten- bzw. Rückansicht der Vorlage, mit 2 × 2 Farbfeldern pro Blockseite. Augen und Augenlichter sind als ganze Pixel gesetzt.

![Vergleich Welt 1](vorschau/Alle_Vergleich.png)

![Vergleich Welt 2](vorschau/Welt2_Vergleich.png)

![Vergleich Welt 3](vorschau/Welt3_Vergleich.png)

![Vergleich Wüste](vorschau/Wueste_Vergleich.png)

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
| Quarz-Schildkröte | 17970 + Kristalle | 528 | 7,9 × 7,75 × 12 |
| Saphir-Otter | 8642 + Kristalle | 786 | 4,75 × 7,6 × 15,5 |
| Kiesel-Krabbe | 4478 + Beine, Kristalle | 1622 | 9,9 × 5,9 × 6,4 |
| Prisma-Reiher | 5291 + Federn, Schnabel | 758 | 3,75 × 13,7 × 11,5 |
| Sand Scorpion | 2534 + Beine, Schwanz | 572 | 8,15 × 7,9 × 10,2 |
| Cactus Armadillo | 9503 + Stacheln | 1258 | 6,55 × 6,75 × 11 |
| Dune Jackal | 5528 | 364 | 3,5 × 9,25 × 12,75 |
| Sun Falcon | 7328 + Schwanzfedern | 758 | 5,75 × 8,85 × 9,7 |

**Hinweise zu Welt 2:**
- Der Fuchs sitzt in deiner Vorderansicht, steht aber in der Seiten- und Schrägansicht. Ich habe ihn stehend gebaut. Gesicht und Brust stammen aus der Vorderansicht.
- Die Geweihäste des Hirsches und die Schwanzfedern der Eule sind schräge Balken statt Treppenstufen, so wie in den Vorlagen.
- Die Eule sitzt auf ihrem Ast. Der Ast gehört zum Modell.

**Hinweise zu Welt 3:**
- Die Krabbe ist in deinen Vorlagen schräg von oben fotografiert. Ihre Form ist deshalb nach Maß gebaut: ein runder, gestufter Panzer mit Rillen, Augen auf Stielen, Mund und Bauchplatte mit zwei Zähnen, Scheren mit Zange und acht aufgefächerte Beine. Farben und Gesicht sind als feste Farben gesetzt. `vorschau/KieselKrabbe_Vergleich_von_oben.png` zeigt sie aus demselben Blickwinkel wie deine Vorlage.
- Kristalle, Beine der Krabbe, Barthaare des Otters sowie Federkrone, Schnabel und Federstäbe des Reihers sind schräge Balken.
- Der Otter steht in der Seitenansicht lang gestreckt. Die Rückansicht der Vorlage ist schräg von oben, deshalb ist sein Rücken einfarbig.

**Hinweise zur Wüste (Welt 4):**
- Die Dateinamen behalten die englischen Namen aus deinen Vorlagen (`SandScorpion.fbx`, `CactusArmadillo.fbx`, `DuneJackal.fbx`, `SunFalcon.fbx`).
- Der Skorpion ist wie die Krabbe schräg von oben fotografiert und deshalb nach Maß gebaut: Kopf mit goldenen Augen und Zangen, drei Rückenplatten, Scheren, acht aufgefächerte Beine und ein gegliederter Schwanz mit goldenem Stachel. `vorschau/SandScorpion_Vergleich_von_oben.png` zeigt ihn aus dem Blickwinkel der Vorlage.
- Die Stacheln des Gürteltiers und die Schwanzfedern des Falken sind schräge Balken. Der Falke steht auf seinem Sandstein-Sockel, der Sockel gehört zum Modell.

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
