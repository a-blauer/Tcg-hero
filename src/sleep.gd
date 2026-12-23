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
const LEN := 5.4
const DAWN := 2.3               # when the new day begins

func _ready() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT); process_mode = Node.PROCESS_MODE_ALWAYS; mouse_filter = Control.MOUSE_FILTER_STOP; theme = DB.theme
	var w := [0, 0, 0]; var i := 0
	for sl in ["body", "head", "feet"]: var gid := G.worn(sl); w[i] = DB.gear_art(int(gid.split("_")[1])) if gid != "" and int(gid.split("_")[1]) >= 100 else (int(gid.split("_")[1]) if gid != "" else 0); i += 1
	fig = Looks.figure(Looks.fix(G.state.player.get("look", {})), w, true); fig.position = Vector2(498, 330); fig.modulate.a = 0.0; add_child(fig); Looks.pose(fig, 17)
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
func _sky(k: float) -> void:
	## What is outside the window: bands of sky, the moon going over (or the sun coming up), and the roofs across the lane.
	for i in 27:
		var y := 30.0 + i * 5.0; var b := clampf(i / 26.0 * 4.0, 0.0, 3.999); var n: Color = NIGHT[int(b)].lerp(NIGHT[int(b) + 1], snappedf(b - int(b), 0.25)); var d: Color = DAWN_SKY[int(b)].lerp(DAWN_SKY[int(b) + 1], snappedf(b - int(b), 0.25)); draw_rect(Rect2(216, y, 208, 5), n.lerp(d, k))
	if k < 1.0:
		for i in 24: var s := hash(i * 91 + 3); draw_rect(Rect2(220 + s % 200, 34 + (s / 200) % 80, 1, 1), Color(0.82, 0.88, 1.0, (1.0 - k) * (0.4 + 0.6 * absf(sin(t * 1.6 + i)))))
		var m := clampf(t / (DAWN + 0.6), 0.0, 1.0); var c := Vector2(244 + 156.0 * m, 82.0 - sin(m * PI) * 34.0).round()
		draw_circle(c, 16.0, Color(0.7, 0.78, 1.0, 0.10 * (1.0 - k))); 
		for dy in range(-10, 11):
			for dx in range(-10, 11):
				if dx * dx + dy * dy <= 100 and not (dx - 5) * (dx - 5) + (dy + 2) * (dy + 2) <= 70: draw_rect(Rect2(c.x + dx, c.y + dy, 1, 1), Color(Color("f9f5fd") if dx + dy < -4 else Color("d1ced2"), 1.0 - k))
	if k > 0.0: var sy := 158.0 - 40.0 * clampf((t - DAWN) / 1.6, 0.0, 1.0); draw_circle(Vector2(352, sy), 26.0, Color(1, 0.9, 0.6, 0.25 * k)); draw_circle(Vector2(352, sy), 15.0, Color(1, 0.96, 0.8, k))
	for h in [[214, 44, 128, "a"], [254, 34, 140, "b"], [290, 50, 124, "a"], [342, 38, 136, "b"], [382, 48, 122, "a"]]:
		var x := float(h[0]); var w := float(h[1]); var y := float(h[2]); var wall := Color("201f3c").lerp(Color("e6d3b0") if h[3] == "a" else Color("c9b08a"), k); var roof := Color("17142c").lerp(Color("4066b2") if h[3] == "a" else Color("b8443c"), k)
		draw_rect(Rect2(x, y, w, 60), wall); draw_colored_polygon(PackedVector2Array([Vector2(x - 4, y + 1), Vector2(x + w / 2.0, y - w * 0.42), Vector2(x + w + 4, y + 1)]), roof)
		if k < 0.6 and int(x) % 3 != 1 and t < 1.0 + fmod(x, 5.0) * 0.2: draw_rect(Rect2(x + w * 0.4, y + 10, 6, 8), Color("ffdc78"))      # the last windows go out one by one

func _text(f: Font, at: Vector2, words: String, w: float, size: int, col: Color, al := HORIZONTAL_ALIGNMENT_CENTER, edge := 6) -> void:
	if edge > 0: draw_string_outline(f, at, words, al, w, size, edge, Color(0.08, 0.05, 0.10, col.a))
	draw_string(f, at, words, al, w, size, col)

func _draw() -> void:
	var a: float = clampf(minf(t, LEN - t) / 0.45, 0.0, 1.0); var k := smoothstep(0.0, 1.0, clampf((t - DAWN + 0.25) / 0.9, 0.0, 1.0)); var f: Font = DB.fonts["Jersey15-Regular"]; var f2: Font = DB.fonts["Jersey10-Regular"]
	_sky(k); draw_texture(DB.t("ui/sleep_night"), Vector2.ZERO)
	if k > 0.0: draw_texture(DB.t("ui/sleep_day"), Vector2.ZERO, Color(1, 1, 1, k))
	# you, turned to the wall, under the quilt; it rises and falls
	if k < 1.0:
		var src := Looks.baked(G.state.player.get("look", {}), [0, 0, 0]); draw_set_transform(Vector2(208, 238), -PI / 2.0, Vector2(1, 1)); draw_texture_rect_region(src, Rect2(-16, 0, 32, 22), Rect2(0, 80, 32, 22), Color(0.62, 0.62, 0.86, 1.0 - k)); draw_set_transform(Vector2.ZERO)
	var br := int(t * 0.8) % 2 if k < 0.5 else 0
	draw_texture_rect_region(DB.t("ui/sleep_quilt_night"), Rect2(226, 206, 214, 50), Rect2(0, br * 50, 214, 50)); if k > 0.0: draw_texture_rect_region(DB.t("ui/sleep_quilt_day"), Rect2(226, 206, 214, 50), Rect2(0, br * 50, 214, 50), Color(1, 1, 1, k))
	if k < 0.4:                                                        # z, z, z
		for i in 3: var z := fposmod(t * 0.5 + i * 0.33, 1.0); _text(f, Vector2(226 + z * 16 + sin(z * 9.0) * 3.0, 206 - z * 34).round(), "z", 20, 11 + int(z * 6.0), Color(0.82, 0.88, 1.0, sin(z * PI) * (1.0 - k)), HORIZONTAL_ALIGNMENT_LEFT, 4)
	var wick := Vector2(510, 212); if t < 0.7: draw_circle(wick, 34.0, Color(1, 0.75, 0.35, 0.10)); draw_circle(wick, 20.0, Color(1, 0.8, 0.4, 0.14)); draw_rect(Rect2(wick.x - 1, wick.y - 4, 3, 5), Color("f6a63a")); draw_rect(Rect2(wick.x, wick.y - 3, 1, 3), Color("fff6d8"))      # the candle, before it is snuffed
	elif t < 1.7: draw_rect(Rect2(wick.x + sin(t * 6.0) * 2.0, wick.y - (t - 0.7) * 22.0, 2, 3), Color(0.8, 0.8, 0.9, 0.5 * (1.7 - t)))
	# the calendar turns
	var cal := DB.t("ui/sleep_calendar"); var dim := Color(0.55, 0.52, 0.74).lerp(Color.WHITE, k); draw_texture(cal, Vector2(488, 28), dim); var day := int(G.state.day); var shown := day if done else day
	draw_string(f, Vector2(489, 46), "Day", HORIZONTAL_ALIGNMENT_CENTER, 72, 15, Color(UIKit.CREAM * dim, 1.0)); draw_string(f, Vector2(489, 94), str(shown), HORIZONTAL_ALIGNMENT_CENTER, 72, 44 if shown < 100 else 34, Color(UIKit.INK, 1.0))
	if done and t < DAWN + 0.75: var q := (t - DAWN) / 0.75; draw_set_transform(Vector2(488, 52) + Vector2(q * 26.0, q * q * 210.0), q * 1.1, Vector2(1, 1.0 - q * 0.35)); draw_texture_rect_region(cal, Rect2(1, 0, 72, 58), Rect2(1, 24, 72, 58), Color(dim, 1.0 - q)); draw_string(f, Vector2(1, 42), str(day - 1), HORIZONTAL_ALIGNMENT_CENTER, 72, 44 if day < 101 else 34, Color(UIKit.INK, 1.0 - q)); draw_set_transform(Vector2.ZERO)      # yesterday's leaf comes away
	if not done: _text(f, Vector2(0, 330), "You are so tired that you fall asleep on the spot." if late else "Good night", 640, 26, Color(0.86, 0.91, 1.0, clampf(t / 0.5, 0.0, 1.0)))
	else:
		var b := clampf((t - DAWN - 0.45) / 0.35, 0.0, 1.0); var y: Dictionary = G.state.get("yesterday", {})
		if not y.is_empty() and b > 0.0:                               # yesterday, on a note pinned under the shelf
			var at := Vector2(34, 156); draw_style_box(UIKit.piece("note", 8, 8, 8, 8, 0, 0, 0, 0), Rect2(at, Vector2(147, 97))); draw_texture(UIKit.kit("pin_red"), at + Vector2(66, -3)); draw_string(f, at + Vector2(12, 21), "Yesterday", HORIZONTAL_ALIGNMENT_LEFT, -1, 16, UIKit.INK); var i := 0
			for r in [["Cards sold", str(int(y.get("sold", 0)))], ["Gold earned", Coin.s(int(y.get("gold", 0)))], ["Customers lost", str(int(y.get("lost", 0)))], ["Reputation", "%+d" % int(y.get("rep", 0))]]: draw_string(f2, at + Vector2(12, 39 + i * 15), String(r[0]), HORIZONTAL_ALIGNMENT_LEFT, -1, 14, UIKit.INK); draw_string(f, at + Vector2(70, 39 + i * 15), String(r[1]), HORIZONTAL_ALIGNMENT_RIGHT, 60, 14, UIKit.INK); i += 1
		var line := "%s. The shop is %s." % [G.clock_text(DB.DAY_START), "open" if G.state.get("shop_open", false) else "closed. Flip the sign on the door to open"]
		_text(f, Vector2(0, 308 if out.get("home", false) else 318), "Good morning", 640, 26, Color(1, 0.88, 0.58, b)); _text(f2, Vector2(0, 328 if out.get("home", false) else 338), line, 640, 16, Color(0.98, 0.95, 0.87, b))
		if out.get("home", false): _text(f2, Vector2(0, 346), "The night blimp brought you home." + (" It cost %s gold." % Coin.s(int(out.fare)) if int(out.get("fare", 0)) > 0 else ""), 640, 16, Color(1, 0.80, 0.58, b))
	if a < 1.0: draw_rect(Rect2(0, 0, 640, 360), Color(0.05, 0.04, 0.09, 1.0 - a))
