class_name DigMachines
extends Node2D
## What you build under the shop that works by itself. Kept in Dig.st().mach, a list:
##   digger   {k, x, y, dir (0 right, 1 down, 2 left, 3 up), coal, hold {what: how many}, t, stop}: digs straight on, one tile after another, a piece of coal for every EIGHT of them, and keeps what it finds
##   drill    {k, x, y, lode, coal, hold, t}: takes a deep lode apart, slowly, for as long as there is coal
##   helper   {k, x, y}: picks what is ripe in the garden beds round it, whoever is there or not, and sends it to the shop's stock
## They go on while you are away: what a digger or a drill has done in the meantime is worked out as you come back (catch_up).
const EIGHT := 8; const DIG_T := 2.0; const DRILL_T := 5.0; const HOLD := 60; const HELPS := 9.0
const DIRS := [Vector2i(1, 0), Vector2i(0, 1), Vector2i(-1, 0), Vector2i(0, -1)]
var d: Dig; var w: World; var list: Array = []; var nodes := {}; var kegs: Array = []; var help_t := 2.0; var t := 0.0
func setup(dig: Dig) -> void:
	d = dig; w = d.w; list = Dig.st().get_or_add("mach", []); var alone := not Dig.others_in(Dig.lv)
	for m in list:
		if not m.has("uid"): m["uid"] = G.uid()
		_block(m, true)
		if String(m.k) != "helper" and alone: _catch_up(m)             # (if a friend is down here, their game has been moving them all along)
func runs() -> bool: return Net.mine()      # playing together, one game moves the machines: the one that runs the layer
var stood := {}                   # a machine's number -> the tile it stands on, as the ground knows it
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
		if str(th.get("poi", "")).begins_with("mach:"): for m in list: if "mach:" + _key(m) == str(th.poi): th["m"] = m; th["cb"] = _use.bind(m)
static func clock() -> float: return DigBuild.now() * DB.DAY_LEN
func _at(m: Dictionary) -> Vector2: return Dig.p_of(Vector2i(int(m.x), int(m.y)))
func pace_(m: Dictionary) -> float: return DIG_T * float(d.th.tough) / float(Dig.BITE[mini(G.tool_grade(), Dig.BITE.size() - 1)]) + 0.5 if String(m.k) == "digger" else DRILL_T

# ------------------------------------------------------------------ setting them down
func face(p: Vector2i) -> int:
	## The way a digging machine set down here would go: away from you.
	var v := Dig.p_of(p) - w.player.position; return (0 if absf(v.x) > absf(v.y) else 1) if (v.x if absf(v.x) > absf(v.y) else v.y) > 0.0 else (2 if absf(v.x) > absf(v.y) else 3)
func why_not(id: String, p: Vector2i) -> String:
	if d.build._taken(p) or list.any(func(m): return int(m.x) == p.x and int(m.y) == p.y): return "Something is in the way"
	if DigGen.wet(int(d.gen.floor_[p.y * Dig.W + p.x])): return "Build a way over it first"
	if p == Dig.t_of(w.player.position): return "You are standing there"
	if id == "drill":
		var q: Dictionary = d.life.own.lode_by(p)
		if q.is_empty(): return "This goes next to a deep lode"
		if list.any(func(m): return String(m.k) == "drill" and String(m.lode) == String(q.id)): return "This lode has a drill already"
	return ""
func put(id: String, p: Vector2i) -> void:
	var m := {"uid": G.uid(), "k": id, "x": p.x, "y": p.y, "coal": 6 if id != "helper" else 0, "hold": {}, "t": clock(), "stop": ""}
	if id == "digger": m["dir"] = [0, 1, 2, 3][_dir(p)]
	if id == "drill": m["lode"] = String(d.life.own.lode_by(p).id)
	list.append(m); G.state.stats["machines"] = int(G.state.stats.get("machines", 0)) + 1; G.flag("machine"); _block(m, true); G.tip("mach_" + id, {"digger": "It burns coal. Stand next to it and press %s to fill it, or to take what it found." % G.key_name("interact"), "drill": "The drill burns coal, and holds %d pieces of ore. Come back and empty it now and then." % HOLD, "helper": "The helper picks ripe beds within %d tiles of it, day and night." % int(HELPS)}[id])
func _dir(p: Vector2i) -> int: var f := face(p); return f
func thing_at(at: Vector2) -> Dictionary:
	for m in list:
		var n = nodes.get(_key(m))
		if n == null or not is_instance_valid(n.s): continue
		if Rect2(n.s.position + n.s.offset, n.s.texture.get_size()).has_point(at): var k := DigBuild.kind_of(String(m.k)); return {"kind": "machine", "id": String(m.k), "key": _key(m), "t": Vector2i(int(m.x), int(m.y)), "name": String(k.name), "node": n.s, "cost": k.cost, "m": m}
	return {}
static func _key(m: Dictionary) -> String: return "%s@%d" % [m.k, int(m.uid)]
func lift(th: Dictionary) -> void:
	var m: Dictionary = th.m; _empty(m)
	if int(m.coal) > 0: d.build._back({"coal": int(m.coal)}, th.t)
	_forget(m); list.erase(m); _block(m, false)
func move(th: Dictionary, p: Vector2i) -> void:
	var m: Dictionary = th.m; var why := why_not(String(m.k), p) if String(m.k) != "drill" else ("" if String(d.life.own.lode_by(p).get("id", "")) == String(m.get("lode", "")) else "This goes next to its lode")
	if why != "": G.toast.emit(why + ".", "lock"); Sfx.play("error", 0.5); return
	_forget(m); m.x = p.x; m.y = p.y; m.t = clock(); m.stop = ""; _block(m, true)
	if String(m.k) == "digger": m.dir = face(p)

# ------------------------------------------------------------------ what they do
func keep(q: Array) -> void:
	## Into what the machine at work holds (Dig._give).
	var key := String(q[0]) + (":%d" % int(q[2]) if int(q[2]) > 0 else "")
	if busy != null: busy.hold[key] = int(busy.hold.get(key, 0)) + int(q[1])
var busy = null
func _held(m: Dictionary) -> int:
	var n := 0
	for k in m.hold: if String(k) != "gold": n += int(m.hold[k])
	return n
func _step(m: Dictionary, far := false) -> bool:
	## One tile farther. False: it has come to a stop, and says why in `stop`.
	if int(m.coal) <= 0: m.stop = "coal"; return false
	if _held(m) >= HOLD: m.stop = "full"; return false
	var to: Vector2i = Vector2i(int(m.x), int(m.y)) + DIRS[int(m.dir)]; var i := to.y * Dig.W + to.x
	if not DigGen.inside(to.x, to.y): m.stop = "rock"; return false
	var r := d.rock_at(to)
	if r != DigGen.OPEN:
		if not d.breaks(to): m.stop = "rock"; return false
		busy = m; d.holding = self; d.break_tile(to, -Vector2(DIRS[int(m.dir)])); d.holding = null; busy = null
		m["n"] = int(m.get("n", 0)) + 1
		if int(m.n) % EIGHT == 0: m.coal = int(m.coal) - 1
	elif int(d.gen.cav[i]) > 0: m.stop = "cave"; return false
	if DigGen.wet(int(d.gen.floor_[i])) or (w.solid[Dig.world_i(to.x, to.y)] & 2) != 0: m.stop = "way"; return false
	if not far and Dig.t_of(w.player.position) == to: return true      # (it waits for you to get out of the way)
	m.x = to.x; m.y = to.y; _block(m, true); return true
func _bore(m: Dictionary) -> bool:
	if int(m.coal) <= 0: m.stop = "coal"; return false
	if _held(m) >= HOLD: m.stop = "full"; return false
	var q: Dictionary = {}
	for o in d.life.own.list: if String(o.id) == String(m.lode): q = o
	if q.is_empty() or d.life.own.take(q, 1) < 1: m.stop = "empty"; return false
	var ore: String = d.life.own.ore_of(); m.hold[ore] = int(m.hold.get(ore, 0)) + 1; m["n"] = int(m.get("n", 0)) + 1
	if int(m.n) % 14 == 0: var rr: String = d.life.own.rare_of(); m.hold[rr] = int(m.hold.get(rr, 0)) + 1      # a deep lode has a little of what glows in it, too
	if int(m.n) % 12 == 0: m.coal = int(m.coal) - 1
	return true
func _catch_up(m: Dictionary) -> void:
	## What it did while nobody was here.
	if String(m.stop) != "": m.t = clock(); return
	var n := mini(400, int((clock() - float(m.t)) / pace_(m))); m.t = clock()
	for k in n: if not (_step(m, true) if String(m.k) == "digger" else _bore(m)): break
func tick(dt: float) -> void:
	t += dt; _kegs(dt); var pp: Vector2 = w.player.position; var run := runs(); Net.air_on(Net.WORLD)
	for m in list.duplicate():
		if run and String(m.k) != "helper" and String(m.stop) == "" and clock() - float(m.t) >= pace_(m):
			m.t = clock(); var ok := _step(m) if String(m.k) == "digger" else _bore(m); var e := _at(m).distance_to(pp)
			if ok and e < 220.0: Sfx.src = _at(m); Sfx.play("dig_soil" if String(m.k) == "digger" else "dig_stone", 0.32); Sfx.src = Vector2.INF
			if not ok and e < 700.0: G.toast.emit({"coal": "Your %s has run out of coal.", "full": "Your %s is full.", "rock": "Your %s has hit rock it can't break.", "cave": "Your %s has broken into a cavern.", "way": "Something is in the way of your %s.", "empty": "Your %s has taken the whole lode."}[String(m.stop)] % String(DigBuild.kind_of(String(m.k)).name).to_lower(), "hammer")
		_show(m, pp)
	Net.air_off()
func _show(m: Dictionary, pp: Vector2) -> void:
	var key := _key(m); var at := _at(m); var e := at.distance_to(pp); var n = nodes.get(key)
	if e > 520.0:
		if n != null: _forget(m)
		return
	if n == null:
		var s := Sprite2D.new(); s.centered = false; s.position = at + Vector2(0, 5); w.ents.add_child(s); s.texture = DigThings.thing_tex("dg_" + String(m.k)); s.offset = Vector2(-s.texture.get_width() / 2, -s.texture.get_height() + 5); var li = Lighting.spot(w.light_root, "candle", at + Vector2(0, -12), 0.8) if String(m.k) != "helper" else null; n = {"s": s, "l": li}; nodes[key] = n; w.town.things.append({"pos": at + Vector2(0, 6), "r": 32.0, "text": "", "cb": _use.bind(m), "poi": "mach:" + key, "m": m})
	var goes: bool = String(m.stop) == "" or String(m.k) == "helper"; var fr := int(t * 7.0) % 2 if goes else 0; var s2: Sprite2D = n.s; s2.position = s2.position.move_toward(at + Vector2(0, 5), 0.7) if s2.position.distance_to(at) < 40.0 else at + Vector2(0, 5)
	match String(m.k):
		"digger":
			var side: int = [0, 1, 0, 2][int(m.dir)]; s2.texture = DigThings.thing_tex("dg_digger", side * 2 + fr); s2.flip_h = int(m.dir) == 2; s2.offset.y = -s2.texture.get_height() + 5 - (fr if goes else 0)
			if goes and randf() < 0.05: w.puff(s2.position + Vector2(0, -30), 1, Color("8a8490"), 4.0, 0.9)
		"drill": s2.texture = DigThings.thing_tex("dg_drill", int(t * 6.0) % 4 if goes else 0)
		"helper": s2.texture = DigThings.thing_tex("dg_helper", int(t * 2.0) % 2)
	if n.l != null and is_instance_valid(n.l): n.l.position = s2.position + Vector2(0, -14)
	for th in w.town.things: if str(th.get("poi", "")) == "mach:" + key or th.get("m") == m: th["poi"] = "mach:" + key; th["pos"] = s2.position; th["text"] = _words(m)
func _words(m: Dictionary) -> String:
	var held := _held(m); var nm := String(DigBuild.kind_of(String(m.k)).name)
	if String(m.k) == "helper": return "Garden Helper"
	if held > 0 and (String(m.stop) != "" or held >= 6 or int(m.coal) >= 6): return "Empty the %s  (%d)" % [nm.to_lower(), held]
	if int(m.coal) < 20 and G.have("coal") > 0: return "Put coal in the %s  (%d)" % [nm.to_lower(), int(m.coal)]
	if String(m.stop) in ["rock", "cave", "way", "empty"]: return "%s  (%s)" % [nm, {"rock": "hit hard rock", "cave": "found a cavern", "way": "blocked", "empty": "nothing left here"}[String(m.stop)]]
	return "%s  (%d coal)" % [nm, int(m.coal)] if int(m.coal) > 0 else "%s  (needs coal)" % nm
func _use(m: Dictionary) -> void:
	if String(m.k) == "helper": Sfx.play("ui_click", 0.5); return
	var held := _held(m)
	if held > 0 and (String(m.stop) != "" or held >= 6 or int(m.coal) >= 6):
		_empty(m)
		if String(m.stop) == "full": m.stop = ""; m.t = clock()
	elif int(m.coal) < 20 and G.have("coal") > 0:
		var n := mini(20 - int(m.coal), G.have("coal"))
		if G.pay({"coal": n}, true):
			m.coal = int(m.coal) + n; Sfx.play("grab", 0.8)
			if String(m.stop) == "coal": m.stop = ""; m.t = clock()
	else: Sfx.play("ui_click", 0.4)
	if String(m.stop) == "cave" and _held(m) == 0 and int(m.coal) > 0: m.stop = ""; m.t = clock() + 1.0      # (once it has been seen to, it goes on through the cavern's far wall if there is one ahead)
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
	hide_all()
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
