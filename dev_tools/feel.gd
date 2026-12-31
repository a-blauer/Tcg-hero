extends RefCounted
# a film of the digging version, scene by scene (Godot's Movie Maker, 30 pictures a second); where each scene begins and ends is printed, and they are put together afterwards
var pk; var main; var w; var p; var hud; var d; var t0 := 0
func mark(nm: String, on: bool) -> void: print("HARV CUT %s %s %d" % [nm, "in" if on else "out", Engine.get_process_frames()])
func keys(v: Vector2) -> void:
	for q in [["move_right", v.x > 0.3], ["move_left", v.x < -0.3], ["move_down", v.y > 0.3], ["move_up", v.y < -0.3]]:
		if q[1]: Input.action_press(q[0])
		else: Input.action_release(q[0])
func calm() -> void: keys(Vector2.ZERO); Input.action_release("attack"); p.auto_aim = Vector2.ZERO; p.held_on = false
func to(at: Vector2i) -> void: p.position = Dig.p_of(at); p.vel = Vector2.ZERO; p.knock = Vector2.ZERO; w._limits(); w._update_chunks(true); w.cam.reset_smoothing(); await pk.wait(0.7)
func quiet() -> void: for b in [hud.toasts, hud.quest_panel, hud.tip_box, hud.feed_box, hud.pdock_box, hud.status_lbl]: b.modulate.a = 0.0
func live() -> Array: return w.creatures.filter(func(c): return is_instance_valid(c) and c.state != Creature.S_DEAD and DB.species[c.inst.sp].get("enemy", false) or (is_instance_valid(c) and c.is_boss and c.state != Creature.S_DEAD))
func fight(secs: float, only = null) -> void:
	var t := 0.0; var dash := 0.0
	while t < secs:
		await pk.get_tree().physics_frame; t += 1.0 / 60.0; dash -= 1.0 / 60.0; p.hp = G.max_hp(); p.mana = G.max_mana(); var all := live(); if only != null and is_instance_valid(only): all = [only]
		if all.is_empty(): keys(Vector2.ZERO); continue
		var near = all[0]
		for c in all: if c.position.distance_to(p.position) < near.position.distance_to(p.position): near = c
		var v: Vector2 = near.position - p.position; p.auto_aim = v.normalized(); var hot := false
		for c in all: if c.state == Creature.S_WINDUP and c.wind_total - c.wind < 0.22 and c.position.distance_to(p.position) < 64.0 + c.radius: hot = true
		if hot and dash <= 0.0: dash = 1.1; keys(v.normalized().rotated(PI * 0.55)); Input.action_press("dash"); await pk.get_tree().physics_frame; await pk.get_tree().physics_frame; Input.action_release("dash"); continue
		if v.length() > 22.0 + near.radius: keys(v.normalized())
		else: keys(Vector2.ZERO); p.buffered = 0.18; p.press_age = 0.0
	calm()
func cave(kind: String, far := 0.0) -> Dictionary:
	var l: Array = d.gen.caves.filter(func(c): return String(c.kind) == kind and float(c.d) >= far); l.sort_custom(func(a, b): return (a.tiles as Array).size() > (b.tiles as Array).size()); return l[0] if not l.is_empty() else {}
func go(l: int) -> void: d.turn_to(l); d.arrive(); await pk.wait(0.3); quiet()
func run(k) -> void:
	pk = k; main = pk.main; w = main.world; p = w.player; hud = main.hud; hud.close_window(false); G.set_meta("bot", 1); G.settings["music"] = 0.0; G.settings_changed.emit(); G.state.time = DB.DAY_LEN * 0.5; G.state.town_name = "The Tame Deck"; w.spawn_t = 99999.0
	G.state.player["tools"] = 3; G.state.player.level = 14; G.state.player["cls"] = "knight"; G.recalc(); w.enter_shop(); d = w.dig; await pk.wait(0.6); var M := DigGen.MID; var want := OS.get_environment("SCENES").split(",", false)
	var on := func(nm: String) -> bool: return want.is_empty() or want.has(nm)
	if on.call("stairs"):
		p.position = w.cellar_spot() + Vector2(0, 10); w.cam.reset_smoothing(); await pk.wait(0.6); mark("down", true); await pk.wait(0.4); DoorFade.go(w, d.go_down, 0.2); await pk.wait(1.6); mark("down", false); mark("up", true); await pk.wait(0.4); DoorFade.go(w, w.leave, 0.2); await pk.wait(1.6); mark("up", false)
	if on.call("doors"):
		await pk.wait(0.3); mark("out", true); await pk.wait(0.4); DoorFade.go(w, w.leave); await pk.wait(1.2); mark("out", false); mark("in", true); await pk.wait(0.4); DoorFade.go(w, w.enter_shop); await pk.wait(1.2); mark("in", false); w.leave(); await pk.wait(0.8)
		var hd := {}; for q in w.town.homes if "homes" in w.town else []: hd = q; break
		mark("tavern", true); await pk.wait(0.4); DoorFade.go(w, w.enter_house.bind("tavern", p.position)); await pk.wait(1.2); mark("tavern", false); mark("street", true); await pk.wait(0.4); DoorFade.go(w, w.leave); await pk.wait(1.2); mark("street", false); w.enter_shop(); await pk.wait(0.4)
	w.dig.go_down(); await pk.wait(0.5); quiet(); d.life.roam_t = 1e9; w.boss = null if w.boss == null else w.boss
	if on.call("torch"):
		var y := M.y; for x in range(M.x + 9, M.x + 34): for q in 3: d.gen.mat[(y + q - 1) * Dig.W + x] = 1 if d.gen.mat[(y + q - 1) * Dig.W + x] != 0 else 0
		for x in range(M.x + 9, M.x + 34): if d.gen.mat[y * Dig.W + x] != 0: d.break_tile(Vector2i(x, y)); d.break_tile(Vector2i(x, y + 1))
		G.state.items["wood"] = 90; await to(M + Vector2i(24, 0)); mark("torch", true); await pk.wait(0.5); d.build.place("torch", M + Vector2i(26, 0)); await pk.wait(1.0); d.build.place("lamp", M + Vector2i(22, 0)); await pk.wait(1.2); mark("torch", false)
	if on.call("camp"):
		var c := cave("camp"); d.find(int(c.id)); p.tools_out = false; await to(Vector2i(c.at) + Vector2i(-7, 3)); G.state.player.level = 40; G.recalc(); mark("camp", true); var t := 0.0
		while not live().is_empty() and t < 30.0: await fight(0.5); t += 0.5
		await pk.wait(3.0); mark("camp", false)
	if on.call("chest"):
		var pc := {}; var ks := {}
		for q in d.zone.pois: ks[String(q.get("kind", ""))] = int(ks.get(String(q.get("kind", "")), 0)) + 1; if String(q.get("kind", "")) == "chest" and not q.has("lock") and int(q.get("rank", 1)) >= 2 and pc.is_empty(): pc = q
		print("HARV chest ", ks, " ", pc)
		if not pc.is_empty():
			var ct := Vector2i(int(pc.tx) - Dig.X0, int(pc.ty) - Dig.Y0); var ci := int(d.gen.cav[ct.y * Dig.W + ct.x]); if ci > 0: d.find(ci)
			await to(ct + Vector2i(0, 1)); for cr in live(): cr.take_hit(1e9, Vector2.ZERO, false)
			await pk.wait(1.5); mark("chest", true); await pk.wait(0.5); w._poi_use(pc); await pk.wait(2.6); mark("chest", false)
	if on.call("breach"):
		var c := cave("camp"); var best := Vector2i(-1, -1); var bd := 1e9
		for q in c.tiles: if d.standing(q.x - 1, q.y) and d.standing(q.x - 2, q.y) and d.standing(q.x - 3, q.y) and absf(q.y - c.at.y) < bd: bd = absf(q.y - c.at.y); best = q
		for x in range(best.x - 9, best.x - 2): if d.gen.mat[best.y * Dig.W + x] != 0: d.gen.mat[best.y * Dig.W + x] = 1; d.break_tile(Vector2i(x, best.y))
		for x in range(best.x - 2, best.x): d.gen.mat[best.y * Dig.W + x] = 1; d.gen.stuff[best.y * Dig.W + x] = 0; d._changed(x, best.y)
		G.state.player["tools"] = 1; p.tools_out = true; await to(best + Vector2i(-4, 0)); mark("breach", true); await pk.wait(0.4); p.auto_aim = Vector2.RIGHT; keys(Vector2.RIGHT); Input.action_press("attack"); await pk.get_tree().physics_frame; p.buffered = 0.18; p.press_age = 0.0; p.held_on = true
		await pk.wait(0.9); calm(); await pk.wait(1.6); mark("breach", false)
	if on.call("level"):
		G.state.player.level = 6; G.recalc(); mark("level", true); await pk.wait(0.4); G.add_xp(int(1.02 * G.xp_need(6)) if G.has_method("xp_need") else 4000); await pk.wait(3.0); mark("level", false)
	if on.call("bossdeath"):
		G.state.player.level = 30; G.recalc(); var c2 := {}
		for o in d.gen.caves: if d.life.boss_of(o) == "meadow_3": c2 = o
		G.state.poi["kgate"] = 1; d.find(int(c2.id)); p.tools_out = false; await to(Vector2i(c2.at) + Vector2i(0, 7))
		for i in 80: await pk.wait(0.1); if w.boss != null and is_instance_valid(w.boss) and w.boss.fight != null and w.boss.fight.on: break
		await pk.wait(5.0); p.position = w.boss.position + Vector2(0, 50); mark("bossdeath", true); await pk.wait(0.6); w.boss.take_hit(1e12, Vector2.ZERO, false); await pk.wait(7.0); mark("bossdeath", false)
	if on.call("knock"):
		await to(M + Vector2i(4, 2)); p.hp = 5; mark("knock", true); await pk.wait(0.5); G.remove_meta("bot"); p.take_hit(9999.0, p.position + Vector2(20, 0)); await pk.wait(8.0); mark("knock", false)
	print("HARV done"); await pk.wait(0.2); pk.get_tree().quit()
