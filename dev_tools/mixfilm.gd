extends RefCounted
# What the mix really comes to: godot --write-movie /tmp/x.avi --fixed-fps 30 --path . -- --peek --only=ext --file=$PWD/dev_tools/mixfilm.gd (MIXTAG=new MIXS=walk,fight,shop), then dev_tools/mixread.py
# It plays stretches of the game and keeps what each bus (Music, Amb, SFX) gives off, as raw floats: /tmp/mixf/<tag>_<scene>_<bus>.f32 (run with --write-movie, so that sound goes by the pictures)
var caps := {}; var got := {}; var pk; var tag := ""
func _begin() -> void:
	for b in caps: (caps[b] as AudioEffectCapture).clear_buffer(); got[b] = []
func _take() -> void:
	for b in caps:
		var e: AudioEffectCapture = caps[b]; var n := e.get_frames_available()
		if n > 0: (got[b] as Array).append(e.get_buffer(n))
func _end(scene: String) -> void:
	_take()
	for b in caps:
		var v := PackedVector2Array()
		for ch in got[b]: v.append_array(ch)
		var o := PackedFloat32Array(); o.resize(v.size())
		for i in v.size(): o[i] = (v[i].x + v[i].y) * 0.5
		var f := FileAccess.open("/tmp/mixf/%s_%s_%s.f32" % [tag, scene, b], FileAccess.WRITE); f.store_buffer(o.to_byte_array()); f.close()
	print("HARV kept ", scene, " ", got.values().map(func(q): return q.size()), " music ", Sfx.current, " amb ", Sfx.amb_now)
func _run(secs: float, fn: Callable) -> void:
	var t := 0.0
	while t < secs: await pk.get_tree().process_frame; t += 1.0 / 30.0; fn.call(t); _take()
func run(q):
	pk = q; DirAccess.make_dir_recursive_absolute("/tmp/mixf"); tag = OS.get_environment("MIXTAG"); var w = pk.main.world; var p = w.player
	for b in ["Music", "Amb", "SFX"]: var c := AudioEffectCapture.new(); c.buffer_length = 2.0; AudioServer.add_bus_effect(AudioServer.get_bus_index(b), c); caps[b] = c
	G.settings.music = 0.6; G.settings.sfx = 0.8; G.settings.amb = 0.8; G.state.player.level = 12; G.recalc(); w.spawn_t = 99999.0; pk.main.hud.close_window(false)
	var want := OS.get_environment("MIXS").split(",") if OS.get_environment("MIXS") != "" else PackedStringArray(["walk", "fight", "shop"])
	if want.has("walk"):
		w.leave(); w.arrive("meadow"); G.state.time = DB.DAY_LEN * 0.42; w.weather = "clear"; w.weather_t = 99999.0; p.position = (Vector2(w.centers["meadow"]) + Vector2(0.5, 6.0)) * DB.TILE; w._limits(); await pk.wait(4.0)
		for cc in w.creatures: if is_instance_valid(cc): cc.queue_free()
		w.creatures.clear(); _begin(); var st := {"d": ""}
		await _run(14.0, func(t):
			var d: String = ["move_right", "move_down", "move_left", "move_up"][int(t / 1.2) % 4]
			if d != st.d:
				if st.d != "": Input.action_release(st.d)
				Input.action_press(d); st.d = d)
		if st.d != "": Input.action_release(st.d)
		_end("walk"); _begin(); await _run(8.0, func(t):
			if fmod(t, 0.62) < 1.0 / 30.0: Sfx.play("chop", 0.7)
			if fmod(t, 2.5) < 1.0 / 30.0: Sfx.play("pickup", 0.6)); _end("chop")
	if want.has("fight"):
		w.leave(); w.arrive("meadow"); w.weather = "clear"; w.weather_t = 99999.0; G.state.time = DB.DAY_LEN * 0.42; var at: Vector2 = (Vector2(w.centers["meadow"]) + Vector2(0.5, 6.0)) * DB.TILE; p.position = at; w._limits(); await pk.wait(3.0)
		for cc in w.creatures: if is_instance_valid(cc): cc.queue_free()
		w.creatures.clear(); G.state.player.weapon = "sword"; p.refresh_weapon(); var ids := ["foe_poacher", "foe_snarer", "foe_mauler"]
		for i in 3: var ins := G.make_inst(ids[i], 1, 1.0); ins.v = 0; ins.mods = []; var c = w.spawn_creature(ins, at + Vector2.from_angle(i * TAU / 3.0 + 0.4) * 70.0); c.aggro = true; c.max_hp *= 6.0; c.hp = c.max_hp
		_begin(); await _run(16.0, func(t):
			p.hp = 1e5; var near = null; var bd := 1e9
			for c in w.creatures: if is_instance_valid(c) and c.state != Creature.S_DEAD and c.position.distance_to(p.position) < bd: bd = c.position.distance_to(p.position); near = c
			if near != null: p.auto_aim = (near.position - p.position).normalized()
			if fmod(t, 0.34) < 1.0 / 30.0: Input.action_press("attack")
			else: Input.action_release("attack")); Input.action_release("attack"); _end("fight")
	if want.has("shop"):
		w.enter_shop(); G.state.time = DB.DAY_LEN * (15.0 / 24.0); await pk.wait(4.0); _begin(); var list := [["bell", 0.5], ["ui_open", 0.6], ["ui_click", 0.6], ["card", 0.5], ["card", 0.5], ["coin", 0.85], ["confirm", 0.6], ["ui_close", 0.55], ["press", 0.5], ["paper", 0.5], ["clack", 0.45], ["step_wood", 0.37], ["step_wood", 0.37], ["step_wood", 0.37], ["checkout", 0.7], ["reward", 0.6]]; var n := {"i": 0}
		await _run(16.0, func(t):
			if t > float(n.i) * 0.95 + 0.4: var r: Array = list[int(n.i) % list.size()]; Sfx.play(r[0], r[1]); n.i += 1); _end("shop")
	pk.get_tree().quit()
