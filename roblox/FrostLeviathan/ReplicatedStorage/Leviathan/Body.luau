-- Frost-Leviathan: Körper (nur auf dem Client)
-- Baut das Modell aus Blöcken und bewegt alle Teile pro Frame mit einem einzigen BulkMoveTo.

local Path = require(script.Parent:WaitForChild("Path"))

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
		HeadAttachment: Attachment,
		Sway: number,
	},
	Body
))

local function makePart(model: Model, class: string, size: Vector3, color: Color3, material: Enum.Material): BasePart
	local p = Instance.new(class) :: BasePart
	p.Anchored = true
	p.CanCollide = false
	p.CanTouch = false
	p.CanQuery = false
	p.CastShadow = false
	p.Size = size
	p.Color = color
	p.Material = material
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.Parent = model
	return p
end

local function light(parent: BasePart, color: Color3, range: number, brightness: number)
	local l = Instance.new("PointLight")
	l.Color = color
	l.Range = range
	l.Brightness = brightness
	l.Shadows = false
	l.Parent = parent
end

function Body.new(config: any): Body
	local C = config.Colors
	local S = config.Scale
	local W = 5 * S

	local model = Instance.new("Model")
	model.Name = "FrostLeviathan"

	local segments: { Segment } = {}

	------------------------------------------------------------------
	-- Kopf (vorne = -Z)
	------------------------------------------------------------------
	local head: { Item } = {}
	local function add(list: { Item }, class: string, size: Vector3, offset: CFrame, color: Color3, mat: Enum.Material): BasePart
		local p = makePart(model, class, size, color, mat)
		table.insert(list, { Part = p, Offset = offset })
		return p
	end

	local skull = add(head, "Part", Vector3.new(W * 1.3, W * 0.95, W * 1.6), CFrame.new(0, W * 0.1, -W * 0.2), C.Body, Enum.Material.SmoothPlastic)
	light(skull, C.Glow, 22 * S, 2.5)
	add(head, "Part", Vector3.new(W * 1.36, W * 0.25, W * 1.3), CFrame.new(0, W * 0.6, -W * 0.25), C.Plate, Enum.Material.SmoothPlastic)
	add(head, "Part", Vector3.new(W * 0.95, W * 0.42, W * 1.3), CFrame.new(0, W * 0.22, -W * 1.55), C.Body, Enum.Material.SmoothPlastic)
	add(head, "Part", Vector3.new(W * 0.8, W * 0.15, W * 1.2), CFrame.new(0, W * 0.46, -W * 1.5), C.Plate, Enum.Material.SmoothPlastic)
	-- Augen
	for side = -1, 1, 2 do
		add(head, "Part", Vector3.new(W * 0.1, W * 0.2, W * 0.34), CFrame.new(side * W * 0.66, W * 0.32, -W * 0.75), C.Eye, Enum.Material.Neon)
		-- Hörner (nach hinten geneigt)
		add(head, "Part", Vector3.new(W * 0.26, W * 0.26, W * 1.9), CFrame.new(side * W * 0.42, W * 0.9, W * 0.55) * CFrame.Angles(math.rad(28), side * math.rad(-12), 0), C.Horn, Enum.Material.Glass)
		add(head, "Part", Vector3.new(W * 0.16, W * 0.16, W * 0.9), CFrame.new(side * W * 0.5, W * 1.25, W * 1.45) * CFrame.Angles(math.rad(50), side * math.rad(-12), 0), C.Glow, Enum.Material.Neon)
		-- Zähne oben
		for t = 0, 2 do
			add(head, "WedgePart", Vector3.new(W * 0.1, W * 0.22, W * 0.14), CFrame.new(side * W * 0.38, -W * 0.08, -W * (1.05 + t * 0.4)) * CFrame.Angles(math.pi, 0, 0), C.Belly, Enum.Material.SmoothPlastic)
		end
		-- Kiemen-Flossen
		add(head, "Part", Vector3.new(W * 0.1, W * 0.7, W * 0.9), CFrame.new(side * W * 0.72, W * 0.05, W * 0.45) * CFrame.Angles(math.rad(-25), 0, side * math.rad(-25)), C.Glow, Enum.Material.Glass)
	end
	-- Leuchten im Maul
	add(head, "Part", Vector3.new(W * 0.6, W * 0.12, W * 1.0), CFrame.new(0, -W * 0.08, -W * 1.2), C.Mouth, Enum.Material.Neon)

	-- Unterkiefer (dreht sich um das Gelenk)
	local jawPivot = CFrame.new(0, -W * 0.22, -W * 0.35)
	local function addJaw(size: Vector3, rest: CFrame, color: Color3, mat: Enum.Material)
		local p = makePart(model, "Part", size, color, mat)
		table.insert(head, { Part = p, Offset = rest, Jaw = true })
	end
	addJaw(Vector3.new(W * 0.86, W * 0.28, W * 1.55), CFrame.new(0, -W * 0.1, -W * 0.8), C.Body, Enum.Material.SmoothPlastic)
	addJaw(Vector3.new(W * 0.7, W * 0.1, W * 1.4), CFrame.new(0, -W * 0.27, -W * 0.75), C.Belly, Enum.Material.SmoothPlastic)
	for side = -1, 1, 2 do
		for t = 0, 1 do
			local p = makePart(model, "WedgePart", Vector3.new(W * 0.1, W * 0.2, W * 0.14), C.Belly, Enum.Material.SmoothPlastic)
			table.insert(head, { Part = p, Offset = CFrame.new(side * W * 0.33, W * 0.12, -W * (1.0 + t * 0.4)), Jaw = true })
		end
	end

	table.insert(segments, { Distance = 0, Scale = 1, Items = head })

	------------------------------------------------------------------
	-- Körpersegmente
	------------------------------------------------------------------
	local offsets = Path.SegmentOffsets(config)
	local spacing = config.SegmentSpacing * S
	for i, d in offsets do
		local u = (i - 1) / math.max(1, #offsets - 1)
		local k = (1 - 0.62 * u ^ 1.3) * (if u < 0.12 then 0.9 + u else 1)
		local w = W * k
		local len = spacing * (1 - 0.55 * u ^ 1.5) * 1.12
		local items: { Item } = {}
		local core = add(items, "Part", Vector3.new(w, w * 0.86, len), CFrame.new(), C.Body, Enum.Material.SmoothPlastic)
		-- helle Rückenplatte, abwechselnd versetzt (Schuppen-Look)
		local alt = if i % 2 == 0 then 1 else -1
		add(items, "Part", Vector3.new(w * 1.06, w * 0.18, len * 0.92), CFrame.new(0, w * 0.47, 0) * CFrame.Angles(math.rad(4 * alt), 0, 0), C.Plate, Enum.Material.SmoothPlastic)
		-- Bauch
		add(items, "Part", Vector3.new(w * 0.8, w * 0.14, len * 0.96), CFrame.new(0, -w * 0.47, 0), C.Belly, Enum.Material.SmoothPlastic)
		-- Rückenkristall
		local spikeH = w * (if i % 2 == 0 then 0.75 else 0.5)
		add(items, "WedgePart", Vector3.new(w * 0.18, spikeH, len * 0.75), CFrame.new(0, w * 0.56 + spikeH / 2, 0), C.Glow, Enum.Material.Neon)
		-- Seitenflossen
		if i % 4 == 2 and u < 0.85 then
			for side = -1, 1, 2 do
				add(items, "Part", Vector3.new(w * 0.9, w * 0.08, len * 0.8), CFrame.new(side * w * 0.85, -w * 0.15, len * 0.1) * CFrame.Angles(0, side * math.rad(25), side * math.rad(-20)), C.Glow, Enum.Material.Glass)
			end
		end
		if i % config.LightEvery == 0 then
			light(core, C.Glow, 16 * S * k, 1.6)
		end
		-- Schwanzflosse
		if i == #offsets then
			add(items, "Part", Vector3.new(W * 2.2, W * 0.12, W * 1.1), CFrame.new(0, 0, W * 0.6), C.Glow, Enum.Material.Glass)
			add(items, "Part", Vector3.new(W * 1.4, W * 0.14, W * 0.6), CFrame.new(0, 0, W * 0.35), C.Glow, Enum.Material.Neon)
		end
		table.insert(segments, { Distance = d, Scale = k, Items = items })
	end

	-- Partikel-Nebel am Kopf (an, wenn er in der Luft ist)
	local att = Instance.new("Attachment")
	att.Position = Vector3.new(0, 0, W * 0.6)
	att.Parent = skull
	local mist = Instance.new("ParticleEmitter")
	mist.Color = ColorSequence.new(C.Belly, C.Glow)
	mist.LightEmission = 0.6
	mist.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 2 * S), NumberSequenceKeypoint.new(1, 6 * S) })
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
		HeadAttachment = att,
		Sway = 1.6 * S,
	}, Body)
	model.Parent = workspace
	return self
end

-- Pro Frame aufrufen. headDistance = Strecke des Kopfes auf der Bahn.
function Body.Update(self: Body, path: Path.Path, headDistance: number, now: number)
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
					jaw = cf * self.JawPivot * CFrame.Angles(-math.rad(38) * open + chomp * open, 0, 0)
				end
				cframes[n] = (jaw :: CFrame) * self.JawPivot:Inverse() * item.Offset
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
