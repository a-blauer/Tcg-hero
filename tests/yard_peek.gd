extends Node
## Pictures and checks of the practice yard: godot --path . -- --yard --yard-peek (into PEEK_DIR).
var yd
func wait(s: float) -> void: await get_tree().create_timer(s).timeout
func shot(n: String) -> void: await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("%s/%s.png" % [OS.get_environment("PEEK_DIR"), n])
func _ready() -> void:
	yd = get_parent().get_node("Yard"); var p = yd.p; var pn = yd.panel; print("HARV up in %d ms" % Time.get_ticks_msec()); await wait(0.6); await shot("y_made")
	for q in [pn.frame, pn.list, pn.scroll, pn.about, pn.list.get_child(0), pn.list.get_child(0).get_child(0)]: print("HARV w ", q.get_class(), " ", q.size.x, " min ", q.get_combined_minimum_size().x)
	pn.turn("made"); await wait(0.2)
	print("HARV cuts ", UIKit.cuts(pn), " spills ", UIKit.spills(pn))
	# a zone weapon just used: its price, its wait, and the bar
	for q in ["desert:1", "volcanic:4"]:
		pn.turn("zones"); yd.take(q); pn.fill(); await wait(0.3); yd.p.position = yd.mid + Vector2(8, -6); yd.p.auto_aim = Vector2.RIGHT; Input.action_press("special"); await wait(0.1); Input.action_release("special"); await wait(0.55); await shot("y_cd_" + q.replace(":", "_")); await wait(0.6); yd.p.auto_aim = Vector2.ZERO
	for pg in ["zones", "skills", "talents", "mods", "yard"]: pn.turn(pg); await wait(0.25); await shot("y_" + pg); print("HARV ", pg, " cuts ", UIKit.cuts(pn), " spills ", UIKit.spills(pn))
	pn.turn("made")
	# every weapon taken up, and one blow of it
	var bad := []
	for id in (DB.WEAPON_ORDER.map(func(t): return "%s_4" % t) + DB.ZONE_ORDER.reduce(func(a, z): return a + DB.zone_weapon_ids(z), [])) if not "--quick" in OS.get_cmdline_user_args() else ["bow_4"]:
		yd.take(String(id)); p.position = yd.mid + Vector2(36, -6); p.auto_aim = Vector2.RIGHT; p.aim = Vector2.RIGHT; pn.tell(); await get_tree().physics_frame; p.buffered = 0.2; var n := 0
		while yd.total <= 0.0 and n < 90: n += 1; await get_tree().physics_frame
		if yd.in_hand() != String(id) or yd.total <= 0.0: bad.append(id)
		var cu: Array = UIKit.cuts(pn); if not cu.is_empty(): print("HARV cut ", id, " ", cu)
		if pn.about.get_combined_minimum_size().y > 135.0: print("HARV tall ", id, " ", pn.about.get_combined_minimum_size().y)
	print("HARV weapons that did nothing: ", bad)
	bad = []
	for id in DB.SKILLS:
		if not DB.SKILLS[id].active or "--quick" in OS.get_cmdline_user_args(): continue
		yd.learn(id, 3); G.bind_skill(id, 0); p.position = yd.mid + Vector2(-28 if id in ["starfall", "vines"] else 30, -6); p.state = Player.MOVE; await wait(0.5); yd.reset_meter(); p.auto_aim = Vector2.RIGHT; p.aim = Vector2.RIGHT
		if not p.try_skill(0): bad.append(id)
		await wait(2.6 if id in ["wolf", "totem", "vines"] else 1.6); if id in ["starfall", "vines", "stampede"]: await shot("s_" + id)
		print("HARV ability ", id, " did ", roundi(yd.total))
	print("HARV abilities that did not go off: ", bad); p.auto_aim = Vector2.ZERO
	for i in 6: yd.send(i); await wait(0.8); if i == 2: await shot("y_foes")
	await wait(2.0); await shot("y_foes2"); yd.clear_foes(); await wait(0.3); print("HARV left ", yd.world.creatures.size())
	pn.toggle(); yd.hud.visible = false; get_parent().cursor.visible = false; yd.take("staff_4"); yd.p.position = yd.mid + Vector2(-50, 24); yd.send(0); yd.send(1); await wait(0.9); var hi: Vector2 = yd.mid + Vector2(-50, 24); yd.p.position = hi; yd.p.auto_aim = Vector2(1, -0.12).normalized(); yd.p.aim = yd.p.auto_aim; yd.p.arms.fought = 0.0; yd.p.state = Player.MOVE; yd.p._heavy(); var at: float = yd.now_t
	while yd.now_t - at < 1.6 and yd.best < 200.0: await RenderingServer.frame_post_draw
	await wait(0.06); await shot("poster"); yd.hud.visible = true; yd.clear_foes(); yd.p.auto_aim = Vector2.ZERO; pn.toggle()
	pn.plus = 3; pn.mods = ["burn", "poison", "keen"]; pn.powers = {"wave": 2, "decoy": 1}; yd.wear(pn.powers); pn.page = "mods"; pn._remake(); await wait(0.3); await shot("y_mods2"); pn.toggle(); await wait(0.3); await shot("y_shut"); pn.toggle()
	for q in [[Vector2(80, 280), 0], [Vector2(416, 286), 1]]: var e := InputEventScreenTouch.new(); e.pressed = true; e.index = q[1]; e.position = q[0] * get_viewport().get_final_transform().get_scale() + get_viewport().get_final_transform().origin; Input.parse_input_event(e)
	await wait(0.4); await shot("y_touch"); print("HARV touch on ", yd.touch.on, " tilt ", yd.touch.tilt, " held ", yd.touch.held, " did ", yd.total); get_tree().quit()
