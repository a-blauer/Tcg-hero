class_name BringIn
extends RefCounted
## 1.25.1: whatever you have built stands in a room of your shop. The rooms were not always where they are now: until 0.42.0 the land was wider, and the shop lay
## at another place on it. A save from then kept its stations and cases where those rooms used to be: out of sight, in a bare shop, while the Build screen went on
## counting them. And when the shop grew, the back room's wall moved away from what hung on it.
## Each time a shop is opened (World.setup) or has grown (World.rebuild_shop) this looks for whatever stands where nothing of its kind can be. A whole shop from the
## old land moves as it stood; anything else goes to the nearest free place in a room it belongs in. What stands in a room is left alone, unless it blocks a door,
## the stairs, the stock hatch or the Finished Cards bin (Town.clear_why). It works on G.state only: Town.net_sync draws what has moved.

const OLD_MID := Vector2i(2368, 2876)      # what World._shop_mid() was until 0.42.0
static func old_block() -> Rect2i: return Rect2i(OLD_MID - Vector2i(64, 60), Vector2i(DB.BLOCK, DB.BLOCK))      # and the piece of the map the shop had to itself

static func rooms(w) -> Array:
	## Every floor something may stand on: [the room, whose side of the shop it is (DB.side_of)].
	var out := [[w.shop_rect(), "front"], [w.back_rect(), "back"]]
	if w.has_loft(): out.append([w.loft_rect(), "back"])
	out.append([w.up_rect(), "back"]); return out

static func stands(w, b: Dictionary) -> bool:
	## Whether a piece is somewhere a piece of its kind can be.
	var type := String(b.type); var t := Vector2i(int(b.tx), int(b.ty)); var sp := Decor.spot(type)
	if not DB.BUILDINGS.has(type) or sp == "window": return true      # a window piece's place is its pane, which Town.keep_street sees to
	if sp == "wall": return _why(w, b) in ["", "Something is already hanging there"]
	if sp == "street" or w.town.can_go_out(type):                      # out on the pavement, or where it was before the front wall moved: Town.keep_street takes it along
		var y1: int = w.shop_rect().end.y; var was := int(G.state.get("street_y", y1))
		if absi(t.x - w._shop_mid().x) < 60 and ((t.y > y1 and t.y <= y1 + 4) or (t.y > was and t.y <= was + 4)): return true
		if sp == "street": return false
	var f: Rect2i = w.town.rect_of(b)
	for i in World.BEDROOMS:
		if w.up_bed(i).encloses(f): return true                          # nothing goes in a bedroom any more, but what an older save has there stays
	for q in rooms(w):
		if q[0].encloses(f): return not Decor.blocks(type) or _open(w, q, f)
	return false

static func _why(w, b: Dictionary) -> String:
	## Why a wall piece cannot hang where it is, or "".
	w.town.skip_uid = int(b.uid); var why: String = w.town._wall_why(String(b.type), Vector2i(int(b.tx), int(b.ty)), {"row": int(b.get("row", 0)), "hang": int(b.get("hang", 0))}); w.town.skip_uid = 0; return why
static func _open(w, q: Array, f: Rect2i) -> bool:
	## Whether a footprint leaves the ways through a room clear.
	for y in range(f.position.y, f.end.y):
		for x in range(f.position.x, f.end.x):
			if w.town.clear_why(q[0], q[1], x, y) != "": return false
	return true

static func fits(w, b: Dictionary, t: Vector2i, taken: Array, how := 0) -> bool:
	## Whether something that takes up the floor can stand here: in a room of its side, on nothing else, and out of the ways through. taken: [footprint, the tiles in
	## front of it] of everything that stands already. how: 0 leaves room to walk up to it and to what is round it, 1 only to it, 2 is wherever it goes in.
	var f := Rect2i(t, w.town.rect_of(b).size); var side: String = DB.side_of(String(b.type)); var q := []
	for r in rooms(w):
		if r[0].encloses(f) and (side == "any" or side == String(r[1])): q = r
	if q.is_empty(): return false
	for o in taken:
		if o[0].intersects(f) or (how == 0 and o[1].any(func(c): return f.has_point(c))): return false
	if how < 2:
		for c in _front(w, b, f):
			if not q[0].has_point(c) or taken.any(func(o): return o[0].has_point(c)): return false
	return _open(w, q, f)
static func standing(w, but := {}) -> Array:
	## What takes up the floor now, but for the pieces with these uids: the list fits() asks for.
	return G.state.buildings.filter(func(b): return not but.has(int(b.uid)) and DB.BUILDINGS.has(String(b.type)) and Decor.blocks(String(b.type))).map(func(b): return _spot(w, b))
static func _spot(w, b: Dictionary) -> Array: var f: Rect2i = w.town.rect_of(b); return [f, _front(w, b, f)]
static func _front(w, b: Dictionary, f: Rect2i) -> Array: return [] if Decor.is_decor(String(b.type)) else w.town.front_cells(f, int(b.get("rot", 0)))

static func _tiles(from: Vector2i, rs: Array) -> Array:
	## Every tile of these rooms, the nearest first.
	var out := []
	for r in rs:
		for y in range(r.position.y, r.end.y):
			for x in range(r.position.x, r.end.x): out.append(Vector2i(x, y))
	out.sort_custom(func(p, q): return absi(p.x - from.x) + absi(p.y - from.y) < absi(q.x - from.x) + absi(q.y - from.y)); return out

static func _place(w, b: Dictionary, taken: Array) -> bool:
	## The nearest place for a piece: true if there was one.
	var type := String(b.type); var sp := Decor.spot(type); var at := Vector2i(int(b.tx), int(b.ty)); var rot := posmod(int(b.get("rot", 0)), 4); var found = null
	if sp in ["window", "street"]: return false
	if Decor.blocks(type):
		var near := _tiles(at, rooms(w).map(func(q): return q[0]))
		for how in 3:
			for t in near:
				if found == null and fits(w, b, t, taken, how): found = t; break
			if found != null: break
	else:
		w.town.skip_uid = int(b.uid); var info := {"row": int(b.get("row", 0)), "hang": 0}
		var rs: Array = w.town.wall_rooms().map(func(r): return Rect2i(r.position, Vector2i(r.size.x, 1))) if sp == "wall" else rooms(w).map(func(q): return q[0])
		for t in _tiles(at, rs):
			if (w.town._wall_why(type, t, info) if sp == "wall" else (w.town._rug_why(type, t, rot) if sp == "rug" else w.town._over_why(type, t, rot))) == "": found = t; break
		w.town.skip_uid = 0
		if found != null: b.erase("hang")
	if found == null: return false
	for h in w.town.hung_on(int(b.uid)): h["tx"] = int(h.tx) + found.x - at.x; h["ty"] = int(h.ty) + found.y - at.y      # what hangs on a freestanding wall goes with it
	b["tx"] = found.x; b["ty"] = found.y; return true

static func all(w) -> int:
	## Brings in everything that is out of place, and says how many pieces that was.
	if Net.client(): return 0                                          # playing together, the host's game sees to the shop
	var old := old_block(); var by: Vector2i = w._shop_mid() - OLD_MID; var out := []; var ids := {}; var from_old := false
	for b in G.state.buildings:
		var t := Vector2i(int(b.tx), int(b.ty))
		if old.has_point(t): b["tx"] = t.x + by.x; b["ty"] = t.y + by.y; b["_old"] = true; from_old = true; out.append(b); ids[int(b.uid)] = true      # the whole shop moves as it stood
		elif not stands(w, b): out.append(b); ids[int(b.uid)] = true
	var taken := standing(w, ids)
	_floors(w, old, by)
	var pt: Vector2i = w.tile_of(Vector2(float(G.state.player.x), float(G.state.player.y)))
	if old.has_point(pt): G.state.player.x = float(G.state.player.x) + by.x * DB.TILE; G.state.player.y = float(G.state.player.y) + by.y * DB.TILE      # and so does the hero, if he was in it
	if out.is_empty(): return 0
	out.sort_custom(func(a, c): return _order(a) < _order(c)); var wait := []; var gone := []
	for b in out:                                                      # an old shop keeps its layout wherever it can: what is in today's stairs, or on the altar every shop has now, looks for a place after the rest
		if b.has("_old") and Decor.blocks(String(b.type)) and fits(w, b, Vector2i(int(b.tx), int(b.ty)), taken, 2): taken.append(_spot(w, b))
		else: wait.append(b)
		b.erase("_old")
	for b in wait:
		if not Decor.blocks(String(b.type)) and int(b.get("hang", 0)) != 0 and stands(w, b): continue      # its freestanding wall took it along
		if not _place(w, b, taken): gone.append(b)
		elif Decor.blocks(String(b.type)): taken.append(_spot(w, b))
	if not gone.is_empty(): _away(gone)
	for b in G.state.buildings:
		if String(b.type) == "town_hall": G.state["hall"] = [int(b.tx), int(b.ty)]
	if from_old: G.tip("home371", "Your stations are back in your shop.")
	return out.size()
static func _order(b: Dictionary) -> int: return 0 if String(b.type) == "town_hall" else (1 if Decor.blocks(String(b.type)) and not Decor.is_decor(String(b.type)) else (2 if Decor.blocks(String(b.type)) else 3))      # the counter, the stations, what stands about, and what hangs or lies

static func _floors(w, old: Rect2i, by: Vector2i) -> void:
	## Floor that was laid by hand in an older shop. A tile that is in no room comes back as stone.
	var kept := []; var roads: Array = G.state.get("roads", [])
	for r in roads:
		var t := Vector2i(int(r[0]), int(r[1]))
		if old.has_point(t): t += by; r[0] = t.x; r[1] = t.y
		if w.shop_side(t) != "": kept.append(r)
	if kept.size() < roads.size(): G.state.items["stone"] = G.count("stone") + roads.size() - kept.size(); G.state["roads"] = kept

static func _away(gone: Array) -> void:
	## A shop so full that something has no place in it: a decoration goes into storage, and all that a station cost comes back.
	var names := []
	for b in gone:
		var type := String(b.type); G.state.buildings = G.state.buildings.filter(func(q): return not is_same(q, b))
		if not DB.BUILDINGS.has(type): continue
		if Decor.is_decor(type): G.store_add(type); continue
		var costs: Array = [DB.BUILDINGS[type].cost]; names.append(String(DB.BUILDINGS[type].name))
		if G.levels(b): for n in range(G.first_model(type), int(b.get("lvl", 1))): costs.append(G.model_cost({"type": type, "lvl": n}))
		for c in costs:
			for k in c:
				if k == "gold": G.state.gold = int(G.state.gold) + Coin.q(int(c[k]))
				else: G.state.items[k] = G.count(k) + int(c[k])
		if Loads.loads(b): Loads.put_back(b)
		for h in G.state.get("crew", []):
			if String(h.get("post", "")) == str(int(b.uid)): h["post"] = ""
	G.cases_tidy()
	if not names.is_empty(): G.tip("away371", "No room for: %s. You got back what it cost." % (names[0] if names.size() == 1 else "%s and %d more" % [names[0], names.size() - 1]))
