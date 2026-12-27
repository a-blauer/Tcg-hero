class_name Projectile
extends Node2D
var world
var vel := Vector2.ZERO
var dmg := 1.0
var friendly := false
var pierce := false
var big := false              # 1.11.0: a charged crossbow's heavy bolt
var skips := 0
var life := 2.2
var tex := "fx/orb"
var col := Color.WHITE
var source = null
var hit := []
var spr: Sprite2D
var trail := 0.0
var fight = null              # 1.7.0: fired in a boss's fight: what stands in the arena stops it
var shown := false            # playing together: another game's shot, shown here; it strikes nothing
## 0.88.0: an enemy's shot is drawn as what it is (ShotLook): an arrow, a glob of venom, a tumbling rock, a flame. Its trail and the way it
## breaks on whatever it meets are drawn here too, in whole pixels. How it flies and what it hits are exactly as before.
## 0.92.0: in the palette's colours and on the art's own pixels (FxDraw): trails and debris step down their colour and shrink instead of
## going see-through; a shot of fire, light or spirit carries a small light and flashes where it breaks; its contact shadow is drawn
## at its size (FxDraw.shadow), not a blob shrunk to fit; and the hero's crossbow bolt is drawn at its angle, not a sprite turned on screen.
var look := ""
var alt := 0                  # 0.88.0: which of a look's colorings (autumn leaves come in three)
var age := 0.0
var turn := 0.0               # 0.88.0: how far a tumbling shot has turned
var dying := -1.0             # 0.88.0: it has struck: what is left is its impact, playing out where it struck
var bits := []                # 0.88.0: trail and debris, in world space: [pos, vel, life, life0, color, size, gravity, kind]
var ghost := {}               # 0.88.0: what is left of the shot itself after it struck: an arrow falling, a fish flopping
const LIFT := 8.0             # an enemy's shot flies at shoulder height
const UP := Vector2(0, -4)    # 1.23.0: and a hero's bolt is drawn this much above where it flies
var first := Vector2.INF      # where its first step is measured from: the chest of whoever shot it, so that someone right against him is hit too
var brushed := -1             # the plant it last went through
## 0.92.0: the shots that give off light, and its colour (palette ramp:step).
const GLOW := {"flame": "fire:3", "candle": "light_warm:1", "fireball": "fire:3", "magma": "lava:3", "spark": "magic_gold:3", "glint": "magic_pink:3",
	"beam": "magic_pink:3", "wisp": "magic_violet:3", "spirit": "magic_teal:3", "glowspores": "magic_gold:2", "crystal": "magic_pink:2"}
var lamp: LightSpot = null

func _ready() -> void:
	if look != "" and not friendly:                                   # 0.88.0: drawn as itself; the old ball is only for a shot that has no look
		if not ShotLook.LOOKS.has(look): look = "wisp"
		var L: Dictionary = ShotLook.LOOKS[look]; turn = randf() * TAU; alt = randi() % (1 + L.get("alts", []).size()); age = randf() * 2.0
		var sh := Sprite2D.new(); sh.texture = FxDraw.shadow(32.0 * float(L.get("shadow", 0.3))); sh.z_as_relative = false; sh.z_index = -1; add_child(sh); z_index = 2      # 1.22.0: over the crowns of trees and whatever else stands about: you see every shot that is coming
		if GLOW.has(look): lamp = FxDraw.glow(self, Vector2(0, -LIFT), ShotLook.col(String(GLOW[look])), 0.45, 0.7)
		return
	if friendly and tex != "fx/orb": return                           # 0.92.0: the bolt is drawn at its angle in _draw (FxSprites.turned)
	spr = Sprite2D.new(); spr.texture = DB.t(tex); spr.modulate = col; spr.position = Vector2(0, -8 if not friendly else 0); add_child(spr)
	if not friendly:
		var sh := Sprite2D.new(); sh.texture = FxDraw.shadow(10.0); sh.z_index = -1; add_child(sh)

func _physics_process(dt: float) -> void:
	var was_src := Sfx.src; Sfx.src = global_position; _fly(dt); Sfx.src = was_src      # what it sounds like depends on how far off it is (Sfx.src)
func _fly(dt: float) -> void:
	if world.freeze > 0.0 or (world.hud.window_open() and not Net.on): return
	if look != "": _tick_bits(dt)
	if dying >= 0.0:
		dying += dt
		if dying > 1.2 or (bits.is_empty() and ghost.is_empty()): queue_free()
		return
	var from := first if first != Vector2.INF else position; first = Vector2.INF; life -= dt; position += vel * dt; trail -= dt
	if look != "": age += dt; turn += dt * float(ShotLook.LOOKS[look].get("spin", 0.0)) * (1.0 if vel.x >= 0.0 else -1.0); _trail()
	elif trail <= 0.0: trail = 0.05 if not big else 0.015; world.puff(position + Vector2(0, -8 if not friendly else 0), 1, col if not friendly else (Color("ffd070") if big else Color("fff6d0")), 2.0, 0.2 if not big else 0.3)
	var over := Vector2(0, 9 if friendly else 0); var met: Array = world.shot_meets(from + over, position + over)      # a bolt flies at shoulder height: what stops it is what stands on the ground beneath it. 1.23.0: a trunk or a rock stops anyone's shot, and nothing soft stops any
	if friendly:                                                      # 1.23.0: whoever its picture meets on the way, nearest first
		for q in HurtShape.along(world, from + UP, position + UP, 1.5 if not big else 3.0):
			var c = q[1]
			if hit.has(c): continue
			if not met.is_empty() and float(q[0]) > float(met[0]): break
			hit.append(c); var at: Vector2 = from.lerp(position, float(q[0])) + vel.normalized() * 3.0
			if not shown: world.player.touch_at = at + UP; world.player.bolt_hit(c, dmg, vel.normalized(), big); world.player.touch_at = Vector2.INF      # (another hero's bolt flies and stops here as it does for them, and strikes nothing)
			if skips > 0:                                              # 1.9.0: Skipping Bolt: on to whoever else is near
				skips -= 1; var nx: Array = world.creatures.filter(func(o): return HurtShape.hittable(o) and not hit.has(o) and o.position.distance_to(position) < 130.0)
				nx.sort_custom(func(x, y): return x.position.distance_to(position) < y.position.distance_to(position))
				if not nx.is_empty(): position = at; vel = (nx[0].mid() - UP - position).normalized() * vel.length(); life = 1.0; return
			if not pierce: position = at; HeroShot.lodge(world, c, at + UP, vel.angle(), tex); queue_free(); return
	if not met.is_empty():
		position = from.lerp(position, float(met[0]))
		if friendly and not shown: world.shot_strikes(int(met[1]))    # 0.94.0: you can chop and mine with a crossbow
		_pop(); return
	if life <= 0.0 or (fight != null and (fight.blocks(position) or not fight.inside(position, 0.99))) or world.blocked(position + over, true): _pop(life <= 0.0); return
	if friendly: brushed = HeroShot.brush(world, position + over, vel, brushed)
	else:                                                              # 1.9.0: every game has this shot, and each settles whether it found its own hero: what you see miss you, misses you
		for p in world.players_here():
			if not p.dead and p.position.distance_to(position) < 7.0:
				if p != world.player: _pop(); return
				var avoided: bool = p.take_hit(dmg, position - vel.normalized() * 6.0, source)
				if p.iframes > 0.0 and avoided and p.state == Player.DASH: return
				_pop(); return

func _pop(spent := false) -> void:
	if look == "":
		world.puff(position + Vector2(0, -8 if not friendly else 0), 4, col if not friendly else Color("e8dcc0"), 8.0, 0.25); queue_free(); return
	dying = 0.0; z_index = 3; _impact(spent)                           # 0.88.0: drawn over whoever it struck
	for ch in get_children(): ch.queue_free()                         # its shadow (and its light) go with it
	lamp = null
	if GLOW.has(look): FxDraw.flash(world.fx_root, position + Vector2(0, -LIFT), ShotLook.col(String(GLOW[look])), 0.7 if spent else 0.9, 0.3, 1.0)      # 0.92.0: it lights what it strikes, for a moment

# ------------------------------------------------------------------ 0.88.0: drawing
func _process(_dt: float) -> void:
	if look != "" or (friendly and tex != "fx/orb"): queue_redraw()

func _draw() -> void:
	var ci := get_canvas_item(); FxDraw.snap_origin(ci, self)
	if look == "":
		if friendly and tex != "fx/orb": draw_set_transform(global_position.round() - global_position + Vector2(0, -4))      # 1.12.0: level with the crossbow that sent it
		if friendly and tex != "fx/orb":                              # 0.92.0: the bolt, drawn at its angle
			if big:                                                     # 1.11.0: a heavy bolt: a streak of gold behind it
				var b0 := -vel.normalized(); for k in 3: FxDraw.streak(ci, b0 * (34.0 - k * 9.0), Vector2.ZERO, 1.0, 5.0 - k, FxDraw.ramp("magic_gold")[clampi(3 + k, 0, FxDraw.ramp("magic_gold").size() - 1)])
			var bt := FxSprites.turned(tex, vel.angle()); draw_texture(bt, (-bt.get_size() * 0.5).round())
		return
	var L: Dictionary = ShotLook.LOOKS[look]
	if under != null: RenderingServer.canvas_item_clear(under.get_canvas_item()); FxDraw.snap_origin(under.get_canvas_item(), under)
	for b in bits: _draw_bit(b)
	if dying < 0.0:
		var mode := String(L.get("mode", "dir")); var ang := turn if mode == "spin" else vel.angle()
		var fr := int(age * float(L.get("fps", 10.0)))
		var tx: ImageTexture = ShotLook.body(look, ang, fr, alt); var s := tx.get_size()
		draw_texture(tx, (-s * 0.5 + Vector2(0, -LIFT + _bob())).round())
	elif not ghost.is_empty():
		var k: float = clampf(dying / float(ghost.dur), 0.0, 1.0); var ease := 1.0 - pow(1.0 - minf(1.0, k * 1.6), 2.0)
		var tx2: ImageTexture = ShotLook.body(look, float(ghost.ang) + float(ghost.get("spin", 0.0)) * ease, int(ghost.fr), alt); var s2 := tx2.get_size()
		var h: float = float(ghost.h0) * (1.0 - ease) + (absf(sin(k * PI * 3.0)) * 4.0 * (1.0 - k) if look == "fish" else 0.0)      # it drops to the ground, turning over; a fish flops as it lands
		var gone := clampf((dying - float(ghost.dur) * 0.6) / (float(ghost.dur) * 0.4), 0.0, 1.0)
		if gone < 1.0 and (gone < 0.5 or int(dying * 30.0) % 2 == 0):  # 0.92.0: it blinks out where it fell, never half see-through
			draw_texture(tx2, (-s2 * 0.5 + Vector2(ghost.off) * ease - Vector2(0, h)).round())
		if dying > float(ghost.dur): ghost = {}

func _bob() -> float:
	## A drifting cloud rises and sinks as it goes; a bubble bobs. Everything else flies level.
	if look in ["spores", "glowspores", "moldspores", "dust", "bubble"]: return roundf(sin(age * 7.0) * 1.0)
	return 0.0

func _tone(c: Color, k: float) -> Color:
	## 0.92.0: a bit's colour at age k (0 new, 1 gone): down its own ramp in whole steps. A see-through bit (smoke, mist) keeps its own
	## colour and thins in two steps instead: smoke does not darken as it goes.
	if c.a < 0.99: return Color(FxDraw.snap(Color(c.r, c.g, c.b)), c.a * (1.0 if k < 0.55 else 0.55))
	var ch := FxDraw.fade(Color(c.r, c.g, c.b)); return ch[clampi(int(k * ch.size()), 0, ch.size() - 1)]
func _px(p: Vector2, c: Color, s := 1) -> void: FxDraw.px(get_canvas_item(), p - global_position, c, maxi(1, s))
func _disc(p: Vector2, r: float, c: Color, squash := 1.0) -> void:
	## A filled circle (or a flattened one, lying on the ground) in whole pixels.
	FxDraw.disc(get_canvas_item(), p - global_position, r, r * squash, c)
var under: Node2D               # 0.88.0: what lies on the ground (a splash, a puddle) is drawn here, under the figures, as SkillFx does
func _pool(p: Vector2, r: float, c: Color) -> void:
	if under == null:
		under = Node2D.new(); world.floor_fx.add_child(under)
	FxDraw.disc(under.get_canvas_item(), p, r, r * 0.45, c)
func _exit_tree() -> void:
	if under != null and is_instance_valid(under): under.queue_free()
func _circ(p: Vector2, r: float, c: Color, squash := 1.0) -> void:
	if r >= 1.0: FxDraw.ring(get_canvas_item(), p - global_position, r, r * squash, 1, c)

func _draw_bit(b: Array) -> void:
	var k: float = 1.0 - float(b[2]) / float(b[3]); var c: Color = _tone(b[4], k); var s: float = b[5]
	match int(b[7]):
		0: _px(b[0], c, int(s) if k < 0.6 else 1)                                                 # a speck
		1: var r := s * (0.6 + 0.5 * k) * (1.0 if k < 0.7 else (1.0 - k) / 0.3); if r >= 0.5: _disc(b[0], r, c)      # a puff that swells, then shrinks away
		2: _circ(b[0], s * (0.25 + k), c, 0.55)                                                    # a ring going out over the ground
		3:                                                                                          # a jag of lightning
			if k > 0.75: return
			var a: Vector2 = b[0]; var d: Vector2 = b[1].normalized() if b[1] != Vector2.ZERO else Vector2.RIGHT
			var m := a + d * s * 0.5 + d.orthogonal() * s * 0.3; var e := a + d * s
			FxDraw.line(get_canvas_item(), a - global_position, m - global_position, c); FxDraw.line(get_canvas_item(), m - global_position, e - global_position, c)
		4: if k < 0.92: var pc: Color = b[4]; _pool(b[0], s * (1.0 - 0.55 * k), Color(FxDraw.snap(Color(pc.r, pc.g, pc.b)), 0.85 if k < 0.6 else 0.5))      # a splash lying on the ground, under whoever stands in it: it soaks away, it does not darken
		5: _circ(b[0], s * (0.3 + k), c)                                                             # a ring in the air: a sound, a flash
		6:                                                                                          # a strand of web or a crack, from where it struck
			var a2: Vector2 = b[0]; var e2: Vector2 = a2 + b[1] * 0.1 * minf(1.0, k * 4.0)
			FxDraw.line(get_canvas_item(), a2 - global_position, e2 - global_position, c)
		8: var r8 := s * (1.0 - k * 0.8); if r8 >= 0.5: _disc(b[0], r8, c)                            # a flash or a tongue of flame: bright, and shrinking away
		7: var sw := roundf(sin(float(b[2]) * 14.0) * 1.5); _px(b[0] + Vector2(sw, 0), c, int(s)); _px(b[0] + Vector2(sw + (1 if sw > 0 else -1), -1), FxDraw.dark_of(c, 1), 1)      # a leaf or feather, rocking as it falls

func _bit(p: Vector2, v: Vector2, lf: float, c: Color, s := 1.0, g := 0.0, kind := 0) -> void: bits.append([p, v, lf, lf, c, s, g, kind])

func _tick_bits(dt: float) -> void:
	for i in range(bits.size() - 1, -1, -1):
		var b: Array = bits[i]; b[2] = float(b[2]) - dt
		if float(b[2]) <= 0.0: bits.remove_at(i); continue
		if int(b[7]) in [3, 6]: continue                                # a jag or a strand stays where it was drawn
		b[1] = Vector2(b[1]) + Vector2(0, float(b[6]) * dt); b[0] = Vector2(b[0]) + Vector2(b[1]) * dt
		if int(b[7]) == 7: b[1] = Vector2(b[1]) * (1.0 - 3.0 * dt)      # a leaf drifts: what was thrown slows in the air

# ------------------------------------------------------------------ 0.88.0: trails
func _trail() -> void:
	var kind := String(ShotLook.LOOKS[look].get("trail", ""))
	if kind == "" or trail > 0.0: return
	var c: Array = ShotLook.pal(look, alt); var at := position + Vector2(0, -LIFT); var back := -vel.normalized(); var r := func(a: float) -> Vector2: return Vector2(randf_range(-a, a), randf_range(-a, a))
	match kind:
		"streak": trail = 0.03; _bit(at + back * 7.0, Vector2.ZERO, 0.09, Color("e4f6fa"))                                       # the air it cuts
		"drip": trail = 0.07; _bit(at + back * 4.0 + r.call(1.5), back * 8.0, 0.35, c[3] if look == "stinger" else c[1], 1.0, 70.0)                            # drops falling from it
		"ember":
			trail = 0.03; _bit(at + back * 5.0 + r.call(2.0), back * 18.0 + Vector2(0, -22) + r.call(8.0), 0.35, [c[0], c[1], FxDraw.c("fire", 4)][randi() % 3], 1.0, -20.0)
			if randf() < 0.3: _bit(at + back * 9.0, Vector2(0, -10), 0.35, FxDraw.c("neutral", 4, 0.35), 1.2, 0.0, 1)       # and a little smoke
		"wax":                                                                                                                  # wax dripping off a candle flame
			trail = 0.05; _bit(at + back * 4.0 + r.call(1.0), back * 6.0, 0.45, FxDraw.c("cloth_white", 3), 1.0, 90.0)
			if randf() < 0.3: _bit(at + back * 8.0, Vector2(0, -12), 0.35, FxDraw.c("neutral", 4, 0.35), 1.0, 0.0, 1)
		"frost":                                                                                                                # cold mist, and a fleck of snow now and then
			trail = 0.035
			if randf() < 0.5: _bit(at + back * 5.0 + r.call(2.0), back * 6.0 + r.call(4.0), 0.35, Color(c[1], 0.45), 1.0, -6.0, 1)
			else: _bit(at + back * 4.0 + r.call(3.0), r.call(6.0), 0.45, FxDraw.c("foam", 2), 1.0, 14.0)
		"crackle": trail = 0.04; _bit(at + r.call(2.0), Vector2.RIGHT.rotated(randf() * TAU), 0.09, c[2], 4.0 + randf() * 3.0, 0.0, 3)
		"smoke": trail = 0.035; _bit(at + back * 6.0 + r.call(1.5), back * 10.0 + Vector2(0, -6), 0.4, ShotLook.line_col(look) if randf() < 0.4 else Color(c[0], 0.8), 1.4, 0.0, 1)
		"spore": trail = 0.08; _bit(at + r.call(3.0), r.call(5.0) + Vector2(0, -3), 0.7, c[2], 1.0, 0.0)
		"glitter": trail = 0.05; _bit(at + back * 4.0 + r.call(3.0), r.call(4.0), 0.3, [c[0], c[1], FxDraw.c("foam", 2)][randi() % 3], 1.0, 0.0)
		"dust": trail = 0.08; _bit(position + back * 4.0 + r.call(2.0), Vector2(0, -6) + r.call(4.0), 0.4, Color(c[2] if c.size() > 2 else c[0], 0.55), 1.2, 0.0, 1)
		"bubbles": trail = 0.12; _bit(at + back * 5.0 + r.call(2.0), Vector2(0, -8), 0.45, c[0], 1.0, 0.0)
		"petals": trail = 0.16; _bit(at + r.call(3.0), back * 10.0, 0.6, c[0], 1.0, 18.0, 7)
		"feather": trail = 0.2; _bit(at + back * 3.0, back * 8.0, 0.6, c[1], 1.0, 14.0, 7)
		"thread": trail = 0.03; _bit(at + back * 4.0, Vector2.ZERO, 0.22, c[0])
		"rope": trail = 0.02; _bit(at + back * 9.0 + Vector2(0, sin(age * 30.0) * 0.8), Vector2(0, 10), 0.14, FxDraw.c("straw", 2))          # the harpoon's line, paying out behind it

# ------------------------------------------------------------------ 0.88.0: impacts
func _impact(spent: bool) -> void:
	## How it breaks on what it meets. A shot that simply ran out of flight ends the same way, smaller: an arrow drops, a flame gutters.
	var c: Array = ShotLook.pal(look, alt); var L: Dictionary = ShotLook.LOOKS[look]; var at := position + Vector2(0, -LIFT); var fwd := vel.normalized(); var n := 0.6 if spent else 1.0
	var out := func(sp: float) -> Vector2: return Vector2.RIGHT.rotated(randf() * TAU) * sp * randf_range(0.4, 1.0)
	var up := func(sp: float) -> Vector2: return Vector2(randf_range(-1.0, 1.0) * sp, -randf_range(0.5, 1.2) * sp) - fwd * sp * 0.5
	var ground := position + Vector2(0, 1); var ang := turn if String(L.get("mode", "dir")) == "spin" else vel.angle()      # the way it was pointing as it struck
	var white := FxDraw.c("foam", 2); var lc := ShotLook.line_col(look)
	match look:                                                     # 1.7.0: fire bursts and slime splats, drawn
		"flame", "candle", "fireball", "magma":
			FxSheet.play(world.fx_root, "boom_s_smoke", at + Vector2(0, -3), "soot"); FxSheet.play(world.fx_root, "boom_s", at, "fire", {"world": world})
		"spark", "glint", "beam", "wisp", "spirit", "crystal": FxSheet.play(world.fx_root, "burst", at, String(GLOW[look]).split(":")[0], {"world": world})
	if String(L.get("hit", "")) == "splash" and not spent: FxSheet.play(world.floor_fx, "splat", position, FxDraw.near_ramp(c[0]), {"flip": vel.x < 0.0})
	match String(L.get("hit", "")):
		"stick":                                                       # it glances off, turning over as it drops, and a splinter or two flies
			ghost = {"ang": ang, "spin": randf_range(1.4, 2.2) * (1.0 if randf() < 0.5 else -1.0), "fr": 0, "h0": LIFT, "off": -fwd * 9.0 + Vector2(randf_range(-3, 3), 0), "dur": 0.5}
			_bit(at, Vector2.ZERO, 0.1, white, 2.0, 0.0, 1)
			for i in int(4 * n): _bit(at, up.call(55.0), 0.35, c[i % mini(2, c.size())], 1.0, 220.0)
			if look == "stinger":
				for i in 5: _bit(at, up.call(40.0), 0.4, c[3], 1.0 if i % 2 else 2.0, 170.0)
		"splash":                                                      # a burst of drops thrown up and out, and a splash spreading on the ground under it
			_bit(at, Vector2.ZERO, 0.16, c[0], 3.5, 0.0, 8)
			for i in int(12 * n): _bit(at + out.call(2.0), up.call(70.0), randf_range(0.35, 0.55), c[0] if i % 3 else c[1], 1.0 if i % 2 else 2.0, 240.0)
			_bit(ground, Vector2.ZERO, 0.9, c[1], 6.0 * n + 2.0, 0.0, 4); _bit(ground, Vector2.ZERO, 0.7, c[0], 4.0 * n + 1.0, 0.0, 4)
		"pop":                                                         # a bubble bursts: a ring flicks out and fine drops scatter
			_bit(at, Vector2.ZERO, 0.25, c[0], 5.0, 0.0, 5); _bit(at, Vector2.ZERO, 0.12, white, 2.5, 0.0, 1)
			for i in int(9 * n): _bit(at, out.call(65.0), 0.35, c[1] if i % 2 else c[0], 1.0, 90.0)
			_bit(ground, Vector2.ZERO, 0.6, c[1], 4.0 * n, 0.0, 4)
		"flop":                                                        # the fish slaps into you, falls and flops, and is gone
			ghost = {"ang": ang, "spin": 5.0, "fr": 0, "h0": LIFT, "off": -fwd * 7.0, "dur": 0.75}
			for i in int(8 * n): _bit(at, up.call(55.0), 0.45, FxDraw.c("crystal_blue", 3) if i % 2 else white, 1.0, 200.0)
			_bit(ground - fwd * 7.0, Vector2.ZERO, 0.8, FxDraw.c("water", 5), 4.0, 0.0, 4)
		"chips":                                                       # it breaks apart: chunks flying out and falling, and a puff of dust
			_bit(at, Vector2.ZERO, 0.1, white, 2.5, 0.0, 8)
			for i in int(12 * n): _bit(at, up.call(80.0), randf_range(0.4, 0.6), c[i % mini(3, c.size())], 2.0 if i % 2 == 0 else 1.0, 260.0)
			for i in int(3 * n) + 1: _bit(at, up.call(50.0), randf_range(0.5, 0.65), c[0], 3.0, 230.0)          # and a few bigger pieces of it
			for i in int(4 * n): _bit(ground + Vector2(randf_range(-5, 5), -2), Vector2(randf_range(-16, 16), -10), 0.7, Color(c[c.size() - 1] if look in ["rock", "stone"] else c[0], 0.55), 2.5, 0.0, 1)
		"shatter", "glass":                                            # ice and crystal and glass: a flash, bright splinters every way, and for ice a breath of cold
			_bit(at, Vector2.ZERO, 0.16, white, 3.0, 0.0, 8)
			for i in int(12 * n): _bit(at, out.call(85.0), randf_range(0.3, 0.45), [c[0], c[1], white][i % 3], 2.0 if i % 3 == 0 else 1.0, 150.0)
			if look in ["ice", "snowflake"]:
				for i in 4: _bit(at + out.call(4.0), out.call(8.0), 0.7, Color(c[1], 0.5), 2.0, -6.0, 1)
			if String(L.hit) == "glass": _bit(ground, Vector2.ZERO, 1.0, c[1], 7.0 * n + 1.0, 0.0, 4); _bit(ground, Vector2.ZERO, 0.8, c[1].lightened(0.3), 4.0 * n + 1.0, 0.0, 4)
		"flare":                                                       # fire: a white flash, tongues of flame bursting out, embers flung up, and smoke
			_bit(at, Vector2.ZERO, 0.12, c[2], 4.5, 0.0, 8)
			for i in int(5 * n) + 1: _bit(at + out.call(3.0), out.call(30.0) + Vector2(0, -12), randf_range(0.22, 0.32), c[0] if i % 2 else c[1], randf_range(2.0, 3.0), -20.0, 8)
			for i in int(12 * n): _bit(at, up.call(60.0), randf_range(0.35, 0.6), [c[0], c[1], c[2]][i % 3], 1.0, -40.0)
			for i in int(3 * n): _bit(at + out.call(4.0), Vector2(randf_range(-6, 6), -16), 0.6, FxDraw.c("neutral", 4, 0.4), 2.0, 0.0, 1)
		"zap":                                                         # lightning: jags out from the point, a flash and flying sparks
			_bit(at, Vector2.ZERO, 0.12, white, 3.5, 0.0, 8)
			for i in int(6 * n): _bit(at, Vector2.RIGHT.rotated(i * TAU / 6.0 + randf()), 0.22, c[2] if i % 2 else c[0], 8.0 + randf() * 6.0, 0.0, 3)
			for i in int(8 * n): _bit(at, out.call(80.0), 0.3, c[1], 1.0, 0.0)
		"fade":                                                        # a wisp comes apart: a ring of its glow, and smoke that curls up and thins
			_bit(at, Vector2.ZERO, 0.3, lc, 6.0, 0.0, 5); _bit(at, Vector2.ZERO, 0.18, c[1], 3.0, 0.0, 8)
			for i in int(8 * n): _bit(at + out.call(3.0), out.call(26.0) + Vector2(0, -12), randf_range(0.45, 0.7), lc if i % 2 else Color(c[0], 0.85), 2.0, -8.0, 1)
		"cloud":                                                       # a cloud bursts into a bigger, thinner one that hangs a moment and settles
			for i in int(6 * n) + 1: _bit(at + out.call(4.0), out.call(14.0), randf_range(0.6, 0.9), Color(c[0], 0.7), 3.0, -4.0, 1)
			for i in int(8 * n): _bit(at, out.call(30.0), 0.7, c[c.size() - 1] if look != "gust" else c[1], 1.0, 12.0)
		"ring":                                                        # a sound ends in rings going out
			_bit(at, Vector2.ZERO, 0.3, c[0], 7.0, 0.0, 5); _bit(at, Vector2.ZERO, 0.45, c[1], 11.0 * n, 0.0, 5); _bit(at, Vector2.ZERO, 0.6, c[1], 15.0 * n, 0.0, 5)
		"flutter":                                                     # leaves, petals, feathers: it strikes, and pieces float down rocking
			for i in int(5 * n) + 1: _bit(at + out.call(3.0), up.call(35.0), randf_range(0.7, 1.0), [c[0], c[1]][i % 2], 2.0, 40.0, 7)
			ghost = {"ang": ang, "spin": 2.5, "fr": 0, "h0": LIFT, "off": -fwd * 6.0 + Vector2(0, 2), "dur": 0.7}
		"webs":                                                        # silk spatters out in strands, and hangs a moment
			for i in int(8 * n): _bit(at, Vector2.RIGHT.rotated(i * TAU / 8.0 + randf_range(-0.2, 0.2)) * randf_range(60.0, 100.0), 0.6, c[0], 1.0, 0.0, 6)
			_bit(at, Vector2.ZERO, 0.4, c[1], 3.0, 0.0, 5); _bit(at, Vector2.ZERO, 0.5, c[0], 2.0, 0.0, 8)
		"coins":                                                       # it bursts in glints of gold
			_bit(at, Vector2.ZERO, 0.14, FxDraw.c("magic_gold", 4), 3.0, 0.0, 8)
			for i in int(10 * n): _bit(at, up.call(65.0), 0.45, [c[0], c[1], c[2]][i % 3], 2.0 if i % 3 == 0 else 1.0, 180.0)
		"glint":                                                       # light breaking: a flash, a ring and a scatter of glitter
			_bit(at, Vector2.ZERO, 0.16, white, 4.0, 0.0, 8); _bit(at, Vector2.ZERO, 0.3, c[1], 7.0 * n, 0.0, 5)
			for i in int(10 * n): _bit(at, out.call(70.0), 0.35, [c[0], c[1], FxDraw.c("crystal_blue", 3), FxDraw.c("magic_gold", 3)][i % 4], 1.0, 0.0)
