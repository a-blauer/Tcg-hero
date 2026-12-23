class_name WorkSmelt
extends WorkGame
## Smelting by hand. First, seen from the side, the furnace is pumped up to heat with the bellows: a full stroke, the handle
## dragged all the way down, blasts air into the coals and the heat jumps; a short stroke does little. The heat bleeds away
## between strokes, so the work is a steady rhythm that keeps the needle in the green while the ore melts.
## Then the crucible comes out and is seen from above: the dark slag floats on the metal and is pushed off over the lip with
## the skimmer. Slow, deliberate sweeps; a fast one splashes metal out of the pot and breaks the slag into bits.
## 0.88.0: replaces the held bellows arm (a needle to balance) and the pour to a line.

# ---------------------------------------------------------------- the furnace, from the side
const FLOOR := 226.0                      # where the hearth floor starts
const HINGE := Vector2(118, 202)          # where the top board of the bellows is hinged, by the nozzle
const BOARD := 112.0                      # how long the top board is
const OPEN_A := 0.56                      # its angle open and shut, in radians
const SHUT_A := 0.06
const POST := 26.0                        # the handle stands this far off the board
const FUR := Rect2(136, 66, 108, 160)     # the furnace
const MOUTH := Rect2(154, 122, 72, 72)    # its open front, where the fire and the crucible are
const DIAL := Vector2(306, 88)            # the heat dial
const DIAL_R := 30.0
const GRACE := 1.2                        # 0.92.10: the needle may still sag under the band this long after it first gets there (the last stroke's heat is on its way)
const LO := 0.58                          # the working heat
const HI := 0.82
const KICK := 0.12                        # what one full stroke adds to the heat
const FULL := 0.78                        # a stroke this long or longer is a full one
# ---------------------------------------------------------------- the crucible, from above
const C := Vector2(172, 130)              # its middle
const RI := 70.0                          # the metal inside
const RO := 80.0                          # the outside of its wall
const LIP := 2.36                         # which way the lip faces (down and to the left), in radians
var RS := 10.0                          # the skimmer's blade
const FAST := 170.0                       # faster than this through the metal and it splashes
const BREAK := 200.0                      # a clump hit this hard breaks in two
const POT := Vector2(84, 218)             # the slag pot, a little way off the lip

var heat := 0.14
var surge := 0.0                # heat from the last stroke still on its way into the needle
var flare := 0.0                # how hard the coals are flaring from the last stroke, 1 falling to 0
var stop_flash := 0.0           # the bottom stop lights up when a stroke reaches it
var pump := 0.0                 # how far down the handle is, 0 (open, full of air) to 1 (shut)
var grabbing := false
var grab_y := 0.0               # where the hand was when the handle was at grab_p
var grab_p := 0.0
var grab_span := 1.0            # how far the hand moves for the handle's whole travel
var phase := "up"               # the stroke: "up" refilling, "down" pushing, "spent" pushed to the bottom
var s_from := 0.0               # where this stroke started
var s_deep := 0.0               # how far down it has gone
var strokes := 0                # full strokes so far
var shorts := 0                 # short ones
var melt := 0.0                 # how much of the ore has melted, 0 to 1
var good := 0.0                 # seconds in the band since it was first reached
var bad := 0.0                  # seconds out of it since then
var since := 0.0                # 0.92.10: seconds since it first came up to heat: a dip just under the band in the first moment is not held against you
var burnt := 0.0                # seconds far too hot
var reached := false
var lift_t := -1.0              # counts down while the crucible is lifted out
var sparks := []                # [pos, vel, age, life, size]
var smoke := []                 # a puff of smoke out of the chimney on each stroke: [pos, age, size]
var puffs := []                 # air out of the nozzle: [pos, age]
var lo := LO
var hi := HI

var clumps := []                # the slag: {p, v, r, k, out (-1 while floating, else how long since it went over the lip), from}
var slag_n := 0                 # how many clumps there were, counting the bits of broken ones
var slag_out := 0               # how many are in the pot
var spill := 0.0                # metal splashed out, 0 to 1 and over
var blade := Vector2(-99, -99)  # where the skimmer is
var lowered := false            # in the metal, pushing
var pace := 0.0                 # how fast it is moving, pixels a second
var fast_t := 0.0
var ripples := []               # [pos, age, size]
var drops := []                 # splashed metal in the air: [pos, vel, age]
var splats := []                # and where it landed on the floor: [pos, age]
var casting := -1.0             # how long the pour into the moulds has been going
var moulds := 3
var gap := 0.4                  # half the width of the lip, in radians

func begin() -> void:
	RS = [10.0, 13.0, 16.0][clampi(tier, 1, 3) - 1]; view = "side"; steps = ["Pump the fire up to heat", "Hold the heat while the ore melts", "Skim the slag off the metal"]
	hint = "Drag the bellows handle all the way down, then let it rise."
	tool_note = "A hotter fire and a wider skimmer: %d batches at a time." % batch if batch > 1 else ""
	lo = LO - 0.1 * (ease - 1.0); hi = HI + 0.1 * (ease - 1.0); gap = 0.4 * ease; moulds = clampi(2 + batch, 3, 5)
	if last_piece.has("heat"):                                    # 0.95.0: straight on from the last melt: the fire is still hot, and fresh ore goes in
		heat = clampf(float(last_piece.heat) - 0.05, 0.14, 1.0); hint = "The fire is still hot. Keep pumping at the same pace."
func leave(c: Dictionary) -> void: c["heat"] = heat

# ---------------------------------------------------------------- what is being smelted
func _metal() -> String: return String(opts.get("metal", "ingot"))
func _ore_col() -> Color: return {"mithril": P("mithril", 3), "adamant": P("leaf_dark", 3)}.get(_metal(), P("rust", 2))      # 0.92.0: adamant is dark green (HELPER_RULES "Material colors"): never the palette's ramp named adamant, which is violet
func _bar_col() -> Color: return {"steel": P("steel", 4), "mithril": P("mithril", 4), "adamant": P("leaf_dark", 4)}.get(_metal(), P("iron", 4))
func _bar_ramp() -> String: return {"steel": "steel", "mithril": "mithril", "adamant": "leaf_dark"}.get(_metal(), "iron")
func _hot(h: float) -> Color:
	## The colour of fire at a heat: dull red, orange, then yellow going white. (0.92.0: the palette's ember and fire steps, one to a band of heat)
	var k := clampi(int(clampf(h, 0.0, 1.0) * 8.0), 0, 7)
	return [P("ember", 0), P("ember", 1), P("ember", 2), P("fire", 1), P("fire", 2), P("fire", 3), P("fire", 4), P("fire", 5)][k]
func _molten() -> Color: return P("fire", 4)

# ---------------------------------------------------------------- the bellows
func _ang(p: float) -> float: return lerpf(OPEN_A, SHUT_A, p)
func _end(p: float) -> Vector2: return HINGE + Vector2(-cos(_ang(p)), -sin(_ang(p))) * BOARD          # the free end of the top board
func _up(p: float) -> Vector2: return Vector2(sin(_ang(p)), -cos(_ang(p)))                               # straight up off the board
func grip(p := -1.0) -> Vector2: return _end(pump if p < 0.0 else p) + _up(pump if p < 0.0 else p) * POST
func _grip_span() -> float: return grip(1.0).y - grip(0.0).y

func press(p: Vector2) -> void:
	if step < 2 and lift_t < 0.0:
		grabbing = true; grab_y = p.y; grab_p = pump; Sfx.play("grab", 0.4)         # take hold anywhere: the hand closes on the handle where it is
		grab_span = clampf(SH - O.y - 6.0 - p.y, 24.0, _grip_span())                 # taken low on the screen, a shorter pull still reaches the stop
	elif step == 2 and casting < 0.0:
		lowered = true; blade = p; pace = 0.0
		if p.distance_to(C) < RI: ripples.append([p, 0.0, 1.0]); Sfx.play("plop", 0.25)
func release(_p: Vector2) -> void: grabbing = false; lowered = false

func _pump_tick(dt: float) -> void:
	if grabbing and held:
		var raw := grab_p + (mouse.y - grab_y) / grab_span
		if raw > 1.0: grab_y += (raw - 1.0) * grab_span; raw = 1.0                 # the hand runs on past the stop: it takes the handle back up from where it is
		elif raw < 0.0: grab_y += raw * grab_span; raw = 0.0
		pump = raw
	else: pump = move_toward(pump, 0.0, dt * 1.7)                                 # let go, the counterweight lifts the board and it fills again
	match phase:
		"up":
			s_from = minf(s_from, pump)
			if pump > s_from + 0.04: phase = "down"; s_deep = pump
		"down":
			s_deep = maxf(s_deep, pump)
			if pump >= 0.94: _blast(pump - s_from); phase = "spent"
			elif pump < s_deep - 0.08: _blast(s_deep - s_from); phase = "up"; s_from = pump
		"spent":
			if pump < 0.86: phase = "up"; s_from = pump

func _blast(length: float) -> void:
	## A stroke ends. A full one is a blast of air: the coals flare white, sparks fly and the heat jumps. A short one barely stirs them.
	var power := 1.0 if length >= FULL else 0.4 * pow(clampf(length / FULL, 0.0, 1.0), 2.2)
	if power < 0.02: return
	surge += KICK * power; flare = maxf(flare, power)
	Sfx.play("bellows", 0.3 + 0.7 * power, 0.1)
	for i in int(4 + 36 * power):                                                                       # embers burst out of the fire's mouth, and up the chimney
		var at := Vector2(MOUTH.position.x + 8 + rng.randf() * (MOUTH.size.x - 16), MOUTH.end.y - 22)
		var v := Vector2(rng.randf_range(-80, 80), -rng.randf_range(40, 150)) * (0.5 + 0.6 * power)
		if i % 3 == 0: at = Vector2(FUR.position.x + 34 + rng.randf() * 40, 2); v = Vector2(rng.randf_range(-30, 30), -rng.randf_range(60, 140))
		sparks.append([at, v, 0.0, rng.randf_range(0.45, 1.0), 2 if rng.randf() < 0.6 else 3])
	smoke.append([Vector2(FUR.position.x + 54, 0), 0.0, 0.5 + power])
	for i in int(2 + 5 * power): puffs.append([HINGE + Vector2(6 + i * 3, 4 + rng.randf_range(-2, 2)), -i * 0.03])
	if power >= 1.0: strokes += 1; stop_flash = 1.0
	else:
		shorts += 1
		if shorts <= 3 or shorts % 6 == 0: pop("That stroke was too short", grip() + Vector2(24, -16), GOLD)

func _fire_tick(dt: float) -> void:
	var take := surge * (1.0 - exp(-dt * 9.0)); surge -= take; heat += take
	var bleed := (0.028 + 0.096 * pow(heat, 1.5)) * (1.0 + 0.2 * sin(age * 0.7))     # the fire cools all the time, faster the hotter it is
	heat = clampf(heat - bleed * dt, 0.08, 1.0)
	flare = maxf(0.0, flare - dt * 2.2); stop_flash = maxf(0.0, stop_flash - dt * 2.5)
	if rng.randf() < dt * 10.0 * heat:                                               # the fire sparks a little by itself
		sparks.append([Vector2(MOUTH.position.x + 10 + rng.randf() * (MOUTH.size.x - 20), MOUTH.end.y - 24), Vector2(rng.randf_range(-8, 8), -rng.randf_range(20, 44)), 0.0, 0.6, 1])
	for s in sparks.duplicate():
		s[2] += dt; s[0] += s[1] * dt; s[1] += Vector2(0, 60) * dt
		if s[2] > s[3]: sparks.erase(s)
	for f in puffs.duplicate():
		f[1] += dt; f[0] += Vector2(70, 0) * dt
		if f[1] > 0.35: puffs.erase(f)
	for k in smoke.duplicate():
		k[1] += dt; k[0] += Vector2(6, -26) * dt
		if k[1] > 1.2: smoke.erase(k)

func tick(dt: float) -> void:
	if casting >= 0.0: _cast_tick(dt); return
	if ending >= 0.0: return
	if step < 2:
		_fire_tick(dt)
		if lift_t >= 0.0:
			lift_t -= dt
			if lift_t < 0.0: _to_skim()
			return
		_pump_tick(dt)
		var inb := heat >= lo and heat <= hi
		if inb and not reached:
			reached = true; pop("Hot enough", Vector2(FUR.get_center().x, FUR.position.y - 6), GREEN); Sfx.play("beat_good", 0.5)
			if step == 0: next_step("Keep pumping at a steady pace. Hold the needle in the green.")
		if reached:
			since += dt
			if inb: good += dt; melt = minf(1.0, melt + dt * ease / [6.0, 4.6, 3.6][clampi(tier, 1, 3) - 1])      # 1.7.2: a better furnace melts faster, and its skimmer is wider
			elif heat > hi or since > GRACE: bad += dt
			if heat > 0.92: burnt += dt; say("Too hot. Let it cool before the next stroke.")
			elif heat > hi: say("Slightly hot. Wait a moment.")
			elif heat < lo: say("It is cooling. Give it a full stroke.")
			else: say("Good. Keep that pace.")
			if melt >= 1.0:
				var sc := clampf(good / maxf(0.01, good + bad * 1.4) - burnt * 0.08, 0.0, 1.0)
				mark("Heat", sc); word(sc, "Even heat", "Uneven heat", "Poor heat control", Vector2(FUR.get_center().x, FUR.position.y - 6))
				grabbing = false; lift_t = 0.9; say("The ore has melted.")
	else: _skim_tick(dt)

# ---------------------------------------------------------------- the slag
func _to_skim() -> void:
	view = "top"; pops.clear(); next_step("Push the slag out over the edge. Go slowly, or the metal splashes.")
	var n := 6 + mini(batch, 3)
	for i in n:
		for tries in 40:
			var a := rng.randf() * TAU; var d := sqrt(rng.randf()) * (RI - 16.0); var p := C + Vector2(cos(a), sin(a)) * d; var r := rng.randf_range(6.5, 10.0)
			var free := true
			for o in clumps: free = free and p.distance_to(o.p) > float(o.r) + r + 3.0
			if free or tries == 39: clumps.append({"p": p, "v": Vector2.ZERO, "r": r, "k": rng.randi() % 997, "out": -1.0, "from": p}); break
	slag_n = clumps.size()

func skimmed() -> float: return float(slag_out) / maxf(1.0, float(slag_n))

func _skim_tick(dt: float) -> void:
	fast_t = maxf(0.0, fast_t - dt)
	var was := blade
	if not (lowered and held): blade = mouse; pace = lerpf(pace, 0.0, 0.5)
	else:
		var to := mouse; var rel := to - was; var n := int(ceil(rel.length() / 3.0))
		var speed := rel.length() / maxf(0.001, dt); pace = lerpf(pace, speed, 0.5)
		for i in n:                                                                    # the blade's whole path since the last frame, not only where it ends
			var q := was + rel * (float(i + 1) / float(n)); _push(q, rel / maxf(0.001, dt))
		blade = to
		var in_metal := blade.distance_to(C) < RI
		if in_metal and rel.length() > 0.5 and int(age * 30.0) % 3 == 0: ripples.append([blade, 0.0, clampf(pace / FAST, 0.4, 2.0)])
		if in_metal and pace > FAST * ease:                                            # too fast: the metal slops over the side
			var over := (pace - FAST * ease) / (FAST * ease); spill += over * dt * 0.5; fast_t = 0.4
			say("Too fast. The metal is splashing. Use slow, steady sweeps.")
			if rng.randf() < dt * 30.0 * minf(over, 2.0):
				var dir := rel.normalized().rotated(rng.randf_range(-0.6, 0.6)) if rel.length() > 0.1 else Vector2.RIGHT.rotated(rng.randf() * TAU)
				drops.append([blade, dir * rng.randf_range(60, 150), 0.0]); Sfx.play("water", 0.25)
		elif fast_t <= 0.0: say("Push the slag out over the edge. Go slowly, or the metal splashes.")
	for c in clumps:
		if float(c.out) >= 0.0: c.out = float(c.out) + dt; continue
		c.v = (c.v as Vector2) * exp(-dt * 3.5); var d: Vector2 = c.p - C
		var swirl := Vector2(-d.y, d.x).normalized() * 3.0 * clampf(d.length() / RI, 0.0, 1.0) if d.length() > 1.0 else Vector2.ZERO      # the metal turns slowly in the pot
		c.p = (c.p as Vector2) + ((c.v as Vector2) + swirl) * dt
	for i in clumps.size():                                                            # clumps shoulder each other aside
		for j in range(i + 1, clumps.size()):
			var a: Dictionary = clumps[i]; var b: Dictionary = clumps[j]
			if float(a.out) >= 0.0 or float(b.out) >= 0.0: continue
			var d2: Vector2 = b.p - a.p; var mn := float(a.r) + float(b.r) - 1.0; var l := d2.length()
			if l < mn and l > 0.01:
				var push := d2 / l * (mn - l) * 0.5; a.p = (a.p as Vector2) - push; b.p = (b.p as Vector2) + push
				var avg: Vector2 = ((a.v as Vector2) + (b.v as Vector2)) * 0.5; a.v = (a.v as Vector2).lerp(avg, 0.3); b.v = (b.v as Vector2).lerp(avg, 0.3)
	for c in clumps:
		if float(c.out) >= 0.0: continue
		var d: Vector2 = c.p - C; var l := d.length(); var r := float(c.r)
		var at_lip := absf(angle_difference(d.angle(), LIP)) < gap and l > 1.0
		if at_lip and l > RI + r * 0.2:                                                # over the lip and gone, down the spout into the pot
			c.out = 0.0; c.from = c.p; slag_out += 1; Sfx.play("plop", 0.5); Sfx.play("thud", 0.2)
		elif not at_lip and l > RI - r * 0.8:                                         # against the wall: it stops there
			c.p = C + d / l * (RI - r * 0.8); var nn := d / l; var vn := (c.v as Vector2).dot(nn)
			if vn > 0.0: c.v = (c.v as Vector2) - nn * vn * 1.3
	for c in clumps.duplicate():
		if float(c.out) > 0.45: clumps.erase(c)
	for rp in ripples.duplicate():
		rp[1] += dt
		if rp[1] > 0.6: ripples.erase(rp)
	for dr in drops.duplicate():
		dr[2] += dt; dr[0] += dr[1] * dt
		if dr[2] > 0.35:
			drops.erase(dr)
			if (dr[0] as Vector2).distance_to(C) > RO: splats.append([dr[0], 0.0])
	for sp in splats: sp[1] += dt
	if slag_out >= slag_n and clumps.is_empty():
		var sc := clampf(1.0 - spill, 0.0, 1.0); lowered = false
		mark("Skimming", sc); word(sc, "Clean metal", "Some spilled", "A lot spilled", C + Vector2(0, -RO - 6))
		casting = 0.0; say("Poured."); Sfx.play("pour", 0.6)

func _push(q: Vector2, bv: Vector2) -> void:
	## The blade at q, moving at bv, shoves aside any slag it meets. Hit too hard, a big clump breaks in two.
	if q.distance_to(C) > RI + RS: return
	for c in clumps.duplicate():
		if float(c.out) >= 0.0: continue
		var d: Vector2 = c.p - q; var l := d.length(); var mn := float(c.r) + RS
		if l >= mn: continue
		var nn := d / l if l > 0.01 else bv.normalized()
		var hit := maxf(0.0, bv.dot(nn))
		c.p = q + nn * mn; c.v = nn * hit * 0.85 + (c.v as Vector2) * 0.2
		if hit > BREAK * ease and float(c.r) >= 6.5:
			var r2 := float(c.r) * 0.72; var side := nn.orthogonal()
			c.r = r2; c.p = (c.p as Vector2) + side * r2 * 0.6
			clumps.append({"p": (c.p as Vector2) - side * r2 * 1.3, "v": (c.v as Vector2) - side * 30.0, "r": r2, "k": int(c.k) + 7, "out": -1.0, "from": c.p})
			slag_n += 1; Sfx.play("clack", 0.35); pop("Broke apart", c.p + Vector2(0, -12), RED)

func _cast_tick(dt: float) -> void:
	## The skimmed metal is poured into the moulds, one after another, and left to set.
	var before := int(casting / 0.5); casting += dt; var now := int(casting / 0.5)
	if now != before and now < moulds: Sfx.play("pour", 0.5)
	if casting > 0.5 * moulds + 0.2 and ending < 0.0: hint = "Poured."; wrap_up(1.4)
	for rp in ripples.duplicate():
		rp[1] += dt
		if rp[1] > 0.6: ripples.erase(rp)
	for sp in splats: sp[1] += dt

# ---------------------------------------------------------------- drawing
func paint() -> void:
	if view == "side": _paint_side()
	else: _paint_top()

func _paint_side() -> void:
	## 0.92.0: the hearth from the side: flagstones, the brick furnace with its iron band and chimney, the fire in its mouth lighting the
	## room (brighter on every stroke), the crucible in the coals, the leather bellows on its stand, the heat dial and the waiting moulds.
	var fc := _hot(minf(1.0, heat + flare * 0.25))
	R(-O.x, FLOOR, SW, SH, P("basalt", 3)); R(-O.x, FLOOR, SW, 1, P("basalt", 5)); R(-O.x, FLOOR + 1, SW, 1, P("basalt", 4))
	for row in 3:
		var y := FLOOR + 2 + row * 24
		R(-O.x, y + 23, SW, 1, P("basalt", 1))
		for k in 14: R(-O.x + k * 52 + (26 if row % 2 == 1 else 0), y, 1, 23, P("basalt", 1)); R(-O.x + k * 52 + (26 if row % 2 == 1 else 0) + 1, y, 1, 23, P("basalt", 4))
	# the furnace: chimney, brick body, an iron band, the open front
	blk(FUR.position.x + 26, 4, 56, FUR.position.y - 2, "clay", 2); blk(FUR.position.x + 22, 0, 64, 8, "clay", 1)
	for k in 6: R(FUR.position.x + 28, 12 + k * 9, 52, 1, P("clay", 1))
	blk(FUR.position.x, FUR.position.y, FUR.size.x, FUR.size.y, "clay", 3)
	for row in 11:
		for col in 6:
			var bx := FUR.position.x + 2 + col * 20 - (10 if row % 2 == 1 else 0); var by := FUR.position.y + 3 + row * 14
			if bx > FUR.position.x and bx + 18 < FUR.end.x: R(bx, by, 18, 1, P("clay", 1)); R(bx, by, 1, 13, P("clay", 1)); R(bx + 1, by + 1, 17, 1, P("clay", 4))
	blk(FUR.position.x - 2, FUR.position.y + 30, FUR.size.x + 4, 7, "iron", 2)
	for k in 5: rivet(FUR.position.x + 7 + k * 23, FUR.position.y + 32, "iron")
	var m := MOUTH
	blk(m.position.x - 4, m.position.y - 4, m.size.x + 8, m.size.y + 8, "iron", 2)
	R(m.position.x, m.position.y, m.size.x, m.size.y, tone(fc, -3)); R(m.position.x, m.position.y, m.size.x, 6, tone(fc, -4))
	if flare > 0.0: R(m.position.x, m.position.y, m.size.x, m.size.y, Color(P("fire", 5), 0.3 * flare))
	for k in 9:                                                                                          # the flames, taller the hotter it is, leaping on a stroke
		var fh := (8.0 + 26.0 * heat) * (0.6 + 0.4 * sin(age * (7.0 + k) + k * 1.7)) * (1.0 + flare * 0.9); var fx := m.position.x + 2 + k * 8
		fh = minf(fh, m.size.y - 14.0)
		R(fx, m.end.y - 14 - fh, 6, fh, fc); R(fx + 2, m.end.y - 14 - fh * 0.6, 2, fh * 0.6, tone(fc, 1))
	var cx := m.get_center().x; var cb := m.end.y - 12.0
	var lumps := [[-9, -2, 6], [0, -4, 7], [9, -2, 6], [-4, -9, 5], [5, -10, 5], [0, -15, 4]]
	for i in lumps.size():
		var l: Array = lumps[i]; var rr := float(l[2]) * clampf(1.0 - melt * 1.05 + i * 0.03, 0.0, 1.0)
		if rr >= 1.0: ballm(cx + float(l[0]), cb - 30 + float(l[1]), rr, String(step_of(_ore_col().lerp(_hot(heat), 0.25 + 0.4 * melt))[0]), 2)
	var pot := PackedVector2Array()
	for v in [Vector2(-16, -33), Vector2(16, -33), Vector2(20, -22), Vector2(17, -6), Vector2(11, 0), Vector2(-11, 0), Vector2(-17, -6), Vector2(-20, -22)]: pot.append(Vector2(cx, cb) + v)
	poly(pot, P("basalt", 0))
	var pin := PackedVector2Array()
	for v in pot: pin.append(Vector2(cx, cb - 15) + (v - Vector2(cx, cb - 15)) * 0.92)
	poly(pin, P("basalt", 2))
	R(cx - 17, cb - 33, 34, 3, P("basalt", 3)); R(cx - 15, cb - 33, 30, 1, P("basalt", 5)); R(cx - 15, cb - 24, 2, 16, P("basalt", 3)); R(cx + 12, cb - 22, 2, 14, P("basalt", 1))
	R(cx - 19, cb - 20, 38, 1, tone(_hot(heat), -1))
	if melt > 0.05: R(cx - 14, cb - 34, 28, 2, Color(_molten(), clampf(melt * 1.5, 0.0, 1.0))); R(cx - 8, cb - 34, 6, 1, Color(P("fire", 5), clampf(melt, 0.0, 0.6)))      # the pool showing at the rim
	R(m.position.x, m.end.y - 12, m.size.x, 12, P("coal", 1))                                         # the coal bed
	for k in 9:
		var gh := heat * (0.75 + 0.25 * sin(age * 3.0 + k * 1.3)) + flare * 0.35
		R(m.position.x + 1 + k * 8, m.end.y - 11 + (k % 2) * 3, 7, 5, _hot(clampf(gh, 0.0, 1.0))); R(m.position.x + 2 + k * 8, m.end.y - 11 + (k % 2) * 3, 4, 1, _hot(clampf(gh + 0.15, 0.0, 1.0)))
	glow(m.get_center() + Vector2(0, 14), 90.0 + 70.0 * heat + 50.0 * flare, P("fire", 3), 0.16 + 0.22 * heat + 0.2 * flare)      # the fire lights the furnace front and the floor
	glow(m.get_center() + Vector2(0, 18), 40.0, P("fire", 4), 0.2 + 0.3 * heat)
	blk(FUR.position.x - 2, FUR.end.y - 20, 12, 12, "iron", 2)                                          # the tuyere, where the air goes in
	if flare > 0.3:                                                                                     # a strong stroke and the flames lick out over the mouth
		for k in 5:
			var th := (6.0 + 12.0 * sin(age * 13.0 + k * 2.1) ** 2) * (flare - 0.3) * 1.4; var tx := m.position.x + 8 + k * 13
			R(tx, m.position.y - 4 - th, 5, th, fc); R(tx + 1, m.position.y - 4 - th * 0.6, 2, th * 0.6, tone(fc, 1))
	for k in smoke:
		var a7 := 1.0 - float(k[1]) / 1.2; disc(k[0].x, k[0].y, 3.0 + float(k[1]) * 9.0 * float(k[2]), Color(P("ash", 4), 0.45 * a7))
	for s in sparks:
		var a := 1.0 - float(s[2]) / float(s[3]); var sc := _hot(1.0) if a > 0.5 else _hot(0.75); var sz := float(s[4])
		R(s[0].x, s[0].y, sz, sz, Color(sc, a)); R(s[0].x - s[1].x * 0.03, s[0].y - s[1].y * 0.03, 1, 1, Color(sc, a * 0.6))
	# the bellows: a fixed lower board on its stand, the leather between, and the top board with the handle
	blk(22, 209, 6, FLOOR - 209, "wood", 2); blk(100, 209, 6, FLOOR - 209, "wood", 2)
	var e := _end(pump); var up := _up(pump)
	var bag := PackedVector2Array([HINGE + Vector2(0, -1), e, Vector2(e.x + 2, (e.y + HINGE.y) * 0.5), Vector2(e.x, HINGE.y)])
	poly(bag, P("leather", 1))
	var mid := (e.y + HINGE.y) * 0.5
	for k in 5:                                                                                         # the leather's folds, crowding together as it shuts
		var f := float(k + 1) / 6.0; var at := Vector2(lerpf(e.x, HINGE.x, 0.08), lerpf(e.y, HINGE.y, f))
		line(HINGE + Vector2(-6, -1), at, 1, P("leather", 3) if k % 2 == 0 else P("leather", 0))
	for k in 4:
		var y0 := lerpf(e.y, HINGE.y, float(k) / 4.0); var y1 := lerpf(e.y, HINGE.y, float(k + 1) / 4.0)
		poly(PackedVector2Array([Vector2(e.x + 1, y0), Vector2(e.x - 3 - 2.0 * (1.0 - pump), (y0 + y1) * 0.5), Vector2(e.x + 1, y1)]), P("leather", 2))
	R(e.x - 4, mid, 3, 1, P("leather", 0))
	blk(2, HINGE.y, HINGE.x - 2, 7, "wood", 2)
	var lit := stop_flash > 0.0 or pump >= 0.94; blk(6, HINGE.y - 6, 9, 6, "leaf" if lit else "iron", 4 if lit else 3)      # the stop the board comes down on
	var t0 := HINGE + up * 0.0; var t1 := e
	poly(PackedVector2Array([t0, t1, t1 + up * 7.0, t0 + up * 7.0]), P("wood", 0))
	poly(PackedVector2Array([t0 + up * 1.0 + Vector2(-1, 0), t1 + up * 1.0 + Vector2(1, 0), t1 + up * 6.0 + Vector2(1, 0), t0 + up * 6.0 + Vector2(-1, 0)]), P("wood", 3))
	line(t0 + up * 6.0, t1 + up * 6.0, 1, P("wood", 4))
	ballm(HINGE.x - 2, HINGE.y - 2, 3, "iron", 3)
	poly(PackedVector2Array([Vector2(HINGE.x - 2, HINGE.y + 1), Vector2(FUR.position.x - 1, FUR.end.y - 17), Vector2(FUR.position.x - 1, FUR.end.y - 12), Vector2(HINGE.x - 2, HINGE.y + 7)]), P("iron", 2))      # the nozzle
	line(Vector2(HINGE.x - 2, HINGE.y + 2), Vector2(FUR.position.x - 1, FUR.end.y - 16), 1, P("iron", 4))
	for f in puffs:
		if float(f[1]) > 0.0: var a2 := 1.0 - float(f[1]) / 0.35; R(f[0].x, f[0].y, 6, 1, Color(P("foam", 1), 0.5 * a2)); R(f[0].x + 2, f[0].y - 2, 3, 1, Color(P("foam", 1), 0.3 * a2))
	var g := grip(); var base := e + up * 6.0; var on := grabbing and held
	barm(base, g, 2, "wood", 2)
	blk(g.x - 13, g.y - 3, 26, 7, "wood", 4 if on else 3); blk(g.x - 15, g.y - 2, 3, 5, "wood", 2); blk(g.x + 12, g.y - 2, 3, 5, "wood", 2)
	if step < 2 and lift_t < 0.0 and strokes == 0 and not on: cue_ring(g, 15.0); arrow(g + Vector2(24, -4), g + Vector2(24, 22))      # until the first full stroke: which way, and how far
	_dial()
	bar_h(DIAL.x - 40, 166, 80, melt, _hot(0.85), "")
	if reached and melt < 1.0 and heat >= lo and heat <= hi: R(DIAL.x - 39, 167, 78 * melt, 1, Color(P("fire", 5), 0.3 + 0.3 * sin(age * 8.0)))
	blk(268, FLOOR - 18, 104, 18, "iron", 2)                                                            # the moulds waiting on the floor
	for k in 3: R(274 + k * 33, FLOOR - 17, 26, 4, P("ink", 0))

func _dial() -> void:
	## A round heat gauge: the green arc is the working heat, the red is too hot. Its needle jumps with every stroke.
	var d := DIAL; var r := DIAL_R
	ringm(d.x, d.y, r + 5, 5, "brass", 3); disc(d.x, d.y, r, P("ui_paper", 3)); _ringc(d.x, d.y, r, 3, P("ui_paper", 2), 1, 6.0)
	for i in 97:
		var v := float(i) / 96.0; var a := deg_to_rad(150.0 + 240.0 * v); var c := P("iron", 3)
		if v >= lo and v <= hi: c = P("leaf", 3)
		elif v > 0.92: c = P("cloth_red", 2)
		elif v > hi: c = P("gold", 3)
		for rr in [r - 3.0, r - 5.0]: R(d.x + cos(a) * rr - 1, d.y + sin(a) * rr - 1, 2, 2, c)
	for i in 11:
		var a2 := deg_to_rad(150.0 + 24.0 * i); line(d + Vector2(cos(a2), sin(a2)) * (r - 8.0), d + Vector2(cos(a2), sin(a2)) * (r - 10.0 - (2.0 if i % 5 == 0 else 0.0)), 1, P("ink", 2))
	var an := deg_to_rad(150.0 + 240.0 * clampf(heat, 0.0, 1.0)) + (sin(age * 40.0) * 0.03 if flare > 0.3 else 0.0)
	line(d, d + Vector2(cos(an), sin(an)) * (r - 4.0), 2, P("ink", 1)); line(d + Vector2(cos(an), sin(an)) * (r - 12.0), d + Vector2(cos(an), sin(an)) * (r - 4.0), 2, P("cloth_red", 2))
	ballm(d.x, d.y, 3, "brass", 3)

func _paint_top() -> void:
	## 0.92.0: the casting floor from above (packed sand in two quiet tones, no speckle), the moulds, the slag pot, the crucible of metal
	## glowing, the slag floating on it, the skimmer, and the pour into the moulds.
	R(-O.x, -O.y, SW, SH, P("sand", 2))
	for row in 9:                                                                                          # 0.92.9: the casting floor laid in sandstone flags, each lit along its top and left
		var fy := -O.y + row * 44.0
		R(-O.x, fy, SW, 1, P("sand", 0)); R(-O.x, fy + 1, SW, 1, P("sand", 3))
		for k in 12:
			var fx := -O.x + k * 64.0 + (32.0 if row % 2 == 1 else 0.0) - 16.0
			R(fx, fy + 1, 1, 43, P("sand", 0)); R(fx + 1, fy + 2, 1, 42, P("sand", 3))
	for sp in splats:                                                                                     # metal splashed out, cooling where it fell
		var k2 := clampf(float(sp[1]) / 2.0, 0.0, 1.0); R(sp[0].x - 1, sp[0].y - 1, 3, 2, _molten().lerp(tone(_bar_col(), -2), k2)); R(sp[0].x + 2, sp[0].y, 1, 1, _molten().lerp(tone(_bar_col(), -3), k2))
	for i in moulds:
		var mr := _mould(i); shadow_r(mr.position.x + 3, mr.position.y + 4, mr.size.x, mr.size.y, 0.3); spr("ingot_mould", mr.position.x, mr.position.y)      # 0.92.9: a cast-iron ingot mould, its cavity tapered
		var f := _fill(i)
		if f > 0.0:
			var cool := clampf((casting - 0.5 * moulds - 0.1 - i * 0.12) / 1.0, 0.0, 1.0); var mc := _molten().lerp(_bar_col(), cool)
			var w := (mr.size.x - 12.0) * f; R(mr.position.x + 6, mr.position.y + 6, w, mr.size.y - 12, mc); R(mr.position.x + 6, mr.position.y + 6, w, 1, tone(mc, 1))
			if cool < 0.8: glow(Vector2(mr.position.x + 6 + w / 2.0, mr.get_center().y), 40.0, P("fire", 3), 0.3 * (1.0 - cool))
			if cool >= 1.0: blk(mr.position.x + 6, mr.position.y + 6, mr.size.x - 12, mr.size.y - 12, _bar_ramp(), 3); R(mr.position.x + 9, mr.position.y + 9, mr.size.x - 18, mr.size.y - 18, P(_bar_ramp(), 4)); R(mr.position.x + 12, mr.position.y + 11, 14, 1, P(_bar_ramp(), 5))      # a cast bar
	var lip_dir := Vector2(cos(LIP), sin(LIP))
	shadow_e(C.x + 3, C.y + 6, RO + 2, RO)
	shadow_e(POT.x + 2, POT.y + 4, 24, 20); discm(POT.x, POT.y, 24, "iron", 2); ringm(POT.x, POT.y, 24, 6, "iron", 3); disc(POT.x, POT.y, 18, P("ink", 0))      # the slag pot
	for i in slag_out:                                                                                   # the slag skimmed so far, heaped in it
		var a := float(i) * 2.4; var rr := 4.0 + float(i % 3) * 4.0; ballm(POT.x + cos(a) * rr, POT.y + sin(a) * rr, 4, "basalt", 3)
	disc(C.x, C.y, RO, P("basalt", 0)); disc(C.x, C.y, RO - 1, P("basalt", 2)); ringm(C.x, C.y, RO - 1, 4, "basalt", 3)          # the crucible: a thick wall, and the metal in it
	var side := lip_dir.orthogonal(); var tip := C + lip_dir * (RO + 10.0)                                 # the pouring lip, pinched out of the wall
	poly(PackedVector2Array([C + lip_dir.rotated(-gap - 0.15) * (RO - 3.0), tip + side * 8.0, tip - side * 8.0, C + lip_dir.rotated(gap + 0.15) * (RO - 3.0)]), P("basalt", 0))
	poly(PackedVector2Array([C + lip_dir.rotated(-gap - 0.12) * (RO - 4.0), tip + side * 7.0 - lip_dir, tip - side * 7.0 - lip_dir, C + lip_dir.rotated(gap + 0.12) * (RO - 4.0)]), P("basalt", 2))
	poly(PackedVector2Array([C + lip_dir.rotated(-gap) * (RI - 2.0), tip + side * 4.0 - lip_dir * 3.0, tip - side * 4.0 - lip_dir * 3.0, C + lip_dir.rotated(gap) * (RI - 2.0)]), P("ember", 0))
	line(tip + side * 7.0 - lip_dir, tip - side * 7.0 - lip_dir, 1, P("basalt", 4))
	disc(C.x, C.y, RI + 1, P("ember", 0))
	var pour_out := clampf(casting / (0.5 * moulds), 0.0, 1.0) if casting >= 0.0 else 0.0
	var mt := _molten().lerp(P("ember", 2), clampf(casting - 0.5 * moulds, 0.0, 1.0) * 0.8 if casting >= 0.0 else 0.0); var mr0 := RI * (1.0 - 0.4 * pour_out); var mc0 := C
	if pour_out > 0.0: disc(C.x, C.y, RI, P("ember", 1)); ring(C.x, C.y, mr0 + 4.0, 4, P("ember", 2))
	disc(mc0.x, mc0.y, mr0, mt); ring(mc0.x, mc0.y, mr0, 3, tone(mt, -1))
	if pour_out <= 0.0: disc(C.x - 4, C.y - 4, RI - 12, tone(mt, 1))
	glow(C, RO + 40.0, P("fire", 3), 0.32 * (1.0 - pour_out * 0.6))
	if pour_out < 1.0:
		for i in 7:                                                                                       # 0.92.9: the surface, turning slowly: long smooth streaks of brighter metal and cooler skin
			var rr2 := 10.0 + float(i * 23 % int(maxf(1.0, mr0 - 18.0))); var a4 := float(i) * 2.4 + age * (0.06 + 0.02 * float(i % 3)); var ln := 0.5 + 0.08 * float(i % 4)
			var sc := tone(mt, 1) if i % 3 != 2 else tone(mt, -1); var wd := 2.0 if i % 3 != 2 else 1.0
			for k in 14:
				var aa := a4 + ln * float(k) / 13.0; var q := (C + Vector2(cos(aa), sin(aa)) * rr2).round()
				if q.distance_to(mc0) < mr0 - 4.0: R(q.x, q.y, wd, wd, sc)
	for rp in ripples:
		var t := float(rp[1]) / 0.6; var rr3 := 4.0 + t * 14.0 * float(rp[2])
		if (rp[0] as Vector2).distance_to(C) + rr3 < RI: ring(rp[0].x, rp[0].y, rr3, 1, Color(P("fire", 5), 0.5 * (1.0 - t)))
	var lip_in := C + lip_dir * (RI - 2.0)
	if slag_out == 0 and casting < 0.0: arrow(lip_in + lip_dir * -30.0, lip_in + lip_dir * 6.0)          # out over the lip, here
	for c in clumps:
		var p: Vector2 = c.p; var r := float(c.r); var a6 := 1.0
		if float(c.out) >= 0.0:
			var t2 := clampf(float(c.out) / 0.45, 0.0, 1.0); p = (c.from as Vector2).lerp(POT + Vector2(0, -2), t2); r *= 1.0 - 0.4 * t2; a6 = 1.0 - t2 * 0.3
		_clump(p, r, int(c.k), a6)
	for dr in drops:                                                                                      # splashes in the air
		var hgt := sin(float(dr[2]) / 0.35 * PI) * 10.0; R(dr[0].x, dr[0].y - hgt, 2, 2, P("fire", 5)); R(dr[0].x, dr[0].y + 2, 2, 1, Color(P("shadow", 0), 0.36))
	if casting >= 0.0:
		var i2 := int(casting / 0.5)
		if i2 < moulds:
			var mr2 := _mould(i2); var src := C + Vector2(RO + 2, 0); var dst := Vector2(mr2.position.x + 10 + (mr2.size.x - 20) * minf(_fill(i2), 0.5), mr2.get_center().y)
			var prev := src
			for k in range(1, 17):
				var t3 := float(k) / 16.0; var q := src.lerp(dst, t3) + Vector2(0, -sin(t3 * PI) * 12.0 + sin(age * 30.0 + k) * 0.5)
				line(prev, q, 4, tone(_molten(), -1)); line(prev + Vector2(0, -1), q + Vector2(0, -1), 1, P("fire", 5)); prev = q
			disc(dst.x, dst.y, 4 + sin(age * 25.0), P("fire", 5)); glow(dst, 30.0, P("fire", 4), 0.35)
	if step == 2 and casting < 0.0:                                                                       # the skimmer: a perforated blade on a long iron and wooden handle
		var b := blade; var down := lowered and held and b.distance_to(C) < RI + RS
		if not down: shadow_e(b.x + 5, b.y + 6, RS, RS * 0.8)
		barm(b + Vector2(7, 7), b + Vector2(26, 34), 2, "iron", 3); barm(b + Vector2(26, 34), b + Vector2(140, 200), 3, "wood", 3)
		disc(b.x, b.y, RS, P("iron", 0)); disc(b.x, b.y, RS - 1, P("iron", 3) if not down else P("iron", 3).lerp(_molten(), 0.25)); _ringc(b.x, b.y, RS - 1, 2, P("iron", 4), -1, -RS * 0.3)
		for hp in [Vector2(-4, -3), Vector2(1, -5), Vector2(5, -1), Vector2(-5, 2), Vector2(0, 0), Vector2(4, 4), Vector2(-1, 5)]: R(b.x + hp.x, b.y + hp.y, 2, 2, _molten() if down else P("ink", 0))
		if fast_t > 0.0: ring(b.x, b.y, RS + 4, 2, P("cloth_red", 3))                                    # too fast: a red ring round the blade
		elif slag_out == 0 and not (lowered and held): cue_ring(b, RS + 5.0)
	_pict_slag(Vector2(14, 26)); bar_h(24, 22, 64, skimmed(), P("leaf", 4))                                # how it is going: the slag off, the metal spilled
	_pict_drop(Vector2(14, 56)); bar_h(24, 52, 64, clampf(spill, 0.0, 1.0), P("cloth_red", 3))

func _pict_slag(c: Vector2) -> void:
	## 0.92.0: a lump of slag, for the gauge of how much is off.
	ballm(c.x, c.y, 5, "basalt", 3); R(c.x - 1, c.y + 1, 2, 1, P("fire", 3))
func _pict_drop(c: Vector2) -> void:
	## 0.92.0: a drop of molten metal, for the gauge of how much has spilled.
	poly(PackedVector2Array([c + Vector2(0, -6), c + Vector2(4, 1), c + Vector2(0, 5), c + Vector2(-4, 1)]), P("ember", 1)); disc(c.x, c.y + 1, 3, P("fire", 3)); R(c.x - 1, c.y - 1, 1, 2, P("fire", 5))

func _mould(i: int) -> Rect2:
	var hgt := 32.0; var gapy := 10.0; var top := C.y - (moulds * hgt + (moulds - 1) * gapy) / 2.0
	return Rect2(280, top + i * (hgt + gapy), 96, hgt)
func _fill(i: int) -> float: return clampf((casting - i * 0.5) / 0.45, 0.0, 1.0) if casting >= 0.0 else 0.0

func _clump(p: Vector2, r: float, k: int, a: float) -> void:
	## One floating clump of slag: a few lumps run together, crusted grey, glowing orange in its cracks.
	var parts := [[0.0, 0.0, 1.0], [0.55, -0.35, 0.62], [-0.5, 0.3, 0.66], [0.2, 0.55, 0.5]]
	var rot := float(k % 31) * 0.2
	disc(p.x + 1, p.y + 2, r, Color(P("ember", 1), 0.35 * a))
	for pt in parts:
		var o := Vector2(float(pt[0]), float(pt[1])).rotated(rot) * r * 0.75; disc(p.x + o.x, p.y + o.y, r * float(pt[2]) + 1.0, Color(P("basalt", 0), a))
	for pt in parts:
		var o2 := Vector2(float(pt[0]), float(pt[1])).rotated(rot) * r * 0.75; disc(p.x + o2.x, p.y + o2.y, r * float(pt[2]), Color(P("basalt", 2 + k % 2), a))
	for pt in parts:
		var o3 := Vector2(float(pt[0]), float(pt[1])).rotated(rot) * r * 0.75; R(p.x + o3.x - r * float(pt[2]) * 0.5, p.y + o3.y - r * float(pt[2]) * 0.55, maxf(1.0, r * float(pt[2]) * 0.6), 1, Color(P("basalt", 4), a))
	var c1 := Vector2(-0.4, -0.1).rotated(rot) * r; var c2 := Vector2(0.45, 0.2).rotated(rot) * r
	line(p + c1, p + c2 * 0.4, 1, Color(P("fire", 3), a)); R(p.x + c2.x * 0.4, p.y + c2.y * 0.4, 1, 1, Color(P("fire", 4), a))

func prize(c: Vector2) -> Vector2: return show_bars(c, _bar_ramp(), moulds)
