class_name WorkBindHand
extends WorkBind
## The first Binder Bench: an awl and a needle. Punch a hole on every chalk cross, then carry the needle from hole to hole in one long
## pull, keeping the thread straight between them.

var marks := []                 # where the holes are wanted, in order
var holes := []                 # where they were made
var q_holes := 0.0
var needle := Vector2(330, 60)
var at_n := 0                   # holes the thread has been through
var sewing := false
var thread := PackedVector2Array()
var dev := 0.0
var dev_n := 0
var poke := 0.0

func begin() -> void:
	view = "top"; pick(); steps = ["Punch a hole at every cross", "Stitch from hole to hole"]; hint = "Click each cross to punch a hole through it."
	var r := COVER; var x0 := r.get_center().x + SPINE / 2.0 + 14.0; var x1 := r.end.x - 14.0; var y0 := r.position.y + 16.0; var y1 := r.end.y - 16.0
	marks = [Vector2(x0, y0), Vector2((x0 + x1) / 2.0, y0), Vector2(x1, y0), Vector2(x1, y0 + (y1 - y0) / 3.0), Vector2(x1, y1 - (y1 - y0) / 3.0), Vector2(x1, y1), Vector2((x0 + x1) / 2.0, y1), Vector2(x0, y1)]

func press(p: Vector2) -> void:
	if step == 0:
		var i := holes.size(); var d: float = p.distance_to(marks[i]); poke = 1.0
		if d > 16.0: pop("Start at the circled cross", p, GOLD); return
		var q := near(d, 0.0, 2.5 * ease, 9.0); q_holes += q; holes.append(p); Sfx.play("place", 0.4); word(q, "Perfect", "Close", "Off target", p + Vector2(0, -8))
		if holes.size() >= marks.size(): mark("Holes", q_holes / marks.size()); needle = holes[0]; next_step("Drag the needle through each hole in turn.")
	elif p.distance_to(needle) < 18.0: sewing = true; Sfx.play("grab", 0.4)
	else: pop("Pick up the needle", needle + Vector2(0, -8), GOLD)
func release(_p: Vector2) -> void: sewing = false
func moved(p: Vector2, _rel: Vector2) -> void:
	if step != 1 or not sewing or not held: return
	needle = p
	if at_n == 0:
		if p.distance_to(holes[0]) < 9.0: at_n = 1
		return
	if at_n >= holes.size(): return
	var a: Vector2 = holes[at_n - 1]; var b: Vector2 = holes[at_n]; var ab := b - a; var t := clampf((p - a).dot(ab) / ab.length_squared(), 0.0, 1.0)
	dev += p.distance_to(a + ab * t); dev_n += 1
	if p.distance_to(b) < 8.0:
		at_n += 1; Sfx.play("paper", 0.2)
		if at_n >= holes.size():
			sewing = false; var q := near(dev / maxf(1.0, dev_n), 0.0, 2.5 * ease, 9.0); mark("Stitching", q); word(q, "A straight seam", "An okay seam", "A loose seam", b + Vector2(0, -8)); hint = "Sewn. The corners and rings go on next."; step = 2; fitted = 0.01; stepped.emit()

func tick(dt: float) -> void:
	poke = move_toward(poke, 0.0, dt * 6.0)
	if finish(dt): wrap_up(0.5)

func paint() -> void:
	board(); cover()
	for i in range(holes.size(), marks.size()):
		var m: Vector2 = marks[i]; for k in range(-3, 4): R(m.x + k, m.y + k, 1, 1, P("ui_paper", 4)); R(m.x + k, m.y - k, 1, 1, P("ui_paper", 4))
	if step == 0: cue_ring(marks[mini(holes.size(), marks.size() - 1)], 9.0)
	for i in range(1, at_n): stitch(holes[i - 1], holes[i])
	for i in holes.size(): hole(holes[i])
	if step == 1:
		var tail: Vector2 = holes[maxi(0, at_n - 1)]; line(tail + Vector2(1, 2), needle + Vector2(1, 2), 1, Color(P("shadow", 0), 0.4)); line(tail, needle, 1, P("cloth_white", 4))
		var dir := (needle - tail).normalized() if needle.distance_to(tail) > 2.0 else Vector2.RIGHT; line(needle - dir * 12.0 + Vector2(2, 3), needle + Vector2(2, 3), 1, Color(P("shadow", 0), 0.4)); line(needle - dir * 14.0, needle, 2, P("steel", 4)); R(needle.x, needle.y, 1, 1, P("foam", 2))
		if not sewing: cue_ring(needle, 12.0)
		elif at_n < holes.size(): cue_ring(holes[at_n], 7.0)
	trim()
	if step == 0:                                                                                       # the awl in the hand: its point is where the pointer is
		var tip := mouse; var up := Vector2(4, 4) * (1.0 - poke); line(tip + Vector2(4, 6), tip + Vector2(26, 32), 3, Color(P("shadow", 0), 0.25)); line(tip + up, tip + up + Vector2(10, 12), 2, P("steel", 4)); lever_arm(tip + up + Vector2(10, 12), tip + up + Vector2(26, 31), 7, 11, "wood", 3)
	_tools()
func _tools() -> void:
	## What lies by the board: a reel of thread and the rings waiting to go on.
	discm(352, 84, 17, "wood", 3); ringm(352, 84, 12, 6, "cloth_white", 3); ballm(352, 84, 3, "wood_dark", 2)
	for k in 5: ring(352, 84, 7.0 + k, 1, Color(P("cloth_white", 2), 0.5))
	if fitted <= 0.5: for k in 3: ringm(344 + k * 11, 150 + (k % 2) * 6, 9, 3, "steel", 4)

func prize(c: Vector2) -> Vector2: return show_binder(c, hide)
