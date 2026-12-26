class_name Airship
extends Sprite2D
## 1.17.0: the blimp at a landing (art_src/art270_blimps.py). It hangs behind what is built there, and rides up and down on the air a pixel or two at a time,
## with its shadow on the ground under it. 1.18.0: where it hangs and what holds it is each landing's own (Landing, data/yards.json): the ropes, chains or
## vines are drawn here, from the blimp to whatever they are tied to, and give as it rides.
const HOME := [24, -12, "l"]                # over Inkhaven's own dock
const STUFF := {"rope": ["straw", 3, 1], "chain": ["iron", 4, 1], "vine": ["leaf_dark", 4, 1], "hide": ["leather", 3, 1], "reed": ["reed", 3, 1], "wire": ["silver", 3, 1], "gilt": ["gold", 3, 1]}
var home := Vector2.ZERO
var t := 0.0
static func moor(dock: Sprite2D, zone: String, make: int) -> Airship:
	var Y: Dictionary = Landing.yard(zone, make) if make < 3 else {}; var m: Array = Y.get("ship", HOME); var id := "blimp_ship_%s_%s" % [zone if DB.batlas.has("blimp_ship_%s_r" % zone) else "home", m[2]]
	var d: Dictionary = DB.batlas[id]; var a := Airship.new(); a.name = "Ship"; a.texture = DB.building_tex(id); a.centered = false; a.offset = Vector2(-int(d.w) / 2, -int(d.h)); a.set_meta("cell", id)
	a.home = Vector2(m[0], m[1]); a.position = a.home; a.show_behind_parent = true; a.t = float(absi(hash(zone + str(make))) % 100)
	var sh := Sprite2D.new(); sh.texture = DB.t("fx/light_soft"); sh.show_behind_parent = true; sh.modulate = Color(0.05, 0.06, 0.12, 0.34); sh.scale = Vector2(116.0, 26.0) / Vector2(sh.texture.get_size()); sh.position = Vector2(float(m[0]), float(m[3]) if m.size() > 3 else -9.0)
	dock.add_child(sh); dock.add_child(a)
	if not Y.get("ropes", []).is_empty(): var r := Ropes.new(); r.ship = a; r.list = Y.ropes; dock.add_child(r)
	return a
func _process(dt: float) -> void:
	t += dt; position = home + Vector2(0.0, roundf(sin(t * 1.15) * 1.6))

class Ropes extends Node2D:
	## What holds it: a line of whole pixels from a point on the blimp to a post, slack in the middle, light above and dark below.
	var ship: Airship; var list: Array = []; var was := 99.0
	func _process(_dt: float) -> void:
		if ship.position.y != was: was = ship.position.y; queue_redraw()
	func _draw() -> void:
		for r in list:
			var a := ship.position + Vector2(float(r[0]), float(r[1])); var b := Vector2(float(r[2]), float(r[3])); var st: Array = STUFF.get(String(r[5]), STUFF.rope); var ch: bool = String(r[5]) == "chain"
			var hi := FxDraw.c(String(st[0]), int(st[1])); var lo := FxDraw.c(String(st[0]), int(st[2])); var n := maxi(2, int(maxf(absf(b.x - a.x), absf(b.y - a.y) + float(r[4])))); var last := Vector2(9999, 9999)
			for i in n + 1:
				var u := i / float(n); var q := a.lerp(b, u); q.y += float(r[4]) * 4.0 * u * (1.0 - u); q = q.round()
				if q == last: continue
				last = q
				if ch and i % 4 == 3: draw_rect(Rect2(q, Vector2(1, 1)), lo); continue
				draw_rect(Rect2(q + Vector2(0, 1), Vector2(1, 1)), lo); draw_rect(Rect2(q, Vector2(1, 1)), hi)
