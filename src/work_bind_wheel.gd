class_name WorkBindWheel
extends WorkBind
## The second Binder Bench: a stitching wheel. Rolled along the chalk line its spurs punch every hole, evenly if the pace is even. Then
## the thread is drawn through and pulled up until it sits tight.

const LO := 60.0                # pixels a second that punch cleanly
const HI := 150.0
var pts := PackedVector2Array()
var idx := 0
var wheel := Vector2.ZERO
var on := false
var pace := 0.0
var holes := []                 # [where, how clean]
var gone := 0.0                 # how far it has rolled since the last hole
var dev := 0.0
var dev_n := 0
var pull := 0.0                 # the thread's tension
var pulling := false
var sewn := 0.0
var t_since := 0.0
const HANDLE := Vector2(352, 176)

func begin() -> void:
	view = "top"; pick(); steps = ["Roll the wheel along the line", "Pull the thread until it is tight"]; hint = "Drag the wheel along the chalk line at a steady pace."
	tool_note = "Spaces the holes for you. Sews %d covers at a time." % batch if batch > 1 else "Spaces the holes for you."
	var r := COVER; var x0 := r.position.x + 16.0; var x1 := r.end.x - 16.0; var y0 := r.position.y + 16.0; var y1 := r.end.y - 16.0; var c := 26.0
	_seg(Vector2(x0, y1), Vector2(x0, y0 + c)); _arc(Vector2(x0 + c, y0 + c), PI, c); _seg(Vector2(x0 + c, y0), Vector2(x1 - c, y0)); _arc(Vector2(x1 - c, y0 + c), 1.5 * PI, c); _seg(Vector2(x1, y0 + c), Vector2(x1, y1))
	wheel = pts[0]
func _seg(a: Vector2, b: Vector2) -> void:
	for k in int(a.distance_to(b) / 3.0): pts.append(a.move_toward(b, k * 3.0))
func _arc(c: Vector2, a0: float, r: float) -> void:
	for k in int(PI / 2.0 * r / 3.0): pts.append(c + Vector2.RIGHT.rotated(a0 + k * 3.0 / r) * r)

func press(p: Vector2) -> void:
	if step == 0:
		if p.distance_to(wheel) < 20.0: on = true; Sfx.play("grab", 0.4)
		else: pop("Take hold of the wheel", wheel + Vector2(0, -10), GOLD)
	elif step == 1 and (p.distance_to(HANDLE) < 30.0 or COVER.has_point(p)): pulling = true; Sfx.play("grab", 0.4)
func release(_p: Vector2) -> void:
	on = false
	if pulling:
		pulling = false
		if pull < 0.2: return
		var q := near(pull, 0.72, 0.1 * ease, 0.22); mark("Thread", q); word(q, "Tight", "Tight enough", "Almost snapped" if pull > 0.72 else "Loose", HANDLE + Vector2(0, -26)); hint = "Sewn. The corners and rings go on next."; step = 2; fitted = 0.01; stepped.emit()
func moved(p: Vector2, _rel: Vector2) -> void:
	if step != 0 or not on or not held: return
	var best := idx; var bd := p.distance_to(pts[idx])
	for j in range(idx, mini(pts.size(), idx + 12)):
		var d := p.distance_to(pts[j])
		if d < bd: bd = d; best = j
	if best == idx: return
	for j in range(idx + 1, best + 1):
		gone += 3.0; dev += minf(12.0, bd); dev_n += 1
		if gone >= 9.0: gone -= 9.0; holes.append([pts[j] + (p - pts[best]).limit_length(9.0), pace])
	idx = best; wheel = pts[idx] + (p - pts[idx]).limit_length(9.0)
	if idx >= pts.size() - 2:
		on = false; var line_q := near(dev / maxf(1.0, dev_n), 0.0, 3.0 * ease, 7.0); var ok := 0.0
		for h in holes: ok += near(float(h[1]), (LO + HI) / 2.0, (HI - LO) / 2.0 * ease, 90.0)
		mark("On the line", line_q); mark("Even holes", ok / maxf(1.0, holes.size())); word(minf(line_q, ok / maxf(1.0, holes.size())), "An even seam", "Fair", "Uneven", wheel + Vector2(0, -12)); next_step("Hold the thread handle. Let go when it is in the green.")

var last_w := Vector2.ZERO
func tick(dt: float) -> void:
	if step == 0:
		var v := wheel.distance_to(last_w) / maxf(0.001, dt) if last_w != Vector2.ZERO else 0.0; last_w = wheel; pace = lerpf(pace, v, minf(1.0, dt * 9.0))
		if on and pace > 20.0 and fmod(age, 0.09) < dt: Sfx.play("ratchet", 0.12)
		if on and held: t_since += dt
		if on and t_since > 0.6: say("Too fast. The wheel is skipping." if pace > HI * 1.1 else "Drag the wheel along the chalk line at a steady pace.")
	elif step == 1:
		sewn = minf(1.0, sewn + dt * 3.0)
		pull = minf(1.0, pull + dt * 0.85) if pulling and held else move_toward(pull, 0.0, dt * 0.5)
	if finish(dt): wrap_up(0.4)

func paint() -> void:
	board(); cover(); chalk(pts, idx)
	for i in range(1, holes.size()):
		if step >= 1 and float(i) / holes.size() <= sewn: stitch(holes[i - 1][0], holes[i][0], i % 2 == 0 or fitted > 0.0)
	for h in holes: hole(h[0], 1.0 if float(h[1]) < HI * 1.3 else 0.4)
	if step == 0:                                                                                       # the wheel: a spurred brass disc in a fork on a wooden handle
		if not on: cue_ring(wheel, 16.0)
		var w := wheel; var dir: Vector2 = (pts[mini(idx + 3, pts.size() - 1)] - pts[idx]).normalized() if idx < pts.size() - 4 else Vector2.DOWN
		line(w + Vector2(3, 5), w + Vector2(30, 34), 5, Color(P("shadow", 0), 0.22)); barm(w - dir * 8.0, w + dir * 8.0, 4, "brass", 4)
		for k in 5: R(w.x + dir.x * (k * 4 - 8) - dir.y * 3, w.y + dir.y * (k * 4 - 8) + dir.x * 3, 1, 1, P("brass", 5))
		barm(w, w + Vector2(11, 12), 4, "steel", 3); lever_arm(w + Vector2(10, 11), w + Vector2(30, 32), 7, 10, "wood", 4 if on else 3)
		blk(340, 60, 24, 104, "brass", 3); R(344, 64, 16, 96, P("ink", 1)); var y_of := func(v: float) -> float: return 160.0 - 96.0 * clampf(v / 230.0, 0.0, 1.0)      # how fast it is going, and the pace that punches cleanly
		R(344, y_of.call(HI), 16, y_of.call(LO) - y_of.call(HI), Color(P("leaf", 3), 0.8)); var py: float = y_of.call(pace); R(340, py - 1, 24, 3, P("ink", 0)); R(341, py, 22, 1, P("leaf", 5) if pace >= LO and pace <= HI else P("gold", 4))
	else:
		line(holes[-1][0], HANDLE + Vector2(-10, -4), 1, P("cloth_white", 4)); ringm(HANDLE.x, HANDLE.y + pull * 8.0, 13, 5, "wood", 4 if pulling else 3)
		if step == 1: meter_v(340, 48, 92, pull, 0.72 - 0.1 * ease, 0.72 + 0.1 * ease, ""); if not pulling: cue_ring(HANDLE, 18.0)
	trim()

func prize(c: Vector2) -> Vector2: return show_binder(c, hide)
