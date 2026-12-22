class_name WorkBind
extends WorkGame
## 1.7.1: binder covers, stitched in leather. What the three Binder Benches share: the cover lying open on the cutting board (two boards
## and a spine, all in one hide), the chalk line the seam follows, waxed thread, and the brass corners and rings that go on when it is sewn.

const COVER := Rect2(52, 52, 236, 160)
const SPINE := 26.0
var hide := "leather"
var fitted := 0.0               # the corners and rings going on at the end, 0 to 1

func pick() -> void: hide = ["leather", "cloth_red", "cloth_navy", "cloth_green"][rng.randi() % 4]
func board() -> void:
	## The board the work is done on: end-grain, with old cuts in it.
	shadow_r(24, 34, 296, 204, 0.3); blk(20, 28, 300, 204, "wood_dark", 3); R(24, 32, 292, 196, P("wood", 1))
	for k in 12: R(24, 32 + k * 16.5, 292, 1, P("wood", 0))
	for q in [[60, 220, 40], [210, 40, 60], [270, 214, 30], [40, 44, 24]]: line(Vector2(q[0], q[1]), Vector2(q[0] + q[2], q[1] + 5), 1, P("wood", 0))
func cover(r := COVER) -> void:
	shadow_r(r.position.x + 4, r.position.y + 5, r.size.x, r.size.y, 0.36)
	R(r.position.x + 2, r.position.y, r.size.x - 4, r.size.y, P(hide, 0)); R(r.position.x, r.position.y + 2, r.size.x, r.size.y - 4, P(hide, 0))
	R(r.position.x + 1, r.position.y + 1, r.size.x - 2, r.size.y - 2, P(hide, 2)); R(r.position.x + 2, r.position.y + 1, r.size.x - 4, 1, P(hide, 4)); R(r.position.x + 1, r.position.y + 2, 1, r.size.y - 4, P(hide, 3)); R(r.position.x + 2, r.end.y - 2, r.size.x - 4, 1, P(hide, 1))
	for k in 150: R(r.position.x + 4 + (k * 53) % int(r.size.x - 8), r.position.y + 4 + (k * 31) % int(r.size.y - 8), 1 + k % 2, 1, P(hide, 3 if k % 3 == 0 else 1))      # the grain
	var cx := r.get_center().x
	for x in [cx - SPINE / 2.0, cx + SPINE / 2.0]: R(x, r.position.y + 1, 1, r.size.y - 2, P(hide, 0)); R(x + 1, r.position.y + 1, 1, r.size.y - 2, P(hide, 3))
	R(cx - SPINE / 2.0 + 2, r.position.y + 1, SPINE - 3, r.size.y - 2, Color(P("shadow", 0), 0.16))
func trim(r := COVER) -> void:
	## The brass: four corners and three rings, dropping into place as `fitted` runs.
	if fitted <= 0.0: return
	var a := clampf(fitted * 2.0, 0.0, 1.0); var d := roundf((1.0 - ease_in(a)) * 14.0)
	for q in [[r.position.x, r.position.y, 1, 1], [r.end.x, r.position.y, -1, 1], [r.position.x, r.end.y, 1, -1], [r.end.x, r.end.y, -1, -1]]:
		var c := Vector2(q[0] - q[2] * d, q[1] - q[3] * d)
		poly(PackedVector2Array([c, c + Vector2(20 * q[2], 0), c + Vector2(0, 20 * q[3])]), P("brass", 0)); poly(PackedVector2Array([c + Vector2(q[2], q[3]), c + Vector2(17 * q[2], q[3]), c + Vector2(q[2], 17 * q[3])]), P("brass", 3))
		line(c + Vector2(2 * q[2], 2 * q[3]), c + Vector2(13 * q[2], 2 * q[3]), 1, P("brass", 5)); rivet(c.x + 5 * q[2] - 1, c.y + 5 * q[3] - 1, "brass")
	var b := clampf(fitted * 2.0 - 1.0, 0.0, 1.0)
	if b > 0.0:
		for k in 3: var y := r.position.y + 34.0 + k * (r.size.y - 68.0) / 2.0; ringm(r.get_center().x, y - (1.0 - b) * 10.0, 11, 3, "steel", 4)
		shop_mark(Vector2(r.position.x + r.size.x * 0.76, r.get_center().y), 16.0 * b + 2.0)
static func ease_in(t: float) -> float: return t * t * (3.0 - 2.0 * t)
func hole(p: Vector2, q := 1.0) -> void: R(p.x - 1, p.y - 1, 3, 3, P("ink", 0)); R(p.x - 1, p.y + 2, 3, 1, P(hide, 4)); if q < 0.6: R(p.x + 2, p.y - 1, 2, 1, P("ink", 0))
func stitch(a: Vector2, b: Vector2, over := true) -> void:
	## One stitch of waxed linen from hole to hole, proud of the leather with its own shadow; the ones on the far side only dent it.
	if over: line(a + Vector2(1, 2), b + Vector2(1, 2), 2, Color(P("shadow", 0), 0.4)); line(a, b, 3, P("cloth_white", 1)); line(a, b, 1, P("cloth_white", 4))
	else: line(a, b, 1, P(hide, 1))
func chalk(pts: PackedVector2Array, from := 0) -> void:
	for i in range(from, pts.size() - 1): if i % 3 != 2: line(pts[i], pts[i + 1], 1, P("ui_paper", 4))
func finish(dt: float, delay := 0.35) -> bool:
	## The brass goes on. True once, when it is all in place.
	if fitted <= 0.0 or fitted >= 1.0: return false
	var was := fitted; fitted = minf(1.0, fitted + dt / delay)
	if was < 0.5 and fitted >= 0.5: Sfx.play("clack", 0.6)
	if fitted >= 1.0: Sfx.play("place", 0.6); return true
	return false
