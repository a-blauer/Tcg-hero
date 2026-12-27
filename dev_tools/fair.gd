extends RefCounted
## 1.22.0: how fair are the blows? One enemy (or a band of four) against a player of flesh and blood: he sees an attack coming R seconds late, and then
## stands | step (steps aside as the wind-up begins) | late (steps aside at the flash) | back (steps straight back at the flash) | dash (dashes at the flash).
## Prints, for each enemy and each way, hits / blows.
##   godot --headless --fixed-fps 60 --path . -- --peek --only=ext --file=$PWD/dev_tools/fair.gd      (lines beginning with HARV)
## env: FAIR_IDS=foe_poacher,foe_yeti|all   FAIR_KIND=plain,move   FAIR_HOW=stand,late,dash   FAIR_SECS=8   FAIR_BAND=meadow,tundra (bands of a zone's own)
var R := 0.26
var rng := RandomNumberGenerator.new()
func clear_spot(w, from: Vector2) -> Vector2:
	## Open ground: no water or cliff for a good way round; whatever grows there is taken away, so that nobody gets stuck on a bush.
	var c0 := Vector2i((from / 16.0).floor()); var best := Vector2.ZERO; var bd := 1e9
	for dy in range(-90, 91, 3):
		for dx in range(-90, 91, 3):
			var c := c0 + Vector2i(dx, dy); if Vector2(dx, dy).length() >= bd: continue
			var ok := true
			for y in range(-9, 10, 1):
				for x in range(-12, 13, 1):
					var t := c + Vector2i(x, y); if not w.in_world(t): ok = false; break
					w._need(t.x, t.y); var i: int = t.y * World.N + t.x
					if ((w.solid[i] & 1) != 0 and not w.placed.has(i) and not w.solid_extra.has(i)) or w.ground_at(t) == 0: ok = false; break
				if not ok: break
			if ok: bd = Vector2(dx, dy).length(); best = Vector2(c) * 16.0 + Vector2(8, 8)
	if best == Vector2.ZERO: print("HARV no clear spot"); return from
	var m := Vector2i((best / 16.0).floor())
	for y in range(-14, 15):
		for x in range(-18, 19):
			var i2: int = (m.y + y) * World.N + m.x + x; if absi(y) < 10 and absi(x) < 13: w.solid[i2] = 0
	return best
func lead_of(c) -> float: return float(c.get("LEAD_T")) if c.get("LEAD_T") != null else 0.35      # how long before the blow the cue to act shows (it was the gold edge: 0.2 s)
func round_(pk, w, p, at: Vector2, ids: Array, lv: int, kind: String, how: String, secs: float) -> Dictionary:
	## how: stand | step (he sees the wind-up begin) | late (steps when it is about to strike) | dash (dashes when it is about to strike)
	for cc in w.creatures: if is_instance_valid(cc): cc.queue_free()
	w.creatures.clear()
	for n in w.ents.get_children(): if n is Projectile: n.queue_free()
	p.position = at; p.iframes = 0.0; p.state = Player.MOVE; p.vel = Vector2.ZERO; var cs := []; w.quiet.clear()
	for i in ids.size():
		var ins := G.make_inst(ids[i], lv, 1.0); ins.v = 0; ins.mods = []; var c = w.spawn_creature(ins, at + Vector2.RIGHT.rotated(i * TAU / maxf(1.0, ids.size()) + 0.3) * 78.0); c.aggro = true; c.hp = 1e9; c.max_hp = 1e9; cs.append(c)
	var seen := {}; var due := []; var blows := 0; var h0: int = p.hits_taken; var go := Vector2.ZERO; var go_t := 0.0; var home := at; var dt := 1.0 / 60.0; var tot := 0.0; var tn := 0; var shown := {}
	for f in int(secs * 60):
		await pk.get_tree().physics_frame
		var now := f * dt; p.hp = 1e9; p.mana = 100.0; p.dash_charges = p.dash_max
		for c in cs:
			if not is_instance_valid(c): continue
			c.abil_cd = 1e9 if kind == "plain" else (0.0 if kind == "move" else c.abil_cd); c.hp = 1e9
			if c.state == Creature.S_WINDUP and int(seen.get(c, -1)) != int(c.tele.get("id", 0)):
				seen[c] = int(c.tele.get("id", 0)); blows += 1; tot += c.wind_total; tn += 1
				if String(c.tele.get("col", "")) != "": continue
				if how == "step": due.append([now + R + rng.randf_range(-0.04, 0.06), c, "step"])
			if c.state == Creature.S_WINDUP and c.wind_total - c.wind <= lead_of(c) and int(shown.get(c, -1)) != int(c.tele.get("id", 0)):
				shown[c] = int(c.tele.get("id", 0)); if String(c.tele.get("col", "")) == "" and how in ["late", "dash", "back"]: due.append([now + R + rng.randf_range(-0.04, 0.06), c, how])
			for e in c.extra:                                             # what is laid on the ground where he stands: he walks out of it
				if e.has("dur") and float(e.get("wait", 0.0)) <= 0.0 and not e.has("saw") and how != "stand": e["saw"] = true; if p.position.distance_to(e.pos) < float(e.get("r", 20.0)) + 6.0: due.append([now + R, c, "out", e.pos])
		for q in due.duplicate():
			if now < float(q[0]): continue
			due.erase(q); if not is_instance_valid(q[1]): continue
			var from: Vector2 = q[1].position if String(q[2]) != "out" else q[3]; var away: Vector2 = (p.position - from).normalized(); if away == Vector2.ZERO: away = Vector2.RIGHT
			var side := away.orthogonal() * (1.0 if (home - p.position).dot(away.orthogonal()) >= 0.0 else -1.0)
			if String(q[2]) == "dash": p._try_dash(side)
			else: go = side if not (String(q[2]) in ["out", "back"]) else away; go_t = 0.6
		if p.state != Player.DASH:
			if go_t > 0.0: go_t -= dt; p.position = w.slide(p.position, go * 92.0 * dt, 5.0)
			elif p.position.distance_to(home) > 60.0 and how != "stand": p.position = w.slide(p.position, (home - p.position).normalized() * 60.0 * dt, 5.0)
	var out := {"blows": blows, "hits": p.hits_taken - h0, "wind": tot / maxf(1.0, tn)}
	return out
func run(pk):
	var w = pk.main.world; var p = w.player; rng.seed = 5; seed(7); G.state.time = DB.DAY_LEN * 0.42; w.spawn_t = 99999.0; w.leave(); pk.main.hud.visible = false
	w.arrive("meadow"); w.weather = "clear"; w.weather_t = 99999.0; await pk.wait(0.4)
	var at: Vector2 = clear_spot(w, Vector2(640, w.zone_y0(w.order.find("meadow")) + 250) * 16.0); p.position = at; w._limits(); w._update_chunks(true); await pk.wait(0.4)
	var secs := float(OS.get_environment("FAIR_SECS")) if OS.get_environment("FAIR_SECS") != "" else 10.0
	var hows: Array = Array(OS.get_environment("FAIR_HOW").split(",")) if OS.get_environment("FAIR_HOW") != "" else ["stand", "step", "late", "back", "dash"]
	if OS.get_environment("FAIR_BAND") != "":
		for z in OS.get_environment("FAIR_BAND").split(","):
			var pool: Array = DB.species.keys().filter(func(k): return String(k).begins_with("foe_") and String(DB.species[k].biome) == z); pool.sort(); var ids := []
			for i in 4: ids.append(pool[i % pool.size()])
			var lv := G.level_of(z); var line := "HARV band %-9s lv %2d " % [z, lv]
			for h in hows: var r: Dictionary = await round_(pk, w, p, at, ids, lv, "", h, secs); line += "| %s %d/%d in %ds " % [h, r.hits, r.blows, int(secs)]
			print(line)
		pk.get_tree().quit(); return
	var ids: Array = DB.species.keys().filter(func(k): return String(k).begins_with("foe_")); ids.sort()
	var want := OS.get_environment("FAIR_IDS"); if want != "" and want != "all": ids = Array(want.split(","))
	for kind in (OS.get_environment("FAIR_KIND").split(",") if OS.get_environment("FAIR_KIND") != "" else ["plain", "move"]):
		for id in ids:
			var lv := G.level_of(String(DB.species[id].biome)); var line := "HARV %-5s %-20s lv %2d " % [kind, id.trim_prefix("foe_"), lv]; var wd := 0.0
			for h in hows: var r: Dictionary = await round_(pk, w, p, at, [id], lv, kind, h, secs); line += "| %s %d/%d " % [h, r.hits, r.blows]; wd = r.wind
			print(line, "| wind %.2f" % wd)
	pk.get_tree().quit()
