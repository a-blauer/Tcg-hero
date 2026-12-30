class_name UnderThing
extends Node2D
## 1.8.0: what moves, bursts, falls and is switched underground (drawn in assets/world/under.png by art_src/art180_under.py).
##   roller: a millstone that rolls the length of its gallery, rests, and rolls again. It flattens whoever is in the way, on either side.
##   puff: a puffball. Come near and it swells, then bursts in a cloud that hurts whoever breathes it. A new one grows.
##   icicle: hangs over a spot. Its shadow shows, then it falls. It falls on trolls too.
##   blast: what is left of something that bursts where it falls (FoeHabit).   flame: a patch of fire left by something that burns.
##   glowcap, gravelight: half of a lock (World._switch_use). One is to be woken, the other put out.
var world
var kind := ""
var p := {}                   # its entry in the zone's list of places
var dmg := 10.0
var t := 0.0
var stage := 0
var path: Array[Vector2] = []
var gone := 0.0               # how far along its path the stone is
var whole := 0.0
var struck := {}              # who this roll has already hit
var spr: Sprite2D
var lit: Node
var rest := 6.0
var life0 := 2.4; var mine := true      # (1.9.0: this game's own hero lit it, or is shown it)
static var sheet := {}

static func drop(w, what: String, at: Vector2, hurt_by: float, more := {}) -> UnderThing:
	## 1.9.0: a burst or a patch of fire left where something was. Every game here has one of its own: it hurts the hero of that game, and creatures only where they are run.
	Net.show("thing", at, [what, hurt_by, more]); Net.hushed += 1
	var f := UnderThing.new(); f.world = w; f.kind = what; f.dmg = hurt_by; f.position = at; f.p = more; f.mine = true; w.ents.add_child(f); Net.hushed -= 1; return f

func _ready() -> void:
	if sheet.is_empty(): sheet = JSON.parse_string(FileAccess.get_file_as_string("res://data/under.json"))
	spr = Sprite2D.new(); spr.centered = false; add_child(spr)
	match kind:
		"roller":
			for q in p.path: path.append(Vector2(int(q.x) * 16 + 8, int(q.y) * 16 + 8))
			for i in path.size() - 1: whole += path[i].distance_to(path[i + 1])
			rest = float(p.get("rest", 6.0)); t = rest; position = path[0]; spr.visible = false; off = float(posmod(hash(path[0]), 97)) / 97.0 * (rest + _roll_time())
		"puff": _look("puff", 0)
		"blast": spr.visible = false; t = 0.95; Sfx.play("cry_bloop", 0.6)
		"flame": spr.visible = false; t = float(p.get("long", 2.4)); life0 = t
		"icicle": spr.visible = false; off = float(posmod(hash(position), 97)) / 97.0 * DROP_GAP; y_sort_enabled = false
		"glowcap": _look("glowcap", 1 if on() else 0); _glow(Color(0.55, 1.0, 0.9))
		"gravelight": _look("gravelight", 1 if on() else 0); _glow(Color(0.55, 1.0, 0.6))

func _look(id: String, n: int) -> void:
	var m: Dictionary = sheet[id]; var at: Array = m.at[clampi(n, 0, (m.at as Array).size() - 1)]
	spr.texture = DB.atlas("world/under", Rect2(int(at[0]), int(at[1]), int(m.w), int(m.h))); spr.offset = Vector2(-int(m.w) / 2, -int(m.h) + 4)

func on() -> bool:
	## A glowcap is lit once it has been woken; a grave light burns until it has been put out.
	var done: bool = G.state.poi.has(String(p.get("key", "?"))) or G.state.poi.has(String(p.get("ward", "?")))
	return done if kind == "glowcap" else not done

func _glow(col: Color) -> void:
	was_on = on()
	if on(): lit = world._light(Vector2.ZERO, 1.5, col); lit.get_parent().remove_child(lit); add_child(lit); lit.position = Vector2(0, -20)      # (1.17.0: it was left at the corner of the world, and gave no light here)

var was_on := false
func switched() -> void:
	was_on = on()
	if is_instance_valid(lit): lit.queue_free()
	_look(kind, 1 if on() else 0); _glow(Color(0.55, 1.0, 0.9) if kind == "glowcap" else Color(0.55, 1.0, 0.6))
	world.puff(position + Vector2(0, -24), 12, Color("a8fff0") if kind == "glowcap" else Color("8a94a0"), 18.0, 0.6)

func _still() -> bool: return world == null or world.freeze > 0.0 or (world.hud != null and world.hud.window_open() and not Net.on)

func _hurt(at: Vector2, rx: float, ry: float, amount: float, foes := true, once := false) -> void:
	var pl = world.player; var d: Vector2 = pl.position - at             # (each player is hurt by the one in their own game: it is in the same place in all of them)
	if not pl.dead and not (once and struck.has(pl)) and (d.x * d.x) / (rx * rx) + (d.y * d.y) / (ry * ry) <= 1.0:
		if once: struck[pl] = true
		pl.take_hit(amount, at)
	if not foes or (Net.on and not Net.mine()): return
	for c in world.creatures.duplicate():
		if not is_instance_valid(c) or c.state == Creature.S_DEAD or c.fly or c.lurk or (once and struck.has(c)): continue
		var d2: Vector2 = c.position - at
		if (d2.x * d2.x) / (rx * rx) + (d2.y * d2.y) / (ry * ry) > 1.0: continue
		if once: struck[c] = true
		c.take_hit(amount * 1.6, d2.normalized() * 150.0, false)

func _process(dt: float) -> void:
	if _still(): return
	match kind:
		"roller": _roll(dt)
		"puff": _puff(dt)
		"icicle": _icicle(dt)
		"blast":
			t -= dt; queue_redraw()
			if t <= 0.0:
				var rc := String(p.get("col", "magic_green")); world.puff(position + Vector2(0, -4), 14, FxDraw.c(rc, 3), 34.0, 0.7); FxSheet.both(world, "wave_44", position, rc); Sfx.play("boom", 0.55); world.shake = maxf(world.shake, 1.5); _hurt(position, 38.0, 27.0, dmg); queue_free()
		"flame":
			t -= dt; rest -= dt; queue_redraw()
			if rest > 0.45: rest = 0.0
			if rest <= 0.0 and t > 0.2 and t < life0 - 0.2:
				rest = 0.45
				if not p.get("friend", false): _hurt(position, 11.0, 8.0, dmg, false)
				elif mine:                                              # 1.9.0: the hero's own fire: it burns only what is after them, and once for all games
					for c in world.creatures.duplicate(): if is_instance_valid(c) and c.state != Creature.S_DEAD and not c.fly and c.position.distance_to(position) < c.radius + 11.0: c.take_hit(dmg, Vector2.ZERO, false, "fire")
			if t <= 0.0: queue_free()
		"glowcap", "gravelight":
			if on() != was_on: switched()                                # 1.9.0: someone else has seen to it
			if on(): t += dt; _look(kind, (1 + int(t * 2.0) % 2) if kind == "glowcap" else 1 + int(t * 7.0) % 3)

## 1.9.0: a stone, a spore cap and an icicle keep time by one clock that is the same in every player's game (Net.beat), so all of them see the same stone in the
## same place, and can call out when to run.
var off := 0.0                # where in its round it stands when the clock starts
var turn := -1                # which round it is on
const DROP_GAP := 6.4         # an icicle falls about this often
func _roll_time() -> float: return 40.0 / 90.0 + maxf(0.0, whole - 40.0) / 150.0
func _roll(_dt: float) -> void:
	var one := rest + _roll_time(); var now: float = Net.beat + off; var q := fposmod(now, one); var n := int(floorf(now / one))
	t = rest - q
	if q < rest:
		if stage == 1:                                                  # it has come to the end of its track
			stage = 0; spr.visible = false; position = path[path.size() - 1]; world.puff(position + Vector2(0, -10), 14, Color("b8a48c"), 22.0, 0.6); world.fx("dust", 4, position, 0, Color.WHITE, 16.0, 1.6)
			if position.distance_to(world.player.position) < 260.0: Sfx.play("thud", 0.7); world.shake = maxf(world.shake, 2.0)
		if t <= 0.9 and not spr.visible:                                # it stirs: dust and a rumble before it moves
			spr.visible = true; spr.modulate = Color(1, 1, 1, 0.0); create_tween().tween_property(spr, "modulate:a", 1.0, 0.4); gone = 0.0; position = path[0]; _face(path[1] - path[0]); struck.clear()
			world.fx("dust", 4, position, 0, Color.WHITE, 16.0, 1.4)
			if position.distance_to(world.player.position) < 420.0: Sfx.play("thud", 0.6); G.tip("roller", "A millstone. Get out of its path.")
		if spr.visible: spr.position.x = 1.0 if int(t * 24.0) % 2 == 0 else -1.0
		return
	if stage == 0 or turn != n: stage = 1; turn = n; spr.visible = true; spr.modulate.a = 1.0; spr.position.x = 0.0; struck.clear()
	var was := gone; var u := q - rest; gone = u * 90.0 if u < 40.0 / 90.0 else 40.0 + (u - 40.0 / 90.0) * 150.0
	var left := gone; var i := 0
	while i < path.size() - 1 and left > path[i].distance_to(path[i + 1]): left -= path[i].distance_to(path[i + 1]); i += 1
	if i >= path.size() - 1: return
	var dir := path[i + 1] - path[i]; position = path[i] + dir.normalized() * left; _face(dir)
	if int(gone / 26.0) != int(was / 26.0): world.fx("dust", 4, position - dir.normalized() * 10.0, 0, Color.WHITE, 16.0, 0.8)
	_hurt(position + Vector2(0, -2), 15.0, 11.0, dmg, true, true)

func _face(dir: Vector2) -> void:
	queue_redraw(); var side := absf(dir.x) > absf(dir.y) * 0.8; var n := posmod(int(gone / 5.0) * (1 if (dir.x if side else dir.y) > 0.0 else -1), 4)
	_look("stone_side" if side else "stone_front", n)

func _key() -> String: return "puff_%d_%d" % [int(position.x), int(position.y)]
func _puff(dt: float) -> void:
	## Whole, it breathes; set off, it swells for 0.62 of a second and bursts; its cloud hangs; after fourteen seconds a new one starts, and five later it is whole.
	var u := 99.0
	if Net.marks.has(_key()): u = Net.beat - float(Net.marks[_key()])
	var was := stage; stage = 0 if u > 19.62 or u < 0.0 else (1 if u <= 0.62 else (2 if u <= 14.62 else 3)); t = u if stage != 0 else t + dt
	match stage:
		0:
			_look("puff", int(t * 1.4) % 2); var me = world.player
			if not me.dead and me.position.distance_to(position) < 27.0: burst()
		1:
			if was == 0: Sfx.play("cry_bloop", 0.5)
			_look("puff", 2 if int(t * 14.0) % 2 == 0 else 3)
		2:
			t = u - 0.62
			if was == 1:
				_look("puff", 4); Sfx.play("boom", 0.45); world.shake = maxf(world.shake, 1.5)
				for k in 3: world.puff(position + Vector2(randf_range(-14, 14), randf_range(-12, 4)), 12, [Color("f4e27a"), Color("c9a8ff"), Color("fff6c8")][k], 34.0, 1.6)
				_hurt(position, 40.0, 28.0, dmg)
				if not Net.on or Net.mine():
					for c in world.creatures:
						if is_instance_valid(c) and c.state != Creature.S_DEAD and c.position.distance_to(position) < 40.0: c.afflict("poison", dmg * 0.3)
				queue_redraw()
			elif was != 2: _look("puff", 4)
			if t < 2.4 and int(t / 0.5) != int((t - dt) / 0.5):         # the cloud hangs a while
				world.puff(position + Vector2(randf_range(-22, 22), randf_range(-14, 8)), 6, Color("e8dc8a"), 26.0, 1.2); _hurt(position, 34.0, 24.0, dmg * 0.4, false)
		3: _look("puff", 5)
	if stage in [1, 2]: queue_redraw()

func burst() -> void:
	if kind == "puff" and stage == 0 and not (Net.marks.has(_key()) and Net.beat - float(Net.marks[_key()]) < 19.62): Net.mark(_key()); G.tip("puffball", "Puffballs burst when you come close. They hurt enemies too.")

func _icicle(_dt: float) -> void:
	## Its shadow for most of a second, the fall, the shards. It waits its turn in the round, and a little off it, so a ceiling of them never falls as one.
	var now: float = Net.beat + off; var n := int(floorf(now / DROP_GAP)); var q := fposmod(now, DROP_GAP) - float(posmod(n * 7919 + hash(position), 100)) / 100.0 * 2.6
	var was := stage; stage = 0 if q < 0.0 or q >= 2.75 else (1 if q < 0.95 else (2 if q < 1.15 else 3))
	if stage in [1, 2] and was == 0 and not world._near_any(position, 190.0): stage = 0; return      # no one is there to see
	match stage:
		0:
			if was != 0: spr.visible = false; spr.modulate.a = 1.0; queue_redraw()
		1: t = 0.95 - q; queue_redraw()
		2: t = 1.15 - q; spr.visible = true; _look("icicle", 0); spr.position.y = -150.0 * maxf(0.0, t / 0.2); queue_redraw()
		3:
			t = 2.75 - q; spr.position.y = 0.0
			if was in [1, 2]:
				_look("icicle", 1); spr.visible = true; Sfx.play("rock_hit", 0.6); world.puff(position + Vector2(0, -4), 10, Color("d8f0ff"), 20.0, 0.5); _hurt(position, 14.0, 10.0, dmg); queue_redraw()
				if position.distance_to(world.player.position) < 120.0: G.tip("icicle", "Watch for shadows. Icicles fall on enemies too.")
			if t < 0.4: spr.modulate.a = clampf(t / 0.4, 0.0, 1.0)

func _draw() -> void:
	if kind == "icicle" and stage in [1, 2]:                            # the shadow it throws, growing darker, with a rim you cannot miss
		var k := 1.0 if stage == 2 else 1.0 - t / 0.95; var r := 5.0 + 8.0 * k; draw_set_transform(Vector2.ZERO, 0.0, Vector2(1.0, 0.62))
		draw_circle(Vector2.ZERO, r, Color(0.04, 0.05, 0.12, 0.25 + 0.45 * k)); draw_arc(Vector2.ZERO, r + 1.0, 0.0, TAU, 28, Color(1.0, 0.42, 0.34, 0.45 + 0.5 * k), 1.6)
	elif kind == "blast":                                              # the body swelling, and the reach of it
		var k := 1.0 - t / 0.95; var rc := String(p.get("col", "magic_green")); var ci := get_canvas_item()
		FxDraw.snap_origin(ci, self); FxDraw.disc(ci, Vector2.ZERO, 38.0, 27.0, Color(0.08, 0.05, 0.13, 0.16))      # 1.22.0: as every mark on the ground is drawn now (Telegraphs): a little shade, and a broken edge that closes and brightens just before it goes
		if t <= Creature.CUE: FxDraw.ring(ci, Vector2.ZERO, 38.0, 27.0, 1, Color(1.0, 0.95, 0.84))
		else: for i in 16: FxDraw.ring(ci, Vector2.ZERO, 38.0, 27.0, 1, Color(1.0, 0.56, 0.42, 0.85), i * TAU / 16.0, (i + 0.5 + 0.5 * k) * TAU / 16.0)
		var r := roundf(6.0 + 5.0 * k + (1.0 if int(t * 22.0) % 2 == 0 else 0.0))
		for q in [[1.0, "shadow", 0], [0.0, rc, 1], [-2.0, rc, 2], [-4.0, rc, 3]]: draw_circle(Vector2(-(1.0 - float(q[0])) * 0.4, -r * 0.8), maxf(1.0, r + float(q[0])), FxDraw.c(String(q[1]), int(q[2])))
	elif kind == "flame":
		var f := int(t * 9.0) % 4; var big := 1.0 if t > 0.5 else t / 0.5
		draw_set_transform(Vector2(0, 1), 0.0, Vector2(1.0, 0.4)); draw_circle(Vector2.ZERO, 11.0 * big, FxDraw.c("fire", 1, 0.55)); draw_set_transform(Vector2.ZERO)
		for i in 3:                                                    # three tongues, wide at the foot and drawn in toward the tip, which leans to and fro
			var x: float = -7.0 + i * 7.0; var h := int((float([11, 16, 10][i]) + float((i * 3 + f * 5) % 5)) * big); var lean: float = [-1.0, 0.0, 1.0, 0.0][(f + i) % 4]
			for y in h:
				var k := y / float(maxi(1, h)); var w := roundf(7.0 * (1.0 - k) * (0.55 + 0.45 * sin((1.0 - k) * PI)) + 1.0); var cx := roundf(x + lean * k * 3.0)
				draw_rect(Rect2(cx - floorf(w / 2.0), -y, w, 1), FxDraw.c("fire", 2 if k > 0.72 else 3))
				if k < 0.55 and w > 3.0: draw_rect(Rect2(cx - floorf(w / 4.0), -y, maxf(1.0, floorf(w / 2.0)), 1), FxDraw.c("fire", 4 if k > 0.25 else 5))
	elif kind == "roller" and spr.visible:
		draw_set_transform(Vector2(0, 1), 0.0, Vector2(1.0, 0.45)); draw_circle(Vector2.ZERO, 18.0, Color(0.05, 0.03, 0.06, 0.5))
	elif kind == "puff" and stage == 1:
		draw_set_transform(Vector2(0, -2), 0.0, Vector2(1.0, 0.7)); draw_arc(Vector2.ZERO, 40.0 * minf(1.0, t / 0.5), 0.0, TAU, 40, Color(1.0, 0.42, 0.34, 0.85), 1.6)
