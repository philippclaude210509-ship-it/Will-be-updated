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
