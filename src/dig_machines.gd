class_name DigMachines
extends Node2D
## What you build under the shop that works by itself. Kept in Dig.st().mach, a list:
##   digger   {k, x, y, dir (0 right, 1 down, 2 left, 3 up), coal, hold {what: how many}, t, stop, told, up {saw, hopper, boiler, wide}, way, line, trip...}: digs straight on, one tile after another, a piece of coal for every eight of them, and keeps what it finds.
##            2.3.0: it looks after itself (DigRig): through caverns, round what it can't cut, and to the lift with what it has.
##            2.1.3: over open ground it rolls until it comes to rock, wherever it was set down (it took the floor of the basement for a cavern it had broken into, and never moved)
##   drill    {k, x, y, lode, coal, hold, t}: takes a deep lode apart, slowly, for as long as there is coal
##   helper   {k, x, y}: picks what is ripe in the garden beds round it, whoever is there or not, and sends it to the shop's stock
## They go on while you are away: what a digger or a drill has done in the meantime is worked out as you come back (catch_up).
const DIG_T := 2.0; const ROLL_T := 0.4; const HARD := 2.2; const DRILL_T := 5.0; const HOLD := 60; const HELPS := 9.0; const COAL := 20
const DIRS := [Vector2i(1, 0), Vector2i(0, 1), Vector2i(-1, 0), Vector2i(0, -1)]
const WAITS := {"digger": {"coal": "needs coal", "full": "full, and can't get to the lift", "rock": "can't get any farther", "way": "something is in its way"}, "drill": {"coal": "needs coal", "full": "is full", "empty": "nothing left here"}, "helper": {}}      # what each says on the map when it has stopped
var d: Dig; var w: World; var list: Array = []; var nodes := {}; var kegs: Array = []; var help_t := 2.0; var t := 0.0
func setup(dig: Dig) -> void:
	d = dig; w = d.w; list = Dig.st().get_or_add("mach", []); var alone := not Dig.others_in(Dig.lv)
	for m in list:
		if not m.has("uid"): m["uid"] = G.uid()
		_block(m, true)
		if String(m.k) != "helper" and alone: _catch_up(m)             # (if a friend is down here, their game has been moving them all along)
func runs() -> bool: return Net.mine()      # playing together, one game moves the machines: the one that runs the layer
var stood := {}                   # a machine's number -> the tile it stands on, as the ground knows it
var ways := {}                    # a digging machine's number -> the way it is on just now (DigRig)
func _block(m: Dictionary, on_: bool) -> void:
	if stood.has(m.uid): w.solid[int(stood[m.uid])] &= ~2; stood.erase(m.uid)
	if on_: var i := Dig.world_i(int(m.x), int(m.y)); w.solid[i] |= 2; stood[m.uid] = i
func match_list() -> void:
	## Playing together: the machines as the friend's game says.
	list = Dig.st().get_or_add("mach", []); var keys := list.map(func(m): return _key(m))
	for k in nodes.keys():
		if keys.has(k): continue
		var n = nodes[k]; nodes.erase(k); w.town.things = w.town.things.filter(func(th): return str(th.get("poi", "")) != "mach:" + k)
		for q in [n.s, n.l]: if q != null and is_instance_valid(q): q.queue_free()
	var here := {}
	for m in list: here[m.uid] = 1; if int(stood.get(m.uid, -1)) != Dig.world_i(int(m.x), int(m.y)): _block(m, true)
	for u in stood.keys(): if not here.has(u): w.solid[int(stood[u])] &= ~2; stood.erase(u)
	for th in w.town.things:                                          # (the list may be another one than it was: what is written over a machine goes by the one that is there now)
		if str(th.get("poi", "")).begins_with("mach:"): for m in list: if "mach:" + _key(m) == str(th.poi): th["m"] = m; th["cb"] = _use.bind(m); th["also"] = pick_up.bind(m)
static func clock() -> float: return DigBuild.now() * DB.DAY_LEN
func _at(m: Dictionary) -> Vector2: return Dig.p_of(Vector2i(int(m.x), int(m.y)))
func pace_(m: Dictionary) -> float:
	## How long the next step takes. With a wide saw the hardest of the three tiles in front of it says.
	if String(m.k) != "digger": return DRILL_T
	match DigRig.trip(m):
		"home", "back", "look": return DigRig.TRIP_T
		"drop": return DigRig.DROP_T
	var hard := 0
	for q in takes(m): hard = maxi(hard, 2 if d.rock_at(q) == DigGen.SLATE else 1)
	return ROLL_T if hard == 0 else bite(m, hard == 2)
func bite(m: Dictionary, slate := false) -> float: return (DIG_T * float(d.th.tough) * (HARD if slate else 1.0) / float(Dig.BITE[mini(G.tool_grade(), Dig.BITE.size() - 1)]) + 0.5) / float(has(m, "saw"))      # seconds for a tile of this layer's ground

# ------------------------------------------------------------------ what it has been given
## 2.2.0 ("lets have the machine have its own upgrades"): a better saw, a larger hopper, a boiler, and in the end three saws side by side. They belong to this one machine (m.up), and go with it when it
## is picked up: what a packed machine has waits in G.state.rigs, the best one first, and the next to be set down gets it. Everybody in the shop shares both lists.
static func step(m: Dictionary, part: String) -> int: return int((m.get("up", {}) as Dictionary).get(part, 0))
static func has(m: Dictionary, part: String) -> float: var v: Array = DB.RIG[part].v; return float(v[clampi(step(m, part), 0, v.size() - 1)])
static func room(m: Dictionary) -> int: return int(has(m, "hopper")) if String(m.k) == "digger" else HOLD
func takes(m: Dictionary) -> Array:
	## The tiles its next step cuts: the one ahead of it. With a wide saw those on either side of it too, when it digs, or when it goes along a tunnel one tile wide, which it widens (but it does not shave
	## the wall of a room it rolls along).
	var to := _next(m); var out: Array = [to] if cuts(to) and DigGen.inside(to.x, to.y) else []
	if step(m, "wide") == 0: return out
	var v: Vector2i = DIRS[posmod(int(m.get("dir", 0)), 4)]; var side := Vector2i(-v.y, v.x); var both: Array = [to + side, to - side].filter(func(q): return DigGen.inside(q.x, q.y) and cuts(q))
	return out + both if not out.is_empty() or both.size() == 2 else []
static func part_why(m: Dictionary, part: String) -> String:
	## Why it can't be given the next of these, or "".
	var n := step(m, part); var all: Array = DB.RIG[part].cost
	if n >= all.size(): return "It has the best one."
	if part == "wide" and step(m, "saw") < (DB.RIG.saw.cost as Array).size(): return "Needs the third saw first."
	return "" if G.can_pay(all[n], true) else (G.rare_hint(all[n]) if G.rare_hint(all[n]) != "" else "You don't have everything it needs.")
func give(m: Dictionary, part: String) -> bool:
	var n := step(m, part)
	if not list.has(m) or part_why(m, part) != "" or not G.pay(DB.RIG[part].cost[n], true): return false
	(m.get_or_add("up", {}) as Dictionary)[part] = n + 1
	if String(m.stop) == "full" and _held(m) < room(m): m.stop = ""; m.erase("told"); m.t = clock()
	G.changed.emit(); return true
static func best_packed() -> int:
	## Which of the packed ones with upgrades is set down next: the one that has had the most put into it. -1 with none.
	var l: Array = G.state.get("rigs", []); var at := -1; var most := 0
	for i in l.size(): var n := 0; for k in l[i]: n += int(l[i][k]); if n > most: most = n; at = i
	return at
static func packed_words() -> String:
	## What the packed machine that is set down next has, for the bag: "Saw 2, hopper 1", or "".
	var at := best_packed(); if at < 0: return ""
	var up: Dictionary = G.state.rigs[at]; var out := []
	for k in DB.RIG_UPS: if int(up.get(k, 0)) > 0: out.append(String(DB.RIG[k].name) + (" %d" % int(up[k]) if (DB.RIG[k].cost as Array).size() > 1 else ""))
	return ", ".join(out)
static func _next(m: Dictionary) -> Vector2i: return Vector2i(int(m.x), int(m.y)) + DIRS[posmod(int(m.dir), 4)]

# ------------------------------------------------------------------ setting them down
func face(p: Vector2i) -> int:
	## The way a digging machine set down here would go: away from you.
	var v := Dig.p_of(p) - w.player.position; return (0 if absf(v.x) > absf(v.y) else 1) if (v.x if absf(v.x) > absf(v.y) else v.y) > 0.0 else (2 if absf(v.x) > absf(v.y) else 3)
func cuts(t0: Vector2i) -> bool: return not d.rock_at(t0) in [DigGen.OPEN, DigGen.BED, DigGen.BRICK]      # its saw goes through the hardest rock of any layer, slowly, whatever tools you have ("theres a ton of slate in the topsoil so it cant get very far")
static func looks(dir: int, turn := 0) -> Array: return [[0, 1, 0, 2][dir] * DigThings.RIG_TURNS + turn, dir == 2]      # its picture seen from this side: [which, mirrored]; turn: how far its saw and its tracks have gone round
func ahead(p: Vector2i, dir: int, own := -1) -> Dictionary:
	## What a digging machine at p would find, the way it faces: {n: open tiles it rolls over first, why: "" when there is rock to dig behind them, or what stops it before that}.
	var q := p; var n := 0
	while true:
		q += DIRS[dir]
		if not DigGen.inside(q.x, q.y): return {"n": n, "why": "Nothing to dig that way. R turns it"}
		if d.standing(q.x, q.y): return {"n": n, "why": "" if d.rock_at(q) == DigGen.OPEN or cuts(q) else ("It can't get through brick. R turns it" if d.rock_at(q) == DigGen.BRICK else "It can't get through bedrock. R turns it")}
		var i := Dig.world_i(q.x, q.y)
		if DigGen.wet(int(d.gen.floor_[q.y * Dig.W + q.x])): return {"n": n, "why": "It can't cross that. R turns it"}
		if (w.solid[i] & 2) != 0 and i != own: return {"n": n, "why": "Something is in its way. R turns it"}
		n += 1
	return {}
func why_not(id: String, p: Vector2i, dir := -1, own := -1, back := false) -> String:
	## (back: you stand there yourself, and step back to make room.)
	if d.build._taken(p) or list.any(func(m): return int(m.x) == p.x and int(m.y) == p.y): return "Something is in the way"
	if DigGen.wet(int(d.gen.floor_[p.y * Dig.W + p.x])): return "Build a way over it first"
	if p == Dig.t_of(w.player.position) and not back: return "You are standing there"
	if id == "drill":
		var q: Dictionary = d.life.own.lode_by(p)
		if q.is_empty(): return "This goes next to a deep lode"
		if list.any(func(m): return String(m.k) == "drill" and String(m.lode) == String(q.id)): return "This lode has a drill already"
	if id == "digger": return String(ahead(p, dir if dir >= 0 else face(p), own).why)
	return ""
func put(id: String, p: Vector2i, dir := -1, packed := false) -> void:
	## (A new one comes with six pieces of coal. packed, one you have picked up before: its coal went back to you then, and it takes six of yours.)
	var coal := 6 if id != "helper" else 0
	if packed and coal > 0: coal = mini(coal, G.have("coal")); if coal > 0: G.pay({"coal": coal}, true)
	var m := {"uid": G.uid(), "k": id, "x": p.x, "y": p.y, "coal": coal, "hold": {}, "t": clock(), "stop": ""}
	if id == "digger": DigRig.set_way(m, dir if dir >= 0 else face(p))
	if id == "digger" and packed and best_packed() >= 0: var at := best_packed(); m["up"] = (G.state.rigs[at] as Dictionary).duplicate(); (G.state.rigs as Array).remove_at(at)
	if id == "drill": m["lode"] = String(d.life.own.lode_by(p).id)
	list.append(m); G.state.stats["machines"] = int(G.state.stats.get("machines", 0)) + 1; G.flag("machine"); _block(m, true); G.tip("mach_" + id, {"digger": "It digs straight ahead and unloads at the lift. Press %s to add coal and %s to pick it up." % [G.key_name("interact"), G.key_name("work")], "drill": "The drill burns coal, and holds %d pieces of ore. Come back and empty it now and then." % HOLD, "helper": "The helper picks ripe beds within %d tiles of it, day and night." % int(HELPS)}[id])
func thing_of(m: Dictionary) -> Dictionary:
	var k := DigBuild.kind_of(String(m.k)); var n = nodes.get(_key(m)); return {"kind": "machine", "id": String(m.k), "key": _key(m), "t": Vector2i(int(m.x), int(m.y)), "name": String(k.name), "node": n.s if n != null else null, "cost": k.cost, "m": m}
func thing_at(at: Vector2) -> Dictionary:
	for m in list:
		var n = nodes.get(_key(m))
		if n != null and is_instance_valid(n.s) and (Rect2(n.s.position + Vector2(-20, -31), Vector2(40, 36)) if String(m.k) == "digger" else Rect2(n.s.position + n.s.offset, n.s.texture.get_size())).has_point(at): return thing_of(m)
	return {}
static func _key(m: Dictionary) -> String: return "%s@%d" % [m.k, int(m.uid)]
func lift(th: Dictionary) -> void:
	var m: Dictionary = th.m; _empty(m)
	if int(m.coal) > 0: d.build._back({"coal": int(m.coal)}, th.t)
	if not (m.get("up", {}) as Dictionary).is_empty(): (G.state.get_or_add("rigs", []) as Array).append((m.up as Dictionary).duplicate())
	_forget(m); list.erase(m); _block(m, false)
func turn(m: Dictionary, dir := -1) -> void:
	## 2.1.3: the way it digs is yours to say ("rotating the digging machine doesnt really work").
	var on_trip := DigRig.trip(m) != ""; ways.erase(m.uid); DigRig.set_way(m, dir if dir >= 0 else int(m.get("way", m.dir)) + 1); if on_trip: _block(m, true)
	m.stop = ""; m.erase("told"); m.erase("far"); m.t = clock(); Sfx.play("ui_click", 1.0); G.changed.emit()
func move(th: Dictionary, p: Vector2i, dir := -1) -> void:
	var m: Dictionary = th.m; var why := why_not(String(m.k), p, dir if dir >= 0 else int(m.get("dir", 0)), Dig.world_i(int(m.x), int(m.y))) if String(m.k) != "drill" else ("" if String(d.life.own.lode_by(p).get("id", "")) == String(m.get("lode", "")) else "This goes next to its lode")
	if why != "": G.toast.emit(why + ".", "lock"); Sfx.play("error", 0.5); return
	_forget(m); m.x = p.x; m.y = p.y; m.t = clock(); m.stop = ""; m.erase("told"); _block(m, true)
	if String(m.k) == "digger": ways.erase(m.uid); m.erase("far"); DigRig.set_way(m, dir if dir >= 0 else int(m.get("way", m.dir)))

# ------------------------------------------------------------------ carrying them about
## 2.1.4: F beside a machine picks it up, and F again sets it down in front of you, with no menu to open ("Its not very intuitive to press the build menu and pick it up").
var offers := ""; var offer_t := 0.0; var was_at := Vector2.ZERO      # what F would do here with one you carry, in a few words
func pick_up(m: Dictionary) -> void:
	if list.has(m): d.build.take_down(thing_of(m))
func carried() -> String:
	## Which machine in your bag F sets down here: the drill by a deep lode, or else the digging machine, or the helper. "" with none.
	if G.carried("dig_drill") > 0 and String(spot("drill").why) == "": return "drill"
	for id in ["digger", "helper", "drill"]: if G.carried("dig_" + id) > 0: return id
	return ""
func spot(id: String) -> Dictionary:
	## Where it would stand: {p, dir, back, why}. In front of you; right at the end of a tunnel it gets the tile you stand on, and you step back; or beside you. It digs the way you face.
	if Dig.lv >= DigThemes.LAST: return {"why": "Not down here"}
	var feet := Dig.t_of(w.player.position); var a: Vector2 = w.player.aim; var dir := (0 if a.x > 0.0 else 2) if absf(a.x) > absf(a.y) else (1 if a.y > 0.0 else 3); var f: Vector2i = DIRS[dir]; var s := Vector2i(-f.y, f.x); var why := ""; var tries := [f, Vector2i.ZERO, f + s, f - s, s, -s]
	if id == "drill":                                                  # (a lode says where: the nearest free tile beside it)
		tries.clear()
		for y in range(-2, 3): for x in range(-2, 3): tries.append(Vector2i(x, y))
		tries.sort_custom(func(q: Vector2i, o: Vector2i): return (q - f).length_squared() < (o - f).length_squared())
	for o in tries:
		var p: Vector2i = feet + o; var back: bool = o == Vector2i.ZERO
		if not DigGen.inside(p.x, p.y) or d.standing(p.x, p.y) or (back and not _room(feet - f)): continue
		var no := why_not(id, p, dir, -1, back)
		if no == "": return {"p": p, "dir": dir, "back": back, "why": ""}
		if why == "": why = no.replace("R turns it", "Face another way")
	return {"why": why if why != "" else "There is no room here"}
func _room(p: Vector2i) -> bool: return DigGen.inside(p.x, p.y) and not d.standing(p.x, p.y) and not DigGen.wet(int(d.gen.floor_[p.y * Dig.W + p.x])) and (w.solid[Dig.world_i(p.x, p.y)] & 2) == 0
func set_down() -> void:
	var id := carried(); if id == "": return
	var q := spot(id)
	if String(q.why) != "": G.toast.emit(String(q.why) + ".", "lock"); Sfx.play("error", 0.5); return
	if q.back: w.player.position = Dig.p_of(Dig.t_of(w.player.position) - DIRS[int(q.dir)]); w.player.knock = Vector2.ZERO
	d.build.turned = int(q.dir); d.build.place(id, q.p); d.build.turned = -1; offers = ""; offer_t = 0.5
func _offer(dt: float) -> void:
	## Said only where it is any use: you stand still, with nobody after you, and there is rock close by to dig, a lode to drill or a garden to look after.
	offer_t -= dt
	if offer_t > 0.0: return
	offer_t = 0.15; offers = ""; var p = w.player; var still: bool = p.position.distance_to(was_at) < 1.0; was_at = p.position
	if not still or p.dead or d.build.on or (d.rails != null and d.rails.ride != null): return
	var id := carried(); if id == "": return
	if w.creatures.any(func(c): return is_instance_valid(c) and c.state != Creature.S_DEAD and c.aggro and c.position.distance_to(p.position) < 130.0): return
	var q := spot(id); if String(q.why) != "": return
	if id == "digger" and int(ahead(q.p, int(q.dir)).n) > 3: return
	if id == "helper" and not (Dig.st().beds as Dictionary).keys().any(func(k): return Vector2(int(k) % Dig.W - q.p.x, int(k) / Dig.W - q.p.y).length() < HELPS): return
	offers = "Set down the %s" % String(DigBuild.kind_of(id).name).to_lower()

# ------------------------------------------------------------------ what they do
func keep(q: Array) -> void:
	## Into what the machine at work holds (Dig._give).
	var key := String(q[0]) + (":%d" % int(q[2]) if int(q[2]) > 0 else "")
	if busy != null and key == "coal": var burns := mini(int(q[1]), COAL - int(busy.coal)); busy.coal = int(busy.coal) + burns; q = [q[0], int(q[1]) - burns, q[2]]; if int(q[1]) <= 0: return      # (coal it finds goes into its own boiler first)
	if busy != null and String(busy.k) == "digger" and not DigRig.wanted(key): return      # (your stock is full of it)
	if busy != null: busy.hold[key] = int(busy.hold.get(key, 0)) + int(q[1])
var busy = null
func _held(m: Dictionary) -> int:
	var n := 0
	for k in m.hold: if String(k) != "gold": n += int(m.hold[k])
	return n
func _step(m: Dictionary, far := false) -> bool:
	## One tile farther, or one tile of the way to the lift and back (DigRig). False: it has come to a stop, and says why in `stop`.
	if DigRig.trip(m) != "": return DigRig.drive(self, m)
	if int(m.coal) <= 0 or _held(m) >= room(m):
		if DigRig.send(self, m, far): return true
		m.stop = "coal" if int(m.coal) <= 0 else "full"; return false
	DigRig.aim(self, m); var to := _next(m)
	if not DigRig.goes(self, to):
		if DigRig.around(self, m): DigRig.aim(self, m); return true      # (a moment to turn, and it goes on)
		m.stop = "way" if DigGen.inside(to.x, to.y) and d.rock_at(to) == DigGen.OPEN and not DigGen.wet(int(d.gen.floor_[to.y * Dig.W + to.x])) else "rock"; return false
	if not far and Dig.t_of(w.player.position) == to: return true      # (it waits for you to get out of the way)
	for q in takes(m): _saw(m, q)
	if not DigRig.rolls(self, to): return true                          # (what came to light behind that tile is in its way: it goes round it with the next step)
	var cv := int(d.gen.cav[to.y * Dig.W + to.x]); if cv > 0 and d.known[cv] == 0: _came_upon(to); d.find(cv, Dig.p_of(to))      # (it has rolled into a cavern nobody has found)
	m.x = to.x; m.y = to.y; _block(m, true); DigRig.aim(self, m)
	if DigRig.off(m, to) == 0 and int(m.dir) == int(m.way) and DigRig.along(m, to) > int(m.get("front", -(1 << 30))): m.erase("plans"); m.erase("front")
	return true
func _saw(m: Dictionary, q: Vector2i) -> void:
	## One tile comes down in front of it, and what was in it goes into its hopper.
	if _unfound(q) > 0: _came_upon(q)
	busy = m; d.holding = self; d.break_tile(q, -Vector2(DIRS[posmod(int(m.dir), 4)])); d.holding = null; busy = null
	m["n"] = int(m.get("n", 0)) + 1
	if int(m.n) % int(has(m, "boiler")) == 0: m.coal = maxi(0, int(m.coal) - 1)
func _came_upon(q: Vector2i) -> void: if DigRig.mark(self, q, "cave") and d.on(): G.toast.emit("Your digging machine found a cavern. It's on your map.", "hammer")
func _unfound(t0: Vector2i) -> int:
	## Which cavern nobody has found lies right behind this tile, or 0.
	for dy in range(-1, 2):
		for dx in range(-1, 2):
			var q := t0 + Vector2i(dx, dy); if not DigGen.inside(q.x, q.y): continue
			var c := int(d.gen.cav[q.y * Dig.W + q.x]); if c > 0 and d.known[c] == 0 and int(d.gen.mat[q.y * Dig.W + q.x]) == DigGen.OPEN: return c
	return 0
func _free_again(m: Dictionary) -> bool:
	## Whether what stopped it is gone: the bed in its way has been moved, or your tools are better now.
	var to := _next(m)
	if String(m.k) != "digger" or not DigGen.inside(to.x, to.y): return false
	m.erase("plans"); return DigRig.goes(self, to) or DigRig.around(self, m)
func _bore(m: Dictionary) -> bool:
	if int(m.coal) <= 0: m.stop = "coal"; return false
	if _held(m) >= room(m): m.stop = "full"; return false
	var q: Dictionary = {}
	for o in d.life.own.list: if String(o.id) == String(m.lode): q = o
	if q.is_empty() or d.life.own.take(q, 1) < 1: m.stop = "empty"; return false
	var ore: String = d.life.own.ore_of(); m.hold[ore] = int(m.hold.get(ore, 0)) + 1; m["n"] = int(m.get("n", 0)) + 1
	if int(m.n) % 14 == 0: var rr: String = d.life.own.rare_of(); m.hold[rr] = int(m.hold.get(rr, 0)) + 1      # a deep lode has a little of what glows in it, too
	if int(m.n) % 12 == 0: m.coal = int(m.coal) - 1
	return true
func _catch_up(m: Dictionary) -> void:
	## What it did while nobody was here.
	if String(m.stop) != "" and not (String(m.k) == "digger" and DigRig.can_send(self, m)): m.t = clock(); return
	m.stop = ""; if String(m.k) == "digger": DigRig.known(m); if DigRig.trip(m) != "": DigRig.call_back(self, m); m.x = int(m.get("spot", [m.x, m.y])[0]); m.y = int(m.get("spot", [m.x, m.y])[1]); ways.erase(m.uid); m.erase("trip"); m.erase("spot"); _block(m, true)
	var left := clock() - float(m.t)
	for k in 700:                                                      # (each step takes as long as it would have: rolling is quick, and rock is slow)
		var need := pace_(m)
		if left < need: break
		left -= need
		if not (_step(m, true) if String(m.k) == "digger" else _bore(m)): break
		if m.has("owe"): left -= float(m.owe); m.erase("owe")             # (it has been to the lift and back)
	m.t = clock()
var seen_t := 0.0
func tick_away(dt: float) -> void:
	## 2.3.0: you are up in the shop: the digging machines of the layer you were in last go on, a few steps in a frame, and what they find comes up to you. (Playing together they wait, and make up for it.)
	if Net.on: return
	away_t += dt
	if away_t < 0.25: return
	away_t = 0.0
	for m in list:
		if String(m.k) != "digger": continue
		if String(m.stop) != "": if clock() - float(m.t) < 4.0: continue
		if String(m.stop) != "": m.t = clock(); if not DigRig.can_send(self, m): continue
		if DigRig.trip(m) != "" or String(m.stop) != "": _catch_up(m); continue
		for k in 4:
			var need := pace_(m) + float(m.get("owe", 0.0)); if clock() - float(m.t) < need: break
			m.t = float(m.t) + need; m.erase("owe"); if not _step(m, true): m.t = clock(); break
var away_t := 0.0
func tick(dt: float) -> void:
	t += dt; _kegs(dt); _offer(dt); seen_t -= dt; if seen_t <= 0.0: seen_t = 1.0; DigRig.seen(self)
	var pp: Vector2 = w.player.position; var run := runs(); Net.air_on(Net.WORLD)
	var mine: Array = [d.build.sel.get("m"), d.build.carry.get("m")] if d.build != null and d.build.on else []      # (the one you have picked out holds still)
	for m in list.duplicate():
		if mine.any(func(o): return is_same(o, m)): m.t = clock(); _show(m, pp); continue
		if w.hud.window is RigWindow and is_same(w.hud.window.m, m): m.t = clock(); _show(m, pp); continue      # (nor does it drive off while you look it over)
		if run and String(m.k) == "digger" and DigRig.trip(m) in ["look", "home", "back"] and not (ways.get(m.uid, {}) as Dictionary).has("list"): DigRig.think(self, m)
		if run and String(m.k) == "digger" and String(m.stop) in ["way", "rock"] and clock() - float(m.t) >= 4.0: m.t = clock(); if _free_again(m): m.stop = ""
		if run and String(m.k) == "digger" and String(m.stop) in ["full", "coal"] and clock() - float(m.t) >= 4.0: m.t = clock(); if DigRig.can_send(self, m): m.stop = ""
		if run and String(m.k) != "helper" and String(m.stop) == "" and clock() - float(m.t) >= pace_(m):
			var digs := String(m.k) != "digger" or (DigRig.trip(m) == "" and pace_(m) > ROLL_T); m.t = clock(); var ok := _step(m) if String(m.k) == "digger" else _bore(m); var e := _at(m).distance_to(pp); var tell := "%s:%d:%d" % [m.stop, int(m.x), int(m.y)]
			if ok and digs and e < 220.0: Sfx.src = _at(m); Sfx.play("dig_soil" if String(m.k) == "digger" else "dig_stone", 0.32); Sfx.src = Vector2.INF
			if not ok and e < 700.0 and str(m.get("told", "")) != tell: m["told"] = tell; G.toast.emit({"coal": "Your %s has run out of coal.", "full": "Your %s is full and can't get to the lift." if String(m.k) == "digger" else "Your %s is full.", "rock": "Your %s can't get any farther.", "way": "Something is in the way of your %s.", "empty": "Your %s has taken the whole lode."}[String(m.stop)] % String(DigBuild.kind_of(String(m.k)).name).to_lower(), "hammer")
		_show(m, pp)
	Net.air_off()
func _show(m: Dictionary, pp: Vector2) -> void:
	var key := _key(m); var at := _at(m); var e := at.distance_to(pp); var n = nodes.get(key)
	if e > 520.0:
		if n != null: _forget(m)
		return
	if n == null:
		var s := Sprite2D.new(); s.centered = false; s.position = at + Vector2(0, 5); w.ents.add_child(s); s.texture = DigThings.thing_tex("dg_" + String(m.k)); s.offset = Vector2(-s.texture.get_width() / 2, -s.texture.get_height() + 5); var li = Lighting.spot(w.light_root, "candle", at + Vector2(0, -12), 0.8) if String(m.k) != "helper" else null; n = {"s": s, "l": li}; nodes[key] = n; w.town.things.append({"pos": at + Vector2(0, 6), "r": 42.0 if String(m.k) == "digger" else 32.0, "text": "", "cb": _use.bind(m), "also": pick_up.bind(m), "poi": "mach:" + key, "m": m})
	var goes: bool = String(m.stop) == "" or String(m.k) == "helper"; var fr := int(t * 7.0) % 2 if goes else 0; var s2: Sprite2D = n.s; s2.position = s2.position.move_toward(at + Vector2(0, 5), maxf(0.7, 18.0 / pace_(m) * get_process_delta_time()) if goes and String(m.k) == "digger" else 0.7) if s2.position.distance_to(at) < 40.0 else at + Vector2(0, 5)
	match String(m.k):
		"digger":
			var tr := int(t * 11.0) % DigThings.RIG_TURNS if goes else 0; var lk := looks(int(m.dir), tr); s2.texture = DigThings.rig_tex(m.get("up", {}), int(lk[0])); s2.flip_h = lk[1]; s2.offset = Vector2(-DigThings.RIG_CELL / 2, 5 - DigThings.RIG_FOOT - tr % 2)
			if goes and randf() < 0.05 * (1 + step(m, "boiler")): w.puff(s2.position + Vector2([7, 0, -7, 0][posmod(int(m.dir), 4)], -36), 1, Color("8a8490"), 4.0, 0.9)      # out of its chimney
		"drill": s2.texture = DigThings.thing_tex("dg_drill", int(t * 6.0) % 4 if goes else 0)
		"helper": s2.texture = DigThings.thing_tex("dg_helper", int(t * 2.0) % 2)
	if n.l != null and is_instance_valid(n.l): n.l.position = s2.position + Vector2(0, -14)
	for th in w.town.things: if str(th.get("poi", "")) == "mach:" + key or th.get("m") == m: th["poi"] = "mach:" + key; th["pos"] = s2.position; th["text"] = _words(m)
func _words(m: Dictionary) -> String:
	var held := _held(m); var nm := String(DigBuild.kind_of(String(m.k)).name)
	if String(m.k) == "helper": return "Garden Helper"
	if String(m.k) == "digger":                                        # 2.2.0: it has a page of its own
		var no := state_of(m); return "%s  (%s)" % [nm, no if String(m.stop) != "" or DigRig.trip(m) != "" else "%d of %d" % [held, room(m)]]
	if held > 0 and (String(m.stop) != "" or held >= 6 or int(m.coal) >= 6): return "Empty the %s  (%d)" % [nm.to_lower(), held]
	if int(m.coal) < COAL and G.have("coal") > 0: return "Put coal in the %s  (%d)" % [nm.to_lower(), int(m.coal)]
	if String(m.stop) == "empty": return "%s  (nothing left here)" % nm
	return "%s  (%d coal)" % [nm, int(m.coal)] if int(m.coal) > 0 else "%s  (needs coal)" % nm
func state_of(m: Dictionary) -> String:
	## What it is doing, in a few words.
	return String(WAITS[String(m.k)].get(String(m.stop), "stopped")) if String(m.stop) != "" else String({"look": "going to the lift", "home": "going to the lift", "drop": "unloading", "back": "on its way back"}.get(DigRig.trip(m), "digging" if pace_(m) > ROLL_T else "rolling to the rock"))
func _use(m: Dictionary) -> void:
	if String(m.k) == "helper": Sfx.play("ui_click", 0.5); return
	if String(m.k) == "digger": w.hud.open(RigWindow.new(w.hud, self, m)); return
	serve(m)
func serve(m: Dictionary) -> bool:
	## Take what it has, fill it with coal, and send it on if it was waiting for that. (The drill does one at a time, as before: it has no page.)
	var held := _held(m); var all: bool = String(m.k) == "digger"; var did := false
	if held > 0 and (all or String(m.stop) != "" or held >= 6 or int(m.coal) >= 6):
		_empty(m); did = true
		if String(m.stop) == "full": m.stop = ""; m.t = clock()
		if all: DigRig.call_back(self, m)
	if int(m.coal) < COAL and G.have("coal") > 0 and (all or not did):
		var n := mini(COAL - int(m.coal), G.have("coal"))
		if G.pay({"coal": n}, true):
			m.coal = int(m.coal) + n; Sfx.play("grab", 0.8); did = true
			if String(m.stop) == "coal": m.stop = ""; m.t = clock()
	if not did: Sfx.play("ui_click", 0.4)
	return did
func _empty(m: Dictionary) -> void:
	for k in m.hold:
		var id := String(k).get_slice(":", 0); var n := int(m.hold[k])
		if id == "gold": w.drop_item("gold", w.player.position, {"n": n}); continue
		for q in n:
			var p := Pickup.new(); p.world = w; p.item = id; p.inst = {"b": G.ESS, "g": int(String(k).get_slice(":", 1))} if id == "essence" else {}; p.comes = true; p.position = _at(m) + Vector2(randf_range(-9, 9), randf_range(-6, 6)); w.ents.add_child(p)
	m.hold = {}; Sfx.play("pickup", 0.8)
func _forget(m: Dictionary) -> void:
	var key := _key(m); var n = nodes.get(key); nodes.erase(key); w.town.things = w.town.things.filter(func(th): return th.get("m") != m)
	if n == null: return
	for q in [n.s, n.l]: if q != null and is_instance_valid(q): q.queue_free()
func hide_all() -> void:
	for m in list: _forget(m)
func leave() -> void:
	hide_all(); ways.clear()
	for m in list: m.t = clock()
	for k in kegs: if is_instance_valid(k.s): k.s.queue_free()
	kegs.clear()
func idle(dt: float) -> void:
	## The garden helpers work whether you are down here or not.
	help_t -= dt
	if help_t > 0.0 or G.state.is_empty() or Net.client(): return      # (playing together, the host's game sees to the garden helpers)
	help_t = 4.0
	for l in [0] + (G.state.dig.get("layers", {}) as Dictionary).keys():
		var s: Dictionary = Dig.st_of(int(l)); var got := {}
		for m in s.get("mach", []):
			if String(m.k) != "helper": continue
			for q in s.beds:
				var b: Dictionary = s.beds[q]; var i := int(q)
				if String(b.k) == "" or DigBuild.grown(b) < 1.0 or G.count(String(b.k)) >= G.item_cap() or Vector2(i % Dig.W - int(m.x), i / Dig.W - int(m.y)).length() > HELPS: continue
				b.t = DigBuild.now(); got[String(b.k)] = int(got.get(String(b.k), 0)) + int(DigBuild.CROPS[b.k]); G.flag("harvest")
		for k in got: G.add(String(k), int(got[k]))
		if not got.is_empty(): G.news.emit("Your garden helper picked %s." % " and ".join(got.keys().map(func(k): return "%d %s" % [int(got[k]), String(DB.ITEMS[k][0]).to_lower()])), String(got.keys()[0]))

# ------------------------------------------------------------------ blast kegs
func keg(p: Vector2i, theirs := false) -> void:
	if not theirs: Net.air_on(Net.HERO); Net.show("dkeg", Dig.p_of(p), []); Net.air_off()
	var s := Sprite2D.new(); s.texture = DigThings.thing_tex("dg_keg", 1); s.centered = false; s.offset = Vector2(-9, -20); s.position = Dig.p_of(p) + Vector2(0, 5); w.ents.add_child(s); kegs.append({"s": s, "t": 2.6, "p": p, "theirs": theirs}); G.tip("keg", "Get back! It goes off in two and a half seconds.")
func _kegs(dt: float) -> void:
	for k in kegs:
		k.t -= dt
		if is_instance_valid(k.s): k.s.texture = DigThings.thing_tex("dg_keg", 1 + int(k.t * 9.0) % 2); k.s.modulate = Color(1.6, 1.2, 1.1) if k.t < 0.6 and int(k.t * 14.0) % 2 == 0 else Color.WHITE
		if int(k.t * 5.0) != int((k.t + dt) * 5.0): Sfx.src = Dig.p_of(k.p); Sfx.play("spark", 0.4); Sfx.src = Vector2.INF
		if k.t <= 0.0:
			if is_instance_valid(k.s): k.s.queue_free()
			if not k.theirs: d.danger.blast(Dig.p_of(k.p), 3.1, 0.34)      # (a friend's goes off in their game, and is told to this one)
	kegs = kegs.filter(func(k): return k.t > 0.0)
