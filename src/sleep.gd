class_name Sleep
extends Control
## The night. 1.7.0: your room over the shop: you are asleep under the quilt, the moon crosses the window; then the light comes up, you are
## out of bed, and the calendar on the wall has turned to the new day. How the shop did yesterday is on the note under the shelf. A click or
## a key moves the morning along.

var hud
var late := false               # you did not go to bed: it is 2 am and you have dropped where you stood
var t := 0.0
var done := false
var out := {}
var fig: Node2D                 # you, up and dressed
var head: ImageTexture          # and asleep
const LEN := 5.4
const DAWN := 2.3               # when the new day begins

func _ready() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT); process_mode = Node.PROCESS_MODE_ALWAYS; mouse_filter = Control.MOUSE_FILTER_STOP; theme = DB.theme
	var w := [0, 0, 0]; var i := 0
	for sl in ["body", "head", "feet"]: var gid := G.worn(sl); w[i] = DB.gear_art(DB.gear_no(gid)) if gid != "" and DB.gear_no(gid) >= 100 else (DB.gear_no(gid) if gid != "" else 0); i += 1
	fig = Looks.figure(Looks.fix(G.state.player.get("look", {})), w, true); fig.position = Vector2(414, 316); fig.scale = ZOOM; fig.modulate.a = 0.0; add_child(fig); Looks.pose(fig, 17)
	head = sleeper(Looks.fix(G.state.player.get("look", {})))
	get_tree().paused = true; Sfx.play("ui_close", 0.5)

func _input(e: InputEvent) -> void:
	if t > DAWN + 0.9 and t < LEN - 0.5 and ((e is InputEventMouseButton and e.pressed) or (e is InputEventKey and e.pressed and not e.echo)): t = LEN - 0.5; get_viewport().set_input_as_handled()

func _process(dt: float) -> void:
	t += dt
	if t >= DAWN and not done: done = true; out = hud.world.bed(late); Sfx.play("ui_open", 0.5)
	if t >= LEN: get_tree().paused = false; hud.world.sleeping = false; queue_free(); return
	fig.modulate.a = clampf((t - DAWN - 0.25) / 0.4, 0.0, 1.0) * clampf((LEN - t) / 0.45, 0.0, 1.0); queue_redraw()

const NIGHT := [Color("0d0c24"), Color("161438"), Color("1a1c59"), Color("232750"), Color("2b3e83")]
const DAWN_SKY := [Color("6ea2c9"), Color("92c1e0"), Color("cfedfb"), Color("fee5b9"), Color("f0c187")]
const ZOOM := Vector2(2, 2)     # 1.13.2: the room is drawn to the measure of the people in it, and seen from close by: every pixel of it is two wide, theirs too
func _sky(k: float) -> void:
	## What is outside the window: bands of sky, the moon going over (or the sun coming up), and the roofs across the lane.
	for i in 21:
		var y := 15.0 + i * 3.0; var b := clampf(i / 20.0 * 4.0, 0.0, 3.999); var n: Color = NIGHT[int(b)].lerp(NIGHT[int(b) + 1], snappedf(b - int(b), 0.25)); var d: Color = DAWN_SKY[int(b)].lerp(DAWN_SKY[int(b) + 1], snappedf(b - int(b), 0.25)); draw_rect(Rect2(116, y, 90, 3), n.lerp(d, k))
	if k < 1.0:
		for i in 16: var s := hash(i * 91 + 3); draw_rect(Rect2(119 + s % 84, 19 + (s / 200) % 30, 1, 1), Color(0.82, 0.88, 1.0, (1.0 - k) * (0.4 + 0.6 * absf(sin(t * 1.6 + i)))))
		var m := clampf(t / (DAWN + 0.6), 0.0, 1.0); var c := Vector2(130 + 62.0 * m, 42.0 - sin(m * PI) * 14.0).round()
		FxDraw.disc(get_canvas_item(), c, 8, 8, Color(0.7, 0.78, 1.0, 0.10 * (1.0 - k)))
		for dy in range(-5, 6):
			for dx in range(-5, 6):
				if dx * dx + dy * dy <= 27 and not (dx - 3) * (dx - 3) + (dy + 1) * (dy + 1) <= 18: draw_rect(Rect2(c.x + dx, c.y + dy, 1, 1), Color(Color("f9f5fd") if dx + dy < -2 else Color("d1ced2"), 1.0 - k))
	if k > 0.0: var sy := roundf(74.0 - 18.0 * clampf((t - DAWN) / 1.6, 0.0, 1.0)); FxDraw.disc(get_canvas_item(), Vector2(178, sy), 12, 12, Color(1, 0.9, 0.6, 0.25 * k)); FxDraw.disc(get_canvas_item(), Vector2(178, sy), 7, 7, Color(1, 0.96, 0.8, k))
	for h in [[114, 20, 60, "a"], [132, 16, 65, "b"], [147, 24, 58, "a"], [171, 18, 64, "b"], [189, 22, 57, "a"]]:
		var x := float(h[0]); var w := float(h[1]); var y := float(h[2]); var wall := Color("201f3c").lerp(Color("e6d3b0") if h[3] == "a" else Color("c9b08a"), k); var roof := Color("17142c").lerp(Color("4066b2") if h[3] == "a" else Color("b8443c"), k)
		draw_rect(Rect2(x, y, w, 24), wall); var up := int(w * 0.42)
		for r in up: var half := roundf((w / 2.0 + 2.0) * (r + 1.0) / up); draw_rect(Rect2(x + w / 2.0 - half, y - up + r, half * 2.0, 1), roof)
		if k < 0.6 and int(x) % 3 != 1 and t < 1.0 + fmod(x, 5.0) * 0.2: draw_rect(Rect2(x + roundf(w * 0.4), y + 5, 3, 4), Color("ffdc78"))      # the last windows go out one by one

static func sleeper(look: Dictionary) -> ImageTexture:
	## Your head on the pillow, looking up at the ceiling with your eyes shut: the side view of it laid on its back. The hat and the glasses are off.
	var lk: Dictionary = look.duplicate(); lk["hat"] = "none"; lk["eyewear"] = "none"
	var im: Image = Looks.baked(lk, [0, 0, 0], false).get_image().get_region(Rect2i(0, 0, 32, 20)); var skin := im.get_pixel(20, 14); var white := im.get_pixel(18, 14); var dark := Color("1f1a28")
	if white.get_luminance() > 0.88 and white.s < 0.12 or im.get_pixel(18, 13).get_luminance() < 0.16:      # (long bangs can cover it)
		for y in [13, 14, 15]:
			for x in [17, 18, 19]:
				var c := im.get_pixel(x, y)
				if x > 17 or c.get_luminance() < 0.16: im.set_pixel(x, y, skin)
		for x in [18, 19, 20]: im.set_pixel(x, 15 if x < 20 else 14, dark)
	im.rotate_90(COUNTERCLOCKWISE); return ImageTexture.create_from_image(im)

func _text(f: Font, at: Vector2, words: String, w: float, size: int, col: Color, al := HORIZONTAL_ALIGNMENT_CENTER, edge := 6) -> void:
	if edge > 0: draw_string_outline(f, at, words, al, w, size, edge, Color(0.08, 0.05, 0.10, col.a))
	draw_string(f, at, words, al, w, size, col)

func _draw() -> void:
	var a: float = clampf(minf(t, LEN - t) / 0.45, 0.0, 1.0); var k := smoothstep(0.0, 1.0, clampf((t - DAWN + 0.25) / 0.9, 0.0, 1.0)); var f: Font = DB.fonts["Jersey15-Regular"]; var f2: Font = DB.fonts["Jersey10-Regular"]
	draw_set_transform(Vector2.ZERO, 0.0, ZOOM); _sky(k); draw_texture(DB.t("ui/sleep_night"), Vector2.ZERO)
	if k > 0.0: draw_texture(DB.t("ui/sleep_day"), Vector2.ZERO, Color(1, 1, 1, k))
	# you, on your back under the quilt; it rises and falls, and is thrown back once you are up
	if head != null and k < 1.0: draw_texture(head, Vector2(114, 104), Color(0.62, 0.62, 0.86).lerp(Color.WHITE, k * 0.8) * Color(1, 1, 1, 1.0 - k))
	var br := int(t * 0.8) % 2; var q0 := Rect2(133, 112, 34, 30)
	draw_texture_rect_region(DB.t("ui/sleep_quilt_night"), q0, Rect2(0, br * 30, 34, 30), Color(1, 1, 1, 1.0 - k)); if k > 0.0: draw_texture_rect_region(DB.t("ui/sleep_quilt_day"), q0, Rect2(0, 60, 34, 30), Color(1, 1, 1, k))
	var wick := Vector2(91, 118); if t < 0.7: FxDraw.disc(get_canvas_item(), wick, 17, 17, Color(1, 0.75, 0.35, 0.10)); FxDraw.disc(get_canvas_item(), wick, 10, 10, Color(1, 0.8, 0.4, 0.14)); draw_rect(Rect2(wick.x - 1, wick.y - 3, 2, 4), Color("f6a63a")); draw_rect(Rect2(wick.x - 1, wick.y - 1, 1, 2), Color("fff6d8"))      # the candle, before it is snuffed
	elif t < 1.7: draw_rect(Rect2(roundf(wick.x + sin(t * 6.0) * 1.0), roundf(wick.y - (t - 0.7) * 11.0), 1, 2), Color(0.8, 0.8, 0.9, 0.5 * (1.7 - t)))
	var cal := DB.t("ui/sleep_calendar"); var dim := Color(0.55, 0.52, 0.74).lerp(Color.WHITE, k); draw_texture(cal, Vector2(246, 12), dim); draw_set_transform(Vector2.ZERO)
	if k < 0.4:                                                        # z, z, z
		for i in 3: var z := fposmod(t * 0.5 + i * 0.33, 1.0); _text(f, Vector2(264 + z * 20 + sin(z * 9.0) * 3.0, 214 - z * 44).round(), "z", 24, 14 + int(z * 9.0), Color(0.82, 0.88, 1.0, sin(z * PI) * (1.0 - k)), HORIZONTAL_ALIGNMENT_LEFT, 4)
	# the calendar turns
	var day := int(G.state.day)
	draw_string(f, Vector2(492, 45), "Day", HORIZONTAL_ALIGNMENT_CENTER, 76, 15, Color(UIKit.CREAM * dim, 1.0)); draw_string(f, Vector2(492, 94), str(day), HORIZONTAL_ALIGNMENT_CENTER, 76, 44 if day < 100 else 34, Color(UIKit.INK, 1.0))
	if done and t < DAWN + 0.75: var q := (t - DAWN) / 0.75; draw_set_transform(Vector2(492, 50) + Vector2(q * 26.0, q * q * 210.0), q * 1.1, Vector2(2, 2.0 - q * 0.7)); draw_texture_rect_region(cal, Rect2(1, 0, 36, 29), Rect2(1, 13, 36, 29), Color(dim, 1.0 - q)); draw_set_transform(Vector2(492, 50) + Vector2(q * 26.0, q * q * 210.0), q * 1.1, Vector2(1, 1.0 - q * 0.35)); draw_string(f, Vector2(1, 42), str(day - 1), HORIZONTAL_ALIGNMENT_CENTER, 74, 44 if day <= 100 else 34, Color(UIKit.INK, 1.0 - q)); draw_set_transform(Vector2.ZERO)
	var low := clampf(t / 0.5, 0.0, 1.0) if not done else clampf((t - DAWN - 0.45) / 0.35, 0.0, 1.0)      # 1.17.0: the words stood on a patterned rug: the foot of the picture darkens behind them
	for y0 in 18: draw_rect(Rect2(0, 288 + y0 * 4, 640, 4), Color(0.07, 0.05, 0.11, low * 0.72 * smoothstep(0.0, 1.0, minf(1.0, (y0 + 1) / 8.0))))
	if not done: _text(f, Vector2(0, 330), "You are so tired that you fall asleep on the spot." if late else "Good night", 640, 26, Color(0.86, 0.91, 1.0, clampf(t / 0.5, 0.0, 1.0)))
	else:
		var b := clampf((t - DAWN - 0.45) / 0.35, 0.0, 1.0); var y: Dictionary = G.state.get("yesterday", {})
		if not y.is_empty() and b > 0.0:                               # yesterday, on a note pinned under the shelf
			var rows := [["Cards sold", str(int(y.get("sold", 0)))], ["Gold earned", Coin.s(int(y.get("gold", 0)))], ["Customers lost", str(int(y.get("lost", 0)))], ["Reputation", "%+d" % int(y.get("rep", 0))]]
			var out_n: int = Crew.unpaid().size(); var crew_n: int = G.hands(); var at := Vector2(34, 156); draw_style_box(UIKit.piece("note", 8, 8, 8, 8, 0, 0, 0, 0), Rect2(at, Vector2(147, 97 + (19 if crew_n > 0 else 0) + (15 if out_n > 0 else 0)))); draw_texture(UIKit.kit("pin_red"), at + Vector2(66, -3)); draw_string(f, at + Vector2(12, 21), "Yesterday", HORIZONTAL_ALIGNMENT_LEFT, -1, 16, UIKit.INK); var i := 0
			for r in rows: draw_string(f2, at + Vector2(12, 39 + i * 15), String(r[0]), HORIZONTAL_ALIGNMENT_LEFT, -1, 14, UIKit.INK); draw_string(f, at + Vector2(70, 39 + i * 15), String(r[1]), HORIZONTAL_ALIGNMENT_RIGHT, 60, 14, UIKit.INK); i += 1
			if crew_n > 0:                                                # 1.19.0: and what the staff were paid this morning
				draw_rect(Rect2(at + Vector2(12, 90), Vector2(118, 1)), UIKit.LINE); var last := [["Wages today", "-" + Coin.s(int(G.today().get("wages", 0))), UIKit.INK]]; if out_n > 0: last.append(["Not paid", "%d staff" % out_n, Color("9a2f28")])
				for j in last.size(): draw_string(f2, at + Vector2(12, 104 + j * 15), String(last[j][0]), HORIZONTAL_ALIGNMENT_LEFT, -1, 14, last[j][2]); draw_string(f, at + Vector2(70, 104 + j * 15), String(last[j][1]), HORIZONTAL_ALIGNMENT_RIGHT, 60, 14, last[j][2])
		var line := "%s. The shop is %s." % [G.clock_text(DB.DAY_START), "open" if G.state.get("shop_open", false) else "closed. Flip the sign on the door to open"]
		_text(f, Vector2(0, 308 if out.get("home", false) else 318), "Good morning", 640, 26, Color(1, 0.88, 0.58, b)); _text(f2, Vector2(0, 328 if out.get("home", false) else 338), line, 640, 16, Color(0.98, 0.95, 0.87, b))
		if out.get("home", false): _text(f2, Vector2(0, 346), "The night blimp brought you home." + (" It cost %s gold." % Coin.s(int(out.fare)) if int(out.get("fare", 0)) > 0 else ""), 640, 16, Color(1, 0.80, 0.58, b))
	if a < 1.0: draw_rect(Rect2(0, 0, 640, 360), Color(0.05, 0.04, 0.09, 1.0 - a))
