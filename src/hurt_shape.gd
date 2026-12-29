class_name HurtShape
extends RefCounted
## 1.23.0: where a creature's body is, just as it is drawn, and whether something touches it. Every shot, beam, blade and blast of a hero's asks this.
## Until now all of them looked for a small circle round its feet, while the body stands twenty to a hundred pixels above them: of the shots that went
## across an enemy's picture three in ten did nothing, and seven in ten with the great beasts (dev_tools/aim.gd counts them).
##   the bars           a stack of them for every movement and every side it is seen from, made from its pictures by art_src/art400_sheets.py (Clay.bars).
## All points here are where a thing is SEEN, not the ground under it: a shot is drawn some way up (HeroShot.seen), a creature stands on its position.
const PAD := 2.0                    # a little kinder than the picture
const FAR := 190.0                  # no body reaches farther than this from where it stands
static func bars(c) -> Array:
	## The bars of its body in the world, from the picture it stands in at this moment: turned the way it faces, as big as it is drawn, as high as it has leapt.
	var spr: Sprite2D = c.spr; var out := []
	if spr == null or not is_instance_valid(spr): return [Rect2(c.position.x - c.radius, c.position.y - c.drawn_h, c.radius * 2.0, c.drawn_h)]
	var Q: PackedInt32Array = c.body.bars(); var kk: float = c.body.k; var at: Vector2 = c.position + spr.position + Vector2(0, c.body.lift()); var gone := 0.0      # 1.28.0: kept with its pictures, from the point it stands on
	if c.act in ["under", "out"]: gone = c.drawn_h * clampf(c.act_t / maxf(0.01, c.act_d), 0.0, 1.0); gone = gone if c.act == "under" else c.drawn_h - gone
	for i in range(0, Q.size() - 3, 4):
		var a0 := float(Q[i + 2]) * kk; var a1 := float(Q[i + 3]) * kk; var b0 := float(Q[i]) * kk + gone; var b1 := float(Q[i + 1]) * kk + gone
		if gone > 0.0: b1 = minf(b1, 1.0); if b1 - b0 < 1.0: continue
		if spr.flip_h: var t := a0; a0 = -a1; a1 = -t
		out.append(Rect2(at.x + a0, at.y + b0, a1 - a0, b1 - b0))
	return out if not out.is_empty() else [Rect2(c.position.x - c.radius, c.position.y - c.drawn_h, c.radius * 2.0, c.drawn_h)]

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
		var wide: float = float(c.cell); var up: float = m.y - c.position.y      # (is it anywhere near? The picture is this big, and stands on its place, or as far over it as it has leapt)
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
