-- Frost-Leviathan: Einstellungen
-- Alles, was du anpassen willst, steht hier. Die anderen Dateien musst du normalerweise nicht anfassen.

local Config = {}

------------------------------------------------------------------------
-- Gebiet
------------------------------------------------------------------------
-- Ein unsichtbarer, verankerter Part in Workspace, der die Scholle abdeckt.
-- Die OBERSEITE des Parts = Höhe der Eisoberfläche. Breite/Tiefe = Größe der Scholle.
Config.AreaName = "LeviathanArea"

-- Parts mit dem Tag "LeviathanSafe" (Tag-Editor) halten den Leviathan fern
-- (z. B. Hütte, Garage, Sell Dock). Radius = halbe Breite des Parts + dieser Puffer.
Config.SafeZoneTag = "LeviathanSafe"
Config.SafeZonePadding = 20

------------------------------------------------------------------------
-- Wann kommt er?
------------------------------------------------------------------------
Config.FirstEventDelay = { 90, 180 } -- Sekunden nach Serverstart (zufällig dazwischen)
Config.Interval = { 300, 480 } -- Sekunden zwischen zwei Events
Config.MinPlayers = 1

-- Test in Roblox Studio: Er kommt kurz nach Spielstart und danach immer wieder.
-- Gilt NUR in Studio, im echten Spiel zählt der normale Zeitplan oben.
Config.StudioTestMode = true
Config.StudioTestDelay = 6
Config.StudioTestPause = 12

------------------------------------------------------------------------
-- Aussehen und Bewegung
------------------------------------------------------------------------
Config.Scale = 1 -- 1 = ca. 190 Studs lang. 1.5 = riesig.
Config.Segments = 44
Config.SegmentSpacing = 4.2 -- Abstand der Körperteile (wird mit Scale multipliziert)
Config.Speed = 52 -- Studs pro Sekunde
Config.WarningTime = 4.5 -- Sekunden Warnung, bevor er auftaucht

Config.Breaches = 3 -- wie oft er durchs Eis bricht
Config.BreachHeight = 30 -- wie hoch er aus dem Eis springt
Config.BreachLength = 70 -- Abstand zwischen Auftauchen und Eintauchen
Config.UnderIceDepth = 11 -- wie tief er unter dem Eis schwimmt (sichtbar durch klares Eis)

Config.Colors = {
	Body = Color3.fromRGB(24, 44, 118), -- dunkelblauer Körper
	Plate = Color3.fromRGB(224, 238, 255), -- weiße Noppen-Platten, Zähne, Flossen
	Glow = Color3.fromRGB(70, 210, 255), -- Neon: Rückenkristalle, Mähne, Streifen
	Horn = Color3.fromRGB(150, 215, 255), -- Eis-Geweih (Glas)
	Eye = Color3.fromRGB(190, 255, 255),
	Mouth = Color3.fromRGB(60, 200, 255),
	Whisker = Color3.fromRGB(235, 245, 255),
}

-- Nur für die Blender-Meshes (Ordner "Meshes"): Falls der Leviathan nach dem Import
-- gedreht oder verzerrt aussieht, hier korrigieren, z. B. CFrame.Angles(0, math.pi, 0)
-- (umgedreht) oder CFrame.Angles(-math.pi / 2, 0, 0) (liegt auf der Seite).
Config.MeshRotation = CFrame.identity
Config.BloomIntensity = 0.7 -- Leuchten während des Events (0 = aus)
Config.LightEvery = 6 -- jedes n-te Segment leuchtet (weniger = schöner, mehr = schneller auf Handys)

------------------------------------------------------------------------
-- Wirkung auf die Scholle und die Spieler
------------------------------------------------------------------------
Config.IceBreakRadius = 14 -- so viel Eis bricht an jeder Durchbruchstelle
Config.KnockbackRadius = 24 -- Spieler in diesem Umkreis werden weggeschleudert
Config.KnockbackForce = 70
Config.KnockbackUp = 55
Config.ShakeRange = 160 -- bis zu dieser Entfernung wackelt die Kamera

------------------------------------------------------------------------
-- Frost-Kristalle (Belohnungen)
------------------------------------------------------------------------
Config.CrystalsPerBreach = 6
Config.CrystalLifetime = 45
-- Kind = Name, den GiveReward bekommt. Weight = Wahrscheinlichkeit (relativ).
Config.Rewards = {
	{ Kind = "Coins", Amount = 250, Weight = 78, Color = Color3.fromRGB(255, 214, 90), Label = "Coins" },
	{ Kind = "Diamonds", Amount = 5, Weight = 20, Color = Color3.fromRGB(120, 230, 255), Label = "💎" },
	{ Kind = "Spins", Amount = 1, Weight = 2, Color = Color3.fromRGB(255, 110, 200), Label = "Lucky Spin" },
}

------------------------------------------------------------------------
-- Texte (im Spiel auf Englisch, wie der Rest von Polar Sweep)
------------------------------------------------------------------------
Config.WarningText = "THE LEVIATHAN AWAKENS"
Config.WarningSubText = "Grab the frost crystals it leaves behind!"

------------------------------------------------------------------------
-- Sounds: trage hier IDs von Sounds ein, die du in Studio im Creator Store
-- (Toolbox > Audio) gefunden hast, z. B. "rbxassetid://123456". Leer = kein Sound.
------------------------------------------------------------------------
Config.Sounds = {
	Rumble = "",
	Roar = "",
	Splash = "",
	Collect = "",
}

------------------------------------------------------------------------
-- Anschluss an dein Spiel (Server)
------------------------------------------------------------------------

-- Wird aufgerufen, wenn er durchs Eis bricht. Hier dein Eis-System anschließen,
-- damit das Eis dort wirklich kaputtgeht und zum Fortschritt zählt.
-- Alternativ: ServerStorage.LeviathanIceBreak.Event:Connect(function(position, radius) ... end)
Config.OnIceBreak = function(position: Vector3, radius: number)
	-- Beispiel: IceSystem.BreakInRadius(position, radius)
end

-- Wird aufgerufen, wenn ein Spieler einen Kristall einsammelt.
-- Standard: erhöht leaderstats.<Kind>, falls vorhanden. Ersetze das durch dein Datensystem.
-- Alternativ: ServerStorage.LeviathanReward.Event:Connect(function(player, kind, amount) ... end)
Config.GiveReward = function(player: Player, kind: string, amount: number)
	local stats = player:FindFirstChild("leaderstats")
	local stat = stats and stats:FindFirstChild(kind)
	if stat and (stat:IsA("IntValue") or stat:IsA("NumberValue")) then
		stat.Value += amount
	end
end

return Config
