# Frost-Leviathan für Polar Sweep (Welt 2)

Ein Event auf der Scholle: Eine riesige Eis-Seeschlange schwimmt unter dem klaren Eis, bricht dreimal durch, hinterlässt Frost-Kristalle (Coins, 💎, Lucky Spin) und taucht wieder ab.

## Ablauf eines Events (ca. 35–40 Sekunden)

1. **Warnung:** „⚠ THE LEVIATHAN AWAKENS ⚠“, der Himmel wird dunkler, die Kamera bebt.
2. **Unter dem Eis:** Er zieht leuchtend unter der Scholle vorbei.
3. **Durchbruch (3×):**
   - Er schießt mit offenem Maul aus dem Eis.
   - Dabei fliegen Wasserfontänen, Eisbrocken und eine Schockwelle.
   - Spieler in der Nähe werden weggeschleudert.
4. **Kristalle:** Um jedes Loch landen 6 Kristalle, die man einsammelt.
5. **Ende:** Er taucht ab, und der Himmel wird wieder normal.

## Installation (Weg 1: eine einzige Datei)

1. Öffne deinen Welt-2-Place in Roblox Studio.
2. Öffne die Befehlsleiste über **View → Command Bar**.
3. Kopiere den **gesamten** Inhalt von `Installer.luau`, füge ihn ein und drück Enter.
4. **Gebiet festlegen:**
   - Lege einen Part über die ganze Scholle und nenne ihn `LeviathanArea`.
   - Einstellungen: `Anchored = true`, `Transparency = 1`, `CanCollide = false`, `CanTouch = false`, `CanQuery = false`.
   - Die **Oberseite** des Parts muss genau auf Höhe der Eisoberfläche liegen.
5. **Schutzzonen (empfohlen):**
   - Gib Hütte, Garage, Sell Dock usw. im Tag-Editor den Tag `LeviathanSafe`.
   - Dort bricht er dann nicht durch.
6. Drück **Play**. In Studio kommt er nach etwa 6 Sekunden und danach immer wieder (Testmodus).

**Weg 2 (Rojo):** `default.project.json` liegt bei.

**Weg 3 (von Hand):**
- In ReplicatedStorage einen Ordner `Leviathan` anlegen, darin drei ModuleScripts: `Config`, `Path`, `Body`.
- Script `LeviathanServer` in ServerScriptService.
- LocalScript `LeviathanClient` in StarterPlayer → StarterPlayerScripts.
- Den Inhalt jeweils aus der gleichnamigen Datei kopieren.

## An dein Spiel anschließen (wichtig)

In `Config` gibt es zwei Stellen, die nur du ausfüllen kannst, weil ich dein Eis- und Datensystem nicht kenne:

- **`Config.OnIceBreak(position, radius)`:** Hier rufst du dein Eis-System auf. Dann bricht das Eis wirklich und zählt zu „Ice broken %“.
- **`Config.GiveReward(player, kind, amount)`:**
  - Standardmäßig erhöht es `leaderstats.Coins`, `leaderstats.Diamonds` bzw. `leaderstats.Spins`, falls es die gibt.
  - Ersetze das durch dein Datensystem, sonst bleibt die Belohnung nicht gespeichert.

Statt `Config` zu ändern, kannst du dich auch aus deinen eigenen Server-Skripten verbinden:

```lua
local ServerStorage = game:GetService("ServerStorage")
ServerStorage:WaitForChild("LeviathanIceBreak").Event:Connect(function(position, radius) ... end)
ServerStorage:WaitForChild("LeviathanReward").Event:Connect(function(player, kind, amount) ... end)
ServerStorage:WaitForChild("StartLeviathan"):Fire() -- startet ihn sofort (z. B. Admin-Befehl)
```

**Achtung:** Wenn du `LeviathanReward` benutzt, leere `GiveReward` in der Config. Sonst gibt es die Belohnung doppelt.

## Sounds

Die Sounds sind leer, weil ich keine Sound-IDs prüfen kann.

1. Such in Studio unter **Toolbox → Audio** passende Sounds: Grollen, Brüllen, Platschen, Einsammeln.
2. Trag die IDs in `Config.Sounds` ein, z. B. `"rbxassetid://123456"`.

## Häufige Einstellungen

| Was | Wo in Config |
|---|---|
| Größer oder kleiner | `Scale` (1.5 = riesig) |
| Wie oft er kommt | `Interval`, `FirstEventDelay` |
| Wie oft er durchbricht | `Breaches` |
| Belohnungen und Wahrscheinlichkeiten | `Rewards` |
| Farben | `Colors` |
| Testmodus aus | `StudioTestMode = false` (gilt ohnehin nur in Studio) |

## Technik

- **Der Server schickt nur einen Plan (Seed + Startzeit).** Daraus berechnen Server und Clients exakt dieselbe Bahn:
  - Jeder Client bewegt den Körper selbst, mit einem `BulkMoveTo` pro Frame.
  - Der Server weiß trotzdem genau, wann und wo das Eis bricht.
  - So entstehen keine Netzwerk-Kosten für ca. 250 bewegte Teile, und es läuft auch auf Handys flüssig.
- **Spieler, die während eines Events joinen,** sehen den Leviathan an der richtigen Stelle.
- **Kristalle:**
  - Der Server entscheidet, wer einen Kristall bekommt (Touched).
  - Clients können nur „Sync“ schicken, einmal pro Spieler.
