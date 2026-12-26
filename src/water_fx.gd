class_name WaterFx
## 1.17.0: living water. Every piece of ground with water in it lays its own sheet under itself: one shader for all of them, told by a small
## chart (one dot a tile) how far each spot is from land. From that come the shallows, the deep, the lines of foam that run up to the shore,
## and the waves; the colors are the zone's own. Lava and cave pools are laid the same way.
## What the land shows to the water (its bank) and the holes the pools need are cut in World._bake.

const REACH := 5                    # how far from land the chart counts, in tiles
## Which row of the ramp a place's water takes.
const ROW := {"meadow": 0, "city": 0, "arena": 0, "steppe": 0, "forest": 1, "autumn": 2, "coast": 3, "desert": 3, "swamp": 4, "fungal": 5, "barrens": 2, "volcanic": 2, "crystal": 6, "tundra": 7, "cave": 8, "lava": 9,
	"swamp!": 10, "swamp~": 11}      # 1.18.0: Mirefen's water under the open sky (the pools of its dungeon keep the old one), and where it thins out into the sea
const NONE := 20                    # 1.18.0: a tile that belongs to the other sheet: lava and water on one piece of land
## The bank a ground shows where it ends above water: [lit, mid, dark]. A beach has none: it runs down wet.
const BANK := {"sand": ["cfae78", "b8925e", "a58961"], "desert": ["c98f4e", "a87038", "8a5a30"], "tundra": ["c9dcec", "9db8d2", "7a96b4"], "volcanic": ["4a3a44", "352a34", "231e26"], "crystal": ["6a5aa8", "4c4086", "312c5f"],
	"fungal": ["4a5a5e", "35474e", "22343a"], "swamp": ["5a5236", "443e2a", "2e2c1e"], "path": ["8a6442", "6b4a2f", "4d3424"], "cave_floor": ["5e5c66", "474650", "33323c"], "soil": ["5a3a2a", "442a1e", "2e1c14"], "ice": ["d8ecf8", "a8c8e0", "7a9ab2"],
	"fen_mud": ["4c444e", "3d363f", "2f2932"], "fen_moss": ["5c573a", "4c462b", "312912"], "fen_peat": ["4e3528", "40291d", "27120b"], "fen_path": ["6d664b", "5c573a", "3e371e"], "basalt": ["4c4452", "38323e", "27222e"], "causeway": ["4c4452", "38323e", "18141e"], "crust": ["38323e", "27222e", "18141e"], "ashfall": ["746c74", "5f5660", "3d363f"], "cinder": ["69616d", "4c4452", "27222e"], "black_flags": ["4c4452", "38323e", "18141e"]}
const EARTH := ["8a6240", "6b4a2f", "4d3424"]

const CODE := "shader_type canvas_item;
uniform sampler2D noise : filter_linear, repeat_enable;
uniform sampler2D ramps : filter_nearest, repeat_disable;
uniform float still = 0.0;
varying vec2 wp;
vec3 ramp(float lv, float row) { return texelFetch(ramps, ivec2(int(clamp(lv, 0.0, 5.0)), int(row)), 0).rgb; }
float h21(vec2 p) { p = fract(p * vec2(0.1031, 0.1130)); p += dot(p, p.yx + 33.33); return fract((p.x + p.y) * p.x); }
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).xy; }
void fragment() {
	vec2 p = floor(wp); vec2 uv = (floor(UV / TEXTURE_PIXEL_SIZE * 16.0) + vec2(0.5)) * TEXTURE_PIXEL_SIZE / 16.0;
	float d = texture(TEXTURE, uv).r * 6.5 - 0.5;                // tiles from land
	vec2 q = mod(p, 4096.0); vec2 wob = (texture(noise, q / 220.0).rg - vec2(0.5)) * 34.0;
	float row = floor(texelFetch(TEXTURE, ivec2(clamp((uv / TEXTURE_PIXEL_SIZE * 16.0 + wob) / 16.0, vec2(0.0), vec2(17.0))), 0).g * 20.0 + 0.5);      // whose water it is: two zones meet along a wandering line
	if (row > 19.0) { discard; }
	float hot = row == 9.0 ? 1.0 : 0.0;
	float t = still > 0.5 ? 0.0 : floor(TIME * 8.0) / 8.0 * (1.0 - 0.55 * hot);
	vec2 b0 = texture(noise, q / 256.0).rg; vec2 n1 = texture(noise, q * vec2(1.0, 1.7) / 256.0 + vec2(t * 0.012, t * 0.007)).rg;
	vec2 n2 = texture(noise, q * vec2(1.0, 1.7) / 204.8 + vec2(-t * 0.009, t * 0.011)).rg;
	float e = d + (b0.g - 0.5) * 1.5 + (n1.r - 0.5) * 0.35;       // the bands wander, and breathe a little
	float lv = e < 0.62 ? 3.0 : (e < 1.55 ? 2.0 : (e < 3.3 ? 1.0 : 0.0));
	float net = abs(n1.r - n2.g); float lee = abs(texture(noise, (q + vec2(0.0, -2.0)) * vec2(1.0, 1.7) / 256.0 + vec2(t * 0.012, t * 0.007)).r - texture(noise, (q + vec2(0.0, -2.0)) * vec2(1.0, 1.7) / 204.8 + vec2(-t * 0.009, t * 0.011)).g);
	float thin = mix(0.004, 0.028, smoothstep(2.9, 0.4, e));      // light through shallow water: a net of bright lines, thinner out in the deep
	float w = lv;
	if (net < thin && b0.r > 0.36) { w = lv + 1.0; }
	else if (lee < thin && b0.r > 0.36 && lv < 2.5) { w = lv - 0.0; if (lv > 0.5) { w = lv - 1.0; } }
	vec3 c = ramp(min(w, 4.0), row);
	// the crests: small arcs that rise and sink in open water
	vec2 cell = floor(q / vec2(44.0, 26.0)); float r1 = h21(cell); float ph = fract(t * 0.16 + r1 * 7.0);
	vec2 o = q - cell * vec2(44.0, 26.0) - vec2(8.0 + r1 * 24.0, 6.0 + fract(r1 * 17.0) * 14.0); float half_w = 2.0 + 6.0 * sin(ph * 3.1416);
	if (r1 > 0.42 && e > 1.4 && ph < 0.96 && abs(o.x) <= half_w) {
		float y = floor(o.x * o.x / 22.0);
		if (o.y == y) { c = ramp(lv + 1.0, row); }
		else if (o.y == y + 1.0 && abs(o.x) < half_w - 1.0) { c = ramp(lv - 1.0, row); }
	}
	// foam: lines that come in and thin out as they reach the shore
	bool fen = row == 10.0;                                        // 1.18.0: Mirefen: black water that hardly moves
	if (fen) {
		c = ramp(lv, row);
		float ring = abs(n1.r - b0.g); if (ring < 0.006 && lv < 2.5 && b0.r > 0.42) { c = ramp(lv + 1.0, row); }      // what little stirs it
		if (d < 0.34 + (b0.g - 0.5) * 0.4) { c = ramp(4.0, row); }
		if (d < 0.14 + (b0.g - 0.5) * 0.2) { c = ramp(5.0, row); }
		float sky = texture(noise, q * vec2(1.0, 5.0) / vec2(310.0, 900.0) + vec2(t * 0.0022, 0.0)).g; if (lv < 1.5 && sky > 0.66 && mod(p.y, 3.0) < 1.0) { c = ramp(lv + 1.0, row); }      // the sky in it, in long still strokes
		// duckweed: in rafts by the shore and out in the middle of the smaller pools, broken up at the edges
		vec2 leaf = floor(q / 2.0); float gr = h21(leaf); float wd = texture(noise, q / 190.0 + vec2(0.31, 0.13)).r * 0.62 + texture(noise, q / 71.0 + vec2(t * 0.0009, 0.2)).g * 0.38 + (gr - 0.5) * 0.13 + smoothstep(2.6, 0.4, d) * 0.10;
		if (wd > 0.60 && d > 0.10) { c = gr > 0.74 ? vec3(0.541, 0.651, 0.290) : (gr > 0.30 ? vec3(0.408, 0.510, 0.224) : vec3(0.314, 0.471, 0.176)); if (wd < 0.625) { c = gr > 0.5 ? c * 0.82 : ramp(lv, row); } }
	}
	if (hot < 0.5 && !fen) {
		float f = fract(d * 0.62 + t * 0.085 + (n1.g - 0.5) * 0.45 + b0.r * 0.5); float gate = n2.r + (d < 0.8 ? 0.10 : 0.0);
		if (d > 0.04 && d < 1.7 && f < 0.085 && gate > 0.50) { c = ramp(d < 0.95 ? 5.0 : 4.0, row); }
		if (d <= 0.30 + (n2.g - 0.5) * 0.30) { c = ramp(4.0, row); if (d <= 0.10 + (n1.g - 0.5) * 0.22) { c = ramp(5.0, row); } }
	} else if (!fen) {                                              // lava: plates of crust drift on it, and it glows brightest where they part
		float crust = texture(noise, q / 128.0 + vec2(t * 0.006, t * 0.003)).r;
		if (crust > 0.60) { c = ramp(crust > 0.63 ? 0.0 : 1.0, row); if (crust > 0.72) { c = ramp(0.0, row) * 0.82; } }
		if (d < 0.35 + (b0.r - 0.5) * 0.3) { c = ramp(5.0, row); }
	}
	// a glint now and then
	vec2 gc = floor(q / 30.0); float g1 = h21(gc + 9.0); vec2 go = q - gc * 30.0 - vec2(4.0 + g1 * 20.0, 4.0 + fract(g1 * 31.0) * 20.0); float gp = fract(t * 0.23 + g1 * 11.0);
	if (hot < 0.5 && g1 > 0.62 && gp < 0.10 && e > 0.5) { float a = abs(go.x) + abs(go.y); if (a == 0.0 || (a == 1.0 && gp > 0.025 && gp < 0.075)) { c = ramp(5.0, row); } }
	// duckweed on a fen: still, in drifts
	if (row == 4.0) {
		float wd = texture(noise, q / 150.0 + vec2(0.3, 0.1)).r + (h21(floor(q / 2.0)) - 0.5) * 0.16;
		if (wd > 0.62) { c = vec3(0.33, 0.44, 0.20); if (h21(floor(q / 2.0) + 3.0) > 0.62) { c = vec3(0.45, 0.57, 0.25); } }
	}
	COLOR = vec4(c, 1.0);
}"
## [deep, open, mid, shallow, pale, foam] for each row.
const RAMPS := [
	["1f4f86", "286199", "3a7bb0", "5fa5c6", "9dd0dc", "ecfaf8"],      # 0 the Greenlands' rivers and the sea by the town
	["1d5068", "27667a", "39868c", "62ab9f", "a3d2bd", "e6f7ea"],      # 1 Thornwood
	["2b4c70", "386289", "50809c", "7fa9b0", "b9cdc2", "f3f0df"],      # 2 Emberleaf, the Barrens
	["17649a", "2280b0", "3aa6c0", "74cdc9", "b4e6d8", "f6fdf3"],      # 3 Saltwind Coast
	["24413a", "2d5246", "3c674f", "577f58", "83a16e", "bcd19a"],      # 4 Mirefen
	["1c3a6c", "264f86", "3573a4", "4fa9bd", "84dccf", "cffaea"],      # 5 Sporehollow
	["2f3a8c", "4152a6", "5d7cc2", "8fb0de", "c3d6f2", "f6f4ff"],      # 6 Glimmer Highlands
	["34628e", "467ba4", "6a9dbf", "a0c8dc", "d2e8f2", "ffffff"],      # 7 Frostreach
	["101f3c", "172c4e", "234663", "38697c", "68a0a4", "b2dcd6"],      # 8 pools underground
	["5a1a12", "8f2a12", "d24a16", "f07a22", "f9a93a", "ffe58a"]]      # 9 lava (crust, crust's edge, then hotter and hotter)
const MORE := [["0e1a20", "14272c", "1f3a3a", "37543f", "5c7350", "8a9a66"],      # 10 Mirefen out of doors
	["14394f", "1c4e64", "2c6c76", "548f86", "8cb79c", "dbe9c9"]]      # 11 the sea off its shore

static var _mat: ShaderMaterial
static func mat() -> ShaderMaterial:
	if _mat != null: return _mat
	var sh := Shader.new(); sh.code = CODE; _mat = ShaderMaterial.new(); _mat.shader = sh
	var img := Image.create(128, 128, false, Image.FORMAT_RGBA8); var two := []
	for i in 2:
		var fn := FastNoiseLite.new(); fn.seed = 71 + i * 40; fn.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH; fn.frequency = 0.034 if i == 0 else 0.026; fn.fractal_type = FastNoiseLite.FRACTAL_FBM; fn.fractal_octaves = 2
		var ni := fn.get_seamless_image(128, 128, false, false, 0.2, true); ni.convert(Image.FORMAT_L8); two.append(ni)
	for y in 128: for x in 128: img.set_pixel(x, y, Color((two[0] as Image).get_pixel(x, y).r, (two[1] as Image).get_pixel(x, y).r, 0.0, 1.0))
	_mat.set_shader_parameter("noise", ImageTexture.create_from_image(img))
	var rows: Array = RAMPS + MORE; var ri := Image.create(6, rows.size(), false, Image.FORMAT_RGBA8)
	for r in rows.size(): for c in 6: ri.set_pixel(c, r, Color(String(rows[r][c])))
	_mat.set_shader_parameter("ramps", ImageTexture.create_from_image(ri)); return _mat

static func quiet(on: bool) -> void:
	## Lighting on Low: the water lies still (the cheapest it can be).
	mat().set_shader_parameter("still", 1.0 if on else 0.0)

static func sheet(w, k: Vector2i, liquids: Array, place := "") -> Sprite2D:
	## The water of one piece of land: a sprite of its own size, whose picture is a chart, a dot a tile: how far it is from land, and whose water it is
	## (the zone's, or `place`: "cave", "lava").
	var tx0 := k.x * 16; var ty0 := k.y * 16; var S := 18 + REACH * 2; var dist := PackedFloat32Array(); dist.resize(S * S)
	var N: int = w.N; var NH: int = w.NH; var boards: int = w.gi.bridge; var wet: int = liquids[0]
	for q in 9: w._need(clampi(tx0 + (q % 3 - 1) * 16, 0, N - 1), clampi(ty0 + (q / 3 - 1) * 16, 0, NH - 1))      # the land round it is laid out first
	var gr: PackedByteArray = w.ground
	for j in S:
		var y := clampi(ty0 + j - 1 - REACH, 0, NH - 1) * N
		for i in S:
			var v := gr[y + clampi(tx0 + i - 1 - REACH, 0, N - 1)]
			if v == wet or v == boards: dist[j * S + i] = 99.0
	for j in S:                                                      # two sweeps: what is nearer comes from above and the left, then from below and the right
		for i in S:
			var at := j * S + i; var d := dist[at]
			if d == 0.0: continue
			if i > 0: d = minf(d, dist[at - 1] + 1.0)
			if j > 0:
				d = minf(d, dist[at - S] + 1.0)
				if i > 0: d = minf(d, dist[at - S - 1] + 1.4)
				if i < S - 1: d = minf(d, dist[at - S + 1] + 1.4)
			dist[at] = d
	for j in range(S - 1, -1, -1):
		for i in range(S - 1, -1, -1):
			var at := j * S + i; var d := dist[at]
			if d == 0.0: continue
			if i < S - 1: d = minf(d, dist[at + 1] + 1.0)
			if j < S - 1:
				d = minf(d, dist[at + S] + 1.0)
				if i > 0: d = minf(d, dist[at + S - 1] + 1.4)
				if i < S - 1: d = minf(d, dist[at + S + 1] + 1.4)
			dist[at] = d
	var img := Image.create(18, 18, false, Image.FORMAT_RG8)
	for j in 18:
		var y := clampi(ty0 + j - 1, 0, NH - 1); var west := INF; var east := 0.0
		for i in 18:
			var x := clampi(tx0 + i - 1, 0, N - 1)
			var whose: String = place if place != "" else String(w.ALLB[Lands.look(w, y * N + x)])
			if whose == "swamp" and place == "":                     # 1.18.0: the fen's black water runs a little way out to sea, thins, and is gone
				if west == INF: west = w._west(y); east = w._east(y)
				var out: float = -minf(x - west, east - x) - w.n_land.get_noise_2d(x, y) * 9.0; whose = "swamp!" if out < 4.0 else ("swamp~" if out < 9.0 else "coast")
			var row := float(ROW.get(whose, 0)) / 20.0
			if wet != 0 and gr[y * N + x] == 0: row = NONE / 20.0
			img.set_pixel(i, j, Color(clampf(dist[(j + REACH) * S + i + REACH] / 6.5, 0.0, 1.0), row, 0))
	var s := Sprite2D.new(); s.texture = ImageTexture.create_from_image(img); s.centered = false; s.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	s.region_enabled = true; s.region_rect = Rect2(1, 1, 16, 16); s.scale = Vector2(16, 16); s.position = Vector2(tx0, ty0) * 16.0; s.material = mat()
	return s

static func bank(ground: String) -> Array: return BANK.get(ground, EARTH)
