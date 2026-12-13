# Wiesen-Tiere für Polar Sweep (Welt 1)

Vier Tiere im Pixel-Block-Stil, nachgebaut nach deinen Vorlagen:

- Wiesen-Schaf
- Wiesen-Hase
- Wiesen-Biene
- Wiesen-Frosch

![Alle Tiere](vorschau/Alle_Wiesen-Tiere.png)

## Welche Datei nehme ich?

Alles liegt im Ordner `export/`.

| Datei | Wofür |
|---|---|
| `WiesenSchaf.fbx` (usw.) | **Für den Anfang diese nehmen.** Ein einziges MeshPart mit eingebauter Textur. Einfach importieren, fertig. |
| `WiesenSchaf.glb` | Dasselbe Modell im glTF-Format. Nimm es, falls die FBX-Datei Probleme macht. |
| `WiesenSchaf_Teile.fbx` | Einzelne Teile, z. B. Kopf, Beine oder Flügel. Für später, wenn du die Tiere animieren willst (Flügel schlagen, Beine laufen). |
| `WiesenSchaf_Textur.png` | Die Pixel-Textur. Nur nötig, falls Studio die Textur nicht automatisch übernimmt. |

Eckdaten:

- Jedes Tier hat nur **130–290 Dreiecke**, das ist auch auf dem Handy kein Problem.
- Die Textur ist 1024 × 1024 groß. Jeder „Pixel“ ist dort 16 × 16 groß, damit die Kanten in Roblox scharf bleiben.

## Vom Handy auf den PC

1. Öffne am PC github.com und dein Repository **will-be-updated**.
2. Stell oben links den Branch auf `claude/modest-fermi-okwdmx`.
3. Klick auf **`WiesenTiere_fuer_Studio.zip`** und dann auf **Download (⤓)**.
4. Entpacke die ZIP-Datei.

## In Roblox Studio einbauen

1. Öffne deinen Place in Studio.
2. Wähle **Home → Import 3D** (oder **File → Import 3D**) und dann `export/WiesenSchaf.fbx`.
3. Lass im Import-Fenster die Standard-Einstellungen und klick auf **Import**. Das Tier erscheint im Workspace.
4. Klick das MeshPart an und setz `Anchored = true`, wenn es stehen bleiben soll.
   - Für ein Pet, das dir folgt, lässt du es aus und steuerst es per Script.
5. Wiederhol das für Hase, Biene und Frosch.

**Größe:**
- Schaf: etwa 3,5 × 3,75 × 5,5 Studs
- Hase: etwa 3 × 5 × 4 Studs
- Biene: etwa 3,5 × 4 × 4 Studs
- Frosch: etwa 4,5 × 3 × 3,25 Studs

Zum Ändern nimmst du das Scale-Werkzeug oder im Script `Model:ScaleTo(…)`.

**Blickrichtung:** Die Tiere schauen nach vorne, also in die LookVector-Richtung des Parts. Der Drehpunkt liegt unten in der Mitte, damit sie direkt auf dem Boden stehen.

**Wenn etwas nicht stimmt:**
- **Das Tier schaut rückwärts:** Dreh es um 180°.
- **Das Tier ist weiß oder grau:** Die Textur wurde nicht übernommen. Lade `WiesenSchaf_Textur.png` hoch (**Asset Manager → Bulk Import**) und trag die Bild-ID beim MeshPart unter `TextureID` ein.
- **Die Textur wird hochgeladen, ist danach aber unscharf:** Das liegt an Roblox. Die 16-fache Vergrößerung hält das klein.

## Modelle ändern

Die Tiere werden komplett per Skript gebaut:

- `blender/animals.py` legt die Klötzchen und die Pixel-Bemalung fest.
- `blender/voxel.py` ist die Bibliothek für Klötzchen und Textur.
- `blender/build.py` exportiert alles und rendert die Vorschaubilder.
- `blender/check.py` sucht nach überlappenden Flächen, die in Roblox flackern würden.

So baust du neu:

```
pip install bpy
python3 blender/check.py
python3 blender/build.py export --render
```
