extends RefCounted
# how well each boss stands out from the ground of its hall: the same picture with it and without it
var pk; var w; var p; var hud; var d
func to(at: Vector2i) -> void: p.position = Dig.p_of(at); p.vel = Vector2.ZERO; p.knock = Vector2.ZERO; w._limits(); w._update_chunks(true); w.cam.reset_smoothing(); await pk.wait(0.5)
func run(k) -> void:
	pk = k; w = pk.main.world; p = w.player; hud = pk.main.hud; hud.close_window(false); G.set_meta("bot", 1); G.settings["music"] = 0.0; G.settings_changed.emit(); G.state.time = DB.DAY_LEN * 0.5; w.spawn_t = 99999.0; d = w.dig
	var dir := OS.get_environment("PEEK_DIR"); var only := OS.get_environment("ONLY"); DirAccess.make_dir_recursive_absolute(dir)
	G.state.player.level = 30; G.recalc()
	for l in 12:
		var z: String = DigThemes.zone(l); var want := []
		for q in ["_1", "_2", "_3"]: if only == "" or (z + q) in only.split(","): want.append(z + q)
		if want.is_empty(): continue
		d.turn_to(l); d.arrive(); await pk.wait(0.3); d.life.roam_t = 1e9; G.state.poi["kgate" if l == 0 else "kgate%d" % l] = 1
		for id in want:
			var c := {}
			for o in d.gen.caves: if d.life.boss_of(o) == id: c = o
			if c.is_empty(): print("HARV no ", id); continue
			d.find(int(c.id)); p.tools_out = false; p.hp = G.max_hp(); await to(Vector2i(c.at) + Vector2i(0, 6))
			for i in 90: await pk.wait(0.1); p.hp = G.max_hp(); if w.boss != null and is_instance_valid(w.boss) and w.boss.fight != null and w.boss.fight.on: break
			if w.boss == null or not is_instance_valid(w.boss): print("HARV nobody ", id); continue
			var b = w.boss
			for i in 60:
				await pk.wait(0.1); p.hp = G.max_hp()
				if w.boss == null or not is_instance_valid(b): break
				p.position = b.position + Vector2(0, 58); p.vel = Vector2.ZERO
				if i > 42 and b.state in [Creature.S_CHASE, Creature.S_IDLE, Creature.S_RECOVER] and b.away_t <= 0.0: break
			if w.boss == null or not is_instance_valid(b): print("HARV gone ", id); continue
			for q in [hud.toasts, hud.quest_panel, hud.tip_box, hud.feed_box, hud.pdock_box, hud.status_lbl]: q.modulate.a = 0.0
			p.position = b.position + Vector2(0, 58); p.hp = G.max_hp(); w.cam.reset_smoothing(); await pk.wait(0.05)
			pk.get_tree().paused = true
			for i in 3: await RenderingServer.frame_post_draw
			var a: Image = pk.get_viewport().get_texture().get_image(); b.spr.visible = false
			for i in 3: await RenderingServer.frame_post_draw
			var e: Image = pk.get_viewport().get_texture().get_image(); b.spr.visible = true; a.save_png(dir + "/" + id + "_a.png"); e.save_png(dir + "/" + id + "_b.png")
			pk.get_tree().paused = false; print("HARV ", id, " ", b.inst.get("name", ""), " state ", b.state)
			b.take_hit(1e12, Vector2.ZERO, false); await pk.wait(1.8)
	print("HARV done"); pk.get_tree().quit()
