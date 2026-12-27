extends Node2D
## What is about to happen to the ground: drawn under everyone, in whole pixels (FxDraw), and as little of it as will do.
## 1.22.0: the ground is marked only where something comes down on it, up out of it or across it: a leap, a spell, falling stones, a boss's blow. A blow of an
## enemy's body is told by its body (Creature._rim_tick), and what is not a danger (a shout, a mending, a spell being gathered) is not marked at all.
## A mark is a lightly tinted patch with a thin broken edge. The edge closes up as the time runs out; when it is closed it brightens, CUE seconds before the ground
## goes, which is the same warning an enemy's flash gives. Marks that overlap are one patch with one edge round the whole of it.
## (They were washes of red with a second fill growing inside, turning gold at the end, one on top of another: in a crowd the ground was all of it red.)
##
## A mark's "show" says how much of it is drawn: 0 nothing; 1 only the far edge of the stroke, from the flash on ("from": how long before it lands that is); 2, or none given, all of it, from the start.
## Its "look", if it has one, is a picture of its own: "land" (a leaper's shadow where it will come down), "run" (which way it is about to charge), "shade" (an
## enemy that has slipped into its own shadow, on its way to you).
var world

const SHADE := Color(0.08, 0.05, 0.13, 0.13)      # a little darker, which shows on snow, sand and grass
const TINT := Color(0.95, 0.2, 0.15, 0.145)        # and a little redder, which shows on dark ground: whichever it is, you see which side of the line to be on
const HOT := Color(1.0, 0.26, 0.18, 0.1)
const EDGE := Color(1.0, 0.56, 0.42, 0.85)
const LIT := Color(1.0, 0.95, 0.84, 1.0)
const RED := Color(1.0, 0.27, 0.2, 0.9)

func lit() -> Color:
	## The edge of the last moment: pale on dark ground, red on snow and sand, where pale would be lost.
	return RED if world.player != null and (String(world.zone.get("biome", "")) if not world.zone.is_empty() else world.biome_at(world.player.position)) in ["tundra", "desert", "coast", "steppe"] else LIT

func left_of(t: Dictionary) -> float:
	## Seconds until the warning goes off, or -1 if it does not say how long it takes. (A blow's says it in "w", what lies on the ground in "dur"; "w" is a line's width too.)
	var w := float(t.get("dur", t.get("w", -1.0)))
	return (1.0 - clampf(float(t.get("t", 0.0)), 0.0, 1.0)) * w if w > 0.0 else -1.0
static func shape_of(t: Dictionary) -> String: return String(t.get("shape", "cone")) if String(t.kind) == "quiet" else String(t.kind)
func is_now(t: Dictionary) -> bool:
	## The last moment: dash, block or be gone.
	if String(t.kind) in Creature.STAYS: return false
	var l := left_of(t); return l >= 0.0 and l <= Creature.CUE and String(t.get("col", "")) == ""
func shown(t: Dictionary) -> bool:
	if float(t.get("wait", 0.0)) > 0.0 or String(t.kind) == "quiet": return false
	var s := int(t.get("show", 2)); return s == 2 or (s == 1 and left_of(t) <= float(t.get("from", Creature.CUE)))

var glows: Array = []      # 0.92.0: a faint light under each warning, so it still reads in the dark (only the dark shows it: by day the light map is full)

func _process(_dt: float) -> void:
	queue_redraw()
	if world == null: return
	var n := 0                                                      # the lights under the warnings (set here, not while drawing)
	for c in world.creatures:
		if not is_instance_valid(c): continue
		var list: Array = c.extra.duplicate()
		if not c.tele.is_empty(): list.append(c.tele)
		for t in list:
			if n >= 12 or String(t.kind) in ["ringline", "post", "safe", "drag", "gale"]: continue
			if not shown(t) and not (t == c.tele and c.since_cue() >= 0.0): continue
			var mid: Vector2 = t.pos; var r := float(t.get("r", 30.0)); var sh := shape_of(t); var now := is_now(t)
			if t == c.tele and int(t.get("show", 0)) < 2: mid = c.position + Vector2(0, -6); r = 18.0      # a blow of its body: a small light on the enemy itself, from the flash on
			elif sh == "cone": mid = t.pos + Vector2.RIGHT.rotated(t.dir.angle()) * t.r * 0.5; r = t.r * 0.6
			elif sh == "line": mid = t.pos + t.dir * t.len * 0.5; r = t.len * 0.5
			_glow(n, mid, r, LIT if now else EDGE, 1.0 if now else 0.6 * clampf(float(t.get("t", 0.0)), 0.0, 1.0)); n += 1
		if not c.tele.is_empty() and c.since_cue() >= 0.0 and c.get_meta("glint", -1) != int(c.tele.get("id", 0)):      # the flash: a bright tick with it, if it is coming for you
			c.set_meta("glint", int(c.tele.get("id", 0)))
			if world.player != null and _threatens(c.tele, world.player.position):
				var was_src := Sfx.src; Sfx.src = c.global_position; Sfx.play("glint", 0.8); Sfx.src = was_src
	for i in range(n, glows.size()): (glows[i] as LightSpot).visible = false

func _glow(i: int, at: Vector2, r: float, col: Color, k: float) -> void:
	## The i-th warning's light: under its middle, as wide as it is, brighter as the moment comes.
	while glows.size() <= i:
		var l := Lighting.spot(self, "magic", Vector2.ZERO, 1.0, col); l.pulse = 0.0; l.glow = 0.0; glows.append(l)
	var g: LightSpot = glows[i]; g.visible = true; g.position = at; g.color = Color(col, 1.0); g.texture_scale = maxf(24.0, r * 1.15) / 128.0; g.energy = (0.2 + 0.35 * k) * (1.6 if world != null and not world.zone.is_empty() else 1.0)

func _threatens(t: Dictionary, at: Vector2) -> bool:
	## Whether someone standing at this spot is in the warning's reach (with a little to spare).
	var rel: Vector2 = at - Vector2(t.pos)
	match shape_of(t):
		"safe": return (t.spots as Array).all(func(q): return at.distance_to(q) > float(t.r))
		"circle": return rel.length() < float(t.r) + 10.0
		"cone": return rel.length() < float(t.r) + 18.0
		"line": return rel.dot(t.dir) > -8.0 and rel.dot(t.dir) < float(t.len) + 14.0 and absf(rel.dot(Vector2(t.dir).orthogonal())) < float(t.get("wide", t.get("w", 6.0))) + 14.0
	return false

func _draw() -> void:
	if world == null: return
	var ci := get_canvas_item(); FxDraw.snap_origin(ci, self); var clock := Time.get_ticks_msec() / 1000.0
	var list := []; var key := 0
	for c in world.creatures:
		if not is_instance_valid(c): continue
		for t in (c.extra if c.tele.is_empty() else c.extra + [c.tele]):
			if not shown(t): continue
			if BossGround.draw(ci, t, clock): continue                  # 1.7.0: what lies there in a boss's fight
			match String(t.get("look", "")):
				"land": _land(ci, t); continue
				"run": _run(ci, t); continue
				"shade": _shade(ci, t, clock); continue
			if int(t.get("show", 2)) == 1: _reach(ci, t); continue
			list.append(t); key = hash([key, t.pos, t.get("r", 0.0), t.get("r0", 0.0), t.get("dir", 0.0), t.get("len", 0.0), t.get("half", 0.0), wide_of(t)])
	if list.is_empty(): _kept = {}; return
	if _kept.is_empty() or int(_kept.key) != key: _plan(list, key)      # its shape is worked out afresh only when a mark comes, goes or moves
	FxDraw.fill(ci, _kept.all, Color(SHADE, _kept.dim * SHADE.a)); FxDraw.fill(ci, _kept.all, Color(TINT, _kept.dim * TINT.a)); var hot := PackedInt32Array(); var bright := lit()
	for i in list.size():
		var t: Dictionary = list[i]; var now := is_now(t); var parts: Array = _kept.parts[i]
		if now: hot.append_array(spans_of(t, 1.0))
		for b in (4 if now else 1 + int(clampf(float(t.t), 0.0, 0.99) * 3.0)): FxDraw.fill(ci, parts[b], bright if now else EDGE)
	if not hot.is_empty(): FxDraw.fill(ci, FxDraw.merge(hot), Color(HOT, _kept.dim * HOT.a))
var _kept := {}

func _plan(list: Array, key: int) -> void:
	## The patch all of them make together, and for each its share of the edge round it, in four parts: dashes, and three rounds of filling in between them.
	var every := PackedInt32Array()
	for t in list: every += spans_of(t, 1.0)
	var all := FxDraw.merge(every); var rim := FxDraw.rim(all); var on := {}
	for i in range(0, rim.size(), 3):
		for x in range(rim[i], rim[i + 1] + 1): on[Vector2i(x, rim[i + 2])] = true
	var parts := []
	for t in list:
		var own := FxDraw.rim(FxDraw.merge(spans_of(t, 1.0))); var four := [PackedInt32Array(), PackedInt32Array(), PackedInt32Array(), PackedInt32Array()]; var c: Vector2 = t.pos; var round_ := shape_of(t) == "circle"; var d: Vector2 = t.get("dir", Vector2.RIGHT)
		for i in range(0, own.size(), 3):
			for x in range(own[i], own[i + 1] + 1):
				var q := Vector2i(x, own[i + 2])
				if not on.has(q): continue
				on.erase(q); var rel := Vector2(q) - c; var s := rel.angle() * float(t.r) if round_ else rel.dot(d) + absf(rel.dot(d.orthogonal())); var u := fposmod(s / 9.0, 1.0); var b := 0 if u < 0.5 else (1 if u < 0.66 else (2 if u < 0.83 else 3)); var arr: PackedInt32Array = four[b]
				if arr.size() > 0 and arr[arr.size() - 1] == q.y and arr[arr.size() - 2] == x - 1: arr[arr.size() - 2] = x
				else: arr.append_array(PackedInt32Array([x, x, q.y]))
				four[b] = arr
		parts.append(four)
	var area := 0
	for i in range(0, all.size(), 3): area += all[i + 1] - all[i] + 1
	_kept = {"key": key, "all": all, "parts": parts, "dim": clampf(1.1 - area / 60000.0, 0.85, 1.0) * (0.65 if world.player != null and world.biome_at(world.player.position) == "tundra" else 1.0)}      # a great patch is shaded less than a small one: its edge says it, and the ground is still to be seen

func _reach(ci: RID, t: Dictionary) -> void:
	## A wide stroke of the body: only how far it goes, a thin line before it.
	var p: Vector2 = (t.pos as Vector2).round(); var r := roundf(float(t.r) + 3.0)
	if shape_of(t) == "circle": FxDraw.ring(ci, p, r, r, 1, RED); return
	var a: float = (t.dir as Vector2).angle(); FxDraw.ring(ci, p, r, r, 1, RED, a - float(t.half), a + float(t.half))
func _run(ci: RID, t: Dictionary) -> void:
	## Which way it is about to charge: three strokes ahead of it, thinning out.
	var d: Vector2 = t.dir; var n := d.orthogonal(); var w := float(t.get("wide", 10.0)); var k := 1.0 - clampf(left_of(t) / Creature.CUE, 0.0, 1.0)
	for i in 3:
		var far := w + 8.0 + i * 15.0 + 5.0 * k; var tip: Vector2 = t.pos + d * (far + w * 0.7); var c := Color(RED, [0.95, 0.65, 0.4][i])
		FxDraw.line(ci, tip, t.pos + d * far + n * w * 0.8, c); FxDraw.line(ci, tip, t.pos + d * far - n * w * 0.8, c)
func _land(ci: RID, t: Dictionary) -> void:
	## Something comes down here: its shadow, larger and darker as it falls, and a thin edge where it reaches.
	var p: Vector2 = (t.pos as Vector2).round(); var r := roundf(float(t.r) + 1.0); var k := clampf(1.0 - left_of(t) / float(t.get("from", 0.72)), 0.0, 1.0)
	FxDraw.disc(ci, p, r, r, Color(SHADE, 0.14)); FxDraw.disc(ci, p, r * (0.3 + 0.45 * k), r * (0.3 + 0.45 * k) * 0.6, Color(SHADE, 0.30 + 0.25 * k)); FxDraw.ring(ci, p, r, r, 1, lit() if is_now(t) else EDGE)
func _shade(ci: RID, t: Dictionary, clock: float) -> void:
	## An enemy gone into its own shadow: a dark puddle that slides toward you, with two eyes in it, and stops where it will come up.
	var p: Vector2 = (t.pos as Vector2).round(); var pts := PackedVector2Array(); var grown := clampf(float(t.t) * 4.0, 0.15, 1.0)
	for i in 16: var a := TAU * i / 16.0; pts.append(p + Vector2(cos(a), sin(a) * 0.62) * 15.0 * grown * (1.0 + 0.10 * sin(a * 3.0 + clock * 9.0)))
	FxDraw.poly(ci, pts, Color(0.09, 0.06, 0.15, 0.72))
	if grown >= 1.0: for s in [-1.0, 1.0]: FxDraw.rect(ci, p.x + s * 4.0 - 1.0, p.y - 1.0, 2, 1, Color("ffb35a"))
	if left_of(t) < Creature.CUE + 0.2: FxDraw.ring(ci, p, float(t.r) + 2.0, float(t.r) + 2.0, 1, lit() if is_now(t) else EDGE)

static func wide_of(t: Dictionary) -> float: return float(t.get("wide", t.get("w", 0.0)))      # how wide a line is to either side
static func spans_of(t: Dictionary, k: float) -> PackedInt32Array:
	## The ground a warning covers, in rows of pixels; k: how much of it (1: all).
	match shape_of(t):
		"circle":
			var p: Vector2 = t.pos; var r := float(t.r); var r0 := float(t.get("r0", 0.0)); var cx := int(floor(p.x + 0.5)); var cy := int(floor(p.y + 0.5))
			if r0 > 0.0:                                              # a band, not a disc: safe inside it and safe beyond it
				var wd: float = (r - r0) * k; return FxDraw.cut(FxDraw.disc_spans(cx, cy, r0 + wd, r0 + wd), FxDraw.disc_spans(cx, cy, r0, r0)) if wd > 0.5 else PackedInt32Array()
			return FxDraw.disc_spans(cx, cy, r * k, r * k) if r * k > 0.5 else PackedInt32Array()
		"cone":
			if k < 0.03: return PackedInt32Array()
			var p2: Vector2 = t.pos; var a0: float = t.dir.angle() - t.half; var pts := PackedVector2Array([p2])
			for i in 13: pts.append(p2 + Vector2.RIGHT.rotated(a0 + t.half * 2.0 * i / 12.0) * t.r * k)
			return FxDraw.poly_spans(pts)
		"line":
			if k < 0.03 or t.len <= 1.0: return PackedInt32Array()
			var d: Vector2 = t.dir; var n: Vector2 = d.orthogonal() * wide_of(t) * k; var a: Vector2 = t.pos; var b: Vector2 = t.pos + d * t.len
			return FxDraw.poly_spans(PackedVector2Array([a + n, b + n, b - n, a - n]))
	return PackedInt32Array()
