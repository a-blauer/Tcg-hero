class_name MoveIcon
extends Control
## 1.13.1: the right button's move, at the head of the ability bar: the weapon in hand, a shade that drains away while the move comes back (with the seconds
## left, when there are any to speak of), dark when there is no mana for it, and a red edge when it was asked for too soon.
var left := 0.0          # seconds until it is ready
var whole := 1.0         # out of how many
var dim := false
var no := false
var tex: Texture2D
var pop := 0.0           # it has just come back
const TILE := [Color("201109"), Color("4b2a1b"), Color("6a4630"), Color("33190f")]

func _init() -> void: custom_minimum_size = Vector2(24, 24); mouse_filter = Control.MOUSE_FILTER_STOP
func show_move(p: Player, dt: float) -> void:
	var st := p.wdef(); var kind := String(st.special); var was := left; left = p.sp_left(kind); whole = maxf(0.1, float(Arsenal.RIGHT[kind][3])); dim = p.mana < p.sp_need(); no = p.sp_no > 0.0
	if was > 0.0 and left <= 0.0: pop = 0.3
	pop = maxf(0.0, pop - dt); tex = DB.icon(String(G.weapon_now().icon)); queue_redraw()
func _get_tooltip(_at: Vector2) -> String: var st := Arsenal.now(); return "%s\n%s" % [String(st.right), String(st.right_cost)]
func _draw() -> void:
	draw_rect(Rect2(0, 0, 24, 24), TILE[0]); draw_rect(Rect2(1, 1, 22, 22), TILE[1]); draw_rect(Rect2(1, 1, 22, 1), TILE[2]); draw_rect(Rect2(1, 2, 1, 21), TILE[2]); draw_rect(Rect2(2, 22, 21, 1), TILE[3]); draw_rect(Rect2(22, 2, 1, 20), TILE[3])
	if tex != null: draw_texture(tex, Vector2(4, 4))
	if dim: draw_rect(Rect2(1, 1, 22, 22), Color(0.08, 0.05, 0.04, 0.62))
	if left > 0.0:
		var h := roundf(22.0 * clampf(left / whole, 0.0, 1.0)); draw_rect(Rect2(1, 23 - h, 22, h), Color(0.08, 0.05, 0.04, 0.70)); if h > 0.0 and h < 22.0: draw_rect(Rect2(1, 23 - h, 22, 1), Color(0.99, 0.94, 0.86, 0.35))
		if whole >= 2.0: var f: Font = DB.fonts["Jersey15-Regular"]; var t := str(ceili(left)); var w := f.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x; draw_string_outline(f, Vector2(roundf(13 - w * 0.5), 17), t, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, 3, TILE[0]); draw_string(f, Vector2(roundf(13 - w * 0.5), 17), t, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, Color("fbf1df"))
	if no: draw_rect(Rect2(0.5, 0.5, 23, 23), Color("e0483a"), false, 1.0)
	elif pop > 0.0: draw_rect(Rect2(0.5, 0.5, 23, 23), Color("fec665"), false, 1.0)
	# a little mouse, its right button lit
	draw_rect(Rect2(0, 14, 9, 10), TILE[0]); draw_rect(Rect2(1, 15, 7, 8), Color("d8c8b0")); draw_rect(Rect2(1, 15, 1, 1), TILE[0]); draw_rect(Rect2(7, 15, 1, 1), TILE[0]); draw_rect(Rect2(5, 15, 2, 3), Color("d8502e")); draw_rect(Rect2(7, 16, 1, 2), Color("d8502e")); draw_rect(Rect2(4, 15, 1, 3), TILE[0]); draw_rect(Rect2(1, 18, 7, 1), TILE[0])
