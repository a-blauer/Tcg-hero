class_name WorkFilmBar
extends WorkFilm
## The first Sleeve Cutter: a hot bar on a wooden handle. Set it on each chalk line, hold it down while the film melts from cloudy to
## clear, and lift it before it burns. Then pull the three sleeves apart along the welds.

const LINES := [88.0, 176.0, 258.0]
var ci := 0                     # which seam is next
var melts := [0.0, 0.0, 0.0]
var offs := [0.0, 0.0, 0.0]     # how far from its line each was made
var bar := Vector2(350, 122)    # where the bar is
var down_a := 0.0
var on := false
var pulled := 0.0               # the sleeves drawn apart
var pulling := false
var from := 0.0

func begin() -> void:
	view = "top"; steps = ["Weld the first seam", "Weld the second seam", "Weld the third seam", "Pull the sleeves apart"]; hint = "Hold the hot bar on the line. Lift it when the film turns clear."

func press(p: Vector2) -> void:
	if ci < 3:
		var x: float = FILM.position.x + float(LINES[ci])
		if absf(p.x - x) > 22.0 or p.y < FILM.position.y - 24.0 or p.y > FILM.end.y + 24.0: pop("Set it on the gold line", p, GOLD); return
		on = true; offs[ci] = p.x - x; bar = Vector2(p.x, FILM.get_center().y); Sfx.play("press", 0.4)
	elif FILM.grow(14).has_point(p): pulling = true; from = p.x - pulled * 90.0; Sfx.play("grab", 0.4)
func release(_p: Vector2) -> void:
	pulling = false
	if not on: return
	on = false; var m := float(melts[ci]); var q := judge(m) * near(float(offs[ci]), 0.0, 3.0 * ease, 16.0)
	word(q, "A clear seam", "It will hold", "Burned" if m > BURN else ("Still cloudy" if m < CLEAR else "Off the line"), Vector2(bar.x, FILM.position.y - 10.0)); mark(["First seam", "Second seam", "Third seam"][ci], q); ci += 1
	next_step("Now the next line. Hold until it turns clear." if ci < 3 else "Drag the film to the right to pull the sleeves apart.")
func moved(p: Vector2, _rel: Vector2) -> void:
	if pulling and held:
		var was := int(pulled * 3.0); pulled = clampf((p.x - from) / 90.0, pulled, 1.0)
		if int(pulled * 3.0) > was: Sfx.play("snip", 0.5)
		if pulled >= 1.0: pulling = false; hint = "Three sleeves, clear and tight."; Sfx.play("card", 0.5); wrap_up(0.5)

func tick(dt: float) -> void:
	tick_steam(dt); down_a = move_toward(down_a, 1.0 if on else 0.0, dt * 12.0)
	if on and held:
		var was := float(melts[ci]); melts[ci] = minf(1.2, was + dt * 0.95)
		if rng.randf() < dt * 14.0: puff(Vector2(bar.x + rng.randf_range(-5, 5), FILM.position.y + rng.randf_range(0, FILM.size.y)))
		if was < CLEAR and float(melts[ci]) >= CLEAR: Sfx.play("beat_good", 0.5); say("Clear. Lift the bar.")
		if was < BURN and float(melts[ci]) >= BURN: Sfx.play("fumble", 0.4); say("It is burning. Lift the bar!")
	elif ci < 3: bar = bar.lerp(Vector2(clampf(mouse.x, 20.0, 360.0), FILM.get_center().y), minf(1.0, dt * 14.0))

func paint() -> void:
	rubber(FILM)
	if pulled <= 0.0:
		film(FILM)
		for k in 3:
			var x: float = FILM.position.x + float(LINES[k])
			if k < ci or (k == ci and float(melts[k]) > 0.0): seam(x + float(offs[k]), FILM.position.y, FILM.size.y, float(melts[k]))
			else:
				for j in 16: R(x, FILM.position.y + j * 8, 1, 5, P("gold", 4) if k == ci else P("ui_paper", 2))
		R(FILM.position.x, FILM.end.y - 5, FILM.size.x, 4, Color(P("foam", 1), 0.5))                                    # the fold along the foot: already closed
		if ci < 3 and not on: arrow(Vector2(FILM.position.x + float(LINES[ci]), FILM.position.y - 34), Vector2(FILM.position.x + float(LINES[ci]), FILM.position.y - 14))
	else:
		for k in 3: var sx := FILM.position.x + 12.0 + k * (62.0 + pulled * 30.0); sleeve(sx, FILM.position.y + 18.0 - pulled * 4.0, 58, 88, judge(float(melts[k])))
	if ci < 3 or down_a > 0.0:                                                                                   # the bar, and the wooden grip it is held by
		var by := FILM.position.y; hot_bar(bar.x, by, FILM.size.y, down_a, float(melts[mini(ci, 2)])); var up := (1.0 - down_a) * 5.0
		cylv(bar.x - 7 - up * 0.4, by + 34 - up, 15, 56, "wood", 4 if on else 3); R(bar.x - 6 - up * 0.4, by + 38 - up, 13, 2, P("brass", 3)); R(bar.x - 6 - up * 0.4, by + 84 - up, 13, 2, P("brass", 3))
	draw_steam()
	blk(326, 178, 58, 66, "wood", 2); R(330, 182, 50, 58, P("wood", 0))      # the tray of sleeves
	for k in mini(3, int(last_piece.get("n", 0))): sleeve(336 + k * 2, 184 - k * 2, 38, 50)
	if ci >= 3 and pulled <= 0.0: cue_ring(FILM.get_center(), 18.0); arrow(FILM.get_center() + Vector2(24, 0), FILM.get_center() + Vector2(56, 0))
func leave(c: Dictionary) -> void: c["n"] = int(last_piece.get("n", 0)) + 1

func prize(c: Vector2) -> Vector2: return show_sleeves(c, 3)
