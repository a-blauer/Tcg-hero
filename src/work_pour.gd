class_name WorkPour
extends WorkGame
## Mixing by hand at the alchemy bench, seen from the side (0.88.0: the kitchen cooks at its own bench, WorkCook). Take the jug by its handle and drag down to tip it:
## the further it tips the faster it runs, and what has left the spout is still falling when you stop. Fill to each gold mark in turn.

const PIVOT := Vector2(140, 116)
const VES := Rect2(156, 122, 92, 104)      # the inside of the vessel
var marks := []                 # the level each pour should bring it to
var cols := []                  # the colour of each pour
var layers := []                # [level reached, colour] for each pour so far
var level := 0.0
var tilt := 0.0
var flow := 0.0
var _sx := 0.0
var falling := []               # [volume, seconds until it lands]
var grab_y := -1.0
var left := 1.0                 # what is still in the jug
var rest := 0.0
var poured := 0.0
var tol := 0.025
var swap := 0.0                 # the next jug coming to the stand
var spilt := false

func begin() -> void:
	view = "side"; var n := int(opts.get("pours", 2)); var names := ["first", "second", "third"]
	for i in n: steps.append("Pour the %s up to the mark" % names[i])
	hint = "Grab the jug by its handle and drag down to tip it."; tol = 0.032 * ease
	var all: Array = opts.get("colours", [Color("d59a3e"), Color("efe4c8"), Color("b85a3a")]); var at_ := 0.0
	for i in n:
		at_ += (0.8 / float(n)) + rng.randf_range(-0.05, 0.05); marks.append(clampf(at_, 0.1, 0.9)); cols.append(all[i % all.size()])

func _spout() -> Vector2: return PIVOT + Vector2(4, -46).rotated(tilt * 1.5)
func _on_jug(p: Vector2) -> bool: return Rect2(PIVOT.x - 62, PIVOT.y - 60, 76, 70).has_point(p)

func press(p: Vector2) -> void:
	if swap <= 0.0 and _on_jug(p): grab_y = p.y; Sfx.play("grab", 0.4); say("Tip the jug to pour. Stop a little early, as it keeps pouring.")
func release(_p: Vector2) -> void: grab_y = -1.0

func tick(dt: float) -> void:
	if swap > 0.0: swap -= dt; return
	if ending >= 0.0: tilt = maxf(0.0, tilt - 3.0 * dt); return
	var want_tilt := clampf((mouse.y - grab_y) / 80.0, 0.0, 1.0) if grab_y >= 0.0 and held else 0.0
	tilt = move_toward(tilt, want_tilt, (4.5 if want_tilt < tilt else 3.0) * dt)
	var lip := 0.28 + 0.4 * (1.0 - left)                                                            # the emptier the jug, the further it must tip before it runs
	var target := maxf(0.0, tilt - lip) * 1.25 if left > 0.0 else 0.0
	flow = lerpf(flow, target, 1.0 - exp(-dt * 6.0))
	if flow < 0.004: flow = 0.0
	if flow > 0.0:
		var v := minf(flow * dt, left * 0.6); left -= v / 0.6; falling.append([v, 0.26]); poured += v
	for f in falling.duplicate():
		f[1] -= dt
		if f[1] <= 0.0:
			falling.erase(f); level += f[0]
			if level > 1.0: level = 1.0; spilt = true
	if spilt and falling.is_empty(): pop("Overflowed", Vector2(VES.get_center().x, VES.position.y - 6), RED); _set_pour(0.0); return
	var m: float = marks[layers.size()]
	if tilt < 0.03 and flow <= 0.0 and falling.is_empty() and poured > 0.01:
		rest += dt
		if rest > 0.7 and level >= m - 0.1: _set_pour(near(level, m, tol, 0.14))
		elif rest > 0.7: say("Not enough yet. Pour a little more.")
	else: rest = 0.0
	if left <= 0.0 and flow <= 0.0 and falling.is_empty() and level < m - 0.1: _set_pour(near(level, m, tol, 0.14))

func _set_pour(sc: float) -> void:
	var i := layers.size(); mark(["First pour", "Second pour", "Third pour"][i], sc); spilt = false
	word(sc, "On the mark", "Near the mark", "Over the mark" if level > marks[i] else "Under the mark", Vector2(VES.get_center().x, VES.position.y + VES.size.y * (1.0 - level) - 8.0))
	layers.append([level, cols[i]]); poured = 0.0; rest = 0.0; grab_y = -1.0; flow = 0.0; falling.clear()
	if layers.size() >= marks.size() or level >= 1.0:
		while scores.size() < marks.size(): mark(["First pour", "Second pour", "Third pour"][scores.size()], 0.0)
		step = steps.size() - 1; hint = "Mixed."; wrap_up(1.0)
	else: left = 1.0; swap = 0.6; tilt = 0.0; next_step("Now the next jug, to the next gold mark.")

func paint() -> void:
	## 0.92.0: the pine stand the jug tips on, the stoneware jug banded in the colour of what it holds, the glass vessel with what has gone
	## in, the gold marks to pour to, and the jug's tip gauge.
	var bench := float(H - 36)
	shadow_e(PIVOT.x - 33, bench - 1.0, 46, 3); shadow_e(VES.get_center().x, bench - 1.0, 54, 3)
	spr("stand", PIVOT.x - 78, PIVOT.y)                                                            # the stand the jug tips on
	R(VES.position.x, VES.position.y - 4, VES.size.x, VES.size.y + 4, Color(P("slate", 0), 0.6))     # the vessel: what is in it first, then the glass over it
	var prev := 0.0
	for l in layers:
		var lc := snap(l[1]); var y1 := VES.end.y - VES.size.y * float(l[0]); var y0 := VES.end.y - VES.size.y * prev; R(VES.position.x, y1, VES.size.x, y0 - y1, lc); R(VES.position.x, y1, VES.size.x, 1, tone(lc, -1)); prev = float(l[0])
	var jc := snap(cols[mini(layers.size(), cols.size() - 1)])
	if layers.size() < marks.size() and level > prev:
		var y1b := VES.end.y - VES.size.y * level; var y0b := VES.end.y - VES.size.y * prev
		R(VES.position.x, y1b, VES.size.x, y0b - y1b, jc); R(VES.position.x, y1b, VES.size.x, 1, tone(jc, 2))
		for k in 3: R(VES.position.x + 10 + k * 28 + 6.0 * sin(age * 2.0 + k), y1b + 6 + fmod(age * 9.0 + k * 11.0, maxf(8.0, y0b - y1b - 8.0)), 2, 2, tone(jc, 2))      # bubbles rising through it
	for i in marks.size():
		var my := VES.end.y - VES.size.y * float(marks[i]); var live := i == layers.size() and ending < 0.0
		if live: R(VES.position.x, my - VES.size.y * tol, VES.size.x, VES.size.y * tol * 2.0, Color(P("leaf", 4), 0.3 + 0.1 * sin(age * 5.0)))
		R(VES.position.x + VES.size.x + 6, my, 12 if live else 7, 2 if live else 1, P("gold", 4) if i >= layers.size() else P("brass", 1))
		if i >= layers.size():                                         # one dot for the first mark, two for the second...
			for d in i + 1: R(VES.position.x + VES.size.x + 21 + d * 4, my - 1, 2, 2, P("gold", 4) if live else P("brass", 2))
	if flow > 0.0 or not falling.is_empty():                                                         # the stream, wavering a little, and where it lands
		var sp := _spout(); sp.x = maxf(sp.x, VES.position.x + 9.0); var wd := clampf(roundf(1.0 + flow * 9.0), 1.0, 5.0); var top := VES.end.y - VES.size.y * level
		if flow > 0.0: _sx = sp.x
		else:                                                          # 1.7.2: once the jug is up, the last of the stream falls away from it (it used to hang in the air)
			var late := 0.0
			for f in falling: late = maxf(late, float(f[1]))
			sp = Vector2(_sx, lerpf(top, sp.y, clampf(late / 0.26, 0.0, 1.0)))
		var yy := sp.y
		while yy < top: R(sp.x - wd / 2.0 + (1.0 if int(yy / 6.0 + age * 14.0) % 2 == 0 else 0.0), yy, wd, minf(6.0, top - yy), jc); yy += 6.0
		R(sp.x - wd / 2.0, sp.y, 1, maxf(2.0, top - sp.y), tone(jc, 2)); spr("splash_%d" % frame_of(14.0, 3), sp.x - 13, top - 12, Color(tone(jc, 2), 0.9))
	spr("vessel", VES.position.x - 6, VES.position.y - 8)
	var sw := clampf(swap / 0.6, 0.0, 1.0); var o := PIVOT + Vector2(-90.0 * sw, 0); var fr := clampi(int(round(rad_to_deg(tilt * 1.5) / 7.5)), 0, 12)
	var ja := 1.0 - sw * 0.6; var bc := snap(jc)                                                     # the jug, tipping about the lip of its stand, banded in the colour of what it holds
	spr("jug_%d" % fr, o.x - 76, o.y - 76, Color(1, 1, 1, ja))
	spr("jugband_%d" % fr, o.x - 76, o.y - 76, Color(bc, ja)); spr("jugbandhi_%d" % fr, o.x - 76, o.y - 76, Color(tone(bc, 1), ja)); spr("jugbandlo_%d" % fr, o.x - 76, o.y - 76, Color(tone(bc, -1), ja))      # 0.92.0: white masks under exact palette steps
	if grab_y < 0.0 and swap <= 0.0 and ending < 0.0: cue_ring(PIVOT + Vector2(-50, -36), 12.0); arrow(PIVOT + Vector2(-72, -44), PIVOT + Vector2(-72, -20))
	meter_v(300, 60, 150, tilt, 0.28 + 0.4 * (1.0 - left), 1.0, "")
	bar_h(330, 60, 50, left, jc, "")

func _quad(o: Vector2, a: float, r: Rect2, c: Color) -> void:
	poly(PackedVector2Array([o + r.position.rotated(a), o + Vector2(r.end.x, r.position.y).rotated(a), o + r.end.rotated(a), o + Vector2(r.position.x, r.end.y).rotated(a)]), c)

func prize(c: Vector2) -> Vector2: return show_potion(c)
