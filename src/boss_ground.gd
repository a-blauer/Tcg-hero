class_name BossGround
## 1.7.0: what lies on the ground in a boss's fight and stays there: bad ground (slime, fire, frost, tar...), rings rolling out, beams,
## and the whole-ground blow with its few safe places. Drawn in whole pixels in palette colors, under everyone (Telegraphs).
const POOL := {"slime": ["leaf", 1, 2, 4], "fire": ["fire", 1, 2, 4], "frost": ["ice", 2, 3, 4], "tar": ["shadow", 0, 1, 3], "spore": ["magic_violet", 0, 1, 3], "web": ["snow", 3, 4, 6], "sand": ["sand", 1, 2, 4], "blood": ["cloth_red", 0, 1, 3],
	"light": ["magic_pink", 1, 2, 4], "bog": ["grass_swamp", 0, 1, 3], "water": ["crystal_blue", 1, 2, 4], "spark": ["magic_gold", 1, 2, 4], "bramble": ["leaf_dark", 0, 1, 3], "bone": ["fur_cream", 0, 1, 3], "honey": ["gold", 1, 2, 4], "void": ["magic_violet", 0, 1, 3]}
const LOOK := {"earth": "sand", "water": "crystal_blue", "fire": "fire", "frost": "ice", "spark": "magic_gold", "light": "magic_pink", "slime": "leaf", "bone": "fur_cream", "spore": "magic_violet", "shadow": "magic_violet"}
static func col(ramp: String, i: int, a := 1.0) -> Color: var n := FxDraw.ramp(ramp).size(); return FxDraw.c(ramp, mini(i, n - 1), a)

static func draw(ci: RID, t: Dictionary, now: float) -> bool:
	## True if it was one of these.
	match String(t.kind):
		"pool": _pool(ci, t, now)
		"surge": _surge(ci, t, now)
		"brim": _brim(ci, t, now)
		"orbs": pass                                                   # (RingShot draws those over everyone)
		"beam": _beam(ci, t, now)
		"safe": _safe(ci, t, now)
		"drag":
			for i in 3: var r := 160.0 - fmod(now * absf(float(t.f)) * 1.2 + i * 50.0, 150.0) if float(t.f) > 0.0 else 12.0 + fmod(now * absf(float(t.f)) * 1.2 + i * 50.0, 150.0); FxDraw.ring(ci, t.pos, r, r * 0.8, 1, col("foam", 2, 0.4))
		"gale":
			var d: Vector2 = t.dir
			for i in 26:
				var h := float((i * 7919) % 1000) / 1000.0; var k := fmod(now * (1.1 + h * 0.6) + h * 7.0, 1.0); var q: Vector2 = t.pos + d * (k - 0.5) * 460.0 + d.orthogonal() * (h - 0.5) * 300.0
				FxDraw.line(ci, q, q + d * (10.0 + h * 12.0), col("foam", 2, 0.5))
		"post", "shade", "draw", "arena": pass                                    # (the Hollow King's: BossReach draws those over everyone)
		"tongue": if (t.dir as Vector2).y < -absf((t.dir as Vector2).x) * 1.35: BossReach.tongue(ci, t, Vector2.ZERO)      # (away from you: under its body)
		_: return false
	return true

static func _blob(t: Dictionary, r: float) -> PackedVector2Array:
	var out := PackedVector2Array(); var sd := int(t.get("seed", 1)); var n := 18
	for i in n: var a := TAU * i / n; var k := 1.0 + 0.10 * sin(a * 3.0 + sd) + 0.07 * sin(a * 5.0 + sd * 1.7); out.append((t.pos + Vector2(cos(a), sin(a) * 0.8) * r * k).round())
	return out
static func _shape(t: Dictionary, r: float, off := Vector2.ZERO, squash := 1.0) -> PackedVector2Array:
	var out := PackedVector2Array(); var sd := int(t.get("seed", 1)); var n := 26
	for i in n: var a := TAU * i / n; var k := 1.0 + 0.09 * sin(a * 3.0 + sd) + 0.06 * sin(a * 5.0 + sd * 1.7) + 0.03 * sin(a * 9.0 + sd * 2.9); out.append((t.pos + off + Vector2(cos(a), sin(a) * 0.8 * squash) * r * k).round())
	return out
static func _in(t: Dictionary, r: float, i: int, salt := 0.0) -> Vector2:
	## A place on a pool, the same one every time for the same number.
	var sd := int(t.get("seed", 1)); var h := fmod(sd * 0.37 + salt + i * 0.618034, 1.0); var g := fmod(h * 7.31 + i * 0.29, 1.0); return (t.pos + Vector2(cos(h * TAU), sin(h * TAU) * 0.8) * r * sqrt(g)).round()
static func _sheen(ci: RID, t: Dictionary, r: float, c: Color) -> void:
	## Light lying along the far left edge of something wet.
	var P := _shape(t, r - 3.0); var n := P.size()
	for i in range(int(n * 0.52), int(n * 0.74)): FxDraw.line(ci, P[i % n], P[(i + 1) % n], c)
	for i in [int(n * 0.78)]: FxDraw.line(ci, P[i % n], P[(i + 1) % n], c)
static func _bubble(ci: RID, q: Vector2, k: float, b: float, dark: Color, lit: Color, hi: Color) -> void:
	## It swells up out of the pool, stands a moment and is gone in a ring.
	if k < 0.62:
		var w := maxf(1.0, b * smoothstep(0.0, 0.62, k)); FxDraw.disc(ci, q, w + 0.8, (w + 0.8) * 0.85, dark); FxDraw.disc(ci, q, w, w * 0.85, lit)
		if w >= 2.0: FxDraw.px(ci, q + Vector2(-1, -1), hi)
	elif k < 0.74: for a in 5: FxDraw.px(ci, q + Vector2(cos(a * TAU / 5.0), sin(a * TAU / 5.0) * 0.8) * (b + 1.5), hi)
static func _flame(ci: RID, q: Vector2, h: float, now: float, i: int) -> void:
	var sw := sin(now * 9.0 + i * 1.9) * 1.6; var tall := h * (0.75 + 0.25 * sin(now * 13.0 + i * 2.7))
	for e in [[2.6, 1.0, "ember", 2], [2.0, 0.82, "fire", 2], [1.2, 0.55, "fire", 4], [0.6, 0.3, "fire", 5]]:
		var w: float = e[0]; FxDraw.poly(ci, PackedVector2Array([q + Vector2(-w, 0), q + Vector2(-w * 0.8 + sw * 0.3, -tall * float(e[1]) * 0.45), q + Vector2(sw, -tall * float(e[1])), q + Vector2(w * 0.8 + sw * 0.3, -tall * float(e[1]) * 0.4), q + Vector2(w, 0)]), col(String(e[2]), int(e[3])))
static func _pool(ci: RID, t: Dictionary, now: float) -> void:
	## 1.18.0: each kind of bad ground drawn as what it is: water with waves on it, ice with cracks, fire that burns, tar that bubbles, a web that is a web.
	var life := float(t.dur); var age := float(t.t) * life; var grow := clampf(age / 0.35, 0.0, 1.0) * clampf((life - age) / 0.6, 0.0, 1.0); var r := float(t.r) * grow
	if r < 2.0: return
	var look := String(t.look); var sd := int(t.get("seed", 1)); var n := clampi(int(r / 5.0), 2, 9)
	match look:
		"water", "bog":
			var A: Array = ["crystal_blue", 0, 1, 2, 3, 4] if look == "water" else ["water_swamp", 0, 1, 2, 4, 6]; var R0 := String(A[0])
			FxDraw.poly(ci, _shape(t, r + 1.0), col(R0, int(A[1]), 0.75)); FxDraw.poly(ci, _shape(t, r - 0.5), col(R0, int(A[3]), 0.95)); FxDraw.poly(ci, _shape(t, r * 0.8, Vector2(0, 1)), col(R0, int(A[2]), 0.95)); if r > 12.0: FxDraw.poly(ci, _shape(t, r * 0.5, Vector2(1, 2)), col(R0, int(A[1]), 0.8))
			var P := _shape(t, r - 2.0); for i in P.size(): if (i + int(now * 2.0)) % 5 < 2: FxDraw.line(ci, P[i], P[(i + 1) % P.size()], col(R0, int(A[5]), 0.9))      # foam that creeps along its edge
			for i in n:
				var q := _in(t, r * 0.72, i); var k := fmod(now * 0.45 + i * 0.37, 1.0); var l := 2.0 + 5.0 * sin(k * PI)
				if k < 0.85: FxDraw.line(ci, q + Vector2(k * 4.0 - l * 0.5, 0), q + Vector2(k * 4.0 + l * 0.5, 0), col(R0, int(A[4]))); FxDraw.px(ci, q + Vector2(k * 4.0 - l * 0.5 - 1.0, 1), col(R0, int(A[4])))
			if look == "bog": for i in 2: _bubble(ci, _in(t, r * 0.7, i + 20), fmod(now * 0.5 + i * 0.5, 1.0), 2.4, col("water_swamp", 1), col("water_swamp", 5), col("water_swamp", 7))
		"frost":
			FxDraw.poly(ci, _shape(t, r + 1.0), col("ice", 1, 0.8)); FxDraw.poly(ci, _shape(t, r), col("ice", 3, 0.95)); FxDraw.poly(ci, _shape(t, r * 0.82, Vector2(-1, -1)), col("ice", 4, 0.95))
			for i in 5:                                                  # cracks from its middle out, each with its lit side
				var a := TAU * i / 5.0 + sd; var q0: Vector2 = t.pos + Vector2(cos(a), sin(a) * 0.8) * r * 0.1; var q1: Vector2 = t.pos + Vector2(cos(a + 0.25), sin(a + 0.25) * 0.8) * r * 0.45; var q2: Vector2 = t.pos + Vector2(cos(a - 0.1), sin(a - 0.1) * 0.8) * r * 0.86
				FxDraw.line(ci, q0, q1, col("ice", 2)); FxDraw.line(ci, q1, q2, col("ice", 2)); FxDraw.line(ci, q1 + Vector2(0, 1), q2 + Vector2(0, 1), col("snow", 7)); FxDraw.line(ci, q1, q1 + Vector2(cos(a + 1.1), sin(a + 1.1) * 0.8) * r * 0.2, col("ice", 2))
			for i in 3: var q := _in(t, r * 0.7, i + 5); var k := fmod(now * 0.7 + i * 0.33, 1.0); if k < 0.3: var l := 1.0 if k < 0.1 or k > 0.2 else 2.0; FxDraw.line(ci, q - Vector2(l, 0), q + Vector2(l, 0), col("snow", 7)); FxDraw.line(ci, q - Vector2(0, l), q + Vector2(0, l), col("snow", 7))
		"fire":
			FxDraw.poly(ci, _shape(t, r + 1.0), col("ember", 0, 0.85)); FxDraw.poly(ci, _shape(t, r - 1.0), col("ember", 1, 0.95)); FxDraw.poly(ci, _shape(t, r * 0.76, Vector2(0, 1)), col("ember", 2, 0.95)); FxDraw.poly(ci, _shape(t, r * (0.44 + 0.04 * sin(now * 5.0)), Vector2(0, 1)), col("fire", 3))
			var F := []; for i in n + 3: F.append([_in(t, r * 0.82, i), i])
			F.sort_custom(func(a, b): return a[0].y < b[0].y); for f in F: _flame(ci, f[0], 6.0 + fmod(float(f[1]) * 3.7, 5.0) + r * 0.08, now, f[1])
			for i in 3: var k := fmod(now * 0.9 + i * 0.37, 1.0); FxDraw.px(ci, _in(t, r * 0.7, i + 9) - Vector2(sin(k * 9.0 + i) * 2.0, 8.0 + k * 12.0), col("fire", 4, 1.0 - k))
		"slime", "tar", "honey", "blood":
			var A: Array = {"slime": ["leaf", 0, 1, 2, 3, 4], "tar": ["obsidian", 0, 0, 1, 2, 4], "honey": ["gold", 0, 1, 2, 3, 5], "blood": ["cloth_red", 0, 0, 1, 2, 4]}[look]; var R0 := String(A[0])
			FxDraw.poly(ci, _shape(t, r + 1.0), col(R0, int(A[1]), 0.9)); FxDraw.poly(ci, _shape(t, r - 0.5), col(R0, int(A[3]), 0.96)); FxDraw.poly(ci, _shape(t, r * 0.9, Vector2(1, 1.5)), col(R0, int(A[2]), 0.96)); if r > 10.0: FxDraw.poly(ci, _shape(t, r * 0.66, Vector2(-1, -1)), col(R0, int(A[3]), 0.96))
			_sheen(ci, t, r, col(R0, int(A[5]))); for i in n: _bubble(ci, _in(t, r * 0.74, i), fmod(now * (0.6 if look != "tar" else 0.4) + i * 0.29, 1.0), 2.0 + (i % 3) * 0.8, col(R0, int(A[1])), col(R0, int(A[4])), col(R0, int(A[5])))
		"void":                                                          # a hole with nothing under it: black, a cold edge, and dust that drifts in over it and is gone
			FxDraw.poly(ci, _shape(t, r + 1.5), col("magic_violet", 2, 0.85)); FxDraw.poly(ci, _shape(t, r), col("magic_violet", 0, 1.0)); FxDraw.poly(ci, _shape(t, r * 0.88, Vector2(0, 1.5)), Color("0a0612"))
			for i in n + 3: var k := fmod(now * 0.28 + i * 0.37, 1.0); var a := i * 2.4 + sd + now * 0.25; FxDraw.px(ci, (t.pos + Vector2(cos(a), sin(a) * 0.8) * r * (1.0 - k * 0.9)).round(), col("magic_violet", 4, (1.0 - k) * 0.9), 1 if i % 3 else 2)
		"web":
			var P := _shape(t, r); var m: Vector2 = t.pos.round(); FxDraw.poly(ci, P, col("snow", 5, 0.16)); var c1 := col("snow", 6, 0.9); var c2 := col("snow", 4, 0.75)
			for i in range(0, P.size(), 3): FxDraw.line(ci, m, P[i], c1)
			for k in [0.34, 0.6, 0.86]:
				for i in range(0, P.size(), 3): var a: Vector2 = m.lerp(P[i], k); var b: Vector2 = m.lerp(P[(i + 3) % P.size()], k); var d := (a + b) * 0.5; d = d.lerp(m, 0.10); FxDraw.line(ci, a, d, c2 if k < 0.8 else c1); FxDraw.line(ci, d, b, c2 if k < 0.8 else c1)
			for i in 3: if fmod(now * 0.5 + i * 0.31, 1.0) < 0.2: FxDraw.px(ci, m.lerp(P[(i * 9 + 3) % P.size()], 0.6), col("snow", 7), 2)
		"sand":
			FxDraw.poly(ci, _shape(t, r + 1.0), col("sand", 0, 0.6)); FxDraw.poly(ci, _shape(t, r), col("sand", 2, 0.95)); FxDraw.poly(ci, _shape(t, r * 0.7, Vector2(0, 1)), col("sand", 1, 0.95)); FxDraw.poly(ci, _shape(t, r * 0.36, Vector2(0, 2)), col("sand", 0, 0.95))
			for i in 3: var rr := r * (0.95 - fmod(now * 0.25 + i / 3.0, 1.0) * 0.8); var a0 := now * 1.4 + i * 2.1; for s in 7: FxDraw.line(ci, t.pos + Vector2(cos(a0 + s * 0.3), sin(a0 + s * 0.3) * 0.8) * rr, t.pos + Vector2(cos(a0 + (s + 1) * 0.3), sin(a0 + (s + 1) * 0.3) * 0.8) * (rr - 0.6), col("sand", 4, 0.9))      # it runs in toward the middle
		"light", "spark":
			var R0 := "magic_pink" if look == "light" else "magic_gold"; FxDraw.poly(ci, _shape(t, r + 1.0), col(R0, 0, 0.7)); FxDraw.poly(ci, _shape(t, r), col(R0, 1, 0.9)); FxDraw.poly(ci, _shape(t, r * (0.74 + 0.05 * sin(now * 6.0))), col(R0, 2, 0.95)); FxDraw.poly(ci, _shape(t, r * (0.38 + 0.05 * sin(now * 6.0 + 1.0))), col(R0, 4, 0.95))
			for i in n:
				var q := _in(t, r * 0.85, i); var k := fmod(now * (0.8 if look == "light" else 2.2) + i * 0.29, 1.0)
				if look == "light": FxDraw.line(ci, q - Vector2(0, k * 9.0), q - Vector2(0, k * 9.0 + 3.0), col(R0, 4, 1.0 - k))
				elif k < 0.35: var a := q; for s in 4: var b := a + Vector2(3.0 if (s + i) % 2 else -2.0, -3.0); FxDraw.line(ci, a, b, col(R0, 4)); a = b
		"bramble":
			FxDraw.poly(ci, _shape(t, r), col("soil", 1, 0.7))
			for i in clampi(int(r / 3.2), 3, 11):                        # thorny stems, one over another
				var a := i * 2.4 + sd; var q0: Vector2 = t.pos + Vector2(cos(a), sin(a) * 0.8) * r * 0.92; var q1: Vector2 = t.pos + Vector2(cos(a + 1.9), sin(a + 1.9) * 0.8) * r * 0.86; var top := (q0 + q1) * 0.5 + Vector2(0, -5.0 - (i % 3) * 2.0); var last := q0
				for s in range(1, 9): var h := s / 8.0; var q := q0.lerp(top, h).lerp(top.lerp(q1, h), h).round(); FxDraw.line(ci, last + Vector2(0, 1), q + Vector2(0, 1), col("ink", 0)); FxDraw.line(ci, last, q, col("leaf_dark", 1 + i % 3)); if s % 2 == 0: FxDraw.line(ci, q, q + Vector2(2 if (s / 2 + i) % 2 else -2, -3), col("leaf", 3)); last = q
		"bone":
			FxDraw.poly(ci, _shape(t, r), col("shadow", 1, 0.55)); var B := []; for i in clampi(int(r / 2.6), 4, 14): B.append([_in(t, r * 0.86, i), i])
			B.sort_custom(func(a, b): return a[0].y < b[0].y)
			for b in B: var q: Vector2 = b[0]; var h := 5.0 + (int(b[1]) * 5) % 7; var l := float((int(b[1]) * 7) % 5 - 2); FxDraw.poly(ci, PackedVector2Array([q + Vector2(-3, 1), q + Vector2(l, -h - 1.5), q + Vector2(3, 1)]), col("ink", 0)); FxDraw.poly(ci, PackedVector2Array([q + Vector2(-2, 0), q + Vector2(l, -h), q + Vector2(2, 0)]), col("fur_cream", 2)); FxDraw.line(ci, q + Vector2(-1, 0), q + Vector2(l, -h), col("fur_cream", 4))
		_:                                                               # spores and the like: a dim bloom, motes drifting up off it
			FxDraw.poly(ci, _shape(t, r + 1.0), col("magic_violet", 0, 0.6)); FxDraw.poly(ci, _shape(t, r - 1.0), col("petal_violet", 0, 0.9)); FxDraw.poly(ci, _shape(t, r * 0.7, Vector2(-1, -1)), col("petal_violet", 1, 0.85))
			for i in n + 2: var q := _in(t, r * 0.8, i); FxDraw.disc(ci, q, 2.4, 1.8, col("petal_violet", 0)); FxDraw.disc(ci, q + Vector2(0, -1), 2.0, 1.5, col("magic_violet", 2)); FxDraw.px(ci, q + Vector2(-1, -2), col("magic_violet", 4))
			for i in n: var k := fmod(now * 0.4 + i * 0.23, 1.0); FxDraw.px(ci, _in(t, r * 0.9, i + 30) - Vector2(sin(k * 7.0 + i) * 3.0, k * 16.0), col("magic_violet", 4, 1.0 - k), 2 if k < 0.4 else 1)
static func _surge(ci: RID, t: Dictionary, now: float) -> void:
	var ramp: String = LOOK.get(String(t.look), "sand"); var r := float(t.r); var w := float(t.w); var n := maxi(24, int(TAU * r / 5.0))
	for i in n:
		var a := TAU * i / n; var gone := false
		for g in t.gaps:
			if absf(angle_difference(a, float(g[0]))) < float(g[1]): gone = true
		if gone or (t.has("home") and ((t.pos + Vector2(cos(a), sin(a)) * r - t.home) / t.half).length() > 0.98): continue
		var d := Vector2(cos(a), sin(a)); var q: Vector2 = (t.pos + d * r).round(); var tall := 4.0 + 3.0 * absf(sin(i * 1.7 + now * 9.0))
		FxDraw.px(ci, t.pos + d * (r - w), col(ramp, 1, 0.55), 2)                 # the ground it has just left
		FxDraw.rect(ci, q.x - 2, q.y - tall, 5, tall + 1, col(ramp, 1)); FxDraw.rect(ci, q.x - 1, q.y - tall, 3, tall, col(ramp, 3)); FxDraw.px(ci, q + Vector2(0, -tall), col(ramp, 5))
static func _brim(ci: RID, t: Dictionary, now: float) -> void:
	## 1.28.0: a wave before it goes: it stands there trembling, as wide open where its gaps are as it will be, and rises toward the last moment. Arrows run out
	## through the gaps, and a line on the ground at either side of each says how wide it is.
	var ramp: String = LOOK.get(String(t.look), "sand"); var r := float(t.r); var k := clampf(float(t.t), 0.0, 1.0); var left := (1.0 - k) * float(t.dur); var flash := left <= Creature.CUE; var n := maxi(24, int(TAU * r / 5.0)); var up := smoothstep(0.0, 0.42, k)
	for i in n:
		var a := TAU * i / n
		if RingShot.open_at(t, a) or float(i) / n > up * 1.05: continue
		var d := Vector2.from_angle(a); var q: Vector2 = (t.pos + d * r).round(); var tall := (5.0 if flash else 3.0 + 2.0 * k) + (3.0 if flash else 2.0) * absf(sin(i * 1.7 + now * (24.0 if flash else 8.0)))
		FxDraw.px(ci, (t.pos + d * (r - 5.0)).round(), col(ramp, 1, 0.6), 2); FxDraw.px(ci, (t.pos + d * (r + 5.0)).round(), col(ramp, 1, 0.6), 2)      # what it stands in
		FxDraw.rect(ci, q.x - 3, q.y - tall, 7, tall + 2, col(ramp, 0)); FxDraw.rect(ci, q.x - 2, q.y - tall, 5, tall + 1, col(ramp, 3 if flash and int(now * 18.0) % 2 == 0 else 2)); FxDraw.rect(ci, q.x - 1, q.y - tall, 3, tall - 2.0, col(ramp, 5 if flash else 4)); FxDraw.px(ci, q + Vector2(0, -tall - 1.0), col("foam", 5))
	if up < 0.5: return
	for g in t.gaps:
		var d := Vector2.from_angle(float(g[0])); var side := d.orthogonal(); var beat := fmod(now * 1.6, 1.0)
		for s in 2:                                                    # the way out: two arrow heads, one after the other
			var tip: Vector2 = t.pos + d * (r - 5.0 + s * 11.0 + beat * 6.0); var cc := col("foam", 5, 0.95 - 0.3 * s)
			for w in 5: FxDraw.px(ci, (tip - d * w + side * w).round(), cc, 2); FxDraw.px(ci, (tip - d * w - side * w).round(), cc, 2)
static func breath(t: Dictionary) -> PackedVector2Array:
	## The way something breathed goes: from its mouth, seen from the side, down to the ground (eight steps), and along it to where it ends.
	var a: Vector2 = t.pos; var d: Vector2 = t.dir; var L := float(t.len); var from_side := absf(d.y) <= absf(d.x) * 1.35; var join := a + d * minf(L * 0.9, 96.0 if from_side else 22.0); var way := PackedVector2Array()
	if from_side:
		var m: Vector2 = a + Vector2((t.mouth as Vector2).x * signf(d.x), (t.mouth as Vector2).y); var turn := a + d * minf(L * 0.6, 58.0) + Vector2(0, -8)
		for i in 8: var k := i / 8.0; way.append(m.lerp(turn, k).lerp(turn.lerp(join, k), k))
	var n := maxi(1, int(join.distance_to(a + d * L) / 10.0)); for i in n + 1: way.append(join.lerp(a + d * L, float(i) / n))
	return way
static func _beam(ci: RID, t: Dictionary, now: float) -> void:
	var a: Vector2 = t.pos; var b: Vector2 = a + (t.dir as Vector2) * float(t.len); var side: Vector2 = (t.dir as Vector2).orthogonal(); var ramp: String = LOOK.get(String(t.look), "magic_pink")
	if float(t.warm) > 0.0:                                          # it is about to be lit: two thin lines closing on each other
		var k := clampf(float(t.warm) / 0.9, 0.0, 1.0); for s in [-1.0, 1.0]: FxDraw.line(ci, a + side * s * float(t.w) * k, b + side * s * float(t.w) * k, col("magic_red", 3, 0.9))
		FxDraw.line(ci, a, b, col("magic_red", 2, 0.45)); return
	var w := float(t.w) + (1.0 if int(now * 20.0) % 2 == 0 else 0.0)
	if t.get("mouth") is Vector2:                                    # 1.18.0: breathed out: from its mouth down to the ground, and along it, licking at the edges
		var d: Vector2 = t.dir; var from_side := absf(d.y) <= absf(d.x) * 1.35; var way := breath(t); var join: Vector2 = way[8] if from_side else way[0]
		for q in [[1.0, 1, 0.9], [0.72, 3, 1.0], [0.34, 5, 1.0]]: _stream(ci, way, w * (0.42 if from_side else 1.0) * q[0], w * 1.1 * q[0], col(ramp, int(q[1]), float(q[2])), now, 0.25 if String(t.look) == "light" else 1.0)
		FxDraw.disc(ci, b, w * 1.5, w * 1.2, col(ramp, 3)); FxDraw.disc(ci, b, w * 0.9, w * 0.7, col(ramp, 5))
		for i in int(float(t.len) / 14.0): var h := fmod(i * 0.618 + now * 1.7, 1.0); FxDraw.px(ci, join.lerp(b, h) + side * (1.0 if i % 2 == 0 else -1.0) * (w + 2.0 + 5.0 * absf(sin(i * 2.0 + now * 8.0))) + Vector2(0, -3.0 * h), col(ramp, 4))
		return
	for q in [[w + 1.0, 1, 0.9], [w * 0.7, 3, 1.0], [w * 0.3, 5, 1.0]]: FxDraw.poly(ci, PackedVector2Array([a + side * q[0], b + side * q[0], b - side * q[0], a - side * q[0]]), col(ramp, int(q[1]), float(q[2])))
	FxDraw.disc(ci, b, w * 1.5, w * 1.2, col(ramp, 4)); FxDraw.disc(ci, a, w * 1.3, w, col(ramp, 4))
	for i in int(float(t.len) / 18.0): var h := fmod(i * 0.618 + now * 1.7, 1.0); FxDraw.px(ci, a.lerp(b, h) + side * (w + 2.0 + 3.0 * sin(i * 2.0 + now * 8.0)), col(ramp, 4))
static func _stream(ci: RID, way: PackedVector2Array, wa: float, wb: float, c0: Color, now: float, wild := 1.0) -> void:
	## A band along these points, wider as it goes, whose edges are never still.
	var n := way.size(); var up := PackedVector2Array(); var dn := PackedVector2Array()
	for i in n:
		var side := (way[mini(n - 1, i + 1)] - way[maxi(0, i - 1)]).normalized().orthogonal(); var h := lerpf(wa, wb, clampf(i / 8.0, 0.0, 1.0)); var s := (0.14 + 0.10 * float(i) / n) * wild
		up.append(way[i] + side * h * (1.0 + s * sin(i * 1.9 - now * 21.0))); dn.append(way[i] - side * h * (1.0 + s * sin(i * 2.3 - now * 18.0 + 1.3)))
	dn.reverse(); up.append_array(dn); FxDraw.poly(ci, up, c0)
static func _safe(ci: RID, t: Dictionary, now: float) -> void:
	## Red closes in on the places that are safe, which stay clear and are ringed in white.
	var k := clampf(float(t.t), 0.0, 1.0); var c0: Vector2 = t.pos; var rows := FxDraw.disc_spans(int(c0.x), int(c0.y), float(t.rx), float(t.ry))
	for s in t.spots: rows = FxDraw.cut(rows, FxDraw.disc_spans(int(s.x), int(s.y), float(t.r), float(t.r)))
	FxDraw.fill(ci, rows, col("magic_red", 1, 0.10 + 0.16 * k))
	for s in t.spots: FxDraw.ring(ci, s, float(t.r), float(t.r), 1, col("foam", 2, 0.9)); var q := float(t.r) * (0.5 + 0.5 * absf(sin(now * 3.0))); FxDraw.ring(ci, s, q, q, 1, col("magic_green", 3, 0.7))
