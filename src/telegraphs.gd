extends Node2D
## Draws enemy attack warnings on the ground: an outline of the area and a fill that closes in.
## 0.92.0: in whole pixels (FxDraw), not smooth arcs at the window's size: a crisp one-pixel edge in the warning's colour, a pale wash
## of it over the ground, and a brighter line that sweeps across as the moment comes, so you can read how long you have. It lies
## on the ground under everyone (World puts this node beneath the figures), and stays quiet: one edge, one wash, one sweep.
## 1.10.0: calm in a crowd. A plain bite, jab or shot marks nothing on the ground any more: the enemy itself lights up (Creature.rim), brighter
## as the blow comes, and flashes gold in the moment to block. Only moves mark the ground, and all that lies there at once is drawn as ONE
## shape: one wash and one outline round the whole of the danger, however many marks overlap in it.
var world

## [edge, wash, sweep] per kind of warning: red for what is aimed at you, gold for a rally, green for a mending (0.57.0).
const TONES := {"": [["magic_red", 2, 0.85], ["magic_red", 1, 0.16], ["magic_red", 3, 0.9]], "buff": [["magic_gold", 2, 0.8], ["magic_gold", 1, 0.12], ["magic_gold", 3, 0.85]],
	"heal": [["magic_green", 2, 0.85], ["magic_green", 1, 0.16], ["magic_green", 3, 0.9]],
	"now": [["magic_gold", 4, 1.0], ["magic_gold", 2, 0.34], ["magic_gold", 3, 1.0]]}

## 0.94.0: in a warning's last moment, the parry window (G.settings.parry), it turns bright gold and a bright tick sounds if it is coming for
## you: block or parry then.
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
			if t.kind == "quiet":                                      # a plain blow: only a small light on the enemy itself, at the moment to block
				if not now: continue
				mid = c.position + Vector2(0, -6); r = 16.0
			_glow(n, mid, r, _tone("now" if now else String(t.get("col", "")), 2), (1.0 if now else clampf(t.t, 0.0, 1.0))); n += 1
		if not c.tele.is_empty() and is_now(c.tele) and c.get_meta("glint", -1) != int(c.tele.get("id", 0)):      # the moment to block: a bright tick, if it is coming for you
			c.set_meta("glint", int(c.tele.get("id", 0)))
			if world.player != null and _threatens(c.tele, world.player.position):
				FxSheet.play(world.fx_root, "gleam", c.position + Vector2(0, -c.drawn_h * 0.75 + c.spr.position.y), "magic_gold")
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
	var ci := get_canvas_item(); FxDraw.snap_origin(ci, self); var clock := Time.get_ticks_msec() / 1000.0
	var whole := {}; var filled := {}; var hot := PackedInt32Array(); var key := {}      # by tone: all the ground in danger, how much of it has filled in, and what goes off now
	for c in world.creatures:
		if not is_instance_valid(c): continue
		var list: Array = c.extra.duplicate()
		if not c.tele.is_empty(): list.append(c.tele)
		for t in list:
			if float(t.get("wait", 0.0)) > 0.0 or t.kind == "quiet": continue
			if BossGround.draw(ci, t, clock): continue                  # 1.7.0: what lies there in a boss's fight
			var tone := String(t.get("col", "")); var now := is_now(t)
			if not whole.has(tone): whole[tone] = PackedInt32Array(); filled[tone] = PackedInt32Array(); key[tone] = 0
			var sp := spans_of(t, 1.0); whole[tone] += sp; key[tone] = hash([key[tone], t.pos, t.get("r", 0.0), t.get("r0", 0.0), t.get("dir", 0.0), t.get("len", 0.0), t.get("w", 0.0) if shape_of(t) == "line" else 0.0])
			if now: hot.append_array(sp)
			else: filled[tone] += spans_of(t, clampf(float(t.t), 0.0, 1.0))
	for tone in whole:
		if not _kept.has(tone) or _kept[tone].key != key[tone]: var all := FxDraw.merge(whole[tone]); _kept[tone] = {"key": key[tone], "all": all, "edge": FxDraw.rim(all)}      # the outline is worked out afresh only when a mark comes, goes or moves
		var fill := _tone(tone, 1)
		FxDraw.fill(ci, _kept[tone].all, Color(fill, fill.a * 0.6)); FxDraw.fill(ci, FxDraw.merge(filled[tone]), Color(fill, fill.a * 0.9)); FxDraw.fill(ci, _kept[tone].edge, _tone(tone, 0))
	if not hot.is_empty(): var h := FxDraw.merge(hot); FxDraw.fill(ci, h, _tone("now", 1)); FxDraw.fill(ci, FxDraw.rim(h), _tone("now", 0))
var _kept := {}

static func spans_of(t: Dictionary, k: float) -> PackedInt32Array:
	## The ground a warning covers, in rows of pixels; k: how far it has filled in (1: all of it).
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
			var d: Vector2 = t.dir; var n: Vector2 = d.orthogonal() * t.w * k; var a: Vector2 = t.pos; var b: Vector2 = t.pos + d * t.len
			return FxDraw.poly_spans(PackedVector2Array([a + n, b + n, b - n, a - n]))
	return PackedInt32Array()
