class_name ArmsMore
extends RefCounted
## 1.13.0: what sets one zone's weapons apart from another's: the charged attacks of the nine zones past the Greenlands, the right button's moves beyond the
## first nine, and what a well-timed block or parry sets off. Arms asks here for any it does not know. How each handles is in Arsenal.OWN and Arsenal.RIGHT.
var arms: Arms
var p: Player
var cover: HeroPatch = null         # the bubble round you
var heat := 0.0                     # Magma Edge: seconds its cuts still throw fire
var roll_n := 0                     # quick shots left after a roll
var hops := 0                       # slams still to come (Capbreaker), dives still allowed (Vulture Talons)
var hop_c := 1.0
var slam_as := ""                   # what the slam under way is
var bit := 0                        # how many have been bitten by this charged attack, for what heals or bursts only so often
var carried := []                   # whom you are pushing along
var trail_t := 0.0
func _init(a: Arms) -> void: arms = a; p = a.p
func tick(dt: float) -> void:
	heat = maxf(0.0, heat - dt)
	if heat > 0.0:
		trail_t -= dt
		if trail_t <= 0.0: trail_t = 0.07; Net.air_on(Net.HERO); p.world.spray(p.position + p.hand.position + Vector2.from_angle(p.hand.rotation) * randf_range(6.0, 18.0), Vector2.UP, 1, FxDraw.c("fire", 4), 30.0, 2.0); Net.air_off()
func reset() -> void:
	heat = 0.0; roll_n = 0; hops = 0; slam_as = ""
	if is_instance_valid(cover): cover._pop()
	cover = null
func haste() -> float: return 1.35 if roll_n > 0 else 1.0

# ------------------------------------------------------------------ the pieces everything here is built from
func also(c, o: Dictionary) -> void:
	## What else a blow does. stun, root, chill, blind: seconds. poison, burn: a share of the weapon's damage.
	if not is_instance_valid(c) or c.state == Creature.S_DEAD: return
	if float(o.get("stun", 0.0)) > 0.0: c.stun(float(o.stun))
	for k in ["root", "chill", "blind"]: if float(o.get(k, 0.0)) > 0.0 and is_instance_valid(c): c.afflict(k, float(o[k]))
	for k in ["poison", "burn"]: if float(o.get(k, 0.0)) > 0.0 and is_instance_valid(c): c.afflict(k, G.weapon_damage() * float(o[k]))
	if float(o.get("heal", 0.0)) > 0.0: p.hp = minf(G.max_hp(), p.hp + G.max_hp() * float(o.heal)); p.world.puff(p.position + Vector2(0, -12), 3, Color("8fe08a"), 10.0, 0.4)
func hit(c, coef: float, dir: Vector2, o := {}) -> void:
	## One whole blow of the weapon.
	if not is_instance_valid(c) or c.state == Creature.S_DEAD: return
	var was := [p.charged, arms.part, arms.shove, arms.sure, arms.brisk]; var hv: bool = o.get("heavy", true)
	p.charged = hv; arms.part = float(o.get("part", 1.0)); arms.shove = float(o.get("shove", 0.0)); arms.sure = bool(o.get("crit", false)); arms.brisk = float(o.get("brisk", 1.0))
	p._strike(c, coef, dir, hv); also(c, o)
	p.charged = was[0]; arms.part = was[1]; arms.shove = was[2]; arms.sure = was[3]; arms.brisk = was[4]
func graze(c, coef: float, dir: Vector2, shove := 0.0, o := {}) -> void:
	## A small blow from something left lying or loose: no freeze and no flash of its own, but it can still be a critical one.
	if not is_instance_valid(c) or c.state == Creature.S_DEAD: return
	if coef > 0.0: var crit: bool = randf() * 100.0 < p.crit_chance(); c.take_hit(G.weapon_damage() * coef * randf_range(0.92, 1.08) * (1.6 if crit else 1.0), dir * shove, crit, G.lead_element())
	also(c, o)
func ring(at: Vector2, r: float, coef: float, o := {}, but := []) -> int:
	var n := 0
	for c in p.kn.foes(at, r):
		if but.has(c): continue
		var to: Vector2 = c.position - at; hit(c, coef, to.normalized() if to.length() > 3.0 else p.aim, o); but.append(c); n += 1
	return n
func _room(kind: String, most: int) -> void:
	## So many traps or toadstools of yours at a time: the oldest makes way.
	var mine: Array = p.world.ents.get_children().filter(func(q): return q is HeroPatch and q.mine and q.kind == kind and not q.done)
	while mine.size() >= most: (mine.pop_front() as HeroPatch)._fade()
func patch(kind: String, at: Vector2, d: Dictionary) -> HeroPatch: return HeroPatch.make(p.world, p, kind, at, d)
func shot(kind: String, at: Vector2, vel: Vector2, d: Dictionary) -> HeroShot: return HeroShot.make(p.world, p, kind, at, vel, d)
func fx(nm: String, at: Vector2, ramp: String, cfg := {}) -> void: cfg["world"] = p.world; FxSheet.play(p.world.fx_root, nm, at, ramp, cfg)
func shake(k: float) -> void: p.world.shake = maxf(p.world.shake, k)
func later(t: float, f: Callable) -> void: arms.follow.append([t, f])
func zone() -> String: return String(arms.st().id).get_slice(":", 0)
func leave(what: String, at: Vector2) -> void:
	match what:
		"gas": patch("cloud", at, {"r": 34.0, "life": 3.6, "every": 0.5, "coef": 0.10, "poison": 0.16, "ramp": "magic_green"})
		"spores": patch("cloud", at, {"r": 34.0, "life": 3.2, "every": 0.5, "coef": 0.18, "ramp": "magic_violet"})
		"mud": patch("mud", at, {"r": 38.0, "life": 4.0, "every": 0.7, "coef": 0.12, "root": 0.4})
		"ice": patch("ice", at, {"r": 26.0, "life": 3.0, "every": 0.5, "coef": 0.06, "chill": 1.4})
func _cut(c: float, k: float, reach: float, arc: float, push: float, wind := 0.09) -> void:
	## One big cut, from one side to the other: what many a charged attack of a sword begins with.
	p.charged = true; p.thrust = false; p.state = Player.ATTACK; var sh := 1.0 if p.aim.x >= 0.0 else -1.0; var half := deg_to_rad(minf(230.0, maxf(130.0, arc))) * 0.5
	p.atk = [c, 0.15 * k, 0.32 * k, reach, push, arc]; p.atk_coef = c; p.atk_wind = wind * k; p.atk_t = -p.atk_wind; p.atk_props_done = false; p.swing_from = -half * sh; p.swing_to = half * sh
	p.smear_reach = reach; p.smear_heavy = true; p.smear_t = 9.0; p.combo_reset = 0.6; p.knock = -p.aim * 26.0; p._show_swing()
func _thrust(c: float, k: float, reach: float, push: float, swing := 0.13, arc := 36.0) -> void:
	p.charged = true; p.thrust = true; p.state = Player.ATTACK; p.atk = [c, swing * k, 0.30 * k, reach, push, arc]; p.atk_coef = c; p.atk_wind = 0.05 * k; p.atk_t = -p.atk_wind; p.atk_props_done = false; p.swing_from = 0.0; p.swing_to = 0.0
	p.smear_reach = reach; p.smear_heavy = true; p.smear_t = 9.0; p.combo_reset = 0.6; p._show_swing()
func _go(kind: String, dir: Vector2, far: float, secs: float, coef: float, safe_t: float) -> void:
	## The body is carried somewhere: see cast_tick for what it does on the way and cast_done for what happens there.
	p.state = Player.CAST; p.cast_kind = kind; p.cast_from = p.position; p.cast_dir = dir.normalized(); p.cast_dmg = coef; p.cast_len = secs; p.cast_t = secs; p.cast_far = far; p.cast_hit = []; p.iframes = maxf(p.iframes, safe_t); p.knock = Vector2.ZERO; p.ghost_t = 0.0; carried = []
	Sfx.play("dash", 0.7); p.world.fx("dust", 4, p.position + Vector2(0, -3), 0, Color.WHITE, 18.0)
func _slam(c: float, k: float, what: String) -> void: slam_as = what; p.charged = true; arms._slam_start(c, k)
func _weakest(r: float):
	var best = null
	for c in p.kn.foes(p.position, r): if best == null or c.hp < best.hp: best = c
	return best

# ------------------------------------------------------------------ carried somewhere (Player's CAST, for what it does not do itself)
const BRISK := {"saw": 0.2, "leech": 0.45, "dervish": 0.35, "blizzard": 0.5, "clover": 0.7, "firex": 0.6}      # a charged attack of many hits does not stop time at each
const CASTS := ["race", "lance", "shoulder", "leap", "dive", "roll", "zip", "slide"]
const DARTS := ["flit", "race", "lance", "shoulder", "slide"]      # the blade held out ahead on the way
func cast_tick(dt: float, k: float) -> void:
	var kd := p.cast_kind; p.ghost_t -= dt
	if p.ghost_t <= 0.0 and kd != "zip": p.ghost_t = 0.035; p._ghost()
	if kd in ["leap", "dive"]: p.cast_hop = sin(k * PI) * (24.0 if kd == "leap" else 16.0)
	p.position = p.world.slide(p.position, p.cast_dir * p.cast_far / p.cast_len * dt, Player.RADIUS)
	match kd:
		"race", "slide":
			for c in p.kn.foes(p.position, 20.0):
				if p.cast_hit.has(c): continue
				p.cast_hit.append(c); hit(c, p.cast_dmg, p.cast_dir.rotated(0.6 if p.cast_hit.size() % 2 == 0 else -0.6), {"brisk": 0.5, "chill": 3.0 if kd == "slide" else 0.0}); fx("slash", c.position + Vector2(0, -c.radius), "straw" if kd == "race" else "ice", {"dir": p.cast_dir})
		"lance", "shoulder":
			for c in p.kn.foes(p.position + p.cast_dir * 12.0, 17.0 if kd == "lance" else 19.0):
				if not p.cast_hit.has(c):
					p.cast_hit.append(c)
					if kd == "shoulder": var sd := signf(p.cast_dir.cross(c.position - p.position) + 0.01); hit(c, p.cast_dmg, p.cast_dir.rotated(0.7 * sd), {"shove": 300.0, "brisk": 0.5, "stun": 0.4 + (0.6 if p.quake else 0.0)})
					else: hit(c, p.cast_dmg, p.cast_dir, {"brisk": 0.6}); carried.append(c)
				elif kd == "lance" and is_instance_valid(c): var to: Vector2 = p.position + p.cast_dir * 26.0; c.afflict("pull", to.x, to.y)
func cast_done(kind: String) -> void:
	var a := p.cast_dir; var c := p.cast_dmg; Net.air_on(Net.HERO)
	match kind:
		"race": p.vel = a * p.speed() * 0.6; p.atk_dir = a; arms._flourish(0.14)
		"slide":
			p.atk_dir = a; arms._flourish(0.14)
			for i in 6: patch("erupt", p.cast_from.lerp(p.position, (i + 0.3) / 6.0) + a.orthogonal() * (4.0 if i % 2 == 0 else -4.0), {"wait": 0.10 + i * 0.05, "r": 15.0, "coef": c * 0.45, "look": "spike", "ramp": "ice", "chill": 3.0})
		"lance":
			for f in carried: if is_instance_valid(f) and f.state != Creature.S_DEAD: hit(f, c * 0.4, a, {"shove": 220.0, "stun": 0.8})
			fx("stab", p.position + a * 34.0 + Vector2(0, -10), "magic_gold", {"dir": a}); p.atk_dir = a; arms._flourish(0.22); shake(3.0)
		"shoulder": p.quake = false; p.atk_dir = a; arms._flourish(0.20)
		"leap": p.atk_dir = a; _down(c)
		"dive":
			p.atk_dir = a; Sfx.play("swing3", 0.8); fx("claw", p.position + a * 14.0 + Vector2(0, -8), "straw", {"dir": a}); shake(2.0); var fell := false
			for f2 in p.kn.foes(p.position + a * 9.0, 20.0): hit(f2, c, a, {"brisk": 0.7}); if not is_instance_valid(f2) or f2.state == Creature.S_DEAD: fell = true
			hops -= 1; var nx = _weakest(120.0) if fell and hops > 0 else null
			if nx != null: _dive(nx, c)
			else: arms._flourish(0.16)
		"roll": roll_n = 3; p.vel = a * p.speed()
		"zip": p.vel = a * p.speed() * 0.5; Sfx.play("thud", 0.4)
	Net.air_off()
func _down(c: float) -> void:
	## A leap with a big weapon ends in a slam.
	p.charged = true; p.thrust = false; p.slam = true; p.state = Player.ATTACK; var k := arms.k_time(); p.atk = [c, 0.06 * k, 0.34 * k, 0.0, 0.0, 0.0]; p.atk_coef = c; p.atk_wind = 0.0; p.atk_t = 0.0; p.atk_props_done = true; p.atk_full = false; p.atk_hit = []
	var s := 1.0 if p.aim.x >= 0.0 else -1.0; p.swing_from = -1.9 * s; p.swing_to = 0.45 * s; if Player._row_of(p.aim) != 0: p.swing_from = 2.5 if p.aim.y > 0.0 else 1.7; p.swing_to = -0.35
	p.smear_reach = 50.0; p.smear_heavy = true; p.smear_t = 9.0; p.combo_reset = 0.6; p._show_swing()
func _bounce(last: float) -> void:
	## 1.13.1: Capbreaker: one hop after another with no stop between, each onto whoever you point at and never past them; the last is higher and harder.
	var t = p._aimed_enemy(p.position + p.aim * 34.0, 62.0); var to: Vector2 = t.position - p.position if t != null else p.aim * 58.0
	slam_as = "bounce"; _go("leap", to if to.length() > 4.0 else p.aim, clampf(to.length() - 30.0, 3.0, 46.0), 0.21 + 0.06 * last, hop_c * (1.0 + 0.35 * last), 0.24)
func _dive(c, coef: float) -> void:
	var to: Vector2 = c.position - p.position; _go("dive", to if to.length() > 2.0 else p.aim, maxf(12.0, to.length() - 12.0), clampf(to.length() / 420.0, 0.12, 0.26), coef, 0.32)

# ------------------------------------------------------------------ the right button
func special(kind: String) -> void:
	var s := arms.st(); var need := float(s.get("sp_mana", 12.0)); var a := p.aim; var w = p.world; var k := arms.k_time(); var c1 := float(s.combo[0][0])
	if p.mana < need or arms.lent(): Sfx.play("error", 0.2); return
	if kind == "twirl" and arms.away() >= 2: return
	p.mana -= need; p.sp_used(kind); p.atk_dir = a; arms.fought = 0.0; arms.chain.clear(); p.face = Vector2.ZERO; p.charged = false; p.thrust = false; p.slam = false; p.held_on = false; var gs := arms.type() == "greatsword"; p.quake = gs and G.has_perk("quake")
	if gs and p.kn.has("Undertow") > 0:
		for f in p.kn.foes(p.position, 90.0): if f.position.distance_to(p.position) > 30.0: var to: Vector2 = p.position + (f.position - p.position).normalized() * 28.0; f.afflict("pull", to.x, to.y)
	match kind:
		# ---- what a greatsword does instead of a whirlwind
		"leap": var spot := arms.aimed(105.0); var d := spot - p.position; slam_as = "leap"; _go("leap", d if d.length() > 4.0 else a, maxf(8.0, d.length() - 26.0), 0.36, 3.6, 0.40)
		"crack": _slam(2.4, k * 0.9, "crack")
		"hurl": _hurl(2.8, {"range": 118.0, "back": 0.8, "wide": 11.0, "speed": 290.0, "stun": 0.6 if p.quake else 0.0}); p.quake = false
		"shoulder": _go("shoulder", a, 104.0, 0.26, 2.9, 0.32); Sfx.play("swing_heavy", 0.6)
		# ---- bows
		"rain":
			var at := arms.aimed(150.0); arms.arrow(Vector2(a.x * 0.35, -1.0).normalized(), 0.0, {"life": 0.22}); arms._flourish(0.22)
			for i in 9: var q := Vector2.from_angle(i * 2.4) * (0.0 if i == 0 else 6.0 + 30.0 * sqrt(i / 9.0)); patch("fall", at + Vector2(q.x, q.y * 0.7), {"wait": 0.42 + i * 0.05, "r": 15.0, "coef": c1 * 0.34, "look": "arrow_yew", "ramp": "leaf", "area": 42.0 if i == 0 else 0.0, "life": 0.9})
		"roll": var in_ := p.vel.normalized() if p.vel.length() > 20.0 else -a; _go("roll", in_, 78.0, 0.26, 0.0, 0.30)
		"snare": _room("snare", 3); patch("snare", p.position + a * 16.0, {"life": 14.0, "sense": 13.0, "r": 18.0, "coef": 1.5, "root": 2.6}); arms._flourish(0.20); Sfx.play("clack", 0.6)
		"icehop": leave("ice", p.position); arms.special_hop(c1)
		# ---- crossbows
		"burst": shot("fuse", arms.muzzle(12.0), a * 360.0, {"coef": 2.6, "life": 0.55, "r": 40.0, "rim": 0.8, "stick": 0.65, "heavy": true}); _thunk(1.0)
		"gas": shot("arrow", arms.muzzle(12.0), a * 360.0, {"coef": 0.9, "life": minf(0.6, arms.aimed(190.0).distance_to(p.position) / 360.0 + 0.02), "look": "reed", "r": 20.0, "leave": "gas", "ramp": "magic_green"}); _thunk(0.7)
		"zip":
			var n := 0.0; while n < 175.0 and not w.blocked(p.position + a * (n + 10.0)): n += 5.0
			var got = null; for f in p.kn.foes(p.position + a * n * 0.5, n * 0.5 + 10.0): var t2: Vector2 = f.position - p.position; if t2.dot(a) > 14.0 and absf(t2.dot(a.orthogonal())) < f.radius + 9.0 and t2.dot(a) < n: n = t2.dot(a); got = f
			_go("zip", a, maxf(6.0, n - (16.0 if got != null else 6.0)), clampf(n / 520.0, 0.10, 0.34), 0.0, 0.30); shot("arrow", arms.muzzle(12.0), a * 720.0, {"coef": c1 * 0.6, "life": maxf(0.05, n / 720.0), "look": "harpoon", "chain": true, "stun": 0.6}); _kick(0.8); Sfx.play("shoot", 0.9); Sfx.play("swing3", 0.4)
		"flash":
			var at3 := arms.aimed(150.0); arms._flourish(0.22); _kick(0.6); Sfx.play("shoot", 0.5); later(0.12, func(): _flash(at3, 46.0))
		# ---- cannons
		"blastjump":
			arms.blast_off(1.6); fx("boom", p.position + Vector2(0, -6), "fire"); FxSheet.wave(w.floor_fx, p.position, 44.0, FxDraw.ground_ramp(w, p.position)); Sfx.play("boom", 0.7); shake(5.0); ring(p.position, 44.0, 1.7, {"shove": 240.0, "burn": 0.3, "part": 0.5}); var out := -a
			p.state = Player.CAST; p.cast_kind = "hop"; p.cast_len = 0.36; p.cast_t = 0.36; p.cast_dir = out * 1.6; p.cast_from = p.position; p.cast_hit = []; p.iframes = maxf(p.iframes, 0.34); p.knock = Vector2.ZERO
		"spring":
			patch("shroom", p.position, {"life": 9.0, "sense": 15.0, "r": 30.0, "coef": 1.7, "poison": 0.2, "ramp": "magic_violet", "look": "shroom_pink"}); Sfx.play("plop", 0.9); var out2 := p.vel.normalized() if p.vel.length() > 20.0 else -a
			p.state = Player.CAST; p.cast_kind = "hop"; p.cast_len = 0.34; p.cast_t = 0.34; p.cast_dir = out2 * 1.4; p.cast_from = p.position; p.cast_hit = []; p.iframes = maxf(p.iframes, 0.30); p.knock = Vector2.ZERO
		# ---- throwing axes
		"twirl":
			arms.orbit(c1 * 0.62)
		"trip": _room("snare", 3); patch("snare", p.position + a * 18.0, {"life": 14.0, "sense": 13.0, "r": 22.0, "coef": 1.2, "stun": 1.6, "look": "shoe"}); arms._flourish(0.18)
		# ---- staffs
		"firewave": _wave("fire", 62.0, {"burn": 0.3, "shove": 230.0, "part": 0.5}, 0.8)
		"bog": leave("mud", arms.aimed(150.0)); arms._flourish(0.28); Sfx.play("plop", 0.8); Sfx.play("cast", 0.6)
		"gust":
			for i in 3: var q3 := (i - 1) * 0.30; shot("wave", arms.cast_from(), a.rotated(q3) * 270.0, {"coef": 0.35, "life": 0.42, "size": 15.0, "wide": 9.0, "pierce": true, "ramp": "foam", "shove": 330.0})
			arms.clear_ahead(a, 95.0); arms._flourish(0.28); Sfx.play("swing_heavy", 0.7); Sfx.play("cast", 0.5); p.zw_haste = maxf(p.zw_haste, 1.5)
		"skullring": _orbiters(3, "skull", 0.22, 5.0, 30.0, "magic_violet")
		"mirror": patch("mirror", p.position, {"life": 1.5, "r": 27.0, "coef": 1.0}); arms._flourish(0.18); Sfx.play("glint", 0.9)
		# ---- wands
		"bubble":
			if is_instance_valid(cover): cover._pop()
			cover = patch("bubble", p.position, {"life": 5.0, "r": 18.0, "coef": 0.8}); arms._flourish(0.16); Sfx.play("plop", 0.8)
		"mines": _room("shroom", 5); patch("shroom", arms.aimed(120.0), {"life": 12.0, "sense": 15.0, "r": 28.0, "coef": 1.35, "poison": 0.2, "look": "shroom_red", "ramp": "magic_red"}); arms._flourish(0.16); Sfx.play("plop", 0.6)
		"blink":
			var to4 := arms.aimed(96.0); var from4 := p.position; var end := from4; var by = p._aimed_enemy(to4, 24.0)
			if by != null: to4 = by.position + (by.position - from4).normalized() * (by.radius + 14.0)      # (past whoever you point at, not on top of them)
			for i in 25:
				var q4 := from4.lerp(to4, (i + 1) / 25.0)
				if w.blocked(q4, false): break                                # (under the sand, but not under a wall, a gate or a cliff)
				end = q4
			_sand(from4); p.position = end; _sand(end); p.iframes = maxf(p.iframes, 0.30); arms._flourish(0.14); Sfx.play("dash", 0.8); ring(from4, 30.0, 0.8, {"stun": 0.5, "part": 0.5, "heavy": false})
		"embers": _orbiters(4, "ember", 0.11, 5.0, 28.0, "fire", 0.03)
		"nova": _wave("ice", 58.0, {"root": 1.4, "chill": 3.0, "part": 0.5}, 1.0); fx("frost_54", p.position, "ice")
		_: p.mana += need
func _wave(rp: String, r: float, o: Dictionary, c: float) -> void:
	FxSheet.both(p.world, "wave_%d" % FxSheet.nearest(FxSheet.WAVES, r), p.position, rp, {"world": p.world}); Sfx.play("ward", 0.6); Sfx.play("swing_heavy", 0.7); shake(2.0); arms._flourish(0.30); Arms.clear_shots(p.world, p.position, r + 8.0); Net.show("clear", p.position, [r + 8.0])
	o["heavy"] = false; if p.kn.has("Stillness") > 0: o["root"] = 1.3
	ring(p.position, r, c, o)
func _orbiters(n: int, kind: String, coef: float, secs: float, r0: float, rp: String, burn := 0.0) -> void:
	for q in p.world.ents.get_children(): if q is HeroShot and q.mine and q.d.has("ringed"): q.life = 0.0
	for i in n: shot("petal", p.position + Vector2(0, -10), p.aim, {"coef": coef, "life": secs, "a0": p.aim.angle() + i * TAU / n, "r0": r0, "ramp": rp, "look": kind, "burn": burn, "ringed": true})
	arms._flourish(0.24); Sfx.play("cast", 0.9)
func _sand(at: Vector2) -> void: p.world.puff(at + Vector2(0, -8), 14, FxDraw.c("sand", 4), 18.0, 0.5); fx("dust_big", at, "sand")
func _flash(at: Vector2, r: float) -> void:
	fx("crit_big", at + Vector2(0, -10), "magic_gold"); FxSheet.wave(p.world.floor_fx, at, r, "magic_gold"); FxDraw.flash(p.world.fx_root, at + Vector2(0, -10), Color("fff2c0"), 2.4, 0.4, 1.8); Sfx.play("glint", 1.0); Sfx.play("burst", 0.5); shake(2.0); ring(at, r, 0.9, {"stun": 1.3, "part": 0.5, "heavy": false})
func _kick(k: float) -> void: arms.kick_t = 1.0; arms.kick_big = k; p.knock = -p.aim * 50.0 * k; p.world.kick(-p.aim, 2.0 * k)
func _thunk(k: float) -> void: _kick(k); Sfx.play("shoot", 1.0); arms._flourish(0.24)
func _hurl(c: float, more: Dictionary) -> void:
	## The big one leaves your hands, spinning, and comes back to them. Until it does you have nothing to swing.
	var s := shot("axe", arms.muzzle(12.0), p.aim * float(more.get("speed", 280.0)), {"coef": c, "strip": p.held_path(), "heavy": true, "lean": 1.0 if p.aim.x >= 0.0 else -1.0}.merged(more, true)); arms.flying.append([s, 9]); Sfx.play("swing_heavy", 1.0); Sfx.play("throw", 0.9)
	p.knock = p.aim * 60.0; p.world.kick(p.aim, 3.0); arms._flourish(0.18)

# ------------------------------------------------------------------ a well-timed block or parry
func answer(source) -> void:
	## Every zone's sword and daggers answer it in their own way (Arsenal.ANSWER has the words).
	if not (arms.type() in ["sword", "dagger"]): return
	var at := p.position; var src = source if source != null and is_instance_valid(source) and source is Creature else null
	match zone():
		"meadow": p.hp = minf(G.max_hp(), p.hp + G.max_hp() * 0.05); FxSheet.both(p.world, "heal", at, "magic_green", {"world": p.world}); Sfx.play("pickup", 0.5)
		"forest": fx("thorns", at + Vector2(0, 2), "leaf"); ring(at, 42.0, 0.35, {"root": 1.4, "part": 0.3, "heavy": false, "brisk": 0.3}); Sfx.play("rustle", 0.8)
		"autumn": _answer_ring("fire", {"burn": 0.35})
		"coast": _answer_ring("water", {"shove": 280.0})
		"swamp": leave("gas", at + p.aim * 14.0)
		"fungal": p.world.puff(at + Vector2(0, -8), 16, FxDraw.c("magic_violet", 3), 30.0, 0.7); ring(at, 48.0, 0.25, {"blind": 1.6, "part": 0.3, "heavy": false, "brisk": 0.3}); Sfx.play("plop", 0.8)
		"steppe": p.zw_haste = maxf(p.zw_haste, 4.0); p.dash_charges = p.dash_max; p.world.puff(at, 8, FxDraw.c("foam", 2), 16.0, 0.3)
		"desert": _flash(at + p.aim * 10.0, 40.0)
		"barrens": for i in 8: shot("needle", at + Vector2(0, -9), Vector2.from_angle(i * TAU / 8.0) * 260.0, {"coef": 0.4, "life": 0.28, "look": "bone"})
		"volcanic": fx("boom_s", at + p.aim * 16.0 + Vector2(0, -6), "fire"); ring(at + p.aim * 14.0, 38.0, 1.0, {"burn": 0.3, "part": 0.4, "brisk": 0.4}); Sfx.play("boom", 0.6); shake(3.0)
		"crystal": for i in 3: shot("blade", at + Vector2(0, -14), p.aim * 300.0, {"coef": 0.55, "life": 0.9, "turn": 7.0, "a0": -0.7 + i * 0.7, "hold": 0.10 + i * 0.07, "ramp": "crystal_pink"})
		"tundra": _answer_ring("ice", {"chill": 3.0, "root": 0.6}); fx("frost_54", at, "ice")
	if src == null: return
func _answer_ring(rp: String, o: Dictionary) -> void:
	FxSheet.both(p.world, "wave_50", p.position, rp, {"world": p.world}); ring(p.position, 50.0, 0.4, {"part": 0.3, "heavy": false, "brisk": 0.3}.merged(o)); Sfx.play("burst", 0.5)
func swung() -> void:
	## A plain swing has begun: while Magma Edge burns, fire leaves it.
	if heat > 0.0 and arms.type() == "sword" and p.tool == "": shot("wave", p.position + Vector2(0, -9) + p.atk_dir * 20.0, p.atk_dir * 250.0, {"coef": 0.42, "life": 0.36, "size": 11.0, "wide": 6.0, "pierce": true, "ramp": "fire", "burn": 0.15})

# ------------------------------------------------------------------ charged attacks
func heavy(id: String, c: float) -> bool:
	var a := p.aim; var k := arms.k_time(); var w = p.world; bit = 0
	match id:
		# ---- Saltwind Coast
		"boarding": _cut(c, k, 48.0, 160.0, 330.0); later(0.15 * k, func(): shot("wave", p.position + Vector2(0, -9) + a * 22.0, a * 215.0, {"coef": c * 0.5, "life": 0.62, "size": 22.0, "wide": 11.0, "pierce": true, "ramp": "water", "shove": 200.0, "heavy": true}); Sfx.play("water", 0.7))
		"anchor": _hurl(c, {"range": 128.0, "back": 0.35, "wide": 10.0, "speed": 300.0, "tow": true, "chain": true})
		"shells":
			for q in [-0.16, 0.16]: shot("shell", p.position + Vector2(0, -9) + a * 10.0, a.rotated(q) * 310.0, {"coef": c, "life": 1.6, "bounce": 4, "ric": 3})
			Sfx.play("throw", 0.8); p.knock = a * 30.0; arms.fling(0.24)
		"haul": shot("arrow", arms.muzzle(12.0), a * 520.0, {"coef": c, "life": 0.5, "look": "harpoon", "chain": true, "tow": true, "heavy": true}); _thunk(1.4); Sfx.play("swing_heavy", 0.5); arms._spend(1)
		"bubble": shot("bubble", arms.cast_from(), a * 135.0, {"coef": c, "life": 1.5, "size": 10.0, "wide": 5.0, "turn": 1.4, "ramp": "water", "heavy": true}); Sfx.play("plop", 1.0); Sfx.play("cast", 0.7); arms.after(0.32 * k)
		# ---- Mirefen
		"leech": _thrust(c, k, 60.0, 260.0, 0.34); for t in [0.13, 0.24]: later(p.atk_wind + t * k, func(): if p.state == Player.ATTACK and p.thrust and p.charged: p.atk_hit = []; fx("bite", p.position + p.atk_dir * 34.0 + Vector2(0, -10), "magic_red", {"dir": p.atk_dir}))
		"bogslam": _slam(c, k * 1.05, "bogslam")
		"venom": _thrust(c, k, 46.0, 240.0, 0.12, 60.0); arms.snip_pose = true
		"gasbolt": shot("arrow", arms.muzzle(12.0), a * 430.0, {"coef": c, "life": 0.5, "look": "reed", "r": 32.0, "leave": "gas", "heavy": true, "ramp": "magic_green"}); _thunk(1.2); arms._spend(9)
		"wisps":
			for i in 3: shot("wisp", arms.cast_from(), a.rotated((i - 1) * 0.55) * 170.0, {"coef": c, "life": 1.9, "turn": 6.0, "sight": PI, "ramp": "magic_green", "heavy": true, "heal": 0.02})
			Sfx.play("cast", 1.0); arms.step = 2; arms.after(0.34 * k)
		# ---- Glowcap Hollow
		"sporeline":
			# 1.13.1: the cut runs out along the ground: each toadstool pops up and bursts at once, one hard on the heels of the last (they used to stand about for a second first)
			var root := p.position; _cut(c, k, 46.0, 150.0, 60.0, 0.06)
			for i in 5: later(p.atk_wind + 0.05 + i * 0.055, func(): var at: Vector2 = root + a * (36.0 + i * 21.0); if not w.blocked(at, true): patch("shroom", at, {"arm": 0.0, "fuse": 0.13, "life": 3.0, "r": 23.0, "coef": c * 0.62, "look": "shroom_pink"}); Sfx.play("plop", 0.4))
		"bounce": hops = 3; hop_c = c; _bounce(0.0)
		"needles":
			for i in 9: shot("needle", p.position + Vector2(0, -9) + a * 9.0, a.rotated((i - 4) * 0.062) * (380.0 - absf(i - 4) * 12.0), {"coef": c, "life": 0.34, "poison": 0.10, "ramp": "magic_violet", "look": "needle"})
			Sfx.play("throw", 0.9); Sfx.play("swing2", 0.6); p.knock = -a * 40.0; arms.fling(0.24)
		"puffball": var pt := arms.aimed(150.0); shot("puffball", arms.muzzle(16.0) + Vector2(0, 0), (pt - arms.muzzle(16.0) - Vector2(0, 9)) / 0.42, {"arc": 0.42, "coef": c, "r": 34.0, "heavy": true, "leave": "spores", "ramp": "magic_violet"}); arms.blast_off(1.2); arms._spend(9); arms.after(0.30 * k)
		"cap": patch("cap", arms.aimed(150.0), {"wait": 0.16, "r": 38.0, "coef": c, "shove": 90.0, "stun": 1.2, "heavy": true}); Sfx.play("cast", 0.9); arms.after(0.30 * k)
		# ---- Windswept Steppe
		"ridethrough": _go("race", a, 138.0, 0.24, c, 0.34); Sfx.play("swing_heavy", 0.7)
		"lance": _go("lance", a, 148.0, 0.36, c, 0.42); Sfx.play("swing_heavy", 0.8)
		"dervish":
			arms.chain = []; var sd := 1.0 if a.x >= 0.0 else -1.0; arms.stride = 0.95; arms.stride_t = 0.95 * k
			for i in 6: arms.chain.append({"dir": Vector2.ZERO, "coef": c, "swing": 0.085 * k, "rec": 0.03 * k if i < 5 else 0.18 * k, "reach": 40.0, "arc": 200.0, "push": 0.0, "from": -sd if i % 2 == 0 else sd, "ramp": "straw", "both": i == 5, "wind": 0.012})
			p.iframes = maxf(p.iframes, 0.15); p._chain()
		"gallop":
			arms.stride = 1.1; arms.stride_t = 0.75 * k
			for i in 6: later(0.01 + i * 0.105 * k, func(): if p.state in [Player.MOVE, Player.ATTACK]: arms.arrow(p.aim.rotated(randf_range(-0.04, 0.04)), c, {"heavy": true}); arms._flourish(0.09 * k))
		"tornado": patch("twister", arms.cast_from() + Vector2(0, 9) + a * 14.0, {"vel": a * 78.0, "life": 2.6, "every": 0.24, "r": 30.0, "coef": c}); Sfx.play("cast", 1.0); Sfx.play("swing_heavy", 0.6); arms.step = 2; arms.after(0.36 * k)
		# ---- Sunscorch Desert
		"sunblade": shot("axe", p.position + Vector2(0, -9) + a * 14.0, a * 300.0, {"coef": c, "strip": p.held_path(), "sun": true, "heavy": true, "range": 104.0, "back": 1.0, "hover": 0.55, "wide": 7.0, "speed": 320.0, "lean": 1.0 if a.x >= 0.0 else -1.0}); _cut(c * 0.6, k, 38.0, 130.0, 30.0, 0.04); Sfx.play("ray", 0.4)
		"obelisk": slam_as = "obelisk"; _slam(c * 0.35, k, "obelisk"); patch("fall", arms.aimed(135.0), {"wait": 0.56 * k, "r": 44.0, "coef": c, "look": "obelisk", "stun": 1.0, "heavy": true, "ramp": "magic_gold"})
		"sting": _thrust(c, k, 74.0, 290.0, 0.12, 30.0); arms.snip_pose = true
		"smallsun": patch("sun", arms.muzzle(22.0) + Vector2(0, 9), {"vel": a * 34.0, "life": 2.7, "every": 0.30, "r": 34.0, "coef": c, "burn": 0.06}); arms.blast_off(1.3); arms._spend(9); arms.after(0.32 * k)
		"scarabs":
			for i in 6: shot("scarab", arms.cast_from(), a.rotated((i - 2.5) * 0.26) * randf_range(190.0, 230.0), {"coef": c, "life": 1.7, "turn": 7.0, "sight": 2.2, "bounce": 1, "ramp": "magic_gold"})
			Sfx.play("cast", 0.9); arms.after(0.30 * k)
		# ---- Bonedry Barrens
		"saw":
			_thrust(c, k, 45.0, 60.0, 0.62, 60.0); arms.stride = 0.5; arms.stride_t = 0.7 * k
			for i in 6: later(p.atk_wind + (0.20 + (i + 1) * 0.062) * k, func(): if p.state == Player.ATTACK: p.atk_dir = p.aim; p.atk_hit = []; Sfx.play("clack", 0.5); w.spray(p.position + p.atk_dir * 32.0 + Vector2(0, -10), -p.atk_dir, 3, FxDraw.c("straw", 4), 90.0, 2.0))
		"shards":
			arms.chain = []; var s2 := 1.0 if a.x >= 0.0 else -1.0
			for i in 2: arms.chain.append({"dir": a, "coef": c, "swing": 0.15 * k, "rec": (0.10 if i == 0 else 0.30) * k, "reach": 48.0, "arc": 140.0, "push": 90.0, "from": s2 if i == 0 else -s2, "wind": 0.10 * k, "ramp": "salt"})
			for i in 2: later((0.17 + i * 0.35) * k, func(): for q in 5: shot("needle", p.position + Vector2(0, -9) + a * 22.0, a.rotated((q - 2) * 0.22 + randf_range(-0.05, 0.05)) * randf_range(250.0, 300.0), {"coef": c * 0.22, "life": 0.36, "look": "bone", "heavy": false}))
			p._chain()
		"dive":
			hops = 3; var tg = p._aimed_enemy(p.position + a * 60.0, 70.0) if _weakest(116.0) == null else _weakest(116.0)
			if tg != null: _dive(tg, c)
			else: _go("dive", a, 60.0, 0.18, c, 0.28)
		"splinter": arms.arrow(a, c, {"heavy": true, "split": 7, "splitc": 0.32, "splitlook": "bone", "life": 0.55}).vel *= 1.2; Sfx.play("swing3", 0.6); p.knock = -a * 60.0; w.kick(-a, 2.0); arms.after(0.28 * k)
		"skulls":
			for i in 4: shot("skull", arms.cast_from() + Vector2(0, -8), a * 215.0, {"coef": c, "life": 2.0, "turn": 5.5, "sight": 2.4, "a0": -1.2 + i * 0.8, "hold": 0.08 + i * 0.10, "ramp": "magic_violet", "heavy": true})
			Sfx.play("cast", 1.0); arms.step = 2; arms.after(0.40 * k)
		# ---- Cinder Wastes
		"heatblade": heat = 5.0; _cut(c, k, 46.0, 180.0, 90.0); Sfx.play("burst", 0.7); later(0.1, swung)
		"eruption": _slam(c, k * 1.05, "eruption")
		"firex":
			arms.chain = []; var s3 := 1.0 if a.x >= 0.0 else -1.0
			for i in 2: arms.chain.append({"dir": a, "coef": c * 0.6, "swing": 0.08 * k, "rec": (0.02 if i == 0 else 0.20) * k, "reach": 36.0, "arc": 120.0, "push": 20.0, "from": s3 if i == 0 else -s3, "ramp": "fire", "wind": 0.04 * k})
			later(0.22 * k, func(): shot("xcut", p.position + Vector2(0, -9) + a * 18.0, a * 250.0, {"coef": c, "life": 0.55, "wide": 9.0, "pierce": true, "ramp": "fire", "burn": 0.3, "heavy": true}); Sfx.play("burst", 0.6)); p._chain()
		"flamethrower":
			arms.stride = 0.55; arms.stride_t = 1.15; arms._spend(9); p.reload = maxf(p.reload, 1.0); arms.kick_t = 0.6; Sfx.play("burst", 0.8); Sfx.play("ray", 0.5)
			for i in 20: later(i * 0.05, func():
				if p.state in [Player.MOVE, Player.ATTACK]:
					arms._flourish(0.09); arms.kick_t = 0.5; arms.kick_big = 0.3; for q8 in 2: shot("flame", arms.muzzle(17.0), p.aim.rotated(randf_range(-0.22, 0.22)) * randf_range(190.0, 260.0), {"coef": c * 0.5, "life": 0.40, "pierce": true, "wide": 5.0, "burn": 0.04, "ramp": "fire"})
					if i % 5 == 0: Sfx.play("burst", 0.35))
		"meteors":
			var mt := arms.aimed(155.0); Sfx.play("cast", 1.0); arms.after(0.32 * k)
			for i in 5: var q6 := Vector2.ZERO if i == 0 else Vector2.from_angle(i * TAU / 4.0 + 0.6) * 30.0; patch("fall", mt + Vector2(q6.x, q6.y * 0.7), {"wait": 0.45 + i * 0.13, "r": 26.0, "coef": c, "look": "meteor", "ramp": "fire", "burn": 0.2, "heavy": i == 0})
		# ---- Prism Caverns
		"fiveblades":
			_cut(c * 0.8, k, 36.0, 130.0, 30.0, 0.05)
			for i in 5: shot("blade", p.position + Vector2(0, -12), a * 330.0, {"coef": c, "life": 1.2, "turn": 6.0, "sight": 1.6, "a0": -1.2 + i * 0.6, "hold": 0.22 + i * 0.09, "ramp": ["crystal_pink", "crystal_blue", "magic_gold", "magic_green", "crystal_violet"][i], "heavy": true})
		"geode": _slam(c, k, "geode")
		"image": Decoy.stand(w, p.position, 1.15, c, true); p.state = Player.CAST; p.cast_kind = "hop"; p.cast_len = 0.24; p.cast_t = 0.24; p.cast_dir = -a * 1.1; p.cast_from = p.position; p.cast_hit = []; p.iframes = maxf(p.iframes, 0.28); p.knock = Vector2.ZERO; Sfx.play("glint", 0.9); Sfx.play("dash", 0.6)
		"refract": _refract(a, c); _thunk(1.3); arms._spend(9)
		"prism": patch("prism", arms.aimed(80.0), {"life": 5.6, "every": 0.62, "r": 130.0, "coef": c}); Sfx.play("cast", 1.0); arms.step = 2; arms.after(0.34 * k)
		# ---- Frostfell Tundra
		"crescent": _cut(c * 0.5, k, 44.0, 160.0, 60.0); later(0.12 * k, func(): shot("wave", p.position + Vector2(0, -9) + a * 18.0, a * 205.0, {"coef": c, "life": 0.85, "size": 26.0, "wide": 15.0, "pierce": true, "ramp": "ice", "chill": 3.5, "root": 0.8, "heavy": true}); Sfx.play("cast", 0.6))
		"blizzard":
			arms.stride = 0.95; arms.stride_t = 1.2 * k
			for i in 3: later(i * 0.36 * k + 0.01, func(): if p.state in [Player.MOVE, Player.ATTACK]: p._begin_sweep(c, 56.0); p.atk[1] = 0.24 * k; p.atk[2] = 0.12 * k; fx("frost_54", p.position, "ice", {"thin": 0.6}); for f in p.kn.foes(p.position, 56.0): f.afflict("chill", 3.0))
		"iceslide": _go("slide", a, 112.0, 0.22, c, 0.32); Sfx.play("swing3", 0.7)
		"hail":
			var ht := arms.aimed(155.0); arms.arrow(Vector2(a.x * 0.35, -1.0).normalized(), 0.0, {"life": 0.22}); arms.after(0.30 * k)
			for i in 12: var q7 := Vector2.from_angle(i * 2.4) * (0.0 if i == 0 else 4.0 + 40.0 * sqrt(i / 12.0)); patch("fall", ht + Vector2(q7.x, q7.y * 0.7), {"wait": 0.40 + i * 0.085, "r": 18.0, "coef": c, "look": "icicle", "ramp": "ice", "chill": 2.5, "area": 50.0 if i == 0 else 0.0})
		"bigflake": shot("flake", arms.cast_from(), a * 130.0, {"coef": c, "life": 1.25, "size": 2.0, "r": 40.0, "rim": 0.8, "heavy": true, "ramp": "ice", "chill": 3.0, "seeds": 8, "seed": "flake", "seedc": c * 0.22, "seedramp": "ice"}); Sfx.play("cast", 1.0); arms.after(0.32 * k)
		_: return false
	return true
func slammed(at: Vector2) -> bool:
	## The weapon has come down (Player._slam_land). True if the slam was one of these.
	var what := slam_as; slam_as = ""; var c := p.atk_coef; var w = p.world; var a := p.atk_dir; var gr := FxDraw.ground_ramp(w, at); var qk := {"stun": 1.0} if p.quake else {}; p.quake = false
	var land := func(r: float, rp: String, sh: float) -> void: FxSheet.wave(w.floor_fx, at, r, rp); FxSheet.play(w.fx_root, "rubble", at, gr, {"world": w}); FxSheet.play(w.floor_fx, "dust_big", at + Vector2(0, 3), gr); Sfx.play("thud", 1.0); shake(sh); w.kick(Vector2.DOWN, 3.0); w.hit_props(at, a, r * 0.7, PI)
	match what:
		"leap": land.call(38.0, gr, 5.0); Sfx.play("boom", 0.4); ring(at, 38.0, c, qk)
		"bounce":
			land.call(34.0, "magic_violet", 2.0 if hops > 1 else 4.0); Sfx.play("plop", 0.9); w.puff(at + Vector2(0, -4), 8, FxDraw.c("magic_violet", 3), 22.0, 0.5); ring(at, 34.0, c, {"brisk": 0.6}); hops -= 1
			if hops > 0: later(0.03, func(): if p.state in [Player.ATTACK, Player.MOVE]: _bounce(1.0 if hops == 1 else 0.0))
		"crack":
			land.call(26.0, gr, 4.0); var had := []; ring(at, 26.0, c, qk, had)
			for i in 5: later(0.06 + i * 0.06, func(): var q: Vector2 = at + a * (20.0 + i * 21.0); if not w.blocked(q, true): patch("erupt", q, {"wait": 0.02, "r": 17.0, "coef": c * 0.75, "look": "rock", "ramp": gr, "shove": 120.0, "stun": 1.0 if not qk.is_empty() else 0.0}))
		"bogslam": land.call(38.0, "mud", 5.0); FxSheet.play(w.floor_fx, "splat", at, "mud"); Sfx.play("water", 0.8); ring(at, 38.0, c); leave("mud", at)
		"eruption": land.call(38.0, "fire", 5.0); ring(at, 38.0, c); patch("erupt", at, {"wait": 0.62, "r": 50.0, "coef": c * 1.05, "ramp": "fire", "flames": 5, "flame": 0.10, "heavy": true, "shove": 160.0})
		"obelisk": land.call(24.0, "magic_gold", 3.0); ring(at, 24.0, c)
		"geode":
			land.call(28.0, "crystal_pink", 5.0); Sfx.play("glint", 0.8); ring(at, 28.0, c)
			for row in 3: for q in row + 2: var ang := a.rotated((q - (row + 1) * 0.5) * 0.36); patch("erupt", at + ang * (24.0 + row * 23.0), {"wait": 0.07 + row * 0.09, "r": 14.0, "coef": c * 0.42, "look": "spike", "ramp": "crystal_pink" if (q + row) % 2 == 0 else "crystal_blue"})
		_: return false
	return true
func _refract(a: Vector2, c: float) -> void:
	## A ray that breaks in three on the first enemy it meets, and turns off a wall.
	var from := arms.muzzle(16.0); var hitc = null; var best := 190.0
	for f in p.kn.foes(from + a * 95.0, 105.0): var to: Vector2 = f.position + Vector2(0, -minf(9.0, f.radius)) - from; var al := to.dot(a); if al > 0.0 and al < best and absf(to.dot(a.orthogonal())) < f.radius + 5.0: best = al; hitc = f
	if hitc == null: arms._ray(a, c, 190.0, "crystal_pink"); return
	HeroBeam.fire(p.world, from, a, best, "crystal_pink"); Net.show("hbeam", from, [a, best, "crystal_pink"]); Sfx.play("ray", 0.9); shake(3.0); hit(hitc, c, a); var at: Vector2 = from + a * best; fx("crit", at, "crystal_blue"); var had := [hitc]
	for i in 3:
		var dir := a.rotated((i - 1) * 0.62); var rp: String = ["crystal_blue", "magic_gold", "magic_green"][i]; HeroBeam.fire(p.world, at, dir, 105.0, rp); Net.show("hbeam", at, [dir, 105.0, rp])
		for f in p.world.creatures.duplicate():
			if not is_instance_valid(f) or f.state == Creature.S_DEAD or had.has(f): continue
			var t2: Vector2 = f.position + Vector2(0, -minf(9.0, f.radius)) - at; if t2.dot(dir) < 0.0 or t2.dot(dir) > 105.0 + f.radius or absf(t2.dot(dir.orthogonal())) > f.radius + 5.0: continue
			had.append(f); hit(f, c * 0.7, dir)
func struck(id: String, c) -> void:
	## A charged blade has gone in (Player._strike): what these do besides.
	match id:
		"leech": bit += 1; if bit <= 6: p.hp = minf(G.max_hp(), p.hp + G.max_hp() * 0.012); p.world.puff(p.position + Vector2(0, -12), 2, Color("ff8a9a"), 10.0, 0.4)
		"venom":
			if bit < 3:
				bit += 1; var d := {"wait": 0.75, "r": 36.0, "coef": float(p.ch_now.coef) * 0.62, "ramp": "magic_green", "poison": 0.25, "heavy": true}
				if c.net_id != "": d["on"] = c.net_id
				var pt := patch("erupt", c.position, d); pt.foe = c
		"sting": c.stun(1.2)
