class_name KnackBit
extends Node2D
## 1.9.0: what a power of the hero's gear leaves in the world: a blade of wind or water, a shard of light, a crack in the ground, a glowing bud. The hero whose it is has
## the real one; the others here are shown the same (mine: false), and theirs does nothing.
var world
var kind := ""
var mine := true
var vel := Vector2.ZERO
var dmg := 0.0
var ramp := "foam"
var t := 0.0
var life := 1.0
var what := ""; var much := 0.0
var had: Array = []
var to = null
var from := Vector2.ZERO

static func _make(w, k: String, at: Vector2, d: Dictionary) -> KnackBit:
	var b := KnackBit.new(); b.world = w; b.kind = k; b.position = at; b.from = at
	for q in d: b.set(q, d[q])
	(w.floor_fx if k == "crack" else w.ents).add_child(b); return b
static func _both(w, k: String, at: Vector2, d: Dictionary) -> KnackBit:
	var s := d.duplicate(); s.erase("to"); s.erase("dmg"); s["mine"] = false
	if d.has("to"): s["from"] = at; s["goal"] = d.to.position
	Net.show("bit", at, [k, s]); return _make(w, k, at, d)
static func wind(w, at: Vector2, dir: Vector2, dmg_: float, ramp_: String, far: float, what_: String, much_: float) -> void: _both(w, "wind", at, {"vel": dir.normalized() * 260.0, "dmg": dmg_, "ramp": ramp_, "life": far / 260.0, "what": what_, "much": much_}); Sfx.play("swing2", 0.4, 0.3)
static func shard(w, at: Vector2, c, dmg_: float) -> void: _both(w, "shard", at, {"to": c, "dmg": dmg_, "ramp": "crystal_pink", "life": 0.22})
static func crack(w, at: Vector2, wait: float, dmg_: float) -> void: _both(w, "crack", at, {"t": -wait, "dmg": dmg_, "life": 0.05})
static func bud(w, at: Vector2, heal: bool) -> void: _both(w, "bud", at, {"life": 12.0, "much": 1.0 if heal else 0.0})
var goal := Vector2.ZERO

func _process(dt: float) -> void:
	if world == null or world.freeze > 0.0 or (world.hud != null and world.hud.window_open() and not Net.on): return
	t += dt; queue_redraw()
	match kind:
		"wind":
			var was := position; position += vel * dt
			if world.blocked(position, true): t = life
			if mine:
				for c in world.creatures:
					if HurtShape.hittable(c) and not had.has(c) and (c.position.distance_to(position) < c.radius + 13.0 or (absf(c.position.x - position.x) < 200.0 and absf(c.position.y - position.y) < 200.0 and HurtShape.meets(c, was + Vector2(0, -8), position + Vector2(0, -8), 9.0) <= 1.0)):
						had.append(c); c.take_hit(dmg, vel.normalized() * 100.0, false, G.lead_element()); if what != "" and is_instance_valid(c): c.afflict(what, much)
		"shard":
			if is_instance_valid(to): goal = to.mid()
			position = from.lerp(goal, clampf(t / life, 0.0, 1.0))
			if t >= life and mine and is_instance_valid(to) and to.state != Creature.S_DEAD: to.take_hit(dmg, Vector2.ZERO, false, "crystal")
		"crack":
			if t >= 0.0 and had.is_empty():
				had.append(1); Net.hushed += 1; FxSheet.blast(world, position, 24.0, "earth"); FxSheet.play(world.fx_root, "rubble", position, FxDraw.ground_ramp(world, position)); Sfx.src = position; Sfx.play("thud", 0.6); Sfx.src = Vector2.INF; Net.hushed -= 1
				if mine: for c in HurtShape.within(world, position, 20.0): c.take_hit(dmg, Vector2.UP * 60.0, false, "earth")
		"bud":
			var p = world.player
			if mine and t > 0.4 and p.position.distance_to(position) < 18.0:
				p.mana = minf(G.max_mana(), p.mana + 12.0); if much > 0.0: p.hp = minf(G.max_hp(), p.hp + G.max_hp() * 0.03)
				Net.air_on(Net.HERO); world.puff(position + Vector2(0, -6), 10, Color("8af0e0"), 16.0, 0.5); Sfx.play("pickup", 0.6); Net.air_off(); t = life
			elif not mine and t > 0.4 and world.players_here().any(func(q): return q.position.distance_to(position) < 18.0): t = life
	if t >= life: queue_free()

func _draw() -> void:
	var ci := get_canvas_item(); FxDraw.snap_origin(ci, self); var k := clampf(t / life, 0.0, 1.0)
	match kind:
		"wind":
			var a := vel.angle(); var o := Vector2(0, -9)
			for q in [[13.0, 4, 1, 0.8], [13.0, 2, 4, 1.0], [9.0, 1, 3, 0.7]]: FxDraw.ring(ci, o - vel.normalized() * (14.0 - float(q[0])), float(q[0]), float(q[0]) * 0.9, int(q[1]), FxDraw.c(ramp, int(q[2]), float(q[3]) * (1.0 - k * 0.7)), a - 1.0, a + 1.0)
		"shard":
			var d := (goal - from).normalized() if goal.distance_to(from) > 1.0 else Vector2.RIGHT; FxDraw.streak(ci, -d * 10.0, d * 4.0, 1.0, 4.0, FxDraw.c(ramp, 1)); FxDraw.streak(ci, -d * 7.0, d * 3.0, 1.0, 2.0, FxDraw.c(ramp, 4))
		"bud":
			var y := roundf(sin(t * 4.0)); var g := 0.6 + 0.4 * sin(t * 5.0); if t > life - 2.0 and int(t * 8.0) % 2 == 0: return
			FxDraw.ring(ci, Vector2(0, -8 + y), 10, 10, 1, FxDraw.c("magic_teal", 3, 0.4 * g)); draw_rect(Rect2(-2, -4, 4, 6), Color("1a1220")); draw_rect(Rect2(-1, -4, 2, 5), FxDraw.c("leaf", 2))
			for q in [[6.0, 1, "shadow", 0], [5.0, 0, "magic_teal", 1], [4.0, 0, "magic_teal", 2], [2.0, -1, "magic_teal", 4]]: FxDraw.disc(ci, Vector2(-1.0 if float(q[0]) < 3.0 else 0.0, -8 + y + int(q[1])), float(q[0]), float(q[0]), FxDraw.c(String(q[2]), int(q[3])))
