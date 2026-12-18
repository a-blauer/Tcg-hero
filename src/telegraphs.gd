extends Node2D
## Draws enemy attack warnings on the ground: an outline of the area and a fill that closes in.
## 0.92.0: in whole pixels (FxDraw), not smooth arcs at the window's size: a crisp one-pixel edge in the warning's colour, a pale wash
## of it over the ground, and a brighter line that sweeps across as the moment comes, so you can read how long you have. It lies
## on the ground under everyone (World puts this node beneath the figures), and stays quiet: one edge, one wash, one sweep.
var world

## [edge, wash, sweep] per kind of warning: red for what is aimed at you, gold for a rally, green for a mending (0.57.0).
const TONES := {"": [["magic_red", 2, 0.85], ["magic_red", 1, 0.16], ["magic_red", 3, 0.9]], "buff": [["magic_gold", 2, 0.8], ["magic_gold", 1, 0.12], ["magic_gold", 3, 0.85]],
	"heal": [["magic_green", 2, 0.85], ["magic_green", 1, 0.16], ["magic_green", 3, 0.9]]}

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
			if float(t.get("wait", 0.0)) > 0.0 or n >= 12: continue
			var mid: Vector2 = t.pos; var r := float(t.get("r", 30.0))
			if t.kind == "cone": mid = t.pos + Vector2.RIGHT.rotated(t.dir.angle()) * t.r * 0.5; r = t.r * 0.6
			elif t.kind == "line": mid = t.pos + t.dir * t.len * 0.5; r = t.len * 0.5
			_glow(n, mid, r, _tone(String(t.get("col", "")), 2), clampf(t.t, 0.0, 1.0)); n += 1
	for i in range(n, glows.size()): (glows[i] as LightSpot).visible = false

func _glow(i: int, at: Vector2, r: float, col: Color, k: float) -> void:
	## The i-th warning's light: under its middle, as wide as it is, brighter as the moment comes.
	while glows.size() <= i:
		var l := Lighting.spot(self, "magic", Vector2.ZERO, 1.0, col); l.pulse = 0.0; l.glow = 0.0; glows.append(l)
	var g: LightSpot = glows[i]; g.visible = true; g.position = at; g.color = col; g.texture_scale = maxf(24.0, r * 1.15) / 128.0; g.energy = 0.25 + 0.35 * k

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
			var col := String(t.get("col", ""))
			_one(ci, t, _tone(col, 0), _tone(col, 1), _tone(col, 2))

func _one(ci: RID, t: Dictionary, edge: Color, fill: Color, sweep: Color) -> void:
	var k: float = clampf(t.t, 0.0, 1.0)
	match t.kind:
		"circle":
			var p: Vector2 = t.pos; var r := float(t.r); var r0 := float(t.get("r0", 0.0))
			var cx := int(floor(p.x + 0.5)); var cy := int(floor(p.y + 0.5))
			if r0 > 0.0:                                              # a band, not a disc: safe inside it and safe beyond it
				var wd: float = (r - r0) * k
				if wd > 0.5: FxDraw.fill(ci, FxDraw.cut(FxDraw.disc_spans(cx, cy, r0 + wd, r0 + wd), FxDraw.disc_spans(cx, cy, r0, r0)), fill)
				FxDraw.ring(ci, p, r, r, 1, edge); FxDraw.ring(ci, p, r0, r0, 1, edge)
				if wd > 1.0: FxDraw.ring(ci, p, r0 + wd, r0 + wd, 1, sweep)
				return
			if r * k > 0.5: FxDraw.disc(ci, p, r * k, r * k, fill)        # the wash fills in from the middle as the moment comes
			FxDraw.ring(ci, p, r, r, 1, edge)
			if r * k > 1.5: FxDraw.ring(ci, p, r * k, r * k, 1, sweep)
		"cone":
			var p2: Vector2 = t.pos; var a0: float = t.dir.angle() - t.half; var pts := PackedVector2Array([p2]); var pts2 := PackedVector2Array([p2])
			for i in 13:
				var a = a0 + t.half * 2.0 * i / 12.0
				pts.append(p2 + Vector2.RIGHT.rotated(a) * t.r); pts2.append(p2 + Vector2.RIGHT.rotated(a) * t.r * k)
			if k > 0.03: FxDraw.poly(ci, pts2, fill)
			for i in pts.size() - 1: FxDraw.line(ci, pts[i], pts[i + 1], edge)
			FxDraw.line(ci, pts[pts.size() - 1], p2, edge)
			if k > 0.05:
				for i in range(1, pts2.size() - 1): FxDraw.line(ci, pts2[i], pts2[i + 1], sweep)
		"line":
			var d: Vector2 = t.dir; var n = d.orthogonal() * t.w
			var a: Vector2 = t.pos; var b: Vector2 = t.pos + d * t.len
			if k > 0.03 and t.len > 1.0: FxDraw.poly(ci, PackedVector2Array([a + n * k, b + n * k, b - n * k, a - n * k]), fill)
			var q := [a + n, b + n, b - n, a - n]
			for i in 4: FxDraw.line(ci, q[i], q[(i + 1) % 4], edge)
			if k > 0.08: FxDraw.line(ci, a + n * k, b + n * k, sweep); FxDraw.line(ci, a - n * k, b - n * k, sweep)
