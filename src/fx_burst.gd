class_name FxBurst
extends Node2D
## 0.92.0: the world's quick effects, drawn at the size and angle each is shown, in whole pixels and palette colours.
## World.fx used to cut these from small sheets (assets/fx/ring.png, slash.png, hit.png, dust.png, sparkle.png) and stretch and
## turn the sprite to fit: a ring was blown up three times over, a sweep was turned to any angle, and both came out with blocky or
## broken pixels. Each is now drawn here for what it is:
##   ring     a ring of light going out, bright at its rim and a step darker inside, thinning as it goes
##   slash    a blade's sweep: a crescent that opens along the blow, its leading edge brightest, and trails off
##   hit      a blow landing: one bright flash frame, sharp rays thrown out from it, then only their tips, as sparks
##   dust     a puff of whatever the ground is (dust, sand, snow, ash), kicked up and settling
##   sparkle  a glint that opens to a four-pointed star and closes again
##   puff     motes thrown out from a point and fading down their own colour
##   spray    sparks flung along a blow
##   cut      the cut itself, across the target: a bright blade of light for three frames
## Fading is done by stepping down the colour's own ramp and shrinking, not by turning see-through. A burst holds its first frame
## through the world's hit-stop, so the flash of a blow is on screen for exactly as long as the blow is felt.

var world
var kind := ""
var t := 0.0
var life := 0.3
var col := Color.WHITE
var chain := PackedColorArray()   # the colours it fades through, brightest first
var size := 1.0
var rot := 0.0
var dir := Vector2.RIGHT
var length := 16.0
var bits := []                    # [pos, vel, life, life0, size, gravity]: motes and sparks, in local pixels
var seed_v := 0

static func spawn(w, k: String, pos: Vector2, c: Color, cfg := {}) -> FxBurst:
	var b := FxBurst.new(); b.world = w; b.kind = k; b.position = pos; b.col = c; b.seed_v = randi()
	for key in cfg: b.set(key, cfg[key])
	b.chain = FxDraw.fade(c)
	(w.floor_fx if k == "dust" else w.fx_root).add_child(b)
	b._begin(); return b

func _rng(i: int) -> float: return fposmod(sin(float(seed_v % 1000) * 12.9898 + float(i) * 78.233) * 43758.5453, 1.0)

func _begin() -> void:
	match kind:
		"dust":                                                   # the ground's own colour
			chain = FxDraw.ground_fade(world, global_position)
			var n := 5 if size < 1.6 else 7
			for i in n:
				var a := _rng(i) * 0.6 + i * TAU / n; var sp := (10.0 + 12.0 * _rng(i + 9)) * sqrt(size)
				bits.append([Vector2(cos(a) * 2.0, sin(a) * 1.0 - 1.0), Vector2(cos(a) * sp, sin(a) * sp * 0.45 - 6.0), life, life, (2.2 + 1.2 * _rng(i + 3)) * sqrt(size), 0.0])
		"puff":
			for i in int(size):
				var a := randf() * TAU; var to := Vector2.RIGHT.rotated(a) * randf_range(length * 0.3, length) + Vector2(0, -4)
				bits.append([Vector2.ZERO, to, life * randf_range(0.7, 1.0), life, 2 if randf() < 0.4 else 1, 0.0])
		"spray":
			for i in int(size):
				var d := dir.rotated(randf_range(-rot, rot) * 0.5); var sp := length * randf_range(0.25, 0.55) / 0.27
				bits.append([Vector2.ZERO, d * sp, randf_range(0.18, 0.36), 0.36, 3 if randf() < 0.5 else 2, 30.0])
		"cut":
			rot = dir.orthogonal().rotated(randf_range(-0.4, 0.4)).angle()

func _process(dt: float) -> void:
	if world != null and world.freeze > 0.0 and kind in ["hit", "cut", "spray", "slash"]: dt *= 0.3      # the blow's first frames linger through the hit-stop, never stuck
	t += dt
	for b in bits:
		match kind:
			"puff": b[2] -= dt
			_:
				b[2] -= dt; b[0] += b[1] * dt; b[1] = b[1] * (1.0 - (2.6 if kind == "dust" else 4.0) * dt) + Vector2(0, b[5] * dt)
	if t >= life: queue_free(); return
	queue_redraw()

func _ease_out(x: float) -> float: return 1.0 - pow(1.0 - clampf(x, 0.0, 1.0), 3.0)

func _tone(k: float) -> Color:
	## The colour at age k (0 new, 1 gone): down the chain in whole steps.
	return chain[clampi(int(k * chain.size()), 0, chain.size() - 1)]

func _draw() -> void:
	var ci := get_canvas_item(); FxDraw.snap_origin(ci, self)
	var k := clampf(t / maxf(0.001, life), 0.0, 1.0)
	match kind:
		"ring":
			var R := 15.0 * size; var r := R * (0.3 + 0.7 * _ease_out(k * 1.15))
			var th0 := 2 if R < 14.0 else (3 if R < 34.0 else 4); var th := maxi(1, int(roundf(lerpf(th0, 1.0, k))))
			var lit := _tone(k * 0.9); var dim := _tone(minf(0.99, k * 0.9 + 1.0 / chain.size()))
			if k < 0.86:
				FxDraw.ring(ci, Vector2.ZERO, r, r, th, lit)
				if th >= 2: FxDraw.ring(ci, Vector2.ZERO, r - th + 1, r - th + 1, 1, dim)      # the inner edge a step darker: a ring of light, not a hoop
			else:                                                         # at the end it breaks into dashes and is gone
				var n := maxi(6, int(R / 3.0))
				for i in n:
					var a := TAU * i / n; FxDraw.ring(ci, Vector2.ZERO, r, r, 1, dim, a, a + TAU / n * 0.45)
		"slash":
			var fr := clampi(int(k * 5.0), 0, 4); var px := int(roundf(50.0 * size))
			var ai := posmod(int(roundf(rot / TAU * 32.0)), 32)
			var tex := FxBurst.sweep(px, ai, fr, chain)
			draw_texture(tex, (-tex.get_size() * 0.5).round())
		"hit":
			var s := size; var fr := int(k * 4.0); var ci_r := maxf(2.0, 3.0 * s)
			var core := chain[0]; var body := chain[mini(1, chain.size() - 1)]; var low := chain[mini(2, chain.size() - 1)]
			match fr:
				0:                                                        # the flash: a bright four-pointed burst, its heart solid
					var arm := int(roundf(ci_r + 1.0)); FxDraw.star(ci, Vector2.ZERO, arm + 2, body); FxDraw.star(ci, Vector2.ZERO, arm, core, core)
					for i in 4: var dg := Vector2(1, 1).rotated(i * PI * 0.5) * roundf(ci_r * 0.55); FxDraw.px(ci, dg, body)
				1:                                                        # rays thrown out from it, the flash shrunk to a point
					for i in 8:
						var d := Vector2.RIGHT.rotated(rot + i * TAU / 8.0); var L := (11.0 if i % 2 == 0 else 8.0) * s
						FxDraw.streak(ci, d * 2.0 * s, d * L, 2.0 if s >= 1.2 else 1.0, 1.0, core if i % 2 == 0 else body)
					FxDraw.disc(ci, Vector2.ZERO, 1.5 * s, 1.5 * s, core)
				2:                                                        # the rays leave the middle
					for i in 8:
						var d := Vector2.RIGHT.rotated(rot + i * TAU / 8.0); var L := (12.0 if i % 2 == 0 else 9.0) * s
						FxDraw.line(ci, d * 6.0 * s, d * L, body if i % 2 == 0 else low)
				_:                                                        # and only the tips are left
					for i in 8:
						if i % 2 == 1: continue
						var d := Vector2.RIGHT.rotated(rot + i * TAU / 8.0); FxDraw.px(ci, d * 12.0 * s, low, 2 if s >= 1.4 else 1)
		"dust":
			for b in bits:
				var kb: float = 1.0 - float(b[2]) / float(b[3]); var r: float = float(b[4]) * (1.0 - 0.75 * kb)
				if r < 0.5: continue
				var p: Vector2 = b[0]; var c0 := chain[mini(int(kb * 2.0), chain.size() - 1)]; var c1 := chain[mini(int(kb * 2.0) + 1, chain.size() - 1)]
				FxDraw.disc(ci, p, r, r * 0.8, c1)                        # each puff lit on top: its foot a step darker
				if r >= 1.5: FxDraw.disc(ci, p + Vector2(-0.5, -0.8), r - 0.8, (r - 0.8) * 0.75, c0)
		"sparkle":
			var rr: int = [1, 2, 3, 2, 1][clampi(int(k * 5.0), 0, 4)]
			FxDraw.star(ci, Vector2.ZERO, rr, chain[mini(1, chain.size() - 1)] if rr < 3 else chain[0], chain[0])
		"puff":
			for b in bits:
				var kb: float = clampf(1.0 - float(b[2]) / float(b[3]), 0.0, 1.0)
				if float(b[2]) <= 0.0: continue
				var p: Vector2 = (b[1] as Vector2) * _ease_out(kb * 1.3)
				FxDraw.px(ci, p, _tone(kb), int(b[4]) if kb < 0.6 else 1)
		"spray":
			for b in bits:
				if float(b[2]) <= 0.0: continue
				var kb: float = clampf(1.0 - float(b[2]) / float(b[3]), 0.0, 1.0); var v: Vector2 = b[1]
				var tail: Vector2 = (b[0] as Vector2) - v.normalized() * float(b[4]) * (1.0 - kb)
				FxDraw.line(ci, tail, b[0], _tone(kb))
		"cut":
			var fr := int(k * 3.0); var d := Vector2.RIGHT.rotated(rot); var L: float = length * float([1.0, 0.85, 0.6][clampi(fr, 0, 2)]) * 0.5
			var w0: float = [3.0, 2.0, 1.0][clampi(fr, 0, 2)]
			FxDraw.streak(ci, -d * L, Vector2.ZERO, 0.0, w0 + 1.0, chain[mini(1, chain.size() - 1)]); FxDraw.streak(ci, Vector2.ZERO, d * L, w0 + 1.0, 0.0, chain[mini(1, chain.size() - 1)])
			if w0 >= 2.0: FxDraw.streak(ci, -d * (L - 2.0), Vector2.ZERO, 0.0, w0 - 1.0, chain[0]); FxDraw.streak(ci, Vector2.ZERO, d * (L - 2.0), w0 - 1.0, 0.0, chain[0])

static func sweep(px: int, ai: int, fr: int, ch: PackedColorArray) -> ImageTexture:
	## A blade's sweep, one frame of five at one of 32 angles, drawn once and kept: a crescent on a circle px pixels round,
	## opening along the blow, brightest on its leading edge, thinning as it trails.
	var key := "sweep|%d|%d|%d|%s" % [px, ai, fr, ch[0].to_html(false)]
	var S := px + 8
	return FxDraw.baked(key, S, S, func(img: Image) -> void:
		var t := fr / 4.0; var lead := -1.2 + t * 2.6; var tail := lead - (1.55 - t * 0.95); var a := ai * TAU / 32.0
		var outer := float(px) * 0.5; var cx := S * 0.5; var cy := S * 0.5
		var hub := Vector2(cos(a), sin(a)) * -(outer * 0.48)               # the crescent's circle sits behind the point the sweep is centred on
		var lit := ch[0]; var mid := ch[mini(1, ch.size() - 1)]; var low := ch[mini(2, ch.size() - 1)]
		for y in S:
			for x in S:
				var q := Vector2(x + 0.5 - cx, y + 0.5 - cy) - hub; var d := q.length()
				var an := wrapf(q.angle() - a, -PI, PI)
				if an <= tail or an >= lead or d >= outer or d < outer * 0.28: continue
				var u := (an - tail) / maxf(0.01, lead - tail); var inner := outer - (1.5 + outer * 0.24 * u * (1.0 - t * 0.75))
				if d <= inner: continue
				var v := (d - inner) / maxf(0.01, outer - inner)
				img.set_pixel(x, y, lit if (v > 0.55 and u > 0.3) else (mid if v > 0.25 else low)))
