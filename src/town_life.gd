class_name TownLife extends RefCounted
## How the people of Inkhaven spend their day. Each has a home and a way of life: they come out in the morning, are busy with something, and go home at dusk.
## They find their way round the buildings by the streets (an AStarGrid2D over the town), keep to the right of one another, and step through a door instead of
## standing at it (1.10.0).
## 1.28.0: and everybody has something to do. Some have work (ROLES): a player sets up by the fountain and people stop to listen, a painter paints it, somebody sweeps, somebody
## carries crates from the carts to the shops, somebody waters the flowers, and at dusk a lamplighter goes from lamp to lamp. The rest shop with a basket on their arm, read or eat
## on a bench, play cards at the table by the tavern, feed the pigeons, and talk to one another with their hands. Children play tag, kick a ball, skip and fly a kite. What a
## hand holds is drawn into a second sheet of each person's own (assets/actors/do, art_src/art400_props.py; which picture is where: data/do.json).
## A place somebody goes to is a spot: {pos, face, kind, who (who has it, or null), door (what they turn to), seat, to (for a crate: where it goes)}.
var town; var world
var grid: AStarGrid2D; var box := Rect2i(); var stale := true
var crowd := []
var spots := []
const T := DB.TILE
const GONE := {"shop": [7.0, 18.0], "home": [16.0, 40.0]}      # how long someone is inside, in seconds
const STAY := {"window": [3.0, 6.0], "stall": [4.0, 9.0], "bench": [14.0, 34.0], "fountain": [5.0, 12.0], "sweep": [9.0, 18.0], "water": [4.0, 7.0], "mend": [8.0, 16.0], "stage": [40.0, 80.0], "easel": [40.0, 90.0],
	"listen": [12.0, 30.0], "feed": [10.0, 22.0], "lamp": [2.0, 2.0], "load": [0.9, 0.9], "drop": [0.9, 0.9], "cards": [26.0, 60.0], "drink": [8.0, 16.0], "board": [4.0, 9.0], "ball": [10.0, 22.0], "skip": [9.0, 18.0], "kite": [12.0, 26.0], "point": [3.0, 6.0]}
## Who has work, and when: [[from this hour, to this hour, at which kind of spot, how often of all their errands]].
const ROLES := {
	"player": [[9.5, 21.5, "stage", 0.85]], "painter": [[8.0, 17.8, "easel", 0.85]], "lamps": [[18.4, 20.6, "lamp", 1.0], [6.0, 7.4, "lamp", 1.0]],
	"porter": [[6.4, 11.8, "load", 0.85], [13.5, 17.0, "load", 0.6]], "gardener": [[6.5, 11.5, "water", 0.85], [15.5, 18.0, "water", 0.7]],
	"mender": [[7.5, 12.0, "mend", 0.75], [13.0, 17.5, "mend", 0.75]], "sweeper": [[6.0, 10.0, "sweep", 0.9], [16.5, 19.0, "sweep", 0.8]], "birds": [[8.0, 18.0, "feed", 0.7]]}
const WHO := ["player", "porter", "", "sweeper", "", "painter", "", "gardener", "", "", "lamps", "", "birds", "", "mender", "", "", "porter", "", "", "sweeper", "", "gardener"]      # by their place among the grown-ups; the rest have the day to themselves
## What everybody else does, by the hour: [until, {kind: how likely}].
const DAY := [[9.0, {"sweep": 2, "shop": 4, "fountain": 2, "stall": 3, "chat": 2, "board": 1}], [12.0, {"shop": 4, "stall": 3, "window": 3, "chat": 3, "board": 2, "bench": 2, "listen": 2, "feed": 1}],
	[14.0, {"bench": 5, "shop": 2, "drink": 2, "chat": 3, "listen": 2, "cards": 2, "stall": 2}], [18.0, {"shop": 3, "window": 3, "bench": 3, "chat": 3, "listen": 3, "cards": 2, "feed": 1, "stall": 2, "fountain": 1, "board": 1}],
	[24.0, {"drink": 3, "listen": 4, "cards": 4, "chat": 4, "bench": 2, "fountain": 1, "window": 1}]]

func _init(t) -> void:
	town = t; world = t.world

func ready() -> void:
	## Gives everyone their home, their hours and their work, and puts them where they would be at this time of day.
	spots = town.haunts.map(func(h): return {"pos": h.pos, "face": String(h.face), "kind": String(h.get("kind", "home" if h.home else "fountain")), "door": h.get("door", Vector2.ZERO), "seat": h.get("seat", Vector2.ZERO), "who": null})
	var homes: Array = spots.filter(func(q): return q.kind == "home"); var mid: Vector2 = Vector2(world.centers["city"]) * T; homes.sort_custom(func(a, b): return a.pos.distance_squared_to(mid) < b.pos.distance_squared_to(mid)); homes = homes.slice(0, 26)
	_lay(); _work_spots()
	for i in town.walkers.size():
		var f: Dictionary = town.walkers[i]; var seed_ := fposmod(i * 0.6180339, 1.0); f["i"] = i; f["sheet"] = String(f.n.texture.resource_path); f["shown"] = ""; f["hold"] = ""
		f["role"] = String(WHO[i]) if i < WHO.size() and not f.child else ""
		f["home"] = homes[(i * 7) % homes.size()] if not homes.is_empty() else spots[0]
		f["up"] = 6.0 + seed_ * 2.6; f["bed"] = 23.4 if f.night else 18.6 + fposmod(seed_ * 3.7, 1.0) * 2.0
		if f.role != "": f["up"] = 6.0 + seed_ * 0.6; f["bed"] = maxf(float(f.bed), float((ROLES[f.role] as Array).map(func(r): return float(r[1])).max()) + 0.3)
		if f.child: f["bed"] = 18.2 + seed_ * 0.8
		f["path"] = PackedVector2Array(); f["mode"] = "stay"; f["lane"] = -3.0 + 6.0 * fposmod(seed_ * 5.3, 1.0); f["held"] = 0.0; f["see"] = 1.0
		if not _awake(f): _inside(f, "home", 9999.0)
		else:
			var at := _free_near(_begin_at(i)); f.n.position = at; f.goal = at; f.wait = randf_range(0.0, 3.0); f.n.visible = true; f.n.modulate.a = 1.0; f["indoors"] = false

func _work_spots() -> void:
	## Where there is something to do: by every lamp, plant, cart and shop door of the quarter, and round the square.
	var c := Vector2(world.centers["city"]); var add := func(kind: String, pos: Vector2, face: String, door := Vector2.ZERO, more := {}):
		var at := _free_near(pos)
		if at.distance_to(pos) > 20.0 or not box.grow(-1).has_point(_cell(at)): return
		var q := {"pos": at, "face": face, "kind": kind, "door": door, "seat": Vector2.ZERO, "who": null}; q.merge(more, true); spots.append(q)
	var things: Array = CityPlan.DECOR.map(func(it): return [String(it[0]), Vector2(it[1], it[2]), int(it[3]), int(it[4])]) + town.bits.map(func(b): return [String(b[0]), Vector2(b[1]), 1, 1])
	var loads := []
	for it in things:
		if not CityPlan.WALK.grow(-2).has_point(Vector2i(it[1])): continue
		var foot: Vector2 = (c + it[1] + Vector2(it[2] / 2.0, it[3])) * T; var side := 1.0 if int(it[1].x) % 2 == 0 else -1.0; var beside := foot + Vector2((it[2] * 8.0 + 9.0) * side, -3.0)
		match it[0]:
			"lamp": add.call("lamp", foot + Vector2(15.0 * side, 1.0), "side", foot)
			"planter", "pots", "flowerbed": add.call("water", beside, "side", foot)
			"barrel", "crates2", "crate", "barrel_stack", "lumber_stack", "log_pile", "cart": add.call("mend", beside, "side", foot); loads.append([beside, foot])
			"sacks", "apple_crates", "crate_stack", "fish_rack": loads.append([beside, foot])
	var doors: Array = town.things.filter(func(q): return q.has("town_shop"))
	for q in doors:
		var dp: Vector2 = q.pos
		for k in [-24.0, 26.0]: add.call("sweep", dp + Vector2(k, 9), "side")
		if String(q.town_shop) == "tavern": for k in [-34.0, 38.0]: add.call("drink", dp + Vector2(k, 8), "front")
	for h in spots.filter(func(q): return q.kind == "home").slice(0, 14): add.call("sweep", h.pos + Vector2(16, 4), "side")
	for k in loads.size():                                             # a crate goes from where goods stand to the nearest shop's door that is not next to it
		var best = null
		for q in doors: if (q.pos as Vector2).distance_to(loads[k][0]) > 70.0 and (best == null or (q.pos as Vector2).distance_to(loads[k][0]) < (best.pos as Vector2).distance_to(loads[k][0])): best = q
		if best != null: add.call("load", loads[k][0], "side", loads[k][1], {"to": _free_near(best.pos + Vector2(-16.0 if k % 2 else 18.0, 6.0))})
	for id in DB.BOARDS: if DB.BOARD_AT.has(id): var bp := (c + Vector2(DB.BOARD_AT[id][0], DB.BOARD_AT[id][1])) * T + Vector2(8, 12); add.call("board", bp + Vector2(-9, 9), "up"); add.call("board", bp + Vector2(9, 9), "up")
	var st: Vector2 = town.stage_at()                                   # the player's place, and those who stop to listen, in a half circle before it
	add.call("stage", st, "front")
	for a in [172.0, 142.0, 108.0, 72.0, 38.0, 8.0]: var o := Vector2.from_angle(deg_to_rad(a)) * Vector2(56, 40); add.call("listen", st + o, "up" if o.y > 18.0 else "side", st)
	add.call("easel", town.easel_at() + Vector2(-14, 7), "up")
	for k in 2: var tb: Vector2 = town.cards_at(); spots.append({"pos": _free_near(tb + Vector2(-30.0 if k == 0 else 30.0, 4.0)), "face": "side", "kind": "cards", "door": tb, "seat": tb + Vector2(-19.0 if k == 0 else 19.0, 1.0), "who": null})
	for k in 3: add.call("feed", (c + Vector2(-4.0 + k * 4.5, 4.6)) * T, "side", (c + Vector2(-4.0 + k * 4.5 + (1.6 if k != 2 else -1.6), 4.7)) * T)

func _begin_at(i: int) -> Vector2:
	## Somewhere on the streets to begin from: by a spot people go to.
	var q: Dictionary = spots[(i * 13 + 5) % spots.size()]; return q.pos + Vector2(0, 6)

func _awake(f: Dictionary) -> bool: var h := G.hour(); return h >= float(f.up) and h < float(f.bed)
static func dark() -> bool: var h := G.hour(); return h >= 19.6 or h < 6.0

# ------------------------------------------------------------------ what they look like at it
static var _acts := {}
static func acts(child: bool) -> Dictionary:
	if _acts.is_empty(): _acts = JSON.parse_string(FileAccess.get_file_as_string("res://data/do.json"))
	return _acts["child" if child else "adult"]
func _show(f: Dictionary, act := "", side := "s", tm := 0.0) -> void:
	## One picture of somebody at something (their second sheet), or, with no act, their own sheet again.
	var s: Sprite2D = f.n; var to := "do" if act != "" else ""
	if String(f.shown) != to:
		var path := String(f.sheet) if act == "" else "res://assets/actors/do/%s" % String(f.sheet).get_file(); var tx: Texture2D = f.get("tex_" + to, null)
		if tx == null: tx = load(path); f["tex_" + to] = tx
		s.frame = 0; s.texture = tx; s.hframes = Looks.COLS; s.vframes = int(tx.get_height() / 40); f.shown = to
	if act == "": return
	var a: Array = acts(f.child)[act][side]; s.frame = int(a[0]) + posmod(int(tm), int(a[1]))
static func lantern(w, s: Sprite2D, path: String) -> void:
	## Whoever walks with a lantern in hand has its light with them, in a friend's game too.
	var on := path.contains("/do/") and not path.contains("child") and s.frame >= int(acts(false).lantern.s[0]) and s.visible; var l = s.get_meta("lamp_l") if s.has_meta("lamp_l") else null
	if on and not is_instance_valid(l): var n: PointLight2D = w._town_light(s.position, 0.95, Color(1.0, 0.80, 0.50)); s.set_meta("lamp_l", n); s.tree_exiting.connect(n.queue_free, CONNECT_ONE_SHOT); l = n
	if is_instance_valid(l): l.visible = on; l.position = s.position + Vector2(-7.0 if s.flip_h else 7.0, -11.0)
func _feet(f: Dictionary, side: int, far: float, fast := false) -> void:
	## Somebody has gone this far: their feet, and what they are carrying.
	if String(f.hold) == "": _show(f); Looks.go(f.n, side, far, fast); return
	f["ph"] = fposmod(float(f.get("ph", 0.0)) + far / Looks.WALK_PX, 1.0); _show(f, String(f.hold), ["s", "f", "b", "q", "r"][side], float(f.ph) * 8.0)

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
	## The next thing to do: home when it is time, their work, or an errand, near rather than far, and never where someone already is.
	var got: bool = String(f.hold) == "carry" and f.has("spot") and f.spot.has("to")
	if got: var to: Vector2 = f.spot.to; _leave(f); f.hold = "carry"; _go(f, {"pos": to, "face": "side", "kind": "drop", "who": null, "door": to + Vector2(12, 0), "seat": Vector2.ZERO}); return      # the crate they have just lifted has somewhere to go
	_leave(f)
	if String(f.hold) == "carry": f.hold = ""
	if dark() and not f.child and String(f.hold) == "" and f.i % 3 != 0: f.hold = "lantern"
	elif not dark() and String(f.hold) == "lantern": f.hold = ""
	if not _awake(f): _go(f, f.home); return
	if f.child: _play(f); return
	var h := G.hour()
	for r in ROLES.get(String(f.role), []):
		if h >= float(r[0]) and h < float(r[1]) and randf() < float(r[3]) and _to_kind(f, String(r[2])): return
	var odds := {}
	for d in DAY: if h < float(d[0]): odds = d[1]; break
	var sum := 0.0; for k in odds: sum += float(odds[k])
	var x := randf() * sum; var kind := "shop"
	for k in odds:
		x -= float(odds[k])
		if x <= 0.0: kind = k; break
	if kind == "listen" and not _playing(): kind = "bench"
	if kind == "chat": if _to_friend(f): return
	if kind != "chat" and _to_kind(f, kind): return
	for k in ["window", "fountain", "bench", "shop"]: if _to_kind(f, k): return
	f.wait = 2.0; f.mode = "stay"

func _to_kind(f: Dictionary, kind: String) -> bool:
	## Off to a free spot of this kind, the nearer of two: people do not cross the whole town for every errand.
	if kind == "home": _go(f, f.home); return true
	var last = f.get("last", null); var pool: Array = spots.filter(func(q): return q.kind == kind and q.who == null and (not is_same(q, last) or kind in ["stage", "easel"]))
	if pool.is_empty(): return false
	var s: Sprite2D = f.n; var best: Dictionary = pool[randi() % pool.size()]; var two: Dictionary = pool[randi() % pool.size()]
	if kind == "lamp": for q in pool: if q.pos.distance_to(s.position) < two.pos.distance_to(s.position) and float(q.get("lit", -1.0)) != floorf(G.hour() / 12.0): two = q      # the lamplighter takes them one after another
	if two.pos.distance_to(s.position) < best.pos.distance_to(s.position): best = two
	_go(f, best); return f.mode == "go"

func _to_friend(f: Dictionary) -> bool:
	## A word with someone who has a moment.
	var s: Sprite2D = f.n
	for k in 10:
		var o: Dictionary = town.walkers[randi() % town.walkers.size()]
		if is_same(o, f) or o.child or o.mode != "stay" or o.has("pal") or o.get("sat", false) or String(o.get("spot", {}).get("kind", "")) in ["stage", "easel", "load", "drop", "cards", "listen", "lamp", "feed"] or o.n.position.distance_to(s.position) > 280.0 or not o.n.visible: continue
		var side := -1.0 if s.position.x < o.n.position.x else 1.0; var p := _free_near(o.n.position + Vector2(18.0 * side, 1.0))
		if absf(p.x - o.n.position.x) < 10.0 or town.walkers.any(func(q): return not is_same(q, o) and not is_same(q, f) and q.n.visible and q.goal.distance_to(p) < 20.0): continue      # no crowding
		o.wait = maxf(float(o.wait), p.distance_to(s.position) / float(f.speed) * 1.5 + 6.0); o["pal"] = f; f["pal"] = o
		_go(f, {"pos": p, "face": "side", "kind": "chat", "who": null}); return f.mode == "go"
	return false

func _playing() -> bool: return town.walkers.any(func(o): return o.mode == "stay" and String(o.get("spot", {}).get("kind", "")) == "stage")

func _play(f: Dictionary) -> void:
	## Children: tag round the square (one is it, and runs after the nearest; the others run off), a ball between two, a skipping rope, a kite, or the shop window.
	var kids: Array = town.walkers.filter(func(o): return o.child and o.n.visible and _awake(o)); var c: Vector2 = (Vector2(world.centers["city"]) + Vector2(0.5, 3.0)) * T
	if f.get("it", false) and kids.size() >= 2:
		var prey = null
		for o in kids: if not is_same(o, f) and o.get("safe", 0.0) <= 0.0 and not String(o.get("spot", {}).get("kind", "")) in ["ball", "skip", "kite"] and (prey == null or o.n.position.distance_to(f.n.position) < prey.n.position.distance_to(f.n.position)): prey = o
		if prey != null and randf() < 0.9: _go(f, {"pos": _free_near(prey.n.position), "face": "side", "kind": "chase", "who": null, "prey": prey}); return
		f["it"] = false
	if kids.size() >= 2 and not kids.any(func(o): return o.get("it", false)) and randf() < 0.4: kids[randi() % kids.size()]["it"] = true
	var r := randf()
	if r < 0.22:                                                       # a ball, with whoever is free
		for o in kids:
			if is_same(o, f) or o.mode != "stay" or o.has("pal") or o.get("it", false) or o.n.position.distance_to(f.n.position) > 220.0: continue
			var at := _free_near(c + Vector2(randf_range(-96, 84), randf_range(20, 66))); var b := _free_near(at + Vector2(52, 0))
			if absf(b.y - at.y) > 6.0 or b.x - at.x < 34.0: break
			_leave(o); f["pal"] = o; o["pal"] = f; _go(f, {"pos": at, "face": "side", "kind": "ball", "who": null, "door": b}); _go(o, {"pos": b, "face": "side", "kind": "ball", "who": null, "door": at}); return
	elif r < 0.40: _go(f, {"pos": _free_near(c + Vector2(randf_range(-120, 120), randf_range(16, 74))), "face": "front", "kind": "skip" if randf() < 0.6 else "kite", "who": null}); return
	elif r < 0.52 and _to_kind(f, "window"): f.spot = {"pos": f.spot.pos, "face": "side", "kind": "point", "who": null, "door": f.spot.pos + Vector2(20, 0)}; return
	var p := _free_near(c + Vector2(randf_range(-150, 150), randf_range(-40, 90))); _go(f, {"pos": p, "face": "front", "kind": "run", "who": null})

func _go(f: Dictionary, q: Dictionary) -> void:
	var w := way(f.n.position, q.pos)
	if w.is_empty(): f.mode = "stay"; f.wait = randf_range(1.0, 2.0); f.erase("pal"); return
	q["who"] = f if q.kind != "home" else null; f["spot"] = q; f.path = w; f.mode = "go"; f.goal = q.pos; f.held = 0.0; f["jams"] = 0

func _leave(f: Dictionary) -> void:
	## Gives up the spot they had, gets up from a bench, puts away what they had in their hands, and lets whoever they were with go.
	if f.has("spot"):
		if is_same(f.spot.get("who"), f): f.spot.who = null
		if String(f.spot.kind) in ["shop", "stall"] and not dark() and String(f.hold) == "" and not f.child and randf() < 0.55: f.hold = "basket"      # they have bought something
		f["last"] = f.spot; f.erase("spot")
	f["act"] = ""; _put_down(f)
	if f.get("sat", false): _stand(f)
	if f.has("pal"):
		var o: Dictionary = f.pal; f.erase("pal")
		if is_same(o.get("pal"), f): o.erase("pal"); o.wait = minf(float(o.wait), 1.0)
	f.bub.visible = false

func _inside(f: Dictionary, kind: String, secs: float) -> void:
	f.mode = "in"; f["indoors"] = true; f.wait = secs; f.n.visible = false; f.see = 0.0; f.n.modulate.a = 0.0; f.bub.visible = false; f["where"] = kind; f.hold = ""; _show(f)
	if kind == "home": f.n.position = f.home.pos; f["spot"] = f.home

func _arrive(f: Dictionary) -> void:
	var q: Dictionary = f.spot; var s: Sprite2D = f.n; var kind := String(q.kind); f.path = PackedVector2Array(); f.held = 0.0; f.face = q.face; f["act"] = kind; f["at"] = 0.0
	var st: Array = STAY.get(kind, [3.0, 7.0]); f.wait = randf_range(st[0], st[1])
	if q.face == "side" and q.get("door", Vector2.ZERO) != Vector2.ZERO: s.flip_h = q.door.x < s.position.x
	match kind:
		"shop", "home": f.mode = "enter"; f["ph"] = 0.0; if q.face == "side": s.flip_h = (q.door.x if q.door != Vector2.ZERO else q.pos.x - 1.0) < s.position.x
		"bench", "cards": f.mode = "stay"; _sit(f, q)
		"chat":
			f.mode = "stay"; f.wait = randf_range(9.0, 18.0) if f.has("pal") else 0.3; f["say"] = 0.6
			if f.has("pal"): var o: Dictionary = f.pal; o.wait = f.wait; o.face = "side"; o["act"] = "chat"; o["say"] = 2.4; o["at"] = 0.0; s.flip_h = o.n.position.x < s.position.x; o.n.flip_h = not s.flip_h
		"chase":
			if q.prey.n.position.distance_to(s.position) < 16.0:
				f["it"] = false; q.prey["it"] = true; q.prey["safe"] = 0.0; f["safe"] = 3.0; f.mode = "stay"; f.wait = 0.2; q.prey.wait = 1.0; q.prey.mode = "stay"; q.prey.path = PackedVector2Array(); q.prey["act"] = ""; _say(q.prey, "Hey!")
			else: f.mode = "stay"; f.wait = 0.0
		"run": f.mode = "stay"; f.wait = randf_range(0.1, 1.2)
		"load": f.mode = "stay"; f.hold = ""
		"ball": f.mode = "stay"; if not f.has("pal"): f.wait = 0.3
		_: f.mode = "stay"

func _say(f: Dictionary, what: String) -> void:
	Speech.put(f.bub, what); f["bub_t"] = 1.5

# ------------------------------------------------------------------ sitting
static var _bench := {}
static func bench_tex(path: String) -> Texture2D:
	## A townsperson sitting on a bench, facing us.
	if not _bench.has(path): _bench[path] = Looks.cut(path.trim_prefix("res://assets/").trim_suffix(".png"), Looks.other(1, Looks.SIT))
	return _bench[path]
func _sit(f: Dictionary, q: Dictionary) -> void:
	var s: Sprite2D = f.n; f["sat"] = true; f["from"] = s.position; s.position = q.seat; f["seat"] = q.seat; f.goal = q.seat; var h := G.hour()
	if String(q.kind) == "cards": s.flip_h = q.door.x < q.seat.x; return
	s.flip_h = false; f.act = "eat" if h > 11.4 and h < 13.8 and randf() < 0.75 else ("read" if not dark() and randf() < 0.55 else "sit")
func _stand(f: Dictionary) -> void:
	var s: Sprite2D = f.n; f["sat"] = false; _show(f); s.frame = 17; s.position = f.from; f.goal = s.position

# ------------------------------------------------------------------ every frame
func talked_to(f: Dictionary, from: Vector2) -> void:
	## Someone speaks to them: they stop where they are and turn round. Anyone sitting stays sitting.
	f["hush"] = 3.0; f.face = "side"
	if not f.get("sat", false): f.n.flip_h = from.x < f.n.position.x

func tick(dt: float) -> void:
	if stale: _lay()
	crowd = town.walkers + [{"n": world.player, "me": true}]; var eyes: Array = town.city_eyes(); hail = maxf(0.0, hail - dt)
	for f in town.walkers:
		var s: Sprite2D = f.n; f.t += dt; f["safe"] = maxf(0.0, float(f.get("safe", 0.0)) - dt); f["hailed"] = maxf(0.0, float(f.get("hailed", 0.0)) - dt)
		if f.has("bub_t"):
			f.bub_t -= dt
			if f.bub_t <= 0.0: f.erase("bub_t"); f.bub.visible = false
		if String(f.hold) == "lantern" or s.has_meta("lamp_l"): lantern(world, s, String(s.texture.resource_path))
		if float(f.get("hush", 0.0)) > 0.0: f.hush -= dt; _still(f, dt); continue
		match String(f.mode):
			"in":
				f.wait -= dt
				if String(f.where) == "home" and not _awake(f): f.wait = maxf(f.wait, randf_range(0.5, 6.0)); continue
				if f.wait > 0.0 and not (String(f.where) == "home" and f.wait > 100.0): continue
				f.mode = "exit"; f["ph"] = 0.0; f.indoors = false; s.visible = true
			"enter", "exit":                                            # through the door: a step in and out of sight, or out of it and into the street
				f.ph += dt * 2.6; var k := clampf(f.ph, 0.0, 1.0); var q: Dictionary = f.spot; var into := Vector2(0, -6) if q.face == "up" else Vector2(-7 if q.door != Vector2.ZERO and q.door.x < q.pos.x else 7, -1)
				var g := k if f.mode == "enter" else 1.0 - k; s.position = q.pos + into * g; s.modulate.a = 1.0 - clampf(g * 1.6 - 0.5, 0.0, 1.0)
				_show(f); Looks.go(s, town._facing(f, s, into if f.mode == "enter" else -into), 17.0 * dt)
				if f.ph >= 1.0:
					if f.mode == "enter": var how: Array = GONE[String(q.kind)]; _inside(f, String(q.kind), randf_range(how[0], how[1]))
					else: s.modulate.a = 1.0; f.goal = s.position; _leave(f); f.mode = "stay"; f.wait = 0.1; q.who = null
			"stay":
				f.wait -= dt; _still(f, dt)
				if f.has("pal") and f.has("say") and f.mode == "stay" and String(f.get("act", "")) == "chat":        # taking turns to talk
					f.say -= dt
					if f.say <= 0.0 and f.pal.mode == "stay" and f.pal.n.position.distance_to(s.position) < 30.0: f.say = randf_range(4.4, 6.0); f["talk"] = 2.1; _say(f, SAYS[randi() % SAYS.size()]); if randf() < 0.3: f.pal["laugh"] = 1.6
				if f.wait <= 0.0 or (not _awake(f) and String(f.get("spot", {}).get("kind", "")) != "home" and f.wait > 3.0): _pick(f)
			"go": _step(f, dt, eyes.any(func(e): return s.position.distance_squared_to(e) < 160000.0))
const SAYS := ["...", "Ha!", "Hm.", "Oh?", "No!", "Deal.", "Really?", "Sure.", "You did what?", "Nice day.", "See you later."]
const HAILS := [["Good morning!", "Morning!"], ["Hi there!", "Hello!", "Nice shop!"], ["Good evening!", "Evening!"]]
var hail := 0.0                                                      # not everybody at once

func _still(f: Dictionary, dt: float) -> void:
	## Somebody standing or sitting where they are: what they are at, or a breath and a look about.
	var s: Sprite2D = f.n; var act := String(f.get("act", "")); f["at"] = float(f.get("at", 0.0)) + dt; var tm: float = f.at
	if float(f.get("hush", 0.0)) > 0.0 and not f.get("sat", false): _show(f); s.frame = int(f.t * 2.0) % 2; return
	match act:
		"sit": _show(f); s.frame = Looks.other(1, Looks.SIT); return
		"read": _show(f, "read", "f", 1.0 if fmod(tm, 6.0) > 5.6 else 0.0); return
		"eat": _show(f, "eat", "f", 1.0 if fmod(tm, 3.2) > 2.2 else 0.0); return
		"cards":
			_show(f, "cards", "s", 1.0 if fmod(tm + f.i * 1.7, 5.2) > 4.5 else 0.0); return
		"sweep":                                                         # a few strokes one way, a step on, and back
			_show(f, "sweep", "s", tm * 6.0); var gone := s.position.x + (-1.0 if s.flip_h else 1.0) * 5.0 * dt; s.position.x = gone
			if absf(gone - float(f.goal.x)) > 15.0: s.flip_h = gone > float(f.goal.x)
			if int(tm * 6.0) % 4 == 2 and int((tm - dt) * 6.0) % 4 != 2 and _seen(s): world.puff(s.position + Vector2(-9.0 if s.flip_h else 9.0, 0), 2, Color("cbb894"), 7.0, 0.35)
			return
		"water": _show(f, "water", "s", tm * 5.0); return
		"mend":
			var m := fmod(tm, 1.0); _show(f, "hammer", "s", 0.0 if m < 0.52 else (1.0 if m < 0.60 else 2.0))
			if m >= 0.60 and fmod(tm - dt, 1.0) < 0.60 and _seen(s): Sfx.play("build", 0.10, 0.25)
			return
		"stage":
			var beat := tm * 3.6; _show(f, "lute", "f", [0, 1, 2, 1][int(beat) % 4]); f["note"] = float(f.get("note", 0.0)) - dt
			if f.note <= 0.0: f.note = randf_range(0.5, 0.9); _note(s.position + Vector2(randf_range(4, 10), -24))
			return
		"listen":
			var on := _playing()
			if not on: f.wait = minf(f.wait, 2.0)
			if on and fmod(tm + f.i * 0.37, 7.0) > 5.2: _show(f, "clap", "b" if String(f.face) == "up" else "f", tm * 7.0); return
		"easel": _show(f, "paint", "b", 1.0 if fmod(tm, 1.5) > 0.8 else 0.0); return
		"feed":
			_show(f, "feed", "s", 1.0 if fmod(tm, 2.0) > 1.4 else 0.0); town.call_birds(s.position + Vector2(-26.0 if s.flip_h else 26.0, 3.0), dt); return
		"lamp":
			_show(f, "lamp", "s", tm * 5.0)
			if tm > 1.5 and tm - dt <= 1.5:
				f.spot["lit"] = floorf(G.hour() / 12.0)
				if _seen(s): world.fx("sparkle", 5, f.spot.door + Vector2(0, -26), 0, Color("ffd98a"), 9.0)
			return
		"load", "drop":
			_show(f); s.frame = Looks.last(0, Looks.KNEEL + (1 if tm > 0.45 else 0))
			if tm > 0.6: f.hold = "carry" if act == "load" else ""
			return
		"drink": _show(f, "drink", "s", 1.0 if fmod(tm, 3.4) > 2.5 else 0.0); return
		"ball": if _ball(f, dt): return
		"skip": _show(f, "skip", "f", tm * 7.0); s.position.y = float(f.goal.y) - (3.0 if int(tm * 7.0) % 4 == 2 else 0.0); return
		"kite": _show(f, "kite", "s", tm * 1.2); _kite(f, dt); return
		"point": _show(f, "point", "s"); return
		"chat":
			f["talk"] = maxf(0.0, float(f.get("talk", 0.0)) - dt); f["laugh"] = maxf(0.0, float(f.get("laugh", 0.0)) - dt); _show(f)
			if f.laugh > 0.0: s.frame = Looks.last(0, Looks.LAUGH) if int(f.t * 6.0) % 2 == 0 else 0
			elif f.talk > 0.0: s.frame = Looks.last(0, Looks.TALK + int(f.t * 2.2) % 2)
			else: s.frame = int(f.t * 2.0) % 2
			return
	_show(f); var pl = world.player                                      # nothing in particular: a word for a hero who comes by
	if hail <= 0.0 and float(f.hailed) <= 0.0 and act != "listen" and s.position.distance_squared_to(pl.position) < 1500.0 and not pl.dead and world.zone.is_empty():
		hail = 16.0; f.hailed = 150.0; f["wave"] = 1.5; var h := G.hour(); var L: Array = HAILS[0 if h < 11.5 else (1 if h < 18.0 else 2)]; _say(f, L[randi() % L.size()])
	if float(f.get("wave", 0.0)) > 0.0: f.wave -= dt; f.wait = maxf(f.wait, 0.4); _wave(s, pl.position, f.t); return
	var fr := String(f.face); s.frame = (34 if fr == "up" else (17 if fr == "front" else 0)) + int(f.t * 2.0) % 2
	if fr != "side":
		var ip: Array = Ambient.idle_pose(f.t, s.get_instance_id(), 2 if fr == "up" else 1); s.frame = ip[0]
		if int(ip[1]) >= 0: s.flip_h = int(ip[1]) == 1

func _seen(s: Sprite2D) -> bool: return world.player.position.distance_squared_to(s.position) < 62500.0

# ------------------------------------------------------------------ a ball, a kite, notes in the air: small pictures that a friend's game is shown too, as people are
static func _bit(w, name: String, frames: int, at: Vector2) -> Sprite2D:
	var n := Sprite2D.new(); n.texture = load("res://assets/actors/do/_%s.png" % name); n.hframes = frames; n.position = at; w.ents.add_child(n); return n
func _put_down(f: Dictionary) -> void:
	for k in ["ball_n", "kite_n"]:
		if f.has(k) and is_instance_valid(f[k]): f[k].queue_free()
		f.erase(k)
func _ball(f: Dictionary, dt: float) -> bool:
	## Two children kick a ball to one another. Whoever came first has it to begin with; the ball belongs to them both and is drawn once.
	var o = f.get("pal")
	if o == null: f.wait = minf(f.wait, 0.4); return false
	if String(o.get("act", "")) != "ball" or o.mode != "stay": _show(f); return false
	if not f.has("ball_n") and not o.has("ball_n"): f["ball_n"] = _bit(world, "ball", 4, f.n.position); f["ball_t"] = 0.0; f["ball_to"] = true
	f["kick"] = maxf(0.0, float(f.get("kick", 0.0)) - dt)
	if f.kick > 0.0: _show(f, "kick", "s", 0.0 if f.kick > 0.42 else (1.0 if f.kick > 0.34 else 2.0))
	else: _show(f); f.n.frame = int(f.t * 3.0) % 2
	if f.has("ball_n") and is_instance_valid(f.ball_n):
		f.ball_t += dt / 0.95; var a: Dictionary = f if f.ball_to else o; var b: Dictionary = o if f.ball_to else f; var k := clampf(f.ball_t, 0.0, 1.0); var p: Vector2 = a.n.position.lerp(b.n.position, k); var way_ := signf(b.n.position.x - a.n.position.x)
		p.x += way_ * lerpf(8.0, -8.0, k); f.ball_n.position = p + Vector2(0, 1); f.ball_n.offset = Vector2(0, -5.0 - absf(sin(k * PI * 2.0)) * 9.0 * (1.0 - k * 0.6)); f.ball_n.frame = posmod(int(f.ball_n.position.x / 5.0), 4)
		if f.ball_t >= 1.0: f.ball_t = 0.0; f.ball_to = not f.ball_to; b["kick"] = 0.5
	return true
func _kite(f: Dictionary, dt: float) -> void:
	if not f.has("kite_n"): f["kite_n"] = _bit(world, "kite", 2, f.n.position); f.kite_n.z_index = 3
	var side := -1.0 if f.n.flip_h else 1.0; f.kite_n.position = (f.n.position + Vector2(side * (44.0 + sin(f.t * 0.9) * 9.0), -70.0 + sin(f.t * 1.7) * 6.0)).round(); f.kite_n.frame = int(f.t * 3.0) % 2
	if randf() < dt * 0.15: _say(f, ["Higher!", "Look!", "Whoa!"][randi() % 3])
func _note(at: Vector2) -> void:
	if not _seen_at(at): return
	var n := _bit(world, "note", 2, at); n.frame = randi() % 2; n.z_index = 4; var tw := n.create_tween().set_parallel(); tw.tween_property(n, "position", at + Vector2(randf_range(-10, 16), -26.0), 1.5); tw.tween_property(n, "modulate:a", 0.0, 0.6).set_delay(0.9); tw.chain().tween_callback(n.queue_free)
func _seen_at(p: Vector2) -> bool: return town.city_eyes().any(func(e): return p.distance_squared_to(e) < 90000.0)

func keeper(k: Dictionary, dt: float) -> void:
	## A shopkeeper at their door: they come out at half past six, sweep the step, and are there all day, with a word for whoever passes; at nine they go in.
	var h := G.hour(); var s: Sprite2D = k.n
	if not k.has("sheet"): k["sheet"] = String(s.texture.resource_path); k["shown"] = ""; k["child"] = false; k["home"] = s.position; k["i"] = town.keepers.find(k); k["hold"] = ""
	var stall: bool = k.get("stall", false); var out: bool = stall or (h >= 6.4 + 0.05 * k.i and h < 21.0); s.visible = out
	if not out: return
	k["at"] = float(k.get("at", 0.0)) + dt; var tm: float = k.at
	if not stall and (h < 8.0 or (h > 18.8 and h < 19.6)):                # morning and evening: the step is swept
		var x := sin(tm * 0.45) * 13.0; var was := s.position.x; s.position = k.home + Vector2(x, 0); if absf(s.position.x - was) > 0.001: s.flip_h = s.position.x < was
		_show(k, "sweep", "s", tm * 6.0); return
	if s.position != k.home: s.position = k.home
	if h > 12.0 + 0.2 * (k.i % 5) and h < 12.5 + 0.2 * (k.i % 5): s.flip_h = k.i % 2 == 1; _show(k, "drink", "s", 1.0 if fmod(tm, 3.4) > 2.5 else 0.0); return
	_show(k); var pl = world.player; k["hailed"] = maxf(0.0, float(k.get("hailed", 0.0)) - dt); k["wave"] = maxf(0.0, float(k.get("wave", 0.0)) - dt)
	if k.hailed <= 0.0 and s.position.distance_squared_to(pl.position) < 3000.0 and world.zone.is_empty(): k.hailed = 90.0; k.wave = 1.6
	if k.wave > 0.0: _wave(s, pl.position, k.t); return
	if s.position.distance_squared_to(pl.position) < 4900.0 and world.zone.is_empty() and not pl.dead: Looks.stand(s, pl.position - s.position, k.t); return      # 1.29.0: a keeper turns to whoever comes up to them
	var ip: Array = Ambient.idle_pose(k.t, s.get_instance_id(), 1); s.frame = ip[0]; s.flip_h = int(ip[1]) == 1

func _wave(s: Sprite2D, at: Vector2, tm: float) -> void:
	## A wave at a hero who comes by, turned toward them. (With their back to us only the arm would show: whoever stands below waves over the shoulder.)
	var to := at - s.position; to.y = maxf(to.y, -0.3 * absf(to.x)); var side := Looks.face(s, to if to.length() > 1.0 else Vector2.DOWN); s.frame = Looks.last(side, Looks.WAVE) if int(tm * 5.0) % 3 > 0 else Looks.last(side, Looks.TALK)

func _step(f: Dictionary, dt: float, near: bool) -> void:
	## One step along the way, keeping to the right of anyone coming, and waiting a moment behind someone in front.
	var s: Sprite2D = f.n; var path: PackedVector2Array = f.path
	if path.is_empty(): _arrive(f); return
	var to: Vector2 = path[0] - s.position; var last: bool = path.size() == 1
	if to.length() < (2.0 if last else 7.0):
		path.remove_at(0); f.path = path
		if path.is_empty(): _arrive(f)
		return
	if String(f.spot.kind) in ["chat", "ball"] and not f.has("pal"): f.path = PackedVector2Array(); f.mode = "stay"; f["act"] = ""; f.wait = 0.3; f.face = "front"; return      # they have gone off somewhere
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
	_feet(f, town._facing(f, s, to), s.position.distance_to(before), f.child and float(f.speed) > 40.0)
	if s.position.distance_to(before) < pace * 0.3: f.held += dt
	else: f.held = maxf(0.0, f.held - dt * 2.0)
	if f.held > 0.35:                                                  # held up: they look for another way from the middle of the street, and if that fails too, they think of something else to do
		f.held = 0.0; f.jams = (int(f.jams) + 1) if (f.get("jam_at", Vector2.INF) as Vector2).distance_to(s.position) < 20.0 else 1; f["jam_at"] = s.position
		if f.jams >= 3: _leave(f); f.path = PackedVector2Array(); f.mode = "stay"; f.wait = randf_range(0.4, 1.2); f.face = "front"; f.goal = s.position; return
		var c := _free_near(s.position); var w3 := way(c, f.spot.pos)
		if w3.is_empty(): f.jams = 3
		else: w3.insert(0, (Vector2(_cell(c)) + Vector2(0.5, 0.5)) * T); f.path = w3
