class_name Arms
extends RefCounted
## 1.12.0: what the hero does with a weapon that shoots, is thrown or casts, the right button's move of each, and every charged attack that is one weapon's
## own. A sword's plain swings are Player's; how each weapon handles is Arsenal's; what flies is HeroShot's; where the hands go is HoldPose's.
var p: Player
var flying: Array = []              # your axes in the air: [HeroShot, which hand it left]
var shots := 0                      # how many this fight, for the moves that come every so many
var hand_i := 0                     # which hand throws (or which way the staff swings) next
var quick_t := 0.0                  # Quick Hands
var kick_t := 0.0                   # how lately a gun went off in your hands, 1 to 0
var kick_big := 0.0
var fought := 9.0                   # seconds since you last shot or cast: the tome stays open a while
var motes: Array = []
var mote_t := 0.0
var follow: Array = []              # shots still to come: [seconds, callable]
var chain: Array = []               # the cuts of a charged attack still to come (Player._chain)
var step := 0                       # which cast of the staff's three this is
var sure := false                   # the blow being dealt is a critical one
var part := 1.0                     # how much of a whole blow's extras this one carries
var in_hit := false
var shove := 0.0                    # and it throws them back at least this hard
var brisk := 1.0                    # how long the picture freezes on the blow being dealt, against a whole one: many small blows must not stop time
var stride := 0.0; var stride_t := 0.0      # how fast you can walk during an attack made on the move, and for how long
var snip_pose := false              # both daggers go in together
var more: ArmsMore                  # 1.13.0: what the zones' own weapons do beyond this

func _init(who: Player) -> void: p = who; more = ArmsMore.new(self)
func st() -> Dictionary: return p.wdef()
func shoots() -> bool: return Arsenal.SHOOTS.has(String(G.state.player.weapon))
func type() -> String: return String(G.state.player.weapon)
func k_time() -> float: return float(G.settings.swing) / p.haste()
func full_ammo() -> int:
	return int(st().get("ammo", 1))
func reload_time() -> float: return float(st().get("reload", 0.0)) * (0.8 if G.has_perk("quickload") and type() == "cannon" else 1.0) / p.haste()
func away() -> int: return flying.size()
func lent() -> bool: return thrown(9)      # the weapon itself is out there, on its way back to you
func thrown(hand: int) -> bool: return flying.any(func(f): return int(f[1]) == hand)
func muzzle(far := 12.0) -> Vector2: return p.position + Vector2(0, -10) + p.aim * far
func tip() -> Vector2:
	## The end of the staff or the wand, out where it points.
	return p.position + p.hand.position + Vector2.from_angle(p.hand.rotation) * (20.0 if type() == "staff" else 11.0) * p.long
func reset() -> void:
	flying.clear(); motes = motes.filter(func(m): return is_instance_valid(m) and not m.gone); follow.clear(); chain.clear(); step = 0; hand_i = 0; kick_t = 0.0; stride_t = 0.0; more.reset()

func tick(dt: float) -> void:
	quick_t = maxf(0.0, quick_t - dt); kick_t = maxf(0.0, kick_t - dt * 5.0); fought += dt; stride_t = maxf(0.0, stride_t - dt); more.tick(dt)
	flying = flying.filter(func(f): return is_instance_valid(f[0]) and not f[0].gone)
	motes = motes.filter(func(m): return is_instance_valid(m) and not m.gone)
	for f in follow.duplicate():
		f[0] = float(f[0]) - dt
		if float(f[0]) <= 0.0: follow.erase(f); if not p.dead: (f[1] as Callable).call()

# ------------------------------------------------------------------ a plain shot
func begin(dash_attack: bool) -> bool:
	## The button is pressed: the bow is drawn, the arm goes back, the staff is raised. What leaves it leaves in loose().
	var s := st(); var w := type()
	if p.reload > 0.0: return false
	if lent() or (w == "axes" and away() >= 2): return false
	if w == "axes": hand_i = 1 if thrown(0) else (0 if thrown(1) else 1 - hand_i)
	var steps: Array = s.combo; step = p.combo % steps.size(); var row: Array = steps[step]; p.combo = (step + 1) % steps.size(); var k := k_time()
	p.atk = [float(row[0]) * (float(s.dash) * 1.25 if dash_attack else 1.0), 0.05, float(row[2]) * k, 0, 0, 0]; p.atk_coef = float(p.atk[0])
	p.atk_wind = maxf(0.012, float(row[1]) * k * (0.6 if dash_attack else 1.0)); p.atk_t = -p.atk_wind; p.atk_dir = p.aim; p.atk_hit = []; p.atk_props_done = true; p.atk_full = false; p.state = Player.ATTACK
	p.combo_reset = 0.75 + p.atk_wind + float(p.atk[2]); p.swing_from = 0.0; p.swing_to = 0.0; p.smear_t = 9.0; fought = 0.0
	if w == "bow" and p.atk_wind > 0.13: Sfx.play("draw", 0.35)
	return true
func loose() -> void:
	## It goes.
	if more.roll_n > 0: more.roll_n -= 1
	p.atk_dir = p.aim; var s := st(); var w := type(); var sh: Dictionary = s.get("shot", {}); var a := p.aim; var coef := float(p.atk[0]); shots += 1; fought = 0.0; _last()
	match w:
		"crossbow":
			if sh.has("look"):                                          # 1.13.0: a zone's crossbow shoots what it was made to
				var nb := int(sh.get("n", 1))
				for i in nb: HeroShot.make(p.world, p, "arrow", muzzle(12.0) + a.orthogonal() * (i - (nb - 1) * 0.5) * 5.0, a * float(sh.get("speed", 420.0)), {"coef": coef, "life": float(sh.get("life", 0.62)), "look": String(sh.look), "pierce": bool(sh.get("pierce", false)), "bounce": 1 if i == 0 and p.kn.bolt_on() else int(sh.get("bounce", 0))})
			else: p._bolt(a, coef, false)
			Sfx.play("shoot", 0.8); p.knock = -a * 40.0; kick_t = 0.8; kick_big = 0.5; _spend()
		"bow":
			var na := int(sh.get("n", 1)); for i in na: arrow(a.rotated((i - (na - 1) * 0.5) * float(sh.get("fan", 0.07))), coef, {"split": int(sh.get("split", 0)), "splitc": float(sh.get("splitc", 0.2)), "splitlook": "bone"} if sh.has("split") else {})
			p.knock = -a * 14.0
			if p.kn.has("Second String") > 0 and shots % 4 == 0: follow.append([0.07, func(): arrow(p.aim, coef * 0.8)])
		"axes": toss(a, coef, hand_i, {"bounce": 1 if p.kn.has("Bounce") > 0 and shots % 3 == 0 else 0}); p.knock = a * 26.0
		"cannon":
			var n := int(sh.n) + (2 if G.has_perk("grapeshot") else 0); var fan := float(sh.fan); var hot: bool = p.kn.has("Hot Shot") > 0 and shots % 3 == 0
			if sh.has("lob"):                                           # one big thing, thrown in an arc
				var pt := aimed(140.0); var fl := clampf(pt.distance_to(muzzle(16.0)) / 260.0, 0.22, 0.55); HeroShot.make(p.world, p, "puffball", muzzle(16.0), (pt - muzzle(16.0) - Vector2(0, 9)) / fl, {"arc": fl, "coef": coef, "r": 20.0, "rim": 0.4, "ramp": "magic_violet", "burn": 0.5 if hot else 0.0}); n = 0
			elif sh.has("sun"): HeroShot.make(p.world, p, "sunball", muzzle(16.0), a * float(sh.speed), {"coef": coef, "life": float(sh.life), "r": 21.0, "rim": 0.45, "ramp": "fire", "burn": 0.5 if hot else 0.0}); n = 0
			elif sh.has("flame"):
				for i in n: follow.append([i * 0.022, func(): HeroShot.make(p.world, p, "flame", muzzle(18.0), p.aim.rotated(randf_range(-fan, fan) * 0.5) * float(sh.speed) * randf_range(0.9, 1.1), {"coef": coef, "life": float(sh.life), "pierce": true, "wide": 4.0, "ramp": "fire", "burn": 0.4 if hot else 0.0})])
				n = 0
			for i in n:
				var off := (float(i) / maxf(1.0, n - 1) - 0.5) * fan + randf_range(-0.03, 0.03); var dirp := a.rotated(off)
				HeroShot.make(p.world, p, "seed" if String(sh.get("look", "")) == "seed" else "pellet", muzzle(16.0), dirp * float(sh.speed) * randf_range(0.92, 1.08), {"coef": coef, "life": float(sh.life) * randf_range(0.9, 1.1), "burn": 0.5 if hot else 0.0, "gather": i == n / 2})
			blast_off(1.0); _spend()
		"staff":
			var last := step == (s.combo as Array).size() - 1 and (s.combo as Array).size() > 1; var at := cast_from()
			if last:
				var wide := (32.0 + (12.0 if G.has_perk("widecast") else 0.0)); var od := {"coef": coef, "life": 0.72, "r": wide, "ramp": String(sh.ramp), "size": 5.0}
				if String(sh.get("orb", "")) == "chill": od["chill"] = 2.5
				if String(sh.get("orb", "")) == "flame": od["flames"] = 3; od["flame"] = 0.14; od["long"] = 2.0; od["coef"] = coef * 0.85
				HeroShot.make(p.world, p, "orb", at, a * float(sh.speed) * 0.8, od); Sfx.play("cast", 1.0); Sfx.play("swing2", 0.4)
				if p.kn.has("Overflow") > 0:
					for q in [-0.42, 0.0, 0.42]: HeroShot.make(p.world, p, "spark", at, a.rotated(q) * 280.0, {"coef": coef * 0.28, "life": 0.7, "ramp": String(sh.ramp), "turn": 4.0})
			else:
				var ns := int(sh.get("n", 1)); var sk := String(sh.get("send", "bolt"))
				for i in ns:
					var bd := {"coef": coef, "life": float(sh.life), "ramp": String(sh.ramp)}; for kk in ["turn", "pierce", "splitat", "size", "wide", "look"]: if sh.has(kk): bd[kk] = sh[kk]
					HeroShot.make(p.world, p, sk, at, a.rotated((i - (ns - 1) * 0.5) * float(sh.get("fan", 0.2))) * float(sh.speed), bd)
				Sfx.play("cast", 0.75)
			puff_at(at, String(sh.ramp), a); p.knock = -a * 18.0; hand_i = 1 - hand_i
		"wand":
			var at2 := cast_from(); var dbl: bool = G.has_perk("resonance") and shots % 5 == 0; var look := String(sh.get("look", ""))
			var wd := {"coef": coef * (2.0 if dbl else 1.0), "life": float(sh.life), "ramp": String(sh.ramp), "turn": float(sh.turn)}; for kw in ["pierce", "bounce", "r", "rim"]: if sh.has(kw): wd[kw] = sh[kw]
			var lean := randf_range(0.10, 0.30) * float(sh.get("swerve", 1.0)) * (1.0 if hand_i == 0 else -1.0); hand_i = 1 - hand_i      # they leave to one side and the other, and curl in
			_spark(at2, a.rotated(lean), float(sh.speed), wd, look)
			if p.kn.has("Footnote") > 0 and shots % 4 == 0: _spark(at2, a.rotated(-lean * 1.6), float(sh.speed), wd.merged({"coef": coef * 0.7}, true), look)
			Sfx.play("spark", 0.7 if not dbl else 1.0); puff_at(at2, String(sh.ramp), a, 0.6)
func _last() -> void:
	## The powers that wait for the last hit of a combo: a staff's third cast, or every fifth shot of anything else that shoots.
	if (type() == "staff" and step == (st().combo as Array).size() - 1) or (type() != "staff" and shots % 5 == 0): p.kn.finisher()
func _spark(at: Vector2, dir: Vector2, sp: float, cfg: Dictionary, look: String) -> void: HeroShot.make(p.world, p, "flake" if look == "flake" else "spark", at, dir * sp, cfg.merged({"look": look}))
func cast_from() -> Vector2:
	## Where a cast leaves from: the tip of what is held, but never from inside a wall you stand against.
	var at := p.position + Vector2(0, -10) + p.aim * (17.0 if type() == "staff" else 14.0); return at if not p.world.blocked(at + Vector2(0, 9), true) else p.position + Vector2(0, -9)
func puff_at(at: Vector2, ramp: String, dir: Vector2, k := 1.0) -> void:
	at += Vector2(0, -4); if k >= 1.0: FxSheet.play(p.world.fx_root, "burst", at + dir * 9.0, ramp, {"world": p.world, "fps": 46.0})
	p.world.spray(at, dir, int(4 * k) + 1, FxDraw.c(ramp, 3), 60.0 * k, 2.0)
func blast_off(k: float) -> void:
	## The hand cannon goes off: a flash, a tongue of fire, smoke, and a kick back through both arms.
	var a := p.aim; var at := muzzle(20.0); kick_t = 1.0; kick_big = k; p.knock = -a * 70.0 * k; p.world.kick(-a, 2.0 * k); p.world.shake = maxf(p.world.shake, 1.6 * k)
	at += Vector2(0, -4); FxSheet.play(p.world.fx_root, "boom_s_smoke", at + a * 8.0, "smoke", {"thin": 0.7}); var fr := "magic_violet" if String(st().id).begins_with("fungal") else "fire"; FxSheet.play(p.world.fx_root, "stab", at + a * (18.0 if a.y < -0.5 else 12.0), fr, {"dir": a, "world": p.world}); FxDraw.flash(p.world.fx_root, at, FxDraw.c(fr, 4), 0.8 * k, 0.12, 1.2)
	p.world.spray(at, a, int(6 * k), FxDraw.c(fr, 4), 150.0, 3.0); Sfx.play("cannon", 0.75 + 0.2 * k)
func _spend(n := 1) -> void:
	if type() == "crossbow" and n < 9 and G.has_perk("quiver") and shots % 3 == 0: return      # Spare Bolt
	p.ammo -= n
	if p.ammo <= 0:
		p.reload = reload_time(); p.reload_all = p.reload
		if type() == "cannon": follow.append([p.reload * 0.35, func(): if type() == "cannon" and p.reload > 0.0: Sfx.play("ram", 0.5)])
func arrow(a: Vector2, coef: float, more := {}) -> HeroShot:
	var sh: Dictionary = st().shot; var z := String(st().id); var look: String = {"meadow:3": "arrow_lark", "forest:3": "arrow_yew", "steppe:3": "arrow_red", "barrens:3": "arrow_bone", "tundra:3": "arrow_ice"}.get(z, "arrow")
	Sfx.play("bow", 0.7); return HeroShot.make(p.world, p, "arrow", muzzle(12.0), a * float(sh.speed), {"coef": coef, "life": float(sh.life), "look": look}.merged(more, true))
func toss(a: Vector2, coef: float, hand: int, more := {}) -> HeroShot:
	var sh: Dictionary = st().shot; var cfg := {"coef": coef, "range": float(sh.range), "back": float(sh.back), "speed": float(sh.speed), "strip": p.held_path(), "lean": 1.0 if p.aim.x >= 0.0 else -1.0}.merged(more, true)
	var s := HeroShot.make(p.world, p, "axe", muzzle(10.0), a * float(cfg.speed), cfg); flying.append([s, hand]); Sfx.play("throw", 0.75); return s
func caught(s: HeroShot) -> void:
	## Back in the hand it left.
	Net.air_on(Net.HERO); Sfx.play("catch", 0.45); Net.air_off()
	if G.has_perk("goodcatch"): quick_t = 2.0
	flying = flying.filter(func(f): return f[0] != s)
func call_home() -> void:
	## A dash brings your axes home early, and at Adamant they cut everything on the way.
	for f in flying:
		var s: HeroShot = f[0]
		if not is_instance_valid(s) or s.phase == 2: continue
		s.phase = 2; s.age = 0.0; s.hits = []; s.d["called"] = true
		if p.kn.has("Whirl Home") > 0: s.d["back"] = 1.0; s.d["wide"] = 8.0

# ------------------------------------------------------------------ what a shot does to whoever it finds
func struck(s: HeroShot, c, coef: float, dir: Vector2) -> void:
	if not is_instance_valid(c) or c.state == Creature.S_DEAD: return
	var hv: bool = s.d.get("heavy", false); var w := type(); part = float(st().get("perhit", 1.0)) if s.kind != "orb" else 1.0; sure = bool(s.d.get("crit", false)); in_hit = true
	if s.kind == "arrow":
		var far := s.from.distance_to(c.position)
		if G.has_perk("steady"): coef *= 1.0 + 0.3 * clampf((far - 60.0) / 160.0, 0.0, 1.0)
		if p.kn.has("Long Shot") > 0 and far > 150.0: sure = true
		if w == "crossbow" and G.has_perk("barbed"): coef *= 1.25
	if s.kind == "axe" and s.phase == 2 and G.has_perk("bothways"): coef *= 1.4
	brisk = {"flame": 0.12, "needle": 0.3, "petal": 0.4, "scarab": 0.4, "blade": 0.5, "wave": 0.5, "spark": 0.8, "wisp": 0.6, "skull": 0.6}.get(s.kind, 1.0); shove = float(s.d.get("shove", 0.0))
	p.touch_at = s.seen() if not s.d.has("r") else Vector2.INF       # 1.23.0: the sparks are where it went in
	Net.air_on(Net.HERO); var was: bool = p.charged; p.charged = hv; p._strike(c, coef, dir, hv); p.charged = was; brisk = 1.0; shove = 0.0; p.touch_at = Vector2.INF
	if is_instance_valid(c) and c.state != Creature.S_DEAD:
		if float(s.d.get("stun", 0.0)) > 0.0: c.stun(float(s.d.stun))
		if float(s.d.get("root", 0.0)) > 0.0: c.afflict("root", float(s.d.root)); s.d["root"] = 0.0
		if float(s.d.get("chill", 0.0)) > 0.0: c.afflict("chill", float(s.d.chill))
		if float(s.d.get("burn", 0.0)) > 0.0: c.afflict("burn", G.weapon_damage() * coef * float(s.d.burn))
		if s.d.has("poison"): c.afflict("poison", G.weapon_damage() * float(s.d.poison))
		if s.d.has("blind"): c.afflict("blind", float(s.d.blind))
		if s.d.has("tow") and (s.kind != "axe" or s.phase == 2):        # hauled in on the end of a chain, with whoever is close by
			for f in p.kn.foes(c.position, 34.0): var bk: Vector2 = f.position - p.position; if bk.length() > 26.0: var pt: Vector2 = p.position + bk.normalized() * 24.0; f.afflict("pull", pt.x, pt.y)
		if G.has_perk("manaflow") and w == "staff": p.mana = minf(G.max_mana(), p.mana + 1.0)
	if s.d.has("heal"): p.hp = minf(G.max_hp(), p.hp + G.max_hp() * float(s.d.heal)); p.world.puff(p.position + Vector2(0, -12), 3, Color("8fe08a"), 10.0, 0.4)
	Net.air_off(); part = 1.0; sure = false; in_hit = false
func crit_landed() -> void:
	## Open Book: a critical hit with a wand gathers a mote, which goes off after someone by itself.
	if type() == "wand" and p.kn.has("Open Book") > 0 and motes.size() < 8: gather(true)

# ------------------------------------------------------------------ the right button
func special(kind: String) -> void:
	if not p.sp_ready(kind): return                                    # 1.13.1
	var s := st(); var need := float(s.get("sp_mana", 12.0))
	if not (kind in ["hop", "cross", "bomb", "wave"]): more.special(kind); return      # 1.13.0
	if p.mana < need or (kind == "cross" and away() >= 2): return
	p.sp_used(kind); p.atk_dir = p.aim; var a := p.aim; var coef := float(s.combo[0][0]); fought = 0.0
	match kind:
		"hop":
			p.mana -= need; special_hop(coef)
		"cross":
			if away() >= 2: return
			p.mana -= need; var i := 0
			for h in 2:
				if thrown(h): continue
				var sd := 1.0 if h == 0 else -1.0; toss(a.rotated(sd * 0.62), coef * 1.35, h, {"bend": -sd * 3.4, "lean": sd, "range": float(s.shot.range) * 1.1, "back": maxf(0.6, float(s.shot.back))}); i += 1
			_flourish(0.22); p.knock = a * 40.0; Sfx.play("swing3", 0.6)
		"bomb":
			p.mana -= need; HeroShot.make(p.world, p, "bomb", p.position + Vector2(0, -9) + a * 9.0, a * 175.0, {"coef": 2.5, "life": 1.05, "r": 42.0, "heavy": true}).vh = 95.0; _flourish(0.24); Sfx.play("throw", 0.5)
		"wave":
			p.mana -= need; var r := 62.0; var rp := String(s.shot.ramp); FxSheet.both(p.world, "wave_%d" % FxSheet.nearest(FxSheet.WAVES, r), p.position, rp, {"world": p.world}); Sfx.play("ward", 0.6); Sfx.play("swing_heavy", 0.7)
			p.world.shake = maxf(p.world.shake, 2.0); _flourish(0.30); clear_shots(p.world, p.position, r + 8.0); Net.show("clear", p.position, [r + 8.0])
			for c in p.kn.foes(p.position, r):
				var d: Vector2 = c.position - p.position; part = 0.5; shove = 250.0; p._strike(c, 0.9, d.normalized() if d.length() > 1.0 else a, false); part = 1.0; shove = 0.0
				if is_instance_valid(c) and c.state != Creature.S_DEAD:
					if p.kn.has("Stillness") > 0: c.afflict("root", 1.3)
func special_hop(coef: float) -> void:
	p.state = Player.CAST; p.cast_kind = "hop"; p.cast_len = 0.30; p.cast_t = 0.30; p.cast_dir = -p.aim; p.cast_from = p.position; p.cast_hit = []; p.iframes = maxf(p.iframes, 0.24); p.knock = Vector2.ZERO
	Sfx.play("dash", 0.6); p.world.fx("dust", 4, p.position + Vector2(0, -3), 0, Color.WHITE, 18.0)
	follow.append([0.13, func(): for q in [-0.17, 0.0, 0.17]: arrow(p.aim.rotated(q), coef * 0.9)])
func clear_ahead(a: Vector2, far: float) -> void:
	for i in 3: var at := p.position + a * (20.0 + i * far * 0.33); clear_shots(p.world, at, 26.0); Net.show("clear", at, [26.0])
func on_tap(kind: String) -> bool: return kind != "" and not (kind in ["guard", "whirl", "motes", "parry"])      # done at a press; the others are held, or are the shield's
func fling(rec: float) -> void: snip_pose = true; _flourish(rec); snip_pose = true; p.charged = false
func orbit(coef: float) -> void:
	## Both hatchets go once round you and a half, cutting, and back to your hands.
	for h in 2:
		if thrown(h): continue
		var s := HeroShot.make(p.world, p, "petal", p.position + Vector2(0, -10), p.aim, {"coef": coef, "life": 0.95, "a0": p.aim.angle() + h * PI, "r0": 31.0, "turnv": 9.0, "look": "axe", "strip": p.held_path(), "again": 0.30}); flying.append([s, h])
	_flourish(0.2); Sfx.play("swing3", 0.8); Sfx.play("throw", 0.6)
static func clear_shots(w, at: Vector2, r: float) -> void:
	## Every enemy shot in reach breaks.
	for n in w.ents.get_children(): if n is Projectile and not n.friendly and n.dying < 0.0 and n.position.distance_to(at) < r: n._pop(true)
func _flourish(t: float) -> void:
	## The arm still moving after one of these: the same follow-through as an attack's.
	p.atk = [1.0, 0.05, t, 0, 0, 0]; p.atk_t = 0.0; p.atk_wind = 0.0; p.atk_dir = p.aim; p.atk_hit = []; p.atk_props_done = true; p.atk_full = false; p.state = Player.ATTACK; p.swing_from = 0.0; p.swing_to = 0.0
func gather_tick(dt: float) -> void:
	## Right button held with a wand: motes gather round you, one after another.
	mote_t -= dt; fought = 0.0
	if mote_t <= 0.0 and motes.size() < 5 + (2 if G.has_perk("fifth") else 0) and p.mana >= float(st().sp_mana): mote_t = 0.17; p.mana -= float(st().sp_mana); gather(false)
func gather(free: bool) -> void:
	var m := HeroShot.make(p.world, p, "mote", tip(), Vector2.ZERO, {"coef": 0.70, "life": 7.0, "a0": motes.size() * TAU / 5.0, "ramp": String(st().shot.ramp), "free": free}); motes.append(m); Sfx.play("spark", 0.4)
func send_motes() -> void:
	if motes.is_empty(): return
	p.sp_used("motes"); Net.show("motes_go", p.position, [p.aim]); Sfx.play("cast", 0.8); var i := 0
	for m in motes: if is_instance_valid(m) and m.phase == 0: m.send(p.aim.rotated((i - motes.size() * 0.5) * 0.12)); i += 1
	motes.clear(); _flourish(0.18)

# ------------------------------------------------------------------ charged attacks
func heavy(id: String) -> bool:
	## The charged attack by name. False if it is one of the four kinds' own (Player._heavy).
	var s := st(); var ch: Dictionary = p.ch_now if String(p.ch_now.get("id", "")) == id else s.charge; var c := float(ch.coef); var a := p.aim; var k := k_time(); var W: float = G.weapon_damage(); var w = p.world; fought = 0.0; shots += 1
	p.charged = false; p.thrust = false; p.slam = false; snip_pose = false; more.slam_as = ""
	if more.heavy(id, c): return true
	match id:
		# ---- the new kinds
		"fulldraw": arrow(a, c, {"heavy": true, "pierce": true, "life": 0.85}).vel *= 1.35; Sfx.play("swing3", 0.6); p.knock = -a * 60.0; w.kick(-a, 2.0); after(0.26 * k)
		"bigthrow":
			var h := 1 if thrown(0) else 0
			if thrown(h): return true
			toss(a, c, h, {"heavy": true, "speed": 340.0, "range": 135.0, "back": 0.4, "wide": 4.0}); Sfx.play("swing_heavy", 0.7); p.knock = a * 90.0; w.kick(a, 2.0); hand_i = h; after(0.30 * k)
		"ball": HeroShot.make(w, p, "ball", muzzle(16.0), a * 330.0, {"coef": c, "life": 0.7, "r": 40.0, "rim": 0.7, "heavy": true}); blast_off(1.7); _spend(9); after(0.34 * k)
		"orb": HeroShot.make(w, p, "orb", cast_from(), a * 150.0, {"coef": c, "life": 1.15, "r": 54.0, "rim": 0.8, "size": 9.0, "heavy": true, "ramp": String(s.shot.ramp)}); Sfx.play("cast", 1.0); Sfx.play("swing_heavy", 0.6); puff_at(cast_from(), String(s.shot.ramp), a, 2.0); p.knock = -a * 60.0; step = 2; after(0.34 * k)
		"ray": _ray(a, c, 185.0, String(s.shot.ramp)); p.knock = -a * 50.0; after(0.34 * k)
		# ---- Greenmeadow
		"clover":
			chain = []; var sd := 1.0 if a.x >= 0.0 else -1.0
			for i in 4: chain.append({"dir": a, "coef": c, "swing": 0.075 * k, "rec": (0.02 if i < 3 else 0.16) * k, "reach": 44.0, "arc": 130.0, "push": 45.0, "from": -sd if i % 2 == 0 else sd, "ramp": "magic_green"})      # 1.13.1: all four ahead, back and forth (it turned you right round)
			healed = 0; p.iframes = maxf(p.iframes, 0.12); p._chain()
		"reap":
			p._begin_sweep(c, 62.0); p.charged = true; p.atk = [c, 0.34 * k, 0.32 * k, 62.0, 0.0, 360.0]; p.swing_to = TAU * (1.0 if a.x >= 0.0 else -1.0); p.combo_reset = 0.6
			for f in p.kn.foes(p.position, 96.0): if f.position.distance_to(p.position) > 32.0: var to: Vector2 = p.position + (f.position - p.position).normalized() * 30.0; f.afflict("pull", to.x, to.y)
			FxSheet.play(w.floor_fx, "vortex", p.position, "wheat", {"world": w})
		"snip":
			var sn := 1.0 if a.x >= 0.0 else -1.0; p.charged = true; p.state = Player.ATTACK; p.atk = [c, 0.12 * k, 0.26 * k, 44.0, 200.0, 110.0]; p.atk_coef = c; p.atk_wind = 0.07 * k; p.atk_t = -p.atk_wind; p.atk_props_done = false
			p.swing_from = -1.15 * sn; p.swing_to = 1.15 * sn; p.smear_heavy = true; p.smear_reach = 44.0; p.smear_t = 9.0; p.combo_reset = 0.5; snip = true; p._show_swing()
		"lark": HeroShot.make(w, p, "arrow", muzzle(12.0), a.rotated(-0.5 * (1.0 if a.x >= 0.0 else -1.0)) * 330.0, {"coef": c, "life": 1.3, "look": "arrow_lark", "heavy": true, "turn": 10.0, "quick": 16.0, "sight": PI, "bounce": 2}); Sfx.play("bow", 1.0); Sfx.play("glint", 0.5); p.knock = -a * 40.0; after(0.24 * k)
		"petals":
			for q in w.ents.get_children(): if q is HeroShot and q.kind == "petal" and q.mine: q.life = 0.0      # (one ring of them at a time)
			for i in 6: HeroShot.make(w, p, "petal", p.position + Vector2(0, -10), a, {"coef": c, "life": 4.0, "a0": a.angle() + i * TAU / 6.0, "r0": 31.0, "ramp": ["petal_yellow", "petal_white", "cloth_pink"][i % 3]})
			FxSheet.play(w.fx_root, "leaves", p.position + Vector2(0, -8), "leaf_blossom", {"world": w}); Sfx.play("cast", 0.9); after(0.26 * k)
		"shoe":
			var h2 := 1 if thrown(0) else 0
			if thrown(h2): return true
			toss(a, c, h2, {"heavy": true, "stun": 1.0, "bounce": 2, "speed": 320.0, "range": 125.0, "back": 0.3}); Sfx.play("swing_heavy", 0.7); p.knock = a * 80.0; hand_i = h2; after(0.30 * k)
		# ---- Thornwood
		"bramble":
			p.charged = true; p.thrust = true; p.state = Player.ATTACK; p.atk = [c, 0.13 * k, 0.32 * k, 62.0, 230.0, 34.0]; p.atk_coef = c; p.atk_wind = 0.05 * k; p.atk_t = -p.atk_wind; p.atk_props_done = false; p.swing_from = 0.0; p.swing_to = 0.0; p.smear_reach = 62.0; p.smear_heavy = true; p.smear_t = 9.0; p.combo_reset = 0.6; p._show_swing()
			var at0 := p.position + a * 44.0; bramble_hit = []
			for i in 5: follow.append([0.14 * k + i * 0.055, func(): _thorn(at0 + a * (i * 21.0), c * 0.75)])
		"chop": p.charged = true; _slam_start(c, k * 1.12); axe_chop = true
		"pounce":
			var spot := aimed(92.0); p.state = Player.CAST; p.cast_kind = "pounce"; p.cast_from = p.position; var to2 := spot - p.position; p.cast_dir = to2.normalized() if to2.length() > 2.0 else a; p.cast_dmg = c; p.cast_len = 0.30; p.cast_t = 0.30; p.cast_far = minf(92.0, maxf(20.0, to2.length() - 10.0)); p.cast_hit = []; p.iframes = maxf(p.iframes, 0.34); p.knock = Vector2.ZERO
			Sfx.play("dash", 0.8); w.fx("dust", 4, p.position + Vector2(0, -3), 0, Color.WHITE, 18.0)
		"pin": arrow(a, c, {"heavy": true, "pierce": true, "root": 1.6, "life": 1.0}).vel *= 1.3; Sfx.play("swing_heavy", 0.6); p.knock = -a * 90.0; w.kick(-a, 3.0); w.shake = maxf(w.shake, 2.0); after(0.34 * k)
		"roots":
			var rt := aimed(150.0); _telegraph_ring(rt, 40.0, "leaf"); Sfx.play("cast", 1.0); follow.append([0.22, func(): _roots(rt, c)]); step = 2; after(0.36 * k)
		"hover":
			var got := false
			for h3 in 2:
				if thrown(h3): continue
				got = true; var sd3 := 1.0 if h3 == 0 else -1.0; toss(a.rotated(sd3 * 0.16), c, h3, {"hover": 0.95, "back": 1.0, "lean": sd3, "range": clampf(aimed(110.0).distance_to(p.position), 36.0, 110.0)})
			if got: Sfx.play("swing3", 0.7); p.knock = a * 40.0; after(0.28 * k)
		# ---- Emberleaf Vale
		"harvest":
			p.charged = true; harvest = 0; p.state = Player.ATTACK; var sh := 1.0 if a.x >= 0.0 else -1.0; p.atk = [c, 0.17 * k, 0.36 * k, 54.0, 160.0, 225.0]; p.atk_coef = c; p.atk_wind = 0.09 * k; p.atk_t = -p.atk_wind; p.atk_props_done = false; p.swing_from = -deg_to_rad(112.0) * sh; p.swing_to = deg_to_rad(112.0) * sh
			p.smear_reach = 54.0; p.smear_heavy = true; p.smear_t = 9.0; p.combo_reset = 0.6; p.knock = -a * 26.0; p._show_swing()
		"seeds": p.charged = true; _slam_start(c, k * 1.05); fire_seeds = true
		"hook":
			for f2 in p.kn.foes(p.position, 92.0):
				var to3: Vector2 = f2.position - p.position
				if absf(a.angle_to(to3)) < 0.95 and to3.length() > 26.0: var pt: Vector2 = p.position + to3.normalized() * 24.0; f2.afflict("pull", pt.x, pt.y)
			FxSheet.play(w.fx_root, "slash_big", p.position + Vector2(0, -8), "leaf_autumn", {"dir": a, "world": w}); Sfx.play("swing3", 0.7); chain = []; var sk := 1.0 if a.x >= 0.0 else -1.0
			for i in 2: chain.append({"dir": a, "coef": c, "swing": 0.10 * k, "rec": 0.05 * k if i == 0 else 0.24 * k, "reach": 40.0, "arc": 150.0, "push": 30.0, "from": -sk if i == 0 else sk, "ramp": "leaf_autumn", "wind": 0.14 * k if i == 0 else 0.02, "both": true})
			p._chain()
		"keg": HeroShot.make(w, p, "keg", muzzle(12.0), a * 300.0, {"coef": c, "life": 0.62, "r": 46.0, "rim": 0.9, "chill": 3.5, "heavy": true}); Sfx.play("shoot", 1.0); Sfx.play("swing_heavy", 0.5); p.knock = -a * 120.0; w.kick(-a, 3.0); kick_t = 1.0; kick_big = 1.4; _spend(1); after(0.28 * k)
		"lantern":
			var ls := aimed(135.0); var fl := 0.55; HeroShot.make(w, p, "lantern", cast_from() + Vector2(0, 9), (ls - cast_from() - Vector2(0, 9)) / fl, {"coef": c, "arc": fl, "r": 44.0, "heavy": true, "flames": 7, "flame": 0.12, "long": 3.2}); Sfx.play("throw", 0.8); Sfx.play("cast", 0.7); step = 2; after(0.34 * k)
		"gourd": HeroShot.make(w, p, "gourd", muzzle(16.0), a * 280.0, {"coef": c, "life": 0.55, "r": 32.0, "heavy": true, "seeds": 9, "seedc": 0.32}); blast_off(1.6); _spend(9); after(0.34 * k)
		_: return false
	return true
var healed := 0; var harvest := 0
var snip := false; var axe_chop := false; var fire_seeds := false; var bramble_hit := []
func after(rec: float) -> void: _flourish(rec); p.charged = false
func aimed(reach: float) -> Vector2:
	## The spot on the ground you are pointing at, within reach; with a stick, the enemy that way, or a fair way off.
	var a := p.aim; var spot := p.position + a * reach * 0.75
	if p.pad_aim == Vector2.ZERO and p.auto_aim == Vector2.ZERO: spot = p.spot_under(p.get_global_mouse_position())
	else: var best = p._aimed_enemy(p.position + a * reach * 0.6, reach); if best != null: spot = best.position
	var d := spot - p.position; return p.position + (d if d.length() <= reach else d.normalized() * reach)
func _slam_start(c: float, k: float) -> void:
	p.slam = true; p.state = Player.ATTACK; p.atk = [c, 0.17 * k, 0.42 * k, 0.0, 150.0, 0.0]; p.atk_coef = c; p.atk_wind = 0.13 * k; p.atk_t = -p.atk_wind; p.atk_props_done = true
	var s := 1.0 if p.aim.x >= 0.0 else -1.0; p.swing_from = -1.9 * s; p.swing_to = 0.45 * s; p.smear_reach = 50.0; p.smear_heavy = true; p.smear_t = 9.0
	if Player._row_of(p.aim) != 0: p.swing_from = 2.5 if p.aim.y > 0.0 else 1.7; p.swing_to = -0.35
	p.combo_reset = 0.7; p.knock = -p.atk_dir * 26.0; p._show_swing()
func slammed(at: Vector2) -> bool:
	## The mauls' and axes' own slams (Player._slam_land). True if it was one.
	var w = p.world; var c := p.atk_coef
	if more.slam_as != "": return more.slammed(at)
	if axe_chop:
		axe_chop = false; at = p.position + p.atk_dir * 30.0; FxSheet.play(w.floor_fx, "wave_24", at, "wood"); FxSheet.play(w.fx_root, "chips", at, "wood", {"world": w}); FxSheet.play(w.fx_root, "slash_big", at + Vector2(0, -8), "silver", {"dir": Vector2.DOWN, "world": w}); Sfx.play("thud", 1.0); Sfx.play("chop_board", 1.0); w.shake = maxf(w.shake, 5.0); w.kick(Vector2.DOWN, 3.0)
		for f in p.kn.foes(at, 25.0):
			var to: Vector2 = f.position - at; p._strike(f, c, to.normalized() if to.length() > 4.0 else p.atk_dir, true)
		w.fell_near(at, 26.0); return true
	if fire_seeds:
		fire_seeds = false; var r := 38.0; var gr := FxDraw.ground_ramp(w, at); FxSheet.wave(w.floor_fx, at, r, gr); FxSheet.play(w.fx_root, "boom_s", at + Vector2(0, -4), "fire", {"world": w}); FxSheet.play(w.fx_root, "rubble", at, "cloth_orange", {"world": w}); Sfx.play("thud", 1.0); Sfx.play("boom", 0.5); w.shake = maxf(w.shake, 5.0); w.kick(Vector2.DOWN, 3.0)
		for f3 in p.kn.foes(at, r):
			var t3: Vector2 = f3.position - at; p._strike(f3, c, t3.normalized() if t3.length() > 4.0 else p.atk_dir, true)
		for i in 7: HeroShot.make(w, p, "seed", at + Vector2(0, -9), Vector2.from_angle(p.atk_dir.angle() + i * TAU / 7.0) * 200.0, {"coef": 0.35, "life": 0.5, "fall": 2.4, "burn": 0.4})
		w.hit_props(at, p.atk_dir, r * 0.7, PI); return true
	return false
func _thorn(at: Vector2, c: float) -> void:
	var w = p.world
	if w.blocked(at, true): return
	FxSheet.play(w.fx_root, "thorns", at, "leaf", {"world": w, "fps": 26.0}); Sfx.play("rustle", 0.7)
	for f in p.kn.foes(at, 13.0):
		if bramble_hit.has(f): continue
		bramble_hit.append(f); part = 0.7; p.charged = true; p._strike(f, c, p.atk_dir, true); p.charged = false; part = 1.0
		if is_instance_valid(f) and f.state != Creature.S_DEAD: f.afflict("root", 1.5)
func _roots(at: Vector2, c: float) -> void:
	var w = p.world; Sfx.play("rustle", 1.0); Sfx.play("thud", 0.8); w.shake = maxf(w.shake, 2.5); FxSheet.wave(w.floor_fx, at, 44.0, "leaf")
	for i in 7: var a := i * TAU / 6.0; FxSheet.play(w.fx_root, "vine_%d" % (i % 5), at + (Vector2.ZERO if i == 6 else Vector2(cos(a) * 28.0, sin(a) * 19.0)), "leaf", {"world": w, "wait": 0.02 * i})
	for f in p.kn.foes(at, 42.0):
		var to: Vector2 = f.position - at; part = 0.8; p.charged = true; p._strike(f, c, to.normalized() if to.length() > 3.0 else Vector2.UP, true); p.charged = false; part = 1.0
		if is_instance_valid(f) and f.state != Creature.S_DEAD: f.afflict("root", 1.8)
func _telegraph_ring(at: Vector2, r: float, ramp: String) -> void: FxSheet.play(p.world.floor_fx, "wave_%d" % FxSheet.nearest(FxSheet.WAVES, r * 0.6), at, ramp, {"rev": true, "fps": 30.0})
func pounced() -> void:
	## The fangs land.
	var w = p.world; var at := p.position + p.cast_dir * 10.0; FxSheet.wave(w.floor_fx, at, 24.0, "leaf"); Sfx.play("thud", 0.7); Sfx.play("swing3", 0.8); w.shake = maxf(w.shake, 2.5); w.puff(at + Vector2(0, -6), 10, Color("7ac84a"), 22.0, 0.5)
	for q in [-0.5, 0.5]: FxSheet.play(w.fx_root, "stab", at + Vector2(0, -8), "leaf", {"dir": p.cast_dir.rotated(q), "world": w})
	p.charged = true
	for f in p.kn.foes(at, 27.0):
		var to: Vector2 = f.position - p.position; p._strike(f, p.cast_dmg, to.normalized() if to.length() > 2.0 else p.cast_dir, true)
		if is_instance_valid(f) and f.state != Creature.S_DEAD: f.afflict("poison", G.weapon_damage() * 0.45)
	p.charged = false; p.atk_dir = p.cast_dir; _flourish(0.16)
func _ray(a: Vector2, c: float, far: float, ramp: String) -> void:
	## A beam, all at once, to the first wall: everything along it is struck.
	var w = p.world; var at := cast_from(); var n := 0.0
	while n < far and not w.blocked(at + a * n + Vector2(0, 9), true): n += 6.0
	HeroBeam.fire(w, at, a, n, ramp); Net.show("hbeam", at, [a, n, ramp]); Sfx.play("ray", 0.9); Sfx.play("swing3", 0.4); w.shake = maxf(w.shake, 2.5); w.kick(-a, 2.0)
	for q in HurtShape.along(w, p.position + Vector2(0, -10), at + a * n, 4.0):      # 1.23.0: whoever the light is seen to cross
		p.touch_at = HurtShape.nearest(q[1], at + a * maxf(0.0, (q[1].mid() - at).dot(a))); p.charged = true; p._strike(q[1], c, a, true); p.charged = false; p.touch_at = Vector2.INF
	var got: Array = w.shot_meets(at + a * 6.0 + Vector2(0, 9), at + a * n + Vector2(0, 9)) if n < 40.0 else []; var pr := 24.0
	while pr < n and got.is_empty(): got = w.shot_meets(at + a * (pr - 14.0) + Vector2(0, 9), at + a * pr + Vector2(0, 9)); pr += 12.0
	if not got.is_empty(): w.shot_strikes(int(got[1]))
