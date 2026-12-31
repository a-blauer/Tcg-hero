# --- digging the way a person does: walks at the wall, swings only while there is something to swing at, stops when it is gone, picks up what fell out
var aim_ := 0.0
func dig_go(wps: Array, secs := 9.0, stop_at := "") -> void:
	var t := 0.0; var i := 0; var idle := 0.0; p.tools_out = true; aim_ = ((wps[0] as Vector2) - p.position).angle(); var was := false
	while t < secs and i < wps.size():
		await phys(); t += 1.0 / 60.0; var v: Vector2 = (wps[i] as Vector2) - p.position
		if v.length() < 5.0: i += 1; continue
		var dir := v.normalized(); aim_ = rotate_toward(aim_, dir.angle(), 9.0 / 60.0); p.auto_aim = Vector2.from_angle(aim_); var tiles: Array = d.along(p.position, dir); var any: bool = not tiles.is_empty() and d.breaks(tiles[0])
		if any:
			idle = 0.0; keys(dir if tiles[0] != null and p.position.distance_to(Dig.p_of(tiles[0])) > 13.0 else Vector2.ZERO)
			if not was: was = true; await wait(0.05)
			if p.state == Player.MOVE and p.buffered <= 0.0: p.buffered = 0.16; p.press_age = 0.0
		else:
			if was: ev("through"); was = false
			idle += 1.0 / 60.0; p.buffered = 0.0; keys(dir if idle > 0.07 else Vector2.ZERO)
	keys(Vector2.ZERO); p.buffered = 0.0; p.held_on = false
func P(x: float, y: float) -> Vector2: return Dig.p_of(Vector2i(int(floor(x)), int(floor(y)))) + Vector2(fposmod(x, 1.0), fposmod(y, 1.0)) * 16.0
func cave(kind: String, k := 0) -> Dictionary:
	var l: Array = d.gen.caves.filter(func(c): return String(c.kind) == kind); l.sort_custom(func(a, b): return (a.tiles as Array).size() > (b.tiles as Array).size()); return l[mini(k, l.size() - 1)] if not l.is_empty() else {}
func dig_out(a: Vector2i, b: Vector2i) -> void:
	for yy in range(a.y, b.y + 1): for xx in range(a.x, b.x + 1): if d.gen.mat[yy * Dig.W + xx] != 0: d.gen.mat[yy * Dig.W + xx] = 1; d.gen.stuff[yy * Dig.W + xx] = 0; d.break_tile(Vector2i(xx, yy))
func dress_up(zone: String, set_i: int, lvl: int) -> void:
	G.state.player.level = lvl; G.state.player["equip"] = {}
	for sl in ["head", "body", "hands", "feet"]: G.state.player.equip[sl] = DB.zone_armor_id(zone, set_i, sl)
	G.recalc(); p.refresh_weapon()
func left_of(c: Dictionary) -> Vector2i:
	## The tile of open floor farthest to the left, near the middle row of a cavern.
	var best := Vector2i(c.at); var W_ := Dig.W
	for i in c.tiles: var q: Vector2i = i if i is Vector2i else Vector2i(int(i) % W_, int(i) / W_); if absi(q.y - int(Vector2i(c.at).y)) <= 2 and q.x < best.x: best = q
	return best
func run(k) -> void:
	setup(k); G.state.time = DB.DAY_LEN * 0.5; G.state.player["tools"] = 4; G.state.player["cls"] = ""; G.state.journal = DB.JOURNAL.size(); w.enter_shop(false); main.cursor.self_modulate.a = 0.0; var M := DigGen.MID
	if want("stairs"):
		var hq: Vector2 = w.town.hatch_spot() if w.town.has_method("hatch_spot") else Vector2.ZERO; print("HARV hatch ", hq)
	d.go_down(); await wait(0.5); d.life.roam_t = 1e9; bare(); w.cam.zoom = Vector2(4.0 / 3.0, 4.0 / 3.0)
	if OS.get_environment("LIST") != "":
		for l in 12:
			d.turn_to(l); d.arrive(); await wait(0.2); var out := {}
			for c in d.gen.caves: out[String(c.kind)] = out.get(String(c.kind), []) + [(c.tiles as Array).size()]
			print("HARV caves ", l, " ", out)
		d.turn_to(0); d.arrive(); await wait(0.2)
	if want("dig1"):
		dress_up("meadow", 1, 12); p.auto_aim = Vector2.RIGHT; var y := M.y + 2; var x0 := M.x + 12
		dig_out(Vector2i(M.x + 5, y), Vector2i(x0, y)); dig_out(Vector2i(x0 - 3, y - 1), Vector2i(x0 - 2, y - 1))
		for q in 3: d.build._stand("torch", Vector2i(M.x + 7 + q * 4, y - (0 if q < 2 else 1)))
		for yy in range(y - 6, y + 7): for xx in range(x0 + 1, x0 + 22): var j := yy * Dig.W + xx; if d.gen.mat[j] != 0: d.gen.mat[j] = 1; d.gen.stuff[j] = 0
		for q in [[3, 0, DigGen.ESS], [4, 0, DigGen.ESS], [5, -1, 2], [6, -1, DigGen.ESS_U], [7, -1, 2], [8, -2, DigGen.ESS_R], [9, -2, DigGen.ESS], [2, -3, 1], [3, -3, 1], [10, 1, 1], [11, 1, 1], [6, 3, DigGen.ESS], [12, -4, DigGen.ESS_U]]: d.gen.stuff[(y + int(q[1])) * Dig.W + x0 + int(q[0])] = int(q[2])
		for q in 4: d._changed(x0 + 2 + q * 6, y)
		w.cam.zoom = Vector2(2, 2); put(Dig.p_of(Vector2i(x0 - 3, y))); await wait(0.6); mark("dig1", true)
		await dig_go([P(x0 + 4, y), P(x0 + 5, y - 1), P(x0 + 7, y - 1), P(x0 + 8, y - 2), P(x0 + 11, y - 2)], 7.0); await wait(0.3); mark("dig1", false)
	for q in [["reveal", 0, "cavern"], ["reveal2", 5, "cavern"], ["reveal3", 10, "cavern"], ["reveal4", 6, "camp"], ["reveal5", 1, "camp"]]:
		if not want(String(q[0])): continue
		d.turn_to(int(q[1])); d.arrive(); await wait(0.3); d.life.roam_t = 1e9; bare(); d.mark.modulate.a = 1.0; var c := cave(String(q[2]))
		if c.is_empty(): c = cave("camp")
		if c.is_empty(): continue
		dress_up("meadow", 1, 14); p.auto_aim = Vector2.RIGHT; var a := left_of(c); print("HARV cave at ", c.at, " left ", a, " size ", (c.tiles as Array).size())
		dig_out(Vector2i(a.x - 9, a.y), Vector2i(a.x - 4, a.y)); d.build._stand("torch", Vector2i(a.x - 7, a.y))
		for yy in range(a.y - 1, a.y + 2): for xx in range(a.x - 3, a.x): var j := yy * Dig.W + xx; if d.gen.mat[j] != 0: d.gen.mat[j] = 1; d.gen.stuff[j] = 0
		d._changed(a.x - 2, a.y); put(Dig.p_of(Vector2i(a.x - 5, a.y))); w.cam.zoom = Vector2.ONE; await wait(0.6); mark(String(q[0]), true)
		await dig_go([P(a.x + 2, a.y), P(a.x + 4, a.y)], 4.0); await wait(1.2); mark(String(q[0]), false)
	if want("garden"):
		d.turn_to(0); d.arrive(); await wait(0.2); d.life.roam_t = 1e9; bare(); dress_up("meadow", 1, 12); p.tools_out = true; d.mark.modulate.a = 0.0; w.cam.zoom = Vector2(4.0 / 3.0, 4.0 / 3.0)
		dig_out(Vector2i(M.x + 9, M.y - 3), Vector2i(M.x + 24, M.y + 6))
		for yy in range(M.y - 2, M.y + 6): for xx in range(M.x + 10, M.x + 24): var f := 23 if (yy - M.y) in [0, 3] else 6; d.lay(Vector2i(xx, yy), f); Dig.st().floor[str(yy * Dig.W + xx)] = f
		var b = d.build; var crops := ["woad", "berries", "marigold", "madder", "saffron", "pumpkin", "glowcap", "starfruit", "wheat", "lotus"]; var n := 0
		for yy in [-1, 1, 4]:
			for xx in range(0, 5): if n < 15: b.place("bed", M + Vector2i(11 + xx * 3, yy)); n += 1
		for q in Dig.st().beds: Dig.st().beds[q] = {"k": crops[int(q) % 10], "t": DigBuild.now() - 3.0}; b._bed_look(q)
		for q in [Vector2i(10, -2), Vector2i(16, -2), Vector2i(22, -2), Vector2i(10, 5), Vector2i(16, 5), Vector2i(22, 5)]: b._stand("lamp", M + q)
		put(P(M.x + 11, M.y + 2)); await wait(0.8); mark("garden", true); keys(Vector2.RIGHT); await wait(0.7); keys(Vector2.ZERO); b.pick_all(); await wait(0.5); keys(Vector2.RIGHT); await wait(0.8); keys(Vector2.ZERO); b.pick_all(); await wait(0.9); mark("garden", false)
	if want("rails"):
		d.turn_to(0); d.arrive(); await wait(0.2); d.life.roam_t = 1e9; bare(); dress_up("meadow", 1, 12); d.mark.modulate.a = 0.0; w.cam.zoom = Vector2(4.0 / 3.0, 4.0 / 3.0); var y2 := M.y + 9; var r = d.rails; dig_out(Vector2i(M.x - 14, y2), Vector2i(M.x + 39, y2 + 1))
		for xx in range(M.x - 13, M.x + 39): r.lay(Vector2i(xx, y2))
		for xx in range(M.x - 10, M.x + 38, 7): d.build._stand("torch", Vector2i(xx, y2 + 1))
		r.set_cart(M + Vector2i(-12, 9)); put(Dig.p_of(M + Vector2i(-11, 10))); await wait(0.5); r.board(int(r.carts()[-1].uid)); await wait(0.3); mark("rails", true); r.steer = Vector2.RIGHT; await wait(4.6); mark("rails", false); r.steer = Vector2.ZERO; r.step_out(); await wait(0.2)
	if want("lift"):
		d.turn_to(0); d.arrive(); await wait(0.2); bare(false); quiet(); put(Dig.p_of(M + Vector2i(4, -2))); var rd := DigLift.Ride.new(); rd.hud = hud; rd.to = 7; hud.add_child(rd); await wait(0.1); mark("lift", true); await wait(5.0); mark("lift", false)
	print("HARV done"); pk.get_tree().quit()
