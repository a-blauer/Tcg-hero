class_name WorkSheetBeater
extends WorkGame
## The Beater Engine, seen from above: an oval tub with a wall down its middle, and a heavy bladed roll turning across one side.
## The stuff goes round and round the tub and under the roll. The work is the roll's height: it is let down little by little as
## the pulp gets finer. Too high and it does not bite; too low and it cuts the fibers short. Then the valve lets the pulp down to the vat.

const TUB := Rect2(14, 40, 262, 176)
const MID := Rect2(92, 121, 108, 14)           # the wall down the middle
const ROLL := Rect2(128, 47, 34, 74)
const SLOT := Rect2(326, 58, 16, 132)          # the roll lever's travel
const VALVE := Vector2(250, 242)
const RAGS := [Color("5f6a7c"), Color("a86a4c"), Color("e6e0d2"), Color("406a45")]      # 0.92.0: the rags in muted palette colours (slate, clay, linen, moss), not confetti
const LEN := 509.0                             # once round the tub
var roll := 0.0                 # how far the roll is let down, 0 to 1
var on_lever := false
var prog := 0.0                 # how far the pulp is beaten
var band := 0.085
var clumps := []
var t_in := 0.0                 # time in the green, time biting too hard, and time in all
var t_hard := 0.0
var t_all := 0.0
var began := false
var drained := -1.0             # the valve opened: the tub emptying
var flow := 0.0
var said := 0.0
var foam := []

func begin() -> void:
	view = "top"; steps = ["Lower the roller into the green", "Follow the green as the pulp gets finer", "Open the valve to the vat"]; hint = "Drag the roller lever down until it is in the green."
	tool_note = "Beats pulp for %d batches at a time." % batch if batch > 1 else "The roller does the beating."; band = 0.085 * ease
	for i in 30: clumps.append({"s": rng.randf(), "lane": rng.randf_range(-27.0, 27.0), "f": rng.randf_range(0.55, 1.0), "c": RAGS[i % 4], "sp": rng.randf_range(0.85, 1.15)})

func want() -> float: return clampf(lerpf(0.24, 0.78, prog) + 0.06 * sin(age * 1.3) + 0.035 * sin(age * 2.9 + 1.0), band, 1.0 - band)
func knob() -> Vector2: return Vector2(SLOT.get_center().x, SLOT.position.y + roll * SLOT.size.y)
func track(s: float, lane: float) -> Vector2:
	## A place on the way round the tub: along the far side, round the end, back along the near side, and round again.
	var d := fposmod(s, 1.0) * LEN
	if d < 110.0: return Vector2(90.0 + d, 84.0 - lane)
	d -= 110.0
	if d < 144.5: return Vector2(200, 130) + Vector2.UP.rotated(d / 46.0) * (46.0 + lane)
	d -= 144.5
	if d < 110.0: return Vector2(200.0 - d, 176.0 + lane)
	return Vector2(90, 130) + Vector2.DOWN.rotated((d - 110.0) / 46.0) * (46.0 + lane)

func press(p: Vector2) -> void:
	if drained >= 0.0: return
	if step >= 2:
		if p.distance_to(VALVE) < 22.0: drained = 0.0; Sfx.play("pour", 0.6); pop("Sent to the vat", VALVE + Vector2(0, -22), GREEN)
		return
	if p.distance_to(knob()) < 18.0 or SLOT.grow(10).has_point(p): on_lever = true; Sfx.play("grab", 0.4); _drag(p)
func release(_p: Vector2) -> void: on_lever = false
func moved(p: Vector2, _rel: Vector2) -> void:
	if on_lever and held: _drag(p)
func _drag(p: Vector2) -> void: roll = clampf((p.y - SLOT.position.y) / SLOT.size.y, 0.0, 1.0)

func tick(dt: float) -> void:
	flow = move_toward(flow, 1.0 if drained < 0.0 else 0.0, dt * 1.2)
	for c in clumps: c.s = fposmod(float(c.s) + dt * flow * float(c.sp) * 0.11, 1.0)
	for f in foam.duplicate():
		f.t += dt; f.p.x += 26.0 * dt
		if f.t > 0.7: foam.erase(f)
	if drained >= 0.0:
		drained += dt
		if drained > 1.0 + 0.14 * batch and ending < 0.0: hint = "The vat is full. The sheets are done."; wrap_up(0.5)
		return
	if step >= 2: return
	var w := want(); var off := roll - w; var inb := absf(off) <= band
	if inb and not began: began = true; next_step("Keep the lever in the green as it moves down.")
	if not began: return
	t_all += dt; said -= dt
	if inb: t_in += dt; prog += dt / 6.0
	else:
		prog += dt / 30.0
		if off > 0.0: t_hard += dt
		if said <= 0.0: said = 1.4; pop("Too hard. It is cutting the fibers." if off > 0.0 else "Too light. The roller is not touching.", Vector2(ROLL.get_center().x, ROLL.position.y - 4.0), RED if off > 0.0 else GOLD); Sfx.play("fumble", 0.3)
	if rng.randf() < dt * (14.0 if inb else 5.0): foam.append({"p": Vector2(ROLL.end.x + rng.randf_range(0.0, 6.0), rng.randf_range(ROLL.position.y + 6.0, ROLL.end.y - 6.0)), "t": 0.0})
	if fmod(age, 0.5) < dt: Sfx.play("water", 0.2 if inb else 0.1)
	if prog >= 1.0:
		prog = 1.0; on_lever = false; mark("Roller", held_in(t_in, t_all)); mark("Fibers", 1.0 - 2.5 * t_hard / maxf(0.1, t_all))
		word(t_in / maxf(0.1, t_all), "Well beaten", "Beaten", "Roughly beaten", MID.get_center() + Vector2(0, -8)); next_step("Done. Open the valve to send it to the vat.")

func _oval(r: Rect2, rad: float, c: Color) -> void:
	## A rounded oblong, a row of pixels at a time: 0.92.0: no pixel drawn twice, so a see-through colour (the pulp, a shadow) lies even.
	for y in range(int(roundf(r.position.y)), int(roundf(r.end.y))):
		var yc := float(y) + 0.5; var dy := maxf(0.0, maxf(r.position.y + rad - yc, yc - (r.end.y - rad)))
		var inset := roundf(rad - sqrt(maxf(0.0, rad * rad - dy * dy))) if dy > 0.0 else 0.0
		R(r.position.x + inset, y, r.size.x - inset * 2.0, 1, c)

func paint() -> void:
	## 0.92.0: the Hollander beater from above. An oval tub of cast iron with a brass rim and a wall down its middle, so the pulp runs round
	## it like a race; over the far channel the iron roll turns in its bearings, its bars beating the pulp against a bedplate. The roll
	## lever stands in a brass slot at the right; the valve and the pipe to the vat at the foot.
	var pulp := P("ui_paper", 1 + mini(2, int(prog * 3.0))); var level := 1.0 if drained < 0.0 else clampf(1.0 - drained / 1.2, 0.0, 1.0)
	_oval(Rect2(TUB.position + Vector2(6, 8), TUB.size), 60, Color(P("shadow", 0), 0.3))                 # its shadow, as round as it is
	_oval(TUB.grow(2), 62, P("brass", 0)); _oval(TUB.grow(1), 61, P("brass", 2)); _oval(TUB, 60, P("brass", 3)); _oval(TUB.grow(-2), 58, P("brass", 4))
	_oval(TUB.grow(-3), 57, P("brass", 2)); _oval(TUB.grow(-4), 56, P("iron", 0)); _oval(TUB.grow(-5), 55, P("iron", 2)); _oval(TUB.grow(-7), 53, P("slate", 1))
	for k in 9: rivet(TUB.position.x + 44 + k * 22, TUB.position.y + 1, "brass"); rivet(TUB.position.x + 44 + k * 22, TUB.end.y - 3, "brass")
	if level > 0.0:
		_oval(TUB.grow(-7), 53, Color(pulp, level)); _oval(TUB.grow(-12), 48, Color(tone(pulp, 1), level * 0.6))
		for k in 8:                                                           # the stuff on the move: light streaks going round (0.92.0: fewer and broader)
			var sn := fposmod(float(k) / 8.0 + age * flow * 0.11, 1.0); var ln := -24.0 + (k * 19) % 48; var a := track(sn, ln); var b := track(sn + 0.03, ln); line(a, b, 2, Color(tone(pulp, 2), 0.8 * level))
		for c in clumps:                                                      # the rags, in smaller pieces every time round
			var sz := clampi(int(ceil((1.0 - prog) * 4.0 * float(c.f))), 0, 4)
			if sz >= 2:                                                       # too small to see is gone. 0.92.9: a shred lying along the flow, half sunk in the pulp
				var p := track(float(c.s), float(c.lane)).round(); var d := (track(float(c.s) + 0.01, float(c.lane)) - p).normalized(); var rc := snap((c.c as Color).lerp(pulp, 0.3))
				line(p, p + (d * float(sz + 2)).round(), 2, Color(rc, level)); R(p.x, p.y, 1, 1, Color(tone(rc, 1), level))
		for f in foam: R(float(f.p.x), float(f.p.y), 2, 2, Color(P("foam", 1), (1.0 - float(f.t) / 0.7) * level))
	else:
		blk(ROLL.position.x - 6, ROLL.position.y + 2, 46, ROLL.size.y - 4, "iron", 1)                       # the bedplate the roll works against, on the floor of the tub
		for k in 6: R(ROLL.position.x - 3 + k * 7, ROLL.position.y + 5, 2, ROLL.size.y - 10, P("iron", 3))
	# the wall down the middle
	_oval(MID.grow(1), 7, P("iron", 0)); _oval(MID, 6, P("iron", 3)); R(MID.position.x + 6, MID.position.y + 1, MID.size.x - 12, 2, P("iron", 4)); R(MID.position.x + 6, MID.end.y - 3, MID.size.x - 12, 2, P("iron", 2))
	# the roll: an iron drum with bars along it, in bearings on each side, on a shaft that runs out over the side to its belt wheel
	cylv(ROLL.get_center().x - 3, 12, 6, ROLL.end.y + 6 - 12.0, "steel", 3)
	for by in [TUB.position.y - 4.0, ROLL.end.y - 2.0]: blk(ROLL.get_center().x - 10, by, 20, 10, "iron", 2); rivet(ROLL.get_center().x - 7, by + 4, "iron"); rivet(ROLL.get_center().x + 5, by + 4, "iron")
	var dk := int(round(roll * 1.5))
	blk(ROLL.position.x, ROLL.position.y, ROLL.size.x, ROLL.size.y, "iron", 2 - mini(dk, 1))
	for k in 6:
		var bx := ROLL.position.x + 1.0 + fposmod(k * 5.5 + age * 60.0 * flow, ROLL.size.x - 3.0); R(bx, ROLL.position.y + 1, 2, ROLL.size.y - 2, P("steel", 4 - dk)); R(bx + 2, ROLL.position.y + 1, 1, ROLL.size.y - 2, P("iron", 1))
	R(ROLL.position.x + 1, ROLL.position.y + 1, 2, ROLL.size.y - 2, Color(P("shadow", 0), 0.4)); R(ROLL.end.x - 3, ROLL.position.y + 1, 2, ROLL.size.y - 2, Color(P("shadow", 0), 0.4))
	var wc := Vector2(ROLL.get_center().x, 24)                            # the belt wheel, and the belt going off to the mill shaft
	R(wc.x - 12, -8, 24, 26, P("leather", 1)); for k in 4: R(wc.x - 12, -8 + fposmod(k * 8.0 + age * 40.0 * flow, 26.0), 24, 1, P("leather", 3))
	blk(wc.x - 16, 14, 32, 20, "iron", 3); R(wc.x - 14, 22, 28, 1, P("iron", 1)); for k in 2: rivet(wc.x - 12 + k * 22, 17, "brass")
	# the roll lever: a brass plate with its slot, the green where it should be, and the handle
	plate(SLOT.position.x - 7, SLOT.position.y - 10, SLOT.size.x + 14, SLOT.size.y + 20, "brass", 3)
	R(SLOT.position.x, SLOT.position.y - 2, SLOT.size.x, SLOT.size.y + 4, P("ink", 0)); R(SLOT.position.x + 1, SLOT.position.y - 1, SLOT.size.x - 2, SLOT.size.y + 2, P("ink", 1))
	if step < 2:
		var w := want(); var gy := SLOT.position.y + (w - band) * SLOT.size.y; var gh := band * 2.0 * SLOT.size.y
		R(SLOT.position.x + 2, gy, SLOT.size.x - 4, gh, Color(P("leaf", 3), 0.85)); R(SLOT.position.x + 2, gy, SLOT.size.x - 4, 1, P("leaf", 5)); R(SLOT.position.x + 2, gy + gh - 1, SLOT.size.x - 4, 1, P("leaf", 2))
	for k in 7: R(SLOT.end.x + 2, SLOT.position.y + roundf(k * SLOT.size.y / 6.0), 5 if k % 3 == 0 else 3, 1, P("brass", 1))
	var kn := knob(); var ok := absf(roll - want()) <= band and step < 2
	blk(SLOT.position.x - 5, kn.y - 3, SLOT.size.x + 10, 6, "leaf" if ok else "steel", 3)
	spr("knob_%d" % (1 if on_lever and held else 0), kn.x - 10, kn.y - 10)
	if step < 2 and not (on_lever and held): cue_ring(kn, 12.0)
	bar_h(290, 226, 96, prog, P("ui_paper", 3), "")
	# the outlet at the end of the tub, its valve, and the pipe down to the vat
	cylv(VALVE.x - 4, TUB.end.y - 4, 8, VALVE.y - TUB.end.y + 4.0, "iron", 3); cylv(VALVE.x - 4, VALVE.y, 8, 60, "iron", 3)
	if drained >= 0.0 and level > 0.0: R(VALVE.x - 2, VALVE.y + 8, 4, 52, pulp)
	var va := (drained * 3.0) if drained >= 0.0 else 0.0
	ringm(VALVE.x, VALVE.y, 12, 4, "cloth_red", 3)
	for k in 4: var d := Vector2.RIGHT.rotated(va + k * PI / 2.0); barm(VALVE, VALVE + d * 9.0, 2, "cloth_red", 2)
	ballm(VALVE.x, VALVE.y, 3, "iron", 4)
	if step >= 2 and drained < 0.0: cue_ring(VALVE, 16.0)
	if drained >= 0.0:                                                        # the sheets made from this tubful, laid out one by one
		for n in batch:
			var t := clampf((drained - 0.8 - n * 0.14) / 0.3, 0.0, 1.0)
			if t <= 0.0: continue
			var x := lerpf(-70.0, 20.0 + n * 25.0, smoothstep(0.0, 1.0, t)); var y := 222.0 + n * 3.0; shadow_r(x + 2, y + 2, 64, 46); paperm(x, y, 64, 46, 3)

func prize(c: Vector2) -> Vector2: return show_paper(c, batch)
