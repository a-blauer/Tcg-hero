extends Node2D
## Draws enemy attack warnings on the ground: an outline of the area and a fill that closes in.
## 0.92.0: in whole pixels (FxDraw), not smooth arcs at the window's size: a crisp one-pixel edge in the warning's colour, a pale wash
## of it over the ground, and a brighter line that sweeps across as the moment comes, so you can read how long you have. It lies
## on the ground under everyone (World puts this node beneath the figures), and stays quiet: one edge, one wash, one sweep.
var world

## [edge, wash, sweep] per kind of warning: red for what is aimed at you, gold for a rally, green for a mending (0.57.0).
const TONES := {"": [["magic_red", 2, 0.85], ["magic_red", 1, 0.16], ["magic_red", 3, 0.9]], "buff": [["magic_gold", 2, 0.8], ["magic_gold", 1, 0.12], ["magic_gold", 3, 0.85]],
	"heal": [["magic_green", 2, 0.85], ["magic_green", 1, 0.16], ["magic_green", 3, 0.9]],
	"now": [["magic_gold", 4, 1.0], ["magic_gold", 2, 0.34], ["magic_gold", 3, 1.0]]}

## 0.94.0: every blow shows on the ground now, a plain bite or jab too (a "quiet" warning: its outline faint, its wash filling in), and in its
## last moment, the parry window (G.settings.parry), the whole mark turns bright gold with a second outline round it and a bright tick
## sounds if it is coming for you: block or parry then. Before this a plain blow had no mark at all, only the body drawing back.
func left_of(t: Dictionary) -> float:
	## Seconds until the warning goes off, or -1 if it does not say how long it takes.
	var w := float(t.get("w", t.get("dur", -1.0)))
	return (1.0 - clampf(float(t.get("t", 0.0)), 0.0, 1.0)) * w if w > 0.0 else -1.0
static func shape_of(t: Dictionary) -> String: return String(t.get("shape", "cone")) if String(t.kind) == "quiet" else String(t.kind)
func is_now(t: Dictionary) -> bool:
	if String(t.kind) in Creature.STAYS: return false
	var l := left_of(t); return l >= 0.0 and l <= float(G.settings.get("parry", 0.2)) and String(t.get("col", "")) == ""

var glows: Array = []      # 0.92.0: a faint light under each warning, so it still reads in the dark (only the dark shows it: by day the light map is full)

func _process(_dt: float) -> void:
	queue_redraw()
	if world == null: return
	var n := 0                                                      # the lights under the warnings (set here, not while drawing)
	for c in world.creatures:
		if not is_instance_valid(c) or n >= 12: continue
		var list: Array = c.extra.duplicate()
		if not c.tele.is_empty(): list.append(c.tele)
		for t in list:
			if float(t.get("wait", 0.0)) > 0.0 or n >= 12 or String(t.kind) in ["ringline", "post", "safe", "drag", "gale"]: continue
			var mid: Vector2 = t.pos; var r := float(t.get("r", 30.0)); var sh := shape_of(t)
			if sh == "cone": mid = t.pos + Vector2.RIGHT.rotated(t.dir.angle()) * t.r * 0.5; r = t.r * 0.6
			elif sh == "line": mid = t.pos + t.dir * t.len * 0.5; r = t.len * 0.5
			var now := is_now(t)
			_glow(n, mid, r, _tone("now" if now else String(t.get("col", "")), 2), (1.0 if now else clampf(t.t, 0.0, 1.0)) * (0.6 if t.kind == "quiet" and not now else 1.0)); n += 1
		if not c.tele.is_empty() and is_now(c.tele) and c.get_meta("glint", -1) != int(c.tele.get("id", 0)):      # the moment to block: a bright tick, if it is coming for you
			c.set_meta("glint", int(c.tele.get("id", 0)))
			if world.player != null and _threatens(c.tele, world.player.position):
				var was_src := Sfx.src; Sfx.src = c.global_position; Sfx.play("glint", 0.7); Sfx.src = was_src
	for i in range(n, glows.size()): (glows[i] as LightSpot).visible = false

func _glow(i: int, at: Vector2, r: float, col: Color, k: float) -> void:
	## The i-th warning's light: under its middle, as wide as it is, brighter as the moment comes.
	while glows.size() <= i:
		var l := Lighting.spot(self, "magic", Vector2.ZERO, 1.0, col); l.pulse = 0.0; l.glow = 0.0; glows.append(l)
	var g: LightSpot = glows[i]; g.visible = true; g.position = at; g.color = col; g.texture_scale = maxf(24.0, r * 1.15) / 128.0; g.energy = (0.25 + 0.35 * k) * (1.6 if world != null and not world.zone.is_empty() else 1.0)

func _threatens(t: Dictionary, at: Vector2) -> bool:
	## Whether someone standing at this spot is in the warning's reach (with a little to spare).
	var rel: Vector2 = at - Vector2(t.pos)
	match shape_of(t):
		"safe": return (t.spots as Array).all(func(q): return at.distance_to(q) > float(t.r))
		"circle": return rel.length() < float(t.r) + 10.0
		"cone": return rel.length() < float(t.r) + 14.0
		"line": return rel.dot(t.dir) > -8.0 and rel.dot(t.dir) < float(t.len) + 8.0 and absf(rel.dot(Vector2(t.dir).orthogonal())) < float(t.w) + 12.0
	return false

func _tone(col: String, i: int) -> Color:
	var e: Array = TONES.get(col, TONES[""])[i]; return FxDraw.c(String(e[0]), int(e[1]), float(e[2]))

func _draw() -> void:
	if world == null: return
	var ci := get_canvas_item(); FxDraw.snap_origin(ci, self)
	for c in world.creatures:
		if not is_instance_valid(c): continue
		var list: Array = c.extra.duplicate()
		if not c.tele.is_empty(): list.append(c.tele)
		for t in list:
			if float(t.get("wait", 0.0)) > 0.0: continue
			var col := "now" if is_now(t) else String(t.get("col", ""))
			var edge := _tone(col, 0); var fill := _tone(col, 1); var sweep := _tone(col, 2)
			if t.kind == "quiet" and col != "now": edge.a *= 0.85      # a plain blow: a touch fainter than a move's, until its moment
			_one(ci, t, edge, fill, sweep)
			if col == "now": _outer(ci, t, _tone("now", 0))

func _outer(ci: RID, t: Dictionary, edge: Color) -> void:
	## The second outline round a warning in its last moment, two pixels out: the mark seems to snap tight.
	if String(t.kind) == "safe": return
	match shape_of(t):
		"circle": FxDraw.ring(ci, t.pos, float(t.r) + 2.0, float(t.r) + 2.0, 1, edge)
		"cone":
			var p: Vector2 = t.pos; var a0: float = t.dir.angle() - t.half; var r := float(t.r) + 2.0; var last := p + Vector2.RIGHT.rotated(a0) * r
			for i in range(1, 13):
				var q := p + Vector2.RIGHT.rotated(a0 + t.half * 2.0 * i / 12.0) * r; FxDraw.line(ci, last, q, edge); last = q
		"line":
			var d: Vector2 = t.dir; var n: Vector2 = d.orthogonal() * (float(t.w) + 2.0); var a: Vector2 = t.pos - d * 2.0; var b: Vector2 = t.pos + d * (float(t.len) + 2.0)
			var q := [a + n, b + n, b - n, a - n]
			for i in 4: FxDraw.line(ci, q[i], q[(i + 1) % 4], edge)

func _one(ci: RID, t: Dictionary, edge: Color, fill: Color, sweep: Color) -> void:
	if BossGround.draw(ci, t, Time.get_ticks_msec() / 1000.0): return      # 1.7.0: what lies there in a boss's fight
	var k: float = clampf(t.t, 0.0, 1.0)
	if is_now(t): k = 1.0                                             # its moment: the wash fills the whole mark
	# 1.8.0: a move's mark shows its whole reach at once, in a thin wash, with a line two pixels thick round it: on dark ground the old hairline was lost
	var th := 1 if String(t.kind) == "quiet" else 2; var base := Color(fill, fill.a * (0.42 if th == 2 else 0.2))
	match shape_of(t):
		"circle":
			var p: Vector2 = t.pos; var r := float(t.r); var r0 := float(t.get("r0", 0.0))
			var cx := int(floor(p.x + 0.5)); var cy := int(floor(p.y + 0.5))
			if r0 > 0.0:                                              # a band, not a disc: safe inside it and safe beyond it
				var wd: float = (r - r0) * k
				if wd > 0.5: FxDraw.fill(ci, FxDraw.cut(FxDraw.disc_spans(cx, cy, r0 + wd, r0 + wd), FxDraw.disc_spans(cx, cy, r0, r0)), fill)
				FxDraw.ring(ci, p, r, r, 1, edge); FxDraw.ring(ci, p, r0, r0, 1, edge)
				if wd > 1.0: FxDraw.ring(ci, p, r0 + wd, r0 + wd, 1, sweep)
				return
			if k < 1.0: FxDraw.disc(ci, p, r, r, base)
			if r * k > 0.5: FxDraw.disc(ci, p, r * k, r * k, fill)        # the wash fills in from the middle as the moment comes
			FxDraw.ring(ci, p, r, r, th, edge)
			if r * k > 1.5: FxDraw.ring(ci, p, r * k, r * k, 1, sweep)
		"cone":
			var p2: Vector2 = t.pos; var a0: float = t.dir.angle() - t.half; var pts := PackedVector2Array([p2]); var pts2 := PackedVector2Array([p2])
			for i in 13:
				var a = a0 + t.half * 2.0 * i / 12.0
				pts.append(p2 + Vector2.RIGHT.rotated(a) * t.r); pts2.append(p2 + Vector2.RIGHT.rotated(a) * t.r * k)
			if k < 1.0: FxDraw.poly(ci, pts, base)
			if k > 0.03: FxDraw.poly(ci, pts2, fill)
			for i in pts.size() - 1: FxDraw.line(ci, pts[i], pts[i + 1], edge, th)
			FxDraw.line(ci, pts[pts.size() - 1], p2, edge, th)
			if k > 0.05:
				for i in range(1, pts2.size() - 1): FxDraw.line(ci, pts2[i], pts2[i + 1], sweep)
		"line":
			var d: Vector2 = t.dir; var n = d.orthogonal() * t.w
			var a: Vector2 = t.pos; var b: Vector2 = t.pos + d * t.len
			if k < 1.0 and t.len > 1.0: FxDraw.poly(ci, PackedVector2Array([a + n, b + n, b - n, a - n]), base)
			if k > 0.03 and t.len > 1.0: FxDraw.poly(ci, PackedVector2Array([a + n * k, b + n * k, b - n * k, a - n * k]), fill)
			var q := [a + n, b + n, b - n, a - n]
			for i in 4: FxDraw.line(ci, q[i], q[(i + 1) % 4], edge, th)
			if k > 0.08: FxDraw.line(ci, a + n * k, b + n * k, sweep); FxDraw.line(ci, a - n * k, b - n * k, sweep)
