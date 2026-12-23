class_name WorkCutDie
extends WorkCutBed
## The Die Cutter. A steel die the shape of three cards, corners rounded, comes down on a whole sheet and cuts all three
## at once. Each sheet slides in a little out of place: drag it until the printed cards sit exactly inside the die's
## outline, then pull the lever. The cards drop out finished, and the frame of waste is carried off.

const DIE := Rect2(58, 104, 132, 64)           # where the die comes down: three cards side by side
const LEVER := Vector2(360, 150)
var n_sheets := 3
var cur := 0                    # the sheet on the bed
var pos := Vector2.ZERO         # where its first card's corner is
var slide := 0.0                # a new sheet sliding in
var from := Vector2.ZERO
var dragging := false
var stamp := -1.0
var off := []
var waste := []
var out := 0
var lever_a := 0.0
var tol := 1.6

func begin() -> void:
	stuff = String(opts.get("stuff", "cards")); view = "top"; n_sheets = sheets_for(4)
	steps = ["Line the sheet up inside the die's outline", "Pull the lever to stamp it"]; hint = "Drag the sheet until its cards sit inside the gold outline."
	tool_note = "Cuts three rounded cards per stamp."; tol = 1.6 * ease; _next()

func _next() -> void:
	var a := rng.randf() * TAU; from = DIE.position + Vector2.RIGHT.rotated(a) * rng.randf_range(9.0, 16.0); pos = Vector2(-150, from.y); slide = 0.0
func miss() -> float: return (pos - DIE.position).length()
func lined() -> bool: return slide >= 1.0 and miss() <= tol
func knob() -> Vector2: return LEVER + Vector2.RIGHT.rotated(lerpf(-2.3214, -3.7080, lever_a)) * 41.0      # 0.92.0: one rigid lever swinging about its pivot (at rest where it always was)
func busy() -> bool: return stamp >= 0.0 or slide < 1.0 or cur >= n_sheets

func press(p: Vector2) -> void:
	if busy(): return
	if p.distance_to(knob()) < 20.0 or Rect2(LEVER.x - 44, LEVER.y - 44, 60, 70).has_point(p):
		var q := near(miss(), 0.0, tol, 8.0); mark("Sheet %d" % (cur + 1), q); stamp = 0.0; dragging = false; Sfx.play("press", 0.4)
		word(q, "Perfect", "Slightly off", "Off target", DIE.get_center() + Vector2(0, -50))
	elif Rect2(pos - Vector2(6, 6), Vector2(144, 76)).has_point(p): dragging = true; Sfx.play("paper", 0.3)
func release(_p: Vector2) -> void: dragging = false
func moved(_p: Vector2, rel: Vector2) -> void:
	if not (dragging and held) or busy(): return
	var was := lined(); pos = Vector2(clampf(pos.x + rel.x, 10.0, 110.0), clampf(pos.y + rel.y, 54.0, 168.0))
	if lined() and not was:
		Sfx.play("beat_good", 0.4)
		if step == 0: next_step("Lined up. Pull the lever to stamp it.")

func tick(dt: float) -> void:
	lever_a = move_toward(lever_a, 1.0 if stamp >= 0.0 and stamp < 0.6 else 0.0, dt * 9.0)
	for o in off.duplicate():
		o.t += dt * 1.8
		if float(o.t) >= 1.0: off.erase(o); out += 1
	for w in waste.duplicate():
		w.t += dt * 1.5
		if float(w.t) >= 1.0: waste.erase(w)
	if cur >= n_sheets:
		if off.is_empty() and ending < 0.0: step = steps.size(); hint = "Done. %d cards cut with rounded corners." % out; stepped.emit(); wrap_up(0.45)
		return
	if slide < 1.0:
		slide = minf(1.0, slide + dt * 4.2); pos = Vector2(-150, from.y).lerp(from, smoothstep(0.0, 1.0, slide)); return
	if stamp >= 0.0:
		var was := stamp; stamp += dt / 0.32
		if was < 0.5 and stamp >= 0.5:
			Sfx.play("snip", 0.9); thump(3.5); offcuts(DIE.get_center() + Vector2(0, 20), 6)
			for j in 3: off.append({"k": cur * 3 + j, "x": pos.x + j * PW, "y": pos.y, "t": -j * 0.08})
			waste.append({"p": pos, "t": 0.0})
		if stamp >= 1.0:
			stamp = -1.0; cur += 1
			if cur < n_sheets: _next(); step = 0; hint = "Next sheet. Drag it inside the gold outline."; stepped.emit()

func _marks(p: Vector2, c: Color) -> void:
	for q in [p + Vector2(-5, -5), p + Vector2(PW * 3.0 + 4.0, -5), p + Vector2(-5, PH + 4.0), p + Vector2(PW * 3.0 + 4.0, PH + 4.0)]: R(q.x - 3, q.y, 7, 1, c); R(q.x, q.y - 3, 1, 7, c)

func paint() -> void:
	## 0.92.0: left, the bed from above: the steel cutting plate, the sheet with its three cards and its register marks, the die's outline
	## to bring them to, the waste carried off and the cards dropping into the tray. Right, the die press from the side in polished steel and
	## brass: its ram with the die block, and the lever.
	bed()
	blk(DIE.position.x - 10, DIE.position.y - 10, DIE.size.x + 20, DIE.size.y + 20, "steel", 3)
	for w in waste:                                                       # the frame of waste, carried off
		var t := float(w.t); var wp: Vector2 = (w.p as Vector2) + Vector2(t * 180.0, 0); var a := 1.0 - t; var wc := Color(P("ui_paper", 2), a)
		R(wp.x - 6, wp.y - 6, PW * 3.0 + 12.0, 6, wc); R(wp.x - 6, wp.y + PH, PW * 3.0 + 12.0, 6, wc); R(wp.x - 6, wp.y, 6, PH, wc); R(wp.x + PW * 3.0, wp.y, 6, PH, wc)
	if cur < n_sheets and not (stamp >= 0.5):                             # the sheet: three printed cards with a margin round them
		shadow_r(pos.x - 4, pos.y - 3, PW * 3.0 + 12.0, PH + 12.0, 0.3); paperm(pos.x - 6, pos.y - 6, PW * 3.0 + 12.0, PH + 12.0, 3)
		for j in 3: piece(pos.x + j * PW, pos.y, cur * 3 + j)
		_marks(pos, P("ink", 1))
	for o in off:
		var t2 := clampf(float(o.t), 0.0, 1.0); piece(lerpf(float(o.x), 170.0 + (int(o.k) % 3) * 4.0, t2), lerpf(float(o.y), 214.0, t2 * t2), int(o.k), clampf(2.2 - t2 * 2.2, 0.0, 1.0), true)
	var good := lined(); var oc := P("leaf", 5) if good else P("gold", 4)
	for j in 3:                                                           # the die's outline: where each card will be cut, corners rounded
		var r := Rect2(DIE.position.x + j * PW, DIE.position.y, PW, PH)
		R(r.position.x + 3, r.position.y, r.size.x - 6, 1, oc); R(r.position.x + 3, r.end.y - 1, r.size.x - 6, 1, oc); R(r.position.x, r.position.y + 3, 1, r.size.y - 6, oc); R(r.end.x - 1, r.position.y + 3, 1, r.size.y - 6, oc)
		for c in [Vector2(r.position.x + 1, r.position.y + 1), Vector2(r.end.x - 2, r.position.y + 1), Vector2(r.position.x + 1, r.end.y - 2), Vector2(r.end.x - 2, r.end.y - 2)]: R(c.x, c.y, 1, 1, oc)
	_marks(DIE.position, oc)
	if stamp >= 0.0: R(DIE.position.x - 8, DIE.position.y - 8, DIE.size.x + 16, DIE.size.y + 16, Color(P("steel", 1), 0.85 * sin(clampf(stamp, 0.0, 1.0) * PI)))      # the die itself, coming down over the sheet
	if not busy() and not dragging and not good: var c2 := pos + Vector2(PW * 1.5, PH + 18.0); var to2 := DIE.position + Vector2(PW * 1.5, PH + 18.0); arrow(c2, c2 + (to2 - c2).limit_length(26.0) if (to2 - c2).length() > 6.0 else c2 + Vector2(0, -16))
	for k in n_sheets: ballm(16 + k * 12, 56, 3, "leaf" if k < cur else ("gold" if k == cur else "stone"), 4 if k <= cur else 1)      # a pip for each sheet
	tray(out, 152.0)
	var bench := inset(); var dn := sin(clampf(stamp, 0.0, 1.0) * PI) * 34.0
	shadow_e(328, bench - 1.0, 56, 3)
	spr("die_body", 0, 0)                                                 # 0.92.9: drawn: base, column and arm in polished steel lined in brass
	cylv(326, 60, 10, 38.0 + dn, "steel", 4)
	spr("die_ram", 300, 98.0 + dn)
	if cur < n_sheets and slide >= 1.0 and stamp < 0.5: R(298, 155, 66, 3, P("ui_paper", 3)); R(298, 155, 66, 1, P("ui_paper", 4))
	var kn := knob(); lever_arm(LEVER, kn, 7, 4, "steel", 3); ballm(LEVER.x, LEVER.y, 6, "brass", 3)
	spr("knob_%d" % (1 if stamp >= 0.0 else 0), kn.x - 10, kn.y - 10)
	if good and not busy(): cue_ring(kn, 13.0)

func prize(c: Vector2) -> Vector2: return show_cards(c, opts.get("cards", []))
