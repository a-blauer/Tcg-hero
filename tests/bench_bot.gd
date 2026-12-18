class_name BenchBot
extends RefCounted
## Plays the station machines through the same mouse the player has, a frame at a time. `good` plays it well; otherwise
## it plays carelessly, so a test can see that care is what earns the grade. Used by the smoke test and by the screenshots.

static func act(g: WorkGame, good: bool) -> void:
	if g.get_script() == WorkPress: _proof(g, good)                     # the first press of all: the one every new game starts with
	elif g is WorkSheetStamper: _stamper(g, good)
	elif g is WorkSheetBeater: _beater(g, good)
	elif g is WorkSheetWire: _wire(g, good)
	elif g is WorkStirMuller: _muller(g, good)
	elif g is WorkStirRoller: _roller(g, good)
	elif g is WorkStirTriple: _triple(g, good)
	elif g is WorkPressHand: _hand_press(g, good)
	elif g is WorkPressPlaten: _platen(g, good)
	elif g is WorkPressRotary: _rotary(g, good)
	elif g is WorkPressAuto: _cylinder(g, good)
	elif g is WorkPourPump: _pump(g, good)
	elif g is WorkCutLever: _lever(g, good)
	elif g is WorkCutIron: _iron(g, good)
	elif g is WorkCutDie: _die(g, good)
	elif g is WorkPourTaps: _taps(g, good)
	elif g is WorkCrimpPocket: _pocket(g, good)

static func run(g: WorkGame, good: bool, limit := 4000, each := Callable()) -> float:
	## Plays the whole piece of work and gives back how it was marked. `each` is called every frame with the frame number.
	var res := [-1.0]; g.finished.connect(func(q: float): res[0] = q)
	for i in limit:
		if g.over or float(res[0]) >= 0.0: break
		if g.ending < 0.0: act(g, good)
		g._process(1.0 / 30.0)
		if each.is_valid(): await each.call(i)
	return float(res[0])

static func _stamper(g: WorkSheetStamper, good: bool) -> void:
	if not g.open: g.down(g.knob()); g.up(); return
	for i in [2, 1, 0]:
		if (g.slots[i] as Dictionary).is_empty(): continue
		if float(g.slots[i].v) >= float(g.wants[i]) + (0.0 if good else 0.22): g.down(Vector2(g.TX[i] + 40.0, 210)); g.up()

static func _beater(g: WorkSheetBeater, good: bool) -> void:
	if g.step >= 2:
		if g.drained < 0.0: g.down(g.VALVE); g.up()
		return
	var w := g.want() + (0.0 if good or fmod(g.age, 2.0) < 0.8 else 0.2)
	if not (g.on_lever and g.held): g.down(g.knob())
	g.at(Vector2(g.SLOT.get_center().x, g.SLOT.position.y + w * g.SLOT.size.y))

static func _wire(g: WorkSheetWire, good: bool) -> void:
	if not g.locked:
		if not (g.on_lever and g.held): g.down(g.knob()); return
		var f := g.want + (0.0 if good else g.band * 0.95)
		if absf(g.flow - f) > 0.01: g.at(Vector2(g.SLOT.get_center().x, g.SLOT.end.y - f * g.SLOT.size.y))
		else: g.up()
		return
	if g.cut < g.batch and g.chop <= 0.0 and g.run > g.AT_KNIFE and g.edge_x() >= g.KNIFE + g.SHEET - (0.0 if good else 16.0): g.down(Vector2(g.KNIFE + 20.0, 150)); g.up()

static func _muller(g: WorkStirMuller, good: bool) -> void:
	if g.scraping:
		if not (g.on_knife and g.held): g.up(); g.down(g.knife); return
		var goal: Vector2 = g.JAR
		if g.left_on_slab() > 0.0 and g.load < g.total0 * 0.5:
			for i in g.film.size():
				if g.film[i] > 0.0: goal = g.SLAB.position + Vector2((i % g.GW) * g.C + 2, (i / g.GW) * g.C + 2); break
		g.at(g.knife + (goal - g.knife).limit_length(14.0)); return
	if (good and g.grit.is_empty()) or (not good and g.ground() >= 0.62): g.up(); g.down(g.KNIFE0); return
	if not (g.on and g.held): g.down(g.mull); return
	var to: Vector2 = g.MID
	if not g.grit.is_empty():
		var best := 99999.0
		for sp in g.grit:
			var d: float = (sp.p as Vector2).distance_to(g.mull)
			if d < best: best = d; to = sp.p
	to += Vector2.RIGHT.rotated(g.age * 9.0) * 9.0
	g.at(g.mull + (to - g.mull).limit_length(8.0 if good else 60.0))

static func _wheel(g: WorkGame, hub: Vector2, ang: float, arm: float, cw: bool, grabbed: bool) -> void:
	## One frame of turning a handwheel: take hold of its handle, then carry it a little way round.
	if not grabbed: g.down(hub + Vector2.RIGHT.rotated(ang) * arm); return
	g.at(hub + Vector2.RIGHT.rotated(ang + (0.16 if cw else -0.16)) * arm)

static func _roller(g: WorkStirRoller, good: bool) -> void:
	if g.busy(): return
	var w: float = float(g.wants[g.pass_n]) + (0.0 if good else g.tol() * 2.6)
	if absf(g.gap - w) > g.tol() * 0.4: _wheel(g, g.HUB, g.ang, g.ARM, g.gap > w, g.on_wheel and g.held)
	else: g.up(); g.down(g.knob()); g.up()

static func _triple(g: WorkStirTriple, good: bool) -> void:
	if g.going: return
	for i in 2:
		if g.grab >= 0 and g.grab != i: continue
		var w: float = float(g.wants[i]) + (0.0 if good else g.band * 2.6)
		if absf(float(g.gaps[i]) - w) > g.band * 0.45: _wheel(g, g.HUBS[i], float(g.angs[i]), g.ARM, float(g.gaps[i]) > w, g.grab == i and g.held); return
		elif g.grab == i: g.up()
	g.up(); g.down(g.knob()); g.up()

static func _proof(g: WorkPress, good: bool) -> void:
	## The Proof Press. Each plate: load the roller on the slab, then two strokes across the plate that run off both ends, one over the top half and one
	## over the bottom. Then a sheet from the stack, set down on the plate. Then one pull for each color, eased down to stay in the green.
	if g.step == 0:
		if g.beat > 0.0: g.set_meta("bot_s", 0); return
		var st: int = int(g.get_meta("bot_s", 0)); var x0 := g.PLATE.position.x - 12.0; var x1 := g.PLATE.end.x + 12.0; var rows: Array = [g.PLATE.position.y + 21.0, g.PLATE.position.y + 63.0]
		if st == 0: g.at(g.SLAB.get_center()); g.set_meta("bot_s", 1)
		elif st == 1 or st == 3:
			g.at(Vector2(x0, float(rows[0 if st == 1 else 1]) + (0.0 if good else 9.0))); g.set_meta("bot_s", st + 1)
		elif st == 2 or st == 4:
			if g.mouse.x >= x1: g.set_meta("bot_s", st + 1 if st == 2 else 0)
			else: g.at(Vector2(g.mouse.x + (12.0 if good else 40.0), g.mouse.y))
	elif g.step == 1:
		if not g.carrying: g.down(g.STACK.get_center()); return
		g.at(g.PLATE.get_center() + (Vector2.ZERO if good else Vector2(7, 4)))
		if g.sheet.distance_to(g.mouse) < 0.6 and g.sheet_v.length() < 3.0: g.up()
	elif g.step == 2:
		if g.rearm:
			if g.held: g.up()
			return
		if not (g.on_lever and g.held): g.down(Vector2(g.LEVER_X, g._knob_y())); return
		g.at(Vector2(g.LEVER_X, g.REST + (0.74 if good else 0.97) * (g.FULL - g.REST) + g.creep + 0.3))

static func _hand_press(g: WorkPressHand, good: bool) -> void:
	if g.phase == 0:
		if not (g.on_roller and g.held): g.down(g.roller); return
		if good and g.inked() >= 0.999: g.up(); return
		if not good and g.inked() >= 0.5: g.up(); g.down(g.STACK.get_center()); g.up(); return
		var back: bool = g.has_meta("bot_back")
		if g.roller.x >= g.OUT + 51.0: g.set_meta("bot_back", true); back = true
		elif g.roller.x <= g.OUT - 50.0: g.remove_meta("bot_back"); back = false
		g.at(Vector2(g.roller.x + (7.0 if good else 24.0) * (-1.0 if back else 1.0), 150))
	elif g.phase == 1: g.up(); g.down(g.STACK.get_center()); g.up()
	elif g.phase == 2:
		var aim := g.IN + (0.0 if good else -12.0)
		if absf(g.bed - aim) > 1.5: _wheel(g, g.HUB, g.ang, g.ARM, g.bed < aim, g.on_crank and g.held)
		else: g.up(); g.down(g.knob())
	elif g.phase == 3:
		if not (g.on_bar and g.held): g.down(g.knob()); return
		g.at(Vector2(g.knob().x, g.PIV.y - 26.0 + 52.0 * ((g.lo + g.hi) / 2.0 if good or fmod(g.age, 0.9) < 0.3 else 1.0)))

static func _platen(g: WorkPressPlaten, good: bool) -> void:
	if not g.on: g.down(g.knob()); g.up(); return
	if g.can_feed() and g.ph >= (g.SWEET - 0.01 if good else 0.5): g.down(g.OPEN.get_center()); g.up()

static func _rotary(g: WorkPressRotary, good: bool) -> void:
	if g.going: return
	for i in g.inks.size():
		var w: float = float(g.wants[i]) + (0.0 if good else g.band * 2.4)
		if absf(float(g.keys[i]) - w) > 0.012:
			if g.grab != i or not g.held: g.up(); g.down(g.key_at(i)); return
			g.at(Vector2(g.ux(i), g.SLOT_Y + g.SLOT_H - w * g.SLOT_H)); return
	g.up(); g.down(g.knob()); g.up()

static func _lever(g: WorkCutLever, good: bool) -> void:
	if g.sheets.is_empty(): return
	var push: bool = not g.flush() and (good or g.stack_rect().end.x < g.BX + 20.0)
	if push or not g.armed:
		if g.pull > 0.05: g.up(); return                                # let the lever come back up first
		if not push: return
		if not (g.dragging and g.held): g.up(); g.down(g.stack_rect().get_center()); return
		g.at(g.mouse + Vector2(6, -3 if good else 0)); return
	if not (g.on_arm and g.held): g.up(); g.down(g.handle()); return
	g.at(Vector2(g.handle().x, g.mouse.y + 8.0))

static func _iron(g: WorkCutIron, good: bool) -> void:
	if g.busy(): return
	var w := g.want + (0.0 if good else g.band * 2.6)
	if g.grip < w:
		if not (g.holding and g.held): g.down(g.CLAMP.get_center())
		return
	g.up(); g.down(g.knob()); g.up()

static func _die(g: WorkCutDie, good: bool) -> void:
	if g.busy(): return
	var to: Vector2 = g.DIE.position + (Vector2.ZERO if good else Vector2(5, 3))
	if (g.pos - to).length() > 0.7:
		if not (g.dragging and g.held): g.down(g.pos + Vector2(60, 30)); return
		g.at(g.mouse + (to - g.pos).limit_length(4.0)); return
	g.up(); g.down(g.knob()); g.up()

static func _taps(g: WorkPourTaps, good: bool) -> void:
	if g.tip >= 0.0: return
	for i in g.n:
		if g.shut[i]: continue
		if not g.open[i]: g.down(g.tap(i)); g.up(); return
		if float(g.level[i]) >= float(g.want[i]) + (0.0 if good else 0.09): g.down(g.tap(i)); g.up(); return

static func _pocket(g: WorkCrimpPocket, good: bool) -> void:
	if g.in_pocket >= 0 or g.dropped >= 0.0: return
	if absf(g.miss() + (0.0 if good else 22.0)) <= 1.5: g.down(Vector2(g.CX, 130)); g.up()

static func _cylinder(g: WorkPressAuto, good: bool) -> void:
	if not g.laid:
		if g.fly < 0.0: g.down(g.STACK.get_center()); g.up()
		return
	if g.u >= 1.0: return
	if not (g.on_crank and g.held): g.down(g.handle()); return
	g.at(g.HUB + Vector2.RIGHT.rotated(g.ang + (0.2 if good else 0.9)) * g.ARM)

static func _pump(g: WorkPourPump, good: bool) -> void:
	if g.swap > 0.0 or g.ending >= 0.0 or g.layers.size() >= g.need.size(): g.up(); return
	if g.strokes >= int(g.need[g.layers.size()]) + (0 if good else 1): g.up(); return
	if not (g.on_lever and g.held): g.down(g.knob()); return
	g.at(Vector2(g.knob().x, g.PIV.y + (60.0 if g.armed else -60.0)))
