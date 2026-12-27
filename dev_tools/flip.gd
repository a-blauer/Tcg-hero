extends RefCounted
## 1.22.0: how steadily do they stand and turn? Five of a zone's enemies round a hero who stands, then walks in a circle: how often each turns round and straight
## back within 0.3 s, and how much of its walking gets it anywhere (100%: none of it goes to and fro).
##   godot --headless --fixed-fps 60 --path . -- --peek --only=ext --file=$PWD/dev_tools/flip.gd      env: FLIP_SECS=10
func run(pk):
	var fs := GDScript.new(); fs.source_code = FileAccess.get_file_as_string("res://dev_tools/fair.gd"); fs.reload(); var F = fs.new(); var w = pk.main.world; var p = w.player; seed(11); G.state.time = DB.DAY_LEN * 0.42; w.spawn_t = 99999.0; w.leave()
	w.arrive("meadow"); w.weather = "clear"; w.weather_t = 99999.0; await pk.wait(0.4)
	var at: Vector2 = F.clear_spot(w, Vector2(640, w.zone_y0(0) + 250) * 16.0); p.position = at; w._limits(); w._update_chunks(true); await pk.wait(0.4)
	var secs := float(OS.get_environment("FLIP_SECS")) if OS.get_environment("FLIP_SECS") != "" else 12.0
	var by_state := {}; var tot := {}; var sum_flick := 0; var sum_t := 0.0
	for z in w.order:
		var ids := []
		for id in DB.species: if String(id).begins_with("foe_") and String(DB.species[id].get("biome", "")) == z: ids.append(id)
		if ids.is_empty(): continue
		for how in ["stand", "walk"]:
			for cc in w.creatures: if is_instance_valid(cc): cc.queue_free()
			w.creatures.clear(); p.position = at; p.iframes = 0.0; p.state = Player.MOVE; p.vel = Vector2.ZERO; var cs := []
			for i in 5:
				var ins := G.make_inst(ids[i % ids.size()], G.level_of(z), 1.0); ins.v = 0; ins.mods = []; var c = w.spawn_creature(ins, at + Vector2.RIGHT.rotated(i * TAU / 5.0 + 0.3) * 90.0); c.aggro = true; c.hp = 1e9; c.max_hp = 1e9; cs.append(c)
			var last := {}; var n := {}; var path := {}; var net := {}; var from := {}
			for c in cs: last[c] = [c.face, c.view, -9.0]; n[c] = 0; path[c] = 0.0; net[c] = 0.0; from[c] = [c.position, c.position]
			for f in int(secs * 60):
				await pk.get_tree().physics_frame; var now := f / 60.0; p.hp = 1e9
				if how == "walk" and p.state == Player.MOVE: p.position = w.slide(p.position, Vector2.RIGHT.rotated(now * 0.9) * 70.0 / 60.0, 5.0)
				for c in cs:
					if not is_instance_valid(c): continue
					c.hp = 1e9; var q: Array = last[c]
					if c.face != q[0] or c.view != q[1]:
						if now - float(q[2]) < 0.3: n[c] = int(n[c]) + 1; by_state[c.state] = int(by_state.get(c.state, 0)) + 1
						last[c] = [c.face, c.view, now]
					path[c] += c.position.distance_to(from[c][0]); from[c][0] = c.position
					if f % 20 == 19: net[c] += c.position.distance_to(from[c][1]); from[c][1] = c.position
			var row := ""
			for c in cs:
				if is_instance_valid(c): row += " %s %d/%.0f%%" % [String(c.inst.sp).trim_prefix("foe_"), n[c], 100.0 * net[c] / maxf(1.0, path[c])]; sum_flick += int(n[c]); sum_t += secs
			print("HARV ", z, " ", how, ":", row)
	print("HARV flickers a second for each enemy: %.2f   by state %s" % [sum_flick / maxf(1.0, sum_t), str(by_state)])
	pk.get_tree().quit()
