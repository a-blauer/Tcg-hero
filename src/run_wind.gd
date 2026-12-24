class_name RunWind
extends Node2D
## 1.13.2: what shows behind someone who runs. Small puffs of the ground they run on, kicked up at the heels; and, at the full speed that Gathering Speed
## gives, the wind: thin ribbons that lie along the way they have really come, so they bend when the runner turns, thin out from the far end, and now and
## then curl over. Drawn on the ground of the world, under everyone, and by each game for itself (Knacks.look says who runs and who is at full speed).

const SPOTS := [-1.0, 0.45, -0.5, 1.0, 0.05, -0.8, 0.7, -0.2]      # where across the runner each ribbon starts, in turn
var gusts: Array = []           # {pts, off, grow, age, wave, n}
var puffs: Array = []           # [where, its speed, age, life, size, color, lit color]
var turn := 0; var gap := 0.0; var step := 0.0; var foot := 1.0; var dashed := false

func _init() -> void: top_level = true; z_index = -1

func tick(dt: float, at: Vector2, vel: Vector2, running: bool, full: bool, world, dash := false, way := Vector2.ZERO) -> void:
	if dash and not dashed:                                           # pushing off into a dash: a kick of dust out behind
		var tn := tones(world, at); var side := way.orthogonal()
		for i in 9: puffs.append([at + side * randf_range(-6.0, 6.0) - way * randf_range(0.0, 6.0), -way * randf_range(20.0, 70.0) + side * randf_range(-26.0, 26.0) + Vector2(0, randf_range(-16.0, -2.0)), -0.01 * (i % 3), randf_range(0.28, 0.5), randf_range(1.8, 3.8), tn[0], tn[1]])
	dashed = dash
	if gusts.is_empty() and puffs.is_empty() and not running and not full: return
	global_position = Vector2.ZERO; var fast := vel.length() > 30.0; var d := vel.normalized() if fast else Vector2.ZERO; var n := d.orthogonal()
	if running and fast:
		step -= dt
		if step <= 0.0:
			step = 0.15; foot = -foot; var tone := tones(world, at)
			for i in 4 if full else 3: puffs.append([at + n * foot * 3.0 - d * randf_range(2.0, 6.0) + Vector2(0, 1), -d * randf_range(14.0, 34.0) + n * foot * randf_range(-2.0, 12.0) + Vector2(0, randf_range(-14.0, -4.0)), -0.03 * i, randf_range(0.30, 0.46), randf_range(1.6, 3.0), tone[0], tone[1]])
	if full and fast:
		gap -= dt
		if gap <= 0.0:
			gap = randf_range(0.045, 0.075); turn += 1; var side: float = float(SPOTS[turn % SPOTS.size()]) + randf_range(-0.12, 0.12); var wide := lerpf(12.0, 13.0, absf(d.x))
			var off := Vector2(0, -13) + n * side * wide - d * randf_range(3.0, 9.0); var g := {"pts": [], "off": off, "grow": randf_range(0.09, 0.17), "age": 0.0, "wave": randf() * TAU, "n": n * randf_range(0.6, 1.6)}
			if turn % 3 == 0:                                            # its far end curls over
				var s := signf(side) if side != 0.0 else 1.0; var mid: Vector2 = at + off + n * s * 3.6
				for i in 9: var a := -PI * 1.55 * (1.0 - i / 8.0); var r := 1.6 + 2.0 * i / 8.0; g.pts.append(mid + (-n * s * cos(a) + d * sin(a)) * r)
			gusts.append(g)
	for g in gusts:
		g.age += dt
		if float(g.grow) > 0.0 and fast and full: g.grow -= dt; g.pts.append(at + g.off + (g.n as Vector2) * sin(float(g.wave) + float(g.age) * 22.0))
		else:
			g.grow = 0.0
			for i in maxi(1, int(ceilf((g.pts as Array).size() * dt * 7.0))): if not (g.pts as Array).is_empty(): (g.pts as Array).pop_front()
	gusts = gusts.filter(func(g): return float(g.grow) > 0.0 or (g.pts as Array).size() > 1)
	for q in puffs: q[2] += dt; if float(q[2]) > 0.0: q[0] += (q[1] as Vector2) * dt; q[1] = (q[1] as Vector2) * (1.0 - 3.2 * dt)
	puffs = puffs.filter(func(q): return float(q[2]) < float(q[3]))
	queue_redraw()

static func tones(world, at: Vector2) -> Array:
	## The color of the dust: the ground under their feet, dried out and lit. Off grass it is mostly the earth below that comes up.
	var g := Color("a88a62")
	if world != null and not world.gcol.is_empty(): g = world.gcol[clampi(world.ground_at(world.tile_of(at)), 0, world.gcol.size() - 1)]
	if g.h > 0.13 and g.h < 0.5 and g.s > 0.25: g = g.lerp(Color("b09468"), 0.7)
	return [g.lerp(Color("efe6d2"), 0.28), g.lerp(Color("f6f0e2"), 0.55)]

func _draw() -> void:
	var ci := get_canvas_item()
	for q in puffs:
		if float(q[2]) < 0.0: continue
		var k := float(q[2]) / float(q[3]); var r := float(q[4]) * (1.0 + 0.5 * k if k < 0.3 else 1.35 * (1.0 - k)); var p: Vector2 = (q[0] as Vector2).round()
		var a := 0.62 if k < 0.45 else (0.48 if k < 0.75 else 0.32)
		if r < 0.6: FxDraw.px(ci, p, Color(q[5], a)); continue
		FxDraw.disc(ci, p, r, r, Color(q[5], a))
		if r > 1.4: FxDraw.disc(ci, p + Vector2(-1, -1), r * 0.55, r * 0.55, Color(q[6], a))
	for g in gusts:
		var pts: Array = g.pts; var m := pts.size(); if m < 2: continue
		var last := (pts[0] as Vector2).round()
		for i in range(1, m):
			var b := (pts[i] as Vector2).round(); if b == last: continue
			var k := float(i) / (m - 1); FxDraw.line(ci, last, b, FxDraw.c("foam", 0 if k < 0.35 else (1 if k < 0.7 else 2), 0.45 if k < 0.35 else (0.75 if k < 0.7 else 0.95)), 1); last = b
