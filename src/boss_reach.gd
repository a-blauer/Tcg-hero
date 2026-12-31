class_name BossReach
extends Node2D
## 1.18.0: what comes out of a boss's mouth or eye, where it passes in front of its body: the first stretch of a beam that is breathed or stared
## (a "beam" of BossFight with a "mouth"), and the Great Gulper's tongue ("tongue"). The rest lies on the ground under everyone (BossGround).
## It reads the boss's own list of what is on the ground (Creature.extra), which every game playing together has.
var who                                 # the boss
var had := false
func _ready() -> void: z_index = 1
func _process(_dt: float) -> void:
	var on := false
	if String(who.inst.get("art", "")) == "beasts/forest" and String(who.act) in ["spring", "drop", "splat"]: on = true
	for e in who.extra: if String(e.kind) in ["shade", "draw"]: on = true; break
	for e in who.extra: if (String(e.kind) == "beam" and e.has("mouth") and float(e.warm) <= 0.0) or String(e.kind) == "tongue": on = true; break
	if on or had: queue_redraw()
	had = on
func _draw() -> void:
	var ci := get_canvas_item(); var now := Time.get_ticks_msec() / 1000.0; var from := -global_position
	if String(who.inst.get("art", "")) == "beasts/forest" and String(who.act) in ["spring", "drop", "splat"]: thread(ci, now)
	for e in who.extra: if String(e.kind) in ["shade", "draw"]: FightsDeep.paint(ci, e, from, now)
	if who.away_t > 0.0: return
	for e in who.extra:
		if String(e.kind) == "beam" and e.has("mouth") and float(e.warm) <= 0.0:
			var d: Vector2 = e.dir
			if d.y < -absf(d.x) * 1.35: continue                         # away from you: its body hides it
			var way := BossGround.breath(e); var air := PackedVector2Array(); var w := float(e.w) + (1.0 if int(now * 20.0) % 2 == 0 else 0.0); var ramp: String = BossGround.LOOK.get(String(e.look), "magic_pink"); var side := absf(d.y) <= absf(d.x) * 1.35
			for i in mini(9, way.size()): air.append(way[i] + from)
			if not side: var m: Vector2 = way[0] + from + Vector2(0, float((e.mouth as Vector2).y)); air = PackedVector2Array(); for i in 6: air.append(m.lerp(way[0] + from, i / 5.0))
			for q in [[1.0, 1, 0.9], [0.72, 3, 1.0], [0.34, 5, 1.0]]: BossGround._stream(ci, air, w * (0.42 if side else 0.6) * float(q[0]), w * 1.1 * float(q[0]), BossGround.col(ramp, int(q[1]), float(q[2])), now, 0.25 if String(e.look) == "light" else 1.0)
			if String(e.look) == "light": FxDraw.disc(ci, air[0], w * 0.8, w * 0.8, BossGround.col(ramp, 4)); FxDraw.disc(ci, air[0], w * 0.45, w * 0.45, BossGround.col(ramp, 5))
		elif String(e.kind) == "tongue" and (e.dir as Vector2).y >= -absf((e.dir as Vector2).x) * 1.35: tongue(ci, e, from)
func thread(ci: RID, now: float) -> void:
	## The Broodmother goes up on a thread and comes down on one. It is let go of when she has landed, and drifts away.
	var gone: float = clampf(float(who.act_t) / 0.4, 0.0, 1.0) if String(who.act) == "splat" else 0.0
	if gone >= 1.0: return
	var top := Vector2((-24.0 * who.face if who.view in [0, 3, 4] else 0.0), who.spr.position.y - (who.drawn_h - 5.0 if who.body != null else 78.0)); var P := PackedVector2Array()
	for i in 12: var h := i / 11.0; P.append(top + Vector2(sin(now * 5.0 + h * 7.0) * (1.0 + gone * 9.0) * h, -h * 420.0 - gone * 40.0))
	RenderingServer.canvas_item_add_polyline(ci, P, PackedColorArray([Color(0.62, 0.70, 0.82, 0.5 * (1.0 - gone))]), 3.0); RenderingServer.canvas_item_add_polyline(ci, P, PackedColorArray([Color(0.93, 0.97, 1.0, 1.0 - gone)]), 1.0)
static func tongue(ci: RID, e: Dictionary, from: Vector2) -> void:
	## Out in a third of its time, and back in the rest: a line from the mouth to where its tip is, sagging a little, with a wet end.
	var k := clampf(float(e.t), 0.0, 1.0); var out := smoothstep(0.0, 1.0, k / 0.3) if k < 0.3 else 1.0 - smoothstep(0.0, 1.0, (k - 0.45) / 0.55); var d: Vector2 = e.dir; var a: Vector2 = e.pos + from; var ahead := absf(d.y) <= absf(d.x) * 1.35
	var m := a + Vector2((e.mouth as Vector2).x * signf(d.x) if ahead else 0.0, (e.mouth as Vector2).y * (1.0 if ahead else 0.8)); var tip := m.lerp(a + d * float(e.len) + Vector2(0, -7), out); var n := 9; var W := PackedVector2Array()
	for i in n: var h := i / float(n - 1); W.append(m.lerp(tip, h) + Vector2(0, sin(h * PI) * 7.0 * out))
	for q in [["ink", 0, 1.5], ["berry", 1, 0.5], ["berry", 2, -0.7], ["berry", 3, -2.4]]:
		var up := PackedVector2Array(); var dn := PackedVector2Array()
		for i in n:
			var s := (W[mini(n - 1, i + 1)] - W[maxi(0, i - 1)]).normalized().orthogonal(); var wd := maxf(0.4, lerpf(5.4, 3.4, i / float(n - 1)) + float(q[2])); up.append(W[i] + s * wd); dn.append(W[i] - s * wd)
		dn.reverse(); up.append_array(dn); FxDraw.poly(ci, up, FxDraw.c(String(q[0]), int(q[1])))
	for q in [[7.0, "ink", 0], [6.0, "berry", 1], [5.0, "berry", 2], [2.6, "berry", 3]]: FxDraw.disc(ci, tip + Vector2(0, -0.6 if float(q[0]) < 6.0 else 0.0), float(q[0]), float(q[0]) * 0.8, FxDraw.c(String(q[1]), int(q[2])))
	FxDraw.disc(ci, tip + Vector2(-1.6, -2.0), 1.4, 1.0, FxDraw.c("berry", 4))
