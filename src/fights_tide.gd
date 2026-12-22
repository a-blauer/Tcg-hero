class_name FightsTide
## 1.7.0: the bosses of the Tidelands, the Mirelands and the Glowcaps.

# ================================================================== the coast
class Bilgewater extends BossFight:
	## A pirate with a cutlass, a fort full of cannon and powder kegs standing about his yard. Kegs do not care who is next to them.
	func setup() -> void: stand = 58.0; kegs(4)
	func kegs(n: int) -> void: for i in n: if posts.size() < 5: post(rim(PI * 0.25 + i * TAU / n, 0.6), "barrel", 8.0)
	func roused(_ph: int) -> void: at(1.4, func(): kegs(5))
	func boom(o: Dictionary, wait := 0.7) -> void:
		if o.is_empty() or o.has("lit"): return
		o["lit"] = true; if is_instance_valid(o.node): o.node.modulate = Color(1.6, 0.9, 0.7)
		mark(o.pos, 44.0, wait, 1.2, {"el": "fire", "push": 260.0, "cb": func(e): if posts.has(o): break_post(o); if c.away_t <= 0.0 and c.position.distance_to(e.pos) < 44.0 + c.radius * 0.5: daze(3.4)})
	func next() -> void:
		match turn(["cutlass", "pistol", "broadside", "cutlass", "pistol"] if phase == 1 else ["broadside", "hook", "cutlass", "pistol", "broadside", "kegs"]):
			"pistol": pistol()
			"broadside": broadside()
			"hook": hook()
			"kegs": keg_throw()
			_: cutlass()
	func cutlass() -> void:                                          # step, cut, step, cut, and a long thrust
		start("cutlass")
		for i in 2: at(i * 0.75, func(): wind(0.5); fan(c.position, c.dir, 1.05, 52.0, 0.5, 0.9, {"blade": true, "el": ""})); at(0.5 + i * 0.75, func(): strike(0.18); run(toward(), 24.0, 220.0, 0.0))
		at(1.55, func(): wind(0.75); lane(c.position, c.dir, 130.0, 9.0, 0.75, 0.0, {"dry": true, "aim": true})); at(2.3, func(): run(c.dir, 125.0, 400.0, 1.3)); end(2.9, 1.4)
	func pistol() -> void:                                           # three aimed shots. Whatever keg you are standing by goes up
		start("pistol"); wind(0.6)
		for i in 3 if phase == 1 else 4: at(0.5 + i * 0.7, func(): var d := toward(0.15); lane(c.position, d, 330.0, 5.0, 0.55, 1.0, {"dry": true, "cb": func(e): c.strike_t = 0.2; Sfx.play("shoot", 0.7); hit_kegs(e)}))
		end(3.0 if phase == 1 else 3.7, 1.0)
	func hit_kegs(e: Dictionary) -> void:
		for o in posts.duplicate():
			var v: Vector2 = o.pos - e.pos; if v.dot(e.dir) > 0.0 and absf(v.dot((e.dir as Vector2).orthogonal())) < 11.0: boom(o, 0.45)
	func broadside() -> void:                                        # the fort's guns walk their shot across the yard, a column at a time
		start("broadside"); wind(0.9, 0.01); cry(1.0); var left := randf() < 0.5
		for i in 7: at(0.5 + i * 0.36, func(): var k := (i / 6.0 * 2.0 - 1.0) * (1.0 if left else -1.0); var gap := randi() % 4; for j in 4: if j != gap: mark(inner(home + Vector2(rx * k, ry * (j / 1.5 - 1.0) * 0.9), 0.93), 25.0, 0.85, 1.0, {"el": "fire", "cb": func(e): for o in posts.duplicate(): if o.pos.distance_to(e.pos) < 28.0: boom(o, 0.3)}))
		end(4.0, 1.2)
	func hook() -> void: start("hook"); wind(0.75); at(0.0, func(): lane(c.position, c.dir, 190.0, 7.0, 0.75, 0.5, {"aim": true, "pull": 1.0, "dry": true})); at(0.75, func(): strike(0.3); Thrown.cast(w, "harpoon", c.position, c.position + c.dir * 180.0)); at(1.15, func(): wind(0.6); mark(c.position, 46.0, 0.6, 1.3, {"push": 280.0, "el": ""})); at(1.75, func(): strike()); end(2.1, 1.5)
	func keg_throw() -> void: start("kegs"); wind(0.7); at(0.7, func(): strike(); for i in 3: var q := inner(yp() + Vector2.RIGHT.rotated(i * TAU / 3.0) * 46.0, 0.88); mark(q, 12.0, 0.6, 0.4, {"el": "", "cb": func(e): var o := post(e.pos, "barrel", 8.0); boom(o, 1.4)})); end(3.0, 1.2)

class Kingclaw extends BossFight:
	## A crab the size of a boat. Nothing gets through the front of its shell. It goes sideways, and its great claw goes so deep it sticks.
	func setup() -> void: stand = 54.0; plate_front = 0.2; plant(3, 0.62, "rock_beach", 13.0, 2, 0.4)
	func next() -> void:
		plate_front = 0.2
		match turn(["claw", "bubbles", "scuttle", "claw", "pinch"] if phase == 1 else ["dig", "claw", "scuttle", "claw", "bubbles", "pinch"]):
			"bubbles": bubbles()
			"scuttle": scuttle()
			"dig": dig()
			"pinch": pinch()
			_: claw(1 if phase == 1 else 2)
	func claw(n: int) -> void:
		start("claw")
		for i in n: at(i * 1.15, func(): wind(0.9); lane(c.position, c.dir, 108.0, 17.0, 0.9, 1.5, {"aim": true, "push": 200.0})); at(0.9 + i * 1.15, func(): strike(0.3); w.shake = 5.0)
		at(n * 1.15 - 0.05, func(): plate_front = 1.0; c.dir = -c.dir * 0.01 + c.dir); end(n * 1.15, 2.6)
	func scuttle() -> void:                                          # sideways, fast, past you and back
		start("scuttle")
		for i in 2 if phase == 1 else 3: at(i * 1.45, func(): wind(0.75); var d := toward().rotated(0.12 * (1 if i % 2 else -1)); lane(c.position, d, 330.0, 19.0, 0.75, 0.0, {"dry": true}); c.set_meta("way", d)); at(0.75 + i * 1.45, func(): run(c.get_meta("way"), 330.0, 380.0, 1.2, Callable(), {"crash": func(o): if o != null: daze(3.0); plate_front = 0.2}))
		end(3.2 if phase == 1 else 4.6, 1.3)
	func bubbles() -> void:
		start("bubbles"); wind(0.7, 0.01); var g := randi() % 14
		for i in 4: at(0.7 + i * 0.5, func(): c.strike_t = 0.2; burst(14, 72.0 + i * 8.0, 0.6, "bubble", g + i * 5, 3, i * 0.2))
		end(3.0, 1.1)
	func pinch() -> void: start("pinch"); wind(0.65); at(0.0, func(): for s in [-1.0, 1.0]: fan(c.position, c.dir.rotated(s * 0.95), 0.6, 60.0, 0.65, 1.0, {"push": 160.0})); at(0.65, func(): strike(0.2)); at(0.8, func(): wind(0.5); fan(c.position, c.dir, 0.42, 72.0, 0.5, 1.3)); at(1.3, func(): strike(0.2)); end(1.6, 1.2)
	func dig() -> void:                                              # under the sand, and up beneath you, three times; the hole fills with sea
		start("dig"); wind(0.7, 0.01); at(0.7, func(): w.puff(c.position, 16, Color("e8d0a0"), 30.0, 0.6); hide(true))
		for i in 3: at(1.0 + i * 1.5, func(): mark(yp(), 38.0, 1.45, 1.4, {"follow": 0.45, "pace": 96.0, "push": 240.0, "cb": func(e): hide(false); c.position = e.pos; w.shake = 5.0; pool(e.pos, 26.0, 8.0, "water", 0.0, 0.8); burst(10, 90.0, 0.5, "bubble")})); if i < 2: at(2.62 + i * 1.5 - 0.1, func(): hide(true))
		end(5.6, 2.0)
	func ended() -> void: hide(false)

class TideMother extends BossFight:
	## She hardly moves: the sea does it for her. The great wave takes everything that is not behind a rock. Her eggs hatch if you let them.
	func setup() -> void: stand = 120.0; rocks()
	func rocks() -> void: for i in 4: if posts.size() < 4: post(rim(PI * 0.25 + i * PI * 0.5 + 0.2, 0.62), "rock_beach", 14.0, 2)
	func roused(ph: int) -> void: at(1.3, func(): rocks()); if ph == 3: at(1.4, func(): pool(rim(0.0, 0.9), 40.0, 600.0, "water", 0.0, 0.8); pool(rim(PI, 0.9), 40.0, 600.0, "water", 0.0, 0.8))
	func next() -> void:
		match turn(["tide", "eggs", "spray", "wave"] if phase == 1 else (["whirl", "tide", "wave", "eggs", "spray"] if phase == 2 else ["wave", "whirl", "jets", "tide", "eggs"])):
			"eggs": eggs()
			"spray": spray()
			"wave": wave()
			"whirl": whirl()
			"jets": jets()
			_: tide()
	func tide() -> void:                                             # rows of water roll down the shore, each with one way through
		start("tide"); wind(0.8, 0.01)
		for i in 4 if phase == 1 else 5: at(0.5 + i * 0.75, func(): c.strike_t = 0.3; var y := home.y + ry * (i / 2.2 - 0.85); var gap := randf_range(-0.6, 0.6) * rx; for s in [-1.0, 1.0]: lane(Vector2(home.x + gap + s * 24.0, y), Vector2(s, 0), rx * 1.1, 14.0, 0.95, 1.0, {"push": 160.0}))
		end(4.0 if phase == 1 else 4.8, 1.3)
	func eggs() -> void:
		start("eggs"); wind(0.9, 0.01); at(0.9, func(): strike(); for i in 3: var g = thing("cocoon_rack", inner(c.position + Vector2.RIGHT.rotated(i * TAU / 3.0 + randf()) * 80.0, 0.8), 0.009, Callable()); g.set_meta("hatch", clock + 9.0)); end(1.5, 1.4)
	func tock(_dt: float) -> void:
		for e in things("cocoon_rack"):
			if clock > float(e.get_meta("hatch", 1e9)): var q := Vector2(e.position); guests.erase(e); e._die_now(); var s = w.spawn_creature(G.make_inst("reef_jelly", maxi(1, int(c.inst.lvl) - 1), 1.0), q); s.aggro = true; s.kit_owner = c; guests.append(s)
	func spray() -> void: start("spray"); wind(0.7); for i in 5: at(0.6 + i * 0.32, func(): c.strike_t = 0.2; spread(3 + i % 2, 0.7, 130.0, 0.7, "jet")); end(2.8, 1.1)
	func wave() -> void:                                             # the sea draws back; then it all comes at once, from her: get a rock between you
		start("wave"); at(0.0, func(): hop(rim(-PI * 0.5, 0.66), 0.6, 16.0)); at(0.65, func(): wind(2.1, 0.01); cry(1.0); gale(Vector2.UP, 26.0, 1.9); if posts.is_empty(): post(rim(PI * 0.5, 0.4), "rock_beach", 14.0, 2); mark(c.position, 400.0, 2.1, 1.9, {"block": true, "push": 340.0, "quiet_fx": true}))
		at(2.75, func(): strike(0.5); w.shake = 7.0; surge(c.position, 260.0, 420.0, 0.0, "water", [], 10.0)); at(2.9, func(): if posts.size() > 2: break_post(posts[randi() % posts.size()])); end(3.3, 2.2)
	func whirl() -> void:                                            # a whirlpool round her: walk against it, and be out when it shuts
		start("whirl"); wind(0.6, 0.01); at(0.6, func(): drag(58.0, 3.0); c.state = c.S_ATTACK; c.strike_t = 3.0); at(2.0, func(): mark(c.position, 78.0, 1.6, 1.6, {"push": 260.0})); for i in 3: at(1.0 + i * 0.7, func(): burst(10, 84.0, 0.6, "bubble", -1, 0, i * 0.3))
		end(3.8, 1.9)
	func jets() -> void: start("jets"); at(0.0, func(): hop(home, 0.5, 16.0)); at(0.5, func(): wind(0.9, 0.01); var a := randf() * TAU; for i in 2: beam(home, Vector2.RIGHT.rotated(a + i * PI), 210.0, 8.0, 0.95, 4.6, 0.62, 1.0, "water", {"me": true})); at(1.4, func(): c.state = c.S_ATTACK; c.strike_t = 4.5); end(6.1, 2.0)

# ================================================================== the swamp
class Murkwell extends BossFight:
	## A witch and her cauldron. It fills as the fight goes on; if it boils over the whole yard is poisoned. Break it first, best while she stirs it.
	var brew := 0.0
	func setup() -> void: stand = 88.0; brew = 0.0; pot()
	func pot() -> void: thing("cauldron", rim(randf() * TAU, 0.45), 0.075, func(): spill())
	func spill() -> void:
		if over or not on: return
		brew = -4.0; var near := dist_to_pot < 66.0
		for i in 5: pool(inner(pot_at + Vector2.RIGHT.rotated(i * TAU / 5.0) * 24.0, 0.92), 18.0, 6.0, "bog", 0.3, 1.0)
		if near: daze(4.0)
	var pot_at := Vector2.ZERO; var dist_to_pot := 999.0
	func tock(dt: float) -> void:
		var P := things("cauldron"); brew += dt
		if not P.is_empty():
			pot_at = P[0].position; dist_to_pot = c.position.distance_to(pot_at)
			if int(brew * 4.0) % 6 == 0 and randf() < 0.3: w.fx("sparkle", 2, pot_at + Vector2(randf_range(-8, 8), -30.0), 0, Color("9ae06a") if brew < 12.0 else Color("ff7a5a"), 12.0)
			if brew > 18.0 and not busy: boil()
		elif brew > 5.0 and not busy: brew = 0.0; pot()
	func next() -> void:
		match turn(["flasks", "hex", "stir", "swap", "flasks"] if phase == 1 else ["frogs", "flasks", "swap", "stir", "hex", "flasks"]):
			"hex": hex()
			"stir": stir()
			"swap": swap()
			"frogs": frogs()
			_: flasks()
	func flasks() -> void:                                           # three flasks: one burns, one freezes, one makes a mire
		start("flasks"); wind(0.6)
		for i in 3 if phase == 1 else 5: at(0.55 + i * 0.4, func(): c.strike_t = 0.2; var look: String = ["fire", "frost", "bog"][i % 3]; mark(yp(0.45), 25.0, 0.85, 0.9, {"el": ["fire", "frost", "nature"][i % 3], "cb": func(e): pool(e.pos, 24.0, 6.0, look, 0.3 if look != "frost" else 0.0, 1.2 if look != "fire" else 0.0)}))
		end(2.6 if phase == 1 else 3.4, 1.0)
	func hex() -> void:                                              # a hex closes in rings round you: be inside the last or outside the first
		start("hex"); wind(0.8); at(0.4, func(): var q := yp(); for i in 3: band(q, 84.0 - i * 28.0, 112.0 - i * 28.0, 0.9, 0.9, {"wait": i * 0.55, "slow": 2.0, "el": "shadow"})); end(3.0, 1.2)
	func stir() -> void:                                             # she goes to her pot and stirs: it fills faster, and she is not looking
		start("stir")
		if things("cauldron").is_empty(): busy = false; flasks(); return
		at(0.0, func(): hop(pot_at + Vector2(26, 4), 0.6, 20.0)); at(0.7, func(): c.state = c.S_RECOVER; c.t = 3.4; c.open_t = 3.4; brew += 3.0; cry(0.6)); for i in 3: at(1.2 + i * 0.9, func(): mark(yp(0.3), 22.0, 0.9, 0.7, {"el": "nature"})); end(4.1)
	func swap() -> void: start("swap"); wind(0.5); at(0.5, func(): var q: Vector2 = c.position; blink(home * 2.0 - q if q.distance_to(home) > 50.0 else rim(randf() * TAU, 0.7)); mark(q, 40.0, 0.7, 1.0, {"el": "shadow"}); burst(12, 92.0, 0.6, "wisp", randi() % 12, 3)); at(1.2, func(): wind(0.5); spread(3, 0.5, 140.0, 0.7, "wisp")); end(2.0, 1.2)
	func frogs() -> void: start("frogs"); wind(0.9, 0.01); cry(1.0); at(0.9, func(): strike(); call_in("bog_toad", 2, 3)); end(1.4, 0.8)
	func boil() -> void:                                             # too late: the yard goes under, but for three dry stones
		start("boil"); brew = 0.0; wind(1.9, 0.01); cry(1.0); at(0.0, func(): var a := randf() * TAU; shelter([rim(a, 0.6), rim(a + TAU / 3.0, 0.6), rim(a + TAU * 2.0 / 3.0, 0.6)], 22.0, 2.2, 1.9)); end(2.6, 0.8)

class GreatGulper extends BossFight:
	## A toad that ate a ferry. When it breathes in, whatever is nearest goes down: stand so that a barrel is nearer than you are.
	func setup() -> void: stand = 60.0; barrels()
	func barrels() -> void: for i in 4: if posts.size() < 4: post(rim(PI * 0.25 + i * PI * 0.5, 0.52), "barrel", 9.0)
	func roused(_ph: int) -> void: at(1.4, func(): barrels())
	func next() -> void:
		match turn(["breath", "hop", "tongue", "spit"] if phase == 1 else ["hop", "breath", "tongue", "spit", "hop", "tongue"]):
			"hop": hops(3 if phase == 1 else 4)
			"tongue": tongue()
			"spit": spit()
			_: breath()
	func breath() -> void:
		start("breath"); at(0.0, func(): if posts.is_empty(): barrels()); wind(0.8, 0.5); at(0.8, func(): c.state = c.S_ATTACK; c.strike_t = 2.6; drag(66.0, 2.5)); at(2.2, func(): mark(c.position, 60.0 + c.radius * 0.5, 1.1, 0.0, {"el": ""}))
		at(3.3, func(): shut())
		end(3.9, 1.3)
	func shut() -> void:
		var keg := {}
		for o in posts:
			if c.position.distance_to(o.pos) < 175.0 and covered(c.position, you().position) and (keg.is_empty() or c.position.distance_to(o.pos) < c.position.distance_to(keg.pos)): keg = o
		if not keg.is_empty():                                        # a barrel went down instead of you
			c.dir = (keg.pos - c.position).normalized(); posts.erase(keg); c.extra.erase(keg.mark); var n: Node2D = keg.node; var tw := n.create_tween(); tw.tween_property(n, "position", c.position, 0.25); tw.tween_callback(n.queue_free); daze(3.8); return
		strike(0.3); FxSheet.blow(w, "bite", c.position + Vector2(0, -10), toward(), "nature", true)
		for p in w.players_here():
			if p.position.distance_to(c.position) < 62.0 + c.radius * 0.5: hurt(p, 2.0, c.position, {}, 320.0)
	func hops(n: int) -> void: start("hop"); wind(0.6); for i in n: at(0.55 + i * 0.95, func(): var q := yp(0.4); mark(q, 38.0, 0.78, 1.2, {"push": 200.0}); hop(q, 0.78, 40.0, func(): surge(c.position, 105.0, 130.0, 0.7, "earth"); pool(c.position, 22.0, 6.0, "bog", 0.0, 1.0))); end(0.6 + n * 0.95, 1.7)
	func tongue() -> void:                                           # the tongue: a long lane; if it gets you, the jaws are next
		start("tongue")
		for i in 1 if phase == 1 else 2: at(i * 1.3, func(): wind(0.75); lane(c.position, c.dir, 200.0, 9.0, 0.75, 0.5, {"aim": true, "pull": 1.0, "dry": true})); at(0.75 + i * 1.3, func(): strike(0.35); FxDraw.flash(w.fx_root, c.position + c.dir * 60.0, Color("ff8aa0"), 0.6)); at(0.95 + i * 1.3, func(): fan(c.position, toward(), 0.9, 54.0, 0.4, 1.3, {"blade": true, "el": ""}))
		end(1.8 if phase == 1 else 3.1, 1.4)
	func spit() -> void: start("spit"); wind(0.7); for i in 6: at(0.6 + i * 0.26, func(): c.strike_t = 0.18; mark(inner(yp(0.5) + Vector2(randf_range(-26, 26), randf_range(-20, 20)), 0.92), 19.0, 0.8, 0.8, {"el": "earth", "cb": func(e): pool(e.pos, 17.0, 5.0, "bog", 0.0, 1.0)})); end(2.8, 1.1)

class OldSnapjaw extends BossFight:
	## It fights from under the water. Bubbles say where it is. Its bite is quick and long, and leaves its whole side to you.
	func setup() -> void: stand = 56.0
	func next() -> void:
		match turn(["bite", "sink", "tail", "bite", "roll"] if phase == 1 else (["sink", "bite", "roll", "tail", "drag"] if phase == 2 else ["flood", "roll", "sink", "drag", "bite", "tail"])):
			"sink": sink(2 if phase == 1 else 3)
			"tail": tail()
			"roll": deathroll()
			"drag": gulp()
			"flood": flood()
			_: bite()
	func bite() -> void:
		start("bite"); wind(0.65); at(0.0, func(): fan(c.position, c.dir, 0.55, 92.0, 0.65, 1.5, {"aim": true, "blade": true, "el": ""})); at(0.65, func(): strike(0.3); run(c.dir, 30.0, 240.0, 0.0); FxSheet.blow(w, "bite", c.position + c.dir * 50.0, c.dir, "nature", true)); end(1.1, 1.9)
	func tail() -> void: start("tail"); wind(0.7, 0.01); at(0.0, func(): band(c.position, 34.0, 92.0, 0.75, 1.2, {"push": 280.0, "el": "water"})); at(0.75, func(): strike(0.3); surge(c.position, 120.0, 220.0, 0.8, "water", [[randf() * TAU, 0.6]])); end(1.5, 1.2)
	func sink(n: int) -> void:
		start("sink"); wind(0.6, 0.01); at(0.6, func(): pool(c.position, 34.0, 3.0, "bog", 0.0, 0.6); hide(true))
		for i in n:
			at(0.9 + i * 1.7, func(): mark(yp(), 40.0, 1.65, 1.6, {"follow": 0.42, "pace": 100.0, "push": 260.0, "cb": func(e): hide(false); c.position = e.pos; w.shake = 5.0; pool(e.pos, 30.0, 5.0, "bog", 0.0, 0.8)}))
			for k in 6: at(1.0 + i * 1.7 + k * 0.22, func(): for e in c.extra: if e.has("follow"): w.fx("sparkle", 3, e.pos + Vector2(randf_range(-12, 12), randf_range(-8, 8)), 0, Color("bfe0a0"), 14.0))
			if i < n - 1: at(2.75 + i * 1.7 - 0.12, func(): hide(true))
		end(1.0 + n * 1.7, 2.3)
	func deathroll() -> void:                                        # it throws itself over and over, straight on, then turns and comes back
		start("roll")
		for i in 2 if phase < 3 else 3: at(i * 1.75, func(): wind(0.85); lane(c.position, c.dir, 330.0, 22.0, 0.85, 0.0, {"dry": true, "aim": true})); at(0.85 + i * 1.75, func(): run(c.dir, 330.0, 330.0, 1.4, Callable(), {"each": func(p): FxSheet.play(w.fx_root, "splat", p, "crystal_blue"), "gap": 30.0}))
		end(3.7 if phase < 3 else 5.4, 1.6)
	func gulp() -> void: start("drag"); wind(0.6, 0.3); at(0.6, func(): c.state = c.S_ATTACK; c.strike_t = 2.2; drag(60.0, 2.2)); at(1.7, func(): mark(c.position, 66.0, 1.2, 1.8, {"push": 280.0, "el": ""})); end(3.0, 1.8)
	func flood() -> void:                                            # the water comes up. Four tussocks stay dry, then two
		start("flood"); at(0.0, func(): hop(home, 0.5, 14.0)); at(0.5, func(): wind(1.7, 0.01); cry(1.0); var a := randf() * TAU; shelter([rim(a, 0.62), rim(a + 1.57, 0.62), rim(a + 3.14, 0.62), rim(a + 4.71, 0.62)], 22.0, 1.75, 1.6, {"el": "water"}); shelter([rim(a + 0.8, 0.6), rim(a + 3.9, 0.6)], 24.0, 1.7, 1.6, {"el": "water", "wait": 1.95})); at(2.3, func(): strike()); end(4.4, 2.0)
	func ended() -> void: hide(false)

# ================================================================== the glowcaps
class Mouldmaw extends BossFight:
	## A farmer of the dead. He plants, and what he plants goes off. Cut it down first; each one you cut while he is near it stings him.
	func setup() -> void: stand = 54.0
	func plant_cap(q: Vector2) -> void: var g = thing("mushrooms", q, 0.006, Callable()); g.on_break = func(): if not over and on and c.position.distance_to(q) < 50.0: c.hp = maxf(c.hp - c.max_hp * 0.02, c.max_hp * 0.01); g.set_meta("ripe", clock + 6.0)
	func tock(_dt: float) -> void:
		for g in things("mushrooms"):
			var left: float = float(g.get_meta("ripe", 1e9)) - clock
			if left < 1.4 and not g.has_meta("lit"): g.set_meta("lit", true); mark(g.position, 46.0, 1.4, 1.2, {"el": "nature", "cb": func(e): pool(e.pos, 26.0, 5.0, "spore", 0.25, 0.8)})
			if left <= 0.0: g.on_break = Callable(); guests.erase(g); g._die_now()
	func next() -> void:
		match turn(["plant", "scythe", "cough", "scythe"] if phase == 1 else ["plant", "rise", "cough", "scythe", "plant", "scythe"]):
			"plant": sow(3 if phase == 1 else 5)
			"cough": cough()
			"rise": start("rise"); wind(1.0, 0.01); cry(1.0); at(1.0, func(): strike(); call_in(G.zone_foe("fungal", "f1"), 2, 3)); end(1.5, 0.9)
			_: scythe()
	func sow(n: int) -> void: start("plant"); wind(0.7, 0.01); for i in n: at(0.6 + i * 0.22, func(): c.strike_t = 0.15; plant_cap(inner(home + Vector2.RIGHT.rotated(i * TAU / n + step_n) * Vector2(rx, ry) * 0.55 + Vector2(randf_range(-14, 14), randf_range(-10, 10)), 0.85))); end(0.9 + n * 0.22, 0.9)
	func scythe() -> void:
		start("scythe"); wind(0.65); at(0.0, func(): fan(c.position, c.dir, 1.4, 60.0, 0.65, 1.1, {"blade": true, "aim": true, "el": ""})); at(0.65, func(): strike(0.2)); at(0.95, func(): wind(0.55); band(c.position, 24.0, 72.0, 0.6, 1.2, {"el": ""})); at(1.55, func(): strike(0.25); FxSheet.blow(w, "slash", c.position + Vector2(0, -8), -c.dir, "", true)); end(1.9, 1.5)
	func cough() -> void: start("cough"); wind(0.7); for i in 3: at(0.55 + i * 0.55, func(): fan(c.position, toward(), 0.45, 104.0, 0.55, 0.8, {"cb": func(e): c.strike_t = 0.2; pool(e.pos + e.dir * 60.0, 24.0, 4.0, "spore", 0.25, 0.8)})); end(2.5, 1.2)

class OldRotcap extends BossFight:
	## A hill that got up. Slow, enormous, and when it brings both fists down together it cannot get them out again.
	func setup() -> void: stand = 58.0; plate = 0.75
	func next() -> void:
		plate = 0.75
		match turn(["fists", "march", "rain", "stomp"] if phase == 1 else ["cap", "fists", "rain", "march", "fists", "stomp"]):
			"march": march()
			"rain": rain()
			"stomp": stomp()
			"cap": cap()
			_: fists()
	func fists() -> void:                                            # left, right, and both: the last one sticks
		start("fists"); wind(0.8); at(0.0, func(): mark(c.position + c.dir.rotated(-0.6) * 48.0, 34.0, 0.85, 1.1)); at(0.85, func(): strike(0.2); w.shake = 4.0); at(1.05, func(): wind(0.7); mark(c.position + c.dir.rotated(0.6) * 48.0, 34.0, 0.7, 1.1)); at(1.75, func(): strike(0.2); w.shake = 4.0)
		at(2.0, func(): wind(1.1, 0.01); mark(c.position + c.dir * 50.0, 52.0, 1.1, 1.7, {"push": 300.0})); at(3.1, func(): strike(0.4); w.shake = 7.0; surge(c.position + c.dir * 50.0, 100.0, 230.0, 0.8, "earth", [[randf() * TAU, 0.5], [randf() * TAU, 0.5]]); plate = 1.0); end(3.4, 3.0)
	func march() -> void: start("march"); wind(0.9, 0.01); var n := 3 if phase == 1 else 5; at(0.0, func(): for a in n: for i in 7: mark(inner(c.position + toward().rotated((a - (n - 1) / 2.0) * 0.5) * (34.0 + i * 32.0), 0.97), 18.0, 0.6, 1.0, {"wait": 0.4 + i * 0.16, "el": "earth"})); at(0.9, func(): strike(0.5)); end(2.4, 1.3)
	func rain() -> void: start("rain"); wind(0.8, 0.01); cry(1.0); for i in 10 if phase == 1 else 15: at(0.6 + i * 0.2, func(): mark(yp(0.4) if i % 3 == 0 else rim(randf() * TAU, sqrt(randf()) * 0.9), 21.0, 0.95, 0.9, {"el": "nature", "cb": func(e): if randf() < 0.4: pool(e.pos, 20.0, 5.0, "spore", 0.25, 0.6)})); end(3.4 if phase == 1 else 4.4, 1.2)
	func stomp() -> void: start("stomp"); wind(0.8, 0.01); for i in 3: at(0.7 + i * 0.7, func(): strike(0.2); w.shake = 5.0; surge(c.position, 112.0, 260.0, 0.9, "earth")); end(2.8, 1.6)
	func cap() -> void:                                              # it throws its own cap: it bounces about for a while, and it is bald until it is done
		start("cap"); wind(0.9); at(0.9, func(): strike(); plate = 1.0; roll(c.position + toward() * 30.0, toward(), 150.0, 15.0, 7.0, 1.1, "rock_mud")); end(1.5, 1.6)

class ElderMorel extends BossFight:
	## Rooted. It cannot come to you, so it makes the air bad and the ground worse. The glowing caps are the only clean air there is.
	func setup() -> void: still = true; stand = 0.0; c.position = home
	func roused(ph: int) -> void: at(1.4, func(): for i in 3: post(rim(i * TAU / 3.0 + ph, 0.6), "shroom_lamp", 11.0, 3) if posts.size() < 4 else {})
	func next() -> void:
		match turn(["roots", "bad", "ring", "caplings"] if phase == 1 else (["roots", "beams", "bad", "ring", "roots"] if phase == 2 else ["bad", "beams", "roots", "ring", "caplings", "slam"])):
			"bad": bad_air()
			"ring": ring()
			"caplings": start("caplings"); wind(1.0, 0.01); cry(1.0); at(1.0, func(): strike(); call_in("glow_capling", 3, 4, 70.0)); end(1.5, 1.8)
			"beams": beams()
			"slam": slam()
			_:
				if dist() < 74.0: slam()
				else: roots()
	func roots() -> void:                                            # roots burst up in spokes that turn a step at a time
		start("roots"); wind(0.8, 0.01); var a := randf() * TAU; var turn_by := 0.33 if randf() < 0.5 else -0.33; var arms := 4 if phase < 3 else 5
		for k in 5: at(0.4 + k * 0.62, func(): c.strike_t = 0.2; for i in arms: lane(home, Vector2.RIGHT.rotated(a + i * TAU / arms + k * turn_by), 200.0, 10.0, 0.75, 1.0))
		end(4.1, 1.9)
	func bad_air() -> void:                                          # the air goes bad: stand by a glowing cap
		start("bad"); wind(2.2, 0.01); cry(0.8); var n := 3 if phase == 1 else 2; var a := randf() * TAU
		at(0.0, func(): var S := []; for i in n: S.append(rim(a + i * TAU / n, 0.66)); shelter(S, 26.0, 2.3, 1.7, {"el": "nature"})); at(2.3, func(): strike(0.5))
		if phase == 3: at(2.5, func(): var S := []; for i in n: S.append(rim(a + PI / n + i * TAU / n, 0.66)); shelter(S, 26.0, 1.9, 1.7, {"el": "nature"}))
		end(3.0 if phase < 3 else 5.0, 2.4)
	func ring() -> void: start("ring"); wind(0.8, 0.01); at(0.4, func(): var q := yp(); for s in 3: var rr: float = [82.0, 48.0, 0.0][s]; var n: int = [11, 7, 1][s]; for i in n: mark(inner(q + Vector2.RIGHT.rotated(i * TAU / n + s * 0.3) * rr, 0.97), 21.0 if s < 2 else 32.0, 0.85, 0.9, {"wait": s * 0.65, "cb": func(e): if s == 2: pool(e.pos, 28.0, 5.0, "spore", 0.25, 0.8)})); end(3.0, 1.8)
	func beams() -> void: start("beams"); wind(1.0, 0.01); at(0.0, func(): var a := randf() * TAU; var way := 0.5 if randf() < 0.5 else -0.5; for i in 2 if phase == 2 else 3: beam(home, Vector2.RIGHT.rotated(a + i * TAU / (2 if phase == 2 else 3)), 215.0, 8.0, 1.05, 5.0, way, 1.0, "spore")); at(1.0, func(): c.state = c.S_ATTACK; c.strike_t = 5.0); for i in 3: at(2.0 + i * 1.3, func(): mark(yp(0.4), 24.0, 0.9, 0.9)); end(6.4, 2.2)
	func slam() -> void: start("slam"); wind(0.9, 0.01); at(0.0, func(): mark(home, 84.0, 0.95, 1.5, {"push": 340.0})); at(0.95, func(): strike(0.4); surge(home, 110.0, 250.0, 0.8, "spore", [[randf() * TAU, 0.6], [randf() * TAU, 0.6]])); end(1.6, 1.8)
