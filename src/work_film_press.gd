class_name WorkFilmPress
extends WorkFilm
## The second Sleeve Cutter: a foot press. The film comes off a roll at the left; draw it on until its printed marks sit under the two hot
## jaws, then hold the treadle down until both seams turn clear. Two pulls a piece.

const JAWS := [150.0, 238.0]
const TREADLE := Rect2(158, 214, 76, 28)
const PULLS := 2
var n := 0                      # pulls done
var feed := 0.0                 # how far the film has been drawn on: 1 is right under the jaws
var on_film := false
var grab_x := 0.0
var on := false
var melt := 0.0
var down_a := 0.0
var done := []                  # the melt of every pair sealed, the newest nearest the jaws
var err := 0.0
var cut_t := -1.0

func begin() -> void:
	view = "top"; steps = ["Pull the film on to the marks", "Hold the treadle until it turns clear", "Pull the film on again", "And seal it"]; hint = "Drag the film right until its gold marks are under the jaws."
	tool_note = "Seals two seams at once, for %d batches." % batch if batch > 1 else "Seals two seams at once."
	done = (last_piece.get("done", []) as Array).duplicate()
func leave(c: Dictionary) -> void: c["done"] = done.slice(-1)

func off_px() -> float: return (feed - 1.0) * 176.0
func press(p: Vector2) -> void:
	if cut_t >= 0.0: return
	if TREADLE.grow(8).has_point(p):
		if feed < 0.8: pop("Pull the film on first", Vector2(TREADLE.get_center().x, 204), GOLD); return
		on = true; err = off_px(); Sfx.play("press", 0.5); thump(1.5)
	elif Rect2(0, FILM.position.y - 10, 392, FILM.size.y + 20).has_point(p) and melt <= 0.0: on_film = true; grab_x = p.x - feed * 176.0; Sfx.play("grab", 0.4)
func release(_p: Vector2) -> void:
	if on_film:
		on_film = false
		if absf(off_px()) <= 5.0 * ease:
			if step % 2 == 0: next_step("On the marks. Hold the treadle until the seams turn clear.")
		elif feed > 0.2: say("A little %s. Line up the gold marks." % ("too far" if feed > 1.0 else "further"))
	if on:
		on = false; var q := judge(melt) * near(err, 0.0, 4.0 * ease, 20.0); mark("Pull %d" % (n + 1), q); Sfx.play("clack", 0.4)
		word(q, "Two clear seams", "They will hold", "Burned" if melt > BURN else ("Still cloudy" if melt < CLEAR else "Off the marks"), Vector2(194, FILM.position.y - 14.0))
		cut_t = 0.0
func moved(p: Vector2, _rel: Vector2) -> void:
	if on_film and held:
		var was := feed; feed = clampf((p.x - grab_x) / 176.0, 0.0, 1.12)
		if int(was * 12.0) != int(feed * 12.0): Sfx.play("paper", 0.12)

func tick(dt: float) -> void:
	tick_steam(dt); down_a = move_toward(down_a, 1.0 if on else 0.0, dt * 10.0)
	if on and held:
		var was := melt; melt = minf(1.2, melt + dt * 1.15)
		if rng.randf() < dt * 22.0: puff(Vector2(float(JAWS[rng.randi() % 2]) + rng.randf_range(-5, 5), FILM.position.y + rng.randf_range(0, FILM.size.y)))
		if was < CLEAR and melt >= CLEAR: Sfx.play("beat_good", 0.5); say("Clear. Let the treadle up.")
		if was < BURN and melt >= BURN: Sfx.play("fumble", 0.4); say("It is burning. Let go!")
	if cut_t >= 0.0:
		cut_t += dt / 0.25
		if cut_t >= 1.0:
			done.append(melt); cut_t = -1.0; melt = 0.0; feed = 0.0; n += 1; Sfx.play("snip", 0.5)
			if n >= PULLS: hint = "Sealed and cut."; wrap_up(0.35)
			else: step = 2; hint = "Pull the film on to the next marks."; stepped.emit()

func paint() -> void:
	rubber(Rect2(100, FILM.position.y, 208, FILM.size.y))
	var y := FILM.position.y; var h := FILM.size.y; var x1 := 62.0 + feed * 176.0                                      # the film's marks: the first pair's middle is at x1 - ...
	film(Rect2(24, y, 368, h), 1.0)
	for k in done.size():                                                                                       # what is already sealed rides on out to the right
		var dx: float = 176.0 * (done.size() - k) + feed * 176.0
		for j in JAWS:
			if j + dx < 388.0: seam(j + dx, y, h, float(done[k]))
	for j2 in JAWS:                                                                                             # the marks printed on the film, coming up to the jaws
		var mx: float = float(j2) + off_px()
		for m2 in [mx, mx - 176.0]:
			if m2 > 30.0:
				for q in 2: var my := y + 3.0 if q == 0 else y + h - 9.0; R(m2 - 5, my, 11, 6, P("gold", 1)); R(m2 - 4, my + 1, 9, 4, P("gold", 4)); R(m2, my, 1, 6, P("ink", 0))
		if melt > 0.0: seam(float(j2) + err, y, h, melt)
	R(24, y + h - 5, 368, 4, Color(P("foam", 1), 0.5))
	cylv(4, y - 14, 34, h + 28, "ice", 2); for k2 in 5: R(8 + k2 * 6, y - 12, 1, h + 24, Color(P("foam", 1), 0.3)); 
	blk(12, y - 22, 18, 10, "iron", 3); blk(12, y + h + 12, 18, 10, "iron", 3)                                          # the roll of film on its spindle
	for j3 in JAWS: hot_bar(float(j3), y, h, down_a, melt)
	for yy in [y - 24.0, y + h + 12.0]: blk(float(JAWS[0]) - 14, yy, float(JAWS[1]) - float(JAWS[0]) + 28, 12, "iron", 3); rivet(float(JAWS[0]) - 8, yy + 4, "brass"); rivet(float(JAWS[1]) + 6, yy + 4, "brass")      # the frame both jaws are bolted to
	var lamp := Vector2(194, y - 18); ballm(lamp.x, lamp.y, 5, "leaf" if melt >= CLEAR and melt <= BURN else ("cloth_red" if melt > 0.0 else "stone"), 4 if melt > 0.0 else 2)
	if melt >= CLEAR and melt <= BURN: glow(lamp, 22.0, P("leaf", 4), 0.5)
	draw_steam(); var dn := 2.0 if on else 0.0; blk(TREADLE.position.x, TREADLE.position.y + dn, TREADLE.size.x, TREADLE.size.y - dn, "brass", 3)
	for k3 in 5: R(TREADLE.position.x + 6 + k3 * 14, TREADLE.position.y + 5 + dn, 8, TREADLE.size.y - 10.0 - dn, P("brass", 2))
	for k4 in PULLS: ballm(TREADLE.get_center().x - 6 + k4 * 12, TREADLE.end.y + 9, 3, "leaf" if k4 < n else ("gold" if k4 == n else "stone"), 4 if k4 <= n else 1)
	if feed <= 0.02 and not on_film: cue_ring(Vector2(70, y + h / 2.0), 14.0); arrow(Vector2(90, y + h / 2.0), Vector2(124, y + h / 2.0))
	elif absf(off_px()) <= 5.0 * ease and not on and not on_film and cut_t < 0.0: cue_ring(TREADLE.get_center(), 18.0)

func prize(c: Vector2) -> Vector2: return show_sleeves(c, 4)
