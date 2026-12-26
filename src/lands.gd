class_name Lands
## 1.18.0: Mirefen and Emberfall. Each was one color from shore to shore. What they are made of now is worked out by art_src/art280_lands.py and kept with
## the zones' dressing (data/dress.json); this lays what the dressing alone could not:
##   SKIN    a zone's own look for the grounds every zone has (its open country, its roads, its beaches), when a piece of land is drawn. The land itself
##           knows nothing of it: a road is still "path" to whoever asks.
##   late()  the still water of the fen, the lava and the cliffs of Emberfall. They are laid when everything else is, so nothing a game has already found
##           (chests, springs, dens, all placed by chance on the bare land) moves because of them. What stands in their way keeps dry ground round it.
##   marks   pictures that lie flat (rafts of lily pads, roots, sulfur, stone posts), painted into the ground when it is drawn (assets/world/marks280.png)
##   Mist    the fen's mist: it lies on the water and the mud, under everybody's feet, so people stand out against it.
##   fumes   what the landmarks give off (smoke, steam, marsh lights, sparks): "fumes" in data/scenes/swamp.json and volcanic.json: [[kind, dx, dy, up], ...]
##   DECKS   the boards of the fen and the black slabs of Emberfall, for bridges
##   fit()   what a piece asks for besides. What an entry of data/props.json can say since then: "sheet" the picture it is cut from; "legs" [[dx, dy], ...] the
##           only tiles of it that are solid (a gate, a tree you walk under); "fume" and "hot" for Ambient; and in its "land", which only fit() reads:
##           "still" it stands exactly where it was put; "lies" it is flat and throws no shadow; "reel" [pictures, seconds each]: they are shown by turns;
##           "light" the kind of light it has, "lit" [across, up, how far] where, "lits" more of them, "lit_of" one for each of its looks; "veil": how many
##           pixels over its foot the part begins that thins out while the hero is behind it.
## In a scene, a prop with a fourth word, "wet", is laid exactly there, in water too; "far" is from how many pixels off you can talk to somebody (26).
const SKIN := {
	"swamp": {"swamp": "fen_moss", "meadow": "fen_moss", "forest": "fen_peat", "path": "fen_path", "sand": "fen_mud", "soil": "fen_peat"},
	"volcanic": {"volcanic": "basalt", "barrens": "basalt", "meadow": "fen_moss", "path": "cinder", "sand": "ashfall", "ruin_floor": "black_flags", "soil": "ashfall"}}
const ROOM := 3.4                   # how much ground a place found by chance keeps round it, in tiles

static var _lut := {}               # region number -> what each ground is drawn as there
static func skins(w: World) -> Dictionary:
	if _lut.is_empty():
		for b in SKIN:
			var l := PackedByteArray(); l.resize(256)
			for i in 256: l[i] = i
			for g in SKIN[b]: l[int(w.gi[g])] = int(w.gi[SKIN[b][g]])
			_lut[World.ALLB.find(b)] = l
	return _lut
static func drawn(w: World, i: int) -> int:
	## What a tile is drawn as.
	var l = _lut.get(w.biome[i]); return (l as PackedByteArray)[w.ground[i]] if l != null else w.ground[i]
static func alone(w: World, i: int, v: int) -> int:
	## A tile with nothing like it beside it, and three of the four beside it alike: as those are.
	var l := drawn(w, i - 1); var r := drawn(w, i + 1); var u := drawn(w, i - World.N); var d := drawn(w, i + World.N)
	if l == v or r == v or u == v or d == v: return v
	for a in [l, u]: if w.plain.has(a) and int(a == l) + int(a == r) + int(a == u) + int(a == d) >= 3: return a
	return v
static func base_of(w: World, b: String) -> int:
	## The ground a zone's open country is drawn with (for the top of a cliff).
	var g := String(DB.BIOME[b].ground); return int(w.gi[(SKIN[b] as Dictionary).get(g, g)]) if SKIN.has(b) else int(w.gi[g])

# ------------------------------------------------------------------ bridges
const DECKS := {"swamp": 0, "volcanic": 64}      # where each one's boards begin on assets/world/deck280.png (art_src/art280_land_deck.py)
static var _deck: Image
static func deck_of(w: World, tx0: int, ty0: int) -> Array:
	## The picture a piece of land's bridges are cut from and how far along it, or [] for the boards every other place has.
	if ty0 >= World.OH: return []
	var b: String = World.ALLB[w.biome[(ty0 + 8) * World.N + clampi(tx0 + 8, 0, World.N - 1)]]
	if not DECKS.has(b): return []
	if _deck == null: _deck = DB.t("world/deck280").get_image(); _deck.convert(Image.FORMAT_RGBA8); DB.tex.erase("world/deck280")
	return [_deck, int(DECKS[b])]
static func under_boards(w: World, x: int, y: int) -> int:
	## What a bridge crosses at a tile: water everywhere, but in Emberfall whichever of water and lava there is more of round it.
	if y >= World.OH or World.ALLB[w.biome[clampi(y, 0, World.NH - 1) * World.N + clampi(x, 0, World.N - 1)]] != "volcanic": return 0
	var n := 0; var lava := int(w.gi.lava)
	for dy in range(-4, 5):
		for dx in range(-4, 5):
			if not w.in_world(Vector2i(x + dx, y + dy)): continue
			var g := w.ground_at(Vector2i(x + dx, y + dy)); n += 1 if g == lava else (-1 if g == 0 else 0)
	return lava if n > 0 else 0

# ------------------------------------------------------------------ water, lava and rock laid last
static func late(w: World) -> void:
	marks.clear(); lights.clear()
	for b in SKIN:
		var D: Dictionary = ZonePlan.dress_data().get(b, {}); var zi := w.order.find(b); var y0 := w.zone_y0(zi)
		if D.is_empty(): continue
		for id in D.get("swap", {}):                                  # what the plan set down by the dozen, as the kinds that grow here now
			var L: Array = D.swap[id]
			for q in range(0, L.size(), 2):
				var i := (y0 + int(L[q + 1])) * World.N + int(L[q])
				if not w.placed.has(i) or w.solid_extra.has(i): continue
				if String(id) == "-": w.placed.erase(i)
				else: w.placed[i] = String(id)
		_file_marks(D.get("marks", {}), y0); _file_lights(D.get("lights", []), y0)
		if not D.has("wet"): continue
		var kinds: Dictionary = D.wet; var W := World.N; var H := World.ZH; var on := PackedByteArray(); on.resize(W * H); var names: Array = kinds.keys(); var sunk := {}
		for k in names.size():
			var runs: Array = kinds[names[k]]
			for q in range(0, runs.size(), 3):
				var row := int(runs[q]) * W
				for x in range(int(runs[q + 1]), int(runs[q + 2]) + 1): on[row + x] = k + 1
		# ground for whatever chance put here in this game, and a way to it
		for p in w.pois:
			var tx := int(p.tx); var ty := int(p.ty) - y0
			if tx < 12 or tx >= W - 12 or ty < 6 or ty >= H - 6: continue
			_dry(on, W, H, tx, ty)
		for by in range(y0 / World.BUCKET, (y0 + H - 1) / World.BUCKET + 1):
			for bx in range(0, W / World.BUCKET + 1):
				var x0 := bx * World.BUCKET; var yy := maxi(by * World.BUCKET, y0); var y1 := mini(by * World.BUCKET + World.BUCKET, y0 + H); var x1 := mini(x0 + World.BUCKET, W)
				if x1 <= x0 or y1 <= yy: continue
				for k in names.size():
					var m := PackedByteArray(); m.resize((x1 - x0) * (y1 - yy)); var any := false
					for y in range(yy, y1):
						for x in range(x0, x1):
							if on[(y - y0) * W + x] == k + 1: m[(y - yy) * (x1 - x0) + x - x0] = 1; any = true
					if any: w.plan_mask(x0, yy, x1 - x0, y1 - yy, m, String(names[k]), int(w.rock_g[mini(zi, 10)]))
		for ci in range((y0 / 16 - 1) * World.CW, ((y0 + H) / 16 + 2) * World.CW): if ci >= 0 and ci < w.cgen.size() and ci < World.CW * (World.OH / 16): w.cgen[ci] = 0      # laid out afresh when it is next looked at
static func _dry(on: PackedByteArray, W: int, H: int, tx: int, ty: int) -> void:
	var near := false; var R := int(ceil(ROOM))
	for dy in range(-R, R + 1):
		for dx in range(-R, R + 1):
			if on[(ty + dy) * W + tx + dx] != 0 and Vector2(dx, dy * 1.2).length() <= ROOM: near = true; on[(ty + dy) * W + tx + dx] = 0
	if not near: return
	var best := 99; var way := Vector2i.ZERO                           # out to open ground by the shortest way, three tiles wide
	for d in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1), Vector2i(1, 1), Vector2i(-1, 1), Vector2i(1, -1), Vector2i(-1, -1)]:
		var dry := 0
		for k in range(R, 40):
			var x: int = tx + (d as Vector2i).x * k; var y: int = ty + (d as Vector2i).y * k
			if x < 6 or y < 3 or x >= W - 6 or y >= H - 3: break
			dry = dry + 1 if on[y * W + x] == 0 else 0
			if dry >= 5:
				if k - 5 < best: best = k - 5; way = d
				break
	for k in range(0, best + 1):
		for dy in range(-1, 2): for dx in range(-1, 2): on[(ty + way.y * k + dy) * W + tx + way.x * k + dx] = 0

# ------------------------------------------------------------------ what lies flat
static var marks := {}              # piece of land -> [[picture, x, y, turned round], ...] in pixels of the world
static var _pics := {}              # name -> where it is on the sheet
static var _sheet: Image; static var _turned: Image
static func _file_marks(M: Dictionary, y0: int) -> void:
	if M.is_empty() or not FileAccess.file_exists("res://data/marks280.json"): return
	if _pics.is_empty():
		_pics = DB._json("res://data/marks280.json"); _sheet = DB.t("world/marks280").get_image(); _sheet.convert(Image.FORMAT_RGBA8); _turned = _sheet.duplicate(); _turned.flip_x(); DB.tex.erase("world/marks280")
	for id in M:
		if not _pics.has(id): continue
		var r: Array = _pics[id]; var L: Array = M[id]
		for q in range(0, L.size(), 3):
			var x := int(L[q]); var y := int(L[q + 1]) + y0 * 16; var e := [r, x, y, int(L[q + 2]) == 1]
			for ky in range(y / 256, (y + int(r[3]) - 1) / 256 + 1):
				for kx in range(x / 256, (x + int(r[2]) - 1) / 256 + 1):
					var k := Vector2i(kx, ky)
					if not marks.has(k): marks[k] = []
					marks[k].append(e)
static func paint(img: Image, k: Vector2i) -> void:
	for e in marks.get(k, []):
		var r: Array = e[0]; var src := Rect2i(int(r[0]), int(r[1]), int(r[2]), int(r[3]))
		if e[3]: src.position.x = _sheet.get_width() - src.position.x - src.size.x
		img.blend_rect(_turned if e[3] else _sheet, src, Vector2i(int(e[1]) - k.x * 256, int(e[2]) - k.y * 256))

# ------------------------------------------------------------------ small lights in the ground
static var lights := {}             # piece of land -> [[where, kind, how far], ...]
static func _file_lights(L: Array, y0: int) -> void:
	for q in L:
		var p := Vector2(float(q[0]), float(q[1]) + y0 * 16.0); var k := Vector2i(int(p.x) / 256, int(p.y) / 256)
		if not lights.has(k): lights[k] = []
		lights[k].append([p, String(q[2]), float(q[3])])
static func light_up(w: World, k: Vector2i) -> void:
	for q in lights.get(k, []): w.chunks[k].nodes.append(Lighting.spot(w.light_root, q[1], q[0], q[2]))

# ------------------------------------------------------------------ mist
const MIST := "shader_type canvas_item;
uniform sampler2D noise : filter_linear, repeat_enable;
uniform vec3 tint = vec3(0.80, 0.88, 0.90);
uniform float k = 0.5;
uniform float t = 0.0;
varying vec2 wp;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).xy; }
void fragment() {
	float wet = texture(TEXTURE, UV).r; vec2 q = mod(wp, 8192.0);
	float a = texture(noise, q / vec2(1024.0, 292.0) + vec2(t * 0.0042, t * 0.0016)).r;
	float b = texture(noise, q / vec2(585.0, 146.0) + vec2(-t * 0.0030, t * 0.0024)).g;
	float c = texture(noise, q / vec2(256.0, 93.0) + vec2(t * 0.0056, 0.0)).b;
	float m = smoothstep(0.30, 0.92, a * 0.50 + b * 0.36 + c * 0.14 + (wet - 0.5) * 0.20);
	COLOR = vec4(tint, m * wet * k);
}"
const DAMP := {"water": 1.0, "bridge": 0.9, "fen_mud": 0.72, "fen_peat": 0.30, "fen_moss": 0.16, "fen_path": 0.12}      # how much of it lies on each ground
static var _mist: ShaderMaterial; static var _seen := true
static func mist_mat() -> ShaderMaterial:
	if _mist == null:
		var sh := Shader.new(); sh.code = MIST; _mist = ShaderMaterial.new(); _mist.shader = sh; _mist.set_shader_parameter("noise", WaterFx.mat().get_shader_parameter("noise"))
	return _mist
static func mist(w: World, k: Vector2i) -> Sprite2D:
	## The mist over one piece of the fen: a chart, a dot a tile, of how damp the ground is; the shader blows two layers of cloud over it.
	var fen := World.ALLB.find("swamp"); var S := 22; var tx0 := k.x * 16; var ty0 := k.y * 16; var d := PackedFloat32Array(); d.resize(S * S); var sum := 0.0; var damp := []
	damp.resize(256); damp.fill(0.0)
	for g in DAMP: damp[int(w.gi[g])] = DAMP[g]
	var lut: PackedByteArray = skins(w)[fen]
	for j in S:
		var y := clampi(ty0 + j - 3, 0, World.NH - 1) * World.N
		for i in S:
			var at := y + clampi(tx0 + i - 3, 0, World.N - 1)
			if w.biome[at] == fen: var v: float = damp[lut[w.ground[at]]]; d[j * S + i] = v; sum += v
	if sum < 1.0: return null
	var img := Image.create(18, 18, false, Image.FORMAT_R8)
	for j in 18:
		for i in 18:
			var v := 0.0
			for q in [[0, 0, 0.28], [1, 0, 0.12], [-1, 0, 0.12], [0, 1, 0.12], [0, -1, 0.12], [1, 1, 0.06], [-1, 1, 0.06], [1, -1, 0.06], [-1, -1, 0.06]]: v += d[(j + 2 + int(q[1])) * S + i + 2 + int(q[0])] * float(q[2])
			img.set_pixel(i, j, Color(clampf(v, 0.0, 1.0), 0, 0))
	var s := Sprite2D.new(); s.texture = ImageTexture.create_from_image(img); s.centered = false; s.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR; s.region_enabled = true; s.region_rect = Rect2(1, 1, 16, 16); s.scale = Vector2(16, 16); s.z_index = 2; s.material = mist_mat(); s.add_to_group("fen_mist"); s.visible = w.tone_enabled; return s
static func tick(w: World) -> void:
	## How thick the mist lies: most at dawn, thin at noon, back again at dusk; more of it in fog. (World._process)
	if not _veils.is_empty() and w.player != null: _thin(w)
	_fumes(w)
	if _mist == null: return
	if w.tone_enabled != _seen: _seen = w.tone_enabled; w.get_tree().set_group("fen_mist", "visible", _seen)      # none on Low lighting
	var h := G.hour(); var k := 0.36
	k += 0.30 * clampf(1.0 - absf(h - 6.4) / 3.0, 0.0, 1.0) + 0.16 * clampf(1.0 - absf(h - 20.0) / 3.5, 0.0, 1.0) + (0.16 if w.weather == "fog" else 0.0)
	_mist.set_shader_parameter("k", k); _mist.set_shader_parameter("t", fposmod(Net.beat, 36000.0))

# ------------------------------------------------------------------ what a piece asks for besides
static func fit(w: World, k: Vector2i, s: Sprite2D, p: Dictionary, m: Dictionary) -> void:
	## The last thing done to a piece of these two lands as it is stood in the world (World._spawn_prop).
	var L: Dictionary = m.land; var foot := Vector2(int(p.tx) * World.T + 8, int(p.ty) * World.T + 13)
	if L.has("still"): s.position = foot; s.flip_h = false
	elif int(m.w) >= 64 and String(p.id).begins_with("tree_"): var hj := absi(hash([p.tx, p.ty, 170])); s.position = foot + Vector2(hj % 11 - 5, (hj / 11) % 5 - 2)      # the wide trees stand off the grid as the others do
	if L.has("lies"): for c in s.get_children(): c.queue_free()
	if L.has("light"):
		var at := []
		if L.has("lit_of"): at.append(L.lit_of[posmod(absi(hash([p.ty, p.tx, 171])), (L.lit_of as Array).size())])      # (the look it has: DB.prop_tex)
		elif L.has("lit"): at.append(L.lit)
		for q in at + (L.get("lits", []) as Array): w.chunks[k].nodes.append(Lighting.spot(w.light_root, String(L.light), s.position + Vector2(float(q[0]) * (-1.0 if s.flip_h else 1.0), -float(q[1])), float(q[2])))
	if L.has("veil"): _veils.append([s, Rect2(s.position + s.offset + Vector2(10, 6), Vector2(float(m.w) - 20.0, float(m.h) - float(L.veil) - 6.0))])
	if L.has("reel"):                                                # its pictures lie side by side on its sheet, a column apart
		var tw := s.create_tween().set_loops()
		for i in int(L.reel[0]): tw.tween_callback(s.set_texture.bind(DB.atlas(String(m.get("sheet", "world/props")), Rect2(int(m.x) + i * (int(m.w) + 1), int(m.y), int(m.w), int(m.h))))).set_delay(float(L.reel[1]))

static var _veils := []
static func _thin(w: World) -> void:
	## A crown or a chain over the road: while the hero stands behind it, it is drawn thinner, on his own screen only.
	for i in range(_veils.size() - 1, -1, -1):
		var s = _veils[i][0]
		if not is_instance_valid(s): _veils.remove_at(i); continue
		var p: Vector2 = w.player.position + Vector2(0, -14); var under: bool = w.player.position.y < s.position.y and (_veils[i][1] as Rect2).has_point(p)
		var a: float = move_toward((s as Sprite2D).self_modulate.a, 0.36 if under else 1.0, 0.05)
		if a != s.self_modulate.a: s.self_modulate.a = a

const AIR := ["plume", "steam", "wisps", "boil", "spit"]
static var _aired := {}             # small place -> what Scenes has put up there, once its fumes are with it
static func _fumes(w: World) -> void:
	## A place that Scenes has put up gets its fumes too. They go into the same list, and go when it does.
	for id in Scenes._live:
		var L: Array = Scenes._live[id]
		if is_same(_aired.get(id), L): continue
		_aired[id] = L
		for b in SKIN:
			for s in Scenes.of(b):
				if String(s.id) != String(id): continue
				for f in s.get("fumes", []):
					var e := air(String(f[0]), float(f[3])); e.position = Vector2(int(s.x) + 0.5 + float(f[1]), w.zone_y0(w.order.find(b)) + int(s.y) + 0.75 + float(f[2])) * World.T; w.ents.add_child(e); L.append(e)
static func air(kind: String, up: float) -> Node2D:
	## plume: a column of smoke from something big; steam: the same in white, thinner and quicker; wisps: marsh lights that wander; boil: bubbles on
	## what is in a kettle; spit: gobs of melt thrown up and falling back.
	var h := Node2D.new()
	match kind:
		"plume", "steam":
			var p := Puffs.new(); p.white = kind == "steam"; p.position = Vector2(0, -up); h.add_child(p)
		"wisps": var q := Wisps.new(); q.up = up; h.add_child(q)
		_:
			var c := CPUParticles2D.new(); c.position = Vector2(0, -up); h.add_child(c); c.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE; var g := Gradient.new()
			if kind == "boil":
				c.emission_rect_extents = Vector2(26, 4); c.amount = 9; c.lifetime = 0.9; c.direction = Vector2(0, -1); c.spread = 8.0; c.gravity = Vector2(0, -4); c.initial_velocity_min = 1.0; c.initial_velocity_max = 4.0; c.scale_amount_min = 1.0; c.scale_amount_max = 3.0
				g.set_color(0, FxDraw.c("magic_green", 3, 0.95)); g.set_color(1, FxDraw.c("magic_green", 4, 0.0))
			else:
				c.emission_rect_extents = Vector2(8, 2); c.amount = 8; c.lifetime = 1.1; c.direction = Vector2(0, -1); c.spread = 24.0; c.gravity = Vector2(0, 90); c.initial_velocity_min = 26.0; c.initial_velocity_max = 52.0; c.scale_amount_min = 1.0; c.scale_amount_max = 2.0
				g.set_color(0, FxDraw.c("fire", 4, 1.0)); g.set_color(1, FxDraw.c("ember", 1, 0.9))
			c.color_ramp = g; c.preprocess = c.lifetime
	return h
class Puffs extends Node2D:
	## Smoke in drawn puffs (puff280_0 to 4 on the marks' sheet of its own: assets/world/puffs280.png): each grows a size at a time, leans with the wind and thins out.
	var white := false; var fr := []; var list := []; var left := 0.0
	const SIZE := 32
	func _ready() -> void:
		for i in 5: fr.append(DB.atlas("world/puffs280", Rect2(i * SIZE, SIZE if white else 0, SIZE, SIZE)))
		for k in 9: _add(k / 9.0)
	func _add(age: float) -> void: list.append([Vector2(randf_range(-2.0, 2.0) + 16.0 * age * age * 2.0, -age * (62.0 if white else 92.0)), age, randf_range(0.85, 1.15), randf() < 0.5])
	func _process(dt: float) -> void:
		left -= dt
		if left <= 0.0: left = randf_range(0.42, 0.66); _add(0.0)
		for i in range(list.size() - 1, -1, -1):
			var q: Array = list[i]; q[1] = float(q[1]) + dt / (4.0 if white else 6.0); q[0] = (q[0] as Vector2) + Vector2(3.0 + 9.0 * float(q[1]), -(18.0 if white else 17.0) * float(q[2]) * (1.0 - 0.4 * float(q[1]))) * dt
			if float(q[1]) >= 1.0: list.remove_at(i)
		queue_redraw()
	func _draw() -> void:
		for i in range(list.size() - 1, -1, -1):
			var q: Array = list[i]; var u := float(q[1]); var a := clampf(u * 7.0, 0.0, 1.0) * (1.0 - smoothstep(0.55, 1.0, u)) * (0.62 if white else 0.78)
			draw_texture(fr[clampi(int(pow(u, 0.7) * 5.0), 0, 4)], ((q[0] as Vector2) - Vector2(SIZE, SIZE) * 0.5).round(), Color(1, 1, 1, a))
class Wisps extends Node2D:
	## Three small lights over the water: each floats about its own spot on the shared clock, so everyone sees them in the same place.
	var up := 0.0; var l := []
	func _ready() -> void:
		for i in 3: l.append(Lighting.spot(self, "wisp", Vector2.ZERO, 0.8))
	func _process(_dt: float) -> void:
		for i in 3: var t := Net.beat * (0.21 + i * 0.05) + i * 2.1; (l[i] as Node2D).position = Vector2(sin(t) * 26.0 + sin(t * 2.3 + i) * 9.0, cos(t * 0.8 + i) * 9.0 - up - 8.0 + sin(t * 3.1) * 2.0).round()
		queue_redraw()
	func _draw() -> void:
		for i in 3: var p: Vector2 = (l[i] as Node2D).position; draw_rect(Rect2(p - Vector2(1, 1), Vector2(3, 3)), FxDraw.c("magic_teal", 3, 0.8)); draw_rect(Rect2(p, Vector2(1, 1)), FxDraw.c("magic_teal", 4)); draw_rect(Rect2(p + Vector2(0, 2), Vector2(1, 2)), FxDraw.c("magic_teal", 2, 0.5))
