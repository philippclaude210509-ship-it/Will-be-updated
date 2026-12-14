--[[
	TierSteuerung (ModuleScript in ServerScriptService)

	Erschafft Tiere aus ServerStorage > TierModelle und sagt ihnen, was sie tun sollen.
	Bewegt wird nur die unsichtbare Wurzel (weich über AlignPosition); Beine, Flügel usw.
	animiert TierAnimation bei jedem Spieler.

	    local TierSteuerung = require(game.ServerScriptService.TierSteuerung)
	    local schaf = TierSteuerung.erschaffen("WiesenSchaf", Vector3.new(0, 0, 40))
	    schaf:anlocken(koederTeil)         -- läuft (Vögel: fliegt und landet) zum Köder und schnuppert dort
	    schaf:fangen()                     -- zappelt im Netz, bis es etwas Neues tut
	    schaf:inBase(workspace.TierBase)   -- in der Base: herumlaufen, schnuppern, Vögel flattern

	Weitere Befehle (warten, bis sie fertig sind):
	    tier:laufeZu(position, schnell)    tier:fliegeZu(position)
	    tier:schnuppern(sekunden)          tier:flattern(sekunden)
	    tier:stehen(sekunden)              tier:teleport(position, blickrichtung)
	    tier:stopp()                       tier:zerstoeren()
	    TierSteuerung.vonTeil(teil)        -> das Tier, zu dem ein getroffenes Teil gehört (Netz!)
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local ServerStorage = game:GetService("ServerStorage")

local TierRig = require(ReplicatedStorage:WaitForChild("PolarTiere"):WaitForChild("TierRig"))

local TierSteuerung = {}

TierSteuerung.FLUGHOEHE = 14 -- Studs über dem Boden beim Fliegen
TierSteuerung.FISCH_HOEHE = 2 -- schwebende Fische (Leviathan) bleiben so hoch über dem Boden
TierSteuerung.SCHWEBEHOEHE = 2.5 -- Biene
TierSteuerung.FLUG_FAKTOR = 3.5 -- Vögel fliegen so viel schneller, als sie laufen

local modelle = ServerStorage:WaitForChild("TierModelle")
local ordner = workspace:FindFirstChild("Tiere")
if not ordner then
	ordner = Instance.new("Folder")
	ordner.Name = "Tiere"
	ordner.Parent = workspace
end

local alle: { [Model]: any } = {}

---------------------------------------------------------------- Boden finden

local strahl = RaycastParams.new()
strahl.FilterType = Enum.RaycastFilterType.Exclude
strahl.IgnoreWater = false

local function filterErneuern()
	local liste = { ordner }
	for _, p in Players:GetPlayers() do
		if p.Character then
			table.insert(liste, p.Character)
		end
	end
	strahl.FilterDescendantsInstances = liste
end
filterErneuern()
task.spawn(function()
	while true do
		task.wait(1)
		filterErneuern()
	end
end)

local function boden(x: number, z: number, yVorher: number): number?
	local r = workspace:Raycast(Vector3.new(x, yVorher + 8, z), Vector3.new(0, -80, 0), strahl)
	return r and r.Position.Y or nil
end

---------------------------------------------------------------- Tier-Objekt

local Tier = {}
Tier.__index = Tier

function Tier:_zustand(z: string, tempo: number?)
	self.model:SetAttribute("Zustand", z)
	self.model:SetAttribute("Tempo", tempo or 1)
end

function Tier:_neu(): number
	self.token += 1
	self.ziel = nil
	return self.token
end

function Tier:_aktiv(tok: number): boolean
	return self.token == tok and self.model.Parent ~= nil
end

function Tier:_warte(tok: number, sekunden: number): boolean
	local bis = os.clock() + sekunden
	while os.clock() < bis do
		if not self:_aktiv(tok) then
			return false
		end
		task.wait(0.1)
	end
	return self:_aktiv(tok)
end

function Tier:_bodenHoehe(): number
	if self.typ == "insekt" then
		return TierSteuerung.SCHWEBEHOEHE * self.skala
	elseif self.typ == "fisch" then
		return TierSteuerung.FISCH_HOEHE * self.skala
	end
	return 0
end

-- jeden Frame vom Server aufgerufen
function Tier:_schritt(dt: number)
	local p = self.pos
	if self.ziel then
		local d = Vector3.new(self.ziel.X - p.X, 0, self.ziel.Z - p.Z)
		local weg = d.Magnitude
		local schritt = self.geschw * dt
		if weg <= math.max(schritt, 0.05) then
			p = Vector3.new(self.ziel.X, p.Y, self.ziel.Z)
			self.ziel = nil
		else
			local u = d / weg
			p += u * schritt
			-- Krabben laufen seitwärts: Blick quer zur Laufrichtung
			self.blick = self.daten.seitwaerts and Vector3.new(-u.Z, 0, u.X) or u
		end
	end
	local grund = boden(p.X, p.Z, self.grundY) or self.grundY
	self.grundY = grund
	local k = 1 - math.exp(-dt * self.steigen)
	self.hoehe += (self.zielHoehe - self.hoehe) * k
	if math.abs(self.zielHoehe - self.hoehe) < 0.03 then
		self.hoehe = self.zielHoehe
	end
	self.pos = Vector3.new(p.X, grund + self.hoehe, p.Z)
	self.ap.Position = self.pos
	self.ao.CFrame = CFrame.lookAt(Vector3.zero, self.blick)
end

function Tier:_gehe(tok: number, ziel: Vector3, geschw: number): boolean
	local weg = (Vector3.new(ziel.X, 0, ziel.Z) - Vector3.new(self.pos.X, 0, self.pos.Z)).Magnitude
	self.geschw = geschw
	self.ziel = ziel
	local bis = os.clock() + weg / math.max(geschw, 0.1) * 2 + 3
	while self.ziel and self:_aktiv(tok) do
		if os.clock() > bis then
			self.ziel = nil
		end
		task.wait()
	end
	return self:_aktiv(tok)
end

function Tier:_laufen(tok: number, ziel: Vector3, schnell: boolean?): boolean
	if self.typ == "insekt" then
		return self:_fliegen(tok, ziel)
	end
	self:_zustand("Laufen", schnell and 1.7 or 1)
	local ok = self:_gehe(tok, ziel, self.daten.tempo * (schnell and 1.8 or 1))
	if ok then
		self:_zustand("Stehen")
	end
	return ok
end

function Tier:_fliegen(tok: number, ziel: Vector3): boolean
	if self.typ == "insekt" then
		self:_zustand("Fliegen")
		self.zielHoehe = self:_bodenHoehe()
		local ok = self:_gehe(tok, ziel, self.daten.tempo)
		return ok
	end
	if not self.fliegt then
		return self:_laufen(tok, ziel, true)
	end
	-- abheben
	self:_zustand("Fliegen", 1.3)
	self.steigen = 1.4
	self.zielHoehe = TierSteuerung.FLUGHOEHE
	if not self:_warte(tok, 0.6) then
		return false
	end
	self:_zustand("Fliegen")
	self.geschw = self.daten.tempo * TierSteuerung.FLUG_FAKTOR
	self.ziel = ziel
	local bis = os.clock() + 30
	while self.ziel and self:_aktiv(tok) and os.clock() < bis do
		local rest = (Vector3.new(ziel.X, 0, ziel.Z) - Vector3.new(self.pos.X, 0, self.pos.Z)).Magnitude
		if rest < math.max(10, self.hoehe * 1.4) then
			self.zielHoehe = self:_bodenHoehe() -- Landeanflug
			self.steigen = 2.2
		end
		task.wait()
	end
	if not self:_aktiv(tok) then
		return false
	end
	-- landen
	self.ziel = nil
	self.zielHoehe = 0
	self:_zustand("Fliegen", 1.4)
	while self.hoehe > 0.05 and self:_aktiv(tok) do
		task.wait()
	end
	self.steigen = 3
	if self:_aktiv(tok) then
		self:_zustand("Stehen")
	end
	return self:_aktiv(tok)
end

---------------------------------------------------------------- Befehle (warten, bis fertig)

function Tier:laufeZu(ziel: Vector3, schnell: boolean?): boolean
	return self:_laufen(self:_neu(), ziel, schnell)
end

function Tier:fliegeZu(ziel: Vector3): boolean
	return self:_fliegen(self:_neu(), ziel)
end

function Tier:schnuppern(sekunden: number?): boolean
	local tok = self:_neu()
	self:_zustand("Schnuppern")
	if self.typ == "insekt" then
		self.zielHoehe = self:_bodenHoehe() * 0.45
	end
	local ok = self:_warte(tok, sekunden or 3)
	if self.typ == "insekt" then
		self.zielHoehe = self:_bodenHoehe()
	end
	return ok
end

function Tier:flattern(sekunden: number?): boolean
	local tok = self:_neu()
	self:_zustand("Flattern")
	return self:_warte(tok, sekunden or 2)
end

function Tier:stehen(sekunden: number?): boolean
	local tok = self:_neu()
	self:_zustand(self.typ == "insekt" and "Fliegen" or "Stehen")
	return self:_warte(tok, sekunden or 2)
end

function Tier:stopp()
	self:_neu()
	self.zielHoehe = self:_bodenHoehe()
	self:_zustand(self.typ == "insekt" and "Fliegen" or "Stehen")
end

function Tier:teleport(position: Vector3, blick: Vector3?)
	self:_neu()
	local grund = boden(position.X, position.Z, position.Y + 20) or position.Y
	self.grundY = grund
	self.hoehe = self:_bodenHoehe()
	self.zielHoehe = self.hoehe
	if blick and blick.Magnitude > 0 then
		self.blick = Vector3.new(blick.X, 0, blick.Z).Unit
	end
	self.pos = Vector3.new(position.X, grund + self.hoehe, position.Z)
	self.ap.Position = self.pos
	self.ao.CFrame = CFrame.lookAt(Vector3.zero, self.blick)
	self.model:PivotTo(CFrame.lookAt(self.pos, self.pos + self.blick))
end

function Tier:zerstoeren()
	self:_neu()
	alle[self.model] = nil
	self.model:Destroy()
end

---------------------------------------------------------------- Verhalten (laufen im Hintergrund)

local function zielVon(x: Vector3 | BasePart): Vector3
	if typeof(x) == "Instance" then
		return (x :: BasePart).Position
	end
	return x :: Vector3
end

-- Anlocken: zum Köder (Vögel fliegen und landen), dann dort schnuppern, bis man es fängt
function Tier:anlocken(koeder: Vector3 | BasePart)
	local tok = self:_neu()
	task.spawn(function()
		local ziel = zielVon(koeder)
		local von = Vector3.new(self.pos.X, ziel.Y, self.pos.Z)
		local richtung = (von - ziel)
		richtung = richtung.Magnitude > 0.1 and richtung.Unit or Vector3.new(0, 0, 1)
		local halt = ziel + richtung * (self.laenge * 0.5 + 1.5)
		local weit = (von - ziel).Magnitude > 25
		local ok
		if (self.fliegt and weit) or self.typ == "insekt" then
			ok = self:_fliegen(tok, halt)
		else
			ok = self:_laufen(tok, halt, weit)
		end
		-- zum Köder drehen
		if ok then
			local d = Vector3.new(ziel.X - self.pos.X, 0, ziel.Z - self.pos.Z)
			if d.Magnitude > 0.1 then
				self.blick = d.Unit
			end
		end
		while self:_aktiv(tok) do
			self:_zustand("Schnuppern")
			if self.typ == "insekt" then
				self.zielHoehe = self:_bodenHoehe() * 0.45
			end
			if not self:_warte(tok, 2 + math.random() * 2.5) then
				break
			end
			if self.typ == "insekt" then
				self.zielHoehe = self:_bodenHoehe()
			end
			if (self.typ == "vogel" or self.fliegt) and math.random() < 0.3 then
				self:_zustand("Flattern")
			else
				self:_zustand(self.typ == "insekt" and "Fliegen" or "Stehen")
			end
			if not self:_warte(tok, 0.8 + math.random() * 1.5) then
				break
			end
		end
	end)
end

-- Gefangen: anhalten (Vögel fallen auf den Boden) und zappeln
function Tier:fangen()
	self:_neu()
	self.steigen = 6
	self.zielHoehe = 0
	self:_zustand("Gefangen")
end

-- In der Base: herumlaufen, schnuppern, Vögel flattern und fliegen kurze Strecken
function Tier:herumlaufen(bereich: BasePart)
	local tok = self:_neu()
	self.steigen = 3
	self.zielHoehe = self:_bodenHoehe()
	task.spawn(function()
		while self:_aktiv(tok) do
			local rand = math.min(bereich.Size.X, bereich.Size.Z) * 0.1
			local lokal = Vector3.new(
				(math.random() - 0.5) * math.max(bereich.Size.X - rand * 2, 0),
				0,
				(math.random() - 0.5) * math.max(bereich.Size.Z - rand * 2, 0))
			local ziel = bereich.CFrame:PointToWorldSpace(lokal)
			local weg = (Vector3.new(ziel.X, 0, ziel.Z) - Vector3.new(self.pos.X, 0, self.pos.Z)).Magnitude
			local ok
			if self.fliegt and self.typ ~= "insekt" and weg > 18 and math.random() < 0.5 then
				ok = self:_fliegen(tok, ziel)
			else
				ok = self:_laufen(tok, ziel, false)
			end
			if not ok then
				break
			end
			local w = math.random()
			if w < 0.45 then
				self:_zustand("Schnuppern")
				if self.typ == "insekt" then
					self.zielHoehe = self:_bodenHoehe() * 0.45
				end
				ok = self:_warte(tok, 2 + math.random() * 2)
				self.zielHoehe = self:_bodenHoehe()
			elseif w < 0.65 and (self.typ == "vogel" or self.typ == "huepfer" or self.fliegt) then
				self:_zustand("Flattern")
				ok = self:_warte(tok, 1.2 + math.random() * 1.2)
			else
				self:_zustand(self.typ == "insekt" and "Fliegen" or "Stehen")
				ok = self:_warte(tok, 1 + math.random() * 2.5)
			end
			if not ok then
				break
			end
		end
	end)
end

function Tier:inBase(bereich: BasePart)
	local lokal = Vector3.new((math.random() - 0.5) * bereich.Size.X * 0.6, 0, (math.random() - 0.5) * bereich.Size.Z * 0.6)
	self:teleport(bereich.CFrame:PointToWorldSpace(lokal) + Vector3.new(0, bereich.Size.Y / 2, 0))
	self:herumlaufen(bereich)
end

---------------------------------------------------------------- Modul

function TierSteuerung.gibtEs(name: string): boolean
	return modelle:FindFirstChild(name) ~= nil and TierRig.daten(name) ~= nil
end

function TierSteuerung.erschaffen(name: string, position: Vector3, blick: Vector3?)
	local vorlage = modelle:FindFirstChild(name)
	assert(vorlage, "TierSteuerung: ServerStorage.TierModelle." .. name .. " fehlt")
	local daten = TierRig.daten(name)
	assert(daten, "TierSteuerung: keine Tierdaten für " .. name)
	local model = vorlage:Clone() :: Model
	TierRig.bauen(model, name)
	model.Parent = ordner
	local wurzel = model.PrimaryPart :: BasePart
	local skala = model:GetAttribute("Skala") or 1
	local laenge = 0
	for _, t in daten.teile do
		laenge = math.max(laenge, math.abs(t.mitte.Z) + t.groesse.Z / 2)
	end
	local self = setmetatable({
		model = model, name = name, daten = daten, typ = daten.typ, skala = skala,
		fliegt = if daten.fliegt ~= nil then daten.fliegt else (daten.typ == "vogel" or daten.typ == "insekt"),
		laenge = laenge * 2 * skala,
		wurzel = wurzel,
		ap = wurzel:FindFirstChildOfClass("AlignPosition"),
		ao = wurzel:FindFirstChildOfClass("AlignOrientation"),
		pos = position, blick = Vector3.new(0, 0, -1), grundY = position.Y,
		ziel = nil, geschw = 0, hoehe = 0, zielHoehe = 0, steigen = 3, token = 0,
	}, Tier)
	self:teleport(position, blick)
	self:_zustand(self.typ == "insekt" and "Fliegen" or "Stehen")
	pcall(function()
		wurzel:SetNetworkOwner(nil) -- der Server bewegt die Tiere, nicht ein Spieler
	end)
	alle[model] = self
	model.Destroying:Connect(function()
		alle[model] = nil
	end)
	return self
end

function TierSteuerung.vonTeil(teil: Instance?)
	while teil and teil ~= workspace do
		if alle[teil :: any] then
			return alle[teil :: any]
		end
		teil = teil.Parent
	end
	return nil
end

function TierSteuerung.alle()
	local liste = {}
	for _, t in alle do
		table.insert(liste, t)
	end
	return liste
end

RunService.Heartbeat:Connect(function(dt)
	for model, tier in alle do
		if model.Parent then
			tier:_schritt(dt)
		end
	end
end)

return TierSteuerung
