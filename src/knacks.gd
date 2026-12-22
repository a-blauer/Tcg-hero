class_name Knacks
extends RefCounted
## 1.9.0: gear that changes how you fight. Every zone's armor set has a power of its own: two pieces of it wake the power, all four make it more. Two and two gives
## you two. The six metals made at the Crafting Table have one each for a whole set, every charm does something, and a weapon learns a new move at its third
## grade (Steel) and its fifth (Adamant). The words are here (SETS, METALS, CHARMS, MOVES) and so is what they do: the hero tells its Knacks what happens
## (a dash, a blow, a wound, a kill) and they answer. Numbers go by the damage of the weapon in hand, so a power is worth as much late as early.
const SETS := {      # set: [the power's name, what two pieces do, what all four do]
	"Meadowguard": ["Deep Roots", "Stand still for a second and you take 25% less damage.", "Stand still for a second: 40% less damage, and you slowly heal."],
	"Wildflower": ["Fresh Start", "Each kill gives back a dash.", "Each kill gives back every dash, and speeds you up for 3 seconds."],
	"Thornbark": ["Bramble Hide", "What strikes you up close is struck back.", "What strikes you up close is struck back hard, and held in place."],
	"Mosswalker": ["Moss Trail", "Dash through an enemy to poison it.", "Dash through an enemy to poison it and everything near it."],
	"Harvest": ["Reaping Cut", "Every fifth hit cuts everything round you.", "Every third hit cuts everything round you."],
	"Scarecrow": ["Straw Double", "A dash leaves a scarecrow that draws enemies for 2 seconds. Once in 8.", "Your scarecrow lasts 3 seconds and bursts into flame. Once in 6."],
	"Tideguard": ["Breakwater", "When you are hurt, a wave throws everything back. Once in 6 seconds.", "When you are hurt, a wave strikes, throws back and slows. Once in 4."],
	"Driftweave": ["Riptide", "The first hit after a dash sends a wave ahead of you.", "The first hit after a dash sends three waves, fanned out."],
	"Bogiron": ["Mire", "The ground round you slows every enemy on it.", "The ground round you slows enemies, and they take 15% more damage."],
	"Mirefoot": ["Bad Air", "Poisoned enemies burst as they fall, poisoning those nearby.", "Poisoned enemies burst as they fall, and each one heals you a little."],
	"Sporeshell": ["Spore Cloud", "Hurt below 40% health, you stun everything close. Once in 20 seconds.", "Hurt below 60% health, you stun everything close. Once in 12 seconds."],
	"Glowcap": ["Glow Buds", "Using an ability leaves a glowing bud. Walk over it for 12 mana.", "Each ability leaves two buds. They give mana and a little health."],
	"Windrider": ["Gathering Speed", "Keep running to speed up. The first hit at full speed is 60% harder.", "Speed up sooner and faster. The first hit at full speed is doubled."],
	"Nomad": ["Long Road", "You can dash one more time.", "You can dash one more time, and dashes come back 50% faster."],
	"Sunforged": ["Scorched Earth", "The last hit of a combo sets the ground on fire.", "The last hit of a combo sets three patches of ground on fire."],
	"Dunecloak": ["Unseen", "Hold off for 2 seconds to fade from sight. Your next hit is a hard critical.", "Fade after 1 second. Your next hit is a critical for double damage."],
	"Bonewall": ["Bone Shards", "A kill puts a bone shard round you, up to 2. Each stops one hit.", "A kill puts a bone shard round you, up to 4. Each stops one hit."],
	"Dustwalker": ["Dust Devil", "Dash through enemies to blind them.", "A dash ends in a whirl of dust that blinds and strikes all round you."],
	"Emberplate": ["Stoked", "Each wound you take adds 12% damage for 8 seconds, up to 4 times.", "Each wound adds 18% damage for 12 seconds, up to 5 times."],
	"Cinderwrap": ["Fire Walk", "Your dash leaves a trail of fire.", "Your dash leaves a long trail of fire that burns twice as hard."],
	"Prismguard": ["Crystal Shell", "After 8 seconds unhurt, a shell forms and takes the next hit whole.", "The shell forms after 5 seconds, and bursts into shards when it breaks."],
	"Glimmerweave": ["Split Light", "A critical hit throws a shard at another enemy nearby.", "A critical hit throws shards at two other enemies nearby."],
	"Frostbound": ["Cold Welcome", "What strikes you up close freezes where it stands.", "When you are struck, everything close freezes where it stands."],
	"Snowstalker": ["First Snow", "Your dash chills enemies. Hits on chilled enemies are always critical.", "The same, and a chilled enemy shatters as it falls, striking those nearby."]}
const METALS := {    # the grade of all four crafted pieces (or better): [name, what it does]
	1: ["Old Reliable", "Potions heal you 40% more."],
	2: ["Heavy Hand", "The first hit after a dash breaks shields, plates and wind-ups."],
	3: ["Second Wind", "The last hit of a combo gives back 8 mana."],
	4: ["Quick Study", "Each kill takes a second off all your abilities."],
	5: ["Unbroken", "A blow that would fell you leaves you standing. Once in 90 seconds."],
	6: ["Falling Star", "Every eighth hit calls down a star."]}
const CHARMS := {
	1: ["Lodestone", "Things on the ground fly to you from twice as far."],
	2: ["Stout Heart", "A blow for more than a third of your health is halved. Once in 30 seconds."],
	3: ["Light Fingers", "Every third enemy drops extra gold."],
	4: ["Weak Point", "Hits from behind are always critical."],
	5: ["Lifeline", "Below a third of your health, each kill heals you 10%."],
	6: ["Long Stride", "Your dash carries you half as far again."]}
const MOVES := {     # weapon: [[from which grade, name, what it does], ...]
	"sword": [[3, "Cutting Wind", "The last hit of a combo sends a blade of wind ahead."], [5, "Answering Blow", "After a block or a parry, your next hit strikes all round you."]],
	"greatsword": [[3, "Ground Breaker", "The last hit of a combo cracks the ground ahead."], [5, "Undertow", "Charging a whirlwind drags enemies in."]],
	"dagger": [[3, "Twin Fangs", "A dash attack strikes twice."], [5, "Shadow Cut", "A critical hit gives back a dash, once in 2 seconds."]],
	"crossbow": [[3, "Skipping Bolt", "Every third bolt jumps on to a second enemy."], [5, "Loaded Dash", "A dash reloads your crossbow."]]}

# ------------------------------------------------------------------ what is awake
static func worn_now() -> Dictionary:
	## {"set": {set name: pieces}, "metal": grade, "charm": grade}
	var sets := {}; var metal := 9
	for slot in ["head", "body", "hands", "feet"]:
		var id: String = G.worn(slot); var t := int(id.split("_")[1]) if id != "" else 0
		if t >= 100: var s := String(DB.gear(id).set); sets[s] = int(sets.get(s, 0)) + 1; metal = 0
		else: metal = mini(metal, t)
	var ch: String = G.worn("charm"); return {"set": sets, "metal": metal, "charm": int(ch.split("_")[1]) if ch != "" else 0}
static func awake() -> Dictionary:
	## Every power the hero has now: name -> 1, or 2 for a whole zone set.
	var out := {}
	if G.state.is_empty(): return out
	var w := worn_now()
	for s in w.set: if int(w.set[s]) >= 2: out[String(SETS[s][0])] = 2 if int(w.set[s]) >= 4 else 1
	if METALS.has(int(w.metal)): out[String(METALS[int(w.metal)][0])] = 1
	if CHARMS.has(int(w.charm)): out[String(CHARMS[int(w.charm)][0])] = 1
	var wp: Dictionary = G.weapon_now(); var type := String(wp.get("type", G.state.player.weapon))
	for m in MOVES.get(type, []): if int(wp.get("grade", 1)) >= int(m[0]): out[String(m[1])] = 1
	return out
static func list_now() -> Array:
	## Every power awake, in words, and after them the ones that one more piece or a better grade would wake: [[name, words, awake], ...].
	var out := []; var w := worn_now(); var next := []
	for s in w.set:
		var c := int(w.set[s]); var q: Array = SETS[s]
		if c >= 4: out.append([String(q[0]), String(q[2]), true])
		elif c >= 2: out.append([String(q[0]), String(q[1]), true])
		else: next.append(["%s set, one more piece" % s, String(q[1]), false])
	var m := int(w.metal)
	if METALS.has(m): out.append([String(METALS[m][0]), String(METALS[m][1]), true])
	if CHARMS.has(int(w.charm)): out.append([String(CHARMS[int(w.charm)][0]), String(CHARMS[int(w.charm)][1]), true])
	var wp: Dictionary = G.weapon_now()
	for mv in MOVES.get(String(wp.get("type", "")), []):
		if int(wp.get("grade", 1)) >= int(mv[0]): out.append([String(mv[1]), String(mv[2]), true])
		else: next.append(["%s weapon" % String(DB.GEAR_TIER[int(mv[0])]), String(mv[2]), false])
	return out + next
static func about(id: String) -> Array:
	## For a menu, what a piece of gear or a weapon wakes: [[name, words, on now, how far along], ...].
	var out := []; var on: Dictionary = G.knacks
	if ":" in id or DB.WEAPONS.has(id.split("_")[0]):
		var wp: Dictionary = DB.zone_weapon(id) if ":" in id else DB.weapon(id.split("_")[0], int(id.split("_")[1]))
		for m in MOVES.get(String(wp.type), []): if int(wp.grade) >= int(m[0]): out.append([String(m[1]), String(m[2]), true, ""])
		return out
	var t := int(id.split("_")[1]); var slot := id.split("_")[0]; var w := worn_now()
	if slot == "charm":
		if CHARMS.has(t): out.append([String(CHARMS[t][0]), String(CHARMS[t][1]), int(w.charm) == t, ""])
	elif t >= 100:
		var s := String(DB.gear(id).set); var n := int(w.set.get(s, 0)); var p: Array = SETS[s]
		out.append([String(p[0]), String(p[1]), n >= 2 and n < 4, "2 pieces"]); out.append(["", String(p[2]), n >= 4, "4 pieces"])
	elif METALS.has(t): out.append([String(METALS[t][0]), String(METALS[t][1]), on.has(String(METALS[t][0])), "4 pieces"])
	return out

# ------------------------------------------------------------------ what they do
var p: Player
var t := {}                     # name -> seconds until it can be used again, or that it lasts
var n := {}                     # name -> a count
var still_t := 0.0; var run_t := 0.0; var calm_t := 0.0
var after_dash := 0.0           # just out of a dash: the next blow has something extra
var passed: Array = []          # whom this dash has gone through
var answer := false             # a block or a parry is waiting to be answered
var fade := 0.0                 # how far gone from sight
var trail_at := Vector2.ZERO
var bolts := 0
func _init(who: Player) -> void: p = who
func has(id: String) -> int: return int(G.knacks.get(id, 0))
func ready(id: String, secs: float) -> bool:
	## Whether something that needs a rest is rested; if so, its rest begins again now.
	if float(t.get(id, 0.0)) > 0.0: return false
	t[id] = secs; return true
func W() -> float: return G.weapon_damage()
func foes(at: Vector2, r: float) -> Array: return p.world.creatures.filter(func(c): return is_instance_valid(c) and c.state != Creature.S_DEAD and c.away_t <= 0.0 and c.position.distance_to(at) < r + c.radius)
func blast(at: Vector2, r: float, mult: float, knock := 90.0, what := "", much := 0.0, but = null) -> int:
	## Strikes everything in a circle. (No knack sets off another: these blows go straight to whoever they land on.)
	var hit := 0
	for c in foes(at, r):
		if c == but: continue
		var d: Vector2 = c.position - at; hit += 1
		if mult > 0.0: c.take_hit(W() * mult, (d.normalized() if d.length() > 1.0 else Vector2.RIGHT) * knock, false, G.lead_element())
		if what != "" and is_instance_valid(c) and c.state != Creature.S_DEAD: c.afflict(what, much)
	return hit
func ring(at: Vector2, r: float, ramp: String) -> void: FxSheet.both(p.world, "wave_%d" % FxSheet.nearest(FxSheet.WAVES, r), at, ramp, {"world": p.world})
func gust(dir: Vector2, mult: float, ramp: String, far := 120.0, what := "", much := 0.0) -> void: KnackBit.wind(p.world, p.position + dir * 14.0, dir, W() * mult, ramp, far, what, much)

func tick(dt: float, inp: Vector2) -> void:
	for k in t: t[k] = maxf(0.0, float(t[k]) - dt)
	after_dash = maxf(0.0, after_dash - dt); calm_t += dt
	var going: bool = inp.length() > 0.2 and p.vel.length() > 30.0
	still_t = 0.0 if going or p.state == Player.DASH else still_t + dt; run_t = run_t + dt if going else maxf(0.0, run_t - dt * 4.0)
	var dr := has("Deep Roots")
	if dr == 2 and still_t > 1.0 and p.hp > 0.0: p.hp = minf(G.max_hp(), p.hp + G.max_hp() * 0.015 * dt)
	var un := has("Unseen"); var want := 1.0 if un > 0 and calm_t > (2.0 if un == 1 else 1.0) and p.state == Player.MOVE else 0.0; fade = move_toward(fade, want, dt * 4.0)
	var mi := has("Mire")
	if mi > 0 and ready("Mire", 0.4):
		for c in foes(p.position, 58.0):
			c.afflict("chill", 0.7); if mi == 2: c.afflict("mark", 0.7, 0.15)
	if has("Undertow") > 0 and p.state == Player.CHARGE and p.wdef().special == "whirl" and p.charge_t > 0.2 and ready("Undertow", 0.25):
		for c in foes(p.position, 110.0): if c.position.distance_to(p.position) > 30.0: c.afflict("pull", c.position.move_toward(p.position, 20.0).x, c.position.move_toward(p.position, 20.0).y)
		p.world.fx("ring", 5, p.position + Vector2(0, -4), 0, Color("d8f4ff"), 14.0, 2.6)
	if p.state == Player.DASH: _dashing()
func pace() -> float: var g := has("Gathering Speed"); return (1.0 + (0.18 if g == 1 else 0.28) * clampf((run_t - 0.6) / (1.6 if g == 1 else 1.0), 0.0, 1.0) if g > 0 else 1.0) * (1.25 if float(t.get("fresh", 0.0)) > 0.0 else 1.0)
func at_speed() -> bool: return has("Gathering Speed") > 0 and pace() >= (1.17 if has("Gathering Speed") == 1 else 1.27)
func reach() -> float: return 1.5 if has("Long Stride") > 0 else 1.0
func dash() -> void:
	passed.clear(); trail_at = p.position; calm_t = minf(calm_t, 0.5) if fade > 0.0 else calm_t
	if has("Loaded Dash") > 0 and G.state.player.weapon == "crossbow": p.reload = 0.0; p.ammo = 5 if G.has_perk("quiver") else 3
	var sd := has("Straw Double")
	if sd > 0 and ready("Straw Double", 8.0 if sd == 1 else 6.0): Decoy.stand(p.world, p.position, 2.0 if sd == 1 else 3.0, W() * 1.6 if sd == 2 else 0.0)
func _dashing() -> void:
	var fw := has("Fire Walk")
	if fw > 0 and p.position.distance_to(trail_at) > 15.0: trail_at = p.position; UnderThing.drop(p.world, "flame", p.position, W() * (0.35 if fw == 1 else 0.7), {"friend": true, "long": 2.4 if fw == 1 else 4.0})
	for c in foes(p.position, 9.0):
		if passed.has(c): continue
		passed.append(c)
		match has("Moss Trail"):
			1: c.afflict("poison", W() * 0.4); p.world.puff(c.position + Vector2(0, -c.radius), 6, Color("7ac84a"), 12.0, 0.4)
			2: ring(c.position, 34.0, "leaf"); blast(c.position, 40.0, 0.0, 0.0, "poison", W() * 0.5)
		if has("Dust Devil") > 0: c.afflict("blind", 1.2)
		if has("First Snow") > 0: c.afflict("chill", 4.0); p.world.puff(c.position + Vector2(0, -c.radius), 6, Color("d8f0ff"), 12.0, 0.4)
func dashed() -> void:
	after_dash = 1.0
	if has("Dust Devil") == 2: ring(p.position, 50.0, "sand"); FxSheet.play(p.world.fx_root, "vortex", p.position, "sand", {"world": p.world}); blast(p.position, 46.0, 0.8, 110.0, "blind", 1.2)
func mult(c, _heavy: bool, _dir: Vector2) -> float:
	## How much harder this blow is.
	var m := 1.0 + float(n.get("Stoked", 0)) * (0.12 if has("Stoked") == 1 else 0.18) if float(t.get("stoked", 0.0)) > 0.0 else 1.0
	if at_speed(): m *= 1.6 if has("Gathering Speed") == 1 else 2.0; run_t = 0.0; ring(c.position, 24.0, "sand"); Sfx.play("thud", 0.6)
	if fade > 0.6: m *= 1.35 if has("Unseen") == 1 else 1.7
	return m
func sure(c, dir: Vector2) -> bool:
	## Whether this blow is a critical one whatever the odds.
	return fade > 0.6 or (has("First Snow") > 0 and c.chill > 0.0) or (has("Weak Point") > 0 and Vector2(c.face, 0.0).dot(dir) > 0.35 and c.view == 0)
func knock(k: float) -> float:
	if has("Heavy Hand") > 0 and after_dash > 0.0: return maxf(k, 160.0)
	return k
func hit(c, dir: Vector2, heavy: bool, crit: bool, killed: bool, at: Vector2) -> void:
	calm_t = 0.0; fade = 0.0; n["hits"] = int(n.get("hits", 0)) + 1; var hits := int(n.hits)
	var rc := has("Reaping Cut")
	if rc > 0 and hits % (5 if rc == 1 else 3) == 0:
		for q in 2: FxSheet.play(p.world.fx_root, "slash_big", p.position + Vector2(0, -8), "leaf_autumn", {"dir": dir.rotated(q * PI), "world": p.world})
		Sfx.play("swing3", 0.7); blast(p.position, 46.0, 0.8, 90.0)
	if has("Riptide") > 0 and after_dash > 0.0:
		for a in ([0.0] if has("Riptide") == 1 else [-0.4, 0.0, 0.4]): gust(dir.rotated(a), 0.9, "crystal_blue", 130.0, "chill", 2.0)
	if has("Falling Star") > 0 and hits % 8 == 0: FxSheet.play(p.world.fx_root, "bolt_0", at, "magic_gold", {"world": p.world}); ring(at, 34.0, "magic_gold"); Sfx.play("boom", 0.5); blast(at, 34.0, 1.4, 60.0)
	if crit:
		var sl := has("Split Light"); var left := sl
		for o in foes(at, 100.0):
			if left <= 0: break
			if o != c: left -= 1; KnackBit.shard(p.world, at, o, W() * 0.6)
		if has("Shadow Cut") > 0 and p.dash_charges < p.dash_max and ready("Shadow Cut", 2.0): p.dash_charges += 1; p.world.fx("ring", 5, p.position + Vector2(0, -8), 0, Color("bfa8ff"), 22.0, 1.0)
	if answer: answer = false; for q2 in 2: FxSheet.play(p.world.fx_root, "slash_big", p.position + Vector2(0, -8), "magic_gold", {"dir": dir.rotated(q2 * PI), "world": p.world})
	elif heavy and has("Cutting Wind") > 0 and p.combo == 0 and G.state.player.weapon == "sword" and ready("Cutting Wind", 0.3): gust(p.atk_dir, 0.8, "foam")
	after_dash = 0.0
	if killed: fell(c, at)
func fell(c, at: Vector2) -> void:
	## One of yours went down here.
	var ba := has("Bad Air")
	if ba > 0 and is_instance_valid(c) and c.venom > 0.0: ring(at, 44.0, "leaf"); p.world.puff(at, 14, Color("7ac84a"), 34.0, 0.7); blast(at, 50.0, 0.5, 40.0, "poison", W() * 0.5, c); if ba == 2: p.hp = minf(G.max_hp(), p.hp + G.max_hp() * 0.04)
	if has("First Snow") == 2 and is_instance_valid(c) and c.chill > 0.0: FxSheet.blast(p.world, at, 34.0, "frost"); Sfx.play("mine", 0.6); blast(at, 44.0, 1.0, 70.0, "chill", 3.0, c)
	if has("Light Fingers") > 0:
		n["purse"] = int(n.get("purse", 0)) + 1
		if int(n.purse) % 3 == 0: p.world.drop_item("gold", at, {"n": maxi(2, int(G.state.player.level) * 2)})
func finisher() -> void:
	## The last blow of a combo is swung, whether or not it finds anyone.
	var se := has("Scorched Earth")
	if se > 0:
		for a in ([0.0] if se == 1 else [-0.7, 0.0, 0.7]): UnderThing.drop(p.world, "flame", p.position + p.atk_dir.rotated(a) * 30.0, W() * 0.4, {"friend": true, "long": 3.0})
	if has("Second Wind") > 0: p.mana = minf(G.max_mana(), p.mana + 8.0)
	if has("Ground Breaker") > 0 and G.state.player.weapon == "greatsword":
		for i in 3: KnackBit.crack(p.world, p.position + p.atk_dir * (34.0 + i * 26.0), 0.12 + i * 0.1, W() * 0.7)
func kill() -> void:
	var fs := has("Fresh Start")
	if fs == 1: p.dash_charges = mini(p.dash_max, p.dash_charges + 1)
	elif fs == 2: p.dash_charges = p.dash_max; t["fresh"] = 3.0
	var bs := has("Bone Shards")
	if bs > 0: n["bones"] = mini(2 if bs == 1 else 4, int(n.get("bones", 0)) + 1)
	if has("Quick Study") > 0: for k in p.skill_cd: p.skill_cd[k] = maxf(0.0, float(p.skill_cd[k]) - 1.0)
	if has("Lifeline") > 0 and p.hp < G.max_hp() / 3.0: p.hp = minf(G.max_hp(), p.hp + G.max_hp() * 0.10); p.world.puff(p.position + Vector2(0, -10), 8, Color("8af0a0"), 16.0, 0.5)
func bones() -> int: return int(n.get("bones", 0)) if has("Bone Shards") > 0 else 0
func shell() -> bool: var cs := has("Crystal Shell"); return cs > 0 and p.unhurt > (8.0 if cs == 1 else 5.0)
func guard(dmg: float, source) -> float:
	## What is left of a blow that has found you. Nothing: something of yours took it.
	if shell():
		p.unhurt = 0.0; Sfx.play("glint", 0.8); p.world.spray(p.position + Vector2(0, -10), Vector2.UP, 14, Color("ffb8f0"), 120.0, 3.0)
		if has("Crystal Shell") == 2: FxSheet.blast(p.world, p.position, 44.0, "crystal"); blast(p.position, 50.0, 1.2, 130.0)
		return 0.0
	if bones() > 0: n["bones"] = bones() - 1; Sfx.play("clack", 0.8); p.world.puff(p.position + Vector2(0, -10), 8, Color("e8e0cc"), 18.0, 0.4); return 0.0
	if has("Deep Roots") > 0 and still_t > 1.0: dmg *= 0.75 if has("Deep Roots") == 1 else 0.6
	if has("Stout Heart") > 0 and dmg > G.max_hp() / 3.0 and ready("Stout Heart", 30.0): dmg *= 0.5; p.world.fx("ring", 5, p.position + Vector2(0, -9), 0, Color("ffe08a"), 20.0, 1.4)
	if has("Unbroken") > 0 and dmg >= p.hp and p.hp > 1.0 and ready("Unbroken", 90.0): dmg = p.hp - 1.0; p.iframes = 1.5; ring(p.position, 50.0, "magic_gold"); Sfx.play("parry", 0.9); blast(p.position, 50.0, 0.0, 0.0, "stun", 1.0); t["saved"] = 0.1
	return dmg
func hurt(source, from: Vector2) -> void:
	calm_t = 0.0; fade = 0.0; var near: bool = source != null and is_instance_valid(source) and source is Creature and source.position.distance_to(p.position) < 60.0 + source.radius
	var st := has("Stoked")
	if st > 0: n["Stoked"] = mini(4 if st == 1 else 5, int(n.get("Stoked", 0)) + 1 if float(t.get("stoked", 0.0)) > 0.0 else 1); t["stoked"] = 8.0 if st == 1 else 12.0; p.world.puff(p.position + Vector2(0, -10), 8, Color("ff7a30"), 14.0, 0.5)
	var bh := has("Bramble Hide")
	if bh > 0 and near:
		FxSheet.play(p.world.fx_root, "thorns", p.position, "leaf", {"world": p.world}); source.take_hit(W() * (0.6 if bh == 1 else 1.1), (source.position - p.position).normalized() * 90.0, false, "")
		if bh == 2 and is_instance_valid(source): source.afflict("root", 1.4)
	var cw := has("Cold Welcome")
	if cw == 1 and near: source.afflict("root", 1.2); source.afflict("chill", 3.0); FxSheet.play(p.world.floor_fx, "frost_24", source.position, "ice")
	elif cw == 2 and ready("Cold Welcome", 3.0): FxSheet.play(p.world.floor_fx, "frost_54", p.position, "ice"); blast(p.position, 58.0, 0.0, 0.0, "root", 1.4); blast(p.position, 58.0, 0.0, 0.0, "chill", 3.0)
	var bw := has("Breakwater")
	if bw > 0 and ready("Breakwater", 6.0 if bw == 1 else 4.0): FxSheet.blast(p.world, p.position, 50.0, "water"); blast(p.position, 60.0, 0.3 if bw == 1 else 0.9, 230.0, "chill" if bw == 2 else "", 2.5)
	var sc := has("Spore Cloud")
	if sc > 0 and p.hp > 0.0 and p.hp < G.max_hp() * (0.4 if sc == 1 else 0.6) and ready("Spore Cloud", 20.0 if sc == 1 else 12.0):
		for k in 3: p.world.puff(p.position + Vector2(randf_range(-14, 14), randf_range(-14, 4)), 12, [Color("f4e27a"), Color("c9a8ff"), Color("fff6c8")][k], 40.0, 1.2)
		Sfx.play("cry_bloop", 0.7); blast(p.position, 64.0, 0.0, 0.0, "stun", 2.0)
	var _f := from
func blocked() -> void: if has("Answering Blow") > 0: answer = true
func cast(id: String) -> void:
	calm_t = 0.0
	for i in has("Glow Buds"): KnackBit.bud(p.world, p.world._free_near(p.position + Vector2.RIGHT.rotated(randf() * TAU) * randf_range(26.0, 44.0)), has("Glow Buds") == 2)
	var _i := id
func potion() -> float: return 1.4 if has("Old Reliable") > 0 else 1.0
func bolt_on() -> bool:
	## Whether this bolt is one that jumps.
	if has("Skipping Bolt") == 0: return false
	bolts += 1; return bolts % 3 == 0

# ------------------------------------------------------------------ what shows
func look() -> Array:
	## What the others here are shown of it (and what is drawn on this hero): [bones, shell, mire, faded, at speed, stoked, rooted].
	return [bones(), shell(), has("Mire"), snappedf(fade, 0.1), at_speed(), int(n.get("Stoked", 0)) if float(t.get("stoked", 0.0)) > 0.0 and has("Stoked") > 0 else 0, has("Deep Roots") > 0 and still_t > 1.0]
static func paint(on: Node2D, d: Array, time: float, front: bool) -> void:
	## Drawn on any hero, this game's or a friend's, in two layers: behind them and before them.
	if d.size() < 7: return
	var ci := on.get_canvas_item()
	if not front:
		if int(d[2]) > 0:                                              # the mire: a dark wet ring with slow bubbles
			FxDraw.ring(ci, Vector2(0, 2), 58, 34, 1, FxDraw.c("leaf", 1, 0.55)); FxDraw.disc(ci, Vector2(0, 2), 57, 33, Color(0.16, 0.2, 0.1, 0.16))
			for i in 7: var k := fposmod(time * 0.5 + i * 0.37, 1.0); var a := i * 2.4; FxDraw.ring(ci, (Vector2(0, 2) + Vector2(cos(a) * 46.0, sin(a) * 26.0) * (0.4 + 0.6 * fposmod(i * 0.61, 1.0))).round(), 1.0 + k * 3.0, 1.0 + k * 2.0, 1, FxDraw.c("leaf", 3, (1.0 - k) * 0.7))
		if d[6]: for i in 5: var a2 := PI * (0.1 + 0.2 * i); FxDraw.line(ci, Vector2(cos(a2) * 5.0, 1.0), (Vector2(cos(a2) * 13.0, 2.0 + sin(a2) * 4.0)).round(), FxDraw.c("leaf", 2), 1)
	for i in int(d[0]):                                                # the bones going round
		var a3 := time * 2.6 + i * TAU / maxf(1.0, float(d[0])); if (sin(a3) > 0.0) != front: continue
		var q := (Vector2(cos(a3) * 20.0, -11.0 + sin(a3) * 8.0)).round()      # a bone on end: a shaft with a knob at each end
		for kb in [-5.0, 3.0]: on.draw_rect(Rect2(q.x - 3, q.y + kb, 6, 4), Color("1a1220"))
		on.draw_rect(Rect2(q.x - 2, q.y - 3, 4, 8), Color("1a1220")); on.draw_rect(Rect2(q.x - 1, q.y - 4, 2, 10), Color("f4eedc"))
		for kc in [-4.0, 4.0]: on.draw_rect(Rect2(q.x - 2, q.y + kc, 4, 2), Color("f4eedc")); on.draw_rect(Rect2(q.x + 1, q.y + kc, 1, 2), Color("c8bfa4"))
	if front:
		if d[1]:                                                       # the shell: facets of light, turning
			var r := roundf(14.0 + 0.5 * sin(time * 3.0))
			for i in 6: var a4 := i * TAU / 6.0 + time * 0.4; var b4 := a4 + TAU / 6.0; FxDraw.line(ci, (Vector2(0, -11) + Vector2(cos(a4) * r, sin(a4) * r * 1.15)).round(), (Vector2(0, -11) + Vector2(cos(b4) * r, sin(b4) * r * 1.15)).round(), FxDraw.c("crystal_pink", 3 + (i + int(time * 3.0)) % 2, 0.9), 1)
		for i in int(d[5]): on.draw_rect(Rect2(roundf(-float(d[5]) * 2.5 + i * 5.0), -38, 4, 4), Color("1a1220")); on.draw_rect(Rect2(roundf(-float(d[5]) * 2.5 + i * 5.0) + 1, -37, 2, 2), Color("ff9a3a"))
		if d[4]: for i in 3: var y := -6.0 - i * 6.0; FxDraw.line(ci, Vector2(-16 - i % 2 * 3, y), Vector2(-10, y), FxDraw.c("foam", 2, 0.8), 1); FxDraw.line(ci, Vector2(10, y), Vector2(16 + i % 2 * 3, y), FxDraw.c("foam", 2, 0.8), 1)
