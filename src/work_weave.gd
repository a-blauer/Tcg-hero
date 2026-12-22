class_name WorkWeave
extends WorkGame
## Weaving by hand, seen from above. Each row is two moves. Carry the shuttle across through the open lane between the threads
## without touching them: the lane slants a little differently every row. Then pull the beater down to pack the new thread
## against the cloth: stop on the gold line. Too soft leaves a gap, too hard crushes the row.

const LOOM := Rect2(70, 44, 252, 196)
const ROWS := 4
var row := 0
var phase := 0                  # 0: the shuttle crosses, 1: the beater comes down
var ya := 0.0                   # the lane's height at the left and at the right
var yb := 0.0
var half := 7.0                 # half the lane's width
var sh := Vector2.ZERO          # the shuttle
var carrying := false
var trail := []                 # where the thread was laid this row
var off := 0.0                  # how far out of the lane it strayed, summed
var seen := 0.0
var snag_t := 0.0
var beat := 0.0                 # how far down the beater is, 0 to 1
var on_beat := false
var beat_want := 0.0
var cloth := []                 # the rows woven so far: how well each went
var pass_sc := 0.0
var hues := [Color("b8483a"), Color("e8c860"), Color("3a6a8a"), Color("e8dcc0")]

func begin() -> void:
	view = "top"; steps = []
	for i in ROWS: steps.append("Weave row %d" % (i + 1))
	half = 7.0 * ease; tool_note = "A wider loom: %d batches of cloth at a time." % batch if batch > 1 else ""
	if opts.has("colours"): hues = opts.colours
	_new_row()

func _fell() -> float: return LOOM.end.y - 34.0 - cloth.size() * 12.0                               # the edge of the cloth: where the next row is packed to
func _from_left() -> bool: return row % 2 == 0
func _lane_y(x: float) -> float: return lerpf(ya, yb, clampf((x - LOOM.position.x) / LOOM.size.x, 0.0, 1.0))
func _beat_top() -> float: return LOOM.position.y + 10.0
func _beat_end() -> float: return _fell() + 24.0                                                     # as far as the bar can be forced
func _beat_y() -> float: return lerpf(_beat_top(), _beat_end(), beat)

func _new_row() -> void:
	phase = 0; carrying = false; trail.clear(); off = 0.0; seen = 0.0; beat = 0.0; on_beat = false
	var mid := LOOM.position.y + 56.0; ya = mid + rng.randf_range(-16.0, 16.0); yb = mid + rng.randf_range(-16.0, 16.0)
	sh = Vector2(LOOM.position.x - 18.0 if _from_left() else LOOM.end.x + 18.0, ya if _from_left() else yb)
	hint = "Drag the shuttle across through the open lane."

func press(p: Vector2) -> void:
	if phase == 0 and p.distance_to(sh) < 20.0: carrying = true; Sfx.play("grab", 0.4)
	elif phase == 1 and absf(p.y - _beat_y()) < 14.0 and LOOM.grow(16).has_point(p): on_beat = true; Sfx.play("grab", 0.4)
func release(_p: Vector2) -> void:
	carrying = false
	if on_beat:
		on_beat = false
		if beat < 0.3: beat = 0.0; return
		var want := (_fell() - _beat_top()) / (_beat_end() - _beat_top())                                 # the gold line: the beater's edge on the cloth's edge
		var bs := near(beat, want, 0.02 * ease, 0.1); var sc := (pass_sc + bs) / 2.0
		mark("Row %d" % (row + 1), sc); word(bs, "Packed tight", "A little loose" if beat < want else "A little hard", "Left a gap" if beat < want else "Crushed", Vector2(LOOM.get_center().x, _fell() - 12.0))
		cloth.append(sc); row += 1
		if row >= ROWS: hint = "Woven."; wrap_up(1.0)
		else: next_step(""); _new_row(); stepped.emit()

func moved(p: Vector2, _rel: Vector2) -> void:
	if phase == 0 and carrying and held:
		var nx := clampf(p.x, LOOM.position.x - 18.0, LOOM.end.x + 18.0)
		if (nx > sh.x) != _from_left() and absf(nx - sh.x) > 0.01: nx = sh.x                              # it only goes the one way: the thread cannot be pushed back
		var moved_x := absf(nx - sh.x); sh = Vector2(nx, p.y)
		if sh.x > LOOM.position.x and sh.x < LOOM.end.x and moved_x > 0.0:
			var out := maxf(0.0, absf(sh.y - _lane_y(sh.x)) - half); seen += moved_x; off += minf(out, 14.0) * moved_x
			if out > 0.0 and snag_t <= 0.0: snag_t = 0.35; Sfx.play("fumble", 0.25); say("That caught a thread. Keep inside the lane.")
			trail.append(sh)
		var done: bool = (sh.x >= LOOM.end.x + 6.0) if _from_left() else (sh.x <= LOOM.position.x - 6.0)
		if done:
			carrying = false; phase = 1; pass_sc = clampf(1.0 - (off / maxf(1.0, seen)) / 5.0, 0.0, 1.0)
			word(pass_sc, "Clean pass", "Caught a thread", "Tangled", sh + Vector2(-30.0 if _from_left() else 30.0, -14.0)); say("Now pull the beater bar down. Stop on the gold line.")
	elif phase == 1 and on_beat and held:
		beat = clampf((p.y - _beat_top()) / (_beat_end() - _beat_top()), 0.0, 1.0)

func tick(dt: float) -> void: snag_t = maxf(0.0, snag_t - dt)

func paint() -> void:
	## 0.92.0: the loom from the front: two oak beams and two posts, the warp threads parting round the lane the shuttle is to go through,
	## the cloth woven so far in bands of colour, the beater bar with its comb and the line to beat to, and the boxwood shuttle.
	shadow_r(LOOM.position.x - 12, LOOM.position.y - 8, LOOM.size.x + 32, LOOM.size.y + 28, 0.3)
	blk(LOOM.position.x - 16, LOOM.position.y - 14, 10, LOOM.size.y + 28, "wood", 2); blk(LOOM.end.x + 6, LOOM.position.y - 14, 10, LOOM.size.y + 28, "wood", 2)
	cylh(LOOM.position.x - 16, LOOM.position.y - 14, LOOM.size.x + 32, 12, "wood", 3); cylh(LOOM.position.x - 16, LOOM.end.y + 2, LOOM.size.x + 32, 12, "wood", 3)      # the two beams
	for q in [Vector2(LOOM.position.x - 13, LOOM.position.y - 10), Vector2(LOOM.end.x + 9, LOOM.position.y - 10), Vector2(LOOM.position.x - 13, LOOM.end.y + 6), Vector2(LOOM.end.x + 9, LOOM.end.y + 6)]: rivet(q.x, q.y, "brass")
	R(LOOM.position.x, LOOM.position.y, LOOM.size.x, LOOM.size.y, Color(P("shadow", 0), 0.3))
	var fell := _fell(); var n := 42
	for i in n:                                                                                            # the warp: every thread parts around the lane
		var x := LOOM.position.x + 3.0 + i * (LOOM.size.x - 6.0) / float(n - 1); var ly := _lane_y(x); var up := i % 2 == 0
		var c := P("cloth_white", 3) if up else P("cloth_white", 2)
		if phase == 0:
			var gap := half + 1.0; R(x, LOOM.position.y, 1, ly - gap - LOOM.position.y, c); R(x, ly + gap, 1, fell - ly - gap, c)
			R(x, ly - gap, 1, 1, P("cloth_white", 1)); R(x, ly + gap, 1, 1, P("cloth_white", 1))
			if snag_t > 0.0 and absf(x - sh.x) < 8.0: R(x - 1, ly - gap - 3, 3, 3, P("cloth_red", 3))
		else: R(x, LOOM.position.y, 1, fell - LOOM.position.y, c)
	if phase == 0:                                                                                          # the lane, lit so it can be followed
		var la := 0.14 + 0.04 * sin(age * 4.0)                                                               # 0.92.9: a column at a time, so its edges run as clean lines, not steps
		for k in int(LOOM.size.x):
			var x0 := LOOM.position.x + k; var ly0 := roundf(_lane_y(x0 + 0.5))
			R(x0, ly0 - half, 1, half * 2.0, Color(P("leaf", 4), la)); R(x0, ly0 - half - 1, 1, 1, P("gold", 4)); R(x0, ly0 + half, 1, 1, P("gold", 3))
	for i in cloth.size():                                                                                  # the cloth: a band for every row woven, evenly woven if it was well made
		var y := LOOM.end.y - 34.0 - i * 12.0; var hc := snap(hues[i % hues.size()]); var q := float(cloth[i])
		R(LOOM.position.x, y, LOOM.size.x, 12, hc)
		for k in int(LOOM.size.x / 6.0): R(LOOM.position.x + k * 6 + (3 if i % 2 == 0 else 0), y + 2 + (int((1.0 - q) * 4.0 * sin(k * 1.9 + i)) if q < 0.85 else 0), 3, 8, tone(hc, -1))
		R(LOOM.position.x, y, LOOM.size.x, 1, tone(hc, 1))
	R(LOOM.position.x, LOOM.end.y - 22, LOOM.size.x, 22, P("cloth_white", 3))
	for k in int(LOOM.size.x / 6.0): R(LOOM.position.x + k * 6, LOOM.end.y - 20, 3, 18, P("cloth_white", 2))
	var tc := snap(hues[cloth.size() % hues.size()])
	for i in trail.size() - 1: line(trail[i], trail[i + 1], 2, tc)                                         # the thread just laid
	if phase == 1 and not trail.is_empty():
		var by := _beat_y(); R(LOOM.position.x, maxf(by + 6.0, _lane_y(LOOM.get_center().x)), LOOM.size.x, 2, tc)
	if phase == 1:                                                                                          # the beater: a bar with a comb, and the line to stop on
		R(LOOM.position.x - 10, fell - 1, LOOM.size.x + 20, 2, P("gold", 4)); R(LOOM.position.x - 10, fell - 4 * ease, LOOM.size.x + 20, 8 * ease, Color(P("leaf", 4), 0.25 + 0.1 * sin(age * 5.0)))
		var by2 := _beat_y(); cylh(LOOM.position.x - 12, by2 - 10, LOOM.size.x + 24, 10, "wood", 4 if on_beat else 3)
		for k in 31: R(LOOM.position.x + k * 8.2, by2, 2, 4, P("steel", 3))
		if not on_beat and beat < 0.05: cue_ring(Vector2(LOOM.get_center().x, by2 - 5.0), 14.0); arrow(Vector2(LOOM.get_center().x + 26, by2 - 8), Vector2(LOOM.get_center().x + 26, by2 + 16))
	var sp := sh                                                                                             # the shuttle: a boat of boxwood with the thread wound inside
	shadow_e(sp.x + 2, sp.y + 4, 14, 3)
	poly(PackedVector2Array([sp + Vector2(-16, 0), sp + Vector2(-8, -5), sp + Vector2(8, -5), sp + Vector2(16, 0), sp + Vector2(8, 5), sp + Vector2(-8, 5)]), P("wood_light", 0))
	poly(PackedVector2Array([sp + Vector2(-14, 0), sp + Vector2(-7, -4), sp + Vector2(7, -4), sp + Vector2(14, 0), sp + Vector2(7, 4), sp + Vector2(-7, 4)]), P("wood_light", 4 if carrying else 3))
	R(sp.x - 7, sp.y - 3, 14, 1, P("wood_light", 4)); R(sp.x - 6, sp.y - 2, 12, 4, tc); R(sp.x - 6, sp.y - 2, 12, 1, tone(tc, 1))
	if phase == 0 and not carrying and trail.is_empty(): cue_ring(sp, 18.0); arrow(sp + Vector2(22 if _from_left() else -22, -12), sp + Vector2(46 if _from_left() else -46, -12))
