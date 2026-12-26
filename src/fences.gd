class_name Fences
## 1.18.0: how every fence out of doors is drawn: yard fences (fence_, fencev_), camp walls (wall_, wallv_) and their gates (gate_), pens (pen_, corral), rows of
## sharpened stakes (spikes), field hedges (hedge0 to 3) and field gates. They are laid as they always were, tile by tile, and what is solid is what it was: only
## the picture is chosen here, for each tile by what stands next to it. A fence runs across, up and down or slantwise, turns its corners, ends in a post, and
## has a gate wherever a stretch is left open, each zone in its own stuff. The pictures and where each hangs are art_src/art280_fences.py's.
const N := 1; const NE := 2; const E := 4; const SE := 8; const S := 16; const SW := 32; const W := 64; const NW := 128
const WAY := {1: Vector2i(0, -1), 2: Vector2i(1, -1), 4: Vector2i(1, 0), 8: Vector2i(1, 1), 16: Vector2i(0, 1), 32: Vector2i(-1, 1), 64: Vector2i(-1, 0), 128: Vector2i(-1, -1)}
const BACK := {1: 16, 16: 1, 4: 64, 64: 4}
const STRAIGHT := {17: 1, 68: 64, 34: 2, 136: 128}      # a run with nothing but its two neighbors: which way to look for where it began
const RING := [Vector2i(2, 0), Vector2i(-2, 0), Vector2i(3, 0), Vector2i(-3, 0), Vector2i(0, 1), Vector2i(0, -1), Vector2i(1, 1), Vector2i(-1, 1), Vector2i(1, -1), Vector2i(-1, -1), Vector2i(2, 1), Vector2i(-2, 1), Vector2i(2, -1), Vector2i(-2, -1), Vector2i(3, 1), Vector2i(-3, 1), Vector2i(3, -1), Vector2i(-3, -1)]
const T := 16

static var _d := {}                 # data/fences.json
static var _kinds := {}             # prop id -> what it is, as kind() says
static var _town := {}              # the tiles of Inkhaven's farm fences: the town sets its own props down

static func data() -> Dictionary:
	if _d.is_empty(): _d = DB._json("res://data/fences.json")
	return _d

static func kind(id: String) -> String:
	## f a yard fence, w a camp's wall, g its gate, p a pen, s sharpened stakes, h a hedge, d a field's gate, and nothing for everything else.
	if not _kinds.has(id):
		var k := ""
		if id == "fence" or id.begins_with("fence_") or id.begins_with("fencev_"): k = "f"
		elif id.begins_with("wall_") or id.begins_with("wallv_"): k = "w"
		elif id.begins_with("gate_"): k = "g"
		elif id.begins_with("pen_") or id == "corral": k = "p"
		elif id == "spikes": k = "s"
		elif id in ["hedge0", "hedge1", "hedge2", "hedge3"]: k = "h"
		elif id == "field_gate": k = "d"
		_kinds[id] = k
	return _kinds[id]

static func zone_of(w: World, id: String, t: Vector2i) -> String:
	## Whose way of building: the name says it (fence_coast), or the zone it stands in does.
	var z := id.get_slice("_", 1) if id.contains("_") else ""
	return z if DB.BIOME.has(z) else w.biome_at(Vector2(t.x * T + 8, t.y * T + 8))

# ------------------------------------------------------------------ what stands next to it
static func _id(w: World, t: Vector2i) -> String: return String(w.placed.get(t.y * World.N + t.x, ""))
static func _fence_at(w: World, t: Vector2i) -> bool: return _town.has(t) or kind(_id(w, t)) == "f"
static func _hedge_at(w: World, t: Vector2i) -> bool: return kind(_id(w, t)) == "h"
static func _wall_at(w: World, t: Vector2i) -> bool:
	## A camp's wall comes in lengths of three tiles, set down by the middle one (wall_) or the one nearest you (wallv_); a watchtower takes it on.
	for o in [0, 1, -1]: if _id(w, t + Vector2i(o, 0)).begins_with("wall_"): return true
	for o in 3: if _id(w, t + Vector2i(0, o)).begins_with("wallv_"): return true
	for o in [Vector2i.ZERO, Vector2i(-1, 0), Vector2i(0, 1), Vector2i(-1, 1)]: if _id(w, t + o).begins_with("tower_"): return true
	return false
static func _is(w: World, k: String, t: Vector2i) -> bool: return _fence_at(w, t) if k == "f" else (_hedge_at(w, t) if k == "h" else _wall_at(w, t))
static func _orth(w: World, k: String, t: Vector2i) -> int:
	var n := 0
	for b in [N, E, S, W]: if _is(w, k, t + WAY[b]): n += 1
	return n
static func arms(w: World, k: String, t: Vector2i) -> int:
	## Which of its eight neighbors a tile of fence is joined to. A slanting join is only where two ends meet across a corner nobody filled in.
	var m := 0; var own := -1
	for b in WAY:
		var d: Vector2i = WAY[b]
		if not _is(w, k, t + d): continue
		if d.x != 0 and d.y != 0:
			if _is(w, k, t + Vector2i(d.x, 0)) or _is(w, k, t + Vector2i(0, d.y)): continue
			if own < 0: own = _orth(w, k, t)
			if own > 1 or _orth(w, k, t + d) > 1: continue
		m |= b
	return m

static func piece(w: World, k: String, st: String, t: Vector2i) -> String:
	## The piece for a tile: "<arms>:<post or not><look>", or "<arms>:g1", "g2" for the two sides of a gate.
	var have: Dictionary = data().sets[st]; var m := arms(w, k, t)
	if BACK.has(m) and have.has("%d:g1" % m):                          # an end: with another end facing it two or three tiles off, there is a gate between them
		var d: Vector2i = WAY[BACK[m]]
		for g in [2, 3]:
			if _is(w, k, t + d) or (g == 3 and _is(w, k, t + d * 2)): break
			if _is(w, k, t + d * g): if arms(w, k, t + d * g) == int(BACK[m]): return "%d:g%d" % [m, 2 if m == W or m == N else 1]
	if STRAIGHT.has(m):
		var every := int(data().every[st]); var post := 0
		if every < 50:                                                   # posts stand a few tiles apart, counted from where the run begins
			var b: Vector2i = WAY[STRAIGHT[m]]; var n := 1
			while n < 64 and arms(w, k, t + b * n) == m: n += 1
			post = 1 if n % every == 0 else 0
		var look := absi(hash([t.x, t.y, 280])) % int(data().looks)
		for q in ["%d:%d%d" % [m, post, look], "%d:%d0" % [m, post], "%d:00" % m]: if have.has(q): return q
	if have.has("%d:10" % m): return "%d:10" % m
	for b in [NE, SE, SW, NW, N, S, E, W]:                               # a join nobody drew: leave out one arm at a time
		if m & b and have.has("%d:10" % (m & ~b)): return "%d:10" % (m & ~b)
	m &= N | E | S | W; return "%d:10" % m if have.has("%d:10" % m) else "0:10"

static func ways(w: World, t: Vector2i) -> Array:
	## Which way a ring of stakes goes on from one of its places: to the nearest on either side. [] for a row that stands alone.
	var c := []
	for d in RING: if _id(w, t + d) == "spikes": c.append([absf(d.x) + absf(d.y) * 1.5, d.x, d.y])
	c.sort(); var out := []
	for q in c:
		var d := Vector2(q[1], q[2]).normalized()
		if out.all(func(o): return Vector2(o).normalized().dot(d) < 0.35): out.append(Vector2i(int(q[1]), int(q[2])))
		if out.size() == 2: break
	out.sort(); return out

# ------------------------------------------------------------------ standing it there
static func _sprite(st: String, key: String, t: Vector2i, shift := Vector2.ZERO) -> Sprite2D:
	## A piece where it belongs: measured from the corner of its tile, sorted by the middle of it like everything else that stands there.
	var m: Array = data().sets[st][key]; var id := "fence:%s:%s" % [st, key]
	if not DB.tex.has(id): DB.tex[id] = DB.atlas("world/fences", Rect2(m[0], m[1], m[2], m[3]))
	var s := Sprite2D.new(); s.texture = DB.tex[id]; s.centered = false; s.position = Vector2(t.x * T + 8, t.y * T + 13); s.offset = Vector2(float(m[4]) - 8.0, float(m[5]) - 13.0) + shift
	s.set_meta("fence", st + "|" + key); return s
static func _lit(w: World, s: Sprite2D, nodes: Array) -> void:
	## The lanterns and fires on a gate.
	var l: Array = data().lights.get(String(s.get_meta("fence")), [])
	for i in range(1, l.size() - 1, 2):
		var sp := Lighting.spot(w.light_root, String(l[0]), s.position + s.offset + Vector2(float(l[i]), float(l[i + 1])), 0.7); nodes.append(sp)

static func stand(w: World, k: Vector2i, p: Dictionary) -> bool:
	## World._spawn_prop: sets down whatever this knows how to draw. False: it is somebody else's.
	var id := String(p.id); var kd := kind(id)
	if kd == "": return false
	var t := Vector2i(int(p.tx), int(p.ty)); var out: Array = []; var nodes: Array = w.chunks[k].nodes
	match kd:
		"f", "h":
			var st: String = ("f:" + zone_of(w, id, t)) if kd == "f" else "h:%d" % [0, 1, 0, 2][int(id.right(1))]
			out.append(_sprite(st, piece(w, kd, st, t), t))
		"w":
			var st := "w:" + zone_of(w, id, t); var down := id.begins_with("wallv_")
			for i in 3: var q := t + (Vector2i(0, -i) if down else Vector2i([0, -1, 1][i], 0)); out.append(_sprite(st, piece(w, "w", st, q), q))
			if not down and _id(w, t + Vector2i(-3, 0)).begins_with("tower_"):      # it runs on behind a watchtower, whose picture stands a little to the left of its ground
				var q := t + Vector2i(-2, 0); var s := _sprite(st, "68:0%d" % (posmod(t.x, 4)), q); s.position.y -= 8.0; s.offset.y += 8.0; out.append(s)
		"g": out.append(_sprite("g", zone_of(w, id, t), t, Vector2(_gap(w, t), 0)))
		"p":
			out.append(_sprite("p", "steppe" if id == "corral" else zone_of(w, id, t), t))
		"s":
			var z := w.biome_at(Vector2(t.x * T + 8, t.y * T + 8)); var ws := ways(w, t); var st := "r:" + z; var key := ""
			if not ws.is_empty() and data().sets.has(st):
				key = ";".join(ws.map(func(d): return "%d,%d" % [d.x, d.y])) + ":%d" % (1 if posmod(t.y, 3) == 0 else 0)
				if not data().sets[st].has(key): key = _nearest(data().sets[st], ws, posmod(t.y, 3) == 0)
			if key == "": st = "s"; key = "%s:%d" % [z if data().sets.s.has(z + ":0") else "meadow", absi(hash([t.x, t.y, 281])) % 3]
			out.append(_sprite(st, key, t))
		"d": var g := _in_hedge(w, t); out.append(_sprite("d", g[0], t, g[1])); out[0].position.y += (g[1] as Vector2).y; out[0].offset.y -= (g[1] as Vector2).y
	for s in out: w.ents.add_child(s); nodes.append(s); _lit(w, s, nodes)
	p.node = out[0]; return true

static func _gap(w: World, t: Vector2i) -> float:
	## A gate stands in the middle of the opening it was left: how far that is from the middle of the tile it was set down on, in pixels. A watchtower's
	## picture is as wide as its two tiles and stands over the first of them.
	var side := func(way: int) -> float:
		for i in range(1, 7):
			for dy in [0, 1, -1]:
				var q := t + Vector2i(way * i, dy); var id := _id(w, q)
				if id.begins_with("tower_"): return i * T - 16.0
				if id.begins_with("wall_"): return (i - 1) * T - 8.0
		return 0.0
	var a: float = side.call(-1); var b: float = side.call(1)
	return roundf((b - a) / 2.0) if a > 0.0 and b > 0.0 else 0.0

static func _nearest(have: Dictionary, ws: Array, post: bool) -> String:
	## A turn of the ring nobody drew: the drawn one most like it.
	var best := ""; var bs := -9.0
	for key in have:
		var l: PackedStringArray = String(key).get_slice(":", 0).split(";")
		if l.size() != ws.size() or String(key).ends_with("1") != post: continue
		var sc := 0.0
		for i in l.size(): sc += Vector2(float(l[i].get_slice(",", 0)), float(l[i].get_slice(",", 1))).normalized().dot(Vector2(ws[i]).normalized())
		if sc > bs: bs = sc; best = String(key)
	return best

static func _in_hedge(w: World, t: Vector2i) -> Array:
	## A field's gate hangs in the gap of its hedge: [which way it runs, how far from its tile], shut up against the hedge it is nearest to, or midway between two.
	var near := Vector2i.ZERO; var bd := 99.0; var far := Vector2i.ZERO; var fd := 99.0
	for dy in range(-3, 4):
		for dx in range(-3, 4):
			var d := Vector2i(dx, dy); if d == Vector2i.ZERO or not _hedge_at(w, t + d): continue
			if Vector2(d).length() < bd: bd = Vector2(d).length(); near = d
	if near == Vector2i.ZERO: return ["ew", Vector2.ZERO]
	for dy in range(-4, 5):
		for dx in range(-4, 5):
			var d := Vector2i(dx, dy); if d == Vector2i.ZERO or not _hedge_at(w, t + d) or Vector2(d).normalized().dot(Vector2(near).normalized()) > -0.4: continue
			if Vector2(d).length() < fd: fd = Vector2(d).length(); far = d
	var run := Vector2(near - far) if far != Vector2i.ZERO else Vector2(near); var up := absf(run.y) > absf(run.x)
	var at := Vector2(near + far) * T / 2.0 if far != Vector2i.ZERO else Vector2(near) * T - Vector2(near).sign() * (Vector2(0, 24) if up else Vector2(24, 0))
	return ["ns" if up else "ew", Vector2(roundf(at.x), roundf(at.y))]

# ------------------------------------------------------------------ in Inkhaven
static func town_begin(c: Vector2i, props: Array) -> void:
	## Town._build_city: where the farms' fences stand, before any is drawn.
	_town.clear()
	for it in props: if kind(String(it[0])) == "f": _town[c + Vector2i(int(it[1]), int(it[2]))] = true
static func town_prop(w: World, id: String, t: Vector2i) -> Sprite2D:
	## Town._prop: a piece of the farms' fence (null: not one).
	if kind(id) != "f": return null
	var s := _sprite("f:town", piece(w, "f", "f:town", t), t); w.ents.add_child(s); return s
