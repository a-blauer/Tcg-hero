class_name WorkCutIron
extends WorkCutBed
## The Iron Guillotine. A flywheel does the cutting, the table squares the stack, and the back gauge feeds it forward a
## card's width after every stroke. What is left to the hand is the clamp: hold it until the pressure is in the green,
## then let the clutch in. Too light and the stack slips under the blade; too hard and the top card is marked.

const BX := 150.0
const FY := 60.0
const CLAMP := Rect2(270, 200, 58, 26)         # the clamp treadle
const CLUTCH := Vector2(366, 196)
const WHEEL := Vector2(346, 78)
var n_sheets := 2
var left := 3                   # pieces still on each sheet
var x := 10.0                   # where the stack's back edge is
var want := 0.65
var band := 0.095
var grip := 0.0                 # the clamp's pressure
var holding := false
var stroke := -1.0              # the blade on its way down and up
var feed := -1.0                # the gauge pushing the stack forward
var cuts := 0
var off := []
var out := 0
var spin := 0.0
var clutch_a := 0.0

func begin() -> void:
	stuff = String(opts.get("stuff", "cards")); view = "top"; n_sheets = sheets_for(3)
	steps = ["Hold the clamp until it is in the green", "Pull the clutch to cut", "Clamp and cut again"]; hint = "Hold the clamp treadle down until the pressure is in the green."
	tool_note = "Moves and cuts the stack for you."
	want = rng.randf_range(0.55, 0.75); band = 0.095 * ease; x = BX + PW - 3.0 * PW

func busy() -> bool: return stroke >= 0.0 or feed >= 0.0 or left <= 0
func knob() -> Vector2: return CLUTCH + Vector2(0, -34.0 + clutch_a * 26.0)

func press(p: Vector2) -> void:
	if busy(): return
	if CLAMP.grow(6).has_point(p): holding = true; Sfx.play("grab", 0.4)
	elif p.distance_to(knob()) < 20.0 or Rect2(CLUTCH.x - 14, CLUTCH.y - 44, 28, 56).has_point(p):
		if grip < 0.15: pop("Clamp the stack first", Vector2(BX, 120), GOLD); Sfx.play("fumble", 0.4); return
		var q := near(grip, want, band, band * 3.0); cuts += 1; mark("First cut" if cuts == 1 else "Second cut", q); stroke = 0.0; Sfx.play("snip", 0.5)
		word(q, "A clean cut", "A decent cut", "The stack slipped" if grip < want else "Clamped too hard", Vector2(BX, FY + 6.0))
func release(_p: Vector2) -> void:
	if holding and not busy():
		if absf(grip - want) <= band and (step == 0 or step == 2): say("Clamped. Now pull the clutch.")
		if step == 0: next_step("Clamped. Pull the clutch lever to cut.")
	holding = false

func tick(dt: float) -> void:
	spin += dt * 7.0; clutch_a = move_toward(clutch_a, 1.0 if stroke >= 0.0 else 0.0, dt * 8.0)
	for o in off.duplicate():
		o.t += dt * 1.6
		if float(o.t) >= 1.0: off.erase(o); out += 1
	if left <= 0:
		if off.is_empty() and ending < 0.0: wrap_up(0.45)
		return
	if stroke >= 0.0:
		var was := stroke; stroke += dt / 0.36
		if was < 0.5 and stroke >= 0.5:                                   # the blade is through
			Sfx.play("snip", 0.9); thump(3.5); offcuts(Vector2(BX, FY + 40.0), 8); left -= 1
			for i in n_sheets: off.append({"k": i * 3 + left, "x": BX, "y": FY + i * 2.0, "t": 0.0})
			if cuts >= 2:
				for i in n_sheets:
					for j in left: off.append({"k": i * 3 + j, "x": BX - (left - j) * PW, "y": FY + i * 2.0, "t": -0.2 - j * 0.1})
				left = 0; step = steps.size(); hint = "Cut. The cards are in the tray."; stepped.emit()
		if stroke >= 1.0: stroke = -1.0; grip = 0.0; feed = 0.0 if left > 0 else -1.0
	elif feed >= 0.0:
		feed += dt / 0.3; x = lerpf(BX + PW - 3.0 * PW, BX + PW - 2.0 * PW, smoothstep(0.0, 1.0, feed))
		if feed >= 1.0: feed = -1.0; Sfx.play("clack", 0.3); next_step("The stack has moved up. Clamp it and cut again.")
	elif holding and held: grip = minf(1.0, grip + dt * 0.8)

func paint() -> void:
	## 0.92.0: left, the bed from above: the side fence, the back gauge that pushes the stack on, the sheets, the clamp and blade, the tray.
	## Right, the iron guillotine from the side, blue-black enamel lined in brass: the pressure gauge, the frame and blade, the flywheel that
	## drives it, the clamp treadle and the clutch.
	bed()
	blk(6, FY - 8, 246, 8, "brass", 3)
	blk(x - 9, FY, 8, 150, "brass", 3); cylh(6, FY + 70, x - 14.0, 6, "steel", 3)
	for i in n_sheets:
		if left <= 0: break
		shadow_r(x + 2, FY + i * 2.0 + 3, left * PW, PH, 0.3)
		for j in left: piece(x + j * PW, FY + i * 2.0, i * 3 + j)
	for o in off:
		var t := clampf(float(o.t), 0.0, 1.0); piece(lerpf(float(o.x), 190.0, t), lerpf(float(o.y), 214.0, t * t), int(o.k), clampf(2.2 - t * 2.2, 0.0, 1.0))
	var st := sin(clampf(stroke, 0.0, 1.0) * PI); var gok := absf(grip - want) <= band and not busy()
	blk(BX - 13, 46, 10, 192, "leaf" if gok else frame_ramp(), 3); for k in 4: rivet(BX - 9, 61 + k * 52, "brass")
	R(BX - 1, 44, 3, 196, P("steel", 0)); R(BX, 44, 1, 196, P("steel", 5).lerp(P("gold", 4), st))
	tray(out, BX + 2.0)
	var bench := inset()
	meter_v(286, 24, 120, grip, want - band, want + band, "")
	shadow_e(348, bench - 1.0, 46, 3)
	spr("iron_body", 0, 0)                                                # 0.92.9: drawn: cabinet, posts and table, enamelled blue-black
	var by := 112.0 + st * 30.0; spr("iron_blade", 322, by)
	if left > 0: R(326, 148.0 - n_sheets * 3.0, 42, n_sheets * 3.0, P("ui_paper", 3)); R(326, 148.0 - n_sheets * 3.0, 42, 1, P("ui_paper", 4))
	wheelm(WHEEL, 32, 6, 6, spin, frame_ramp(), 3, 7.0, "brass")
	var pressed := holding and held; var py := CLAMP.position.y + (3.0 if pressed else 0.0)
	spr_part("treadle", CLAMP.position.x, py, CLAMP.size.x, CLAMP.size.y - (3.0 if pressed else 0.0))      # 0.92.9: drawn: a cast plate with a raised diamond tread
	if not busy() and grip < want - band and not pressed: cue_ring(CLAMP.get_center(), 22.0)
	var kn := knob(); blk(CLUTCH.x - 7, CLUTCH.y - 14, 14, 30, frame_ramp(), 2); cylv(CLUTCH.x - 2, kn.y, 4, CLUTCH.y - kn.y - 12.0, "steel", 4)      # the clutch: a rod that drops into its housing
	spr("knob_%d" % (1 if stroke >= 0.0 else 0), kn.x - 10, kn.y - 10)
	if gok and not pressed: cue_ring(kn, 13.0)

func prize(c: Vector2) -> Vector2: return show_cards(c, opts.get("cards", []))
