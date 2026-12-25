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
	var f := _process_look()
	if f != shown or stage == 1: shown = f; queue_redraw()
	if stage != was:
		if stage == 2:
			hit_done = false
			if world.player != null and world.player.position.distance_to(position) < 150.0: Sfx.play("clack", 0.35)
	if stage == 2 and not hit_done:
		var pl = world.player
		if not pl.dead and absf(pl.position.x - position.x) < 9.0 and absf(pl.position.y - position.y) < 8.0: hit_done = true; pl.take_hit(dmg, position + Vector2(0, 6)); G.tip("trap", "The spikes go up and down. Cross when they are down.")

var shown := -1               # the frame on show
func _process_look() -> int:
	## Which picture of the plate: 0 flat, 1 the points showing, 2 and 3 on the way up, 4 and 5 up, 6 going down (art_src/art270_trap.py).
	if t < REST: return 6 if t < 0.09 else 0
	if t < REST + WARN: return 1
	var u := t - REST - WARN; return 2 if u < 0.04 else (3 if u < 0.08 else (5 if u < 0.16 else 4))
func _draw() -> void:
	draw_texture_rect_region(DB.t("world/spikes"), Rect2(-12, -22, 24, 30), Rect2(maxi(0, shown) * 24, 0, 24, 30))
	if stage == 1: draw_rect(Rect2(-7.5, -6.5, 15, 15), Color(0.95, 0.24, 0.18, 0.55 + 0.4 * sin(t * 22.0)), false, 1.0)      # the warning: its rim glows red
