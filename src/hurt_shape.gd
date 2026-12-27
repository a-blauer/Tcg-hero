class_name HurtShape
extends RefCounted
## 1.23.0: where a creature's body is, just as it is drawn, and whether something touches it. Every shot, beam, blade and blast of a hero's asks this.
## Until now all of them looked for a small circle round its feet, while the body stands twenty to a hundred pixels above them: of the shots that went
## across an enemy's picture three in ten did nothing, and seven in ten with the great beasts (dev_tools/aim.gd counts them).
##   data/bodies.json   a stack of bars for every sheet and every side it is seen from, made from the pictures by art_src/art340_bodies.py. Run that
##                      after changing a creature's sheet.
## All points here are where a thing is SEEN, not the ground under it: a shot is drawn some way up (HeroShot.seen), a creature stands on its position.
const PAD := 2.0                    # a little kinder than the picture
const WHICH := {0: "s0", 1: "s0", 2: "s1", 3: "s1", 4: "s1", 5: "s1", 15: "s1", 16: "s1", 17: "s1", 18: "s1", 6: "s2", 9: "s2", 7: "s3", 10: "s3", 8: "s4", 21: "f2", 22: "f3", 23: "b2", 24: "b3"}
const FAR := 190.0                  # no body reaches farther than this from where it stands
static var _all := {}

static func sheet(id: String) -> Dictionary:
	if _all.is_empty(): var q = JSON.parse_string(FileAccess.get_file_as_string("res://data/bodies.json")); _all = q if q is Dictionary else {"": {}}
	return _all.get(id, {})

static func bars(c) -> Array:
	## The bars of its body in the world, from the picture it stands in at this moment: turned the way it faces, as big as it is drawn, as high as it has leapt.
	var spr: Sprite2D = c.spr; var out := []
	if spr == null or not is_instance_valid(spr): return [Rect2(c.position.x - c.radius, c.position.y - c.drawn_h, c.radius * 2.0, c.drawn_h)]
	var r := spr.region_rect; var id := String(c.inst.get("art", c.inst.sp)); var acting: bool = c.act_tex != null and spr.texture == c.act_tex; var L: Array; var k := 1.0; var full := float(c.cell)
	if acting:
		var A: Dictionary = sheet(id + "_act"); full = float(Creature.ACT_CELL)
		L = (A.get("a", {}) as Dictionary).get(str(int(r.position.y / full) * int(spr.texture.get_width() / full) + int(r.position.x / full)), [])
	if L.is_empty():
		var D := sheet(id)
		if D.is_empty(): D = sheet(String(c.inst.sp))
		if not D.is_empty(): var side: String = ["s", "f", "b"][clampi(c.view, 0, 2)]; L = D.get(String(WHICH.get(int(r.position.x / full), "")), D.get(side, D.get("s", []))) if not acting else D.get(side, []); k = float(c.cell) / float(D.cell)
	if L.is_empty(): return [Rect2(c.position.x - c.radius, c.position.y - c.drawn_h, c.radius * 2.0, c.drawn_h)]
	var sc: Vector2 = spr.scale; var foot: Vector2 = c.position + spr.position + (spr.offset + Vector2(0, r.size.y * 0.5 - 3.0)) * sc; k *= sc.x; var sunk := maxf(0.0, full - r.size.y) * sc.y      # (going into the ground: what is left of it stands lower, and is cut off at the grass)
	for i in range(0, L.size() - 3, 4):
		var x0 := float(L[i + 2]) * k; var x1 := float(L[i + 3]) * k; var y0 := float(L[i]) * k + sunk; var y1 := float(L[i + 1]) * k + sunk
		if sunk > 0.0: y1 = minf(y1, 1.0); if y1 - y0 < 1.0: continue
		if spr.flip_h: var t := x0; x0 = -x1; x1 = -t
		out.append(Rect2(foot.x + x0, foot.y + y0, x1 - x0, y1 - y0))
	return out

static func hittable(c) -> bool: return is_instance_valid(c) and c.state != Creature.S_DEAD and c.away_t <= 0.0

static func _cut(q: Rect2, a: Vector2, d: Vector2) -> float:
	## How far along the way from a to a + d it first comes into the box q, 0 to 1; 9 if it never does.
	var lo := 0.0; var hi := 1.0
	for i in 2:
		if absf(d[i]) < 0.0001:
			if a[i] < q.position[i] or a[i] > q.end[i]: return 9.0
			continue
		var u := (q.position[i] - a[i]) / d[i]; var v := (q.end[i] - a[i]) / d[i]
		lo = maxf(lo, minf(u, v)); hi = minf(hi, maxf(u, v))
		if lo > hi: return 9.0
	return lo

static func meets(c, a: Vector2, b: Vector2, r := 1.0) -> float:
	## How far along the way from a to b something r thick to each side first touches its body, 0 to 1; 9 if it does not.
	var box: Rect2 = c.hurt_box().grow(r + PAD); var d := b - a; var best := 9.0
	if _cut(box, a, d) > 1.0: return 9.0
	for q in c.hurt(): best = minf(best, _cut((q as Rect2).grow(r + PAD), a, d))
	return best

static func along(w, a: Vector2, b: Vector2, r := 1.0) -> Array:
	## Everyone something flying from a to b touches, in the order it comes to them: [[how far along, who], ...].
	var out := []; var m := (a + b) * 0.5; var far := a.distance_to(b) * 0.5 + r + PAD + 8.0
	for c in w.creatures:
		if not hittable(c) or c.spr == null: continue
		var wide: float = float(Creature.ACT_CELL if c.act_tex != null else c.cell) * float(c.base_scale); var up: float = m.y - c.position.y      # (is it anywhere near? The picture is this big, and stands on its place, or as far over it as it has leapt)
		if absf(m.x - c.position.x) > wide * 0.5 + far or up > far or up < -wide - far + minf(0.0, c.spr.position.y): continue
		var k := meets(c, a, b, r)
		if k <= 1.0: out.append([k, c])
	if out.size() > 1: out.sort_custom(func(x, y): return float(x[0]) < float(y[0]) if absf(float(x[0]) - float(y[0])) > 0.001 else x[1].position.y > y[1].position.y)      # (two at once: the one standing in front)
	return out

static func nearest(c, p: Vector2) -> Vector2:
	## The point of its body nearest to p (p itself, if it lies on it).
	var best := p; var bd := 1e12
	for q in c.hurt():
		var o := Vector2(clampf(p.x, q.position.x, q.end.x), clampf(p.y, q.position.y, q.end.y)); var d := o.distance_squared_to(p)
		if d < bd: bd = d; best = o
	return best
static func gap(c, p: Vector2) -> float: return nearest(c, p).distance_to(p)

static func mid(c) -> Vector2:
	## The middle of its body.
	var s := Vector2.ZERO; var n := 0.0
	for q in c.hurt(): var a: float = q.size.x * q.size.y; s += q.get_center() * a; n += a
	return s / n if n > 0.0 else c.position + Vector2(0, -c.drawn_h * 0.5)

static func low_gap(c, p: Vector2) -> float:
	## How far a spot on the ground is from what it stands on: the lowest part of its body.
	var bd := 1e9; var B: Rect2 = c.hurt_box(); var line := B.end.y - maxf(12.0, minf(26.0, B.size.y * 0.35))
	for q in c.hurt():
		if q.end.y < line: continue
		bd = minf(bd, Vector2(clampf(p.x, q.position.x, q.end.x), clampf(p.y, maxf(q.position.y, line), q.end.y)).distance_to(p))
	return bd

static func reached(c, at: Vector2, r: float, air := false) -> bool:
	## Whether a blast (or a ring on the ground) r wide, whose middle lies on the ground at `at`, reaches it. air: it goes off at the height of a body, so a head or a wing counts too.
	if c.position.distance_to(at) < r + c.radius: return true
	if absf(c.position.x - at.x) > FAR + r or absf(c.position.y - at.y) > FAR + r: return false
	return low_gap(c, at) < r * 0.92 or (air and gap(c, at + Vector2(0, -8)) < r * 0.8)
static func within(w, at: Vector2, r: float, air := false) -> Array:
	var out := []
	for c in w.creatures: if hittable(c) and reached(c, at, r, air): out.append(c)
	return out

static func pointed(w, at: Vector2, slack := 4.0):
	## Whoever the pointer is on (the one in front, where two overlap), or null.
	var best = null
	for c in w.creatures:
		if not hittable(c) or absf(c.position.x - at.x) > FAR or absf(c.position.y - at.y) > FAR or not (c.hurt_box() as Rect2).grow(slack).has_point(at): continue
		if gap(c, at) <= slack and (best == null or c.position.y > best.position.y): best = c
	return best
