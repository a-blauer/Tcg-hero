class_name Bust
extends Control
## 1.25.0: somebody up close, at their own size: head and shoulders, 168 x 176 (assets/busts/<name>.png; the second half of each picture has the eyes shut).
## They breathe and blink. Whoever uses it gives it a place; they stand at its foot, cut off there by a counter or a table, with a little air over their head.
## Painted by art_src/art360_faces.py (the eleven who play for the travel tools: art350_rivals.py, in assets/ui/rivals.png). data/busts.json: how far down each picture begins.
const W := 168.0
const H := 176.0
const AIR := 6.0                       # over the top of the hair or the hat
var actor := ""
var tex: Texture2D
var from := Vector2.ZERO               # where in its sheet the picture lies
var top := 0.0                         # how many of its rows are above the place
var low := 0.0                         # how much further down they stand than they would
var high := 0                          # the hero's: how far down the picture begins (everybody else's is in data/busts.json)
var held := false                      # `top` was given, and stays
var seed_ := 0.0
var _bob := 0.0
var _shut := false

static var _tops := {}
static func tops() -> Dictionary:
	if _tops.is_empty(): _tops = JSON.parse_string(FileAccess.get_file_as_string("res://data/busts.json"))
	return _tops
static func key(sheet: String) -> String: return sheet.get_file().get_basename().trim_suffix("_s")
static func has(sheet: String) -> bool: return tops().has(key(sheet))

func setup(sheet: String, hue := -1.0, size_ := Vector2(W, H), low_ := 0.0) -> Bust:
	## sheet: whose, as "actors/<name>". hue: the clothes they wear, as Looks.vary.
	actor = key(sheet); size = size_; custom_minimum_size = size_; clip_contents = true; mouse_filter = Control.MOUSE_FILTER_IGNORE; texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST; name = "Bust"; seed_ = float(absi(hash(actor)) % 1000) / 100.0
	if actor.begins_with("rival_"): tex = DB.t("ui/rivals"); from = Vector2(maxi(0, Travel.TOOLS.keys().find(actor.trim_prefix("rival_"))) * W, 0)
	else: tex = DB.t("busts/" + actor); Looks.vary(self, actor, hue)
	low = low_; fit(); resized.connect(fit); return self
func hero(look: Dictionary) -> Bust:
	## 1.27.0: the player's own hero, in the look they chose. The place has its size already.
	actor = "hero"; tex = HeroBust.texture(look); from = Vector2.ZERO; clip_contents = true; mouse_filter = Control.MOUSE_FILTER_IGNORE; texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST; name = "Bust"; seed_ = 3.0; high = HeroBust.top(look); fit()
	if not resized.is_connected(fit): resized.connect(fit)
	return self
func _ready() -> void: fit()                       # (a size given before it is on the screen says nothing about it)
func fit() -> void:
	## Somebody short stands lower: their picture always reaches the foot of its place, however tall that is.
	if not held: top = minf(float(high if actor == "hero" else tops().get(actor, 0)) - AIR - low, H - size.y); queue_redraw()
func hold(rows_above: float) -> Bust: held = true; top = rows_above; return self

static func blinks(t: float) -> bool:
	## Whether somebody's eyes are shut at a moment: every few seconds, never on the beat, now and then twice. The same for the same moment, so a page laid out again does not start them over.
	var n := floorf(t / 3.7); var k := fposmod(sin(n * 12.9898) * 43758.5453, 1.0); var u := t - n * 3.7 - 0.4 - k * 2.6; return (u > 0.0 and u < 0.12) or (k > 0.72 and u > 0.26 and u < 0.36)
func _process(_dt: float) -> void:
	var t := Time.get_ticks_msec() / 1000.0 + seed_; var b := 1.0 if fmod(t, 2.8) < 1.3 else 0.0; var s := blinks(t)
	if b != _bob or s != _shut: _bob = b; _shut = s; queue_redraw()
func _draw() -> void:
	if tex == null: return
	draw_texture_rect_region(tex, Rect2(floorf((size.x - W) / 2.0), _bob - top, W, H), Rect2(from + Vector2(0, H if _shut else 0.0), Vector2(W, H)))

# ------------------------------------------------------------------ what they say
class Says extends Control:
	## A speech bubble that comes in a letter at a time: as tall as it needs to be (no taller than `rows`), its tail toward whoever speaks ("left", "down", or "up"). The words stay
	## on the page when it is laid out again: only new ones are spoken.
	var line := ""; var rows: Array = []; var shown := 0.0; var fs := 16; var tail := "down"
	static var _last := ""; static var _when := -9999
	static func ink() -> Color: return Color("3a2418")
	func setup(text: String, wide: float, most := 4, tail_ := "down") -> Says:
		line = text; tail = tail_; mouse_filter = Control.MOUSE_FILTER_IGNORE; name = "Says"; fs = 16
		while true:
			rows = split(line, wide - 25.0, fs)
			if rows.size() <= most or fs <= 13: break
			fs -= 1
		var f: Font = DB.fonts["Jersey10-Regular"]; var need := 46.0
		for l in rows: need = maxf(need, ceilf(f.get_string_size(String(l), HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x))
		size = Vector2(minf(wide, need + (26.0 if tail == "left" else 20.0)), rows.size() * pitch() + 22.0); custom_minimum_size = size; var now := Time.get_ticks_msec(); shown = 9999.0 if _last == line and now - _when < 60000 else 0.0; _last = line; _when = now; return self
	func pitch() -> float: return 12.0 if fs >= 15 else 11.0
	static func split(text: String, w: float, fs_: int) -> Array:
		var f: Font = DB.fonts["Jersey10-Regular"]; var out := []; var row := ""
		for q in text.split(" "):
			var more := String(q) if row == "" else row + " " + String(q)
			if f.get_string_size(more, HORIZONTAL_ALIGNMENT_LEFT, -1, fs_).x > w and row != "": out.append(row); row = String(q)
			else: row = more
		out.append(row); return out
	func _process(dt: float) -> void:
		if shown < line.length() + 4.0: shown += dt * 62.0; queue_redraw()
	func _draw() -> void:
		var f: Font = DB.fonts["Jersey10-Regular"]; var paper := Color("f7ecd2"); var h := rows.size() * pitch() + 12.0; var x0 := 9.0 if tail == "left" else 4.0; var up := 8.0 if tail == "up" else 0.0; var r := Rect2(x0, up, size.x - x0 - 2.0, h)
		draw_rect(Rect2(r.position + Vector2(2, 3), r.size), Color(0.05, 0.03, 0.08, 0.3)); draw_rect(Rect2(r.position.x + 1, up, r.size.x - 2, h), ink()); draw_rect(Rect2(r.position.x, up + 1, r.size.x, h - 2), ink())
		draw_rect(Rect2(r.position + Vector2.ONE, r.size - Vector2(2, 2)), paper); draw_rect(Rect2(r.position.x + 2, up + h - 3, r.size.x - 4, 1), Color("dcc9a0"))
		if tail == "left":
			var y0 := minf(h - 12.0, 16.0)
			for i in 9: draw_rect(Rect2(r.position.x - i, y0 + i * 0.5, 1, maxf(1.0, 9.0 - i)), ink())
			for i in 8: draw_rect(Rect2(r.position.x + 1 - i, y0 + 1 + i * 0.5, 1, maxf(1.0, 7.0 - i)), paper)
		elif tail == "up":                                                 # to somebody over the middle of it
			var tx := roundf(minf(r.end.x - 16.0, r.position.x + r.size.x * 0.5))
			for i in 9: draw_rect(Rect2(tx + floorf(i * 0.5), up - i, maxf(1.0, 11.0 - i), 1), ink())
			for i in 8: draw_rect(Rect2(tx + 1 + floorf(i * 0.5), up + 1 - i, maxf(1.0, 9.0 - i), 1), paper)
		else:
			for i in 9: draw_rect(Rect2(14 - i * 1.6, h - 1 + i, 11 - i, 1), ink())
			for i in 8: draw_rect(Rect2(15 - i * 1.6, h - 2 + i, 9 - i, 1), paper)
		var y := up + (15.0 if fs >= 15 else 14.0); var left := int(shown)
		for l in rows: draw_string(f, Vector2(r.position.x + 7, y), String(l).substr(0, maxi(0, left)), HORIZONTAL_ALIGNMENT_LEFT, -1, fs, ink()); left -= String(l).length() + 1; y += pitch()
