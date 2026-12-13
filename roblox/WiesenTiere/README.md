# Tiere für Polar Sweep (Welt 1 bis 4)

Sechzehn Tiere, Block für Block nach deinen Vorlagen (`vorlagen/`) nachgebaut:

- **Welt 1:** Wiesen-Schaf, Wiesen-Hase, Wiesen-Biene, Wiesen-Frosch
- **Welt 2:** Moos-Fuchs, Pilz-Dachs, Rinden-Hirsch, Wald-Eule
- **Welt 3:** Quarz-Schildkröte, Saphir-Otter, Kiesel-Krabbe, Prisma-Reiher
- **Welt 4 (Wüste):** Sand Scorpion, Cactus Armadillo, Dune Jackal, Sun Falcon

Jedes Tier besteht aus einzelnen Klötzchen und ist in **bewegliche Teile** zerlegt (Körper, Kopf, Maul/Schnabel, Beine, Flügel, Ohren, Schwanz, Scheren …). Mit den Scripts in `roblox_scripts/` laufen, schnuppern, fliegen, landen, flattern und zappeln die Tiere in deinem Spiel. Die Farben jedes Klötzchens stammen direkt aus der Vorder-, Seiten- bzw. Rückansicht der Vorlage, mit 2 × 2 Farbfeldern pro Blockseite. Augen und Augenlichter sind als ganze Pixel gesetzt.

![Vergleich Welt 1](vorschau/Alle_Vergleich.png)

![Vergleich Welt 2](vorschau/Welt2_Vergleich.png)

![Vergleich Welt 3](vorschau/Welt3_Vergleich.png)

![Vergleich Wüste](vorschau/Wueste_Vergleich.png)

In jedem Paar zeigt die obere Reihe deine Vorlage und die untere Reihe das 3D-Modell.

So bewegen sich die Teile (Laufen, Schnuppern, Fliegen/Flattern):

![Bewegung](vorschau/Alle_Bewegung.png)

## Welche Datei nehme ich?

Alles liegt im Ordner `export/`.

| Datei | Wofür |
|---|---|
| `WiesenSchaf.fbx` (usw.) | **Diese nehmen.** Ein Modell aus mehreren MeshParts (ein Teil je Gelenk), alle mit derselben eingebauten Textur. |
| `WiesenSchaf.glb` | Dasselbe im glTF-Format, falls die FBX-Datei Probleme macht. |
| `WiesenSchaf_Textur.png` | Die Textur, nur als Notlösung (siehe unten). |
| `WaldEule_Ast.fbx`, `SunFalcon_Sockel.fbx` | Ast und Sandstein-Sockel aus den Vorlagen als eigene Deko, z. B. für die Base. Sie sind nicht mehr am Tier festgewachsen, damit Eule und Falke laufen und fliegen können. |

| Tier | Art | Bewegliche Teile | Dreiecke | Größe in Studs (B × H × L) |
|---|---|---|---|---|
| Schaf | Vierbeiner | Kopf, Maul, 2 Ohren, 4 Beine, Schwanz | 320 | 3,5 × 5,25 × 5,5 |
| Hase | Hüpfer | Kopf, Maul, 2 Ohren, 4 Beine, Schwanz | 316 | 3,5 × 6,5 × 5,75 |
| Biene | Insekt (fliegt immer) | Kopf, 2 Flügel, 2 Fühler, 6 Beine, Stachel | 172 | 3,65 × 3,4 × 4,5 |
| Frosch | Hüpfer | Kopf, Maul, 4 Beine | 380 | 6,25 × 5 × 5 |
| Moos-Fuchs | Vierbeiner | Kopf, Maul, 2 Ohren, 4 Beine, Schwanz in 2 Gliedern | 574 | 4 × 6,75 × 9,5 |
| Pilz-Dachs | Vierbeiner | Kopf, Maul, 2 Ohren, 4 Beine, Schwanz | 566 | 6,25 × 6,25 × 10,75 |
| Rinden-Hirsch | Vierbeiner | Kopf mit Geweih, Maul, 2 Ohren, 4 Beine, Schwanz | 580 | 5,5 × 9,7 × 7,75 |
| Wald-Eule | Vogel | Kopf, Schnabel, 2 Flügel, 2 Beine, Schwanz | 600 | 5,6 × 7,3 × 6,1 |
| Quarz-Schildkröte | Vierbeiner | Kopf, Maul, 4 Beine, Schwanz | 658 | 7,9 × 7,75 × 12 |
| Saphir-Otter | Vierbeiner | Kopf, Maul, 2 Ohren, 4 Beine, Schwanz in 2 Gliedern | 794 | 4,75 × 7,6 × 15,5 |
| Kiesel-Krabbe | Achtbeiner (läuft seitwärts) | 2 Augen, 2 Scheren, 8 Beine | 1608 | 9,9 × 5,9 × 6,4 |
| Prisma-Reiher | Vogel | Hals, Kopf, Unterschnabel, 2 Flügel, 2 Beine | 940 | 3,75 × 13,7 × 11,5 |
| Dune Jackal | Vierbeiner | Kopf, Maul, 2 Ohren, 4 Beine, Schwanz in 2 Gliedern | 400 | 3,5 × 9,25 × 12,75 |
| Cactus Armadillo | Vierbeiner | Kopf, Maul, 2 Ohren, 4 Beine, Schwanz | 1286 | 6,55 × 6,75 × 11 |
| Sun Falcon | Vogel | Kopf, Schnabel, 2 Flügel, 2 Beine, Schwanzfächer | 814 | 5,75 × 8,1 × 9,7 |
| Sand Scorpion | Achtbeiner | 2 Scheren, 8 Beine, Schwanz in 5 Gliedern, Stachel | 572 | 8,15 × 7,9 × 10,2 |

**Hinweise zu Welt 2:**
- Der Fuchs sitzt in deiner Vorderansicht, steht aber in der Seiten- und Schrägansicht. Ich habe ihn stehend gebaut. Gesicht und Brust stammen aus der Vorderansicht.
- Die Geweihäste des Hirsches und die Schwanzfedern der Eule sind schräge Balken statt Treppenstufen, so wie in den Vorlagen.
- Die Eule steht jetzt auf ihren Füßen, die Krallen zeigen nach vorne. Den Ast gibt es als eigene Datei.

**Hinweise zu Welt 3:**
- Die Krabbe ist in deinen Vorlagen schräg von oben fotografiert. Ihre Form ist deshalb nach Maß gebaut. `vorschau/KieselKrabbe_Vergleich_von_oben.png` zeigt sie aus demselben Blickwinkel wie deine Vorlage.
- Kristalle, Beine der Krabbe, Barthaare des Otters sowie Federkrone, Schnabel und Federstäbe des Reihers sind schräge Balken.
- Der Otter steht in der Seitenansicht lang gestreckt. Die Rückansicht der Vorlage ist schräg von oben, deshalb ist sein Rücken einfarbig.

**Hinweise zur Wüste (Welt 4):**
- Die Dateinamen behalten die englischen Namen aus deinen Vorlagen.
- Der Skorpion ist wie die Krabbe schräg von oben fotografiert und deshalb nach Maß gebaut. `vorschau/SandScorpion_Vergleich_von_oben.png` zeigt ihn aus dem Blickwinkel der Vorlage.
- Der Falke steht jetzt auf seinen Krallen. Den Sandstein-Sockel gibt es als eigene Datei.

Gleich gefärbte, aneinanderliegende Flächen sind zusammengefasst. Deshalb hat jedes Tier nur wenige Hundert Dreiecke und läuft auch auf dem Handy flüssig.

## Vom Handy auf den PC

1. Öffne am PC github.com und dein Repository **will-be-updated**.
2. Stell oben den Branch auf `claude/modest-fermi-okwdmx`.
3. Lade **`WiesenTiere_fuer_Studio.zip`** herunter (Download ⤓) und entpacke die Datei.

## In Roblox Studio einbauen (mit Bewegung)

### 1. Modelle importieren

1. **Home → Import 3D**, `export/WiesenSchaf.fbx` wählen.
2. In den Import-Einstellungen **nichts zu einem Mesh zusammenfassen** (falls es eine Option wie „Merge Meshes“ gibt: aus). Das Modell muss danach aus mehreren Teilen bestehen: `Koerper`, `Kopf`, `BeinVR` usw.
3. **Import** klicken.
4. Das Modell muss genau so heißen wie die Datei (`WiesenSchaf`, `MoosFuchs`, `SunFalcon` …). Den Namen bei Bedarf ändern.
5. Im **ServerStorage** einen Ordner **`TierModelle`** anlegen und das Modell hineinziehen.
6. Für jedes Tier wiederholen. Die Größe der Modelle nicht ändern: die Scripts rechnen mit der Originalgröße und passen sich nur an, wenn das ganze Modell gleichmäßig skaliert ist.

### 2. Scripts einfügen

Die Scripts liegen im Ordner `roblox_scripts/`. Lege jeweils das passende Objekt an und kopiere den Inhalt der Datei hinein:

| Wo in Studio | Objekt | Inhalt aus |
|---|---|---|
| ReplicatedStorage → Ordner **`PolarTiere`** | ModuleScript **`TierDaten`** | `roblox_scripts/PolarTiere/TierDaten.lua` |
| ReplicatedStorage → Ordner **`PolarTiere`** | ModuleScript **`TierRig`** | `roblox_scripts/PolarTiere/TierRig.lua` |
| ServerScriptService | ModuleScript **`TierSteuerung`** | `roblox_scripts/TierSteuerung.lua` |
| StarterPlayer → StarterPlayerScripts | LocalScript **`TierAnimation`** | `roblox_scripts/TierAnimation.client.lua` |
| ServerScriptService (nur zum Testen) | Script **`TierBeispiel`** | `roblox_scripts/TierBeispiel.server.lua` |

### 3. Testen

Auf **Play** drücken. Das Beispiel-Script legt einen gelben Köder 40 Studs vor den Spawn:
1. Schaf, Eule, Krabbe, Biene, Fuchs und Falke erscheinen rundherum und werden angelockt. Vögel fliegen hin und landen, die Biene schwebt, die anderen laufen. Am Köder schnuppern sie.
2. Nach 15 Sekunden werden sie „gefangen“ und zappeln.
3. Danach kommen sie in die Base (grüne Fläche) und laufen dort herum, schnuppern und flattern.

### 4. In deinem Spiel benutzen

```lua
local TierSteuerung = require(game.ServerScriptService.TierSteuerung)

-- Tier erscheinen lassen und anlocken
local tier = TierSteuerung.erschaffen("MoosFuchs", Vector3.new(50, 0, 0))
tier:anlocken(koederTeil)          -- läuft hin (Vögel fliegen und landen) und schnuppert

-- Dein Netz trifft ein Teil:
local getroffen = TierSteuerung.vonTeil(trefferTeil)
if getroffen then
	getroffen:fangen()             -- zappelt im Netz
	task.wait(1)
	getroffen:inBase(workspace.TierBase)   -- läuft in der Base herum
end
```

Weitere Befehle (sie warten, bis das Tier fertig ist):

| Befehl | Was passiert |
|---|---|
| `tier:laufeZu(position, schnell)` | hinlaufen (`schnell = true`: rennen) |
| `tier:fliegeZu(position)` | Vögel: abheben, fliegen, landen. Andere Tiere laufen. |
| `tier:schnuppern(sekunden)` | Kopf runter und schnuppern (Vögel picken, Krabben zwicken) |
| `tier:flattern(sekunden)` | Vögel schlagen mit den Flügeln, andere hüpfen vor Freude |
| `tier:stehen(sekunden)` | stehen, umschauen, mit dem Schwanz wedeln |
| `tier:herumlaufen(fläche)` | endlos herumlaufen, schnuppern und flattern auf einem Teil |
| `tier:teleport(position)` / `tier:stopp()` / `tier:zerstoeren()` | |

Die Tiere laufen über den Boden (Höhe per Raycast) und gehen durch Spieler hindurch (keine Kollision). Die Bewegungen werden bei jedem Spieler selbst berechnet. Das ruckelt nicht und belastet den Server kaum.

**Wenn etwas nicht stimmt:**
- **Ausgabe „Teil 'Koerper' fehlt“:** Das Modell wurde zu einem einzigen Mesh zusammengefasst. Neu importieren, ohne zusammenzufassen.
- **Ausgabe „… wurde das Modell gedreht importiert?“:** Die Teile sind nach dem Import anders gedreht. Bitte melden, dann passe ich die Exporte an.
- **Das Tier ist grau:** Lade die passende `_Textur.png` hoch und trag ihre ID bei jedem MeshPart unter `TextureID` ein.

## Modelle ändern

- `blender/voxdefs.py`: Die Tiere als Blöcke, mit Teilen (`m.part`, `m.assign`) und Gelenkpunkten (`m.joint`).
- `blender/voxmodel.py`: Klötzchen-Gitter und die Farbübernahme aus den Vorlagen.
- `blender/build_vox.py`: Export (FBX, GLB, ein Mesh je Teil), Vergleichs- und Bewegungsbilder.
- `blender/make_tierdaten.py`: schreibt `roblox_scripts/PolarTiere/TierDaten.lua` (Gelenkpunkte für Roblox).

So baust du neu:

```
pip install bpy pillow numpy
python3 blender/build_vox.py export --compare
python3 blender/make_tierdaten.py export
```
