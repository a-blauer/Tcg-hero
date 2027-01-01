# --- somebody fighting a boss: watches what is marked a moment late, walks or dashes out of it, comes in from the side, strikes a few times, steps off again
var B = null; var goal := Vector2.ZERO; var goal_t := 0.0; var combo_n := 0; var most := 3; var think := 0; var dir_ := Vector2.ZERO; var off_t := 0.0; var sidex := 1.0; var ang := 0.6; var far_ := false
func peril(at_: Vector2, ahead: float) -> float:
	var all: Array = B.extra; B.extra = all.filter(func(e): return tt - float(e.get_or_add("seen_t", tt)) > 0.17); bot.c = B; var o: float = bot.danger(at_, ahead); B.extra = all
	if B.away_t <= 0.0 and at_.distance_to(B.position + Vector2(0, -6)) < B.radius + 9.0: o += 1.6
	if at_.y < B.position.y + 5.0 and absf(at_.x - B.position.x) < B.radius + 14.0: o += 2.2      # (not behind it, where nobody sees him)
	return o
func seen() -> bool:
	## Whether everybody sees who strikes: not behind it, and from afar well clear of it, with the whole of it in the picture.
	if far_: return B.away_t <= 0.0 and absf(p.position.x - B.position.x) > B.radius + 62.0 and B.position.y - p.position.y < 26.0 and B.position.y - p.position.y > -60.0
	return B.away_t <= 0.0 and (p.position.y > B.position.y + 5.0 or absf(p.position.x - B.position.x) > B.radius + 8.0)
func want_spot() -> Vector2:
	if far_: return B.position + Vector2(cos(ang) * 1.15, sin(ang) * 0.8) * 122.0
	return B.position + Vector2(sidex * (B.radius + 19.0), 11.0) if off_t <= 0.0 else B.position + Vector2(sidex * (B.radius + 66.0), 30.0)
func boss_tick(dt: float) -> void:
	tt += dt; dash_cd -= dt; goal_t -= dt; off_t = maxf(0.0, off_t - dt)
	if p.hp < was_hp - 0.5: ev("hurt %d of %d by %s" % [int(p.hp), int(G.max_hp()), B.fight.last])
	was_hp = p.hp
	if p.state != was_state:
		if p.state == Player.ATTACK: combo_n += 1
		was_state = p.state
	if goal_t <= 0.0: goal_t = randf_range(1.2, 2.2); ang += randf_range(0.5, 1.1) * (1.0 if randf() < 0.75 else -1.0); if not far_ and randf() < 0.35: sidex = -sidex
	if absf(p.position.x - B.position.x) > B.radius * 0.6 and not far_: sidex = signf(p.position.x - B.position.x)
	var v: Vector2 = B.position - p.position; var dist := v.length(); var to_: Vector2 = B.mid() - (p.position + Vector2(0, -10)); var cur_a: float = p.auto_aim.angle() if p.auto_aim != Vector2.ZERO else to_.angle(); p.auto_aim = Vector2.from_angle(rotate_toward(cur_a, to_.angle(), 10.0 * dt))
	think += 1
	if think % 6 == 0:
		var spot_ := want_spot(); var best := Vector2.ZERO; var bs := 1e9
		for i in 9:
			var e := Vector2.ZERO if i == 8 else Vector2.from_angle(i * TAU / 8.0); var sc := 0.0
			for a in [0.12, 0.35, 0.7]: var q: Vector2 = p.position + e * 92.0 * a; sc += peril(q, a) * (1.5 if a < 0.2 else 1.0) + (0.6 if not w.free_at(q, 4.0) else 0.0)
			var after: Vector2 = p.position + e * 92.0 * 0.3; sc += after.distance_to(spot_) * 0.012 + (0.0 if e == dir_ else 0.05); if i == 8 and p.position.distance_to(spot_) < 12.0: sc -= 0.25
			if sc < bs: bs = sc; best = e
		dir_ = best
	steer(dir_)
	if dash_cd <= 0.0 and peril(p.position, 0.1) > 1.5 and dir_ != Vector2.ZERO: await dash(dir_); dash_cd = 0.95; combo_n = 0; return
	for q in skills.duplicate():
		if tt >= float(q[0]) and p.state == Player.MOVE: skills.erase(q); p.mana = maxf(p.mana, 60.0); p.skill_cd = {}; G.state.player.bar[0] = String(q[1]); p.try_skill(0); ev("skill " + String(q[1])); return
	if hold_t >= 0.0:
		hold_t += dt
		if hold_t > float(p.wdef().charge.time) + 0.1 and (dist < B.radius + 34.0 or far_ or hold_t > 1.8): Input.action_release("attack"); p.held_on = false; hold_t = -1.0; ev("heavy"); charge_next = tt + 5.0; off_t = 0.7
		return
	if charge_next >= 0.0 and tt >= charge_next and p.state == Player.MOVE and B.away_t <= 0.0 and peril(p.position, 0.4) < 1.0: hold_t = 0.0; p.state = Player.CHARGE; p.charge_by = "hold"; p.charge_t = 0.0; Input.action_press("attack"); p.held_on = true; return
	if B.away_t <= 0.0 and off_t <= 0.0 and p.state == Player.MOVE and peril(p.position, 0.2) < 1.2 and (dist < B.radius + 30.0 if not far_ else dist < 215.0 and p.reload <= 0.0):
		p.buffered = 0.16; p.press_age = 0.0
		if combo_n >= most: combo_n = 0; most = 2 + randi() % 3; off_t = randf_range(0.55, 0.95)
func gear2(zone: String, set_i: int, weapon: String, lvl: int) -> void: gear(zone, set_i, weapon, lvl)
func bosshud() -> void:
	## His health, the boss's, and nothing else.
	quiet(); hud.top_right.modulate.a = 0.0; hud.mini.modulate.a = 0.0; hud.boss_box.modulate.a = 1.0; hud.boss_lbl.modulate.a = 0.0; hud.hp_lbl.modulate.a = 0.0; hud.dock_box.scale = Vector2(0.001, 0.001)
const BOSSES := {   # name: [boss, layer, armor zone, set, weapon, level, from afar, charge at, abilities, seconds]
	"b_slime": ["meadow_3", 0, "meadow", 1, "meadow:0", 12, false, 3.0, [], 13.0],
	"b_dragon": ["volcanic_3", 9, "tundra", 0, "tundra:3", 33, true, 2.0, [], 13.0],
	"b_crab": ["coast_2", 3, "coast", 1, "coast:0", 20, false, 2.5, [], 11.0],
	"b_queen": ["crystal_3", 10, "volcanic", 0, "volcanic:0", 34, false, 2.5, [], 12.0],
	"b_wolf": ["tundra_3", 11, "crystal", 0, "crystal:4", 36, true, 2.5, [], 12.0],
	"b_spider": ["forest_2", 1, "forest", 0, "forest:5", 15, true, 2.5, [], 11.0],
	"b_giant": ["desert_3", 7, "desert", 0, "desert:0", 28, false, 2.5, [], 12.0],
}
func run(k) -> void:
	setup(k); if OS.get_environment("SEED") != "": seed(int(OS.get_environment("SEED")))
	G.state.time = DB.DAY_LEN * 0.5; w.enter_shop(); d.go_down(); await wait(0.4); G.state.player["cls"] = ""; main.cursor.self_modulate.a = 0.0; G.state.journal = DB.JOURNAL.size(); quiet(); G.state.player["skills"] = {}
	for id in DB.PASSIVES: G.state.player.skills[id] = 3
	G.recalc(); bot = BossBot.new(); bot.w = w; bot.p = p
	for nm in BOSSES:
		if not want(nm): continue
		var q: Array = BOSSES[nm]; d.turn_to(int(q[1])); d.arrive(); await wait(0.3); d.life.roam_t = 1e9; quiet(); if d.mark != null: d.mark.modulate.a = 0.0
		G.state.poi["kgate" if int(q[1]) == 0 else "kgate%d" % int(q[1])] = 1; var c := {}
		for o in d.gen.caves: if d.life.boss_of(o) == String(q[0]): c = o
		if c.is_empty(): print("HARV no ", q[0]); continue
		gear(String(q[2]), int(q[3]), String(q[4]), int(q[5])); d.find(int(c.id)); put(Dig.p_of(Vector2i(c.at) + Vector2i(-3, 6)))
		for i in 90: await wait(0.1); if w.boss != null and is_instance_valid(w.boss) and w.boss.fight != null and w.boss.fight.on: break
		if w.boss == null or w.boss.fight == null: print("HARV nobody ", nm); continue
		B = w.boss; w.cam.zoom = Vector2(4.0 / 3.0, 4.0 / 3.0)
		for i in 60: await wait(0.1); if B.fight.intro <= 0.0: break
		bosshud(); await wait(0.6); start_fight(bool(q[6])); far_ = bool(q[6]); charge_next = float(q[7]); skills = (q[8] as Array).duplicate(true); p.hp = G.max_hp(); was_hp = p.hp; dash_cd = 0.0; combo_n = 0; off_t = 0.0; mark(nm, true); print("HARV boss ", B.max_hp, " hero ", G.weapon_damage(), " hp ", G.max_hp()); var t := 0.0
		while t < float(q[9]):
			await phys(); t += 1.0 / 60.0
			if not is_instance_valid(B) or B.state == Creature.S_DEAD or p.dead: break
			await boss_tick(1.0 / 60.0)
		mark(nm, false); steer(Vector2.ZERO); Input.action_release("attack"); p.held_on = false
		if is_instance_valid(B) and B.state != Creature.S_DEAD and not OS.get_environment("NOKILL").split(",").has(nm):
			B.fight.phase = B.fight.cuts.size() + 1; B.hp = G.weapon_damage() * 2.2; tt = 0.0; charge_next = -1.0; hold_t = -1.0; off_t = 0.0; most = 9; mark(nm + "_kill", true); t = 0.0
			while t < 14.0 and is_instance_valid(B) and B.state != Creature.S_DEAD:
				await phys(); t += 1.0 / 60.0
				if far_ and is_instance_valid(B): ang = 0.12 if p.position.x > B.position.x else PI - 0.12; goal_t = 9.0
				if is_instance_valid(B) and B.state != Creature.S_DEAD and (t < 1.2 or not seen()): B.hp = maxf(B.hp, G.weapon_damage() * 1.6)      # (the last blow falls where everybody sees who strikes it)
				await boss_tick(1.0 / 60.0)
			ev("falls"); steer(Vector2.ZERO); Input.action_release("attack"); p.held_on = false; await wait(3.2); mark(nm + "_kill", false)
		w.cam.zoom = Vector2.ONE; p.auto_aim = Vector2.ZERO; hud.top_right.modulate.a = 1.0; hud.mini.modulate.a = 1.0
	print("HARV done"); pk.get_tree().quit()
