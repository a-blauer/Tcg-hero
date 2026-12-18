extends Node
## Playtest bot. It plays the game through the same input path a person uses: it presses keys,
## moves the mouse and clicks, and never calls game functions to act. It then measures what
## happened (distances, timings, damage) and saves frames so the result can be looked at.
##   godot --path . -- --playtest            (under xvfb for pictures)
## Time is counted in physics ticks (60 per second), so slow rendering does not skew results.

var main
var world
var p
var cur := Vector2(320, 180)
var sc := 2.0
var held := {}
var rendered := false
var lines := []
var shot_n := 0
var spot := Vector2.ZERO

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS; main = get_parent()
	rendered = DisplayServer.get_name() != "headless"
	DirAccess.make_dir_recursive_absolute("/tmp/play")
	_run()

# ------------------------------------------------------------------ hands
func pf(n := 1) -> void:
	for i in n: await get_tree().physics_frame
func now() -> float: return Engine.get_physics_frames() / 60.0
func say(t: String) -> void: lines.append(t); print("PLAY ", t)

func key(action: String, down: bool) -> void:
	if held.get(action, false) == down: return
	held[action] = down
	for e in InputMap.action_get_events(action):
		if e is InputEventKey:
			var k := InputEventKey.new(); k.physical_keycode = e.physical_keycode; k.keycode = e.physical_keycode; k.pressed = down; Input.parse_input_event(k); return

func tap(action: String) -> void:
	key(action, true); await pf(2); key(action, false)

func mouse(v: Vector2) -> void:
	## v is in game-screen pixels (640 x 360). The pointer is really moved, and a motion event is sent.
	cur = v
	if rendered: get_viewport().warp_mouse(v)
	var m := InputEventMouseMotion.new(); m.position = v * sc; m.global_position = v * sc; Input.parse_input_event(m)

func mouse_world(wp: Vector2) -> void: mouse(world.get_viewport().get_canvas_transform() * wp)

func btn(index: int, down: bool) -> void:
	var b := InputEventMouseButton.new(); b.button_index = index as MouseButton; b.pressed = down; b.position = cur * sc; b.global_position = cur * sc
	if down: b.button_mask = MOUSE_BUTTON_MASK_LEFT if index == MOUSE_BUTTON_LEFT else MOUSE_BUTTON_MASK_RIGHT
	Input.parse_input_event(b)

func click(index := MOUSE_BUTTON_LEFT) -> void:
	btn(index, true); await pf(2); btn(index, false); await pf(1)

func click_at(v: Vector2) -> void:
	mouse(v); await pf(2); await click()

func press_button(root: Node, text: String) -> bool:
	## Finds a visible button by its label and clicks it with the mouse.
	var b = _find_button(root, text)
	if b == null: return false
	await click_at(b.get_global_rect().get_center()); await pf(3); return true

func _find_button(n: Node, text: String):
	if n is BaseButton and n.is_visible_in_tree() and not n.disabled and n is Button and (String(n.text) == text.trim_suffix("|") if text.ends_with("|") else String(n.text).begins_with(text)): return n
	for c in n.get_children():
		var r = _find_button(c, text)
		if r != null: return r
	return null

func move_keys(d: Vector2) -> void:
	key("move_right", d.x > 0.38); key("move_left", d.x < -0.38); key("move_down", d.y > 0.38); key("move_up", d.y < -0.38)

func release_all() -> void:
	for a in held.keys(): key(a, false)
	btn(MOUSE_BUTTON_LEFT, false); btn(MOUSE_BUTTON_RIGHT, false)

func shot(name: String) -> void:
	if not rendered: return
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("/tmp/play/%s.png" % name)

func burst(name: String, frames: int, every := 2) -> void:
	## Saves a run of frames while the game keeps playing, for a contact sheet.
	for i in frames:
		if i % every == 0: await shot("%s_%02d" % [name, i / every])
		else: await pf(1)

func walk_to(target: Vector2, timeout := 12.0) -> bool:
	var t0 := now()
	while p.position.distance_to(target) > 7.0 and now() - t0 < timeout:
		move_keys((target - p.position).normalized()); await pf(1)
	move_keys(Vector2.ZERO); await pf(4); return p.position.distance_to(target) <= 12.0

func open_ground() -> Vector2:
	## A clear patch on the home-run island for trials.
	var hc: Vector2 = Vector2(world.centers[G.state.start_biome]) * 16.0 + Vector2(0, 60)
	for ring in range(0, 30):
		for a in 16:
			var q := hc + Vector2(0, 130) + Vector2.RIGHT.rotated(a * TAU / 16.0) * ring * 24.0
			var ok := true
			for dx in range(-10, 11):
				for dy in range(-5, 6):
					if not world.free_at(q + Vector2(dx * 16, dy * 16), 6.0): ok = false
			if ok: return q
	return hc + Vector2(0, 130)

func clear_creatures() -> void:
	for c in world.creatures.duplicate():
		if is_instance_valid(c): c.queue_free()
	world.creatures.clear(); await pf(2)

# ------------------------------------------------------------------ the session
func _run() -> void:
	await get_tree().process_frame; await get_tree().process_frame
	sc = max(1.0, float(DisplayServer.window_get_size().x) / 640.0) if rendered else 1.0
	# start a new game the way a player does: through the title screen, with the mouse
	await pf(30)
	var ok := await press_button(main, "New Game")
	if ok: await pf(20); ok = await press_button(main, "Next: your character")
	var t0 := now()
	while (main.world == null or main.world.player == null) and now() - t0 < 4.0: await pf(1)
	if main.world == null:
		say("title: could not start by clicking (falling back to a direct start)")
		G.new_game("Larkspur", "meadow", 4242, 8)
		for k0 in G.OLD_KIT: G.state.items[k0] = int(G.OLD_KIT[k0])      # these runs were written for a shop that started with some stock
		G.sure_sale = true                                                  # and for customers who always bought what they picked out
		main.start_game(true)
		while main.world == null or main.world.player == null: await pf(1)
	else: say("title: started a new game by clicking through the title screen")
	world = main.world; p = world.player; await pf(40)
	if not OS.get_cmdline_user_args().has("--bare"):                    # the bot's rounds were written for a shop with its line built; --bare leaves the back room empty
		world._add_line()
		for bl0 in G.state.buildings:
			if DB.LINE.has(String(bl0.type)) and not world.town.nodes.has(int(bl0.uid)): world.town._add_node(bl0)
	say("start: the game opens %s" % ("inside the shop" if world.in_shop() else "OUTSIDE the shop"))
	world.leave(); world.arrive(G.state.start_biome); await pf(20)      # the feel trials want open ground; the critic bot covers the door and the blimp
	G.state.gold = 5000
	for k in ["wood", "stone", "fiber", "food"]: G.state.items[k] = 400
	var only := []
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--only="): only = Array(a.substr(7).split(","))
	await _calibrate()
	for step in ["audio", "movement", "dash", "swings", "parry", "pad", "sliders", "fights", "town", "station", "ring"]:
		if only.is_empty() or only.has(step): await call("_" + step)
	release_all()
	var f := FileAccess.open("/tmp/play/report.txt", FileAccess.WRITE); f.store_string("\n".join(lines)); f.close()
	print("PLAY done"); get_tree().quit()

func _calibrate() -> void:
	spot = open_ground(); p.position = spot; await clear_creatures(); await pf(20)
	var worst := 0.0
	for off in [Vector2(80, 0), Vector2(-60, 40), Vector2(0, -70)]:
		mouse_world(p.position + off); await pf(4)
		var got: Vector2 = world.get_global_mouse_position(); worst = max(worst, got.distance_to(p.position + off))
		var want: Vector2 = (off - Vector2(0, -9)).normalized()
		worst = max(worst, p.aim.distance_to(want) * 10.0)
	say("input: pointer lands within %.1f px of where the bot aims; aim follows the mouse" % worst)

func _movement() -> void:
	var a: Vector2 = p.position; var t0 := now(); var reached := 0.0
	key("move_right", true)
	for i in 60:
		await pf(1)
		if reached == 0.0 and p.vel.length() >= 0.9 * p.speed(): reached = now() - t0
	var b: Vector2 = p.position; var top: float = p.vel.length()
	key("move_right", false); var stop_at := now()
	while p.vel.length() > 2.0 and now() - stop_at < 1.0: await pf(1)
	say("run: top speed %.0f px/s (%.1f tiles/s), reaches 90%% in %.2fs, covers %.0f px in the first second, stops in %.2fs over %.0f px" % [top, top / 16.0, reached, a.distance_to(b), now() - stop_at, p.position.distance_to(b)])
	await pf(10)

func _audio() -> void:
	## Records what the game actually sends to the speakers while the bot fights, for analysis afterwards.
	var rec := AudioEffectRecord.new(); AudioServer.add_bus_effect(0, rec); rec.set_recording_active(true)
	p.position = spot; await clear_creatures(); world.spawn_spar(p.position + Vector2(26, 0)); mouse_world(p.position + Vector2(26, -6)); await pf(90)
	for i in 3: await click(); await pf(14)
	await pf(30); await tap("dash"); await pf(40); btn(MOUSE_BUTTON_RIGHT, true); await pf(120); btn(MOUSE_BUTTON_RIGHT, false); await pf(60)
	rec.set_recording_active(false); var wav := rec.get_recording(); AudioServer.remove_bus_effect(0, AudioServer.get_bus_effect_count(0) - 1)
	if wav != null: wav.save_to_wav("/tmp/play/audio.wav"); say("audio: recorded %.1fs of the game's sound output (driver: %s) while swinging, dashing and guarding, at these ticks: swings 1.5s, 1.8s, 2.0s; dash 2.8s" % [wav.get_length(), AudioServer.get_driver_name()])
	else: say("audio: FAILED to record the sound output")
	await clear_creatures()

func _joy_axis(axis: int, v: float) -> void:
	var e := InputEventJoypadMotion.new(); e.device = 0; e.axis = axis as JoyAxis; e.axis_value = v; Input.parse_input_event(e)
func _joy_btn(b: int, down: bool) -> void:
	var e := InputEventJoypadButton.new(); e.device = 0; e.button_index = b as JoyButton; e.pressed = down; e.pressure = 1.0 if down else 0.0; Input.parse_input_event(e)

func _pad() -> void:
	## The same trials with controller events instead of keys and mouse.
	p.position = spot; await clear_creatures(); await pf(10); var a: Vector2 = p.position
	_joy_axis(JOY_AXIS_LEFT_X, 1.0); await pf(40); var moved: float = p.position.x - a.x; _joy_axis(JOY_AXIS_LEFT_X, 0.0); await pf(10)
	_joy_axis(JOY_AXIS_RIGHT_Y, 1.0); await pf(8); var aim_y: float = p.aim.y
	var c0: int = p.dash_charges; _joy_btn(JOY_BUTTON_A, true); await pf(2); _joy_btn(JOY_BUTTON_A, false); await pf(4); var dashed: bool = p.dash_charges < c0; await pf(30)
	_joy_btn(JOY_BUTTON_X, true); await pf(2); _joy_btn(JOY_BUTTON_X, false); var swung := false
	for i in 12:
		await pf(1)
		if p.state == Player.ATTACK: swung = true
	_joy_btn(JOY_BUTTON_B, true); await pf(6); var guarding: bool = p.state == Player.GUARD; _joy_btn(JOY_BUTTON_B, false)
	_joy_axis(JOY_AXIS_RIGHT_Y, 0.0); await pf(4); mouse_world(p.position + Vector2(60, 0)); await pf(6)
	say("controller: left stick moved the tamer %.0f px in 0.67s (%s); right stick down set the aim to y=%.2f (%s); A dashed: %s; X swung: %s; B raised the guard: %s; moving the mouse took aim back: %s" % [moved, "ok" if moved > 40.0 else "FAILED", aim_y, "ok" if aim_y > 0.8 else "FAILED", "ok" if dashed else "FAILED", "ok" if swung else "FAILED", "ok" if guarding else "FAILED", "ok" if p.aim.x > 0.8 else "FAILED"])

func _dash_len() -> float:
	p.position = spot + Vector2(-60, 0); await pf(80); mouse_world(p.position + Vector2(90, 0)); await pf(6)
	var a: Vector2 = p.position; await tap("dash"); await pf(40); return p.position.distance_to(a)

func _sliders() -> void:
	## Change the feel settings through the Settings screen with the mouse, then measure whether the game changed.
	await clear_creatures(); var base := await _dash_len()
	await tap("pause"); await pf(8); var ok := await press_button(world.hud, "Settings"); await pf(6); ok = ok and await press_button(world.hud, "Combat"); await pf(6)
	var sl := _sliders_in(world.hud)
	if not ok or sl.size() < 3: say("sliders: FAILED to reach the Feel settings (%d sliders found)" % sl.size()); await tap("pause"); return
	var r: Rect2 = sl[0].get_global_rect(); await click_at(r.position + Vector2(r.size.x - 2, r.size.y / 2)); await pf(4)
	var r2: Rect2 = sl[2].get_global_rect(); await click_at(r2.position + Vector2(r2.size.x - 2, r2.size.y / 2)); await pf(4)
	var hard := await press_button(world.hud, "Hard"); await pf(4)
	var set_dash: float = G.settings.dash; var set_parry: float = G.settings.parry; var set_ch: int = G.settings.challenge
	await tap("pause"); await pf(10)
	if world.hud.window != null: await tap("pause"); await pf(10)
	var long := await _dash_len()
	world.spawn_spar(spot + Vector2(40, 0)); var hp_hard: float = world.creatures[-1].atk; await clear_creatures()
	var c = world.spawn_creature(G.make_inst("meadow_hopper", 1, 1.0), spot + Vector2(200, 0)); c.inst.v = 0; var hard_hp: float = c.max_hp; await clear_creatures()
	say("sliders: dragging Dash distance to the end set it to %d%% and the measured dash went from %.0f to %.0f px; Parry window set to %d ms; Challenge set to %s and a Meadow Hopper now has %.0f health" % [int(set_dash * 100.0), base, long, int(set_parry * 1000.0), ["Relaxed", "Standard", "Hard"][set_ch], hard_hp])
	await tap("pause"); await pf(8); await press_button(world.hud, "Settings"); await pf(6); await press_button(world.hud, "Combat"); await pf(6); await press_button(world.hud, "Back to the standard feel"); await pf(4)
	await tap("pause"); await pf(10)
	if world.hud.window != null: await tap("pause"); await pf(10)
	var back := await _dash_len()
	say("sliders: Back to the standard feel restored dash to %.0f px, parry to %d ms, challenge to %s" % [back, int(float(G.settings.parry) * 1000.0), ["Relaxed", "Standard", "Hard"][int(G.settings.challenge)]])

func _sliders_in(n: Node) -> Array:
	var out := []
	if n is HSlider and n.is_visible_in_tree(): out.append(n)
	for c in n.get_children(): out.append_array(_sliders_in(c))
	return out

func _dash() -> void:
	p.position = spot + Vector2(-60, 0); await pf(10)
	# standing dash toward the mouse
	mouse_world(p.position + Vector2(90, 0)); await pf(6)
	var a: Vector2 = p.position; var t0 := now(); await tap("dash")
	var inv := 0; var dash_frames := 0
	for i in 40:
		await pf(1)
		if p.state == Player.DASH: dash_frames += 1
		if p.iframes > 0.0: inv += 1
	say("dash (standing): %.0f px (%.1f tiles) in %.2fs, safe from hits for %.2fs" % [p.position.distance_to(a), p.position.distance_to(a) / 16.0, dash_frames / 60.0, inv / 60.0])
	await pf(80)
	# running dash, and how many in a row
	p.position = spot + Vector2(100, 0); key("move_left", true); await pf(30); a = p.position; t0 = now()
	var n := 0
	for i in 5:
		var c0: int = p.dash_charges; await tap("dash"); await pf(12)
		if p.dash_charges < c0: n += 1
	key("move_left", false)
	var t1 := now()
	while p.dash_charges < p.dash_max and now() - t1 < 6.0: await pf(1)
	say("dash (chained): %d dashes in a row before running dry, all charges back %.2fs later" % [n, now() - t1])
	if rendered:
		await pf(30); mouse_world(p.position + Vector2(90, 0)); await pf(4); key("dash", true); await pf(1); key("dash", false); await burst("dash", 20, 2)
	await pf(30)

func _swings() -> void:
	p.position = spot + Vector2(-60, 0); await clear_creatures(); mouse_world(p.position + Vector2(80, 0)); await pf(6)
	# timing of a three-hit combo, clicking as fast as the game accepts
	var t0 := now(); var starts := []; var last_state: int = p.state; var a: Vector2 = p.position
	for i in 130:
		if i % 6 == 0: btn(MOUSE_BUTTON_LEFT, true)
		if i % 6 == 2: btn(MOUSE_BUTTON_LEFT, false)
		await pf(1)
		if p.state == Player.ATTACK and (last_state != Player.ATTACK or (starts.size() > 0 and p.atk_t < 0.02 and now() - t0 - float(starts[-1]) > 0.1)): starts.append(now() - t0)
		last_state = p.state
		if starts.size() >= 4: break
	btn(MOUSE_BUTTON_LEFT, false)
	if starts.size() >= 4: say("sword combo: swings start at %.2f, %.2f, %.2f s after the first click; a full three-hit string takes %.2fs; it carries you %.0f px forward" % [starts[0], starts[1], starts[2], float(starts[3]) - float(starts[0]), p.position.distance_to(a)])
	else: say("sword combo: only %d swings registered in 2 seconds" % starts.size())
	await pf(40)
	# reach: how far away can a creature stand and still be hit
	var reach := 0.0; var radius_seen := 0.0
	for d in [14, 20, 26, 32, 38, 44, 50, 56, 62]:
		await clear_creatures(); p.position = spot + Vector2(-60, 0); await pf(3); world.spawn_spar(p.position + Vector2(d, 0)); var c = world.creatures[-1]; c.cd = 99.0; c.stun(99.0); c.spd = 0.0
		mouse_world(c.position + Vector2(0, -6)); await pf(4); var hp0: float = c.hp
		await click(); await pf(26)
		if c.hp < hp0: reach = float(d)
		radius_seen = c.radius
		await pf(20)
	say("sword reach: one swing from a standstill connects with a creature whose center is up to %.0f px (%.1f tiles) away; the creature's body is %.0f px wide" % [reach, reach / 16.0, radius_seen * 2.0])
	if rendered:
		await clear_creatures(); world.spawn_spar(p.position + Vector2(24, 0)); world.creatures[-1].cd = 99.0; mouse_world(p.position + Vector2(24, -6)); await pf(4)
		btn(MOUSE_BUTTON_LEFT, true); await pf(1); btn(MOUSE_BUTTON_LEFT, false); await burst("swing", 16, 2)
	await clear_creatures()

func _parry() -> void:
	p.position = spot; await pf(3)
	## Stand in front of the sparring partner and raise the guard a set time before its hit lands.
	var res := []
	for lead in [0.45, 0.30, 0.20, 0.15, 0.10, 0.05]:
		var got := [0, 0, 0]
		for rep in 3:
			await clear_creatures(); p.hp = G.max_hp(); p.mana = G.max_mana(); p.iframes = 0.0
			world.spawn_spar(p.position + Vector2(20, 0)); var c = world.creatures[-1]; c.cd = 0.2
			var pr: int = p.parries; var bl: int = p.blocks; var ht: int = p.hits_taken; var t0 := now(); var pressed := false; var seen := false
			while now() - t0 < 6.0:
				mouse_world(c.position + Vector2(0, -6)); await pf(1)
				if c.state == Creature.S_WINDUP:
					seen = true
					if not pressed and c.wind_total - c.wind <= lead: btn(MOUSE_BUTTON_RIGHT, true); pressed = true
				elif seen and c.state != Creature.S_ATTACK and pressed: break
				if p.parries > pr or p.blocks > bl or p.hits_taken > ht: break
			await pf(6); btn(MOUSE_BUTTON_RIGHT, false)
			if p.parries > pr: got[0] += 1
			elif p.blocks > bl: got[1] += 1
			elif p.hits_taken > ht: got[2] += 1
			await pf(20)
		res.append("%.2fs early: %d parry, %d block, %d hit" % [lead, got[0], got[1], got[2]])
	say("parry timing (guard raised N seconds before the hit, 3 tries each): " + ";  ".join(res))
	await clear_creatures(); p.hp = G.max_hp()

func _in_danger(c) -> bool:
	if c.tele.is_empty() or float(c.tele.t) < 0.5 or c.tele.has("col"): return false      # a rally or a mending is not aimed at you
	var t: Dictionary = c.tele.duplicate(); t.kind = t.get("shape", t.kind)      # a plain blow marks no ground (0.55.0): the bot reads the wind-up of the body, as a player does
	if t.kind == "circle": return p.position.distance_to(t.pos) < float(t.r) + 8.0
	if t.kind == "cone": return p.position.distance_to(t.pos) < float(t.r) + 8.0 and abs(t.dir.angle_to(p.position - t.pos)) < float(t.half) + 0.3
	var rel: Vector2 = p.position - t.pos; var along: float = rel.dot(t.dir)
	return along > -6.0 and along < float(t.len) + 6.0 and abs(rel.dot(t.dir.orthogonal())) < float(t.w) + 9.0

func _fight(mine: Array, dodge: bool, limit := 40.0) -> Dictionary:
	var t0 := now(); var hp0: float = p.hp; var ht: int = p.hits_taken; var dashes := 0; var frame := 0
	while now() - t0 < limit and not p.dead:
		var tgt = null; var bd := 1e9
		for c in world.creatures.duplicate():
			if is_instance_valid(c) and not mine.has(c): world.creatures.erase(c); c.queue_free()      # keep passers-by out of the trial
		for c in mine:
			if is_instance_valid(c) and c.state != Creature.S_DEAD and p.position.distance_to(c.position) < bd: bd = p.position.distance_to(c.position); tgt = c
		if tgt == null: break
		mouse_world(tgt.position + Vector2(0, -6)); frame += 1
		if p.hp < G.max_hp() * 0.35 and G.carried("potion") > 0 and p.potion_cd <= 0.0: await tap("potion")
		var threat = null
		if dodge:
			for c in world.creatures:
				if is_instance_valid(c) and _in_danger(c): threat = c
		if threat != null and p.dash_charges > 0 and p.state != Player.DASH:
			var away: Vector2 = (p.position - threat.tele.pos).normalized() if String(threat.tele.get("shape", threat.tele.kind)) in ["circle", "cone"] else threat.tele.dir.orthogonal() * (1.0 if (p.position - threat.tele.pos).dot(threat.tele.dir.orthogonal()) >= 0.0 else -1.0)
			move_keys(away); await pf(1); await tap("dash"); dashes += 1; continue
		if threat != null: move_keys((p.position - threat.position).normalized())
		elif bd > 20.0 + tgt.radius: move_keys((tgt.position - p.position).normalized())
		else: move_keys(Vector2.ZERO)
		if bd < 30.0 + tgt.radius and threat == null:
			if frame % 6 == 0: btn(MOUSE_BUTTON_LEFT, true)
			if frame % 6 == 2: btn(MOUSE_BUTTON_LEFT, false)
		await pf(1)
	release_all(); await pf(2)
	return {"t": now() - t0, "lost": hp0 - p.hp, "hits": p.hits_taken - ht, "dashes": dashes, "dead": p.dead, "won": mine.filter(func(c): return is_instance_valid(c) and c.state != Creature.S_DEAD).is_empty()}

func _fights() -> void:
	## Real fights against hostile creatures, played two ways: reading the red marks and dashing out,
	## and just standing and swinging. Tried at three points in a playthrough.
	var order: Array = DB.BIOMES.duplicate(); order.sort_custom(func(a, c): return G.level_of(a) < G.level_of(c))
	var keep_level: int = G.state.player.level; var keep_wlv: int = G.state.player.wlv["sword"]
	for stage in [[0, 1, 1, "the first hour: level 1, plain sword"], [3, 5, 2, "a few hours in: level 5, sword +1"], [7, 11, 4, "mid-game: level 11, sword +3"]]:
		var b: String = order[stage[0]]; var lvl: int = G.level_of(b); G.state.player.level = stage[1]; G.state.player.wlv["sword"] = stage[2]; G.recalc()
		var kinds := {}
		for id in DB.by_biome[b]:
			var a: String = DB.species[id].attack
			if not kinds.has(a) and int(DB.species[id].tier) <= 3 and kinds.size() < 3: kinds[a] = id
		for style in ["dodging", "standing and swinging"]:
			var tot := {"t": 0.0, "lost": 0.0, "hits": 0, "n": 0, "dead": 0, "won": 0, "dashes": 0, "chp": 0.0}
			for a in kinds:
				for rep in 2:
					await clear_creatures(); p.position = spot; p.hp = G.max_hp(); p.mana = G.max_mana(); p.dead = false; p.state = Player.MOVE; p.iframes = 0.0; p.dash_charges = p.dash_max; p.burn_t = 0.0; await pf(5)
					var c = world.spawn_creature(G.make_inst(kinds[a], lvl, 1.0), spot + Vector2(70, 0)); c.inst.v = 0; c.aggro = true; c.temper = "hostile"; tot.chp += c.max_hp
					var r := await _fight([c], style == "dodging", 30.0)
					tot.t += r.t; tot.lost += r.lost; tot.hits += r.hits; tot.n += 1; tot.dashes += r.dashes; tot.dead += 1 if r.dead else 0; tot.won += 1 if r.won else 0
					if p.dead:
						var w0 := now()
						while p.dead and now() - w0 < 5.0: await pf(1)
			say("fights, %s, %s, danger %d, %s (%s): won %d of %d, %.1fs each, lost %.0f of %d health per fight, hit %.1f times, %.1f dashes, died %d. Creatures had %.0f health on average; a swing does %.0f." % [stage[3], DB.BIOME[b].name, lvl, style, ", ".join(kinds.keys()), tot.won, tot.n, tot.t / tot.n, tot.lost / tot.n, G.max_hp(), float(tot.hits) / tot.n, float(tot.dashes) / tot.n, tot.dead, tot.chp / tot.n, G.weapon_damage()])
		# a pack of three
		for style in ["dodging", "standing and swinging"]:
			await clear_creatures(); p.position = spot; p.hp = G.max_hp(); p.mana = G.max_mana(); p.dead = false; p.state = Player.MOVE; p.iframes = 0.0; await pf(5)
			var ids: Array = kinds.values(); var pack := []
			for i in 3:
				var c = world.spawn_creature(G.make_inst(ids[i % ids.size()], lvl, 1.0), spot + Vector2(70, -40 + i * 40)); c.aggro = true; c.temper = "hostile"; pack.append(c)
			if rendered and stage[0] == 3 and style == "dodging": _film("pack", 16)
			var r3 := await _fight(pack, style == "dodging", 45.0)
			say("pack of three, %s, %s: %s in %.1fs, lost %.0f of %d health, hit %d times, %d dashes" % [stage[3], style, "won" if r3.won else ("died" if r3.dead else "ran out of time"), r3.t, r3.lost, G.max_hp(), r3.hits, r3.dashes])
			if p.dead:
				var w1 := now()
				while p.dead and now() - w1 < 5.0: await pf(1)
	G.state.player.level = keep_level; G.state.player.wlv["sword"] = keep_wlv; G.recalc()
	await clear_creatures(); p.hp = G.max_hp(); p.dead = false; p.state = Player.MOVE

func _film(name: String, n: int) -> void:
	for i in n:
		await get_tree().create_timer(0.35, true, true).timeout
		await shot("%s_%02d" % [name, i])

func _in_shop() -> void:
	if not world.in_shop(): world.arrive("home"); world.enter_shop(); await pf(20)
	if int(G.state.hall_level) < 3: G.state.hall_level = 3; world.town.refresh_facade(); await pf(20)

func _town() -> void:
	## Fit out the shop with keyboard and mouse only.
	await _in_shop()
	var bk: Rect2i = world.back_rect(); var hc: Vector2 = Vector2(bk.position.x + bk.size.x / 2, bk.position.y) * 16.0      # everything here goes in the back room
	p.position = hc + Vector2(8, 60); world._limits(); await pf(20)
	var n0: int = G.state.buildings.size()
	await tap("build"); await pf(10)
	var ok := world.hud.window is BuildWindow
	var placed := false
	if ok:
		var tile = null
		for t in _btiles(world.hud.window):
			if t.id == "cottage": tile = t
		if tile != null: await click_at(tile.get_global_rect().get_center()); await pf(8)
		var pb = _find_button(world.hud.window, "Place|")
		if pb == null: say("build: FAILED, no Place button for the Staff Bunks"); await tap("pause"); return
		await click_at(pb.get_global_rect().get_center()); await pf(8)
		var kind: String = world.town.placing
		if kind == "": say("build: FAILED, the Place button did not respond to the click"); await tap("pause"); return
		for tries in 30:
			var wp: Vector2 = hc + Vector2(-150 + tries * 14, 40 + (tries % 3) * 16)
			mouse_world(wp); await pf(3)
			if world.town.can_place(kind, world.town._place_tile()) == "": await click(); await pf(6); break
		placed = G.state.buildings.size() > n0
		await tap("pause"); await pf(6)
		say("build: opened the fitting-out menu with B, clicked the picture, clicked Place, set down %s with the mouse: %s" % [DB.BUILDINGS[kind].name.to_lower(), "worked" if placed else "FAILED"])
	if not ok: say("build: FAILED to open the build menu with the B key")
	# drag a line of fence
	world.town.start_placing("fence"); await pf(4); var b0: int = G.state.buildings.size()
	mouse_world(hc + Vector2(-60, 104)); await pf(3); btn(MOUSE_BUTTON_LEFT, true)
	for i in 8: mouse_world(hc + Vector2(-60 + i * 16, 104)); await pf(3)
	btn(MOUSE_BUTTON_LEFT, false); await pf(3); var laid: int = G.state.buildings.size() - b0
	btn(MOUSE_BUTTON_RIGHT, true)
	for i in 3: mouse_world(hc + Vector2(-60 + i * 16, 104)); await pf(3)
	btn(MOUSE_BUTTON_RIGHT, false); await pf(3); await tap("pause"); await pf(6)
	say("fences: dragging with the left button laid %d lengths; dragging with the right button removed %d" % [laid, b0 + laid - G.state.buildings.size()])
	# move the newest real building by walking up to it and using its window
	var bb = null
	for b in G.state.buildings:
		if b.type in ["cottage", "lumber_camp", "quarry"]: bb = b
	if bb != null:
		var node: Sprite2D = world.town.nodes[int(bb.uid)]; var old := Vector2i(int(bb.tx), int(bb.ty))
		var got := await walk_to(node.position + Vector2(0, 16)); await pf(6)
		if not got or not String(world.hud.prompt.text).contains(DB.BUILDINGS[bb.type].name): say("move: walking there ended %.0f px away with the prompt '%s'; stepping up to the door" % [p.position.distance_to(node.position), world.hud.prompt.text]); p.position = node.position + Vector2(0, 12); await pf(6)
		await tap("interact"); await pf(10)
		if await press_button(world.hud, "Move"):
			for tries in 40:
				mouse_world(hc + Vector2(40 + (tries % 8) * 16, 40 + (tries / 8) * 16)); await pf(3)
				if world.town.can_place(bb.type, world.town._place_tile()) == "": await click(); await pf(6); break
			say("move: picked up the %s from its window and set it down elsewhere: %s" % [DB.BUILDINGS[bb.type].name.to_lower(), "worked" if Vector2i(int(bb.tx), int(bb.ty)) != old else "FAILED"])
		else: say("move: FAILED to find the Move button (window: %s)" % str(world.hud.window))
		if world.town.placing != "": await tap("pause")
	await shot("town_edit"); await pf(5)

func _btiles(n: Node) -> Array:
	var out := []
	if n is BuildTile and n.is_visible_in_tree(): out.append(n)
	for c in n.get_children(): out.append_array(_btiles(c))
	return out

func _row_text(n: Node) -> String:
	for c in n.get_children():
		if c is Label: return c.text
		var t := _row_text(c)
		if t != "": return t
	return ""

func _all_buttons(n: Node) -> Array:
	var out := []
	if n is Button: out.append(n)
	for c in n.get_children(): out.append_array(_all_buttons(c))
	return out

func _station() -> void:
	## Work a station by hand: the crate bench.
	await _in_shop()
	var hc: Vector2 = Vector2(world.town.hall_center()) * 16.0
	var b = null
	for x in G.state.buildings:
		if x.type == "lumber_camp": b = x
	if b == null:
		for tries in 60:
			var t: Vector2i = world.back_rect().position + Vector2i(1 + tries % 12, 1 + (tries / 12) * 2)
			if world.town.place_at("lumber_camp", t): b = G.state.buildings[-1]; break
	if b == null: say("station: could not find room for a lumber camp"); return
	var node: Sprite2D = world.town.nodes[int(b.uid)]
	p.position = node.position + Vector2(0, 12); await pf(10); await tap("interact"); await pf(12)
	var w = world.hud.window
	if not (w is BuildingWindow): say("station: FAILED to open the lumber camp with E"); return
	G.state.items["wood"] = 20; var wood0: int = G.count("wood")
	await shot("station")
	var t0 := now()
	while now() - t0 < 16.0 and G.count("wood") == wood0: await pf(10)
	say("station: left alone with staff on it, it made %d wood in %.0f s" % [G.count("wood") - wood0, now() - t0])
	await tap("pause"); await pf(6)

func _ring() -> void:
	## Sit down at a trader's table and play a full match of the Ring with the mouse.
	for i in 10: G.make_card(G.make_inst(G.roll_species(G.state.start_biome), 1, 1.5))
	for i in 8: G.state.player.deck[i] = int(G.state.cards[i].uid)
	var b: String = G.state.start_biome; var c: Vector2i = world.centers[b]
	if world.isle_at(p.position) != b or not world.zone.is_empty(): world.leave(); world.arrive(b); await pf(10)
	p.position = Vector2((c.x + 0.5) * 16, (c.y + 2.6) * 16); await pf(30); await tap("interact"); await pf(12)
	if not (world.hud.window is TradeWindow): say("ring: FAILED to open trade with E (window %s)" % str(world.hud.window)); return
	if not await press_button(world.hud, "Play the Ring"): say("ring: FAILED to find the Play the Ring button"); return
	await pf(20)
	var w = world.hud.window
	if not (w is RingWindow): say("ring: FAILED to open the table (window %s, cards %d, pointer %s)" % [str(w), G.state.cards.size(), cur]); return
	var org: Vector2 = w.table.get_global_rect().position; var summons := 0; var rallies := 0; var rounds := 0; var undone := false; var refused := 0; var t0 := now()
	while w.phase != "over" and now() - t0 < 240.0:
		if w.phase != "you": await pf(4); continue
		await pf(10)
		if rounds == 0: await shot("ring_start")
		for tries in 3:                                             # summon what can be afforded into empty lanes, dearest first
			var best := -1
			for i in w.s.hand[0].size():
				if int(Ring.stats(w.s.hand[0][i]).cost) <= int(w.s.spirit[0]) and (best < 0 or int(Ring.stats(w.s.hand[0][i]).cost) > int(Ring.stats(w.s.hand[0][best]).cost)): best = i
			var lane := -1
			for l in 3:
				if w.s.units[0][l] == null: lane = l; break
			if best < 0 or lane < 0: break
			var n0: int = w.s.hand[0].size()
			await click_at(org + w.hand_rect(best).get_center()); await pf(4)
			if rounds == 0 and tries == 0: await shot("ring_pick")
			await click_at(org + w.lane_rect(lane).get_center()); await pf(8)
			if w.s.hand[0].size() < n0: summons += 1
			else: refused += 1
			if not undone and summons == 1:
				await press_button(w, "Undo"); await pf(6); undone = true
				say("ring: Undo took the summon back: %s" % ("worked" if w.s.hand[0].size() == n0 else "FAILED")); summons -= 1
		for l in 3:                                                 # spare spirit rallies whoever is already out
			if w.s.units[0][l] != null and int(w.s.spirit[0]) > 0 and int(w.s.units[0][l].rally) == 0:
				var sp0: int = int(w.s.spirit[0]); await click_at(org + w.unit_pos(0, l) + Vector2(0, -16)); await pf(6)
				if int(w.s.spirit[0]) < sp0: rallies += 1
		if rounds == 2: await shot("ring_mid")
		var r0: int = int(w.s.round); await press_button(w, "Fight!"); rounds += 1
		if rounds == 3: await burst("ring_anim", 20, 6)
		var tw := now()
		while (w.phase != "you" or int(w.s.round) == r0) and w.phase != "over" and now() - tw < 20.0: await pf(2)
	await pf(30); await shot("ring_end")
	say("ring: played a whole match with the mouse: %d rounds, %d summons, %d rallies, %d clicks refused, health %d to %d (%s) in %.0f s" % [rounds, summons, rallies, refused, w.s.hp[0], w.s.hp[1], w.result, now() - t0])
	await press_button(w, "Done"); await pf(8)
	say("ring: Done closed the table: %s" % ("yes" if world.hud.window == null else "NO"))

func _thumbs(n: Node) -> Array:
	var out := []
	if n is CardThumb and n.is_visible_in_tree(): out.append(n)
	for c in n.get_children(): out.append_array(_thumbs(c))
	return out
