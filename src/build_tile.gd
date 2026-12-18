class_name BuildTile
extends Button
## One picture on a shelf of the build menu.
## 0.92.0: a card of the interface kit's parchment with the thing standing in a sunk slot, drawn at its own size (never shrunk: a picture
## taller than the slot shows its top, its foot hidden behind the slot's front edge), its name in one line (a long name takes a smaller size of the
## same face, never squashed), and what it takes to place it under that. The chosen one wears the kit's brass ring.
var id := ""
var chosen := false
var count := 0

const W := 86
const H := 96
const WELL := Rect2(3, 3, 80, 62)       # the sunk slot the picture stands in
const VIEW := Rect2(6, 6, 74, 56)       # what of the picture shows inside it
const FOOT := 60                         # the row the picture's foot stands on

func setup(i: String, sel: bool, n: int) -> void:
	id = i; chosen = sel; count = n; custom_minimum_size = Vector2(W, H); flat = true; focus_mode = Control.FOCUS_NONE
	for st in ["normal", "hover", "pressed", "focus", "disabled"]: add_theme_stylebox_override(st, StyleBoxEmpty.new())
	mouse_entered.connect(queue_redraw); mouse_exited.connect(queue_redraw)
	var d: Dictionary = DB.BUILDINGS[id]; tooltip_text = "%s\n%s" % [d.name, d.desc]

func _draw() -> void:
	var d: Dictionary = DB.BUILDINGS[id]; var locked: bool = G.build_lock(id) != ""; var afford := G.can_pay(d.cost) and not locked
	var f: Font = DB.fonts["Jersey10-Regular"]
	draw_style_box(UIKit.piece("paper_on" if chosen else "paper_card", 4, 3, 3, 3, 0, 0, 0, 0), Rect2(0, 0, W, H))
	draw_style_box(UIKit.piece("sunk_slot_hover" if (is_hovered() and not chosen) else "sunk_slot", 4, 4, 4, 4, 0, 0, 0, 0), WELL)
	# the picture at its own size, standing on the slot's floor; whatever does not fit is cut off at the slot's edges
	var tex := DB.building_tex(id); var sz := tex.get_size()
	var dst := Rect2(floorf(WELL.get_center().x - sz.x / 2.0), FOOT - sz.y, sz.x, sz.y)
	if sz.y > VIEW.size.y: dst.position.y = VIEW.position.y + 1.0      # 0.92.0: too tall for the slot: its roof and body show, its foot goes behind the slot's front edge (a building cut off at the top read as broken)
	var vis := dst.intersection(VIEW)
	if vis.size.x > 0.0 and vis.size.y > 0.0:
		var src := Rect2(vis.position - dst.position, vis.size)
		draw_texture_rect_region(tex, vis, src, Color(0.56, 0.52, 0.5) if locked else Color.WHITE)
	if Decor.is_decor(id) and String(d.get("theme", "")) != "":      # 0.90.0: a stripe in the colour of the decoration's set, along the slot's foot
		draw_rect(Rect2(WELL.position.x + 4, WELL.end.y - 3, WELL.size.x - 8, 2), UIKit.snap(Color(Decor.THEMES[String(d.theme)][1])))
	if locked: draw_texture_rect(DB.icon("lock"), Rect2(WELL.end.x - 19, WELL.position.y + 3, 16, 16), false)
	elif count > 0: _chip("x%d" % count, UIKit.SLATE, Vector2(WELL.end.x - 2, WELL.position.y + 2), true)
	if Decor.is_decor(id) and int(d.get("appeal", 0)) > 0:             # what a decoration adds to appeal, in the slot's corner
		_chip("+%d" % int(d.appeal), UIKit.GREEN if not locked else UIKit.SLATE, Vector2(WELL.position.x + 2, WELL.position.y + 2), false)
	_line(f, String(d.name), 79, UIKit.INK if not locked else UIKit.INK_SOFT, 16)
	var what := ""; var col := UIKit.INK_SOFT
	if locked: what = G.build_lock(id) if G.unlock_zone(id) == "" else "Boss plans"; col = UIKit.RED
	else: what = "Free" if d.cost.is_empty() else ("Can place" if afford else "Not enough"); col = UIKit.GREEN if afford else UIKit.RED
	_line(f, what, 92, col, 14)

func _line(f: Font, text: String, baseline: float, col: Color, size: int) -> void:
	## One line of words across the card, centred. A long one takes a smaller size of the same face until it fits: never squashed, never cut.
	var sz := size
	while sz > 10 and f.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, sz).x > W - 6: sz -= 1
	draw_string(f, Vector2(3, baseline), text, HORIZONTAL_ALIGNMENT_CENTER, W - 6, sz, col)

func _chip(text: String, body: Color, at: Vector2, right: bool) -> void:
	## A small pill of the kit in a corner of the slot, with light words on it.
	var f: Font = DB.fonts["Jersey10-Regular"]; var tw := ceilf(f.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, 13).x)
	var r := Rect2(at.x - (tw + 8.0 if right else 0.0), at.y, tw + 8.0, 13)
	draw_style_box(UIKit.chip_box(body), r); draw_string(f, Vector2(r.position.x + 4, r.position.y + 10), text, HORIZONTAL_ALIGNMENT_LEFT, -1, 13, UIKit.CREAM)
