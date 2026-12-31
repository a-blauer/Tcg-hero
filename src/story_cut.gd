class_name StoryCut
extends StoryCard
## The opening and the two endings, told on the ground cut open (CutView): a line at a time, while the picture moves to what it is about. A click brings the rest of
## the line, then the next one; Esc ends it. A step is
##   {say, cam: where the picture goes, secs: how long that takes, foot: the words stand at the foot of the screen and not at the top, cut: it is there at once, out of the dark,
##    cage: where the cage goes, who: "granny" or "hero" in it (or at the shop's door, where there is no cage), day, king, rise, dim, name: the shop's name is over it}
var v: CutView; var steps: Array; var t := 0.0; var cam0 := 0.0; var cage0 := -1.0; var black: ColorRect; var words: Label; var title: Label; var more: Label; var band: Control; var bursts: Array = []

func _init(h, st: Array, d: Callable, heading := "") -> void:
	super(h, st.map(func(q): return String(q.say)), d, "")
	for c in get_children(): remove_child(c); c.queue_free()
	steps = st; color = Color.BLACK; v = CutView.new(); add_child(v)
	band = Control.new(); band.set_anchors_preset(Control.PRESET_FULL_RECT); band.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_child(band); band.draw.connect(_draw_band)
	title = UIKit.label(heading, "TitleLight"); title.add_theme_font_size_override("font_size", 34); title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; title.size = Vector2(640, 40); title.position = Vector2(0, 14); add_child(title)
	words = UIKit.label("", "Light", true); words.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; words.vertical_alignment = VERTICAL_ALIGNMENT_CENTER; words.size = Vector2(430, 44); add_child(words); words.add_theme_font_size_override("font_size", 17)
	more = UIKit.label("Click to go on.  Esc to skip.", "Soft"); more.add_theme_color_override("font_color", Color(0.86, 0.78, 0.70, 0.6)); more.add_theme_font_size_override("font_size", 12); add_child(more); text = words
	black = ColorRect.new(); black.color = Color.BLACK; black.set_anchors_preset(Control.PRESET_FULL_RECT); black.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_child(black); i = 0; _enter()
func _enter() -> void:
	var s: Dictionary = steps[i]; t = 0.0; shown = 0.0; words.text = String(s.say); words.visible_characters = 0; var foot: bool = s.get("foot", false); var nm: bool = s.get("name", false) and title.text != ""
	title.visible = nm; words.position = Vector2(105, 300 if foot else (50 if nm else 22)); words.reset_size(); words.size = Vector2(430, 44); more.position = Vector2(240, 343); more.size = Vector2(160, 14); more.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.day = 1.0 if s.get("day", false) else 0.0; v.king = s.get("king", true); v.still = String(s.get("still", "")); v.rise = float(s.get("rise", 0.0))
	if i == 0 or s.get("cut", false): black.color.a = 1.0; v.cam = float(s.get("from", s.cam)); v.cage = float(s.get("cage0", s.get("cage", -1.0))); v.dim = float(s.get("dim", 0.0))
	cam0 = v.cam; cage0 = v.cage
	if i == 0 or s.get("cut", false) or String(s.get("who", "")) != String(steps[i - 1].get("who", "")) or s.has("cage") != steps[i - 1].has("cage"):
		var who := String(s.get("who", "")); v.ride((CutView.granny() if who == "granny" else CutView.hero()) if who != "" and s.has("cage") else null); v.stand((CutView.granny() if who == "granny" else CutView.hero()) if who != "" and not s.has("cage") else null)
	if s.has("cage") and float(s.cage) != cage0: Sfx.play("ratchet", 0.7)
func _process(dt: float) -> void:
	shown += dt * 55.0; words.visible_characters = int(shown); t += dt; black.color.a = maxf(0.0, black.color.a - dt * 1.8); var s: Dictionary = steps[i]
	var secs := maxf(0.01, float(s.get("secs", 1.6))); var q := clampf(t / secs, 0.0, 1.0); var e := q * q * (3.0 - 2.0 * q); v.cam = lerpf(cam0, float(s.cam), e)
	if s.has("cage"):
		v.cage = lerpf(cage0, float(s.cage), e)
		if q < 1.0 and absf(float(s.cage) - cage0) > 300.0 and int(t * 5.0) != int((t - dt) * 5.0): Sfx.play("ratchet", 0.22)
	v.dim = move_toward(v.dim, float(s.get("dim", 0.0)) * smoothstep(0.72, 1.0, q), dt * 1.5)
	if s.get("party", false): _party(dt)
	band.queue_redraw()
func _draw_band() -> void:
	## The dark behind the words, and the fireworks over the Hall.
	for b in bursts:
		for j in 22: var a := TAU * j / 22.0 + float(b[4]); var r: float = 46.0 * (1.0 - pow(1.0 - float(b[1]), 3.0)) * (0.7 + 0.3 * ((j * 7) % 5) / 4.0); var p: Vector2 = b[0] + Vector2(cos(a), sin(a)) * r + Vector2(0, 26.0 * float(b[1]) * float(b[1])); var al: float = clampf(1.6 - 1.6 * float(b[1]), 0.0, 1.0); band.draw_rect(Rect2(p.round(), Vector2(2, 2)), Color(b[2], al)); band.draw_rect(Rect2((p - Vector2(cos(a), sin(a)) * 4.0).round(), Vector2(2, 2)), Color(b[2], al * 0.55)); band.draw_rect(Rect2((p - Vector2(cos(a), sin(a)) * 8.0).round(), Vector2(1, 1)), Color(b[2], al * 0.35))
	var foot: bool = steps[i].get("foot", false)
	for y in 18: band.draw_rect(Rect2(0, 360 - (y + 1) * 5, 640, 5) if foot else Rect2(0, y * 5, 640, 5), Color(0.03, 0.02, 0.06, 0.90 * (1.0 - y / 18.0) if foot else 0.42 * (1.0 - y / 18.0)))
func _party(dt: float) -> void:
	for b in bursts: b[1] = float(b[1]) + dt * 0.75
	bursts = bursts.filter(func(b): return float(b[1]) < 1.0)
	if bursts.size() < 5 and randf() < dt * 2.4: bursts.append([Vector2(randf_range(250, 620), randf_range(40, 120)), 0.0, [Color("ffd27a"), Color("ff8a7a"), Color("8ce0ff"), Color("b6f09a"), Color("e6b0ff")][randi() % 5], 0.0, randf() * TAU]); Sfx.play("boom", 0.14, 0.25, 1.6)
func _unhandled_key_input(e: InputEvent) -> void:
	if not e.pressed or e.echo: return
	get_viewport().set_input_as_handled()
	if e is InputEventKey and e.keycode == KEY_ESCAPE: _over()
	else: advance()
func advance() -> void:
	if shown < words.text.length(): shown = 9999.0; return
	i += 1; Sfx.play("ui_click")
	if i >= steps.size(): i = steps.size() - 1; _over(); return
	_enter()
func _over() -> void: get_tree().paused = false; queue_free(); done.call()

# ------------------------------------------------------------------ what is told
static func opening() -> Array:
	var c := CutView.stop_at(0); var low := CutView.stop_at(11) + 150.0
	return [{"say": DB.INTRO[0], "cam": 0.0}, {"say": DB.INTRO[1], "cam": 158.0, "secs": 2.6, "foot": true, "who": "granny", "cage": c},
		{"say": DB.INTRO[2], "cam": low - 214.0, "secs": 13.0, "foot": true, "who": "granny", "cage": low, "dim": 0.86}, {"say": DB.INTRO[3], "cam": 0.0, "cut": true, "day": true, "who": "hero", "name": true}, {"say": DB.INTRO[4], "cam": 0.0, "day": true, "who": "hero", "name": true}]
static func ending() -> Array:
	var d := CutView.info(); var f: float = float(d.h) - 360.0; var c := CutView.stop_at(0); var up := {"king": false, "foot": true}
	return [{"say": DB.ENDING[0], "cam": f, "cut": true}.merged(up), {"say": DB.ENDING[1], "cam": f, "rise": 0.35}.merged(up), {"say": DB.ENDING[2], "cam": f - 40.0, "rise": 0.5}.merged(up),
		{"say": DB.ENDING[3], "from": float(d.last) - 214.0, "cam": 158.0, "cage0": float(d.last), "cage": c, "secs": 13.0, "who": "hero", "rise": 1.0, "cut": true}.merged(up), {"say": DB.ENDING[4], "cam": 0.0, "secs": 2.4, "day": true, "cut": true, "who": "hero", "name": true, "king": false}, {"say": DB.ENDING[5], "cam": 0.0, "day": true, "who": "hero", "name": true, "king": false}]
static func hall() -> Array: return DB.HALL_ENDING.map(func(q): return {"say": q, "cam": 0.0, "still": "ui/cut_hall", "party": true})
