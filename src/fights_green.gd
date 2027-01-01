class_name FightsGreen
## 1.7.0: the bosses of Greenmeadow, Thornwood and Emberleaf.

# ================================================================== Greenmeadow
class Nettlegrin extends BossFight:
	## A trapper. He throws snares and charges behind them: lead his charge over a snare and he is caught in it himself.
	func setup() -> void: stand = 58.0
	func next() -> void:
		var near := dist() < 60.0
		match turn(["snares", "cuts", "volley", "snares", "cuts"] if phase == 1 else ["ring", "cuts", "snares", "volley"]):
			"snares": snares(1 if phase == 1 else 2)
			"volley": volley()
			"ring": ring()
			_:
				if near: cuts3()
				else: lunge()
	func cuts3() -> void:                                            # left, right, and a heavy one down the middle
		start("cuts"); wind(0.55); at(0.0, func(): fan(c.position, c.dir.rotated(0.35), 0.95, 46.0, 0.55, 0.9, {"blade": true}))
		at(0.55, func(): strike(0.2)); at(0.75, func(): wind(0.4); fan(c.position, c.dir.rotated(-0.35), 0.95, 46.0, 0.4, 0.9, {"blade": true}))
		at(1.15, func(): strike(0.2)); at(1.4, func(): wind(0.7); lane(c.position, c.dir, 84.0, 11.0, 0.7, 1.5, {"push": 240.0})); at(2.1, func(): strike(0.35); w.shake = 4.0); end(2.4, 1.5)
	func lunge() -> void:
		start("lunge"); wind(0.7); at(0.35, func(): lane(c.position, c.dir, 120.0, 10.0, 0.35, 0.0, {"dry": true})); at(0.7, func(): run(c.dir, 120.0, 330.0, 1.1, func(): strike(0.25))); end(1.4, 0.9)
	func snares(charges: int) -> void:
		start("snares"); wind(0.5); at(0.5, func(): strike(0.25); throw_snares(5 if phase == 1 else 6))
		at(1.5, func(): paw())
		for i in charges:
			at(2.4 + i * 1.5, func(): run(c.dir, 300.0, 300.0, 1.3, Callable(), {"each": tangled, "gap": 6.0}))
			if i + 1 < charges: at(3.2 + i * 1.5, func(): paw())
		end(3.5 + (charges - 1) * 1.5, 1.0)
	func paw() -> void: wind(0.9); lane(c.position, c.dir, 300.0, 12.0, 0.9, 0.0, {"dry": true, "aim": true})
	func throw_snares(n: int) -> void:
		var mid := c.position.lerp(yp(0.3), 0.6)
		for i in n:
			var q := inner(yp(0.4) if i == 0 else mid + Vector2.RIGHT.rotated(i * TAU / (n - 1) + 0.5) * Vector2(66, 48).length() * 0.8, 0.88)
			mark(q, 17.0, 0.8, 0.3, {"net": 0.9, "el": "", "cb": func(e): pool(e.pos, 17.0, 11.0, "web", 0.0, 0.8)})
	func tangled(p: Vector2) -> void:
		for e in c.extra:
			if String(e.kind) == "pool" and p.distance_to(e.pos) < float(e.r) + 4.0:
				c.extra.erase(e); daze(3.2); FxSheet.play(w.fx_root, "leaves", c.position + Vector2(0, -8), "straw"); return
	func volley() -> void:                                           # a jump back, then three fans of bolts, the gaps in one where the bolts of the last were
		start("volley"); at(0.0, func(): hop(c.position - toward() * 70.0, 0.4, 16.0)); at(0.5, func(): wind(0.6))
		for i in 3: at(1.1 + i * 0.5, func(): face_you(); strike(0.2); spread(5 if i % 2 == 0 else 4, 1.1, 135.0, 0.7, "arrow"))
		end(2.6, 1.0)
	func ring() -> void:                                             # snares all round you but for one way out, and his friends
		start("ring"); wind(0.8); at(0.0, func(): cry()); at(0.8, func():
			strike(0.3); var q := yp(); var gap := randi() % 9
			for i in 9:
				if i != gap: mark(inner(q + Vector2.RIGHT.rotated(i * TAU / 9.0) * 52.0, 0.93), 17.0, 0.9, 0.3, {"net": 0.9, "cb": func(e): pool(e.pos, 17.0, 10.0, "web", 0.0, 0.8)}))
		at(1.0, func(): call_in(G.zone_foe("meadow", "mA"), 2, 2)); at(2.0, func(): paw()); at(2.9, func(): run(c.dir, 300.0, 310.0, 1.3, Callable(), {"each": tangled, "gap": 6.0})); end(3.9, 1.1)

class Bristleback extends BossFight:
	## A boar the size of a cart, in a clearing with boulders. It charges until something stops it: let that be a boulder.
	func setup() -> void:
		stand = 74.0
		for q in [Vector2(-0.5, -0.38), Vector2(0.5, -0.42), Vector2(-0.56, 0.4), Vector2(0.54, 0.42), Vector2(0.0, -0.62)]: post(home + q * Vector2(rx, ry), "menhir1", 13.0)
	func next() -> void:
		if dist() < 52.0 and last != "tusks": tusks(); return
		match turn(["charge", "clods", "charge", "charge", "clods"] if phase == 1 else ["rampage", "clods", "stamp", "rampage"]):
			"clods": clods()
			"rampage": charge(3)
			"stamp": stamp()
			_: charge(1)
	func charge(n: int) -> void:
		start("charge")
		for i in n:
			at(i * 2.15, func(): wind(1.0 if i == 0 else 0.7); cry(0.5); lane(c.position, c.dir, 420.0, 17.0, 1.0 if i == 0 else 0.7, 0.0, {"dry": true, "aim": true}); FxSheet.play(w.floor_fx, "dust_big", c.position + Vector2(-c.face * 12.0, 2), FxDraw.ground_ramp(w, c.position)))
			at(i * 2.15 + (1.0 if i == 0 else 0.7), func(): run(c.dir, 420.0, 330.0, 1.5, Callable(), {"crash": crash, "each": mud if phase > 1 else Callable(), "gap": 26.0, "shove": 340.0}))
		end((n - 1) * 2.15 + 2.5, 1.2)
	func mud(p: Vector2) -> void: pool(p, 15.0, 6.0, "tar", 0.0, 1.0)
	func crash(o) -> void:
		if o != null: daze(3.6)                                       # head first into a boulder
		else: drop_move(); busy = true; opening(1.0); at(1.0, func(): busy = false)
	func tusks() -> void:                                            # a hook in front, then a kick behind
		start("tusks"); wind(0.6); at(0.0, func(): fan(c.position, c.dir, 1.0, 58.0, 0.6, 1.1, {"blade": true, "push": 260.0})); at(0.6, func(): strike(0.25))
		at(0.85, func(): pose = "kick"; c.state = c.S_WINDUP; c.wind = 0.0; c.wind_total = 0.55 / tempo; turn_rate = 0.01; show("w", 0.55 / tempo); fan(c.position, -c.dir, 0.8, 58.0, 0.55, 1.0, {"push": 300.0})); at(1.4, func(): strike(0.2)); end(1.7, 0.9)
	func clods() -> void:                                            # it digs, and the turf comes down on you: keep moving
		start("clods"); wind(0.6, 0.01)
		for i in (5 if phase == 1 else 7): at(0.6 + i * 0.32, func(): jab(0.2); mark(yp(0.5), 22.0, 0.75, 0.9, {"el": "earth"}))
		end(3.0 if phase == 1 else 3.7, 0.8)
	func stamp() -> void:                                            # it rears and stamps: rings roll out, and new boulders are shaken loose
		start("stamp"); wind(1.2, 0.01); at(0.0, func(): mark(c.position, 54.0, 1.2, 1.3); brim(1.2, "earth", ways(3, 0.4), 62.0)); at(1.2, func():      # 1.28.0: you see the ring, and its ways through, before it rolls
			strike(0.4); w.shake = 6.0; pour(115.0, 260.0)
			for i in 2:
				if posts.size() < 4: var q := inner(home + Vector2.RIGHT.rotated(randf() * TAU) * Vector2(rx, ry) * 0.55, 0.8); mark(q, 18.0, 1.1, 1.0, {"cb": func(e): post(e.pos, "menhir1", 13.0)}))
		at(1.9, func(): strike(0.3); fissures(3, 1.0, 240.0)); end(3.0, 1.3)

class SlimeKing extends BossFight:
	## He bounds about and leaves himself all over the floor. Roused, he comes apart into his heirs (lumps of himself, no crown on them); at the last he goes up, and comes down as the sky.
	var heirs: Array = []
	func setup() -> void: stand = 90.0; strikes_as = "slime"
	func next() -> void:
		match turn(["bounce", "spit", "bounce", "belly"] if phase == 1 else (["bounce", "wave", "spit", "belly"] if phase == 2 else ["sky", "bounce", "wave", "sky", "spit"])):
			"bounce": bounce(3 if phase < 3 else 4)
			"spit": spit()
			"belly": belly()
			"wave": wave()
			"sky": sky()
	func bounce(n: int) -> void:
		start("bounce"); wind(0.6); c.perform("crouch")
		for i in n:
			at(0.6 + i * 0.95, func():
				var q := inner(c.position + (yp(0.45) - c.position).limit_length(130.0), 0.85); mark(q, 32.0 + c.radius * 0.5, 0.72, 1.2, {"push": 200.0}); hop(q, 0.72, 58.0, func(): splat(24.0); if i == n - 1: c.perform("splat")))
		end(0.6 + n * 0.95 + 0.1, 1.5)
	func splat(r: float) -> void: pool(c.position, r, 9.0, "slime", 0.0 if phase == 1 else 0.25, 1.2); w.shake = 4.0; Sfx.play("goo", 0.8)
	func spit() -> void:                                             # he swells, and spits gobs that come down round you and stay
		start("spit"); wind(0.9, 0.01); c.perform("loom"); at(0.88, func(): c.perform(""))
		for i in (3 if phase < 3 else 4): at(0.9 + i * 0.55, func(): c.strike_t = 0.25; for k in 2: var q := inner(yp(0.25) + (Vector2.ZERO if k == 0 else Vector2.from_angle(randf() * TAU) * 60.0), 0.95); mark(q, 20.0, 0.9, 0.9, {"cb": func(e): pool(e.pos, 18.0, 5.0, "slime", 0.2, 1.1)}))
		end(3.0, 1.1)
	func belly() -> void:                                            # close in and he sits on you: a wide slam with a hollow just under him
		start("belly"); at(0.0, func(): hop(c.position + toward() * minf(60.0, dist() * 0.7), 0.5, 20.0)); at(0.55, func(): wind(1.1, 0.01); c.perform("loom"); band(c.position, 30.0, 86.0, 1.1, 1.5, {"push": 260.0}))
		at(1.65, func(): strike(0.4); w.shake = 6.0; splat(34.0); c.perform("splat")); end(2.3, 1.7)
	func wave() -> void:                                             # two rings of slime, each with two ways through. 1.28.0: each stands round him first: step in close to him, or go and stand before a way through
		start("wave"); var a := randf() * TAU
		for i in 2:
			at(i * 1.95, func(): wind(1.5, 0.01); c.perform("crouch"); brim(1.45, "slime", ways(2, 0.42, a + i * 1.9)))
			at(1.17 + i * 1.95, func(): c.perform("hop", 0.28 / tempo, 26.0)); at(1.45 + i * 1.95, func(): strike(0.4); c.perform("splat"); Sfx.play("goo", 0.8); w.shake = 3.0; pour(100.0, 280.0))
		end(4.1, 1.2)
	func sky() -> void:                                              # gone up; his shadow hunts you; and down
		start("sky"); wind(0.7, 0.01); c.perform("crouch"); at(0.7, func(): leap(3))
	func leap(more: int) -> void:                                    # 1.13.2: he comes down, splats, gathers himself where you can hit him, and springs up again
		soar(44.0, 1.55, 1.6, {"push": 260.0}, func(p): land(p); landed(more - 1))
	func landed(more: int) -> void:
		if more <= 0: end(0.55, 2.4); return
		at(0.62, func(): c.perform("crouch")); at(0.9, func(): leap(more))
	func land(p: Vector2) -> void: w.shake = 7.0; Sfx.play("goo", 1.0); pool(p, 30.0, 8.0, "slime", 0.25, 1.2); spread(3, 0.7, 120.0, 0.6, "goo")
	func roused(ph: int) -> void:
		at(1.5, func(): split(1 + ph))
	func split(n: int) -> void:
		## He comes apart. Each heir that dies takes a piece of him with it; each that is left after a while goes back and mends him.
		start("split"); heirs.clear(); still = true; hide(true); Sfx.play("goo", 1.0); FxSheet.blast(w, c.position, 50.0, "slime"); w.shake = 5.0
		for i in n:
			var h = w.spawn_creature({"sp": "gloom_slime", "v": 1, "mods": ["giant"], "lvl": int(c.inst.lvl), "art": "heirs/slime", "shot": "goo"}, inner(c.position + Vector2.RIGHT.rotated(i * TAU / n) * 62.0, 0.8))
			h.aggro = true; h.kit_owner = c; h.max_hp = c.max_hp * 0.055; h.hp = h.max_hp; heirs.append(h); guests.append(h)
		for i in 6: at(2.4 + i * 2.4, func(): if not heirs.is_empty(): for k in phase: mark(yp(0.3 * k) + Vector2(randf_range(-30, 30), randf_range(-24, 24)) * k, 20.0, 0.9, 0.8, {"wait": k * 0.2}))
		at(16.0, func(): merge())
	func merge() -> void:
		still = false; heirs = heirs.filter(func(h): return is_instance_valid(h) and h.state != h.S_DEAD); var mid := home
		if not heirs.is_empty():
			mid = Vector2.ZERO
			for h in heirs: mid += h.position / heirs.size(); w.puff(h.position, 8, c.ELEM_COL[c.sp.element], 14.0, 0.4); w.creatures.erase(h); h.queue_free()
			c.hp = minf(c.max_hp * float(cuts[phase - 2]), c.hp + c.max_hp * 0.05 * heirs.size())
		var clean := heirs.is_empty(); heirs.clear(); queue.clear(); hide(false); c.position = inner(mid, 0.8); w.shake = 5.0; FxSheet.blast(w, c.position, 50.0, "slime"); Sfx.play("goo", 1.0); busy = false
		if clean: daze(3.4); c.perform("rise")                                           # all his heirs are dead: he comes back in no state to fight
		else: rest_t = 0.8; c.perform("rise")
	func tock(_dt: float) -> void:
		if last == "split" and not heirs.is_empty() and heirs.all(func(h): return not is_instance_valid(h) or h.state == h.S_DEAD): merge()
	func ended() -> void: hide(false); still = false

# ================================================================== Thornwood
class Briarback extends BossFight:
	## A warlord with two war drums. While a drum beats, his warband keeps coming; break the drums. His leap leaves brambles where he lands.
	func setup() -> void: stand = 48.0; drums()
	func drums() -> void:
		for s in [-1.0, 1.0]: thing("war_drum", rim(-PI * 0.5 + s * 0.95, 0.72), 0.07, func(): w.shake = 5.0; if on and not over: daze(2.4))
	var beat := 4.0
	func tock(dt: float) -> void:
		beat -= dt
		if beat <= 0.0:
			beat = 14.0
			for d in things("war_drum"):
				w.fx("ring", 5, d.position + Vector2(0, -20), 0, Color("ff9a4a"), 16.0, 2.0); Sfx.play("thud", 0.8)
			if not things("war_drum").is_empty(): call_in(G.zone_foe("forest", "f1"), 1 if phase == 1 else 2, 3)
	func roused(_ph: int) -> void: at(1.4, func(): if things("war_drum").is_empty(): drums())
	func next() -> void:
		match turn(["whirl", "leap", "hedge", "whirl", "leap"] if phase == 1 else ["leap", "whirl", "hedge", "whirl"]):
			"whirl": whirl()
			"leap": leaps(1 if phase == 1 else 2)
			_: hedge()
	func whirl() -> void:                                            # three turns of the axe, each a step nearer: keep backing off, then go in
		start("whirl"); wind(0.8)
		for i in 3 if phase == 1 else 4:
			at(0.25 + i * 0.7, func(): mark(c.position + toward() * 26.0, 42.0 + c.radius * 0.4, 0.65, 1.0, {"el": "", "push": 220.0})); at(0.9 + i * 0.7, func(): run(toward(), 34.0, 220.0, 0.0); c.strike_t = 0.3; FxSheet.blow(w, "slash", c.position + Vector2(0, -8), c.dir, "nature", true))
		end(3.1 if phase == 1 else 3.8, 1.7)
	func leaps(n: int) -> void:
		start("leap"); wind(0.7)
		for i in n: at(0.7 + i * 1.2, func(): var q := yp(0.35); mark(q, 38.0, 0.9, 1.3, {"push": 240.0}); hop(q, 0.9, 44.0, func(): thorns(c.position, i == n - 1)))
		end(0.7 + n * 1.2 + 0.1, 1.7 if n == 1 else 2.4)
	func thorns(p: Vector2, last_one: bool) -> void:
		pool(p, 26.0, 6.0, "bramble", 0.25, 0.8)
		if last_one: fissures(3, 1.2, 170.0, "nature", 0.7, p)
	func hedge() -> void:                                            # brambles run out in lines from him, and stay: the ground is cut up into slices
		start("hedge"); wind(0.9, 0.01); var a0 := randf() * TAU; var n := 5 if phase == 1 else 6
		at(0.0, func(): for i in n: lane(c.position, Vector2.RIGHT.rotated(a0 + i * TAU / n), 190.0, 7.0, 0.95, 1.0))
		at(1.0, func(): c.strike_t = 0.3; for i in n: for k in 3: pool(inner(c.position + Vector2.RIGHT.rotated(a0 + i * TAU / n) * (40.0 + k * 50.0), 0.95), 11.0, 5.0, "bramble", 0.3, 0.8))
		at(1.7, func(): wind(0.7); fan(c.position, c.dir, 0.55, 110.0, 0.7, 1.2, {"push": 260.0})); at(2.4, func(): strike()); end(2.8, 1.3)

class Broodmother extends BossFight:
	## She lays, she hides, she drops. Break the eggs before they hatch; watch the shadows on the ground when she goes up.
	func setup() -> void: stand = 66.0; strikes_as = "web"; plant(3, 0.72, "brood_web", 11.0, 2, 0.5)
	func lay(n: int) -> void:
		for i in n:
			var q := inner(c.position + Vector2.RIGHT.rotated(randf() * TAU) * randf_range(60.0, 110.0), 0.85); var born := clock; var egg = thing("brood_egg", q, 0.009, Callable(), "raise")
			egg.set_meta("hatch", born + 8.0)
	func tock(_dt: float) -> void:
		for e in things("brood_egg"):
			if clock > float(e.get_meta("hatch", 1e9)):
				var at_ := Vector2(e.position); e.on_break = Callable(); guests.erase(e); e._die_now()
				for k in 2: var s = w.spawn_creature(G.make_inst("thorn_spider", maxi(1, int(c.inst.lvl) - 2), 1.0), at_ + Vector2(k * 14 - 7, 0)); s.aggro = true; s.kit_owner = c; guests.append(s)
	func next() -> void:
		if last == "pounce" and dist() < 60.0 and randf() < 0.6: legs(); return
		match turn(["web", "pounce", "legs", "eggs", "drop", "pounce"] if phase == 1 else ["threads", "eggs", "drop", "web", "pounce", "legs"]):
			"web": web()
			"eggs": eggs()
			"drop": drop(3 if phase == 1 else 4)
			"threads": threads()
			"legs": legs()
			_: pounce()
	func pounce() -> void: start("pounce"); wind(0.8); at(0.4, func(): var q := yp(0.4); mark(q, 36.0, 0.95, 1.3, {"push": 180.0}); at(0.4, func(): hop(q, 0.5, 26.0, func(): strike()))); end(1.6, 1.3)
	func legs() -> void:                                             # six quick jabs, left and right by turns, walking toward you
		start("legs"); wind(0.55)
		for i in 6: at(0.3 + i * 0.32, func(): lane(c.position, toward().rotated(0.34 if i % 2 else -0.34), 78.0, 9.0, 0.45, 0.8, {"dry": true})); at(0.75 + i * 0.32, func(): pose = "legs2" if i % 2 else "legs"; jab(0.18); FxSheet.blow(w, "stab", c.position + Vector2(0, -10) + toward() * 20.0, toward(), "nature"))
		end(3.0, 1.2)
	func web() -> void:
		start("web"); wind(0.7)
		at(0.7, func(): strike(); spread(5, 1.3, 120.0, 0.5, "web"); for i in 5: var q := inner(yp(0.2) + Vector2.RIGHT.rotated(i * TAU / 5.0) * (0.0 if i == 0 else 60.0), 0.9); mark(q, 22.0, 0.8, 0.3, {"slow": 2.0, "el": "", "cb": func(e): pool(e.pos, 22.0, 10.0, "web", 0.0, 0.7)}))
		end(1.9, 0.8)
	func eggs() -> void: start("eggs"); wind(1.0, 0.01); at(1.0, func(): strike(); lay(2 if phase == 1 else 3)); end(1.5, 1.2)
	func drop(n: int) -> void:
		start("drop"); wind(0.6, 0.01)
		for i in n: at(0.6 + i * 2.05, func(): soar(38.0, 1.4, 1.4, {"follow": 0.4, "pace": 100.0, "push": 200.0}, func(_p): w.shake = 5.0; c.strike_t = 0.3; Sfx.play("thud", 0.9)))      # 1.13.2: seen to go up and to come down, and a moment on the ground in between
		end(0.6 + n * 2.05, 2.0)
	func threads() -> void:                                          # silk from wall to wall, and she runs along it: be in a gap between two threads
		start("threads"); at(0.0, func(): hop(home, 0.5, 30.0)); at(0.55, func(): wind(0.9, 0.01)); var a0 := randf() * PI
		at(0.6, func(): for i in 6: lane(home, Vector2.RIGHT.rotated(a0 + i * TAU / 6.0), 185.0, 9.0, 0.9, 0.7, {"slow": 2.0}))
		for i in 3: at(1.9 + i * 1.1, func(): var d := Vector2.RIGHT.rotated(a0 + (i * 2 + 1) * TAU / 6.0); c.position = rim(d.angle(), 0.88); lane(c.position, -d, rx * 1.7, 15.0, 0.6, 0.0, {"dry": true}); c.dir = -d); at(2.5 + i * 1.1, func(): run(c.dir, rx * 1.65, 620.0, 1.2))
		end(5.4, 1.7)

class HollowStag extends BossFight:
	## A dead stag and its herd. The herd runs in lanes and one lane is always empty; the stag itself charges, and breaks its horns on the old stones.
	func setup() -> void: stand = 84.0; stones()
	func stones() -> void: for i in 4: if posts.size() < 4: post(rim(PI * 0.25 + i * PI * 0.5, 0.56), "standing_stone", 10.0)
	func roused(ph: int) -> void: at(1.3, func(): stones()); if ph == 3: at(1.4, func(): call_in("moss_wolf", 2, 2))
	func next() -> void:
		match turn(["charge", "herd", "sweep", "charge"] if phase == 1 else (["herd", "charge", "three", "sweep", "charge"] if phase == 2 else ["moon", "three", "charge", "herd", "charge"])):
			"herd": herd(2 if phase == 1 else 3)
			"three": three()
			"moon": moon()
			"sweep": sweep()
			_: charge()
	func charge() -> void:
		start("charge"); wind(1.0); cry(0.6); lane(c.position, c.dir, 420.0, 16.0, 1.0, 0.0, {"dry": true, "aim": true})
		at(1.0, func(): run(c.dir, 420.0, 350.0, 1.5, Callable(), {"crash": func(o): if o != null: daze(3.4); FxSheet.play(w.fx_root, "soul", o.pos, "magic_teal"), "shove": 320.0})); end(2.6, 1.1)
	func herd(n: int) -> void:                                       # the herd: seven lanes, one empty, then the other way, one empty
		start("herd"); wind(0.7, 0.01); cry(0.8)
		for i in n: at(0.3 + i * 1.35, func(): var open := randi() % 6; rows(i % 2 == 0, 7, 13.0, 1.05, 1.0, [open, open + 1], {"el": "water", "push": 200.0}); Sfx.play("dash", 0.5))
		end(0.6 + n * 1.35 + 0.3, 1.0)
	func sweep() -> void:                                            # antlers low, twice, then it rears and stamps
		start("sweep"); wind(0.6); at(0.0, func(): fan(c.position, c.dir, 1.15, 62.0, 0.6, 1.1, {"blade": true, "push": 240.0})); at(0.6, func(): strike(0.2)); at(0.85, func(): wind(0.5); fan(c.position, c.dir, 1.15, 62.0, 0.5, 1.1, {"blade": true, "push": 240.0}))
		at(1.35, func(): strike(0.2)); at(1.6, func(): pose = "sweep3"; wind(0.8, 0.01); mark(c.position, 58.0, 0.8, 1.4)); at(2.4, func(): strike(0.4); fissures(3, 1.0, 230.0, "nature", 0.8)); end(2.8, 1.6)
	func three() -> void:                                            # three stags at the edge of the trees. Only one casts a shadow: it is the one that hits, and the one to hit
		start("three"); wind(0.6, 0.01); at(0.6, func(): hide(true); w.puff(c.position, 16, Color("9af0d0"), 26.0, 0.6))
		at(1.0, func():
			var a := randf() * TAU; var real := randi() % 3
			for i in 3:
				var q := rim(a + i * TAU / 3.0, 0.86); var d: Vector2 = (yp(0.3) - q).normalized(); lane(q, d, 400.0, 14.0, 1.25, 0.0 if i == real else 0.9, {"dry": i == real, "el": "water"})
				if i == real: c.position = q; c.dir = d; c.view = c.way_to(d); hide(false); c.state = c.S_WINDUP; c.wind = 0.0; c.wind_total = 1.25; turn_rate = 0.001; show("w", 1.25))
		at(2.25, func(): run(c.dir, 420.0, 370.0, 1.5, Callable(), {"crash": func(o): if o != null: daze(3.4)})); end(3.8, 1.4)
	func moon() -> void:                                             # the wood goes dark, and the moon finds three places: stand in one
		start("moon"); at(0.0, func(): hop(home + Vector2(0, -30), 0.5, 20.0)); at(0.55, func(): wind(1.9, 0.01); cry(1.0)); at(0.6, func(): var a := randf() * TAU; shelter([rim(a, 0.62), rim(a + TAU / 3.0, 0.5), rim(a + TAU * 2.0 / 3.0, 0.62)], 25.0, 1.9, 1.8, {"el": "shadow"}))
		at(2.5, func(): strike(0.4)); at(3.0, func(): var open := randi() % 6; rows(true, 7, 13.0, 1.0, 1.0, [open, open + 1], {"el": "water"})); end(4.2, 1.6)
	func ended() -> void: hide(false)

# ================================================================== Emberleaf
class MillerGrist extends BossFight:
	## A miller with a scythe, and a millstone that never stops rolling. He throws flour; flour in the air burns.
	var clouds: Array = []
	func setup() -> void: stand = 52.0; stone(); plant(3, 0.6, "d_sacks", 9.0, 1, 0.3)
	func stone() -> void: roll(rim(randf() * TAU, 0.7), Vector2.RIGHT.rotated(randf() * TAU), 92.0, 10.0, 999.0, 1.0, "d_millstone", {"boss": func(o): if c.winded <= 0.0 and not busy: o.dir = -o.dir; daze(2.4)})
	func roused(_ph: int) -> void: at(1.4, func(): stone())
	func next() -> void:
		match turn(["reap", "flour", "whet", "reap", "flour"] if phase == 1 else ["flour", "reap", "rows", "whet", "flour"]):
			"flour": flour()
			"whet": whet()
			"rows": reap_rows()
			_: reap()
	func reap() -> void:                                             # three wide strokes, walking: get inside them or stay well out
		start("reap"); wind(0.7)
		for i in 3: at(0.05 + i * 0.75, func(): wind(0.6); band(c.position, 22.0, 66.0, 0.65, 1.1, {"el": ""})); at(0.7 + i * 0.75, func(): strike(0.2); FxSheet.blow(w, "slash", c.position + Vector2(0, -8), toward(), "", true); run(toward(), 26.0, 200.0, 0.0))
		end(2.7, 1.5)
	func flour() -> void:                                            # four sacks burst round you; then the torch
		start("flour"); wind(0.6); clouds.clear(); var n := 4 if phase == 1 else 6
		at(0.6, func(): strike(); for i in n: var q := inner(yp(0.5) + Vector2.RIGHT.rotated(i * 2.4) * (12.0 + i * 17.0), 0.9); clouds.append(q); mark(q, 12.0, 0.55 + i * 0.08, 0.0, {"el": "earth", "cb": func(e): pool(e.pos, 34.0, 2.6, "bone", 0.0, 0.0)}))
		at(1.9, func(): wind(0.6)); at(2.0, func(): for i in clouds.size(): mark(clouds[i], 36.0, 0.8, 1.3, {"el": "fire", "wait": i * 0.14, "push": 220.0})); at(2.6, func(): strike(); Sfx.play("shoot", 0.6)); end(3.6, 1.0)
	func whet() -> void:                                             # the scythe, thrown: it goes out, and it comes back
		start("whet"); wind(0.8); lane(c.position, c.dir, 230.0, 13.0, 0.8, 0.0, {"dry": true, "aim": true})
		at(0.8, func(): strike(); for s in ([0.0] if phase == 1 else [-0.3, 0.3]): var o := roll(c.position + c.dir * 16.0, c.dir.rotated(s), 260.0, 13.0, 1.9, 1.1, "d_cart", {"bounce": false}); scythe(o)); at(1.65, func(): for o in rollers: if o.has("blade"): o.dir = (c.position - o.pos).normalized()); end(2.7, 1.2)
	func scythe(o: Dictionary) -> void: o["blade"] = true; o.node.texture = DB.t("actors/wr_axe") if false else o.node.texture; o.node.visible = false; o["each"] = func(p): FxSheet.play(w.fx_root, "slash", p + Vector2(0, -6), "steel", {"dir": Vector2.RIGHT.rotated(float(o.age) * 14.0)}); o["gap"] = 12.0
	func reap_rows() -> void:                                        # the field is cut in rows: first the odd, then the even
		start("rows"); wind(0.9, 0.01); at(0.0, func(): rows(true, 6, 15.0, 1.0, 1.2, [1, 3, 5], {"el": "earth"})); at(1.05, func(): strike(0.2); rows(true, 6, 15.0, 0.95, 1.2, [0, 2, 4], {"el": "earth"})); at(2.0, func(): strike(0.3)); end(2.4, 1.6)

class BlackWing extends BossFight:
	## A crow as big as a barn door. She strikes from the air, at your shadow; the old scarecrows on the field are the only things she cannot see in time.
	func setup() -> void: stand = 100.0; crows()
	func crows() -> void: for i in 4: if posts.size() < 4: post(rim(PI * 0.25 + i * PI * 0.5, 0.55), "scarecrow_post", 9.0)
	func roused(_ph: int) -> void: at(1.3, func(): crows())
	func next() -> void:
		match turn(["dive", "quills", "dive", "murder"] if phase == 1 else ["dive", "murder", "gust", "dive", "quills"]):
			"quills": quills()
			"murder": murder()
			"gust": gust()
			_: dive(1 if phase == 1 else 3)
	func dive(n: int) -> void:
		start("dive")
		for i in n: at(i * 1.7, func(): wind(0.95 if i == 0 else 0.7); cry(0.7); lane(c.position, c.dir, 430.0, 15.0, 0.95 if i == 0 else 0.7, 0.0, {"dry": true, "aim": true})); at(i * 1.7 + (0.95 if i == 0 else 0.7), func(): run(c.dir, 430.0, 430.0, 1.4, Callable(), {"crash": func(o): if o != null: daze(3.4); FxSheet.play(w.fx_root, "leaves", o.pos, "straw"), "each": func(p): FxSheet.play(w.fx_root, "leaves", p + Vector2(0, -8), "shadow"), "gap": 40.0}))
		end((n - 1) * 1.7 + 2.2, 1.2)
	func quills() -> void:                                           # feathers in a turning fan: walk with it
		start("quills"); wind(1.25, 0.01); var a0 := toward().angle() - 0.9; var way := 1.0 if randf() < 0.5 else -1.0      # 1.28.0: three of them hang there first, and show which way they will turn; the rest come out of those
		at(0.0, func(): orbs(3, 1.25, {"a": a0, "look": "feather", "way": way, "stay": true}))
		for i in 18: at(1.25 + i * 0.09, func(): jab(0.15); var e := RingShot.of(c); if not e.is_empty(): e.a = a0 + i * 0.16 * way; orbs_shoot(125.0, 0.6))
		at(2.87, func(): RingShot.drop(c)); end(3.1, 1.0)
	func murder() -> void:                                           # the flock crosses in lanes, from one side and then the other
		start("murder"); wind(0.8, 0.01); cry(1.0); at(0.8, func(): keep(2.0 if phase == 1 else 3.1))
		for i in 2 if phase == 1 else 3: at(0.4 + i * 1.15, func(): var open := randi() % 5; rows(i % 2 == 0, 6, 14.0, 0.95, 0.9, [open], {"el": "shadow"}))
		end(3.0 if phase == 1 else 4.1, 1.0)
	func gust() -> void:                                             # her wings: you are blown toward the thorns, and quills come down the wind
		start("gust"); at(0.0, func(): hop(rim(-PI * 0.5, 0.75), 0.5, 40.0)); at(0.55, func(): wind(0.6)); at(1.1, func(): keep(3.1); gale(Vector2.DOWN, 62.0, 3.2)); for i in 5: at(1.4 + i * 0.55, func(): jab(0.2); for k in 7: if (k + i) % 3 != 0: shot(Vector2.DOWN, 130.0, 0.7, "feather", rim(-PI * 0.5 + (k - 3) * 0.3, 0.86))); end(4.6, 1.8)

class HarvestWarden extends BossFight:
	## He goes in a swirl of leaves and is behind you. Later he stands among his scarecrows, and only one of them breathes.
	func setup() -> void: stand = 60.0
	func roused(ph: int) -> void: at(1.5, func(): guise()); if ph == 3: at(1.4, func(): for i in 5: pool(rim(i * TAU / 5.0 + 0.4 + (i % 2) * 0.35, 0.84), 20.0, 600.0, "fire", 0.5, 0.0))      # (five patches: not a ring)
	func next() -> void:
		match turn(["behind", "leaves", "rows", "behind"] if phase == 1 else (["behind", "guise", "rows", "leaves", "behind"] if phase == 2 else ["guise", "behind", "wheel", "rows", "leaves"])):
			"leaves": leaves()
			"rows": reap_rows()
			"guise": guise()
			"wheel": wheel()
			_: behind(2 if phase == 1 else 3)
	func behind(n: int) -> void:
		start("behind")
		for i in n:
			at(i * 1.35, func(): pose = "gone"; c.state = c.S_WINDUP; c.wind = 0.0; c.wind_total = 0.4; show("w", 0.4); FxSheet.play(w.fx_root, "leaves", c.position + Vector2(0, -10), "leaf_autumn")); at(0.4 + i * 1.35, func(): var d := toward(); blink(yp() + d * 34.0); pose = "behind"; wind(0.65); fan(c.position, toward(), 1.25, 66.0, 0.65, 1.25, {"blade": true, "el": "", "aim": true, "push": 200.0})); at(1.07 + i * 1.35, func(): strike(0.22))
		end(n * 1.35 + 0.1, 1.5)
	func leaves() -> void:
		start("leaves"); wind(1.3, 0.01); var a := randf() * TAU; var way := 1.0 if randf() < 0.5 else -1.0; var arms := 3 if phase < 3 else 4      # 1.28.0: they hang round him first, and show which way they will turn
		at(0.0, func(): orbs(arms, 1.3, {"a": a, "look": "leaf", "way": way, "stay": true}))
		for i in 24: at(1.3 + i * 0.1, func(): jab(0.15); var e := RingShot.of(c); if not e.is_empty(): e.a = a + way * i * 0.21; orbs_shoot(92.0, 0.65))
		at(3.7, func(): RingShot.drop(c)); end(4.0, 1.3)
	func reap_rows() -> void:
		start("rows"); at(0.0, func(): hop(rim(-PI * 0.5, 0.7), 0.4, 20.0)); at(0.45, func(): wind(0.95, 0.01); rows(false, 7, 15.0, 1.0, 1.2, [1, 3, 5], {"el": "fire"})); at(1.5, func(): strike(0.2); rows(false, 7, 15.0, 0.9, 1.2, [0, 2, 4, 6], {"el": "fire"})); at(2.4, func(): strike(0.2))
		if phase == 3: at(2.45, func(): rows(true, 5, 14.0, 0.95, 1.2, [0, 2, 4], {"el": "fire"}))
		end(2.7 if phase < 3 else 3.6, 1.6)
	func guise() -> void:                                            # five scarecrows, and he is one of them. Strike the right one and he falls out of it
		start("guise"); wind(0.6, 0.01); at(0.6, func():
			hide(true); FxSheet.play(w.fx_root, "leaves", c.position + Vector2(0, -10), "leaf_autumn"); var a := randf() * TAU; var real := randi() % 5
			for i in 5:
				var q := rim(a + i * TAU / 5.0, 0.6); var t = thing("scarecrow_post", q, 0.012, (func(): found(q)) if i == real else (func(): trap(q)), "raise" if i == real else "none"); t.set_meta("real", i == real))
		for i in 5: at(2.2 + i * 1.3, func(): var q := yp(0.4); mark(q, 24.0, 0.85, 0.9, {"el": "fire"}); for t in things("scarecrow_post"): if t.has_meta("real") and t.get_meta("real"): FxSheet.play(w.fx_root, "leaves", t.position + Vector2(0, -18), "leaf_autumn"))
		at(9.0, func():
			var q := home
			for t in things("scarecrow_post"):
				if t.get_meta("real"): q = t.position
			clear_crows(); hide(false); c.position = q; busy = false; behind(3))
	func clear_crows() -> void:
		for t in things("scarecrow_post"): t.on_break = Callable(); guests.erase(t); w.puff(t.position + Vector2(0, -12), 8, Color("ff9a3a"), 16.0, 0.5); w.creatures.erase(t); t.queue_free()
	func found(q: Vector2) -> void:
		if over: return
		hide(false); c.position = q; clear_crows(); daze(4.0)
	func trap(q: Vector2) -> void: if not over and on: mark(q, 46.0, 0.6, 1.2, {"el": "fire", "push": 240.0})
	func wheel() -> void:                                            # the scythe goes round him on a long chain: three blades of it, turning
		start("wheel"); at(0.0, func(): hop(home, 0.5, 20.0)); at(0.5, func(): wind(0.9, 0.01); var a := randf() * TAU; var way := 0.85 if randf() < 0.5 else -0.85; for i in 3: beam(home, Vector2.RIGHT.rotated(a + i * TAU / 3.0), 190.0, 6.0, 1.0, 4.4, way, 1.0, "fire", {"me": true})); at(1.5, func(): keep(4.0)); end(6.0, 2.2)
	func ended() -> void: hide(false)
