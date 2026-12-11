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
