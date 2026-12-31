extends RefCounted
# How things are held: a row for each side (E SE S SW W NW N NE), a column for each moment: at rest, two steps of a walk, drawn back, three moments of the first blow, after it.
#   PEEK_DIR=/tmp/holds xvfb-run ... godot --path . -- --peek --only=ext --file=dev_tools/holds/holds.gd --items=dagger:3,axe,meadow:1 --out=NAME [--cols=rest] [--walk=1] [--look=hair:slick,beard:long]
# --cols=rest leaves the blow out; --walk=1 takes four moments of the walk. Then sheet.py (all eight sides) or big.py (a few, large) puts them side by side.
const DIRS := [Vector2(1, 0), Vector2(1, 1), Vector2(0, 1), Vector2(-1, 1), Vector2(-1, 0), Vector2(-1, -1), Vector2(0, -1), Vector2(1, -1)]
const HALF := Vector2(31, 38)
func arg(n: String, d: String) -> String:
	for a in OS.get_cmdline_user_args(): if a.begins_with("--%s=" % n): return a.get_slice("=", 1)
	return d
func run(pk) -> void:
	var hud = pk.main.hud; var w: World = hud.world; var p = w.player; var out := arg("out", "hold"); var only_rest: bool = arg("cols", "") == "rest"
	if w.in_shop(): w.leave() if w.has_method("leave") else null
	if arg("look", "") != "":
		var lk: Dictionary = Looks.fix(G.state.player.get("look", {})); for q in arg("look", "").split(","): lk[q.get_slice(":", 0)] = q.get_slice(":", 1)
		p.set_look(lk)
	await pk.wait(0.4); G.state.time = DB.DAY_LEN * 0.45; hud.visible = false; w.spawn_t = 99999.0; G.state.player.level = 60; G.recalc()
	p.position += Vector2(0, 46); await pk.wait(0.4)
	var back := ColorRect.new(); back.color = Color("8f9a78"); back.size = Vector2(170, 170); back.position = Vector2(-85, -100); back.z_index = -3; back.show_behind_parent = true; p.add_child(back); p.move_child(back, 0)
	p.set_physics_process(false); for q in pk.get_tree().get_nodes_in_group("folk"): q.visible = false
	for cc in w.creatures: if is_instance_valid(cc): cc.queue_free()
	w.creatures.clear(); w.cam.reset_smoothing(); await pk.wait(0.2)
	for it in arg("items", "axe:1").split(","):
		var cols := []; var sheet: Image = null; var n_c := 0
		for di in 8:
			var ad: Vector2 = (DIRS[di] as Vector2).normalized(); var shots := []
			_take(p, it); _rest(p, ad); shots.append(await _grab(pk, w, p))
			var far := 1 if only_rest else 2
			if arg("walk", "") != "":
				for k in 4:                                                # four moments of a walk
					_rest(p, ad); p.state = Player.MOVE; p.stuck_t = 0.0; p.gait = 0.25 * k; p.gait_at = p.position; p.vel = ad * 44.0; p._animate(0.0, ad); shots.append(await _grab(pk, w, p))
			else:
				for k in far: p.state = Player.MOVE; p._animate(0.12, ad); shots.append(await _grab(pk, w, p))
			if not only_rest:
				_rest(p, ad); p.combo = 0; p.since_dash = 9.0; p.reload = 0.0; p.ammo = 9
				if p.tool != "": var tl: String = p.tool; p._begin_tool_swing(tl)
				else: p._begin_attack()
				p.knock = Vector2.ZERO; var wd: float = p.atk_wind; var a1: float = float(p.atk[1]); var a2: float = float(p.atk[2])
				for t in [-wd * 0.1, a1 * 0.12, a1 * 0.35, a1, a1 + a2 * 0.9]: p.atk_t = t; p.state = Player.ATTACK; p._animate(0.0, Vector2.ZERO); shots.append(await _grab(pk, w, p))
				p.state = Player.MOVE
			if sheet == null: sheet = Image.create(shots[0].get_width() * shots.size(), shots[0].get_height() * 8, false, Image.FORMAT_RGBA8)
			for i in shots.size(): (shots[i] as Image).convert(Image.FORMAT_RGBA8); sheet.blit_rect(shots[i], Rect2i(Vector2i.ZERO, shots[i].get_size()), Vector2i(i * shots[0].get_width(), di * shots[0].get_height()))
		sheet.save_png(OS.get_environment("PEEK_DIR") + "/%s_%s.png" % [out, it.replace(":", "_")]); print("HARV ", it, " ", sheet.get_size())
	print("HARV done"); pk.get_tree().quit()
func _take(p, it: String) -> void:
	var k := it.get_slice(":", 0); var g := int(it.get_slice(":", 1)) if ":" in it else 1; p.state = Player.MOVE
	if k in ["axe", "pick", "sickle"]: G.state.player["tools"] = g; p._take_tool(k); return
	p._put_tool_away()
	if DB.ZONE_WEAPONS.has(k): G.state.player["zhand"] = ""; G.state.player["zw"] = [it]; G.state.player.erase("stored"); G.take_zw(it)
	else:
		G.state.player["zhand"] = ""
		if not G.state.player.owned.has(k): G.state.player.owned.append(k)
		G.state.player.wlv[k] = g; G.state.player.weapon = k
	p.refresh_weapon()
func _rest(p, ad: Vector2) -> void:
	p.auto_aim = ad; p.aim = ad; p.state = Player.MOVE; p.calm_t = 0.0; p.buffered = 0.0; p.hurt_t = 0.0; p.tool_hold = 5.0; p.iframes = 0.0; p.arms.fought = 9.0; p.vel = Vector2.ZERO; p.trail.visible = false if p.trail != null else false; p.smear_t = 9.0; p.edge_at = -9.0; p._animate(0.0, Vector2.ZERO); p._animate(0.0, Vector2.ZERO)
func _grab(pk, w, p) -> Image:
	Input.warp_mouse(Vector2(1270, 710))
	for q in w.ents.get_children(): if q != p and q is CanvasItem: q.visible = false
	await RenderingServer.frame_post_draw; await RenderingServer.frame_post_draw
	var im: Image = pk.get_viewport().get_texture().get_image(); var c := Vector2i(Vector2(im.get_size()) * 0.5 + (p.position + Vector2(0, -9) - w.cam.get_screen_center_position()) * 2.0)
	return im.get_region(Rect2i(c.x - int(HALF.x) * 2, c.y - int(HALF.y) * 2, int(HALF.x) * 4, int(HALF.y) * 4))
