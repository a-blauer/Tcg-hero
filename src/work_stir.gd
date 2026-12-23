class_name WorkStir
extends WorkGame
## The Ink Vat by hand, seen from above. Drop the pieces in the pot, run the paddle over each one to crush it, and stir in circles:
## the colour only comes out of what has been crushed. Stop when the shade is in the green. Stir too fast and it slops over.

const POT := Vector2(138, 144)
const LR := 62.0                # the liquid, middle to edge
var bits := []                  # {"p": where, "home": where on the tray, "in": in the pot, "hp": blows left, "cd": rest between blows, "a": angle in the pot, "r": distance from the middle}
var grab := -1
var shade := 0.0
var want := 0.65
var band := 0.045
var spill := 0.0
var paddle := POT + Vector2(20, 0)
var last_a := 0.0
var spin := 0.0                 # how the liquid is turning
var swirl := 0.0
var fast := 0.0
var drops := []
var stirring := false
var dark := Color("3a2a6e")
var bit_col := Color("b8324a")

func begin() -> void:
	view = "top"; steps = ["Drop the pieces in the pot", "Crush each piece with the paddle", "Stir until the color is right", "Bottle it"]; hint = "Drag each piece from the tray into the pot."
	var gel: bool = String(opts.get("kind", "berries")) == "gel"; dark = Color("1e5a5e") if gel else Color("3a2a6e"); bit_col = Color("6fd6c0") if gel else Color("b8324a")
	if opts.has("dark"): dark = opts.dark
	if opts.has("bit"): bit_col = opts.bit
	band = 0.045 * ease; want = rng.randf_range(0.55, 0.78)
	var n := 3 if gel else 4
	for i in n:
		var home := Vector2(288 + (i % 2) * 38, 62 + (i / 2) * 30); bits.append({"p": home, "home": home, "in": false, "hp": 2, "cd": 0.0, "a": 0.0, "r": 0.0})

func _in_pot() -> int:
	var n := 0
	for b in bits:
		if b["in"]: n += 1
	return n
func crushed() -> float:
	var n := 0.0
	for b in bits: n += (2.0 - float(b.hp)) / 2.0 if b["in"] else 0.0
	return n / float(bits.size())
func _button() -> Rect2: return Rect2(270, 206, 104, 26)

func press(p: Vector2) -> void:
	if step >= 2 and _button().has_point(p): _bottle(); return
	for i in bits.size():
		if not bits[i]["in"] and p.distance_to(bits[i].p) < 11.0: grab = i; Sfx.play("grab", 0.5); return
	if step >= 1 and p.distance_to(POT) < LR + 14.0: stirring = true; paddle = POT + (p - POT).limit_length(LR - 8.0); last_a = (paddle - POT).angle()
func release(p: Vector2) -> void:
	stirring = false
	if grab < 0: return
	var b: Dictionary = bits[grab]; grab = -1
	if p.distance_to(POT) < LR - 4.0:
		b["in"] = true; b.r = (p - POT).length(); b.a = (p - POT).angle(); Sfx.play("plop", 0.4); pop("Plop", p, PAPER)
		if _in_pot() == bits.size(): next_step("Hold in the pot and push the paddle over each piece.")
	else: b.p = b.home
func moved(p: Vector2, _rel: Vector2) -> void:
	if grab >= 0: bits[grab].p = p

func tick(dt: float) -> void:
	swirl += spin * dt; spin = lerpf(spin, 0.0, 1.0 - pow(0.35, dt))
	for d in drops.duplicate():
		d.t += dt; d.p += d.v * dt
		if d.t > 0.5: drops.erase(d)
	for b in bits:
		b.cd = maxf(0.0, float(b.cd) - dt)
		if b["in"]: b.a = float(b.a) + spin * 0.55 * dt; b.r = lerpf(float(b.r), 34.0, dt * 0.4); b.p = POT + Vector2.RIGHT.rotated(float(b.a)) * float(b.r)
	if not stirring or not held: fast = maxf(0.0, fast - dt); return
	paddle = POT + (mouse - POT).limit_length(LR - 8.0); var rad := (paddle - POT).length(); var a := (paddle - POT).angle(); var da := wrapf(a - last_a, -PI, PI); last_a = a
	if rad < 12.0: return
	var speed := absf(da) / maxf(dt, 0.001); spin = lerpf(spin, da / maxf(dt, 0.001), 1.0 - pow(0.02, dt))
	for b in bits:
		if b["in"] and int(b.hp) > 0 and float(b.cd) <= 0.0 and paddle.distance_to(b.p) < 10.0:
			b.hp = int(b.hp) - 1; b.cd = 0.3; Sfx.play("chop", 0.5); pop("Crushed" if int(b.hp) == 0 else "Crack", b.p, PAPER)
			if crushed() >= 1.0 and step == 1: next_step("Stir in circles until the color is in the green. Then bottle it.")
	shade = minf(1.1, shade + absf(da) / (TAU * 6.0) * (0.15 + 0.85 * crushed()))
	if absf(spin) * rad > 250.0 and crushed() >= 1.0:                      # stirring too hard slops it over the rim. Crossing the pot to crush a piece does not count: only the stirring
		fast += dt; spill = minf(1.0, spill + dt * 0.3)
		if rng.randf() < dt * 40.0: drops.append({"p": POT + Vector2.RIGHT.rotated(rng.randf() * TAU) * (LR + 4.0), "v": Vector2.RIGHT.rotated(rng.randf() * TAU) * 60.0, "t": 0.0})
		if fast > 0.25: fast = -0.8; pop("Too fast. It is spilling", POT + Vector2(0, -LR - 8.0), RED)
	elif fast > 0.0: fast = 0.0
	elif fast < 0.0: fast = minf(0.0, fast + dt)

func _bottle() -> void:
	var sh := near(shade, want, band, band * 2.5); mark("Color", sh); mark("Smooth", crushed()); mark("Nothing spilled", 1.0 - spill * 1.4)
	word(sh, "Perfect color", "Close to the right color", "Too dark" if shade > want else "Too pale", POT + Vector2(0, -20)); hint = "Bottled."; Sfx.play("pour", 0.5); wrap_up(0.9)

func paint() -> void:
	## 0.92.0: the stone mortar from above, on the bench: what is in it under its broad rim, the pestle in your hand, the tray of pigment
	## at the side, the colour's sight glass and the bottling button.
	spr("tray", 262, 38)
	var liquid := Color("9fb6c6").lerp(dark, clampf(shade, 0.0, 1.0)); var lr := LR - spill * 10.0
	shadow_e(POT.x + 4, POT.y + 6, LR + 14.0, LR + 12.0)
	discm(POT.x, POT.y, 63, "stone", 1)
	disc(POT.x, POT.y, lr, liquid); _ringc(POT.x, POT.y, lr, 4, tone(liquid, 1), 1, lr * 0.55); _ringc(POT.x, POT.y, lr - 1.0, 2, tone(liquid, -1), -1, -lr * 0.6)
	if lr > 40.0: spr("swirl_%d" % posmod(int(floor(swirl / (TAU / 12.0))), 4), POT.x - 62, POT.y - 62, Color(tone(liquid, 2), 0.7))      # the turning of it
	for b in bits:
		if not b["in"]: continue
		spr("bit_%d" % (2 - int(b.hp)), b.p.x - 9, b.p.y - 9, bit_col if int(b.hp) > 0 else Color(tone(bit_col, -1), 0.85))
	for d in drops: R(float(d.p.x), float(d.p.y), 2, 2, liquid)
	spr("pot", POT.x - 82, POT.y - 78)
	if step >= 1:                                                                                         # the pestle: its head in the pot, its handle out over the rim towards your hand
		var tip := paddle if stirring else POT + Vector2(26, 18); spr("paddle", tip.x - 9, tip.y - 9)
	for i in bits.size():
		var b: Dictionary = bits[i]
		if b["in"]: continue
		if i == grab: shadow_e(b.p.x + 2, b.p.y + 5, 6, 3)
		spr("bit_0", b.p.x - 9, b.p.y - (11 if i == grab else 9), bit_col)
	if step == 0 and grab < 0: arrow(Vector2(270, 96), Vector2(212, 128))
	shade_gauge(270, 152, 104, shade, want, band, Color("9fb6c6"), dark)
	var br := _button(); var ready := step >= 2
	blk(br.position.x, br.position.y, br.size.x, br.size.y, "brass" if ready else "stone", 3 if ready else 1, true)
	spr("bottle", br.position.x + 6, br.position.y - 2, Color.WHITE if ready else Color(1, 1, 1, 0.45))
	plain("Bottle it", br.position.x + 20, br.position.y + 18, P("ink", 0) if ready else P("stone", 0), int(br.size.x) - 24)
	if ready and ending < 0.0 and absf(shade - want) <= band: cue_ring(br.get_center(), 30.0)      # bottle it now: the colour is in the green

func prize(c: Vector2) -> Vector2: return show_ink(c, dark, batch)
