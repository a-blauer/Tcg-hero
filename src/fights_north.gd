class_name FightsNorth
## 1.7.0: the bosses of the Ashlands, the Crystal Highlands and the White North.

# ================================================================== the volcano
class Hammerhand extends BossFight:
	## A smith. Every blow heats his hammer; at white heat he swings it with everything he has, and if it misses it is stuck in the floor until it cools.
	var heat := 0
	func setup() -> void: stand = 52.0; heat = 0; plant(3, 0.66, "anvil_block", 9.0, 3, 0.5)
	func hotter() -> void: heat += 1; w.fx("sparkle", 6 + heat * 4, c.position + Vector2(c.face * 14.0, -c.radius), 0, [Color("ff8a4a"), Color("ff8a4a"), Color("ffc04a"), Color("fff0c0")][mini(heat, 3)], 16.0)
	func next() -> void:
		if heat >= 3: white(); return
		match turn(["hammer", "sparks", "hammer", "bellows"] if phase == 1 else ["hammer", "ingots", "bellows", "hammer", "sparks"]):
			"sparks": sparks()
			"bellows": bellows()
			"ingots": ingots()
			_: hammer()
	func hammer() -> void: start("hammer"); for i in 2: at(i * 0.95, func(): wind(0.75); mark(c.position + c.dir * 40.0, 34.0 + heat * 6.0, 0.75, 1.1, {"el": "fire"})); at(0.75 + i * 0.95, func(): strike(0.2); w.shake = 4.0; hotter(); if phase > 1: pool(c.position + c.dir * 40.0, 20.0, 4.0, "fire", 0.4, 0.0)); end(2.0, 1.2)
	func white() -> void:
		start("white"); heat = 0; wind(1.3, 0.8); cry(1.0); at(0.0, func(): fan(c.position, c.dir, 0.8, 128.0, 1.35, 1.9, {"aim": true, "el": "fire", "push": 340.0})); at(1.35, func(): strike(0.4); w.shake = 8.0; for i in 4: pool(inner(c.position + c.dir.rotated((i - 1.5) * 0.4) * 84.0, 0.95), 22.0, 6.0, "fire", 0.5, 0.0)); end(1.6, 3.4 if phase == 1 else 2.8)
	func sparks() -> void: start("sparks"); wind(0.6); at(0.6, func(): strike(0.2); hotter(); spread(7, 1.4, 120.0, 0.7, "flame")); at(1.1, func(): wind(0.45)); at(1.55, func(): strike(0.2); hotter(); spread(8, 1.6, 120.0, 0.7, "flame")); end(2.0, 1.1)
	func bellows() -> void: start("bellows"); wind(0.8, 0.5); at(0.8, func(): c.state = c.S_ATTACK; c.strike_t = 2.2; beam(c.position, c.dir, 190.0, 13.0, 0.25, 2.1, 0.75 if randf() < 0.5 else -0.75, 1.1, "fire", {"me": true})); end(3.2, 1.6)
	func ingots() -> void: start("ingots"); wind(0.7); for i in 5: at(0.6 + i * 0.35, func(): c.strike_t = 0.2; mark(yp(0.45), 21.0, 0.85, 1.0, {"el": "fire", "cb": func(e): pool(e.pos, 17.0, 5.0, "fire", 0.4, 0.0)})); end(3.0, 1.1)

class SlagGolem extends BossFight:
	## A heap of slag with a fire in it. Its crust turns every blade. Three quenching pools lie about: lead it through one and the crust cracks.
	var tubs: Array = []; var cracked := 0.0
	func setup() -> void: stand = 40.0; plate = 0.5; cracked = 0.0; fill()
	func fill() -> void: tubs.clear(); for i in 3: var q := rim(PI * 0.5 + i * TAU / 3.0, 0.58); tubs.append(q); pool(q, 28.0, 9999.0, "water", 0.0, 0.0)
	func roused(_ph: int) -> void: at(1.4, func(): c.extra = c.extra.filter(func(e): return String(e.kind) != "pool"); fill())
	func tock(dt: float) -> void:
		cracked = maxf(0.0, cracked - dt); plate = 1.0 if cracked > 0.0 else 0.5
		if cracked > 0.0: return
		for q in tubs.duplicate():
			if c.position.distance_to(q) < 30.0 and String(mover.get("kind", "")) != "hop":
				tubs.erase(q); c.extra = c.extra.filter(func(e): return not (String(e.kind) == "pool" and String(e.look) == "water" and e.pos == q))
				for i in 4: FxSheet.play(w.fx_root, "smoke", q + Vector2(randf_range(-20, 20), randf_range(-14, 4)), "snow", {"wait": i * 0.08})
				Sfx.play("boom", 0.8); daze(3.0); cracked = 9.0
				if tubs.is_empty(): at(14.0, func(): fill())
				return
	func next() -> void:
		if tubs.is_empty() and cracked <= 0.0: fill()
		match turn(["fist", "walk", "lob", "slam"] if phase == 1 else ["walk", "slam", "vents", "lob", "fist"]):
			"walk": walk_on()
			"lob": lob()
			"slam": slam()
			"vents": vents()
			_: fist()
	func walk_on() -> void:                                          # it comes straight at you, slow, and does not look where it treads
		start("walk"); at(0.0, func(): c.state = c.S_CHASE); busy = true; for i in 5: at(i * 0.62, func(): run(toward(), 38.0, 90.0 if phase == 1 else 104.0, 0.38, func(): w.shake = 2.0; if phase > 1: pool(c.position, 14.0, 3.5, "fire", 0.4, 0.0))); end(3.4, 0.6)
	func fist() -> void: start("fist"); wind(0.85); at(0.0, func(): mark(c.position + c.dir * 36.0, 40.0, 0.85, 1.4, {"push": 260.0, "el": "fire"})); at(0.85, func(): strike(0.3); w.shake = 5.0); end(1.3, 1.6)
	func lob() -> void: start("lob"); wind(0.7); for i in 6: at(0.6 + i * 0.3, func(): jab(0.18); mark(inner(yp(0.5) + Vector2(randf_range(-20, 20), randf_range(-16, 16)), 0.95), 20.0, 0.9, 0.9, {"el": "fire", "cb": func(e): pool(e.pos, 16.0, 4.0, "fire", 0.4, 0.0)})); end(3.0, 1.0)
	func slam() -> void: start("slam"); wind(1.0, 0.01); at(0.0, func(): mark(c.position, 60.0, 1.0, 1.6, {"push": 300.0, "el": "fire"})); at(1.0, func(): strike(0.35); w.shake = 7.0; fissures(4, 1.5, 240.0, "fire", 0.9)); end(1.6, 1.9)
	func vents() -> void: start("vents"); wind(0.9, 0.01); at(0.0, func(): for i in 5: band(c.position, 30.0 + i * 34.0, 64.0 + i * 34.0, 0.95, 1.0, {"wait": 0.0 if i % 2 == 0 else 1.0, "el": "fire"})); at(1.0, func(): strike(0.3)); at(2.0, func(): strike(0.3)); end(2.5, 1.4)

class CinderTyrant extends BossFight:
	## A drake that owns a volcano. When it breathes, be behind the black rocks; they last two breaths. The ground burns in bands, never the same one twice.
	func setup() -> void: stand = 78.0; rocks()
	func rocks() -> void: for i in 4: if posts.size() < 4: post(rim(PI * 0.25 + i * PI * 0.5, 0.55), "rock_obsidian", 14.0, 2)
	func roused(ph: int) -> void: at(1.3, func(): rocks()); if ph == 3: at(1.4, func(): for i in 5: pool(rim(i * TAU / 5.0 + 0.7 + (i % 2) * 0.35, 0.84), 19.0, 600.0, "fire", 0.5, 0.0))      # (five patches: not a ring)
	func next() -> void:
		match turn(["claws", "bands", "breath", "charge"] if phase == 1 else (["breath", "charge", "bands", "wing", "claws"] if phase == 2 else ["sky", "breath", "claws", "bands", "charge", "wing"])):
			"bands": bands()
			"breath": breath()
			"charge": charge(1 if phase == 1 else 2)
			"wing": wing()
			"sky": sky()
			_: claws()
	func claws() -> void: start("claws"); for i in 2: at(i * 0.8, func(): wind(0.55); fan(c.position, c.dir.rotated(0.4 if i == 0 else -0.4), 0.9, 62.0, 0.55, 1.0, {"blade": true})); at(0.55 + i * 0.8, func(): strike(0.18)); at(1.7, func(): pose = "claws3"; wind(0.8); fan(c.position, c.dir, 0.6, 92.0, 0.8, 1.5, {"aim": true})); at(2.5, func(): strike(0.3)); end(2.9, 1.5)
	func bands() -> void:
		start("bands"); at(0.0, func(): hop(home, 0.5, 30.0)); at(0.55, func(): wind(0.9, 0.01); for r in 3 if phase > 1 else 2: for i in 5: if i % 2 == r % 2: band(home, i * 40.0, (i + 1) * 40.0, 0.9, 1.1, {"wait": r * 1.05})); for r in 3 if phase > 1 else 2: at(1.45 + r * 1.05, func(): strike(0.3)); if r > 0: at(1.45 + r * 1.05 - 0.6, func(): show("w", 0.6))
		end(2.9 if phase == 1 else 4.0, 1.6)
	func breath() -> void:                                           # a stream of fire, swept right round. The rocks stop it, twice
		start("breath"); at(0.0, func(): if posts.is_empty(): rocks()); at(0.1, func(): hop(home + Vector2(0, -10), 0.5, 30.0)); var way := 1.0 if randf() < 0.5 else -1.0
		at(0.65, func(): wind(1.2, 0.01); cry(1.0); beam(home + Vector2(0, -10), toward().rotated(-way * 0.7), 230.0, 12.0, 1.2, 3.6, way * (1.05 if phase < 3 else 1.3), 1.3, "fire", {"me": true, "mouth": Vector2(47, -65)})); at(1.85, func(): keep(3.6)); at(5.4, func(): for o in posts.duplicate(): break_post(o)); end(5.6, 2.4)
	func charge(n: int) -> void: start("charge"); for i in n: at(i * 1.7, func(): wind(0.9); lane(c.position, c.dir, 400.0, 19.0, 0.9, 0.0, {"dry": true, "aim": true})); at(0.9 + i * 1.7, func(): run(c.dir, 400.0, 400.0, 1.4, Callable(), {"crash": func(o): if o != null: daze(3.2), "each": func(p): pool(p, 14.0, 4.5, "fire", 0.4, 0.0), "gap": 24.0})); end(n * 1.7 + 0.5, 1.4)
	func wing() -> void: start("wing"); wind(0.8); at(0.8, func(): keep(2.4); drag(-74.0, 2.4)); for i in 5: at(1.0 + i * 0.4, func(): spread(3 + i % 2, 0.7, 150.0, 0.7, "flame")); end(3.6, 1.8)
	func sky() -> void:                                              # it goes up, and the mountain falls; then it lands on you
		start("sky"); wind(0.8, 0.01); cry(1.0); at(0.8, func(): take_off(0.45)); for i in 16: at(1.3 + i * 0.2, func(): mark(yp(0.4) if i % 4 == 0 else rim(randf() * TAU, sqrt(randf()) * 0.92), 23.0, 0.95, 1.0, {"el": "fire"}))
		at(4.6, func(): soar(56.0, 1.6, 1.9, {"follow": 0.45, "pace": 98.0, "el": "fire", "push": 320.0}, func(p): w.shake = 8.0; Sfx.play("boom", 0.8); brim(0.95, "fire", ways(2, 0.5), 0.0, p); at(0.95, func(): jab(0.3); pour(120.0, 260.0)))); end(7.6, 2.4)      # 1.28.0: the fire stands round it for a moment before it rolls out
	func ended() -> void: hide(false)

# ================================================================== the crystal highlands
class Shardgrinder extends BossFight:
	## A mine boss. Three rails cross his ring and the carts run on time, him or no him. A cart will stop anyone.
	var due := 5.0; var rail := 0
	func setup() -> void: stand = 54.0; due = 4.0
	func tock(dt: float) -> void:
		due -= dt
		if due <= 0.0: due = 4.2 if phase == 1 else 2.9; cart()
	func cart() -> void:
		rail = (rail + 1 + randi() % 2) % 3; var y: float = home.y + ry * [-0.5, 0.0, 0.5][rail]; var left := randf() < 0.5; var half: float = rx * sqrt(1.0 - pow([-0.5, 0.0, 0.5][rail], 2)); var d := Vector2.RIGHT if left else Vector2.LEFT; var from := Vector2(home.x - d.x * half, y)
		lane(from, d, half * 2.0, 13.0, 1.3, 0.0, {"dry": true, "cb": func(_e): if on and not over: roll(from, d, 330.0, 13.0, 1.6, 1.3, "minecart", {"bounce": false, "boss": func(o): if c.winded <= 0.0: stop_roller(o); drop_move(); daze(3.4)})})
	func next() -> void:
		match turn(["pick", "shards", "blast", "pick"] if phase == 1 else ["pick", "blast", "shards", "spin", "pick"]):
			"shards": shards()
			"blast": blast()
			"spin": spin()
			_: pick()
	func pick() -> void: start("pick"); wind(0.7); at(0.0, func(): lane(c.position, c.dir, 88.0, 13.0, 0.7, 1.3, {"aim": true})); at(0.7, func(): strike(0.2); w.shake = 3.0); at(0.95, func(): wind(0.5); fan(c.position, c.dir, 1.2, 58.0, 0.5, 1.0, {"blade": true, "el": ""})); at(1.45, func(): strike(0.2)); at(1.7, func(): wind(0.75); lane(c.position, c.dir, 120.0, 13.0, 0.75, 1.5, {"aim": true})); at(2.45, func(): strike(0.35); w.shake = 4.0); end(2.8, 1.6)
	func shards() -> void: start("shards"); wind(0.7); for i in 3: at(0.6 + i * 0.5, func(): c.strike_t = 0.2; spread(5 + i, 1.2, 130.0, 0.7, "crystal")); end(2.3, 1.1)
	func blast() -> void: start("blast"); wind(0.6); for i in 4: at(0.5 + i * 0.3, func(): c.strike_t = 0.2; var q := inner(yp(0.4) + Vector2.RIGHT.rotated(i * TAU / 4.0) * 30.0, 0.92); mark(q, 32.0, 1.5, 1.2, {"el": "crystal", "push": 220.0})); end(3.0, 1.1)
	func spin() -> void: start("spin"); wind(0.8); at(0.8, func(): c.state = c.S_ATTACK; c.strike_t = 2.4); for i in 5: at(0.55 + i * 0.5, func(): mark(c.position + toward() * 20.0, 46.0, 0.45, 0.9, {"el": ""})); at(0.95 + i * 0.5, func(): run(toward(), 36.0, 170.0, 0.0); FxSheet.blow(w, "slash", c.position, toward(), "crystal", true)); end(3.6, 2.2)

class PrismEye extends BossFight:
	## An eye on a stalk of light. It looks at its mirrors and its mirrors look at you. Break them: with none left, it can only look at itself.
	func setup() -> void: stand = 110.0; mirrors(4)
	func mirrors(n: int) -> void: for i in n: if things("crystal_p").size() < 4: thing("crystal_p", rim(PI * 0.25 + i * PI * 0.5 + randf_range(-0.2, 0.2), 0.68), 0.022, func(): if on and not over: at(0.05, func(): if things("crystal_p").is_empty(): daze(5.0)), "shield")
	func roused(_ph: int) -> void: at(1.4, func(): mirrors(4))
	func next() -> void:
		if things("crystal_p").is_empty() and last != "regrow": start("regrow"); wind(1.4, 0.01); at(1.4, func(): strike(); mirrors(4)); end(1.8, 1.6); return
		match turn(["glance", "bounce", "stare", "rings"] if phase == 1 else ["bounce", "stare", "glance", "rings", "bounce", "wheel"]):
			"bounce": bounce()
			"stare": stare()
			"rings": rings()
			"wheel": wheel()
			_: glance()
	func glance() -> void: start("glance"); for i in 3: at(i * 0.8, func(): wind(0.65); lane(c.position, c.dir, 300.0, 7.0, 0.65, 1.0, {"aim": true, "el": "crystal"})); at(0.65 + i * 0.8, func(): strike(0.14)); end(2.6, 1.3)
	func bounce() -> void:                                           # eye to mirror, mirror to you: every mirror left is a line
		start("bounce"); wind(1.0, 0.01); at(0.0, func(): var q := yp(0.2); for m in things("crystal_p"): var a: Vector2 = m.position; lane(c.position, (a - c.position).normalized(), c.position.distance_to(a), 4.0, 1.05, 0.8, {"dry": true}); lane(a, (q - a).normalized(), 330.0, 7.0, 1.05, 1.1, {"el": "crystal"})); at(1.05, func(): strike(0.3))
		if phase > 1: at(1.3, func(): wind(0.8, 0.01); var q := yp(0.3); for m in things("crystal_p"): var a: Vector2 = m.position; lane(a, (q - a).normalized(), 330.0, 7.0, 0.85, 1.1, {"el": "crystal"})); at(2.15, func(): strike(0.3))
		end(1.6 if phase == 1 else 2.7, 1.5)
	func stare() -> void: start("stare"); wind(1.0, 1.2); at(0.0, func(): beam(c.position, c.dir, 260.0, 8.0, 1.0, 2.8, 0.55 if randf() < 0.5 else -0.55, 1.1, "light", {"me": true, "mouth": Vector2(12, -71)})); at(1.0, func(): keep(2.8)); end(4.0, 1.9)
	func rings() -> void: start("rings"); var a := randf() * TAU; for i in 2: at(i * 1.6, func(): wind(1.35, 0.01); orbs(18, 1.35, {"look": "glint", "gaps": ways(1, 0.66, a + i * 2.1)})); at(1.35 + i * 1.6, func(): jab(0.2); loose(96.0)); end(3.4, 1.3)
	func wheel() -> void: start("wheel"); at(0.0, func(): hop(home, 0.6, 16.0)); at(0.65, func(): wind(0.9, 0.01); var a := randf() * TAU; var way := 0.6 if randf() < 0.5 else -0.6; for i in 3: beam(home, Vector2.RIGHT.rotated(a + i * TAU / 3.0), 215.0, 6.0, 0.95, 5.2, way, 1.0, "light", {"me": true})); at(1.6, func(): keep(5.0)); at(4.0, func(): for e in c.extra: if String(e.kind) == "beam": e.spin = -float(e.spin)); end(6.9, 2.2)

class PrismSovereign extends BossFight:
	## A queen behind three crystals. While one stands she is shielded. They light in turn, and only the lit one can be broken.
	var lit := 0.0
	func setup() -> void: stand = 96.0; raise_them()
	func raise_them() -> void:
		c.wards.clear(); var a := randf() * TAU
		for i in 3: var g = thing("crystal_c", rim(a + i * TAU / 3.0, 0.62), 0.02, func(): if on and not over: at(0.05, func(): down()), "shield"); c.wards.append(g)
	func down() -> void: if c.wards.filter(func(g): return is_instance_valid(g) and g.state != g.S_DEAD).is_empty(): daze(5.0)
	func roused(_ph: int) -> void: at(1.4, func(): for g in things("crystal_c"): g.on_break = Callable(); guests.erase(g); g._die_now()); at(1.5, func(): raise_them())
	func tock(dt: float) -> void:
		var L := things("crystal_c"); lit += dt
		for i in L.size():
			var yes := int(lit / 5.5) % L.size() == i; (L[i] as Creature).modulate = Color(1.7, 1.7, 1.7) if yes else Color(0.55, 0.55, 0.7)
			if not yes: L[i].hp = minf(L[i].max_hp, float(L[i].get_meta("was", L[i].max_hp)))
			L[i].set_meta("was", L[i].hp)
	func next() -> void:
		if things("crystal_c").is_empty() and step_n % 7 == 6: start("raise"); wind(1.2, 0.01); at(1.2, func(): strike(); raise_them()); end(1.6, 1.0); return
		match turn(["fan", "beams", "steps", "fan", "nova"] if phase == 1 else (["beams", "steps", "nova", "fan", "lances"] if phase == 2 else ["mirror", "lances", "beams", "nova", "steps", "fan"])):
			"beams": beams()
			"steps": steps()
			"nova": nova()
			"lances": lances()
			"mirror": mirror()
			_: fans()
	func fans() -> void: start("fan"); wind(0.6); for i in 4: at(0.5 + i * 0.42, func(): pose = "fan" if i % 2 == 0 else "fan2"; jab(0.2); show("h", 0.4); spread(3 + i % 2 * 2, 0.8 + i * 0.12, 135.0, 0.75, "crystal")); end(2.4, 1.1)
	func beams() -> void: start("beams"); at(0.0, func(): hop(home, 0.6, 24.0)); at(0.65, func(): wind(1.0, 0.01); var a := randf() * TAU; var n := 3 if phase < 3 else 4; var way := 0.62 if randf() < 0.5 else -0.62; for i in n: beam(home, Vector2.RIGHT.rotated(a + i * TAU / n), 215.0, 7.0, 1.05, 4.6, way, 1.1, "light", {"me": true})); at(1.7, func(): keep(4.5)); end(6.4, 2.1)
	func steps() -> void:                                            # she steps from place to place, and each place she leaves goes off
		start("steps"); for i in 3 if phase == 1 else 4: at(0.02 + i * 0.8, func(): show("w", 0.28)); at(0.3 + i * 0.8, func(): mark(c.position, 40.0, 0.95, 1.2, {"el": "crystal", "push": 200.0}); blink(yp() + Vector2.RIGHT.rotated(randf() * TAU) * 78.0); jab(0.2); show("h", 0.46); spread(3, 0.5, 140.0, 0.7, "crystal")); end(0.8 + (3 if phase == 1 else 4) * 0.8, 1.6)
	func nova() -> void: start("nova"); wind(1.0, 0.01); for i in 3: at(0.9 + i * 0.75, func(): jab(0.2); w.shake = 3.0; var a := randf() * PI; for k in 3: var d := Vector2.from_angle(a + k * PI / 3.0); lane(yp(0.2) - d * 150.0, d, 300.0, 9.0, 0.8, 0.9, {"el": "crystal"})); end(3.4, 1.4)
	func lances() -> void:
		start("lances"); wind(1.25, 0.01)
		for r in 3: at(1.3 + r, func(): jab(0.3)); if r < 2: at(1.62 + r, func(): show("w", 0.66))
		for r in 3: at(0.4 + r * 1.0, func(): var gap := randi() % 6; rows(r % 2 == 0, 7, 12.0, 0.95, 1.0, [gap, gap + 1], {"el": "crystal"})); end(3.8, 1.5)
	func mirror() -> void: start("mirror"); at(0.0, func(): hop(home, 0.6, 24.0)); at(0.65, func(): wind(2.0, 0.01); cry(1.0); var a := randf() * TAU; shelter([rim(a, 0.6), rim(a + PI, 0.6)], 25.0, 2.1, 1.8, {"el": "crystal"})); at(2.8, func(): strike(0.4)); at(2.9, func(): spread(5, 1.0, 130.0, 0.7, "glint")); end(3.6, 2.4)

# ================================================================== the north
class Grimfrost extends BossFight:
	## A troll chief, and three fires. When he calls the cold down, the fires are all that keeps you alive; so he puts them out.
	func setup() -> void: stand = 54.0; fires()
	func fires() -> void: for i in 3: if posts.filter(func(o): return String(o.prop) == "campfire").size() < 3: post(rim(-PI * 0.5 + i * TAU / 3.0, 0.55), "campfire", 8.0, 1)
	func roused(_ph: int) -> void: at(1.4, func(): fires())
	func next() -> void:
		match turn(["axe", "snow", "cold", "leap"] if phase == 1 else ["leap", "axe", "cold", "wall", "snow", "axe"]):
			"snow": snow()
			"cold": cold()
			"leap": leap(1 if phase == 1 else 2)
			"wall": wall()
			_: axe()
	func axe() -> void: start("axe"); wind(0.75); at(0.0, func(): fan(c.position, c.dir, 1.3, 62.0, 0.75, 1.1, {"blade": true, "aim": true, "el": ""})); at(0.75, func(): strike(0.2)); at(1.05, func(): wind(0.6); fan(c.position, -c.dir, 1.3, 62.0, 0.6, 1.1, {"blade": true, "el": ""})); at(1.65, func(): strike(0.2)); at(1.95, func(): wind(0.85); lane(c.position, c.dir, 130.0, 14.0, 0.85, 1.6, {"aim": true})); at(2.8, func(): strike(0.35); w.shake = 5.0); end(3.2, 1.7)
	func snow() -> void:                                             # great handfuls of snow: at you, and at the fires
		start("snow"); wind(0.7); at(0.6, func(): c.strike_t = 0.2; if posts.size() > 1: var o: Dictionary = posts[randi() % posts.size()]; mark(o.pos, 24.0, 1.1, 0.6, {"el": "frost", "slow": 1.5, "cb": func(_e): if posts.has(o): break_post(o)})); for i in 4: at(0.8 + i * 0.4, func(): c.strike_t = 0.2; mark(yp(0.4), 24.0, 0.85, 0.9, {"el": "frost", "slow": 1.5})); end(3.0, 1.1)
	func cold() -> void:
		start("cold"); at(0.0, func(): if posts.is_empty(): fires()); wind(2.4, 0.01); cry(1.0); at(0.1, func(): shelter(posts.map(func(o): return o.pos), 30.0, 2.4, 1.8, {"el": "frost", "slow": 3.0})); at(2.5, func(): strike(0.4)); end(3.0, 1.9)
	func leap(n: int) -> void: start("leap"); wind(0.7); for i in n: at(0.65 + i * 1.1, func(): var q := yp(0.35); mark(q, 42.0, 0.88, 1.4, {"push": 260.0, "el": "frost"}); hop(q, 0.88, 46.0, func(): spread(3, 0.6, 150.0, 0.6, "snowflake"))); end(0.8 + n * 1.1, 1.7)
	func wall() -> void: start("wall"); wind(0.8, 0.01); at(0.3, func(): var a := toward().angle(); for i in 5: lane(c.position, Vector2.RIGHT.rotated(a + (i - 2) * 0.42), 210.0, 9.0, 0.95, 1.0, {"el": "frost", "slow": 1.5})); at(1.3, func(): strike(0.3)); end(1.9, 1.3)

class Whitemane extends BossFight:
	## An old yeti. Its snowballs stay where they land, as big as you are. When it brings the mountain down, get behind one.
	func setup() -> void: stand = 62.0
	func next() -> void:
		match turn(["throw", "swipe", "throw", "slide", "leap"] if phase == 1 else ["throw", "slide", "leap", "swipe", "throw", "slide", "roar"]):
			"swipe": swipe()
			"slide": avalanche()
			"leap": leaps(2 if phase == 1 else 3)
			"roar": roar()
			_: throw_snow()
	func throw_snow() -> void: start("throw"); for i in 2 if phase == 1 else 3: at(i * 0.8, func(): wind(0.6)); at(0.6 + i * 0.8, func(): strike(0.2); mark(yp(0.35), 27.0, 0.75, 1.1, {"el": "frost", "push": 200.0, "cb": func(e): if posts.size() < 5 and post_near(e.pos, 30.0).is_empty(): post(e.pos, "rock_snow", 14.0, 2)})); end((2 if phase == 1 else 3) * 0.8 + 0.9, 1.1)
	func swipe() -> void: start("swipe"); for i in 2: at(i * 0.75, func(): wind(0.55); fan(c.position, c.dir.rotated(0.4 if i == 0 else -0.4), 1.0, 60.0, 0.55, 1.0, {"blade": true, "el": "", "push": 180.0})); at(0.55 + i * 0.75, func(): strike(0.18)); at(1.6, func(): pose = "swipe3"; wind(0.8, 0.01); mark(c.position + c.dir * 30.0, 54.0, 0.8, 1.5, {"push": 300.0})); at(2.4, func(): strike(0.3); w.shake = 6.0); end(2.8, 1.8)
	func avalanche() -> void:                                        # it comes from the north and takes everything with it
		start("slide"); at(0.0, func(): if posts.is_empty(): post(rim(randf() * TAU, 0.3), "rock_snow", 14.0, 2)); at(0.1, func(): hop(rim(-PI * 0.5, 0.78), 0.6, 30.0)); at(0.75, func(): wind(2.1, 0.01); cry(1.0); w.shake = 4.0; mark(home + Vector2(0, -900.0), 1300.0, 2.2, 1.9, {"block": true, "push": 320.0, "el": "frost"}); gale(Vector2.DOWN, 30.0, 2.2))
		at(1.8, func(): w.shake = 5.0); at(3.0, func(): strike(0.5); w.shake = 8.0; for i in 18: FxSheet.blast(w, rim(randf() * TAU, sqrt(randf()) * 0.95), 23.0, "frost"); for o in posts.duplicate(): break_post(o)); end(3.6, 2.4)
	func leaps(n: int) -> void: start("leap"); wind(0.6); for i in n: at(0.55 + i * 1.0, func(): var q := yp(0.4); mark(q, 40.0, 0.82, 1.3, {"push": 240.0}); hop(q, 0.82, 44.0, func(): spread(3, 0.7, 130.0, 0.6, "snowflake"))); end(0.6 + n * 1.0, 1.7)
	func roar() -> void: start("roar"); wind(0.9, 0.01); cry(1.0); for i in 3: at(0.8 + i * 0.6, func(): jab(0.4); rain_down(4, 20.0, "frost", 0.9)); end(2.9, 1.6)

class GlacierHeart extends BossFight:
	## The cold itself. Ice spires shield it. When the white comes down, only the ground at its feet is clear, and it knows you are there.
	func setup() -> void: stand = 68.0; spires(3)
	func spires(n: int) -> void:
		c.wards = c.wards.filter(func(g): return is_instance_valid(g) and g.state != g.S_DEAD); var a := randf() * TAU
		for i in n: if c.wards.size() < 4: c.wards.append(thing("icespike", rim(a + i * TAU / n, 0.6), 0.024, func(): if on and not over: at(0.05, func(): down()), "shield"))
	func down() -> void: if c.wards.filter(func(g): return is_instance_valid(g) and g.state != g.S_DEAD).is_empty(): daze(4.6)
	func roused(ph: int) -> void: at(1.4, func(): spires(2 + ph))
	func next() -> void:
		match turn(["fists", "lances", "white", "breath"] if phase == 1 else (["white", "fists", "rain", "lances", "breath"] if phase == 2 else ["white", "freeze", "lances", "rain", "breath", "fists"])):
			"lances": lances()
			"white": white()
			"breath": breath()
			"rain": rain()
			"freeze": freeze()
			_: fists()
	func fists() -> void: start("fists"); for i in 2: at(i * 1.0, func(): wind(0.8); mark(c.position + c.dir * 42.0, 40.0, 0.8, 1.2, {"push": 220.0})); at(0.8 + i * 1.0, func(): strike(0.2); w.shake = 5.0); at(2.0, func(): pose = "fists3"; wind(1.0, 0.01); mark(c.position, 66.0, 1.0, 1.6, {"push": 300.0})); at(3.0, func(): strike(0.35); w.shake = 7.0; fissures(4, 1.5, 250.0, "frost", 0.9)); end(3.6, 2.2)
	func lances() -> void:                                           # spears of ice up out of the floor, in lines that walk toward you
		start("lances"); wind(1.2, 0.01); for r in 3: at(1.27 + r * 0.8, func(): jab(0.29)); if r < 2: at(1.58 + r * 0.8, func(): show("w", 0.46))
		for r in 3: at(0.4 + r * 0.8, func(): var d := toward(0.2); for k in 3: var o: Vector2 = c.position + d.orthogonal() * (k - 1) * 40.0; lane(o, d, 260.0, 9.0, 0.9, 1.0, {"el": "frost", "slow": 1.5})); end(3.4, 1.4)
	func white() -> void:                                            # the whiteout: run to it, then get away from its feet
		start("white"); wind(1.9, 0.01); cry(1.0); at(0.0, func(): band(c.position, 70.0 + c.radius * 0.5, 460.0, 1.95, 1.7, {"el": "frost", "slow": 3.0})); at(1.95, func(): strike(0.3)); at(2.3, func(): pose = "white2"; wind(0.9, 0.01); mark(c.position, 78.0, 0.95, 1.6, {"push": 320.0})); at(3.25, func(): strike(0.35); w.shake = 7.0); end(3.8, 2.4)
	func breath() -> void: start("breath"); wind(1.0, 0.7); at(0.0, func(): beam(c.position, c.dir, 230.0, 15.0, 1.0, 2.9, 0.5 if randf() < 0.5 else -0.5, 1.0, "frost", {"me": true, "mouth": Vector2(50, -29)})); at(1.0, func(): keep(2.8)); end(4.1, 1.9)
	func rain() -> void: start("rain"); wind(0.8, 0.01); at(0.8, func(): keep(3.0)); for i in 14: at(0.5 + i * 0.2, func(): mark(yp(0.4) if i % 3 == 0 else rim(randf() * TAU, sqrt(randf()) * 0.92), 22.0, 0.95, 0.9, {"el": "frost", "cb": func(e): if i % 4 == 0: pool(e.pos, 22.0, 7.0, "frost", 0.0, 1.5)})); end(4.1, 1.3)
	func freeze() -> void:                                           # rows of ice, then the rows between them
		start("freeze"); at(0.0, func(): hop(home, 0.7, 16.0)); at(0.75, func(): wind(1.0, 0.01); rows(true, 7, 13.0, 1.05, 1.2, [1, 3, 5], {"el": "frost"})); at(1.85, func(): strike(0.2); rows(false, 9, 13.0, 1.0, 1.2, [0, 2, 4, 6, 8], {"el": "frost"})); at(2.9, func(): strike(0.2); rows(false, 9, 13.0, 0.95, 1.2, [1, 3, 5, 7], {"el": "frost"})); end(4.0, 2.2)
