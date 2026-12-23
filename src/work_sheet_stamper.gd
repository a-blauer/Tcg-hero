class_name WorkSheetStamper
extends WorkGame
## The Stamper Mill. The mill stream turns one long shaft, and the cams on it lift and drop six heavy stampers into three
## troughs. Rags are broken in the first trough, beaten in the second and fined in the third. The mill does the pounding:
## the work is to ladle each batch on to the next trough when its needle is in the green, with two batches on the go at once.

const AX := Vector2(-4, 58)                # the wheel's axle, which is the camshaft
const TX := [36.0, 122.0, 208.0]           # the left edge of each trough
const TW := 78.0
const NAMES := ["Break", "Beat", "Fine"]
const RATE := [0.32, 0.42, 0.52]           # the finer the stuff, the quicker the next trough is done with it
const LEVER := Vector2(346, 62)
const CHEST := Rect2(304, 176, 82, 50)
const RAGS := [Color("4a6ea8"), Color("b8483e"), Color("ece4d0"), Color("6a8a4a")]
const ORDER := [0, 3, 1, 4, 2, 5]          # the stampers fall one after another along the shaft, never two in a trough at once
const STONE := Color("8a8690")
var open := false
var spin := 0.0                 # how fast the wheel turns, 0 to 1
var turn := 0.0                 # how far the shaft has turned, in turns
var slots := [{}, {}, {}]       # what lies in each trough: nothing, or a batch and how far it is beaten
var fly := []                   # batches in the ladle, on their way to the next trough
var loads := 2                  # 1.7.1: each load of rags is two batches of paper
var queued := 0                 # batches of rags still to go in
var load_t := 0.0
var done := 0                   # batches in the vat
var wants := [0.6, 0.6, 0.6]
var band := 0.11
var sums := [0.0, 0.0, 0.0]
var bits := []                  # what the stampers throw up
var sheets := 0.0               # the sheets coming off at the end
var lever_a := 0.0

func begin() -> void:
	view = "side"; steps = ["Open the gate to start the water wheel", "Move each batch along when it is in the green"]; hint = "Pull the gate lever to start the water wheel."
	loads = clampi(ceili(batch / 2.0), 1, 3); tool_note = "Beats rags for %d batches at a time." % batch if batch > 1 else "Water power does the beating."
	band = 0.11 * ease
	for i in 3: wants[i] = rng.randf_range(0.55, 0.75)
	slots[0] = {"v": 0.0, "seed": rng.randi() % 50}; queued = loads - 1
	if last_piece.get("open", false):                             # 0.95.0: the sluice is still open and the wheel still turning: fresh rags go straight in
		open = true; lever_a = 1.0; spin = float(last_piece.get("spin", 1.0)); turn = float(last_piece.get("turn", 0.0)); step = 1; hint = "Click a trough when its needle reaches the green."
func leave(c: Dictionary) -> void: c["open"] = open; c["spin"] = spin; c["turn"] = turn

func knob() -> Vector2: return LEVER + Vector2.RIGHT.rotated(lerpf(-0.5404, 0.588, lever_a)) * 35.0      # 0.92.0: one rigid lever swinging about its pivot (at rest where it always was)
func spot(i: int) -> Vector2: return Vector2(TX[i] + TW / 2.0, 214) if i < 3 else Vector2(CHEST.get_center().x, CHEST.position.y + 4.0)
func height(k: int, at_turn: float) -> float:
	## How high stamper k stands, 0 to 1: lifted by its cam, dropped, and left to lie until the cam comes round again.
	var ph := fposmod(at_turn + float(ORDER[k]) / 6.0, 1.0)
	return 0.0 if ph < 0.45 else ((ph - 0.45) / 0.35 if ph < 0.8 else maxf(0.0, 1.0 - (ph - 0.8) / 0.05))
func _coming(i: int) -> bool:
	for f in fly:
		if int(f.to) == i: return true
	return false

func press(p: Vector2) -> void:
	if not open:
		if p.distance_to(knob()) < 22.0 or Rect2(LEVER.x - 14, LEVER.y - 36, 60, 76).has_point(p):
			open = true; Sfx.play("grab", 0.5); Sfx.play("pour", 0.3); next_step("Click a trough when its needle reaches the green.")
		return
	for i in 3:
		if Rect2(TX[i] - 4, 150, TW + 8, 146).has_point(p): _move(i)

func _move(i: int) -> void:
	if (slots[i] as Dictionary).is_empty(): return
	var v := float(slots[i].v); var at := Vector2(TX[i] + TW / 2.0, 176)
	if v < 0.12: pop("Not beaten yet", at, GOLD); return
	if i < 2 and (not (slots[i + 1] as Dictionary).is_empty() or _coming(i + 1)): pop("The next trough is full", at, GOLD); Sfx.play("fumble", 0.4); return
	var q := near(v, float(wants[i]), band, band * 3.0); sums[i] = float(sums[i]) + q
	word(q, "Just right", "Close enough", "Beaten for too long" if v > float(wants[i]) else "Still lumpy", at)
	fly.append({"from": i, "to": i + 1, "t": 0.0, "v": v, "seed": int(slots[i].seed)}); slots[i] = {}; load_t = 0.0

func tick(dt: float) -> void:
	lever_a = move_toward(lever_a, 1.0 if open else 0.0, dt * 6.0)
	spin = move_toward(spin, 1.0 if open else 0.0, dt * 0.9)        # 0.95.0: the stream keeps the wheel turning, batch after batch
	var was := turn; turn += dt * spin / 1.5
	for k in 6:                                                           # a stamper that has just dropped: the thump, and what it throws up
		if height(k, was) > 0.5 and height(k, turn) <= 0.5 and fposmod(turn + float(ORDER[k]) / 6.0, 1.0) >= 0.8:
			var ti := k / 2; Sfx.play("place", 0.16); thump(1.0); dust(Vector2(sx(k), 184), 2, 10.0, "stone")
			if not (slots[ti] as Dictionary).is_empty():
				for j in 3: bits.append({"p": Vector2(sx(k) + rng.randf_range(-8.0, 8.0), 194), "v": Vector2(rng.randf_range(-34.0, 34.0), rng.randf_range(-70.0, -34.0)), "c": _stuff(ti).lightened(0.12)})
	for b in bits.duplicate():
		b.v.y += 260.0 * dt; b.p += b.v * dt
		if b.p.y > 200.0: bits.erase(b)
	for i in 3:
		if not (slots[i] as Dictionary).is_empty(): slots[i].v = minf(1.0, float(slots[i].v) + dt * spin * float(RATE[i]))
	for f in fly.duplicate():
		f.t += dt / 0.36
		if float(f.t) >= 1.0:
			fly.erase(f); Sfx.play("paper", 0.5)
			if int(f.to) < 3: slots[int(f.to)] = {"v": 0.0, "seed": int(f.seed)}
			else: done += 1; pop("In the vat", spot(3) + Vector2(0, -14), GREEN)
	if (slots[0] as Dictionary).is_empty() and queued > 0 and open:           # the next batch of rags goes in as soon as the first trough is clear
		load_t += dt
		if load_t >= 0.3: queued -= 1; slots[0] = {"v": 0.0, "seed": rng.randi() % 50}; pop("Fresh rags", Vector2(TX[0] + TW / 2.0, 176)); Sfx.play("paper", 0.4)
	if done >= loads and ending < 0.0:
		if sheets <= 0.0:
			for i in 3: mark(NAMES[i], float(sums[i]) / float(loads))
			step = steps.size(); hint = "The pulp is in the vat. The sheets are done."; stepped.emit()
		var n0 := int(sheets); sheets += dt * 5.0
		if int(sheets) > n0 and n0 < batch: Sfx.play("card", 0.5)
		if sheets >= float(batch) + 0.2: wrap_up(0.5)

func sx(k: int) -> float: return float(TX[k / 2]) + (24.0 if k % 2 == 0 else 56.0)
func _stuff(i: int) -> Color:
	var s: Dictionary = slots[i]; var t := clampf(float(s.v) / float(wants[i]), 0.0, 1.0); var c := Color("9a9684").lerp(Color("e8e1c8"), t)
	return c.lerp(Color("c4cfca"), clampf((float(s.v) - float(wants[i]) - band) / 0.2, 0.0, 1.0))      # beaten too long, it goes thin and grey

func paint() -> void:
	## 0.92.0: the stamper mill. The stream comes in along a flume over the water wheel; the wheel turns the oak camshaft, and the cams on
	## it lift six oak stampers shod with iron and let them drop into three stone troughs. The vat stands at the right, the sluice lever on
	## an iron plate above it.
	var bench := float(H - 36)
	# the flume that brings the stream in over the wheel, and its gate
	blk(-40, 2, 62, 11, "wood", 2); R(-40, 4, 60, 1, P("wood", 1))
	if open: R(-40, 5, 60, 4, P("water", 5)); R(-40, 5, 60, 1, P("water", 7))
	blk(19, 0.0 - lever_a * 9.0, 7, 15, "iron", 2)
	if spin > 0.02:                                                       # the water coming off the end of the flume on to the paddles
		for j in 5: R(23 + j, 10 + fposmod(age * 90.0 + j * 9.0, 22.0), 1, 5, P("foam", 1)); R(22 + j, 12, 1, 26, Color(P("water", 5), 0.6))
	# the wheel, on the end of the shaft: paddles round an oak rim, six spokes, an iron hub
	var wa := turn * TAU
	for k in 12:
		var d := Vector2.RIGHT.rotated(wa + k * TAU / 12.0); barm(AX + d * 39.0, AX + d * 50.0, 4, "wood", 3)
	ringm(AX.x, AX.y, 45, 7, "wood", 3); ringm(AX.x, AX.y, 31, 4, "wood", 2)
	for k in 6:
		var d2 := Vector2.RIGHT.rotated(wa + k * TAU / 6.0); barm(AX + d2 * 7.0, AX + d2 * 39.0, 3, "wood", 2)
	# the frame: two posts, and two rails the stampers slide in
	for px in [26.0, 288.0]: blk(px, 40, 10, bench - 40.0, "wood", 2); R(px + 2, 42, 1, bench - 44.0, P("wood", 3))
	for ry in [98.0, 150.0]: blk(26, ry, 272, 9, "wood", 3); shadow_r(28, ry + 9, 268, 2)
	# the shaft, and a cam on it for every stamper
	cylh(AX.x, AX.y - 5, 300, 10, "wood", 2)
	for k in 12: R(minf(294.0, 18 + k * 24 + fposmod(turn * 60.0, 24.0)), AX.y - 4, 2, 8, P("iron", 2))            # iron bands round it, going round as it turns
	for k in 6:
		var c := Vector2(sx(k) - 12.0, AX.y); var ph := fposmod(turn + float(ORDER[k]) / 6.0, 1.0); var a := -PI / 2.0 - TAU * (ph - 0.8)
		barm(c, c + Vector2.RIGHT.rotated(a) * 13.0, 5, "iron", 3); ballm(c.x, c.y, 5, "iron", 3)
	# the troughs, cut in stone, and what lies in them
	for i in 3:
		var x0: float = TX[i]; blk(x0 - 4, 183, TW + 8, 24, "stone", 3); R(x0, 189, TW, 17, P("stone", 1)); R(x0, 189, TW, 2, P("stone", 0))
		if not (slots[i] as Dictionary).is_empty():
			var sl: Dictionary = slots[i]; var c2 := _stuff(i); R(x0, 192, TW, 14, c2); R(x0, 192, TW, 1, tone(c2, 1))
			var sz := clampi(int(round(4.0 * (1.0 - float(sl.v) / float(wants[i])))), 0, 4)
			if sz > 0:
				for j in 6:                                                   # 0.92.9: a few rags, torn into strips that get shorter as they are beaten, lit along the top
					var rw := sz * 2 + 2; var rx := x0 + 3 + (j * 37 + int(sl.seed) * 13) % int(TW - rw - 6); var ry2 := 193 + (j * 5 + int(sl.seed)) % 8; var rc: Color = snap((RAGS[(j + int(sl.seed)) % 4] as Color).lerp(c2, 0.3))
					R(rx, ry2, rw, sz + 1, rc); R(rx, ry2, rw, 1, tone(rc, 1)); R(rx + 1, ry2 + sz, rw - 1, 1, tone(rc, -1))
	# the stampers: an oak stock with a peg for the cam to catch, and an iron shoe
	for k in 6:
		var x := sx(k); var up := roundf(height(k, turn) * 20.0)
		cylv(x - 5, 24.0 - up, 10, 166, "wood", 3)
		blk(x - 14, AX.y - 9.0 - up, 11, 6, "wood", 2)                                            # the peg
		blk(x - 9, 186.0 - up, 18, 17, "iron", 3); R(x - 7, 191.0 - up, 14, 1, P("iron", 1)); rivet(x - 6, 194.0 - up, "iron"); rivet(x + 4, 194.0 - up, "iron")
	for b in bits: R(float(b.p.x), float(b.p.y), 3, 2, b.c); R(float(b.p.x), float(b.p.y) + 2, 3, 1, tone(b.c, -1))
	for i in 3:                                                           # the front of each trough, and its gauge let into the stone
		var x1: float = TX[i]; blk(x1 - 4, 203, TW + 8, 23, "stone", 3); R(x1 - 1, 205, TW + 2, 1, P("stone", 2))
		var full: bool = not (slots[i] as Dictionary).is_empty()
		meter_h(x1 + 3, 208, TW - 6, float(slots[i].v) if full else 0.0, float(wants[i]) - band, float(wants[i]) + band, "")
		if not full: R(x1 + 2, 207, TW - 4, 14, Color(P("shadow", 0), 0.55))
		elif open and absf(float(slots[i].v) - float(wants[i])) <= band and not (i < 2 and not (slots[i + 1] as Dictionary).is_empty()):
			var k2 := absf(sin(age * 5.0)); R(x1 - 6, 181, TW + 12, 2, Color(P("gold", 4), 0.5 + 0.5 * k2)); R(x1 - 6, 224, TW + 12, 2, Color(P("gold", 4), 0.5 + 0.5 * k2))
			R(x1 - 6, 181, 2, 45, Color(P("gold", 4), 0.5 + 0.5 * k2)); R(x1 + TW + 4, 181, 2, 45, Color(P("gold", 4), 0.5 + 0.5 * k2))   # take this one on: a gold frame round the trough
	# the vat the finished stuff goes to, the drying rack over it, and the sheets pulled from it
	for px2 in [CHEST.position.x + 6.0, CHEST.end.x - 9.0]: blk(px2, 110, 4, CHEST.position.y - 110.0, "wood", 2)
	blk(CHEST.position.x + 2, 108, CHEST.size.x - 4, 4, "wood", 3)
	blk(CHEST.position.x, CHEST.position.y, CHEST.size.x, CHEST.size.y, "wood", 3); R(CHEST.position.x + 3, CHEST.position.y + 3, CHEST.size.x - 6, 7, P("wood", 0))
	if done > 0: R(CHEST.position.x + 3, CHEST.position.y + 4, CHEST.size.x - 6, 6, P("ui_paper", 2)); R(CHEST.position.x + 3, CHEST.position.y + 4, CHEST.size.x - 6, 1, P("ui_paper", 4))
	for k in 4: R(CHEST.position.x + 16 + k * 17, CHEST.position.y + 11, 1, CHEST.size.y - 12, P("wood", 1))
	for by in [CHEST.position.y + 16.0, CHEST.end.y - 10.0]: blk(CHEST.position.x - 1, by, CHEST.size.x + 2, 5, "iron", 3)
	for n in batch:
		var t := clampf(sheets - float(n), 0.0, 1.0)
		if t <= 0.0: continue
		var y := lerpf(CHEST.position.y + 2.0, 164.0 - n * 7.0, smoothstep(0.0, 1.0, t)); paperm(CHEST.position.x + 3, y, CHEST.size.x - 6, 5, 3)
	for n2 in loads:                                                      # a pip for every load, lit as it reaches the vat
		var pc := Vector2(CHEST.get_center().x - (loads - 1) * 6.0 + n2 * 12.0, CHEST.end.y + 8.0)
		ballm(pc.x, pc.y, 3, "leaf" if n2 < done else "stone", 4 if n2 < done else 1)
	for f in fly:                                                         # a batch in the ladle
		var a2 := spot(int(f.from)) + Vector2(0, -26); var b2 := spot(int(f.to)) + Vector2(0, -26); var t2 := smoothstep(0.0, 1.0, float(f.t)); var p := a2.lerp(b2, t2) + Vector2(0, -sin(t2 * PI) * 40.0)
		barm(p + Vector2(4, -4), p + Vector2(26, -30), 2, "wood", 3)
		var sc := Color("9a9684").lerp(Color("e8e1c8"), clampf(float(f.v) / 0.6, 0.0, 1.0))
		for dy in 10:                                                     # the bowl, heaped
			var hw := int(sqrt(100.0 - dy * dy)); R(p.x - hw, p.y + dy, hw * 2 + 1, 1, P("iron", 0)); R(p.x - hw + 1, p.y + dy, hw * 2 - 1, 1, P("iron", 3 if dy < 4 else 2))
		R(p.x - 10, p.y - 1, 21, 1, P("iron", 0)); R(p.x - 8, p.y - 4, 17, 3, sc); R(p.x - 5, p.y - 6, 11, 2, sc); R(p.x - 4, p.y - 6, 6, 1, tone(sc, 1))
	# the sluice lever on its plate
	plate(LEVER.x - 9, LEVER.y - 34, 18, 68, "iron", 2)
	var kn := knob(); lever_arm(LEVER, kn, 7, 4, "iron", 3); ballm(LEVER.x, LEVER.y, 5, "iron", 3); rivet(LEVER.x - 1, LEVER.y - 1, "brass")
	spr("knob_%d" % (1 if open else 0), kn.x - 10, kn.y - 10)
	if not open: cue_ring(kn, 12.0); arrow(kn + Vector2(10, 12), kn + Vector2(10, 32))

func prize(c: Vector2) -> Vector2: return show_paper(c, batch)
