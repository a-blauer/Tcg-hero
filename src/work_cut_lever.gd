class_name WorkCutLever
extends WorkCutBed
## The Lever Guillotine. A whole stack of sheets is cut at one stroke. The stack comes to the table loose: shove it into the
## corner made by the side fence and the back gauge until every sheet stands square against both, then pull the lever right
## down. One card's width comes off every sheet. Push what is left up to the gauge, and cut again.

const BX := 150.0               # the blade
const GX := BX + PW             # the back gauge: one piece past the blade
const FY := 60.0                # the side fence
const PIV := Vector2(376, 70)
const LEN := 72.0
var sheets := []                # each sheet of the stack: where it lies, how much of it is left, which cards are on it
var dragging := false
var pull := 0.0
var on_arm := false
var armed := true               # the lever has to come back up between cuts
var cuts := 0
var off := []                   # pieces cut off, on their way to the tray
var out := 0
var stall := 0.0                # how long the blade has hung part-way through the stack
var ragged := false

func begin() -> void:
	stuff = String(opts.get("stuff", "cards")); view = "top"; batch = maxi(2, batch)
	steps = ["Push the stack into the corner", "Pull the lever all the way down", "Push it up to the guide and cut again"]; hint = "Drag the stack up and to the right until every sheet stops."
	var n := sheets_for(3); tool_note = "Cuts the whole stack in one pull."
	for i in n: sheets.append({"x": 12.0 - rng.randf_range(0.0, 9.0) + i * 2.0, "y": FY + 34.0 + rng.randf_range(0.0, 10.0), "n": 3, "k0": i * 3})

func gap(s: Dictionary) -> Vector2: return Vector2(GX - (float(s.x) + int(s.n) * PW), float(s.y) - FY)
func flush() -> bool:
	for s in sheets:
		if gap(s).x > 0.6 or gap(s).y > 0.6: return false
	return true
func stack_rect() -> Rect2:
	var r := Rect2()
	for s in sheets: var q := Rect2(float(s.x), float(s.y), int(s.n) * PW, PH); r = q if r.size == Vector2.ZERO else r.merge(q)
	return r
func handle() -> Vector2: return PIV + Vector2.RIGHT.rotated(deg_to_rad(lerpf(-160.0, -215.0, pull))) * LEN

func press(p: Vector2) -> void:
	if sheets.is_empty(): return
	if p.distance_to(handle()) < 18.0: on_arm = true; Sfx.play("grab", 0.4)
	elif stack_rect().grow(6).has_point(p) and pull < 0.1: dragging = true; Sfx.play("paper", 0.4)
func release(_p: Vector2) -> void: dragging = false; on_arm = false
func moved(_p: Vector2, rel: Vector2) -> void:
	if not (dragging and held): return
	var was := flush()
	for s in sheets:                                                      # every sheet goes where it is pushed, until a fence stops it
		s.x = clampf(float(s.x) + rel.x, 6.0, GX - int(s.n) * PW); s.y = clampf(float(s.y) + rel.y, FY, 240.0 - PH)
	if flush() and not was:
		Sfx.play("clack", 0.4); pop("Lined up", Vector2(GX - 30.0, FY + 20.0), GREEN)
		if step == 0 or step == 2: say("Lined up. Pull the lever all the way down without stopping.")
		if step == 0: next_step("Lined up. Pull the lever all the way down without stopping.")

func tick(dt: float) -> void:
	for o in off.duplicate():
		o.t += dt * 1.6
		if float(o.t) >= 1.0: off.erase(o); out += 1
	if sheets.is_empty():
		if off.is_empty() and ending < 0.0: wrap_up(0.6)
		pull = maxf(0.0, pull - 2.5 * dt); return
	var was := pull
	if on_arm and held: pull = move_toward(pull, clampf((mouse.y - 43.0) / 66.0, 0.0, 1.0), 5.0 * dt)
	else: pull = maxf(0.0, pull - 2.5 * dt)
	if armed and was > 0.3 and was < 0.97 and _under():                   # the blade is in the stack: it has to keep going
		stall = stall + dt if pull <= was + 0.0005 else 0.0
		if stall > 0.3 and not ragged: ragged = true; pop("The blade stopped. The edge is rough.", Vector2(BX, 96), RED); Sfx.play("fumble", 0.5)
	else: stall = 0.0
	if pull < 0.15: armed = true
	if pull >= 0.98 and armed: armed = false; thump(3.0); _chop()

func _under() -> bool:
	for s in sheets:
		if float(s.x) + int(s.n) * PW > BX + 4.0: return true
	return false
func _chop() -> void:
	if not _under(): pop("There is nothing under the blade", Vector2(BX, 120), GOLD); Sfx.play("fumble", 0.4); return
	var sum := 0.0
	for s in sheets:
		var g := gap(s); sum += minf(near(g.x, 0.0, 0.6, 9.0), near(g.y, 0.0, 0.6, 9.0))
		if float(s.x) + int(s.n) * PW > BX + 4.0: s.n = int(s.n) - 1; off.append({"k": int(s.k0) + int(s.n), "x": float(s.x) + int(s.n) * PW, "y": float(s.y), "t": 0.0})
	var q := sum / float(sheets.size()) * (0.45 if ragged else 1.0); var rag := ragged; ragged = false; stall = 0.0; cuts += 1; mark("First cut" if cuts == 1 else "Second cut", q); Sfx.play("snip", 0.8); offcuts(Vector2(BX, FY + 40.0), 8)
	word(q, "A clean, straight cut", "A rough edge" if rag else "Slightly crooked", "A rough edge" if rag else "Cut crooked", Vector2(BX, FY + 6.0))
	if cuts >= 2:                                                         # the last stroke leaves two finished cards from every sheet
		for s in sheets:
			for j in int(s.n): off.append({"k": int(s.k0) + j, "x": float(s.x) + j * PW, "y": float(s.y), "t": -0.2 - j * 0.1})
		sheets.clear(); step = steps.size(); hint = "Cut. %d %s." % [(out + off.size()), "cards" if stuff == "cards" else "pieces"]; stepped.emit()
	else: next_step("Push the rest up to the guide and pull again.")

func paint() -> void:
	## 0.92.0: left, the bed from above: the brass side fence and back gauge, the stack of sheets, the clamp and the blade, the tray. Right,
	## the lever guillotine from the side in green enamel lined in brass: its frame, the blade between its posts, the long lever.
	bed()
	blk(6, FY - 8, 246, 8, "brass", 3)
	blk(GX, FY, 8, 180, "brass", 3)
	for gy in [FY + 30.0, 222.0]: cylh(GX + 8, gy - 3, 250.0 - GX - 8.0, 6, "steel", 3)
	for s in sheets:
		shadow_r(float(s.x) + 2, float(s.y) + 3, int(s.n) * PW, PH, 0.3)
		for j in int(s.n): piece(float(s.x) + j * PW, float(s.y), int(s.k0) + j)
	for o in off:
		var t := clampf(float(o.t), 0.0, 1.0); piece(lerpf(float(o.x), 170.0, t), lerpf(float(o.y), 214.0, t * t), int(o.k), clampf(2.2 - t * 2.2, 0.0, 1.0))
	var down := pull > 0.5
	blk(BX - 13, 46, 10, 192, frame_ramp(), 2 if down else 3); for k in 4: rivet(BX - 9, 61 + k * 52, "brass")
	R(BX - 1, 44, 3, 196, P("steel", 0)); R(BX, 44, 1, 196, P("steel", 5) if pull < 0.9 else P("gold", 4))
	tray(out, BX + 2.0)
	if not sheets.is_empty() and not dragging and not flush() and pull < 0.1:
		var c := stack_rect().get_center(); arrow(c + Vector2(-8, 8), c + Vector2(14, -14))
	# the guillotine from the side: a frame, the blade between its posts, the long lever
	var bench := inset(); var by := 86.0 + pull * 50.0
	shadow_e(328, bench - 1.0, 60, 3)
	spr("guil_body", 0, 0)                                                # 0.92.9: drawn (art_src/art96_work.py): cabinet, posts, beam, table
	if not sheets.is_empty(): R(296, 150.0 - sheets.size() * 3.0, 62, sheets.size() * 3.0, P("ui_paper", 3)); R(296, 150.0 - sheets.size() * 3.0, 62, 1, P("ui_paper", 4))
	cylv(326, 66, 4, by - 66.0, "steel", 3)
	spr("guil_blade", 292, by)
	for k in 9: var d := Vector2.RIGHT.rotated(deg_to_rad(lerpf(-160.0, -215.0, float(k) / 8.0))) * (LEN + 12.0); R(PIV.x + d.x, PIV.y + d.y, 2, 2, Color(P("ui_paper", 3), 0.25))
	var h := handle(); lever_arm(PIV, h, 8, 4, "steel", 3); ballm(PIV.x, PIV.y, 7, frame_ramp(), 3); ballm(PIV.x, PIV.y, 2, "brass", 4)
	spr("knob_%d" % (1 if on_arm and held else 0), h.x - 10, h.y - 10)
	if not sheets.is_empty() and flush() and pull < 0.1 and not (on_arm and held): cue_ring(h, 12.0); arrow(h + Vector2(-14, 8), h + Vector2(-14, 28))

func prize(c: Vector2) -> Vector2: return show_cards(c, opts.get("cards", []))
