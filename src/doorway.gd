class_name Doorway
extends ShopRoom
## 1.10.1: what of a doorway inside the shop stands in front of whoever is in it: the top of the wall, the beam over the opening and its
## two posts, drawn a second time in among the people, at the line where the wall meets the floor. So anyone going through passes under
## the beam: feet first out of sight behind the wall's top, then seen through the opening, then out in front of it.
var piece := ""; var x0 := 0.0; var dy := 0.0; var line_y := 0.0; var room_id := ""; var sign_text := ""; var sign_col := Color.WHITE; var plate_col := Color.TRANSPARENT
const IN_L := 7.0; const IN_R := 41.0; const IN_T := 11.0      # the opening within the piece's own picture

static func put(w, ents: Node, p: String, x: float, y: float, id: String, text := "", col := Color.WHITE, knob := Color.TRANSPARENT) -> Doorway:
	var d := Doorway.new(); d.world = w; d.piece = p; d.x0 = x; d.dy = y; d.room_id = id; d.sign_text = text; d.sign_col = col; d.plate_col = knob
	d.position = Vector2(x + T, y); ents.add_child(d); return d

func _process(_dt: float) -> void: pass
func _draw() -> void:
	if world == null: return
	load_pieces(); draw_set_transform(-position)
	var a: Array = at[piece]; var px := x0 - 9.0; var top := dy - float(a[4]); var w := float(a[2])
	cap(self, Rect2(px, dy - WALL_H - CAP_H, w, CAP_H))
	if top > dy - WALL_H:                                              # a lower door: the wall's own face shows above its beam
		var f: Array = fin_at.walls[finish_of(room_id, "wall")]; var base := float(world.shop_rect().position.x * T) - 4.0; var x := px
		if room_id == "up": base = float(world.up_rect().position.x * T) - 4.0
		elif room_id == "back": base = float(world.back_rect().position.x * T) - 4.0
		while x < px + w:
			var sx := fposmod(x - base, 16.0); var cw := minf(16.0 - sx, px + w - x)
			draw_texture_rect_region(fin_tex, Rect2(x, dy - WALL_H, cw, top - dy + WALL_H), Rect2(float(f[0]) + sx, float(f[1]), cw, top - dy + WALL_H)); x += cw
	for r in [Rect2(0, 0, w, IN_T), Rect2(0, IN_T, IN_L, float(a[3]) - IN_T), Rect2(IN_R, IN_T, w - IN_R, float(a[3]) - IN_T)]:      # the beam and the two posts
		draw_texture_rect_region(tex, Rect2(Vector2(px, top) + r.position, r.size), Rect2(Vector2(float(a[0]), float(a[1])) + r.position, r.size))
	for k in 4: draw_rect(Rect2(px + IN_L, top + IN_T + k * 3.0, IN_R - IN_L, 3.0), Color(0.08, 0.05, 0.1, [0.45, 0.3, 0.18, 0.08][k]))      # the shade under the beam falls on whoever is there
	if sign_text != "": plate(self, x0 + T, line_y, sign_text, sign_col)
	if plate_col.a > 0.0: draw_rect(Rect2(x0 + T - 4, dy - 37, 8, 6), INK); draw_rect(Rect2(x0 + T - 3, dy - 36, 6, 4), plate_col)
	draw_set_transform(Vector2.ZERO)
