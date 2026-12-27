class_name Thrown extends Node2D
## 0.57.0: something an enemy throws along a line: a net that opens as it flies, or a harpoon on a rope that is hauled back.
## 0.92.0: drawn in whole pixels and palette colours (FxDraw): a net of knotted cord in two tones, a harpoon of steel on a hemp line.
## 1.22.0: it flies, and hits whoever it meets when it gets there. (It used to hit along its whole line at once, before it was seen to leave the hand.)
## The game that runs the thrower settles whom it hits; the others see it fly, and see it stop at whoever is in its way.
const PACE := 270.0             # px a second
const WIDE := 8.0               # how near its middle has to pass
var kind := "net"
var from := Vector2.ZERO
var to := Vector2.ZERO
var gone := 0.0                 # how far it has flown
var over := -1.0                # it has reached the end of its flight, this long ago
var world = null
var by: Creature = null
var dmg := 0.0
var shown := false

static func throw(who: Creature, kind_: String, from_: Vector2, to_: Vector2, dmg_: float) -> void:
	var n := _put(who.world, kind_, from_, to_); n.by = who; n.dmg = dmg_; Net.tell("thrown", [kind_, from_, to_])
static func cast(world_, kind_: String, from_: Vector2, to_: Vector2) -> void: _put(world_, kind_, from_, to_).shown = true      # another game's
static func _put(world_, kind_: String, from_: Vector2, to_: Vector2) -> Thrown:
	var n := Thrown.new(); n.world = world_; n.kind = kind_; n.from = from_; n.to = to_; n.z_index = 3; world_.fx_root.add_child(n); return n

func _physics_process(dt: float) -> void:
	if world.freeze > 0.0 or (world.hud.window_open() and not Net.on): return
	queue_redraw()
	if over >= 0.0:
		over += dt
		if over > (0.12 if kind == "net" else 0.3): queue_free()
		return
	var d := (to - from).normalized(); var was := gone; gone = minf(gone + PACE * dt, from.distance_to(to))
	for p in world.players_here():
		if p.dead: continue
		var rel: Vector2 = p.position - from; var along := rel.dot(d)
		if along < was - 6.0 or along > gone + 4.0 or absf(rel.dot(d.orthogonal())) > WIDE: continue
		if shown: to = from + d * maxf(10.0, along); over = 0.0; return
		if p == world.player and p.iframes > 0.0 and p.state == Player.DASH: continue      # dashed through it
		Net.shape = {"kind": "line", "pos": from + d * (along - 16.0), "dir": d, "len": 32.0, "w": WIDE}; p.take_hit(dmg, from, by if is_instance_valid(by) else null, {"net": 1.6} if kind == "net" else {"pull": 1.0}); Net.shape = {}
		to = from + d * maxf(10.0, along); over = 0.0; return
	if gone >= from.distance_to(to) - 0.5 or world.blocked(from + d * gone, true) or not (world.shot_meets(from + d * was, from + d * gone) as Array).is_empty(): to = from + d * gone; over = 0.0      # (1.23.0: a trunk or a rock stops it, as it stops any shot)

func _draw() -> void:
	var ci := get_canvas_item(); FxDraw.snap_origin(ci, self); var up := Vector2(0, -9); var far := maxf(1.0, 124.0); var at := from + (to - from).normalized() * (gone if over < 0.0 else from.distance_to(to))
	if kind == "net":
		var k := clampf(gone / far, 0.0, 1.0); var c: Vector2 = at + up + Vector2(0, -8.0 * sin(k * PI)); var r := 4.0 + 7.0 * minf(1.0, k * 1.6)
		Thrown.net(self, c, r, 1.0 if over < 0.0 else 1.0 - clampf(over / 0.12, 0.0, 1.0))
	else:
		var tip: Vector2 = (at if over < 0.06 else from.lerp(to, 1.0 - clampf((over - 0.06) / 0.24, 0.0, 1.0))) + up; var d: Vector2 = (to - from).normalized(); var n: Vector2 = d.orthogonal()
		FxDraw.line(ci, from + up, tip - d * 9.0, FxDraw.c("shadow", 0, 0.6), 3); FxDraw.line(ci, from + up, tip - d * 9.0, FxDraw.c("straw", 2))      # the line, paid out and hauled back
		FxDraw.line(ci, tip - d * 10.0, tip, FxDraw.c("ink", 0), 3); FxDraw.line(ci, tip - d * 9.0, tip, FxDraw.c("steel", 4)); FxDraw.line(ci, tip - d * 9.0 + n, tip + n * 0.4, FxDraw.c("steel", 2))      # the shaft, lit and shaded
		FxDraw.line(ci, tip + d, tip - d * 5.0 + n * 4.0, FxDraw.c("steel", 5)); FxDraw.line(ci, tip + d, tip - d * 5.0 - n * 4.0, FxDraw.c("steel", 3))      # the barbed head

static func net(ci: CanvasItem, c: Vector2, r: float, a: float) -> void:
	## A round net: a rim of heavy cord and a few crossing cords, knotted where they meet. It drops away in a blink, not a fade.
	if a <= 0.0 or (a < 0.5 and int(a * 20.0) % 2 == 0): return
	var rid := ci.get_canvas_item(); var col = FxDraw.c("straw", 3); var dark = FxDraw.c("wood", 1)
	FxDraw.ring(rid, c, r + 1.0, r + 1.0, 2, dark); FxDraw.ring(rid, c, r, r, 1, col)
	for i in range(-2, 3):
		var x: float = i * r / 2.5; var h: float = sqrt(maxf(0.0, r * r - x * x))
		FxDraw.line(rid, c + Vector2(x, -h), c + Vector2(x, h), col); FxDraw.line(rid, c + Vector2(-h, x), c + Vector2(h, x), col)
	for i in range(-2, 3):
		for j in range(-2, 3):
			var q := c + Vector2(i, j) * r / 2.5
			if q.distance_to(c) < r - 1.0: FxDraw.px(rid, q, FxDraw.c("straw", 4))      # a knot at each crossing
