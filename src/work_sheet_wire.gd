class_name WorkSheetWire
extends WorkGame
## The Wire Machine. Pulp runs out of the flow box on to an endless wire, drains, goes through the press rolls and over a
## steam-heated drum, and comes off the far end as one unbroken length of paper. Two things are left to the hand: setting
## the slice so the sheet has the right weight, and chopping the paper off each time its edge reaches the mark.

const BOX := Rect2(0, 96, 44, 84)              # the flow box
const SLOT := Rect2(15, 112, 12, 50)           # the slice lever's travel on its face
const DRUM := Vector2(196, 142)
const DR := 34.0
const DIAL := Vector2(96, 90)
const WY := 166.0                              # the top of the wire, and of the table
const KNIFE := 292.0                           # where the knife comes down on the table
const SHEET := 70.0                            # a sheet's length: the mark is this far past the knife
const SPEED := 92.0
const AT_TABLE := 261.5                        # how far along the machine the table starts, and the knife is
const AT_KNIFE := 315.5
var flow := 0.0                 # how far the slice is open, 0 to 1
var want := 0.6
var band := 0.08
var on_lever := false
var locked := false
var run := 0.0                  # how far the paper's edge has come through the machine
var cut := 0                    # sheets cut
var sum := 0.0
var chop := 0.0                 # the knife on its way down and up
var gone := []                  # cut sheets on their way to the rack
var drips := []
var puffs := []

func begin() -> void:
	view = "side"; steps = ["Set the flow so the thickness is in the green", "Cut each sheet at the gold mark"]; hint = "Drag the flow lever until the thickness is in the green."
	tool_note = "Makes paper in one strip, %d sheets at a time." % batch
	want = rng.randf_range(0.45, 0.75); band = 0.08 * ease
	if last_piece.has("flow"):                                    # 0.95.0: the flow lever stays where it was, the stuff in the chest drifts a little, and the strip keeps coming
		flow = float(last_piece.flow); want = clampf(float(last_piece.want) + rng.randf_range(-0.05, 0.05), 0.4, 0.8); run = float(last_piece.get("run", 0.0))
		if absf(flow - want) <= band: locked = true; step = 1; hint = "The thickness is still right. Cut each sheet at the gold mark."
		else: hint = "The thickness has drifted. Move the flow lever into the green."
func leave(c: Dictionary) -> void: c["flow"] = flow; c["want"] = want; c["run"] = run

func knob() -> Vector2: return Vector2(SLOT.get_center().x, SLOT.end.y - flow * SLOT.size.y)
func edge_x() -> float: return 238.0 + (run - AT_TABLE)       # where the paper's edge is on the table, once it is that far
func way(d: float) -> Vector2:
	## A place on the paper's way through the machine: along the wire, up through the press, over the drum, down on to the table.
	if d < 92.0: return Vector2(46.0 + d, WY)
	d -= 92.0
	if d < 22.0: return Vector2(138, WY).lerp(Vector2(152, 149), d / 22.0)
	d -= 22.0
	if d < 12.2: return Vector2(152, 149).lerp(Vector2(161, 142), d / 12.2)
	d -= 12.2
	if d < 110.0: return DRUM + Vector2.LEFT.rotated(d / (DR + 1.0)) * (DR + 1.0)
	d -= 110.0
	if d < 25.3: return Vector2(231, 142).lerp(Vector2(238, WY), d / 25.3)
	return Vector2(238.0 + d - 25.3, WY)

func press(p: Vector2) -> void:
	if not locked:
		if p.distance_to(knob()) < 18.0 or SLOT.grow(12).has_point(p): on_lever = true; Sfx.play("grab", 0.4); _drag(p)
		return
	if cut >= batch or chop > 0.0 or not Rect2(214, 60, 182, 236).has_point(p): return
	chop = 0.001; Sfx.play("snip", 0.6); thump(2.0)
	if run < AT_KNIFE + 8.0: pop("There is nothing under the knife yet", Vector2(KNIFE, 92), GOLD); return
	var err := edge_x() - (KNIFE + SHEET); _cut(near(err, 0.0, 3.6 * ease, 15.0), err)
func _cut(q: float, err: float) -> void:
	sum += q; cut += 1; offcuts(Vector2(KNIFE, WY - 4.0), 4); gone.append({"x": KNIFE, "w": edge_x() - KNIFE, "t": 0.0}); run = AT_KNIFE
	word(q, "On the mark", "Near the mark", "Cut too short" if err < 0.0 else "Cut too long", Vector2(KNIFE + 34.0, 140))
	if cut >= batch: mark("Thickness", near(flow, want, band, band * 3.0)); mark("Cutting", sum / float(batch)); hint = "Done. %d sheets cut and stacked." % batch; wrap_up(0.4)
func release(_p: Vector2) -> void:
	if not on_lever: return
	on_lever = false
	if absf(flow - want) <= band: locked = true; Sfx.play("clack", 0.5); pop("Thickness set", DIAL + Vector2(0, -30), GREEN); next_step("Click to cut each time the edge reaches the gold mark.")
	else: say("Too %s. Move the lever until the needle is in the green." % ("heavy" if flow > want else "thin"))
func moved(p: Vector2, _rel: Vector2) -> void:
	if on_lever and held: _drag(p)
func _drag(p: Vector2) -> void: flow = clampf((SLOT.end.y - p.y) / SLOT.size.y, 0.0, 1.0)

func tick(dt: float) -> void:
	if chop > 0.0:
		chop += dt * 5.0
		if chop >= 1.0: chop = 0.0
	for s in gone.duplicate():
		s.t += dt * 2.2
		if float(s.t) >= 1.0: gone.erase(s)
	for d in drips.duplicate():
		d.y += 120.0 * dt
		if d.y > 204.0: drips.erase(d)
	for pf in puffs.duplicate():
		pf.t += dt; pf.p += Vector2(4.0, -16.0) * dt
		if pf.t > 1.2: puffs.erase(pf)
	if flow > 0.02 and rng.randf() < dt * 30.0 * flow: drips.append({"x": rng.randf_range(64.0, 128.0), "y": 186.0})
	if locked and cut < batch:
		run += SPEED * dt
		if run > 170.0 and rng.randf() < dt * 5.0: puffs.append({"p": DRUM + Vector2(rng.randf_range(-14.0, 14.0), -DR - 2.0), "t": 0.0})
		if fmod(age, 0.4) < dt: Sfx.play("water", 0.15)
		if edge_x() > KNIFE + SHEET + 34.0: chop = 0.001; Sfx.play("snip", 0.6); _cut(0.0, 34.0)      # it has run right off the end of the table: the knife is tripped for you

func paint() -> void:
	## 0.92.0: the wire machine, in steel with brass fittings. The flow box pours pulp on to the moving wire; the web goes through two press
	## rolls, round the copper drying drum, and out along the cutting table to the gold mark, where the knife comes down. A weight dial in
	## brass on a pipe over the wire; the cut sheets go up on the rack.
	var bench := float(H - 36); var wet := Color("b3b09c"); var going := 1.0 if cut < batch else 0.0
	# the belt that drives it all, down from the shaft overhead
	for bx in [188.0, 201.0]: R(bx, -10, 4, 152, P("leather", 0)); R(bx + 1, -10, 2, 152, P("leather", 2))
	for k in 6: R(189, -10 + fposmod(k * 26.0 + age * 70.0 * going, 150.0), 2, 3, P("leather", 4)); R(202, 140 - fposmod(k * 26.0 + age * 70.0 * going, 150.0), 2, 3, P("leather", 4))
	# the wall rack the cut sheets are stacked on, and a pip for each sheet to make
	blk(298, 98, 90, 5, "wood", 3); poly(PackedVector2Array([Vector2(304, 103), Vector2(312, 103), Vector2(304, 114)]), P("wood", 2)); poly(PackedVector2Array([Vector2(374, 103), Vector2(382, 103), Vector2(382, 114)]), P("wood", 2))
	for n in cut - gone.size(): paperm(306, 94.0 - n * 4.0, SHEET + 2.0, 4, 3)
	for n2 in batch: var pc := Vector2(343.0 - (batch - 1) * 6.0 + n2 * 12.0, 108.0); ballm(pc.x, pc.y, 3, "leaf" if n2 < cut else "stone", 4 if n2 < cut else 1)
	# the weight dial, on a brass pipe up from the wire
	cylv(DIAL.x - 2, DIAL.y + 20, 5, WY - DIAL.y - 26.0, "brass", 3)
	ringm(DIAL.x, DIAL.y, 26, 6, "brass", 3); disc(DIAL.x, DIAL.y, 20, P("ui_paper", 3)); _ringc(DIAL.x, DIAL.y, 20, 3, P("ui_paper", 2), 1, 6.0)
	for k in 41:                                                              # the scale round the face: green where the needle should stand
		var v := float(k) / 40.0; var d := Vector2.RIGHT.rotated(lerpf(0.75 * PI, 2.25 * PI, v)); var ing: bool = absf(v - want) <= band
		if ing: R(DIAL.x + d.x * 15.0 - 1.0, DIAL.y + d.y * 15.0 - 1.0, 3, 3, P("leaf", 3))
		elif k % 5 == 0: R(DIAL.x + d.x * 17.0, DIAL.y + d.y * 17.0, 1, 1, P("ink", 2))
	var nd := Vector2.RIGHT.rotated(lerpf(0.75 * PI, 2.25 * PI, flow)); var nok := absf(flow - want) <= band
	line(DIAL - nd * 4.0, DIAL + nd * 15.0, 2, P("leaf", 2) if nok else P("cloth_red", 2)); ballm(DIAL.x, DIAL.y, 2.5, "brass", 3)
	# the wire's frame: steel, with a tray under the wire to catch the water
	blk(46, 180, 100, 7, "steel", 3); for lx in [50.0, 132.0]: blk(lx, 187, 9, bench - 187.0, "steel", 2)
	blk(59, 215, 73, 5, "steel", 2); blk(62, 203, 68, 12, "copper", 2); R(64, 205, 64, 3, P("water", 5)); R(64, 205, 64, 1, P("water", 7))
	for d2 in drips: drip(float(d2.x), float(d2.y), P("ice", 3))
	# the wire: an endless band of brass mesh over a roll at each end, small rolls under it
	var mesh := fposmod(age * SPEED * going, 6.0)
	R(54, WY + 1, 82, 2, P("brass", 1)); R(54, 186, 82, 1, P("brass", 1))
	for k in 14: R(54 + k * 6 + mesh, WY + 1, 2, 2, P("brass", 4)); R(132 - k * 6 - mesh, 186, 2, 1, P("brass", 3))
	for rx in [56.0, 134.0]: discm(rx, 177, 10, "steel", 3); ballm(rx, 177, 3, "steel", 4); R(rx + roundf(cos(age * 8.0 * going) * 6.0), 177 + roundf(sin(age * 8.0 * going) * 6.0), 2, 2, P("steel", 1))
	for rx2 in [76.0, 95.0, 114.0]: discm(rx2, 173, 4, "steel", 3)
	var th := 2.0 + roundf(flow * 5.0)
	if flow > 0.02: var wl := 92.0 if not locked else clampf(run, 0.0, 92.0); R(46, WY + 1.0 - th, wl, th, wet); R(46, WY + 1.0 - th, wl, 1, tone(wet, 1))
	# the press: two rolls, one on the other, in a steel housing
	blk(143, 118, 18, bench - 118.0, "steel", 2); R(146, 122, 1, bench - 126.0, P("steel", 4)); rivet(151, 123, "brass")
	for ry in [138.0, 160.0]: discm(152, ry, 11, "steel", 4); ballm(152, ry, 3, "steel", 3); R(152 + roundf(cos(age * 7.0 * going) * 7.0), ry + roundf(sin(age * 7.0 * going) * 7.0), 2, 2, P("steel", 1))
	# the drying drum: copper, steam inside, on its stand
	spr("drum_stand", 0, 0)                                                   # 0.92.9: drawn: a cast A-frame on a foot
	discm(DRUM.x, DRUM.y, DR, "copper", 2); ringm(DRUM.x, DRUM.y, DR - 6.0, 2, "copper", 1)
	for k in 10: var dd := Vector2.RIGHT.rotated(age * 2.4 * going + k * TAU / 10.0); rivet(DRUM.x + dd.x * (DR - 11.0), DRUM.y + dd.y * (DR - 11.0), "copper")
	ballm(DRUM.x, DRUM.y, 7, "brass", 3)
	if locked:
		var d0 := 92.0
		while d0 < minf(run, AT_TABLE + 2.0):
			var p := way(d0); var dry := clampf((d0 - 126.0) / 100.0, 0.0, 1.0); R(p.x - 1, p.y - 1, 3, 3, wet.lerp(PAPER, dry)); R(p.x - 1, p.y - 1, 3, 1, tone(wet.lerp(PAPER, dry), 1)); d0 += 2.0
	for pf in puffs: var pa := 0.6 * (1.0 - float(pf.t) / 1.2); disc(float(pf.p.x), float(pf.p.y), 3.0 + float(pf.t) * 3.0, Color(P("foam", 1), pa))
	# the cutting table, the gold mark a sheet's length past the knife, and the paper running out along it
	blk(236, WY + 2, 162, 9, "wood", 3); for lx2 in [242.0, 380.0]: blk(lx2, WY + 11, 9, bench - WY - 11.0, "wood", 2)
	blk(251, 206, 129, 5, "wood", 2)
	var mx := KNIFE + SHEET; R(mx - 1, WY + 2, 3, 9, P("gold", 0)); R(mx, WY + 2, 1, 9, P("gold", 4)); poly(PackedVector2Array([Vector2(mx - 6, WY + 20), Vector2(mx + 7, WY + 20), Vector2(mx + 0.5, WY + 12)]), P("gold", 4)); R(mx - 6, WY + 20, 13, 1, P("gold", 1))
	if locked and run > AT_TABLE:
		var ex := minf(edge_x(), 402.0); R(238, WY - 1, ex - 238.0, 3, P("ui_paper", 3)); R(238, WY - 1, ex - 238.0, 1, P("ui_paper", 4)); R(238, WY + 1, ex - 238.0, 1, P("ui_paper", 1))
		if cut < batch and run > AT_KNIFE: R(ex - 1, WY - 4, 2, 7, P("ink", 1) if absf(ex - mx) > 3.6 * ease else P("leaf", 4))
	for s2 in gone:                                                           # a cut sheet, lifted off to the rack
		var t := smoothstep(0.0, 1.0, float(s2.t)); var a := Vector2(float(s2.x), WY - 1.0); var b := Vector2(306, 94.0 - (cut - 1) * 4.0); var q := a.lerp(b, t) + Vector2(0, -sin(t * PI) * 10.0); paperm(q.x, q.y, lerpf(float(s2.w), SHEET + 2.0, t), 4, 3)
	# the knife: a heavy blade in a steel frame over the table, brought down by a click
	var ky := 126.0 + 30.0 * sin(clampf(chop, 0.0, 1.0) * PI)
	spr("web_knife_frame", 0, 0); cylv(KNIFE - 1, 106, 4, ky - 122.0, "steel", 4)      # 0.92.9: drawn: its stand, and the carriage that rides down it
	spr("web_knife", KNIFE - 10, ky - 17.0)
	if locked and cut < batch and run > AT_KNIFE and absf(edge_x() - mx) <= 3.6 * ease: cue_ring(Vector2(KNIFE + 1, ky - 6.0), 12.0)
	# the flow box on its stand, the pulp in it, and the slice lever on its face
	blk(4, BOX.end.y, 36, bench - BOX.end.y, "steel", 2); R(8, BOX.end.y + 6, 28, bench - BOX.end.y - 12.0, Color(P("shadow", 0), 0.3))
	blk(BOX.position.x, BOX.position.y, BOX.size.x, BOX.size.y, "steel", 3); R(BOX.position.x + 3, BOX.position.y + 3, BOX.size.x - 6, 6, P("ui_paper", 2)); R(BOX.position.x + 3, BOX.position.y + 3, BOX.size.x - 6, 1, P("ui_paper", 4))
	for by in [BOX.position.y + 11.0, BOX.end.y - 9.0]: blk(BOX.position.x - 1, by, BOX.size.x + 2, 4, "brass", 3)
	blk(BOX.end.x, WY - 8, 6, 4, "brass", 2)                                                               # the slice lip
	if flow > 0.02: R(BOX.end.x, WY + 1.0 - th, 6, th, P("ui_paper", 2))
	R(SLOT.position.x, SLOT.position.y - 2, SLOT.size.x, SLOT.size.y + 4, P("ink", 0)); R(SLOT.position.x + 1, SLOT.position.y - 1, SLOT.size.x - 2, SLOT.size.y + 2, P("ink", 1))
	var kn := knob(); var lok := absf(flow - want) <= band
	blk(SLOT.position.x - 4, kn.y - 3, SLOT.size.x + 8, 6, "leaf" if lok else "steel", 3)
	spr("knob_%d" % (1 if (on_lever and held) or locked else 0), kn.x - 10, kn.y - 10)
	if not locked and not (on_lever and held): cue_ring(kn, 12.0)

func prize(c: Vector2) -> Vector2: return show_paper(c, batch)
