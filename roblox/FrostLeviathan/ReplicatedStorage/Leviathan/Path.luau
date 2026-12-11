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
