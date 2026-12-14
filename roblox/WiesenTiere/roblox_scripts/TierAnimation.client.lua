--[[
	TierAnimation (LocalScript in StarterPlayer > StarterPlayerScripts)

	Bewegt bei jedem Spieler Beine, Flügel, Kopf, Maul, Ohren, Schwanz und Scheren aller
	Tiere mit dem Tag "PolarTier". Was das Tier gerade tut, steht im Attribut "Zustand",
	das der Server (TierSteuerung) setzt:

	  Stehen      atmen, umschauen, mit dem Schwanz wedeln
	  Laufen      Beine im Gang (Vierbeiner diagonal, Hase/Frosch hüpfen, Krabbe/Skorpion trippeln)
	  Schnuppern  Kopf runter, Nase/Maul zuckt (Vögel picken, Krabben zwicken mit den Scheren)
	  Fliegen     Flügelschlag, Beine angezogen (Vögel, Biene, Greif, Wächter, Wyvern)
	  Flattern    am Boden mit den Flügeln schlagen (Vögel), andere hüpfen vor Freude
	  Gefangen    im Netz zappeln

	Typen: vierbeiner, zweibeiner (Golem, Titan: Arme schwingen), huepfer, vogel, insekt,
	achtbeiner, schlange (Körper und Schwanz schlängeln), fisch (schwebt und schwimmt).
	Zusatzteile: Aufzieh-Schlüssel drehen sich, Flammen flackern (mit Licht), Rüssel pendeln.

	Das Attribut "Tempo" (1 = normal) macht die Bewegungen schneller oder langsamer.
]]

local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local ordner = ReplicatedStorage:WaitForChild("PolarTiere")
local TierDaten = require(ordner:WaitForChild("TierDaten"))

local TAG = "PolarTier"
local SICHTWEITE = 300 -- weiter weg wird nicht animiert (spart Leistung)

local TAU = math.pi * 2
local sin, cos, abs, max, rad, floor = math.sin, math.cos, math.abs, math.max, math.rad, math.floor
local NULL = CFrame.identity

local function W(x: number, y: number, z: number): CFrame
	return CFrame.Angles(rad(x), rad(y), rad(z))
end

local function hoch(y: number): CFrame
	return CFrame.new(0, y, 0)
end

type Gelenk = { motor: Motor6D, name: string, art: string, nr: number, seite: number, vorne: boolean, phase: number, cur: CFrame }
type Info = { typ: string, gelenke: { Gelenk }, hoehe: number, versatz: number, hatHals: boolean, zustand: string, seit: number, fliegt: boolean }

local tiere: { [Model]: Info } = {}

-- Teilname -> Art
local function artVon(name: string): string
	for _, a in { "Bein", "Fluegel", "Kopf", "Maul", "Schnabel", "Schwanz", "Ohr", "Schere", "Fuehler", "Auge", "Hals",
		"Stachel", "Koerper", "Arm", "Flosse", "Bauchflosse", "Ruessel", "Schluessel", "Flamme", "Horn", "Geweih" } do
		if name:sub(1, #a) == a then
			return a
		end
	end
	return "Sonst"
end

local function zufall(info: Info, n: number): number
	local x = sin(n * 12.9898 + info.versatz * 78.233) * 43758.5453
	return x - floor(x)
end

---------------------------------------------------------------- Haltungen je Tierart
local vogel: (Info, Gelenk, string, number, number) -> CFrame

-- Teile, die bei allen Tierarten gleich arbeiten (nil = die Tierart entscheidet)
local function zusatz(info: Info, g: Gelenk, z: string, t: number, tempo: number): CFrame?
	local a, s = g.art, g.seite
	if a == "Schluessel" then -- dreht sich immer (schneller beim Laufen)
		local v = (z == "Laufen" or z == "Fliegen") and 240 * tempo or (z == "Gefangen" and 600 or 90)
		return CFrame.Angles(0, 0, rad((t * v) % 360))
	elseif a == "Flamme" then
		return W(5 * sin(t * 9) + 3 * sin(t * 23), 0, 4 * sin(t * 7))
	elseif a == "Horn" or a == "Geweih" then
		return NULL
	elseif a == "Ruessel" then
		if z == "Schnuppern" then
			return W(-22 + 8 * sin(t * 5 + g.nr), 6 * sin(t * 1.3), 0)
		elseif z == "Laufen" or z == "Fliegen" then
			return W(10 * sin(TAU * t * 1.7 * tempo + g.nr), 4 * sin(TAU * t * 0.85 * tempo), 0)
		elseif z == "Gefangen" then
			return W(25 * sin(t * 12 + g.nr), 15 * sin(t * 9), 0)
		elseif z == "Flattern" then
			return W(35 + 10 * sin(t * 8), 0, 0) -- Rüssel hoch: tröten
		end
		return W(4 * sin(t * 1.1 + g.nr), 5 * sin(t * 0.7), 0)
	elseif a == "Arm" then
		if z == "Laufen" then
			return W(-24 * sin(TAU * (t * 1.5 * tempo + g.phase)), 0, 0)
		elseif z == "Schnuppern" then
			return W(-25 + 8 * sin(t * 3 + g.phase * TAU), 0, s * 6)
		elseif z == "Gefangen" then
			return W(40 * sin(t * 11 + g.phase * TAU), 0, s * (20 + 15 * sin(t * 9)))
		elseif z == "Flattern" then
			return W(-120 + 25 * sin(t * 9), 0, s * 15) -- Arme hoch: jubeln
		elseif z == "Fliegen" then
			return W(10, 0, s * 25)
		end
		return W(3 * sin(t * 1.4 + g.phase * TAU), 0, s * 2 * sin(t * 1.1))
	elseif (a == "Flosse" or a == "Bauchflosse") and info.typ ~= "fisch" then
		return W(0, 0, s * (6 + 6 * sin(t * (z == "Laufen" and 6 or 2.5))))
	elseif a == "Fluegel" and info.typ ~= "vogel" and info.typ ~= "insekt" then
		return vogel(info, g, z, t, tempo)
	elseif a == "Bein" and z == "Fliegen" and info.fliegt and info.typ ~= "vogel" and info.typ ~= "insekt" then
		return W(g.vorne and 35 or -40, 0, 0)
	end
	return nil
end
-- Alle Winkel in Grad. X = nicken (positiv hebt die Vorderseite), Y = drehen,
-- Z = seitlich kippen (bei Flügeln: positiv * seite = nach außen/oben).

local function vierbeiner(info: Info, g: Gelenk, z: string, t: number, tempo: number): CFrame
	local a, h = g.art, info.hoehe
	if z == "Laufen" or z == "Fliegen" then
		local f = 1.7 * tempo
		local w = TAU * t * f
		if a == "Koerper" then
			return hoch(abs(sin(w)) * h * 0.025) * W(0, 0, 2 * sin(w))
		elseif a == "Bein" then
			return W(28 * sin(TAU * (t * f + g.phase)), 0, 0)
		elseif a == "Kopf" then
			return W(4 * sin(2 * w), 3 * sin(w), 0)
		elseif a == "Schwanz" then
			return W(0, 16 * sin(w + g.nr), 0)
		elseif a == "Ohr" then
			return W(-8 + 4 * sin(2 * w), 0, 0)
		elseif a == "Hals" then
			return W(3 * sin(2 * w), 0, 0)
		end
	elseif z == "Schnuppern" then
		if a == "Hals" then
			return W(-25, 0, 0)
		elseif a == "Koerper" then
			return hoch(-h * 0.02) * W(-4, 0, 0)
		elseif a == "Kopf" then
			return W(-30 + 3 * sin(t * 14), 18 * sin(t * 0.9), 0)
		elseif a == "Maul" then
			return W(-(4 + 4 * sin(t * 16)), 0, 0)
		elseif a == "Schwanz" then
			return W(0, 15 * sin(t * 6 + g.nr), 0)
		elseif a == "Ohr" then
			return W(12, 0, 0)
		elseif a == "Bein" and g.vorne then
			return W(6, 0, 0)
		end
	elseif z == "Gefangen" then
		if a == "Koerper" then
			return W(6 * sin(t * 13), 0, 9 * sin(t * 11))
		elseif a == "Bein" then
			return W(35 * sin(t * 16 + g.phase * TAU), 0, 0)
		elseif a == "Kopf" then
			return W(10 * sin(t * 9), 25 * sin(t * 7), 0)
		elseif a == "Maul" then
			return W(-15 - 8 * sin(t * 12), 0, 0)
		elseif a == "Schwanz" then
			return W(0, 30 * sin(t * 15), 0)
		elseif a == "Ohr" then
			return W(-25, 0, 0)
		end
	elseif z == "Flattern" then -- Freudensprung
		local q = abs(sin(t * 7))
		if a == "Koerper" then
			return hoch(q * h * 0.18)
		elseif a == "Bein" then
			return W((g.vorne and 20 or -20) * q, 0, 0)
		elseif a == "Schwanz" then
			return W(10, 25 * sin(t * 14), 0)
		elseif a == "Kopf" then
			return W(8 * q, 0, 0)
		end
	else -- Stehen
		if a == "Koerper" then
			return hoch(sin(t * 2) * h * 0.008)
		elseif a == "Kopf" then
			return W(3 * sin(t * 0.6), 12 * sin(t * 0.45) + 6 * sin(t * 1.3), 0)
		elseif a == "Schwanz" then
			return W(0, 8 * sin(t * 2.2 + g.nr), 0)
		elseif a == "Ohr" then
			return (t % 4 < 0.3) and W(15 * sin(t * 40), 0, 0) or NULL
		elseif a == "Maul" then
			return (t % 6 < 0.6) and W(-6 * abs(sin(t * 10)), 0, 0) or NULL
		end
	end
	return NULL
end

local function huepfer(info: Info, g: Gelenk, z: string, t: number, tempo: number): CFrame
	local a, h = g.art, info.hoehe
	if z == "Laufen" or z == "Fliegen" or z == "Flattern" then
		local dauer = 0.6 / tempo
		local p = (t / dauer) % 1
		local u = p < 0.62 and p / 0.62 or nil -- Flugphase 0..1
		local b = u and sin(math.pi * u) or 0
		if a == "Koerper" then
			if u then
				return hoch(b * h * 0.35) * W(14 * cos(math.pi * u), 0, 0)
			end
			return hoch(-h * 0.02) * W(-3, 0, 0)
		elseif a == "Bein" then
			if g.vorne then
				return W(35 * b, 0, 0)
			end
			return u and W(-45 * b, 0, 0) or W(8, 0, 0)
		elseif a == "Ohr" then
			return W(-22 * b, 0, 0)
		elseif a == "Kopf" then
			return W(-6 * b, 0, 0)
		elseif a == "Schwanz" then
			return W(10 * b, 0, 0)
		end
		return NULL
	end
	return vierbeiner(info, g, z, t, tempo)
end

vogel = function(info: Info, g: Gelenk, z: string, t: number, tempo: number): CFrame
	local a, s, h = g.art, g.seite, info.hoehe
	if z == "Fliegen" then
		local f = 2.6 * tempo
		local w = TAU * t * f
		if a == "Fluegel" then
			return W(0, 0, s * (50 + 45 * sin(w)))
		elseif a == "Bein" then
			return W(-55, 0, 0)
		elseif a == "Koerper" then
			return hoch(-sin(w) * h * 0.03) * W(-6, 0, 0)
		elseif a == "Schwanz" then
			return W(6 * sin(w + 1), 0, 0)
		elseif a == "Kopf" then
			return W(8, 0, 0)
		elseif a == "Hals" then
			return W(-12, 0, 0)
		end
	elseif z == "Flattern" then
		local w = TAU * t * 3.5
		if a == "Fluegel" then
			return W(0, 0, s * (40 + 45 * sin(w)))
		elseif a == "Koerper" then
			return hoch(abs(sin(w)) * h * 0.05)
		elseif a == "Kopf" then
			return W(10, 0, 0)
		elseif a == "Schwanz" then
			return W(8 * sin(w), 0, 0)
		end
	elseif z == "Laufen" then
		local f = 1.8 * tempo
		local w = TAU * t * f
		if a == "Bein" then
			return W(25 * sin(TAU * (t * f + g.phase)), 0, 0)
		elseif a == "Koerper" then
			return hoch(abs(sin(w)) * h * 0.02) * W(0, 0, 4 * sin(w))
		elseif a == "Kopf" or a == "Hals" then
			return W(6 * sin(2 * w), 0, 0)
		elseif a == "Fluegel" then
			return W(0, 0, s * 8)
		elseif a == "Schwanz" then
			return W(0, 6 * sin(w), 0)
		end
	elseif z == "Schnuppern" then -- picken
		local q = (t / 1.2) % 1
		local p = q < 0.35 and sin(math.pi * q / 0.35) or 0
		if a == "Hals" then
			return W(-40 * p, 0, 0)
		elseif a == "Kopf" then
			return W(info.hatHals and -15 * p or -45 * p, 10 * sin(t * 0.8), 0)
		elseif a == "Koerper" then
			return info.hatHals and NULL or W(-12 * p, 0, 0)
		elseif a == "Schnabel" then
			return W(-12 * p, 0, 0)
		elseif a == "Schwanz" then
			return W(10 * p, 0, 0)
		elseif a == "Fluegel" then
			return W(0, 0, s * 4)
		end
	elseif z == "Gefangen" then
		if a == "Fluegel" then
			return W(0, 0, s * (45 + 40 * sin(t * 30)))
		elseif a == "Kopf" then
			return W(10 * sin(t * 9), 30 * sin(t * 7), 0)
		elseif a == "Bein" then
			return W(30 * sin(t * 16 + g.phase * TAU), 0, 0)
		elseif a == "Schnabel" then
			return W(-15 - 8 * sin(t * 12), 0, 0)
		elseif a == "Koerper" then
			return W(0, 0, 8 * sin(t * 11))
		end
	else -- Stehen: ruckartig umschauen wie ein Vogel
		if a == "Kopf" then
			local n = floor(t / 1.7)
			return W(4 * (zufall(info, n + 7) - 0.5), 70 * (zufall(info, n) - 0.5), 0)
		elseif a == "Koerper" then
			return hoch(sin(t * 2) * h * 0.008)
		elseif a == "Fluegel" then
			return W(0, 0, s * (2 + 2 * sin(t * 1.5)))
		elseif a == "Schwanz" then
			return W(3 * sin(t * 1.2), 0, 0)
		elseif a == "Hals" then
			return W(3 * sin(t * 0.8), 0, 0)
		end
	end
	return NULL
end

local function insekt(info: Info, g: Gelenk, z: string, t: number, tempo: number): CFrame
	local a, s, h = g.art, g.seite, info.hoehe
	local neig = (z == "Laufen" or z == "Fliegen") and -10 or (z == "Schnuppern" and -18 + 4 * sin(t * 8) or 0)
	if z == "Gefangen" then
		if a == "Fluegel" then
			return W(0, 0, s * 40 * sin(t * TAU * 14))
		elseif a == "Koerper" then
			return W(8 * sin(t * 17), 0, 10 * sin(t * 13))
		elseif a == "Bein" then
			return W(30 * sin(t * 20 + g.phase * TAU), 0, 0)
		end
		return NULL
	end
	if a == "Fluegel" then
		return W(0, 0, s * (10 + 30 * sin(t * TAU * 9 * tempo)))
	elseif a == "Koerper" then
		return hoch(sin(t * 3) * h * 0.06) * W(neig, 0, 0)
	elseif a == "Bein" then
		return W(8 * sin(t * 4 + g.phase * TAU), 0, 0)
	elseif a == "Fuehler" then
		return W(6 * sin(t * 5) + (z == "Schnuppern" and -15 or 0), 0, s * 4 * sin(t * 3))
	elseif a == "Kopf" then
		return z == "Schnuppern" and W(-10, 0, 0) or NULL
	elseif a == "Schwanz" then
		return W(4 * sin(t * 2), 0, 0)
	end
	return NULL
end

local function achtbeiner(info: Info, g: Gelenk, z: string, t: number, tempo: number): CFrame
	local a, s, h = g.art, g.seite, info.hoehe
	if z == "Laufen" or z == "Fliegen" then
		local f = 2.4 * tempo
		local w = TAU * t * f
		if a == "Bein" then
			local x = TAU * (t * f + g.phase)
			return W(0, 18 * sin(x), s * 12 * max(0, cos(x)))
		elseif a == "Koerper" then
			return hoch(abs(sin(2 * w)) * h * 0.015)
		elseif a == "Schere" then
			return W(4 * sin(w), 0, 0)
		elseif a == "Auge" then
			return W(5 * sin(t * 3), 0, 0)
		elseif a == "Schwanz" then
			return W(3 * sin(w + g.nr * 0.6), 3 * sin(t * 1.3 + g.nr * 0.5), 0)
		elseif a == "Stachel" then
			return W(5 * sin(w + 3), 0, 0)
		end
	elseif z == "Schnuppern" then
		if a == "Schere" then
			return W(6, s * (-10 + 14 * abs(sin(t * 4))), 0)
		elseif a == "Koerper" then
			return hoch(-h * 0.02) * W(-4, 0, 0)
		elseif a == "Auge" then
			return W(8 * sin(t * 6), 0, s * 6 * sin(t * 5))
		elseif a == "Schwanz" then
			return W(-5 + 4 * sin(t * 3 + g.nr * 0.6), 0, 0)
		elseif a == "Stachel" then
			return W(-8 + 6 * sin(t * 3), 0, 0)
		end
	elseif z == "Gefangen" then
		if a == "Bein" then
			return W(0, 25 * sin(t * 18 + g.phase * TAU), s * 15 * sin(t * 14))
		elseif a == "Schere" then
			return W(10 * sin(t * 8), s * 20 * sin(t * 10), 0)
		elseif a == "Schwanz" or a == "Stachel" then
			return W(12 * sin(t * 9 + g.nr), 0, 0)
		elseif a == "Koerper" then
			return W(0, 0, 6 * sin(t * 12))
		elseif a == "Auge" then
			return W(10 * sin(t * 14), 0, 0)
		end
	else -- Stehen (auch Flattern)
		if a == "Schere" then
			return W(0, s * 6 * sin(t * 1.2), 0)
		elseif a == "Auge" then
			return W(4 * sin(t * 1.7), 0, s * 3 * sin(t * 1.1))
		elseif a == "Schwanz" then
			return W(2 * sin(t * 1.5 + g.nr * 0.6), 2 * sin(t * 0.9 + g.nr * 0.5), 0)
		elseif a == "Stachel" then
			return W(4 * sin(t * 1.5 + 3), 0, 0)
		elseif a == "Koerper" then
			return hoch(sin(t * 2) * h * 0.008)
		end
	end
	return NULL
end

-- Schlange: Körper, Hals und Schwanzglieder schlängeln mit Phasenversatz
local function schlange(info: Info, g: Gelenk, z: string, t: number, tempo: number): CFrame
	local a, h = g.art, info.hoehe
	if z == "Laufen" or z == "Fliegen" then
		local w = TAU * t * 1.2 * tempo
		if a == "Koerper" then
			return W(0, 6 * sin(w), 0)
		elseif a == "Schwanz" then
			return W(0, 22 * sin(w - g.nr * 0.9), 0)
		elseif a == "Hals" then
			return W(4 * sin(2 * w), -8 * sin(w + 0.8), 0)
		elseif a == "Kopf" then
			return W(0, 6 * sin(w + 1.6), 0)
		end
	elseif z == "Schnuppern" then
		if a == "Hals" then
			return W(-15, 10 * sin(t * 0.9), 0)
		elseif a == "Kopf" then
			return W(-10 + 4 * sin(t * 10), 12 * sin(t * 0.7), 0)
		elseif a == "Maul" then
			return W(-(5 + 8 * abs(sin(t * 12))), 0, 0)
		elseif a == "Schwanz" then
			return W(0, 8 * sin(t * 3 - g.nr), 0)
		end
	elseif z == "Gefangen" then
		if a == "Koerper" then
			return W(0, 0, 8 * sin(t * 11))
		elseif a == "Schwanz" then
			return W(0, 35 * sin(t * 13 + g.nr), 0)
		elseif a == "Hals" then
			return W(15 * sin(t * 9), 20 * sin(t * 7), 0)
		elseif a == "Maul" then
			return W(-22 - 8 * sin(t * 12), 0, 0)
		end
	elseif z == "Flattern" then -- aufrichten und zischen
		local q = abs(sin(t * 6))
		if a == "Hals" then
			return W(10 * q, 0, 0)
		elseif a == "Maul" then
			return W(-20 * q, 0, 0)
		elseif a == "Schwanz" then
			return W(0, 25 * sin(t * 8 + g.nr), 0)
		end
	else
		if a == "Koerper" then
			return hoch(sin(t * 2) * h * 0.006)
		elseif a == "Hals" then
			return W(3 * sin(t * 0.7), 8 * sin(t * 0.5), 0)
		elseif a == "Kopf" then
			return W(0, 10 * sin(t * 0.4), 0)
		elseif a == "Schwanz" then
			return W(0, 6 * sin(t * 1.5 + g.nr), 0)
		elseif a == "Maul" then
			return (t % 5 < 0.5) and W(-10 * abs(sin(t * 14)), 0, 0) or NULL
		end
	end
	return NULL
end

-- Fisch (schwebt): Schwanz schlägt, Flossen rudern, Maul schnappt
local function fisch(info: Info, g: Gelenk, z: string, t: number, tempo: number): CFrame
	local a, s, h = g.art, g.seite, info.hoehe
	local schnell = z == "Laufen" or z == "Fliegen"
	local w = TAU * t * (schnell and 1.4 * tempo or (z == "Gefangen" and 3 or 0.6))
	if a == "Koerper" then
		if z == "Gefangen" then
			return W(8 * sin(t * 11), 0, 12 * sin(t * 9))
		end
		return hoch(sin(t * 1.3) * h * 0.04) * W(2 * sin(t * 0.9), 0, 3 * sin(w * 0.5))
	elseif a == "Schwanz" then
		return W(0, (z == "Gefangen" and 35 or (schnell and 20 or 10)) * sin(w - g.nr * 0.8), 0)
	elseif a == "Flosse" or a == "Bauchflosse" then
		local b = a == "Bauchflosse" and 1 or 0
		return W(0, 0, s * ((schnell and 14 or 6) + (schnell and 20 or 10) * sin(w + b)))
	elseif a == "Kopf" then
		if z == "Schnuppern" then
			return W(-8 + 4 * sin(t * 6), 12 * sin(t * 0.8), 0)
		end
		return W(2 * sin(t * 0.8), 5 * sin(t * 0.6), 0)
	elseif a == "Maul" then
		if z == "Schnuppern" then
			return W(-(8 + 12 * abs(sin(t * 5))), 0, 0)
		elseif z == "Gefangen" then
			return W(-25 - 10 * sin(t * 12), 0, 0)
		elseif z == "Flattern" then
			return W(-30 * abs(sin(t * 4)), 0, 0)
		end
		return (t % 5 < 0.8) and W(-12 * abs(sin(t * 4)), 0, 0) or NULL
	end
	return NULL
end

local HALTUNG = {
	vierbeiner = vierbeiner, zweibeiner = vierbeiner, huepfer = huepfer, vogel = vogel, insekt = insekt,
	achtbeiner = achtbeiner, schlange = schlange, fisch = fisch,
}

---------------------------------------------------------------- Tiere an- und abmelden

local function warteAufTeil(model: Model, name: string): BasePart?
	local bis = os.clock() + 15
	while os.clock() < bis and model.Parent do
		local p = model:FindFirstChild(name, true)
		if p and p:IsA("BasePart") and p:FindFirstChild("Gelenk") then
			return p
		end
		task.wait(0.2)
	end
	return nil
end

local function anmelden(model: Instance)
	if not model:IsA("Model") or tiere[model] then
		return
	end
	task.spawn(function()
		local name = model:GetAttribute("TierName")
		local daten = name and TierDaten[name]
		if not daten then
			return
		end
		local skala = model:GetAttribute("Skala") or 1
		local info: Info = {
			typ = daten.typ, gelenke = {}, hoehe = 1, versatz = math.random() * 100,
			hatHals = false, zustand = "Stehen", seit = os.clock(),
			fliegt = if daten.fliegt ~= nil then daten.fliegt else (daten.typ == "vogel" or daten.typ == "insekt"),
		}
		local oben = 0
		for _, t in daten.teile do
			oben = max(oben, (t.mitte.Y + t.groesse.Y / 2) * skala)
			local p = warteAufTeil(model, t.name)
			local motor = p and p:FindFirstChild("Gelenk")
			if p and t.name:sub(1, 6) == "Flamme" and not p:FindFirstChildOfClass("PointLight") then
				local licht = Instance.new("PointLight") -- Irrlicht-Flamme leuchtet
				licht.Color = Color3.fromRGB(120, 255, 210)
				licht.Range = 8 * skala
				licht.Brightness = 1.5
				licht.Parent = p
			end
			if motor and motor:IsA("Motor6D") then
				local art = artVon(t.name)
				table.insert(info.gelenke, {
					motor = motor, name = t.name, art = art,
					nr = tonumber(t.name:match("%d+")) or 1,
					seite = t.gelenk.X >= 0 and 1 or -1, -- +X = rechte Seite des Tiers
					vorne = t.name:sub(1, 5) == "BeinV",
					phase = t.phase or 0, cur = NULL,
				})
				if art == "Hals" then
					info.hatHals = true
				end
			end
		end
		info.hoehe = oben
		if model.Parent then
			tiere[model] = info
		end
	end)
end

for _, m in CollectionService:GetTagged(TAG) do
	anmelden(m)
end
CollectionService:GetInstanceAddedSignal(TAG):Connect(anmelden)
CollectionService:GetInstanceRemovedSignal(TAG):Connect(function(m)
	tiere[m] = nil
end)

---------------------------------------------------------------- jedes Bild

RunService.PreSimulation:Connect(function(dt: number)
	local kamera = workspace.CurrentCamera
	local jetzt = os.clock()
	local k = 1 - math.exp(-dt * 12) -- weiches Überblenden zwischen Zuständen
	for model, info in tiere do
		if not model.Parent then
			tiere[model] = nil
			continue
		end
		local wurzel = model.PrimaryPart
		if not wurzel or (kamera and (wurzel.Position - kamera.CFrame.Position).Magnitude > SICHTWEITE) then
			continue
		end
		local zustand = model:GetAttribute("Zustand") or "Stehen"
		local tempo = model:GetAttribute("Tempo") or 1
		if zustand ~= info.zustand then
			info.zustand = zustand
			info.seit = jetzt
		end
		local haltung = HALTUNG[info.typ] or vierbeiner
		local t = jetzt + info.versatz
		for _, g in info.gelenke do
			local ziel = zusatz(info, g, zustand, t, tempo) or haltung(info, g, zustand, t, tempo)
			if g.art == "Schluessel" then
				g.cur = ziel -- dreht sich gleichmäßig weiter (kein Überblenden über 360°)
			else
				g.cur = g.cur:Lerp(ziel, k)
			end
			g.motor.Transform = g.cur
		end
	end
end)
