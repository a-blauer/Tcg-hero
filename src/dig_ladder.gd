class_name DigLadder
extends Node2D
## 2.1.2: how somebody you meet underground got there: a rope ladder out of a hole in the roof, pegged down in what fell from it, with a lamp on it and the light that comes
## through the hole. Whoever brought goods along (a trader, somebody with a stall) has a rope with a hook beside it. Only a picture: you cannot climb it.
## Pictures: art_src/art521_ladder.py. Where it stands is worked out from what else stands in the cavern (`spot`), never drawn lots for, so that nothing in a layer moves.
const H := 176.0
var broken := false                # 2.1.3: it has given way: its lower half lies at its foot, and whoever came down it is stuck (DigRescue)
var goods := 0                    # which side the hook hangs on: -1, 1, or 0 for none
var t := randf() * 9.0; var beam := Node2D.new()
func _ready() -> void:
	beam.show_behind_parent = true; beam.material = Atmosphere.add_mat(); add_child(beam); beam.draw.connect(_beam)
func _process(dt: float) -> void: t += dt; queue_redraw(); beam.queue_redraw()
func _hue() -> Array:
	## What comes down the hole, and how much of it: daylight by day and moonlight at night in the upper layers, somebody's lamp farther down.
	if Dig.lv > 2: return [Color(1.0, 0.80, 0.50), 0.10]
	var h := G.hour(); var day := smoothstep(5.0, 7.5, h) * (1.0 - smoothstep(18.5, 21.0, h)); return [Color(0.55, 0.66, 1.0).lerp(Color(1.0, 0.94, 0.76), day), lerpf(0.09, 0.15, day)]
func _beam() -> void:
	var q := _hue(); var c: Color = q[0]; var a: float = float(q[1]) * (1.0 + 0.06 * sin(t * 0.8))
	for k in 4:                                                          # from the hole down, wider toward the ground, softer toward its edges
		var top := 9.0 + 4.0 * k; var low := 17.0 + 8.0 * k
		for j in 11:
			var y0 := -H + j * 16.0; var u0 := j / 11.0; var u1 := (j + 1) / 11.0; var hush := minf(1.0, (j + 0.5) / 4.0) * (1.0 - 0.45 * u0)
			beam.draw_colored_polygon(PackedVector2Array([Vector2(-lerpf(top, low, u0), y0).round(), Vector2(lerpf(top, low, u0), y0).round(), Vector2(lerpf(top, low, u1), y0 + 16.0).round(), Vector2(-lerpf(top, low, u1), y0 + 16.0).round()]), Color(c, a * 0.34 * hush))
	beam.draw_set_transform(Vector2.ZERO, 0.0, Vector2(1.0, 0.36))
	for k in 3: beam.draw_circle(Vector2.ZERO, 44.0 - 11.0 * k, Color(c, a * 0.30))      # where it lands
	beam.draw_set_transform(Vector2.ZERO)
	for k in 7:                                                          # dust turning in it
		var y := fposmod(-20.0 * k - t * (5.0 + k % 3), 150.0) - 150.0; var x := sin(t * 0.5 + k * 2.3) * (10.0 + k)
		beam.draw_rect(Rect2(Vector2(x, y).round(), Vector2(1, 1)), Color(c, 0.35 + 0.25 * sin(t * 1.4 + k)))
func _sway(y: float, k: float) -> float: return roundf(sin(t * 0.8 + y * 0.022) * k * sin(PI * clampf(y / H, 0.0, 1.0)))
func _draw() -> void:
	var tex: Texture2D = DB.t("dig/ladder"); draw_texture_rect_region(tex, Rect2(-23, -15, 46, 22), Rect2(56, 0, 46, 22))
	if goods != 0:
		var g := roundf(sin(t * 0.7) * 1.6); draw_set_transform(Vector2(28.0 * goods, 1.0), 0.0, Vector2(1.0, 0.36)); draw_circle(Vector2.ZERO, 9.0, Color(0.06, 0.04, 0.08, 0.30)); draw_set_transform(Vector2.ZERO)
		for j in 11: draw_texture_rect_region(tex, Rect2(28.0 * goods - 12.0 + roundf(g * j / 10.0), -H - 4.0 + j * 16.0, 24, 16), Rect2(31, j * 16.0, 24, 16))
	for j in (5 if broken else 11): draw_texture_rect_region(tex, Rect2(-15.0 + _sway(j * 16.0, 1.6), -H + j * 16.0, 30, 16), Rect2(0, j * 16.0, 30, 16))
	if broken: draw_texture_rect_region(tex, Rect2(-15.0 + _sway(80.0, 1.6), -H + 80.0, 30, 34), Rect2(104, 0, 30, 34)); draw_texture_rect_region(tex, Rect2(-27, -14, 54, 26), Rect2(104, 40, 54, 26))

# ------------------------------------------------------------------ where it stands
static func _held(d: Dig, c: Dictionary) -> Array:
	## What stands in a cavern, as [where in tiles, how far it reaches to each side, how tall it is, how deep it lies on the ground]: what the rooms put there, what can be used, and
	## what a place of its own has.
	var out := []; var m := Vector2(Vector2i(c.at))
	for q in c.props:
		var tx: Texture2D = DB.prop_tex(String(q[0])); out.append([Vector2(float(q[1]), float(q[2])), tx.get_width() / 32.0 if tx != null else 0.5, tx.get_height() / 16.0 if tx != null else 1.0, 0.0])
	for q in c.things: out.append([Vector2(float(q.x), float(q.y)), 1.0, 2.0, 0.0])
	if c.has("scene"):
		for s in Scenes.of(d.gen.z):
			if String(s.id) != String(c.scene): continue
			for k in ["folk", "read"]: for f in s.get(k, []): out.append([m + Vector2(float(f.at[0]), float(f.at[1])), 0.8, 2.0, 0.0])
			if s.has("find"): var fa: Array = s.find.get("at", [0, 0]); out.append([m + Vector2(float(fa[0]), float(fa[1])), 0.8, 1.0, 0.0])
			for f in s.get("flat", []): var a := Scenes.art(String(f[0])); if not a.is_empty(): out.append([m + Vector2(float(f[1]), float(f[2])), float(a.at[2]) / 32.0, 0.0, float(a.at[3]) / 32.0])
			for f in s.get("moves", []): var a := Scenes.art(String(f[0])); if not a.is_empty(): out.append([m + Vector2(float(f[1]), float(f[2])), 1.0, 2.0, 0.0])
	return out
static func _in_way(held: Array, p: Vector2, half: float) -> float:
	## How much is in the way of something that hangs down to this tile: what it would stand on, what it would hang in front of, and what would stand before its foot.
	var s := 0.0
	for q in held:
		var o: Vector2 = p - (q[0] as Vector2); var wide: float = q[1]; var tall: float = q[2]; var deep: float = q[3]
		if absf(o.x) >= wide + half + (0.6 if o.y < 0.0 else 0.0): continue
		if absf(o.y) < 1.1 + deep: s += 40.0
		elif o.y > 0.0 and o.y < 10.0: s += (1.0 + 1.5 * wide + 0.4 * tall + (14.0 if wide > 1.8 and tall > 3.0 else 0.0)) * (1.0 - o.y / 12.0) * (0.0 if tall == 0.0 else 1.0)      # (never across somebody's stall)
		elif o.y < 0.0 and -o.y < tall: s += 5.0 + tall
	return s
static func spot(d: Dig, c: Dictionary, who: Vector2, goods := false) -> Array:
	## [a free tile near somebody, which side of it the hook goes (0: none)]: beside or behind them and toward the wall, with as little as can be right behind it or before its foot. []: there is none.
	var held := _held(d, c); var best := []; var low := 1e9; var id := int(c.id); var free := func(p: Vector2i) -> bool:
		if not DigGen.inside(p.x, p.y) or int(d.gen.cav[p.y * Dig.W + p.x]) != id: return false
		var f := int(d.gen.floor_[p.y * Dig.W + p.x]); return (f < DigGen.F_WATER or f > DigGen.F_ICE) and not Dig.st().put.has(str(p.y * Dig.W + p.x)) and (d.w.solid[Dig.world_i(p.x, p.y)] & 3) == 0
	for p in c.tiles:
		var v := Vector2(p) - who; var e := v.length()
		if e < 1.9 or e > 10.0 or not free.call(p) or not free.call(p + Vector2i(1, 0)) or not free.call(p + Vector2i(-1, 0)): continue
		var s := absf(e - 3.4) * 0.8 + (1.5 if v.y > -0.8 else 0.0) + (3.0 if v.y > 0.5 else 0.0) + (2.0 if Vector2(p).distance_to(c.at) < 1.8 else 0.0) + _in_way(held, Vector2(p), 0.8); var side := 0
		if goods:                                                       # (the hook on whichever side has more room; without room on either it stands alone)
			var more := 4.0
			for k in [1, -1]:
				if not free.call(p + Vector2i(2 * k, 0)): continue
				var g := _in_way(held, Vector2(p) + Vector2(1.75 * k, 0.0), 0.5)
				if g < more: more = g; side = k
			s += more
		if s < low: low = s; best = [p, side]
	return best
