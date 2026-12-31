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
	G.state.player["tools"] = 3; G.state.player.level = 14; G.state.player["cls"] = "knight"; G.recalc(); w.enter_shop(); w.dig.go_down(); d = w.dig; await pk.wait(0.5); quiet(); d.life.roam_t = 1e9; var M := DigGen.MID; var want := OS.get_environment("SCENES").split(",", false)
	var on := func(nm: String) -> bool: return want.is_empty() or want.has(nm)
	if on.call("dig"):
		var y := M.y; for x in range(M.x + 9, M.x + 40): for q in 3: d.gen.mat[(y + q - 1) * Dig.W + x] = 1 if d.gen.mat[(y + q - 1) * Dig.W + x] != 0 else 0
		for q in [[13, -1, DigGen.ESS], [14, -1, DigGen.ESS], [16, 0, 2], [17, 0, 2], [17, 1, 2], [20, 0, DigGen.ESS], [21, 1, DigGen.ESS_U], [23, 0, 1], [24, -1, 1], [26, 0, DigGen.ESS_R], [28, 0, DigGen.CARD]]: d.gen.stuff[(y + int(q[1])) * Dig.W + M.x + int(q[0])] = int(q[2])
		for k2 in range(0, 3): d._changed(M.x + 12 + k2 * 8, y)
		await to(M + Vector2i(8, 0)); mark("dig", true); p.auto_aim = Vector2.RIGHT; keys(Vector2.RIGHT); Input.action_press("attack"); await pk.get_tree().physics_frame; p.buffered = 0.18; p.press_age = 0.0; p.held_on = true
		for i in 7 * 60:
			await pk.get_tree().physics_frame
			if i % 45 == 44: Input.action_release("attack"); await pk.get_tree().physics_frame; Input.action_press("attack"); await pk.get_tree().physics_frame; p.buffered = 0.18; p.press_age = 0.0; p.held_on = true
		mark("dig", false); calm()
	if on.call("camp"):
		var c := cave("camp"); d.find(int(c.id)); p.tools_out = false; await to(Vector2i(c.at) + Vector2i(-7, 3)); mark("camp", true); await fight(8.0); mark("camp", false); await pk.wait(0.5)
	if on.call("garden"):
		p.tools_out = true; for k2 in ["wood", "stone", "ingot"]: G.state.items[k2] = 900
		for yy in range(M.y - 3, M.y + 7): for xx in range(M.x + 9, M.x + 25): if d.gen.mat[yy * Dig.W + xx] != 0: d.gen.mat[yy * Dig.W + xx] = 1; d.break_tile(Vector2i(xx, yy))
		for yy in range(M.y - 2, M.y + 6): for xx in range(M.x + 10, M.x + 24): d.lay(Vector2i(xx, yy), 23 if (yy - M.y) in [0, 3] else 6); Dig.st().floor[str(yy * Dig.W + xx)] = 23 if (yy - M.y) in [0, 3] else 6
		var b = d.build; var crops := ["woad", "berries", "marigold", "madder", "saffron", "pumpkin", "glowcap", "starfruit", "wheat", "lotus"]; var n := 0
		for yy in [-1, 1, 4]:
			for xx in range(0, 5): if n < 15: b.place("bed", M + Vector2i(11 + xx * 3, yy)) if true else null; n += 1
		for q in Dig.st().beds: Dig.st().beds[q] = {"k": crops[int(q) % 10], "t": DigBuild.now() - 3.0}; b._bed_look(q)
		for q in [Vector2i(10, -2), Vector2i(16, -2), Vector2i(22, -2), Vector2i(10, 5), Vector2i(16, 5), Vector2i(22, 5)]: b._stand("lamp", M + q)
		await to(M + Vector2i(13, 2)); quiet(); await pk.wait(0.6); mark("garden", true); keys(Vector2.RIGHT); await pk.wait(0.9); keys(Vector2.ZERO); await pk.wait(0.3); b.pick_all(); await pk.wait(0.8); keys(Vector2.RIGHT); await pk.wait(0.9); keys(Vector2.ZERO); b.pick_all(); await pk.wait(1.3); mark("garden", false)
	if on.call("rails"):
		var y2 := M.y + 9; var r = d.rails
		for xx in range(M.x - 14, M.x + 40): for q in 2: var tt := Vector2i(xx, y2 + q); if d.gen.mat[tt.y * Dig.W + tt.x] != 0: d.gen.mat[tt.y * Dig.W + tt.x] = 1; d.break_tile(tt)
		for xx in range(M.x - 13, M.x + 39): r.lay(Vector2i(xx, y2))
		for xx in range(M.x - 10, M.x + 38, 8): d.build._stand("torch", Vector2i(xx, y2 + 1))
		r.set_cart(M + Vector2i(-12, 9)); await to(M + Vector2i(-11, 10)); quiet(); r.board(int(r.carts()[-1].uid)); await pk.wait(0.3); mark("rails", true); r.steer = Vector2.RIGHT; await pk.wait(5.2); mark("rails", false); r.steer = Vector2.ZERO; r.step_out(); await pk.wait(0.2)
	if on.call("lift"):
		await to(M + Vector2i(4, -2)); var rd := DigLift.Ride.new(); rd.hud = hud; rd.to = 5; hud.add_child(rd); await pk.wait(0.1); mark("lift", true); await pk.wait(5.4); mark("lift", false)
		while is_instance_valid(rd) and not rd.is_queued_for_deletion(): await pk.wait(0.1)
	for q in [[5, "camp", "v_caps"], [7, "camp", "v_city"], [10, "camp", "v_glass"], [3, "cistern", "v_shore"], [11, "camp", "v_ice"], [2, "camp", "v_amber"]]:
		if not on.call(String(q[2])): continue
		await go(int(q[0])); d.life.roam_t = 1e9; var c := cave(String(q[1])); if c.is_empty(): c = cave("garden")
		d.find(int(c.id)); p.tools_out = false; await to(Vector2i(c.at) + Vector2i(-6, 2)); quiet(); mark(String(q[2]), true); keys(Vector2(1, 0)); await fight(3.0); keys(Vector2.ZERO); mark(String(q[2]), false)
	for q in [["volcanic_3", 9, "b_fire"], ["meadow_3", 0, "b_king"], ["crystal_3", 10, "b_glass"]]:
		if not on.call(String(q[2])): continue
		await go(int(q[1])); d.life.roam_t = 1e9; G.state.player.level = 30; G.recalc(); var c: Dictionary = {}
		for o in d.gen.caves: if d.life.boss_of(o) == String(q[0]): c = o
		if c.is_empty(): print("HARV no ", q[0]); continue
		G.state.poi["kgate" if int(q[1]) == 0 else "kgate%d" % int(q[1])] = 1; d.find(int(c.id)); p.tools_out = false; await to(Vector2i(c.at) + Vector2i(0, 7))
		for i in 80: await pk.wait(0.1); if w.boss != null and is_instance_valid(w.boss) and w.boss.fight != null and w.boss.fight.on: break
		quiet(); if w.boss == null: print("HARV nobody ", q[0]); continue
		await pk.wait(1.2); mark(String(q[2]), true); await fight(11.0, w.boss); mark(String(q[2]), false); w.boss.take_hit(1e12, Vector2.ZERO, false); await pk.wait(2.0)
	if on.call("open"):
		var s = StoryCut.new(hud, StoryCut.opening(), func(): pass, "The Tame Deck"); hud.root.add_child(s); s.words.visible = false; s.more.visible = false; s.i = 1; s._enter(); s.v.cam = 60.0; s.cam0 = 60.0; s.words.visible = false; s.more.visible = false; await pk.wait(0.3); mark("open", true); await pk.wait(1.6); s.i = 2; s._enter(); s.words.visible = false; await pk.wait(11.4); mark("open", false); s.queue_free()
	if on.call("end"):
		var s = StoryCut.new(hud, StoryCut.ending(), func(): pass, "The Tame Deck"); hud.root.add_child(s); s.i = 3; s._enter(); s.words.visible = false; s.more.visible = false; await pk.wait(5.0); mark("end", true); await pk.wait(7.6); s.i = 4; s._enter(); s.words.visible = false; s.title.visible = false; await pk.wait(3.0); mark("end", false); s.queue_free()
	if on.call("title"):
		main.show_title(); await pk.wait(0.6); mark("title", true); await pk.wait(2.0); main.title.view.wait = 0.0; main.title.view.pace = 20.0; await pk.wait(4.0); mark("title", false)
	print("HARV done"); pk.get_tree().quit()
