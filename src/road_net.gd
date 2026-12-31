class_name RoadNet
## 0.88.0: the roads of every zone, laid as one network. The main road (ZonePlan.lay) runs from the North Gate through each crossroads and pass; every
## other road is a branch off it that ends at something worth the walk: a blimp station, the camp at a dungeon's mouth, a boss's ground, a landmark, an old
## statue, a spring, a named beast's lair, a named place, the shore end of a walk of boards. Nothing else gets a road, and no road ends anywhere else.
##
## Each branch is found on a grid of three-tile cells, from the place it serves to the nearest road already laid: it goes round lakes, cliffs, camps and
## landmarks, crosses a river (on a bridge) only where it must and where it is narrow, and cuts through a wall of rock laid by hand only when there is no
## other way in. The path found is pulled straight where the ground allows, given a gentle bend or two, and laid as one smooth curve. Branches are found in
## order of how much they matter and how near they are, so a later one joins an earlier one where it can: the roads fork like a river's arms, not a fan.
##
## Three widths: the main road, roads (to stations, camps, boss grounds and landmarks), and footpaths (to the rest). The map draws them the same way.
##
## Finding the roads takes a few seconds, and the land is the same in every game, so what was found is kept in data/roads.json, filed under a digest of
## everything that was laid before it in each zone. A zone whose digest no longer matches (its plan was changed) is routed again as the game starts;
## run the game with --bake-roads to route every zone afresh and write the file again.

const VERSION := 1
const C := 3                                     # tiles to a cell of the grid the roads are found on
const R := [1.5, 1.15, 0.8, 1.6]                 # half widths: the main road, a road, a footpath, boards and jetties
enum {OPEN, EDGE, ICE, WET, LAVA, ROCK, BLOCK, FIELD}
const COST := [1.0, 1.7, 1.3, 16.0, 34.0, 60.0, 0.0, 3.0]      # what a cell costs to cross: open ground, by the water or a cliff, ice, water (a bridge), lava, rock to be cut, -, a field
const PATH := "res://data/roads.json"

static var baked := {}                           # zone -> {"sig": digest, "roads": [{"t": tier, "c": cut, "p": [x * 10, y * 10, ...], "to": name}]}
static var loaded := false
static var fresh := {}                           # what was laid this time, in the same form (what --bake-roads writes)
static var stale: Array = []                     # the zones that had to be routed afresh because the file did not match
static var force := false                        # route every zone afresh
static var lines: Array = []                     # every branch laid: {"zone", "tier", "pts" (the curve, in tiles), "to"}
static var served: Array = []                    # every place a road was wanted at: {"zone", "t": Vector2, "name", "tier", "kind"}
static var pieces: Array = []                    # walks of boards and jetties laid by hand: {"zone", "a", "z"} (their shore end gets a footpath)
static var ms := 0
static var misses: Array = []                    # places a road was wanted at but none could be found to (for the tests: there should be none)

static func reset() -> void:
	pieces.clear(); lines.clear(); served.clear(); fresh.clear(); stale.clear(); misses.clear()

static func _load() -> void:
	if loaded: return
	loaded = true
	if not FileAccess.file_exists(PATH): return
	var d = JSON.parse_string(FileAccess.get_file_as_string(PATH))
	if d is Dictionary: baked = d

static func lay(w: World) -> void:
	## Every zone's branches, after the ground of every zone is laid and before anything is set down on it.
	_load(); var t0 := Time.get_ticks_msec(); var bake := OS.get_cmdline_user_args().has("--bake-roads") or force
	for i in World.lands():
		var b: String = w.order[i]; var g := Grid.new(w, b, i); var sig := g.sig()
		var got = baked.get(b)
		var roads: Array
		if not bake and got is Dictionary and String(got.get("sig", "")) == sig: roads = got.roads
		else:
			if not bake: stale.append(b); push_warning("RoadNet: the roads of %s were routed afresh (data/roads.json is out of date: run with --bake-roads)" % b)
			roads = g.route()
		fresh[b] = {"sig": sig, "roads": roads}
		if not g.routed:
			for rd in roads: _lay(w, b, rd)
			g.note_served()
	ms = Time.get_ticks_msec() - t0
	if bake and OS.get_cmdline_user_args().has("--bake-roads"):
		var f := FileAccess.open(PATH, FileAccess.WRITE); f.store_string(JSON.stringify(fresh, "", false)); f.close(); baked = fresh.duplicate(true)
		if not misses.is_empty(): print("RoadNet: missed ", misses)
		print("RoadNet: routed and wrote ", PATH, " in ", ms, " ms")

static func _lay(w: World, b: String, rd: Dictionary) -> void:
	var p: Array = rd.p; var pts := []
	for k in range(0, p.size() - 1, 2): pts.append(Vector2(float(p[k]) / 10.0, float(p[k + 1]) / 10.0))
	var cv: Array = ZonePlan.curve(pts, 4.0) if pts.size() > 2 else pts; var tier := int(rd.t)      # (a step of a few tiles is laid straight: the curve would drop it)
	if cv.size() < 2: cv = pts
	var r: float = maxf(R[tier], 1.3) if bool(rd.c) else R[tier]     # a way cut through rock is cut wide enough to walk, whatever kind of road it is
	for k in cv.size() - 1: w.plan_seg(cv[k], cv[k + 1], r, "road", bool(rd.c), tier, true)
	lines.append({"zone": b, "tier": tier, "pts": cv, "to": String(rd.get("to", ""))})

static func drawn(w: World, b: String, c: Vector2i, list: Array, r: float, boards: bool) -> void:
	## A road, track or walk of boards drawn by hand in a zone's plan. Walks of boards are laid as drawn: they go where no road is found, out over water.
	## A road or track that runs out into the water is a jetty: that much of it is laid, from a few tiles inland. The rest is RoadNet's to lay.
	var pts := []
	for q in list: pts.append(Vector2(c) + w.warp(b, Vector2(q[0], q[1]) * World.PLAN_K))
	if not boards:
		if c.x != 0: return                                        # a zone's old heart (drawn from its crossroads, not its corner): its roads were for the old islands, and are all RoadNet's
		var wet_end := -1
		for k in [pts.size() - 1, 0]:
			if not w._land(Vector2i(pts[k].round())) or w.plan_wet(Vector2i(pts[k].round())): wet_end = k
		if wet_end < 0: return
		if wet_end == 0: pts.reverse()
		var keep := [pts[-1]]                                      # back along it from the wet end to the shore, and a few tiles past it
		var dry := 0.0
		for k in range(pts.size() - 1, 0, -1):
			var a: Vector2 = pts[k]; var z: Vector2 = pts[k - 1]; var n := maxi(1, ceili(a.distance_to(z)))
			var stop := false
			for j in range(1, n + 1):
				var q := a.lerp(z, j / float(n)); var land: bool = w._land(Vector2i(q.round())) and not w.plan_wet(Vector2i(q.round()))
				dry = dry + 1.0 if land else 0.0
				if dry >= 6.0: keep.append(q); stop = true; break
			if stop: break
			keep.append(z)
		keep.reverse(); pts = keep
	var runs := [[]]                                              # 0.99.1: no part of it inside a village, whose own lanes and boards go there
	for k in pts.size():
		var n := 1 if k == 0 else maxi(1, ceili((pts[k] as Vector2).distance_to(pts[k - 1])))
		for j in range(1 if k > 0 else 0, n + 1):
			var q: Vector2 = pts[k] if k == 0 else (pts[k - 1] as Vector2).lerp(pts[k], j / float(n))
			if w.village_rects.any(func(rc): return (rc as Rect2).has_point(q)):
				if not (runs[-1] as Array).is_empty(): runs.append([])
			else: (runs[-1] as Array).append(q)
	for run in runs:
		if run.size() < 2 or (run[0] as Vector2).distance_to(run[-1]) < 2.0: continue
		var simple := [run[0]]                                    # the run as drawn: its own corners, not every step
		for q in run.slice(1, -1):
			if pts.any(func(o): return (o as Vector2).distance_to(q) < 0.5): simple.append(q)
		simple.append(run[-1])
		for k in simple.size() - 1: w.plan_seg(simple[k], simple[k + 1], R[3] if boards else r, "road", false, 3)
		pieces.append({"zone": b, "a": simple[0], "z": simple[-1]})


## The grid one zone's roads are found on, and the finding of them.
class Grid extends RefCounted:
	var w: World; var b := ""; var zi := 0
	var ox := 0; var oy := 0; var W := 0; var H := 0; var n := 0
	var kind := PackedByteArray()                # what each cell is (OPEN ... FIELD)
	var net := PackedByteArray()                 # 1 where a road of the network runs
	var dt := PackedFloat32Array()               # how far each cell is from the network, in cells (as the crow flies)
	var g := PackedFloat32Array(); var came := PackedInt32Array(); var shut := PackedByteArray()
	var hk := PackedFloat32Array(); var hv := PackedInt32Array(); var hn := 0      # the open list: a binary heap
	var wants: Array = []
	var routed := false
	var heart := Vector2i.ZERO

	func _init(world: World, zone: String, i: int) -> void:
		w = world; b = zone; zi = i
		var zr: Rect2i = w.zone_rect(i); var hw := int((World.N * 0.5 - 18.0) * PlanScale.K) + 24
		var up := 24 if i % 3 != 2 else 0; var down := 24 if (i % 3 != 0 and i > 0) else 0      # into the next zone of the same region, never over a barrier
		ox = int(World.N / 2) - hw; oy = zr.position.y - up
		W = (2 * hw) / C + 1; H = (zr.size.y + up + down) / C + 1; n = W * H
		heart = w.centers[b]

	func cell(t: Vector2) -> int:
		var x := int(floor((t.x - ox) / C)); var y := int(floor((t.y - oy) / C))
		return -1 if (x < 0 or y < 0 or x >= W or y >= H) else y * W + x
	func mid(i: int) -> Vector2: return Vector2(ox + (i % W) * C + C * 0.5, oy + (i / W) * C + C * 0.5)

	func _stamps() -> Array:
		## Everything laid by hand that touches the grid, in the order it was laid.
		var seen := {}; var out := []
		for by in range(maxi(0, oy) / World.BUCKET, (oy + H * C) / World.BUCKET + 1):
			for bx in range(maxi(0, ox) / World.BUCKET, (ox + W * C) / World.BUCKET + 1):
				for st in w.plan_stamps.get(by * 1000 + bx, []):
					if not seen.has(st.n): seen[st.n] = true; out.append(st)
		out.sort_custom(func(p, q): return int(p.n) < int(q.n))
		return out

	func sig() -> String:
		## A digest of everything the roads of this zone are found from: what was laid by hand on and round it, what stands there, and where they lead.
		_collect()
		var parts := PackedStringArray([str(RoadNet.VERSION), b, str(heart)])
		for st in _stamps():
			if int(st.k) == 2: parts.append("%s mask %d %d %d %d" % [st.g, int(st.x0), int(st.y0), int(st.w), hash(st.m)])      # 0.98.0: a village's ground, drawn tile by tile
			elif int(st.k) == 0: parts.append("%s %d %d %d %d" % [st.g, roundi(st.cx), roundi(st.cy), roundi(st.rx * 10.0), roundi(st.ry * 10.0)])
			else: parts.append("%s %d %d %d %d %d %d" % [st.g, roundi(st.ax * 10.0), roundi(st.ay * 10.0), roundi(st.vx * 10.0), roundi(st.vy * 10.0), roundi(st.r * 10.0), int(st.get("t", -1))])
		var x0 := ox; var y0 := oy; var x1 := ox + W * C; var y1 := oy + H * C; var sol := 0
		for k in w.solid_extra:
			var tx: int = int(k) % World.N; var ty: int = int(k) / World.N
			if tx >= x0 and ty >= y0 and tx < x1 and ty < y1: sol = (sol * 31 + int(k)) % 1000000007
		parts.append(str(sol))
		for q in wants: parts.append("%s %d %d %d %d" % [q.name, q.t.x, q.t.y, q.tier, q.near])
		return "\n".join(parts).md5_text()

	func _add(t: Vector2, tier: int, nm: String, kind_: String, near := 4.0, area := Vector2.ZERO, block := Vector2.ZERO) -> void:
		wants.append({"t": Vector2i(t.round()), "tier": tier, "name": nm, "kind": kind_, "near": int(near), "area": area, "block": block})

	func _collect() -> void:
		## The places in this zone a road should lead to.
		if not wants.is_empty(): return
		for q in w.plan_pois:
			if String(q.biome) != b: continue
			var t := Vector2(int(q.tx), int(q.ty)); var k := String(q.kind)
			match k:
				"station": _add(t + Vector2(0, -2), 1, String(q.name), k, 3.0, Vector2(6, 4))       # its yard: the road comes in at whichever side faces the network
				"hold":
					if q.get("arena", false): _add(t, 1, String(q.name), "arena", 3.0, Vector2.ZERO, Vector2(17, 12.5))      # the way in to a boss's ground, from the south
					else: _add(t + Vector2(0, 10), 1, String(q.name), "camp", 3.0, Vector2.ZERO, Vector2(14, 10.5))      # the gate in the palisade
				"sight":
					var lm := String(w.placed.get((int(q.ty) - 2) * World.N + int(q.tx), ""))
					if lm.begins_with("lm_"): _add(t + Vector2(0, 1), 1, String(q.name), "landmark", 3.0)      # in front of it
					else: _add(t, 2, String(q.name), "sight", 8.0)
				"rare": _add(t + Vector2(0, 11 if BossBook.lair(String(q.biome), String(q.get("lair", ""))) != "" else 3), 2, String(q.name), k, 4.0)
				"statue": _add(t + Vector2(0, 2), 2, "an old statue", k, 3.0)
				"spring": _add(t + Vector2(0, 2), 2, "a spring", k, 3.0)
		var posts: Array = w.post_pois.filter(func(q): return String(q.biome) == b)
		for q in posts:                                           # 0.97.0: an outpost: the road comes up to its gate and goes no further in; an open camp, to its fire
			var t := Vector2(int(q.tx), int(q.ty))
			if q.get("village", false):                            # 0.98.0: to the edge of its map, where its own path comes in
				_add(t + Vector2(int(q.gate[0]), int(q.gate[1])), 2, String(q.name), "camp", 3.0)
				wants[-1]["rect"] = Rect2(t.x - int(q.hw) + 1, t.y - int(q.hh) + 1, int(q.hw) * 2 - 2, int(q.hh) * 2 - 2)      # 0.99.1: no road crosses a village: the whole of it, whichever side its gate is on
			elif Outpost.walled(String(q.key)): _add(t + Vector2(0, int(q.hh) + 2), 2, String(q.name), "camp", 3.0, Vector2.ZERO, Vector2(int(q.hw) + 2, int(q.hh) + 1.5))
			else: _add(t + Vector2(0, int(q.hh)), 2, String(q.name), "camp", 4.0)
		for pl in ZonePlan.PLACES.get(b, []):
			var pt := Vector2(PlanScale.x(pl[1], true), w.zone_y0(zi) + PlanScale.y(pl[2], true))
			if posts.any(func(q): return absf(pt.x - int(q.tx)) <= int(q.hw) + 2 and absf(pt.y - int(q.ty)) <= int(q.hh) + 2): continue      # the outpost's own road serves it
			_add(pt, 2, String(pl[0]), "place", 16.0)
		for pc in RoadNet.pieces:
			if String(pc.zone) == b: _add(pc.a, 2, "a walk of boards", "boards", 2.0); wants[-1]["first"] = true; _add(pc.z, 2, "a walk of boards", "boards", 2.0)
		var vr: Array = wants.filter(func(q): return q.has("rect")).map(func(q): return (q.rect as Rect2).grow(1.0))      # 0.99.1: whatever lies inside a village is reached by its own lanes, not a road through it
		wants = wants.filter(func(q): return q.has("rect") or not vr.any(func(r): return (r as Rect2).has_point(Vector2(q.t))))

	func note_served() -> void:
		## What the roads lead to, for whoever checks them (when they were read from the file and not found here).
		_collect()
		for q in wants:
			if String(q.kind) == "boards": continue
			RoadNet.served.append({"zone": b, "t": Vector2(q.t), "name": q.name, "tier": q.tier, "kind": q.kind})

	# ------------------------------------------------------------------ the ground
	func _build() -> void:
		kind.resize(n); kind.fill(OPEN); net.resize(n); net.fill(0); dt.resize(n); dt.fill(1e9)
		g.resize(n); came.resize(n); shut.resize(n); hk.resize(n * 2 + 16); hv.resize(n * 2 + 16)
		var region_sea := []                                      # the barrier between this region and the next, either side (1.5.0: it was the sea)
		if zi % 3 == 2 and zi < 11: region_sea.append(zi)
		if zi % 3 == 0 and zi > 0: region_sea.append(zi - 1)
		for y in H:
			var ty := oy + y * C + 1; var wx: float = w._west(ty) + 3.0; var ex: float = w._east(ty) - 3.0
			for x in W:
				var tx := ox + x * C + 1; var i := y * W + x
				if tx < wx or tx > ex or ty < 0 or ty >= World.OH: kind[i] = BLOCK; continue
				var sea := false
				for k in region_sea:
					if absf(ty - w.ridge_y(k, float(tx))) <= w.barrier_half(k, float(tx)) + 4.0: sea = true      # 1.5.0: a barrier, not the sea: no road crosses it
				if sea: kind[i] = BLOCK; continue
				if w.coarse[(ty / 8) * World.CN + tx / 8] == 0: kind[i] = WET      # a pond left to chance
		for st in _stamps():
			var gk := String(st.g); var to := -1; var m := 1.0
			match gk:
				"water": to = WET
				"lava": to = LAVA
				"rock": to = ROCK
				"ice": to = ICE; m = 0.0
				"land": to = OPEN; m = 0.0
				_: continue
			var x0 := maxi(0, int(floor((st.x0 - ox) / float(C))) - 1); var x1 := mini(W - 1, int(floor((st.x1 - ox) / float(C))) + 1)
			var y0 := maxi(0, int(floor((st.y0 - oy) / float(C))) - 1); var y1 := mini(H - 1, int(floor((st.y1 - oy) / float(C))) + 1)
			for y in range(y0, y1 + 1):
				for x in range(x0, x1 + 1):
					var i := y * W + x; var p := mid(i); var inside := false
					if int(st.k) == 2:
						var q := Vector2i(int(p.x), int(p.y)); inside = w._plan_in(st, q.x, q.y)
						if not inside and m > 0.0: inside = w._plan_in(st, q.x + 1, q.y) or w._plan_in(st, q.x - 1, q.y) or w._plan_in(st, q.x, q.y + 1) or w._plan_in(st, q.x, q.y - 1)
					elif int(st.k) == 0:
						var ex: float = (p.x - st.cx) / (st.rx + m); var ey: float = (p.y - st.cy) / (st.ry + m); inside = ex * ex + ey * ey <= 1.0
					else:
						var px: float = p.x - st.ax; var py: float = p.y - st.ay; var t := clampf((px * st.vx + py * st.vy) / st.l2, 0.0, 1.0)
						var dx: float = px - st.vx * t; var dy: float = py - st.vy * t; inside = dx * dx + dy * dy <= (st.r + m) * (st.r + m)
					if not inside or kind[i] == BLOCK: continue
					if to == OPEN or to == ICE:
						if kind[i] == WET or kind[i] == LAVA or (to == ICE and kind[i] == OPEN): kind[i] = to
					elif to == ROCK or kind[i] != ROCK: kind[i] = to
		for k in w.solid_extra:                                   # what stands here already: landmarks, the camps' palisades
			var tx: int = int(k) % World.N; var ty: int = int(k) / World.N; var i := cell(Vector2(tx, ty))
			if i >= 0: kind[i] = BLOCK
		for q in wants:                                           # 0.99.1: a village is kept clear of roads, all of it
			if not q.has("rect"): continue
			var rc: Rect2 = q.rect
			for y in range(maxi(0, int((rc.position.y - oy) / C) - 1), mini(H, int((rc.end.y - oy) / C) + 2)):
				for x in range(maxi(0, int((rc.position.x - ox) / C) - 1), mini(W, int((rc.end.x - ox) / C) + 2)):
					if rc.has_point(mid(y * W + x)): kind[y * W + x] = BLOCK
		for q in wants:                                           # nobody walks through a camp or across a boss's ground: the way in is at the gate
			var bl: Vector2 = q.block
			if bl.x <= 0.0: continue
			var c0: Vector2 = Vector2(q.t) - Vector2(0, bl.y + 0.5)
			for y in range(maxi(0, int((c0.y - bl.y - oy) / C) - 1), mini(H, int((c0.y + bl.y - oy) / C) + 2)):
				for x in range(maxi(0, int((c0.x - bl.x - ox) / C) - 1), mini(W, int((c0.x + bl.x - ox) / C) + 2)):
					var p := mid(y * W + x); var ex := (p.x - c0.x) / bl.x; var ey := (p.y - c0.y) / bl.y
					if ex * ex + ey * ey <= 1.0: kind[y * W + x] = BLOCK
		_fields()
		var edge := PackedInt32Array()                            # open ground right by water or rock costs a little more: a road keeps off the bank
		for y in range(1, H - 1):
			for x in range(1, W - 1):
				var i := y * W + x
				if kind[i] != OPEN: continue
				for d in [1, -1, W, -W]:
					var kk := kind[i + d]
					if kk == WET or kk == LAVA or kk == ROCK or kk == BLOCK: edge.append(i); break
		for i in edge: kind[i] = EDGE
		var first := PackedInt32Array()
		for st in _stamps():                                      # the network so far: the main road, and roads laid in zones before this one
			if String(st.g) != "road" or int(st.k) != 1 or not st.get("net", false): continue
			first.append_array(_mark(Vector2(st.ax, st.ay), Vector2(st.ax + st.vx, st.ay + st.vy)))
		_spread(first)

	func _fields() -> void:
		## Rows of crops and orchards laid out by hand (set down after the roads) are walked round where it is easy to.
		var feats: Array = (ZonePlan.ZONES.get(b, {}) as Dictionary).get("plan", [])
		var o := Vector2(0, w.zone_y0(zi))
		for f in feats:
			if String(f[0]) != "field": continue
			var a := o + Vector2(f[2], f[3]); var z := a + Vector2((int(f[4]) - 1) * int(f[6]), (int(f[5]) - 1) * int(f[7]))
			for y in range(maxi(0, int((a.y - 2 - oy) / C)), mini(H, int((z.y + 2 - oy) / C) + 1)):
				for x in range(maxi(0, int((a.x - 2 - ox) / C)), mini(W, int((z.x + 2 - ox) / C) + 1)):
					if kind[y * W + x] == OPEN: kind[y * W + x] = FIELD

	func _mark(a: Vector2, z: Vector2) -> PackedInt32Array:
		## The cells a stretch of road runs through become part of the network (never in the middle of a bridge or a cutting).
		var out := PackedInt32Array(); var steps := maxi(1, ceili(a.distance_to(z)))
		for j in steps + 1:
			var i := cell(a.lerp(z, j / float(steps)))
			if i < 0 or net[i] == 1 or kind[i] in [WET, LAVA, ROCK, BLOCK]: continue
			net[i] = 1; out.append(i)
		return out

	func _spread(from: PackedInt32Array) -> void:
		## How far every cell is from the nearest road, brought up to date from cells that have just become road.
		var q := from.duplicate(); var head := 0
		for i in from: dt[i] = 0.0
		while head < q.size():
			var i := q[head]; head += 1; var x := i % W; var y := i / W; var d0 := dt[i]
			for dy in [-1, 0, 1]:
				for dx in [-1, 0, 1]:
					if dx == 0 and dy == 0: continue
					var nx: int = x + dx; var ny: int = y + dy
					if nx < 0 or ny < 0 or nx >= W or ny >= H: continue
					var j := ny * W + nx; var nd := d0 + (1.4142 if dx != 0 and dy != 0 else 1.0)
					if nd < dt[j] - 0.001: dt[j] = nd; q.append(j)

	# ------------------------------------------------------------------ the finding
	func _push(f: float, v: int) -> void:
		var i := hn; hn += 1
		if hn > hk.size(): hk.resize(hn * 2); hv.resize(hn * 2)
		while i > 0:
			var p := (i - 1) >> 1
			if hk[p] <= f: break
			hk[i] = hk[p]; hv[i] = hv[p]; i = p
		hk[i] = f; hv[i] = v
	func _pop() -> int:
		var top := hv[0]; hn -= 1
		if hn > 0:
			var f := hk[hn]; var v := hv[hn]; var i := 0
			while true:
				var l := i * 2 + 1
				if l >= hn: break
				if l + 1 < hn and hk[l + 1] < hk[l]: l += 1
				if hk[l] >= f: break
				hk[i] = hk[l]; hv[i] = hv[l]; i = l
			hk[i] = f; hv[i] = v
		return top

	func _search(starts: PackedInt32Array) -> PackedInt32Array:
		## The cheapest way from any of the start cells to the network (A*, led on by the distance to the nearest road), as cells from start to road.
		g.fill(1e18); came.fill(-1); shut.fill(0); hn = 0
		for s in starts: g[s] = 0.0; _push(dt[s], s)
		var goal := -1; var pops := 0
		while hn > 0 and pops < 200000:
			var cur := _pop(); pops += 1
			if shut[cur] == 1: continue
			shut[cur] = 1
			if net[cur] == 1: goal = cur; break
			var x := cur % W; var y := cur / W; var kc: int = kind[cur]; var gc := g[cur]
			for dy in [-1, 0, 1]:
				for dx in [-1, 0, 1]:
					if dx == 0 and dy == 0: continue
					var nx: int = x + dx; var ny: int = y + dy
					if nx < 0 or ny < 0 or nx >= W or ny >= H: continue
					var j := ny * W + nx; var kj: int = kind[j]
					if kj == BLOCK or shut[j] == 1: continue
					var diag: bool = dx != 0 and dy != 0
					if diag:                                       # no squeezing past a corner of water or rock
						var ka: int = kind[y * W + nx]; var kb: int = kind[ny * W + x]
						if (ka >= WET and ka <= BLOCK) or (kb >= WET and kb <= BLOCK): continue
					var ng: float = gc + (1.4142 if diag else 1.0) * (COST[kc] + COST[kj]) * 0.5
					if ng < g[j]: g[j] = ng; came[j] = cur; _push(ng + dt[j], j)
		var path := PackedInt32Array()
		if goal < 0: return path
		var c := goal
		while c >= 0: path.append(c); c = came[c]
		path.reverse(); return path

	func _line_cost(a: Vector2, z: Vector2) -> float:
		## What it costs to go straight from a to z over the grid: as much as the ground it crosses, or too much if anything stands in the way.
		var d := a.distance_to(z); var steps := maxi(1, ceili(d / (C * 0.4))); var s := 0.0; var ds := d / steps / C
		for j in steps + 1:
			var i := cell(a.lerp(z, j / float(steps)))
			if i < 0 or kind[i] == BLOCK: return 1e9
			s += COST[kind[i]] * ds * (0.5 if j == 0 or j == steps else 1.0)
		return s

	var jd := 1e9                                # how far the last junction asked for was from the tile
	func _junction(t: Vector2, reach := 12) -> Vector2:
		## The point on the network nearest a tile: where a branch meets the road it joins.
		var best := t; var bd := 1e9
		for by in range((int(t.y) - reach) / World.BUCKET, (int(t.y) + reach) / World.BUCKET + 1):
			for bx in range((int(t.x) - reach) / World.BUCKET, (int(t.x) + reach) / World.BUCKET + 1):
				for st in w.plan_stamps.get(by * 1000 + bx, []):
					if String(st.g) != "road" or int(st.k) != 1 or not st.get("net", false): continue
					var px: float = t.x - st.ax; var py: float = t.y - st.ay; var u := clampf((px * st.vx + py * st.vy) / st.l2, 0.0, 1.0)
					var q := Vector2(st.ax + st.vx * u, st.ay + st.vy * u); var dd := q.distance_squared_to(t)
					if dd < bd: bd = dd; best = q
		jd = sqrt(bd); return best

	func _shape(cells: PackedInt32Array, from: Vector2, salt: int) -> Array:
		## The cells found, as the few points a cart would steer by: pulled straight wherever going straight costs no more, then a gentle bend
		## put into the longer straights, so nothing looks ruled.
		var P := [from]; var cost := [0.0]
		for k in range(1, cells.size()):
			var a: int = cells[k - 1]; var z: int = cells[k]; var diag := (a % W != z % W) and (a / W != z / W)
			P.append(mid(z)); cost.append(cost[-1] + (1.4142 if diag else 1.0) * (COST[kind[a]] + COST[kind[z]]) * 0.5)
		P[-1] = _junction(P[-1])
		var out := [P[0]]; var i := 0; var last := P.size() - 1
		while i < last:
			var j := mini(last, i + 14)
			while j > i + 1 and _line_cost(P[i], P[j]) > (cost[j] - cost[i]) * 1.05 + 0.6: j -= 1
			out.append(P[j]); i = j
		while out.size() >= 3:                                     # it meets the road it joins without a hook at the end
			var a: Vector2 = out[-3]; var m: Vector2 = out[-2]; var z: Vector2 = out[-1]
			var hook: bool = m.distance_to(z) < 4.0 or (m.distance_to(z) < 12.0 and absf((m - a).angle_to(z - m)) > 0.6)
			if not hook: break
			if _line_cost(a, z) < 1e8: out.remove_at(out.size() - 2); continue
			var j2 := _junction(m, 16)                             # or meet the road where it is nearest the bend before
			if jd < 14.0 and _line_cost(m, j2) < 1e8 and j2.distance_to(z) > 0.5: out[-1] = j2
			break
		while out.size() >= 3:                                     # and leaves the place it serves without one at the start
			var a: Vector2 = out[0]; var m: Vector2 = out[1]; var z: Vector2 = out[2]
			if a.distance_to(m) < 12.0 and absf((m - a).angle_to(z - m)) > 0.6 and _line_cost(a, z) < 1e8: out.remove_at(1)
			else: break
		var bent := [out[0]]                                       # a bend in each long straight, where the ground allows it
		for k in range(1, out.size()):
			var a: Vector2 = out[k - 1]; var z: Vector2 = out[k]; var d := a.distance_to(z)
			if d > 26.0:
				var base := _line_cost(a, z); var side := (z - a).normalized().orthogonal()
				var amp := minf(5.0, d * 0.09) * w.n_det.get_noise_2d(a.x * 0.7 + salt * 13.0, a.y * 0.7) * 2.0
				for tryk in 3:
					var m := (a + z) * 0.5 + side * amp * (1.0 - tryk * 0.4)
					if _line_cost(a, m) + _line_cost(m, z) <= base * 1.08 + 0.5: bent.append(m); break
			bent.append(z)
		for pass_ in 2:                                            # and no corners: a sharp turn is eased into two gentler ones, where the ground allows
			var eased := [bent[0]]
			for k in range(1, bent.size() - 1):
				var p0: Vector2 = eased[-1]; var p1: Vector2 = bent[k]; var p2: Vector2 = bent[k + 1]
				var l1 := p0.distance_to(p1); var l2 := p1.distance_to(p2)
				if l1 < 1.0 or l2 < 1.0 or absf((p1 - p0).angle_to(p2 - p1)) < deg_to_rad(40.0): eased.append(p1); continue
				var cut := minf(10.0, minf(l1, l2) * 0.45)
				var a := p1 - (p1 - p0).normalized() * cut; var z := p1 + (p2 - p1).normalized() * cut
				if cut >= 3.5 and _line_cost(p0, a) + _line_cost(a, z) + _line_cost(z, p2) <= (_line_cost(p0, p1) + _line_cost(p1, p2)) * 1.1 + 1.0: eased.append(a); eased.append(z)
				else: eased.append(p1)
			eased.append(bent[-1]); bent = eased
		return bent

	func _free(a: Vector2, z: Vector2) -> bool:
		## Whether every tile on the way from a to z is dry ground with nothing standing on it.
		var steps := maxi(1, ceili(a.distance_to(z)))
		for j in steps + 1:
			var q := Vector2i(a.lerp(z, j / float(steps)).round())
			if not w._land(q) or w.plan_wet(q) or w.solid_extra.has(q.y * World.N + q.x): return false
		return true

	func _bad(pts: Array) -> int:
		## How much of a line is in water, lava, rock or worse: a curve may not add any to what the points it bends through already cross.
		var s := 0
		for k in pts.size() - 1:
			var a: Vector2 = pts[k]; var z: Vector2 = pts[k + 1]; var steps := maxi(1, ceili(a.distance_to(z)))
			for j in steps:
				var i := cell(a.lerp(z, j / float(steps)))
				if i < 0: continue
				var kk := kind[i]
				if kk == BLOCK: s += 100
				elif kk == WET or kk == LAVA or kk == ROCK: s += 1
		return s

	func route() -> Array:
		## Every branch of this zone, found and laid in turn.
		routed = true; _collect(); _build()
		var pick := []
		for k in wants.size(): pick.append(k)
		var hc := Vector2(heart)
		pick.sort_custom(func(p, q):
			var a: Dictionary = wants[p]; var z: Dictionary = wants[q]
			if int(a.tier) != int(z.tier): return int(a.tier) < int(z.tier)
			if (String(a.kind) == "place") != (String(z.kind) == "place"): return String(z.kind) == "place"      # named places last: most are on the way to something
			return Vector2(a.t).distance_to(hc) < Vector2(z.t).distance_to(hc))
		var home := PackedByteArray(); home.resize(n)              # the dry ground that can be walked to from the crossroads without crossing water
		var hq := PackedInt32Array([cell(hc)]); home[hq[0]] = 1; var hh := 0
		while hh < hq.size():
			var i := hq[hh]; hh += 1
			for d in [1, -1, W, -W]:
				var j: int = i + d
				if j < 0 or j >= n or home[j] == 1 or kind[j] in [WET, LAVA, ROCK, BLOCK]: continue
				home[j] = 1; hq.append(j)
		var skip := {}                                             # a walk of boards gets its footpath at its shore end only, not out on the islet
		for k in wants.size():
			var q: Dictionary = wants[k]
			if String(q.kind) != "boards" or skip.has(k) or not (k + 1 < wants.size() and String(wants[k + 1].kind) == "boards" and bool(q.get("first", false))): continue
			var ia := cell(Vector2(q.t)); var iz := cell(Vector2(wants[k + 1].t))
			var ha: bool = ia >= 0 and home[ia] == 1; var hz: bool = iz >= 0 and home[iz] == 1
			if ha and not hz: skip[k + 1] = true
			elif hz and not ha: skip[k] = true
			elif not ha and not hz:
				if (ia < 0 or dt[ia] > dt[iz]) and iz >= 0: skip[k] = true
				else: skip[k + 1] = true
		var out := []
		for k in pick:
			if skip.has(k): continue
			var q: Dictionary = wants[k]; var t := Vector2(q.t); var tier := int(q.tier)
			if String(q.kind) != "boards": RoadNet.served.append({"zone": b, "t": t, "name": q.name, "tier": tier, "kind": q.kind})
			var starts := PackedInt32Array(); var ar: Vector2 = q.area
			if ar.x > 0.0:
				for y in range(int(t.y - ar.y), int(t.y + ar.y) + 1, C):
					for x in range(int(t.x - ar.x), int(t.x + ar.x) + 1, C):
						var i := cell(Vector2(x, y))
						if i >= 0 and kind[i] != BLOCK and not starts.has(i): starts.append(i)
			else:
				var i0 := cell(t)
				if i0 >= 0 and not (kind[i0] in [BLOCK, WET, LAVA, ROCK]): starts.append(i0)
				else:                                              # it stands in water or against something: the nearest open cell round it, nearer the south
					var bd := 1e9; var bi := -1
					for dy in range(-4, 5):
						for dx in range(-4, 5):
							var j := cell(t + Vector2(dx * C, dy * C))
							if j < 0 or kind[j] in [BLOCK, WET, LAVA, ROCK]: continue
							var dd := Vector2(dx, dy - 0.4).length()
							if dd < bd: bd = dd; bi = j
					if bi >= 0: starts.append(bi); t = mid(bi)
			if starts.is_empty(): RoadNet.misses.append("%s: %s (nowhere to start)" % [b, q.name]); continue
			var near := 1e9
			for s in starts: near = minf(near, dt[s] * C)
			if near <= float(q.near) + C * 2.0:                    # close to a road already: how close, exactly
				var jt := _junction(Vector2(q.t), int(q.near) + 8)
				if jd <= float(q.near):                            # already on the way: it needs no road of its own, or only a step across to it
					if jd > (1.0 if String(q.kind) in ["camp", "arena", "boards", "landmark", "station"] else 2.0):
						var rs := {"t": tier, "c": false, "p": [roundi(q.t.x * 10.0), roundi(q.t.y * 10.0), roundi(jt.x * 10.0), roundi(jt.y * 10.0)], "to": String(q.name)}
						RoadNet._lay(w, b, rs); out.append(rs)
					continue
			var own := Vector2(q.t)                                # the place itself, if a road can begin right there
			if ar.x <= 0.0 and own != t and w._land(Vector2i(own)) and not w.plan_wet(Vector2i(own)) and not w.solid_extra.has(int(own.y) * World.N + int(own.x)) and own.distance_to(t) < C * 4.0 and _free(own, t): t = own
			if String(q.kind) == "boards": t = own                 # a footpath meets the boards where they end, even out over the water
			var cells := _search(starts)
			if cells.size() < 2 and near <= C * 1.5: continue      # 1.7.0: nothing to lay: it touches the network where it is
			if cells.size() < 2: RoadNet.misses.append("%s: %s (no way found) at %s" % [b, q.name, str(q.t)]); continue
			var from: Vector2 = t if ar.x <= 0.0 else mid(cells[0])
			var cut := false
			for c in cells:
				if kind[c] == ROCK: cut = true
			var pts := _shape(cells, from, k)
			var cv: Array = ZonePlan.curve(pts, 4.0)
			for tryk in 3:                                          # a curve that swings into water or rock the points did not cross: bend it closer to them
				if _bad(cv) <= _bad(pts): break
				var dense := [pts[0]]
				for m in range(1, pts.size()): dense.append((pts[m - 1] + pts[m]) * 0.5); dense.append(pts[m])
				pts = dense; cv = ZonePlan.curve(pts, 4.0)
			var p := []
			for v in pts: p.append(roundi(v.x * 10.0)); p.append(roundi(v.y * 10.0))
			var rd := {"t": tier, "c": cut, "p": p, "to": String(q.name)}
			RoadNet._lay(w, b, rd); out.append(rd)
			var cvl: Array = RoadNet.lines[-1].pts; var added := PackedInt32Array()
			for m in cvl.size() - 1: added.append_array(_mark(cvl[m], cvl[m + 1]))
			_spread(added)
		return out
