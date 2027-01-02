class_name DigDanger
extends Node2D
## What is dangerous about a layer of the dig, one thing for each (DigThemes.T.danger), and what helps against it is always the same two: the travel tool that opened the layer, and what you build.
##   bramble    thorns creep through the dark from their hearts and hurt whoever walks in them. A blow cuts them; without its heart a thicket withers. They do not grow where there is light or a floor
##   wasps      nests in the walls. Dig into one and they come out. Smoke it first, and it is only honey
##   water      caverns full of water: it comes through the wall you break, sweeps you back, and runs off after a while
##   gas        caverns full of marsh gas: it drifts out, chokes, and blows up when it meets an open flame
##   spores     gardens you can breathe in for half a minute, until the one that makes the spores is cut down
##   quake      the ground shakes, and stones fall from the roof where no beam holds it
##   sand       loose sand runs into any tunnel beside it that no beam holds open
##   ghosts     stay in the dark for long and something comes through the rock. It turns away from light
##   lava       caverns full of lava: it runs into your tunnel, glows, and sets to stone
##   lightning  jumps between charged crystals, along a line you can see a moment before; a lightning rod draws it off
##   cold       you get colder away from every fire, and at the end it hurts
## Everything here is worked out where the hero is; what is kept (st) is only what stays changed: hearts cut out, nests smoked, thorns grown, gardens cleared, floods that have come.
const CELL := 40
var d: Dig; var w: World; var kind := ""; var st := {}; var t := 0.0; var beat := 0.0
var over := {}                    # tile -> the floor shown over what lies there: a flood, running lava
var warn := {}                    # tile of rock -> how close behind it something waits to come out (1, 2 or 3 tiles)
var pace := 1.0; var meter := 1.0; var hurt_t := 0.0; var told := {}
var sheet: Texture2D

func lay(dig: Dig) -> void:
	## Worked out with the layer (perhaps aside): nothing of the world is touched.
	d = dig; kind = String(d.th.danger); st = Dig.st().get_or_add("danger", {})
	for c in d.gen.caves:
		if not c.has("flood") or c.known: continue
		for p in c.tiles:
			for y in range(-3, 4):
				for x in range(-3, 4):
					var q := Vector2i(p.x + x, p.y + y)
					if not DigGen.inside(q.x, q.y): continue
					var i := q.y * Dig.W + q.x; var far := maxi(absi(x), absi(y))
					if int(d.gen.mat[i]) != DigGen.OPEN and int(warn.get(i, 9)) > far: warn[i] = far
	match kind:
		"bramble": _hearts()
		"spores", "": pass
func start() -> void:
	w = d.w; z_index = 3; sheet = DB.t("dig/danger"); over_top = Top.new(); over_top.o = self; over_top.z_index = 41; add_child(over_top)
	if kind == "bramble" and not Dig.others_in(Dig.lv): _grow_away()
func match_st() -> void:
	## Playing together: what a friend cut down, smoked out or cleared is so here too.
	if kind == "bramble":
		for k in st.get("cut", {}): if thorns.has(int(k)): thorns.erase(int(k)); if at_(int(k)).distance_to(w.player.position) < 300.0: w.puff(at_(int(k)), 2, Color("3f7a46"), 7.0, 0.35)
		for k in st.get("grown", {}): if int(d.gen.mat[int(k)]) == DigGen.OPEN and not thorns.has(int(k)): thorns[int(k)] = 1
		var dead: Array = (st.get("dead", []) as Array).map(func(q): return int(q)); hearts = hearts.filter(func(h): return not dead.has(int(h.k)))
	var clear_: Array = (st.get("clear", []) as Array).map(func(q): return int(q)); for c in clouds: if clear_.has(int(c.c.id)): c.gone = true
func sight(what: String, at: Vector2, a: Array) -> void:
	## Something a friend's game set off down here, seen and felt in this one.
	match what:
		"dfall": var t0 := clampf(float(a[0]), 0.1, 4.0); falls.append({"at": at, "t": t0, "v": int(a[1]) % 2, "all": t0})
		"dquake": w.shake = maxf(w.shake, 7.0); Sfx.play("thud", 1.0); Sfx.play("cave_in", 0.5); _tell("quake", QUAKE)
		"dbolt":
			var b: Vector2 = a[0]; if b.is_finite() and b.distance_to(at) < 900.0: bolts.append({"a": at, "b": b, "t": 0.85, "rod": bool(a[1]), "s": int(a[2])})
		"dblast":
			var r := clampf(float(a[0]), 0.5, 6.0); if w.player.position.distance_to(at) < r * 16.0 + 10.0: hurt_t = 0.0; _harm(clampf(float(a[1]), 0.0, 0.5), at, 0.4); w.player.knock = (w.player.position - at).normalized() * 220.0
const QUAKE := "The ground shakes and stones fall. A Support Beam holds the roof up around it."
func seen_ghosts() -> PackedVector2Array:
	## Where whatever is after you out of the dark is: a friend beside you sees it too (Net._avatar).
	var out := PackedVector2Array(); for g in ghosts: if g.out <= 0.0: out.append((g.at as Vector2).round())
	return out
var over_top: Top
func stop() -> void:
	## Going up, or on to another layer: what was running is still.
	for g in ghosts: _snuff(g)
	cells.clear(); flows.clear(); ghosts.clear(); falls.clear(); bolts.clear(); pace = 1.0
	for i in over.keys(): over.erase(i); _show(i)
	for l in glows.values(): if is_instance_valid(l): l.queue_free()
	glows.clear(); if w != null and w.player != null: w.player.dig_pace = 1.0
func keep() -> void: pass          # (st is written as it changes)
func _show(i: int) -> void: var x := i % Dig.W; var y := i / Dig.W; d._dot(x, y); d.map_dirty = true; d._again(x, y)
func at_(i: int) -> Vector2: return Dig.p_of(Vector2i(i % Dig.W, i / Dig.W))
func me() -> Vector2i: return Dig.t_of(w.player.position)
func _tell(key: String, words: String) -> void:
	if not G.tips_seen().has(key): G.tip(key, words); w.hud.tip_now()
func _harm(share: float, from: Vector2, why := 0.5) -> void:
	## A share of your full health, whatever armor you wear.
	if hurt_t > 0.0 or w.player.dead or w.player.iframes > 0.4: return
	hurt_t = why; w.player.iframes = 0.0; var def := 1.0 - float(G.bonus.def) / 100.0; w.player.take_hit(share * G.max_hp() / maxf(0.2, def), from)

func tick(dt: float) -> void:
	t += dt; hurt_t -= dt; pace = 1.0
	if w.player.dead: return
	var p := me(); var f := int(d.gen.floor_[p.y * Dig.W + p.x]) if DigGen.inside(p.x, p.y) else 0
	if f == DigGen.F_MUD: pace = 0.55; _tell("mud", "This mud is deep. Even with Mud Shoes it slows you down. Lay a floor to cross it faster.")
	if w.boss != null and is_instance_valid(w.boss) and w.boss.fight != null and w.boss.fight.on:      # one thing at a time: while a boss fights you, the layer leaves you alone, and nobody freezes in a fight
		meter = minf(1.0, meter + dt * 0.12); quake_t = maxf(quake_t, 12.0); bolt_t = maxf(bolt_t, 3.0); dark_t = 0.0; w.player.dig_pace = 1.0; queue_redraw(); over_top.queue_redraw(); return
	match kind:
		"bramble": _bramble(dt, p)
		"wasps": _wasps(dt)
		"spores": _spores(dt, p)
		"quake": _quake(dt)
		"sand": _sand(dt)
		"ghosts": _ghosts(dt, p)
		"lightning": _lightning(dt)
		"cold": _cold(dt, p)
	if not flows.is_empty(): _flow(dt, p)
	if kind in ["water", "gas", "lava"] or kind == "": _leaks(dt)
	if meter < 1.0 and not kind in ["spores", "cold"]: meter = 1.0
	w.player.dig_pace = pace; queue_redraw(); over_top.queue_redraw()

# ------------------------------------------------------------------ what runs out of a wall: water, lava, gas
var flows := {}                   # what is running: {what, t, n}, by the cavern it came out of
var cells := {}                   # tile -> [how much is there, what]
const RUN := {"water": {"each": 3.4, "beat": 0.026, "stay": 7.0, "less": 0.985}, "lava": {"each": 2.1, "beat": 0.13, "stay": 7.0, "less": 1.0}, "gas": {"each": 3.0, "beat": 0.10, "stay": 20.0, "less": 0.994}}
func found(c: Dictionary, at: Vector2, theirs := false) -> void:
	## A cavern has just been broken into. (theirs: by a friend. What runs out runs here too, in this game's own picture of it.)
	if c.has("flood") and (theirs or not (st.get("ran", []) as Array).any(func(q): return int(q) == int(c.id))) and not flows.has(int(c.id)): _burst(c, at, theirs)
	if theirs and at == Vector2.INF: return
	if c.has("cloud") and kind == "spores": _tell("spores", "The air is full of spores. Your mask lasts half a minute. Cut down the big mushroom.")
	if c.has("sparks"): _tell("sparks", "Those crystals are charged. Lightning jumps between them. Watch for the thin line first.")
func _burst(c: Dictionary, at: Vector2, theirs := false) -> void:
	var what := String(c.flood); if not theirs: st.get_or_add("ran", []).append(int(c.id))
	flows[int(c.id)] = {"what": what, "t": 0.0, "beat": 0.0}
	for p in c.tiles: var i: int = p.y * Dig.W + p.x; cells[i] = [float(RUN[what].each), what]
	if theirs and at == Vector2.INF: return                            # (far off: nothing of it is heard)
	if at != Vector2.INF:
		var away := (w.player.position - at).normalized(); w.player.knock = away * (190.0 if what == "water" else 90.0); w.shake = maxf(w.shake, 4.0 if what != "gas" else 1.5)
	Sfx.src = at if at != Vector2.INF else Vector2.INF; Sfx.play("blast_water" if what == "water" else ("gather_fire" if what == "lava" else "blast_green"), 1.0); if what == "water": Sfx.play("pour", 1.0)
	Sfx.src = Vector2.INF
	_tell("run_" + what, {"water": "Water! It runs off after a little while. What it was hiding stays behind.", "lava": "Lava! Step back. It turns to stone when it cools, and then you can dig through it.", "gas": "Marsh gas! Keep torches away from it, and hold your breath."}[what])
func _flow(dt: float, p: Vector2i) -> void:
	var here := p.y * Dig.W + p.x
	for id in flows.keys():
		var fl: Dictionary = flows[id]; var R_: Dictionary = RUN[fl.what]; fl.t += dt; fl.beat -= dt
		if fl.beat > 0.0: continue
		for q in 6:                                                    # (as many steps as the time since the last frame is worth)
			_spread(String(fl.what), fl.t, R_); fl.beat += float(R_.beat)
			if fl.beat > 0.0: break
		if not cells.values().any(func(q): return q[1] == fl.what): flows.erase(id)
	if cells.has(here):
		var what := String(cells[here][1]); var deep := float(cells[here][0])
		match what:
			"water":
				if deep > 0.35: pace = minf(pace, 0.62)
				var g := Vector2(_deep(here - 1) - _deep(here + 1), _deep(here - Dig.W) - _deep(here + Dig.W))      # while it is still rushing in it carries you along
				if deep > 0.25 and g.length() > 0.12 and flows.values().any(func(q): return q.what == "water" and q.t < 4.0): w.player.position = w.slide(w.player.position, g.normalized() * 46.0 * dt, Player.RADIUS)
			"lava": if deep > 0.25: pace = minf(pace, 0.7); _harm(0.13, w.player.position + Vector2(0, 4), 0.55); if randf() < 0.3: w.puff(w.player.position, 2, Color("ff9a3a"), 8.0, 0.4)
			"gas": if deep > 0.45: pace = minf(pace, 0.85); choke += dt
	if not (cells.has(here) and String(cells[here][1]) == "gas" and float(cells[here][0]) > 0.45): choke = maxf(0.0, choke - dt * 2.0)
	if choke > 1.6: _harm(0.035, w.player.position, 0.8)
	if gas_now: _sparks_in_gas()
var choke := 0.0; var gas_now := false
func _deep(i: int) -> float: return float(cells[i][0]) if cells.has(i) and cells[i][1] == "water" else 0.0
func _spread(what: String, age: float, R_: Dictionary) -> void:
	var keys := cells.keys().filter(func(i): return cells[i][1] == what); var give := {}; gas_now = what == "gas" or (gas_now and what != "gas")
	for i in keys:
		var a := float(cells[i][0])
		if a < 0.30: continue
		for o in [1, -1, Dig.W, -Dig.W]:
			var j: int = i + o
			if j < 0 or j >= Dig.W * Dig.H or int(d.gen.mat[j]) != DigGen.OPEN or d.known[int(d.gen.cav[j])] == 0: continue
			if what != "gas" and (DigGen.wet(int(d.gen.floor_[j])) or String(d.build.wall_at(j)) != ""): continue
			var b := float(cells[j][0]) if cells.has(j) and cells[j][1] == what else 0.0
			if a - b > 0.10: var m := (a - b) * 0.24; give[j] = float(give.get(j, 0.0)) + m; give[i] = float(give.get(i, 0.0)) - m
	for j in give:
		if cells.has(j) and cells[j][1] == what: cells[j][0] += float(give[j])
		elif float(give[j]) > 0.0 and not cells.has(j): cells[j] = [float(give[j]), what]
	var old := age > float(R_.stay)
	for i in cells.keys():
		if cells[i][1] != what: continue
		if old: cells[i][0] = float(cells[i][0]) * float(R_.less) - (0.006 if what != "lava" else 0.0)
		var a := float(cells[i][0])
		if a < (0.14 if old else 0.02) or (what == "lava" and old and randf() < 0.05): _dry(i, what, a); continue
		if what == "gas": continue
		var f := DigGen.F_FLOOD if what == "water" else DigGen.F_LAVA
		if a > 0.30 and int(over.get(i, -1)) != f: over[i] = f; _show(i)
		if what == "lava" and a > 0.3 and i % 7 == 0 and glows.size() < 14 and not glows.has(i): glows[i] = Lighting.spot(w.light_root, "campfire", at_(i), 0.9)
var glows := {}
func _dry(i: int, what: String, a: float) -> void:
	cells.erase(i)
	if over.has(i): over.erase(i); _show(i)
	if glows.has(i): if is_instance_valid(glows[i]): glows[i].queue_free()
	glows.erase(i)
	if what == "lava" and a > 0.85 and int(d.gen.cav[i]) == 0 and Net.mine() and not d.crew().any(func(p): return Dig.t_of(p) == Vector2i(i % Dig.W, i / Dig.W)): wall_up(i, DigGen.STONE)      # thick lava sets to rock in your tunnel; in the open it is only a crust
	if what == "lava": w.puff(at_(i), 2, Color("6a5a62"), 6.0, 0.5)
func wall_up(i: int, m: int) -> void:
	## A tile that was open is rock again.
	d.fill[i] = m; d.gen.mat[i] = m; d.gen.stuff[i] = 0; d.gen.cav[i] = 0; d._changed(i % Dig.W, i / Dig.W); d.say(i, float(m))
func _sparks_in_gas() -> void:
	## An open flame, and that is that.
	for k in Dig.st().put:
		if not String(Dig.st().put[k]) in ["torch", "brazier", "bonfire", "campfire"]: continue
		var i := int(k)
		if cells.has(i) and cells[i][1] == "gas" and float(cells[i][0]) > 0.35: _bang(i); return
func _bang(i: int) -> void:
	var at := at_(i); var hit := 0
	for j in cells.keys():
		if cells[j][1] == "gas" and at_(j).distance_to(at) < 120.0: hit += 1; cells.erase(j)
	blast(at, 2.6 + minf(1.6, hit * 0.02), 0.26)
func blast(at: Vector2, r: float, share: float) -> void:
	## Something goes up: rock comes down round it, and whoever stands near is hurt.
	Net.air_on(Net.HERO); Net.show("dblast", at, [r, share])
	Sfx.src = at; Sfx.play("boom", 1.0); Sfx.src = Vector2.INF; w.shake = maxf(w.shake, 6.0); FxSheet.blast(w, at, r * 15.0, "fire"); var c := Dig.t_of(at); var q := int(ceil(r))
	for y in range(-q, q + 1):
		for x in range(-q, q + 1):
			if Vector2(x, y).length() > r + randf_range(-0.4, 0.2): continue
			var tl := c + Vector2i(x, y)
			if DigGen.inside(tl.x, tl.y) and not d.rock_at(tl) in [DigGen.OPEN, DigGen.BED, DigGen.BRICK]: d.break_tile(tl, Vector2(x, y).normalized() * -1.0)
	if w.player.position.distance_to(at) < r * 16.0 + 10.0: hurt_t = 0.0; _harm(share, at, 0.4); w.player.knock = (w.player.position - at).normalized() * 220.0
	for o in w.creatures: if is_instance_valid(o) and o.state != Creature.S_DEAD and o.position.distance_to(at) < r * 16.0 + 12.0: o.take_hit(60.0 * (1.0 + 0.4 * d.level_at(at)), (o.position - at).normalized() * 200.0, false)
	Net.air_off()
var leak_t := 0.0; var leaks: Array = []
func _leaks(dt: float) -> void:
	## Rock with something behind it shows it: it drips, it smokes, or it glows.
	leak_t -= dt
	if leak_t <= 0.0:
		leak_t = 0.5; leaks.clear(); var c := me()
		for y in range(c.y - 10, c.y + 11):
			for x in range(c.x - 15, c.x + 16):
				var i := y * Dig.W + x
				if warn.has(i) and int(warn[i]) <= 2 and DigGen.inside(x, y) and int(d.gen.mat[i]) != DigGen.OPEN: leaks.append(i)
func broke(tl: Vector2i, m: int, s: int) -> void:
	## A tile has just been dug out.
	var i := tl.y * Dig.W + tl.x
	if warn.has(i): warn.erase(i)
	if s == DigGen.NEST: _nest_broken(tl)
	if kind == "sand" and m == DigGen.OWN and randf() < 0.5: slides.append([i, 0.7 + randf()])

# ------------------------------------------------------------------ the Rootwood: brambles
var hearts: Array = []            # {i (its tile), k, hp}
var thorns := {}                  # tile -> how thick: 1 or 2
var grow_t := 6.0; var shown := {}
func _hearts() -> void:
	var dead: Array = st.get("dead", []); var cut: Dictionary = st.get("cut", {}); var grown: Dictionary = st.get("grown", {}); var k := 0
	for m in d.gen.marks:
		var c: Dictionary = d.gen.caves[int(m.cave) - 1]; var ts: Array = c.tiles; k += 1
		if ts.is_empty(): continue
		var rs := RandomNumberGenerator.new(); rs.seed = hash([int(G.state.seed), "heart", int(m.cave)]); var at: Vector2i = ts[0]
		for q in 30:
			at = ts[rs.randi() % ts.size()]
			if not (c.props as Array).any(func(pr): return absi(int(pr[1]) - at.x) <= 1 and absi(int(pr[2]) - at.y) <= 1) and d.gen.cav[(at.y - 1) * Dig.W + at.x] == int(c.id) and int(d.gen.floor_[at.y * Dig.W + at.x]) < DigGen.F_WATER: break
		if dead.has(int(m.cave)): continue
		hearts.append({"i": at.y * Dig.W + at.x, "k": int(m.cave), "hp": 5}); var r := rs.randf_range(3.0, 5.5)
		for p in ts:
			var e := Vector2(p - at).length(); var i: int = p.y * Dig.W + p.x
			if e < r + rs.randf_range(-1.2, 0.8) and e > 0.8 and not cut.has(str(i)) and not DigGen.wet(int(d.gen.floor_[i])): thorns[i] = 2 if e < r * 0.6 else 1
	for q in grown: if int(d.gen.mat[int(q)]) == DigGen.OPEN: thorns[int(q)] = 1
func _near_heart(i: int) -> bool: return hearts.any(func(h): return Vector2(int(h.i) % Dig.W - i % Dig.W, int(h.i) / Dig.W - i / Dig.W).length() < 15.0)
func _creep(n: int) -> void:
	## They grow by a few tiles, into whatever is open, dark and bare beside them.
	var ks := thorns.keys(); if ks.is_empty(): return
	for q in n:
		var i: int = ks[randi() % ks.size()]; var j: int = i + [1, -1, Dig.W, -Dig.W][randi() % 4]
		if thorns.has(j) or int(d.gen.mat[j]) != DigGen.OPEN or d.known[int(d.gen.cav[j])] == 0 or int(d.gen.floor_[j]) >= DigGen.F_PLANK or not _near_heart(j): continue
		var tl := Vector2i(j % Dig.W, j / Dig.W)
		if d.build.lit(tl) or (w.player != null and d.on() and d.crew().any(func(p): return Vector2(Dig.t_of(p) - tl).length() < 3.0)): continue
		thorns[j] = 1; st.get_or_add("grown", {})[str(j)] = 1; (st.get("cut", {}) as Dictionary).erase(str(j))
func _grow_away() -> void:
	## What they did while you were gone: a little for every day.
	var days := clampf(DigBuild.now() - float(st.get("seen", DigBuild.now())), 0.0, 4.0); _creep(int(days * 90.0)); st["seen"] = DigBuild.now()
func _bramble(dt: float, p: Vector2i) -> void:
	grow_t -= dt
	if grow_t <= 0.0: grow_t = 9.0; if Net.mine(): _creep(5); st["seen"] = DigBuild.now()      # (playing together, they grow in the game that runs the layer)
	if thorns.has(p.y * Dig.W + p.x): pace = 0.5; _harm(0.022, w.player.position + Vector2(0, 5), 0.9); _tell("bramble", "Brambles! Cut them with any blow. They grow back until you cut out the red heart.")
func cut(from: Vector2, dir: Vector2, reach: float, half: float) -> bool:
	## A blow, with whatever is in hand: thorns, their hearts, the mother of spores and ghosts are hit by it.
	var hit := false; var inside := func(at: Vector2, r: float) -> bool: var v := at - from; return v.length() <= reach + r and (v.length() < 12.0 or absf(dir.angle_to(v)) <= half + 0.2)
	if kind == "bramble":
		for i in thorns.keys():
			var at := at_(i)
			if absf(at.x - from.x) > 60.0 or absf(at.y - from.y) > 60.0 or not inside.call(at, 9.0): continue
			_unthorn(i); hit = true; w.puff(at, 3, Color("3f7a46"), 8.0, 0.35); if randf() < 0.10: w.drop_item("fiber", at, {}, true)
		for h in hearts:
			var at := at_(h.i) + Vector2(0, -8)
			if not inside.call(at, 14.0) or t < float(h.get("wait", 0.0)): continue
			h["wait"] = t + 0.18; h.hp -= 1; h["flash"] = 1.0; hit = true; Sfx.play("hit", 0.5); w.puff(at, 5, Color("e05a5a"), 10.0, 0.35)
			if h.hp <= 0: _heart_dies(h); break
	if kind == "spores":
		for c in clouds:
			if c.gone or not inside.call(c.at + Vector2(0, -10), 18.0) or t < float(c.get("wait", 0.0)): continue
			c["wait"] = t + 0.18; c.hp -= 1; c["flash"] = 1.0; hit = true; Sfx.play("hit", 0.5); w.puff(c.at + Vector2(0, -14), 5, Color("b48ad8"), 12.0, 0.4)
			if c.hp <= 0: _clear(c)
	for g in ghosts:
		if not inside.call(g.at, 12.0) or t < float(g.get("wait", 0.0)): continue
		g["wait"] = t + 0.2; g.hp -= 1; g["flash"] = 1.0; hit = true; g.at += (g.at - from).normalized() * 16.0; Sfx.play("hit", 0.6)
		if g.hp <= 0 and g.out <= 0.0: g.out = 0.4; w.puff(g.at, 9, Color("c8f0ff"), 14.0, 0.5); Sfx.play("blast_ice", 0.5); G.add_xp(4 * DigThemes.level(Dig.lv)); if randf() < 0.25: w.drop_item("dust", _floor_by(g.at), {}, true); if randf() < 0.08: w.drop_item("essence", _floor_by(g.at), {"b": G.ESS, "g": 2})
	if hit: Sfx.play("rustle", 0.4) if kind == "bramble" else null
	return hit
func _floor_by(at: Vector2) -> Vector2: var q := Dig.t_of(at); return at if not d.standing(q.x, q.y) else w.player.position
func _unthorn(i: int) -> void:
	thorns.erase(i); (st.get("grown", {}) as Dictionary).erase(str(i)); st.get_or_add("cut", {})[str(i)] = 1
func _heart_dies(h: Dictionary) -> void:
	hearts.erase(h); st.get_or_add("dead", []).append(int(h.k)); var at := at_(h.i); Sfx.play("c_die", 0.9); w.puff(at, 14, Color("c84a4a"), 20.0, 0.6); w.shake = maxf(w.shake, 2.0); G.teach(0.03); w.drop_item("resin", at, {}, true); w.drop_item("resin", at + Vector2(6, 2), {}, true); w.drop_item("essence", at, {"b": G.ESS, "g": 2})
	for i in thorns.keys(): if at_(i).distance_to(at) < 15.0 * 16.0 and not _near_heart(i): _unthorn(i); if at_(i).distance_to(at) < 180.0: w.puff(at_(i), 1, Color("6a5a3a"), 5.0, 0.6)
	G.toast.emit("The heart is gone, and its brambles with it.", "leaf")

# ------------------------------------------------------------------ the Amber Barrows: wasps
func _nest_of(tl: Vector2i) -> int:
	## Which nest a tile of comb belongs to: its number, or -1.
	var best := -1; var bd := 5.0
	for k in d.gen.marks.size():
		var m: Dictionary = d.gen.marks[k]; if String(m.kind) == "nest" and Vector2((m.at as Vector2i) - tl).length() < bd: bd = Vector2((m.at as Vector2i) - tl).length(); best = k
	return best
func _asleep(k: int) -> bool: return (st.get("smoked", []) as Array).has(k)
var buzz_t := 0.0; var near_nest := -1; var angry := {}
func _wasps(dt: float) -> void:
	buzz_t -= dt; if buzz_t > 0.0: return
	buzz_t = 0.4; near_nest = -1; var bd := 58.0
	for k in d.gen.marks.size():
		var at := Dig.p_of(d.gen.marks[k].at); var e := at.distance_to(w.player.position)
		if e > 170.0 or _asleep(k) or angry.has(k) or int(d.gen.stuff[(d.gen.marks[k].at as Vector2i).y * Dig.W + (d.gen.marks[k].at as Vector2i).x]) != DigGen.NEST: continue
		if randf() < 0.22: Sfx.src = at; Sfx.play("v_bug", 0.35, 0.2); Sfx.src = Vector2.INF
		if e < bd: bd = e; near_nest = k
	if near_nest >= 0: _tell("wasps", "A wasps' nest is in this wall. Smoke it before you dig: stand close and press %s." % G.key_name("interact"))
func _nest_broken(tl: Vector2i) -> void:
	var k := _nest_of(tl); var at := Dig.p_of(tl); w.drop_item("resin", at, {}, true); w.drop_item("food", at + Vector2(4, 2), {}, true)
	if k < 0 or _asleep(k) or angry.has(k): return
	angry[k] = 1; Sfx.play("foe_zip", 1.0); w.shake = maxf(w.shake, 2.0); G.toast.emit("You dug into a wasps' nest!", "paw"); st.get_or_add("smoked", []).append(k)
	for i in 3 + mini(2, d.life.out_at(at) - 1):
		var inst := G.make_inst("foe_hornet", d.level_at(at), 1.0); inst.v = 0; inst.mods = []; inst["party"] = 930000 + k; inst["roams"] = 1; inst["rush"] = true; var o = w.spawn_creature(inst, at + Vector2.from_angle(randf() * TAU) * 7.0)
		if o != null: o.aggro = true; o.state = Creature.S_CHASE; o.cd = 0.5 + i * 0.25
func near() -> Dictionary:
	## What the interact key does here.
	if kind == "wasps" and near_nest >= 0: var k := near_nest; return {"pos": Dig.p_of(d.gen.marks[k].at), "r": 60.0, "text": "Smoke the wasps' nest", "cb": _smoke.bind(k)}
	return {}
func _smoke(k: int) -> void:
	st.get_or_add("smoked", []).append(k); near_nest = -1; Sfx.play("bellows", 1.0); var at := Dig.p_of(d.gen.marks[k].at)
	for q in 4: w.puff(at.lerp(w.player.position, q * 0.22) + Vector2(0, -6), 5, Color("c8c0b8"), 12.0, 1.1)
	G.toast.emit("The wasps are asleep. You can dig the nest out now.", "leaf")

# ------------------------------------------------------------------ the Glowcap Deep: spores
var clouds: Array = []            # {c, at (its mother), hp, gone, k (how thick, 1 to 0)}
var cloud_n := -1
func _spores(dt: float, p: Vector2i) -> void:
	if cloud_n != Dig.st().caves.size():
		cloud_n = Dig.st().caves.size()
		for c in d.gen.caves:
			if c.has("cloud") and c.known and not clouds.any(func(q): return q.c == c) and not (st.get("clear", []) as Array).has(int(c.id)):
				var m: Array = c.get("mother", []); var at := Dig.p_of(Vector2i(int(m[1]), int(m[2]))) if m.size() == 3 else Dig.p_of(Vector2i(c.at)); clouds.append({"c": c, "at": at, "hp": 6, "gone": false, "k": 1.0})
	var cav_ := int(d.gen.cav[p.y * Dig.W + p.x]); var in_ := false
	for c in clouds:
		if c.gone: c.k = maxf(0.0, c.k - dt * 0.3)
		elif int(c.c.id) == cav_: in_ = true
	clouds = clouds.filter(func(c): return c.k > 0.0)
	meter = clampf(meter - dt / 30.0, 0.0, 1.0) if in_ else minf(1.0, meter + dt / 4.0)
	if in_ and meter <= 0.0: _harm(0.05, w.player.position, 0.9); pace = 0.8
func _clear(c: Dictionary) -> void:
	c.gone = true; st.get_or_add("clear", []).append(int(c.c.id)); Sfx.play("c_die", 1.0); w.shake = maxf(w.shake, 3.0); w.puff(c.at + Vector2(0, -12), 18, Color("c8a0e8"), 30.0, 0.9); G.teach(0.04); w.drop_item("essence", c.at + Vector2(0, 8), {"b": G.ESS, "g": 3}); w.drop_item("mushroom", c.at + Vector2(6, 8), {}, true); G.toast.emit("The spores are clearing.", "leaf")

# ------------------------------------------------------------------ the Broken Steppe: the ground shakes
var quake_t := 40.0; var falls: Array = []      # stones on their way down: {at, t (until it lands), v}
func held(at: Vector2, r := 5.2) -> bool:
	## Whether a beam holds the roof here.
	var c := Dig.t_of(at)
	for k in Dig.st().put: if String(Dig.st().put[k]) == "beam" and Vector2(int(k) % Dig.W - c.x, int(k) / Dig.W - c.y).length() <= r: return true
	return false
func _quake(dt: float) -> void:
	var at: Vector2 = w.player.position; var run := Net.mine(); if run: quake_t -= dt      # (playing together, it shakes for everybody down here at once)
	if quake_t <= 0.0:
		quake_t = randf_range(48.0, 88.0); var all: Array = d.crew().filter(func(p): return (Vector2(Dig.t_of(p)) - Vector2(DigGen.MID)).length() >= 15.0)
		if all.is_empty() or w.boss != null and is_instance_valid(w.boss): return
		w.shake = maxf(w.shake, 7.0); Sfx.play("thud", 1.0); Sfx.play("cave_in", 0.5); _tell("quake", QUAKE); Net.air_on(Net.WORLD)
		for p in all:
			if p != at: Net.show("dquake", p, [])
			for k in 5 + mini(4, d.life.out_at(p)):
				var q: Vector2 = p + (Vector2.ZERO if k == 0 else Vector2.from_angle(randf() * TAU) * randf_range(26.0, 104.0)) + w.player.vel * 0.35 * float(k % 3 == 0 and p == at); var tl := Dig.t_of(q)
				if not d.standing(tl.x, tl.y) and not held(q): falls.append({"at": q, "t": 0.95 + k * 0.13, "v": k % 2, "all": 0.95 + k * 0.13}); Net.show("dfall", q, [0.95 + k * 0.13, k % 2])
		Net.air_off()
	for f in falls:
		f.t -= dt
		if f.t <= 0.0 and f.t > -9.0:
			f.t = -10.0; Sfx.src = f.at; Sfx.play("blast_earth", 0.7); Sfx.src = Vector2.INF; w.shake = maxf(w.shake, 2.5); w.puff(f.at, 7, Color("9a8a72"), 16.0, 0.5); DigChips.burst(w, f.at, Vector2.ZERO, Dig.paint(2), 9, true)
			if at.distance_to(f.at) < 15.0: hurt_t = 0.0; _harm(0.15, f.at, 0.4)
			if not run: continue
			for o in w.creatures: if is_instance_valid(o) and o.position.distance_to(f.at) < 16.0: o.take_hit(30.0 * (1.0 + 0.4 * d.level_at(at)), Vector2.ZERO, false)
			if randf() < 0.3: w.drop_item("stone" if randf() < 0.7 else "flint", f.at, {}, true)
	falls = falls.filter(func(f): return f.t > -9.0)

# ------------------------------------------------------------------ the Buried City: sand
var slides: Array = []            # [tile that is open, when the sand beside it lets go]
var sand_t := 0.0; var trickle: Array = []
func _sand(dt: float) -> void:
	sand_t -= dt
	if sand_t <= 0.0:                                                # now and then a place beside you that is not held begins to run
		sand_t = 0.8; var c := me(); trickle.clear()
		for k in 26:
			var q := c + Vector2i(randi_range(-11, 11), randi_range(-8, 8))
			if _loose_by(q) >= 0 and not slides.any(func(s): return int(s[0]) == q.y * Dig.W + q.x): slides.append([q.y * Dig.W + q.x, randf_range(1.6, 3.4)]); break
	for s in slides:
		s[1] -= dt
		if s[1] > 0.0: continue
		var tl := Vector2i(int(s[0]) % Dig.W, int(s[0]) / Dig.W); var from := _loose_by(tl)
		if from >= 0: _slide(from, tl)
	slides = slides.filter(func(s): return s[1] > 0.0)
func _loose_by(q: Vector2i) -> int:
	## The loose sand that could run into this tile: which tile it stands in, or -1. Only what was dug fills up again: no cavern, no floor somebody laid, nothing near a beam, and nothing with something standing in it.
	if not DigGen.inside(q.x, q.y): return -1
	var i := q.y * Dig.W + q.x
	if int(d.gen.mat[i]) != DigGen.OPEN or int(d.gen.cav[i]) != 0 or int(d.gen.floor_[i]) >= DigGen.F_PLANK and int(d.gen.floor_[i]) != DigGen.F_OWN or (w.solid[Dig.world_i(q.x, q.y)] & 2) != 0 or Dig.st().put.has(str(i)) or d.rails.has(q) or held(Dig.p_of(q), 4.2): return -1
	for o in [-Dig.W, 1, -1, Dig.W]: if int(d.gen.mat[i + o]) == DigGen.OWN: return i + o
	return -1
func _slide(from: int, to: Vector2i) -> void:
	var at := Dig.p_of(to); var here := to == me(); Sfx.src = at; Sfx.play("rustle", 0.7); Sfx.play("dig_soil", 0.6); Sfx.src = Vector2.INF; w.puff(at, 6, Color("e8d29a"), 14.0, 0.6)
	var s := int(d.gen.stuff[from]); d.open_up(from)
	if s > 0: d._give(at, DigGen.OWN, s)
	if here:                                                         # on top of you: it throws you about, and lies at your feet
		w.shake = maxf(w.shake, 3.0); w.player.snare_t = maxf(w.player.snare_t, 0.5); hurt_t = 0.0; _harm(0.05, at_(from), 0.5); _tell("sand", "Loose sand runs into open tunnels. Support Beams hold it back all around them.")
	else: wall_up(to.y * Dig.W + to.x, DigGen.OWN)

# ------------------------------------------------------------------ the Bone Fields: what is in the dark
var ghosts: Array = []; var dark_t := 0.0; var lit_t := 0.0; var in_light := true
func _ghosts(dt: float, p: Vector2i) -> void:
	lit_t -= dt
	if lit_t <= 0.0: lit_t = 0.3; in_light = d.build.lit(p) or (Vector2(p) - Vector2(DigGen.MID)).length() < 12.0
	dark_t = 0.0 if in_light else dark_t + dt
	if dark_t > 16.0 and ghosts.size() < mini(3, 1 + d.life.out_at(w.player.position) / 2) and not (w.boss != null and is_instance_valid(w.boss)):
		dark_t = 5.0; ghosts.append({"at": w.player.position + Vector2.from_angle(randf() * TAU) * 150.0, "hp": 2, "out": 0.0, "t": randf() * 9.0, "in": 0.0}); Sfx.play("v_ghost", 0.8); _tell("ghosts", "Something comes out of the dark if you stay in it. Put up a torch, or hit it.")
	for g in ghosts:
		if g.get("l") == null or not is_instance_valid(g.l): g["l"] = Lighting.spot(w.light_root, "glowshroom", g.at, 0.9, Color(0.55, 0.80, 1.0))      # it gives off a little light of its own
		(g.l as Node2D).position = g.at + Vector2(0, -8); g.l.visible = g.out <= 0.0
		g.t += dt; g["in"] = minf(1.0, float(g["in"]) + dt); g["flash"] = maxf(0.0, float(g.get("flash", 0.0)) - dt * 5.0)
		if g.out > 0.0: g.out = maxf(0.001, g.out - dt); continue
		var to: Vector2 = w.player.position - g.at; var gt := Dig.t_of(g.at)
		if int(g.t * 4.0) != int((g.t - dt) * 4.0) and d.build.lit(gt): g["shy"] = 2.2
		g["shy"] = maxf(0.0, float(g.get("shy", 0.0)) - dt); var v := to.normalized() * (31.0 + 3.0 * Dig.lv) if g.shy <= 0.0 else -to.normalized() * 46.0
		g.at += (v + to.orthogonal().normalized() * sin(g.t * 2.3) * 16.0) * dt
		if to.length() < 13.0 and g.shy <= 0.0 and not w.player.dead: hurt_t = 0.0; _harm(0.10, g.at, 0.4); w.player.chill_t = maxf(w.player.chill_t, 1.4); g.shy = 1.6; Sfx.play("foe_chill", 0.8)
		if to.length() > 300.0 or (in_light and g.shy > 0.0 and to.length() > 90.0): g.out = 0.5
	for g in ghosts: if g.out > 0.0 and g.out <= 0.002: _snuff(g)
	ghosts = ghosts.filter(func(g): return g.out <= 0.0 or g.out > 0.002)
func _snuff(g: Dictionary) -> void: if g.get("l") != null and is_instance_valid(g.l): g.l.queue_free()

# ------------------------------------------------------------------ the Crystal Halls: lightning
var bolts: Array = []; var bolt_t := 3.0
func _lightning(dt: float) -> void:
	var pp: Vector2 = w.player.position; var run := Net.mine(); if run: bolt_t -= dt
	if bolt_t <= 0.0:
		var all := d.crew(); var by: Vector2 = all[randi() % all.size()]; bolt_t = randf_range(2.6, 4.2) / all.size()
		for c in d.gen.caves:
			if not c.known or not c.has("sparks") or (c.sparks as Array).size() < 2 or Dig.p_of(Vector2i(c.at)).distance_to(by) > 240.0: continue
			var S: Array = c.sparks; var a: Vector2i = S[randi() % S.size()]; var best := Vector2i(-1, -1); var bs := 1e9
			for q in S:                                                # to the one that brings the bolt nearest to you, more or less
				if q == a: continue
				var near_ := Geometry2D.get_closest_point_to_segment(by, Dig.p_of(a), Dig.p_of(q)).distance_to(by) + randf() * 60.0; if near_ < bs: bs = near_; best = q
			if best.x < 0: continue
			var rod := _rod_by(a); var to := Dig.p_of(best) + Vector2(0, -12) if rod < 0 else at_(rod) + Vector2(0, -34); bolts.append({"a": Dig.p_of(a) + Vector2(0, -12), "b": to, "t": 0.85, "rod": rod >= 0, "s": randi() % 9999}); Net.air_on(Net.WORLD); Net.show("dbolt", bolts[-1].a, [to, rod >= 0, bolts[-1].s]); Sfx.src = Dig.p_of(a); Sfx.play("gather_storm", 0.6); Sfx.src = Vector2.INF; Net.air_off(); break
	for b in bolts:
		var was: float = b.t; b.t -= dt
		if was > 0.0 and b.t <= 0.0:
			Sfx.src = b.b; Sfx.play("blast_storm", 0.8); Sfx.src = Vector2.INF; w.shake = maxf(w.shake, 2.0); var foot := Vector2(0, 10)
			if not b.rod and Geometry2D.get_closest_point_to_segment(pp, b.a + foot, b.b + foot).distance_to(pp) < 12.0: hurt_t = 0.0; _harm(0.17, pp + Vector2(0, 3), 0.4)
			if run: for o in w.creatures: if is_instance_valid(o) and Geometry2D.get_closest_point_to_segment(o.position, b.a + foot, b.b + foot).distance_to(o.position) < 13.0: o.take_hit(36.0 * (1.0 + 0.4 * d.level_at(pp)), Vector2.ZERO, false)
	bolts = bolts.filter(func(b): return b.t > -0.28)
func _rod_by(a: Vector2i) -> int:
	for k in Dig.st().put: if String(Dig.st().put[k]) == "rod" and Vector2(int(k) % Dig.W - a.x, int(k) / Dig.W - a.y).length() <= 9.0: return int(k)
	return -1

# ------------------------------------------------------------------ the Frozen Deep: cold
var heat_t := 0.0; var heat := 0.0
func _cold(dt: float, p: Vector2i) -> void:
	heat_t -= dt
	if heat_t <= 0.0: heat_t = 0.35; heat = _heat_at(p)
	if heat > 0.0: meter = minf(1.0, meter + dt * heat)
	else: meter = maxf(0.0, meter - dt / 80.0)
	if meter < 0.3: _tell("cold", "You're getting cold. Stand by a fire to warm up: a Campfire is best, and a torch helps.")
	if meter <= 0.0: _harm(0.045, w.player.position, 1.1); pace = 0.82
func _heat_at(p: Vector2i) -> float:
	## How fast you warm up here: a fire of your own, one that burns in a camp, or the landing.
	if (Vector2(p) - Vector2(DigGen.MID)).length() < 9.0: return 0.4
	var best := 0.0
	for k in Dig.st().put:
		var h: Array = {"torch": [2.6, 0.10], "campfire": [5.0, 0.34], "brazier": [3.6, 0.22], "bonfire": [6.0, 0.4]}.get(String(Dig.st().put[k]), [0.0, 0.0]); if Vector2(int(k) % Dig.W - p.x, int(k) / Dig.W - p.y).length() <= float(h[0]): best = maxf(best, float(h[1]))
	for c in d.gen.caves:
		if not c.known or (c.at as Vector2).distance_to(Vector2(p)) > 8.0 + maxf(c.r.x, c.r.y): continue
		for q in c.props: if String(q[0]) in ["bonfire", "campfire", "brazier", "torch", "yd_tundra_brazier", "sconce", "try_pot"] and Vector2(int(q[1]) - p.x, int(q[2]) - p.y).length() <= (5.0 if String(q[0]) in ["bonfire", "campfire"] else 2.8) and not DigBuild.gone(Dig.world_i(int(q[1]), int(q[2]))): best = maxf(best, 0.3)
	return best

# ------------------------------------------------------------------ the picture
func _cell(ci: CanvasItem, row: int, col: int, at: Vector2, tint := Color.WHITE, flip := false) -> void:
	ci.draw_set_transform(at, 0.0, Vector2(-1 if flip else 1, 1)); ci.draw_texture_rect_region(sheet, Rect2(-20, -36, 40, 40), Rect2(col * CELL, row * CELL, CELL, CELL), tint); ci.draw_set_transform(Vector2.ZERO)
func _view() -> Rect2: var v := get_viewport().get_visible_rect().size / maxf(0.5, w.cam.zoom.x); return Rect2(w.cam.get_screen_center_position() - v * 0.56, v * 1.12)
func _mist(ci: CanvasItem, at: Vector2, r: Vector2, col: Color) -> void: ci.draw_texture_rect(w.lighting.halo_tex, Rect2(at - r, r * 2.0), false, col)
func _draw() -> void:
	## What lies on the ground, under whoever walks there.
	if w == null or not d.on(): return
	var v := _view()
	if kind == "bramble":
		for i in thorns:
			var at := at_(i)
			if v.has_point(at): var h := absi(hash([i, 7])); _cell(self, 0, (4 + h % 6) if int(thorns[i]) > 1 else h % 4, at + Vector2(h % 5 - 2, 6), Color.WHITE, h % 2 == 0)
	for f in falls: var k := 1.0 - clampf(f.t / f.all, 0.0, 1.0); draw_set_transform(f.at, 0.0, Vector2(1, 0.55)); draw_circle(Vector2.ZERO, 5.0 + 9.0 * k, Color(0.05, 0.03, 0.08, 0.25 + 0.35 * k)); draw_set_transform(Vector2.ZERO)
	for s in slides:
		var at := at_(int(s[0]))
		if v.has_point(at) and s[1] < 1.4: for q in 3: draw_rect(Rect2((at + Vector2(-6 + q * 5 + sin(t * 9.0 + q) * 1.5, -8 + fposmod(t * 26.0 + q * 5.0, 14.0))).round(), Vector2(1, 2)), Color("f0dca8"))
	for i in leaks:
		if not warn.has(i): continue
		var at := at_(i); var h := absi(hash([i, 3])); var u := fposmod(t * 0.5 + (h % 100) * 0.01, 1.0)
		match kind:
			"lava": _mist(self, at, Vector2(19, 19), Color(1.0, 0.42, 0.10, (0.30 if int(warn[i]) == 1 else 0.15) + 0.07 * sin(t * 2.0 + h % 9)))
			"water": if h % 3 == 0: draw_rect(Rect2((at + Vector2(h % 11 - 5, -7.0 + u * 13.0)).round(), Vector2(1, 2)), Color(0.55, 0.85, 1.0, 0.9 * (1.0 - u)))
			"gas": if h % 3 == 0: draw_circle(at + Vector2(h % 9 - 4 + sin(t + h) * 2.0, -u * 12.0), 1.5 + u * 2.5, Color(0.66, 0.85, 0.35, 0.34 * (1.0 - u)))

class Top extends Node2D:
	## What stands up or hangs in the air: hearts, ghosts, clouds, falling stones, bolts, and how much air or warmth you have left.
	var o: DigDanger
	func _draw() -> void:
		if o.w == null or not o.d.on(): return
		var v := o._view(); var t := o.t
		for h in o.hearts:
			var at := o.at_(h.i) + Vector2(0, 7)
			if v.has_point(at): h["flash"] = maxf(0.0, float(h.get("flash", 0.0)) - 0.08); draw_circle(at + Vector2(0, -12), 17.0 + sin(t * 3.0) * 2.0, Color(1.0, 0.25, 0.25, 0.07)); o._cell(self, 1, int(t * 3.4) % 4, at, Color.WHITE.lerp(Color(3, 3, 3), h.flash))
		for c in o.clouds:
			if not v.grow(180).has_point(c.at): continue
			var tx := DB.prop_tex("dg_mother"); c["flash"] = maxf(0.0, float(c.get("flash", 0.0)) - 0.08)
			if not c.gone: draw_texture(tx, c.at + Vector2(-22, -38), Color.WHITE.lerp(Color(2.4, 2.4, 2.4), c.flash))
			var ts: Array = c.c.tiles
			for q in range(0, ts.size(), 3):
				var p: Vector2i = ts[q]; var h := absi(hash([p.x, p.y])); var a := Dig.p_of(p) + Vector2(sin(t * 0.4 + h % 9) * 9.0, cos(t * 0.33 + h % 7) * 6.0 - 6.0)
				if v.has_point(a): o._mist(self, a, Vector2(34 + h % 14, 26 + h % 10), Color(0.84, 0.56, 1.0, 0.21 * c.k)); if h % 5 == 0: draw_rect(Rect2((a + Vector2(0, -fposmod(t * 7.0 + h % 20, 20.0))).round(), Vector2.ONE), Color(0.92, 0.80, 1.0, 0.8 * c.k))
		for i in o.cells:
			if o.cells[i][1] == "gas":
				var at := o.at_(i); if v.has_point(at): var h := absi(hash([i, 5])); o._mist(self, at + Vector2(sin(t * 0.9 + h % 9) * 6.0, -6.0 + cos(t * 0.7 + h % 7) * 5.0), Vector2(20 + h % 9, 16 + h % 7), Color(0.60, 0.80, 0.24, clampf(float(o.cells[i][0]) * 0.13, 0.0, 0.24))); if h % 9 == 0: draw_rect(Rect2((at + Vector2(h % 13 - 6, -fposmod(t * 6.0 + h % 22, 22.0))).round(), Vector2.ONE), Color(0.86, 1.0, 0.5, 0.7))
		if Net.on:                                                          # what is after a friend, too
			for id in Net.here():
				var gh = Net.peers[id].av.get("gh")
				if gh is PackedVector2Array: for k in mini(4, gh.size()): var ga: Vector2 = gh[k]; draw_circle(ga + Vector2(0, -8), 15.0, Color(0.6, 0.85, 1.0, 0.07)); o._cell(self, 2, int(t * 5.0 + k) % 4, ga + Vector2(0, 8 + sin(t * 3.0 + k) * 2.0), Color(1, 1, 1, 0.8), ga.x > (Net.peers[id].av.p as Vector2).x)
		for g in o.ghosts: var a: float = float(g["in"]) * (0.85 if g.out <= 0.0 else g.out * 2.0); draw_circle(g.at + Vector2(0, -8), 15.0, Color(0.6, 0.85, 1.0, 0.08 * a)); o._cell(self, 2, int(g.t * 5.0) % 4, g.at + Vector2(0, 8 + sin(g.t * 3.0) * 2.0), Color(1, 1, 1, a).lerp(Color(3, 3, 3, a), g.flash), g.at.x > o.w.player.position.x)
		for f in o.falls: if f.t < 0.42: o._cell(self, 3, int(f.v), f.at + Vector2(0, 6.0 - f.t * 420.0))
		for b in o.bolts:
			var A: Vector2 = b.a; var B: Vector2 = b.b
			if b.t > 0.0: var k: float = 1.0 - b.t / 0.85; draw_line(A, B, Color(0.75, 0.85, 1.0, 0.18 + 0.34 * k), 1.0); draw_circle(A, 3.0 + 5.0 * k, Color(0.8, 0.9, 1.0, 0.16 + 0.3 * k)); draw_circle(B, 2.0 + 4.0 * k, Color(0.8, 0.9, 1.0, 0.16 + 0.3 * k))
			else:
				var rs := RandomNumberGenerator.new(); rs.seed = int(b.s) + int(b.t * -30.0); var last := A; var n := int(A.distance_to(B) / 13.0) + 2; var side := (B - A).orthogonal().normalized(); var al: float = clampf(1.0 + b.t / 0.28, 0.0, 1.0)
				for k in range(1, n + 1): var q := A.lerp(B, float(k) / n) + side * (rs.randf_range(-7.0, 7.0) if k < n else 0.0); draw_line(last, q, Color(0.55, 0.65, 1.0, 0.5 * al), 5.0); draw_line(last, q, Color(1, 1, 1, al), 1.6); last = q
		if o.kind == "wasps":
			for k in o.d.gen.marks.size():
				var at := Dig.p_of(o.d.gen.marks[k].at)
				if v.has_point(at) and not o._asleep(k) and at.distance_to(o.w.player.position) < 170.0: for q in 3: var a := t * (2.0 + q * 0.6) + q * 2.1 + k; o._cell(self, 4, int(t * 20.0 + q) % 2, at + Vector2(cos(a) * (9.0 + q * 3.0), sin(a * 1.3) * 6.0 + 12.0), Color.WHITE, cos(a + 1.5) < 0.0)
		if o.meter < 0.985 and o.kind in ["spores", "cold"]:
			var p: Vector2 = (o.w.player.position + Vector2(-14, -44)).round(); var full := o.meter; var col := (Color("9af0e0") if o.kind == "spores" else Color("ffb45a")) if full > 0.3 or fposmod(t, 0.5) < 0.3 else Color("ff6a5a")
			draw_rect(Rect2(p, Vector2(28, 5)), Color("1a1220")); draw_rect(Rect2(p + Vector2(1, 1), Vector2(26, 3)), Color("3a3040")); draw_rect(Rect2(p + Vector2(1, 1), Vector2(roundf(26.0 * full), 3)), col); draw_rect(Rect2(p + Vector2(1, 1), Vector2(roundf(26.0 * full), 1)), col.lightened(0.35))
