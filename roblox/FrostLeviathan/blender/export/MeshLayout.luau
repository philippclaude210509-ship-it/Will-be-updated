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
