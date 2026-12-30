class_name RingFx
extends Node2D
## 1.7.0: the card table's effects as drawn animations (the same sheets the world plays, FxSheet), run by the table's own clock, so they
## keep to the match speed. Each frame the effects ask for the pictures they need (put) from a pool that is reused. What a card does and
## when it lands is in RingWindow._recipe; this is only how it looks. draw() answers false for a look it leaves to RingWindow._draw_fx.

var pool: Array = []
var used := 0

func begin() -> void: used = 0
func finish() -> void:
	for i in range(used, pool.size()): (pool[i] as FxSheet).visible = false

func put(nm: String, at: Vector2, ramp: String, u: float, more := {}) -> void:
	## A sheet at a point, a fraction u of the way through it (or through frames `from`..`to`, or round and round between them if `spin` gives a time).
	if u < 0.0 or u >= 1.0: return
	if used >= pool.size(): var n := FxSheet.new(); n.set_process(false); add_child(n); pool.append(n)
	var s: FxSheet = pool[used]; used += 1; var I := FxSheet.info(nm); var a := int(more.get("from", 0)); var b := int(more.get("to", int(I[3]) - 1))
	s.fx = nm; s.position = at.round(); s.material = FxSheet.mat(ramp, float(more.get("thin", 1.0))); s.flip = bool(more.get("flip", false)); s.clip = 0; s.visible = true
	s.angle = posmod(int(roundf((more.dir as Vector2).angle() / TAU * int(I[7]))), int(I[7])) if more.has("dir") else 0
	s.frame = a + (int(float(more.spin) * float(I[4])) % (b - a + 1) if more.has("spin") else mini(int(u * (b - a + 1)), b - a)); s.queue_redraw()

static func rnd(sd: int, i: int) -> float: return fposmod(sin(float(sd % 1000) * 12.9898 + float(i) * 78.233) * 43758.5453, 1.0)
static func ramp_of(col: Color) -> String:
	var r := FxDraw.near_ramp(col); return "fire" if r == "ember" else r
static func step(ramp: String, k: float) -> Color: return FxDraw.at(ramp, clampf(1.0 - k, 0.0, 1.0))      # a ramp's colour at age k: bright, then down to dark

func draw(e: Dictionary, c: CanvasItem, u: float, t: float, a: Vector2, b: Vector2, col: Color, sd: int, r: float) -> bool:
	var ci := c.get_canvas_item(); var rp := ramp_of(col); var hot := rp == "fire"
	match String(e.k):
		"orb", "rock":                                                 # a burning ball with its tail coming apart behind it
			var arc := float(e.get("arc", 20.0)); var sz := float(e.get("sz", 4.0)) + 1.0 if e.k == "orb" else 9.0; var tail := "fire" if e.k == "rock" else rp
			for k in range(11, 0, -1):
				var uu := u - k * 0.028
				if uu < 0.0: continue
				var p := RingWindow._arc_pt(a, b, arc, uu) + Vector2(rnd(sd, k) - 0.5, rnd(sd, k + 9) - 0.5) * sz * 0.9 * k / 5.0; var q := sz * (1.0 - k / 13.0); FxDraw.disc(ci, p, q, q, step(tail, 0.18 + k / 13.0))
			var h := RingWindow._arc_pt(a, b, arc, u)
			if e.k == "rock": FxDraw.disc(ci, h, sz + 2.0, sz + 2.0, step("fire", 0.35)); FxDraw.disc(ci, h, sz, sz, FxDraw.c("basalt", 1)); FxDraw.disc(ci, h + Vector2(-2, -2), sz * 0.65, sz * 0.6, FxDraw.c("basalt", 3)); FxDraw.disc(ci, h + Vector2(-3, -4), sz * 0.25, sz * 0.2, FxDraw.c("basalt", 5))
			else: FxDraw.disc(ci, h, sz + 1.0, sz + 1.0, step(rp, 0.3)); FxDraw.disc(ci, h, sz, sz, step(rp, 0.1)); FxDraw.disc(ci, h + Vector2(-1, -1), sz * 0.5, sz * 0.5, Color.WHITE)
		"boom":
			if hot:
				var nm := "boom_s" if r < 16.0 else ("boom" if r < 28.0 else "boom_big")
				put(nm + "_smoke", a + Vector2(0, -6), "soot", u); put(nm, a, "fire", minf(0.999, u * 1.15))
			else: put("burst" if r < 20.0 else "burst_big", a, rp, u)
			if r >= 18.0: put("wave_%d" % FxSheet.nearest(FxSheet.WAVES, r * 1.5), a, rp, u)
		"spark": put("burst", a, rp, u)
		"bolt":
			var pts: Array = e.get("pts", [a, b]); var segs := pts.size() - 1; var w := int(e.get("w", 2.0)); var fl := int(t * 24.0); var gone := clampf((u - 0.55) / 0.45, 0.0, 1.0)
			for g in segs:
				if u < float(g) / segs * 0.6: continue
				var p0: Vector2 = pts[g]; var p1: Vector2 = pts[g + 1]; var nv := (p1 - p0).orthogonal().normalized(); var n := maxi(5, int(p0.distance_to(p1) / 11.0)); var line := PackedVector2Array()
				for j in n + 1: line.append(p0.lerp(p1, j / float(n)) + nv * (0.0 if j == 0 or j == n else (rnd(sd + fl, j + g * 20) - 0.5) * 15.0))
				for pass_i in 2:
					for j in n:
						if gone > 0.0 and rnd(sd, j + g * 7) < gone: continue
						FxDraw.line(ci, line[j], line[j + 1], step("magic_blue" if rp in ["foam", "ice", "magic_blue"] else rp, 0.45) if pass_i == 0 else Color.WHITE, w + 2 if pass_i == 0 else w)
				if u < 0.5: var m := line[n / 2]; var fd := (p1 - p0).normalized().rotated(0.9 if fl % 2 == 0 else -0.9); FxDraw.line(ci, m, m + fd * 11.0, step(rp, 0.2)); FxDraw.line(ci, m + fd * 11.0, m + fd * 16.0 + fd.orthogonal() * 4.0, step(rp, 0.45))
		"motes":
			if e.get("plus", false) and r >= 14.0: put("heal", a + Vector2(0, 14), rp, u)
			else:
				for i in int(e.get("n", 12)):
					var lu := (u - rnd(sd, i) * 0.4) / 0.6
					if lu > 0.0 and lu < 1.0: FxDraw.px(ci, a + Vector2((rnd(sd, i + 50) - 0.5) * r * 2.0 + sin(lu * 6.0 + i) * 3.0, -lu * r * 2.4), step(rp, lu * 0.8), 2 if lu < 0.55 else 1)
		"bubble": put("dome_big", a + Vector2(0, 59), "magic_blue", minf(u, 0.99) if u < 0.8 else 1.0, {"spin": t, "from": 0, "to": 23}); if u > 0.75: put("crit", a, rp, (u - 0.75) * 4.0)
		"shatter": put("crit", a, "ice", u); put("frost_34", a, "ice", u)
		"drip":
			if e.get("dust", false): put("dust_big", a + Vector2(0, 10), rp, u); put("soul", a + Vector2(0, 24), rp, u)
			else:
				put("splat", a + Vector2(0, 14), rp, (u - 0.12) / 0.88)
				for i in 8:
					var lu2 := (u - rnd(sd, i + 10) * 0.5) / 0.4
					if lu2 > 0.0 and lu2 < 1.0: var dp := a + Vector2((rnd(sd, i + 30) - 0.5) * r * 2.2, -r - 6.0 + lu2 * lu2 * (r * 2.0 + 14.0)); FxDraw.rect(ci, dp.x, dp.y - 3, 2, 5, step(rp, 0.35)); FxDraw.px(ci, dp + Vector2(0, 1), step(rp, 0.05), 2)
		"jaws": put("bite", a, rp, u)
		"slash": put("hit", a, rp, u, {"dir": Vector2(b).orthogonal()}); put("slash_big", a - Vector2(b).normalized() * 14.0, rp, u, {"dir": b})
		"claws": put("claw", a + Vector2(-6, -4), rp, u * 1.6, {"dir": Vector2(1, -0.4)}); put("claw", a + Vector2(6, 4), rp, (u - 0.3) * 1.45, {"dir": Vector2(-1, -0.4)})
		"vortex": put("vortex", a, rp, u); if u > 0.82: put("burst", a, rp, (u - 0.82) / 0.18)
		"flames":                                                      # fire standing all along the foot of one player's row
			var base_y := float(RingWindow.ROW_Y[int(e.get("side", 1))]) + RingWindow.HAND_CH + 2.0
			for l in Ring.LANES:
				for i in 5:
					var late := rnd(sd, i + l * 9) * 0.18
					if u > late and u < 1.0 - late: put("flame", Vector2(float(RingWindow.LANE_X[l]) - 32.0 + i * 16.0, base_y + (i % 2) * 4.0), "fire", 0.5, {"spin": t + i * 0.23 + l * 0.11, "from": 0, "to": 11, "flip": i % 2 == 1})
		"ring":
			var rr := maxf(2.0, r * (1.0 - pow(1.0 - u, 2.4))); var th := maxi(1, int(roundf(4.0 * (1.0 - u))))
			if u < 0.8:
				FxDraw.ring(ci, a, rr, rr, th, step(rp, u * 0.75))
				if th > 2: FxDraw.ring(ci, a, rr - th + 1, rr - th + 1, 1, step(rp, 0.35 + u * 0.6))
			else: for i in 18: FxDraw.ring(ci, a, rr, rr, 1, step(rp, 0.7), TAU * i / 18.0, TAU * i / 18.0 + 0.16)
		"beam":
			var bw := int(roundf(5.0 * sin(PI * u))) + 1; FxDraw.line(ci, a, b, step(rp, 0.55), bw + 2); FxDraw.line(ci, a, b, step(rp, 0.2), bw); if bw > 2: FxDraw.line(ci, a, b, Color.WHITE, 1)
			put("burst", b, rp, u)
		"stream":                                                      # sparks that swarm across, each with a short tail
			for i in int(e.get("n", 10)):
				var lu4 := (u - i * 0.04) / 0.6
				if lu4 <= 0.0 or lu4 >= 1.0: continue
				for k in range(3, -1, -1): var p4 := RingWindow._arc_pt(a, b, (rnd(sd, i) - 0.3) * 50.0, ease(maxf(0.0, lu4 - k * 0.035), -1.6)); FxDraw.px(ci, p4, step(rp, k * 0.25), 3 if k == 0 else (2 if k < 3 else 1))
			if u > 0.55: put("burst", b, rp, (u - 0.55) / 0.45)
		"shards":
			for i in 4: put("spike_%d" % ((sd + i) % 4), a + Vector2([-22, 20, -7, 9][i], [22, 24, 34, 31][i]), rp, u, {"flip": i % 2 == 1})
			put("frost_34", a, rp, u * 1.4)
		"spikes":
			for p8 in e.get("pts", []):
				for i in 3: put("spike_%d" % ((sd + i) % 4), Vector2(p8) + Vector2(-16.0 + i * 16.0, (i % 2) * 3.0), "sandstone", u, {"flip": i % 2 == 1})
		"glint": put("gleam", a, rp, u)
		"flare":
			for i in 4: put("flame", a + Vector2(-20.0 + i * 13.0, 30.0 + (i % 2) * 3.0), rp, 0.5 if u > i * 0.05 and u < 0.95 - i * 0.04 else -1.0, {"spin": t + i * 0.21, "from": 0, "to": 11, "flip": i % 2 == 1})
		"smoke": put("boom_smoke", a + Vector2(0, -8), rp, u); put("dust_big", a + Vector2(0, 8), rp, u)
		"ripple":
			for i in 3:
				var lu7 := u - i * 0.18
				if lu7 > 0.0: FxDraw.ring(ci, a, 6.0 + 30.0 * lu7, 3.0 + 14.0 * lu7, 2 if lu7 < 0.4 else 1, step(rp, lu7))
			put("splat", a, rp, u)
		"vines":
			var n4 := int(e.get("n", 4))
			for i in n4: put("vine_%d" % ((sd + i) % 5), a + Vector2((i - (n4 - 1) / 2.0) * (r * 2.0 / maxf(1.0, n4 - 1.0)), 24.0 + (i % 2) * 5.0), "leaf", u if u < 0.45 else 0.99 if u < 0.8 else 1.0 - (u - 0.8) / 0.2, {"from": 0, "to": 6, "flip": i % 2 == 1})
		"trample":
			for i in 6: put("dust", a.lerp(b, i / 5.0) + Vector2(0, 16), "dirt", (u - i * 0.09) / 0.5, {"flip": i % 2 == 1})
		_: return false
	return true
