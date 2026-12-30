class_name HeroShot
extends Node2D
## 1.12.0: whatever a hero shoots, throws or casts with a weapon: arrows, spinning axes that come home, shot, cannonballs, rolling bombs, bolts and orbs
## of magic, sparks that turn toward enemies, petals and motes that circle you. How each flies and what it does when it lands is here; who may
## fire one and when is Arms. It flies at shoulder height, nine pixels over the ground under it, as the crossbow's bolt does (Projectile).
## Playing together, every game has its own of each shot (Net.show "hshot"): only the one that belongs to this game's hero strikes anything.
const KINDS := ["arrow", "axe", "pellet", "bolt", "spark", "orb", "ball", "bomb", "keg", "lantern", "gourd", "seed", "petal", "mote", "ember",
	"wave", "bubble", "needle", "shell", "blade", "skull", "scarab", "flame", "flake", "wisp", "puffball", "sunball", "fuse", "xcut"]      # (the second row: 1.13.0, the zones' own)
const OVER := 9.0
## 1.23.0: what it hits is what it is seen to hit: the way it has come since the last step, as it is drawn (UP above where it flies, GIRTH thick to each side), against
## the body of whoever stands there as THAT is drawn (HurtShape). A trunk or a rock stops it (World.shot_meets); grass, wheat, bushes and crops do not.
const UP := Vector2(0, -4)
const GIRTH := {"arrow": 1.0, "pellet": 1.5, "needle": 1.0, "seed": 1.5, "ember": 2.0, "fuse": 2.0, "blade": 2.0, "spark": 2.5, "mote": 2.5, "bolt": 3.0, "shell": 3.0, "scarab": 3.0, "flake": 3.0, "petal": 3.0,
	"skull": 4.0, "wisp": 4.0, "orb": 4.0, "ball": 4.5, "bomb": 4.5, "sunball": 5.0, "flame": 5.0, "axe": 6.0, "bubble": 7.0, "wave": 3.0, "xcut": 3.0}
const GLOW := {"bolt": 0.4, "orb": 0.9, "spark": 0.3, "mote": 0.35, "lantern": 0.8, "ember": 0.35, "blade": 0.3, "wisp": 0.5, "sunball": 0.7, "flake": 0.3, "xcut": 0.6}

var world
var who = null                      # whose it is: a Player or a RemotePlayer
var mine := true
var kind := "arrow"
var vel := Vector2.ZERO
var d := {}                         # how it behaves (see make): plain numbers, words and vectors only, so that it can be sent
var life := 1.0
var age := 0.0
var spin := 0.0
var hits := []
var phase := 0                      # an axe: 0 out, 1 hanging where it was sent, 2 on its way home. A mote: 0 circling, 1 sent
var from := Vector2.ZERO
var h := 0.0; var vh := 0.0         # how high a thing thrown in an arc is, and how fast it is rising
var bits := []                      # its trail: [pos, vel, life, life at first, ramp, size]
var trail_t := 0.0
var lamp: LightSpot = null
var gone := false
var first := Vector2.INF            # where its first step is measured from: the chest of whoever sent it, so that someone right against him is hit too
var brushed := -1                   # the plant it last went through
var strip: Texture2D = null
var left := 0                       # bounces, or enemies an arrow may still swoop to

static func make(w, who_, kind_: String, at: Vector2, vel_: Vector2, d_: Dictionary, mine_ := true) -> HeroShot:
	## d: coef (how hard, in blows of the weapon), life or range, pierce, look, ramp, turn (how sharply it seeks), r (how wide it bursts), heavy, stun, root,
	## chill, burn, back (how hard an axe hits coming home, against going out), hover, bounce, arc (how long a thrown thing is in the air), crit.
	if not KINDS.has(kind_): return null
	var s := HeroShot.new(); s.world = w; s.who = who_; s.kind = kind_; s.position = at; s.from = at; s.vel = vel_; s.d = d_; s.mine = mine_
	s.life = float(d_.get("life", 1.0)); s.spin = vel_.angle(); s.left = int(d_.get("bounce", 0))
	if is_instance_valid(who_) and kind_ != "petal" and at.distance_to(who_.position + Vector2(0, -10)) < 30.0: s.first = who_.position + Vector2(0, -10)
	if d_.has("arc"): var a := maxf(0.1, float(d_.arc)); s.life = a; s.vh = 260.0 * a * 0.5; s.h = OVER
	w.ents.add_child(s)
	if mine_: Net.show("hshot", at, [kind_, vel_, d_])
	return s

const SAFE := {"coef": [0.0, 0.0], "life": [0.05, 8.0], "range": [10.0, 200.0], "turn": [0.0, 10.0], "quick": [0.0, 20.0], "sight": [0.0, 3.2], "r": [4.0, 90.0], "hover": [0.0, 3.0], "arc": [0.1, 2.0], "bend": [-9.0, 9.0], "lean": [-1.0, 1.0], "speed": [50.0, 600.0], "size": [0.5, 26.0], "hold": [0.0, 3.0], "stick": [0.0, 3.0], "ric": [0.0, 6.0], "splitat": [0.0, 3.0], "a0": [-50.0, 50.0],
	"turnv": [-9.0, 9.0], "r0": [4.0, 60.0], "fall": [0.0, 9.0], "wide": [0.0, 20.0], "bounce": [0.0, 4.0], "burn": [0.0, 1.0], "back": [0.0, 1.0]}
static func safe(d_: Dictionary) -> Dictionary:
	## A shot's settings as another game sent them: only what is known, and only as much of it as makes sense.
	var out := {}
	for k in SAFE: if d_.has(k) and typeof(d_[k]) in [TYPE_FLOAT, TYPE_INT] and is_finite(float(d_[k])): out[k] = clampf(float(d_[k]), float(SAFE[k][0]), float(SAFE[k][1]))
	for k in ["pierce", "heavy", "chain", "sun", "tow"]: if d_.has(k): out[k] = bool(d_[k])
	for k in ["ramp", "look", "strip"]: if typeof(d_.get(k)) == TYPE_STRING and String(d_[k]).length() < 40 and String(d_[k]).is_valid_filename() or (k == "strip" and Net.art_ok("res://assets/%s.png" % String(d_.get(k, "")))): out[k] = String(d_[k])
	return out

func _ready() -> void:
	if kind == "axe":
		var path := "res://assets/%s.png" % String(d.get("strip", "actors/wr_axes_1"))
		strip = load(path) if String(d.get("strip", "")).begins_with("actors/w") and ResourceLoader.exists(path) else DB.t("actors/wr_axes_1")
	if GLOW.has(kind): lamp = FxDraw.glow(self, Vector2.ZERO, FxDraw.c(ramp(), 3), float(GLOW[kind]) * (1.3 if d.get("heavy", false) else 1.0), 0.8)
	if kind in ["bomb", "keg", "lantern", "gourd", "axe", "puffball"]:
		var sh := Sprite2D.new(); sh.texture = FxDraw.shadow(12.0); sh.position = Vector2(0, OVER); sh.show_behind_parent = true; add_child(sh)
	z_index = 1 if kind in ["petal", "mote"] else 0
func ramp() -> String: return String(d.get("ramp", {"spark": "magic_violet", "mote": "magic_violet", "petal": "petal_yellow", "ember": "fire", "lantern": "fire", "seed": "leaf_autumn", "wave": "foam", "bubble": "water", "blade": "crystal_pink", "wisp": "magic_green", "flake": "ice", "flame": "fire", "xcut": "fire", "sunball": "fire", "skull": "magic_violet", "scarab": "magic_gold"}.get(kind, "magic_blue")))
func foes(at: Vector2, r: float) -> Array: return HurtShape.within(world, at, r, true)
func ground() -> Vector2: return position + Vector2(0, OVER)
func seen() -> Vector2: return position + (UP if kind != "bomb" else Vector2(0, 5.0 - h))      # where it is drawn
func _from() -> Vector2:
	## Where this step begins.
	var a := first if first != Vector2.INF else position; first = Vector2.INF; return a
func girth() -> float:
	var s := float(d.get("size", 0.0)); var g := float(GIRTH.get(kind, 2.0)) + float(d.get("wide", 0.0)) * 0.7
	return maxf(g, s * 0.85) if kind in ["orb", "bubble"] else g + (1.5 if d.get("heavy", false) and kind in ["arrow", "bolt"] else 0.0)
func met(a: Vector2, b: Vector2) -> Array:
	## Everyone it touches going from a to b (as it flies, not as it is drawn), in the order it comes to them: [[how far along, who], ...].
	var r := girth(); var up := seen() - position; var out := HurtShape.along(world, a + up, b + up, r); var sw := 0.0
	if kind == "wave": sw = float(d.get("size", 12.0)) * 0.85
	elif kind == "xcut": sw = 11.0
	if sw > 0.0:                                                       # a broad front: from one end of it to the other
		var o := vel.normalized().orthogonal() * sw
		for q in [o, -o, o * 0.5, o * -0.5]:
			for e in HurtShape.along(world, a + up + q, b + up + q, r): if not out.any(func(x): return x[1] == e[1]): out.append(e)
		out.sort_custom(func(x, y): return float(x[0]) < float(y[0]))
	return out
static func brush(w, at: Vector2, way: Vector2, last: int) -> int:
	## Through grass, wheat or a bush: a few leaves fly, and on it goes. What it went through last, so that each plant answers once.
	var i: int = w.brushed(at)
	if i < 0 or i == last: return last if i < 0 else i
	var p: Dictionary = w.prop_at[i]; var tex: Texture2D = p.node.texture if p.node != null and is_instance_valid(p.node) and p.node is Sprite2D else null; Net.hushed += 1
	w.spray(at + Vector2(0, -7), way.normalized(), 3, FxDraw.c(w.prop_ramp(String(p.id), tex, true, World.LEAF_RAMPS), 3), 55.0, 1.6); Sfx.play("rustle", 0.16); Net.hushed -= 1
	if tex != null and DB.props[p.id].get("sway", false): var tw: Tween = p.node.create_tween(); tw.tween_property(p.node, "rotation", 0.10 * signf(way.x if absf(way.x) > 1.0 else 1.0), 0.05); tw.tween_property(p.node, "rotation", 0.0, 0.16)
	return i
class Lodged extends Node2D:
	## An arrow or a bolt left standing in whoever it hit, for a moment: gone when they turn round.
	var c; var pic: Texture2D; var t := 0.0; var off := Vector2.ZERO; var way := 1.0; var view := 0
	func _ready() -> void: off = position - c.spr.position; way = c.face; view = c.view
	func _process(dt: float) -> void:
		t += dt
		if t > 1.7 or c.state == Creature.S_DEAD or c.face != way or c.view != view or c.away_t > 0.0 or c.act != "": queue_free(); return
		position = c.spr.position + off; visible = t < 1.35 or int(t * 24.0) % 2 == 0; queue_redraw()
	func _draw() -> void: var ci := get_canvas_item(); FxDraw.snap_origin(ci, self); draw_texture(pic, (-pic.get_size() * 0.5).round())
static func lodge(w, c, at: Vector2, ang: float, tex: String) -> void:
	if not is_instance_valid(c) or c.state == Creature.S_DEAD or c.is_queued_for_deletion() or w.player == null: return
	var had: Array = c.get_children().filter(func(n): return n is Lodged)
	if had.size() >= 5: had[0].queue_free()
	var s := Lodged.new(); s.c = c; s.pic = FxSprites.turned(tex, ang, 0.62); s.position = at - c.position; c.add_child(s)

func _physics_process(dt: float) -> void:
	if world.freeze > 0.0 or (world.hud != null and world.hud.window_open() and not Net.on): return
	var was_src := Sfx.src; Sfx.src = global_position
	for i in range(bits.size() - 1, -1, -1):
		var b: Array = bits[i]; b[2] = float(b[2]) - dt; b[0] = Vector2(b[0]) + Vector2(b[1]) * dt
		if float(b[2]) <= 0.0: bits.remove_at(i)
	if gone:
		if bits.is_empty(): queue_free()
		Sfx.src = was_src; return
	age += dt; life -= dt
	match kind:                                                         # (what it shows and sounds like is not sent: every game has its own of it; only what it does to someone is, by Arms.struck)
		"axe": _axe(dt)
		"petal": _circle(dt)
		"mote": _mote(dt)
		"bomb": _bomb(dt)
		"fuse": _fuse(dt)
		_: _fly(dt)
	Sfx.src = was_src

func _process(_dt: float) -> void: queue_redraw()

# ------------------------------------------------------------------ how they fly
func _fly(dt: float) -> void:
	if d.has("arc"):                                                    # thrown in an arc: over people's heads, and down on the spot
		position += vel * dt; h += vh * dt; vh -= 260.0 * dt; spin += dt * 9.0; _trail(dt)
		if life <= 0.0: _burst()
		return
	if age < float(d.get("hold", 0.0)):                                 # it hangs by you a moment first, and goes when its turn comes
		life += dt
		if is_instance_valid(who): var ba: float = (who.aim as Vector2).angle() + PI + float(d.get("a0", 0.0)); position = position.lerp(who.position + Vector2(0, -15) + Vector2(cos(ba) * 17.0, sin(ba) * 12.0), 1.0 - exp(-dt * 20.0)); vel = (who.aim as Vector2) * vel.length()
		return
	if d.has("hold") and not d.has("went"):
		d["went"] = true; from = position; first = Vector2.INF; Sfx.play("swing2" if kind == "blade" else "cast", 0.35); var tg = _sought(190.0, 1.5); if tg != null: vel = (tg.mid() - seen()).normalized() * vel.length()
	if d.has("splitat") and age >= float(d.splitat) and not hits.has("split"):
		hits.append("split")
		if mine: for sg in [-1.0, 1.0]: var o2 := d.duplicate(); o2.erase("splitat"); o2["coef"] = float(d.coef) * 0.55; o2["life"] = life + 0.1; make(world, who, kind, position, vel.rotated(0.13 * sg), o2)
		_stop(); FxSheet.play(world.fx_root, "gleam", position, ramp(), {"world": world}); return
	var turn := float(d.get("turn", 0.0))
	if turn > 0.0 and age > 0.06:                                       # it seeks: toward whoever is nearest its way
		var t = _sought(150.0, float(d.get("sight", 1.1))); turn += age * float(d.get("quick", 0.0))      # (what swoops looks all around it, and turns tighter the longer it flies: it can not circle someone for ever)
		if t != null: vel = vel.rotated(clampf(vel.angle_to(t.mid() - seen()), -turn * dt, turn * dt))
	if float(d.get("fall", 0.0)) > 0.0: vel *= maxf(0.0, 1.0 - float(d.fall) * dt)
	var was := _from(); position += vel * dt; spin += dt * (14.0 if kind in ["seed", "ball", "shell", "flake"] or String(d.get("look", "")) == "bone" else 0.0); _trail(dt)
	if life > 0.0 and int(d.get("ric", 0)) > 0 and world.blocked(ground(), true):      # off a wall, and on
		d["ric"] = int(d.ric) - 1; Sfx.play("clack", 0.6); position -= vel * dt; var bx: bool = world.blocked(ground() + Vector2(vel.x * dt, 0), true); var by: bool = world.blocked(ground() + Vector2(0, vel.y * dt), true); vel = Vector2(-vel.x if bx or not by else vel.x, -vel.y if by or not bx else vel.y); hits = []; return
	var stop: Array = world.shot_meets(was + Vector2(0, OVER), ground()); var went := position
	for q in met(was, position):
		var c = q[1]
		if hits.has(c): continue
		if not stop.is_empty() and float(q[0]) > float(stop[0]): break      # (behind the trunk it is about to hit)
		var v := vel; hits.append(c); position = was.lerp(went, float(q[0])) + v.normalized() * minf(3.0, was.distance_to(went)); _touch(c, float(d.get("coef", 1.0)), v.normalized())      # it is where it touched them: what it does there, it does there
		if gone or vel != v: return
		position = went
	if not stop.is_empty():
		position = was.lerp(went, float(stop[0]))
		if mine and d.get("gather", kind != "seed"): world.shot_strikes(int(stop[1]))      # (a spray of shot takes one bite out of a tree, not five)
		_end(true); return
	if life <= 0.0 or world.blocked(ground(), true): _end(life > 0.0); return
	if not (kind in ["flame", "seed", "ember", "flake"]) and (kind != "pellet" or d.get("gather", true)): brushed = brush(world, ground(), vel, brushed)
func _sought(r: float, half: float):
	var best = null; var bs := 1e9; var way := vel.angle()
	for c in world.creatures:
		if not HurtShape.hittable(c) or hits.has(c) or c.position.distance_to(position) > r + 60.0: continue
		var to: Vector2 = c.mid() - seen(); var off := absf(angle_difference(way, to.angle()))
		if to.length() > r + c.radius: continue
		if off > half and to.length() > 18.0: continue
		var s := to.length() * (1.0 + off); if s < bs: bs = s; best = c
	return best
func _touch(c, coef: float, dir: Vector2) -> void:
	## It has found someone.
	if d.has("r") and kind != "axe": _burst(c); return                  # one that bursts does its harm all round
	if kind == "bubble":                                                # it closes round them, holds them, and pops
		if mine:
			Net.air_on(Net.HERO); c.afflict("root", 1.5); var bd := {"wait": 1.15, "r": 38.0, "coef": coef, "ramp": "water", "look": "bubble", "heavy": true, "shove": 120.0}
			if c.net_id != "": bd["on"] = c.net_id
			world.player.arms.more.patch("erupt", c.position, bd).foe = c; Net.air_off()
		Sfx.play("plop", 0.7); _stop(); return
	if mine: world.player.arms.struck(self, c, coef, dir)
	else: world.puff(position, 2, FxDraw.c(ramp(), 3) if GLOW.has(kind) else Color("fff6d0"), 8.0, 0.2)
	if mine and int(d.get("split", 0)) > 0: _splinter(c)
	if left > 0 and kind in ["arrow", "spark", "bolt", "shell", "scarab"]:                 # on to whoever is next
		left -= 1; var nx: Array = foes(position, 130.0).filter(func(o): return not hits.has(o)); nx.sort_custom(func(a, b): return a.position.distance_to(position) < b.position.distance_to(position))
		if not nx.is_empty():
			vel = (nx[0].mid() - seen()).normalized() * vel.length(); life = maxf(life, 0.7); FxSheet.play(world.fx_root, "gleam", seen(), "magic_gold", {"world": world}); return
	if bool(d.get("pierce", false)): return
	if kind in ["arrow", "needle"] and not d.has("chain"): lodge(world, c, seen(), vel.angle(), "actors/sh_" + _look())
	_end(true)
func _look() -> String:
	var nm := String(d.get("look", kind)); return nm if ResourceLoader.exists("res://assets/actors/sh_%s.png" % nm) else kind
func _end(struck: bool) -> void:
	if gone: return
	if d.has("r"): _burst(); return
	if not struck and kind in ["arrow", "pellet", "needle", "shell"]: world.puff(position, 2, Color("e8dcc0"), 6.0, 0.2)
	elif kind in ["bolt", "spark", "mote", "ember", "petal", "blade", "skull", "scarab", "wisp", "flake"]: FxSheet.play(world.fx_root, "burst" if kind == "bolt" else "gleam", position, ramp(), {"world": world})
	elif kind == "seed": world.puff(position, 3, FxDraw.c("leaf_autumn", 3), 10.0, 0.25)
	elif kind == "bubble": world.puff(position, 6, FxDraw.c("water", 6), 16.0, 0.3); Sfx.play("plop", 0.4)
	elif kind in ["arrow", "needle", "shell"] and struck: world.puff(position, 3, Color("e8dcc0"), 8.0, 0.25)
	_stop()
func _splinter(c) -> void:
	## It breaks on whoever it hits: the pieces go on, at whoever stands behind.
	var n := int(d.split); d["split"] = 0; Net.air_on(Net.HERO); Sfx.play("clack", 0.4)
	for i in n:
		var s := make(world, who, "needle", position, vel.normalized().rotated((i - (n - 1) * 0.5) * (1.5 / maxf(2.0, n)) + randf_range(-0.05, 0.05)) * randf_range(260.0, 310.0), {"coef": float(d.get("splitc", 0.3)), "life": 0.32, "look": String(d.get("splitlook", "bone"))}); s.hits.append(c)
	Net.air_off()
func _fuse(dt: float) -> void:
	## A bolt with a charge on it: it sticks in whoever or whatever it hits, burns down, and goes off.
	if phase == 0:
		var was := _from(); position += vel * dt; _trail(dt); var stop: Array = world.shot_meets(was + Vector2(0, OVER), ground()); var near := met(was, position)
		if not near.is_empty() and (stop.is_empty() or float(near[0][0]) <= float(stop[0])):
			var c = near[0][1]; position = was.lerp(position, float(near[0][0])) + vel.normalized() * 3.0; phase = 1; age = 0.0; stuck = c; from = position - c.position; Sfx.play("thud", 0.5)
			if mine: world.player.arms.struck(self, c, 0.3, vel.normalized())
			return
		if not stop.is_empty(): position = was.lerp(position, float(stop[0]))
		if life <= 0.0 or not stop.is_empty() or world.blocked(ground(), true): phase = 1; age = 0.0; Sfx.play("clack", 0.6)
		return
	if is_instance_valid(stuck) and stuck.state != Creature.S_DEAD: position = stuck.position + from
	trail_t -= dt
	if trail_t <= 0.0: trail_t = maxf(0.03, 0.10 - age * 0.1); bits.append([position - vel.normalized() * 6.0, Vector2(randf_range(-20, 20), -30), 0.3, 0.3, "fire", 2.0])
	if age >= float(d.get("stick", 0.6)): _burst()
var stuck = null
func _stop() -> void:
	gone = true
	if lamp != null: lamp.queue_free(); lamp = null
	for ch in get_children(): if ch is Sprite2D: ch.queue_free()

func _shake(k: float) -> void: world.shake = maxf(world.shake, k * (1.0 if mine else clampf(1.0 - world.player.position.distance_to(position) / 260.0, 0.0, 1.0)))
func _burst(first = null) -> void:
	## It goes off: everything near is struck, and what it leaves behind is left. first: whoever it ran into, struck in full.
	if gone: return
	var at := ground() if d.has("arc") or kind == "bomb" else position + Vector2(0, 5); var r := float(d.get("r", 30.0)); var up := at + Vector2(0, -6)
	match kind:
		"ball", "bomb", "fuse":
			FxSheet.play(world.fx_root, "boom_smoke" if r > 34.0 else "boom_s_smoke", up, "soot"); FxSheet.play(world.fx_root, "boom" if r > 34.0 else "boom_s", up, "fire", {"world": world}); FxSheet.wave(world.floor_fx, at, r, FxDraw.ground_ramp(world, at))
			Sfx.play("boom", 0.75); _shake(4.0); FxDraw.flash(world.fx_root, up, FxDraw.c("fire", 4), 1.2, 0.3, 1.2)
		"keg":
			FxSheet.play(world.floor_fx, "splat", at, "leaf_gold"); FxSheet.play(world.fx_root, "chips", up, "wood", {"world": world}); FxSheet.wave(world.floor_fx, at, r, "leaf_gold"); world.spray(up, Vector2.UP, 18, FxDraw.c("leaf_gold", 3), 130.0, 3.0)
			Sfx.play("plop", 0.9); Sfx.play("thud", 0.8); _shake(3.0)
		"lantern": FxSheet.play(world.fx_root, "boom_s", up, "fire", {"world": world}); FxSheet.wave(world.floor_fx, at, r, "fire"); Sfx.play("burst", 0.8); FxDraw.flash(world.fx_root, up, FxDraw.c("fire", 4), 1.2, 0.35, 1.2)
		"gourd": FxSheet.play(world.fx_root, "burst_big", up, "leaf_autumn", {"world": world}); FxSheet.play(world.fx_root, "leaves", up, "leaf_autumn", {"world": world}); Sfx.play("thud", 0.9); Sfx.play("burst", 0.5); _shake(3.0)
		_:
			FxSheet.play(world.fx_root, "burst_big" if r > 34.0 else "burst", up, ramp(), {"world": world, "thin": 0.75, "fps": 36.0}); FxSheet.wave(world.floor_fx, at, r, ramp()); Sfx.play("burst", 0.9 if d.get("heavy", false) else 0.45)
			if d.get("heavy", false): _shake(3.5); FxDraw.flash(world.fx_root, up, FxDraw.c(ramp(), 4), 1.3, 0.35, 1.2)
	if mine:
		if first != null and not (first in foes(at, r)): world.player.arms.struck(self, first, float(d.coef), vel.normalized())
		for c in foes(at, r):
			var to: Vector2 = c.position - at; world.player.arms.struck(self, c, float(d.coef) * (1.0 if c == first or first == null else float(d.get("rim", 0.75))), to.normalized() if to.length() > 3.0 else vel.normalized())
		Net.air_on(Net.HERO)                                            # (what it leaves behind is new, so it is told to the others; the burst itself they have of their own)
		if d.has("flames"):                                             # and the ground burns
			var n := int(d.flames)
			for i in n: UnderThing.drop(world, "flame", at + (Vector2.ZERO if i == 0 else Vector2(cos(i * TAU / maxf(1.0, n - 1)), sin(i * TAU / maxf(1.0, n - 1)) * 0.7) * r * 0.62), G.weapon_damage() * float(d.get("flame", 0.25)), {"friend": true, "long": float(d.get("long", 2.6))})
		if d.has("leave"): world.player.arms.more.leave(String(d.leave), at)
		if d.has("seeds"):
			var ns := int(d.seeds); var a0 := randf() * TAU
			for i in ns: make(world, who, String(d.get("seed", "seed")), at + Vector2(0, -OVER), Vector2.from_angle(a0 + i * TAU / ns) * randf_range(170.0, 230.0), {"coef": float(d.get("seedc", 0.4)), "life": 0.42, "fall": 2.6, "ramp": String(d.get("seedramp", "leaf_autumn")), "burn": float(d.get("burn", 0.0)), "size": 1.0})
		Net.air_off()
	_stop()

func _axe(dt: float) -> void:
	## Out, and home again to the hand that threw it. It strikes on the way out and once more on the way back.
	spin += dt * (26.0 if not d.get("heavy", false) else 20.0) * (1.0 if float(d.get("lean", 1.0)) >= 0.0 else -1.0); trail_t -= dt
	var far := float(d.get("range", 100.0)); var was := _from()
	if phase == 0:
		var bend := float(d.get("bend", 0.0))
		if bend != 0.0: vel = vel.rotated(bend * dt)
		var slow := clampf(1.0 - from.distance_to(position) / (far * 1.12), 0.25, 1.0); position += vel * slow * dt
		if from.distance_to(position) >= far or age > 1.2 or world.blocked(ground(), true):
			if world.blocked(ground(), true): Sfx.play("clack", 0.6); world.puff(position, 4, Color("e8dcc0"), 10.0, 0.2)
			phase = 1 if float(d.get("hover", 0.0)) > 0.0 else 2; age = 0.0; hits = []; trail_t = 0.0
	elif phase == 1:                                                    # hanging in the air, cutting whatever is there
		position += vel.normalized().orthogonal() * sin(age * 9.0) * 14.0 * dt * signf(float(d.get("lean", 1.0)))
		if trail_t <= 0.0: trail_t = 0.17; hits = []; Sfx.play("swing2", 0.45); FxSheet.play(world.floor_fx, "wave_24", ground(), "foam" if not d.get("sun", false) else "magic_gold", {"thin": 0.6})
		if age >= float(d.hover): phase = 2; age = 0.0; hits = []
	else:
		if not is_instance_valid(who): _stop(); return
		var home: Vector2 = who.position + Vector2(0, -OVER); var sp := float(d.get("speed", 300.0)) * (1.0 + age * 1.4) * (1.7 if d.get("called", false) else 1.0)
		vel = (home - position).normalized() * sp; position += vel * dt
		if position.distance_to(home) < 9.0 or age > 2.0:
			if mine: world.player.arms.caught(self)
			_stop(); return
	if int(age * 60.0) % 2 == 0: bits.append([position, Vector2.ZERO, 0.10, 0.10, "foam" if not d.get("heavy", false) else "magic_gold", 2.0])
	var stop: Array = world.shot_meets(was + Vector2(0, OVER), ground()) if phase == 0 else []; brushed = brush(world, ground(), vel, brushed)
	for q in met(was, position):
		var c = q[1]
		if hits.has(c): continue
		if not stop.is_empty() and float(q[0]) > float(stop[0]): break
		hits.append(c); var home_hit := phase == 2
		if mine: world.player.arms.struck(self, c, float(d.coef) * (float(d.get("back", 0.5)) if home_hit else 1.0), vel.normalized())
		if phase == 0 and left > 0:                                       # a bounce: on to the next, then home
			left -= 1; var nx: Array = foes(position, 120.0).filter(func(o): return not hits.has(o)); nx.sort_custom(func(a, b): return a.position.distance_to(position) < b.position.distance_to(position))
			Sfx.play("clack", 0.7)
			if nx.is_empty(): phase = 2; age = 0.0; hits = [c]
			else: vel = (nx[0].mid() - seen()).normalized() * maxf(260.0, vel.length()); from = position; d["range"] = 130.0; d["bend"] = 0.0; age = 0.0
			return
	if not stop.is_empty():                                            # into a trunk or a rock: a chop, and home
		position = was.lerp(position, float(stop[0])); Sfx.play("clack", 0.5)
		if mine: world.shot_strikes(int(stop[1]))
		phase = 2; age = 0.0; hits = []

func _circle(dt: float) -> void:
	## A petal going round you: it cuts what it passes, and each enemy only so often.
	if life <= 0.0 and String(d.get("look", "")) == "axe": if mine: world.player.arms.caught(self)
	if life <= 0.0 or not is_instance_valid(who) or who.dead: _end(false); return
	if String(d.get("look", "")) == "axe": spin += dt * 20.0
	var k := clampf(age * (3.0 if not d.has("again") else 7.0), 0.0, 1.0); var a := float(d.get("a0", 0.0)) + age * float(d.get("turnv", 4.2)); var r := float(d.get("r0", 30.0)) * k * (1.0 + 0.10 * sin(age * 3.0 + float(d.get("a0", 0.0))))
	var was := position; position = who.position + Vector2(0, -OVER) + Vector2(cos(a) * r, sin(a) * r * 0.72); vel = (position - was) / maxf(dt, 0.001); spin += dt * 7.0; _trail(dt)
	if age - trail_since > float(d.get("again", 0.45)): trail_since = age; hits = []
	for q in met(was if age > 0.1 else position, position):
		var c = q[1]
		if hits.has(c): continue
		hits.append(c)
		if mine: world.player.arms.struck(self, c, float(d.coef), vel.normalized())
var trail_since := 0.0

func _mote(dt: float) -> void:
	## Circles your hand until it is sent; then it seeks.
	if phase == 0:
		if not is_instance_valid(who) or who.dead: _end(false); return
		var a := float(d.get("a0", 0.0)) + age * 3.6; var to: Vector2 = who.position + Vector2(0, -14) + Vector2(cos(a) * 17.0, sin(a) * 9.0)
		position = position.lerp(to, 1.0 - exp(-dt * 16.0)); trail_t -= dt
		if trail_t <= 0.0: trail_t = 0.06; bits.append([position, Vector2.ZERO, 0.22, 0.22, ramp(), 1.0])
		if mine and d.get("free", false) and age > 0.35 and not foes(position, 96.0).is_empty(): send((foes(position, 96.0)[0].mid() - seen()).normalized())
		if life <= 0.0: _end(false)
		return
	d["turn"] = 7.5; _fly(dt)
func send(dir: Vector2) -> void:
	if phase == 1 or gone: return
	phase = 1; vel = dir.rotated(randf_range(-0.35, 0.35)) * 235.0; life = 1.1; age = 0.0; hits = []

func _bomb(dt: float) -> void:
	## Lobbed, it bounces and rolls, slowing; it goes off when its fuse is out, or when it rolls into someone.
	vh -= 420.0 * dt; h += vh * dt; spin += dt * vel.length() * 0.09
	if h <= 0.0:
		h = 0.0
		if vh < -40.0: vh = -vh * 0.45; vel *= 0.72; Sfx.play("clack", 0.35)
		else: vh = 0.0; vel *= maxf(0.0, 1.0 - 2.6 * dt)
	var nxt := position + vel * dt
	var was := position; var by := _from()
	if world.blocked(nxt + Vector2(0, OVER), true) or not (world.shot_meets(was + Vector2(0, OVER), nxt + Vector2(0, OVER)) as Array).is_empty(): vel = -vel * 0.4
	else: position = nxt
	trail_t -= dt
	if trail_t <= 0.0: trail_t = 0.03; bits.append([position + Vector2(2, -h - 3), Vector2(randf_range(-14, 14), -26), 0.25, 0.25, "fire", 1.0])
	if life <= 0.0: _burst(); return
	if age > 0.05 and h < 22.0:
		for q in met(by if h < 14.0 else was, position): _burst(q[1]); return

func _trail(dt: float) -> void:
	trail_t -= dt
	if trail_t > 0.0: return
	var back := -vel.normalized(); var hv: bool = d.get("heavy", false); var at := position + Vector2(0, -(h - OVER) if d.has("arc") else 0.0)
	match kind:
		"arrow": trail_t = 0.016; bits.append([at + back * 8.0, Vector2.ZERO, 0.08 if not hv else 0.16, 0.08 if not hv else 0.16, "foam" if not hv else "magic_gold", 1.0 if not hv else 2.0])
		"pellet": trail_t = 0.016; bits.append([at + back * 3.0, Vector2.ZERO, 0.06, 0.06, "straw", 1.0])
		"bolt": trail_t = 0.016; bits.append([at + back * 3.0 + Vector2(randf_range(-1, 1), randf_range(-1, 1)), back * 10.0, 0.2, 0.2, ramp(), 2.0])
		"orb":
			trail_t = 0.02; var big := float(d.get("size", 5.0))
			bits.append([at + back * big * 0.6 + Vector2(randf_range(-2.5, 2.5), randf_range(-2.5, 2.5)), back * 12.0 + Vector2(randf_range(-8, 8), randf_range(-8, 8)), 0.34, 0.34, ramp(), 3.0 if big > 6.0 else 2.0])
		"wave", "xcut": trail_t = 0.03; var ow := back.orthogonal() * randf_range(-1.0, 1.0) * float(d.get("size", 10.0)) * 0.7; bits.append([at + ow, back * 14.0, 0.26, 0.26, ramp(), 2.0])
		"needle": trail_t = 0.016; bits.append([at + back * 3.0, Vector2.ZERO, 0.07, 0.07, "straw" if String(d.get("look", "")) == "bone" else ramp(), 1.0])
		"shell": trail_t = 0.016; bits.append([at, Vector2.ZERO, 0.14, 0.14, "crystal_pink", 2.0])
		"blade": trail_t = 0.012; if age >= float(d.get("hold", 0.0)): bits.append([at + back * 6.0, Vector2.ZERO, 0.16, 0.16, ramp(), 2.0])
		"skull", "wisp": trail_t = 0.025; bits.append([at + back * 4.0 + Vector2(randf_range(-2, 2), randf_range(-2, 2)), back * 10.0 + Vector2(0, -8), 0.34, 0.34, ramp(), 3.0])
		"scarab": trail_t = 0.03; bits.append([at + back * 4.0, Vector2.ZERO, 0.14, 0.14, "magic_gold", 1.0])
		"flake": trail_t = 0.03; bits.append([at + Vector2(randf_range(-3, 3), randf_range(-3, 3)), Vector2(0, 10), 0.35, 0.35, "ice", 1.0 if float(d.get("size", 1.0)) < 1.5 else 2.0])
		"sunball", "fuse", "puffball": trail_t = 0.02; bits.append([at + back * 4.0 + Vector2(randf_range(-2, 2), randf_range(-2, 2)), back * 10.0, 0.26, 0.26, ramp() if kind != "fuse" else "fire", 2.0])
		"spark", "mote": trail_t = 0.016; bits.append([at, Vector2.ZERO, 0.16, 0.16, ramp(), 1.0])
		"petal": trail_t = 0.03; bits.append([at, Vector2.ZERO, 0.14, 0.14, ramp(), 1.0])
		"ball": trail_t = 0.02; bits.append([at + back * 3.0 + Vector2(randf_range(-1, 1), randf_range(-1, 1)), back * 8.0 + Vector2(0, -8), 0.32, 0.32, "neutral", 2.0])
		"seed", "ember": trail_t = 0.03; bits.append([at, Vector2(0, -6), 0.2, 0.2, "fire" if kind == "ember" or float(d.get("burn", 0.0)) > 0.0 else "leaf_autumn", 1.0])
		"keg", "gourd": trail_t = 0.04; bits.append([at, Vector2(0, 20), 0.25, 0.25, "leaf_gold" if kind == "keg" else "leaf_autumn", 1.0])
		"lantern": trail_t = 0.03; bits.append([at, Vector2(randf_range(-8, 8), -18), 0.3, 0.3, "fire", 1.0])

# ------------------------------------------------------------------ how they look
static var _px := {}
static func pic(nm: String) -> Texture2D: return DB.t("actors/sh_" + nm)
func _draw() -> void:
	var ci := get_canvas_item(); var o := global_position.round() - global_position + (Vector2.ZERO if kind == "bomb" or d.has("arc") else Vector2(0, -4)); draw_set_transform(o)      # (drawn four pixels up, level with the hands that sent it)
	for b in bits:
		var k := 1.0 - float(b[2]) / float(b[3]); var rp := FxDraw.ramp(String(b[4])); var n := rp.size()
		var c: Color = rp[clampi(int(roundf(lerpf(n - 1, 1, k))), 0, n - 1)]; var s := maxi(1, int(roundf(float(b[5]) * (1.0 - 0.5 * k)))); FxDraw.px(ci, Vector2(b[0]) - global_position, c, s)
	if gone: return
	var up := Vector2(0, -(h - OVER)) if d.has("arc") or kind == "bomb" else Vector2.ZERO
	match kind:
		"arrow":
			var nm := String(d.get("look", "arrow")); if not ResourceLoader.exists("res://assets/actors/sh_%s.png" % nm): nm = "arrow"
			if d.get("heavy", false):
				var b0 := -vel.normalized(); var g := FxDraw.ramp("magic_gold")
				for k in 3: FxDraw.streak(ci, b0 * (40.0 - k * 10.0), b0 * 4.0, 1.0, 5.0 - k, g[clampi(2 + k, 0, g.size() - 1)])
			var t := FxSprites.turned("actors/sh_" + nm, vel.angle())
			if d.get("chain", false) and is_instance_valid(who): _links(ci, (who.position as Vector2) + Vector2(0, -5) - global_position)
			draw_texture(t, (-t.get_size() * 0.5).round())
		"axe":
			var cell := strip.get_width() / Looks.WEAPON_ANGLES; var fr := Looks.wframe(spin); var mid := Vector2.from_angle(TAU * fr / 32.0) * 5.0
			for q in 3:                                                       # the smear of its turning
				var a1 := spin - signf(float(d.get("lean", 1.0))) * (0.5 + q * 0.7); var g2 := FxDraw.ramp("foam" if not d.get("heavy", false) else "magic_gold")
				FxDraw.ring(ci, Vector2.ZERO, 7.0, 7.0, 1 if q > 0 else 2, g2[clampi(g2.size() - 1 - q, 0, g2.size() - 1)], a1 - 0.35, a1 + 0.35)
			if d.get("chain", false) and is_instance_valid(who): _links(ci, (who.position as Vector2) + Vector2(0, -5) - global_position)
			if d.get("sun", false): FxDraw.disc(ci, Vector2.ZERO, 14, 14, FxDraw.c("magic_gold", 2, 0.25)); FxDraw.ring(ci, Vector2.ZERO, 13, 13, 2, FxDraw.c("magic_gold", 3), spin, spin + 2.0); FxDraw.ring(ci, Vector2.ZERO, 13, 13, 2, FxDraw.c("magic_gold", 3), spin + PI, spin + PI + 2.0)
			draw_texture_rect_region(strip, Rect2((-Vector2(cell, cell) * 0.5 - mid).round(), Vector2(cell, cell)), Rect2(fr * cell, 0, cell, cell), Color(1.5, 1.3, 0.6, 0.9) if d.get("sun", false) else Color.WHITE)
		"pellet": FxDraw.streak(ci, -vel.normalized() * 9.0, Vector2.ZERO, 1.0, 2.0, FxDraw.c("straw", 4)); FxDraw.rect(ci, -2, -2, 4, 4, FxDraw.c("ink", 0)); FxDraw.rect(ci, -1, -1, 2, 2, FxDraw.c("iron", 4))
		"ball": _spr("ball", up)
		"bomb": _spr("bomb", up)
		"keg", "lantern", "gourd", "puffball", "sunball": _spr(kind, up)
		"shell", "flake":
			var big2: bool = float(d.get("size", 1.0)) >= 1.5; var tf := pic(kind); var sz := tf.get_size() * (2.0 if big2 else 1.0)
			if kind == "flake" and int(spin * 0.8) % 2 == 1: FxDraw.burst_star(ci, Vector2.ZERO, sz.x * 0.52, 6, 0.3, FxDraw.c("ice", 3), 2 if big2 else 1)
			draw_texture_rect(tf, Rect2((-sz * 0.5).round(), sz), false)
		"needle", "skull", "scarab", "fuse":
			var nq := kind if kind != "needle" else String(d.get("look", "needle")); if not ResourceLoader.exists("res://assets/actors/sh_%s.png" % nq): nq = "needle"
			if kind == "skull": var ts := pic("skull"); var lf := vel.x < 0.0; draw_texture_rect(ts, Rect2(((-ts.get_size() * 0.5) + (Vector2(ts.get_width(), 0) if lf else Vector2.ZERO)).round(), ts.get_size() * Vector2(-1 if lf else 1, 1)), false)
			else: var tn := FxSprites.turned("actors/sh_" + nq, vel.angle() if nq != "bone" else spin); draw_texture(tn, (-tn.get_size() * 0.5).round())
			if kind == "fuse" and phase == 1 and int(age * (10.0 + age * 26.0)) % 2 == 0: FxDraw.star(ci, Vector2.ZERO, 5, FxDraw.c("fire", 4), FxDraw.c("foam", 2))
		"wave":
			var rw := FxDraw.ramp(ramp()); var nw := rw.size(); var sw := float(d.get("size", 12.0)) * minf(1.0, 0.7 + age * 3.0); var fw := clampf(life * 5.0, 0.0, 1.0); var aw := vel.angle(); var cw := -vel.normalized() * sw * 0.75
			for q in [[1.10, 6, 1, 0.55], [1.0, 5, mini(2, nw - 1), 0.95], [0.98, 3, nw - 1, 1.0], [0.72, 2, mini(3, nw - 1), 0.6]]: FxDraw.ring(ci, cw, sw * float(q[0]), sw * float(q[0]) * 0.92, int(q[1]), Color(rw[int(q[2])], float(q[3]) * fw), aw - 1.25, aw + 1.25)
		"xcut":
			var rx := FxDraw.ramp(ramp()); var nx2 := rx.size(); var vx := vel.normalized(); var sx := 15.0 * minf(1.0, 0.5 + age * 6.0)
			for sg in [-1.0, 1.0]:
				var dx: Vector2 = (vx * 0.55 + vx.orthogonal() * sg).normalized(); FxDraw.streak(ci, -dx * sx, Vector2.ZERO, 1.0, 7.0, rx[1]); FxDraw.streak(ci, dx * sx, Vector2.ZERO, 1.0, 7.0, rx[1])
				FxDraw.streak(ci, -dx * sx * 0.85, Vector2.ZERO, 1.0, 4.0, rx[mini(3, nx2 - 1)]); FxDraw.streak(ci, dx * sx * 0.85, Vector2.ZERO, 1.0, 4.0, rx[mini(3, nx2 - 1)]); FxDraw.streak(ci, -dx * sx * 0.6, dx * sx * 0.6, 1.0, 2.0, FxDraw.c("foam", 2))
		"bubble":
			var sb := float(d.get("size", 9.0)) + sin(age * 8.0) * 0.7; FxDraw.disc(ci, Vector2.ZERO, sb, sb, FxDraw.c("water", 6, 0.25)); FxDraw.ring(ci, Vector2.ZERO, sb + 1.0, sb + 1.0, 1, FxDraw.c("water", 1, 0.8)); FxDraw.ring(ci, Vector2.ZERO, sb, sb, 1, FxDraw.c("water", 7)); FxDraw.ring(ci, Vector2.ZERO, sb - 2.5, sb - 2.5, 2, FxDraw.c("foam", 2), -2.6, -1.6); FxDraw.ring(ci, Vector2.ZERO, sb - 2.0, sb - 2.0, 1, FxDraw.c("crystal_pink", 4), 0.3, 1.2)
		"blade":
			var rb := FxDraw.ramp(ramp()); var vb := vel.normalized(); var gl := 1.0 if age >= float(d.get("hold", 0.0)) else clampf(age * 8.0, 0.0, 1.0)
			FxDraw.streak(ci, -vb * 9.0 * gl, vb * 1.0, 3.0, 6.0, FxDraw.c("ink", 0)); FxDraw.streak(ci, vb * 11.0 * gl, vb * 1.0, 1.0, 6.0, FxDraw.c("ink", 0)); FxDraw.streak(ci, -vb * 8.0 * gl, Vector2.ZERO, 1.0, 4.0, rb[mini(2, rb.size() - 1)]); FxDraw.streak(ci, vb * 10.0 * gl, Vector2.ZERO, 1.0, 4.0, rb[rb.size() - 1]); FxDraw.streak(ci, -vb * 5.0 * gl, vb * 7.0 * gl, 1.0, 2.0, FxDraw.c("foam", 2))
		"wisp": var rs := FxDraw.ramp(ramp()); var pw := sin(age * 16.0) * 0.6; FxDraw.disc(ci, Vector2.ZERO, 6.5 + pw, 6.5 + pw, Color(rs[1], 0.45)); FxDraw.disc(ci, Vector2.ZERO, 4.5, 4.5, rs[mini(2, rs.size() - 1)]); FxDraw.disc(ci, Vector2(-0.5, -0.5), 2.6, 2.6, FxDraw.c("foam", 2))
		"flame":
			var kf := clampf(age / maxf(0.05, age + life), 0.0, 1.0); var sf := lerpf(4.0, 10.0, kf); var rf := FxDraw.ramp("fire"); var fa := 1.0 - kf * kf * 0.8
			FxDraw.disc(ci, Vector2.ZERO, sf + 1.0, sf + 1.0, Color(rf[1], fa * 0.8)); FxDraw.disc(ci, Vector2.ZERO, sf, sf, Color(rf[clampi(4 - int(kf * 3.0), 1, rf.size() - 1)], fa)); FxDraw.disc(ci, Vector2(0, -sf * 0.2), sf * 0.55, sf * 0.55, Color(rf[clampi(5 - int(kf * 3.0), 2, rf.size() - 1)], fa))
		"bolt":
			var rp := FxDraw.ramp(ramp()); var b1 := -vel.normalized(); var n1 := rp.size(); var w := 1.4 if d.get("heavy", false) else 1.0
			FxDraw.streak(ci, b1 * 15.0 * w, Vector2.ZERO, 1.0, 5.0 * w, rp[1]); FxDraw.streak(ci, b1 * 10.0 * w, Vector2.ZERO, 1.0, 4.0 * w, rp[mini(2, n1 - 1)])
			FxDraw.disc(ci, Vector2.ZERO, 3.5 * w, 3.5 * w, rp[mini(3, n1 - 1)]); FxDraw.disc(ci, vel.normalized() * 0.8, 2.0 * w, 2.0 * w, FxDraw.c("foam", 2))
		"orb":
			var r2 := FxDraw.ramp(ramp()); var n2 := r2.size(); var s2 := float(d.get("size", 5.0)) * (1.0 + 0.07 * sin(age * 22.0))
			FxDraw.disc(ci, Vector2.ZERO, s2 + 1.0, s2 + 1.0, r2[0]); FxDraw.disc(ci, Vector2.ZERO, s2, s2, r2[mini(2, n2 - 1)]); FxDraw.disc(ci, Vector2(-0.6, -0.8), s2 * 0.72, s2 * 0.72, r2[mini(3, n2 - 1)]); FxDraw.disc(ci, Vector2(-1.2, -1.6), s2 * 0.38, s2 * 0.38, FxDraw.c("foam", 2))
			for q in 3: var a2 := age * 9.0 + q * TAU / 3.0; FxDraw.px(ci, Vector2(cos(a2) * (s2 + 4.0), sin(a2) * (s2 + 4.0) * 0.6), r2[n2 - 1], 2 if s2 > 6.0 else 1)
		"spark", "mote":
			var r3 := FxDraw.ramp(ramp())
			if String(d.get("look", "")) == "petal": var v3 := Vector2.from_angle(vel.angle() + sin(age * 20.0) * 0.6); FxDraw.streak(ci, -v3 * 5.0, v3 * 3.0, 1.0, 6.0, FxDraw.c("ink", 0)); FxDraw.streak(ci, -v3 * 4.0, v3 * 2.5, 1.0, 4.0, r3[mini(3, r3.size() - 1)]); FxDraw.streak(ci, -v3 * 2.0, v3 * 2.0, 1.0, 2.0, r3[r3.size() - 1]); return
			FxDraw.star(ci, Vector2.ZERO, 4 if (int(age * 18.0) % 2 == 0) else 3, r3[mini(3, r3.size() - 1)], FxDraw.c("foam", 2))
		"petal" when String(d.get("look", "")) == "axe":
			var ps := String(d.get("strip", "")); var st2: Texture2D = load("res://assets/%s.png" % ps) if ps.begins_with("actors/w") and ResourceLoader.exists("res://assets/%s.png" % ps) else DB.t("actors/wr_axes_1"); var c4 := st2.get_width() / Looks.WEAPON_ANGLES; var f4 := Looks.wframe(spin); var g4 := FxDraw.ramp("foam")
			for q in 2: FxDraw.ring(ci, Vector2.ZERO, 7.0, 7.0, 1 if q > 0 else 2, g4[g4.size() - 1 - q], spin - 1.0 - q * 0.6, spin - 0.3 - q * 0.6)
			draw_texture_rect_region(st2, Rect2((-Vector2(c4, c4) * 0.5 - Vector2.from_angle(TAU * f4 / 32.0) * 5.0).round(), Vector2(c4, c4)), Rect2(f4 * c4, 0, c4, c4))
		"petal" when String(d.get("look", "")) == "skull": draw_texture(pic("skull"), Vector2(-5, -5))
		"petal" when String(d.get("look", "")) == "ember": var re := FxDraw.ramp("fire"); var pe := sin(age * 18.0 + float(d.get("a0", 0.0))) * 0.7; FxDraw.disc(ci, Vector2.ZERO, 5.0 + pe, 5.0 + pe, Color(re[1], 0.6)); FxDraw.disc(ci, Vector2.ZERO, 3.6, 3.6, re[3]); FxDraw.disc(ci, Vector2(0, -0.6), 2.0, 2.0, re[re.size() - 1])
		"petal":
			var r4 := FxDraw.ramp(ramp()); var v := Vector2.from_angle(spin); FxDraw.streak(ci, -v * 4.0, v * 2.0, 1.0, 5.0, FxDraw.c("ink", 0)); FxDraw.streak(ci, -v * 3.0, v * 2.0, 1.0, 3.0, r4[mini(3, r4.size() - 1)]); FxDraw.px(ci, v, r4[r4.size() - 1], 1)
		"seed", "ember":
			var r5 := FxDraw.ramp("fire" if kind == "ember" or float(d.get("burn", 0.0)) > 0.0 else "leaf_autumn"); var v2 := vel.normalized(); FxDraw.streak(ci, -v2 * 4.0, v2 * 2.0, 1.0, 5.0, FxDraw.c("ink", 0)); FxDraw.streak(ci, -v2 * 3.0, v2 * 1.5, 1.0, 3.0, r5[mini(3, r5.size() - 1)]); FxDraw.px(ci, v2 - Vector2(0, 1), r5[r5.size() - 1], 1)
func _links(ci: RID, to: Vector2) -> void:
	## The chain or line between a thing thrown and the hand that threw it.
	var n := int(to.length() / 5.0)
	for i in range(1, n): var q := to * (float(i) / n); FxDraw.rect(ci, roundf(q.x) - 2, roundf(q.y) - 2, 4, 4, FxDraw.c("ink", 0)); FxDraw.rect(ci, roundf(q.x) - 1, roundf(q.y) - 1, 2, 2, FxDraw.c("iron", 5 if i % 2 == 0 else 3))
func _spr(nm: String, up: Vector2) -> void:
	var t := pic(nm); draw_texture(t, (-t.get_size() * 0.5 + up + Vector2(0, (OVER - 4.0) if kind == "bomb" else 0.0)).round())
