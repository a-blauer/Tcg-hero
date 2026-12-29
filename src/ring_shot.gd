class_name RingShot
extends Node2D
## 1.28.0: shots that go out all round, and waves with gaps in them. You could not tell that this was the blow that was coming, and right next to whoever did it
## there was no getting out of its way. Now nothing else looks like it, and there is time:
##   1. Whoever is going to do it pulls itself in tight (ClayBody: "gather"). Its shots come up round it one after another and hang there in a ring, each with a
##      short trail of dots on the side it will go. For a wave it is the wave itself, low and trembling, with its gaps open.
##   2. They hang there long enough to step out of their way. In the last moment (Creature.CUE) they draw in a little and flash, and then all go at once.
##   3. They start from that ring and not from its body: right up against it, inside the ring, you are safe.
## Both are entries in Creature.extra, so every game playing together shows them:
##   {"kind": "orbs", "pos", "r": how far out they hang, "n", "a": where the first one is, "gaps": [[angle, half its width], ...], "look": ShotLook, "way": which way they
##    will go round once they go (a spiral), "t": how much of its time has passed (0 to 1), "dur": seconds, "stay": they go on hanging there and the shots come out of them}
##   {"kind": "brim", the same, "look": the wave's (BossGround.LOOK)}: drawn on the ground (BossGround).
const KINDS := ["burst", "spin", "nova", "leafstorm"]                 # the moves of ordinary creatures that are this
const OUT := 32.0                     # how far from its body the ring hangs: there is room for a hero inside it
const HANG := {"burst": 1.45, "spin": 1.45, "nova": 1.7, "leafstorm": 1.7}      # and how long
var who: Creature
var had := false

static func ring_of(c) -> float: return float(c.radius) + OUT
static func raise(c, n: int, dur: float, o := {}) -> Dictionary:
	## The shots come up round it and hang there. o: anything of the entry that is to be otherwise.
	drop(c); var e := {"kind": "orbs", "pos": c.position, "r": ring_of(c), "n": n, "a": randf() * TAU, "gaps": [], "look": c.shot_look(c.atk_kind), "way": 0.0, "t": 0.0, "dur": dur}; e.merge(o, true); c.extra.append(e); show_on(c); return e
static func show_on(c) -> void:
	if c.has_node("ring_shot"): return
	var v := RingShot.new(); v.name = "ring_shot"; v.who = c; v.z_index = 2; c.add_child(v)
static func of(c, kind := "orbs") -> Dictionary:
	for e in c.extra: if String(e.kind) == kind: return e
	return {}
static func drop(c, kind := "orbs") -> void: c.extra = c.extra.filter(func(e): return String(e.kind) != kind)
static func open_at(e: Dictionary, a: float) -> bool:
	## Whether there is a gap that way.
	for g in e.gaps: if absf(angle_difference(a, float(g[0]))) < float(g[1]): return true
	return false
static func places(e: Dictionary) -> Array:
	## Which way each shot will go.
	var out := []
	for i in int(e.n): var a := float(e.a) + i * TAU / float(e.n); if not open_at(e, a): out.append(a)
	return out
static func loose(c, speed: float, mult: float, each := Callable()) -> void:
	## They go, from where they hang. each(i): how fast the i-th goes, if not all alike.
	var e := of(c)
	if e.is_empty(): e = raise(c, 8, 0.1)
	var L := places(e)
	for i in L.size(): var d := Vector2.from_angle(float(L[i])); c._shoot(d, float(each.call(i)) if each.is_valid() else speed, mult, "", c.position + d * float(e.r), i % 4 == 0)
	drop(c)
static func tick(c, dt: float) -> void:
	## The game that runs it: they come nearer their time; and if it is stopped before that, they fall away.
	for e in c.extra.duplicate():
		if not String(e.kind) in ["orbs", "brim"]: continue
		e.t = clampf(c.wind / maxf(0.05, c.wind_total), 0.0, 1.0) if c.fight == null and c.state == Creature.S_WINDUP else minf(1.0, float(e.t) + dt / maxf(0.05, float(e.dur)))
		if String(e.kind) == "orbs" and not e.has("still"): e.pos = c.position
		if c.fight == null and c.state != Creature.S_WINDUP and c.state != Creature.S_ATTACK: c.extra.erase(e); continue
		e["late"] = float(e.get("late", 0.0)) + dt if float(e.t) >= 1.0 else 0.0      # nobody let them go (it was stopped)
		if float(e.late) > (4.0 if e.has("stay") else 0.4): c.extra.erase(e)

var heard := 0
func _process(_dt: float) -> void:
	var on := false
	if is_instance_valid(who):
		for e in who.extra:
			if String(e.kind) != "orbs": continue
			on = true; var n := up(e)                                    # each is heard as it comes up, a little higher than the one before: nothing else sounds like it
			if n > heard and who.seen(): var was := Sfx.src; Sfx.src = who.global_position; Sfx.play("plop", 0.5, 0.0, 0.75 + 0.75 * float(n) / float(maxi(1, int(e.n)))); Sfx.src = was
			heard = n
	if not on: heard = 0
	if on or had: queue_redraw()
	had = on
const COME := 0.42                    # they are all up in this much of the time
static func rise(e: Dictionary, i: int, n: int) -> float: return clampf((float(e.t) - COME * i / float(maxi(1, n - 1)) * 0.8) / (COME * 0.2), 0.0, 1.0)
static func up(e: Dictionary) -> int:
	var L := places(e); var n := 0
	for i in L.size(): if rise(e, i, L.size()) > 0.5: n += 1
	return n
func _draw() -> void:
	if not is_instance_valid(who) or who.away_t > 0.0 or who.state == Creature.S_DEAD: return
	for e in who.extra: if String(e.kind) == "orbs": _orbs(e)
func _orbs(e: Dictionary) -> void:
	var ci := get_canvas_item(); FxDraw.snap_origin(ci, self); var now := Time.get_ticks_msec() / 1000.0; var t := clampf(float(e.t), 0.0, 1.0); var left := (1.0 - t) * float(e.dur); var flash := left <= Creature.CUE and not (e.has("stay") and t >= 1.0); var L := places(e); var n := L.size()
	var from: Vector2 = (e.pos as Vector2) - who.global_position if e.has("still") else Vector2.ZERO; var high := Vector2(0, -Projectile.LIFT); var way := float(e.get("way", 0.0))
	for i in n:
		var k := rise(e, i, n)
		if k <= 0.0: continue
		var a := float(L[i]); var d := Vector2.from_angle(a); var r := float(e.r) * (0.62 + 0.38 * k) - (3.0 * (1.0 - clampf(left / Creature.CUE, 0.0, 1.0)) if flash else 0.0); var at := (from + d * r + high + Vector2(0, roundf(sin(now * 5.0 + i * 1.7) * 1.2))).round()
		FxDraw.disc(ci, (from + d * r).round(), 4.0, 2.0, FxDraw.c("shadow", 0, 0.4))      # what it throws on the ground
		if k < 1.0: FxDraw.disc(ci, at, 1.0 + 3.0 * k, 1.0 + 3.0 * k, FxDraw.c("foam", 4)); continue
		var steps := 4                                               # the way it will go, dot by dot, running outward
		for s in steps: var far := 9.0 + s * 6.0 + fmod(now * 14.0, 6.0); var q := at + Vector2.from_angle(a + way * far * 0.03) * far; FxDraw.px(ci, q.round(), FxDraw.c("magic_red" if flash else "foam", 3 if flash else 4, 0.95 - 0.2 * s), 2 if s < 2 else 1)
		if ShotLook.LOOKS.has(String(e.look)):
			var tx: ImageTexture = ShotLook.body(String(e.look), a, int(now * 10.0) + i, i % 3); var sz := tx.get_size()
			if flash: var g := 6.0 + roundf(1.0 + sin(now * 40.0)); FxDraw.disc(ci, at, g, g, FxDraw.c("magic_red", 4, 0.9)); FxDraw.disc(ci, at, g - 1.0, g - 1.0, FxDraw.c("foam", 5))
			draw_texture(tx, (at - sz * 0.5).round())
		else: FxDraw.disc(ci, at, 4.0, 4.0, FxDraw.c("foam", 4))
