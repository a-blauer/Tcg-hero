extends RefCounted
# the stage for the film: helpers every scene uses
var pk; var main; var w; var p; var hud; var d; var tr
func fr() -> int: return Engine.get_process_frames()
var scene_ := ""; var scene_at := 0
func mark(nm: String, on: bool) -> void:
	print("HARV CUT %s %s %d" % [nm, "in" if on else "out", fr()]); scene_ = nm if on else ""; scene_at = fr()
# --- only what is wanted is drawn (everything else goes by in the dark, eight times as fast): WIN=scene:from-to,scene:from-to (pictures after the scene begins)
func windows() -> void:
	var W := {}
	for q in OS.get_environment("WIN").split(",", false): var a := q.split(":"); var b := a[1].split("-"); W.get_or_add(a[0], []).append([int(b[0]), int(b[1])])
	var vp: Viewport = pk.get_tree().root; var on := true
	while is_instance_valid(vp):
		var n := fr() - scene_at + 1; var want_: bool = scene_ != "" and W.has(scene_) and (W[scene_] as Array).any(func(r): return n >= int(r[0]) - 1 and n <= int(r[1]) + 1)
		if want_ != on: on = want_; vp.canvas_cull_mask = 0xFFFFFFFF if on else 0
		await pk.get_tree().process_frame
func ev(nm: String) -> void: print("HARV EV %s %d" % [nm, fr()])
func want(nm: String) -> bool: var s := OS.get_environment("SCENES").split(",", false); return s.is_empty() or s.has(nm)
func wait(t: float) -> void: await pk.wait(t)
func frame() -> void: await pk.get_tree().process_frame
func phys() -> void: await pk.get_tree().physics_frame
# --- what is on the screen besides the picture
func bare(on := true) -> void:
	## Nothing on the screen but the world.
	hud.root.visible = not on
func quiet() -> void:
	## The usual display, without notes, goals and hints.
	hud.root.visible = true
	for b in [hud.toasts, hud.quest_panel, hud.tip_box, hud.feed_box, hud.pdock_box, hud.status_lbl]: b.modulate.a = 0.0
	hud.prompt_row.modulate.a = 0.0
# --- a hand on the mouse: moves with an easy start and stop, never in a dead straight line
var at := Vector2(320, 180)
var warp := false              # the screen's own mouse comes along too, where the game asks where it is (a piece of furniture being placed)
var ptr: Sprite2D               # the pointer: the game draws it where the screen's own mouse is, and that one stands still while a film is made, so the hand here carries one of its own
func hand(on := true) -> void:
	main.cursor.visible = false
	if ptr == null: ptr = Sprite2D.new(); ptr.centered = false; ptr.texture = DB.t("ui/cursor"); ptr.z_index = 100; main.cursor.get_parent().add_child(ptr)
	ptr.visible = on; ptr.position = at
func _send(q: Vector2, btn := -1, down := false) -> void:
	var k: float = float(DisplayServer.window_get_size().x) / 640.0; var e: InputEvent
	if btn < 0: e = InputEventMouseMotion.new(); e.relative = (q - at) * k; e.button_mask = held_mask
	else: e = InputEventMouseButton.new(); e.button_index = btn; e.pressed = down; held_mask = 1 if down else 0; e.button_mask = held_mask
	e.position = q * k; e.global_position = q * k; at = q; if ptr != null: ptr.position = q
	if warp: Input.warp_mouse(q * k)
	Input.parse_input_event(e); Input.flush_buffered_events()
var held_mask := 0
func glide(to_: Vector2, secs := 0.35, bend := 0.08) -> void:
	var a := at; var n := maxi(1, int(secs * 30.0)); var side: Vector2 = (to_ - a).orthogonal() * bend
	for i in range(1, n + 1): var u := float(i) / n; var e := u * u * (3.0 - 2.0 * u); _send(a.lerp(to_, e) + side * sin(u * PI)); await frame()
func click(hold_ := 0.07) -> void: _send(at, 1, true); await wait(hold_); _send(at, 1, false); await frame()
func press_() -> void: _send(at, 1, true); await frame()
func release_() -> void: _send(at, 1, false); await frame()
func spot(c: Control) -> Vector2: var r := c.get_global_rect(); return r.get_center()
func btn(root: Node, text: String) -> Button:
	for b in root.find_children("*", "Button", true, false): if (b as Button).is_visible_in_tree() and String(b.text).strip_edges().begins_with(text): return b
	return null
# --- the hero
func keys(v: Vector2) -> void:
	for q in [["move_right", v.x > 0.3], ["move_left", v.x < -0.3], ["move_down", v.y > 0.3], ["move_up", v.y < -0.3]]:
		if q[1]: Input.action_press(q[0])
		else: Input.action_release(q[0])
func put(q: Vector2) -> void: p.position = q; p.vel = Vector2.ZERO; p.knock = Vector2.ZERO; w._limits(); w._update_chunks(true); w.cam.reset_smoothing()
func setup(k) -> void:
	pk = k; if OS.get_environment("WIN") != "": windows()
	main = pk.main; w = main.world; p = w.player; hud = main.hud; d = w.dig; hud.close_window(false); G.set_meta("bot", 1); G.settings["music"] = 0.0; G.settings_changed.emit(); G.state.town_name = "The Tame Deck"; w.spawn_t = 99999.0; G.state["tips"] = []; seed(7)
	G.state.gold = 48210; G.state["rep"] = 9000; G.state["charts"] = [1, 2, 3]; G.state["news380"] = null; G.state.erase("news380")
	for id in DB.ITEM_ORDER: G.state.items[id] = 600
	for o in Ranks.OPENS: pass
