class_name SkillIcon
extends Control
## A skill's picture: a small plain drawing of what it does, on a tile in the color of its stat. On the bar it also shows its key,
## and a shade that drains away as the cooldown runs out.
## 0.92.0: the drawing is pixel art in the icon atlas ("sk_<skill>", 16 px; 24 px for a tile of 26 or more: art92_uiart_skills.py), laid
## 1:1 in the middle of the tile, and the tile is drawn on whole pixels at the size it is shown, in palette steps of its school's colour.
## (It was drawn in rectangles scaled by size / 16: on the bar's 22 px tiles each pixel came out one and three eighths wide.)

var id := ""
var key := ""
var cooldown := 0.0      # 0 ready .. 1 just used
var dim := false         # not learned, or no mana
var chosen := false
var place := ""         # 2.2.0: the piece of armor whose ability belongs here ("head"): its shape stands in the tile while there is none

## Each stat's tile (2.2.0; it went by school): [outline-side shade, body, lit top row], from the palette (cloth_red, cloth_green, cloth_blue, brass).
const TILE := {"might": [Color("56061c"), Color("871d29"), Color("b8443c")], "finesse": [Color("034024"), Color("1e6334"), Color("4e8a4c")], "spirit": [Color("1a1c59"), Color("2b3e83"), Color("4066b2")],
	"vigor": [Color("603604"), Color("825106"), Color("a57018")]}
const EDGE := Color("201109")          # ui_walnut 0
const EMPTY := [Color("201109"), Color("2d1b12"), Color("3b281c")]

func setup(skill: String, px := 20) -> SkillIcon:
	id = skill; custom_minimum_size = Vector2(px, px); mouse_filter = Control.MOUSE_FILTER_PASS; return self

func _draw() -> void:
	var s := int(roundf(minf(size.x, size.y)))
	var c: Array = EMPTY if id == "" else TILE.get(String(DB.SKILLS[id].stat), EMPTY)
	draw_rect(Rect2(0, 0, s, s), EDGE)                                        # the outline
	draw_rect(Rect2(1, 1, s - 2, s - 2), c[1])                                # the body
	draw_rect(Rect2(1, 1, s - 2, 1), c[2]); draw_rect(Rect2(1, 2, 1, s - 3), c[2])      # lit along the top and the left
	draw_rect(Rect2(2, s - 2, s - 3, 1), c[0]); draw_rect(Rect2(s - 2, 2, 1, s - 4), c[0])      # shaded along the foot and the right
	if id == "" and place != "": var g: Texture2D = DB.icon("g_%s_1" % place); draw_texture(g, Vector2(floorf((s - g.get_width()) / 2.0), floorf((s - g.get_height()) / 2.0)), Color(0.78, 0.64, 0.52, 0.55))
	if id != "":
		var big: Texture2D = DB.icon24("sk_" + id) if s >= 26 else null
		var tex: Texture2D = big if big != null else DB.icon("sk_" + id)
		var o := Vector2(floorf((s - tex.get_width()) / 2.0), floorf((s - tex.get_height()) / 2.0))
		draw_texture(tex, o)
		if dim: draw_rect(Rect2(1, 1, s - 2, s - 2), Color(0.08, 0.05, 0.04, 0.62))
		if cooldown > 0.0:                                                     # the shade drains from the top as it comes back
			var h := roundf((s - 2) * clampf(cooldown, 0.0, 1.0)); draw_rect(Rect2(1, s - 1 - h, s - 2, h), Color(0.08, 0.05, 0.04, 0.70))
			if h > 0.0 and h < s - 2: draw_rect(Rect2(1, s - 1 - h, s - 2, 1), Color(0.99, 0.94, 0.86, 0.35))      # its edge, so the sweep reads
	if chosen:
		draw_rect(Rect2(0, 0, s, s), Color("c9973a"), false, 1.0); draw_rect(Rect2(1, 1, s - 2, s - 2), Color("fec665"), false, 1.0)
	_key()

func _key() -> void:
	## The key that fires it, on a small cap at the bottom left.
	if key == "": return
	var f: Font = DB.fonts["Jersey15-Regular"]; var s := int(roundf(size.y))
	draw_rect(Rect2(0, s - 9, 8, 9), EDGE); draw_rect(Rect2(1, s - 8, 6, 7), Color("4b2a1b")); draw_rect(Rect2(1, s - 8, 6, 1), Color("6a4630"))
	draw_string(f, Vector2(1.5, s - 1.5), key, HORIZONTAL_ALIGNMENT_LEFT, -1, 11, Color("fbf1df"))
