class_name PlanScale
## The zones were drawn at one size and are built at another (0.49.0: half the ground, so 0.7071 of the way in each direction). Every place in a hand-drawn
## plan is moved in toward the middle by that much, big clearings, lakes and woods shrink with it, and what is small (a yard, a shrine's step, a path) stays
## the size it was drawn, since it was sized to the screen. A wood on half the ground holds half the trees.

const K := 0.4937            # 0.63.0: each zone has 35% less ground again (0.7071 x 0.8062): 0.325 of what was drawn
const OLD_ZH := 880.0       # the rows a zone was drawn on

static func x(v, zone: bool) -> float: return (640.0 + (float(v) - 640.0) * K) if zone else float(v) * K
static func y(v, zone: bool) -> float:
	## Past the foot of the first zone (the neck of land down to the city gate) nothing is squeezed: what was drawn by the gate stays by the gate.
	return (OLD_ZH * K + (float(v) - OLD_ZH)) if zone and float(v) > OLD_ZH else float(v) * K
static func r(v) -> float: return float(v) if float(v) <= 10.0 else maxf(10.0, float(v) * K)
static func pts(list: Array, zone: bool) -> Array:
	var out := []
	for q in list: out.append([roundi(x(q[0], zone)), roundi(y(q[1], zone))] + (q as Array).slice(2))
	return out
static func _n(n, r0, r1, a0, a1) -> int:
	## How many of something fit when its patch went from r0 by a0 to r1 by a1.
	return maxi(3, roundi(float(n) * (float(r1) * float(a1)) / maxf(1.0, float(r0) * float(a0))))

static func feats(list: Array, zone: bool) -> Array:
	var out := []
	for f0 in list:
		var f: Array = (f0 as Array).duplicate(true); var k := String(f[0])
		match k:
			"cliff": f[1] = pts(f[1], zone); f[2] = maxf(1.2, float(f[2]) * 0.85 * minf(1.0, K / 0.5701))      # 0.67.0: a wall thins with the zone, so the gaps left between walls stay gaps
			"track", "boards", "road": f[1] = pts(f[1], zone)
			"river":
				f[1] = pts(f[1], zone)
				if float(f[2]) >= 3.0: f[2] = maxf(2.5, float(f[2]) * K)
			"bay", "patch", "lake": f[1] = roundi(x(f[1], zone)); f[2] = roundi(y(f[2], zone)); f[3] = r(f[3]); f[4] = r(f[4])
			"clear": f[1] = roundi(x(f[1], zone)); f[2] = roundi(y(f[2], zone)); f[3] = roundi(r(f[3])); f[4] = roundi(r(f[4]))
			"haunt": f[1] = roundi(x(f[1], zone)); f[2] = roundi(y(f[2], zone)); f[3] = maxf(22.0, float(f[3]) * K)
			"cache", "grotto", "shrine", "spring", "hold", "vein": f[1] = roundi(x(f[1], zone)); f[2] = roundi(y(f[2], zone))
			"rare": f[3] = roundi(x(f[3], zone)); f[4] = roundi(y(f[4], zone))
			"set", "sight", "one", "wet", "field", "post": f[2] = roundi(x(f[2], zone)); f[3] = roundi(y(f[3], zone))
			"wood", "grove", "scatter", "strew":
				var a := r(f[4]); var b := r(f[5]); f[6] = _n(f[6], f[4], a, f[5], b); f[2] = roundi(x(f[2], zone)); f[3] = roundi(y(f[3], zone)); f[4] = a; f[5] = b
			"ring":
				var a := r(f[4]); var b := r(f[5]); f[6] = maxi(3, roundi(float(f[6]) * (a + b) / maxf(1.0, float(f[4]) + float(f[5])))); f[2] = roundi(x(f[2], zone)); f[3] = roundi(y(f[3], zone)); f[4] = a; f[5] = b
			"row":
				var len0 := Vector2(float(f[4]) - float(f[2]), float(f[5]) - float(f[3])).length()
				f[2] = roundi(x(f[2], zone)); f[3] = roundi(y(f[3], zone)); f[4] = roundi(x(f[4], zone)); f[5] = roundi(y(f[5], zone))
				var len1 := Vector2(float(f[4]) - float(f[2]), float(f[5]) - float(f[3])).length()
				f[6] = maxi(2, roundi(float(f[6]) * len1 / maxf(1.0, len0)))
			_: push_warning("PlanScale: a feature of a kind it does not know: " + k)
		out.append(f)
	return out

static func zones(full: Dictionary) -> Dictionary:
	var out := {}
	for b in full:
		var z: Dictionary = (full[b] as Dictionary).duplicate(true)
		if z.has("station"): z["station"] = [roundi(x(z.station[0], true)), roundi(y(z.station[1], true))]
		for key in ["in", "out"]:
			if z.has(key): z[key] = pts(z[key], true)
		z["plan"] = feats(z.plan, true); out[b] = z
	return out
static func plans(full: Dictionary) -> Dictionary:
	var out := {}
	for b in full: out[b] = feats(full[b], false)
	return out
