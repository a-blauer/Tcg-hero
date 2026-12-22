class_name BossGround
## 1.7.0: what lies on the ground in a boss's fight and stays there: bad ground (slime, fire, frost, tar...), rings rolling out, beams, the
## line of the closed ring, and the whole-ground blow with its few safe places. Drawn in whole pixels in palette colors, under everyone (Telegraphs).
const POOL := {"slime": ["leaf", 1, 2, 4], "fire": ["fire", 1, 2, 4], "frost": ["ice", 2, 3, 4], "tar": ["shadow", 0, 1, 3], "spore": ["magic_violet", 0, 1, 3], "web": ["snow", 3, 4, 6], "sand": ["sand", 1, 2, 4], "blood": ["cloth_red", 0, 1, 3],
	"light": ["magic_pink", 1, 2, 4], "bog": ["grass_swamp", 0, 1, 3], "water": ["crystal_blue", 1, 2, 4], "spark": ["magic_gold", 1, 2, 4], "bramble": ["leaf_dark", 0, 1, 3], "bone": ["fur_cream", 0, 1, 3], "honey": ["gold", 1, 2, 4]}
const LOOK := {"earth": "sand", "water": "crystal_blue", "fire": "fire", "frost": "ice", "spark": "magic_gold", "light": "magic_pink", "slime": "leaf", "bone": "fur_cream", "spore": "magic_violet", "shadow": "magic_violet"}
static func col(ramp: String, i: int, a := 1.0) -> Color: var n := FxDraw.ramp(ramp).size(); return FxDraw.c(ramp, mini(i, n - 1), a)

static func draw(ci: RID, t: Dictionary, now: float) -> bool:
	## True if it was one of these.
	match String(t.kind):
		"pool": _pool(ci, t, now)
		"surge": _surge(ci, t, now)
		"beam": _beam(ci, t, now)
		"safe": _safe(ci, t, now)
		"ringline":
			FxDraw.ring(ci, t.pos, float(t.rx) + 1.0, float(t.ry) + 1.0, 2, col("shadow", 0, 0.5)); FxDraw.ring(ci, t.pos, float(t.rx), float(t.ry), 1, col({"fire": "fire", "frost": "ice", "nature": "leaf", "water": "crystal_blue", "storm": "magic_gold", "crystal": "magic_pink", "shadow": "magic_violet"}.get(String(t.el), "sand"), 3, 0.9))
		"drag":
			for i in 3: var r := 160.0 - fmod(now * absf(float(t.f)) * 1.2 + i * 50.0, 150.0) if float(t.f) > 0.0 else 12.0 + fmod(now * absf(float(t.f)) * 1.2 + i * 50.0, 150.0); FxDraw.ring(ci, t.pos, r, r * 0.8, 1, col("foam", 2, 0.4))
		"gale":
			var d: Vector2 = t.dir
			for i in 26:
				var h := float((i * 7919) % 1000) / 1000.0; var k := fmod(now * (1.1 + h * 0.6) + h * 7.0, 1.0); var q: Vector2 = t.pos + d * (k - 0.5) * 460.0 + d.orthogonal() * (h - 0.5) * 300.0
				FxDraw.line(ci, q, q + d * (10.0 + h * 12.0), col("foam", 2, 0.5))
		"post": pass
		_: return false
	return true

static func _blob(t: Dictionary, r: float) -> PackedVector2Array:
	var out := PackedVector2Array(); var sd := int(t.get("seed", 1)); var n := 18
	for i in n: var a := TAU * i / n; var k := 1.0 + 0.10 * sin(a * 3.0 + sd) + 0.07 * sin(a * 5.0 + sd * 1.7); out.append((t.pos + Vector2(cos(a), sin(a) * 0.8) * r * k).round())
	return out
static func _pool(ci: RID, t: Dictionary, now: float) -> void:
	var life := float(t.dur); var age := float(t.t) * life; var grow := clampf(age / 0.35, 0.0, 1.0) * clampf((life - age) / 0.6, 0.0, 1.0); var r := float(t.r) * grow
	if r < 2.0: return
	var P: Array = POOL.get(String(t.look), POOL.slime); var ramp := String(P[0]); var see := 0.92 if String(t.look) != "web" else 0.6
	FxDraw.poly(ci, _blob(t, r), col(ramp, int(P[1]), see))
	if r > 6.0: FxDraw.poly(ci, _blob(t, r - 2.0), col(ramp, int(P[2]), see))
	var sd := int(t.get("seed", 1)); var hot: bool = String(t.look) in ["fire", "spark", "light"]
	for i in int(r / 3.0) + 2:                                          # it is never quite still: bubbles, embers or glints come and go on it
		var h := fmod(sd * 0.37 + i * 0.618, 1.0); var a := h * TAU * 5.0; var q: Vector2 = t.pos + Vector2(cos(a), sin(a) * 0.8) * r * (0.2 + 0.65 * fmod(h * 7.3, 1.0)); var k := fmod(now * 0.8 + h * 3.0, 1.0)
		if hot: FxDraw.px(ci, q - Vector2(0, k * 7.0), col(ramp, int(P[3]), 1.0 - k * 0.6), 2 if k < 0.4 else 1)
		elif String(t.look) == "web": FxDraw.line(ci, t.pos, q, col(ramp, int(P[3]), 0.7))
		elif String(t.look) == "bramble": FxDraw.line(ci, q, q + Vector2(3 if i % 2 else -3, -4), col("leaf", 2)); FxDraw.px(ci, q + Vector2(3 if i % 2 else -3, -5), col("leaf", 4))
		elif k < 0.7: var b := 1.0 + 1.6 * k; FxDraw.ring(ci, q, b, b * 0.8, 1, col(ramp, int(P[3]), 0.9))
		else: FxDraw.px(ci, q, col(ramp, int(P[3])))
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
static func _beam(ci: RID, t: Dictionary, now: float) -> void:
	var a: Vector2 = t.pos; var b: Vector2 = a + (t.dir as Vector2) * float(t.len); var side: Vector2 = (t.dir as Vector2).orthogonal(); var ramp: String = LOOK.get(String(t.look), "magic_pink")
	if float(t.warm) > 0.0:                                          # it is about to be lit: two thin lines closing on each other
		var k := clampf(float(t.warm) / 0.9, 0.0, 1.0); for s in [-1.0, 1.0]: FxDraw.line(ci, a + side * s * float(t.w) * k, b + side * s * float(t.w) * k, col("magic_red", 3, 0.9))
		FxDraw.line(ci, a, b, col("magic_red", 2, 0.45)); return
	var w := float(t.w) + (1.0 if int(now * 20.0) % 2 == 0 else 0.0)
	for q in [[w + 1.0, 1, 0.9], [w * 0.7, 3, 1.0], [w * 0.3, 5, 1.0]]: FxDraw.poly(ci, PackedVector2Array([a + side * q[0], b + side * q[0], b - side * q[0], a - side * q[0]]), col(ramp, int(q[1]), float(q[2])))
	FxDraw.disc(ci, b, w * 1.5, w * 1.2, col(ramp, 4)); FxDraw.disc(ci, a, w * 1.3, w, col(ramp, 4))
	for i in int(float(t.len) / 18.0): var h := fmod(i * 0.618 + now * 1.7, 1.0); FxDraw.px(ci, a.lerp(b, h) + side * (w + 2.0 + 3.0 * sin(i * 2.0 + now * 8.0)), col(ramp, 4))
static func _safe(ci: RID, t: Dictionary, now: float) -> void:
	## Red closes in on the places that are safe, which stay clear and are ringed in white.
	var k := clampf(float(t.t), 0.0, 1.0); var c0: Vector2 = t.pos; var rows := FxDraw.disc_spans(int(c0.x), int(c0.y), float(t.rx), float(t.ry))
	for s in t.spots: rows = FxDraw.cut(rows, FxDraw.disc_spans(int(s.x), int(s.y), float(t.r), float(t.r)))
	FxDraw.fill(ci, rows, col("magic_red", 1, 0.12 + 0.24 * k))
	for s in t.spots: FxDraw.ring(ci, s, float(t.r), float(t.r), 1, col("foam", 2, 0.9)); var q := float(t.r) * (0.5 + 0.5 * absf(sin(now * 3.0))); FxDraw.ring(ci, s, q, q, 1, col("magic_green", 3, 0.7))
