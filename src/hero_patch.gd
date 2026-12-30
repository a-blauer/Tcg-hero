class_name HeroPatch
extends Node2D
## 1.13.0: what a hero's weapon leaves in the world, drops out of the sky or sets loose there: a cloud, a patch of mud or ice, a toadstool that bursts, a
## trap, something heavy falling on a spot, a wandering twister, a small sun, a prism that shoots, and what circles or covers you (a bubble, a mirror).
## The one that belongs to this game's hero does the harm; the others here are shown the same (Net.show "hpatch"), and theirs does nothing.
##   d   r how wide, life, every (seconds between its bites), coef (how hard, in blows of the weapon), wait (seconds before it lands or wakes), what and
##       much (what else it does: ArmsMore.also), vel, ramp, look (its picture: sh_<look>), shove, flames, sense (how near sets it off), who it follows (fol)
const KINDS := ["cloud", "mud", "ice", "shroom", "snare", "fall", "erupt", "cap", "twister", "sun", "prism", "bubble", "mirror"]
const SAFE := {"r": [4.0, 90.0], "life": [0.05, 14.0], "every": [0.05, 5.0], "wait": [0.0, 4.0], "coef": [0.0, 0.0], "sense": [0.0, 40.0], "fuse": [0.0, 4.0], "arm": [0.0, 1.0], "flames": [0.0, 7.0], "area": [0.0, 80.0]}
const GROUND := ["mud", "ice"]
var world
var kind := ""
var d := {}
var who = null                      # a Player or a RemotePlayer
var foe = null                      # an enemy it is stuck to (only in the game it was made in: the others are told where it goes off)
var mine := true
var t := 0.0
var wait := 0.0
var life := 1.0
var tick := 0.0
var done := false
var lamp: LightSpot = null
var seed_ := 0.0
var had := []

static func make(w, who_, kind_: String, at: Vector2, d_: Dictionary, mine_ := true) -> HeroPatch:
	if not KINDS.has(kind_): return null
	var s := HeroPatch.new(); s.world = w; s.who = who_; s.kind = kind_; s.position = at; s.d = d_; s.mine = mine_; s.wait = float(d_.get("wait", 0.0)); s.life = float(d_.get("life", 1.0)); s.seed_ = fposmod(at.x * 0.37 + at.y * 0.61, 6.28)
	if d_.has("on"): s.foe = Net.cre.get(String(d_.on))
	(w.floor_fx if GROUND.has(kind_) else w.ents).add_child(s)
	if mine_: var o := d_.duplicate(); o.erase("coef"); Net.show("hpatch", at, [kind_, o])
	return s
static func safe(d_: Dictionary) -> Dictionary:
	var out := {}
	for k in SAFE: if d_.has(k) and typeof(d_[k]) in [TYPE_FLOAT, TYPE_INT] and is_finite(float(d_[k])): out[k] = clampf(float(d_[k]), float(SAFE[k][0]), float(SAFE[k][1]))
	for k in ["ramp", "look"]: if typeof(d_.get(k)) == TYPE_STRING and String(d_[k]).length() < 24 and String(d_[k]).is_valid_filename(): out[k] = String(d_[k])
	if out.has("ramp") and not FxDraw.known(String(out.ramp)): out.erase("ramp")
	if out.has("look") and not (String(out.look) in ["spike", "bubble"]) and not ResourceLoader.exists("res://assets/actors/sh_%s.png" % String(out.look)): out.erase("look")
	if typeof(d_.get("on")) == TYPE_STRING and String(d_.on).length() < 40: out["on"] = String(d_.on)
	if typeof(d_.get("vel")) == TYPE_VECTOR2 and (d_.vel as Vector2).is_finite(): out["vel"] = (d_.vel as Vector2).limit_length(120.0)
	return out
static func pic(nm: String) -> Texture2D: return DB.t("actors/sh_" + nm)

func ramp() -> String: return String(d.get("ramp", {"cloud": "magic_green", "mud": "mud", "ice": "ice", "sun": "fire", "twister": "foam", "prism": "crystal_pink", "bubble": "water", "mirror": "crystal_blue", "shroom": "magic_pink", "cap": "magic_violet"}.get(kind, "magic_gold")))
func r() -> float: return float(d.get("r", 24.0))
func more() -> ArmsMore: return world.player.arms.more
func foes(at: Vector2, rr: float) -> Array: return HurtShape.within(world, at, rr, kind in ["cloud", "twister", "sun", "prism", "fall", "erupt", "cap", "shroom"])      # (mud, ice and a trap are on the ground: only what stands on them)

func _ready() -> void:
	if kind in ["sun", "prism", "mirror", "bubble"]: lamp = FxDraw.glow(self, Vector2(0, -12), FxDraw.c(ramp(), 3), 1.1 if kind == "sun" else 0.7, 0.8)
	if kind == "prism": Sfx.src = global_position; Sfx.play("glint", 0.6); Sfx.src = Vector2.INF
func _physics_process(dt: float) -> void:
	if world == null or world.freeze > 0.0 or (world.hud != null and world.hud.window_open() and not Net.on): return
	var was_src := Sfx.src; Sfx.src = global_position; t += dt; queue_redraw(); _tick(dt); Sfx.src = was_src
func _tick(dt: float) -> void:
	if done:
		if t > (0.7 if kind == "cap" else 0.35): queue_free()
		return
	match kind:
		"bubble", "mirror":
			if not is_instance_valid(who) or who.dead: queue_free(); return
			position = who.position
			if kind == "mirror" and mine: _reflect()
			if t >= life: _pop()
			return
		"fall", "erupt", "cap":
			if is_instance_valid(foe) and foe.state != Creature.S_DEAD: position = foe.position
			if t >= wait: _land()
			return
		"shroom", "snare":
			var arm := float(d.get("arm", 0.45))
			if t < arm: return
			if float(d.get("fuse", 0.0)) > 0.0:
				if t >= arm + float(d.fuse): _land()
				return
			if mine and not foes(position, float(d.get("sense", 12.0))).is_empty(): _land(); return
			if not mine and not foes(position, float(d.get("sense", 12.0)) - 3.0).is_empty(): _land(); return
			if t >= life: _fade()
			return
	if d.has("vel"):
		var nx := position + (d.vel as Vector2) * dt
		if world.blocked(nx, true): d["vel"] = -(d.vel as Vector2).rotated(0.7)
		else: position = nx
	if kind == "twister":                                               # it wanders, and leans toward whoever is near
		var v: Vector2 = d.vel; var close := foes(position, 90.0); d["vel"] = v.rotated(sin(t * 3.0 + seed_) * dt * 1.6)
		if not close.is_empty():
			close.sort_custom(func(m, n): return m.position.distance_to(position) < n.position.distance_to(position)); var to0: Vector2 = close[0].position - position
			d["vel"] = (d.vel as Vector2).lerp(to0.normalized() * 60.0, 1.0 - exp(-dt * 3.0)) if to0.length() > 8.0 else (d.vel as Vector2) * exp(-dt * 4.0)
	if t >= life: _fade(); return
	tick -= dt
	if tick > 0.0: return
	tick = float(d.get("every", 0.5))
	if kind == "prism": _shine(); return
	if kind == "twister": Sfx.play("swing2", 0.18)
	if not mine: return
	Net.air_on(Net.HERO)
	for c in foes(position, r()):
		var to: Vector2 = c.position - position
		more().graze(c, float(d.get("coef", 0.1)), to.normalized(), float(d.get("shove", 0.0)), d)
		if kind == "twister" and is_instance_valid(c): var near: Vector2 = position + to.normalized().rotated(1.1) * 9.0; c.afflict("pull", near.x, near.y)
	Net.air_off()
func _fade() -> void: done = true; t = 0.0; if lamp != null: lamp.queue_free(); lamp = null

func _land() -> void:
	## It comes down, or goes off: everything in reach is struck once.
	var at := position; var up := at + Vector2(0, -6); var rr := r(); var rp := ramp(); var look := String(d.get("look", "")); Net.hushed += 1
	match kind:
		"snare": Sfx.play("clack", 0.9); Sfx.play("thud", 0.5); world.puff(up, 6, FxDraw.c("salt", 4), 14.0, 0.3)
		"shroom": FxSheet.play(world.fx_root, "burst", up, rp, {"world": world, "thin": 0.8, "fps": 38.0}); FxSheet.wave(world.floor_fx, at, rr, rp); world.puff(up, 9, FxDraw.c(rp, 3), 24.0, 0.6); Sfx.play("plop", 0.8)
		"cap": FxSheet.wave(world.floor_fx, at, rr, rp); world.puff(up, 12, FxDraw.c(rp, 3), 26.0, 0.6); Sfx.play("plop", 1.0); Sfx.play("thud", 0.8); _shake(4.0)
		_:
			match look:
				"icicle": FxSheet.play(world.fx_root, "burst", up, "ice", {"world": world}); FxSheet.play(world.floor_fx, "frost_24", at, "ice"); Sfx.play("clack", 0.55)
				"meteor": FxSheet.play(world.fx_root, "boom_s", up, "fire", {"world": world}); FxSheet.wave(world.floor_fx, at, rr, "fire"); Sfx.play("boom", 0.6); _shake(2.5)
				"arrow", "arrow_yew": world.puff(at + Vector2(0, -3), 2, FxDraw.c("straw", 3), 8.0, 0.2); Sfx.play("clack", 0.25)
				"obelisk": FxSheet.play(world.fx_root, "boom_smoke", up, "sandstone"); FxSheet.play(world.fx_root, "rubble", at, "sandstone", {"world": world}); FxSheet.wave(world.floor_fx, at, rr, FxDraw.ground_ramp(world, at)); Sfx.play("thud", 1.0); Sfx.play("boom", 0.8); _shake(7.0)
				"rock": FxSheet.play(world.fx_root, "rubble", at, FxDraw.ground_ramp(world, at), {"world": world}); FxSheet.wave(world.floor_fx, at, rr, FxDraw.ground_ramp(world, at)); Sfx.play("thud", 0.7); _shake(2.5)
				"spike": FxSheet.play(world.fx_root, "spike_%d" % (int(seed_ * 10.0) % 4), at, rp, {"world": world}); Sfx.play("clack", 0.6); _shake(1.5)
				_: FxSheet.play(world.fx_root, "burst_big" if rr > 34.0 else "burst", up, rp, {"world": world, "thin": 0.75, "fps": 36.0}); FxSheet.wave(world.floor_fx, at, rr, rp); Sfx.play("burst", 0.7); if rr > 40.0: FxSheet.play(world.fx_root, "boom", up, rp, {"world": world}); Sfx.play("boom", 0.8); _shake(5.0)
	Net.hushed -= 1
	if mine:
		var a: ArmsMore = more(); Net.air_on(Net.HERO)
		var got := foes(at, rr)
		if kind == "snare": got = got.slice(0, 2)
		for c in got:
			if had.has(c): continue
			var to: Vector2 = c.position - at; a.hit(c, float(d.get("coef", 1.0)), to.normalized() if to.length() > 3.0 else Vector2.UP, d.merged({"heavy": bool(d.get("heavy", false)), "part": 0.5}))
		if int(d.get("flames", 0)) > 0:
			var n := int(d.flames)
			for i in n: UnderThing.drop(world, "flame", at + (Vector2.ZERO if i == 0 else Vector2(cos(i * TAU / maxf(1.0, n - 1)), sin(i * TAU / maxf(1.0, n - 1)) * 0.7) * rr * 0.6), G.weapon_damage() * float(d.get("flame", 0.1)), {"friend": true, "long": 2.4})
		if String(d.get("leave", "")) != "": a.leave(String(d.leave), at)
		Net.air_off()
	_fade()
func _shake(k: float) -> void: world.shake = maxf(world.shake, k * (1.0 if mine else clampf(1.0 - world.player.position.distance_to(position) / 260.0, 0.0, 1.0)))
func _shine() -> void:
	## The prism finds someone in reach and sends a ray through them.
	var near := foes(position, r()); near.sort_custom(func(a, b): return a.position.distance_to(position) < b.position.distance_to(position))
	if near.is_empty(): tick = 0.15; return
	var from := position + Vector2(0, -16); var c = near[0]; var to: Vector2 = c.mid() - from; HeroBeam.fire(world, from, to.normalized(), to.length() + 14.0, ["crystal_pink", "crystal_blue", "magic_gold"][int(t * 3.0) % 3]); Sfx.play("glint", 0.45)
	if mine: Net.air_on(Net.HERO); more().graze(c, float(d.get("coef", 0.5)), to.normalized(), 60.0, d); Net.air_off()
func _reflect() -> void:
	## Every enemy shot that comes near turns round, and is yours.
	for n in world.ents.get_children():
		if not (n is Projectile) or n.friendly or n.dying >= 0.0 or n.position.distance_to(position) > r() + 6.0: continue
		var v: Vector2 = -n.vel; n._pop(true); Net.air_on(Net.HERO); Sfx.play("glint", 0.7); HeroShot.make(world, who, "bolt", n.position, v.normalized() * 320.0, {"coef": float(d.get("coef", 0.8)), "life": 0.8, "ramp": "crystal_blue", "turn": 3.0}); Net.air_off(); had.append(1)
func took_it() -> void:
	## The bubble takes a blow for you, and pops: whoever is close is thrown back.
	Net.air_on(Net.HERO); more().ring(position, 44.0, float(d.get("coef", 0.8)), {"shove": 240.0, "part": 0.5}); FxSheet.both(world, "wave_44", position, "water", {"world": world}); Sfx.play("plop", 1.0); Net.air_off(); _pop()
func _pop() -> void:
	world.puff(position + Vector2(0, -12), 8, FxDraw.c(ramp(), 4), 20.0, 0.3)
	if mine and more().cover == self: more().cover = null
	_fade()

# ------------------------------------------------------------------ how it looks
func _pic(nm: String, at: Vector2, flip := false) -> void:
	var q := pic(nm); var p0 := (at - Vector2(q.get_width() * 0.5, q.get_height())).round()
	if flip: draw_texture_rect(q, Rect2(p0 + Vector2(q.get_width(), 0), Vector2(-q.get_width(), q.get_height())), false)
	else: draw_texture(q, p0)
func _draw() -> void:
	var ci := get_canvas_item(); FxDraw.snap_origin(ci, self); var rr := r(); var out := clampf(1.0 - t / 0.35, 0.0, 1.0) if done else 1.0; var rp := FxDraw.ramp(ramp()); var n := rp.size()
	match kind:
		"cloud":
			var k := minf(clampf(t * 4.0, 0.0, 1.0), clampf((life - t) * 2.0, 0.0, 1.0)) if not done else 0.0
			if k <= 0.0: return
			for q in [[1, 0.30], [2, 0.34], [3, 0.30]]:
				for i in 9:
					var a := i * 2.4 + seed_; var m := rr * (0.18 + 0.72 * fposmod(i * 0.381, 1.0)); var at := Vector2(cos(a) * m + sin(t * 1.3 + i) * 2.5, sin(a) * m * 0.62 - 6.0 + cos(t * 1.7 + i * 1.3) * 2.0)
					var s := (rr * 0.36 - (int(q[0]) - 1) * 2.6) * k * (0.9 + 0.12 * sin(t * 2.0 + i)); if s > 1.5: FxDraw.disc(ci, at + Vector2(-(int(q[0]) - 1), -(int(q[0]) - 1)), s, s * 0.82, FxDraw.c(ramp(), mini(int(q[0]), n - 1), float(q[1]) * k))
		"mud", "ice":
			var k2 := clampf(t * 6.0, 0.0, 1.0) * out; if k2 <= 0.0: return
			var sq := 0.66; FxDraw.disc(ci, Vector2(0, 1), rr * k2, rr * sq * k2, FxDraw.c(ramp(), 1 if kind == "mud" else 0, 0.9 * out)); FxDraw.disc(ci, Vector2.ZERO, rr * k2 - 1.5, (rr * sq) * k2 - 1.5, FxDraw.c(ramp(), 3 if kind == "mud" else 2, 0.9 * out))
			for i in 6:
				var a2 := i * 2.4 + seed_; var at2 := Vector2(cos(a2) * rr * 0.55 * k2, sin(a2) * rr * 0.55 * sq * k2)
				if kind == "mud":
					var b := fposmod(t * 0.9 + i * 0.37, 1.0); FxDraw.ring(ci, at2, 1.5 + b * 3.0, 1.0 + b * 1.8, 1, FxDraw.c(ramp(), 5, (1.0 - b) * out))
					if b < 0.2: FxDraw.px(ci, at2, FxDraw.c(ramp(), 5, out), 2)
				else: FxDraw.line(ci, at2 - Vector2(5, 1).rotated(i * 0.7), at2 + Vector2(5, 1).rotated(i * 0.7), FxDraw.c("ice", 1, 0.8 * out), 1)
		"shroom":
			if done: return
			var g := clampf(t / (0.35 if not d.has("arm") else 0.08), 0.0, 1.0); var nm := String(d.get("look", "shroom_pink")); var q2 := pic(nm); var w2 := float(q2.get_width()); var h2 := float(q2.get_height()) * g; var sway := sin(t * 5.0 + seed_) * (1.0 if t > 0.45 else 0.0)
			draw_texture_rect(q2, Rect2(Vector2(-w2 * 0.5 + (0.0 if absf(sway) < 0.7 else signf(sway)), -h2 + 2.0).round(), Vector2(w2, roundf(h2))), false)
			if t > 0.45 and int(t * 5.0) % 4 == 0: FxDraw.px(ci, Vector2(-3 + int(seed_ * 10) % 6, -h2 - 1.0), rp[n - 1], 1)
		"snare": var hg := pic("shoe" if d.get("look", "") == "shoe" else ("jaws_shut" if done else "jaws_open")); draw_texture(hg, Vector2(-hg.get_width() * 0.5, -hg.get_height() * 0.6).round(), Color(1, 1, 1, out))
		"fall", "erupt", "cap":
			if done:
				if kind == "cap": var up := 1.0 + 0.25 * sin(clampf(t / 0.18, 0.0, 1.0) * PI); var q3 := pic("cap"); draw_texture_rect(q3, Rect2(Vector2(-q3.get_width() * 0.5, -q3.get_height() * up + 4.0).round(), Vector2(q3.get_width(), roundf(q3.get_height() * up))), false, Color(1, 1, 1, clampf((0.7 - t) * 5.0, 0.0, 1.0)))
				elif String(d.get("look", "")) in ["obelisk", "rock", "arrow", "arrow_yew"]: _stuck(clampf((0.35 - t) * 6.0, 0.0, 1.0))
				return
			var k3 := clampf(t / maxf(0.05, wait), 0.0, 1.0); var sm := rr <= 20.0
			if float(d.get("area", 0.0)) > 0.0: FxDraw.ring(ci, Vector2.ZERO, float(d.area), float(d.area) * 0.7, 1, FxDraw.c(ramp(), n - 2, 0.7)); FxDraw.disc(ci, Vector2.ZERO, float(d.area), float(d.area) * 0.7, FxDraw.c(ramp(), 1, 0.14))
			if not (String(d.get("look", "")) in ["spike", "arrow_yew", "icicle", "rock"]) and not (kind == "erupt" and foe != null): FxDraw.ring(ci, Vector2.ZERO, rr, rr * 0.66, 1, FxDraw.c(ramp(), n - 2, 0.35 + 0.35 * k3)); FxDraw.disc(ci, Vector2.ZERO, rr * k3, rr * 0.66 * k3, FxDraw.c(ramp(), 1, 0.22))
			if kind == "fall":
				var nm3 := String(d.get("look", "meteor")); var drop := (1.0 - k3 * k3) * 150.0; var sl := 0.35 if nm3 in ["meteor"] else 0.0; var at3 := Vector2(-drop * sl, -drop)
				FxDraw.disc(ci, Vector2.ZERO, (4.0 if sm else 10.0) * (0.4 + 0.6 * k3), (2.0 if sm else 5.0) * (0.4 + 0.6 * k3), Color(0.05, 0.03, 0.08, 0.35))
				if nm3.begins_with("arrow"): var tx := FxSprites.turned("actors/sh_" + nm3, PI * 0.5); draw_texture(tx, (at3 - Vector2(tx.get_width() * 0.5, tx.get_height())).round())
				else:
					if nm3 == "meteor": for i in 4: FxDraw.disc(ci, at3 + Vector2(-(5.0 + i * 5.0) * 0.35, -8.0 - i * 6.0), 5.0 - i, 5.0 - i, FxDraw.c("fire", 3 - mini(i, 2), 0.8 - i * 0.15))
					_pic(nm3, at3 + Vector2(0, 2))
			elif d.get("look", "") == "bubble":                         # closed round someone, lifting a little, ready to burst
				var sz := 15.0 + 2.0 * k3 + sin(t * 9.0) * 0.8; var cb := Vector2(0, -11 - 2.0 * sin(t * 4.0)); FxDraw.disc(ci, cb, sz, sz, FxDraw.c("water", 6, 0.28)); FxDraw.ring(ci, cb, sz + 1.0, sz + 1.0, 1, FxDraw.c("water", 1, 0.8)); FxDraw.ring(ci, cb, sz, sz, 1, FxDraw.c("water", 7)); FxDraw.ring(ci, cb, sz - 3.0, sz - 3.0, 2, FxDraw.c("foam", 2), -2.6, -1.7); FxDraw.ring(ci, cb, sz - 2.0, sz - 2.0, 1, FxDraw.c("crystal_pink", 4), 0.3, 1.2)
			elif foe != null: var b3 := absf(sin(t * (10.0 + 14.0 * k3))); FxDraw.disc(ci, Vector2(0, -10), 2.0 + 3.0 * b3, 2.0 + 3.0 * b3, FxDraw.c(ramp(), n - 1, 0.8))
			elif int(t * 26.0) % 2 == 0: FxDraw.px(ci, Vector2(cos(t * 31.0 + seed_) * rr * 0.5, sin(t * 23.0) * rr * 0.3 - 6.0 * k3), rp[n - 1], 2)
		"twister":
			var k4 := minf(clampf(t * 4.0, 0.0, 1.0), clampf((life - t) * 3.0, 0.0, 1.0)) if not done else 0.0; if k4 <= 0.0: return
			for i in 9:
				var y := -float(i) * 4.4; var w4 := (4.0 + i * 2.5) * k4; var sw := sin(t * 5.0 - i * 0.5) * (1.0 + i * 0.35); var a4 := t * 11.0 - i * 0.7
				FxDraw.ring(ci, Vector2(sw, y), w4, w4 * 0.36, 2, FxDraw.c("neutral", 3 if i % 2 == 0 else 2, 0.55 * k4)); FxDraw.ring(ci, Vector2(sw, y), w4, w4 * 0.36, 2, FxDraw.c(ramp(), n - 1, 0.95 * k4), a4, a4 + 1.7); FxDraw.ring(ci, Vector2(sw, y), w4, w4 * 0.36, 1, FxDraw.c(ramp(), n - 1, 0.8 * k4), a4 + PI, a4 + PI + 1.0)
			for i in 4: var a5 := t * 7.0 + i * TAU / 4.0; FxDraw.px(ci, Vector2(cos(a5) * 15.0, sin(a5) * 6.0 - 2.0 - i * 7.0), FxDraw.c("straw", 3, k4), 2)
		"sun":
			var k5 := minf(clampf(t * 4.0, 0.0, 1.0), clampf((life - t) * 4.0, 0.0, 1.0)) if not done else out * 0.6; if k5 <= 0.0: return
			var c5 := Vector2(0, -14 + sin(t * 3.0) * 1.5); var s5 := (10.0 + sin(t * 9.0) * 0.8) * k5
			FxDraw.ring(ci, Vector2.ZERO, rr, rr * 0.66, 1, FxDraw.c("fire", 4, 0.35 * k5)); FxDraw.burst_star(ci, c5, s5 + 7.0 + sin(t * 13.0) * 1.5, 8, t * 0.9, FxDraw.c("fire", 3, 0.9 * k5), 2); FxDraw.burst_star(ci, c5, s5 + 4.0, 8, -t * 0.9 + 0.4, FxDraw.c("magic_gold", 2, 0.9 * k5), 2)
			FxDraw.disc(ci, c5, s5 + 1.0, s5 + 1.0, FxDraw.c("fire", 2)); FxDraw.disc(ci, c5, s5, s5, FxDraw.c("fire", 4)); FxDraw.disc(ci, c5, s5 * 0.78, s5 * 0.78, FxDraw.c("magic_gold", 2)); FxDraw.disc(ci, c5 + Vector2(-1, -1.5), s5 * 0.45, s5 * 0.45, FxDraw.c("magic_gold", 4))
		"prism":
			if t > life - 0.8 and int(t * 12.0) % 2 == 0: return
			if done: return
			var y6 := roundf(sin(t * 2.6) * 1.5) - 7.0; FxDraw.disc(ci, Vector2.ZERO, 6, 3, Color(0.05, 0.03, 0.08, 0.35)); _pic("prism", Vector2(0, y6)); var g6 := clampf(tick / maxf(0.1, float(d.get("every", 0.7))), 0.0, 1.0)
			FxDraw.ring(ci, Vector2(0, y6 - 9.0), 9.0 + 4.0 * g6, 11.0 + 4.0 * g6, 1, FxDraw.c("crystal_blue", 4, 0.8 * (1.0 - g6)))
		"bubble":
			var s7 := 17.0 + sin(t * 6.0) * 0.8 if not done else 17.0 + t * 20.0; var c7 := Vector2(0, -12); var f7 := out if done else (0.5 if t > life - 0.6 and int(t * 14.0) % 2 == 0 else 1.0)
			FxDraw.disc(ci, c7, s7, s7, FxDraw.c("water", 6, 0.16 * f7)); FxDraw.ring(ci, c7, s7, s7, 1, FxDraw.c("water", 7, 0.9 * f7)); FxDraw.ring(ci, c7, s7 - 2.0, s7 - 2.0, 2, FxDraw.c("foam", 2, 0.9 * f7), -2.5, -1.7); FxDraw.ring(ci, c7, s7 - 2.0, s7 - 2.0, 1, FxDraw.c("crystal_pink", 4, 0.7 * f7), 0.4, 1.1)
		"mirror":
			var a8: float = (who.aim as Vector2).angle() if is_instance_valid(who) else 0.0; var c8 := Vector2(0, -11); var f8 := out
			for i in 6:
				var b8 := t * 3.4 + i * TAU / 6.0; var at8 := c8 + Vector2(cos(b8) * 19.0, sin(b8) * 13.0); var v8 := Vector2(0, 5); FxDraw.poly(ci, PackedVector2Array([at8 - v8, at8 + Vector2(3.4, 0), at8 + v8, at8 - Vector2(3.4, 0)]), FxDraw.c("ink", 1, 0.7 * f8)); FxDraw.poly(ci, PackedVector2Array([at8 - v8 * 0.75, at8 + Vector2(2.4, 0), at8 + v8 * 0.75, at8 - Vector2(2.4, 0)]), FxDraw.c("crystal_blue" if i % 2 == 0 else "crystal_pink", 4, f8)); FxDraw.px(ci, at8 - Vector2(1, 2), FxDraw.c("foam", 2, f8), 1)
			FxDraw.ring(ci, c8, 21, 16, 1, FxDraw.c("crystal_blue", 4, 0.45 * f8), a8 - 1.2, a8 + 1.2)
func _stuck(a: float) -> void:
	var nm := String(d.look)
	if nm.begins_with("arrow"): var tx := FxSprites.turned("actors/sh_" + nm, PI * 0.5); draw_texture(tx, Vector2(-tx.get_width() * 0.5, -tx.get_height() + 3.0).round(), Color(1, 1, 1, a))
	else: var q := pic(nm); draw_texture(q, Vector2(-q.get_width() * 0.5, -q.get_height() + 4.0).round(), Color(1, 1, 1, a))
