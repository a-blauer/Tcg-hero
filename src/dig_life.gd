class_name DigLife
extends Node2D
## What is in the caverns of the dig, once they have been found: their props, what can be opened or taken there, who lives in them, and how whoever is after
## you finds the way round a wall. Who and what there is comes from DigRooms; who has been beaten and what is gone is kept in G.state.dig.

var d: Dig; var w: World
var by_chunk := {}               # chunk -> [[cavern's id, prop, x, y]]
var nudge := {}                  # tile of the world -> [so many pixels aside, turned round]: a place somebody laid out by hand
var folk_t := 0.0; var gone := {}      # "cavern:number" of whoever has been beaten
var shafts := {}                 # cavern -> its shaft of light
var own: DigThings               # the lift, the hatch, whoever sits down here, gems and lodes
func setup(dig: Dig) -> void:
	d = dig; w = d.w; gone = Dig.st().gone; own = DigThings.new(); own.setup(self); add_child(own)
	for c in d.gen.caves:
		for p in c.props:
			var k := Vector2i((int(p[1]) + Dig.X0) >> 4, (int(p[2]) + Dig.Y0) >> 4); var i := Dig.world_i(int(p[1]), int(p[2]))
			if not by_chunk.has(k): by_chunk[k] = []
			by_chunk[k].append([int(c.id), String(p[0]), int(p[1]), int(p[2])] + ([p[3]] if (p as Array).size() > 3 else [])); w.once[i] = true
			if c.has("nudge") and (c.nudge as Dictionary).has(Vector2i(int(p[1]), int(p[2]))): nudge[i] = c.nudge[Vector2i(int(p[1]), int(p[2]))]
	for c in d.gen.caves: if c.known: _tell(c)

# ------------------------------------------------------------------ props
func props_in(k: Vector2i) -> Array:
	var out := []
	for q in by_chunk.get(k, []): if d.known[int(q[0])] == 1: _one(out, q)
	out.append_array(d.build.props_in(k)); return out
func _one(out: Array, q: Array) -> void:
	var i := Dig.world_i(int(q[2]), int(q[3])); var m: Dictionary = DB.props[q[1]]
	if (Dig.st().get("cut", {}) as Dictionary).has(str(i)): return
	var p := {"id": String(q[1]), "tx": int(q[2]) + Dig.X0, "ty": int(q[3]) + Dig.Y0, "hp": int(m.hp), "alive": true, "node": null}; out.append(p)
	if m.has("chips"):
		var left: Array = (Dig.st().get("chips", {}) as Dictionary).get(str(i), [])
		if left.size() == 2: p.hp = clampi(int(left[1]), 1, int(m.hp))
	if int(m.solid) == 1:
		var f: Array = m.foot if m.get("foot") is Array else [1, 1]
		for y in int(f[1]):
			for x in int(f[0]): w.solid[i - int(f[0]) / 2 + x - y * World.N] |= 2
	if q.size() > 4: for y in int(q[4][1]): for x in int(q[4][0]): w.solid[i - int(q[4][0]) / 2 + x - y * World.N] |= 2      # 2.4.0: (a great piece that keeps its own ground: DigSites)
	if m.harvest != null:
		w.prop_at[i] = p
		for o in World.across(m): w.prop_at[i + int(o)] = p; w.solid[i + int(o)] |= 2 if int(m.solid) == 1 else 0

func found(c: Dictionary) -> void:
	## A cavern has just been broken into: what stands in it stands there now.
	for k in by_chunk:
		if not w.chunk_props.has(k): continue
		var more := []
		for q in by_chunk[k]: if int(q[0]) == int(c.id): _one(more, q)
		for p in more:
			(w.chunk_props[k] as Array).append(p)
			if w.chunks.has(k) and w.chunks[k].sprite != null: w._spawn_prop(k, p); d.dress(p)
	_tell(c); folk_t = 0.0
func _tell(c: Dictionary) -> void:
	## What can be used in it goes among the places of the dig (World._poi_tick brings it as you come near).
	for n in (c.things as Array).size():
		var t: Dictionary = c.things[n]
		if String(t.kind) == "none": continue                            # 2.4.0: (it made room for a town or a fort: DigSites)
		var id := Dig.pid("dig", "%d:%d" % [int(c.id), n]); var p := {"id": id, "kind": String(t.kind), "tx": int(t.x) + Dig.X0, "ty": int(t.y) + Dig.Y0, "biome": d.zone.biome, "dig": true, "rank": int(t.get("rank", 1)), "cave": int(c.id)}
		match String(t.kind):
			"trap", "roller", "sgate":
				if not d.zone.pois.any(func(o): return str(o.id) == id): _tell_site(p, t)
				continue
			"war": p.kind = "chest"; p["look"] = "chest_war"; p["lock"] = Dig.pid("camp", str(int(c.id))); p["lock_say"] = "It's locked. Beat everyone in this camp first."; w.solid[Dig.world_i(int(t.x), int(t.y))] |= 2
			"statue": p["boon"] = ["hp", "atk", "mana", "crit"][int(c.id) % 4]
			"card":
				if not Dig.st().took.has(id): _lay_card(p)
				continue
			"chest" when t.has("after"): p["look"] = "chest_war"; p["lock"] = BossBook.tag_of(String(t.after)); p["lock_say"] = "It's locked. %s has the key." % String(BossBook.ALL[t.after].name); w.solid[Dig.world_i(int(t.x), int(t.y))] |= 2
			"chest" when t.has("keeper"): p["look"] = "chest_war"; p["lock"] = DigSites.key(int(t.site), String(t.keeper)); p["lock_say"] = "It's locked. %s has the key." % DigSites.keeper(d, int(t.site), String(t.keeper)); p["few"] = true; w.solid[Dig.world_i(int(t.x), int(t.y))] |= 2
			"chest" when t.has("few"): p["few"] = true
			"chest" when t.has("cursed"): if t.cursed: p["cursed"] = true
			"lift", "hatch", "gem", "player", "trader", "miner", "deeplode", "note": own.add(p, t); continue
			"gate":
				p.kind = "kgate"; p["reach"] = 420.0
				if G.state.poi.has(Dig.gate_key()): continue
				for o in [-1, 0, 1]: w.solid[Dig.world_i(int(t.x) + o, int(t.y))] |= 3
		if not d.zone.pois.any(func(o): return str(o.id) == id): d.zone.pois.append(p)
	if c.has("shaft") and not shafts.has(int(c.id)):
		var s := DigShaft.new(); s.position = Dig.p_of(Vector2i(c.at)); s.k = float(c.shaft); add_child(s); shafts[int(c.id)] = s
	if c.has("glow") and not shafts.has(int(c.id)): var g := DigShaft.new(); g.position = Dig.p_of(Vector2i(c.at)); g.k = float(c.glow); g.own = GLOW.get(d.gen.z, Color(0.8, 0.8, 1.0)); add_child(g); shafts[int(c.id)] = g
	if c.has("scene"): own.scene(c)
func _tell_site(p: Dictionary, t: Dictionary) -> void:
	## 2.4.0: what is dangerous in a fort, and its gates (World._poi_spawn sets them down; they are the old dungeons').
	var hurt: float = 7.0 + 4.0 * d.level_at(Dig.p_of(Vector2i(int(t.x), int(t.y))))
	match String(t.kind):
		"trap": p.merge({"kind": "trap", "dmg": hurt, "phase": float(t.phase)}, true)
		"roller": p.merge({"kind": "roller", "dmg": hurt * 1.6, "rest": float(t.rest), "path": (t.path as Array).map(func(q): return {"x": int(q.x) + Dig.X0, "y": int(q.y) + Dig.Y0})}, true)
		"sgate":
			var need := DigSites.gate_need(int(t.site), int(t.gate)); var tiles := []; var wide := int(t.wide)
			if G.state.poi.has(need): return
			for x in wide: var e := Vector2i(int(t.x) - wide / 2 + x, int(t.y)); tiles.append({"x": e.x + Dig.X0, "y": e.y + Dig.Y0}); w.solid[Dig.world_i(e.x, e.y)] |= 3; bars[e] = true
			p.merge({"kind": "dgate", "tiles": tiles, "shut": true, "need": need, "look": String(t.look), "why": DigSites.gate_why(d, int(t.site), int(t.gate)), "opened": "A gate opens."}, true)
	d.zone.pois.append(p)
const GLOW := {"coast": Color(0.45, 0.85, 1.0), "swamp": Color(0.72, 0.95, 0.55), "fungal": Color(0.42, 1.0, 0.86), "steppe": Color(1.0, 0.88, 0.6), "desert": Color(1.0, 0.86, 0.55), "barrens": Color(1.0, 0.72, 0.62), "volcanic": Color(1.0, 0.56, 0.32), "crystal": Color(0.78, 0.66, 1.0), "tundra": Color(0.66, 0.86, 1.0)}      # the light of what grows there, where no daylight comes down
func _none() -> void: pass
var cards_down := {}             # damaged cards lying about: id -> its pickup
func _lay_card(p: Dictionary) -> void: if Dig.few(String(p.id)): d.loose[String(p.id)] = Vector2(int(p.tx) * 16 + 8, int(p.ty) * 16 + 10)

# ------------------------------------------------------------------ who lives here
func tick(dt: float) -> void:
	## (Playing together, whoever runs the layer brings what lives in it, for everybody who is down here: Dig.crew.)
	folk_t -= dt; flow_t += dt; var run := Net.mine()
	if folk_t <= 0.0:
		folk_t = 0.4
		if run: _folk(); _cards()
		_bosses(run); own.near()
	roam_t -= dt; _over(dt)
	if roam_t <= 0.0:
		var all := d.crew(); var pp: Vector2 = all[randi() % all.size()]; var lv: int = clampi(out_at(pp), 1, 3); roam_t = randf_range(28.0, 42.0) * [2.4, 1.6, 1.0][lv - 1] / all.size()      # near home you are mostly left in peace; the farther out, the less
		if run: _wander(pp)
var roam_t := 60.0
static func out_at(p: Vector2) -> int: var t := Dig.t_of(p); return clampi(1 + int((DigGen.far(t.x, t.y) - 26.0) / 36.0), 1, 4)      # how far out it is: 1 near the landing, 4 by the edge
const ROAMS := ["cave_bat", "cave_bat", "cave_bat", "gloom_slime", "gloom_slime", "blind_newt", "ore_crawler"]
func _wander(pp: Vector2) -> void:
	## Now and then something comes along the dark tunnels: one or two at most, never close to the basement, near a light or over a floor you have laid. They have next to nothing on them.
	var c := Dig.t_of(pp)
	if (Vector2(c) - Vector2(DigGen.MID)).length() < 22.0 or w.boss != null and is_instance_valid(w.boss): return
	if w.creatures.filter(func(q): return is_instance_valid(q) and q.inst.has("roams")).size() >= mini(3, out_at(pp)) or Dig.lv >= DigThemes.LAST: return
	var who: Array = ROAMS if Dig.lv == 0 else (d.th.crawl as Array) + (d.th.crawl as Array) + [d.th.foes[4]]
	for k in 16:
		var t := c + Vector2i((Vector2.from_angle(randf() * TAU) * randf_range(22.0, 30.0)).round())
		if not DigGen.inside(t.x, t.y) or not _passes(t.x, t.y) or (Vector2(t) - Vector2(DigGen.MID)).length() < 18.0 or int(d.gen.cav[t.y * Dig.W + t.x]) == 2 or int(d.gen.floor_[t.y * Dig.W + t.x]) in [DigGen.F_PLANK, DigGen.F_SLAB] or d.build.lit(t): continue
		var inst := G.make_inst(String(who[randi() % who.size()]), d.level_at(Dig.p_of(t)), 1.0); inst.v = 0; inst.mods = []; inst["roams"] = 1
		var o = w.spawn_creature(inst, Dig.p_of(t)); o.home = pp; o.roam = 70.0; return
func _folk() -> void:
	var all := d.crew(); var home := {}
	if Net.on: for o in w.creatures: if is_instance_valid(o) and o.state != Creature.S_DEAD and String(o.inst.get("dig", "")) != "": home[String(o.inst.dig)] = o      # (brought by whoever ran the layer before)
	for c in d.gen.caves:
		if not c.known or (c.folk as Array).is_empty() or (String(c.kind) == "miner" and DigRescue.over(DigRescue.name_of(c))): continue
		var far := 620.0 + maxf(c.r.x, c.r.y) * 16.0; var mid := Dig.p_of(Vector2i(c.at))
		if not all.any(func(p): return mid.distance_to(p) <= far): continue
		for n in (c.folk as Array).size():
			var f: Dictionary = c.folk[n]; var id := "%d:%d" % [int(c.id), n]
			if f.has("no") or gone.has(id) or (f.get("out") != null and is_instance_valid(f.out)): continue
			if home.has(id): f["out"] = home[id]; continue
			var at := Dig.p_of(Vector2i(int(f.x), int(f.y)))
			if not all.any(func(p): return at.distance_to(p) <= 460.0): continue
			var inst := G.make_inst(String(f.sp), d.level_at(at) + int(f.up) * 0 + int(f.get("lv", 0)), 1.0); inst.v = 0; inst.mods = (f.mods as Array).duplicate() if f.has("mods") else (["elder"] if f.get("chief", false) and int(f.get("camp", 1)) >= 2 else []); if f.has("title"): inst["title"] = String(f.title); inst["leader"] = 1
			inst["party"] = 900000 + int(f.get("pack", int(c.id) * 10)); inst["dig"] = id; if f.has("art"): inst["art"] = String(f.art)
			var o = w.spawn_creature(inst, w._free_near(at) if not w.free_at(at, 6.0) else at); o.home = at; o.roam = 26.0 if f.has("camp") else 34.0; o.resident = true; f["out"] = o
			if f.has("site"): DigSites.ready(self, c, f, o)
func fell(c) -> void:
	## Somebody from one of the caverns has been beaten: for good.
	var id := String(c.inst.get("dig", ""))
	if id == "": return
	gone[id] = 1; var cave: Dictionary = d.gen.caves[int(id.get_slice(":", 0)) - 1]
	if cave.has("site"): DigSites.fell(d, cave, int(id.get_slice(":", 1)))
	if String(cave.kind) == "camp" and not G.state.poi.has(Dig.pid("camp", str(int(cave.id)))):
		for n in (cave.folk as Array).size(): if not gone.has("%d:%d" % [int(cave.id), n]) and not cave.folk[n].has("no"): return
		G.state.poi[Dig.pid("camp", str(int(cave.id)))] = int(G.state.day); G.state.stats["sites"] = int(G.state.stats.get("sites", 0)) + 1; G.flag("camp"); Sfx.play("ratchet", 0.8); G.tip("warchest", "That was the last of them. Their chest is unlocked now.")
		for p in d.zone.pois: if str(p.get("lock", "")) == Dig.pid("camp", str(int(cave.id))): w._poi_free(p.id)
func essence_of(c) -> Array:
	## What somebody down here has on them: [how many, how rare]. The ground is full of Common and Uncommon essence, so what is worth a fight is the rarer kind.
	var id := String(c.inst.get("dig", "")); var f := {}
	if id != "": f = d.gen.caves[int(id.get_slice(":", 0)) - 1].folk[int(id.get_slice(":", 1))]
	if f.get("chief", false): return [1, 4 if randf() < (0.5 if int(f.camp) >= 3 else 0.0) + 0.05 * Dig.lv else 3]
	if f.has("camp"): return [1 if randf() < 0.10 else 0, 2]
	if String(c.inst.sp) in ["foe_mauler", "tunnel_worm", String(d.th.foes[3]) if not (d.th.foes as Array).is_empty() else "", String(d.th.worm)]: return [1 if randf() < 0.5 else 0, 2]
	return [1 if randf() < 0.05 else 0, 1]
func _cards() -> void:
	var all := d.crew(); var lying := {}
	if Net.on: for p in get_tree().get_nodes_in_group("net_pick"): if p.inst.has("dig") and not p.is_queued_for_deletion(): lying[String(p.inst.dig)] = true
	for id in d.loose.keys():
		var at: Vector2 = d.loose[id]
		if (cards_down.has(id) and is_instance_valid(cards_down[id])) or lying.has(id) or not all.any(func(p): return at.distance_to(p) <= 420.0): continue
		var k := Pickup.new(); k.world = w; k.item = "old_card"; k.inst = {"dig": id}; k.position = at; w.ents.add_child(k); k.vel = Vector2.ZERO; cards_down[id] = k
func picked_essence() -> void: G.note("ess"); G.state.stats["dug_ess"] = int(G.state.stats.get("dug_ess", 0)) + 1; G.flag("dig")
func took(id: String) -> void: d.loose.erase(id); Dig.st().took[id] = 1
func match_took() -> void:
	## Playing together: what a friend took is gone here too.
	for id in d.loose.keys():
		if not Dig.st().took.has(id): continue
		d.loose.erase(id); if cards_down.has(id): if is_instance_valid(cards_down[id]): cards_down[id].queue_free(); cards_down.erase(id)
	for q in own.list:
		if not Dig.st().took.has(q.id): continue
		if q.kind == "gem" and not (q.nodes as Array).is_empty(): w.puff(q.pos, 8, Color("c8f0d8"), 12.0, 0.5); own._hide(q)
		if q.kind == "gem": w.solid[Dig.world_i(q.tile.x, q.tile.y)] &= ~2
		elif q.kind == "miner" and not (q.nodes as Array).is_empty(): own.again.call_deferred(String(q.id))

# ------------------------------------------------------------------ finding the way
## Whoever is after you and cannot see you walks the way you would have to: FAR tiles out from you, how many steps each tile is.
const FAR := 26
const SIDE := FAR * 2 + 1
var flow := PackedInt32Array(); var flow_at := Vector2i(-999, -999); var flow_t := 0.0      # the way to whoever is asked about just now, and a clock
var ways := {}                   # who is hunted -> [where they stood, when this was worked out, the way to them]
var bars := {}                  # 2.4.0: the tiles of the gates that are still shut: nobody behind one sees you, or is after you, before it opens
func sees(a: Vector2, b: Vector2) -> bool:
	## Whether there is nothing but open ground between two points.
	var v := b - a; var n := int(v.length() / 7.0) + 1
	for k in range(1, n):
		var q := Dig.t_of(a + v * (float(k) / n)); if d.standing(q.x, q.y) or bars.has(q): return false
	return true
func _passes(x: int, y: int) -> bool: return not d.standing(x, y) and (w.solid[Dig.world_i(x, y)] & 3) == 0
func _flow(of) -> void:
	var c := Dig.t_of(of.position); var id: int = of.get_instance_id(); var was: Array = ways.get(id, [])
	if not was.is_empty() and c == was[0] and flow_t - float(was[1]) < 0.5: flow_at = was[0]; flow = was[2]; return
	if ways.size() > 6: ways.clear()
	flow_at = c; flow = PackedInt32Array(); flow.resize(SIDE * SIDE); flow.fill(9999); var q := PackedInt32Array([FAR * SIDE + FAR]); flow[FAR * SIDE + FAR] = 0; var h := 0
	while h < q.size():
		var i := q[h]; h += 1; var x := i % SIDE; var y := i / SIDE; var s := flow[i] + 1
		for o in 4:
			var nx: int = x + [1, -1, 0, 0][o]; var ny: int = y + [0, 0, 1, -1][o]
			if nx < 0 or ny < 0 or nx >= SIDE or ny >= SIDE: continue
			var j := ny * SIDE + nx
			if flow[j] <= s or not _passes(c.x + nx - FAR, c.y + ny - FAR): continue
			flow[j] = s; q.append(j)
	ways[id] = [c, flow_t, flow]
func way(c) -> Vector2:
	## Which way it has to go from where it is, or nothing if there is no way to whoever it is after.
	_flow(c.whom()); var t := Dig.t_of(c.position) - flow_at + Vector2i(FAR, FAR); var aim := Vector2.ZERO
	for hop in 5:
		var best := Vector2i(-1, -1); var bs: int = flow[t.y * SIDE + t.x] if t.x >= 0 and t.y >= 0 and t.x < SIDE and t.y < SIDE else 9999
		for o in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1), Vector2i(1, 1), Vector2i(-1, 1), Vector2i(1, -1), Vector2i(-1, -1)]:
			var n: Vector2i = t + o
			if n.x < 0 or n.y < 0 or n.x >= SIDE or n.y >= SIDE: continue
			var s := flow[n.y * SIDE + n.x]
			if s >= 9999 or (o.x != 0 and o.y != 0 and (flow[t.y * SIDE + n.x] >= 9999 or flow[n.y * SIDE + t.x] >= 9999)): continue
			if s < bs: bs = s; best = n
		if best.x < 0: break
		var at := Dig.p_of(best - Vector2i(FAR, FAR) + flow_at)
		if hop > 0 and not _room_to(c.position, at, c.radius * 0.6): break
		aim = at; t = best
	return (aim - c.position).normalized() if aim != Vector2.ZERO else Vector2.ZERO
func round_(a: Vector2, b: Vector2) -> Array:
	## 2.4.0: the way from one point to another round whatever stands in between, from corner to corner, or nothing if there is none near enough (a patrol, or somebody going home after a chase).
	var ta := Dig.t_of(a); var tb := Dig.t_of(b); var box := Rect2i(ta, Vector2i.ONE).merge(Rect2i(tb, Vector2i.ONE)).grow(12)
	if box.size.x * box.size.y > 6400: return []
	var grid := AStarGrid2D.new(); grid.region = box; grid.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES; grid.update()
	for y in range(box.position.y, box.end.y):
		for x in range(box.position.x, box.end.x): if not _passes(x, y): grid.set_point_solid(Vector2i(x, y))
	grid.set_point_solid(ta, false); grid.set_point_solid(tb, false)
	var ids: Array = grid.get_id_path(ta, tb); var out := []; var at := a; var k := 0
	while k < ids.size() - 1:
		var far_ := k + 1
		for j in range(mini(ids.size() - 1, k + 16), k + 1, -1):
			if _room_to(at, Dig.p_of(ids[j]), 5.0): far_ = j; break
		at = Dig.p_of(ids[far_]); out.append(at); k = far_
	return out
func _room_to(a: Vector2, b: Vector2, r_: float) -> bool:
	var v := b - a; var n := int(v.length() / 6.0) + 1
	for k in range(1, n + 1): if not w.free_at(a + v * (float(k) / n), r_): return false
	return true

func clear() -> void:
	## Going up: whoever is below is let go of (World._clear_live frees the creatures).
	for id in cards_down: if is_instance_valid(cards_down[id]): cards_down[id].queue_free()
	cards_down.clear(); own.clear()

# ------------------------------------------------------------------ the lord's gate, and the three bosses of a layer
## The lord's chamber is shut. The key is in the first camp's chest you open.
func lord() -> String: return "%s_3" % d.gen.z
func lord_name() -> String: return String(BossBook.ALL[lord()].name) if Dig.lv < DigThemes.LAST else "The Keeper"
func gate_text() -> String: return "Unlock the gate" if Dig.st().has("key") else "Locked. The key is in a big enemy chest"
func use_gate(p: Dictionary) -> void:
	if not Dig.st().has("key"): G.toast.emit("It's locked. Clear an enemy camp, town or fort. The key is in the big chest there.", "lock"); Sfx.play("error"); return
	G.state.poi[Dig.gate_key()] = int(G.state.day); Sfx.play("ratchet", 1.0); Sfx.play("cave_in", 0.6); w.shake = maxf(w.shake, 3.0)
	for o in [-1, 0, 1]: w.solid[int(p.ty) * World.N + int(p.tx) + o] &= ~3
	w._poi_free(p.id); d.zone.pois = d.zone.pois.filter(func(q): return str(q.id) != str(p.id)); d.find(2)
var end_t := -1.0
func _over(dt: float) -> void:
	## A while after a layer's lord is beaten for the first time: where the lift goes now, or what it still takes.
	if end_t < 0.0:
		if Dig.lv < DigThemes.LAST and Plans.beaten(lord()) and not Dig.st().has("told") and not G.has_meta("bot"):
			if int(G.state.get("lift", 0)) > Dig.lv: Dig.st()["told"] = 1      # 2.0.0: a shop from before the land went under it: its lift has gone past here since the first day
			else: end_t = 7.0
		return
	if w.hud.window != null or w.hud.paused: return
	end_t -= dt
	if end_t > 0.0: return
	end_t = -1.0; Dig.st()["told"] = 1; var n := Dig.lv + 1; var why := DigLift.why_not(n); var to := DigThemes.in_text(n)
	if why.is_empty(): G.tip("way%d" % n, "The lift goes down to %s now." % to if n < DigThemes.LAST else "All twelve lords are beaten. The lift goes all the way to the bottom now.")
	elif why[0] == "tool": var z := DigThemes.zone(int(why[1])); G.tip("way%d" % n, "To go on to %s you need the %s. %s plays for %s at the Gilded Hand." % [to, Travel.name_of(z), ToolDuel.who(z), "them" if Travel.plural(z) else "it"])
	w.hud.tip_now()
const RINGS := {1: Vector2(150, 104), 2: Vector2(190, 130), 3: Vector2(262, 186)}      # half the width and height of the ground each fights on, in pixels
func boss_of(c: Dictionary) -> String: return "meadow_3" if String(c.kind) == "king" and Dig.lv == 0 else String(c.get("boss", ""))
func _bosses(run: bool) -> void:
	## Each is at home while you are on its ground, unless you have beaten it in the last three days.
	if w.boss != null and is_instance_valid(w.boss): return
	var all := d.crew()
	for c in d.gen.caves:
		if not String(c.kind) in ["king", "chief", "lair"] or d.known[int(c.id)] == 0: continue
		var most := 0.86 if String(c.kind) == "king" else 0.80
		if not all.any(func(p): return ((Vector2(Dig.t_of(p)) - (c.at as Vector2)) / (c.r as Vector2)).length() <= most): continue
		if not run:                                                     # (another game brings it; how large its ground is, each has to know)
			var r0: Vector2 = Vector2(262, 186) if Dig.lv >= DigThemes.LAST else RINGS.get(int(boss_of(c).get_slice("_", 1)), Vector2(190, 130)); d.zone["boss_rx"] = r0.x; d.zone["boss_ry"] = r0.y; return
		if Dig.lv >= DigThemes.LAST:                                    # what is at the bottom of it all
			if G.state.get("ended", false): return
			d.zone["boss_rx"] = 262.0; d.zone["boss_ry"] = 186.0; w.spawn_boss("boss_final", DigThemes.level(Dig.lv), Dig.p_of(Vector2i(c.at)) + Vector2(0, -30), "vault"); return
		var id := boss_of(c); var tag := BossBook.tag_of(id)
		if id == "" or w.poi_day(tag) + 3 > int(G.state.day): return
		var r: Vector2 = RINGS[int(id.get_slice("_", 1))]; d.zone["boss_rx"] = r.x; d.zone["boss_ry"] = r.y
		var o = w.spawn_boss(BossBook.species(id), 3 if id == "meadow_3" else G.level_of(d.gen.z) + (2 if id.ends_with("_3") else 1), Dig.p_of(Vector2i(c.at)) + Vector2(0, -30), tag); if o != null and not id.ends_with("_3"): o.inst["title"] = String(BossBook.ALL[id].name)
		return

# ------------------------------------------------------------------ what a chest holds
const CARD_IN := [0.0, 0.12, 0.25, 0.7, 0.85, 1.0]      # the chance of a damaged card in a chest, by its rank (2.3.0: one in three or so; 2.4.0: with what lies about and in the rock, 30 to 50 in a layer)
const CARD_IN_FEW := [0.0, 0.0, 0.05, 0.1, 0.25, 0.5]   # and in the chests of a town or a fort, of which there are many
func open_chest(p: Dictionary, pos: Vector2) -> void:
	## rank 1 a small one lying about, 2 one that somebody guards, 3 and up the camps' own. Its rarest essence comes from here and from whoever is hardest to beat.
	var k := int(p.get("rank", 1)); var lv := d.level_at(pos); var z: String = d.gen.z if Dig.lv < DigThemes.LAST else "tundra"
	if p.get("cursed", false): _curse(pos, k)
	var drop := func(id: String, n: int, inst := {}): for q in n: w.drop_item(id, pos + Vector2(randf_range(-12, 12), randf_range(-3, 5)), inst.duplicate(), true)
	var few: bool = p.get("few", false)                                # 2.4.0: one of the many in a town or a fort: less gold in it, and hardly ever a damaged card
	drop.call("gold", 1, {"n": int((12 + 8 * lv) * k * randf_range(0.8, 1.3) * (0.45 if few else 1.0))}); var card: bool = randf() < float((CARD_IN_FEW if few else CARD_IN)[mini(k, 5)]); drop.call("old_card", int(card))
	var find: Array = ["ingot", "paper", "potion", "coal", "ore", "ink_c", "ink_m", "ink_y", "ink_k", "gel"] if Dig.lv == 0 else (["paper", "potion", "ink_c", "ink_m", "ink_y", "ink_k", "ingot" if Dig.lv < 4 else ("steel" if Dig.lv < 8 else "mithril")] + (DigThemes.STUFF[d.gen.z] as Array).map(func(q): return DigGen.ITEM_OF.get(int(q[0]), "potion")).filter(func(q): return q != "ore"))
	for q in 1 + k + int(not card): drop.call(String(find[randi() % find.size()]), randi_range(1, 2))
	if randf() < [0.0, 0.10, 0.35, 1.0, 1.0, 1.0][mini(k, 5)]: drop.call("essence", 1 + int(k >= 4), {"b": G.ESS, "g": 3})
	else: drop.call("essence", 1, {"b": G.ESS, "g": 2})
	if k >= 4 and randf() < 0.45 + 0.02 * Dig.lv: drop.call("essence", 1, {"b": G.ESS, "g": 4})
	if k >= 5 and randf() < 0.10 + 0.02 * Dig.lv: drop.call("essence", 1, {"b": G.ESS, "g": 5})
	if k >= 3: drop.call("potion", 1)
	if p.has("lock") and (String(p.lock).begins_with("camp") or String(p.lock).begins_with("site")) and not Dig.st().has("key") and not G.state.poi.has(Dig.gate_key()): Dig.st()["key"] = 1; w.hud.find_thing("old_key", "An old brass key", "It opens the gate of %s." % lord_name().replace("The ", "the ")); G.flag("key")
	var gid := G.roll_gear(z, "boss" if k >= 3 else ("cache" if k == 2 else "chest"))
	while few and k >= 5 and gid == "" and G.gear_luck > 0.0: gid = G.roll_gear(z, "boss")      # (the chest of whoever leads a town or a fort always has a piece of this layer's gear in it)
	if gid != "": w.drop_item("gear", pos + Vector2(randf_range(-8, 8), 4), {"id": gid})
func _curse(pos: Vector2, k: int) -> void:
	## Whoever was waiting for the lid to lift.
	var n := 2 + mini(3, k) - int(out_at(pos) == 1); var party := 910000 + randi() % 80000; w.shake = maxf(w.shake, 3.0); Sfx.play("horn", 0.7); G.toast.emit("The chest was a trap!", "paw")
	for i in n:
		for t in 24:
			var at := pos + Vector2.from_angle(randf() * TAU) * randf_range(44.0, 84.0); var q := Dig.t_of(at)
			if d.standing(q.x, q.y) or not w.free_at(at, 8.0): continue
			var inst := G.make_inst(String((d.th.foes as Array)[[0, 1, 0, 4, 3][i % 5]]), d.level_at(pos), 1.0); inst.v = 0; inst.mods = []; inst["party"] = party; inst["roams"] = 1; inst["rush"] = true
			var c = w.spawn_creature(inst, at); if c != null: c.aggro = true; c.state = Creature.S_CHASE; c.cd = 0.9
			w.fx("dust", 4, at, 0, Color.WHITE, 16.0, 1.4); break
