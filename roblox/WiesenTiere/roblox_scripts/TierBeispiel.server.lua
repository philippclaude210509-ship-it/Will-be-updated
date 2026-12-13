--[[
	TierBeispiel (Script in ServerScriptService) - zum Ausprobieren, später löschen.

	1. Vier Tiere erscheinen 45 Studs vom Köder entfernt und werden angelockt
	   (Vögel fliegen hin und landen, die Biene schwebt hin, die anderen laufen).
	2. Nach 15 Sekunden werden sie "gefangen" (statt deinem Netz) und zappeln.
	3. Danach kommen sie in die Base (Teil "TierBase" im Workspace, sonst wird eins gebaut)
	   und laufen dort herum, schnuppern und flattern.
]]

local TierSteuerung = require(script.Parent:WaitForChild("TierSteuerung"))

local NAMEN = { "WiesenSchaf", "WaldEule", "KieselKrabbe", "WiesenBiene", "MoosFuchs", "SunFalcon" }

local spawn = workspace:FindFirstChildOfClass("SpawnLocation")
local mitte = (spawn and spawn.Position or Vector3.zero) + Vector3.new(0, 0, -40)

local koeder = Instance.new("Part")
koeder.Name = "Koeder"
koeder.Size = Vector3.new(2, 1, 2)
koeder.Color = Color3.fromRGB(240, 200, 60)
koeder.Anchored = true
koeder.Position = mitte + Vector3.new(0, 0.5, 0)
koeder.Parent = workspace

task.wait(2)
local tiere = {}
local vorhanden = {}
for _, name in NAMEN do
	if TierSteuerung.gibtEs(name) then
		table.insert(vorhanden, name)
	else
		warn("TierBeispiel: " .. name .. " fehlt in ServerStorage.TierModelle")
	end
end
for i, name in vorhanden do
	local winkel = i / #vorhanden * math.pi * 2
	local start = mitte + Vector3.new(math.cos(winkel) * 45, 0, math.sin(winkel) * 45)
	local tier = TierSteuerung.erschaffen(name, start, mitte - start)
	tier:anlocken(koeder)
	table.insert(tiere, tier)
end

task.wait(15)
for _, tier in tiere do
	tier:fangen() -- hier würde dein Netz treffen
end

task.wait(3)
local base = workspace:FindFirstChild("TierBase")
if not base then
	base = Instance.new("Part")
	base.Name = "TierBase"
	base.Size = Vector3.new(60, 1, 60)
	base.Color = Color3.fromRGB(120, 170, 90)
	base.Anchored = true
	base.Position = mitte + Vector3.new(80, 0, 0)
	base.Parent = workspace
end
for _, tier in tiere do
	tier:inBase(base)
end
