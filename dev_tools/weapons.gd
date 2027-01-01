extends RefCounted
## 2.1.4: "Are the weapons balanced?" Each kind of weapon in a real fight: enemies that move, strike back and are thrown about, against a player of flesh and blood, who clicks as fast
## as he can, sees a blow coming R seconds late, misses one in four of them, and aims a little off. He charges an attack when a shield is up. The weapon bench (bench220) hits a post; this is a fight.
##   godot --headless --fixed-fps 60 --path . -- --peek --only=ext --file=$PWD/dev_tools/weapons.gd      (lines beginning with HARV)
## env: W_IDS=sword,dagger   W_STAGE=meadow,swamp,tundra (how far along the hero is)   W_RUNS=4   W_STATS=0 (a hero without stats; otherwise two points in three are in the weapon's own stat and the rest in Vitality)
## For one enemy and for three at once: seconds until they are down, how much of his health it cost, blows landed a second, and how many blows the enemies got off in ten seconds.
const R := 0.26
const DT := 1.0 / 60.0
var rng := RandomNumberGenerator.new()
func keys(v: Vector2) -> void:
	for q in [["move_right", v.x > 0.3], ["move_left", v.x < -0.3], ["move_down", v.y > 0.3], ["move_up", v.y < -0.3]]:
		if q[1]: Input.action_press(q[0])
		else: Input.action_release(q[0])
func fight(pk, w, p, at: Vector2, ids: Array, lv: int) -> Dictionary:
	for cc in w.creatures: if is_instance_valid(cc): cc.queue_free()
	w.creatures.clear(); w.quiet.clear()
	for n in w.ents.get_children(): if n is Projectile or n is HeroShot: n.queue_free()
	keys(Vector2.ZERO); p.position = at; p.iframes = 0.0; p.state = Player.MOVE; p.vel = Vector2.ZERO; p.combo = 0; p.reload = 0.0; p.arms.reset(); p.ammo = p.arms.full_ammo(); p.dash_charges = p.dash_max; p.hp = G.max_hp(); p.mana = G.max_mana(); var cs := []
	for i in ids.size():
		var ins := G.make_inst(ids[i], lv, 1.0); ins.v = 0; ins.mods = []; var c = w.spawn_creature(ins, at + Vector2.RIGHT.rotated((i - (ids.size() - 1) * 0.5) * 0.7) * 92.0); c.aggro = true; cs.append(c)
	var t := 0.0; var hurt := 0.0; var h0: int = p.hits_taken; var shown := {}; var due := []; var go := Vector2.ZERO; var go_t := 0.0; var off := 0.0; var off_t := 0.0; var blows := 0; var seen := {}; var landed := 0; var hp_was := {}
	var shoots: bool = p.arms.shoots(); var reach := 100.0 if shoots else float((p.wdef().combo as Array)[0][3])
	while t < 60.0:
		await pk.get_tree().physics_frame
		t += DT; w.spawn_t = 99999.0; hurt += maxf(0.0, G.max_hp() - p.hp); p.hp = G.max_hp(); p.mana = G.max_mana(); cs = cs.filter(func(c): return is_instance_valid(c) and c.state != Creature.S_DEAD)
		if cs.is_empty(): break
		for c in cs:
			if float(hp_was.get(c, c.hp)) > c.hp + 0.01: landed += 1
			hp_was[c] = c.hp; var id := int(c.tele.get("id", 0))
			if c.state == Creature.S_WINDUP and int(seen.get(c, -1)) != id: seen[c] = id; blows += 1
			if c.state == Creature.S_WINDUP and c.wind >= c.cue_at() and int(shown.get(c, -1)) != id:
				shown[c] = id; if rng.randf() < 0.75: due.append([t + R + rng.randf_range(-0.04, 0.06), c])
		for q in due.duplicate():
			if t < float(q[0]): continue
			due.erase(q); if not is_instance_valid(q[1]): continue
			var away: Vector2 = (p.position - q[1].position).normalized(); if away == Vector2.ZERO: away = Vector2.RIGHT
			var side := away.orthogonal() * (1.0 if (at - p.position).dot(away.orthogonal()) >= 0.0 else -1.0)
			if p.dash_charges > 0: p._try_dash((side + away * 0.3).normalized())
			else: go = side; go_t = 0.45
		cs.sort_custom(func(a, b): return a.position.distance_squared_to(p.position) < b.position.distance_squared_to(p.position)); var c0 = cs[0]; var to: Vector2 = c0.mid() - (p.position + Vector2(0, -11)); var dist: float = to.length() - float(c0.radius)
		off_t -= DT; if off_t <= 0.0: off_t = 0.35; off = rng.randf_range(-0.09, 0.09)
		p.auto_aim = to.normalized().rotated(off); go_t -= DT
		if go_t > 0.0: keys(go)
		elif shoots: keys(-to.normalized() if dist < 52.0 else (to.normalized() if dist > 120.0 else Vector2.ZERO))
		else: keys(to.normalized() if dist > reach - 12.0 else Vector2.ZERO)
		if p.position.distance_to(at) > 170.0:                             # a fight that wanders off is brought back, all of it (only the hero was, and whoever had backed away stood out of his reach for good)
			var back: Vector2 = at - p.position; p.position += back
			for c in cs: c.position += back
		var near: bool = dist < (150.0 if shoots else reach + 4.0) and go_t <= 0.0; var shut: bool = c0.habit != null and c0.habit.holds() and absf((c0.habit.guard as Vector2).angle_to(-to)) < 1.2
		if near and shut and not (p.state == Player.CHARGE and p.charge_t >= 1.0): Input.action_press("attack")      # its shield is up: a charged attack breaks it, as the game tells you
		else:
			Input.action_release("attack")
			if near and not shut: p.buffered = 0.18
	keys(Vector2.ZERO); Input.action_release("attack"); return {"t": t, "hurt": hurt / G.max_hp(), "hits": p.hits_taken - h0, "rate": landed / t, "blows": blows / t * 10.0, "left": cs.size()}
func run(pk):
	var w = pk.main.world; var p = w.player; G.state.time = DB.DAY_LEN * 0.42; w.spawn_t = 99999.0; w.leave(); pk.main.hud.visible = false; G.set_meta("all_week", true)
	w.arrive("meadow"); w.weather = "clear"; w.weather_t = 99999.0; await pk.wait(0.4); var K = load("res://tests/balance88.gd"); var fair = load("res://dev_tools/fair.gd").new()
	var at: Vector2 = fair.clear_spot(w, Vector2(640, w.zone_y0(w.order.find("meadow")) + 250) * 16.0); p.position = at; w._limits(); w._update_chunks(true); await pk.wait(0.4)
	pk.main.hud.process_mode = Node.PROCESS_MODE_DISABLED; w.town.process_mode = Node.PROCESS_MODE_DISABLED
	var ids: Array = Array(OS.get_environment("W_IDS").split(",", false)) if OS.get_environment("W_IDS") != "" else DB.WEAPON_ORDER; var runs := int(OS.get_environment("W_RUNS")) if OS.get_environment("W_RUNS") != "" else 4
	for st in (OS.get_environment("W_STAGE").split(",", false) if OS.get_environment("W_STAGE") != "" else PackedStringArray(["meadow", "swamp", "tundra"])):
		var pool: Array = DB.species.keys().filter(func(k): return String(k).begins_with("foe_") and String(DB.species[k].biome) == st and int(DB.species[k].get("rank", 1)) <= 2); pool.sort(); pool = pool.slice(0, 3); var lv := G.level_of(st)
		for id in ids:
			K.kit(st); var g := int(G.state.player.wbest.sword); var hone := int(G.state.player.wlv.sword); var pts := int(DB.STAT_START) + int(DB.STAT_POINTS) * (int(G.state.player.level) - 1); G.state.player["stats"] = {} if OS.get_environment("W_STATS") == "0" else {String(DB.WEAPON_STAT[id]): pts - pts / 3, "vigor": pts / 3}; pk.give220(id, g); G.state.player.wlv[id] = hone; G.recalc(); p.refresh_weapon(); var line := "HARV %-7s %-10s" % [st, id]
			for n in [1, 3]:
				var s := {"t": 0.0, "hurt": 0.0, "rate": 0.0, "blows": 0.0, "left": 0.0}; rng.seed = 11; seed(5)
				for r in runs * (3 if n == 1 else 1):
					var who := [pool[r % pool.size()]] if n == 1 else pool; var q: Dictionary = await fight(pk, w, p, at, who, lv); for k in s: s[k] += float(q[k])
				var m := float(runs * (3 if n == 1 else 1)); line += " | %s: %5.1f s, %4.0f%% health lost, %4.1f blows/s, %4.1f enemy blows in 10 s%s" % ["one  " if n == 1 else "three", s.t / m, 100.0 * s.hurt / m, s.rate / m, s.blows / m, "  LEFT %d" % int(s.left) if s.left > 0.0 else ""]
			print(line)
	pk.get_tree().quit()
