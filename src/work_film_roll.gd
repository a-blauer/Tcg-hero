class_name WorkFilmRoll
extends WorkFilm
## The third Sleeve Cutter: a rotary sealer that never stops. The film runs through a pair of hot rollers. It is thick in some places and
## thin in others, and a gold line printed along it shows how much heat each stretch wants: keep the heat knob level with the line where it
## meets the rollers.

const ROLLX := 236.0
const TOP := 74.0
const HT := 104.0
const SPEED := 92.0
const LEN := 460.0              # film to a piece
const SLOT := Rect2(330, 62, 16, 128)
var run := 0.0
var seed0 := 0.0
var heat := 0.5
var on := false
var grab_dy := 0.0
var good_t := 0.0
var trace := []                 # how well the stretch leaving the rollers was sealed, newest first
var tn := 0
var said_t := 0.0

func begin() -> void:
	view = "top"; runs_on = true; steps = ["Keep the knob level with the gold line"]; hint = "Drag the knob to match the gold line at the rollers."
	tool_note = "Feeds itself, %d batches a run. Watch the line and get there first." % batch if batch > 1 else "The film feeds itself."
	seed0 = float(last_piece.get("seed0", rng.randf_range(0.0, 99.0))); heat = float(last_piece.get("heat", 0.5)); trace = (last_piece.get("trace", []) as Array).duplicate(); hold_on(last_piece); on = held and bool(last_piece.get("on", false)); grab_dy = float(last_piece.get("grab_dy", 0.0))
func leave(c: Dictionary) -> void: c["seed0"] = seed0 + run; c["heat"] = heat; c["trace"] = trace; c["held"] = held; c["mouse"] = mouse; c["on"] = on; c["grab_dy"] = grab_dy

func want(d: float) -> float:
	## The heat the film wants d pixels before the rollers: slow swells with the odd quick step in them.
	var x := (seed0 + run + d) / 100.0; return clampf(0.5 + 0.24 * sin(x * 1.7) + 0.13 * sin(x * 3.9 + 1.0), 0.08, 0.92)
func y_of(h: float) -> float: return SLOT.end.y - 6.0 - h * (SLOT.size.y - 12.0)
func band() -> float: return 0.11 * ease
func press(p: Vector2) -> void: on = true; grab_dy = 0.0 if SLOT.grow(14).has_point(p) else y_of(heat) - p.y; Sfx.play("grab", 0.3); _drag(p)
func release(_p: Vector2) -> void: on = false
func moved(p: Vector2, _rel: Vector2) -> void:
	if on and held: _drag(p)
func _drag(p: Vector2) -> void: heat = clampf((SLOT.end.y - 6.0 - p.y - grab_dy) / (SLOT.size.y - 12.0), 0.0, 1.0)

func tick(dt: float) -> void:
	tick_steam(dt); run += SPEED * dt; var e := heat - want(0.0); var q := near(e, 0.0, band(), 0.2); good_t += q * SPEED * dt
	var k := int(run / 4.0)
	while tn < k: tn += 1; trace.push_front(CLEAR + 0.1 if q >= 0.99 else (0.74 + e * 1.4 if e > 0.0 else 0.74 + e * 2.0))
	if trace.size() > 44: trace.resize(44)
	if rng.randf() < dt * (6.0 + 18.0 * clampf(e * 4.0, 0.0, 1.0)): puff(Vector2(ROLLX + rng.randf_range(-6, 6), TOP + rng.randf_range(0, HT)))
	if fmod(age, 0.5) < dt: Sfx.play("ratchet", 0.1)
	said_t -= dt
	if said_t <= 0.0: said_t = 0.5; say("Too hot. The seam is burning." if e > band() * 1.5 else ("Too cold. The seam is cloudy." if e < -band() * 1.5 else "Drag the knob to match the gold line at the rollers."))
	if run >= LEN and ending < 0.0: mark("Heat", minf(1.0, good_t / run * 1.02)); wrap_up(0.05)

func paint() -> void:
	blk(-44, TOP - 14, 372, HT + 28, "steel", 2); R(-44, TOP - 8, 372, HT + 16, P("steel", 0))
	film(Rect2(-44, TOP, 372, HT))
	for k in 46:                                                                                              # what has been through the rollers: sealed along both edges and down the middle
		var x := ROLLX + 8.0 + k * 4.0 + fmod(run, 4.0)
		if x > 324.0 or k >= trace.size(): break
		for sy in [TOP + 5.0, TOP + HT / 2.0 - 3.0, TOP + HT - 11.0]: R(x, sy, 4, 6, seam_col(float(trace[k])))
		if int((run - k * 4.0 + 4000.0) / 4.0) % 22 == 0: R(x, TOP, 1, HT, P("ice", 1)); R(x + 1, TOP, 1, HT, P("foam", 1))           # where one sleeve ends and the next begins
	var last := Vector2(ROLLX, y_of(want(0.0)))
	for k in range(4, 280, 4):                                                                                # the gold line, coming on toward the rollers, with the width it may be missed by
		var x := ROLLX - k; var p := Vector2(x, clampf(y_of(want(float(k))), TOP + 4, TOP + HT - 4))
		if x > -42.0: R(x, y_of(want(float(k)) + band()), 4, y_of(want(float(k)) - band()) - y_of(want(float(k)) + band()), Color(P("leaf", 4), 0.16)); line(last, p, 2, P("gold", 4))
		last = p
	var on_it := absf(heat - want(0.0)) <= band()
	for dy in [-6.0, HT - 8.0]: blk(ROLLX - 14, TOP + dy - 12, 28, 26, "iron", 3)
	cylv(ROLLX - 9, TOP - 6, 18, HT + 12, "copper", 3)
	for k in 9: var ry := fposmod(run * 0.8 + k * 13.0, HT + 6.0); R(ROLLX - 8, TOP - 3 + ry, 16, 1, P("copper", 1))
	R(ROLLX - 3, TOP - 4, 4, HT + 8, P("fire", clampi(1 + int(heat * 4.5), 1, 5))); glow(Vector2(ROLLX, TOP + HT / 2.0), 50.0, P("fire", 3), 0.12 + 0.4 * heat)
	var ky := y_of(heat); R(ROLLX - 12, ky - 1, SLOT.position.x - ROLLX + 14, 3, P("ink", 0)); R(ROLLX - 12, ky, SLOT.position.x - ROLLX + 14, 1, P("leaf", 5) if on_it else P("cloth_red", 3))      # the pointer across the rollers
	poly(PackedVector2Array([Vector2(ROLLX - 20, ky - 5), Vector2(ROLLX - 20, ky + 5), Vector2(ROLLX - 11, ky)]), P("leaf", 5) if on_it else P("cloth_red", 3))
	blk(SLOT.position.x - 5, SLOT.position.y - 6, SLOT.size.x + 10, SLOT.size.y + 12, "brass", 3); R(SLOT.position.x + 4, SLOT.position.y, 8, SLOT.size.y, P("ink", 0))
	for k in 12: R(SLOT.position.x + 5, SLOT.position.y + 4 + k * 10, 6, 8, Color(P("fire", clampi(5 - k / 3, 1, 5)), 0.35))
	spr("knob_%d" % (1 if on else 0), SLOT.get_center().x - 10, ky - 10)
	if not on: cue_ring(Vector2(SLOT.get_center().x, ky), 12.0)
	draw_steam()
	blk(300, TOP + HT + 18, 76, 58, "wood", 2); R(304, TOP + HT + 22, 68, 50, P("wood", 0)); for k in mini(4, 1 + int(run / 120.0)): sleeve(312 + k * 5, TOP + HT + 20 - k * 2, 34, 48)
	bar_h(60, 230, 180, run / LEN, P("leaf", 4), "")
