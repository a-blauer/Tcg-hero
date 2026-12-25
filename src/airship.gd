class_name Airship
extends Sprite2D
## 1.17.0: the blimp at a landing (art_src/art270_blimps.py). It hangs behind what is built there, held by its nose, and rides up and down on the air a pixel
## or two at a time, with its shadow on the ground under it. It was painted into the landing itself, no longer than a cart.
const MOOR := [[-24, -12, "r"], [14, -20, "l"], [-26, -27, "r"], [24, -12, "l"]]      # by the landing's make (stage, field, tower, and the one in the city): where the foot of its picture hangs from the foot of the landing's, and which way it points
var home := Vector2.ZERO
var t := 0.0
static func moor(dock: Sprite2D, zone: String, make: int) -> Airship:
	var m: Array = MOOR[clampi(make, 0, 3)]; var id := "blimp_ship_%s_%s" % [zone if DB.batlas.has("blimp_ship_%s_r" % zone) else "home", m[2]]
	var d: Dictionary = DB.batlas[id]; var a := Airship.new(); a.name = "Ship"; a.texture = DB.building_tex(id); a.centered = false; a.offset = Vector2(-int(d.w) / 2, -int(d.h)); a.set_meta("cell", id)
	a.home = Vector2(m[0], m[1]); a.position = a.home; a.show_behind_parent = true; a.t = float(absi(hash(zone + str(make))) % 100)
	var sh := Sprite2D.new(); sh.texture = DB.t("fx/light_soft"); sh.show_behind_parent = true; sh.modulate = Color(0.05, 0.06, 0.12, 0.34); sh.scale = Vector2(116.0, 26.0) / Vector2(sh.texture.get_size()); sh.position = Vector2(float(m[0]), -9.0)
	dock.add_child(sh); dock.add_child(a); return a
func _process(dt: float) -> void:
	t += dt; position = home + Vector2(0.0, roundf(sin(t * 1.15) * 1.6))
