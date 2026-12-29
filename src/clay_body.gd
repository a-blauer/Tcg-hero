class_name ClayBody
extends RefCounted
## 1.28.0: a creature that is drawn from its model (Clay): which of its pictures it shows at every moment, and how its legs keep time with the ground.
##
## It is seen from eight sides (Creature.view, and face for left and right). Its walk goes by how far it has come, not by the clock: every step in the pictures
## carries it exactly as far as it moves, so its feet stay where they are put. What hops moves only while it is in the air (hop()); what flies takes off when it
## goes anywhere and comes down again when it stops, or to strike.
const RINGS := ["burst", "nova", "spin", "leafstorm"]      # shots all round it: it gathers itself for those in its own way (RingShot), as it does for a spell
var c: Creature
var id := ""
var z: Dictionary                     # its pictures at the size it is drawn
var k := 1.0                          # how many times its usual size that is
var step := [0.0, 0.0]
var way := ""
var leap := [0.16, 0.72]              # between these it is in the air, if it hops
var air := 0.0                        # how high it flies, for a bird that stands on the ground when it does not
var anim := "idle"; var view := 0; var pic := 0      # what it shows just now
var gone := 0.0                       # how far through its walk it is, in rounds
var pace := 0.0                       # how fast it is going
var wish := 0.0                       # and how fast it means to
var runs := false
var was := Vector2.INF
var up := 0.0
var own := 0.0                        # its own time, so that no two breathe together
var graze := 0.0

static func make(who: Creature, sc: float) -> ClayBody:
	var b := ClayBody.new(); b.c = who; b.id = who.look_id; var B := Clay.of(b.id); var bk := Clay.book(b.id, sc); b.z = bk[0]; b.k = sc; b.step = [float(B.step[0]) * sc, float(B.step[1]) * sc]; b.way = String(B.way); b.air = roundf(float(B.get("air", 0.0)) * sc); b.leap = B.get("hop", b.leap); b.own = randf() * 10.0
	var s := who.spr; s.texture = Clay.tex(b.z); s.centered = false; s.region_enabled = true; s.material = Clay.mat(clampi(int(who.inst.get("look", who.inst.v)), 0, Clay.rows(b.z) - 1)); s.scale = Vector2.ONE * float(bk[1]); who.base_scale = float(bk[1]); who.drawn_h = roundf(float(b.z.high) * float(bk[1])); who.cell = int(Clay.reach(b.z) * float(bk[1])); var sh := Creature.foot_shadow(b.wide()); who.shadow.texture = sh.texture; who.shadow.offset = sh.offset; sh.free()
	return b

func shows(a: String, i := 0, v := -1) -> void:
	## Shows one picture: which movement, which of its pictures, from which side.
	anim = a if (z.a as Dictionary).has(a) else ("walk" if a == "run" else "idle"); view = c.view if v < 0 else v; pic = i; var n := Clay.at(z, anim, view, i); var turned: bool = c.face < 0.0 and view in [0, 3, 4]; var s := c.spr
	s.region_rect = Clay.rect(z, n); s.flip_h = turned; s.offset = Clay.off(z, n, turned) + Vector2(0, lift())
func lift() -> float:
	## A bird on its way up or down: how far its picture is from where it was drawn.
	if air <= 0.0: return 0.0
	return roundf(air * (1.0 - up)) if anim == "walk" else -roundf(air * up)
func hop() -> float:
	## What its speed is multiplied by just now: a slime moves while it is in the air and lies still between.
	if way != "hop": return 1.0
	var u := fposmod(gone, 1.0); return 1.0 / (float(leap[1]) - float(leap[0])) if u > float(leap[0]) and u < float(leap[1]) else 0.0
func striding(dt: float, moving: bool) -> bool:
	## Its legs: how far through its walk what it moved has brought it. True while it is under way.
	var by := c.position.distance_to(was) if was != Vector2.INF else 0.0; was = c.position
	if by > 40.0: by = 0.0                                           # (it was put somewhere else)
	pace = lerpf(pace, by / maxf(dt, 0.001), minf(1.0, dt * 9.0)); own += dt
	if way == "hop":                                                 # it hops as often as it needs to; one it has begun it finishes
		var u := fposmod(gone, 1.0); var on := moving or (u > 0.1 and u < 0.97)
		if on: gone += dt * clampf((wish if moving else step[0]) / step[0], 1.0, 2.3)
		else: gone = 0.0
		return on
	if step[0] <= 0.0:                                               # wings, or nothing under it at all
		gone += dt * (2.5 if moving else 2.0); up = move_toward(up, 1.0 if moving else 0.0, dt * 4.0); return moving or (air > 0.0 and up > 0.05)
	if not moving: runs = false; return false
	runs = (z.a as Dictionary).has("run") and pace > step[0] * (1.7 if runs else 2.15)
	gone += minf(by / (step[1] if runs else step[0]), dt * 3.3) * (-1.0 if c.backs else 1.0); return true

func look(dt: float, moving: bool) -> void:
	c.strike_t = maxf(0.0, c.strike_t - dt); c.spent_t = maxf(0.0, c.spent_t - dt); var jolt := 0.0; var going := striding(dt, moving)
	var guards: bool = c.habit != null and c.habit.body; var braced := false
	if guards and c.state in [Creature.S_CHASE, Creature.S_IDLE, Creature.S_WANDER]:      # one that blocks with its own body turns with its guard
		c.view = c.way_to(c.habit.guard); braced = c.habit.holds()
		if absf(c.habit.guard.x) > 0.15: c.face = signf(c.habit.guard.x)
	if c.state == Creature.S_WINDUP:
		var q := clampf(c.wind / maxf(0.05, c.cue_at()), 0.0, 1.0); up = move_toward(up, 0.0, dt * 4.0)
		if c.atk_kind in Creature.CASTS or c.atk_kind in RINGS: shows("gather", clampi(int(q * 4.6), 0, 3) if q < 0.9 or int(own * 22.0) % 2 == 0 else 2)      # it pulls itself in tight, and shakes with it at the last
		else: shows("back", 0 if q < 0.16 else (1 if q < 0.36 else 2))      # it draws back, and then it holds still: whoever holds still is about to strike
	else:
		c.recoil = maxf(0.0, c.recoil - dt * 5.5); jolt = c.recoil_dir * (2.0 if c.recoil > 0.55 else (1.0 if c.recoil > 0.2 else 0.0))
		if (c.flash > 0.0 or c.recoil > 0.35) and not braced: shows("hurt")
		elif c.state == Creature.S_STUN: shows("tired", int(own * 6.0))
		elif c.strike_t > 0.0 or c.state == Creature.S_ATTACK:
			var e := 0.3 - c.strike_t
			if c.state == Creature.S_ATTACK and c.atk_kind == "charge": shows("run", int(floorf(gone * 8.0)) if step[0] > 0.0 else int(own * 20.0))
			elif c.atk_kind in Creature.CASTS or c.atk_kind in RINGS: shows("burst", 0 if e < 0.16 else 1)
			else: shows("hit", 0 if e < 0.05 else (1 if e < 0.17 else (2 if e < 0.24 else 3)))
		elif c.state == Creature.S_RECOVER and (c.spent_t > 0.0 or c.open_t > 0.35) and not c.is_boss: shows("tired", int(own * 6.0))      # bent over the end of its stroke, getting its breath: your moment
		elif going: shows("run" if runs else "walk", int(floorf(gone * 8.0)))
		elif _eats(dt): shows("eat", int(own * 4.5), 3 if c.view in [1, 3] else 0)
		else: shows("idle", int(own * 5.0))
	c.spr.offset.x += jolt
	if guards: _guard()

func _eats(dt: float) -> bool:
	## Left alone, it puts its head down now and then.
	if not (z.a as Dictionary).has("eat") or c.aggro or c.is_foe or c.is_boss or c.spar or c.state != Creature.S_IDLE: graze = -1.0; return false
	if graze < -0.5: graze = 0.0 if randf() < 0.45 else randf_range(1.2, 3.4) + 10.0      # how long it will: under 10 it waits, above it eats (less 10)
	if graze >= 10.0: graze -= dt; if graze < 10.0: graze = 0.0
	return graze >= 10.0
func _guard() -> void:
	## Its shell shut, or knocked open: two sheets of the same pictures.
	var want := id + "_open" if c.habit.broken > 0.0 else id
	if String(z.id) != want and Clay.has(want): z = Clay.book(want, k)[0]; c.spr.texture = Clay.tex(z); shows(anim, pic, view)

func acts(dt: float) -> void:
	## What a boss is acting out, over whatever it would show otherwise; and for anything, sinking into the ground, coming up again, and a leap.
	if c.act == "":
		if c.shade_k != 1.0: c.shade(1.0)
		return
	c.act_t += dt; var q := clampf(c.act_t / maxf(0.01, c.act_d), 0.0, 1.0); var s := c.spr; var A: Dictionary = (z.get("acts", {}) as Dictionary).get(c.act, {})
	if not A.is_empty():
		var i := act_pic(A)
		if i < 0: c.perform(""); return
		shows(c.act, i)
	elif not (c.act in Creature.LIFTS or c.act in ["aloft", "under", "out"]): c.perform(""); return      # it has no pictures for that: it goes on as it was
	if c.act in Creature.LIFTS: s.position.y = roundf(c.act_lift())
	elif c.act in ["under", "out"]:                                    # what is below the line of the ground is not drawn
		var n := roundf(c.drawn_h * (q if c.act == "under" else 1.0 - q)); s.region_rect.size.y = maxf(0.0, s.region_rect.size.y - n); s.offset.y += n
		if c.act == "out" and q >= 1.0: c.perform("")
	c.shade(0.7 if c.act == "aloft" else (clampf(1.0 + s.position.y / 400.0, 0.7, 1.0) if c.act in Creature.LIFTS else 1.0)); c.shadow.visible = (c.seen() and c.act != "under") or c.act == "aloft"      # (gone up out of sight, only its shadow is left, hunting over the ground)
func wide() -> float: return maxf(c.radius, float(z.wide) * float(c.base_scale) * 0.17)      # how wide the shadow under it is (Creature.foot_shadow)
func act_pic(A: Dictionary) -> int:
	## Which picture of an act it is at: it goes round (loop: how many seconds a round takes), has a time of its own (d), or is spread over as long as it was given.
	var n := int(A.n)
	if A.has("loop"): return int(c.act_t / float(A.loop) * n) % n if c.act_d <= 0.0 or c.act_t < c.act_d else -1
	var k := c.act_t / float(A.d) if A.has("d") else (1.0 if c.act_d <= 0.0 else c.act_t / c.act_d)
	return int(k * n) if k < 1.0 else (n - 1 if A.has("hold") else -1)
func mouth() -> Vector2:
	## Where its mouth is in the picture it shows now: how far ahead of where it stands, and how high (less than nothing is up).
	var m: Array = z.get("m", []); var n := Clay.at(z, anim, view, pic)
	return Vector2(absf(float(m[n * 2])), float(m[n * 2 + 1]) + c.spr.position.y) if m.size() > n * 2 + 1 else Vector2(c.radius, -c.drawn_h * 0.6)

func falls(over: Callable) -> void:
	## It goes down, lies there a moment, and is gone.
	c.spr.position.y = 0.0; c.spr.modulate = Color.WHITE; up = 0.0; if c.view in [1, 3]: c.view = 3 if randf() < 0.5 else 0
	elif c.view in [2, 4]: c.view = 4
	var n := Clay.count(z, "fall"); var big: bool = c.is_boss; shows("fall", 0); var tw := c.create_tween(); tw.tween_method(func(s: float): shows("fall", mini(n - 1, int(s))), 0.0, n - 0.01, 0.62 if big else 0.3); tw.tween_interval(0.9 if big else 0.32); tw.tween_property(c.spr, "modulate:a", 0.0, 0.35); tw.parallel().tween_property(c.shadow, "modulate:a", 0.0, 0.35); tw.tween_callback(over)

func bars() -> PackedInt32Array:
	var a := anim; if a == "fall": a = "idle"
	return Clay.bars(String(z.id), a, view)
