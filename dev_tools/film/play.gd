func deck_cards(n := 18) -> Array:
	var out := []; var pool := ["thunder_ram", "gem_serpent", "ember_drake", "frost_lynx", "elder_morel", "storm_hawk", "lava_golem", "shard_lizard", "moss_wolf", "winter_elk", "sun_cobra", "maple_stag", "star_stag", "crystal_golem", "ice_golem", "thistle_boar", "prism_moth", "capling"]
	for i in n: out.append({"sp": pool[i % pool.size()], "v": [2, 3, 1, 4, 2, 3][i % 6], "mods": [], "lvl": 1, "art": 1000 + i * 37})
	return out
# --- the benches, played with the mouse: the pointer is on the screen and does all of it
const O := Vector2(40, 64)
var ww; var g; var nm_ := ""; var was_ := -1; var done_ := false; var scored := 0
func b(v: Vector2) -> Vector2: return O + v
func to(v: Vector2, secs := 0.3, bend := 0.08) -> void: await glide(b(v), secs, bend)
func st_(type: String, lvl: int) -> Dictionary: return {"uid": -92, "type": type, "lvl": lvl}
func open_(nm: String, st: Dictionary, j: Dictionary, from: Vector2, lead := 0.3) -> void:
	## Sets the bench out in the dark, with the pointer waiting at `from`; the scene is marked when the hand begins.
	j["can"] = func() -> bool: return true
	hud.open(WorkWindow.new(hud, st, j)); ww = hud.window; g = ww.game; nm_ = nm; was_ = -1; done_ = false; scored = 0; ww.streak = 4
	at = b(from); _send(at); await wait(lead)
	g.finished.connect(func(q: float): ev("%s finished %d" % [nm_, int(q * 100.0)])); mark(nm, true); look()
func look() -> void:
	## Notes when a step is done, when something is marked, and when the piece is finished.
	var me := nm_
	while is_instance_valid(g) and nm_ == me and scene_ == me:
		if g.step != was_: was_ = g.step; ev("%s step %d" % [me, was_])
		if g.scores.size() != scored: scored = g.scores.size(); ev("%s score %s %d" % [me, String(g.scores[-1][0]).replace(" ", "_"), int(float(g.scores[-1][1]) * 100.0)] if scored > 0 else "%s fresh" % me)
		if g.ending >= 0.0 and not done_: done_ = true; ev("%s done" % me)
		await frame()
func shut() -> void: mark(nm_, false); nm_ = ""; await frame(); hud.close_window(false); await wait(0.1)
func rest(n: int) -> void:
	## The hand at rest is never quite still.
	var q := at
	for i in n: _send(q + Vector2(sin(i * 0.21) * 1.6, cos(i * 0.17) * 1.2)); await frame()
func again() -> void: g = ww.game; was_ = -1; done_ = false; scored = 0
# ---------------------------------------------------------------- grinding the ink
func s_ink() -> void:
	var st := st_("ink_vat", 2); await open_("ink", st, Jobs.ink(st, "berries"), Vector2(262, 226)); await to(g.mull, 0.3); await press_(); var c: Vector2 = g.MID; var q: Vector2 = g.mull
	for i in 100:                                                   # round and round over what is still rough, tighter as there is less of it
		if g.step > 0: break
		var m := Vector2.ZERO; var near_ := 0; var best := 1e9; var first: Vector2 = c
		for k in g.grit:
			var d2: float = (k.p as Vector2).distance_to(c); if d2 < best: best = d2; first = k.p
			if d2 < 26.0: m += k.p; near_ += 1
		c = c.lerp(m / near_ if near_ > 0 else first, 0.3); var far := 0.0
		for k in g.grit: if (k.p as Vector2).distance_to(c) < 26.0: far = maxf(far, (k.p as Vector2).distance_to(c))
		var u := i / 30.0; var a := 0.7 + u * TAU * 2.2; var r := clampf(far * 0.62, 5.0, 14.0); var goal := c + Vector2(cos(a) * r * 1.2, sin(a) * r); q = q.lerp(goal, minf(1.0, 0.3 + i * 0.1)); _send(b(q)); await frame()
	await release_(); await to(g.KNIFE0 + Vector2(-6, 0), 0.3); await press_(); await to(Vector2(196, 150), 0.25)
	for i in 80:                                                    # the knife goes back and forth through the paste, then over to the jar
		if not is_instance_valid(g) or g.ending >= 0.0: break
		var goal: Vector2 = g.JAR
		if g.load < g.total0 * 0.5:
			for k in g.film.size(): if g.film[k] > 0.0: goal = g.SLAB.position + Vector2((k % g.GW) * g.C + 2, (k / g.GW) * g.C + 2); break
		_send(at + (b(goal) - at).limit_length(17.0)); await frame()
	await release_(); await rest(30); await shut()
# ---------------------------------------------------------------- the Cylinder Press
func s_press() -> void:
	var st := st_("card_press", 4); var n: int = DB.RUN * G.batch(st); var j := Jobs.print_run(st); j["uses"] = {"paper": n, "ink_c": 4, "ink_m": 4, "ink_y": 3, "ink_k": 2}; j["extra_of"] = {}; j["opts"] = {"cards": deck_cards().slice(0, n), "inks": ["ink_c", "ink_m", "ink_y", "ink_k"]}; print("HARV press prints ", n); j["make"] = func(_g: int) -> String: return "%d printed sheets, ready to cut" % n
	await open_("press", st, j, Vector2(262, 120)); await to(g.STACK.get_center() + Vector2(-4, 6), 0.27); await click(0.06); ev("press laid"); await to(g.handle() + Vector2(1, 1), 0.3, -0.12); await press_(); ev("press grab"); var a: float = g.ang; var sp := 0.0
	for i in 120:
		if g.u >= 1.0: break
		sp = move_toward(sp, 1.42 + 0.42 * sin(i * 0.15), 0.16); a += sp * TAU / 30.0; _send(b(g.HUB + Vector2.RIGHT.rotated(a) * (g.ARM + 1.5 * sin(i * 0.4)))); await frame()
	ev("press through"); await rest(4); await release_(); await rest(70); await shut()
# ---------------------------------------------------------------- the Die Cutter
func s_cut() -> void:
	var st := st_("card_cutter", 5); var n: int = DB.RUN * G.batch(st); var j := Jobs.cut_run(st); j["extra_of"] = {}; j["opts"] = {"stuff": "cards", "cards": deck_cards().slice(0, n)}; print("HARV cutter cuts ", n); j["make"] = func(_g: int) -> String: return "%d pristine cards" % n
	await open_("cut", st, j, Vector2(236, 214), 0.02)
	for k in g.n_sheets:
		if k == 0: g.from = g.DIE.position + Vector2(-13, 11)
		elif k == 1: g.from = g.DIE.position + Vector2(12, -10)
		elif k == 2: g.from = g.DIE.position + Vector2(-9, -12)
		else: g.from = g.DIE.position + Vector2(14, 6)
		while g.slide < 0.75: await frame()
		await to(g.from + Vector2(74, 40), 0.27); 
		while g.slide < 1.0: await frame()
		await press_(); var a := at; var d: Vector2 = g.DIE.position - g.pos
		for i in range(1, 12): var u := i / 11.0; var e := 1.0 - pow(1.0 - u, 2.4); _send(a + d * e + Vector2(d.y, -d.x) * 0.16 * sin(u * PI)); await frame()
		await release_(); ev("cut lined %d" % int(g.miss() * 10.0)); await to(g.knob() + Vector2(1, 1), 0.27, -0.1); await click(0.05); ev("cut pull %d" % k); var i2 := 0
		while g.cur == k and i2 < 40: i2 += 1; await frame()
	await rest(60); await shut()
# ---------------------------------------------------------------- the Rotary Press: the ink keys
func s_rotary() -> void:
	var st := st_("card_press", 5); var n0: int = DB.RUN * G.batch(st); var j := Jobs.print_run(st); j["uses"] = {"paper": n0, "ink_c": 8, "ink_m": 7, "ink_y": 7, "ink_k": 4}; j["extra_of"] = {}; j["opts"] = {"cards": deck_cards().slice(0, n0), "inks": ["ink_c", "ink_m", "ink_y", "ink_k"]}; print("HARV rotary prints ", n0); j["make"] = func(_g: int) -> String: return "%d printed sheets, ready to cut" % n0
	await open_("rotary", st, j, Vector2(76, 112), 0.02); g.wants = [0.62, 0.44, 0.78, 0.55]; g.goal = [0.4, 0.7, 0.5, 0.8]; g.keys = [0.12, 0.86, 0.2, 0.95]
	for i in 4:
		await to(g.key_at(i) + Vector2(1, 1), 0.2, 0.05); await press_(); var y0 := at.y; var y1: float = b(Vector2(0, g.SLOT_Y + g.SLOT_H - float(g.wants[i]) * g.SLOT_H)).y; var over_: float = (y1 - y0) * 0.09
		for k in range(1, 9): var u := k / 8.0; var e := 1.0 - pow(1.0 - u, 2.6); _send(Vector2(at.x, lerpf(y0, y1 + over_ * sin(u * PI), e))); await frame()
		_send(Vector2(at.x, y1)); await frame(); await release_(); ev("rotary key %d" % i)
	await to(g.knob(), 0.36, -0.08); await press_(); ev("rotary lever"); var y2 := at.y
	for k in range(1, 9): _send(Vector2(at.x, y2 + 14.0 * k / 8.0)); await frame()
	await release_()
	for n in 100:                                                   # it never stops: whichever ink has drifted furthest is nudged back
		if not is_instance_valid(g) or not is_instance_valid(ww): break
		g = ww.game; var worst := -1; var bad := 0.03
		for i in 4:
			var df := absf(float(g.keys[i]) - float(g.wants[i]))
			if df > bad: bad = df; worst = i
		if worst < 0: await frame(); continue
		await to(g.key_at(worst), 0.2, 0.05); g = ww.game; await press_()
		for k in 7: _send(Vector2(at.x, lerpf(at.y, b(Vector2(0, g.SLOT_Y + g.SLOT_H - float(g.wants[worst]) * g.SLOT_H)).y, 0.4))); await frame()
		await release_(); ev("rotary nudge %d" % worst)
		if fr() - scene_at > 260: break
	await shut()
# ---------------------------------------------------------------- the forge
func s_forge() -> void:
	var st := st_("craft_table", 1); var nx := DB.weapon("greatsword", 4); var stuff: Dictionary = (nx.cost as Dictionary).duplicate(); stuff.erase("gold"); print("HARV forge ", nx.name, " ", nx.cost); var j := {"title": String(nx.name), "game": "forge", "uses": stuff, "makes": {}, "own": true, "opts": {"kind": "blade", "type": "greatsword", "grade": 4}, "gives": "Materials you get back", "tiers": [{"s": "None"}, {"s": "%d%%" % int(DB.CRAFT_BACK[1] * 100)}, {"s": "%d%%" % int(DB.CRAFT_BACK[2] * 100)}], "make": func(_g: int) -> String: return String(nx.name)}
	await open_("forge", st, j, Vector2(150, 150)); mark("forge", false); await press_()
	while g.heat < 0.69: await frame()
	await release_()
	while g.ph == 0: await frame()
	await wait(0.2); mark("forge", true); look(); var n := 0
	for s0 in g.spots:
		var pc: Dictionary = g.pieces[g.shape]; await to(Vector2(float(pc.bx) + float(s0.t) * float(pc.L) + 3.0, 132 + (n % 2) * 5), 0.2, 0.1); await press_()
		while g.power < float(s0.want) - 0.028: _send(at + Vector2(0, -0.35)); await frame()
		await release_(); ev("forge strike %d" % n); n += 1; await rest(5)
	await rest(20); await shut()
# ---------------------------------------------------------------- the loom: the pedal that matches the row
func s_loom() -> void:
	var st := st_("mat_loom", 2); await open_("loom", st, Jobs.hand(st, Jobs.makes(st)), Vector2(214, 214), 0.05); g.dye = ["cloth_navy", "gold"]; g.set4 = g.TIES[1]; g.want = g.ORDERS[0].duplicate()
	for i in 8:
		var t0 := fr(); await to(g.pedal(int(g.want[i])).get_center() + Vector2(6 - (i % 3) * 5, 2), 0.24, 0.12)
		while fr() - t0 < 11: await frame()
		await press_(); ev("loom row %d" % i); await frame(); await release_()
		while fr() - t0 < 15: await frame()
	await rest(50); await shut()
# ---------------------------------------------------------------- the binder: the wheel along the chalk line
func s_bind() -> void:
	var st := st_("binder_bench", 2); await open_("bind", st, Jobs.hand(st, Jobs.makes(st)), Vector2(120, 226), 0.05); await to(g.wheel + Vector2(2, 2), 0.25); await press_(); var u := 0.0; var sp := 0.0
	for i in 200:
		if g.step > 0: break
		sp = move_toward(sp, 112.0 + 10.0 * sin(i * 0.2), 14.0); u += sp / 30.0 / 3.0; var k := mini(int(u), g.pts.size() - 1); _send(b((g.pts[k] as Vector2).lerp(g.pts[mini(k + 1, g.pts.size() - 1)], u - int(u)) + Vector2(1.2 * sin(i * 0.23), 1.0 * cos(i * 0.19)))); await frame()
	await release_(); await to(g.HANDLE, 0.4); await press_()
	while g.pull < 0.69: _send(at + Vector2(0, 0.2)); await frame()
	await release_(); await rest(60); await shut()
# ---------------------------------------------------------------- the pack sealer: the press comes down as each end passes under it
func s_seal() -> void:
	var st := st_("pack_sealer", 2); var j := Jobs.seal(st); j["opts"] = {"foil": Color("7a4eb0"), "packs": 2}; j["make"] = func(_g: int) -> String: return "2 booster packs"
	await open_("seal", st, j, Vector2(258, 216), 0.05); await to(g.pedal().get_center(), 0.3); var n := 0
	for k in 400:
		if not is_instance_valid(g) or g.ending >= 0.0: break
		var hit := false
		for i in 2: if not g.sealed[i] and absf(g.seam_x(i) - g.JX) <= 2.0: hit = true
		if hit: await click(0.06); ev("seal %d" % n); n += 1
		else: _send(b(g.pedal().get_center()) + Vector2(1.5 * sin(k * 0.2), 1.2 * cos(k * 0.17))); await frame()
	await rest(40); await shut()
# ---------------------------------------------------------------- a card with the dust still on it
func s_clean() -> void:
	var st := st_("restoration_table", 1); var c := {"uid": -31, "sp": "ember_drake", "v": 3, "mods": [], "lvl": 1, "art": 1074, "worn": true, "finish": ""}; var j := Jobs.restore(st, c); j["uses"] = {"gel": 1, "paper": 1}; j["extra_of"] = {}; j["make"] = func(_g: int) -> String: return "Ember Drake, restored"
	await open_("clean", st, j, Vector2(200, 60), 0.4); var p0: Vector2 = g.CP + Vector2(6, 8); await to(p0, 0.25); await press_(); var y := 0.0; var n := 0
	for i in 150:
		if g.step > 0: break
		var w := 74; var ph := fmod(i * 15.0, 2.0 * 128.0); var x := ph if ph < 128.0 else 256.0 - ph; y = minf(216.0, i * 15.0 / 128.0 * 21.0); _send(b(g.CP + Vector2(4 + x, 8 + y + 6.0 * sin(i * 0.5)))); await frame(); n = w
	await release_(); await rest(30); await shut()
func run(k) -> void:
	setup(k); G.state.hall_level = 3; w.rebuild_shop(); w.enter_shop(false); await wait(0.4); hud.toasts.visible = false; G.state.items["gel"] = 40; hand(true)
	for row in [["ink", s_ink], ["press", s_press], ["cut", s_cut], ["rotary", s_rotary], ["forge", s_forge], ["loom", s_loom], ["bind", s_bind], ["seal", s_seal], ["clean", s_clean]]:
		if want(row[0]): await (row[1] as Callable).call()
	print("HARV done"); pk.get_tree().quit()
