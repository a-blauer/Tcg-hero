class_name DigRig
## 2.3.0: how the digging machine looks after itself ("the digging machine is a pain to manage. When it hits a cavern or unminable terrain, it should mark it on the map and change
## pathing, or continue through a cavern. When its full of resources, it should path back to the lift, depot, then return to digging").
##   the way it goes   m.way (0 right, 1 down, 2 left, 3 up) along m.line (the row or the column it was set down on). m.dir is only where it faces just now.
##   in its way        a cavern it rolls through; water, a wall, bedrock or a tree it goes round (around()), and comes back to its line behind it. At the end of the layer it turns and comes back
##                     a few tiles over (turn_round).
##   full, or no coal  m.trip: "look" (working out the way), "home" (to the lift, or a Stock Hatch if that is nearer), "drop" (everything goes up into the shop's stock, and it takes coal from
##                     there), "back" (to m.spot, where it left off). On the way it is in nobody's way.
##   on the map        Dig.st().found: [[x, y, "cave" or "rock"], ...], until you have been there.
const TRIP_T := 0.2              # seconds a tile on the way to the lift and back: it only rolls
const DROP_T := 1.3              # and how long it stands there
const CUT := 3                   # a tile of rock costs as much as so many open ones, when it looks for a way round
const SEE := 46; const SIDE := 24      # how far ahead and to either side it looks for one
const APART := 3                 # tiles between one run and the next
const NEAR := 8.0                # a mark goes once you have been this close to it
const MOST := 40                 # marks kept in a layer

# ------------------------------------------------------------------ which way it goes
static func set_way(m: Dictionary, dir: int) -> void: m["way"] = posmod(dir, 4); m["dir"] = int(m.way); m["line"] = int(m.y) if int(m.way) % 2 == 0 else int(m.x); for k in ["trip", "spot", "plans", "front"]: m.erase(k)
static func known(m: Dictionary) -> void: if not m.has("way"): set_way(m, int(m.get("dir", 0)))      # (one from before)
static func trip(m: Dictionary) -> String: return String(m.get("trip", ""))
static func off(m: Dictionary, p: Vector2i) -> int: return (p.y if int(m.way) % 2 == 0 else p.x) - int(m.line)      # how far to the side of its line a tile lies
static func along(m: Dictionary, p: Vector2i) -> int: var v: Vector2i = DigMachines.DIRS[int(m.way)]; return p.x * v.x + p.y * v.y      # and how far along it
static func dir_of(v: Vector2i) -> int: return maxi(0, DigMachines.DIRS.find(v))
static func rolls(mach: DigMachines, t: Vector2i, own := -1) -> bool:
	## A tile it can roll onto: open, dry, with nothing standing on it.
	if not DigGen.inside(t.x, t.y) or mach.d.rock_at(t) != DigGen.OPEN or DigGen.wet(int(mach.d.gen.floor_[t.y * Dig.W + t.x])): return false
	var i := Dig.world_i(t.x, t.y); return i == own or (mach.w.solid[i] & 2) == 0
static func goes(mach: DigMachines, t: Vector2i) -> bool: return DigGen.inside(t.x, t.y) and (mach.cuts(t) or rolls(mach, t))
static func aim(mach: DigMachines, m: Dictionary) -> void:
	## It turns to the tile it goes to next: the next one of its way round, or straight on.
	known(m); var at := Vector2i(int(m.x), int(m.y)); var wy: Dictionary = mach.ways.get(m.uid, {})
	if wy.has("round"):
		var l: Array = wy.round
		while not l.is_empty() and l[0] == at: l.pop_front()
		if not l.is_empty() and absi(l[0].x - at.x) + absi(l[0].y - at.y) == 1: m.dir = dir_of(l[0] - at); return
		wy.erase("round"); mach.ways.erase(m.uid)
	m.dir = int(m.way)

static func around(mach: DigMachines, m: Dictionary) -> bool:
	## Something it can't cut is in front of it. The cheapest way to where its line goes on behind that, through rock and over open ground; or else to anywhere farther on; or else it turns round.
	known(m); var at := Vector2i(int(m.x), int(m.y)); m["plans"] = int(m.get("plans", 0)) + 1
	if int(m.plans) > 9: return false
	var next_: Vector2i = at + DigMachines.DIRS[int(m.way)]
	if Rect2i(8, 8, Dig.W - 16, Dig.H - 16).has_point(next_) and mach.d.rock_at(next_) in [DigGen.BED, DigGen.BRICK]: mark(mach, next_, "rock")      # (not at the edge of the layer)
	m["front"] = maxi(int(m.get("front", -(1 << 30))), along(m, next_)); var front := int(m.front)      # (what it has to get past. Halfway round it may have to look again, and then it must not go back to its line in front of it)
	var l := _search(mach, m, at, func(p: Vector2i, _s: int) -> bool: return along(m, p) > front and off(m, p) == 0)
	if l.is_empty(): l = _search(mach, m, at, func(p: Vector2i, _s: int) -> bool: return along(m, p) >= front + 9 and absi(off(m, p)) <= SIDE - 2)
	if l.is_empty(): return turn_round(mach, m)
	mach.ways[m.uid] = {"round": l}; return true
static func turn_round(mach: DigMachines, m: Dictionary) -> bool:
	## The end of the layer, or of what it can get at: back the other way a few tiles over, on the side with more to dig, or a little farther over where that has been dug already; or else off to one side.
	m.erase("front"); var at := Vector2i(int(m.x), int(m.y)); var v: Vector2i = DigMachines.DIRS[int(m.way)]; var side := Vector2i(absi(v.y), absi(v.x)); var gap := APART + (2 if DigMachines.step(m, "wide") > 0 else 0); var here := int(m.line) + off(m, at)
	for far in range(gap, SIDE, gap):
		var both := [far, -far]; if _left(mach, at - side * far, -v) > _left(mach, at + side * far, -v): both.reverse()
		for s in both:
			if _left(mach, at + side * s, -v) < 12: continue
			var l := _search(mach, m, at, func(p: Vector2i, _s: int) -> bool: return (p.y if int(m.way) % 2 == 0 else p.x) == here + s)
			if not l.is_empty(): m.way = posmod(int(m.way) + 2, 4); m.line = here + s; mach.ways[m.uid] = {"round": l}; return true
	var turns := [side, -side]; if _left(mach, at, -side) > _left(mach, at, side): turns.reverse()
	for t in turns: if _left(mach, at, t) >= 8 and goes(mach, at + t): m.way = dir_of(t); m.line = at.y if int(m.way) % 2 == 0 else at.x; mach.ways.erase(m.uid); return true
	return false
static func _left(mach: DigMachines, from: Vector2i, v: Vector2i) -> int:
	## How much there is to dig in the next 40 tiles that way.
	var n := 0; for k in range(1, 41): var q: Vector2i = from + v * k; if DigGen.inside(q.x, q.y) and mach.cuts(q): n += 1
	return n
static func _search(mach: DigMachines, m: Dictionary, from: Vector2i, there: Callable) -> Array:
	## The cheapest way from a tile to the nearest one that will do (there: the tile, and how far along it lies), through rock (CUT each) and over open ground, as a list of tiles.
	var d := mach.d; var s0 := along(m, from); var cost := {from: 0}; var prev := {}; var heaps: Array = [[from]]; var c := 0; var own := Dig.world_i(from.x, from.y)
	while c < heaps.size():
		var heap: Array = heaps[c]
		while not heap.is_empty():
			var p: Vector2i = heap.pop_back()
			if int(cost[p]) < c: continue
			if p != from and there.call(p, along(m, p) - s0):
				var out := [p]; while prev.has(out[0]): out.push_front(prev[out[0]])
				out.pop_front(); return out
			for v in DigMachines.DIRS:
				var q: Vector2i = p + v; var s := along(m, q) - s0
				if s > SEE or s < -10 or absi(off(m, q)) > SIDE or not DigGen.inside(q.x, q.y): continue
				var n := c
				if mach.cuts(q): n += CUT
				elif rolls(mach, q, own): n += 1 if not d.standing(q.x, q.y) else CUT
				else: continue
				if cost.has(q) and int(cost[q]) <= n: continue
				cost[q] = n; prev[q] = p
				while heaps.size() <= n: heaps.append([])
				heaps[n].append(q)
		c += 1
	return []

# ------------------------------------------------------------------ to the lift and back
class Seek:
	## The shortest way over open ground to one of some tiles, a few hundred tiles at a time.
	var mach: DigMachines; var from := -1; var goals := {}; var prev := PackedInt32Array(); var q := PackedInt32Array(); var at := 0; var found := -1; var over := false
	func _init(machines: DigMachines, start: Vector2i, to: Dictionary) -> void:
		mach = machines; goals = to; from = start.y * Dig.W + start.x; prev.resize(Dig.W * Dig.H); prev.fill(-1); prev[from] = from; q.append(from); over = to.is_empty()
	func go(n: int) -> void:
		var d := mach.d; var mat = d.gen.mat; var cav = d.gen.cav; var fl = d.gen.floor_; var solid := mach.w.solid; var w := Dig.W
		while n > 0 and not over:
			if at >= q.size(): over = true; return
			var i := q[at]; at += 1; n -= 1
			if goals.has(i): found = i; over = true; return
			for j in [i + 1, i - 1, i + w, i - w]:
				if prev[j] >= 0 or int(mat[j]) != DigGen.OPEN or d.known[int(cav[j])] == 0 or DigGen.wet(int(fl[j])) or (solid[(j / w + Dig.Y0) * World.N + j % w + Dig.X0] & 2) != 0: continue
				prev[j] = i; q.append(j)
	func way() -> Array:
		var out := []; var i := found
		while i >= 0 and i != from: out.push_front(Vector2i(i % Dig.W, i / Dig.W)); i = prev[i]
		return out
static func drops(mach: DigMachines) -> Dictionary:
	## Where it can unload: in front of the lift, or beside a Stock Hatch you have built.
	var out := {}; var l := Dig.t_of(mach.d.lift_spot())
	for o in [Vector2i(0, 1), Vector2i(1, 1), Vector2i(-1, 1), Vector2i(0, 2), Vector2i(0, 0)]: out[(l.y + o.y) * Dig.W + l.x + o.x] = true
	for k in Dig.st().put: if String(Dig.st().put[k]) == "hatch": for o in [1, -1, Dig.W, -Dig.W]: out[int(k) + o] = true
	return out
static func can_send(mach: DigMachines, m: Dictionary) -> bool:
	## Whether there is anything to go for: it has a full load, or it needs coal and the shop has some.
	return mach._held(m) >= DigMachines.room(m) or (int(m.coal) <= 0 and G.count("coal") > 0)
static func wanted(key: String) -> bool:
	## Whether the shop's stock has room for more of this: what it has none for stays where it was dug.
	if key == "gold": return true
	return G.essence_room() > 0 if key.begins_with("essence") else G.count(key) < G.item_cap()
static func send(mach: DigMachines, m: Dictionary, far := false) -> bool:
	## Off to the lift. far: nobody is there to see it, so it is all done at once, and only the time it takes counts (m.owe).
	known(m)
	if not can_send(mach, m): return false
	m["spot"] = [int(m.x), int(m.y)]
	if not far: m["trip"] = "look"; mach.ways[m.uid] = {"seek": Seek.new(mach, Vector2i(int(m.x), int(m.y)), drops(mach))}; return true
	var p := Vector2i(int(m.x), int(m.y)); var n := -1
	if m.has("far"): n = int(m.far[0]) + absi(p.x - int(m.far[1])) + absi(p.y - int(m.far[2]))      # (not worked out again each time: as long as the last one, and what it has dug since)
	else:
		var s := Seek.new(mach, p, drops(mach)); s.go(1 << 30)
		if s.found >= 0: n = s.way().size()
	if n < 0: m.erase("spot"); return false
	m["far"] = [n, p.x, p.y]; unload(mach, m); m.erase("spot"); m["owe"] = n * 2.0 * TRIP_T + DROP_T; return int(m.coal) > 0
static func think(mach: DigMachines, m: Dictionary) -> void:
	## The way is being worked out, a little in every frame.
	var wy: Dictionary = mach.ways.get(m.uid, {})
	if not wy.has("seek"):                                             # (a save opened on the way)
		var back: bool = trip(m) == "back"; var sp: Array = m.get("spot", [int(m.x), int(m.y)]); wy = {"seek": Seek.new(mach, Vector2i(int(m.x), int(m.y)), {int(sp[1]) * Dig.W + int(sp[0]): true} if back else drops(mach)), "back": back}; mach.ways[m.uid] = wy
	var s: Seek = wy.seek; s.go(900)
	if not s.over: return
	if s.found < 0:                                                    # there is no way: it stays, and says what it needs
		mach.ways.erase(m.uid); m.trip = ""; m.stop = "rock" if wy.get("back", false) else ("coal" if int(m.coal) <= 0 else "full"); return
	mach.ways[m.uid] = {"list": s.way()}; m["trip"] = "back" if wy.get("back", false) else "home"; mach._block(m, false)
static func drive(mach: DigMachines, m: Dictionary) -> bool:
	## One tile farther on the way there or back.
	if trip(m) == "look": return true
	if trip(m) == "drop":
		m.trip = "back"; var l: Array = mach.ways.get(m.uid, {}).get("came", [])
		if l.is_empty(): mach.ways.erase(m.uid); return true
		mach.ways[m.uid] = {"list": l}; return true
	var wy: Dictionary = mach.ways.get(m.uid, {})
	if not wy.has("list"): return true                                   # (think works it out first)
	var list: Array = wy.list; var at := Vector2i(int(m.x), int(m.y))
	if list.is_empty(): _there(mach, m, wy); return true
	var to: Vector2i = list[0]
	if not rolls(mach, to): mach.ways.erase(m.uid); return true           # something has been put in its way since: it looks for another one
	if list.size() == 1 and trip(m) == "back" and Dig.t_of(mach.w.player.position) == to: return true      # (you are standing where it wants to be)
	m.dir = dir_of(to - at); m.x = to.x; m.y = to.y; (wy.get_or_add("came", [at]) as Array).push_front(to); list.pop_front()
	if list.is_empty(): _there(mach, m, wy)
	return true
static func _there(mach: DigMachines, m: Dictionary, wy: Dictionary) -> void:
	if trip(m) == "back": mach.ways.erase(m.uid); m.erase("trip"); m.erase("spot"); m.dir = int(m.way); mach._block(m, true); return
	var n := unload(mach, m); m.trip = "drop"; var came: Array = (wy.get("came", []) as Array).slice(1); mach.ways[m.uid] = {"came": came}
	if n > 0: G.tip("rig_home", "The digging machine unloads at the lift by itself. It all goes into your shop's stock."); if mach._at(m).distance_to(mach.w.player.position) < 260.0: mach.w.number(mach._at(m) + Vector2(0, -30), "+%d" % n, Color("c8f0a0")); Sfx.src = mach._at(m); Sfx.play("place", 0.6); Sfx.src = Vector2.INF
static func unload(mach: DigMachines, m: Dictionary) -> int:
	## Everything it holds goes up into the shop's stock, as far as there is room (the rest is thrown out), and it takes coal from there. Returns how many pieces went.
	var sent := 0
	for k in (m.hold as Dictionary).keys():
		var id := String(k).get_slice(":", 0); var n := int(m.hold[k]); var went := 0
		if id == "gold": G.add("gold", n); m.hold.erase(k); continue
		if id == "essence":
			if not G.state.has("packs"): G.state["packs"] = []
			while went < n and G.essence_room() > 0: G.state.packs.append({"b": G.ESS, "g": int(String(k).get_slice(":", 1))}); went += 1
			G.state.stats["essence"] = int(G.state.stats.get("essence", 0)) + went
		else: went = G.add(id, n)
		sent += went; m.hold.erase(k)
	var c := mini(DigMachines.COAL - int(m.coal), G.count("coal")); if c > 0: G.add("coal", -c); m.coal = int(m.coal) + c
	G.changed.emit(); return sent
static func call_back(mach: DigMachines, m: Dictionary) -> void:
	## You have emptied it on its way: it goes back to where it left off.
	if trip(m) == "": return
	if trip(m) == "look" or (int(m.x) == int(m.spot[0]) and int(m.y) == int(m.spot[1])): mach.ways.erase(m.uid); m.erase("trip"); m.erase("spot"); mach._block(m, true); return
	mach.ways.erase(m.uid); m.trip = "back"

# ------------------------------------------------------------------ on the map
static func mark(_mach: DigMachines, t: Vector2i, what: String) -> bool:
	var l: Array = Dig.st().get_or_add("found", [])
	if l.any(func(q): return String(q[2]) == what and Vector2(float(q[0]) - t.x, float(q[1]) - t.y).length() < (7.0 if what == "cave" else 14.0)): return false
	l.append([t.x, t.y, what]); if l.size() > MOST: l.pop_front()
	return true
static func seen(mach: DigMachines) -> void:
	## Where you have been, there is no need for a mark any more.
	var l: Array = Dig.st().get("found", []); if l.is_empty(): return
	var p := Dig.t_of(mach.w.player.position)
	for q in l.duplicate(): if Vector2(float(q[0]) - p.x, float(q[1]) - p.y).length() < NEAR: l.erase(q)
