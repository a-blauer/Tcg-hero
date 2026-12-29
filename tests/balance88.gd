extends RefCounted
## 0.88.0: the numbers behind "is combat too easy": a hero with the kit a typical player has at each zone's recommended level, against that zone's
## enemies. Used by the peek mode balance88 (a full report, with simulated fights) and the smoke section _balance88 (the ratios it asserts).

## How often a typical player has honed the sword by each zone (ZONE_ORDER). Honing +1 and +2 take flint, which the Greenlands' stone gives;
## +3 and up take crystal, which only turns up in chests until the Glimmer Highlands.
const HONE := [0, 1, 1, 2, 2, 2, 2, 3, 3, 3, 4, 5]
## Statue boons picked up along the way: one statue in every zone before this one, in the order the game deals them out (hp, mana, crit, atk).
const BOON := [["hp", 6], ["mana", 4], ["crit", 1], ["atk", 2]]

static func rec(b: String) -> int: return G.rec_level(G.level_of(b))

static func kit(b: String, opts := {}) -> void:
	## Dresses the hero as a typical player is at zone b's recommended level. opts: "bare" (no food, deck, studies, relics, boons, set),
	## "level" (another level), "hone" (another honing), "lead" (the element of the deck's first card).
	var i: int = (DB.ZONE_ORDER as Array).find(b); var reg: int = G.region_of(b); var lv: int = int(opts.get("level", rec(b))); var bare: bool = opts.get("bare", false)
	var no: Array = opts.get("no", [])                                 # sources to leave out, to see what each is worth: food, deck, set, studies, relics, boons, skills
	var p: Dictionary = G.state.player
	p.level = lv; p.xp = 0; p.weapon = "sword"; p.owned = ["sword"]; p.perks = []
	var g := 1
	for k in range(1, 7):
		if int(DB.GEAR_LEVEL[k]) <= lv and int(DB.GEAR_REGION[k]) <= reg: g = k
	p["wgot"] = ["sword_%d" % g]; p["wbest"] = {"sword": g}; p["wgrade"] = {"sword": g}; p.wlv = {"sword": 1 + int(opts.get("hone", HONE[i]))}
	p["gear"] = []; p["equip"] = {}
	for slot in DB.GEAR_SLOTS:
		var gid := "%s_%d" % [slot, g]; p.gear.append(gid); p.equip[slot] = gid
	if bare or no.has("set"): p.equip.erase("feet")                 # no set
	if no.has("food"): bare = true
	p["full"] = 0.0 if bare else 80.0; p["dish"] = "" if bare else "dish%d" % (reg + 1)
	bare = opts.get("bare", false)
	p["skills"] = {}
	if no.has("skills"): lv = 1
	var passives := ["edge", "vigor", "poise", "edge", "vigor", "poise", "edge", "vigor", "poise"]      # half the points on the always-on skills, half on abilities
	var want := (lv - 1) / 2
	for id in passives:
		if want <= 0: break
		if G.can_learn(id) == "": G.learn(id); want -= 1
	lv = int(p.level)
	G.state.studies = [] if (bare or i < 6 or no.has("studies")) else ["hide", "edge"]
	G.state.relics = [] if (bare or no.has("relics")) else (DB.ZONE_ORDER as Array).slice(0, i)
	G.state.boons = {"hp": 0, "mana": 0, "crit": 0, "atk": 0}
	if not bare and not no.has("boons"):
		for k in i: G.state.boons[BOON[k % 4][0]] = int(G.state.boons[BOON[k % 4][0]]) + int(BOON[k % 4][1])
	# the deck: three cards from here and the rest from the zones before, two of them Uncommon (one in the first zone, three cards in all). 1.28.1: it gives its
	# owner nothing out in the zones (_balance88 checks that); what it used to give a typical hero is in G.BASE_HP and G.level_damage()
	G.state.cards = G.state.cards.filter(func(c): return not c.get("b88", false))
	p.deck = []
	for k in G.deck_size(): p.deck.append(0)
	if not bare and not no.has("deck"):
		var n := 3 if i == 0 else 8; var picked := []
		var mine: Array = DB.by_biome.get(b, []).duplicate()
		for k in mini(3, mine.size()): picked.append(mine[k])
		var back := i - 1; var round_n := 0
		while picked.size() < n:
			var zb: String = DB.ZONE_ORDER[maxi(0, back)]; var ids: Array = DB.by_biome.get(zb, [])
			if not ids.is_empty(): picked.append(ids[(3 + round_n) % ids.size()])
			back -= 1
			if back < 0: back = i - 1; round_n += 1
		if opts.has("lead"):
			for sp in DB.species:
				if not DB.species[sp].get("enemy", false) and String(DB.species[sp].element) == String(opts.lead) and not DB.species[sp].get("boss", false): picked[0] = sp; break
		for k in picked.size():
			var c := G.make_card({"sp": picked[k], "v": 1 if k in [1, 4] else 0, "mods": [], "lvl": G.level_of(b)}, "essence"); c["b88"] = true; p.deck[k] = int(c.uid)
	G.recalc()

static func hit_avg() -> float:
	## What one swing of the sword does on average, as a share of the weapon's damage: the combo's three blows (1, 1, 1.7) with
	## Finisher on the third, and criticals at the hero's chance.
	var steps: Array = DB.WEAPONS.sword.combo; var sum := 0.0
	for k in steps.size(): sum += float(steps[k][0]) * (1.0 + (G.skill_v("finish") / 100.0 if k == steps.size() - 1 else 0.0))
	var crit := clampf((5.0 + float(G.bonus.crit) + G.skill_v("precision")) / 100.0, 0.0, 1.0)
	return sum / steps.size() * (1.0 + 0.6 * crit)

static func taken(raw: float, hp_now := 1e9) -> float:
	## What a blow of raw damage takes off the hero after armor and skills.
	return raw * (1.0 - float(G.bonus.def) / 100.0) * (1.0 - G.skill_v("poise") / 100.0) * ((1.0 - G.skill_v("laststand") / 100.0) if hp_now < G.max_hp() / 3.0 else 1.0)

static func foes(w, b: String, at: Vector2) -> Dictionary:
	## The zone's enemies as they come: spawned for real, so every multiplier the game applies is in their numbers. Returns name -> [max_hp, atk, plain blow multiplier].
	var lvl: int = G.level_of(b); var out := {}
	var plans := {
		"normal": {"sp": G.zone_foe(b, "mA"), "v": 0, "mods": [], "lvl": lvl},
		"folk": {"sp": G.zone_foe(b, "f1"), "v": 0, "mods": [], "lvl": lvl, "room": 0, "delve": true},
		"lead": {"sp": G.zone_foe(b, "mA"), "v": 0, "mods": ["elder"], "lvl": lvl + 1},
		"champion": {"sp": G.zone_foe(b, "f2"), "v": 0, "mods": ["giant"], "lvl": lvl, "room": 0, "delve": true},
		"named": {"sp": named_sp(w, b), "v": 2, "mods": ["giant", "elder"], "lvl": lvl + 2, "boss": true, "tag": "rare88"},
		"boss": {"sp": String(DB.ISLE_BOSS[b]), "v": 2, "mods": ["elder"], "lvl": lvl + 2, "boss": true, "tag": "isle_" + b, "look": 0}}
	for k in plans:
		if String(plans[k].sp) == "": continue
		plans[k]["crowd"] = 1
		var c = w.spawn_creature(plans[k], at + Vector2(400, 400))
		var kind: String = c.plain(); var mult: float = {"bite": 1.0, "sting": 0.7, "spit": 1.0}.get(kind, 1.0)      # a sting's second jab lands inside the hero's moment of grace
		out[k] = [float(c.max_hp), float(c.atk), mult, String(plans[k].sp)]
		w.creatures.erase(c); c.queue_free()
	return out

static func named_sp(w, b: String) -> String:
	## The zone's first named beast (one of its own creatures with a lair, met two levels up as an alpha).
	for q in w.pois:
		if String(q.kind) == "rare" and String(q.biome) == b: return String(q.sp)
	return ""

static func table(w, b: String, at: Vector2) -> Dictionary:
	## Blows to kill and the share of health an enemy blow takes, for zone b as the hero now stands.
	var wd: float = G.weapon_damage(); var mhp: float = G.max_hp(); var f := foes(w, b, at); var out := {"wd": wd, "hp": mhp, "avg": hit_avg(), "mana": G.max_mana()}
	for k in f:
		var row: Array = f[k]; var blow: float = taken(float(row[1]) * float(row[2]))
		out[k] = {"hp": row[0], "atk": row[1], "blows": float(row[0]) / wd, "swings": float(row[0]) / (wd * hit_avg()), "share": blow / mhp,
			"guard": G.max_mana() / maxf(4.0, float(row[1]) * float(row[2]) * 0.55), "sp": row[3]}
	return out

## ---- a simulated fight: a bot hero against one party, run by the game itself
const MOVES := ["move_left", "move_right", "move_up", "move_down"]

static func party(b: String, kind: String) -> Array:
	## Who the bot meets: "party" is an open-country hunting party at its largest (two on the first ground, three from danger 3, four from danger 6), its
	## first an elder a level up from danger 3; "band" is a dungeon band of three (a second-rank fighter and two of the zone's folk).
	var lvl: int = G.level_of(b); var out := []
	if kind == "band":
		for what in ["f2", "f1", "f1"]: out.append({"sp": G.zone_foe(b, what), "v": 0, "mods": [], "lvl": lvl, "room": 88, "delve": true, "crowd": 1})
		return out
	var n := 2 if lvl <= 2 else (3 if lvl <= 5 else 4)
	for k in n: out.append({"sp": G.zone_foe(b, "mA"), "v": 0, "mods": ["elder"] if k == 0 and lvl >= 3 else [], "lvl": lvl + (1 if k == 0 and lvl >= 3 else 0), "crowd": 1})
	return out

static func open_spot(w, near: Vector2) -> Vector2:
	## Somewhere near with open ground all round, so the bot can walk straight at what it fights.
	for r in range(0, 2400, 48):
		for k in 12:
			var c: Vector2 = near + Vector2(r, 0).rotated(k * TAU / 12.0); var ok := true
			for ring in [30.0, 60.0, 95.0]:
				for j in 12:
					if not w.free_at(c + Vector2(ring, 0).rotated(j * TAU / 12.0), 9.0): ok = false; break
				if not ok: break
			if ok: return c
	return near

static func _press(dir: Vector2) -> void:
	for a in MOVES: Input.action_release(a)
	if dir.x > 0.2: Input.action_press("move_right", minf(1.0, dir.x))
	if dir.x < -0.2: Input.action_press("move_left", minf(1.0, -dir.x))
	if dir.y > 0.2: Input.action_press("move_down", minf(1.0, dir.y))
	if dir.y < -0.2: Input.action_press("move_up", minf(1.0, -dir.y))

static func fight(tree: SceneTree, w, b: String, kind: String, bot: String, limit := 60.0) -> Dictionary:
	## One fight, run in the world at game speed: the bot walks to the nearest enemy and swings as fast as the sword allows ("brawl"), and the
	## "guard" bot also raises its shield when an enemy next to it is about to strike, as a player who watches the wind-ups does. Returns the time
	## to clear the party, the health lost (as a share of the hero's), the hits taken, and whether the hero went down.
	var p = w.player; for cc in w.creatures:
		if is_instance_valid(cc): cc.queue_free()
	w.creatures.clear(); await tree.physics_frame
	p.hp = G.max_hp(); p.mana = G.max_mana(); p.iframes = 0.0; p.state = Player.MOVE; p.dead = false; p.knock = Vector2.ZERO; p.burn_t = 0.0; p.chill_t = 0.0; p.snare_t = 0.0
	var at: Vector2 = open_spot(w, p.position); p.position = at; var list := party(b, kind); var foes := []
	for k in list.size():
		var c = w.spawn_creature(list[k], w._free_near(at + Vector2(70, 0).rotated(-0.5 + 0.5 * k)))
		c.aggro = true; c.state = Creature.S_CHASE; foes.append(c)
	var t := 0.0; var hits0: int = p.hits_taken; var low: float = p.hp; var down := false; var dt := 1.0 / float(Engine.physics_ticks_per_second) * Engine.time_scale; var blocks0: int = p.blocks
	var guarding := false; var was := {}; var winds := 0; var strikes := 0; var broken := 0; var far := 0; var gap := 0.0
	while t < limit:
		await tree.physics_frame; t += dt
		if p.dead: down = true; break
		low = minf(low, p.hp)
		var live := foes.filter(func(c): return is_instance_valid(c) and c.state != Creature.S_DEAD)
		if live.is_empty(): break
		for c in live:                                                 # what the enemies do: wind-ups begun, blows struck, wind-ups broken off, blows struck out of reach
			var s0: int = int(was.get(c, -1)); var s1: int = c.state
			if s1 == Creature.S_WINDUP and s0 != s1: winds += 1
			if s1 == Creature.S_ATTACK and s0 == Creature.S_WINDUP:
				strikes += 1; var dd: float = c.position.distance_to(p.position); gap += dd
				if c.atk_kind in ["bite", "sting"] and dd >= 22.0 + c.radius + Creature.CARRY * (1.0 if c.atk_kind == "bite" else 0.8): far += 1
			if s0 == Creature.S_WINDUP and s1 in [Creature.S_RECOVER, Creature.S_STUN, Creature.S_CHASE]: broken += 1
			was[c] = s1
		var near = live[0]
		for c in live:
			if c.position.distance_to(p.position) < near.position.distance_to(p.position): near = c
		var to: Vector2 = near.position - p.position; p.auto_aim = to.normalized() if to.length() > 1.0 else Vector2.RIGHT
		var threat := false
		if bot == "guard":
			for c in live:
				if c.state == Creature.S_WINDUP and c.wind_total - c.wind < 0.3 and c.position.distance_to(p.position) < 70.0: threat = true
				if c.state == Creature.S_ATTACK and c.position.distance_to(p.position) < 50.0 and c.atk_kind in ["charge", "leap"]: threat = true
		if threat and not guarding: Input.action_press("special"); guarding = true; p.auto_aim = (near.position - p.position).normalized()
		elif not threat and guarding: Input.action_release("special"); guarding = false
		if guarding: _press(Vector2.ZERO); continue
		if to.length() > 24.0 + near.radius: _press(to.normalized())
		else: _press(Vector2.ZERO); p.buffered = 0.18
	_press(Vector2.ZERO); Input.action_release("special"); p.auto_aim = Vector2.ZERO
	var left := foes.filter(func(c): return is_instance_valid(c) and c.state != Creature.S_DEAD).size()
	for c in foes:
		if is_instance_valid(c): c.queue_free()
	w.creatures.clear()
	var out := {"t": t, "lost": (G.max_hp() - (low if not down else 0.0)) / G.max_hp(), "hits": p.hits_taken - hits0, "down": down, "left": left, "blocks": p.blocks - blocks0, "winds": winds, "strikes": strikes, "broken": broken, "far": far, "gap": gap / maxf(1.0, strikes)}
	if down: p.dead = false; p.state = Player.MOVE; p.hp = G.max_hp(); p.respawn_t = 99.0
	return out
