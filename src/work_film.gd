class_name WorkFilm
extends WorkGame
## 1.7.1: card sleeves, made by welding film with heat. What the three Sleeve Cutters share: the film (cloudy until it has melted together,
## clear when it is right, brown when it has burned), the finished sleeves and the little stack they go on.

const CLEAR := 0.62             # the melt at which the seam turns clear, and the most it will take
const BURN := 0.86
const FILM := Rect2(44, 60, 264, 124)
const SW3 := 88.0               # a sleeve's width in the strip

func judge(m: float) -> float: return near(m, (CLEAR + BURN) / 2.0, (BURN - CLEAR) / 2.0 * minf(1.3, ease), 0.24)
func seam_col(m: float) -> Color:
	## A seam's color by how far it has melted.
	if m > BURN: return P("bark", 3).lerp(P("bark", 1), clampf((m - BURN) / 0.3, 0.0, 1.0))
	if m >= CLEAR: return P("foam", 2)
	return P("ice", 1).lerp(P("ice", 2), m / CLEAR)
func seam(x: float, y: float, h: float, m: float) -> void:
	## One weld, top to bottom: beads of cloud that run together into a bright clear line.
	var c := seam_col(m); R(x - 3, y, 7, h, Color(c, 0.3 if m >= CLEAR and m <= BURN else 0.35 + 0.5 * minf(1.0, m / CLEAR)))
	if m < CLEAR:
		for k in int(h / 6.0): R(x - 2 + (k % 2) * 3, y + 2 + k * 6, 2, 3, Color(P("foam", 0), 0.7 * (1.0 - m / CLEAR)))
	else: R(x - 1, y, 1, h, P("foam", 2) if m <= BURN else P("bark", 0)); R(x + 3, y, 1, h, P("ice", 2) if m <= BURN else P("bark", 1))
	if m > BURN:
		for k in 5: ballm(x + sin(k * 2.3) * 2.0, y + 10 + k * (h - 20.0) / 4.0, 3, "bark", 2)
func film(r: Rect2, a := 1.0) -> void:
	## Two layers of film lying one on the other: pale, see-through, lit in long slanting lines.
	shadow_r(r.position.x + 3, r.position.y + 4, r.size.x, r.size.y, 0.26 * a)
	R(r.position.x, r.position.y, r.size.x, r.size.y, Color(P("ice", 2), 0.5 * a)); R(r.position.x, r.position.y, r.size.x, 1, Color(P("ice", 4), a)); R(r.position.x, r.end.y - 1, r.size.x, 1, Color(P("ice", 1), a))
	R(r.position.x, r.position.y, 1, r.size.y, Color(P("ice", 4), a)); R(r.end.x - 1, r.position.y, 1, r.size.y, Color(P("ice", 1), a))
	for y in range(3, int(r.size.y) - 3, 1):
		for s in [18.0, 26.0, 104.0, 192.0, 200.0]:
			var x: float = s + 30.0 - y * 0.4
			if x > 2.0 and x < r.size.x - 6.0: R(r.position.x + x, r.position.y + y, 3, 1, Color(P("foam", 1), 0.16 * a))
func sleeve(x: float, y: float, w := 44.0, h := 60.0, q := 1.0) -> void:
	## A finished sleeve lying on the bench, with one of your cards showing through it.
	shadow_r(x + 2, y + 3, w, h, 0.3); card_back(Rect2(x + 4, y + 5, w - 8, h - 8)); R(x, y, w, h, Color(P("ice", 3), 0.3))
	R(x, y, 1, h, P("ice", 4)); R(x, y + h - 1, w, 1, P("ice", 3)); R(x + w - 1, y, 1, h, P("ice", 2)); R(x, y, w, 1, Color(P("ice", 4), 0.6))
	for k in 24: R(x + 8 + k * 0.4, y + 8 + k, 2, 1, Color(P("foam", 2), 0.4))
	if q < 0.72: R(x + w - 4, y + 6, 3, h - 12, P("bark", 2))
func rubber(r: Rect2) -> void:
	## The heat-proof bed the film lies on: dark rubber in an iron frame.
	blk(r.position.x - 10, r.position.y - 10, r.size.x + 20, r.size.y + 20, "iron", 2); R(r.position.x - 6, r.position.y - 6, r.size.x + 12, r.size.y + 12, P("ink", 1)); R(r.position.x - 6, r.position.y - 6, r.size.x + 12, 1, P("ink", 0))
	for k in int((r.size.y + 8) / 8.0): R(r.position.x - 4, r.position.y - 2 + k * 8, r.size.x + 8, 1, Color(P("ink", 2), 0.6))
	for q in [r.position + Vector2(-9, -9), Vector2(r.end.x + 7, r.position.y - 9), Vector2(r.position.x - 9, r.end.y + 7), r.end + Vector2(7, 7)]: rivet(q.x, q.y, "brass")
func hot_bar(x: float, y: float, h: float, down: float, m := 0.0) -> void:
	## The sealing bar from above: a hot copper blade under a brass back, glowing where it bites.
	var up := (1.0 - down) * 5.0
	if up > 0.5: R(x - 4 + up, y - 4 + up * 1.5, 12, h + 8, Color(P("shadow", 0), 0.3))
	blk(x - 6 - up * 0.4, y - 8 - up, 13, h + 16, "copper", 3); R(x - 2 - up * 0.4, y - 5 - up, 4, h + 10, P("fire", 3) if down > 0.5 else P("ember", 3)); R(x - 2 - up * 0.4, y - 5 - up, 1, h + 10, P("fire", 5) if down > 0.5 else P("fire", 2))
	glow(Vector2(x, y + h / 2.0), 54.0 + 20.0 * m, P("fire", 3), 0.16 + 0.24 * down)
var steam := []
func puff(p: Vector2) -> void: steam.append({"p": p, "t": 0.0, "v": Vector2(rng.randf_range(-8, 8), rng.randf_range(-26, -12))})
func tick_steam(dt: float) -> void:
	for s in steam.duplicate():
		s.t += dt; s.p += s.v * dt
		if s.t > 0.8: steam.erase(s)
func draw_steam() -> void:
	for s in steam: disc(s.p.x, s.p.y, 2.0 + s.t * 7.0, Color(P("foam", 1), 0.34 * (1.0 - s.t / 0.8)))
