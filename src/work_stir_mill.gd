class_name WorkStirMill
extends WorkGame
## The Ink Mill with better tools: a cranked muller, seen from the side. Pigment falls from the hopper as the crank turns and is
## ground between the stones, and none of it can slop out. Turn the crank until the shade in the sight glass is in the green,
## then open the tap and the ink runs into the jar.

const HUB := Vector2(132, 150)  # the crank's axle, on the face of the mill
const ARM := 34.0
const TAP := Vector2(226, 168)  # the tap on the spout
const PIECES := 4
var ang := -0.9                 # where the crank handle stands
var on_crank := false
var last_a := 0.0
var turns := 0.0
var shade := 0.0
var want := 0.65
var band := 0.07
var fed := 0                    # pieces that have dropped from the hopper into the stones
var drop := -1.0                # a piece on its way down, 0 to 1
var jar := 0.0                  # how full the jar is
var open := false
var dark := Color("3a2a6e")
var bit_col := Color("b8324a")

func begin() -> void:
	view = "side"; steps = ["Turn the crank until the color is in the green", "Open the tap to bottle it"]; hint = "Grab the crank handle and turn it."
	tool_note = "Feeds itself and can't spill."
	var gel: bool = String(opts.get("kind", "berries")) == "gel"; dark = Color("1e5a5e") if gel else Color("3a2a6e"); bit_col = Color("6fd6c0") if gel else Color("b8324a")
	if opts.has("dark"): dark = opts.dark
	if opts.has("bit"): bit_col = opts.bit
	want = rng.randf_range(0.55, 0.78)

func handle() -> Vector2: return HUB + Vector2.RIGHT.rotated(ang) * ARM
func tap_rect() -> Rect2: return Rect2(TAP.x - 14, TAP.y - 24, 28, 30)

func press(p: Vector2) -> void:
	if open: return
	if tap_rect().has_point(p):
		if shade > 0.05: _bottle()
		else: pop("Nothing has been ground yet", TAP + Vector2(0, -26), GOLD)
	elif p.distance_to(handle()) < 16.0: on_crank = true; last_a = (p - HUB).angle(); Sfx.play("grab", 0.4)
func release(_p: Vector2) -> void: on_crank = false

func tick(dt: float) -> void:
	if drop >= 0.0:
		drop += dt * 3.2
		if drop >= 1.0: drop = -1.0; fed += 1; Sfx.play("chop", 0.5); pop("Crack", HUB + Vector2(0, -46), PAPER)
	if open:
		jar = minf(1.0, jar + dt * 1.5)
		if jar >= 1.0 and ending < 0.0: hint = "Bottled."; wrap_up(0.7)
		return
	if not (on_crank and held) or mouse.distance_to(HUB) < 10.0: return
	var a := (mouse - HUB).angle(); var da := wrapf(a - last_a, -PI, PI); last_a = a; ang = a
	turns += absf(da) / TAU; shade = minf(1.1, shade + absf(da) / (TAU * 5.0))
	if fed < PIECES and drop < 0.0 and turns > float(fed) * 0.7: drop = 0.0                         # the hopper lets the next piece through
	if fmod(turns, 0.25) < absf(da) / TAU: Sfx.play("grind", 0.25)
	if step == 0 and shade >= want - band: next_step("The color is right. Open the tap on the spout.")

func _bottle() -> void:
	var sh := near(shade, want, band, band * 2.5); mark("Color", sh); given("Smooth"); open = true; on_crank = false
	word(sh, "Perfect color", "Close to the right color", "Too dark" if shade > want else "Too pale", TAP + Vector2(0, -30)); Sfx.play("pour", 0.5)
	if step == 0: step = 1; stepped.emit()

func paint() -> void:
	## 0.92.0: the stone ink mill: a cast-iron drum on two feet bolted to the bench, the grinding stones behind its spoked crank wheel, an oak
	## hopper on top letting the pigment through, a brass porthole on what is being ground, the spout with its tap, and the jar.
	var bench := float(H - 36); var liquid := Color("9fb6c6").lerp(dark, clampf(shade, 0.0, 1.0))
	shadow_e(134, bench - 1.0, 70, 4)
	for fx in [84.0, 168.0]: blk(fx, bench - 12, 16, 12, "iron", 2)
	blk(72, 104, 124, bench - 12 - 104, "iron", 3); R(74, 108, 120, 1, P("iron", 4)); R(74, bench - 18, 120, 3, P("iron", 1))
	for k in 5: rivet(79 + k * 27, 111, "iron"); rivet(79 + k * 27, bench - 21, "iron")
	blk(68, bench - 16, 132, 5, "iron", 2)                                                              # the flange it is bolted down by
	discm(HUB.x, HUB.y, 47, "iron", 1); ringm(HUB.x, HUB.y, 47, 3, "iron", 2)                          # the grinding chamber, behind the wheel
	gearm(Vector2(183, 124), 7, 8, -ang * 3.0, "brass", 3)                                              # a pinion, turning three times to the crank's once
	blk(170, 184, 22, 22, "iron", 2); ringm(181, 195, 9, 3, "brass", 3); disc(181, 195, 6, liquid); R(178, 192, 2, 2, tone(liquid, 2))      # a porthole on what is in the stones
	plate(78, 190, 30, 12, "brass", 3, false); R(82, 194, 22, 1, P("brass", 1)); R(82, 197, 15, 1, P("brass", 1))      # the maker's plate
	# the hopper, and what is still in it
	poly(PackedVector2Array([Vector2(88, 60), Vector2(180, 60), Vector2(160, 104), Vector2(108, 104)]), P("wood", 0))
	poly(PackedVector2Array([Vector2(90, 62), Vector2(178, 62), Vector2(159, 102), Vector2(109, 102)]), P("wood", 3))
	poly(PackedVector2Array([Vector2(90, 62), Vector2(118, 62), Vector2(121, 102), Vector2(109, 102)]), P("wood", 4))
	blk(86, 57, 96, 6, "wood", 3)
	for k in 3: line(Vector2(104 + k * 30, 64), Vector2(116 + k * 16, 102), 1, P("wood", 1))
	blk(106, 95, 56, 4, "iron", 3)
	for i in range(fed + (1 if drop >= 0.0 else 0), PIECES): spr("bit_0", 100 + (i % 2) * 34 + (i / 2) * 9, 60 + (i / 2) * 15, bit_col)
	if drop >= 0.0: spr("bit_0", 125, 80 + drop * 34.0, bit_col)
	# the crank wheel, and its handle
	wheelm(HUB, 42, 6, 4, ang, "iron", 3, 7.0, "brass")
	var h := handle(); barm(HUB, h, 3, "brass", 3)
	shadow_e(h.x + 1, h.y + 4, 6, 3); ballm(h.x, h.y, 7, "wood", 4 if on_crank and held else 3)
	if not on_crank and not open and step == 0: cue_ring(h, 11.0)
	# the spout, the tap on it, and the jar under it
	cylh(196, 172, 36, 9, "iron", 3); cylv(227, 180, 8, 8, "iron", 3); cylv(226, 186, 10, 2, "brass", 3)
	var lever := Vector2(0, -18) if not open else Vector2(15, -9); barm(TAP, TAP + lever, 2, "brass", 3); ballm(TAP.x + lever.x, TAP.y + lever.y, 4, "cloth_red", 3)
	ballm(TAP.x, TAP.y, 3, "brass", 3)
	var jr := Rect2(214, 194, 34, bench - 194.0)
	R(jr.position.x, jr.position.y, jr.size.x, jr.size.y, Color(P("slate", 0), 0.55))
	if jar > 0.0:
		var hh := roundf((jr.size.y - 3.0) * jar); R(jr.position.x + 2, jr.end.y - 1.0 - hh, jr.size.x - 4, hh, liquid); R(jr.position.x + 2, jr.end.y - 1.0 - hh, jr.size.x - 4, 1, tone(liquid, 2))
		if jar < 1.0: R(230, 188, 2, jr.end.y - 188.0 - hh, liquid)
	glass_v(jr.position.x, jr.position.y, jr.size.x, jr.size.y); paperm(jr.position.x + 10, jr.position.y + 12, 16, 10, 3); R(jr.position.x + 13, jr.position.y + 16, 10, 1, P("ink", 2))
	if step >= 1 and not open: cue_ring(TAP + Vector2(0, -9), 13.0)
	shade_gauge(270, 74, 104, shade, want, band, Color("9fb6c6"), dark)
	for k in PIECES: ballm(282 + k * 14, 118, 4, "stone" if k >= fed else "leaf", 1 if k >= fed else 4)      # a pip for each piece ground

func prize(c: Vector2) -> Vector2: return show_ink(c, dark, batch)
