class_name SkillFx
extends Node2D
## One ability's effect, from first flicker to last ember. Every effect here is drawn in code, a frame at a time, and built the same
## way a hand-animated one is: a short ANTICIPATION that gathers in, the STRIKE itself in a few fast frames, an IMPACT that flashes
## and throws debris away from the blow, and a slower DISSIPATION that lets it die. Shapes are plain: streaks, rings, shards,
## sparks, motes. Nothing is written on them.
## 0.92.0: drawn again for the art overhaul. Every shape is laid in whole art pixels (FxDraw: rows of pixels, not smooth lines that
## came out in half pixels at the window's size), in the palette's own colours, a few tones each: fire in the fire ramp, frost in ice,
## sparks in white and blue. What glows is lit (a brief light from Lighting where it burns or strikes, so it reads at night too), and
## things fade by stepping down their ramp and shrinking, not by going see-through. Rings that mark where an ability lands are drawn
## at the size it really reaches (round, as it hits); rings that only dress the feet lie flat, like a shadow.
##
## The gameplay rides on the same clock: the node that draws the slam is the node that lands it, so the hit and the picture cannot drift apart.

var world
var kind := ""
var t := 0.0
var life := 1.0
var rank := 1
var dmg := 0.0             # damage of one full hit
var dir := Vector2.RIGHT
var to := Vector2.ZERO     # a second point: where a bolt is going, where a blink lands
var radius := 40.0
var seed_v := 0
var done := {}             # which of this effect's moments have already fired
var bits := []             # debris, embers, motes: [pos, vel, life, life0, colour, size, gravity]
var nodes := []            # chain spark: the points the lightning passes through
var hit := []
var vel := Vector2.ZERO
var owner_p                # the player, for effects that follow them
var under: Node2D          # what of it lies on the ground (rings, discs, cracks) is drawn here, beneath the figures
var echo := false          # shown for another player's ability: it looks and sounds the same and changes nothing (no damage, no statuses, no hit-stop)
var owner_c                # a creature, for effects that follow one
var face := 1.0            # which way a summoned thing is looking
var bite := 0.0            # until it can strike again
var lunge := 0.0
var zap := -9.0            # when the totem last struck
const SPIRIT := Color(0.62, 1.0, 0.92)
var ci: RID                # 0.92.0: what stands up is drawn on this node, what lies on the ground on `under` (gi), both in whole pixels
var gi: RID
var lamp: LightSpot = null # 0.92.0: the light an effect carries while it burns (a firebolt, a totem's stone, the rage at your feet)

static func cast(w, k: String, pos: Vector2, cfg := {}) -> SkillFx:
	if not cfg.get("echo", false): Net.fx(k, pos, cfg)                 # 0.54.0: the other players here are shown it too (it does nothing in their game: see echo)
	var f := SkillFx.new(); f.world = w; f.kind = k; f.position = pos; f.seed_v = randi()
	for key in cfg: f.set(key, cfg[key])
	f.z_index = 40 if k in ["spark", "firebolt", "starfall", "blinkout", "blinkin", "cry", "ward", "mend", "rush", "hook", "knives", "smoke", "mark", "stepin", "thorns"] else 0
	f.under = Node2D.new(); f.under.position = pos; w.floor_fx.add_child(f.under)
	f.z_as_relative = false; w.fx_root.add_child(f); var was_src := Sfx.src; Sfx.src = pos; f._begin(); f._lights(); Sfx.src = was_src; return f

# ------------------------------------------------------------------ small tools (0.92.0: whole pixels, see FxDraw)
func _px(p: Vector2, col: Color, s := 1.0) -> void: FxDraw.px(ci, p, col, maxi(1, int(roundf(s))))
func _ease_out(x: float) -> float: return 1.0 - pow(1.0 - clampf(x, 0.0, 1.0), 3.0)
func _ease_in(x: float) -> float: return pow(clampf(x, 0.0, 1.0), 2.0)
func _rng(i: int) -> float: return fposmod(sin(float(seed_v % 1000) * 12.9898 + float(i) * 78.233) * 43758.5453, 1.0)
func _C(nm: String, s: int) -> Color: return FxDraw.c(nm, s)

func _ring(c: Vector2, r: float, col: Color, w := 1.0, squash := 0.5, a0 := 0.0, a1 := TAU, _steps := 28) -> void:
	## A ring: flat on the ground (squash < 1, drawn under the figures) or a true circle where it marks the ground an ability reaches.
	if r < 0.5: return
	FxDraw.ring(gi, c, r, r * squash, maxi(1, int(roundf(w))), col, a0, a1)

func _gline(a: Vector2, b: Vector2, col: Color, w: float) -> void: FxDraw.line(gi, a, b, col, maxi(1, int(roundf(w))))      # a line on the ground: a crack, a scorch
func _disc(c: Vector2, r: float, col: Color, squash := 0.5) -> void: FxDraw.disc(gi, c, r, r * squash, col)
func _streak(a: Vector2, b: Vector2, w0: float, w1: float, col: Color) -> void: FxDraw.streak(ci, a, b, w0, w1, col)
func _dash_ring(c: Vector2, r: float, col: Color, n: int, fill := 0.5, squash := 1.0, turn := 0.0, w := 1) -> void:
	## A ring broken into n dashes: how a ring of light ends, and how a wide mark stays quiet.
	for i in n:
		var a := turn + TAU * i / n; FxDraw.ring(gi, c, r, r * squash, w, col, a, a + TAU / n * fill)

func _shard(c: Vector2, d: Vector2, length: float, width: float, dark: Color, lit: Color, on_ground := true) -> void:
	## A sliver of ice or stone standing out from c along d: a lit face and a shaded face, sharp at the tip.
	if length < 1.0 or d.length() < 0.001: return
	var dd := d.normalized(); var n := dd.orthogonal() * width * 0.5; var tip := c + dd * length; var mid := c + dd * length * 0.35
	var tgt := gi if on_ground else ci
	var lft := n if n.x < 0.0 else -n                                   # the face toward the light (top left) is the lit one
	FxDraw.poly(tgt, PackedVector2Array([c - lft, tip, mid]), dark)
	FxDraw.poly(tgt, PackedVector2Array([c + lft, tip, mid]), lit)

func burst(c: Vector2, n: int, col: Color, speed: float, away := Vector2.ZERO, arc := TAU, lifespan := 0.32, size := 1.0, grav := 60.0) -> void:
	## Debris thrown from an impact: fast at first, shrinking to nothing in a third of a second, falling a little as it goes.
	var base := away.angle() if away != Vector2.ZERO else 0.0
	for i in n:
		var a := base + randf_range(-arc, arc) * 0.5; var sp := speed * randf_range(0.35, 1.0); var lf := lifespan * randf_range(0.6, 1.1)
		bits.append([c, Vector2(cos(a), sin(a) * 0.7) * sp, lf, lf, col if randf() < 0.75 else Color.WHITE, size * (1.0 if randf() < 0.6 else 2.0), grav])

func _lights() -> void:
	## 0.92.0: what gives off light, lit: a brief light where it strikes, or one it carries while it burns. At noon these add
	## little (the light map is already full there) but a small glow; at night they light the ground round the blow.
	match kind:
		"firebolt": lamp = FxDraw.glow(self, Vector2(0, -10), _C("fire", 3), 0.85, 0.9)
		"cry": lamp = FxDraw.glow(self, Vector2(0, -4), _C("fire", 2), 0.55, 0.0); FxDraw.flash(self, Vector2(0, -12), _C("fire", 3), 0.9, 0.6, 0.9)
		"stampede": lamp = FxDraw.glow(self, Vector2.ZERO, _C("magic_teal", 3), 0.9, 0.0)
		"mend": lamp = FxDraw.glow(self, Vector2(0, -6), _C("magic_green", 3), 0.7, 0.6)
		"ward": lamp = FxDraw.glow(self, Vector2(0, -12), _C("magic_blue", 3), 0.6, 0.45)
		"totem": lamp = FxDraw.glow(self, Vector2(0, -27), _C("magic_blue", 3), 0.7, 0.0)
		"wolf": lamp = FxDraw.glow(self, Vector2(0, -12), _C("magic_teal", 3), 0.6, 0.0)
		"vines": lamp = FxDraw.glow(self, Vector2.ZERO, _C("magic_green", 2), 0.8, 0.0)
		"spark":
			FxDraw.flash(self, Vector2(0, -12), _C("magic_blue", 3), 0.7, 0.3, 1.0)
			for i in range(1, nodes.size()): FxDraw.flash(self, nodes[i], _C("magic_gold", 3), 0.8, 0.35, 1.1)
		"blinkout", "blinkin": FxDraw.flash(self, Vector2(0, -12), _C("magic_violet", 3), 0.6, 0.3, 0.9)
		"stepin": FxDraw.flash(self, Vector2(0, -12), _C("magic_violet", 2), 0.5, 0.3, 0.7)
		"wardbreak": FxDraw.flash(self, Vector2(0, -12), _C("ice", 3), 0.7, 0.35, 1.0)
		"knives": FxDraw.flash(self, Vector2(0, -9), _C("magic_green", 3), 0.5, 0.2, 0.6)

func _aff(c, what: String, a := 0.0, b := 0.0) -> void:
	if not echo and is_instance_valid(c): c.afflict(what, a, b)
func _stop(a: float, b: float) -> void:
	if not echo: world.hitstop(a, b)
func _hurt(c, coef: float, knock: Vector2, heavy := false, el := "") -> void:
	if echo: return                                                    # another player's ability, shown here: their own game does the hurting
	if not is_instance_valid(c) or c.state == Creature.S_DEAD: return
	var crit: bool = randf() * 100.0 < 5.0 + float(G.bonus.crit) + G.skill_v("precision") or c.blind > 0.0
	c.take_hit(dmg * coef * randf_range(0.94, 1.06) * (1.6 if crit else 1.0), knock, crit, el)
	var at: Vector2 = (c.position + Vector2(0, -c.radius) if is_instance_valid(c) else position)
	world.slashmark(at, knock.normalized() if knock != Vector2.ZERO else Vector2.RIGHT, 22.0 if heavy else 14.0, Color("fff6d0") if crit else Color.WHITE)

func _near(c: Vector2, r: float) -> Array:
	return world.creatures.filter(func(o): return is_instance_valid(o) and o.state != Creature.S_DEAD and o.position.distance_to(c) < r + o.radius)

func _quarry(c: Vector2, r: float):
	## What a summoned thing goes for: the nearest enemy, or anything that is already fighting you. It leaves the wildlife alone.
	var best = null; var bd := r
	for o in world.creatures:
		if is_instance_valid(o) and o.state != Creature.S_DEAD and (o.is_foe or o.aggro or o.is_boss) and o.position.distance_to(c) - o.radius < bd: bd = o.position.distance_to(c) - o.radius; best = o
	return best

func _exit_tree() -> void:
	if under != null and is_instance_valid(under): under.queue_free()
	if kind in ["wolf", "totem"] and owner_p != null and is_instance_valid(owner_p): owner_p.summons = maxi(0, int(owner_p.summons) - 1)

# ------------------------------------------------------------------ the abilities
func _begin() -> void:
	match kind:
		"rush": life = 0.34
		"slam": life = 1.0; Sfx.play("swing_heavy", 0.8)
		"cry": life = 8.4; Sfx.play("thud", 0.9, 0.2)      # the shout is over in 0.7 s; what is left is a low glow at your feet for as long as the rage lasts
		"firebolt": life = 1.6; vel = dir * 270.0; Sfx.play("shoot", 0.7, 0.2); burst(Vector2.ZERO, 5, Color("ffd070"), 60.0, dir, 1.2, 0.2)
		"nova": life = 1.25; Sfx.play("swing_heavy", 0.6, 0.5)
		"spark": life = 0.42; _chain(); Sfx.play("crit", 0.8, 0.3)
		"starfall": life = 1.9
		"mend": life = 3.0; Sfx.play("heal")
		"ward": life = 6.0; Sfx.play("ward", 0.7)
		"blinkout": life = 0.26; burst(Vector2(0, -10), 8, Color("c8b8ff"), 50.0, Vector2.ZERO, TAU, 0.24, 1.0, -40.0)
		"blinkin": life = 0.4; Sfx.play("blink", 0.7, 0.4)
		"wardbreak": life = 0.4; burst(Vector2(0, -12), 14, Color("bfe8ff"), 110.0, Vector2.ZERO, TAU, 0.4, 1.0, 140.0); Sfx.play("block", 0.9, 0.2)
		"hook": life = 1.2; vel = dir * 400.0; to = position
		"thorns": life = 5.0; Sfx.play("block", 0.6, 0.4)
		"stepin": life = 0.36; Sfx.play("blink", 0.7, 0.5); burst(Vector2(0, -10), 10, Color("7a5aa8"), 70.0, Vector2.ZERO, TAU, 0.3, 1.0, -30.0)
		"knives":
			life = 0.6; var n: int = [5, 7, 9][rank - 1]; Sfx.play("shoot", 0.7, 0.6); Sfx.play("swing1", 0.5)
			for i in n: nodes.append([Vector2(0, -9), dir.rotated((float(i) / float(n - 1) - 0.5) * 0.95), true])
		"smoke": life = dmg + 0.9; Sfx.play("thud", 0.6, 0.6); Sfx.play("rustle", 0.8, 0.3)
		"mark":
			life = 8.0; Sfx.play("crit", 0.5, 0.6)
			if owner_c != null and is_instance_valid(owner_c): _aff(owner_c, "mark", 8.0, dmg)
		"wolf":
			life = 14.0; Sfx.play("rustle", 0.8, 0.5); burst(Vector2(0, -8), 12, SPIRIT, 70.0, Vector2.ZERO, TAU, 0.4, 1.0, -30.0)
			if owner_p != null and is_instance_valid(owner_p): owner_p.summons = int(owner_p.summons) + 1
		"vines": life = 3.5; Sfx.play("rustle", 0.9, 0.2)
		"totem":
			life = 12.0; Sfx.play("thud", 0.7, 0.4); burst(Vector2(0, -4), 8, Color("c8b088"), 60.0, Vector2.UP, 2.6, 0.35, 1.0, 160.0)
			if owner_p != null and is_instance_valid(owner_p): owner_p.summons = int(owner_p.summons) + 1
		"stampede": life = 0.75; Sfx.play("swing_heavy", 0.9, 0.4); Sfx.play("thud", 0.6, 0.2)

func _chain() -> void:
	## Lightning: from the caster's hand to the first enemy, and on from each to the nearest that has not been struck.
	nodes = [Vector2(0, -12)]; var at: Vector2 = to; var jumps: int = [3, 4, 6][rank - 1]; var first := true; var coef := 1.0
	for j in jumps:
		var best = null; var bd := 110.0 if first else 76.0
		for o in world.creatures:
			if is_instance_valid(o) and o.state != Creature.S_DEAD and not hit.has(o) and o.position.distance_to(at) < bd: bd = o.position.distance_to(at); best = o
		if best == null: break
		hit.append(best); at = best.position; nodes.append(best.position + Vector2(0, -best.radius) - position); first = false
		_hurt(best, coef, (best.position - (position if j == 0 else to)).normalized() * 40.0, false, "storm"); coef *= 0.85
	if nodes.size() == 1: nodes.append(to - position + Vector2(0, -8))      # nothing to strike: it goes to ground where you pointed
	else: _stop(0.05, 2.2)

func _process(dt: float) -> void:
	var was_src := Sfx.src; Sfx.src = global_position; _run(dt); Sfx.src = was_src      # what it sounds like depends on how far off it is (Sfx.src)
func _run(dt: float) -> void:
	if world.hud.window_open(): return
	var was := t; t += dt
	for b in bits:
		b[0] += b[1] * dt; b[1] = b[1] * (1.0 - 3.2 * dt) + Vector2(0, b[6] * dt); b[2] -= dt
	bits = bits.filter(func(b): return b[2] > 0.0)
	if owner_p != null and is_instance_valid(owner_p) and kind in ["mend", "ward", "cry", "thorns"]: position = owner_p.position
	if kind == "rush" and echo and t < 0.2 and owner_p != null and is_instance_valid(owner_p): position = owner_p.position
	if kind == "rush" and not echo and owner_p != null and is_instance_valid(owner_p) and owner_p.state == Player.CAST and owner_p.cast_kind == "rush": position = owner_p.position; t = 0.0      # it follows the charge at full strength, and fades once the charge is done
	match kind:
		"slam":
			if was < 0.22 and t >= 0.22:                                      # the blow lands
				for c in _near(position, radius): _hurt(c, 1.0, (c.position - position).normalized() * 190.0, true); if is_instance_valid(c): _aff(c, "stun", [0.6, 0.9, 1.2][rank - 1])
				_stop(0.13, 6.5); Sfx.play("thud", 1.0); Sfx.play("crit", 0.6, 0.2); world.hit_props(position, Vector2.RIGHT, radius * 0.8, PI)
				FxDraw.flash(self, Vector2(0, -6), Color("fff6d8"), 1.1, 0.3, 1.0)      # 0.92.0: the blow lights the ground for a moment, and dust is thrown up all round the ring
				for i in 8: world.fx("dust", 4, position + Vector2.RIGHT.rotated(TAU * i / 8.0 + 0.2) * radius * 0.9, 0, Color.WHITE, 12.0, 1.3)
				for i in 16: var a := TAU * i / 16.0 + randf() * 0.3; burst(Vector2(cos(a), sin(a) * 0.55) * radius * 0.35, 1, Color("d8c8a8"), 120.0, Vector2(cos(a), sin(a)), 0.4, 0.5, 2.0, 220.0)
		"cry":
			if t > 0.7 and (owner_p == null or not is_instance_valid(owner_p) or owner_p.rage_t <= 0.0): queue_free(); return
			if was < 0.12 and t >= 0.12:
				for c in _near(position, 64.0): _aff(c, "stun", 0.45); world.puff(c.position + Vector2(0, -c.radius * 1.6), 3, Color("ffe08a"), 6.0, 0.3)
				_stop(0.04, 3.0); burst(Vector2(0, -14), 10, Color("ffb050"), 90.0, Vector2.ZERO, TAU, 0.35, 1.0, -30.0)
		"firebolt":
			if not done.has("pop"):
				position += vel * minf(dt, 0.04)                                  # on a slow frame it goes slower, not through things
				if fmod(t, 0.03) < dt: bits.append([Vector2(randf_range(-2, 2), -10 + randf_range(-2, 2)), -vel * 0.12 + Vector2(randf_range(-14, 14), randf_range(-22, -4)), 0.3, 0.3, [Color("ffd070"), Color("ff8a30"), Color("c84a20")][randi() % 3], 2.0, -30.0])
				var struck = null
				for c in world.creatures:
					if is_instance_valid(c) and c.state != Creature.S_DEAD and c.position.distance_to(position + Vector2(0, 4)) < c.radius + 5.0: struck = c; break
				if struck != null or t > 1.0 or world.blocked(position + Vector2(0, 8), true):
					done["pop"] = true; t = 0.0; life = 0.5; var r: float = [18.0, 22.0, 26.0][rank - 1]
					FxDraw.flash(self, Vector2(0, -8), FxDraw.c("fire", 3), 1.4, 0.45, 1.2)      # 0.92.0
					for c in _near(position, r):
						_hurt(c, 1.0 if c == struck else 0.5, vel.normalized() * 90.0, c == struck, "fire"); if is_instance_valid(c): _aff(c, "burn", dmg * 0.12)
					_stop(0.06, 3.0); Sfx.play("thud", 0.8, 0.3); world.kick(vel, 2.0)
					burst(Vector2(0, -8), 12, Color("ffb040"), 130.0, -vel, 2.2, 0.36, 1.0, 120.0); burst(Vector2(0, -12), 6, Color("8b8994"), 40.0, Vector2.UP, 2.6, 0.6, 2.0, -50.0)      # 0.92.0: pale smoke, rising from above the blast (dark, it showed as a black square in the flash)
		"nova":
			var r_now := radius * _ease_out((t - 0.1) / 0.24)
			if t >= 0.1:
				for c in _near(position, r_now):
					if hit.has(c): continue
					hit.append(c); _hurt(c, 1.0, (c.position - position).normalized() * 70.0, false, "frost")
					if is_instance_valid(c): _aff(c, "chill", [3.0, 4.0, 5.0][rank - 1]); if rank >= 3: _aff(c, "stun", 1.0)
			if was < 0.1 and t >= 0.1: _stop(0.05, 3.0); Sfx.play("crit", 0.6, 0.6); FxDraw.flash(self, Vector2(0, -6), FxDraw.c("ice", 4), 1.3, 0.5, 1.0)      # 0.92.0: a cold flash
		"starfall":
			var n: int = [3, 4, 5][rank - 1]
			for i in n:
				var land := 0.55 + i * (0.9 / n)
				if was < land and t >= land:
					var at := _star_at(i)
					for c in _near(position + at, 24.0): _hurt(c, 1.0, (c.position - position - at).normalized() * 120.0, true, "fire")
					_stop(0.07, 4.5); Sfx.play("thud", 0.9, 0.25); burst(at, 10, Color("ffd890"), 140.0, Vector2.UP, 2.6, 0.4, 1.0, 260.0); burst(at, 5, Color("8a7a70"), 60.0, Vector2.UP, 2.4, 0.55, 2.0, 200.0)
					FxDraw.flash(self, at + Vector2(0, -6), FxDraw.c("fire", 3), 1.3, 0.45, 1.2)      # 0.92.0
		"mend":
			if not echo and t < life and owner_p != null and is_instance_valid(owner_p) and not owner_p.dead: owner_p.hp = min(G.max_hp(), owner_p.hp + G.max_hp() * dmg / 100.0 / 3.0 * dt)      # for its three seconds and no longer: it used to go on for as long as its own motes were in the air, and it kept making motes
			if t < life and fmod(t, 0.035) < dt: var a := randf() * TAU; bits.append([Vector2(cos(a) * 9.0, sin(a) * 4.0), Vector2(-sin(a) * 14.0, -34.0), 0.7, 0.7, [Color("8af0a0"), Color("c8ffd0"), Color("4fc070")][randi() % 3], 1.0 if randf() < 0.6 else 2.0, 0.0])
		"ward":
			if owner_p == null or not is_instance_valid(owner_p) or owner_p.ward_hp <= 0.0: queue_free(); return
		"thorns":
			if owner_p == null or not is_instance_valid(owner_p) or owner_p.thorn_t <= 0.0: queue_free(); return
		"hook":
			if owner_p == null or not is_instance_valid(owner_p): queue_free(); return
			if not done.has("back"):                                           # on its way out
				var n_sub := maxi(1, ceili(vel.length() * dt / 6.0))             # in steps of six pixels at most: on a slow frame it used to jump clean over an enemy (0.51.0)
				for s_i in n_sub:
					if done.has("back"): break
					position += vel * dt / float(n_sub)
					for c in world.creatures:
						if is_instance_valid(c) and c.state != Creature.S_DEAD and c.position.distance_to(position + Vector2(0, 2)) < c.radius + 7.0:
							hit = [c]; done["back"] = true; _hurt(c, 1.0, -dir * 30.0, true)
							if is_instance_valid(c):
								var home: Vector2 = owner_p.position + dir * (c.radius + 15.0)
								_aff(c, "pull", home.x, home.y); _aff(c, "stun", [0.5, 0.7, 0.9][rank - 1])
							_stop(0.06, 3.0); Sfx.play("block", 0.7, 0.5); burst(Vector2(0, -8), 6, Color("e8e0d0"), 80.0, -dir, 2.0, 0.25)
							break
					if not done.has("back") and (position.distance_to(to) > 118.0 or world.blocked(position + Vector2(0, 4), true)): done["back"] = true; burst(Vector2(0, -8), 4, Color("c8c0b0"), 50.0, -dir, 2.0, 0.2)
			else:                                                              # and back: with what it caught, or empty
				var holds: bool = not hit.is_empty() and is_instance_valid(hit[0]) and hit[0].state != Creature.S_DEAD
				if holds: position = hit[0].position
				else: position = position.move_toward(owner_p.position, 560.0 * dt)
				if position.distance_to(owner_p.position) < (hit[0].radius + 22.0 if holds else 10.0) or t > 1.1: queue_free(); return
		"knives":
			for kn in nodes:
				if not kn[2]: continue
				kn[0] += kn[1] * minf(340.0 * dt, 11.0); var wp: Vector2 = position + kn[0]      # never more than a knife's own reach in one frame, so none slips past an enemy
				if (kn[0] - Vector2(0, -9)).length() > 122.0 or world.blocked(wp + Vector2(0, 9), true): kn[2] = false; burst(kn[0], 2, Color("e8e8f0"), 40.0, -kn[1], 1.6, 0.16); continue
				for c in world.creatures:
					if is_instance_valid(c) and c.state != Creature.S_DEAD and c.position.distance_to(wp + Vector2(0, 9)) < c.radius + 6.0 and int(done.get(c.get_instance_id(), 0)) < 3:
						done[c.get_instance_id()] = int(done.get(c.get_instance_id(), 0)) + 1; kn[2] = false; _hurt(c, 1.0, kn[1] * 50.0)
						if is_instance_valid(c): _aff(c, "poison", dmg * 0.3)
						burst(kn[0], 3, Color("9ae06a"), 50.0, -kn[1], 1.8, 0.2); break
		"smoke":
			if was < 0.1 and t >= 0.1:
				for c in _near(position, radius): _aff(c, "blind", dmg)
				_stop(0.03, 2.0)
		"mark":
			if owner_c == null or not is_instance_valid(owner_c) or owner_c.state == Creature.S_DEAD:      # it is dead: the mark goes to whoever is nearest, for what time it had left
				var nxt = _quarry(position, 130.0)
				if nxt == null or life - t < 0.5: queue_free(); return
				owner_c = nxt; _aff(nxt, "mark", life - t, dmg); done["jump"] = t; Sfx.play("crit", 0.4, 0.7)
			position = owner_c.position; radius = owner_c.radius
		"wolf":
			if owner_p == null or not is_instance_valid(owner_p) or owner_p.dead: queue_free(); return
			bite = maxf(0.0, bite - dt); lunge = maxf(0.0, lunge - dt)
			if position.distance_to(owner_p.position) > 380.0: position = world._free_near(owner_p.position + Vector2(18, 0))      # left behind: it is at your heel again
			var q = _quarry(owner_p.position, 175.0) if t < life - 0.4 else null; var goal: Vector2 = owner_p.position + Vector2(-22.0 * signf(owner_p.aim.x + 0.01), 6.0); var stop := 6.0
			if q != null: goal = q.position; stop = q.radius + 9.0
			var gap := goal - position
			if gap.length() > stop:
				position = world.slide(position, gap.normalized() * (158.0 if q != null else minf(158.0, 40.0 + gap.length() * 2.0)) * dt, 4.0); vel = gap.normalized()
				if absf(gap.x) > 2.0: face = signf(gap.x)
			else: vel = Vector2.ZERO
			if q != null and gap.length() <= stop + 5.0 and bite <= 0.0:
				bite = 0.8; lunge = 0.16; face = signf(gap.x) if absf(gap.x) > 1.0 else face
				_hurt(q, 1.0, gap.normalized() * 60.0); Sfx.play("hit", 0.5, 0.4); burst(gap.normalized() * 8.0 + Vector2(0, -8), 4, SPIRIT, 60.0, gap, 1.6, 0.2)
		"vines":
			for k in 3:
				var at_t := 0.3 + k * 1.0
				if was < at_t and t >= at_t:
					for c in _near(position, radius):
						if k == 0: _aff(c, "root", 3.0)
						_hurt(c, 1.0, Vector2.ZERO, false, "nature")
					if k == 0: Sfx.play("thud", 0.6, 0.5); _stop(0.03, 2.0)
		"totem":
			if t >= 0.5 and t < life - 0.3 and t - zap >= 1.0:
				var q = _quarry(position, 112.0)
				if q != null:
					zap = t; nodes = [Vector2(0, -29), q.position + Vector2(0, -q.radius) - position]
					FxDraw.flash(self, nodes[1], FxDraw.c("magic_gold", 3), 0.7, 0.3, 1.0)      # 0.92.0
					_hurt(q, 1.0, (q.position - position).normalized() * 40.0, false, "storm"); Sfx.play("crit", 0.45, 0.5)
		"stampede":
			var front := minf(178.0, 470.0 * t); var side := dir.orthogonal()
			for c in world.creatures:
				if not is_instance_valid(c) or c.state == Creature.S_DEAD or hit.has(c): continue
				var rel: Vector2 = c.position - position; var along := rel.dot(dir)
				if along > -6.0 and along < front + 10.0 and absf(rel.dot(side)) < 24.0 + c.radius:
					hit.append(c); _hurt(c, 1.0, dir * 210.0, true)
					if is_instance_valid(c): _aff(c, "stun", 0.8)
					_stop(0.05, 3.5)
			if fmod(t, 0.03) < dt and t < 0.42: bits.append([dir * front + side * randf_range(-22, 22) + Vector2(0, -2), -dir * 40.0 + Vector2(randf_range(-10, 10), randf_range(-30, -8)), 0.4, 0.4, Color("c8b890"), 2.0, 60.0])
	if t >= life and bits.is_empty(): queue_free()
	queue_redraw()

func _star_at(i: int) -> Vector2:
	var a := _rng(i * 3) * TAU; var r := (0.0 if i == 0 else 10.0 + _rng(i * 3 + 1) * 22.0); return Vector2(cos(a) * r, sin(a) * r * 0.6)

# ------------------------------------------------------------------ drawing (0.92.0)
func _draw() -> void:
	ci = get_canvas_item(); FxDraw.snap_origin(ci, self)
	if under != null and is_instance_valid(under):
		under.position = position; gi = under.get_canvas_item(); RenderingServer.canvas_item_clear(gi); FxDraw.snap_origin(gi, under)
	else: gi = ci
	match kind:
		"rush": _d_rush()
		"slam": _d_slam()
		"cry": _d_cry()
		"firebolt": _d_firebolt()
		"nova": _d_nova()
		"spark": _d_spark()
		"starfall": _d_starfall()
		"mend": _d_mend()
		"ward": _d_ward()
		"blinkout": _d_blinkout()
		"blinkin": _d_blinkin()
		"wardbreak": _d_wardbreak()
		"hook": _d_hook()
		"thorns": _d_thorns()
		"stepin": _d_stepin()
		"knives": _d_knives()
		"smoke": _d_smoke()
		"mark": _d_mark()
		"wolf": _d_wolf()
		"vines": _d_vines()
		"totem": _d_totem()
		"stampede": _d_stampede()
	for b in bits:                                                             # debris last, on top: each piece steps down its colour and shrinks to nothing
		var k: float = clampf(float(b[2]) / float(b[3]), 0.0, 1.0); var ch = FxDraw.fade(b[4]); var c: Color = ch[clampi(int((1.0 - k) * ch.size()), 0, ch.size() - 1)]
		var s := maxi(1, int(roundf(float(b[5]) * (0.5 + k)))) if k > 0.25 else 1
		FxDraw.px(gi if kind == "stampede" else ci, b[0], c, s)

func _ground() -> PackedColorArray: return FxDraw.ground_fade(world, global_position)

# ---- rush: the smear of the charge, a wedge of light behind you that the tail catches up with, speed lines beside it
func _d_rush() -> void:
	var k := t / life; var back: Vector2 = to - position
	if back.length() < 3.0: return
	var d := back.normalized(); var head := d * 6.0 + Vector2(0, -10)      # it ends at your back, not over you
	var tail := back * (0.55 * k) + Vector2(0, -10); var w := 10.0 * (1.0 - k)
	var ch = FxDraw.fade(Color.WHITE)
	if (tail - head).length() > 2.0:
		FxDraw.streak(ci, back + Vector2(0, -10) if k < 0.05 else tail, head, 1.0, maxf(1.0, w), ch[clampi(int(k * 3.0) + 1, 0, 3)])
		FxDraw.streak(ci, tail.lerp(head, 0.35), head, 1.0, maxf(1.0, w * 0.45), ch[clampi(int(k * 3.0), 0, 3)])
	for i in 4:                                                                # speed lines, thrown back along the path
		var off := Vector2(0, [-3.0, -7.0, -14.0, -18.0][i]); var f0 := 0.15 + _rng(i) * 0.4
		var s := back * minf(1.0, f0 + 0.6 * k); var e := back * minf(1.0, f0 + 0.18 + 0.6 * k)
		if k < 0.85: FxDraw.line(ci, s + off, e + off, ch[clampi(int(k * 4.0) + 1, 0, 3)])

# ---- slam: the leap gathers a shadow and a ring closing in; the blow lands in a flash, a shock ring runs out over the ground, it cracks, and dust and stones fly
func _d_slam() -> void:
	var g := _ground(); var R := radius
	if t < 0.22:
		var a := t / 0.22
		FxDraw.disc(gi, Vector2.ZERO, 6.0 + 10.0 * a, (6.0 + 10.0 * a) * 0.36, FxDraw.c("shadow", 0, 0.36))
		_ring(Vector2.ZERO, R, g[2], 1.0, 1.0)                                  # where it will land: the whole of it, as it hits
		_ring(Vector2.ZERO, R * (1.0 - 0.75 * _ease_in(a)), g[0], 1.0, 1.0)
		return
	var k := (t - 0.22) / (life - 0.22); var ch = FxDraw.fade(Color.WHITE)
	if t < 0.255:                                                              # the impact frame: a burst of light at your feet and a thick ring leaving it
		FxDraw.disc(gi, Vector2.ZERO, 14.0, 7.0, g[0]); FxDraw.disc(gi, Vector2.ZERO, 10.0, 5.0, ch[0])
		_shock(Vector2.ZERO, R * 0.4, 4, ch[0], ch[1])
	for i in 11:                                                               # cracks: they open fast, linger, and close back toward the middle
		var a := TAU * i / 11.0 + _rng(i) * 0.5; var ln := R * (0.45 + 0.5 * _rng(i + 20)) * _ease_out(k * 5.0) * (1.0 - _ease_in(maxf(0.0, k - 0.55) / 0.45))
		if ln < 2.0: continue
		var p0 := Vector2.ZERO
		for sgm in 4:
			var p1 := Vector2(cos(a), sin(a)) * ln * (sgm + 1) / 4.0 + Vector2(_rng(i * 7 + sgm) - 0.5, _rng(i * 5 + sgm) - 0.5) * 5.0
			_gline(p0, p1, FxDraw.c("dirt", 1) if sgm < 2 else FxDraw.c("dirt", 2), 2.0 if sgm == 0 else 1.0); p0 = p1
	var rr := R * _ease_out(k * 3.2)
	if k < 0.36:                                                               # the shock ring: a white edge as it leaves, then the ground's own dust, thinning as it runs out
		var th := maxi(1, int(roundf(4.0 * (1.0 - k / 0.36))))
		_shock(Vector2.ZERO, rr, th, ch[0] if k < 0.08 else g[0], g[1])
		if th >= 3: _ring(Vector2.ZERO, rr - th, g[2], 1.0, 1.0, 0.0, PI)
	elif k < 0.55: _dash_ring(Vector2.ZERO, rr, g[1] if k < 0.45 else g[2], maxi(10, int(R / 4.0)), 0.5 - (k - 0.36))
	var r2 := R * 0.72 * _ease_out(k * 2.2)
	if k < 0.45 and r2 > 3.0: _shock(Vector2.ZERO, r2, 1, g[1], g[2])


# ---- cry: a breath in, three waves of the shout, then the rage itself: a beating ember ring at your feet and sparks rising off it
func _d_cry() -> void:
	if t < 0.12:
		for i in 8:
			var a := TAU * i / 8.0; _px(Vector2(cos(a), sin(a) * 0.6) * 26.0 * (1.0 - t / 0.12) + Vector2(0, -14), _C("magic_gold", 3) if i % 2 == 0 else _C("fire", 4), 2)
		return
	if t < 0.7:
		var kk := (t - 0.12) / 0.58
		for w in 3:                                                            # three waves, one behind another: thick and bright as they leave, thin and dim as they die
			var e := kk * 1.6 - w * 0.16; var rr := 70.0 * _ease_out(e)
			if rr < 3.0 or e > 1.0: continue
			var th := maxi(1, int(roundf(3.0 - e * 3.0 - w * 0.5))); var c := _C("fire", clampi(4 - int(e * 3.0) - w, 1, 4))
			if e < 0.7: FxDraw.ring(ci, Vector2(0, -6), rr, rr * 0.6, th, c)
			else: for i in 12: var a := TAU * i / 12.0; FxDraw.ring(ci, Vector2(0, -6), rr, rr * 0.6, 1, c, a, a + 0.26)
		return
	var beat := 0.5 + 0.5 * sin(t * 7.0); var left := clampf(owner_p.rage_t / 0.6, 0.0, 1.0) if owner_p != null and is_instance_valid(owner_p) else 0.0
	if left <= 0.0: return
	if lamp != null: lamp.energy = 0.35 * left * (0.7 + 0.3 * beat)
	var r := 12.0 + roundf(beat * 1.5)
	_ring(Vector2(0, -1), r, _C("ember", 1), 2.0, 0.45); _ring(Vector2(0, -2), r, _C("fire", 3) if beat > 0.5 else _C("fire", 2), 1.0, 0.45)
	if left < 1.0 and int(t * 10.0) % 2 == 0: return                           # its last moments: it flickers out
	for i in 4:
		var ph := fposmod(t * 1.1 + i * 0.25, 1.0); var c := _C("fire", 4 - int(ph * 3.0))
		_px(Vector2(cos(i * 1.9 + t) * 11.0, -2.0 - 20.0 * ph), c, 2 if ph < 0.4 else 1)

# ---- firebolt: a ball of fire with tongues licking back from it and embers falling off; it bursts in a flash, a rolling cloud of flame and a scorch on the ground
func _d_firebolt() -> void:
	if not done.has("pop"):
		var fr := int(t * 16.0) % 4; var tex = FxSprites.fireball(vel.angle(), fr)
		FxDraw.disc(gi, Vector2(0, 0), 4.0, 1.5, FxDraw.c("shadow", 0, 0.36))        # its shadow on the ground beneath it
		draw_texture(tex, (Vector2(0, -10) - tex.get_size() * 0.5).round())
		return
	var k := t / 0.5; var c := Vector2(0, -8); var r: float = [18.0, 22.0, 26.0][rank - 1]
	if lamp != null: lamp.energy = 0.0
	var sc := clampf(1.0 - maxf(0.0, k - 0.6) / 0.4, 0.0, 1.0)                  # the scorch: dark, then gone
	if sc > 0.0: FxDraw.disc(gi, Vector2.ZERO, r * 0.55 * sc, r * 0.26 * sc, _C("ember", 0)); FxDraw.disc(gi, Vector2(-1, 0), r * 0.35 * sc, r * 0.16 * sc, _C("ash", 1))
	if t < 0.034:                                                              # the impact frame: two frames of white heat
		FxDraw.disc(ci, c, r * 0.55, r * 0.55, _C("fire", 4)); FxDraw.disc(ci, c, r * 0.38, r * 0.38, _C("fire", 5)); return
	var grow := _ease_out(k * 2.4); var cool := clampf(k / 0.62, 0.0, 1.0)
	for i in 7:                                                                # a rolling cloud of flame: puffs going out and up, cooling from yellow to red to grey smoke
		var a := TAU * i / 7.0 + _rng(i) * 0.6; var p := c + Vector2(cos(a), sin(a) * 0.8) * r * 0.55 * grow + Vector2(0, -8.0 * k)
		var pr := r * (0.4 - 0.36 * k) * (0.8 + 0.4 * _rng(i + 4))
		if pr < 0.8: continue
		var step := 4 - int(cool * 4.0)
		if step >= 1:
			if step >= 2 and pr > 2.0: FxDraw.disc(ci, p + Vector2(0, 1), pr, pr, _C("fire", step - 2))      # a darker underside gives each puff its shape
			FxDraw.disc(ci, p, pr, pr, _C("fire", step))
			if pr > 2.0: FxDraw.disc(ci, p + Vector2(-0.6, -0.8), pr * 0.6, pr * 0.6, _C("fire", mini(5, step + 1)))
		else:
			FxDraw.disc(ci, p, pr, pr, _C("neutral", 4)); if pr > 2.0: FxDraw.disc(ci, p + Vector2(-0.6, -0.8), pr * 0.55, pr * 0.55, _C("neutral", 5))
	if k < 0.22: var cr := r * 0.3 * (1.0 - k / 0.22) + 1.0; FxDraw.disc(ci, c, cr, cr, _C("fire", 5))
	if k < 0.5: _shock(Vector2(0, 1), r * grow, 1, _C("fire", 3) if k < 0.25 else _C("fire", 2), _C("fire", 1), 0.5)


# ---- nova: frost gathers in, a ring of cold bursts out and frosts the ground, ice shards spring up behind it, linger, and shatter
func _d_nova() -> void:
	if t < 0.1:
		for i in 10:
			var a := TAU * i / 10.0 + 0.3; _px(Vector2(cos(a), sin(a) * 0.6) * 22.0 * (1.0 - t / 0.1) + Vector2(0, -8), _C("foam", 2) if i % 2 == 0 else _C("ice", 4), 2)
		return
	var k := (t - 0.1) / (life - 0.1); var grow := _ease_out((t - 0.1) / 0.24); var r := radius * grow
	var fade := clampf(1.0 - maxf(0.0, k - 0.45) / 0.55, 0.0, 1.0)
	var wash := 0.18 if fade > 0.55 else (0.11 if fade > 0.3 else (0.05 if fade > 0.12 else 0.0))      # the frosted ground: pale and crisp-edged, under everyone, thawing in steps
	if wash > 0.0: FxDraw.disc(gi, Vector2.ZERO, r, r, FxDraw.c("ice", 4, wash))
	for i in 18 + rank * 4:                                                    # frost flowers where the ring has passed, melting away at the end
		var a := _rng(i + 200) * TAU; var d := radius * sqrt(_rng(i + 300)) * 0.92; var p := (Vector2(cos(a), sin(a)) * d).round()
		if d > r or fade < _rng(i + 400) * 0.9: continue
		var big: bool = fade > 0.45 and i % 2 == 0
		FxDraw.px(gi, p, _C("foam", 2) if big else _C("ice", 4))
		if big: for o in [Vector2(1, 0), Vector2(-1, 0), Vector2(0, 1), Vector2(0, -1)]: FxDraw.px(gi, p + o, _C("ice", 3))
	if t < 0.135: _shock(Vector2.ZERO, maxf(6.0, r * 0.6), 4, _C("foam", 2), _C("ice", 4))      # the burst
	if k < 0.42:                                                               # the ring itself: a white edge as it leaves, then pale ice, thinning
		var th := maxi(1, int(roundf(3.0 * (1.0 - k / 0.42))))
		_shock(Vector2.ZERO, r, th, _C("foam", 2) if k < 0.12 else _C("ice", 4), _C("ice", 3))
		if th >= 2: _ring(Vector2.ZERO, r - th, _C("ice", 2), 1.0, 1.0, 0.0, PI)
	elif fade > 0.0: _dash_ring(Vector2.ZERO, r, _C("ice", 3) if fade > 0.5 else _C("ice", 2), maxi(12, int(radius / 3.0)), 0.5 * fade + 0.15)
	var n := 14 + rank * 3
	for i in n:                                                                # the shards: thrown up along the ring as it passes, standing, then shattering
		var a := TAU * i / n + _rng(i) * 0.2; var base := (Vector2(cos(a), sin(a)) * r * (0.82 + 0.18 * _rng(i + 9))).round()
		var h := (9.0 + 9.0 * _rng(i + 30)) * grow * (fade / 0.35 if fade < 0.35 else 1.0)
		if h >= 2.0: _crystal(base, Vector2(cos(a) * 0.3, -1.0), h, 5.0)
		if fade < 0.35 and fade > 0.0 and i % 2 == 0: _px(base + Vector2(0, -h - (0.35 - fade) * 24.0), _C("foam", 2) if int(t * 20.0 + i) % 2 == 0 else _C("ice", 3), 1)


# ---- spark: a bolt from your hand to each enemy in turn, jagged anew every frame, white at its heart and blue round it, and a crack of light where it strikes
func _d_spark() -> void:
	var k := t / life
	if k < 0.62:
		var fr := int(t * 60.0) / 2; var hot := k < 0.3; var core := _C("foam", 2) if hot else _C("magic_blue", 4); var glow := _C("magic_blue", 2) if hot else _C("magic_blue", 1)
		for i in nodes.size() - 1:
			var pts := _jag(nodes[i], nodes[i + 1], 11.0, fr + i * 7)
			for s in pts.size() - 1: FxDraw.line(ci, pts[s], pts[s + 1], glow, 3 if hot else 1)
			for s in pts.size() - 1: FxDraw.line(ci, pts[s], pts[s + 1], core)
			if hot and pts.size() > 3:                                         # a fork off the bolt
				var m: Vector2 = pts[pts.size() / 2]; var fd: Vector2 = (nodes[i + 1] - nodes[i]).normalized().rotated(0.9 if fr % 2 == 0 else -0.9)
				FxDraw.line(ci, m, m + fd * 7.0, _C("magic_blue", 3)); FxDraw.line(ci, m + fd * 7.0, m + fd * 10.0 + fd.orthogonal() * 2.0, _C("magic_blue", 2))
	for i in range(1, nodes.size()):
		var fl := clampf(1.0 - k * 1.8, 0.0, 1.0)
		if fl <= 0.0: continue
		var p: Vector2 = nodes[i]
		if k < 0.12: FxDraw.disc(ci, p, 4.0, 4.0, _C("magic_gold", 4)); FxDraw.disc(ci, p, 2.0, 2.0, _C("foam", 2))      # the strike: a flash of white heat
		FxDraw.star(ci, p, int(roundf(6.0 * fl)), _C("magic_gold", 4) if fl > 0.5 else _C("magic_gold", 3), _C("foam", 2))
		_shock(p + Vector2(0, 8), 12.0 * _ease_out(k * 2.0), 1, _C("magic_blue", 3) if fl > 0.5 else _C("magic_blue", 2), _C("magic_blue", 1), 0.45)

func _jag(a: Vector2, b: Vector2, amp: float, sd: int) -> PackedVector2Array:
	## A jagged path from a to b, the same for one frame and new the next (that is what makes it crackle).
	var segs: int = maxi(3, int(a.distance_to(b) / 9.0)); var nrm := (b - a).orthogonal().normalized(); var out := PackedVector2Array([a])
	for s in range(1, segs):
		out.append(a.lerp(b, float(s) / segs) + nrm * (fposmod(sin(float(sd * 31 + s * 17 + seed_v % 97) * 12.9898) * 43758.5453, 1.0) - 0.5) * amp)
	out.append(b); return out

# ---- starfall: the ground where they will fall is marked; each star comes down as a burning streak and lands in a flash, a ring of fire and a scorched hollow
func _d_starfall() -> void:
	var n: int = [3, 4, 5][rank - 1]
	var tele := clampf(1.0 - maxf(0.0, t - 1.45) / 0.3, 0.0, 1.0)
	if tele > 0.0:                                                             # where they will land: a plain ring, and a second filling it as they come
		_ring(Vector2.ZERO, 34.0, _C("magic_gold", 2) if tele > 0.5 else _C("magic_gold", 1), 1.0, 1.0)
		var fill := 34.0 * clampf(t / 0.55, 0.0, 1.0)
		if fill > 2.0 and t < 0.55: _ring(Vector2.ZERO, fill, _C("magic_gold", 3), 1.0, 1.0)
	for i in n:
		var land := 0.55 + i * (0.9 / n); var at := _star_at(i); var fall := 0.22
		if t >= land - fall and t < land:                                      # the star on its way down: a long streak with a white head, its shadow growing under it
			var k := (t - (land - fall)) / fall; var from := at + Vector2(70.0, -150.0); var head := from.lerp(at, _ease_in(k)); var tail := from.lerp(at, _ease_in(maxf(0.0, k - 0.35)))
			FxDraw.disc(gi, at, 2.0 + 5.0 * k, (2.0 + 5.0 * k) * 0.4, FxDraw.c("shadow", 0, 0.36))
			FxDraw.streak(ci, tail, head, 1.0, 6.0, _C("fire", 2)); FxDraw.streak(ci, tail.lerp(head, 0.35), head, 1.0, 4.0, _C("fire", 3)); FxDraw.streak(ci, tail.lerp(head, 0.7), head, 1.0, 2.0, _C("fire", 4))
			FxDraw.disc(ci, head, 2.0, 2.0, _C("fire", 5))
		elif t >= land and t < land + 0.42:
			var k := (t - land) / 0.42
			FxDraw.disc(gi, at, 9.0 * (1.0 - k * 0.6), 4.0 * (1.0 - k * 0.6), _C("ember", 0)); FxDraw.disc(gi, at + Vector2(-1, -1), 5.0 * (1.0 - k * 0.6), 2.0 * (1.0 - k * 0.6), _C("ash", 1))
			if k < 0.08:                                                       # the landing: two frames of white heat, a burst, not a blob
				FxDraw.star(ci, at + Vector2(0, -4), 11, _C("fire", 4)); FxDraw.disc(ci, at + Vector2(0, -4), 6.0, 6.0, _C("fire", 4)); FxDraw.disc(ci, at + Vector2(0, -4), 4.0, 4.0, _C("fire", 5))
			elif k < 0.5:
				var fr := 1.0 - (k - 0.12) / 0.38; var pc := at + Vector2(0, -6.0 - 10.0 * k)
				FxDraw.disc(ci, pc, 9.0 * fr + 2.0, 9.0 * fr + 2.0, _C("fire", 2 + int(fr * 2.0))); FxDraw.disc(ci, pc + Vector2(-1, -1), 5.0 * fr + 1.0, 5.0 * fr + 1.0, _C("fire", 3 + int(fr * 2.0)))
			if k < 0.55:
				var th := maxi(1, int(roundf(3.0 * (1.0 - k * 2.0))))
				_ring(at, 26.0 * _ease_out(k * 1.8), _C("fire", 4) if k < 0.2 else _C("fire", 3), th, 1.0)

# ---- mend: a green ring opens at your feet and beats while it heals, and small crosses rise round you for as long as it lasts
func _d_mend() -> void:
	var k := t / life
	if t < 0.3: _ring(Vector2.ZERO, 18.0 * _ease_out(t / 0.3), _C("magic_green", 4) if t < 0.15 else _C("magic_green", 3), 2.0, 0.45)
	var live := clampf((life - t) / 0.4, 0.0, 1.0)
	if live <= 0.0: return
	if lamp != null: lamp.energy = 0.6 * live
	var r := 11.0 + roundf(sin(t * 6.0) * 1.5)
	_ring(Vector2.ZERO, r, _C("magic_green", 1), 2.0, 0.45); _ring(Vector2(0, -1), r, _C("magic_green", 3), 1.0, 0.45)
	for i in 5:                                                                # crosses rising, each fading down its green as it climbs
		var ph := fposmod(t * 0.8 + i * 0.2, 1.0); var c5 := (Vector2(cos(i * 2.4 + 0.6) * 10.0, -3.0 - 24.0 * ph)).round()
		if live < 1.0 and ph > live: continue
		var lit := _C("magic_green", 4 - int(ph * 2.5)); var dk := _C("magic_green", 0)
		FxDraw.rect(ci, c5.x - 2, c5.y - 1, 5, 3, dk); FxDraw.rect(ci, c5.x - 1, c5.y - 2, 3, 5, dk)
		FxDraw.rect(ci, c5.x - 1, c5.y, 3, 1, lit); FxDraw.rect(ci, c5.x, c5.y - 1, 1, 3, lit)

# ---- ward: a shell of light round you: a crisp rim lit from the top left, a pane of pale glass, a glint sliding round it
func _d_ward() -> void:
	var fade := clampf((life - t) / 0.6, 0.0, 1.0); var c := Vector2(0, -15)                  # the whole of you inside it, head to feet
	var pop := 0.6 + 0.4 * _ease_out(t / 0.14); var rx := roundf(14.0 * pop); var ry := roundf(19.0 * pop)
	if fade < 1.0 and int(t * 12.0) % 2 == 0: return                           # its last moments: it blinks out
	var flash: bool = owner_p != null and is_instance_valid(owner_p) and owner_p.ward_flash > 0.0
	FxDraw.disc(ci, c, rx, ry, FxDraw.c("ice", 4, 0.16))                       # the glass
	FxDraw.ring(ci, c, rx, ry, 1, _C("foam", 2) if flash else _C("magic_blue", 3))
	FxDraw.ring(ci, c, rx, ry, 1, _C("foam", 2) if flash else _C("magic_blue", 4), PI * 0.85, PI * 1.6)      # the rim catches the light at its top left
	FxDraw.ring(ci, c, rx, ry, 1, _C("magic_blue", 1), PI * 1.95, PI * 2.6)    # and is darker at its lower right
	var sh := fposmod(t * 0.9, 1.0) * TAU
	FxDraw.ring(ci, c, rx - 2.0, ry - 2.0, 1, _C("foam", 2), sh, sh + 0.55)   # a glint sliding round inside the rim
	if flash: FxDraw.ring(ci, c, rx + 1.0, ry + 1.0, 1, _C("foam", 1))

# ---- blink: you pinch to a sliver of violet light and are gone; where you land, a flash opens and a ring goes out
func _d_blinkout() -> void:
	var k := t / life; var w := maxi(1, int(roundf(10.0 * (1.0 - _ease_out(k * 1.5))))); var h := 26.0 + 10.0 * k
	FxDraw.rect(ci, -w / 2, -h, w, h, _C("magic_violet", 3) if k < 0.5 else _C("magic_violet", 2))
	if w >= 3: FxDraw.rect(ci, -(w - 2) / 2, -h + 2, w - 2, h - 2, _C("magic_violet", 4))
	if k < 0.4: FxDraw.rect(ci, 0, -h + 1, 1, h - 1, _C("foam", 2))
	_ring(Vector2.ZERO, 12.0 * (1.0 - k), _C("magic_violet", 3), 1.0, 0.45)

func _d_blinkin() -> void:
	var k := t / life; var w := int(roundf(2.0 + 40.0 * k)) if k <= 0.25 else maxi(1, int(roundf(12.0 * (1.0 - k))))
	if k < 0.5:
		FxDraw.rect(ci, -w / 2, -30, w, 30, _C("magic_violet", 3) if k < 0.3 else _C("magic_violet", 2))
		if w >= 3: FxDraw.rect(ci, -(w - 2) / 2, -28, w - 2, 28, _C("magic_violet", 4))
	var sq := 1.0 if radius >= 26.0 else 0.45                                  # at its strongest it strikes round you: the ring shows how far
	var th := maxi(1, int(roundf(3.0 * (1.0 - k * 2.0))))
	if k < 0.75: _ring(Vector2.ZERO, radius * _ease_out(k * 1.8), _C("magic_violet", 4) if k < 0.3 else _C("magic_violet", 3), th, sq)

func _d_wardbreak() -> void:
	var k := t / life
	if k < 0.5: FxDraw.ring(ci, Vector2(0, -15), 14.0 + 10.0 * k, 19.0 + 10.0 * k, 1, _C("foam", 2) if k < 0.2 else _C("ice", 3))

# ---- hook: a chain paid out behind a barbed head, link by link; on the way back it drags what it caught
func _d_hook() -> void:
	if owner_p == null or not is_instance_valid(owner_p): return
	var from: Vector2 = owner_p.position - position + Vector2(0, -10); var head := Vector2(0, -9); var L := from.distance_to(head)
	var n := maxi(1, int(L / 3.0)); var d := (head - from).normalized() if L > 0.5 else Vector2.RIGHT; var side := d.orthogonal()
	FxDraw.line(ci, from, head, _C("iron", 1))
	for i in n:                                                                # the links: a bright one along the chain, then one seen edge-on
		var p := from.lerp(head, (i + 0.5) / float(n))
		if i % 2 == 0: FxDraw.line(ci, p - d, p + d, _C("steel", 4))
		else: FxDraw.px(ci, p + side * 0.6, _C("steel", 3))
	var ang := dir.angle() if not done.has("back") else (head - from).angle()
	var tex = FxSprites.hook(ang); draw_texture(tex, (head - tex.get_size() * 0.5).round())

# ---- thorns: a ring of bramble round your feet, its thorns standing out and turning slowly; struck, they lengthen and flash
func _d_thorns() -> void:
	var fade := clampf((life - t) / 0.5, 0.0, 1.0) * clampf(t / 0.15, 0.0, 1.0); var lit: bool = owner_p != null and is_instance_valid(owner_p) and owner_p.thorn_flash > 0.0
	if fade <= 0.0: return
	_ring(Vector2(0, -2), 17.0, _C("leaf_dark", 1), 2.0, 0.5); _ring(Vector2(0, -3), 17.0, _C("leaf", 2), 1.0, 0.5, PI * 1.05, PI * 1.95)      # the bramble: dark, its far side catching the light
	for i in 12:                                                                # thorns standing out of it, turning slowly; struck, they lengthen and flash
		var a := TAU * i / 12.0 + t * 0.9; var base := (Vector2(cos(a), sin(a) * 0.5) * 17.0 + Vector2(0, -2)).round()
		var h := (9.0 if lit else 6.0) * fade
		_shard(base, Vector2(cos(a), sin(a) * 0.5 - 0.7).normalized(), h, 3.0, _C("leaf_dark", 2), _C("foam", 2) if lit else _C("leaf", 4))
		if h > 4.0: FxDraw.px(gi, base + Vector2(cos(a), sin(a) * 0.5 - 0.7).normalized() * (h - 1.0), _C("foam", 2) if lit else _C("leaf", 5))      # a pale tip

# ---- step: a dark sliver where you were, closing; a ring where you came out
func _d_stepin() -> void:
	var k := t / life
	if k < 0.5:
		var w := maxi(2, int(roundf(10.0 - 16.0 * k)))
		FxDraw.rect(ci, -w / 2, -28, w, 28, _C("magic_violet", 1)); if w >= 4: FxDraw.rect(ci, -(w - 2) / 2, -27, w - 2, 26, _C("magic_violet", 2))
	var th := maxi(1, int(roundf(3.0 * (1.0 - k * 2.0))))
	if k < 0.75: _ring(Vector2.ZERO, 16.0 * _ease_out(k * 1.8), _C("magic_violet", 3) if k < 0.3 else _C("magic_violet", 2), th, 0.45)

# ---- knives: each a blade you can see (dark edge, bright steel, a handle), trailing a thin poison-green wake
func _d_knives() -> void:
	for kn in nodes:
		if not kn[2]: continue
		var p: Vector2 = kn[0]; var d: Vector2 = kn[1]
		FxDraw.line(ci, p - d * 18.0, p - d * 10.0, _C("magic_green", 1)); FxDraw.line(ci, p - d * 10.0, p - d * 5.0, _C("magic_green", 3))
		var tex = FxSprites.knife(d.angle()); draw_texture(tex, (p - tex.get_size() * 0.5).round())

# ---- smoke: a bank of grey cloud that billows out from the throw, turns slowly as it hangs, and thins away puff by puff
func _d_smoke() -> void:
	var grow := _ease_out(t / 0.35); var fade := clampf((life - t) / 0.8, 0.0, 1.0)
	var body := PackedInt32Array(); var lit := PackedInt32Array(); var shade := PackedInt32Array()
	for i in 16:
		var a := _rng(i) * TAU; var rr := radius * (0.15 + 0.75 * _rng(i + 40)) * grow; var c := Vector2(cos(a + t * 0.25), sin(a + t * 0.25) * 0.6) * rr + Vector2(0, -6.0 - 5.0 * _rng(i + 7) * t)
		var sz := (8.0 + 8.0 * _rng(i + 80)) * (0.6 + 0.4 * grow) * (0.35 + 0.65 * fade)
		if fade < 1.0 and _rng(i + 90) > fade * 1.2: continue                   # it thins puff by puff
		var cx := int(roundf(c.x)); var cy := int(roundf(c.y))
		body.append_array(FxDraw.disc_spans(cx, cy, sz, sz * 0.85))
		shade.append_array(FxDraw.disc_spans(cx, cy + 2, sz, sz * 0.85))
		if sz > 3.0: lit.append_array(FxDraw.disc_spans(cx - 2, cy - 2, sz * 0.6, sz * 0.5))
	body = FxDraw.merge(body); lit = FxDraw.cut(FxDraw.merge(lit), FxDraw.cut(FxDraw.merge(shade), body)); shade = FxDraw.cut(FxDraw.merge(shade), body)
	var mid = FxDraw.cut(body, lit)                                         # three tones that never overlap: no darker seams where puffs cross
	FxDraw.fill(ci, shade, FxDraw.c("neutral", 1, 0.62)); FxDraw.fill(ci, mid, FxDraw.c("neutral", 3, 0.62)); FxDraw.fill(ci, lit, FxDraw.c("neutral", 4, 0.62))
	if t < 0.14: _ring(Vector2.ZERO, radius * (t / 0.14), _C("neutral", 6), 2.0, 1.0)      # the puff as the bomb breaks: it thins as it spreads

# ---- mark: a red marker over the hunted one, bobbing, and a ring of four turning dashes on the ground round it
func _d_mark() -> void:
	var fade := clampf((life - t) / 0.4, 0.0, 1.0); var pop := 1.0 + 0.6 * clampf(1.0 - (t - float(done.get("jump", 0.0))) / 0.2, 0.0, 1.0)
	if fade < 1.0 and int(t * 12.0) % 2 == 0: return
	var top := (Vector2(0, -radius * 2.0 - 16.0 + sin(t * 4.0) * 1.5)).round()
	var w := roundf(5.0 * pop); var h := roundf(6.0 * pop)
	FxDraw.poly(ci, PackedVector2Array([top + Vector2(-w - 1, -h - 1), top + Vector2(w + 2, -h - 1), top + Vector2(0.5, 3)]), _C("magic_red", 0))
	FxDraw.poly(ci, PackedVector2Array([top + Vector2(-w, -h), top + Vector2(w + 1, -h), top + Vector2(0.5, 1.5)]), _C("magic_red", 2))
	FxDraw.rect(ci, top.x - w + 1, top.y - h, 2 * w - 1, 1, _C("magic_red", 4))
	for i in 4:
		var a := TAU * i / 4.0 + t * 1.6; FxDraw.ring(gi, Vector2.ZERO, (radius + 7.0) * pop, (radius + 7.0) * pop * 0.5, 2, _C("magic_red", 2), a, a + 0.7)

# ---- wolf: the moss wolf's own frames, in spirit colours (its tones mapped onto one teal ramp), standing, running and thrown forward as it bites
func _d_wolf() -> void:
	var fade := clampf((life - t) / 0.4, 0.0, 1.0) * clampf(t / 0.2, 0.0, 1.0)
	if lamp != null: lamp.energy = 0.45 * fade
	FxDraw.disc(gi, Vector2(0, 0), 9.0, 3.0, FxDraw.c("magic_teal", 1, 0.45 * fade))      # the cool light it stands in
	_spirit(fade)
	if lunge > 0.0: FxDraw.ring(ci, Vector2(16.0 * face, -10.0), 7.0, 7.0, 2, _C("foam", 2), -1.0 if face > 0.0 else PI - 1.0, 1.0 if face > 0.0 else PI + 1.0)

var spirit: Node2D = null
func _spirit(fade: float) -> void:
	## The spirit itself is drawn on a node of its own, with the spirit colouring: what the effect draws round it keeps its own colours.
	if spirit == null:
		spirit = Node2D.new(); spirit.material = FxSprites.spirit_mat(); spirit.draw.connect(_draw_spirit); add_child(spirit)
	(spirit.material as ShaderMaterial).set_shader_parameter("fade", fade); spirit.queue_redraw()

func _draw_spirit() -> void:
	FxDraw.snap_origin(spirit.get_canvas_item(), spirit)
	if kind == "wolf":
		var run: bool = vel != Vector2.ZERO; var bob := roundf(sin(t * 22.0) * 1.0 if run else sin(t * 3.0) * 0.5); var jut := roundf(4.0 * (lunge / 0.16))
		var tex: Texture2D = DB.t("creatures/moss_wolf"); var f := (2 + int(t * 12.0) % 4) if run else int(t * 2.0) % 2
		var dst := Rect2(Vector2(-24.0 + jut * face, -45.0 + bob), Vector2(48, 48))
		if face < 0.0: dst = Rect2(dst.position + Vector2(48, 0), Vector2(-48, 48))
		spirit.draw_texture_rect_region(tex, dst, Rect2(f * 48, 0, 48, 48))
		return
	var front := minf(178.0, 470.0 * t); var side := dir.orthogonal(); var fx_ := 1.0 if dir.x >= 0.0 else -1.0
	for i in 3:                                                                # three of them abreast, the middle one a neck ahead
		var c := dir * (front - (0.0 if i == 1 else 14.0)) + side * (i - 1) * 17.0; var bob := roundf(sin(t * 30.0 + i * 2.0) * 1.5); var step := int(t * 16.0 + i) % 2
		var tex: Texture2D = DB.t("creatures/winter_elk"); var tall: bool = absf(dir.y) > absf(dir.x)
		var f := ((11 if dir.y > 0.0 else 13) + step) if tall else 2 + int(t * 16.0 + i) % 4
		var dst := Rect2(c.x - 32.0, c.y - 61.0 + bob, 64.0, 64.0)
		if not tall and fx_ < 0.0: dst = Rect2(c.x + 32.0, c.y - 61.0 + bob, -64.0, 64.0)
		spirit.draw_texture_rect_region(tex, Rect2(dst.position.round(), dst.size), Rect2(f * 64, 0, 64, 64))

# ---- vines: the ground it takes is marked, then vines climb out of it in lazy curls, darker at the foot, with leaves; they pulse as they bite, and sink back
func _d_vines() -> void:
	var grow := _ease_out((t - 0.3) / 0.25); var fade := clampf((life - t) / 0.5, 0.0, 1.0)
	if t < 0.3:
		_ring(Vector2.ZERO, radius, _C("magic_green", 2), 1.0, 1.0); _ring(Vector2.ZERO, radius * t / 0.3, _C("magic_green", 3), 1.0, 1.0); return
	if lamp != null: lamp.energy = 0.3 * fade
	FxDraw.disc(gi, Vector2.ZERO, radius, radius, FxDraw.c("leaf_dark", 1, 0.22 * fade))      # the ground it holds: a quiet green wash, crisp at its edge
	if fade > 0.3: _ring(Vector2.ZERO, radius, _C("leaf_dark", 3), 1.0, 1.0)
	else: _dash_ring(Vector2.ZERO, radius, _C("leaf_dark", 2), 14, 0.5)
	var pulse := fposmod(t - 0.3, 1.0) < 0.12                                  # each bite: a flash along the vines
	for i in 11 + rank * 2:                                                    # each vine: a stem that climbs in a lazy curl, thick and dark at the foot, thin at its tip, with leaves
		var a := _rng(i) * TAU; var rr := radius * (0.2 + 0.72 * _rng(i + 30)); var base := (Vector2(cos(a), sin(a)) * rr).round(); var h := (12.0 + 12.0 * _rng(i + 60)) * grow * fade; var lean := (_rng(i + 90) - 0.5) * 10.0
		if h < 2.0: continue
		var pts := PackedVector2Array([base])
		for sgm in 5:
			var kk := float(sgm + 1) / 5.0; pts.append(base + Vector2(lean * kk + sin(kk * 4.0 + t * 3.0 + i) * 2.0, -h * kk))
		FxDraw.rect(gi, base.x - 2, base.y, 5, 1, _C("leaf_dark", 0))           # where it breaks the ground
		for s in pts.size() - 1:
			var w := 3 if s == 0 else (2 if s < 3 else 1)
			if w >= 2: FxDraw.line(ci, pts[s] + Vector2(1, 0), pts[s + 1] + Vector2(1, 0), _C("leaf_dark", 1), w - 1)      # its shaded side
			FxDraw.line(ci, pts[s], pts[s + 1], _C("leaf", 4) if pulse else (_C("leaf", 3) if s > 0 else _C("leaf_dark", 3)), 1 if w < 3 else 2)
		var tip: Vector2 = pts[pts.size() - 1]
		if h > 6.0:                                                            # a curl of leaf at the tip and leaves partway up, on alternate sides
			var lc := _C("leaf", 5) if pulse else _C("leaf", 4); var sd := 1.0 if i % 2 == 0 else -1.0
			FxDraw.rect(ci, tip.x + (1 if sd > 0 else -2), tip.y - 1, 2, 2, lc); FxDraw.px(ci, tip + Vector2(3 * sd, -2), lc)
			var mp: Vector2 = pts[2]; FxDraw.rect(ci, mp.x - (3 if sd > 0 else -2), mp.y, 2, 2, _C("leaf", 3)); FxDraw.px(ci, mp + Vector2(-4 * sd, -1), _C("leaf", 4))
			if h > 14.0: var mp2: Vector2 = pts[4]; FxDraw.rect(ci, mp2.x + (1 if sd > 0 else -2), mp2.y, 2, 1, _C("leaf", 4))

# ---- totem: a carved post rises out of the ground with a storm stone on top; it pulses its reach and throws lightning at what comes near
func _d_totem() -> void:
	var fade := clampf((life - t) / 0.3, 0.0, 1.0); var rise := _ease_out(t / 0.25)
	var glow := 0.6 + 0.4 * sin(t * 6.0); var since := t - zap
	if lamp != null: lamp.energy = (0.35 + 0.25 * glow) * fade * rise + (0.6 if since >= 0.0 and since < 0.15 else 0.0)
	FxDraw.disc(gi, Vector2.ZERO, 7.0, 2.5, FxDraw.c("shadow", 0, 0.36 * fade))
	var tex := FxSprites.totem(1 if glow > 0.8 else 0)
	var h := int(roundf(tex.get_height() * rise * fade)); var y0 := -h
	if h > 0: draw_texture_rect_region(tex, Rect2(-tex.get_width() / 2, y0, tex.get_width(), h), Rect2(0, 0, tex.get_width(), h))      # it grows up out of the ground: its top first
	if rise < 1.0: for i in 5: FxDraw.px(gi, Vector2(-6 + i * 3, 1 - (i % 2)), _ground()[1], 2)
	if rise > 0.9 and fade > 0.5:
		var pr := 112.0 * fposmod(t, 1.0)                                     # its reach, pulsing out: a quiet broken ring
		if pr > 20.0: _dash_ring(Vector2.ZERO, pr, _C("magic_blue", 2) if fposmod(t, 1.0) < 0.6 else _C("magic_blue", 1), 24, 0.35)
	if since >= 0.0 and since < 0.2 and nodes.size() == 2:
		var pts := _jag(nodes[0], nodes[1], 10.0, int(t * 60.0))
		for s in pts.size() - 1: FxDraw.line(ci, pts[s], pts[s + 1], _C("magic_blue", 2), 3)
		for s in pts.size() - 1: FxDraw.line(ci, pts[s], pts[s + 1], _C("foam", 2))
		FxDraw.star(ci, nodes[1], int(roundf(5.0 * (1.0 - since / 0.2))), _C("magic_gold", 4), _C("foam", 2))

# ---- stampede: three spirit elk abreast, the middle one a neck ahead, dust thrown up behind them and their hoofprints left on the ground
func _d_stampede() -> void:
	var front := minf(178.0, 470.0 * t); var side := dir.orthogonal(); var fade := clampf((life - t) / 0.3, 0.0, 1.0)
	var g := _ground()
	if lamp != null: lamp.position = dir * front + Vector2(0, -20); lamp.energy = 0.6 * fade      # the spirits light the ground they run over
	for i in 3:
		for s in 6:                                                            # hoofprints behind each, gone from the far end first
			var along := front - (0.0 if i == 1 else 14.0) - 12.0 - s * 14.0
			if along < 4.0 or fade * 6.0 < s: continue
			var hp := dir * along + side * ((i - 1) * 17.0 + (2.0 if s % 2 == 0 else -2.0))
			FxDraw.rect(gi, hp.x - 1, hp.y, 3, 1, g[2])
	_spirit(fade)


func _shock(c: Vector2, r: float, th: int, lit: Color, dim: Color, squash := 1.0) -> void:
	## A ring running out over the ground, seen from above and in front: its near half (the lower one) is the thicker and the
	## brighter, its far half a pixel thinner and a step dimmer, so it lies on the ground instead of standing up like a hoop.
	if r < 1.0: return
	var ry := r * squash
	FxDraw.ring(gi, c, r, ry, maxi(1, th - 1), dim, PI, TAU)
	FxDraw.ring(gi, c, r, ry, th, lit, 0.0, PI)


func _crystal(c: Vector2, d: Vector2, length: float, width: float) -> void:
	## A spike of ice standing up out of the ground: outlined in its own darkest blue, a lit face and a shaded face, a white tip.
	var dd := d.normalized(); var n := dd.orthogonal() * width * 0.5; var tip := c + dd * length
	FxDraw.poly(gi, PackedVector2Array([c - n * 1.6 + Vector2(0, 1), tip + dd * 1.2, c + n * 1.6 + Vector2(0, 1)]), _C("ice", 0))
	_shard(c, d, length, width, _C("ice", 2), _C("ice", 4))
	FxDraw.px(gi, tip, _C("foam", 2))
