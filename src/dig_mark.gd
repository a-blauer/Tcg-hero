class_name DigMark
extends Node2D
## Drawn over the darkness: the edge of what your next blow takes, and the gleam of what lies in the rock near you.
var dig: Dig; var tiles: Array = []; var t := 0.0; var tick := 0.0
const COL := {1: "8a94a8", 2: "ffb070", 3: "f4f2ff", 4: "7cf59a", 5: "7cc0ff", 6: "70e8c8", 7: "ffe28a", 8: "ffe066", 9: "ffc050", 10: "b0a8c0", 11: "ffffff", 12: "ffffff", 13: "ffa0dc", 14: "a0f0ff", 15: "e8ecff", 16: "70ffa8", 17: "fff0a0", 18: "90d8ff", 19: "fff070", 20: "a890c0", 21: "90b0ff", 22: "7080e0", 23: "ffe060", 24: "f0a0ff", 25: "c890ff", 26: "fff0c0"}
const SHINES := [3, 4, 5, 13, 15, 16, 17, 23, 24, 25]      # what glows a little through the rock
func _process(dt: float) -> void:
	t += dt; visible = dig.on()
	if not visible: return
	tick -= dt
	if tick <= 0.0:
		tick = 0.04; var p: Player = dig.w.player
		tiles = dig.look(p) if p != null and not p.dead and not (dig.w.hud != null and dig.w.hud.blocking()) and not p.laying() and p.dig_ready() else []
	queue_redraw()
func _draw() -> void:
	_gleams()
	if tiles.is_empty(): return
	var a := 0.62 + 0.12 * sin(t * 5.0); var hard: bool = not dig.breaks(tiles[0]); var c := Color(1.0, 0.94, 0.72, a) if not hard else Color(1.0, 0.5, 0.42, a)
	for q in tiles:
		var o := Dig.p_of(q) - Vector2(8, 8)
		for s in [[Vector2i(0, -1), Rect2(o, Vector2(16, 1))], [Vector2i(0, 1), Rect2(o + Vector2(0, 15), Vector2(16, 1))], [Vector2i(-1, 0), Rect2(o, Vector2(1, 16))], [Vector2i(1, 0), Rect2(o + Vector2(15, 0), Vector2(1, 16))]]:
			if not tiles.has(q + s[0]): draw_rect(s[1], c)
func _gleams() -> void:
	## Essence glows a little through the rock, and ore glints now and then: near you, and fainter the deeper it lies.
	var v := get_viewport().get_visible_rect().size; var p: Vector2 = dig.w.player.position; var c := Dig.t_of(p)
	for y in range(c.y - 9, c.y + 10):
		for x in range(c.x - 13, c.x + 14):
			if not DigGen.inside(x, y): continue
			var i := y * Dig.W + x; var s := int(dig.gen.stuff[i])
			if s == 0 or int(dig.gen.mat[i]) == DigGen.OPEN: continue
			var at := Dig.p_of(Vector2i(x, y)); var d := at.distance_to(p) / 16.0; var near := clampf((12.5 - d) / 6.0, 0.0, 1.0); var h := absi(hash([x, y, 5]))
			if near <= 0.0: continue
			var col := Color(String(COL[s]))
			if s in SHINES:
				var g := (0.16 + 0.05 * sin(t * 1.7 + h % 7)) * near; draw_texture_rect(dig.w.lighting.halo_tex, Rect2(at - Vector2(13, 13), Vector2(26, 26)), false, Color(col.r, col.g, col.b, g))
			var every := 2.6 + float(h % 30) * 0.1; var k := fmod(t + float(h % 97) * 0.13, every)
			if k < 0.36 and s != 1:
				var r: int = [1, 2, 3, 2, 1][clampi(int(k / 0.072), 0, 4)]; var o := Vector2(h % 7 - 3, (h / 7) % 7 - 3)
				FxDraw.star(get_canvas_item(), (at + o).round(), r, Color(col.r, col.g, col.b, 0.9 * near), Color(1, 1, 1, near))
