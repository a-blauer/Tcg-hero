class_name BorderLand
extends Node2D
## 1.14.0: what stands along the border of a zone and keeps out whoever has no tool for it (Travel): brambles, wasps, deep mud, spore clouds, a sandstorm,
## ghost fog, lightning, a blizzard. (The river, the cliffs and the lava are ground nobody can walk on: World.BARRIER.) Every game keeps its own hero out
## (`keep`), and only on the way in: nobody is ever shut in on the far side. For whoever has the tool it gives way as they walk, and everyone sees it do so.
const HALF := 4.5                          # half its width, in tiles
const KIND := {"bramble": 0, "wasps": 1, "mire": 2, "spores": 3, "sandstorm": 4, "ghosts": 5, "lightning": 6, "blizzard": 7}      # its row in the sheet
const STEP := {"bramble": 28, "wasps": 48, "mire": 40, "spores": 48, "sandstorm": 48, "ghosts": 48, "lightning": 48, "blizzard": 48}      # how far apart, in pixels
const ROWS := {"bramble": [-3.8, -2.0, -0.2, 1.5, 2.9, 3.9], "mire": [-3.4, -1.7, 0.0, 1.7, 3.4]}
const ROWS_FAR := [-3.5, -1.2, 1.2, 3.6]
const HAZE := {"spores": [Color("a6e08c"), 0.62, 9.0], "sandstorm": [Color("dcae66"), 1.0, 74.0], "ghosts": [Color("c4dcea"), 0.66, 7.0], "blizzard": [Color("f4faff"), 0.80, 92.0], "lightning": [Color("4b3f78"), 0.55, 14.0], "mire": [Color("a5b387"), 0.20, 5.0]}      # its color, how thick, how fast it drifts
var world; var k := -1; var kind := ""; var bits := {}; var flat: Node2D; var t := 0.0; var was := Vector2.INF; var said := 0.0; var heard := 0.0; var open_k := 0.0; var arcs: Array = []; var arc_t := 0.0
func _init(w = null) -> void: world = w; z_index = 34; texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST; visible = false
func _ready() -> void: flat = Node2D.new(); flat.z_index = -18; world.add_child.call_deferred(flat)

# ---- who may pass
static func edge(w, b: int, x: float) -> float: return (w.ridge_y(b, x / 16.0) + HALF) * 16.0      # the south edge of border b, in pixels
func near(p: Vector2) -> int:
	## The border (not the river, the cliffs or the lava) within reach of a place, or -1.
	for b in Travel.TOOLS.size():
		if not world.BARRIER.has(b) and absf(p.y / 16.0 - world.zone_y0(b)) < 48.0: return b
	return -1
func keep(from: Vector2, to: Vector2) -> Vector2:
	## Where a step from one place to another ends for this game's hero: at the south edge of a border they have no tool for.
	if not world.zone.is_empty() or from == Vector2.INF or from.distance_to(to) > 240.0: return to      # underground, or carried off somewhere (a blimp, a bed)
	var gy: float = (world.gate_tile().y + 1.6) * 16.0                          # the dig test: the North Gate is shut, there is nothing to do past it
	if from.y >= gy - 2.0 and to.y < gy:
		if said <= 0.0: said = 7.0; G.toast.emit("The North Gate is closed. Everything you need is under your shop.", "lock"); Sfx.play("thud", 0.7)
		var held := Vector2(to.x, gy); return held if world.free_at(held, Player.RADIUS) else from
	var b := near(to)
	if b < 0 or Travel.mine(Travel.tool_at(b)) or from.y < edge(world, b, from.x) - 2.0: return to
	var e := edge(world, b, to.x)
	if to.y >= e: return to
	_stopped(b); var at := Vector2(to.x, e); return at if world.free_at(at, Player.RADIUS) else from
func _stopped(b: int) -> void:
	if said > 0.0: return
	said = 7.0; G.toast.emit(Travel.need_line(Travel.tool_at(b)), "lock"); Sfx.play("thud", 0.9)

# ---- the board where the road runs into one: the tool it takes, or a check once you have it
var board: Sprite2D; var board_k := -1
func _signs(p: Vector2) -> void:
	var b := -1
	if world.zone.is_empty():
		for i in Travel.TOOLS.size(): if absf(p.y / 16.0 - world.zone_y0(i)) < 60.0: b = i
	if b == board_k: return
	board_k = b
	if board != null and is_instance_valid(board): board.queue_free()
	board = null
	if b < 0: return
	var pt: Vector2i = world.pass_tile(b); var spot := Vector2.INF
	for dx in [3, 4, -3, -4, 5, 6, -5, 7, 8]:
		var x: int = pt.x + int(dx); var half: float = world.barrier_half(b, float(x)) if world.BARRIER.has(b) else HALF; var tl := Vector2i(x, int(ceil(world.ridge_y(b, float(x)) + half)) + 1)
		if world.solid[tl.y * world.N + tl.x] == 0 and not world.ground_at(tl) in [world.gi.path, world.gi.bridge]: spot = Vector2(tl) * 16.0 + Vector2(8, 13); break
	if spot == Vector2.INF: board_k = -1; return                          # that ground is not laid yet: look again
	board = Sprite2D.new(); board.texture = DB.t("world/border_sign"); board.centered = false; board.offset = Vector2(-20, -47); board.position = spot; board.add_child(Atmosphere.shadow(board.texture, board.offset))
	var ic := Sprite2D.new(); ic.texture = Travel.icon(Travel.tool_at(b), 24); ic.centered = false; ic.position = Vector2(-12, -41); board.add_child(ic); world.ents.add_child(board)

# ---- what is seen
func _tex(v: int, o: int) -> AtlasTexture:
	var key := "%s/%d/%d" % [kind, v, o]
	if not _texs.has(key): var a := AtlasTexture.new(); a.atlas = DB.t("world/borders"); a.region = Rect2((v * 3 + o) * 48, int(KIND[kind]) * 56, 48, 56); a.filter_clip = true; _texs[key] = a
	return _texs[key]
static var _texs := {}
func _physics_process(_dt: float) -> void:
	## After the hero has moved (it stands later in the tree than they do): held at the edge.
	if world == null or world.player == null: return
	var p: Vector2 = world.player.position; var now := keep(was, p)
	if now != p: world.player.position = now; world.player.knock = Vector2.ZERO
	was = now
func _process(dt: float) -> void:
	if world == null or world.player == null: return
	said -= dt; heard -= dt; var p: Vector2 = world.player.position
	var b := near(p) if world.zone.is_empty() else -1; var seen := b >= 0 and absf(p.y - world.ridge_y(b, p.x / 16.0) * 16.0) < HALF * 16.0 + 200.0 / minf(1.0, world.cam.zoom.y)
	if not seen or b != k: _clear(); k = b if seen else -1; kind = String(Travel.TOOLS[Travel.tool_at(k)].kind) if k >= 0 else ""; visible = k >= 0
	_signs(p)
	if k < 0: return
	t += dt; _lay(p); _give_way(dt); queue_redraw()
func _clear() -> void:
	for key in bits: if is_instance_valid(bits[key].n): bits[key].n.queue_free()
	bits.clear(); arcs.clear()
func _view() -> Rect2: var c: Vector2 = world.cam.get_screen_center_position(); var h: Vector2 = Vector2(320, 180) / float(world.cam.zoom.x) + Vector2(40, 40); return Rect2(c - h, h * 2.0)
static func _h(a: int, b: int, c: int) -> int: return absi(hash(Vector3i(a, b, c)))
func _lay(_p: Vector2) -> void:
	## Sets out what the camera can see of it, and takes in what it no longer can. Where each piece stands never changes.
	var v := _view(); var st: int = STEP[kind]; var rows: Array = ROWS.get(kind, ROWS_FAR); var want := {}; var firm := not kind in ["bramble", "mire"]
	for i in range(int(floor(v.position.x / st)) - 1, int(ceil(v.end.x / st)) + 2):
		for r in rows.size():
			var q := _h(i, k, r); var at := Vector2(i * st + (r % 2) * st / 2.0 + (q % 13) - 6, 0.0)
			if firm: at.x = floorf(at.x / 16.0) * 16.0 + 8.0
			at.y = (world.ridge_y(k, at.x / 16.0) + float(rows[r])) * 16.0 + ((q >> 5) % 7) - 3
			if firm: at.y = floorf(at.y / 16.0) * 16.0 + 13.0
			if not v.grow(40.0).has_point(at): continue
			var key := Vector2i(i, r); want[key] = true
			if bits.has(key): continue
			var tl: Vector2i = world.tile_of(at)
			if tl.x < 2 or tl.x >= world.N - 2 or world.ground_at(tl) in [world.gi.water, world.gi.lava] or world.solid[tl.y * world.N + tl.x] != 0 and not _mine.has(tl) or firm and world.ground_at(tl) in [world.gi.path, world.gi.bridge]: bits[key] = {"n": null, "at": at, "v": 0, "o": 0, "t": 0.0, "road": world.ground_at(tl) in [world.gi.path, world.gi.bridge]}; continue
			var s := Sprite2D.new(); s.centered = false; s.offset = Vector2(-24, -52); s.position = at.round(); var vr: int = (q >> 9) % 4 if kind != "mire" else int([0, 0, 0, 0, 2, 3, 3, 0, 0, 1, 0, 3][(q >> 9) % 12]); s.flip_h = (q >> 12) % 2 == 1; s.texture = _tex(vr, 0)
			if kind == "mire": s.offset = Vector2(-24, -43); flat.add_child(s)
			else:
				if firm: s.add_child(Atmosphere.shadow(s.texture, s.offset)); _stand(tl)
				world.ents.add_child(s)
			bits[key] = {"n": s, "at": at, "v": vr, "o": 0, "t": 0.0}
	for key in bits.keys():
		if not want.has(key):
			if bits[key].n != null: bits[key].n.queue_free()
			bits.erase(key)
static var _mine := {}      # the tiles its rocks and trees stand on
func _stand(tl: Vector2i) -> void:
	if _mine.has(tl) or world.player.position.distance_to(Vector2(tl) * 16.0 + Vector2(8, 8)) < 18.0: return
	_mine[tl] = true; world.solid[tl.y * world.N + tl.x] = 5
func _through() -> Array:
	## Everyone it is giving way to: my hero with the tool, and any friend who is inside it.
	var out := []; var p: Vector2 = world.player.position
	if Travel.mine(Travel.tool_at(k)) and absf(p.y - world.ridge_y(k, p.x / 16.0) * 16.0) < HALF * 16.0 + 34.0: out.append(p)
	for id in Net.peers:
		var av: Dictionary = Net.peers[id].get("av", {})
		if av.get("p") is Vector2 and absf(av.p.y - world.ridge_y(k, av.p.x / 16.0) * 16.0) < HALF * 16.0 - 2.0: out.append(av.p)
	return out
func _give_way(dt: float) -> void:
	var who := _through(); open_k = move_toward(open_k, 1.0 if not who.is_empty() else 0.0, dt * 2.0)
	for key in bits:
		var b: Dictionary = bits[key]
		if b.n == null: continue
		var d := 1e9
		for w in who: d = minf(d, ((w as Vector2) - b.at + Vector2(0, -2)).length() if kind != "bramble" else Vector2(w.x - b.at.x, (w.y - b.at.y + 4.0) * (1.15 if w.y > b.at.y else 0.62)).length())
		var to := 2 if d < (29.0 if kind == "bramble" else 40.0) else (1 if d < (40.0 if kind == "bramble" else 54.0) else 0); b.t -= dt
		if to == b.o or b.t > 0.0: continue
		if to > b.o:
			b.o += 1; b.t = 0.07
			if kind == "bramble" and b.o == 2:
				world.fx("leaf", 3, b.at + Vector2(0, -10), 0, Color("3f8f5a"), 26.0)
				if heard <= 0.0: heard = 0.16; Sfx.play("snip", randf_range(0.85, 1.15))
		else: b.o -= 1; b.t = 0.5
		b.n.texture = _tex(int(b.v), int(b.o))

func _soft(tex: Texture2D, reg: Rect2, at: Vector2, size: Vector2, col: Color) -> void: draw_texture_rect_region(tex, Rect2(at - size / 2.0, size), reg, col)
func _clear_of(at: Vector2, who: Array, r0: float, r1: float) -> float:
	var a := 1.0
	for w in who: a = minf(a, smoothstep(r0, r1, Vector2(at.x - w.x, (at.y - w.y + 10.0) * 1.3).length()))
	return a
func _draw() -> void:
	if k < 0: return
	var tex := DB.t("world/borders_air"); var v := _view(); var who := _through(); var ci := get_canvas_item(); var lamp := DB.t("fx/light2")
	if HAZE.has(kind):                                                 # soft cloud along the whole of it, thinner at its edges and round whoever has the tool
		var hz: Array = HAZE[kind]; var gap := 40.0; var run: float = t * float(hz[2])
		for i in range(int(floor((v.position.x - run) / gap)) - 2, int(ceil((v.end.x - run) / gap)) + 3):
			for r in 4:
				var q := _h(i, k + 40, r); var at := Vector2(i * gap + run + (q % 40), 0.0); var off := (-3.0 + r * 2.0) * 16.0 + ((q >> 6) % 14) - 7 + sin(t * 0.5 + q % 7) * 4.0
				if kind == "lightning": off = -78.0 + r * 12.0
				at.y = world.ridge_y(k, at.x / 16.0) * 16.0 + off - 8.0; var a: float = float(hz[1]) * (0.55 + 0.45 * sin(t * 0.35 + q % 11)) * _clear_of(at, who, 26.0, 88.0)
				if a > 0.02: _soft(tex, Rect2((q >> 9) % 4 * 96, 0, 96, 48), at, Vector2(150, 72) * (0.8 + 0.4 * ((q >> 3) % 8) / 8.0), Color(hz[0], a * 0.86))
	match kind:
		"sandstorm", "blizzard": _streaks(ci, v, who)
		"wasps": _wasps(tex, who)
		"mire": _bubbles(tex, who)
		"ghosts":
			for w in who: _soft(lamp, Rect2(Vector2.ZERO, lamp.get_size()), w + Vector2(0, -12), Vector2(170, 130), Color(0.55, 1.0, 0.86, 0.34 + 0.05 * sin(t * 5.0)))
			_ghosts(tex, v, who)
		"spores": _motes(ci, v, who)
		"lightning": _arcs(ci, who)
func _streaks(ci: RID, v: Rect2, who: Array) -> void:
	## Sand or snow driven along it.
	var sand := kind == "sandstorm"
	for i in 300:
		var q := _h(i, 7, k); var sp := 150.0 + q % 130; var x := v.position.x + fposmod(float(q % 9973) + t * sp - v.position.x, v.size.x); var u := float((q >> 7) % 100) / 100.0
		var at := Vector2(x, (world.ridge_y(k, x / 16.0) + lerpf(-HALF - 0.6, HALF + 0.2, u)) * 16.0 - 12.0 + sin(t * 3.0 + i) * 5.0)
		if _clear_of(at, who, 20.0, 46.0) < 0.5: continue
		if sand: FxDraw.rect(ci, roundf(at.x), roundf(at.y), 3 + q % 7, 1, FxDraw.c("sand", 7, 0.9) if q % 3 else FxDraw.c("sand", 4, 0.8))
		elif q % 4 == 0: FxDraw.rect(ci, roundf(at.x) - 1, roundf(at.y), 3, 1, Color.WHITE); FxDraw.rect(ci, roundf(at.x), roundf(at.y) - 1, 1, 3, Color.WHITE)
		else: FxDraw.rect(ci, roundf(at.x), roundf(at.y), 2 + q % 4, 1, FxDraw.c("snow", 7, 0.95))
func _wasps(tex: Texture2D, who: Array) -> void:
	## A swarm round every nest. They come at whoever stands in front of them without smoke, and settle where there is smoke.
	var p: Vector2 = world.player.position; var bold := who.is_empty() and absf(p.y - edge(world, k, p.x)) < 44.0
	for w in who:                                                    # the smoke of the smoker, trailing off
		for i in 5: var f := fposmod(t * 0.7 + i * 0.2, 1.0); _soft(tex, Rect2(i % 4 * 96, 0, 96, 48), w + Vector2(sin(t * 1.3 + i * 2.1) * 12.0, -14.0 - f * 26.0), Vector2(52, 30) * (0.6 + f), Color(0.86, 0.88, 0.92, 0.55 * (1.0 - f)))
	for key in bits:
		var b: Dictionary = bits[key]
		if b.n == null and not b.get("road", false): continue
		var calm: bool = int(b.o) == 2 if b.n != null else who.any(func(w): return (w as Vector2).distance_to(b.at) < 40.0); var home: Vector2 = b.at + Vector2(0, -24); var pull := clampf(1.0 - home.distance_to(p) / 110.0, 0.0, 0.8) if bold else 0.0
		for i in 7:
			var q := _h(key.x, key.y, i + 90); var a := t * (1.6 + (q % 100) / 70.0) * (1 if q % 2 else -1) + q % 63; var rr := 12.0 + (q >> 4) % 20
			var at := home + Vector2(cos(a) * rr * 1.25, sin(a * 1.3) * rr * 0.62)
			if pull > 0.0 and i < 5: at = at.lerp(p + Vector2(cos(a * 1.7) * 15.0, -14.0 + sin(a * 1.1) * 12.0), pull)
			if calm: at = b.at + Vector2(cos(float(q)) * 14.0, 3.0 - (q % 4))
			var f := 3 if calm else int(t * 24.0 + i) % 4; draw_set_transform(at.round(), 0.0, Vector2(-1 if (cos(a) > 0) == (q % 2 == 0) else 1, 1)); draw_texture_rect_region(tex, Rect2(-8, -8, 16, 16), Rect2(f * 16, 48, 16, 16))
	draw_set_transform(Vector2.ZERO)
func _bubbles(tex: Texture2D, _who: Array) -> void:
	for key in bits:
		var b: Dictionary = bits[key]
		if b.n == null or int(b.o) == 2: continue
		for i in 2:
			var q := _h(key.x, key.y, i); var f := fposmod(t * 0.45 + (q % 100) / 100.0, 1.0); var turn := int(t * 0.45 + (q % 100) / 100.0); var h := _h(key.x + turn, key.y, i + 5)
			if h % 3 or f > 0.8: continue
			draw_texture_rect_region(tex, Rect2((b.at + Vector2((h >> 4) % 26 - 21, (h >> 9) % 8 - 8)).round(), Vector2(16, 16)), Rect2((10 + int(f * 5.0)) * 16, 48, 16, 16))
func _ghosts(tex: Texture2D, v: Rect2, who: Array) -> void:
	for i in range(int(floor(v.position.x / 62.0)) - 1, int(ceil(v.end.x / 62.0)) + 1):
		for r in 2:
			var q := _h(i, k, r + 60); var x := i * 62.0 + q % 50 + sin(t * 0.6 + q % 9) * 22.0; var at := Vector2(x, (world.ridge_y(k, x / 16.0) + (-2.0 if r == 0 else 2.2)) * 16.0 + sin(t * 1.1 + q % 5) * 7.0 - 16.0); var a := 0.45 + 0.35 * sin(t * 0.8 + q % 17)
			for w in who:                                             # away from the lantern
				var d: Vector2 = at - w - Vector2(0, -12); var l := maxf(1.0, d.length())
				if l < 84.0: at += d / l * (84.0 - l) * 0.9; a *= clampf(l / 84.0, 0.1, 1.0)
			var f := int(t * 7.0 + q % 6) % 6; draw_set_transform(at.round(), 0.0, Vector2(-1 if q % 2 else 1, 1)); draw_texture_rect_region(tex, Rect2(-8, -12, 16, 24), Rect2((4 + f) * 16, 48, 16, 24), Color(1, 1, 1, clampf(a, 0.0, 0.9)))
	draw_set_transform(Vector2.ZERO)
func _motes(ci: RID, v: Rect2, who: Array) -> void:
	for i in 90:
		var q := _h(i, 13, k); var x := v.position.x + fposmod(float(q % 9973) + sin(t * 0.7 + i) * 9.0 - v.position.x, v.size.x); var u := fposmod((q % 100) / 100.0 - t * 0.05, 1.0); var at := Vector2(x, (world.ridge_y(k, x / 16.0) + lerpf(-HALF - 1.0, HALF, u)) * 16.0 - 14.0)
		if _clear_of(at, who, 16.0, 34.0) < 0.5: continue
		FxDraw.rect(ci, roundf(at.x), roundf(at.y), 2 if q % 3 == 0 else 1, 2 if q % 3 == 0 else 1, FxDraw.c("magic_green", 4 if q % 2 else 3, 0.6 + 0.4 * sin(t * 2.0 + i)))
func _arcs(ci: RID, who: Array) -> void:
	## Lightning from spire to spire, and to the rod of whoever carries one: it does them no harm.
	arc_t -= get_process_delta_time()
	if arc_t <= 0.0:
		arc_t = 0.09; arcs = arcs.filter(func(a): return float(a[2]) > t); var tops := []
		for key in bits: if bits[key].n != null: tops.append(bits[key].at + Vector2(0, -44))
		for i in 3:
			if tops.size() < 2: break
			var a: Vector2 = tops.pick_random(); var best := Vector2.INF
			for b in tops: if b != a and b.distance_to(a) < 74.0 and (best == Vector2.INF or randf() < 0.4): best = b
			if best != Vector2.INF: arcs.append([a, best, t + randf_range(0.10, 0.24), randi()])
		for w in who:
			if randf() < 0.5 and not tops.is_empty():
				tops.sort_custom(func(a, b): return a.distance_to(w) < b.distance_to(w)); arcs.append([tops[randi() % mini(3, tops.size())], w + Vector2(5, -31), t + 0.16, randi()])
				if heard <= 0.0: heard = 0.5; Sfx.play("spark", randf_range(0.8, 1.2))
	for w in who: var hh: Vector2 = (w + Vector2(5, -30)).round(); FxDraw.rect(ci, hh.x, hh.y, 1, 17, FxDraw.c("steel", 4)); FxDraw.rect(ci, hh.x + 1, hh.y, 1, 17, FxDraw.c("steel", 1)); FxDraw.rect(ci, hh.x - 1, hh.y - 2, 4, 3, FxDraw.c("copper", 4))
	for a in arcs:
		if float(a[2]) < t: continue
		var from: Vector2 = a[0]; var to: Vector2 = a[1]; var n := maxi(3, int(from.distance_to(to) / 9.0)); var nrm := (to - from).orthogonal().normalized(); var last := from; var sd := int(a[3])
		for i in range(1, n + 1):
			var at := from.lerp(to, float(i) / n) + (nrm * float(_h(i, sd % 977, 3) % 15 - 7) if i < n else Vector2.ZERO)
			FxDraw.line(ci, last, at, Color(0.62, 0.55, 1.0, 0.45), 3); FxDraw.line(ci, last, at, Color(0.96, 0.95, 1.0)); last = at
