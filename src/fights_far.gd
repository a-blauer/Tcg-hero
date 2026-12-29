class_name FightsFar
## 1.7.0: the bosses of the Skysteppe, the Sunscar and the Boneyards.

# ================================================================== the steppe
class Gorgut extends BossFight:
	## The Khan duels fairly while his banner stands: one blow at a time. Knock it down and he drops his guard for a moment, then stops being fair.
	var fury := false
	func setup() -> void: stand = 56.0; fury = false; thing("tail_standard", rim(-PI * 0.5, 0.72), 0.08, func(): if on and not over: fury = true; tempo *= 1.15; daze(4.2))
	func next() -> void:
		match turn(["spear", "pass", "axes", "spear"] if phase == 1 and not fury else ["pass", "axes", "arrows", "spear", "pass"]):
			"pass": passes(1 if not fury and phase == 1 else 3)
			"axes": axes()
			"arrows": arrows()
			_: spear()
	func spear() -> void:                                            # two feints and a thrust; the thrust goes the length of the ring
		start("spear"); at(0.0, func(): wind(0.45); fan(c.position, c.dir, 0.4, 66.0, 0.45, 0.8, {"dry": true})); at(0.45, func(): strike(0.15)); at(0.65, func(): wind(0.45); fan(c.position, c.dir, 0.4, 66.0, 0.45, 0.8, {"dry": true})); at(1.1, func(): strike(0.15)); at(1.35, func(): wind(0.8); lane(c.position, c.dir, 260.0, 8.0, 0.8, 0.0, {"dry": true, "aim": true})); at(2.15, func(): run(c.dir, 240.0, 460.0, 1.5)); end(2.9, 1.5)
	func passes(n: int) -> void:                                     # he rides from one side of the ring to the other
		start("pass"); at(0.0, func(): hop(rim((c.position - home).angle(), 0.84), 0.4, 14.0))
		for i in n: at(0.45 + i * 1.5, func(): wind(0.75); lane(c.position, c.dir, 420.0, 18.0, 0.75, 0.0, {"dry": true, "aim": true})); at(1.2 + i * 1.5, func(): run(c.dir, 420.0, 420.0, 1.3, Callable(), {"shove": 300.0, "each": func(p): if phase > 1: mark(p, 14.0, 0.7, 0.6, {"el": "earth"}), "gap": 34.0}))
		end(0.6 + n * 1.5, 1.4)
	func axes() -> void:                                             # two axes thrown wide: they come round and meet behind you
		start("axes"); wind(0.7); at(0.7, func(): strike(); for s in [-1.0, 1.0]: var o := roll(c.position + c.dir * 14.0, c.dir.rotated(s * 0.75), 215.0, 10.0, 2.2, 1.0, "bones", {"bounce": false}); o["turn"] = -s * 1.15; blade(o)); end(2.9, 1.3)
	func blade(o: Dictionary) -> void: o.node.visible = false; o["gap"] = 11.0; o["each"] = func(p): FxSheet.play(w.fx_root, "slash", p + Vector2(0, -6), "steel", {"dir": Vector2.RIGHT.rotated(float(o.age) * 15.0)})
	func tock(dt: float) -> void: for o in rollers: if o.has("turn"): o.dir = (o.dir as Vector2).rotated(float(o.turn) * dt)
	func arrows() -> void:                                           # his riders outside the ring loose at his word: a line of arrows sweeps over
		start("arrows"); wind(0.7, 0.01); cry(1.0); var across := randf() < 0.5
		for i in 6: at(0.5 + i * 0.38, func(): var k := i / 5.0 * 2.0 - 1.0; var hole := randi() % 5; for j in 5: if j != hole and j != hole - 1: mark(inner(home + (Vector2(rx * k, ry * (j / 2.0 - 1.0)) if across else Vector2(rx * (j / 2.0 - 1.0), ry * k)) * 0.9, 0.95), 21.0, 0.85, 0.8, {"el": ""}))
		at(2.6, func(): wind(0.6); mark(c.position, 50.0, 0.6, 1.2, {"push": 240.0})); at(3.2, func(): strike()); end(3.6, 1.2)

class Matriarch extends BossFight:
	## A hyena and her pack. They circle; when she laughs, they come from every side at once, in lines. Turn, find the gap, and hit back as they skid past.
	func setup() -> void: stand = 76.0; pack(2)
	func pack(n: int) -> void: call_in("foe_dusthyena", n, 2 if phase == 1 else 3, 70.0)
	func next() -> void:
		match turn(["bite", "laugh", "pounce", "bite", "call"] if phase == 1 else ["laugh", "pounce", "bones", "laugh", "bite", "call"]):
			"laugh": laugh(4 if phase == 1 else 6)
			"pounce": pounce(1 if phase == 1 else 3)
			"bones": bones()
			"call": start("call"); wind(0.8, 0.01); cry(1.0); at(0.8, func(): strike(); pack(2)); end(1.2, 1.2)
			_: bite()
	func bite() -> void: start("bite"); for i in 3: at(i * 0.6, func(): wind(0.42); fan(c.position, c.dir, 0.7, 50.0, 0.42, 0.8, {"blade": true, "el": ""})); at(0.42 + i * 0.6, func(): strike(0.14); run(c.dir, 26.0, 260.0, 0.0)); end(2.0, 1.4)
	func laugh(n: int) -> void:                                      # lines from every side to where you stand, two rounds, turned a little
		start("laugh"); wind(0.8, 0.01); cry(1.0); at(0.8, func(): keep((2 if phase == 1 else 3) * 1.15 - 0.2)); var a := randf() * TAU
		for r in 2 if phase == 1 else 3: at(0.5 + r * 1.15, func(): var q := yp(0.2); for i in n: var d := Vector2.RIGHT.rotated(a + r * 0.4 + i * TAU / n); lane(q - d * 150.0, d, 150.0 + 60.0, 11.0, 0.95, 0.9, {"push": 180.0}))
		at(0.6 + (2 if phase == 1 else 3) * 1.15, func(): wind(0.6)); end(1.1 + (2 if phase == 1 else 3) * 1.15, 1.5)
	func pounce(n: int) -> void:                                     # she fades into the dust and comes from behind
		start("pounce")
		for i in n: at(i * 1.45, func(): w.puff(c.position, 12, Color("e8d0a0"), 26.0, 0.6); hide(true)); at(0.55 + i * 1.45, func(): var d: Vector2 = (you().vel.normalized() if you().vel.length() > 5.0 else -toward()); hide(false); c.position = inner(yp() - d * 84.0, 0.9); wind(0.6); var q := yp(0.3); mark(q, 30.0, 0.8, 1.2, {"push": 200.0}); at(0.35, func(): hop(q, 0.42, 22.0, func(): strike(0.15))))
		end(n * 1.45 + 0.1, 1.4)
	func bones() -> void: start("bones"); wind(0.7); for i in 4: at(0.6 + i * 0.4, func(): jab(0.18); spread(4 + i % 2, 0.95, 135.0, 0.7, "bone")); end(2.6, 1.0)
	func ended() -> void: hide(false)

class StormSentinel extends BossFight:
	## A stone guard and four lightning rods. Its lightning hunts you: stand by a rod until the last moment and the rod drinks it. A full rod, near the
	## Sentinel, gives it all back.
	func setup() -> void: stand = 60.0; rods()
	func rods() -> void: for i in 4: if posts.size() < 4: var o := post(rim(PI * 0.25 + i * PI * 0.5, 0.58), "pillar_steppe", 9.0, 99); o["full"] = 0
	func charge_rod(p: Vector2) -> void:
		for o in posts:
			if o.pos.distance_to(p) < 40.0:
				o["full"] = int(o.get("full", 0)) + 1; w.fx("ring", 5, o.pos + Vector2(0, -20), 0, Color("f8e860"), 16.0, 1.6)
				if int(o.full) >= 1: o.node.modulate = Color(1.5, 1.45, 0.7)
	func tock(_dt: float) -> void:
		for o in posts:
			if int(o.get("full", 0)) >= 1 and c.winded <= 0.0 and c.position.distance_to(o.pos) < 60.0 + c.radius:
				o["full"] = 0; o.node.modulate = Color.WHITE; for i in 3: FxSheet.blast(w, c.position + Vector2(randf_range(-14, 14), randf_range(-10, 10)), 34.0, "storm")
				daze(4.0); return
	func next() -> void:
		match turn(["hunt", "slam", "cross", "hunt"] if phase == 1 else (["hunt", "arc", "slam", "hunt", "cross"] if phase == 2 else ["eye", "hunt", "arc", "slam", "hunt", "cross"])):
			"slam": slam()
			"cross": cross()
			"arc": arc()
			"eye": eye()
			_: hunt()
	func hunt() -> void:                                             # one bolt at a time, and it follows you
		start("hunt"); wind(0.7, 0.01); cry(0.8)
		for i in 4 if phase == 1 else 6: at(0.4 + i * (0.9 if phase == 1 else 0.75), func(): jab(0.25); mark(yp(), 26.0, 1.25, 1.1, {"follow": 0.4, "pace": 92.0, "el": "storm", "cb": func(e): charge_rod(e.pos)}))
		end(4.6 if phase == 1 else 5.6, 1.2)
	func slam() -> void: start("slam"); wind(0.95); at(0.0, func(): mark(c.position + c.dir * 34.0, 56.0, 0.95, 1.5, {"push": 260.0})); at(0.95, func(): strike(0.35); w.shake = 6.0; fissures(3, 1.1, 230.0, "storm", 0.9)); end(1.5, 1.9)
	func cross() -> void: start("cross"); wind(1.1, 0.01); var a := toward().angle(); for r in 3: at(1.15 + r * 0.95, func(): jab(0.3)); at(0.3 + r * 0.95, func(): for i in 4: lane(c.position, Vector2.RIGHT.rotated(a + i * PI * 0.5 + r * PI * 0.25), 260.0, 10.0, 0.85, 1.0, {"el": "storm"})); end(3.6, 1.5)
	func arc() -> void:                                              # lightning runs from rod to rod, round the ring, then across it
		start("arc"); wind(1.4, 0.01); at(1.48, func(): jab(0.3)); at(2.62, func(): jab(0.3))
		at(0.5, func(): for i in posts.size(): var u: Dictionary = posts[i]; var v: Dictionary = posts[(i + 1) % posts.size()]; lane(u.pos, (v.pos - u.pos).normalized(), u.pos.distance_to(v.pos), 9.0, 1.0, 1.0, {"el": "storm"})); at(1.7, func(): for i in posts.size() / 2: var u: Dictionary = posts[i]; var v: Dictionary = posts[(i + 2) % posts.size()]; lane(u.pos, (v.pos - u.pos).normalized(), u.pos.distance_to(v.pos), 9.0, 0.95, 1.0, {"el": "storm"})); end(3.0, 1.3)
	func eye() -> void: start("eye"); at(0.0, func(): hop(home, 0.6, 20.0)); at(0.65, func(): wind(1.9, 0.01); cry(1.0); band(home, 62.0, 400.0, 1.95, 1.8, {"el": "storm"})); at(2.65, func(): strike(0.3); mark(home, 66.0, 1.15, 1.6, {"el": "storm", "push": 320.0})); end(4.0, 2.4)

# ================================================================== the desert
class Sabbak extends BossFight:
	## A merchant who is never where he says he is. Three urns, and he is in the one that rattles.
	func setup() -> void: stand = 78.0
	func next() -> void:
		match turn(["coins", "dash", "urns", "coins", "carpet"] if phase == 1 else ["urns", "dash", "carpet", "coins", "twins", "dash"]):
			"dash": dashes(2)
			"urns": urns()
			"carpet": carpet()
			"twins": twins()
			_: coins()
	func coins() -> void: start("coins"); wind(0.6); for i in 4: at(0.5 + i * 0.45, func(): c.strike_t = 0.2; spread(5 if i % 2 == 0 else 6, 1.25, 128.0, 0.65, "coin")); end(2.6, 1.2)
	func dashes(n: int) -> void: start("dash"); for i in n: at(i * 1.05, func(): wind(0.6); lane(c.position, c.dir, 170.0, 10.0, 0.6, 0.0, {"dry": true, "aim": true})); at(0.6 + i * 1.05, func(): run(c.dir, 165.0, 460.0, 1.1, func(): strike(0.2); fan(c.position, -c.dir, 0.9, 46.0, 0.4, 0.9, {"blade": true, "el": ""}))); end(n * 1.05 + 0.5, 1.5)
	func carpet() -> void: start("carpet"); wind(0.7, 0.01); var a := randf() * TAU; for i in 12: at(0.4 + i * 0.16, func(): mark(rim(a + i * 0.52, 0.72 - (i % 3) * 0.22), 24.0, 0.95, 0.9, {"el": "earth", "cb": func(e): pool(e.pos, 20.0, 5.0, "sand", 0.0, 1.0)})); end(3.2, 1.2)
	func urns() -> void:
		## He is in one of them. They change places; watch the one that rattles.
		start("urns"); wind(0.5, 0.01); at(0.5, func(): hide_in()); for i in 3: at(1.4 + i * 1.0, func(): swap())
		for i in 4: at(4.8 + i * 1.1, func(): mark(yp(0.3), 24.0, 0.85, 0.8, {"el": "earth"}); for t in things("urn"): if t.get_meta("real"): FxSheet.play(w.floor_fx, "dust", t.position, "sand"); t.position.x += 2.0)
		at(9.4, func(): give_up()); end(9.6, 0.4)
	func give_up() -> void:
		var q := home
		for t in things("urn"):
			if t.get_meta("real"): q = t.position
		out(q)
	func hide_in() -> void:
		w.puff(c.position, 16, Color("ffe08a"), 26.0, 0.6); hide(true); var real := randi() % 3
		for i in 3: var q := rim(-PI * 0.5 + i * TAU / 3.0, 0.45); var t = thing("urn", q, 0.012, Callable(), "raise"); t.set_meta("real", i == real); t.set_meta("to", q); t.on_break = opened.bind(t)
	func swap() -> void: var U := things("urn"); if U.size() == 3: var i := randi() % 3; var j := (i + 1) % 3; var q: Vector2 = U[i].get_meta("to"); U[i].set_meta("to", U[j].get_meta("to")); U[j].set_meta("to", q)
	func tock(dt: float) -> void: for t in things("urn"): t.position = (t.position as Vector2).move_toward(t.get_meta("to"), 150.0 * dt)
	func opened(t) -> void:
		if over or not on: return
		var q := Vector2(t.position)
		if t.get_meta("real"): out(q); daze(4.0)
		else: mark(q, 48.0, 0.55, 1.2, {"el": "earth", "push": 260.0}); call_in("dune_scorpion", 1, 2)
	func out(q: Vector2) -> void:
		for t in things("urn"): t.on_break = Callable(); guests.erase(t); w.puff(t.position, 8, Color("e8d0a0"), 16.0, 0.5); w.creatures.erase(t); t.queue_free()
		hide(false); c.position = q
	func twins() -> void:                                            # three of him, three lines; two are only sand
		start("twins"); wind(0.5, 0.01); at(0.5, func(): hide(true)); at(0.8, func():
			var a := randf() * TAU
			for i in 3:
				var q := rim(a + i * TAU / 3.0, 0.8); var d: Vector2 = (yp(0.2) - q).normalized(); lane(q, d, 330.0, 12.0, 1.1, 0.8, {"el": "earth"})
				if i == 0: hide(false); c.position = q; c.dir = d; c.view = c.way_to(d); c.state = c.S_WINDUP; c.wind = 0.0; c.wind_total = 1.1; turn_rate = 0.001)
		at(1.9, func(): run(c.dir, 330.0, 460.0, 1.1)); end(3.0, 1.5)
	func ended() -> void: hide(false)

class GreatScarab extends BossFight:
	## It rolls a ball of baked dung as big as you are, and thinks of nothing else. The ball bounces off pillars: make it come back.
	func setup() -> void: stand = 70.0; plant(5, 0.6, "pillar_desert", 9.0, 3, 0.3)
	func ball(dir: Vector2, speed := 175.0) -> void: roll(c.position + dir * (c.radius + 14.0), dir, speed, 15.0, 6.5, 1.3, "sunball_0", {"boss": func(o): if c.winded <= 0.0: stop_roller(o); drop_move(); daze(3.8), "each": func(p): if phase > 1: pool(p, 13.0, 3.5, "fire", 0.4, 0.0), "gap": 26.0})
	func next() -> void:
		match turn(["push", "wings", "sand", "push", "horn"] if phase == 1 else ["push", "wings", "push", "horn", "sand"]):
			"wings": wings(2 if phase == 1 else 3)
			"sand": sand()
			"horn": horn()
			_: push()
	func push() -> void: start("push"); wind(1.0); lane(c.position, c.dir, 330.0, 15.0, 1.0, 0.0, {"dry": true, "aim": true}); at(1.0, func(): strike(0.3); ball(c.dir)); at(1.5, func(): if phase > 1: wind(0.6)); at(2.1, func(): if phase > 1: strike(0.2); ball(toward(), 150.0)); end(2.6, 1.2)
	func wings(n: int) -> void: start("wings"); wind(0.6); for i in n: at(0.55 + i * 1.0, func(): var q := yp(0.4); mark(q, 38.0, 0.85, 1.3, {"push": 240.0}); hop(q, 0.85, 60.0, func(): spread(3, 0.55, 135.0, 0.5, "gust"))); end(0.6 + n * 1.0, 1.6)
	func sand() -> void: start("sand"); wind(0.7); at(0.7, func(): keep(1.8)); var way := 1.0 if randf() < 0.5 else -1.0; for i in 6: at(0.4 + i * 0.3, func(): fan(c.position, toward().rotated(way * (i - 2.5) * 0.3), 0.3, 120.0, 0.55, 0.8, {"slow": 1.5, "el": "earth"})); end(3.0, 1.2)
	func horn() -> void: start("horn"); wind(0.75); at(0.0, func(): fan(c.position, c.dir, 0.6, 70.0, 0.75, 1.4, {"aim": true, "push": 360.0, "blade": true, "el": ""})); at(0.75, func(): strike(0.3); run(c.dir, 34.0, 260.0, 0.0)); end(1.3, 1.6)

class BuriedColossus extends BossFight:
	## It stamps and old pillars come up out of the sand. It needs them down again: its sweep breaks them. You need them up: the storm is coming.
	func setup() -> void: stand = 66.0; columns(2)
	func columns(n: int) -> void: for i in n: if posts.size() < 5: var q := rim(randf() * TAU, randf_range(0.35, 0.7)); mark(q, 16.0, 0.8, 0.7, {"el": "earth", "cb": func(e): if post_near(e.pos, 40.0).is_empty(): post(e.pos, "d_column", 11.0, 1)})
	func next() -> void:
		match turn(["stomp", "sweep", "storm", "sink"] if phase == 1 else (["stomp", "sink", "storm", "hands", "sweep"] if phase == 2 else ["sun", "stomp", "storm", "hands", "sink", "sweep"])):
			"sweep": sweep()
			"storm": storm()
			"sink": sink()
			"hands": hands()
			"sun": sun()
			_: stomp()
	func stomp() -> void: start("stomp"); wind(1.25, 0.01); at(0.0, func(): mark(c.position, 62.0, 1.25, 1.5, {"push": 240.0}); brim(1.25, "earth", ways(3, 0.4), 70.0)); at(1.25, func(): strike(0.3); w.shake = 7.0; columns(3); pour(108.0, 260.0)); end(2.4, 1.7)
	func sweep() -> void: start("sweep"); wind(0.95); at(0.0, func(): fan(c.position, c.dir, 1.45, 96.0, 0.95, 1.4, {"aim": true, "push": 300.0})); at(0.95, func(): strike(0.35); for o in posts.duplicate(): if o.pos.distance_to(c.position) < 96.0 and absf(c.dir.angle_to(o.pos - c.position)) < 1.5: break_post(o)); end(1.6, 1.8)
	func storm() -> void:                                            # the sandstorm: it comes across from one side and scours everything not in the shelter of a pillar
		start("storm"); at(0.0, func(): if posts.size() < 2: columns(3)); var side := 1.0 if randf() < 0.5 else -1.0; at(0.3, func(): hop(home + Vector2(-side * rx * 0.8, 0), 0.7, 3.0)); at(1.05, func(): wind(2.0, 0.01); cry(1.0); gale(Vector2(side, 0), 30.0, 4.4); mark(c.position, 460.0, 2.2, 1.7, {"block": true, "push": 260.0, "el": "earth"})); at(3.25, func(): keep(1.6)); at(3.4, func(): if phase > 1: mark(c.position, 460.0, 1.8, 1.7, {"block": true, "push": 260.0, "el": "earth"})); end(3.8 if phase == 1 else 5.4, 2.2)
	func sink() -> void: start("sink"); wind(0.7, 0.01); for i in 1 if phase == 1 else 2: at(0.7 + i * 2.8, func(): burrow(50.0, 1.85, 1.7, Color("e8d0a0"), {"pace": 94.0, "push": 300.0}, func(p): w.shake = 7.0; at(0.14, func(): jab(0.3)); for k in 6: lane(p, Vector2.RIGHT.rotated(k * TAU / 6.0), 150.0, 9.0, 0.7, 0.9))); end(3.1 if phase == 1 else 5.9, 2.4)
	func hands() -> void: start("hands"); wind(0.8, 0.01); for i in 5: at(0.5 + i * 0.55, func(): var q := yp(0.35); mark(q, 27.0, 0.95, 1.2, {"net": 0.7, "el": "earth"}); jab(0.2)); end(4.1, 1.5)
	func sun() -> void: start("sun"); at(0.0, func(): hop(home, 0.7, 3.0)); at(0.75, func(): wind(1.0, 0.01); var a := randf() * TAU; var way := 0.45 if randf() < 0.5 else -0.45; for i in 2: beam(home, Vector2.RIGHT.rotated(a + i * PI), 215.0, 9.0, 1.05, 5.4, way, 1.2, "fire", {"me": true})); at(1.8, func(): keep(5.3)); at(2.6, func(): columns(2)); end(7.3, 2.2)
	func ended() -> void: hide(false)

# ================================================================== the barrens
class Skullhewer extends BossFight:
	## He digs, and his diggers come up. An open grave holds whoever steps in it: that goes for his own as well.
	var graves: Array = []
	func setup() -> void: stand = 54.0; graves.clear()
	func dig(q: Vector2) -> void: pool(q, 19.0, 26.0, "bone", 0.0, 1.2); graves.append(q)
	func tock(_dt: float) -> void:
		for g in guests:
			if not is_instance_valid(g) or g.state == g.S_DEAD or g.inst.has("ward"): continue
			for q in graves.duplicate():
				if g.position.distance_to(q) < 15.0:                  # back in the ground: the grave is filled, and he feels it
					graves.erase(q); c.extra = c.extra.filter(func(e): return not (String(e.kind) == "pool" and String(e.look) == "bone" and e.pos == q)); FxSheet.play(w.floor_fx, "dust_big", q, "sand"); g._die_now(); c.hp = maxf(c.hp - c.max_hp * 0.03, c.max_hp * 0.01); if graves.is_empty() and phase > 0 and not busy: daze(3.0)
					break
	func next() -> void:
		match turn(["dig", "shovel", "skulls", "shovel"] if phase == 1 else ["dig", "wake", "shovel", "skulls", "shovel"]):
			"dig": digs(3 if phase == 1 else 4)
			"skulls": skulls()
			"wake": wake()
			_: shovel()
	func digs(n: int) -> void: start("dig"); wind(0.6, 0.01); for i in n: at(0.5 + i * 0.35, func(): c.strike_t = 0.2; var q := inner(home + Vector2.RIGHT.rotated(i * TAU / n + step_n * 0.7) * Vector2(rx, ry) * 0.5, 0.85); mark(q, 19.0, 0.8, 0.6, {"el": "earth", "cb": func(e): dig(e.pos)})); at(1.0 + n * 0.35, func(): call_in(G.zone_foe("barrens", "f1"), 2, 3)); end(1.5 + n * 0.35, 0.9)
	func shovel() -> void: start("shovel"); wind(0.7); at(0.0, func(): fan(c.position, c.dir, 1.2, 58.0, 0.7, 1.0, {"blade": true, "aim": true, "el": "", "push": 200.0})); at(0.7, func(): strike(0.2)); at(1.0, func(): wind(0.85); lane(c.position, c.dir, 92.0, 15.0, 0.85, 1.6, {"aim": true})); at(1.85, func(): strike(0.35); w.shake = 5.0); end(2.2, 1.9)
	func skulls() -> void: start("skulls"); wind(0.7); for i in 3: at(0.6 + i * 0.55, func(): c.strike_t = 0.2; roll(c.position + toward() * 16.0, toward(0.2).rotated((i - 1) * 0.35), 165.0, 8.0, 3.4, 0.8, "skull")); end(2.6, 1.2)
	func wake() -> void:                                             # hands come up out of every grave still open
		start("wake"); wind(0.9, 0.01); cry(1.0); at(0.3, func(): for q in graves: mark(q, 40.0, 1.0, 1.1, {"net": 0.8, "el": "shadow"}); if graves.is_empty(): mark(yp(), 34.0, 0.9, 1.0, {"el": "shadow"})); at(1.3, func(): strike()); at(1.4, func(): for q in graves: shot((yp(0.2) - q).normalized(), 135.0, 0.7, "bone", q)); end(2.4, 1.3)

class Gravejaw extends BossFight:
	## A hound that buries its bones and comes back for them. A bone it eats is a wound healed: dig them up before it does.
	func setup() -> void: stand = 72.0; bury(3)
	func bury(n: int) -> void: for i in n: if things("bone_pile").size() < 4: thing("bone_pile", inner(rim(randf() * TAU, randf_range(0.4, 0.75)), 0.85), 0.012, func(): if on and not over: w.fx("sparkle", 8, c.position, 0, Color("e8e0d0"), 16.0))
	func next() -> void:
		match turn(["chain", "howl", "fetch", "chain", "bury"] if phase == 1 else ["ghosts", "chain", "fetch", "howl", "ghosts", "bury"]):
			"howl": howl()
			"fetch": fetch()
			"bury": start("bury"); wind(0.8, 0.01); at(0.8, func(): strike(); bury(2)); end(1.2, 1.1)
			"ghosts": ghosts()
			_: chain(2 if phase == 1 else 3)
	func chain(n: int) -> void: start("chain"); for i in n: at(i * 0.95, func(): wind(0.6 if i > 0 else 0.8); lane(c.position, c.dir, 200.0, 14.0, 0.6 if i > 0 else 0.8, 0.0, {"dry": true, "aim": true})); at((0.8 if i == 0 else 0.6) + i * 0.95, func(): run(c.dir, 200.0, 430.0, 1.1)); end(n * 0.95 + 0.7, 1.7)
	func howl() -> void: start("howl"); wind(0.9, 0.01); cry(1.0); for i in 3: at(0.8 + i * 0.6, func(): jab(0.4); var q := rim(randf() * TAU, 0.98); lane(q, (yp(0.2) - q).normalized(), 380.0, 13.0, 0.85, 1.0, {"el": "shadow"})); end(2.9, 1.3)
	func fetch() -> void:                                            # it goes for a bone, straight there; what is in the way is in the way
		start("fetch"); var B := things("bone_pile"); if B.is_empty(): at(0.0, func(): opening(2.4); cry(0.4)); end(2.4); return
		var b = B[randi() % B.size()]; var q := Vector2(b.position); at(0.0, func(): c.state = c.S_WINDUP; c.wind = 0.0; c.wind_total = 1.1; turn_rate = 0.001; c.dir = (q - c.position).normalized(); c.view = c.way_to(c.dir); lane(c.position, c.dir, c.position.distance_to(q), 14.0, 1.1, 0.0, {"dry": true}))
		at(1.1, func(): run(c.dir, c.position.distance_to(q), 330.0, 1.2, func(): eat(b))); end(2.6, 1.6)
	func eat(b) -> void: if is_instance_valid(b) and b.state != b.S_DEAD: b.on_break = Callable(); guests.erase(b); b._die_now(); c.hp = minf(c.max_hp * (float(cuts[phase - 2]) if phase > 1 else 1.0), c.hp + c.max_hp * 0.05); show("h", 0.3); w.number(c.position + Vector2(0, -c.radius - 8), "+", Color("8af0a0"))
	func ghosts() -> void: start("ghosts"); wind(0.8, 0.01); cry(0.8); at(0.8, func(): keep(2.6)); for r in 3: at(0.4 + r * 0.95, func(): var a := randf() * TAU; for i in 4: var q := rim(a + i * PI * 0.5, 0.95); lane(q, (yp(0.25) - q).normalized(), 400.0, 10.0, 0.95, 0.9, {"el": "shadow"})); at(3.4, func(): wind(0.5)); end(3.9, 1.4)

class OssuaryWalker extends BossFight:
	## A chapel of bones on four legs. When a leg goes into the ground it stays there a while: break it. Every leg gone slows it, and the fourth brings it down.
	var gone := 0
	func setup() -> void: stand = 70.0; gone = 0; plate = 0.55
	func leg(q: Vector2) -> void:
		var L = thing("lm_bone_ribs" if false else "spikes", q, 0.02, Callable()); L.set_meta("till", clock + 4.6); L.on_break = func(): if on and not over: gone += 1; w.shake = 5.0; c.hp = maxf(c.hp - c.max_hp * 0.025, c.max_hp * 0.01); if gone >= 4: gone = 0; daze(5.0)
	func tock(_dt: float) -> void: for L in things("spikes"): if clock > float(L.get_meta("till", 1e9)): L.on_break = Callable(); guests.erase(L); L._die_now()
	func next() -> void:
		match turn(["stab", "cage", "stab", "scuttle"] if phase == 1 else (["raise", "stab", "cage", "scuttle", "stab"] if phase == 2 else ["cage", "rain", "stab", "scuttle", "raise", "stab"])):
			"cage": cage()
			"scuttle": scuttle()
			"raise": start("raise"); wind(1.0, 0.01); cry(1.0); at(1.0, func(): strike(); call_in(G.zone_foe("barrens", "f1"), 2, 3)); end(1.4, 1.2)
			"rain": rain()
			_: stab()
	func stab() -> void:                                             # four legs, four stabs, each where you will be; the ones that stick can be broken
		start("stab"); wind(1.25)
		for i in 4: at(0.5 + i * 0.6, func(): mark(yp(0.3), 20.0, 0.8, 1.2, {"el": "", "cb": func(e): w.shake = 3.0; leg(e.pos)})); at(1.27 + i * 0.6, func(): pose = "stab" if i % 2 == 0 else "stab2"; jab(0.2); show("h", 0.58))
		end(3.6, 1.6)
	func cage() -> void:                                             # three rings of bone round you, each with one way out
		start("cage"); wind(0.8, 0.01); at(0.8, func(): keep(2.4)); at(0.4, func(): var q := yp(); for s in 3: var rr: float = [88.0, 58.0, 30.0][s]; var n: int = [15, 10, 6][s]; var open := randi() % n; for i in n: if i != open and i != (open + 1) % n: mark(inner(q + Vector2.RIGHT.rotated(i * TAU / n) * rr, 0.98), 16.0, 0.85, 1.0, {"wait": s * 0.75, "el": "shadow"})); end(3.4, 1.5)
	func scuttle() -> void: start("scuttle"); for i in 2: at(i * 1.6, func(): wind(0.85); lane(c.position, c.dir, 300.0, 22.0, 0.85, 0.0, {"dry": true, "aim": true})); at(0.85 + i * 1.6, func(): run(c.dir, 300.0, 330.0, 1.3, Callable(), {"each": func(p): mark(p + c.dir.orthogonal() * 26.0, 14.0, 0.6, 0.7, {"el": ""}); mark(p - c.dir.orthogonal() * 26.0, 14.0, 0.6, 0.7, {"el": ""}), "gap": 40.0})); end(3.4, 1.6)
	func rain() -> void: start("rain"); wind(0.9, 0.01); at(0.9, func(): keep(3.1)); for i in 4: at(0.5 + i * 0.8, func(): var open := randi() % 6; rows(i % 2 == 0, 7, 12.0, 0.9, 0.9, [open, open + 1], {"el": "shadow"})); end(4.2, 1.6)
