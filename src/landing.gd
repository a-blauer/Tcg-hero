class_name Landing
extends RefCounted
## 1.18.0: the thirty-six blimp landings. Each is a place of its own, drawn by hand in art_src/art280_yards.py: its ground (painted into the land itself, World._bake),
## what the blimp ties up to and how you get up to it, where people wait, what is sent from there, a sign, a light for the night. A zone's three share what the
## zone builds with and differ in everything else: 0 the Landing, 1 the West Field, 2 the East Field. All of it is kept in data/yards.json, measured from the
## tile you board on, and the pictures in assets/world/yards_ground.png and yards.png (the pieces that stand about are props, yd_...). What never changes: the dock's own ground
## is four tiles by two just north of that tile (x -1 to 2, y -2 to -1), and you board from the tile in front of it.
##   pic      the painted ground: [x, y, w, h in the picture, and where its corner lies]          dock   the dock, the same way, from the middle of its foot;
##            back  what stands behind the blimp
##   kinds    what the ground is, for feet, maps and water: {kind: [[row, first, last], ...]}     keep   the rows nothing else may be set down on
##   dry      how far round it no chance pond may lie, across and down ([9, 7] if it does not say)
##   wall     tiles that are in the way besides                                                   props  [prop, x, y, a few pixels across, down, turned round]
##   ship     where the blimp hangs from the dock's foot and which way it points                  ropes  [from the blimp x, y, to x, y, how slack, what of]
##   lamps    [kind (Lighting.KINDS), x, y, how strong]      air  what moves in the air (Scenes._air)      folk  who is there: the porter, and whoever waits
const NEAR := 470.0
const ORDER := ["water", "lava", "land"]      # laid first, in this order; then every kind of floor; then boards ("road": over water they are a bridge)
static var _d := {}
static var _img: Image = null
static var _live := {}                 # zone key -> what was set down for it: the people and the smoke, only while somebody is near
static var misses: Array = []          # what could not be set down where it was meant to stand: [yard, prop, x, y] (the picture run prints them)

static func data() -> Dictionary:
	if _d.is_empty(): _d = DB._json("res://data/yards.json")
	return _d
static func key(b: String, si: int) -> String: return "%s_%d" % [b, si]
static func yard(b: String, si: int) -> Dictionary: return data().get(key(b, si), {})

static func ground(w: World, site: Vector2i, b: String, si: int) -> void:
	## The yard's ground: open land, what is laid on it tile by tile, and nothing growing there whoever dresses the zone (IslePlan._put_at).
	var Y := yard(b, si); var dry: Array = Y.get("dry", [9, 7]); w.plan_ell(site, float(dry[0]), float(dry[1]), "land"); w.plan_clear(site, 9, 7)
	var K: Dictionary = Y.get("kinds", {})
	for g in ORDER + K.keys().filter(func(k): return not k in ORDER and k != "road") + ["road"]:
		if not K.has(g): continue
		var rows: Array = K[g]; var r := _box(rows); var m := PackedByteArray(); m.resize(r.size.x * r.size.y)
		for q in rows: for x in range(int(q[1]), int(q[2]) + 1): m[(int(q[0]) - r.position.y) * r.size.x + x - r.position.x] = 1
		w.plan_mask(site.x + r.position.x, site.y + r.position.y, r.size.x, r.size.y, m, String(g))
	for q in Y.get("keep", []):
		for x in range(int(q[1]), int(q[2]) + 1): var t := site + Vector2i(x, int(q[0])); w.pads[t.y * World.N + t.x] = true; w.cleared[(t.y / 2) * World.N + t.x / 2] = true
	if Y.has("pic"): var p: Array = Y.pic; w.yards.append([Rect2i(site.x * World.T + int(p[4]), site.y * World.T + int(p[5]), int(p[2]), int(p[3])), Vector2i(int(p[0]), int(p[1]))])
static func _box(rows: Array) -> Rect2i:
	var a := Vector2i(999, 999); var z := Vector2i(-999, -999)
	for q in rows: a = Vector2i(mini(a.x, int(q[1])), mini(a.y, int(q[0]))); z = Vector2i(maxi(z.x, int(q[2])), maxi(z.y, int(q[0])))
	return Rect2i(a, z - a + Vector2i.ONE)

static func dress(w: World) -> void:
	## Once the roads are laid: what stands in each yard, exactly where it was drawn. A piece in the way of a road is left out.
	misses.clear()
	for k in data():
		var b := String(k).get_slice("_", 0); var si := int(String(k).get_slice("_", 1)); var st := World.station_key(b, si)
		if not w.stations.has(st): continue
		var site: Vector2i = (w.stations[st] as Vector2i) + Vector2i(1, 2); IslePlan.cur = "landing " + String(k)
		for q in _d[k].get("wall", []):
			var i := (site.y + int(q[1])) * World.N + site.x + int(q[0])
			if w.plan_hit(site + Vector2i(int(q[0]), int(q[1])), ["road"]) and not _boards(k, int(q[0]), int(q[1])): misses.append([k, "wall", q[0], q[1]])
			else: w.solid_extra[i] = true
		for p in _d[k].get("props", []):
			var t := site + Vector2i(int(p[1]), int(p[2])); var id := String(p[0])
			if not DB.props.has(id) or _in_road(w, id, t) or not IslePlan._put_at(w, id, t, 2, true): misses.append([k, id, p[1], p[2]]); continue
			if (p as Array).size() > 3: w.trim[t.y * World.N + t.x] = [int(p[3]), int(p[4]), p.size() > 5 and bool(p[5])]
static func aside(w: World, p: Dictionary) -> void:
	## A chest the zone's plan hid where a landing's yard lies now: it waits at the edge of the yard instead, beside it or before it (behind it the blimp would hide it).
	var t := Vector2i(int(p.tx), int(p.ty))
	if String(p.kind) != "chest" or not w.pads.has(t.y * World.N + t.x): return
	for up in [2, 99]:
		for r in range(1, 26):
			for q in 16:
				var c := t + Vector2i((Vector2.from_angle(PI + TAU * q / 16.0) * r).round())
				if c.y >= t.y - up and _open_at(w, c): p.tx = c.x; p.ty = c.y; return
static func _open_at(w: World, c: Vector2i) -> bool:
	## Dry open ground with nothing on it or right beside it, outside every yard.
	for dy in [-1, 0, 1]:
		for dx in [-1, 0, 1]:
			var n := c + Vector2i(dx, dy); var i := n.y * World.N + n.x
			if w.pads.has(i) or w.placed.has(i) or w.solid_extra.has(i) or not w._land(n) or w.plan_wet(n) or w.plan_hit(n, ["road", "water", "lava", "rock"]): return false
	return true
static func _boards(k: String, x: int, y: int) -> bool: return (_d[k].get("kinds", {}) as Dictionary).get("road", []).any(func(q): return int(q[0]) == y and x >= int(q[1]) and x <= int(q[2]))
static func _in_road(w: World, id: String, t: Vector2i) -> bool:
	## Whether any of the ground it covers is a road that leads somewhere.
	var ft = DB.props[id].get("foot"); var f := Vector2i(int(ft[0]), int(ft[1])) if ft is Array else Vector2i.ONE
	if int(DB.props[id].solid) == 0 and not ft is Array: return false
	for y in f.y: for x in f.x: if w.plan_hit(t + Vector2i(x - (f.x - 1) / 2, -y), ["road"]): return true
	return false

static func _free(w: World, id: String, t: Vector2i, solid: bool) -> bool:
	## Room for a piece among the roads (GateCommon asks this too).
	var m: Dictionary = DB.props.get(id, {}); var half := 0
	if m.is_empty(): return false
	if solid: half = maxi(1, int(ceil(float(m.w) / 32.0)))
	for dy in range(-1 if solid else 0, 2 if solid else 1):
		for dx in range(-half, half + 1):
			var q := t + Vector2i(dx, dy)
			if w.plan_hit(q, ["road"]): return false
			if dy == 0 and (w.solid_extra.has(q.y * World.N + q.x) or not w._land(q) or w.plan_wet(q)): return false
	return not w.placed.has(t.y * World.N + t.x)

static func paint(w: World, img: Image, tx0: int, ty0: int) -> void:
	## World._bake: the part of any yard's painted ground that lies on this piece of the land.
	var here := Rect2i(tx0 * World.T, ty0 * World.T, 256, 256)
	for y in w.yards:
		var r: Rect2i = y[0]
		if not r.intersects(here): continue
		if _img == null:
			_img = (load("res://assets/world/yards_ground.png") as Texture2D).get_image()
			if _img.is_compressed(): _img.decompress()
			_img.convert(Image.FORMAT_RGBA8)
		var c := r.intersection(here); _open(w, c, (y[1] as Vector2i) - r.position); img.blend_rect(_img, Rect2i((y[1] as Vector2i) + c.position - r.position, c.size), c.position - here.position)

static func _open(w: World, c: Rect2i, to: Vector2i) -> void:
	## Where a road runs through a yard's open ground (its alpha is 254 in the picture) that ground is taken away again, a tile to either side: the road
	## shows, and only floors that were laid on purpose lie over it. `to`: from the world's pixels to the picture's.
	var a := c.position / World.T; var z := (c.end - Vector2i.ONE) / World.T; var near := {}
	for ty in range(a.y - 1, z.y + 2):
		for tx in range(a.x - 1, z.x + 2):
			if not w.plan_hit(Vector2i(tx, ty), ["road"]): continue
			for dy in [-1, 0, 1]: for dx in [-1, 0, 1]: near[(ty + dy) * World.N + tx + dx] = true
	for ty in range(a.y, z.y + 1):
		for tx in range(a.x, z.x + 1):
			if not near.has(ty * World.N + tx): continue
			var q := Rect2i(tx * World.T, ty * World.T, World.T, World.T).intersection(c); var at := Rect2i(q.position + to, q.size); var d := _img.get_region(at).get_data(); var any := false
			for i in range(3, d.size(), 4): if d[i] == 254: d[i] = 0; any = true
			if any: _img.blit_rect(Image.create_from_data(q.size.x, q.size.y, false, Image.FORMAT_RGBA8, d), Rect2i(Vector2i.ZERO, q.size), at.position)

# ------------------------------------------------------------------ the dock and its blimp
static func dock(town, nm: String, si: int, dt: Vector2i) -> Sprite2D:
	## Town._dock: what the blimp ties up to, its lights, and the ground it stands on.
	var Y := yard(nm, si); var w: World = town.world; var d: Array = Y.dock; var s := Sprite2D.new(); s.texture = DB.atlas("world/yards", Rect2(d[0], d[1], d[2], d[3])); s.centered = false
	s.position = Vector2((dt.x + 2) * World.T, (dt.y + 2) * World.T); s.offset = Vector2(float(d[4]), float(d[5])); w.ents.add_child(s); town._solid(Rect2i(dt.x, dt.y, 4, 2), true)
	if Y.has("back"): var b: Array = Y.back; var s2 := Sprite2D.new(); s2.texture = DB.atlas("world/yards", Rect2(b[0], b[1], b[2], b[3])); s2.centered = false; s2.offset = Vector2(float(b[4]), float(b[5])); s2.show_behind_parent = true; s.add_child(s2)
	for l in Y.get("lamps", []): Lighting.spot(w.light_root, String(l[0]), s.position + Vector2(float(l[1]), float(l[2])), float(l[3]))
	return s

# ------------------------------------------------------------------ who is there
static func tick(w: World) -> void:
	## The people of a landing, and its smoke and sparks, while somebody is near enough to see them.
	if w.player == null: return
	var want := {}
	if w.zone.is_empty():
		for k in data():
			var b := String(k).get_slice("_", 0); var si := int(String(k).get_slice("_", 1)); var st := World.station_key(b, si)
			if not w.stations.has(st): continue
			var at := Vector2((w.stations[st] as Vector2i) + Vector2i(1, 2)) * World.T
			if at.distance_to(w.player.position) < NEAR: want[k] = at
	for k in _live.keys():
		if want.has(k) and (_live[k] as Array).all(func(n): return is_instance_valid(n)): continue
		for n in _live[k]: if is_instance_valid(n): n.queue_free()
		_live.erase(k); w.town.things = w.town.things.filter(func(th): return str(th.get("poi", "")) != "landing:" + String(k))
	for k in want: if not _live.has(k): _show(w, String(k), want[k])
static func _show(w: World, k: String, at: Vector2) -> void:
	var nodes := []; var Y: Dictionary = _d[k]
	for a in Y.get("air", []): var e := Scenes._air(String(a[0]), float(a[3])); e.position = at + Vector2(float(a[1]), float(a[2])); w.ents.add_child(e); nodes.append(e)
	var n := 0
	for f in Y.get("folk", []):
		var g := Sprite2D.new(); var path := "res://assets/actors/%s.png" % String(f.who); n += 1
		if bool(f.get("sit", false)): g.texture = TownLife.bench_tex(path); g.offset = Vector2(0, -17)
		else: g.texture = load(path); g.hframes = 17; g.vframes = Looks.ROWS; g.offset = Vector2(0, -17); g.frame = int(f.get("frame", 17)); g.flip_h = bool(f.get("flip", false))
		g.position = at + Vector2(float(f.at[0]), float(f.at[1])); Looks.vary(g, path, fmod(absf(float(hash(k))) * 0.0137 + n * 0.29, 1.0)); w.ents.add_child(g); nodes.append(g); var lines: Array = f.get("say", [])
		if not lines.is_empty():
			w.town.things.append({"pos": g.position + Vector2(0, 8), "r": 24.0, "text": "Talk to %s" % String(f.get("as", "the traveler")), "cb": func():
				if is_instance_valid(g): Speech.say(g, String(f.get("as", "the traveler")).trim_prefix("the ").capitalize(), String(lines[(int(G.state.day) + int(g.get_meta("said", 0))) % lines.size()])); g.set_meta("said", int(g.get_meta("said", 0)) + 1), "poi": "landing:" + k})
	_live[k] = nodes

class Stir extends Node:
	## Something in a yard the wind moves: a windsock, streamers, washing: a few pictures side by side in the sheet, shown in turn.
	var s: Sprite2D; var pics: Array = []; var t := 0.0; var fps := 5.0; var now := -1
	func _init(on: Sprite2D, m: Dictionary) -> void:
		s = on; fps = float(m.get("fps", 5.0)); t = float(absi(hash(on.position)) % 100) * 0.1
		for i in int(m.anim): pics.append(DB.atlas(String(m.get("sheet", "world/props")), Rect2(int(m.x) + i * (int(m.w) + 1), int(m.y), int(m.w), int(m.h))))
	func _process(dt: float) -> void:
		t += dt; var f := int(t * fps) % pics.size()
		if f != now: now = f; s.texture = pics[f]
