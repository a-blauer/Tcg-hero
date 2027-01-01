class_name Speech
extends Node2D
## 1.17.0: what somebody says, in a bubble over their head: a scrap of card with a tail, the speaker's name on it. The words come in quickly, stay
## as long as they take to read, and fade. (Shopkeepers' greetings used to be notices at the edge of the screen, which covered the room.)
const WIDE := 168.0
var text := ""; var who := ""; var t := 0.0; var life := 4.0
var lines: PackedStringArray = []; var box := Rect2(); var font: Font; var name_font: Font
var over: Node2D = null; var up_by := 44.0; var wide_ := WIDE      # 2.1.0: whom it goes after, when it is not hung on them (after)
var lift := 0.0; var dx := 0.0       # how far it stands above somebody else's, and to the side of the corners of the screen

static func say(over: Node2D, speaker: String, words: String, up := 44.0) -> Speech:
	for o in over.get_children(): if o is Speech: o.queue_free()
	var s := Speech.new(); s.text = words; s.who = speaker; s.position = Vector2(0, -up); s.z_index = 60; s.z_as_relative = false; over.add_child(s); return s

static func after(into: Node, whom: Node2D, speaker: String, words: String, up := 40.0) -> Speech:
	## 2.1.0: the same over somebody walking about, laid in `into` and not on them (a customer is shown in friends' games with what is written over them, and nothing else).
	for o in into.get_children(): if o is Speech and o.over == whom: o.queue_free()
	var s := Speech.new(); s.text = words; s.who = speaker; s.over = whom; s.up_by = up; s.wide_ = 132.0; s.position = whom.position + Vector2(0, -up); s.z_index = 60; s.z_as_relative = false; into.add_child(s); return s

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

var pen: Node2D                     # 2.1.3: the bubble lies over the dark and over every light (it was dim in a dark cavern, and under a torch the words went pale)
func _ready() -> void:
	var cl := CanvasLayer.new(); cl.layer = 6; cl.follow_viewport_enabled = true; add_child(cl); pen = Node2D.new(); cl.add_child(pen); pen.draw.connect(_draw_over)
	font = DB.fonts["Jersey10-Regular"]; name_font = DB.fonts["Jersey15-Regular"]; life = 2.2 + text.length() * 0.055
	var row := ""
	for w in text.split(" "):
		var more := w if row == "" else row + " " + w
		if font.get_string_size(more, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x > wide_ and row != "": lines.append(row); row = w
		else: row = more
	lines.append(row)
	var wide := name_font.get_string_size(who, HORIZONTAL_ALIGNMENT_LEFT, -1, 15).x if who != "" else 0.0
	for l in lines: wide = maxf(wide, font.get_string_size(l, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x)
	var h := lines.size() * 12.0 + (12.0 if who != "" else 0.0) + 9.0
	box = Rect2(-roundf(wide / 2.0) - 7.0, -h - 6.0, roundf(wide) + 14.0, h); modulate.a = 0.0

func _process(dt: float) -> void:
	if up_by != 44.0 or over != null:
		if not is_instance_valid(over): queue_free(); return
		lift = move_toward(lift, _above(), dt * 220.0) if t > 0.0 else _above(); position = over.position + Vector2(0, -up_by - lift)
	t += dt; modulate.a = clampf(t / 0.12, 0.0, 1.0) * clampf((life - t) / 0.35, 0.0, 1.0); pen.transform = get_global_transform(); pen.modulate.a = modulate.a; pen.visible = is_visible_in_tree(); pen.queue_redraw()
	if t >= life: queue_free()

func _above() -> float:
	## 2.1.0: how far up it goes so as not to lie on what somebody next to them said a moment ago. With no room left above that, the older words go away.
	var mine := Rect2(over.position + Vector2(dx, -up_by) + box.position, box.size + Vector2(0, 6)); var up := 0.0; var old := []
	for o in get_parent().get_children():
		if o == self: break                                              # (whoever spoke first stays where they are)
		if o is Speech and o.over != null and o.t > 0.0: old.append([o, Rect2(o.position + Vector2(o.dx, 0) + o.box.position, o.box.size + Vector2(0, 6))])
	for i in 3: for q in old: if Rect2(mine.position - Vector2(0, up), mine.size).intersects(q[1]): up = maxf(up, mine.end.y + 1.0 - (q[1] as Rect2).position.y)
	if up <= 0.0 or mine.position.y - up >= (get_canvas_transform().affine_inverse() * Vector2(0, 8)).y: return up
	for q in old: if mine.intersects(q[1]): q[0].life = minf(q[0].life, q[0].t + 0.35)
	return 0.0
const HUD_AT := [Rect2(0, 0, 150, 86), Rect2(536, 0, 104, 76)]      # where the hero's bars and the note stand, and the shop's name and gold
static func aside(tf: Transform2D, r: Rect2) -> float:
	## 2.1.0: how far a bubble moves over so as not to lie under what stands at the corners of the screen, or past its edge. Its tail stays as near to whoever speaks as it can.
	var k := maxf(0.1, tf.get_scale().x); var at: Vector2 = tf * r.position; at.y = maxf(8.0, at.y); var sz := r.size * k; var dx := 0.0
	if Rect2(at, sz).intersects(HUD_AT[0]): dx = HUD_AT[0].end.x - at.x
	elif Rect2(at, sz).intersects(HUD_AT[1]): dx = HUD_AT[1].position.x - at.x - sz.x
	elif at.x < 4.0: dx = 4.0 - at.x
	elif at.x + sz.x > 636.0: dx = 636.0 - at.x - sz.x
	return roundf(clampf(dx / k, -r.size.x / 2.0 - 20.0, r.size.x / 2.0 + 20.0))

func _draw_over() -> void:
	var tf := get_global_transform_with_canvas(); var over := 8.0 - (tf * box.position).y      # never off the top of the screen
	if over > 0.0: pen.draw_set_transform(Vector2(0, over / maxf(0.1, tf.get_scale().y)))
	var r := box; var ink := Color("3a2418"); var paper := Color("f7ecd2"); dx = aside(tf, r); r.position.x += dx; var tx := clampf(0.0, r.position.x + 9.0, r.end.x - 9.0)
	pen.draw_rect(Rect2(r.position + Vector2(2, 3), r.size), Color(0.05, 0.03, 0.08, 0.28))      # its shade
	pen.draw_rect(Rect2(r.position.x + 1, r.position.y, r.size.x - 2, r.size.y), ink); pen.draw_rect(Rect2(r.position.x, r.position.y + 1, r.size.x, r.size.y - 2), ink)
	pen.draw_rect(Rect2(r.position + Vector2.ONE, r.size - Vector2(2, 2)), paper); pen.draw_rect(Rect2(r.position.x + 2, r.end.y - 3, r.size.x - 4, 1), Color("dcc9a0"))
	for i in 6: pen.draw_rect(Rect2(tx - 6 + i, r.end.y - 1 + i, 12 - i * 2, 1), ink)
	for i in 5: pen.draw_rect(Rect2(tx - 5 + i, r.end.y - 2 + i, 10 - i * 2, 1), paper)
	var y := r.position.y + 12.0
	if who != "": pen.draw_string(name_font, Vector2(r.position.x + 7, y), who, HORIZONTAL_ALIGNMENT_LEFT, -1, 15, Color("9a5a1e")); y += 12.0
	var left := int(t * 70.0)
	for l in lines:
		pen.draw_string(font, Vector2(r.position.x + 7, y), l.substr(0, maxi(0, left)), HORIZONTAL_ALIGNMENT_LEFT, -1, 16, ink); left -= l.length(); y += 12.0
