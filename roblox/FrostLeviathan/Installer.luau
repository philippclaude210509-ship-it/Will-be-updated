-- Frost-Leviathan Installer
-- Den GESAMTEN Inhalt dieser Datei in Roblox Studio in die Befehlsleiste (View > Command Bar) einfügen und Enter drücken.
-- Erstellt alle Skripte an der richtigen Stelle. Vorhandene Leviathan-Skripte werden ersetzt.
local RS = game:GetService("ReplicatedStorage")
local SSS = game:GetService("ServerScriptService")
local SPS = game:GetService("StarterPlayer"):WaitForChild("StarterPlayerScripts")
local old = RS:FindFirstChild("Leviathan")
local keptMeshes = old and old:FindFirstChild("Meshes")
if keptMeshes then keptMeshes.Parent = nil end
if old then old:Destroy() end
for _, p in { SSS, SPS } do for _, n in { "LeviathanServer", "LeviathanClient" } do local o = p:FindFirstChild(n) if o then o:Destroy() end end end
local folder = Instance.new("Folder") folder.Name = "Leviathan" folder.Parent = RS
if keptMeshes then keptMeshes.Parent = folder end -- importierte Meshes bleiben erhalten
local function make(parent, class, name, source)
	local s = Instance.new(class) s.Name = name s.Source = source s.Parent = parent
end
make(folder, "ModuleScript", "Config", [=====[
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
]=====])

make(folder, "ModuleScript", "Path", [=====[
-- Frost-Leviathan: Bahn
-- Server und Clients bauen aus demselben Plan (Seed) exakt dieselbe Bahn.
-- So muss der Server keine Positionen schicken: Jeder Client bewegt den Körper selbst,
-- und der Server weiß trotzdem, wann und wo das Eis bricht.

export type Plan = {
	Seed: number,
	StartTime: number,
	Center: Vector3, -- Mitte der Scholle auf Höhe der Eisoberfläche
	Radius: number,
	SafeZones: { { Position: Vector3, Radius: number } },
}

export type Breach = {
	UpDistance: number,
	UpPosition: Vector3,
	DownDistance: number,
	DownPosition: Vector3,
}

local Path = {}
Path.__index = Path

export type Path = typeof(setmetatable(
	{} :: {
		Frames: { CFrame },
		Dist: { number },
		Total: number,
		Breaches: { Breach },
		Top: number,
		Speed: number,
		Warning: number,
		BodyLength: number,
		Duration: number,
	},
	Path
))

local STEPS_PER_SEGMENT = 28

local function catmullRom(p0: Vector3, p1: Vector3, p2: Vector3, p3: Vector3, t: number): Vector3
	local t2 = t * t
	local t3 = t2 * t
	return 0.5
		* ((2 * p1) + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (3 * p1 - p0 - 3 * p2 + p3) * t3)
end

-- Länge des Körpers (Kopf bis Schwanzspitze), wird auch von Body benutzt
function Path.SegmentOffsets(config: any): { number }
	local offsets = {}
	local spacing = config.SegmentSpacing * config.Scale
	local d = 4.5 * config.Scale -- Abstand Kopf -> erstes Segment
	for i = 1, config.Segments do
		local u = (i - 1) / math.max(1, config.Segments - 1)
		offsets[i] = d
		d += spacing * (1 - 0.55 * u ^ 1.5)
	end
	return offsets
end

local function isSafe(point: Vector3, plan: Plan): boolean
	for _, zone in plan.SafeZones do
		local flat = Vector3.new(point.X - zone.Position.X, 0, point.Z - zone.Position.Z)
		if flat.Magnitude < zone.Radius then
			return false
		end
	end
	return true
end

-- Wegpunkte erzeugen (nur aus dem Seed -> überall gleich)
local function buildWaypoints(plan: Plan, config: any): ({ Vector3 }, { { Up: number, Down: number } })
	local rng = Random.new(plan.Seed)
	local c = plan.Center
	local R = plan.Radius
	local top = c.Y
	local under = top - config.UnderIceDepth
	local deep = under - 35

	local function disk(r: number, a: number, y: number): Vector3
		return Vector3.new(c.X + math.cos(a) * r, y, c.Z + math.sin(a) * r)
	end

	local points: { Vector3 } = {}
	local marks = {}

	local startAngle = rng:NextNumber(0, 2 * math.pi)
	table.insert(points, disk(R * 1.7, startAngle, deep))
	table.insert(points, disk(R * 1.15, startAngle + 0.25, under - 8))

	local half = config.BreachLength / 2
	for _ = 1, config.Breaches do
		-- Durchbruchstelle suchen, die nicht in einer Schutzzone liegt
		local mid, dir
		for _try = 1, 16 do
			local a = rng:NextNumber(0, 2 * math.pi)
			local r = rng:NextNumber(0.12, 0.62) * R
			local da = rng:NextNumber(0, 2 * math.pi)
			local m = disk(r, a, top)
			local d = Vector3.new(math.cos(da), 0, math.sin(da))
			mid, dir = m, d
			if isSafe(m - d * half, plan) and isSafe(m, plan) and isSafe(m + d * half, plan) then
				break
			end
		end
		assert(mid and dir)

		local A = mid - dir * half
		local B = mid + dir * half
		table.insert(points, Vector3.new(A.X, under, A.Z) - dir * 30)
		table.insert(points, Vector3.new(A.X, under - 6, A.Z) - dir * 12)
		table.insert(points, A) -- bricht hier durch (nach oben)
		local upIndex = #points
		table.insert(points, mid + Vector3.new(0, config.BreachHeight, 0))
		table.insert(points, B) -- taucht hier wieder ein
		local downIndex = #points
		table.insert(points, Vector3.new(B.X, under - 6, B.Z) + dir * 12)
		table.insert(points, Vector3.new(B.X, under, B.Z) + dir * 32)
		table.insert(marks, { Up = upIndex, Down = downIndex })
	end

	local endAngle = rng:NextNumber(0, 2 * math.pi)
	table.insert(points, disk(R * 1.2, endAngle, under - 8))
	table.insert(points, disk(R * 1.7, endAngle + 0.3, deep - 20))
	return points, marks
end

function Path.new(plan: Plan, config: any): Path
	local points, marks = buildWaypoints(plan, config)
	local n = #points

	-- gedachte Endpunkte für den Spline
	local ext = table.clone(points)
	table.insert(ext, 1, 2 * points[1] - points[2])
	table.insert(ext, 2 * points[n] - points[n - 1])

	-- dicht abtasten
	local positions: { Vector3 } = {}
	local dist: { number } = {}
	local controlDist: { number } = {}
	local total = 0
	local last: Vector3? = nil
	for k = 1, n - 1 do
		local p0, p1, p2, p3 = ext[k], ext[k + 1], ext[k + 2], ext[k + 3]
		for s = 0, STEPS_PER_SEGMENT - 1 do
			local pos = catmullRom(p0, p1, p2, p3, s / STEPS_PER_SEGMENT)
			if last then
				total += (pos - last).Magnitude
			end
			if s == 0 then
				controlDist[k] = total
			end
			table.insert(positions, pos)
			table.insert(dist, total)
			last = pos
		end
	end
	total += (points[n] - (last :: Vector3)).Magnitude
	table.insert(positions, points[n])
	table.insert(dist, total)
	controlDist[n] = total

	-- Ausrichtung entlang der Bahn ohne Verdrehen (Parallel-Transport)
	local frames: { CFrame } = {}
	local up = Vector3.yAxis
	local count = #positions
	for i = 1, count do
		local a = positions[math.max(1, i - 1)]
		local b = positions[math.min(count, i + 1)]
		local look = b - a
		look = if look.Magnitude > 1e-4 then look.Unit else -Vector3.zAxis
		local projected = up - look * up:Dot(look)
		if projected.Magnitude < 1e-3 then
			projected = Vector3.xAxis - look * Vector3.xAxis:Dot(look)
		end
		up = projected.Unit
		local right = look:Cross(up)
		frames[i] = CFrame.fromMatrix(positions[i], right, up)
	end

	local breaches: { Breach } = {}
	for _, m in marks do
		table.insert(breaches, {
			UpDistance = controlDist[m.Up],
			UpPosition = points[m.Up],
			DownDistance = controlDist[m.Down],
			DownPosition = points[m.Down],
		})
	end

	local offsets = Path.SegmentOffsets(config)
	local bodyLength = offsets[#offsets] + 4

	local self = setmetatable({
		Frames = frames,
		Dist = dist,
		Total = total,
		Breaches = breaches,
		Top = plan.Center.Y,
		Speed = config.Speed,
		Warning = config.WarningTime,
		BodyLength = bodyLength,
		Duration = config.WarningTime + (total + bodyLength) / config.Speed,
	}, Path)
	return self
end

-- Position/Ausrichtung bei Strecke d (vor dem Start und nach dem Ende geht es geradeaus weiter)
function Path.Sample(self: Path, d: number): CFrame
	local dist = self.Dist
	local frames = self.Frames
	local count = #dist
	if d <= 0 then
		return frames[1] * CFrame.new(0, 0, -d)
	elseif d >= self.Total then
		return frames[count] * CFrame.new(0, 0, -(d - self.Total))
	end
	local lo, hi = 1, count
	while hi - lo > 1 do
		local mid = (lo + hi) // 2
		if dist[mid] <= d then
			lo = mid
		else
			hi = mid
		end
	end
	local span = dist[hi] - dist[lo]
	local alpha = if span > 0 then (d - dist[lo]) / span else 0
	return frames[lo]:Lerp(frames[hi], alpha)
end

-- Wie weit der Kopf nach "elapsed" Sekunden seit Eventstart ist
function Path.HeadDistance(self: Path, elapsed: number): number
	return (elapsed - self.Warning) * self.Speed
end

-- Zeitpunkt (Sekunden seit Eventstart), an dem der Kopf Strecke d erreicht
function Path.TimeAt(self: Path, d: number): number
	return self.Warning + d / self.Speed
end

return Path
]=====])

make(folder, "ModuleScript", "MeshLayout", [=====[
-- Automatisch erzeugt von blender/build_leviathan.py. Nicht von Hand ändern.
-- Mitte (Offset) und Größe jedes MeshParts relativ zum Kopf/Segment/Schwanz, in Studs.
return {
	SegmentLength = 4.7,
	JawPivot = Vector3.new(0.000, -1.100, -0.400),
	Parts = {
		Calib = { Offset = Vector3.new(0.000, 0.000, -0.000), Size = Vector3.new(1.000, 2.000, 6.000), Material = "Glow" }, -- 12 Dreiecke
		Head_Body = { Offset = Vector3.new(0.000, 0.500, -3.975), Size = Vector3.new(7.400, 4.600, 13.150), Material = "Body" }, -- 264 Dreiecke
		Head_Eye = { Offset = Vector3.new(0.000, 2.050, -2.900), Size = Vector3.new(6.600, 1.050, 2.100), Material = "Eye" }, -- 88 Dreiecke
		Head_Glow = { Offset = Vector3.new(0.000, 3.825, -0.600), Size = Vector3.new(7.600, 8.350, 16.000), Material = "Glow" }, -- 149 Dreiecke
		Head_Horn = { Offset = Vector3.new(0.000, 7.136, 2.862), Size = Vector3.new(11.400, 7.665, 7.045), Material = "Horn" }, -- 208 Dreiecke
		Head_Plate = { Offset = Vector3.new(0.000, 1.678, -3.489), Size = Vector3.new(7.370, 5.057, 11.821), Material = "Plate" }, -- 2388 Dreiecke
		Head_Whisker = { Offset = Vector3.new(0.000, 2.940, 4.561), Size = Vector3.new(24.452, 4.426, 26.958), Material = "Whisker" }, -- 976 Dreiecke
		Jaw_Body = { Offset = Vector3.new(0.000, -1.650, -5.125), Size = Vector3.new(4.200, 1.800, 8.850), Material = "Body" }, -- 88 Dreiecke
		Jaw_Plate = { Offset = Vector3.new(0.000, -2.850, -4.620), Size = Vector3.new(4.047, 5.500, 7.640), Material = "Plate" }, -- 171 Dreiecke
		Seg_Body = { Offset = Vector3.new(0.000, 0.000, -0.000), Size = Vector3.new(6.040, 4.300, 4.700), Material = "Body" }, -- 132 Dreiecke
		Seg_Glow = { Offset = Vector3.new(0.000, 3.345, -0.000), Size = Vector3.new(5.240, 4.910, 3.854), Material = "Glow" }, -- 109 Dreiecke
		Seg_Plate = { Offset = Vector3.new(0.000, -0.099, 0.293), Size = Vector3.new(6.393, 6.907, 5.051), Material = "Plate" }, -- 680 Dreiecke
		Tail_Body = { Offset = Vector3.new(0.000, 0.000, 0.600), Size = Vector3.new(2.600, 2.200, 3.000), Material = "Body" }, -- 44 Dreiecke
		Tail_Glow = { Offset = Vector3.new(0.000, 1.326, 5.847), Size = Vector3.new(12.000, 3.349, 10.306), Material = "Glow" }, -- 105 Dreiecke
		Tail_Plate = { Offset = Vector3.new(0.000, 1.180, 5.000), Size = Vector3.new(7.074, 1.439, 8.000), Material = "Plate" }, -- 16 Dreiecke
	},
}
]=====])

make(folder, "ModuleScript", "Body", [=====[
-- Frost-Leviathan: Körper (nur auf dem Client)
-- Zwei Bauweisen:
--   1. Mit Blender-Meshes: Liegt in ReplicatedStorage.Leviathan ein Model/Folder "Meshes" mit den
--      importierten MeshParts (aus FrostLeviathan.fbx), wird daraus der detaillierte Leviathan gebaut.
--   2. Ohne Meshes: Er wird aus normalen Parts gebaut (Noppen-Oberflächen, Beams als Barthaare).
-- Alle Teile werden pro Frame mit einem einzigen BulkMoveTo bewegt.

local folder = script.Parent
local Path = require(folder:WaitForChild("Path"))
local Layout = require(folder:WaitForChild("MeshLayout"))

type Item = {
	Part: BasePart,
	Offset: CFrame,
	Jaw: boolean?,
}

type Segment = {
	Distance: number, -- Abstand hinter dem Kopf
	Scale: number,
	Items: { Item },
}

local Body = {}
Body.__index = Body

export type Body = typeof(setmetatable(
	{} :: {
		Model: Model,
		Segments: { Segment },
		PartList: { BasePart },
		CFrames: { CFrame },
		JawPivot: CFrame,
		Mist: ParticleEmitter,
		Sway: number,
		UsesMeshes: boolean,
	},
	Body
))

local function styleFor(config: any, kind: string): (Color3, Enum.Material, number)
	local C = config.Colors
	if kind == "Body" then
		return C.Body, Enum.Material.SmoothPlastic, 0
	elseif kind == "Plate" then
		return C.Plate, Enum.Material.SmoothPlastic, 0
	elseif kind == "Glow" then
		return C.Glow, Enum.Material.Neon, 0
	elseif kind == "Eye" then
		return C.Eye, Enum.Material.Neon, 0
	elseif kind == "Horn" then
		return C.Horn, Enum.Material.Glass, 0.15
	elseif kind == "Mouth" then
		return C.Mouth, Enum.Material.Neon, 0
	end
	return C.Whisker, Enum.Material.SmoothPlastic, 0
end

local function prepare(p: BasePart, model: Model, color: Color3, material: Enum.Material, transparency: number)
	p.Anchored = true
	p.CanCollide = false
	p.CanTouch = false
	p.CanQuery = false
	p.CastShadow = false
	p.Massless = true
	p.Color = color
	p.Material = material
	p.Transparency = transparency
	p.Parent = model
end

local function light(parent: BasePart, color: Color3, range: number, brightness: number)
	local l = Instance.new("PointLight")
	l.Color = color
	l.Range = range
	l.Brightness = brightness
	l.Shadows = false
	l.Parent = parent
end

local function absVector(v: Vector3): Vector3
	return Vector3.new(math.abs(v.X), math.abs(v.Y), math.abs(v.Z))
end

-- Breite/Länge jedes Segments (gleiche Formel wie in Path.SegmentOffsets)
local function segmentShape(config: any, i: number, count: number): (number, number)
	local u = (i - 1) / math.max(1, count - 1)
	local k = (1 - 0.62 * u ^ 1.3) * (if u < 0.12 then 0.9 + u else 1)
	local len = config.SegmentSpacing * config.Scale * (1 - 0.55 * u ^ 1.5) * 1.12
	return k, len
end

local function findMeshes(): Instance?
	local meshes = folder:FindFirstChild("Meshes")
	if meshes and meshes:FindFirstChild("Seg_Body", true) and meshes:FindFirstChild("Head_Body", true) then
		return meshes
	end
	return nil
end

------------------------------------------------------------------------
-- Bauweise 1: Blender-Meshes
------------------------------------------------------------------------
local function buildFromMeshes(config: any, model: Model, meshes: Instance): ({ Segment }, BasePart, CFrame)
	local S = config.Scale
	local rotation: CFrame = config.MeshRotation or CFrame.identity
	local segments: { Segment } = {}

	local function add(list: { Item }, name: string, scale: Vector3, jaw: boolean?): BasePart?
		local info = Layout.Parts[name]
		local template = meshes:FindFirstChild(name, true)
		if not (info and template and template:IsA("BasePart")) then
			return nil
		end
		local p = template:Clone()
		for _, child in p:GetChildren() do
			child:Destroy() -- SurfaceAppearance, Welds usw. vom Import entfernen
		end
		if p:IsA("MeshPart") then
			p.TextureID = ""
		end
		local color, material, transparency = styleFor(config, info.Material)
		prepare(p, model, color, material, transparency)
		local size = info.Size * scale
		p.Size = absVector(rotation:VectorToObjectSpace(size))
		table.insert(list, { Part = p, Offset = CFrame.new(info.Offset * scale) * rotation, Jaw = jaw })
		return p
	end

	local head: { Item } = {}
	local headScale = Vector3.one * S
	local skull = add(head, "Head_Body", headScale)
	for _, name in { "Head_Plate", "Head_Glow", "Head_Eye", "Head_Horn", "Head_Whisker" } do
		add(head, name, headScale)
	end
	add(head, "Jaw_Body", headScale, true)
	add(head, "Jaw_Plate", headScale, true)
	assert(skull, "Head_Body fehlt")
	light(skull, config.Colors.Glow, 26 * S, 2.5)
	table.insert(segments, { Distance = 0, Scale = 1, Items = head })

	local offsets = Path.SegmentOffsets(config)
	for i, d in offsets do
		local k, len = segmentShape(config, i, #offsets)
		local scale = Vector3.new(k * S, k * S, len / Layout.SegmentLength)
		local items: { Item } = {}
		local core = add(items, "Seg_Body", scale)
		add(items, "Seg_Plate", scale)
		add(items, "Seg_Glow", scale)
		if core and i % config.LightEvery == 0 then
			light(core, config.Colors.Glow, 16 * S * k, 1.6)
		end
		if i == #offsets then
			local tailScale = Vector3.one * math.max(k, 0.55) * S
			for _, name in { "Tail_Body", "Tail_Plate", "Tail_Glow" } do
				add(items, name, tailScale)
			end
		end
		table.insert(segments, { Distance = d, Scale = k, Items = items })
	end
	return segments, skull, CFrame.new(Layout.JawPivot * S)
end

------------------------------------------------------------------------
-- Bauweise 2: normale Parts (ohne Import)
------------------------------------------------------------------------
local function buildFromParts(config: any, model: Model): ({ Segment }, BasePart, CFrame)
	local C = config.Colors
	local S = config.Scale
	local W = 5 * S
	local segments: { Segment } = {}

	local function add(list: { Item }, class: string, size: Vector3, offset: CFrame, kind: string, studs: boolean?): BasePart
		local p = Instance.new(class) :: BasePart
		p.Size = size
		local color, material, transparency = styleFor(config, kind)
		p.TopSurface = if studs then Enum.SurfaceType.Studs else Enum.SurfaceType.Smooth
		p.BottomSurface = Enum.SurfaceType.Smooth
		if studs then
			material = Enum.Material.Plastic -- Noppen sind nur auf Plastic sichtbar
		end
		prepare(p, model, color, material, transparency)
		table.insert(list, { Part = p, Offset = offset })
		return p
	end

	-- Kopf (vorne = -Z)
	local head: { Item } = {}
	local skull = add(head, "Part", Vector3.new(W * 1.2, W * 0.92, W * 1.3), CFrame.new(0, W * 0.1, -W * 0.1), "Body")
	light(skull, C.Glow, 24 * S, 2.5)
	add(head, "Part", Vector3.new(W * 1.28, W * 0.2, W * 1.15), CFrame.new(0, W * 0.65, -W * 0.1), "Plate", true)
	add(head, "Part", Vector3.new(W * 0.92, W * 0.4, W * 1.35), CFrame.new(0, W * 0.22, -W * 1.25), "Plate", true)
	add(head, "Part", Vector3.new(W * 0.96, W * 0.46, W * 0.26), CFrame.new(0, W * 0.21, -W * 1.98), "Body")
	add(head, "Part", Vector3.new(W * 0.68, W * 0.08, W * 1.3), CFrame.new(0, -W * 0.03, -W * 1.05), "Mouth")
	for side = -1, 1, 2 do
		add(head, "Part", Vector3.new(W * 0.1, W * 0.21, W * 0.42), CFrame.new(side * W * 0.61, W * 0.4, -W * 0.55), "Eye")
		add(head, "Part", Vector3.new(W * 0.32, W * 0.2, W * 0.68), CFrame.new(side * W * 0.5, W * 0.62, -W * 0.45) * CFrame.Angles(math.rad(10), 0, side * math.rad(-12)), "Plate", true)
		-- Geweih
		add(head, "Part", Vector3.new(W * 0.22, W * 0.22, W * 1.9), CFrame.new(side * W * 0.5, W * 1.15, W * 0.55) * CFrame.Angles(math.rad(48), side * math.rad(-20), 0), "Horn")
		add(head, "Part", Vector3.new(W * 0.16, W * 0.16, W * 0.9), CFrame.new(side * W * 0.85, W * 1.45, W * 0.2) * CFrame.Angles(math.rad(-20), side * math.rad(-45), 0), "Horn")
		-- Zähne
		for t = 0, 2 do
			add(head, "WedgePart", Vector3.new(W * 0.1, W * 0.2, W * 0.14), CFrame.new(side * W * 0.38, -W * 0.08, -W * (0.85 + t * 0.4)) * CFrame.Angles(math.pi, 0, 0), "Plate")
		end
		-- Mähne
		add(head, "Part", Vector3.new(W * 0.14, W * 0.14, W * 1.3), CFrame.new(side * W * 0.45, W * 0.55, W * 0.85) * CFrame.Angles(math.rad(35), side * math.rad(-25), 0), "Glow")
	end
	-- Barthaare als geschwungene Beams
	for side = -1, 1, 2 do
		local a0 = Instance.new("Attachment")
		a0.Position = Vector3.new(side * W * 0.47, W * 0.15, -W * 1.8)
		a0.Orientation = Vector3.new(0, if side > 0 then 0 else 180, 0)
		a0.Parent = skull
		local a1 = Instance.new("Attachment")
		a1.Position = Vector3.new(side * W * 1.9, W * 0.5, W * 3.2)
		a1.Orientation = a0.Orientation
		a1.Parent = skull
		local beam = Instance.new("Beam")
		beam.Attachment0 = a0
		beam.Attachment1 = a1
		beam.CurveSize0 = 7 * S
		beam.CurveSize1 = -5 * S
		beam.Width0 = 0.45 * S
		beam.Width1 = 0.1 * S
		beam.Segments = 24
		beam.FaceCamera = true
		beam.Color = ColorSequence.new(C.Whisker)
		beam.LightEmission = 0.3
		beam.Transparency = NumberSequence.new(0)
		beam.Parent = skull
	end
	-- Unterkiefer
	local jawPivot = CFrame.new(0, -W * 0.22, -W * 0.25)
	local function addJaw(class: string, size: Vector3, rest: CFrame, kind: string)
		local p = Instance.new(class) :: BasePart
		p.Size = size
		local color, material, transparency = styleFor(config, kind)
		p.TopSurface = Enum.SurfaceType.Smooth
		p.BottomSurface = Enum.SurfaceType.Smooth
		prepare(p, model, color, material, transparency)
		table.insert(head, { Part = p, Offset = rest, Jaw = true })
	end
	addJaw("Part", Vector3.new(W * 0.84, W * 0.3, W * 1.7), CFrame.new(0, -W * 0.3, -W * 1.05), "Body")
	addJaw("Part", Vector3.new(W * 0.66, W * 0.1, W * 1.5), CFrame.new(0, -W * 0.47, -W * 1.0), "Plate")
	for side = -1, 1, 2 do
		for t = 0, 1 do
			addJaw("WedgePart", Vector3.new(W * 0.1, W * 0.2, W * 0.14), CFrame.new(side * W * 0.32, -W * 0.08, -W * (0.9 + t * 0.45)), "Plate")
		end
	end
	table.insert(segments, { Distance = 0, Scale = 1, Items = head })

	-- Körpersegmente
	local offsets = Path.SegmentOffsets(config)
	for i, d in offsets do
		local k, len = segmentShape(config, i, #offsets)
		local w = W * k
		local items: { Item } = {}
		local core = add(items, "Part", Vector3.new(w, w * 0.86, len), CFrame.new(), "Body")
		-- weiße Rückenplatte mit Noppen, nach hinten gekippt (Dachziegel-Look)
		add(items, "Part", Vector3.new(w * 0.92, w * 0.17, len * 1.05), CFrame.new(0, w * 0.5, len * 0.06) * CFrame.Angles(math.rad(-6), 0, 0), "Plate", true)
		add(items, "Part", Vector3.new(w * 0.64, w * 0.1, len * 0.95), CFrame.new(0, -w * 0.46, 0), "Plate")
		-- Neon-Streifen an den Seiten
		for side = -1, 1, 2 do
			add(items, "Part", Vector3.new(w * 0.04, w * 0.07, len * 0.8), CFrame.new(side * w * 0.51, w * 0.2, 0), "Glow")
			-- weiße Flossen unten (Kamm)
			add(items, "WedgePart", Vector3.new(w * 0.06, w * 0.42, len * 0.75), CFrame.new(side * w * 0.42, -w * 0.58, len * 0.1) * CFrame.Angles(0, 0, side * math.rad(30)) * CFrame.Angles(math.pi, 0, 0), "Plate")
		end
		-- Rückenkristall
		local spikeH = w * (if i % 2 == 0 then 0.7 else 0.45)
		add(items, "WedgePart", Vector3.new(w * 0.16, spikeH, len * 0.7), CFrame.new(0, w * 0.6 + spikeH / 2, 0), "Glow")
		if i % config.LightEvery == 0 then
			light(core, C.Glow, 16 * S * k, 1.6)
		end
		if i == #offsets then
			add(items, "Part", Vector3.new(W * 2.2, W * 0.12, W * 1.1), CFrame.new(0, 0, W * 0.6), "Horn")
			add(items, "Part", Vector3.new(W * 1.4, W * 0.14, W * 0.6), CFrame.new(0, 0, W * 0.35), "Glow")
		end
		table.insert(segments, { Distance = d, Scale = k, Items = items })
	end
	return segments, skull, jawPivot
end

------------------------------------------------------------------------

function Body.new(config: any): Body
	local model = Instance.new("Model")
	model.Name = "FrostLeviathan"

	local meshes = findMeshes()
	local segments, skull, jawPivot
	if meshes then
		segments, skull, jawPivot = buildFromMeshes(config, model, meshes)
	else
		segments, skull, jawPivot = buildFromParts(config, model)
	end

	-- Partikel-Nebel am Kopf (an, wenn er in der Luft ist)
	local att = Instance.new("Attachment")
	att.Parent = skull
	local mist = Instance.new("ParticleEmitter")
	mist.Color = ColorSequence.new(config.Colors.Plate, config.Colors.Glow)
	mist.LightEmission = 0.6
	mist.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 2 * config.Scale), NumberSequenceKeypoint.new(1, 6 * config.Scale) })
	mist.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.3), NumberSequenceKeypoint.new(1, 1) })
	mist.Lifetime = NumberRange.new(0.8, 1.4)
	mist.Rate = 45
	mist.Speed = NumberRange.new(2, 6)
	mist.SpreadAngle = Vector2.new(40, 40)
	mist.Acceleration = Vector3.new(0, -8, 0)
	mist.Enabled = false
	mist.Parent = att

	local partList: { BasePart } = {}
	for _, seg in segments do
		for _, item in seg.Items do
			table.insert(partList, item.Part)
		end
	end

	local self = setmetatable({
		Model = model,
		Segments = segments,
		PartList = partList,
		CFrames = table.create(#partList, CFrame.new()),
		JawPivot = jawPivot,
		Mist = mist,
		Sway = 1.6 * config.Scale,
		UsesMeshes = meshes ~= nil,
	}, Body)
	model.Parent = workspace
	return self
end

-- Pro Frame aufrufen. headDistance = Strecke des Kopfes auf der Bahn.
function Body.Update(self: Body, path: Path.Path, headDistance: number, now: number): number
	local cframes = self.CFrames
	local n = 0
	local headY = 0
	for s, seg in self.Segments do
		local cf = path:Sample(headDistance - seg.Distance)
		local phase = now * 2.3 - s * 0.42
		local sway = self.Sway * seg.Scale * (if s == 1 then 0.4 else 1)
		cf = cf * CFrame.new(math.sin(phase) * sway, 0, 0) * CFrame.Angles(0, math.cos(phase) * 0.1, 0)
		if s == 1 then
			headY = cf.Position.Y
		end
		local jaw: CFrame? = nil
		for _, item in seg.Items do
			n += 1
			if item.Jaw then
				if not jaw then
					-- Maul öffnet sich, wenn der Kopf aus dem Eis kommt
					local open = math.clamp((headY - (path.Top - 6)) / 10, 0, 1)
					local chomp = 0.15 * math.sin(now * 9)
					jaw = cf * self.JawPivot * CFrame.Angles(-math.rad(34) * open + chomp * open, 0, 0) * self.JawPivot:Inverse()
				end
				cframes[n] = (jaw :: CFrame) * item.Offset
			else
				cframes[n] = cf * item.Offset
			end
		end
	end
	workspace:BulkMoveTo(self.PartList, cframes, Enum.BulkMoveMode.FireCFrameChanged)
	self.Mist.Enabled = headY > path.Top + 2
	return headY
end

function Body.Destroy(self: Body)
	self.Model:Destroy()
end

return Body
]=====])

make(SSS, "Script", "LeviathanServer", [=====[
-- Frost-Leviathan: Server
-- Startet das Event nach Zeitplan, bricht das Eis, verteilt Frost-Kristalle.
-- Den Körper und die Effekte zeichnen die Clients selbst (spart Netzwerk, läuft flüssig auf Handys).

local CollectionService = game:GetService("CollectionService")
local Debris = game:GetService("Debris")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local ServerStorage = game:GetService("ServerStorage")

local folder = ReplicatedStorage:WaitForChild("Leviathan")
local Config = require(folder:WaitForChild("Config")) :: any
local Path = require(folder:WaitForChild("Path"))

local CRYSTAL_TAG = "LeviathanCrystal"

-- Kommunikation
local remote = Instance.new("RemoteEvent")
remote.Name = "LeviathanFx"
remote.Parent = folder

-- Schnittstellen für deine eigenen Skripte
local startSignal = Instance.new("BindableEvent")
startSignal.Name = "StartLeviathan" -- ServerStorage.StartLeviathan:Fire() startet ihn sofort (z. B. Admin-Befehl)
startSignal.Parent = ServerStorage
local iceSignal = Instance.new("BindableEvent")
iceSignal.Name = "LeviathanIceBreak" -- (position, radius)
iceSignal.Parent = ServerStorage
local rewardSignal = Instance.new("BindableEvent")
rewardSignal.Name = "LeviathanReward" -- (player, kind, amount)
rewardSignal.Parent = ServerStorage

local current: Path.Plan? = nil

------------------------------------------------------------------------
-- Gebiet finden
------------------------------------------------------------------------
local function findArea(): (Vector3?, number?)
	local area = workspace:FindFirstChild(Config.AreaName, true)
	if not (area and area:IsA("BasePart")) then
		warn(
			`[Leviathan] Kein Part "{Config.AreaName}" in Workspace gefunden. Lege einen unsichtbaren, verankerten Part über die Scholle (Oberseite = Eisoberfläche).`
		)
		return nil, nil
	end
	local top = area.Position.Y + area.Size.Y / 2
	return Vector3.new(area.Position.X, top, area.Position.Z), math.min(area.Size.X, area.Size.Z) / 2
end

local function safeZones(): { { Position: Vector3, Radius: number } }
	local zones = {}
	for _, inst in CollectionService:GetTagged(Config.SafeZoneTag) do
		if inst:IsA("BasePart") then
			table.insert(zones, {
				Position = inst.Position,
				Radius = math.max(inst.Size.X, inst.Size.Z) / 2 + Config.SafeZonePadding,
			})
		elseif inst:IsA("Model") then
			local cf, size = inst:GetBoundingBox()
			table.insert(zones, {
				Position = cf.Position,
				Radius = math.max(size.X, size.Z) / 2 + Config.SafeZonePadding,
			})
		end
	end
	return zones
end

------------------------------------------------------------------------
-- Kristalle
------------------------------------------------------------------------
local function pickReward()
	local sum = 0
	for _, r in Config.Rewards do
		sum += r.Weight
	end
	local roll = math.random() * sum
	for _, r in Config.Rewards do
		roll -= r.Weight
		if roll <= 0 then
			return r
		end
	end
	return Config.Rewards[1]
end

local function groundAt(position: Vector3): Vector3
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	local ignore: { Instance } = {}
	for _, p in Players:GetPlayers() do
		if p.Character then
			table.insert(ignore, p.Character)
		end
	end
	for _, c in CollectionService:GetTagged(CRYSTAL_TAG) do
		table.insert(ignore, c)
	end
	params.FilterDescendantsInstances = ignore
	params.IgnoreWater = false
	local result = workspace:Raycast(position + Vector3.new(0, 40, 0), Vector3.new(0, -80, 0), params)
	return if result then result.Position else position
end

local function spawnCrystal(position: Vector3)
	local reward = pickReward()
	local crystal = Instance.new("Part")
	crystal.Name = "FrostCrystal"
	crystal.Size = Vector3.new(1.8, 3, 1.8)
	crystal.Color = reward.Color
	crystal.Material = Enum.Material.Neon
	crystal.Anchored = true
	crystal.CanCollide = false
	crystal.CanQuery = false
	crystal.CFrame = CFrame.new(groundAt(position) + Vector3.new(0, 2.2, 0)) * CFrame.Angles(0, math.random() * math.pi, math.rad(45))
	crystal:SetAttribute("Kind", reward.Kind)
	crystal:SetAttribute("Amount", reward.Amount)
	crystal:SetAttribute("Label", reward.Label)

	local glow = Instance.new("PointLight")
	glow.Color = reward.Color
	glow.Range = 10
	glow.Brightness = 1.5
	glow.Parent = crystal

	local sparkle = Instance.new("ParticleEmitter")
	sparkle.Color = ColorSequence.new(reward.Color)
	sparkle.LightEmission = 1
	sparkle.Size = NumberSequence.new(0.35, 0)
	sparkle.Lifetime = NumberRange.new(0.6, 1)
	sparkle.Rate = 6
	sparkle.Speed = NumberRange.new(1, 3)
	sparkle.SpreadAngle = Vector2.new(180, 180)
	sparkle.Parent = crystal

	local taken = false
	crystal.Touched:Connect(function(hit)
		if taken then
			return
		end
		local character = hit:FindFirstAncestorOfClass("Model")
		local player = character and Players:GetPlayerFromCharacter(character)
		if not player then
			return
		end
		local humanoid = (character :: Model):FindFirstChildOfClass("Humanoid")
		if not humanoid or humanoid.Health <= 0 then
			return
		end
		taken = true
		local ok, err = pcall(Config.GiveReward, player, reward.Kind, reward.Amount)
		if not ok then
			warn("[Leviathan] GiveReward-Fehler:", err)
		end
		rewardSignal:Fire(player, reward.Kind, reward.Amount)
		remote:FireAllClients("Collect", crystal.Position, reward.Label, reward.Amount, reward.Color, player)
		crystal:Destroy()
	end)

	CollectionService:AddTag(crystal, CRYSTAL_TAG)
	crystal.Parent = workspace
	Debris:AddItem(crystal, Config.CrystalLifetime)
end

local function onBreach(position: Vector3, isUp: boolean)
	iceSignal:Fire(position, Config.IceBreakRadius)
	local ok, err = pcall(Config.OnIceBreak, position, Config.IceBreakRadius)
	if not ok then
		warn("[Leviathan] OnIceBreak-Fehler:", err)
	end
	if isUp then
		-- Kristalle fliegen beim Auftauchen heraus und landen rund um das Loch
		task.delay(0.6, function()
			for _ = 1, Config.CrystalsPerBreach do
				local a = math.random() * 2 * math.pi
				local r = Config.IceBreakRadius + 4 + math.random() * 16
				spawnCrystal(position + Vector3.new(math.cos(a) * r, 0, math.sin(a) * r))
			end
		end)
	end
end

------------------------------------------------------------------------
-- Event
------------------------------------------------------------------------
local function startEvent(): boolean
	if current then
		return false
	end
	local center, radius = findArea()
	if not center or not radius then
		return false
	end
	local plan: Path.Plan = {
		Seed = math.random(1, 2 ^ 30),
		StartTime = workspace:GetServerTimeNow(),
		Center = center,
		Radius = radius,
		SafeZones = safeZones(),
	}
	current = plan
	local path = Path.new(plan, Config)
	remote:FireAllClients("Start", plan)

	for _, b in path.Breaches do
		task.delay(path:TimeAt(b.UpDistance), onBreach, b.UpPosition, true)
		task.delay(path:TimeAt(b.DownDistance), onBreach, b.DownPosition, false)
	end
	task.delay(path.Duration, function()
		if current == plan then
			current = nil
		end
	end)
	return true
end

-- Spieler, die während des Events joinen, bekommen den laufenden Plan
local synced: { [Player]: boolean } = {}
remote.OnServerEvent:Connect(function(player, kind)
	-- Clients dürfen nur einmal "Sync" schicken, sonst nichts
	if typeof(kind) ~= "string" or kind ~= "Sync" or synced[player] then
		return
	end
	synced[player] = true
	if current then
		remote:FireClient(player, "Start", current)
	end
end)
Players.PlayerRemoving:Connect(function(player)
	synced[player] = nil
end)

startSignal.Event:Connect(startEvent)

local function waitUntilFree()
	while current do
		task.wait(1)
	end
end

local function randomIn(range: { number }): number
	return range[1] + math.random() * (range[2] - range[1])
end

task.spawn(function()
	if Config.StudioTestMode and RunService:IsStudio() then
		print("[Leviathan] Studio-Testmodus: Er kommt in", Config.StudioTestDelay, "Sekunden.")
		while #Players:GetPlayers() == 0 do
			task.wait(1)
		end
		task.wait(Config.StudioTestDelay)
		while true do
			startEvent()
			waitUntilFree()
			task.wait(Config.StudioTestPause)
		end
	end

	task.wait(randomIn(Config.FirstEventDelay))
	while true do
		if #Players:GetPlayers() >= Config.MinPlayers then
			startEvent()
			waitUntilFree()
		end
		task.wait(randomIn(Config.Interval))
	end
end)
]=====])

make(SPS, "LocalScript", "LeviathanClient", [=====[
-- Frost-Leviathan: Client
-- Zeichnet den Leviathan, Warnung, Himmel, Durchbrüche, Kamera-Wackeln, Rückstoß und Kristall-Effekte.

local CollectionService = game:GetService("CollectionService")
local Debris = game:GetService("Debris")
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local player = Players.LocalPlayer
local folder = ReplicatedStorage:WaitForChild("Leviathan")
local Config = require(folder:WaitForChild("Config")) :: any
local Path = require(folder:WaitForChild("Path"))
local Body = require(folder:WaitForChild("Body"))
local remote = folder:WaitForChild("LeviathanFx") :: RemoteEvent

local C = Config.Colors

------------------------------------------------------------------------
-- Hilfen
------------------------------------------------------------------------
local function playSound(id: string, parent: Instance, volume: number)
	if id == "" then
		return
	end
	local s = Instance.new("Sound")
	s.SoundId = id
	s.Volume = volume
	s.RollOffMaxDistance = 400
	s.Parent = parent
	s:Play()
	Debris:AddItem(s, 12)
end

local function anchorAt(position: Vector3, lifetime: number): Part
	local p = Instance.new("Part")
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.Transparency = 1
	p.Size = Vector3.one
	p.CFrame = CFrame.new(position)
	p.Parent = workspace
	Debris:AddItem(p, lifetime)
	return p
end

local function rootPart(): BasePart?
	local character = player.Character
	-- lihfolk-ignore: findfirstchild-chain -- Ergebnis wird nicht indexiert, nur zurückgegeben (kann nil sein)
	return character and character:FindFirstChild("HumanoidRootPart") :: BasePart?
end

------------------------------------------------------------------------
-- Kamera-Wackeln
------------------------------------------------------------------------
local shake = 0
local rumble = 0 -- Grundwackeln während der Warnung
RunService:BindToRenderStep("LeviathanShake", Enum.RenderPriority.Camera.Value + 1, function(dt)
	local amount = math.max(shake, rumble)
	if amount > 0.01 then
		local t = os.clock() * 14
		local camera = workspace.CurrentCamera
		camera.CFrame = camera.CFrame
			* CFrame.Angles(math.noise(t, 1.3) * amount * 0.05, math.noise(t, 7.1) * amount * 0.05, math.noise(t, 3.7) * amount * 0.02)
	end
	shake = math.max(0, shake - dt * 2.2)
end)

local function shakeFrom(position: Vector3, strength: number)
	local camera = workspace.CurrentCamera
	local distance = (camera.CFrame.Position - position).Magnitude
	local falloff = math.clamp(1 - distance / Config.ShakeRange, 0, 1)
	shake = math.min(3, shake + strength * falloff)
end

------------------------------------------------------------------------
-- Stimmung (Himmel wird dunkler und kälter)
------------------------------------------------------------------------
local mood = Instance.new("ColorCorrectionEffect")
mood.Name = "LeviathanMood"
mood.Parent = Lighting

-- Bloom nur während des Events: lässt Neon-Kristalle, Augen und Maul leuchten wie in den Videos
local bloom = Instance.new("BloomEffect")
bloom.Name = "LeviathanBloom"
bloom.Intensity = 0
bloom.Size = 30
bloom.Threshold = 0.95
bloom.Parent = Lighting

local function setMood(on: boolean)
	local info = TweenInfo.new(if on then 2 else 3, Enum.EasingStyle.Sine)
	TweenService:Create(bloom, info, { Intensity = if on then Config.BloomIntensity else 0 }):Play()
	TweenService:Create(mood, info, {
		TintColor = if on then Color3.fromRGB(196, 214, 255) else Color3.new(1, 1, 1),
		Brightness = if on then -0.07 else 0,
		Contrast = if on then 0.12 else 0,
		Saturation = if on then 0.1 else 0,
	}):Play()
end

------------------------------------------------------------------------
-- Warnung
------------------------------------------------------------------------
local function showWarning(duration: number)
	local gui = Instance.new("ScreenGui")
	gui.Name = "LeviathanWarning"
	gui.ResetOnSpawn = false
	gui.IgnoreGuiInset = true
	gui.DisplayOrder = 50

	local holder = Instance.new("Frame")
	holder.BackgroundTransparency = 1
	holder.AnchorPoint = Vector2.new(0.5, 0.5)
	holder.Position = UDim2.fromScale(0.5, 0.26)
	holder.Size = UDim2.fromScale(0.8, 0.16)
	holder.Parent = gui
	local scale = Instance.new("UIScale")
	scale.Scale = 0.4
	scale.Parent = holder

	local title = Instance.new("TextLabel")
	title.BackgroundTransparency = 1
	title.Size = UDim2.fromScale(1, 0.62)
	title.Font = Enum.Font.FredokaOne
	title.Text = "⚠ " .. Config.WarningText .. " ⚠"
	title.TextScaled = true
	title.TextColor3 = Color3.fromRGB(235, 252, 255)
	title.Parent = holder
	local stroke = Instance.new("UIStroke")
	stroke.Color = Color3.fromRGB(20, 70, 160)
	stroke.Thickness = 3
	stroke.Parent = title
	local gradient = Instance.new("UIGradient")
	gradient.Color = ColorSequence.new(Color3.new(1, 1, 1), C.Glow)
	gradient.Rotation = 90
	gradient.Parent = title

	local sub = Instance.new("TextLabel")
	sub.BackgroundTransparency = 1
	sub.Position = UDim2.fromScale(0.1, 0.66)
	sub.Size = UDim2.fromScale(0.8, 0.3)
	sub.Font = Enum.Font.GothamBold
	sub.Text = Config.WarningSubText
	sub.TextScaled = true
	sub.TextColor3 = Color3.fromRGB(200, 240, 255)
	sub.Parent = holder
	local subStroke = Instance.new("UIStroke")
	subStroke.Color = Color3.fromRGB(20, 50, 110)
	subStroke.Thickness = 2
	subStroke.Parent = sub

	gui.Parent = player:WaitForChild("PlayerGui")
	TweenService:Create(scale, TweenInfo.new(0.5, Enum.EasingStyle.Back), { Scale = 1 }):Play()

	-- pulsieren
	task.spawn(function()
		local t0 = os.clock()
		while gui.Parent and os.clock() - t0 < duration do
			stroke.Thickness = 3 + math.sin((os.clock() - t0) * 10) * 1.5
			task.wait()
		end
		for _, label in { title, sub } do
			TweenService:Create(label, TweenInfo.new(0.5), { TextTransparency = 1 }):Play()
		end
		TweenService:Create(stroke, TweenInfo.new(0.5), { Transparency = 1 }):Play()
		TweenService:Create(subStroke, TweenInfo.new(0.5), { Transparency = 1 }):Play()
		task.wait(0.6)
		gui:Destroy()
	end)
end

------------------------------------------------------------------------
-- Durchbruch durchs Eis
------------------------------------------------------------------------
local function breachEffect(position: Vector3, isUp: boolean)
	local holder = anchorAt(position, 4)

	-- Schockwellen-Ring
	local ring = Instance.new("Part")
	ring.Shape = Enum.PartType.Cylinder
	ring.Anchored = true
	ring.CanCollide = false
	ring.CanQuery = false
	ring.CanTouch = false
	ring.Material = Enum.Material.Neon
	ring.Color = C.Glow
	ring.Size = Vector3.new(0.4, 4, 4)
	ring.CFrame = CFrame.new(position + Vector3.new(0, 0.3, 0)) * CFrame.Angles(0, 0, math.rad(90))
	ring.Transparency = 0.1
	ring.Parent = workspace
	TweenService:Create(ring, TweenInfo.new(0.9, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
		Size = Vector3.new(0.2, Config.IceBreakRadius * 5, Config.IceBreakRadius * 5),
		Transparency = 1,
	}):Play()
	Debris:AddItem(ring, 1)

	-- Wasserfontäne
	local att = Instance.new("Attachment")
	att.Parent = holder
	local spray = Instance.new("ParticleEmitter")
	spray.Color = ColorSequence.new(Color3.new(1, 1, 1), Color3.fromRGB(150, 220, 255))
	spray.LightEmission = 0.3
	spray.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1.5), NumberSequenceKeypoint.new(1, 4) })
	spray.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.1), NumberSequenceKeypoint.new(1, 1) })
	spray.Lifetime = NumberRange.new(1, 1.8)
	spray.Speed = NumberRange.new(35, 65)
	spray.SpreadAngle = Vector2.new(28, 28)
	spray.Acceleration = Vector3.new(0, -70, 0)
	spray.EmissionDirection = Enum.NormalId.Top
	spray.Enabled = false
	spray.Parent = att
	spray:Emit(if isUp then 90 else 55)

	local mist = Instance.new("ParticleEmitter")
	mist.Color = ColorSequence.new(Color3.fromRGB(230, 245, 255))
	mist.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 8), NumberSequenceKeypoint.new(1, 18) })
	mist.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.55), NumberSequenceKeypoint.new(1, 1) })
	mist.Lifetime = NumberRange.new(1.5, 2.5)
	mist.Speed = NumberRange.new(4, 12)
	mist.SpreadAngle = Vector2.new(180, 30)
	mist.Enabled = false
	mist.Parent = att
	mist:Emit(18)

	-- Eisbrocken fliegen weg
	for _ = 1, if isUp then 16 else 9 do
		local s = 1 + math.random() * 2.4
		local chunk = Instance.new("Part")
		chunk.Size = Vector3.new(s, s * (0.5 + math.random() * 0.6), s)
		chunk.Color = if math.random() < 0.5 then Color3.fromRGB(235, 248, 255) else Color3.fromRGB(170, 220, 250)
		chunk.Material = Enum.Material.Ice
		chunk.CanCollide = false
		chunk.CanQuery = false
		chunk.CanTouch = false
		chunk.CFrame = CFrame.new(position + Vector3.new(math.random() * 6 - 3, 1, math.random() * 6 - 3))
			* CFrame.Angles(math.random() * 6, math.random() * 6, math.random() * 6)
		local a = math.random() * 2 * math.pi
		local out = 15 + math.random() * 30
		chunk.AssemblyLinearVelocity = Vector3.new(math.cos(a) * out, 40 + math.random() * 40, math.sin(a) * out)
		chunk.AssemblyAngularVelocity = Vector3.new(math.random() * 10 - 5, math.random() * 10 - 5, math.random() * 10 - 5)
		chunk.Parent = workspace
		Debris:AddItem(chunk, 3)
	end

	if isUp then
		playSound(Config.Sounds.Roar, holder, 2)
	end
	playSound(Config.Sounds.Splash, holder, 1.5)
	shakeFrom(position, if isUp then 2.6 else 1.6)

	-- Rückstoß für den eigenen Spieler
	local root = rootPart()
	if root then
		local offset = root.Position - position
		local flat = Vector3.new(offset.X, 0, offset.Z)
		if flat.Magnitude < Config.KnockbackRadius and math.abs(offset.Y) < 25 then
			local dir = if flat.Magnitude > 0.1 then flat.Unit else Vector3.xAxis
			local humanoid = (root.Parent :: Model):FindFirstChildOfClass("Humanoid")
			if humanoid then
				humanoid:ChangeState(Enum.HumanoidStateType.Jumping)
			end
			root.AssemblyLinearVelocity = dir * Config.KnockbackForce + Vector3.new(0, Config.KnockbackUp, 0)
		end
	end
end

------------------------------------------------------------------------
-- Ein Event abspielen
------------------------------------------------------------------------
local activeToken = 0

local function runEvent(plan: Path.Plan)
	activeToken += 1
	local token = activeToken
	local path = Path.new(plan, Config)
	local elapsed = workspace:GetServerTimeNow() - plan.StartTime
	if elapsed > path.Duration then
		return
	end

	local body = Body.new(Config)
	setMood(true)
	if elapsed < path.Warning then
		showWarning(path.Warning - elapsed + 1.5)
		local rumbleHolder = anchorAt(plan.Center, path.Warning + 2)
		playSound(Config.Sounds.Rumble, rumbleHolder, 1.5)
	end

	-- Durchbrüche, die noch kommen
	local pending = {}
	for _, b in path.Breaches do
		table.insert(pending, { Time = path:TimeAt(b.UpDistance), Position = b.UpPosition, Up = true })
		table.insert(pending, { Time = path:TimeAt(b.DownDistance), Position = b.DownPosition, Up = false })
	end

	local connection: RBXScriptConnection
	connection = RunService.RenderStepped:Connect(function()
		local now = workspace:GetServerTimeNow() - plan.StartTime
		if token ~= activeToken or now > path.Duration then
			connection:Disconnect()
			body:Destroy()
			rumble = 0
			if token == activeToken then
				setMood(false)
			end
			return
		end
		rumble = if now < path.Warning then 0.35 + 0.4 * (now / path.Warning) else 0
		body:Update(path, path:HeadDistance(now), now)

		for i = #pending, 1, -1 do
			local p = pending[i]
			if now >= p.Time then
				table.remove(pending, i)
				-- verspätete Joiner sehen keine alten Effekte
				if now - p.Time < 1.5 then
					breachEffect(p.Position, p.Up)
				end
			end
		end
	end)
end

------------------------------------------------------------------------
-- Kristalle: drehen, auftauchen, einsammeln
------------------------------------------------------------------------
local crystals: { [BasePart]: CFrame } = {}

local function onCrystal(inst: Instance)
	if not inst:IsA("BasePart") then
		return
	end
	crystals[inst] = inst.CFrame
	local size = inst.Size
	inst.Size = size * 0.1
	TweenService:Create(inst, TweenInfo.new(0.45, Enum.EasingStyle.Back), { Size = size }):Play()
end
for _, inst in CollectionService:GetTagged("LeviathanCrystal") do
	onCrystal(inst)
end
CollectionService:GetInstanceAddedSignal("LeviathanCrystal"):Connect(onCrystal)
CollectionService:GetInstanceRemovedSignal("LeviathanCrystal"):Connect(function(inst)
	crystals[inst :: BasePart] = nil
end)

RunService.RenderStepped:Connect(function()
	local t = os.clock()
	for part, base in crystals do
		part.CFrame = base * CFrame.new(0, math.sin(t * 2 + base.X) * 0.5, 0) * CFrame.Angles(0, t * 1.5, 0)
	end
end)

local function collectEffect(position: Vector3, label: string, amount: number, color: Color3, collector: Player?)
	local holder = anchorAt(position, 2)
	local att = Instance.new("Attachment")
	att.Parent = holder
	local burst = Instance.new("ParticleEmitter")
	burst.Color = ColorSequence.new(color)
	burst.LightEmission = 1
	burst.Size = NumberSequence.new(0.6, 0)
	burst.Lifetime = NumberRange.new(0.4, 0.8)
	burst.Speed = NumberRange.new(10, 22)
	burst.SpreadAngle = Vector2.new(180, 180)
	burst.Enabled = false
	burst.Parent = att
	burst:Emit(30)

	if collector ~= player then
		return
	end
	playSound(Config.Sounds.Collect, holder, 1)

	local billboard = Instance.new("BillboardGui")
	billboard.Size = UDim2.fromOffset(200, 50)
	billboard.StudsOffset = Vector3.new(0, 2, 0)
	billboard.AlwaysOnTop = true
	billboard.Adornee = holder
	billboard.Parent = holder
	local text = Instance.new("TextLabel")
	text.BackgroundTransparency = 1
	text.Size = UDim2.fromScale(1, 1)
	text.Font = Enum.Font.FredokaOne
	text.TextScaled = true
	text.Text = `+{amount} {label}`
	text.TextColor3 = color
	text.Parent = billboard
	local stroke = Instance.new("UIStroke")
	stroke.Thickness = 2
	stroke.Color = Color3.fromRGB(20, 40, 80)
	stroke.Parent = text
	local info = TweenInfo.new(1.4, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
	TweenService:Create(billboard, info, { StudsOffset = Vector3.new(0, 7, 0) }):Play()
	TweenService:Create(text, info, { TextTransparency = 1 }):Play()
	TweenService:Create(stroke, info, { Transparency = 1 }):Play()
end

------------------------------------------------------------------------
-- Nachrichten vom Server
------------------------------------------------------------------------
remote.OnClientEvent:Connect(function(kind: string, ...)
	if kind == "Start" then
		runEvent(...)
	elseif kind == "Collect" then
		collectEffect(...)
	end
end)
remote:FireServer("Sync")
]=====])

if not workspace:FindFirstChild("LeviathanArea", true) then
	warn("[Leviathan] Installiert! Jetzt noch einen Part 'LeviathanArea' über die Scholle legen (siehe Anleitung).")
else
	print("[Leviathan] Installiert! Drück auf Play, er kommt nach ein paar Sekunden.")
end
