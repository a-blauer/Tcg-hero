# --- somebody who plays the way a person does: goes in on a curve, strikes a few times, steps out, sees a blow coming a moment late, dodges it or doesn't
var tt := 0.0; var mt := 0.0; var mode := "in"; var target = null; var side := 1.0; var swings := 0; var need := 3; var dash_cd := 0.0; var walk := Vector2.ZERO; var was_state := -1; var seen_blow := {}; var hold_t := -1.0; var dead_n := 0; var was_live := {}; var ranged := false; var lazy := 0.15; var bot: BossBot = null; var pick_t := 0.0; var way := Vector2.ZERO; var charge_next := -1.0; var skills := []; var was_hp := 0.0; var spec_t := -1.0
func foes() -> Array: return w.creatures.filter(func(c): return is_instance_valid(c) and c.state != Creature.S_DEAD and (c.is_boss or c.aggro) and c.away_t <= 0.0)
func live_all() -> Array: return w.creatures.filter(func(c): return is_instance_valid(c) and c.state != Creature.S_DEAD and (c.is_boss or DB.species[c.inst.sp].get("enemy", false)))
func start_fight(rng := false) -> void:
	tt = 0.0; mt = 0.0; mode = "look"; target = null; side = 1.0; swings = 0; need = 3; dash_cd = 0.0; walk = Vector2.ZERO; seen_blow = {}; hold_t = -1.0; was_live = {}; ranged = rng; charge_next = -1.0; skills = []; was_hp = p.hp; spec_t = -1.0; way = Vector2.ZERO
func steer(v: Vector2) -> void:
	keys(Vector2.ZERO if v.length() < 0.2 else v.normalized() * 1.0)
func dash(v: Vector2) -> void: keys(v); Input.action_press("dash"); await phys(); await phys(); Input.action_release("dash"); dash_cd = 0.75; ev("dash")
func best_side(from: Vector2, d: Vector2) -> Vector2:
	var a := d.orthogonal() * side; var b := -a; var q: Vector2 = a if w.free_at(from + a * 46.0, 5.0) else b; return (q - d * 0.35).normalized()
func tick(dt: float) -> void:
	tt += dt; mt += dt; dash_cd -= dt; var fs := foes()
	for c in live_all(): was_live[c.get_instance_id()] = c
	for id in was_live.keys():
		var c = was_live[id]
		if not is_instance_valid(c) or c.state == Creature.S_DEAD: was_live.erase(id); ev("kill")
	if p.hp < was_hp - 0.5: ev("hurt %d of %d" % [int(p.hp), int(G.max_hp())])
	was_hp = p.hp
	if p.state != was_state:
		if p.state == Player.ATTACK: swings += 1
		was_state = p.state
	if target == null or not is_instance_valid(target) or target.state == Creature.S_DEAD:
		if target != null: target = null; mode = "look"; mt = 0.0
		if fs.is_empty(): steer(Vector2.ZERO); return
		if mt > 0.10 + lazy * 0.5:
			var n = fs[0]
			for c in fs: if c.position.distance_to(p.position) < n.position.distance_to(p.position): n = c
			target = n; mode = "in"; mt = 0.0; swings = 0; need = 3 + randi() % 2; side = -side
		else: return
	var v: Vector2 = target.position - p.position; var dist := v.length(); var dir := v / maxf(1.0, dist); var cur_a: float = p.auto_aim.angle() if p.auto_aim != Vector2.ZERO else dir.angle(); p.auto_aim = Vector2.from_angle(rotate_toward(cur_a, dir.angle(), 11.0 * dt))
	# a blow that is coming
	for c in fs:
		if c.state == Creature.S_WINDUP and c.tells() and c.since_cue() > lazy and c.since_cue() < 0.36 and c.position.distance_to(p.position) < c.radius + 44.0:
			var key := "%d:%d" % [c.get_instance_id(), int((tt - c.since_cue()) * 5.0)]
			if seen_blow.has(key) or seen_blow.has(c.get_instance_id()) and tt - float(seen_blow[c.get_instance_id()]) < 0.6: continue
			seen_blow[key] = 1; seen_blow[c.get_instance_id()] = tt
			if dash_cd <= 0.0 and randf() < 0.86 and hold_t < 0.0: await dash(best_side(p.position, (c.position - p.position).normalized())); mode = "out"; mt = 0.18; return
	for q in skills.duplicate():
		if tt >= float(q[0]): skills.erase(q); p.mana = maxf(p.mana, 60.0); p.skill_cd = {}; G.state.player.bar[0] = String(q[1]); p.try_skill(0); ev("skill " + String(q[1])); mode = "out"; mt = -0.15; return
	if hold_t >= 0.0:                                                 # a heavy blow, gathered while he closes in
		hold_t += dt; steer(dir * 0.9 if dist > 40.0 + target.radius and not ranged else Vector2.ZERO)
		if p.charge_t >= 1.0 and hold_t > float(p.wdef().charge.time) + 0.08 and (dist < 62.0 + target.radius or ranged or hold_t > 1.6): Input.action_release("attack"); p.held_on = false; hold_t = -1.0; ev("heavy"); mode = "out"; mt = -0.35; charge_next = -1.0
		return
	if charge_next >= 0.0 and tt >= charge_next and p.state == Player.MOVE: hold_t = 0.0; p.state = Player.CHARGE; p.charge_by = "hold"; p.charge_t = 0.0; Input.action_press("attack"); p.held_on = true; return
	var reach: float = 25.0 + target.radius
	match mode:
		"in":
			if ranged:
				if dist > 150.0: walk = dir.rotated(0.3 * side)
				elif dist < 74.0: walk = (-dir + dir.orthogonal() * side * 0.7).normalized()
				else: walk = dir.orthogonal() * side * (1.0 if fmod(tt, 1.3) < 0.8 else 0.0)
				if fmod(tt, 1.9) > 1.85: side = -side
				if dist < 190.0 and p.state == Player.MOVE and p.reload <= 0.0: p.buffered = 0.18; p.press_age = 0.0
			elif dist > reach: walk = dir.rotated(0.42 * side) if dist > reach + 40.0 else dir
			else:
				walk = Vector2.ZERO if dist < reach - 6.0 else dir
				if p.state == Player.MOVE and p.buffered <= 0.0: p.buffered = 0.16; p.press_age = 0.0
				if swings >= need: mode = "out"; mt = 0.0
		"out":
			walk = (dir.orthogonal() * side - dir * 0.55).normalized() if mt < 0.36 else Vector2.ZERO
			if mt > 0.46: mode = "in"; mt = 0.0; swings = 0; need = 2 + randi() % 3; side = -side
	steer(walk)
func play(secs: float) -> void:
	var t := 0.0
	while t < secs: await phys(); t += 1.0 / 60.0; await tick(1.0 / 60.0)
	steer(Vector2.ZERO); Input.action_release("attack"); p.auto_aim = Vector2.ZERO
# --- what he wears and holds
func gear(zone: String, set_i: int, weapon: String, lvl: int) -> void:
	G.state.player.level = lvl; G.state.player["equip"] = {}
	for sl in ["head", "body", "hands", "feet"]: G.state.player.equip[sl] = DB.zone_armor_id(zone, set_i, sl)
	G.state.player["zhand"] = ""; if not G.state.player.has("zw"): G.state.player["zw"] = []
	if not G.state.player.zw.has(weapon): G.state.player.zw.append(weapon)
	G.state.player.erase("stored"); G.take_zw(weapon); G.recalc(); p.refresh_weapon(); p.tools_out = false; p.hp = G.max_hp(); p.mana = G.max_mana(); p.arms.reset(); p.ammo = p.arms.full_ammo()
func cave(kind: String) -> Dictionary:
	var l: Array = d.gen.caves.filter(func(c): return String(c.kind) == kind); l.sort_custom(func(a, b): return (a.tiles as Array).size() > (b.tiles as Array).size()); return l[0] if not l.is_empty() else {}
func foe(id: String, lvl: int, q: Vector2) -> void:
	var c = w.spawn_creature(G.make_inst(id, lvl, 1.0), w._free_near(q)); if c != null: c.aggro = true; c.state = Creature.S_CHASE; c.cd = randf_range(0.5, 1.6)
func open_spot(c: Dictionary) -> Vector2:
	## The barest piece of floor in a cavern: room to fight, and to be seen. Something of the place stands round it, nothing in it.
	var best := Dig.p_of(Vector2i(c.at)); var bs := -1e9; var P := []
	for q in c.props: P.append(Dig.p_of(Vector2i(int(q[1]), int(q[2]))))
	for i in c.tiles:
		var t: Vector2i = i if i is Vector2i else Vector2i(int(i) % Dig.W, int(i) / Dig.W); var q := Dig.p_of(t); var near := 96.0; var wall := 0.0
		for o in P: var v: Vector2 = o - q; near = minf(near, Vector2(v.x / 1.3, v.y).length())
		for a in 10: for k in [40.0, 74.0]: var e: Vector2 = q + Vector2(cos(a * TAU / 10.0) * 1.5, sin(a * TAU / 10.0)) * k; var tt_ := Dig.t_of(e); wall += 1.0 if DigGen.inside(tt_.x, tt_.y) and d.rock_at(tt_) != DigGen.OPEN else 0.0
		var sc := near - wall * 7.0
		if sc > bs: bs = sc; best = q
	print("HARV spot ", bs); return best
var tough := 2.4                  # how many plain blows a common enemy here takes
const TAKES := {   # name: [layer, where, armor zone, its set, weapon, level, foe level, ranged, [what comes at him], charge at, abilities, how far off, blows each takes]
	"maul": [9, "cavern", "volcanic", 0, "volcanic:1", 30, 20, false, ["foe_cinder", "foe_cultist", "foe_cinder", "foe_cultist"], 0.35, [], 62.0, 1.6],
	"bow": [6, "cavern", "steppe", 0, "steppe:3", 26, 16, true, ["foe_dusthyena", "foe_marauder", "foe_dusthyena", "foe_dusthyena"], 1.5, [], 128.0, 2.0],
	"dagger": [5, "cavern", "fungal", 0, "fungal:2", 24, 14, false, ["foe_rotter", "foe_moldcrawler", "foe_rotter"], 1.5, [], 66.0, 5.0],
	"staff": [10, "cavern", "crystal", 0, "crystal:4", 33, 24, true, ["foe_cutter", "foe_ghoul", "foe_cutter", "foe_ghoul"], 1.4, [], 118.0, 2.0],
	"cannon": [7, "cavern", "desert", 0, "desert:3", 28, 18, true, ["foe_raider", "foe_raider", "foe_raider", "foe_raider", "foe_scarab"], 1.7, [], 116.0, 1.0],
	"axes": [1, "cavern", "forest", 0, "forest:5", 15, 7, true, ["foe_goblin", "foe_goblin", "foe_goblin_spear"], 1.3, [], 104.0, 1.8],
	"wand": [11, "cavern", "tundra", 0, "tundra:4", 35, 27, true, ["foe_rimestalker", "foe_rimestalker", "foe_troll"], 1.4, [], 116.0, 2.4],
	"sword": [8, "cavern", "barrens", 0, "barrens:0", 29, 19, false, ["foe_bonepicker", "foe_bonehound", "foe_bonepicker"], 1.3, [], 64.0, 3.0],
	"cross": [3, "cavern", "coast", 1, "coast:3", 20, 11, true, ["foe_deckhand", "foe_deckhand", "foe_snapper"], 1.4, [], 118.0, 1.0],
	"spin": [4, "cavern", "swamp", 1, "swamp:2", 22, 12, false, ["foe_lizard", "foe_leech", "foe_lizard", "foe_lizard"], -1.0, [[0.5, "whirl"], [2.2, "vines"]], 60.0, 2.4],
	"starfall": [2, "cavern", "autumn", 0, "autumn:4", 18, 9, true, ["foe_scarecrow", "foe_scarecrow", "foe_gourd", "foe_scarecrow", "foe_scarecrow"], -1.0, [[0.45, "starfall"], [2.6, "nova"]], 92.0, 1.6],
	"spark": [10, "cavern", "crystal", 1, "crystal:4", 33, 24, true, ["foe_cutter", "foe_ghoul", "foe_cutter", "foe_ghoul", "foe_cutter"], -1.0, [[0.45, "spark"], [2.4, "nova"]], 88.0, 1.6],
	"stampede": [0, "cavern", "meadow", 1, "meadow:0", 12, 6, false, ["foe_poacher", "foe_snarer", "foe_poacher", "foe_poacher", "foe_snarer"], -1.0, [[0.45, "stampede"], [2.8, "slam"]], 84.0, 2.0],
	"wolf": [6, "cavern", "steppe", 1, "steppe:0", 26, 16, false, ["foe_marauder", "foe_dusthyena", "foe_marauder"], -1.0, [[0.35, "wolf"], [2.0, "rush"]], 80.0, 3.0],
}
func run(k) -> void:
	setup(k); G.state.time = DB.DAY_LEN * 0.5; w.enter_shop(); d.go_down(); await wait(0.4); G.state.player["cls"] = ""; G.state.player["class"] = ""; main.cursor.self_modulate.a = 0.0; G.state.journal = DB.JOURNAL.size(); quiet(); G.state.player["skills"] = {}
	for id in DB.SKILLS: G.state.player.skills[id] = 3
	G.recalc()
	for nm in TAKES:
		if not want(nm): continue
		var q: Array = TAKES[nm]; d.turn_to(int(q[0])); d.arrive(); await wait(0.25); d.life.roam_t = 1e9; quiet(); if d.mark != null: d.mark.modulate.a = 0.0
		var c := cave(String(q[1])); if c.is_empty(): c = cave("camp")
		c["folk"] = []; gear(String(q[2]), int(q[3]), String(q[4]), int(q[5])); d.find(int(c.id)); put(open_spot(c)); w.cam.zoom = Vector2(2, 2); w.cam.reset_smoothing(); await wait(0.5)
		for cr in w.creatures.duplicate(): if is_instance_valid(cr): cr.queue_free()
		w.creatures.clear(); await wait(0.1); var i := 0; var n: int = (q[8] as Array).size()
		for f in q[8]:
			var a := (float(i) / maxf(1.0, n - 1) - 0.5) * 1.7 if i > 0 or n == 1 else -0.06; var at_: Vector2 = p.position + Vector2(cos(a), sin(a) * 0.72) * float(q[11]) * (1.0 + 0.16 * (i % 3)); foe(String(f), int(q[6]), at_)
			var cr = w.creatures[-1] if not w.creatures.is_empty() else null
			if cr != null: cr.max_hp = maxf(1.0, G.weapon_damage() * float(q[12]) * randf_range(0.92, 1.1)); cr.hp = cr.max_hp; cr.cd = 0.35 + 0.4 * i
			i += 1
		p.hp = G.max_hp(); start_fight(bool(q[7])); lazy = 0.12; charge_next = float(q[9]); skills = (q[10] as Array).duplicate(true); p.auto_aim = Vector2.RIGHT; bare(OS.get_environment("HUD") != "1")
		await wait(0.12); mark(nm, true); await play(float(OS.get_environment("SECS")) if OS.get_environment("SECS") != "" else 4.0); mark(nm, false); bare(false); quiet(); w.cam.zoom = Vector2.ONE
	if want("looks"):
		d.turn_to(int(OS.get_environment("LAYER")) if OS.get_environment("LAYER") != "" else 5); d.arrive(); await wait(0.25); d.life.roam_t = 1e9; bare(); if d.mark != null: d.mark.modulate.a = 0.0
		var c := cave("cavern"); c["folk"] = []; d.find(int(c.id)); put(open_spot(c)); w.cam.zoom = Vector2(4, 4); w.cam.reset_smoothing(); await wait(0.5)
		for cr in w.creatures.duplicate(): if is_instance_valid(cr): cr.queue_free()
		w.creatures.clear(); var L := [["forest", 0, "forest:1", Vector2(1, 0.5)], ["desert", 0, "desert:2", Vector2(-1, 0.5)], ["barrens", 0, "barrens:0", Vector2(1, 0.1)], ["fungal", 0, "fungal:4", Vector2(0, 1)], ["steppe", 0, "steppe:3", Vector2(-1, 0.4)], ["crystal", 0, "crystal:1", Vector2(1, 0.5)], ["tundra", 0, "tundra:0", Vector2(-1, 0.1)], ["volcanic", 0, "volcanic:1", Vector2(1, 0.4)]]
		mark("looks", true)
		for q in L:
			gear(String(q[0]), int(q[1]), String(q[2]), 30); p.auto_aim = (q[3] as Vector2).normalized(); p.state = Player.MOVE; FxSheet.play(w.fx_root, "gleam", p.position + Vector2(0, -14), "magic_gold"); w.puff(p.position, 6, Color("d8c8a0"), 14.0, 0.3); ev("look " + String(q[0])); await wait(0.10); p.buffered = 0.18; p.press_age = 0.0; await wait(0.40)
		mark("looks", false); w.cam.zoom = Vector2.ONE
	print("HARV done"); pk.get_tree().quit()
