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
