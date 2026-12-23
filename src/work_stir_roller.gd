class_name WorkStirRoller
extends WorkGame
## The Roller Mill, seen from its end: two steel rolls turning in toward each other under a hopper. The paste is run through
## three times, the rolls set closer for each pass. Turn the handwheel until the gap dial is in the green, then pull the gate.

const L := Vector2(118, 134)                   # the fixed roll
const RR := 30.0
const HUB := Vector2(268, 134)                 # the handwheel
const ARM := 22.0
const DIAL := Vector2(330, 62)
const GATE := Vector2(52, 92)                  # the gate lever
const PASSES := ["Coarse", "Middle", "Fine"]
var gap := 1.0                  # how far apart the rolls stand, 0 to 1
var ang := -0.6
var on_wheel := false
var last_a := 0.0
var pass_n := 0
var wants := [0.7, 0.45, 0.2]
var band := 0.05
var running := -1.0             # a pass going through
var back := -1.0                # the tray going back up to the hopper
var pour := -1.0                # the last pass, into the jars
var gate_a := 0.0
var turn := 0.0
var dark := Color("3a2a6e")
var bit_col := Color("b8324a")

func begin() -> void:
	view = "side"; steps = ["Set the gap, then pull the gate", "Second pass, with a smaller gap", "Third pass, with an even smaller gap"]; hint = "Turn the handwheel until the gap dial is in the green."
	tool_note = "Grinds %d batches at a time." % batch if batch > 1 else "The rollers do the grinding."
	if opts.has("dark"): dark = opts.dark
	if opts.has("bit"): bit_col = opts.bit
	wants = [rng.randf_range(0.66, 0.8), rng.randf_range(0.4, 0.54), rng.randf_range(0.14, 0.26)]; band = 0.05 * ease

func handle() -> Vector2: return HUB + Vector2.RIGHT.rotated(ang) * ARM
func knob() -> Vector2: return GATE + Vector2.RIGHT.rotated(lerpf(-2.4669, -3.9858, gate_a)) * 25.0      # 0.92.0: one rigid lever swinging about its pivot (at rest where it always was)
func tol() -> float: return band * [1.0, 0.85, 0.7][mini(pass_n, 2)]
func busy() -> bool: return running >= 0.0 or back >= 0.0 or pour >= 0.0 or pass_n >= 3

func press(p: Vector2) -> void:
	if busy(): return
	if p.distance_to(handle()) < 16.0 or (p.distance_to(HUB) < ARM + 10.0 and p.distance_to(HUB) > 8.0): on_wheel = true; last_a = (p - HUB).angle(); Sfx.play("grab", 0.4)
	elif p.distance_to(knob()) < 20.0 or Rect2(GATE.x - 34, GATE.y - 30, 50, 70).has_point(p): _run()
func release(_p: Vector2) -> void: on_wheel = false
func _run() -> void:
	var q := near(gap, float(wants[pass_n]), tol(), tol() * 3.0); mark(String(PASSES[pass_n]) + " pass", q); running = 0.0; on_wheel = false
	word(q, "The right gap", "Close enough", "Too tight. It smears." if gap < float(wants[pass_n]) else "Too wide. Still gritty.", Vector2(148, 84)); Sfx.play("clack", 0.4)

func tick(dt: float) -> void:
	gate_a = move_toward(gate_a, 1.0 if running >= 0.0 else 0.0, dt * 7.0)
	turn += dt * (7.0 if running >= 0.0 else 1.6)
	if running >= 0.0:
		running += dt / 0.9
		if fmod(age, 0.2) < dt: Sfx.play("grind", 0.25)
		if running >= 1.0:
			running = -1.0; pass_n += 1
			if pass_n < 3: back = 0.0
			else: pour = 0.0; step = steps.size(); hint = "Three passes done. It goes into the jars."; stepped.emit()
	elif back >= 0.0:
		back += dt / 0.35
		if back >= 1.0: back = -1.0; Sfx.play("clack", 0.3); next_step("Now a smaller gap. Turn the wheel to the new green, then pull the gate.")
	elif pour >= 0.0:
		pour += dt / 0.7
		if pour >= 1.0 and ending < 0.0: Sfx.play("pour", 0.5); wrap_up(0.5)
	elif on_wheel and held and mouse.distance_to(HUB) > 7.0:
		var a := (mouse - HUB).angle(); var da := wrapf(a - last_a, -PI, PI); last_a = a; ang = a
		gap = clampf(gap - da / TAU * 0.32, 0.0, 1.0)                     # clockwise screws the roll in
		if fmod(absf(ang), 0.5) < absf(da): Sfx.play("grind", 0.15)

func _roll(c: Vector2, dir: float) -> void:
	roll_end(c, RR, turn * dir, "steel")

func paint() -> void:
	## 0.92.0: the roller mill, end on: two polished steel rolls between cheeks of blue-black enamel lined in brass, the hopper over the
	## nip, the tray under it, the screw that sets the moving roll with its red handwheel, the gap dial, the gate lever and the jars.
	var bench := float(H - 36); var gp := roundf(1.0 + gap * 7.0); var rc := Vector2(L.x + RR * 2.0 + gp, L.y)
	var fine := float(pass_n) + (running if running >= 0.0 else 0.0); var paste := bit_col.darkened(0.15).lerp(dark, clampf(0.25 + fine * 0.25, 0.0, 1.0)); var nip := L.x + RR + gp / 2.0
	shadow_e(154, bench - 1.0, 92, 4)
	blk(74, 96, 160, bench - 96.0, "cloth_navy", 2); R(78, 100, 152, 1, P("brass", 3)); R(78, bench - 14, 152, 1, P("brass", 2)); blk(66, bench - 10, 176, 10, "cloth_navy", 1)
	for k in 6: rivet(81 + k * 28, 104, "brass")
	plate(84, 176, 80, 14, "brass", 3, false); R(90, 180, 68, 1, P("brass", 1)); R(90, 184, 44, 1, P("brass", 1))
	var in_tray := 0.0 if pass_n == 0 and running < 0.0 else (running if running >= 0.0 else (1.0 - back if back >= 0.0 else (1.0 - pour if pour >= 0.0 else 0.0)))
	var ty := 204.0 - (smoothstep(0.0, 1.0, back) * 120.0 if back >= 0.0 else 0.0); var tx := nip - 30.0 + (sin(back * PI) * -70.0 if back >= 0.0 else 0.0) + (smoothstep(0.0, 0.5, pour) * 110.0 if pour >= 0.0 else 0.0)
	if running >= 0.0:                                                    # the film coming down out of the nip
		R(nip - gp / 2.0, L.y + 6, maxf(2.0, gp), ty - L.y - 6.0, paste); R(nip - gp / 2.0, L.y + 6, 1, ty - L.y - 6.0, tone(paste, 1))
		for k in maxi(0, 5 - pass_n * 2): R(nip - 1.0 + (k % 2), L.y + 10 + fposmod(age * 90.0 + k * 13.0, ty - L.y - 14.0), 2, 2, tone(bit_col, 2))
	var hop := 1.0 - running if running >= 0.0 else (0.0 if back >= 0.0 or pour >= 0.0 or pass_n >= 3 else 1.0)
	poly(PackedVector2Array([Vector2(nip - 44, 52), Vector2(nip + 44, 52), Vector2(nip + 9, 108), Vector2(nip - 9, 108)]), P("steel", 0)); poly(PackedVector2Array([Vector2(nip - 41, 54), Vector2(nip + 41, 54), Vector2(nip + 7, 106), Vector2(nip - 7, 106)]), P("steel", 1))
	poly(PackedVector2Array([Vector2(nip - 41, 54), Vector2(nip - 26, 54), Vector2(nip - 5, 106), Vector2(nip - 7, 106)]), P("steel", 2))
	if hop > 0.02:
		var hy := lerpf(104.0, 60.0, hop); var hw := lerpf(8.0, 37.0, (104.0 - hy) / 50.0); poly(PackedVector2Array([Vector2(nip - hw, hy), Vector2(nip + hw, hy), Vector2(nip + 7, 106), Vector2(nip - 7, 106)]), paste); R(nip - hw, hy, hw * 2.0, 1, tone(paste, 1))
		for k in maxi(0, 8 - pass_n * 3): var gy := hy + 4.0 + (k * 11) % int(maxf(4.0, 100.0 - hy)); R(nip - 5.0 + (k * 7) % 11, gy, 2, 2, tone(bit_col, 2))
	blk(nip - 46, 49, 92, 5, "brass", 3)
	_roll(L, 1.0); _roll(rc, -1.0)
	if running >= 0.0: R(nip - gp / 2.0, L.y - 8, maxf(2.0, gp), 14, paste)
	if pour < 0.5:
		blk(tx, ty, 60, 14, "iron", 2); R(tx + 2, ty + 2, 56, 3, P("slate", 0))
		if in_tray > 0.02: R(tx + 2, ty + 2 + roundf(3.0 * (1.0 - in_tray)), 56, 10.0 - roundf(3.0 * (1.0 - in_tray)), paste); R(tx + 2, ty + 2 + roundf(3.0 * (1.0 - in_tray)), 56, 1, tone(paste, 1))
	# the screw that sets the moving roll, and its handwheel
	cylh(rc.x + RR - 4.0, HUB.y - 3, HUB.x - rc.x - RR + 4.0, 6, "steel", 3)
	for k in 7: R(rc.x + RR + 2.0 + k * 5 + fposmod(ang * 3.0, 5.0), HUB.y - 2, 1, 4, P("steel", 1))
	handwheel(HUB, 26, ang)
	var h := handle(); grip_ball(h, 7, on_wheel and held)
	var set_ok: bool = pass_n < 3 and absf(gap - float(wants[mini(pass_n, 2)])) <= tol()
	if not busy() and not (on_wheel and held) and not set_ok: cue_ring(h, 10.0)
	for k in 5: var ad := Vector2.RIGHT.rotated(0.5 + k * 0.28); R(HUB.x + ad.x * 32.0, HUB.y + ad.y * 32.0, 2, 2, Color(P("ui_paper", 2), 0.4 + k * 0.12))      # which way is closer
	# the gap dial, and a pip for each pass
	dial(DIAL, 26, gap, float(wants[mini(pass_n, 2)]) - tol() if pass_n < 3 else 2.0, float(wants[mini(pass_n, 2)]) + tol() if pass_n < 3 else 2.0)
	for k in 3: ballm(DIAL.x - 14 + k * 14, DIAL.y + 38, 4, "leaf" if k < pass_n else ("gold" if k == pass_n else "stone"), 4 if k <= pass_n else 1)
	# the jars the finished ink goes into
	for n in batch:
		var jr := Rect2(288 + n * 26, 182, 23, bench - 182.0); var fill := clampf((pour - 0.3) / 0.7, 0.0, 1.0) if pour >= 0.0 else 0.0
		jar_glass(jr, fill, dark)
	# the gate lever on the side of the hopper: one rigid bar
	blk(GATE.x - 6, GATE.y - 8, 12, 30, "cloth_navy", 2); var kn := knob(); blk(GATE.x + 6, GATE.y - 2, nip - 44.0 - GATE.x - 6.0, 4, "steel", 2)
	lever_arm(GATE, kn, 7, 4, "steel", 3); ballm(GATE.x, GATE.y, 4, "brass", 3)
	spr("knob_%d" % (1 if running >= 0.0 else 0), kn.x - 10, kn.y - 10)
	if set_ok and not busy(): cue_ring(kn, 12.0); arrow(kn + Vector2(-14, 14), kn + Vector2(-14, 34))

func prize(c: Vector2) -> Vector2: return show_ink(c, dark, batch)
