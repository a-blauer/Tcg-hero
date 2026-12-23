class_name SeamGlint
extends Node2D
## 1.7.0: the crack in an ore that catches the light: a star that opens on it for half a second in every second and a half, when you stand near.
var world
var tile := 0
var on := false

static func make(w, i: int) -> SeamGlint:
	var g := SeamGlint.new(); g.world = w; g.tile = i; g.move(); return g
func move() -> void:
	## Where on the rock it shows: on a big one, somewhere new after each piece comes away.
	var p: Dictionary = world.prop_at.get(tile, {}); var big: bool = not p.is_empty() and DB.props[p.id].has("chips"); var st: int = World.chip_stage(p) if big else 0; var h := absi(hash(tile * 7 + st))
	position = Vector2(float(h % 33) - 16.0, -9.0 - float((h / 33) % maxi(4, 30 - st * 7))) if big else Vector2(roundf(float(absi(hash(tile)) % 9) - 4.0), -9.0 - float(absi(hash(tile * 3)) % 5))

func _process(_dt: float) -> void:
	var near: bool = world.player != null and world.player.global_position.distance_to(global_position) < 46.0 and world.glinting(tile)
	if near or on: queue_redraw()
	on = near

func _draw() -> void:
	if not on: return
	var k := fposmod(world.tick_s() + float(absi(hash(tile)) % 100) * 0.015, 1.5) / 0.5; var r: int = [2, 4, 5, 5, 4, 2][clampi(int(k * 6.0), 0, 5)]; var ci := get_canvas_item()
	FxDraw.line(ci, Vector2(-3, 3), Vector2(0, 0), FxDraw.c("magic_gold", 3)); FxDraw.line(ci, Vector2(0, 0), Vector2(3, -2), FxDraw.c("magic_gold", 4)); FxDraw.star(ci, Vector2.ZERO, r, FxDraw.c("magic_gold", 4), Color.WHITE)
