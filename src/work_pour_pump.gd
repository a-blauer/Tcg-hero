class_name WorkPourPump
extends WorkGame
## Mixing with better tools: a measuring pump. Each ingredient stands in a tank over the vessel, and one full stroke of the pump
## handle sends down exactly one measure. The recipe is so many strokes of each: pull the handle right down, let it go, and count.
## A short stroke sends a short measure.

const VES := Rect2(156, 122, 92, 104)      # the inside of the vessel
const PIV := Vector2(318, 108)             # the pump handle's pivot
const TRAVEL := 76.0
var need := []                  # how many strokes each ingredient takes
var marks := []                 # the level each should bring the vessel to
var cols := []
var layers := []                # [level reached, colour] for each ingredient done
var unit := 0.1                 # one measure
var level := 0.0
var lever := 0.0
var on_lever := false
var peak := 0.0
var armed := true               # the handle is up, ready for a stroke
var pending := 0.0              # what has left the pump and is still running in
var strokes := 0
var rest := 0.0
var swap := 0.0

func begin() -> void:
	view = "side"; var n := int(opts.get("pours", 2)); var names := ["first", "second", "third"]; var total := 0
	for i in n: need.append(rng.randi_range(2, 3)); total += int(need[i])
	unit = 0.84 / float(total); var at_ := 0.0
	var all: Array = opts.get("colours", [Color("d59a3e"), Color("efe4c8"), Color("b85a3a")])
	for i in n: at_ += unit * float(need[i]); marks.append(at_); cols.append(all[i % all.size()]); steps.append("Pump the %s %d times" % [names[i], int(need[i])])
	hint = "Pump the handle all the way down and back up, %d times." % int(need[0])
	tool_note = "One full pump is one measure."

const HL := 44.0                            # the handle's length: it swings on its pivot
func knob() -> Vector2: return PIV + Vector2.RIGHT.rotated(lerpf(-0.8, 0.8, lever)) * HL
func tol() -> float: return unit * 0.2

func press(p: Vector2) -> void:
	if swap <= 0.0 and ending < 0.0 and (p.distance_to(knob()) < 20.0 or Rect2(PIV.x + 10, PIV.y - 44, 56, 88).has_point(p)): on_lever = true; Sfx.play("grab", 0.4)
func release(_p: Vector2) -> void: on_lever = false

func tick(dt: float) -> void:
	if swap > 0.0: swap -= dt; lever = maxf(0.0, lever - 3.0 * dt); armed = false; return
	if on_lever and held: lever = clampf((mouse.y - (PIV.y - 31.0)) / 62.0, 0.0, 1.0)
	else: lever = maxf(0.0, lever - 3.0 * dt)
	if lever <= 0.3: armed = true                                         # the handle has to come back up before it can pump again
	if armed and lever >= 0.93 and ending < 0.0 and layers.size() < marks.size():      # the bottom of a full stroke: one measure goes down
		armed = false; pending += unit; strokes += 1; rest = 0.0; Sfx.play("pour", 0.35); pop("One measure", knob() + Vector2(0, -20), PAPER)
	if ending >= 0.0 or layers.size() >= marks.size(): return
	if pending > 0.0:
		var v := minf(pending, unit * 3.5 * dt); pending -= v; level += v
		if pending < 0.0005: pending = 0.0
	var m: float = marks[layers.size()]
	if level >= 0.985: level = 0.985; pending = 0.0; pop("Overflowed", Vector2(VES.get_center().x, VES.position.y - 6), RED); _measured(0.0); return
	if pending > 0.0 or strokes == 0: rest = 0.0; return
	rest += dt
	if level > m + tol():
		if rest > 0.3: _measured(near(level, m, tol(), unit * 0.9))
	elif level >= m - tol():
		if rest > 0.6: _measured(near(level, m, tol(), unit * 0.9))
	elif rest > 1.5 and not (on_lever and held): say("Not enough yet. %d of %d pumps." % [strokes, int(need[layers.size()])])

func _measured(sc: float) -> void:
	var i := layers.size(); mark("Measure %d" % (i + 1), sc)
	word(sc, "On the mark", "Near the mark", "Over the mark" if level > marks[i] else "Under the mark", Vector2(VES.get_center().x, VES.position.y + VES.size.y * (1.0 - level) - 8.0))
	layers.append([level, cols[i]]); strokes = 0; rest = 0.0; pending = 0.0
	if layers.size() >= marks.size() or level >= 0.98:
		while scores.size() < marks.size(): mark("Measure %d" % (scores.size() + 1), 0.0)
		step = steps.size() - 1; hint = "Mixed."; wrap_up(1.0)
	else: swap = 0.6; next_step("Next tank. This one needs %d pumps." % int(need[i + 1]))

func discm_top(x: float, y: float, w: float, ramp: String) -> void:
	## 0.92.9: the domed lid of a round tank, seen from the side.
	R(x + 2, y, w - 4, 1, P(ramp, 0)); R(x + 1, y + 1, w - 2, 1, P(ramp, 0)); R(x + 3, y + 1, w - 7, 1, P(ramp, 4)); R(x + 1, y + 2, w - 2, 1, P(ramp, 3))

func paint() -> void:
	## 0.92.0: an oak rack of iron tanks banded in brass, each with its sight glass and a pip for every stroke it takes, the pipe and valve
	## down to the glass vessel, and the pump on its own oak post.
	var bench := float(H - 36); var cur := mini(layers.size(), cols.size() - 1); var jc := snap(cols[cur])
	shadow_e(100, bench - 1.0, 60, 3); shadow_e(VES.get_center().x, bench - 1.0, 54, 3)
	blk(40, 100, 122, 8, "wood", 3)
	for px in [46.0, 148.0]: blk(px, 108, 8, bench - 108.0, "wood", 2)
	var n := cols.size(); var tw := 110.0 / float(n)
	for i in n:
		var tx := 46.0 + i * tw; var live := i == cur and ending < 0.0; var c := snap(cols[i])
		cylv(tx, 40, tw - 4, 60, "iron", 3 if live else 2); discm_top(tx, 38, tw - 4, "iron"); cylv(tx, 45, tw - 4, 3, "brass", 3, false); cylv(tx, 89, tw - 4, 3, "brass", 3, false)      # 0.92.9: round iron tanks, banded in brass
		var fillh := 34.0 * (1.0 if i > cur else (0.25 if i < layers.size() else 1.0 - 0.75 * clampf(float(strokes) / float(maxi(1, int(need[i]))), 0.0, 1.0)))
		R(tx + 5, 50, 8, 38, P("ink", 0)); R(tx + 6, 51, 6, 36, P("ink", 1)); R(tx + 6, 51.0 + 36.0 - fillh, 6, fillh, c if live or i > cur else tone(c, -2)); R(tx + 6, 51.0 + 36.0 - fillh, 6, 1, tone(c, 2))      # its sight tube
		for d in int(need[i]):                                                                           # a pip for every stroke it takes, lit as it is pumped
			var lit: bool = i < layers.size() or (live and d < strokes)
			ballm(tx + 21 + (d % 2) * 6, 56 + (d / 2) * 7, 2.5, "leaf" if lit else ("gold" if live else "iron"), 4 if lit or live else 2)
		if live: R(tx, 35, tw - 4, 2, P("gold", 4))
	cylh(60, 108, 148, 7, "iron", 2); cylv(196, 108, 10, 12, "iron", 3); cylv(195, 117, 12, 3, "brass", 3)
	ballm(60.0 + cur * tw + tw / 2.0 - 2.0, 111, 4, "brass", 4)                                       # the valve, turned to the tank in use
	R(VES.position.x, VES.position.y - 4, VES.size.x, VES.size.y + 4, Color(P("slate", 0), 0.6))
	var prev := 0.0
	for l in layers:
		var lc := snap(l[1]); var y1 := VES.end.y - VES.size.y * float(l[0]); var y0 := VES.end.y - VES.size.y * prev; R(VES.position.x, y1, VES.size.x, y0 - y1, lc); R(VES.position.x, y1, VES.size.x, 1, tone(lc, -1)); prev = float(l[0])
	if layers.size() < marks.size() and level > prev:
		var y1b := VES.end.y - VES.size.y * level; var y0b := VES.end.y - VES.size.y * prev
		R(VES.position.x, y1b, VES.size.x, y0b - y1b, jc); R(VES.position.x, y1b, VES.size.x, 1, tone(jc, 2))
	for k in int(round(0.84 / unit)) + 1:                                                             # a notch for every measure
		var ny := VES.end.y - VES.size.y * unit * float(k); R(VES.position.x + VES.size.x + 3, ny, 4, 1, P("brass", 2))
	for i in marks.size():
		var my := VES.end.y - VES.size.y * float(marks[i]); var live2 := i == layers.size() and ending < 0.0
		if live2: R(VES.position.x, my - VES.size.y * tol(), VES.size.x, VES.size.y * tol() * 2.0, Color(P("leaf", 4), 0.3 + 0.1 * sin(age * 5.0)))
		R(VES.position.x + VES.size.x + 6, my, 12 if live2 else 7, 2 if live2 else 1, P("gold", 4) if i >= layers.size() else P("brass", 1))
	if pending > 0.0:                                                                                 # the measure, running in
		var top := VES.end.y - VES.size.y * level; var yy := 120.0
		while yy < top: R(199.0 + (1.0 if int(yy / 6.0 + age * 14.0) % 2 == 0 else 0.0), yy, 4, minf(6.0, top - yy), jc); yy += 6.0
		spr("splash_%d" % frame_of(14.0, 3), 188, top - 12, Color(tone(jc, 2), 0.9))
	spr("vessel", VES.position.x - 6, VES.position.y - 8)
	# the pump: its handle on a post, the rod from its tail up to the pump head on the rack
	cylv(PIV.x - 6, PIV.y - 12, 12, bench - (PIV.y - 12), "wood", 3); cylv(PIV.x - 7, PIV.y + 8, 14, 3, "brass", 3); blk(PIV.x - 12, bench - 6, 24, 6, "wood", 2); R(PIV.x - 10, bench - 5, 20, 1, P("wood", 4))
	var k2 := knob(); var tail := PIV + (PIV - k2) * 0.6
	cylh(208, 104, 62, 6, "iron", 2); cylv(262, 86, 22, 24, "iron", 3); cylv(260, 82, 26, 5, "brass", 3); cylv(260, 105, 26, 4, "brass", 2); barm(tail, Vector2(273, 82), 2, "steel", 4); ballm(273, 81, 2, "brass", 4)
	lever_arm(tail, k2, 7, 4, "iron", 3); ballm(PIV.x, PIV.y, 6, "iron", 3); ballm(PIV.x, PIV.y, 2, "brass", 4)
	spr("knob_%d" % (1 if on_lever and held else 0), k2.x - 10, k2.y - 10)
	for k in 7: var sw := PIV + Vector2.RIGHT.rotated(lerpf(-0.8, 0.8, float(k) / 6.0)) * (HL + 14.0); R(sw.x, sw.y, 2, 2, Color(P("ui_paper", 3), 0.25) if k < 6 else P("gold", 4))      # the sweep of the handle: the gold dot is a full stroke
	if not on_lever and swap <= 0.0 and ending < 0.0 and pending <= 0.0 and layers.size() < need.size() and strokes < int(need[layers.size()]): cue_ring(k2, 12.0)

func prize(c: Vector2) -> Vector2: return show_potion(c)
