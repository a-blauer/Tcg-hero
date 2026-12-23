class_name Trap
extends Node2D
## 1.1.0: a spike plate in a dungeon's or cave's floor. It keeps time: it lies flat, the points show for a moment (the warning), then they are
## up, and whoever stands on it is hurt. A row of them across a passage goes one after another, so there is always a moment to cross.
const REST := 1.9
const WARN := 0.65
const UP := 0.55
var world
var dmg := 10.0
var phase := 0.0             # where in its round it starts: a row of them is staggered by this
var t := 0.0
var hit_done := false
var stage := 0               # 0 flat, 1 the points showing, 2 up

func _ready() -> void:
	t = phase; z_index = 0; y_sort_enabled = false

func _process(_dt: float) -> void:
	if world == null or world.freeze > 0.0 or (world.hud != null and world.hud.window_open() and not Net.on): return
	t = fposmod(Net.beat + phase, REST + WARN + UP)                   # 1.9.0: by the clock every player shares: up for one is up for all
	var was := stage; stage = 0 if t < REST else (1 if t < REST + WARN else 2)
	if stage != was:
		queue_redraw()
		if stage == 2:
			hit_done = false
			if world.player != null and world.player.position.distance_to(position) < 150.0: Sfx.play("clack", 0.35)
	if stage == 2 and not hit_done:
		var pl = world.player
		if not pl.dead and absf(pl.position.x - position.x) < 9.0 and absf(pl.position.y - position.y - 2.0) < 7.0: hit_done = true; pl.take_hit(dmg, position + Vector2(0, 6)); G.tip("trap", "The spikes go up and down. Cross when they are down.")

func _draw() -> void:
	var ink := Color("1a1220")
	draw_rect(Rect2(-8, -5, 16, 11), ink); draw_rect(Rect2(-7, -4, 14, 9), Color("4a4354")); draw_rect(Rect2(-7, -4, 14, 1), Color("6a6276")); draw_rect(Rect2(-7, 4, 14, 1), Color("332d3c"))
	for i in 4:
		var x := -6 + i * 4; var y := -2 + (i % 2) * 3
		draw_rect(Rect2(x, y, 2, 2), ink)                              # the holes the points come from
		if stage == 1: draw_rect(Rect2(x, y - 2, 2, 3), Color("c9c4d4")); draw_rect(Rect2(x, y - 2, 1, 1), Color("ffffff"))
		elif stage == 2:
			draw_rect(Rect2(x - 1, y - 9, 4, 11), ink); draw_rect(Rect2(x, y - 8, 2, 9), Color("c9c4d4")); draw_rect(Rect2(x, y - 8, 1, 9), Color("efeaf6")); draw_rect(Rect2(x, y - 9, 1, 1), Color("ffffff"))
	if stage == 1: draw_rect(Rect2(-8, -5, 16, 11), Color(0.88, 0.2, 0.18, 0.9), false, 1.0)      # the warning: its rim goes red
