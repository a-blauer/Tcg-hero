class_name BossBot
## 1.7.0: a player of sorts for the tests: it walks out of whatever is marked on the ground, dashes when it must, and strikes when the boss is in reach
## and nothing is coming. It says how a fight went: how long, how often it was hit and by what, which moves it saw, how long the boss stood open.
var w; var p; var c; var t := 0.0; var hits := 0; var hurt_total := 0.0; var moves := {}; var open_s := 0.0; var daze_s := 0.0; var swing := 0.0; var dash_cd := 0.0; var walk := Vector2.ZERO; var phases := {}; var skill := 1.0
var was_hp := 0.0; var fr := 0; var way := Vector2.ZERO; var by := {}

func danger(at: Vector2, ahead: float) -> float:
	## How bad it is to stand here a moment from now.
	var out := 0.0; var f: BossFight = c.fight
	for e in c.extra:
		var wt := float(e.get("wait", 0.0)); var left := wt + (1.0 - float(e.get("t", 0.0))) * float(e.get("dur", 1.0)); var o: Vector2 = at - e.pos; var near := 3.0 if left < 0.9 else 1.0
		if float(e.get("mult", 1.0)) <= 0.0 and not String(e.kind) in ["pool"]: near *= 0.6 if e.has("aim") or e.get("dry", false) else 0.2
		match String(e.kind):
			"circle":
				if o.length() < float(e.r) + 7.0 and o.length() > float(e.get("r0", 0.0)) - 6.0: out += near * (1.2 - 0.6 * o.length() / (float(e.r) + 7.0) if not e.has("r0") else 1.0)
			"line":
				var a := o.dot(e.dir); if a > -10.0 and a < float(e.len) + 8.0 and absf(o.dot((e.dir as Vector2).orthogonal())) < float(e.w) + 10.0: out += near
			"cone": if o.length() < float(e.r) + 10.0 and absf((e.dir as Vector2).angle_to(o)) < float(e.half) + 0.2: out += near
			"safe": 
				var m := 1e9
				for s in e.spots: m = minf(m, at.distance_to(s))
				if m > float(e.r) - 4.0: out += 2.0 + m / 60.0
			"pool": if o.length() < float(e.r) + 5.0: out += 1.4
			"orbs":                                                      # 1.28.0: a ring of shots that has not gone yet: stand between two of them, or inside it
				for g in RingShot.places(e):
					var v := Vector2.from_angle(float(g)); if o.dot(v) > float(e.r) - 8.0 and absf(o.dot(v.orthogonal())) < 11.0: out += near
			"brim":                                                      # and a wave that has not gone yet: inside it, or before one of its ways through
				if o.length() > float(e.r) - 6.0 and not e.gaps.any(func(g): return absf(angle_difference(o.angle(), float(g[0]))) < float(g[1]) - 0.1): out += near * 0.7
			"surge":
				var r1 := float(e.r) + float(e.v) * ahead
				if absf(o.length() - r1) < 14.0 or (o.length() > float(e.r) and o.length() < r1):
					var ok := false
					for g in e.gaps: if absf(angle_difference(o.angle(), float(g[0]))) < float(g[1]) - 0.08: ok = true
					if not ok: out += 1.6
			"beam":
				var d2: Vector2 = (e.dir as Vector2).rotated(float(e.spin) * ahead); var a2 := o.dot(d2); if a2 > 0.0 and a2 < float(e.len) and absf(o.dot(d2.orthogonal())) < float(e.w) + 12.0: out += 2.5
	for q in w.ents.get_children():
		if q is Projectile and not q.friendly and q.dying < 0.0:
			var rel: Vector2 = at - q.position; var vv: Vector2 = q.vel; var s := clampf(rel.dot(vv) / vv.length_squared(), 0.0, 0.6); if (rel - vv * s).length() < 11.0: out += 1.3
	if c.away_t <= 0.0 and at.distance_to(c.position) < c.radius + 12.0: out += 0.8
	if not f.mover.is_empty() and String(f.mover.kind) == "run":
		var o3: Vector2 = at - c.position; if o3.dot(f.mover.dir) > 0.0 and absf(o3.dot((f.mover.dir as Vector2).orthogonal())) < c.radius + 14.0: out += 3.0
	if not f.inside(at, 0.94): out += 1.0
	return out

func tick(dt: float) -> void:
	t += dt; swing -= dt; dash_cd -= dt; var f: BossFight = c.fight; phases[f.phase] = snappedf(t, 0.1) if not phases.has(f.phase) else phases[f.phase]
	if f.last != "" and f.busy: moves[f.last] = int(moves.get(f.last, 0)) + (1 if not has_meta("m") or int(get_meta("m")) != f.step_n else 0); set_meta("m", f.step_n)
	if c.state == c.S_STUN: daze_s += dt
	elif c.open_t > 0.0: open_s += dt
	if p.hp < was_hp - 0.5: hits += 1; hurt_total += was_hp - p.hp; by[f.last] = int(by.get(f.last, 0)) + 1
	p.hp = G.max_hp(); was_hp = p.hp; p.mana = G.max_mana()
	var mark = c
	for g in f.guests: if is_instance_valid(g) and g.state != g.S_DEAD and (c.away_t > 0.0 or g.inst.has("ward") or g.position.distance_to(p.position) < 40.0): mark = g; break
	var gap: float = p.position.distance_to(mark.position); var want: Vector2 = mark.position - p.position; var reach: float = 24.0 + mark.radius; var best := Vector2.ZERO; var bs := 1e9
	fr += 1
	for i in (17 if fr % 5 == 0 else 0):
		var d := Vector2.ZERO if i == 16 else Vector2.RIGHT.rotated(i * TAU / 16.0); var sc := 0.0
		for a in [0.12, 0.35, 0.7]: var q: Vector2 = p.position + d * 92.0 * a; sc += danger(q, a) * (1.4 if a < 0.2 else 1.0) + (0.5 if not w.free_at(q, 4.0) else 0.0)
		if gap > reach - 4.0: sc -= 0.35 * d.dot(want.normalized())
		elif gap < reach - 14.0: sc += 0.2 * d.dot(want.normalized())
		if sc < bs: bs = sc; best = d
	if fr % 5 == 0: way = best
	best = way; walk = walk.lerp(best, 0.35) if randf() < skill else walk; p.position = w.slide(p.position, walk * 92.0 * (0.7 if p.chill_t > 0.0 else 1.0) * dt * (0.0 if p.snare_t > 0.0 else 1.0), 4.0); p.vel = walk * 92.0
	if danger(p.position, 0.1) > 1.4 and dash_cd <= 0.0 and p.snare_t <= 0.0:
		dash_cd = 1.0; var dd := best if best.length() > 0.1 else Vector2.RIGHT; p.position = w.slide(p.position, dd * 50.0, 4.0); p.iframes = maxf(p.iframes, 0.22)
	if swing <= 0.0 and gap < reach + 4.0 and danger(p.position, 0.2) < 1.0 and (mark == c and c.away_t <= 0.0 or mark != c): swing = 0.42; if mark != c: things_hit[String(mark.inst.get("prop", mark.inst.sp))] = int(things_hit.get(String(mark.inst.get("prop", mark.inst.sp)), 0)) + 1
	if swing == 0.42: mark.take_hit(G.weapon_damage(), want.normalized() * 60.0, false, "")

var things_hit := {}
func words() -> String: return "broke at %s; " % str(things_hit) + "hero lv %d dmg %.0f hp %.0f def %.0f: " % [int(G.state.player.level), G.weapon_damage(), G.max_hp(), G.bonus.def] + "%.0fs, hit %d times for %d%% of its health in all, open %.0fs, dazed %.0fs, phases at %s, moves %s, hit by %s" % [t, hits, int(100.0 * hurt_total / G.max_hp()), open_s, daze_s, str(phases), str(moves), str(by)]
