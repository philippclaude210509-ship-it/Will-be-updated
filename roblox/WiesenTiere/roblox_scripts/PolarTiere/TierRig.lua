--[[
	TierRig (ModuleScript in ReplicatedStorage > PolarTiere)

	Macht aus einem importierten Tier-Modell (Koerper, Kopf, BeinVR, FluegelL ...) ein
	bewegliches Tier:
	  * ein unsichtbares Teil "Wurzel" (Mitte unten, schaut nach vorne) als PrimaryPart
	  * ein Motor6D "Gelenk" in jedem Teil, genau am Gelenkpunkt aus TierDaten
	  * AlignPosition / AlignOrientation "Halt" an der Wurzel, damit der Server das Tier
	    weich bewegen kann (TierSteuerung)
	  * Attribute TierName, Typ, Skala, Zustand, Tempo und das Tag "PolarTier"

	Die Animationen selbst spielt TierAnimation (LocalScript) bei jedem Spieler ab.
]]

local CollectionService = game:GetService("CollectionService")

local TierDaten = require(script.Parent:WaitForChild("TierDaten"))

local TierRig = {}
TierRig.TAG = "PolarTier"

local function findeTeil(model: Instance, name: string): BasePart?
	local p = model:FindFirstChild(name, true)
	if p and p:IsA("BasePart") then
		return p
	end
	return nil
end

function TierRig.daten(name: string)
	return TierDaten[name]
end

-- Name des Tiers: Attribut "TierName" oder Modellname (ohne ".fbx" / ".glb")
function TierRig.nameVon(model: Instance): string
	local n = model:GetAttribute("TierName")
	if typeof(n) == "string" then
		return n
	end
	return (model.Name:gsub("%.fbx$", ""):gsub("%.glb$", ""))
end

function TierRig.bauen(model: Model, name: string?): Model
	local tierName = name or TierRig.nameVon(model)
	local daten = TierDaten[tierName]
	assert(daten, "TierRig: keine Tierdaten für '" .. tostring(tierName) .. "'")
	if model:FindFirstChild("Wurzel") then
		return model -- schon fertig
	end

	local koerper = findeTeil(model, "Koerper")
	assert(koerper, tierName .. ": Teil 'Koerper' fehlt. Beim Import darf das Modell nicht zu einem Mesh zusammengefasst werden.")
	local kd
	for _, t in daten.teile do
		if t.name == "Koerper" then
			kd = t
		end
	end

	-- Maßstab aus der Größe des Körpers (falls das Modell beim Import skaliert wurde)
	local skala = koerper.Size.Magnitude / kd.groesse.Magnitude
	local erwartet = kd.groesse * skala
	if (koerper.Size - erwartet).Magnitude > 0.08 * erwartet.Magnitude then
		warn(("TierRig: %s - Koerper hat Größe %s, erwartet %s. Wurde das Modell gedreht importiert?"):format(
			tierName, tostring(koerper.Size), tostring(erwartet)))
	end
	-- Ursprung des Tiers (Mitte unten), gleich ausgerichtet wie der Körper
	local basis = koerper.CFrame * CFrame.new(-kd.mitte * skala)

	local wurzel = Instance.new("Part")
	wurzel.Name = "Wurzel"
	wurzel.Size = Vector3.new(1, 1, 1) * math.max(0.4, skala)
	wurzel.Transparency = 1
	wurzel.CanCollide = false
	wurzel.CanTouch = false
	wurzel.CanQuery = false
	wurzel.Anchored = false
	wurzel.CFrame = basis
	wurzel.Parent = model
	model.PrimaryPart = wurzel

	local teile: { [string]: BasePart } = { Wurzel = wurzel }
	for _, t in daten.teile do
		local p = findeTeil(model, t.name)
		if p then
			teile[t.name] = p
		else
			warn("TierRig: " .. tierName .. " - Teil '" .. t.name .. "' fehlt")
		end
	end

	for _, t in daten.teile do
		local p = teile[t.name]
		if p then
			local eltern = teile[t.eltern] or wurzel
			p.Anchored = false
			p.CanCollide = false
			p.CanTouch = false
			p.Massless = true
			local gelenkCF = basis * CFrame.new(t.gelenk * skala)
			local motor = Instance.new("Motor6D")
			motor.Name = "Gelenk"
			motor.Part0 = eltern
			motor.Part1 = p
			motor.C0 = eltern.CFrame:ToObjectSpace(gelenkCF)
			motor.C1 = p.CFrame:ToObjectSpace(gelenkCF)
			motor.Parent = p
		end
	end

	-- Alles, was sonst noch im Modell steckt (z. B. ein Namensschild), fest anschweißen
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") and d ~= wurzel and not d:FindFirstChild("Gelenk") then
			d.Anchored = false
			d.CanCollide = false
			d.Massless = true
			local w = Instance.new("WeldConstraint")
			w.Part0 = wurzel
			w.Part1 = d
			w.Parent = d
		end
	end

	-- Halter: der Server setzt nur Position und Blickrichtung, die Physik bewegt weich dorthin
	local a = Instance.new("Attachment")
	a.Name = "Halt"
	a.Parent = wurzel
	local ap = Instance.new("AlignPosition")
	ap.Name = "Halt"
	ap.Mode = Enum.PositionAlignmentMode.OneAttachment
	ap.Attachment0 = a
	ap.ApplyAtCenterOfMass = true
	ap.MaxForce = 1e7
	ap.Responsiveness = 40
	ap.Position = basis.Position
	ap.Parent = wurzel
	local ao = Instance.new("AlignOrientation")
	ao.Name = "Halt"
	ao.Mode = Enum.OrientationAlignmentMode.OneAttachment
	ao.Attachment0 = a
	ao.MaxTorque = 1e7
	ao.Responsiveness = 20
	ao.CFrame = basis.Rotation
	ao.Parent = wurzel

	model:SetAttribute("TierName", tierName)
	model:SetAttribute("Typ", daten.typ)
	model:SetAttribute("Skala", skala)
	model:SetAttribute("Zustand", "Stehen")
	model:SetAttribute("Tempo", 1)
	CollectionService:AddTag(model, TierRig.TAG)
	return model
end

return TierRig
