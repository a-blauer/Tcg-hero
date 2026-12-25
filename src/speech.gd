class_name Speech
extends Node2D
## 1.17.0: what somebody says, in a bubble over their head: a scrap of card with a tail, the speaker's name on it. The words come in quickly, stay
## as long as they take to read, and fade. (Shopkeepers' greetings used to be notices at the edge of the screen, which covered the room.)
const WIDE := 168.0
var text := ""; var who := ""; var t := 0.0; var life := 4.0
var lines: PackedStringArray = []; var box := Rect2(); var font: Font; var name_font: Font

static func say(over: Node2D, speaker: String, words: String, up := 44.0) -> Speech:
	for o in over.get_children(): if o is Speech: o.queue_free()
	var s := Speech.new(); s.text = words; s.who = speaker; s.position = Vector2(0, -up); s.z_index = 60; s.z_as_relative = false; over.add_child(s); return s

static func tag() -> Label:
	## A word or two called across the street: a small bubble that is only a label, sized to its word when it is set (put).
	var l := Label.new(); l.theme = DB.theme; l.add_theme_font_override("font", DB.fonts["Jersey15-Regular"]); l.add_theme_font_size_override("font_size", 14); l.add_theme_color_override("font_color", Color("3a2418"))
	l.add_theme_constant_override("outline_size", 0); var sb := StyleBoxFlat.new(); sb.bg_color = Color("f7ecd2"); sb.border_color = Color("3a2418"); sb.set_border_width_all(1); sb.set_corner_radius_all(2); sb.anti_aliasing = false
	sb.content_margin_left = 4; sb.content_margin_right = 4; sb.content_margin_top = -1; sb.content_margin_bottom = 0; l.add_theme_stylebox_override("normal", sb); l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; l.z_index = 20
	l.draw.connect(func():
		var m := roundf(l.size.x / 2.0)
		for i in 4: l.draw_rect(Rect2(m - 4 + i, l.size.y - 1 + i, 8 - i * 2, 1), Color("3a2418"))
		for i in 3: l.draw_rect(Rect2(m - 3 + i, l.size.y - 1 + i, 6 - i * 2, 1), Color("f7ecd2")))
	return l
static func put(l: Label, words: String) -> void:
	l.text = words; l.reset_size(); l.position = Vector2(-roundf(l.size.x / 2.0), -44.0 - l.size.y); l.visible = true; l.queue_redraw()

func _ready() -> void:
	font = DB.fonts["Jersey10-Regular"]; name_font = DB.fonts["Jersey15-Regular"]; life = 2.2 + text.length() * 0.055
	var row := ""
	for w in text.split(" "):
		var more := w if row == "" else row + " " + w
		if font.get_string_size(more, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x > WIDE and row != "": lines.append(row); row = w
		else: row = more
	lines.append(row)
	var wide := name_font.get_string_size(who, HORIZONTAL_ALIGNMENT_LEFT, -1, 15).x if who != "" else 0.0
	for l in lines: wide = maxf(wide, font.get_string_size(l, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x)
	var h := lines.size() * 12.0 + (12.0 if who != "" else 0.0) + 9.0
	box = Rect2(-roundf(wide / 2.0) - 7.0, -h - 6.0, roundf(wide) + 14.0, h); modulate.a = 0.0

func _process(dt: float) -> void:
	t += dt; modulate.a = clampf(t / 0.12, 0.0, 1.0) * clampf((life - t) / 0.35, 0.0, 1.0); queue_redraw()
	if t >= life: queue_free()

func _draw() -> void:
	var tf := get_global_transform_with_canvas(); var over := 8.0 - (tf * box.position).y      # never off the top of the screen
	if over > 0.0: draw_set_transform(Vector2(0, over / maxf(0.1, tf.get_scale().y)))
	var r := box; var ink := Color("3a2418"); var paper := Color("f7ecd2")
	draw_rect(Rect2(r.position + Vector2(2, 3), r.size), Color(0.05, 0.03, 0.08, 0.28))      # its shade
	draw_rect(Rect2(r.position.x + 1, r.position.y, r.size.x - 2, r.size.y), ink); draw_rect(Rect2(r.position.x, r.position.y + 1, r.size.x, r.size.y - 2), ink)
	draw_rect(Rect2(r.position + Vector2.ONE, r.size - Vector2(2, 2)), paper); draw_rect(Rect2(r.position.x + 2, r.end.y - 3, r.size.x - 4, 1), Color("dcc9a0"))
	for i in 6: draw_rect(Rect2(-6 + i, r.end.y - 1 + i, 12 - i * 2, 1), ink)
	for i in 5: draw_rect(Rect2(-5 + i, r.end.y - 2 + i, 10 - i * 2, 1), paper)
	var y := r.position.y + 12.0
	if who != "": draw_string(name_font, Vector2(r.position.x + 7, y), who, HORIZONTAL_ALIGNMENT_LEFT, -1, 15, Color("9a5a1e")); y += 12.0
	var left := int(t * 70.0)
	for l in lines:
		draw_string(font, Vector2(r.position.x + 7, y), l.substr(0, maxi(0, left)), HORIZONTAL_ALIGNMENT_LEFT, -1, 16, ink); left -= l.length(); y += 12.0
