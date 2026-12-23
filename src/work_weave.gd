class_name WorkWeave
extends WorkGame
## Weaving, seen from above. 1.7.2: three looms, each with work of its own, on one frame drawn like the Mat Loom's.
##  1. The Hand Loom: carry the shuttle across through the open lane without touching the threads, then pull the beater down to pack the row,
##     stopping on the gold line: too soft leaves a gap, too hard crushes it.
##  2. The Fly Shuttle Loom: a pull on the cord sends the shuttle across by itself. Too soft and it stops short, too hard and it bounces.
##  3. The Self-Turning Loom: it weaves on its own; tie every thread that breaks before the cloth reaches it.

const LOOM := Rect2(70, 44, 252, 196)
const CORD := Vector2(362, 74)            # the cord's handle at rest
const CORD_L := 92.0                      # how far it can be drawn
const DYES := {"cloth": ["cloth_white", "cloth_red", "cloth_white", "cloth_navy"], "silk": ["cloth_teal", "ice", "cloth_teal", "cloth_white"], "sunweave": ["gold", "cloth_orange", "gold", "wheat"], "starweave": ["cloth_purple", "magic_pink", "cloth_navy", "magic_pink"]}
var ROWS := 4
var rh := 12.0                  # how tall a woven row is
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
var cloth := []                 # the rows woven so far: how well each went
var pass_sc := 0.0
var dyes: Array = DYES.cloth
var bump := 0.0                 # the cloth shivering as a row is packed
# the fly shuttle
var on_cord := false
var tug := 0.0                  # how far the cord is drawn, 0 to 1
var want := 0.6                 # how far sends it just across
var fly := -1.0                 # the shuttle in the air, 0 to 1
var reach := 1.0                # how far it will get
# the self-turning loom
const N := 42                   # threads across
const BREAKS := 6
var ph := 0.0                   # one turn of the wheel is one row
var broken := -1                # the thread that has snapped
var broken_t := 0.0
var next_t := 0.7
var snaps := 0                  # how many have gone
var flaws := []                 # [thread, from row]: a run left in the cloth
var knots := []                 # [thread, age]
const WAIT := 1.5               # how long a loose end lasts before it leaves a run in the cloth

func begin() -> void:
	view = "top"; steps = []; dyes = DYES.get(String(opts.get("cloth", "cloth")), DYES.cloth)
	if tier >= 3:
		ROWS = 12; rh = 7.0; steps = ["Tie every thread that breaks"]; hint = "Click each thread that breaks before it leaves a gap in the cloth."
		tool_note = "It weaves by itself: %d batches of cloth at a time." % batch; ya = LOOM.position.y + 48.0; yb = ya; half = 9.0; return
	for i in ROWS: steps.append("Weave row %d" % (i + 1))
	half = 7.0 * ease; tool_note = "The cord throws the shuttle: %d batches of cloth at a time." % batch if tier == 2 else ""
	_new_row()

func dye(i: int) -> String: return dyes[posmod(i, dyes.size())]
func _fell() -> float: return LOOM.end.y - 34.0 - cloth.size() * rh                                 # the edge of the cloth: where the next row is packed to
func _from_left() -> bool: return row % 2 == 0
func _lane_y(x: float) -> float: return lerpf(ya, yb, clampf((x - LOOM.position.x) / LOOM.size.x, 0.0, 1.0))
func _beat_top() -> float: return LOOM.position.y + 10.0
func _beat_end() -> float: return _fell() + 24.0                                                     # as far as the bar can be forced
func _beat_y() -> float: return lerpf(_beat_top(), _beat_end(), beat)
func _box(left: bool) -> Vector2: return Vector2(LOOM.position.x - 18.0 if left else LOOM.end.x + 18.0, _lane_y(LOOM.position.x if left else LOOM.end.x))
func cord() -> Vector2: return CORD + Vector2(0, tug * CORD_L)
func thread_x(i: int) -> float: return LOOM.position.x + 3.0 + i * (LOOM.size.x - 6.0) / float(N - 1)

func _new_row() -> void:
	phase = 0; carrying = false; trail.clear(); off = 0.0; seen = 0.0; beat = 0.0; on_beat = false; fly = -1.0; tug = 0.0
	var mid := LOOM.position.y + 56.0
	if tier == 2: ya = mid - 6.0; yb = ya; want = rng.randf_range(0.5, 0.8); hint = "Pull the cord down and let go in the green."
	else: ya = mid + rng.randf_range(-16.0, 16.0); yb = mid + rng.randf_range(-16.0, 16.0); hint = "Drag the shuttle across through the open gap."
	sh = _box(_from_left())

func press(p: Vector2) -> void:
	if tier >= 3:
		if broken >= 0 and absf(p.x - thread_x(broken)) < 15.0 * ease and p.y > LOOM.position.y - 10.0 and p.y < _fell() + 14.0: _tie()
		elif LOOM.has_point(p): Sfx.play("ui_click", 0.2)
		return
	if phase == 0 and tier == 2:
		if fly < 0.0 and p.distance_to(cord()) < 22.0: on_cord = true; Sfx.play("grab", 0.4)
	elif phase == 0 and p.distance_to(sh) < 20.0: carrying = true; Sfx.play("grab", 0.4)
	elif phase == 1 and absf(p.y - _beat_y()) < 14.0 and LOOM.grow(16).has_point(p): on_beat = true; Sfx.play("grab", 0.4)
func release(_p: Vector2) -> void:
	carrying = false
	if on_cord:
		on_cord = false
		if tug < 0.15: tug = 0.0; return                                                               # barely touched
		var d := tug - want; pass_sc = near(tug, want, 0.07 * ease, 0.22); reach = 1.0 if d > -0.07 * ease - 0.03 else clampf(1.0 + d * 1.6, 0.35, 0.9); fly = 0.0; thump(1.5); Sfx.play("dash", 0.4)
	if on_beat:
		on_beat = false
		if beat < 0.3: beat = 0.0; return
		var line_at := (_fell() - _beat_top()) / (_beat_end() - _beat_top())                             # the gold line: the beater's edge on the cloth's edge
		var bs := near(beat, line_at, 0.02 * ease, 0.1); var sc := (pass_sc + bs) / 2.0
		mark("Row %d" % (row + 1), sc); word(bs, "Packed tight", "Slightly loose" if beat < line_at else "Slightly too hard", "Left a gap" if beat < line_at else "Crushed", Vector2(LOOM.get_center().x, _fell() - 12.0))
		cloth.append(sc); row += 1; bump = 1.0; thump(2.0); dust(Vector2(LOOM.get_center().x, _fell()), 6, 100.0, "cloth_white"); Sfx.play("thud", 0.35)
		if row >= ROWS: hint = "Woven."; wrap_up(1.0)
		else: next_step(""); _new_row(); stepped.emit()

func moved(p: Vector2, _rel: Vector2) -> void:
	if on_cord and held: tug = clampf((p.y - CORD.y) / CORD_L, 0.0, 1.0); return
	if phase == 0 and carrying and held:
		var nx := clampf(p.x, LOOM.position.x - 18.0, LOOM.end.x + 18.0)
		if (nx > sh.x) != _from_left() and absf(nx - sh.x) > 0.01: nx = sh.x                              # it only goes the one way: the thread cannot be pushed back
		var moved_x := absf(nx - sh.x); sh = Vector2(nx, p.y)
		if sh.x > LOOM.position.x and sh.x < LOOM.end.x and moved_x > 0.0:
			var out := maxf(0.0, absf(sh.y - _lane_y(sh.x)) - half); seen += moved_x; off += minf(out, 14.0) * moved_x
			if out > 0.0 and snag_t <= 0.0: snag_t = 0.35; Sfx.play("fumble", 0.25); say("You caught a thread. Stay inside the gap.")
			trail.append(sh)
		var done: bool = (sh.x >= LOOM.end.x + 6.0) if _from_left() else (sh.x <= LOOM.position.x - 6.0)
		if done: carrying = false; _across(clampf(1.0 - (off / maxf(1.0, seen)) / 5.0, 0.0, 1.0), "Clean pass", "Caught a thread", "Tangled")
	elif phase == 1 and on_beat and held:
		beat = clampf((p.y - _beat_top()) / (_beat_end() - _beat_top()), 0.0, 1.0)
func _across(q: float, good: String, fair: String, poor: String) -> void:
	phase = 1; pass_sc = q; word(q, good, fair, poor, sh + Vector2(-30.0 if _from_left() else 30.0, -14.0)); say("Now pull the beater bar down. Stop on the gold line.")

func _tie() -> void:
	var q := 1.0 if broken_t < WAIT * 0.62 * ease else 0.75; mark("Thread %d" % (scores.size() + 1), q); word(q, "Tied", "Just in time", "", Vector2(thread_x(broken), _lane_y(0.0) - 14.0)); knots.append([broken, 0.0]); Sfx.play("snip", 0.35); broken = -1; next_t = rng.randf_range(0.12, 0.4)
func _turn(dt: float) -> void:
	var was := ph; ph += dt * (2.0 if broken < 0 else 1.55); beat = pow(maxf(0.0, sin((ph - 0.5) * PI)), 3.0) if ph > 0.5 else 0.0
	fly = clampf(ph / 0.5, 0.0, 1.0)
	if was == 0.0: Sfx.play("dash", 0.1)
	if ph >= 1.0:
		ph = 0.0; row += 1; cloth.append(1.0); bump = 1.0; thump(0.8); Sfx.play("thud", 0.2)
	for k in knots: k[1] += dt
	if broken >= 0:
		broken_t += dt
		if broken_t >= WAIT * ease: flaws.append([broken, cloth.size()]); mark("Thread %d" % (scores.size() + 1), 0.0); word(0.0, "", "", "Left a gap in the cloth", Vector2(thread_x(broken), _fell() - 8.0)); broken = -1; next_t = 0.4
	elif snaps < BREAKS:
		next_t -= dt
		if next_t <= 0.0: broken = rng.randi_range(4, N - 5); broken_t = 0.0; snaps += 1; Sfx.play("snip", 0.5)
	elif cloth.size() >= ROWS and ph == 0.0: hint = "Woven."; wrap_up(0.6)
	if cloth.size() > ROWS: cloth.pop_front(); for f in flaws: f[1] -= 1

func tick(dt: float) -> void:
	snag_t = maxf(0.0, snag_t - dt); bump = maxf(0.0, bump - dt * 6.0)
	if ending >= 0.0: return
	if tier >= 3: _turn(dt); return
	if fly >= 0.0 and phase == 0:
		tug = maxf(0.0, tug - dt * 6.0); fly += dt / 0.32; var a := _box(_from_left()); var b := _box(not _from_left()); sh = a.lerp(b, minf(fly, 1.0) * reach)
		if trail.is_empty() or (trail[-1] as Vector2).distance_to(sh) > 6.0: trail.append(Vector2(clampf(sh.x, LOOM.position.x, LOOM.end.x), sh.y))
		if fly >= 1.0:
			var q := pass_sc; fly = -1.0; tug = 0.0; thump(1.0 if q > 0.8 else 2.5); Sfx.play("clack", 0.4)
			_across(q, "All the way across", "Not quite", "Stopped too soon" if reach < 1.0 else "Bounced")
			if reach < 1.0: sh = b

# ------------------------------------------------------------------ how it looks
func _frame() -> void:
	var m := LOOM; shadow_r(m.position.x - 16, m.position.y - 22, m.size.x + 40, m.size.y + 48, 0.32)
	for x in [m.position.x - 18, m.end.x + 6]: blk(x, m.position.y - 26, 12, m.size.y + 48, "wood", 2); R(x + 2, m.position.y - 24, 1, m.size.y + 44, P("wood", 3))
	R(m.position.x - 6, m.position.y - 14, m.size.x + 12, m.size.y + 18, P("wood_dark", 0)); R(m.position.x - 6, m.position.y - 14, m.size.x + 12, 5, P("shadow", 0))
	cylh(m.position.x - 18, m.position.y - 28, m.size.x + 36, 14, "wood", 3)                                 # the beam the threads come off, wound with them
	for k in N: R(thread_x(k) - 1, m.position.y - 27, 3, 12, P("cloth_white", 2 + k % 2)); R(thread_x(k) - 1, m.position.y - 18, 3, 3, P("cloth_white", 1))
	for q in [Vector2(m.position.x - 14, m.position.y - 23), Vector2(m.end.x + 10, m.position.y - 23), Vector2(m.position.x - 14, m.end.y + 9), Vector2(m.end.x + 10, m.end.y + 9)]: rivet(q.x, q.y, "brass")
func _warp() -> void:
	## Every other thread is lifted: it stands bright over its own shadow, the ones between lie dark below. By hand they part around the lane.
	var fell := _fell(); var top := LOOM.position.y - 14.0; var flip := tier >= 3 and cloth.size() % 2 == 1 or tier < 3 and row % 2 == 1
	for i in N:
		var x := thread_x(i); var up := (i % 2 == 0) != flip; var ly := _lane_y(x); var c := P("cloth_white", 4) if up else P("cloth_white", 1)
		if tier >= 3 and i == broken: continue
		if phase == 0 and tier < 3 and fly < 0.0 or phase == 0 and tier == 2:
			var gap := half + 1.0
			if up: R(x + 1, top, 2, ly - gap - top, Color(P("shadow", 0), 0.45)); R(x + 1, ly + gap, 2, fell - ly - gap, Color(P("shadow", 0), 0.45))
			R(x, top, 2 if up else 1, ly - gap - top, c); R(x, ly + gap, 2 if up else 1, fell - ly - gap, c); R(x, ly - gap, 1, 1, P("cloth_white", 1)); R(x, ly + gap, 1, 1, P("cloth_white", 1))
			if snag_t > 0.0 and absf(x - sh.x) < 8.0: R(x - 1, ly - gap - 3, 3, 3, P("cloth_red", 3)); R(x - 1, ly + gap, 3, 3, P("cloth_red", 3))
		else:
			if up: R(x + 1, top, 2, fell - top, Color(P("shadow", 0), 0.45))
			R(x, top, 2 if up else 1, fell - top, c)
	var hy := LOOM.position.y - 8.0                                                                            # the two harness bars, an eye of wire on every thread
	for b in 2:
		var y := hy + b * 9.0 - (2.0 if (b == 0) != flip else 0.0); cylh(LOOM.position.x - 4, y, LOOM.size.x + 8, 5, "wood_light", 3 if (b == 0) != flip else 2)
		for i in range(b, N, 2): R(thread_x(i) - 1, y + 5, 3, 3, P("steel", 3)); R(thread_x(i), y + 6, 1, 1, P("ink", 0))
func _cloth_row(i: int, y: float, h: float, q: float) -> void:
	## A row of cloth, over and under in little lit knots. A row badly packed is uneven, with the dark showing through.
	var ramp := dye(i); var n: int = top_step(ramp); var s: int = clampi(3 if ramp in ["cloth_white", "ice", "wheat"] else 2, 1, n - 1)
	R(LOOM.position.x, y, LOOM.size.x, h, P(ramp, s))
	for k in int(LOOM.size.x / 4.0):
		for j in int(h / 3.0):
			var up := (k + j + i) % 2 == 0; var dy := float(int((1.0 - q) * 3.0 * sin(k * 1.9 + i))) if q < 0.85 else 0.0
			if up: R(LOOM.position.x + k * 4, y + j * 3 + dy, 3, 2, P(ramp, s + 1)); R(LOOM.position.x + k * 4, y + j * 3 + 2 + dy, 3, 1, P(ramp, s - 1))
			elif q < 0.5 and (k * 7 + j) % 5 == 0: R(LOOM.position.x + k * 4 + 1, y + j * 3, 2, 2, P("wood_dark", 0))
	R(LOOM.position.x, y + h - 1, LOOM.size.x, 1, Color(P("shadow", 0), 0.2))
func _weave_cloth() -> void:
	var sag := roundf(bump * 1.5)
	for i in cloth.size(): _cloth_row(i + maxi(0, row - cloth.size()), LOOM.end.y - 34.0 - (i + 1) * rh + rh + sag * (1.0 if i == cloth.size() - 1 else 0.0) - rh, rh, float(cloth[i]))
	_cloth_row(-1, LOOM.end.y - 34, 18, 1.0); _cloth_row(-2, LOOM.end.y - 16, 18, 1.0)
	for f in flaws:                                                                                           # a run: the thread gone out of the cloth
		var y0 := LOOM.end.y - 34.0 - maxf(0.0, f[1]) * rh; R(thread_x(f[0]) - 1, maxf(_fell(), y0 - rh * 3.0), 3, minf(rh * 3.0, y0 - _fell()), P("wood_dark", 0)); R(thread_x(f[0]) + 2, maxf(_fell(), y0 - rh * 3.0), 1, minf(rh * 3.0, y0 - _fell()), P("cloth_white", 1))
	var m := LOOM; cylh(m.position.x - 18, m.end.y + 2, m.size.x + 36, 16, "wood", 3); cylh(m.position.x, m.end.y + 1, m.size.x, 17, dye(-2), 2 if dye(-2) != "cloth_white" else 3)      # the front beam, the cloth winding on to it
	for k in 5: R(m.position.x, m.end.y + 4 + k * 3, m.size.x, 1, Color(P("shadow", 0), 0.12))
	for q in [Vector2(m.position.x - 14, m.end.y + 9), Vector2(m.end.x + 10, m.end.y + 9)]: rivet(q.x, q.y, "brass")
func _lane_light() -> void:
	var la := 0.14 + 0.04 * sin(age * 4.0)                                                                    # 0.92.9: a column at a time, so its edges run as clean lines, not steps
	for k in int(LOOM.size.x):
		var x0 := LOOM.position.x + k; var ly0 := roundf(_lane_y(x0 + 0.5))
		R(x0, ly0 - half, 1, half * 2.0, Color(P("leaf", 4), la)); R(x0, ly0 - half - 1, 1, 1, P("gold", 4)); R(x0, ly0 + half, 1, 1, P("gold", 3))
func _beater(y: float, hot: bool) -> void:
	shadow_r(LOOM.position.x - 8, y - 4, LOOM.size.x + 22, 9, 0.3); for k in 41: R(LOOM.position.x + 3 + k * 6.1, y, 2, 5, P("steel", 3)); R(LOOM.position.x + 3 + k * 6.1, y + 4, 2, 1, P("steel", 1))
	cylh(LOOM.position.x - 14, y - 11, LOOM.size.x + 28, 12, "wood_light", 4 if hot else 3)
	for x in [LOOM.position.x - 11, LOOM.end.x + 7]: R(x, y - 9, 4, 8, P("brass", 3)); R(x, y - 9, 4, 1, P("brass", 4))
func _shuttle(sp: Vector2, hot: bool, turned := false) -> void:
	var th := dye(cloth.size() + maxi(0, row - cloth.size())); shadow_e(sp.x + 2, sp.y + 5, 16, 3)
	poly(PackedVector2Array([sp + Vector2(-19, 0), sp + Vector2(-9, -6), sp + Vector2(9, -6), sp + Vector2(19, 0), sp + Vector2(9, 6), sp + Vector2(-9, 6)]), P("wood_light", 0))
	poly(PackedVector2Array([sp + Vector2(-17, 0), sp + Vector2(-8, -5), sp + Vector2(8, -5), sp + Vector2(17, 0), sp + Vector2(8, 5), sp + Vector2(-8, 5)]), P("wood_light", 4 if hot else 3))
	R(sp.x - 8, sp.y - 5, 16, 1, P("wood_light", 4)); R(sp.x - 7, sp.y - 3, 14, 6, P(th, 1)); for k in 4: R(sp.x - 6 + k * 4 + (int(age * 20.0) % 2 if turned else 0), sp.y - 3, 2, 6, P(th, 3))
	R(sp.x - 16, sp.y, 3, 1, P("steel", 4)); R(sp.x + 13, sp.y, 3, 1, P("steel", 4))
func _boxes() -> void:
	for l in [true, false]: var h := _box(l); blk(h.x - 20, h.y + 6, 40, 6, "brass", 3); R(h.x - 20, h.y + 12, 40, 2, Color(P("shadow", 0), 0.3))

func paint() -> void:
	_frame(); _warp()
	if tier >= 3: _paint_self(); return
	var fell := _fell(); var tc := P(dye(cloth.size()), 3)
	if phase == 0 and tier == 1: _lane_light()
	_weave_cloth()
	if tier == 2: _boxes()
	if phase == 1 and not trail.is_empty():                                                                  # the thread just laid, straightened by the comb as it comes
		var by := _beat_y()
		for i in trail.size() - 1: line(Vector2(trail[i].x, maxf(trail[i].y, by + 4.0)), Vector2(trail[i + 1].x, maxf(trail[i + 1].y, by + 4.0)), 2, tc)
	else:
		for i in trail.size() - 1: line(trail[i], trail[i + 1], 2, tc)
	if phase == 1:                                                                                            # the beater: a bar with a comb, and the line to stop on
		R(LOOM.position.x - 6, fell - 4 * ease, LOOM.size.x + 12, 8 * ease, Color(P("leaf", 4), 0.25 + 0.1 * sin(age * 5.0))); R(LOOM.position.x - 6, fell - 1, LOOM.size.x + 12, 2, P("gold", 4))
		var by2 := _beat_y(); _beater(by2, on_beat)
		if not on_beat and beat < 0.05 and ending < 0.0: cue_ring(Vector2(LOOM.get_center().x, by2 - 5.0), 14.0); arrow(Vector2(LOOM.get_center().x + 26, by2 - 8), Vector2(LOOM.get_center().x + 26, by2 + 16))
	if ending < 0.0 or tier == 2: _shuttle(sh, carrying, fly >= 0.0)
	if tier == 1 and phase == 0 and not carrying and trail.is_empty(): cue_ring(sh, 18.0); arrow(sh + Vector2(24 if _from_left() else -24, -14), sh + Vector2(48 if _from_left() else -48, -14))
	if tier == 2: _paint_cord()
func _paint_cord() -> void:
	## The cord over its pulley, the handle on it, and the strip beside it that shows how hard a pull sends the shuttle just across.
	var c := cord(); line(Vector2(LOOM.end.x + 12, 26), Vector2(CORD.x, 26), 1, P("straw", 3)); discm(CORD.x, 30, 7, "brass", 3); disc(CORD.x, 30, 2, P("ink", 0)); R(CORD.x - 1, 34, 2, c.y - 42, P("straw", 4)); R(CORD.x + 1, 34, 1, c.y - 42, P("straw", 1))
	var g := Rect2(380, CORD.y, 8, CORD_L); blk(g.position.x - 2, g.position.y - 2, g.size.x + 4, g.size.y + 4, "iron", 2); R(g.position.x, g.position.y, g.size.x, g.size.y, P("ink", 0))
	if phase == 0 and fly < 0.0: R(g.position.x, g.position.y + (want - 0.07 * ease) * g.size.y, g.size.x, 0.14 * ease * g.size.y, P("leaf", 3)); R(g.position.x, g.position.y + want * g.size.y - 1, g.size.x, 2, P("leaf", 5))
	R(g.position.x - 3, g.position.y + tug * g.size.y - 1, g.size.x + 6, 3, P("ui_paper", 4))
	var ok := on_cord and absf(tug - want) <= 0.07 * ease
	blk(c.x - 13, c.y - 5, 27, 10, "leaf" if ok else "wood_light", 4 if on_cord else 3, true); blk(c.x - 3, c.y - 9, 7, 5, "brass", 3)
	if not on_cord and phase == 0 and fly < 0.0 and ending < 0.0: cue_ring(c, 17.0); arrow(c + Vector2(0, 14), c + Vector2(0, 40))
func _paint_self() -> void:
	var ly := _lane_y(0.0); var left := row % 2 == 0
	for k in knots:
		if float(k[1]) < 1.2: ballm(thread_x(k[0]), ly + minf(float(k[1]) * 22.0, _fell() - ly - 4.0), 2, "leaf", 4)
	_weave_cloth(); _boxes()
	var p := _box(left).lerp(_box(not left), fly); var tc := P(dye(row), 3)
	if ph > 0.0 and ending < 0.0: line(Vector2(LOOM.position.x if left else LOOM.end.x, maxf(ly, _by_self() + 4.0)), Vector2(clampf(p.x, LOOM.position.x, LOOM.end.x), maxf(ly, _by_self() + 4.0)), 2, tc)
	if broken >= 0:                                                                                           # a snapped thread: its two ends curling, and a ring that closes while there is still time
		var x := thread_x(broken); var w := sin(age * 14.0) * 1.5; var top := LOOM.position.y - 14.0; var c := P("cloth_red", 3)
		R(x - 1, top, 3, ly - 12 - top, c); line(Vector2(x, ly - 12), Vector2(x + 4 + w, ly - 7), 2, c); line(Vector2(x + 4 + w, ly - 7), Vector2(x + 8 + w, ly - 10), 2, c)
		R(x - 1, ly + 13, 3, maxf(0.0, _fell() - ly - 13), c); line(Vector2(x, ly + 13), Vector2(x - 4 - w, ly + 8), 2, c); line(Vector2(x - 4 - w, ly + 8), Vector2(x - 8 - w, ly + 11), 2, c)
	_shuttle(p, false, true); _beater(lerpf(_beat_top() - 6.0, _fell(), beat), false)
	if broken >= 0: var k2 := clampf(1.0 - broken_t / (WAIT * ease), 0.0, 1.0); ring(thread_x(broken), ly, 12.0 + 20.0 * k2, 2, P("gold", 4) if k2 > 0.38 else P("cloth_red", 3)); disc(thread_x(broken), ly, 2, P("foam", 2))
	var wc := Vector2(364, 104); shadow_e(wc.x + 3, wc.y + 28, 24, 5); lever_arm(wc + Vector2.from_angle(ph * TAU) * 16.0, Vector2(LOOM.end.x + 12, lerpf(60.0, 90.0, beat)), 5, 4, "iron", 3); wheelm(wc, 26, 5, 6, ph * TAU, "cloth_red", 3, 5.0, "brass")      # the wheel that turns it, its rod to the beater
	blk(344, 150, 44, 74, "wood_dark", 2); for i in BREAKS: ballm(355 + (i % 2) * 22, 164 + (i / 2) * 22, 6, ("leaf" if float(scores[i][1]) > 0.8 else ("gold" if float(scores[i][1]) > 0.0 else "cloth_red")) if i < scores.size() else "stone", 3 if i < scores.size() else 1)      # a peg for every thread that will break
func _by_self() -> float: return lerpf(_beat_top() - 6.0, _fell(), beat)

func prize(c: Vector2) -> Vector2:
	## The bolt of cloth, its end hanging down over the front.
	shadow_r(c.x - 66, c.y - 24, 140, 66, 0.3)
	for i in 6:
		var ramp := dye(i); var s := 3 if ramp in ["cloth_white", "ice", "wheat"] else 2; var y := c.y - 8.0 + i * 8.0
		R(c.x - 62, y, 124, 8, P(ramp, s))
		for k in 31: R(c.x - 62 + k * 4, y + (k % 2) * 3, 3, 2, P(ramp, s + 1)); R(c.x - 62 + k * 4, y + 2 + (k % 2) * 3, 3, 1, P(ramp, s - 1))
	for k in 25: R(c.x - 62 + k * 5, c.y + 40, 3, 5, P("cloth_white", 3 - k % 2))
	cylh(c.x - 74, c.y - 28, 148, 20, "wood", 3); cylh(c.x - 63, c.y - 34, 126, 30, dye(0), 3 if dye(0) == "cloth_white" else 2)
	for k in 3: R(c.x - 63, c.y - 28 + k * 8, 126, 1, Color(P("shadow", 0), 0.18))
	discm(c.x - 74, c.y - 18, 9, "wood", 3); discm(c.x + 74, c.y - 18, 9, "wood", 3); return Vector2(82, 44)
