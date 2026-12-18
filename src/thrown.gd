class_name Thrown extends Node2D
## 0.57.0: something an enemy throws along a line: a net that opens as it flies, or a harpoon on a rope that is hauled back.
## 0.92.0: drawn in whole pixels and palette colours (FxDraw): a net of knotted cord in two tones, a harpoon of steel on a hemp line.
var kind := "net"
var from := Vector2.ZERO
var to := Vector2.ZERO
var t := 0.0
const FLY := 0.14

static func cast(world, kind_: String, from_: Vector2, to_: Vector2) -> void:
	var n := Thrown.new(); n.kind = kind_; n.from = from_; n.to = to_; n.z_index = 3; world.fx_root.add_child(n)

func _process(dt: float) -> void:
	t += dt; queue_redraw()
	if t > (FLY + 0.12 if kind == "net" else FLY + 0.3): queue_free()

func _draw() -> void:
	var ci := get_canvas_item(); FxDraw.snap_origin(ci, self)
	var up := Vector2(0, -9)
	if kind == "net":
		var k: float = clampf(t / FLY, 0.0, 1.0); var c: Vector2 = from.lerp(to, k) + up + Vector2(0, -10.0 * sin(k * PI)); var r: float = 3.0 + 8.0 * k
		var a: float = 1.0 - clampf((t - FLY) / 0.12, 0.0, 1.0); Thrown.net(self, c, r, a)
	else:
		var k2: float = clampf(t / FLY, 0.0, 1.0) if t < FLY + 0.06 else 1.0 - clampf((t - FLY - 0.06) / 0.24, 0.0, 1.0)
		var tip: Vector2 = from.lerp(to, k2) + up; var d: Vector2 = (to - from).normalized(); var n: Vector2 = d.orthogonal()
		FxDraw.line(ci, from + up, tip - d * 7.0, FxDraw.c("straw", 1))                                     # the line, paid out and hauled back
		FxDraw.line(ci, tip - d * 7.0, tip, FxDraw.c("steel", 4)); FxDraw.line(ci, tip - d * 7.0 + n, tip + n * 0.4, FxDraw.c("steel", 2))      # the shaft, lit and shaded
		FxDraw.line(ci, tip, tip - d * 4.0 + n * 3.0, FxDraw.c("steel", 5)); FxDraw.line(ci, tip, tip - d * 4.0 - n * 3.0, FxDraw.c("steel", 3))      # the barbed head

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
