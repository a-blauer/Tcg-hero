class_name WorkPourTaps
extends WorkGame
## Mixing at the master's bench: a dosing rack. Every ingredient has a tank, a tap and a measuring glass of its own, and all
## of them can run at once. Open the taps, and shut each one as its glass comes up to the gold mark. They fill at different
## speeds, so they do not all come up together. When every glass is measured the rack tips them into the vessel.

const TOP := 74.0               # a measuring glass, top and bottom
const BOT := 178.0
const VES := Rect2(296, 126, 76, 100)
var n := 3
var cols := []
var level := []
var want := []
var rate := []
var open := []
var shut := []                  # measured and closed
var band := 0.035
var tip := -1.0
var mix := Color.WHITE

func begin() -> void:
	view = "side"; n = clampi(int(opts.get("pours", 2)), 2, 3); var all: Array = opts.get("colours", [Color("d59a3e"), Color("efe4c8"), Color("b85a3a")]); band = 0.045 * ease
	for i in n: cols.append(all[i % all.size()]); level.append(0.0); want.append(rng.randf_range(0.45, 0.85)); rate.append(rng.randf_range(0.2, 0.34) * (1.0 + 0.25 * i)); open.append(false); shut.append(false)
	steps = ["Open the taps", "Close each tap at its gold mark"]; hint = "Click a tap to open it. Click it again to close it."
	tool_note = "Everything pours at once."
	mix = cols[0]
	for i in range(1, n): mix = mix.lerp(cols[i], 1.0 / float(i + 1))

func tx(i: int) -> float: return (72.0 if n == 3 else 106.0) + i * 72.0
func tap(i: int) -> Vector2: return Vector2(tx(i), 62)
func all_shut() -> bool:
	for i in n:
		if not shut[i]: return false
	return true

func press(p: Vector2) -> void:
	if tip >= 0.0: return
	for i in n:
		if shut[i] or not Rect2(tx(i) - 26, 16, 52, 170).has_point(p): continue
		if not open[i]:
			open[i] = true; Sfx.play("grab", 0.4)
			if step == 0: next_step("Close each tap when its glass reaches the gold mark.")
		elif float(level[i]) < 0.08: pop("Let it pour", tap(i) + Vector2(0, -22), GOLD)
		else:
			open[i] = false; shut[i] = true; var q := near(float(level[i]), float(want[i]), band, 0.15); mark("Measure %d" % (i + 1), q)
			word(q, "On the mark", "Close to the mark", "Over the mark" if float(level[i]) > float(want[i]) else "Short of the mark", Vector2(tx(i), TOP - 2.0)); Sfx.play("fumble", 0.4)
			if all_shut(): tip = 0.0; step = steps.size(); hint = "All measured. It all goes into the vessel."; stepped.emit(); Sfx.play("pour", 0.5)

func tick(dt: float) -> void:
	if tip >= 0.0:
		tip += dt / 1.3
		if tip >= 1.0 and ending < 0.0: wrap_up(0.7)
		return
	for i in n:
		if not open[i]: continue
		level[i] = minf(1.0, float(level[i]) + float(rate[i]) * dt)
		if float(level[i]) >= 1.0:                                         # brim full: the float shuts it for you, and it is well over
			open[i] = false; shut[i] = true; mark("Measure %d" % (i + 1), 0.0); pop("Overfilled", Vector2(tx(i), TOP - 2.0), RED); Sfx.play("fumble", 0.4)
			if all_shut(): tip = 0.0; step = steps.size(); hint = "All measured. It all goes into the vessel."; stepped.emit()
	if fmod(age, 0.3) < dt and open.has(true): Sfx.play("water", 0.15)

func paint() -> void:
	## 0.92.0: a master's rack in walnut: copper tanks banded in brass on a rail, a brass tap under each over its measuring glass with the
	## gold mark to shut it at, the brass gutter that carries all of it to the vessel.
	var bench := float(H - 36); var left := 1.0 if tip < 0.0 else 1.0 - smoothstep(0.0, 0.8, tip)
	shadow_e((tx(0) + tx(n - 1)) / 2.0, bench - 1.0, (tx(n - 1) - tx(0)) / 2.0 + 44.0, 3); shadow_e(VES.get_center().x, bench - 1.0, 44, 3)
	for px in [tx(0) - 44.0, tx(n - 1) + 36.0]: blk(px, 10, 8, bench - 10.0, "wood_dark", 3); R(px + 1, 10, 1, bench - 10.0, P("brass", 3))
	blk(tx(0) - 48.0, 8, tx(n - 1) - tx(0) + 96.0, 9, "wood_dark", 3); R(tx(0) - 46.0, 9, tx(n - 1) - tx(0) + 92.0, 1, P("brass", 4)); shadow_r(tx(0) - 46.0, 17, tx(n - 1) - tx(0) + 92.0, 2)
	var gl := tx(0) - 30.0; poly(PackedVector2Array([Vector2(gl, 190), Vector2(VES.position.x + 10, 204), Vector2(VES.position.x + 10, 212), Vector2(gl, 198)]), P("brass", 0)); poly(PackedVector2Array([Vector2(gl + 1, 191), Vector2(VES.position.x + 9, 205), Vector2(VES.position.x + 9, 210), Vector2(gl + 1, 196)]), P("brass", 3))
	line(Vector2(gl + 1, 191), Vector2(VES.position.x + 9, 205), 1, P("brass", 5))
	var mx := snap(mix.lerp(P("cloth_red", 3), clampf(tip, 0.0, 1.0)))      # 1.7.2: it comes together as a red potion, not a gray one
	if tip > 0.0 and tip < 0.95: line(Vector2(gl + 20, 192), Vector2(VES.position.x + 9, 205), 2, mx); R(VES.position.x + 9, 206, 3, VES.end.y - 212.0, mx)
	for i in n:
		var x := tx(i); var c := snap(cols[i]); var lv := float(level[i]) * left
		blk(x - 22, 20, 44, 34, "copper", 3); blk(x - 23, 22, 46, 3, "brass", 3); blk(x - 23, 47, 46, 3, "brass", 3)
		R(x - 16, 28, 32, 16, P("ink", 1)); R(x - 15, 29, 30, 14, c); R(x - 15, 29, 30, 1, tone(c, 2)); R(x - 14, 30, 1, 12, P("foam", 1))      # its window on what is in it
		cylv(x - 3, 54, 6, 18, "brass", 3)
		var gr := Rect2(x - 15, TOP, 30, BOT - TOP); R(gr.position.x, gr.position.y, gr.size.x, gr.size.y, Color(P("slate", 0), 0.55))
		if lv > 0.0: var hh := roundf((gr.size.y - 3.0) * lv); R(gr.position.x + 2, gr.end.y - 1.0 - hh, gr.size.x - 4, hh, c); R(gr.position.x + 2, gr.end.y - 1.0 - hh, gr.size.x - 4, 1, tone(c, 2))
		if open[i]: R(x - 1, 70, 2, gr.end.y - 71.0 - roundf((gr.size.y - 3.0) * lv), c)
		glass_v(gr.position.x, gr.position.y, gr.size.x, gr.size.y)
		for k in 9: R(gr.end.x - 8, gr.end.y - 3.0 - k * (gr.size.y - 3.0) / 10.0 - (gr.size.y - 3.0) / 10.0, 5 if k % 2 == 1 else 3, 1, P("ice", 3))
		var my := gr.end.y - 1.0 - roundf((gr.size.y - 3.0) * float(want[i])); var hit: bool = absf(float(level[i]) - float(want[i])) <= band
		var mc := P("leaf", 5) if hit and tip < 0.0 else P("gold", 4)
		R(gr.position.x - 6, my, gr.size.x + 12, 1, mc); poly(PackedVector2Array([Vector2(gr.position.x - 12, my - 4.0), Vector2(gr.position.x - 5, my), Vector2(gr.position.x - 12, my + 5.0)]), mc)
		cylv(x - 2, BOT, 4, 14, "brass", 3)
		var tp := tap(i); ballm(tp.x, tp.y, 6, "brass", 3)                                   # the tap: across the pipe when shut, along it when open
		if open[i]: blk(tp.x - 2, tp.y - 14, 5, 28, "cloth_red", 3)
		else: blk(tp.x - 14, tp.y - 2, 28, 5, "cloth_red" if not shut[i] else "steel", 3)
		ballm(tp.x, tp.y, 3, "brass", 4)
		if tip < 0.0 and not shut[i] and (not open[i] or hit): cue_ring(tp, 14.0)
		if shut[i] and tip < 0.0: ballm(x, 200, 4, "leaf", 4)                                 # measured and shut
	R(VES.position.x, VES.position.y, VES.size.x, VES.size.y, Color(P("slate", 0), 0.55))
	if tip > 0.0: var vh := roundf((VES.size.y - 4.0) * 0.8 * smoothstep(0.1, 1.0, tip)); R(VES.position.x + 3, VES.end.y - 2.0 - vh, VES.size.x - 6, vh, mx); R(VES.position.x + 3, VES.end.y - 2.0 - vh, VES.size.x - 6, 1, tone(mx, 2))
	glass_v(VES.position.x, VES.position.y, VES.size.x, VES.size.y)

func prize(c: Vector2) -> Vector2: return show_potion(c)
