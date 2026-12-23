class_name TownLife extends RefCounted
## 1.10.0: how the people of Inkhaven spend their day. Each has a home and a way of life: they come out in the morning, do a few errands
## (into a shop and out again, a look in a window, a rest on a bench, a chat with a friend, a while by the fountain) and go home at dusk.
## They find their way round the buildings by the streets (an AStarGrid2D over the town), keep to the right of one another, and step
## through a door instead of standing at it. Before this they walked straight at wherever they were going, and pushed against whatever
## house was in between, or at a door they had no way of opening.
var town; var world
var grid: AStarGrid2D; var box := Rect2i(); var stale := true
var crowd := []
var spots := []                 # {pos, face, kind, who (who has it, or null), ...}
const T := DB.TILE
const GONE := {"shop": [7.0, 18.0], "home": [16.0, 40.0]}      # how long someone is inside, in seconds
const STAY := {"window": [3.0, 6.0], "stall": [4.0, 9.0], "bench": [10.0, 24.0], "fountain": [5.0, 12.0]}

func _init(t) -> void:
	town = t; world = t.world

func ready() -> void:
	## Gives everyone their home and their hours, and puts them where they would be at this time of day.
	spots = town.haunts.map(func(h): return {"pos": h.pos, "face": String(h.face), "kind": String(h.get("kind", "home" if h.home else "fountain")), "door": h.get("door", Vector2.ZERO), "seat": h.get("seat", Vector2.ZERO), "who": null})
	var homes: Array = spots.filter(func(q): return q.kind == "home"); var mid: Vector2 = Vector2(world.centers["city"]) * T; homes.sort_custom(func(a, b): return a.pos.distance_squared_to(mid) < b.pos.distance_squared_to(mid)); homes = homes.slice(0, 26)
	_lay()
	for i in town.walkers.size():
		var f: Dictionary = town.walkers[i]; var seed_ := fposmod(i * 0.6180339, 1.0); f["i"] = i
		f["home"] = homes[(i * 7) % homes.size()] if not homes.is_empty() else spots[0]
		f["up"] = 6.0 + seed_ * 2.6; f["bed"] = 23.4 if f.night else 18.6 + fposmod(seed_ * 3.7, 1.0) * 2.0
		if f.child: f["bed"] = 18.2 + seed_ * 0.8
		f["path"] = PackedVector2Array(); f["mode"] = "stay"; f["lane"] = -3.0 + 6.0 * fposmod(seed_ * 5.3, 1.0); f["held"] = 0.0; f["see"] = 1.0
		if not _awake(f): _inside(f, "home", 9999.0)
		else:
			var at := _free_near(_begin_at(i)); f.n.position = at; f.goal = at; f.wait = randf_range(0.0, 3.0)

func _begin_at(i: int) -> Vector2:
	## Somewhere on the streets to begin from: by a spot people go to.
	var q: Dictionary = spots[(i * 13 + 5) % spots.size()]; return q.pos + Vector2(0, 6)

func _awake(f: Dictionary) -> bool: var h := G.hour(); return h >= float(f.up) and h < float(f.bed)

# ------------------------------------------------------------------ the ground they walk
func _lay() -> void:
	## Which tiles of the town can be walked, and how willingly: streets first, grass if it must be, and never along a wall when there is room.
	stale = false; var c: Vector2i = world.centers["city"]; box = Rect2i(c + CityPlan.WALK.position, CityPlan.WALK.size)
	grid = AStarGrid2D.new(); grid.region = box; grid.cell_size = Vector2(T, T); grid.offset = Vector2(T, T) / 2.0
	grid.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES; grid.default_compute_heuristic = AStarGrid2D.HEURISTIC_OCTILE; grid.default_estimate_heuristic = AStarGrid2D.HEURISTIC_OCTILE; grid.update()
	for y in range(box.position.y, box.end.y):
		for x in range(box.position.x, box.end.x):
			world._need(x, y); var t := Vector2i(x, y)
			if world.solid[y * World.N + x] != 0: grid.set_point_solid(t); continue
			var w := 1.0 if CityPlan.street(x - c.x, y - c.y) else 3.2
			for d in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
				var q: Vector2i = t + d
				if q.x >= 0 and q.x < World.N and q.y >= 0 and world.solid[q.y * World.N + q.x] != 0: w += 0.8; break
			grid.set_point_weight_scale(t, w)

func _cell(p: Vector2) -> Vector2i: return Vector2i(floori(p.x / T), floori(p.y / T))
func _open(t: Vector2i) -> bool: return box.has_point(t) and not grid.is_point_solid(t)
func _free_near(p: Vector2) -> Vector2:
	## This place, or the middle of the nearest tile to it that can be stood on.
	var c := _cell(p)
	if _open(c): return p
	var best := p; var bd := 1e9
	for r in range(1, 6):
		for y in range(-r, r + 1):
			for x in range(-r, r + 1):
				if maxi(absi(x), absi(y)) != r or not _open(c + Vector2i(x, y)): continue
				var q := Vector2(c.x + x + 0.5, c.y + y + 0.5) * T; var d := q.distance_squared_to(p)
				if d < bd: bd = d; best = q
		if bd < 1e9: break
	return best

func way(a: Vector2, b: Vector2) -> PackedVector2Array:
	## The way from a to b by the streets, with the needless corners taken off. Empty if there is none.
	if stale: _lay()
	var a2 := _free_near(a); var b2 := _free_near(b); var ids := grid.get_id_path(_cell(a2), _cell(b2)); var out := PackedVector2Array()
	if ids.is_empty(): return out
	var pts: Array = ids.map(func(t): return (Vector2(t) + Vector2(0.5, 0.5)) * T); var i := 0
	while i < pts.size() - 1:
		var j := mini(pts.size() - 1, i + 14)
		while j > i + 1 and not _clear(pts[i], pts[j]): j -= 1
		out.append(pts[j]); i = j
	if out.is_empty(): out.append(b2)
	else: out[out.size() - 1] = b2
	return out
func _clear(a: Vector2, b: Vector2) -> bool:
	## Whether someone can walk straight from a to b: open all the way, a shoulder's width to each side, and no worse underfoot than where they start.
	var n := int(a.distance_to(b) / 7.0) + 1; var side := (b - a).normalized().orthogonal() * 6.0; var most := maxf(grid.get_point_weight_scale(_cell(a)), grid.get_point_weight_scale(_cell(b))) + 0.05
	for k in range(1, n):
		var p := a.lerp(b, float(k) / n)
		for q in [p, p + side, p - side]:
			var t := _cell(q)
			if not _open(t) or (q == p and grid.get_point_weight_scale(t) > most): return false
	return true

# ------------------------------------------------------------------ what they do
func _pick(f: Dictionary) -> void:
	## The next thing to do: home when it is time, or an errand, near rather than far, and never where someone already is.
	_leave(f)
	if not _awake(f): _go(f, f.home); return
	if f.child: _play(f); return
	var r := randf(); var s: Sprite2D = f.n
	if r < 0.16:                                                       # a word with someone who has a moment
		for k in 8:
			var o: Dictionary = town.walkers[randi() % town.walkers.size()]
			if o == f or o.child or o.mode != "stay" or o.has("pal") or o.get("sat", false) or o.n.position.distance_to(s.position) > 260.0 or not o.n.visible: continue
			var side := -1.0 if s.position.x < o.n.position.x else 1.0; var p := _free_near(o.n.position + Vector2(17.0 * side, 1.0))
			if absf(p.x - o.n.position.x) < 10.0: continue
			o.wait = maxf(float(o.wait), p.distance_to(s.position) / float(f.speed) * 1.5 + 6.0); o["pal"] = f; f["pal"] = o
			_go(f, {"pos": p, "face": "side", "kind": "chat", "who": null}); return
	var kind := "shop" if r < 0.50 else ("window" if r < 0.62 else ("bench" if r < 0.78 else ("fountain" if r < 0.86 else ("stall" if r < 0.95 else "home"))))
	if kind == "home": _go(f, f.home); return
	var pool: Array = spots.filter(func(q): return q.kind == kind and q.who == null and q != f.get("last", null))
	if pool.is_empty(): pool = spots.filter(func(q): return q.kind in ["window", "fountain", "bench"] and q.who == null)
	if pool.is_empty(): f.wait = 2.0; f.mode = "stay"; return
	var best: Dictionary = pool[randi() % pool.size()]                 # the nearer of two: people do not cross the whole town for every errand
	var two: Dictionary = pool[randi() % pool.size()]
	if two.pos.distance_to(s.position) < best.pos.distance_to(s.position): best = two
	_go(f, best)

func _play(f: Dictionary) -> void:
	## Children play tag round the square: one is it, and runs after the nearest; the others run off.
	var kids: Array = town.walkers.filter(func(o): return o.child and o.n.visible and _awake(o)); var c: Vector2 = (Vector2(world.centers["city"]) + Vector2(0.5, 3.0)) * T
	if kids.size() >= 2 and not kids.any(func(o): return o.get("it", false)): kids[randi() % kids.size()]["it"] = true
	if f.get("it", false) and kids.size() >= 2:
		var prey = null
		for o in kids: if o != f and o.get("safe", 0.0) <= 0.0 and (prey == null or o.n.position.distance_to(f.n.position) < prey.n.position.distance_to(f.n.position)): prey = o
		if prey != null: _go(f, {"pos": _free_near(prey.n.position), "face": "side", "kind": "chase", "who": null, "prey": prey}); return
	var p := _free_near(c + Vector2(randf_range(-150, 150), randf_range(-40, 90))); _go(f, {"pos": p, "face": "front", "kind": "run", "who": null})

func _go(f: Dictionary, q: Dictionary) -> void:
	var w := way(f.n.position, q.pos)
	if w.is_empty(): f.mode = "stay"; f.wait = randf_range(1.0, 2.0); f.erase("pal"); return
	q["who"] = f if q.kind != "home" else null; f["spot"] = q; f.path = w; f.mode = "go"; f.goal = q.pos; f.held = 0.0; f["jams"] = 0

func _leave(f: Dictionary) -> void:
	## Gives up the spot they had, gets up from a bench, and lets whoever they were with go.
	if f.has("spot"):
		if is_same(f.spot.get("who"), f): f.spot.who = null
		f["last"] = f.spot; f.erase("spot")
	if f.get("sat", false): _stand(f)
	if f.has("pal"):
		var o: Dictionary = f.pal; f.erase("pal")
		if is_same(o.get("pal"), f): o.erase("pal"); o.wait = minf(float(o.wait), 1.0)
	f.bub.visible = false

func _inside(f: Dictionary, kind: String, secs: float) -> void:
	f.mode = "in"; f["indoors"] = true; f.wait = secs; f.n.visible = false; f.see = 0.0; f.n.modulate.a = 0.0; f.bub.visible = false; f["where"] = kind
	if kind == "home": f.n.position = f.home.pos; f["spot"] = f.home

func _arrive(f: Dictionary) -> void:
	var q: Dictionary = f.spot; var s: Sprite2D = f.n; f.path = PackedVector2Array(); f.held = 0.0; f.face = q.face
	match String(q.kind):
		"shop", "home": f.mode = "enter"; f["ph"] = 0.0; if q.face == "side": s.flip_h = (q.door.x if q.door != Vector2.ZERO else q.pos.x - 1.0) < s.position.x
		"bench": f.mode = "stay"; f.wait = randf_range(STAY.bench[0], STAY.bench[1]); _sit(f, q)
		"chat":
			f.mode = "stay"; f.wait = randf_range(6.0, 12.0) if f.has("pal") else 0.3; f["say"] = 0.6
			if f.has("pal"): var o: Dictionary = f.pal; o.wait = f.wait; o.face = "side"; o["say"] = 1.9; s.flip_h = o.n.position.x < s.position.x; o.n.flip_h = not s.flip_h
		"chase":
			if q.prey.n.position.distance_to(s.position) < 16.0:
				f["it"] = false; q.prey["it"] = true; q.prey["safe"] = 0.0; f["safe"] = 3.0; f.mode = "stay"; f.wait = 0.2; q.prey.wait = 1.0; q.prey.mode = "stay"; q.prey.path = PackedVector2Array(); _say(q.prey, "Hey!")
			else: f.mode = "stay"; f.wait = 0.0
		"run": f.mode = "stay"; f.wait = randf_range(0.1, 1.2)
		"fountain": f.mode = "stay"; f.wait = randf_range(STAY.fountain[0], STAY.fountain[1]); if q.face == "side" and q.door != Vector2.ZERO: s.flip_h = q.door.x < s.position.x
		_: f.mode = "stay"; var st: Array = STAY.get(String(q.kind), [3.0, 7.0]); f.wait = randf_range(st[0], st[1])

func _say(f: Dictionary, what: String) -> void:
	f.bub.text = what; f.bub.visible = true; f["bub_t"] = 1.5

# ------------------------------------------------------------------ sitting
static var _bench := {}
static func bench_tex(path: String) -> Texture2D:
	## A townsperson sitting on a bench, facing us, made from their own standing picture: the thighs come toward us, so the legs are shorter.
	if _bench.has(path): return _bench[path]
	var src: Image = (load(path) as Texture2D).get_image()
	if src.is_compressed(): src.decompress()
	src.convert(Image.FORMAT_RGBA8); var fw := src.get_width() / 17; var fh := src.get_height() / 3
	var fr := src.get_region(Rect2i(0, fh, fw, fh)); var bot := fr.get_used_rect().end.y; var out := Image.create(fw, fh, false, Image.FORMAT_RGBA8)
	out.blit_rect(fr, Rect2i(0, 0, fw, bot - 7), Vector2i(0, 4)); out.blit_rect(fr, Rect2i(0, bot - 3, fw, 3), Vector2i(0, bot - 3))
	_bench[path] = ImageTexture.create_from_image(out); return _bench[path]
func _sit(f: Dictionary, q: Dictionary) -> void:
	var s: Sprite2D = f.n; f["sat"] = true; f["from"] = s.position; var sheet: String = s.texture.resource_path; s.set_meta("sheet", sheet); s.set_meta("bench", true)
	s.frame = 0; s.hframes = 1; s.vframes = 1; s.texture = bench_tex(sheet); s.flip_h = false; s.position = q.seat; f["seat"] = q.seat; f.goal = q.seat
func _stand(f: Dictionary) -> void:
	var s: Sprite2D = f.n; f["sat"] = false; s.texture = load(String(s.get_meta("sheet"))); s.hframes = 17; s.vframes = 3; s.frame = 17; s.remove_meta("bench"); s.position = f.from; f.goal = s.position

# ------------------------------------------------------------------ every frame
func talked_to(f: Dictionary, from: Vector2) -> void:
	## Someone speaks to them: they stop where they are and turn round. Anyone sitting stays sitting.
	f["hush"] = 3.0; f.face = "side"
	if not f.get("sat", false): f.n.flip_h = from.x < f.n.position.x

func tick(dt: float) -> void:
	if stale: _lay()
	crowd = town.walkers + [{"n": world.player, "me": true}]; var eyes: Array = town.city_eyes()
	for f in town.walkers:
		var s: Sprite2D = f.n; f.t += dt; f["safe"] = maxf(0.0, float(f.get("safe", 0.0)) - dt)
		if f.has("bub_t"):
			f.bub_t -= dt
			if f.bub_t <= 0.0: f.erase("bub_t"); f.bub.visible = false
		if float(f.get("hush", 0.0)) > 0.0: f.hush -= dt; _still(f); continue
		match String(f.mode):
			"in":
				f.wait -= dt
				if String(f.where) == "home" and not _awake(f): f.wait = maxf(f.wait, randf_range(0.5, 6.0)); continue
				if f.wait > 0.0 and not (String(f.where) == "home" and f.wait > 100.0): continue
				f.mode = "exit"; f["ph"] = 0.0; f.indoors = false; s.visible = true
			"enter", "exit":                                            # through the door: a step in and out of sight, or out of it and into the street
				f.ph += dt * 2.6; var k := clampf(f.ph, 0.0, 1.0); var q: Dictionary = f.spot; var into := Vector2(0, -6) if q.face == "up" else Vector2(-7 if q.door != Vector2.ZERO and q.door.x < q.pos.x else 7, -1)
				var g := k if f.mode == "enter" else 1.0 - k; s.position = q.pos + into * g; s.modulate.a = 1.0 - clampf(g * 1.6 - 0.5, 0.0, 1.0)
				var row := 0 if q.face != "up" else (34 if f.mode == "enter" else 17); s.frame = 2 + int(f.t * 8.0) % 6 + row
				if row == 0: s.flip_h = (into.x < 0.0) == (f.mode == "enter")
				if f.ph >= 1.0:
					if f.mode == "enter": var how: Array = GONE[String(q.kind)]; _inside(f, String(q.kind), randf_range(how[0], how[1]))
					else: s.modulate.a = 1.0; f.goal = s.position; f.erase("spot"); f.mode = "stay"; f.wait = 0.1; q.who = null
			"stay":
				f.wait -= dt; _still(f)
				if f.has("pal") and f.has("say") and f.mode == "stay":        # taking turns to talk
					f.say -= dt
					if f.say <= 0.0 and f.pal.mode == "stay" and f.pal.n.position.distance_to(s.position) < 30.0: f.say = randf_range(2.4, 3.6); _say(f, ["...", "Ha!", "Hm.", "Oh?", "No!", "Deal.", "Really?", "Sure."][randi() % 8])
				if f.wait <= 0.0 or (not _awake(f) and String(f.get("spot", {}).get("kind", "")) != "home" and f.wait > 3.0): _pick(f)
			"go": _step(f, dt, eyes.any(func(e): return s.position.distance_squared_to(e) < 160000.0))

func _still(f: Dictionary) -> void:
	var s: Sprite2D = f.n
	if f.get("sat", false): return
	var fr := String(f.face); s.frame = (34 if fr == "up" else (17 if fr == "front" else 0)) + int(f.t * 2.0) % 2
	if fr != "side": 
		var ip: Array = Ambient.idle_pose(f.t, s.get_instance_id(), 2 if fr == "up" else 1); s.frame = ip[0]
		if int(ip[1]) >= 0: s.flip_h = int(ip[1]) == 1

func _step(f: Dictionary, dt: float, near: bool) -> void:
	## One step along the way, keeping to the right of anyone coming, and waiting a moment behind someone in front.
	var s: Sprite2D = f.n; var path: PackedVector2Array = f.path
	if path.is_empty(): _arrive(f); return
	var to: Vector2 = path[0] - s.position; var last: bool = path.size() == 1
	if to.length() < (2.0 if last else 7.0):
		path.remove_at(0); f.path = path
		if path.is_empty(): _arrive(f)
		return
	if String(f.spot.kind) == "chat" and not f.has("pal"): f.path = PackedVector2Array(); f.mode = "stay"; f.wait = 0.3; f.face = "front"; return      # they have gone off somewhere
	if String(f.spot.kind) == "chase":                                 # running after someone: they do not stand and wait
		f["re"] = float(f.get("re", 0.0)) + dt; var pn: Sprite2D = f.spot.prey.n
		if pn.position.distance_to(s.position) < 13.0: f.path = PackedVector2Array(); _arrive(f); return
		if f.re > 0.5: f.re = 0.0; var w2 := way(s.position, pn.position); if not w2.is_empty(): f.path = w2
	var dir := to.normalized(); var v := dir; var slow := 1.0
	if not last or to.length() > 14.0: v = (to + dir.orthogonal() * float(f.lane) * clampf(to.length() / 40.0, 0.0, 1.0)).normalized()      # not everyone on the same line down the street
	for o in crowd if near else []:
		if is_same(o, f) or (o.has("mode") and (not o.n.visible or o.get("sat", false))): continue
		var d: Vector2 = o.n.position - s.position; var l := d.length()
		if l > 18.0 or l < 0.01 or d.dot(dir) < 0.0: continue
		if last and to.length() < 16.0: continue
		v += dir.orthogonal() * (1.0 if d.dot(dir.orthogonal()) <= 0.0 else -1.0) * (1.0 - l / 18.0) * 1.4      # round them, on whichever side they are not
		if l < 9.0 and o.has("mode") and o.mode == "go" and (o.path as PackedVector2Array).size() > 0 and ((o.path[0] as Vector2) - o.n.position).normalized().dot(dir) > 0.5: slow = 0.45
	var before := s.position; var pace: float = float(f.speed) * slow * dt; s.position = world.slide(s.position, v.normalized() * pace, 3.0) if world.free_at(s.position, 3.0) else s.position + dir * pace      # (a doorstep is close against the wall: the first steps from it are free)
	s.frame = 2 + int(f.t * (12.0 if f.child else 8.0)) % 6 + town._facing(f, s, to)
	if s.position.distance_to(before) < pace * 0.3: f.held += dt
	else: f.held = maxf(0.0, f.held - dt * 2.0)
	if f.held > 0.35:                                                  # held up: they look for another way from the middle of the street, and if that fails too, they think of something else to do
		f.held = 0.0; f.jams = (int(f.jams) + 1) if (f.get("jam_at", Vector2.INF) as Vector2).distance_to(s.position) < 20.0 else 1; f["jam_at"] = s.position
		if f.jams >= 3: _leave(f); f.path = PackedVector2Array(); f.mode = "stay"; f.wait = randf_range(0.4, 1.2); f.face = "front"; f.goal = s.position; return
		var c := _free_near(s.position); var w3 := way(c, f.spot.pos)
		if w3.is_empty(): f.jams = 3
		else: w3.insert(0, (Vector2(_cell(c)) + Vector2(0.5, 0.5)) * T); f.path = w3
