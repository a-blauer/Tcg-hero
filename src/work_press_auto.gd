class_name WorkPressAuto
extends WorkGame
## The Cylinder Press. The sheet does not lie still under a flat platen: it is drawn under a heavy turning cylinder, which
## rolls it against the inked type a strip at a time. Left, the press from above: the sheet goes in blank at the top, passes
## under the cylinder, and comes out printed below. Right, the flywheel that drives it. Lay a sheet against the pins, then
## turn the wheel at a steady pace: too fast and the print slurs, and it is the turning that carries the sheet through.

const SHEET := Vector2(140, 120)
const X0 := 24.0                           # the sheet's left edge on the bed
const Y_IN := -4.0                         # its top edge when it lies on the feed board, and when it has come right through
const Y_OUT := 154.0
const HOUSE := Rect2(10, 118, 168, 34)     # the cylinder, in its frame across the bed
const STACK := Rect2(186, 16, 70, 84)      # fresh sheets
const HUB := Vector2(328, 112)             # the flywheel
const ARM := 30.0
const TURNS := 3.0                         # turns of the wheel to carry a sheet through
const LO := 0.3                            # the pace, in turns a second: slower drags, faster slurs
const HI := 2.2
var inks: Array = []
var laid := false
var fly := -1.0                 # the sheet on its way from the pile to the pins
var u := 0.0                    # how far through the press the sheet is
var ang := -2.4
var on_crank := false
var last_a := 0.0
var speed := 0.0
var good := 0.0
var total := 0.0
var nag := 0.0
var roll := 0.0

func begin() -> void:
	inks = (opts.get("inks", []) as Array).duplicate()
	if inks.is_empty(): inks = ["ink_k"]
	view = "top"; steps = ["Lay a sheet against the pins", "Turn the wheel to print it"]; hint = "Click the pile to lay a sheet on the feed board."
	tool_note = "Inks and prints in one pass."

func handle() -> Vector2: return HUB + Vector2.RIGHT.rotated(ang) * ARM
func sheet_y() -> float: return lerpf(Y_IN, Y_OUT, u)

func press(p: Vector2) -> void:
	if not laid and fly < 0.0 and STACK.grow(6).has_point(p): fly = 0.0; Sfx.play("paper", 0.5)
	elif laid and u < 1.0 and (p.distance_to(handle()) < 16.0 or (p.distance_to(HUB) < ARM + 16.0 and p.distance_to(HUB) > 6.0)): on_crank = true; last_a = (p - HUB).angle(); Sfx.play("grab", 0.4)
func release(_p: Vector2) -> void: on_crank = false

func tick(dt: float) -> void:
	nag = maxf(0.0, nag - dt)
	if fly >= 0.0 and not laid:
		fly += dt * 3.0
		if fly >= 1.0: laid = true; mark("Register", 1.0); pop("Lined up on the pins", Vector2(X0 + 70.0, 40), GREEN); Sfx.play("card", 0.5); next_step("Grab the wheel's handle and turn it clockwise at a steady pace.")
	var da := 0.0
	if on_crank and held and laid and u < 1.0 and mouse.distance_to(HUB) > 6.0:
		var a := (mouse - HUB).angle(); da = wrapf(a - last_a, -PI, PI); last_a = a; ang = a
	var fwd := maxf(0.0, da) / TAU; speed = lerpf(speed, fwd / maxf(dt, 0.001), 1.0 - pow(0.001, dt))
	if fwd > 0.0:
		var was := u; u = minf(1.0, u + fwd / TURNS); roll += fwd * TAU; total += fwd
		if speed <= HI: good += fwd
		elif nag <= 0.0: nag = 0.8; pop("Too fast. The print is smearing.", Vector2(HUB.x, HUB.y - 60.0), RED); Sfx.play("fumble", 0.3)
		if int(u * 12.0) != int(was * 12.0): Sfx.play("ratchet", 0.25)
		if u >= 1.0:
			var sc := clampf(good / maxf(0.01, total), 0.0, 1.0); mark("Impression", sc); word(sc, "A clean print", "An okay print", "A smeared print", Vector2(X0 + 70.0, Y_OUT + 30.0))
			hint = "Printed. Cutting is next."; on_crank = false; Sfx.play("press", 0.5); wrap_up(1.2)

func paint() -> void:
	## 0.92.0: the cylinder press from above, in blue-black enamel lined in brass: the oak feed board and delivery board, the steel rails the
	## grippers run on, the inking rollers riding on the great cylinder, the sheet drawn through under it. At the right, its flywheel from the
	## side, with a handle on one spoke.
	var cards: Array = opts.get("cards", []); var n_ink := inks.size()
	blk(14, -10, 160, 126, "wood_dark", 2); for k in 6: R(16, 8 + k * 18, 156, 1, P("wood_dark", 1))      # walnut boards, darker than the bench so the press stands out from it
	blk(14, 154, 160, 144, "wood_dark", 2); for k in 7: R(16, 170 + k * 18, 156, 1, P("wood_dark", 1))
	for pin in [Vector2(X0 + 26.0, 116), Vector2(X0 + 114.0, 116), Vector2(X0 - 3.0, 60)]: ballm(pin.x, pin.y, 2.5, "brass", 3)
	for rx in [18.0, 166.0]: cylv(rx, -10, 4, 310, "steel", 4)
	if laid or fly >= 0.0:
		var from := Vector2(STACK.position.x, STACK.position.y); var to := Vector2(X0, sheet_y()); var sp := from.lerp(to, smoothstep(0.0, 1.0, clampf(fly, 0.0, 1.0))) if not laid else to
		shadow_r(sp.x + 3, sp.y + 4, SHEET.x, SHEET.y, 0.3); paperm(sp.x, sp.y, SHEET.x, SHEET.y, 3)
		if laid:
			sheet_cards(Rect2(sp, SHEET), cards)
			var bare := minf(sp.y + SHEET.y - 1.0, HOUSE.position.y + 8.0) - sp.y - 1.0
			if bare > 0.0: R(sp.x + 1, sp.y + 1, SHEET.x - 2, bare, P("ui_paper", 3))
			for gx in [sp.x + 22.0, sp.x + SHEET.x - 32.0]: blk(gx, sp.y + SHEET.y - 4.0, 10, 8, "steel", 3)      # the grippers that draw it through
	var seg := 148.0 / float(n_ink)
	for j in n_ink:                                                     # the ink rollers riding on the cylinder, one band for every color
		var col := snap(DB.INK_COL[inks[j]]); cylh(20 + j * seg, HOUSE.position.y - 9, seg, 9, String(step_of(col)[0]), int(step_of(col)[1]))
		R(20 + j * seg + 1, HOUSE.position.y - 8 + fposmod(roll * 1.5, 6.0), seg - 2, 1, tone(col, 2))
	cylh(20, HOUSE.position.y, 148, HOUSE.size.y, "steel", 3)
	for k in 5: var by := HOUSE.position.y + 2.0 + fposmod(k * 6.4 + roll * 5.0, HOUSE.size.y - 4.0); R(21, by, 146, 1, Color(P("steel", 5), 0.5))
	for hx in [HOUSE.position.x, HOUSE.end.x - 14.0]: blk(hx, HOUSE.position.y - 12, 14, HOUSE.size.y + 24, "cloth_navy", 2); R(hx + 1, HOUSE.position.y - 11, 12, 1, P("brass", 3)); ballm(hx + 7, HOUSE.get_center().y, 4, "brass", 3)
	if not laid:
		spr("stack", STACK.position.x - 2, STACK.position.y - 2)
		if fly < 0.0: cue_ring(Vector2(STACK.position.x + 34, STACK.get_center().y), 10.0)
	# ---- the flywheel, from the side, in a frame of its own
	var bench := inset_room()
	poly(PackedVector2Array([Vector2(HUB.x - 8, HUB.y), Vector2(HUB.x + 8, HUB.y), Vector2(HUB.x + 26, bench), Vector2(HUB.x - 26, bench)]), P("cloth_navy", 0)); poly(PackedVector2Array([Vector2(HUB.x - 6, HUB.y + 2), Vector2(HUB.x + 6, HUB.y + 2), Vector2(HUB.x + 23, bench), Vector2(HUB.x - 23, bench)]), P("cloth_navy", 2))
	R(HUB.x - 5, HUB.y + 8, 1, bench - HUB.y - 8.0, P("brass", 3))
	wheelm(HUB, 50, 8, 6, ang, "cloth_navy", 3, 9.0, "brass")
	var h := handle(); grip_ball(h, 8, on_crank and held)
	if laid and u < 1.0:
		if not (on_crank and held): cue_ring(h, 12.0)
		for k in 5: var ad := Vector2.RIGHT.rotated(-0.9 + k * 0.22); R(HUB.x + ad.x * 58.0, HUB.y + ad.y * 58.0, 2, 2, Color(P("ui_paper", 3), 0.4 + k * 0.12))                   # which way to turn
		poly(PackedVector2Array([HUB + Vector2.RIGHT.rotated(0.2) * 54.0, HUB + Vector2.RIGHT.rotated(0.2) * 63.0, HUB + Vector2.RIGHT.rotated(0.36) * 58.0]), P("ui_paper", 3))
		meter_h(272, 196, 112, speed, LO, HI, "", 3.2); bar_h(272, 218, 112, u, P("leaf", 4), "")
	elif not laid: R(263, 0, 130, H, Color(P("shadow", 0), 0.45))

func prize(c: Vector2) -> Vector2: return show_sheet(c, opts.get("cards", []))
