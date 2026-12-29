class_name BossFight
extends RefCounted
## 1.7.0: a boss's fight, written by hand. Each boss is a small script of its own (fights_*.gd) built from the pieces here: it picks one move at a
## time, in an order you can learn, warns you with its body and on the ground, and leaves an opening when it is done. Its arena is part of the
## fight: things to hide behind, ground that burns or freezes, a ring that closes when the fight begins and opens when it ends.
##
## A move is a list of steps on the fight's own clock:   at(0.8, func(): ...)   then   end(2.0, 1.4): at 2.0 seconds the move is over and it
## stands open for 1.4. Nothing in a move may take longer to warn of than to walk out of, and no two moves of one boss ask the same thing of you.
## Everything that can hurt you lies in the creature's "extra" list, so the warnings (Telegraphs) draw it and other players' games see it too.

var c: Creature                  # the creature
var w: World                     # the world
var D: Dictionary                # its page in BossBook
var home := Vector2.ZERO         # the middle of its ground
var rx := 200.0                  # half the width of the ring
var ry := 136.0                  # and half its height
var on := false                  # the fight has begun
var clock := 0.0
var queue: Array = []            # what is still to come of this move: [when, what]
var busy := false
var intro := 0.0
var phase := 1
var cuts: Array = [0.5]          # the shares of its health at which it is roused
var step_n := 0                  # moves made, for the order it goes through them
var rest_t := 0.0                # until its next move
var mover := {}
var posts: Array = []            # what stands in the arena: {pos, r, hp, node, prop}
var guests: Array = []           # what it has called
var ring_fx: Array = []
var ring_lt: Array = []                          # the light the ring gives off: seen at night and underground
const GLOWS := {"fire": Color(1.0, 0.62, 0.3), "frost": Color(0.6, 0.85, 1.0), "crystal": Color(0.95, 0.6, 1.0), "nature": Color(0.62, 1.0, 0.55), "water": Color(0.5, 0.8, 1.0), "shadow": Color(0.72, 0.5, 1.0), "earth": Color(1.0, 0.85, 0.6), "storm": Color(1.0, 0.95, 0.55)}
var over := false
var last := ""                   # the move it is on (for the tests, and the debug line)
var tempo := 1.0                 # how fast it goes about things: a roused boss is a little quicker
var turn_rate := 0.0             # while it winds up: how fast it can still turn to face you (0: it turns freely)
var still := false               # it does not walk about between moves
var stand := 46.0                # how near it likes to be between moves
var strikes_as := ""            # 1.13.2: what its blows on the ground look like, when that is not its element ("slime")
var ground_el := ""              # the element of its arena's ring

static func make(who, world, page: Dictionary, at: Vector2) -> BossFight:
	var f: BossFight = Fights.of(String(page.id)); f.c = who; f.w = world; f.D = page; f.home = at
	f.rx = float(page.get("rx", 200.0)); f.ry = float(page.get("ry", 136.0)); f.cuts = page.get("cuts", [0.5]); f.ground_el = String(page.get("el", who.sp.element)); return f

# ------------------------------------------------------------------ for each boss to write
func setup() -> void: pass       # what stands in its arena when the fight begins
func next() -> void: rest_t = 1.0
func roused(_ph: int) -> void: pass
func tock(_dt: float) -> void: pass      # every tick of the fight, for what goes on the whole time
func ended() -> void: pass

# ------------------------------------------------------------------ the clock
func at(t: float, f: Callable) -> void: queue.append([clock + t / tempo, f])
func end(t: float, open := 0.0) -> void:
	at(t, func():
		busy = false; mover = {}; c.spr.position.y = 0.0; rest_t = 0.35 / tempo
		if open > 0.0: opening(open)
		elif c.state != c.S_STUN: c.state = c.S_CHASE)
func start(nm: String) -> void: last = nm; pose = nm; busy = true; step_n += 1; turn_rate = 0.0; c.atk_kind = "script"
func drop_move() -> void:
	if String(mover.get("kind", "")) in ["soar", "dive"]: hide(false)
	if c.act != "": c.perform("")
	RingShot.drop(c); RingShot.drop(c, "brim")
	queue.clear(); mover = {}; busy = false; c.spr.position.y = 0.0; c.tele = {}
func opening(t: float) -> void:
	## It is spent: it stands where it is, and takes more from every blow.
	c.state = c.S_RECOVER; c.t = t; c.open_t = t; rest_t = t; if not c.own_act("spent").is_empty(): c.perform("spent", t)
func daze(t: float) -> void:
	## Knocked silly: by running into something, or by what you broke. The best opening there is.
	drop_move(); clear_marks(); c.winded = t; c.state = c.S_STUN; c.t = t; rest_t = t + 0.2; if not c.own_act("daze").is_empty(): c.perform("daze", t)
	w.fx("ring", 5, c.position + Vector2(0, -c.radius), 0, Color("ffe08a"), 20.0, 1.6); w.shake = maxf(w.shake, 4.0); Sfx.play("thud", 0.9)
func clear_marks() -> void: c.extra = c.extra.filter(func(e): return String(e.kind) in ["pool", "post", "ringline"])

func tick(dt: float) -> void:
	var p = you(); var to: Vector2 = p.position - c.position
	if not on:
		c.state = c.S_IDLE; c.face = signf(to.x) if to.length() < 260.0 and absf(to.x) > 2.0 else c.face; c._look(dt, false)
		if not p.dead and (c.aggro or to.length() < float(D.get("near", 118.0))) and inside(p.position, 0.96): _begin()
		return
	clock += dt; c.aggro = true
	if intro > 0.0:
		intro -= dt; c.hp = c.max_hp; c.face = signf(to.x) if absf(to.x) > 2.0 else c.face; c.state = c.S_RECOVER; c._look(dt, false); _bounds()
		if intro <= 0.0: rest_t = 0.4
		return
	if w.players_here().all(func(q): return q.dead or not inside(q.position, 1.5)): _reset(); return
	for i in range(cuts.size() - 1, -1, -1):
		if phase == i + 1 and c.hp <= c.max_hp * float(cuts[i]) + 0.5: _rouse(i + 2); break
	for q in queue.duplicate():
		if clock >= float(q[0]) and queue.has(q): queue.erase(q); (q[1] as Callable).call()
		if over: return
	rest_t -= dt; var moving := false
	if not mover.is_empty(): _move(dt); moving = true
	elif c.state == c.S_STUN:
		if c.t <= 0.0: c.state = c.S_CHASE
	elif c.state == c.S_RECOVER:
		if c.t <= 0.0: c.state = c.S_CHASE
	elif c.state == c.S_WINDUP:
		c.wind = minf(c.wind + dt, c.wind_total)
		if turn_rate <= 0.0 and c.wind < c.wind_total * 0.55: face_you()
		elif turn_rate > 0.0: c.dir = c.dir.rotated(clampf(wrapf(to.angle() - c.dir.angle(), -PI, PI), -turn_rate * dt, turn_rate * dt)); c.face = signf(c.dir.x) if absf(c.dir.x) > 0.1 else c.face; c.view = c.way_to(c.dir)
	elif c.state == c.S_CHASE and not busy and not still: moving = _walk(dt, to)
	elif not busy: face_you()
	if not busy and rest_t <= 0.0 and c.state != c.S_STUN and c.state != c.S_RECOVER: guests = guests.filter(func(g): return is_instance_valid(g) and g.state != g.S_DEAD); next()
	tock(dt); _ground(dt); _roll_tick(dt); _bounds()
	c.kv = Vector2.ZERO; _acting(); c._look(dt, moving)

func _begin() -> void:
	on = true; intro = 1.9; clock = 0.0; c.phase = 1; setup(); _close()
	pose = ""; show("s", 1.5); FoeVoice.cry(c, 1.0, 0.02); Sfx.play("boom", 0.7); w.shake = maxf(w.shake, 5.0)
	w.hud.boss_card(String(D.name), String(D.title)); w.look_at_boss(c, 1.6)
	FxSheet.blast(w, c.position, 58.0, String(c.sp.element))
	for k in 3: w.fx("ring", 5, c.position + Vector2(0, -c.radius), 0, Color("ffe6b0"), 16.0 - k * 3.0, 1.8 + k * 0.9)
func _rouse(ph: int) -> void:
	## A share of its health is gone: it breaks off what it was doing, roars, throws everyone back, and the fight changes.
	phase = ph; c.phase = mini(ph, 3); drop_move(); clear_marks(); tempo = 1.0 + 0.12 * (ph - 1); c.winded = 0.0; c.open_t = 0.0; start("rouse")
	c.state = c.S_WINDUP; c.wind = 0.0; c.wind_total = 0.9; show("w", 0.9); FoeVoice.cry(c, 1.0, 0.02); w.shake = maxf(w.shake, 5.0)
	at(0.0, func(): mark(c.position, 60.0 + c.radius, 0.95, 0.8, {"col": "", "push": 260.0}))
	at(1.0, func():
		strike(0.4); Sfx.play("boom", 0.9)
		for k in 3: w.fx("ring", 5, c.position + Vector2(0, -c.radius), 0, Color("ff9a4a"), 16.0 - k * 3.0, 1.8 + k * 0.9))
	end(1.5); roused(ph)
func _reset() -> void:
	## Everyone is down, or gone: it goes back to where it was, whole again, and waits.
	drop_move(); c.extra.clear(); _open(); on = false; phase = 1; c.phase = 1; tempo = 1.0; step_n = 0; c.hp = c.max_hp; c.aggro = false; c.position = home; c.winded = 0.0; c.open_t = 0.0; c.state = c.S_IDLE; ended()
	for g in guests:
		if is_instance_valid(g): g.queue_free(); w.creatures.erase(g)
	guests.clear()
func finish() -> void:
	## Beaten.
	over = true; queue.clear(); _open(); ended(); if c.act != "": c.perform("")
	for g in guests:
		if is_instance_valid(g) and g.state != g.S_DEAD: g.kit_owner = c; g._die_now()
	guests.clear(); w.hitstop(0.18, 6.0, true); FxSheet.blast(w, c.position, 58.0, String(c.sp.element))

# ------------------------------------------------------------------ the ring
func inside(p: Vector2, k := 1.0) -> bool: var q := (p - home) / Vector2(rx, ry); return q.length() < k
func rim(a: float, k := 1.0) -> Vector2: return home + Vector2(cos(a) * rx, sin(a) * ry) * k
func inner(p: Vector2, k := 0.9) -> Vector2: var q := (p - home) / Vector2(rx, ry); return p if q.length() < k else home + q.normalized() * k * Vector2(rx, ry)
const RINGS := {"fire": ["flame", "fire"], "frost": ["spike", "ice"], "crystal": ["spike", "crystal_pink"], "nature": ["vine", "leaf"], "water": ["spike", "crystal_blue"], "shadow": ["spike", "magic_violet"], "earth": ["spike", "sand"], "storm": ["spike", "magic_gold"]}
func _close() -> void:
	## The ring shuts: thorns, flames, ice or stone stand up all round, and nobody leaves until it is settled.
	c.extra.append({"kind": "ringline", "pos": home, "rx": rx, "ry": ry, "el": ground_el, "t": 0.0, "dur": 1e9}); raise_ring()
func raise_ring() -> void:
	Net.hushed += 1; _raise_ring(); Net.hushed -= 1                    # (each game raises its own)
func _raise_ring() -> void:
	var how: Array = RINGS.get(ground_el, ["spike", "sand"]); var n := int(TAU * sqrt((rx * rx + ry * ry) * 0.5) / (21.0 if how[0] == "vine" else 15.0))
	for i in n:
		var a := i * TAU / n; var q := rim(a) + Vector2(randf_range(-2, 2), randf_range(-2, 2))
		var nm := "flame" if how[0] == "flame" else ("vine_%d" % (i % 5) if how[0] == "vine" else "spike_%d" % (i % 4))
		var I := FxSheet.info(nm); var fr := int(I[3]); var la := 6 if how[0] == "vine" else (2 if how[0] == "flame" else mini(5, fr - 3)); var lb := 12 if how[0] == "vine" else (fr - 3 if how[0] == "flame" else la)
		ring_fx.append(FxSheet.play(w.floor_fx if sin(a) < 0.0 else w.fx_root, nm, q, String(how[1]), {"wait": 0.25 + 0.7 * absf(wrapf(a - PI / 2.0, -PI, PI)) / PI, "loop_a": la, "loop_b": maxi(la, mini(lb, fr - 2)), "hold": 9999.0, "back": how[0] == "vine", "flip": i % 2 == 0, "fps": 14.0}))
	for i in 10: var l = w._light(rim(i * TAU / 10.0), 2.5, (GLOWS.get(ground_el, Color.WHITE) as Color).lerp(Color.WHITE, 0.25)); l.energy = 0.5; ring_lt.append(l)
	var mid = w._light(home, 4.6, (GLOWS.get(ground_el, Color.WHITE) as Color).lerp(Color.WHITE, 0.5)); mid.energy = 0.45; ring_lt.append(mid)
func _open() -> void:
	for l in ring_lt: if is_instance_valid(l): l.queue_free()
	ring_lt.clear()
	for s in ring_fx:
		if is_instance_valid(s): s.t = maxf(s.t, 0.0) ; s.hold = 0.0; s.queue_free()
	ring_fx.clear()
	for q in posts:
		if is_instance_valid(q.node): q.node.queue_free()
	for o in rollers.duplicate(): stop_roller(o, false)
	posts.clear(); c.extra = c.extra.filter(func(e): return not (String(e.kind) in ["ringline", "post"]))
func _bounds() -> void:
	for p in w.players_here():
		if p.dead: continue
		if not inside(p.position, 0.965) and inside(p.position, 1.25): p.position = inner(p.position, 0.96)
		for q in posts:
			var off: Vector2 = p.position - q.pos; off.y *= 1.35; var need: float = float(q.r) + 5.0
			if off.length() < need: off = (off.normalized() if off.length() > 0.1 else Vector2.DOWN) * need; off.y /= 1.35; p.position = q.pos + off
	if c.radius < 200.0 and not c.fly: c.position = inner(c.position, 0.93)

# ------------------------------------------------------------------ who it is after
func you():
	return c.whom() if c.is_boss else w.prey_of(c.position, true)      # 1.21.0: one hero at a time (Creature._after)
func yp(lead := 0.0) -> Vector2:
	## Where you are, or where you will be in so many seconds if you keep running.
	var p = you(); return inner(p.position + (p.vel if "vel" in p else Vector2.ZERO) * lead, 0.94)
func toward(lead := 0.0) -> Vector2: var d: Vector2 = yp(lead) - c.position; return d.normalized() if d.length() > 1.0 else Vector2.RIGHT
func dist() -> float: return c.position.distance_to(you().position)
func face_you() -> void: c.dir = toward(); c.face = signf(c.dir.x) if absf(c.dir.x) > 0.1 else c.face; c.view = c.way_to(c.dir)
func hurt(p, mult: float, from: Vector2, status := {}, shove := 0.0) -> bool:
	Net.shape = {"kind": "near", "pos": c.position, "r": c.radius + 28.0} if not mover.is_empty() else {}
	var missed: bool = p.take_hit(c.atk * mult, from, c, status); Net.shape = {}
	if shove > 0.0 and not missed and "knock" in p: p.knock = (p.position - from).normalized() * shove
	return missed

# ------------------------------------------------------------------ what its body does
var pose := ""                   # 1.18.0: which move's acts it is doing: the move's own name, unless a move changes it halfway (start)
func show(part: String, secs := 0.0) -> void:
	## It acts out this part of its move, if it has pictures for it (Creature.acts).
	var nm := c.act_for(pose, part)
	if nm == "": return
	if nm == c.act and c.own_act(nm).has("loop"): c.act_d = maxf(c.act_d, c.act_t + secs); return      # it is going round already, and goes on
	c.perform(nm, secs)
func jab(t := 0.2) -> void: c.strike_t = t; show("h", maxf(t, 0.26))      # one of several quick ones, while it stands there
func keep(t: float) -> void: c.state = c.S_ATTACK; c.strike_t = t; show("l", t / tempo)      # it goes on doing it
func _acting() -> void:
	## Between one act and the next: drawn back, it stays drawn back until it strikes; and nothing goes on once it has stopped.
	if c.acts.is_empty() or (c.acts.moves as Dictionary).is_empty(): return
	if c.act == "" and c.state == c.S_WINDUP: show("w")
	elif c.act != "" and c.state == c.S_CHASE and mover.is_empty(): c.perform("")
	elif c.act != "" and c.act == c.act_for(pose, "r") and mover.is_empty(): c.perform("")
func wind(t: float, turn := 0.0) -> void:
	## It draws back. Its body says a blow is coming, before anything on the ground does.
	face_you(); c.state = c.S_WINDUP; c.wind = 0.0; c.wind_total = t / tempo; turn_rate = turn; c.view = c.way_to(c.dir); FoeVoice.winds(c); show("w", t / tempo)
func strike(t := 0.3) -> void: c.state = c.S_ATTACK; c.strike_t = t; show("h", maxf(t, 0.28)); at(t * 0.8, func(): if c.state == c.S_ATTACK and mover.is_empty(): c.state = c.S_RECOVER; c.t = 9.0)
func cry(v := 0.7) -> void: FoeVoice.cry(c, v, 0.08)
func _walk(dt: float, to: Vector2) -> bool:
	## Between moves it comes to the distance it likes and circles there: slow, watching you.
	var d := to.length(); var v := Vector2.ZERO; var side: Vector2 = to.orthogonal().normalized() * c.orbit
	c.orbit_t -= dt
	if c.orbit_t <= 0.0: c.orbit_t = randf_range(2.0, 4.0); c.orbit = -c.orbit if randf() < 0.5 else c.orbit
	if d > stand + 16.0: v = to.normalized() * c.spd
	elif d < stand - 16.0: v = -to.normalized() * c.spd * 0.5 + side * c.spd * 0.3
	else: v = side * c.spd * 0.45
	if c.chill > 0.0: v *= 0.7
	c.position = _slide(c.position, v * dt); c._turn(to, dt)
	return v.length() > 1.0
func _slide(p: Vector2, d: Vector2) -> Vector2:
	var q: Vector2 = w.slide(p, d, minf(9.0, c.radius * 0.5), c.fly)
	for o in posts:
		var off: Vector2 = q - o.pos; var need: float = float(o.r) + c.radius * 0.6
		if off.length() < need and off.length() > 0.1: q = o.pos + off.normalized() * need
	return q
func run(dir: Vector2, far: float, speed: float, mult: float, done := Callable(), cfg := {}) -> void:
	## It throws itself along a line. cfg: "crash" (what happens if it runs into something standing), "each" (every so many pixels, do this), "shove".
	c.dir = dir; c.face = signf(dir.x) if absf(dir.x) > 0.1 else c.face; c.view = c.way_to(dir); c.state = c.S_ATTACK
	mover = {"kind": "run", "dir": dir, "left": far, "v": speed * tempo, "mult": mult, "hit": [], "done": done, "crash": cfg.get("crash", Callable()), "each": cfg.get("each", Callable()), "gap": float(cfg.get("gap", 24.0)), "last": c.position, "shove": float(cfg.get("shove", 220.0))}; Sfx.play("dash", 0.6); show("r")
func hop(to: Vector2, secs: float, high: float, done := Callable()) -> void:
	## It leaps, and comes down where you were shown it would.
	c.state = c.S_ATTACK; c.face = signf(to.x - c.position.x) if absf(to.x - c.position.x) > 2.0 else c.face; c.view = c.way_to(to - c.position)
	mover = {"kind": "hop", "from": c.position, "to": inner(to, 0.9), "t": 0.0, "dur": secs / tempo, "high": high, "done": done}; c.perform("hop", secs / tempo, high); Sfx.play("dash", 0.4)
func soar(r: float, dur: float, mult: float, o := {}, done := Callable()) -> void:
	## 1.13.2: one great leap: up out of sight, its shadow hunting you over the ground, and down on the mark. It is seen to go and seen to come, and it is
	## there afterwards: whoever calls this gives it a moment on the ground before the next. (Already up there: it only comes down.)
	var up: float = 0.0 if c.away_t > 0.0 else 0.36; var far: Vector2 = (c.position - yp()).limit_length(56.0) if up > 0.0 else Vector2(0, 40)
	var e := mark(yp() + far, r, dur, mult, {"follow": 0.45, "pace": 98.0}.merged(o, true)); e["cb"] = func(q): _down(q, done)
	mover = {"kind": "soar", "mark": e, "from": c.position, "up": up / tempo, "down": 0.32 / tempo, "high": 330.0}; c.state = c.S_ATTACK; c.away_t = 999.0
	if up > 0.0: c.face = signf(-far.x) if absf(far.x) > 2.0 else c.face; c.perform("spring", up / tempo, 330.0); Sfx.play("dash", 0.7)
func take_off(secs := 0.5) -> void:
	## 1.18.0: up out of sight in one leap. It stays up there until it comes down again (soar).
	c.state = c.S_ATTACK; c.perform("spring", secs / tempo, 330.0); Sfx.play("dash", 0.6); w.puff(c.position, 12, Color("c0a890"), 24.0, 0.5); at(secs, func(): c.perform(""); hide(true))
func burrow(r: float, dur: float, mult: float, dirt: Color, o := {}, done := Callable()) -> void:
	## The same by way of the ground: it digs itself in, the earth moves toward you, and up it comes.
	var e := mark(yp(), r, dur, mult, {"follow": 0.45, "pace": 98.0}.merged(o, true)); e["cb"] = func(q): _down(q, done)
	mover = {"kind": "dive", "mark": e, "from": c.position, "up": 0.3 / tempo, "dirt": dirt, "puff": 0.0}; c.state = c.S_ATTACK; c.away_t = 999.0; c.perform("under", 0.3 / tempo)
	w.puff(c.position, 16, dirt, 30.0, 0.6); w.fx("dust", 4, c.position, 0, Color.WHITE, 16.0, 1.6); Sfx.play("rustle", 0.9); Sfx.play("thud", 0.6)
func _down(e: Dictionary, done: Callable) -> void:
	var dug := String(mover.get("kind", "")) == "dive"; mover = {}; c.position = e.pos; c.perform("out" if dug else "splat", 0.14 if dug else 0.0); hide(false)
	c.spr.position.y = 0.0; c.state = c.S_RECOVER; c.t = 9.0
	if dug: w.fx("dust", 4, e.pos, 0, Color.WHITE, 16.0, 1.6)
	if done.is_valid(): done.call(e.pos)
func blink(to: Vector2) -> void:
	w.puff(c.position + Vector2(0, -c.radius), 16, c.ELEM_COL[c.sp.element], 26.0, 0.6); c.position = inner(to, 0.9); w.puff(c.position + Vector2(0, -c.radius), 16, c.ELEM_COL[c.sp.element], 26.0, 0.6); Sfx.play("dash", 0.5); face_you()
func hide(yes: bool) -> void: c.away_t = 999.0 if yes else 0.0; c._show_self(c.seen())      # off the field: nothing reaches it
func _move(dt: float) -> void:
	if String(mover.kind) in ["soar", "dive"]:
		var e: Dictionary = mover.mark; var gone: float = float(e.t) * float(e.dur); var left: float = float(e.dur) - gone
		if gone < float(mover.up): c.position = (mover.from as Vector2).lerp(e.pos, smoothstep(0.0, 1.0, gone / float(mover.up))) if mover.kind == "soar" else c.position
		else:
			c.position = e.pos
			if mover.kind == "dive":
				if c.act != "": c.perform(""); c._show_self(false)
				mover.puff -= dt
				if float(mover.puff) <= 0.0: mover.puff = 0.12; w.puff(c.position + Vector2(randf_range(-9, 9), randf_range(-5, 5)), 3, mover.dirt, 12.0, 0.4)
			elif left <= float(mover.down):
				if c.act != "drop": c.perform("drop", left, float(mover.high)); Sfx.play("swing_heavy", 0.6)
			elif c.act != "aloft": c.perform("aloft")
		c._show_self(c.seen()); return
	if String(mover.kind) == "hop":
		mover.t += dt / float(mover.dur); var k := clampf(float(mover.t), 0.0, 1.0); c.position = (mover.from as Vector2).lerp(mover.to, k); c.spr.position.y = roundf(-sin(k * PI) * float(mover.high))
		if k >= 1.0: var f: Callable = mover.done; c.spr.position.y = 0.0; mover = {}; c.state = c.S_RECOVER; c.t = 9.0; w.shake = maxf(w.shake, 3.0); c.perform("bound"); if f.is_valid(): f.call()
		return
	var st: Vector2 = mover.dir * float(mover.v) * dt; var before: Vector2 = c.position; var hit_post = null
	for o in posts:
		if (before + st).distance_to(o.pos) < float(o.r) + c.radius * 0.7 and st.dot(o.pos - before) > 0.0: hit_post = o
	c.position = w.slide(before, st, minf(9.0, c.radius * 0.5), c.fly); mover.left -= st.length()
	for p in w.players_here():
		if not mover.hit.has(p) and not p.dead and p.position.distance_to(c.position) < c.radius + 9.0: mover.hit.append(p); hurt(p, float(mover.mult), c.position - mover.dir * 10.0, {}, float(mover.shove))
	if c.position.distance_to(mover.last) >= float(mover.gap):
		mover.last = c.position; c.charge_trail()
		if (mover.each as Callable).is_valid(): (mover.each as Callable).call(c.position)
		if mover.is_empty(): return
	var stuck: bool = c.position.distance_to(before) < st.length() * 0.3 or not inside(c.position + mover.dir * 6.0, 0.95)
	if hit_post != null or float(mover.left) <= 0.0 or stuck:
		var m := mover; mover = {}; c.state = c.S_RECOVER; c.t = 9.0
		if hit_post != null: break_post(hit_post); w.shake = maxf(w.shake, 5.0)
		if (hit_post != null or (stuck and float(m.left) > 20.0)) and (m.crash as Callable).is_valid(): (m.crash as Callable).call(hit_post)
		elif (m.done as Callable).is_valid(): (m.done as Callable).call()

# ------------------------------------------------------------------ what it lays on the ground: a warning, then the blow
func mark(pos: Vector2, r: float, dur: float, mult := 1.1, o := {}) -> Dictionary:
	var e := {"kind": "circle", "pos": pos, "r": r, "t": 0.0, "dur": dur / tempo, "mult": mult}; e.merge(o); c.extra.append(e); return e
func band(pos: Vector2, r0: float, r: float, dur: float, mult := 1.1, o := {}) -> void: mark(pos, r, dur, mult, o.merged({"r0": r0}))
func lane(pos: Vector2, dir: Vector2, far: float, wide: float, dur: float, mult := 1.1, o := {}) -> void:
	var e := {"kind": "line", "hit": true, "pos": pos, "dir": dir, "len": far, "w": wide, "t": 0.0, "dur": dur / tempo, "mult": mult}; e.merge(o); c.extra.append(e)
func fan(pos: Vector2, dir: Vector2, half: float, r: float, dur: float, mult := 1.1, o := {}) -> void:
	var e := {"kind": "cone", "pos": pos, "dir": dir, "half": half, "r": r, "t": 0.0, "dur": dur / tempo, "mult": mult}; e.merge(o); c.extra.append(e)
func shelter(spots: Array, r: float, dur: float, mult := 1.6, o := {}) -> void:
	## The whole ground goes but for a few places: get to one.
	var e := {"kind": "safe", "pos": home, "rx": rx, "ry": ry, "spots": spots, "r": r, "t": 0.0, "dur": dur / tempo, "mult": mult}; e.merge(o); c.extra.append(e)
func pool(pos: Vector2, r: float, life: float, look: String, mult := 0.35, slow := 0.0) -> void:
	## Bad ground, that stays: "slime", "fire", "frost", "tar", "spore", "web", "sand", "blood", "light".
	c.extra.append({"kind": "pool", "pos": pos, "r": r, "t": 0.0, "dur": life, "look": look, "mult": mult, "slow": slow, "seed": randi() % 1000, "tick": 0.0})
	var n := 0
	for e in c.extra:
		if String(e.kind) == "pool": n += 1
	if n > 26:
		for e in c.extra:
			if String(e.kind) == "pool": c.extra.erase(e); break
func surge(pos: Vector2, speed: float, far: float, mult := 0.9, look := "earth", gaps := [], wide := 7.0) -> void:
	## A ring that rolls out over the ground: go through a gap in it, or dash through it as it reaches you. gaps: [[angle, half its width], ...].
	c.extra.append({"kind": "surge", "pos": pos, "r": 8.0, "v": speed * tempo, "far": far, "w": wide, "mult": mult, "look": look, "gaps": gaps, "t": 0.0, "dur": 99.0, "hit": [], "home": home, "half": Vector2(rx, ry)}); Sfx.play("boom", 0.4)
func beam(pos: Vector2, dir: Vector2, far: float, wide: float, warm: float, life: float, spin := 0.0, mult := 0.8, look := "light", o := {}) -> Dictionary:
	## A line of light, water or fire that stays, and may turn. Whatever stands in the arena stops it: stand behind something.
	var e := {"kind": "beam", "pos": pos, "dir": dir, "len": far, "full": far, "w": wide, "warm": warm / tempo, "life": life, "spin": spin * tempo, "mult": mult, "look": look, "t": 0.0, "dur": 99.0}; e.merge(o); c.extra.append(e); return e
func shot(dir: Vector2, speed: float, mult := 0.8, look := "", from := Vector2.INF) -> void:
	var p := Projectile.new(); p.world = w; p.vel = dir * speed; p.dmg = c.atk * mult; p.col = c.ELEM_COL[c.sp.element]; p.source = c; p.position = (c.position + dir * (c.radius + 2.0)) if from == Vector2.INF else from
	p.look = look if look != "" else ShotLook.of(String(c.inst.sp), "volley"); p.fight = self; p.life = 3.2; w.ents.add_child(p); Sfx.play(FoeVoice.shot(p.look), 0.5, 0.1, 0.9); Net.tell("shot", [p.position, p.vel, p.col, p.look, p.dmg, c.net_id, p.life])
func spread(n: int, arc: float, speed: float, mult := 0.8, look := "", dir := Vector2.ZERO) -> void:
	var d := toward() if dir == Vector2.ZERO else dir
	for i in n: shot(d.rotated((i - (n - 1) / 2.0) * (arc / maxf(1.0, n - 1))), speed, mult, look)
func orbs(n: int, dur: float, o := {}) -> Dictionary:
	## 1.28.0: the shots of a ring come up round it and hang there before they go (RingShot): step in close, or find a way through. `loose` lets them go.
	return RingShot.raise(c, n, dur / tempo, {"look": ShotLook.of(String(c.inst.sp), "volley"), "r": ring_r()}.merged(o, true))
func loose(speed: float, mult := 0.7) -> void:
	orbs_shoot(speed, mult); RingShot.drop(c)
func orbs_shoot(speed: float, mult := 0.7) -> void:
	## One shot out of each of them.
	var e := RingShot.of(c)
	if not e.is_empty(): for a in RingShot.places(e): var d := Vector2.from_angle(float(a)); shot(d, speed, mult, String(e.look), c.position + d * float(e.r))
func ring_r() -> float: return roundf(maxf(c.radius + RingShot.OUT, float(c.body.z.wide) * 0.5 + 26.0 if c.body != null else 0.0))      # clear of its body, with room for a hero inside it
func brim(dur: float, look: String, gaps: Array, r := 0.0, pos := Vector2.INF) -> void:
	## 1.28.0: a wave stands round it first, low and trembling, its ways through open. `pour` lets it roll out from there: whoever is inside it is safe.
	RingShot.drop(c, "brim"); c.extra.append({"kind": "brim", "pos": c.position if pos == Vector2.INF else pos, "r": r if r > 0.0 else ring_r(), "gaps": gaps, "look": look, "t": 0.0, "dur": dur / tempo, "still": true}); Sfx.play("pour", 0.6, 0.0, 0.7)
func pour(speed: float, far: float, mult := 0.9, wide := 7.0) -> void:
	var e := RingShot.of(c, "brim")
	if e.is_empty(): return
	RingShot.drop(c, "brim"); surge(e.pos, speed, far, mult, String(e.look), e.gaps, wide); c.extra.back()["r"] = float(e.r)
func ways(n: int, wide: float, a := INF) -> Array:
	## n ways through, evenly round it: [[angle, half its width], ...].
	var a0 := randf() * TAU if a == INF else a; var out := []; for i in n: out.append([wrapf(a0 + i * TAU / n, -PI, PI), wide])
	return out
func fissure(pos: Vector2, dir: Vector2, far: float, el := "earth", mult := 0.9, step := 25.0) -> void:
	## 1.10.1: the ground breaks open in a line that runs away from it, piece by piece: step off the line. (In place of the rings so many of them used to send out.)
	for i in int(far / step):
		var q := pos + dir * (18.0 + i * step)
		if inside(q, 1.05): at(i * 0.07, func(): mark(q, 14.0, 0.6, mult, {"el": el}))
func fissures(n: int, arc: float, far: float, el := "earth", mult := 0.9, from := Vector2.INF) -> void:
	## Several of them, spread in front of it towards you.
	var p: Vector2 = c.position if from == Vector2.INF else from; var d := (yp(0.2) - p).normalized()
	for i in n: fissure(p, d.rotated((i - (n - 1) / 2.0) * (arc / maxf(1.0, n - 1))), far, el, mult)
func rain_down(n: int, r: float, el: String, mult := 0.9) -> void:
	## Things come down round you, one on you and the rest where you might step.
	for i in n: mark(inner(yp(0.3) + (Vector2.ZERO if i == 0 else Vector2.from_angle(randf() * TAU) * randf_range(r * 1.8, r * 4.2)), 0.95), r, 0.85, mult, {"el": el})
func drag(force: float, secs: float, from := Vector2.INF) -> void:
	## Everyone is drawn toward a place (or, with a force below nothing, blown away from it) for a while: walk against it, or dash.
	c.extra.append({"kind": "drag", "pos": c.position if from == Vector2.INF else from, "r": 1.0, "f": force, "t": 0.0, "dur": secs, "me": from == Vector2.INF})
func gale(dir: Vector2, force: float, secs: float) -> void: c.extra.append({"kind": "gale", "pos": home, "dir": dir, "f": force, "r": 1.0, "t": 0.0, "dur": secs})

func mine_here() -> Array:
	## 1.9.0: whom this game settles things for on the ground: its own hero. What spreads, turns, pulls and burns is felt by each player in their own game (feel).
	return [w.player]
var felt := {"pool": 0.0, "surge": 0.0}
func feel(dt: float) -> void:
	## The same ground, in the game of someone who is only shown this fight: it does to them what they see it do.
	var p = w.player
	for k in felt: felt[k] = maxf(0.0, float(felt[k]) - dt)
	if p == null or p.dead: return
	for e in c.extra:
		var o: Vector2 = p.position - Vector2(e.get("pos", Vector2.ZERO))
		match String(e.kind):
			"pool":
				if felt.pool <= 0.0 and p.iframes <= 0.0 and float(e.t) * float(e.dur) > 0.35 and Vector2(o.x, o.y * 1.25).length() < float(e.r) - 1.0:
					felt.pool = 0.5
					if float(e.slow) > 0.0: p.afflict({"slow": float(e.slow)}, e.pos)
					if float(e.mult) > 0.0: hurt(p, float(e.mult), e.pos)
			"surge":
				if felt.surge > 0.0 or absf(o.length() - float(e.r)) > float(e.w) * 0.5 + 3.0 or covered(e.pos, p.position): continue
				if (e.gaps as Array).any(func(g): return absf(angle_difference(o.angle(), float(g[0]))) < float(g[1])): continue
				felt.surge = 0.35; hurt(p, float(e.mult), e.pos, {}, 160.0)
			"beam":
				var along := o.dot(e.dir)
				if float(e.warm) <= 0.0 and along > 0.0 and along < float(e.len) + 2.0 and absf(o.dot((e.dir as Vector2).orthogonal())) < float(e.w) + 4.0: hurt(p, float(e.mult), e.pos)
			"drag", "gale":
				if p.state == Player.DASH or (String(e.kind) == "gale" and covered(p.position - (e.dir as Vector2) * 60.0, p.position)): continue
				var v: Vector2 = (-o.normalized() * float(e.f) if o.length() > 12.0 else Vector2.ZERO) if String(e.kind) == "drag" else (e.dir as Vector2) * float(e.f)
				p.position = w.slide(p.position, v * dt, 4.0)

func _ground(dt: float) -> void:
	## Runs what lies on the ground and stays there. (What is only a warning goes off in Creature._tick_extra.)
	for e in c.extra.duplicate():
		if e.has("follow") and (1.0 - float(e.t)) * float(e.dur) > float(e.follow): e.pos = (e.pos as Vector2).move_toward(yp(), float(e.get("pace", 105.0)) * dt)      # a shadow that hunts you until the last moment
		if e.has("aim") and c.state == c.S_WINDUP: e.pos = c.position; e.dir = c.dir      # a lane drawn while it is still taking aim turns with it
		match String(e.kind):
			"pool":
				e.t += dt / float(e.dur); e.tick = float(e.tick) - dt
				if e.t >= 1.0: c.extra.erase(e); continue
				if float(e.t) * float(e.dur) > 0.35 and float(e.tick) <= 0.0:
					for p in mine_here():
						var o: Vector2 = p.position - e.pos; o.y *= 1.25
						if not p.dead and o.length() < float(e.r) - 1.0 and p.iframes <= 0.0:
							e.tick = 0.5
							if float(e.slow) > 0.0: p.afflict({"slow": float(e.slow)}, e.pos)
							if float(e.mult) > 0.0: hurt(p, float(e.mult), e.pos)
			"surge":
				e.r += float(e.v) * dt
				if e.r > float(e.far): c.extra.erase(e); continue
				for p in mine_here():
					var o: Vector2 = p.position - e.pos
					if p.dead or e.hit.has(p) or absf(o.length() - float(e.r)) > float(e.w) * 0.5 + 3.0: continue
					var gone := false
					for g in e.gaps:
						if absf(angle_difference(o.angle(), float(g[0]))) < float(g[1]): gone = true
					if gone or covered(e.pos, p.position): continue
					e.hit.append(p); hurt(p, float(e.mult), e.pos, {}, 160.0)
			"beam":
				if e.get("me", false): e.pos = c.position + Vector2(0, -2)
				if e.has("mouth") and c.body != null: e.mouth = c.body.mouth()      # 1.28.0
				if e.has("mouth"): c.dir = e.dir; c.view = c.way_to(e.dir); c.face = signf(e.dir.x) if absf(e.dir.x) > 0.12 else c.face      # 1.18.0: it breathes it, and turns its head with it
				if float(e.warm) > 0.0: e.warm = float(e.warm) - dt; e.len = _reach(e.pos, e.dir, float(e.full), float(e.w)); continue
				e.life = float(e.life) - dt
				if float(e.life) <= 0.0: c.extra.erase(e); continue
				e.dir = (e.dir as Vector2).rotated(float(e.spin) * dt); e.len = _reach(e.pos, e.dir, float(e.full), float(e.w))
				for p in mine_here():
					var o: Vector2 = p.position - e.pos; var along := o.dot(e.dir)
					if not p.dead and along > 0.0 and along < float(e.len) + 2.0 and absf(o.dot((e.dir as Vector2).orthogonal())) < float(e.w) + 4.0: hurt(p, float(e.mult), e.pos)
			"tongue":
				e.t += dt / float(e.dur); e.pos = c.position + Vector2(0, -2)
				if c.body != null: e.mouth = c.body.mouth()
				if e.t >= 1.0: c.extra.erase(e)
			"drag", "gale":
				e.t += dt / float(e.dur)
				if e.t >= 1.0: c.extra.erase(e); continue
				if e.get("me", false): e.pos = c.position
				for p in mine_here():
					if p.dead or p.state == Player.DASH: continue
					var o: Vector2 = (e.pos - p.position); var v: Vector2 = (o.normalized() * float(e.f) if o.length() > 12.0 else Vector2.ZERO) if String(e.kind) == "drag" else (e.dir as Vector2) * float(e.f)
					if String(e.kind) == "gale" and covered(p.position - (e.dir as Vector2) * 60.0, p.position): continue
					p.position = w.slide(p.position, v * dt, 4.0)

# ------------------------------------------------------------------ what rolls about in it
var rollers: Array = []
func roll(pos: Vector2, dir: Vector2, speed: float, r: float, life: float, mult: float, prop: String, cfg := {}) -> Dictionary:
	## A thing that rolls until it stops: a millstone, a ball, a cart. It bounces off the ring and off whatever stands (cfg "bounce", on unless told not).
	## cfg: "boss" (what happens if it runs into the boss), "each"/"gap" (what it leaves behind it), "back" (it turns round and comes back).
	var s := Sprite2D.new(); var tx: Texture2D = DB.prop_tex(prop); s.texture = tx; s.offset = Vector2(0, -tx.get_height() * 0.5 + 3.0); s.position = pos; w.ents.add_child(s)
	var o := {"prop": prop, "pos": pos, "dir": dir.normalized(), "v": speed, "r": r, "life": life, "mult": mult, "node": s, "hit": {}, "far": 0.0, "age": 0.0}; o.merge(cfg); rollers.append(o); return o
static func _turn(s: Sprite2D, prop: String) -> void:
	## 1.18.0: a ball with a picture for each eighth of a turn shows the one for where it is: every game sees the same.
	if prop.begins_with("sunball"): s.texture = DB.prop_tex("sunball_%d" % (posmod(int((s.position.x + s.position.y * (0.5 if s.flip_h else -0.5)) / 9.0) * (-1 if s.flip_h else 1), 8)))
func stop_roller(o: Dictionary, burst_ := true) -> void:
	rollers.erase(o)
	if is_instance_valid(o.node): o.node.queue_free()
	if burst_: FxSheet.play(w.fx_root, "rubble", o.pos, "stone"); Sfx.play("thud", 0.6)
func _roll_tick(dt: float) -> void:
	for o in rollers.duplicate():
		o.life = float(o.life) - dt; o.age = float(o.age) + dt
		if float(o.life) <= 0.0: stop_roller(o); continue
		var st: Vector2 = o.dir * float(o.v) * dt; var nx: Vector2 = o.pos + st; o.far = float(o.far) + st.length()
		if o.get("bounce", true):
			if not inside(nx, 0.93):
				var n := ((nx - home) / Vector2(rx * rx, ry * ry)).normalized()
				if o.dir.dot(n) > 0.0: o.dir = (o.dir as Vector2).bounce(n); Sfx.play("thud", 0.35); w.shake = maxf(w.shake, 1.5)
			for q in posts:
				var off: Vector2 = nx - q.pos
				if off.length() < float(q.r) + float(o.r) and (o.dir as Vector2).dot(off) < 0.0: o.dir = (o.dir as Vector2).bounce(off.normalized()); Sfx.play("thud", 0.5); if o.has("post"): (o.post as Callable).call(q, o)
		elif not inside(nx, 1.12): stop_roller(o, false); continue
		o.pos += o.dir * float(o.v) * dt; o.node.position = (o.pos as Vector2).round(); o.node.flip_h = o.dir.x < 0.0; _turn(o.node, String(o.prop)); o.node.offset.y = -o.node.texture.get_height() * 0.5 + 3.0 - absf(sin(float(o.age) * 11.0)) * 2.0
		if o.has("each") and float(o.far) >= float(o.get("gap", 22.0)): o.far = 0.0; (o.each as Callable).call(o.pos)
		elif not o.has("each") and int(float(o.age) * 60.0) % 9 == 0: FxSheet.play(w.floor_fx, "dust", o.pos + Vector2(0, 2), FxDraw.ground_ramp(w, o.pos))
		for p in w.players_here():
			if not p.dead and p.position.distance_to(o.pos) < float(o.r) + 5.0 and float(o.age) - float(o.hit.get(p, -9.0)) > 0.8: o.hit[p] = o.age; hurt(p, float(o.mult), o.pos - o.dir * 8.0, {}, 200.0)
		if o.has("boss") and float(o.age) > 0.5 and c.away_t <= 0.0 and (o.pos as Vector2).distance_to(c.position) < float(o.r) + c.radius: (o.boss as Callable).call(o)

# ------------------------------------------------------------------ its armor
var plate_front := 1.0           # what gets through of a blow struck from in front of it
var plate := 1.0                 # and of any blow at all
func gets_through(knock: Vector2) -> float:
	## How much of a blow counts: a shell or a crust turns most of it until you find the way round.
	if c.winded > 0.0: return 1.0
	var k := plate
	if plate_front < 1.0 and knock.length() > 1.0 and (-knock).normalized().dot(c.dir) > 0.25: k *= plate_front
	if k < 0.7: Sfx.play("block", 0.5); w.fx("ring", 5, c.position + Vector2(0, -c.radius), 0, Color("d8e4f0"), 14.0, 0.9)
	return k

# ------------------------------------------------------------------ what stands in the arena
func post(pos: Vector2, prop: String, r := 9.0, hp := 1) -> Dictionary:
	var s := Sprite2D.new(); var tx: Texture2D = DB.prop_tex(prop); s.texture = tx; s.offset = Vector2(0, -tx.get_height() * 0.5 + 4.0); s.position = pos; w.ents.add_child(s)
	var q := {"kind": "post", "pos": pos, "r": r, "hp": hp, "prop": prop, "t": 0.0, "dur": 1e9}; c.extra.append(q); var o := {"pos": pos, "r": r, "hp": hp, "prop": prop, "node": s, "mark": q}; posts.append(o)
	FxSheet.play(w.floor_fx, "dust_big", pos + Vector2(0, 3), FxDraw.ground_ramp(w, pos)); return o
func break_post(o: Dictionary) -> void:
	o.hp = int(o.hp) - 1; w.shake = maxf(w.shake, 3.0); Sfx.play("thud", 0.8); FxSheet.play(w.fx_root, "rubble", o.pos, "stone"); FxSheet.play(w.floor_fx, "dust_big", o.pos + Vector2(0, 3), FxDraw.ground_ramp(w, o.pos))
	if int(o.hp) > 0: return
	posts.erase(o); c.extra.erase(o.mark)
	if is_instance_valid(o.node): o.node.queue_free()
func blocks(pos: Vector2) -> bool: return posts.any(func(o): return pos.distance_to(o.pos) < float(o.r) + 1.0)      # for shots
func covered(from: Vector2, to: Vector2) -> bool:
	## Whether something standing is between the two.
	for o in posts:
		var d := to - from; var k: float = clampf((o.pos - from).dot(d) / maxf(1.0, d.length_squared()), 0.0, 1.0)
		if k > 0.02 and (1.0 - k) * d.length() > 4.0 and (from + d * k).distance_to(o.pos) < float(o.r) + 3.0: return true
	return false
func _reach(from: Vector2, dir: Vector2, far: float, wide: float) -> float:
	var out := far
	for o in posts:
		var v: Vector2 = o.pos - from; var along := v.dot(dir)
		if along > 0.0 and absf(v.dot(dir.orthogonal())) < float(o.r) + wide * 0.4: out = minf(out, maxf(4.0, along - float(o.r) * 0.5))
	return out
func call_in(sp: String, n: int, most: int, far := 60.0, mods := []) -> Array:
	## Its own come to help it: never more than a few at once.
	guests = guests.filter(func(g): return is_instance_valid(g) and g.state != g.S_DEAD); var out := []
	for i in n:
		if guests.size() >= most: break
		var q := inner(c.position + Vector2.RIGHT.rotated(i * TAU / n + randf()) * (c.radius + far), 0.85)
		var g = w.spawn_creature({"sp": sp, "v": 0, "mods": mods, "lvl": maxi(1, int(c.inst.lvl) - 2), "cub": true}, q)
		if g == null: continue
		g.aggro = true; g.kit_owner = c; g.atk *= 0.6; g.max_hp *= 0.65; g.hp = g.max_hp; guests.append(g); out.append(g); w.puff(q, 8, c.ELEM_COL[c.sp.element], 14.0, 0.4)
	return out
func thing(prop: String, pos: Vector2, share: float, on_break: Callable, glow := "raise") -> Object:
	## Something of its that you can break: an egg, a totem, a pot. share: how much of the boss's health it takes to break it.
	var g = w.spawn_creature({"sp": String(c.inst.sp), "v": 0, "mods": [], "lvl": int(c.inst.lvl), "ward": glow, "prop": prop}, pos)
	g.kit_owner = c; g.max_hp = c.max_hp * share; g.hp = g.max_hp; g.on_break = on_break; guests.append(g); w.fx("ring", 5, pos, 0, c.ELEM_COL[c.sp.element], 16.0, 1.4); return g
func things(prop: String) -> Array: return guests.filter(func(g): return is_instance_valid(g) and g.state != g.S_DEAD and String(g.inst.get("prop", "")) == prop)
func post_near(pos: Vector2, r: float) -> Dictionary:
	var best := {}; var bd := r
	for o in posts:
		var d: float = pos.distance_to(o.pos)
		if d < bd: bd = d; best = o
	return best
func plant(n: int, k: float, prop: String, r := 9.0, hp := 1, off := 0.0) -> void:
	## Things stood in a ring round the middle.
	for i in n: post(rim(off + TAU * i / n, k), prop, r, hp)
func rows(across: bool, n: int, wide: float, dur: float, mult: float, skip: Array, o := {}) -> void:
	## Lanes side by side over the whole ground, but for some.
	for i in n:
		if skip.has(i): continue
		var k := (i + 0.5) / n * 2.0 - 1.0; var half := sqrt(maxf(0.0, 1.0 - k * k))
		if across: lane(home + Vector2(-rx * half, ry * k), Vector2.RIGHT, rx * half * 2.0, wide, dur, mult, o)
		else: lane(home + Vector2(rx * k, -ry * half), Vector2.DOWN, ry * half * 2.0, wide, dur, mult, o)
func turn(list: Array) -> String: return String(list[step_n % list.size()])      # the next in its order

# ------------------------------------------------------------------ playing together
# The fight runs in one player's game. In the others it is only shown: the ring, what stands in it and what rolls about are put there from what is sent.
var props := {}                  # what is shown: key -> Sprite2D
static func shown_for(who, line: Dictionary) -> BossFight:
	var f := BossFight.new(); f.c = who; f.w = who.world; f.home = line.pos; f.rx = float(line.rx); f.ry = float(line.ry); f.ground_el = String(line.el); f.on = true; f.raise_ring(); f.w.look_at_boss(who, 1.2)
	var id := BossBook.by_tag(String(who.inst.get("tag", ""))); if id != "": f.cuts = BossBook.ALL[id].get("cuts", [0.5]); f.w.hud.boss_card(String(BossBook.ALL[id].name), String(BossBook.ALL[id].title))
	return f
func show_props(rolls: Array) -> void:
	var seen := {}; posts.clear()
	for e in c.extra:
		if String(e.kind) == "post": seen["p%s" % str(e.pos)] = [e.pos, e.prop, false]; posts.append({"pos": e.pos, "r": e.r, "hp": 1, "node": null})
	for i in rolls.size(): seen["r%d" % i] = rolls[i]
	for k in seen:
		if not is_instance_valid(props.get(k)): var s := Sprite2D.new(); s.texture = DB.prop_tex(String(seen[k][1])); s.offset = Vector2(0, -s.texture.get_height() * 0.5 + 4.0); s.position = seen[k][0]; w.ents.add_child(s); props[k] = s
		var q: Sprite2D = props[k]; q.position = q.position.lerp(seen[k][0], 0.4) if String(k).begins_with("r") else seen[k][0]; q.flip_h = bool(seen[k][2]); _turn(q, String(seen[k][1]))
	for k in props.keys(): if not seen.has(k): _drop_prop(k)
	var p = w.player
	if p != null and not p.dead:
		if not inside(p.position, 0.965) and inside(p.position, 1.25): p.position = inner(p.position, 0.96)
		for q in posts: if p.position.distance_to(q.pos) < float(q.r) + 4.0: p.position = q.pos + (p.position - q.pos).normalized() * (float(q.r) + 4.0)
func _drop_prop(k) -> void:
	if is_instance_valid(props.get(k)): props[k].queue_free()
	props.erase(k)
func unshow() -> void:
	for k in props.keys(): _drop_prop(k)
	posts.clear(); _open()
