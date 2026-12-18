extends "res://tests/critic.gd"
## The critic's playthrough of the game as it is now (0.39): nothing is built at the start, the day has a clock, dungeons are wide, there are five
## schools of skills. Everything is done with the keyboard and mouse.
##   godot --headless --path . -- --critic2 [--speed=8] [--short] [--delve] [--plan=arms|shadow|wild|arcane]

var msgs := []          # [game minute, kind, text]: every notice, report and tip the game put up
var on_screen_max := 0  # the most notices on screen at one time
var tip_now := ""
var plan: Array = ["rush", "edge", "poise", "slam", "thirst", "mend", "vigor"]
var casts := {}
var bands_met := 0

func _process(d: float) -> void:
	super._process(d)
	if p == null or world == null or world.hud == null: return
	var h = world.hud
	on_screen_max = maxi(on_screen_max, h.toasts.get_child_count() + (1 if h.tip_t > 0.0 else 0))
	if h.tip_t > 0.0 and String(h.tip_label.text) != tip_now: tip_now = String(h.tip_label.text); msgs.append([gt() / 60.0, "tip", tip_now])
	# abilities: a player presses them when something is in reach
	if doing == "fighting" and not p.dead and Engine.get_physics_frames() % 20 == 0:
		var foe = _attacker()
		if foe != null and foe.position.distance_to(p.position) < 70.0:
			var bar: Array = G.skill_bar()
			for i in 3:
				var id := String(bar[i])
				if id != "" and float(p.skill_cd.get(id, 0.0)) <= 0.0 and p.mana >= float(DB.SKILLS[id].mana) and not (id == "mend" and p.hp > G.max_hp() * 0.6):
					_press("skill%d" % (i + 1)); casts[id] = int(casts.get(id, 0)) + 1; break

func _press(action: String) -> void:
	key(action, true); await pf(2); key(action, false)

func grind_all() -> int:
	## At the Ink Mill with the work key: one batch of each ink there is pigment for. The bench sets up the next pigment by itself.
	var n := 0
	for i in 4:
		var before := [G.count("ink_c"), G.count("ink_m"), G.count("ink_y"), G.count("ink_k")]
		if not await work_key("ink_vat"): break
		await play_bench(); await leave_bench()
		if before != [G.count("ink_c"), G.count("ink_m"), G.count("ink_y"), G.count("ink_k")]: n += 1
	return n

func play_bench() -> int:
	## The Proof Press is played by the tested driver, a frame at a time; every other bench as before.
	var ww = world.hud.window
	if ww is WorkWindow and ww.game.get_script() == WorkPress:
		var g = ww.game; g.set_process(false); var q: float = await BenchBot.run(g, true); g.set_process(true); var w0 := Time.get_ticks_msec()
		while ww.grade < 0 and Time.get_ticks_msec() - w0 < 6000: await bf()
		var sc_txt := PackedStringArray()
		for s2 in g.scores: sc_txt.append("%s %d%%" % [String(s2[0]), int(round(float(s2[1]) * 100.0))])
		say("   bench  %s: %s (%s); made %s" % [String(ww.job.title), String(WorkWindow.GRADES[ww.grade][0]) if ww.grade >= 0 else "NOT FINISHED", ", ".join(sc_txt), String(ww.made)]); return ww.grade
	return await super.play_bench()

func task() -> String: return String(world.hud.quest_t.text)
func mark2(what: String) -> void: mark(what + "   [task: %s] [%s, day %d]" % [task(), G.clock_text(), int(G.state.day)])

func has_b(type: String) -> bool: return G.state.buildings.any(func(b): return String(b.type) == type)

func short_of(cost: Dictionary) -> Dictionary:
	var out := {}
	for k in cost:
		if k != "gold" and G.have(k) < int(cost[k]): out[k] = int(cost[k]) - G.have(k)
	return out

func click_text(root: Node, text: String) -> bool:
	if root is Label and root.is_visible_in_tree() and String(root.text) == text: await click_at(root.get_global_rect().get_center()); await pf(4); return true
	for c in root.get_children():
		if await click_text(c, text): return true
	return false

func learn() -> void:
	## Spend what points there are, on the Skills page, by clicking: the school, the skill, Learn, then a key for it.
	if G.skill_points() <= 0: return
	doing = "spending skill points"; await tap("skills"); await pf(16)
	if not (world.hud.window is MenuWindow): say("   (K did not open the Skills page: %s)" % world.hud.window); return
	var guard := 0
	while G.skill_points() > 0 and guard < 12:
		guard += 1; var pick := ""
		for id in plan:
			if G.skill_rank(id) < 3 and G.can_learn(id) == "": pick = id; break
		if pick == "": break
		var pill = null
		for b in _all_buttons(world.hud.window):
			if String(b.text).begins_with(String(DB.SCHOOLS[String(DB.SKILLS[pick].school)][0])): pill = b
		if pill != null: await click_at(pill.get_global_rect().get_center()); await pf(6)
		if not await click_text(world.hud.window, String(DB.SKILLS[pick].name)): say("   (could not find %s on the Skills page)" % pick); break
		var r0 := G.skill_rank(pick)
		if not (await press_button(world.hud.window, "Learn|") or await press_button(world.hud.window, "Rank up|")): say("   (no Learn button for %s)" % pick); break
		await pf(6)
		if G.skill_rank(pick) > r0:
			say("   (learned %s rank %d)" % [String(DB.SKILLS[pick].name), G.skill_rank(pick)])
			if DB.SKILLS[pick].active and not G.skill_bar().has(pick):
				var slot: int = G.skill_bar().find("")
				if slot >= 0: await click_text(world.hud.window, String(DB.SKILLS[pick].name)); await press_button(world.hud.window, "%d|" % (slot + 1)); await pf(4)
	await shot("skills_spent"); await tap("pause"); await pf(10)
	if world.hud.window != null: await tap("pause"); await pf(8)

func fetch(cost: Dictionary, isle: String) -> void:
	## Out to the island for what a build still needs.
	var want := short_of(cost)
	if want.is_empty(): return
	if not await outing(isle): return
	for k in want: phase("gathering"); await gather(k, int(cost[k]) + 2, 200.0)
	phase("travel"); await trip_home()

func bedtime() -> void:
	if not world.in_shop(): return
	doing = "going to bed"; var d0: int = int(G.state.day)
	if not G.can_sleep():
		var t0 := now()
		while not G.can_sleep() and now() - t0 < 600.0:              # nothing to do but mind the shop until evening
			await pf(20)
			if not world.town.queue.is_empty() and world.town.queue[0].get("ready", false): world.town.serve(world.town.queue[0], int(world.town.queue[0].price), true)
	await travel(world.bed_spot(), 8.0, 60.0); await pf(8); var pr := String(world.hud.prompt.text); await tap("interact"); var t1 := now()
	while int(G.state.day) == d0 and now() - t1 < 40.0: await pf(10)
	await pf(60)
	say("   (bed: prompt '%s'; %s)" % [pr, "woke on day %d at %s" % [int(G.state.day), G.clock_text()] if int(G.state.day) > d0 else "DID NOT SLEEP"])

func outing(isle: String) -> bool:
	## Leave for an island, unless the day is nearly over: then sleep first.
	if world.in_shop() and (G.hour() >= 17.5 or G.hour() < DB.DAY_START): await bedtime()
	phase("travel"); return await trip_out(isle)

func ensure(title: String, type: String, isle: String) -> bool:
	if has_b(type): return true
	var cost: Dictionary = DB.BUILDINGS[type].cost
	for attempt in 3:
		if short_of(cost).is_empty(): break
		await fetch(cost, isle)
	phase("building"); var ok := await build(title)
	mark2("built the %s" % title if ok else "COULD NOT build the %s (short of %s)" % [title, str(short_of(cost))])
	return ok

func delve2(isle: String, full: bool) -> void:
	## The island's dungeon the way the game points you: in at the mouth, follow the gold mark to the leader, through the gate, the boss, out.
	var mouth = null
	for q in world.pois:
		if q.kind == "mouth" and String(q.biome) == isle: mouth = q
	if mouth == null: say("   (no dungeon mouth on %s)" % isle); return
	var t0 := gt(); var d0 := deaths; var pot0: int = G.carried("potion"); var k0: int = G.state.stats.kills; var g0: int = G.state.gold; var lvl0: int = G.state.player.level; var e0 := ess()
	phase("road")
	if not await use_poi(mouth) or world.zone.is_empty(): say("   (could not get into the dungeon: prompt '%s', %s)" % [world.hud.prompt.text, "died on the way" if deaths > d0 else "alive"]); return
	var t_in := gt(); var zr: Rect2i = world.zone.rect; await pf(30); await shot("20_dungeon_in")
	say("   in the dungeon under %s after %.1f min: %d enemies in %d bands; the tip said '%s'; task line '%s'" % [DB.BIOME[isle].name, (t_in - t0) / 60.0, int(world.zone.foes), world.zone.pois.filter(func(q): return q.kind == "room").size(), tip_now, task()])
	phase("dungeon")
	if full:                                                              # every band, nearest first
		var left: Array = world.zone.pois.filter(func(q): return q.kind == "room" and not q.get("chief", false))
		while not left.is_empty() and deaths == d0 and not world.zone.is_empty():
			left.sort_custom(func(a, b): return Vector2(a.tx, a.ty).distance_to(Vector2(world.tile_of(p.position))) < Vector2(b.tx, b.ty).distance_to(Vector2(world.tile_of(p.position))))
			var q: Dictionary = left.pop_front()
			await travel(Vector2(int(q.tx) * 16 + 8, int(q.ty) * 16 + 8), 30.0, 120.0)
			for i in 8:
				var foe = _attacker()
				if foe == null: await pf(20); foe = _attacker()
				if foe == null: break
				await brawl(foe); await collect(1.0)
			if p.hp < G.max_hp() * 0.5 and G.carried("potion") == 0:
				for s in world.zone.pois:
					if s.kind == "spring" and world.poi_day("sp_" + isle) < int(G.state.day): await use_poi(s); say("   (drank at the spring with %d health)" % int(p.hp))
	var hall: Vector2i = world.zone.hall
	if deaths == d0 and not world.zone.is_empty():
		var th := gt(); await travel(Vector2(hall.x * 16 + 8, hall.y * 16 + 40), 30.0, 400.0); await shot("21_leaders_hall")
		for i in 12:
			var foe = _attacker()
			if foe == null: await pf(30); foe = _attacker()
			if foe == null: break
			await brawl(foe, 60.0); await collect(1.0)
		say("   leader's hall: reached and fought in %.1f min; leader %s; health %d of %d, potions left %d, deaths %d" % [(gt() - th) / 60.0, "BEATEN" if G.state.poi.has("lead_" + isle) else "not beaten", int(p.hp), int(G.max_hp()), G.carried("potion"), deaths - d0])
	if deaths == d0 and G.state.poi.has("lead_" + isle) and not world.zone.is_empty():
		var lair: Vector2i = world.zone.lair; await pf(40); await shot("22_gate_open")
		var hp_gate: float = p.hp; var pot_gate: int = G.carried("potion")
		await travel(Vector2(lair.x * 16 + 8, lair.y * 16 + 150), 40.0, 200.0)
		var w0 := now()
		while world.boss == null and now() - w0 < 12.0 and not p.dead:
			var ad = _attacker()
			if ad != null: await brawl(ad, 20.0); continue
			move_keys((Vector2(lair.x * 16 + 8, lair.y * 16 + 8) - p.position).normalized()); await pf(6)
		move_keys(Vector2.ZERO)
		say("   at the boss's door with %d of %d health and %d potions, level %d, weapon damage %.0f" % [int(hp_gate), int(G.max_hp()), pot_gate, G.state.player.level, G.weapon_damage()])
		if world.boss != null:
			var bs = world.boss; var bname: String = G.inst_name(bs.inst); var bhp: float = bs.max_hp; var bt := now(); var bp: int = G.carried("potion"); var dd := deaths; await shot("23_boss")
			took.clear(); await brawl(bs, 300.0)
			say("   boss fight: left on %d%% health; what hit me: %s" % [int(boss_seen * 100.0), ", ".join(took.slice(0, 14))])
			say("   boss %s (level %d, %d health): %s after %.0f s, %d potions drunk" % [bname, int(bs.inst.lvl) if is_instance_valid(bs) else 0, bhp, "KILLED ME" if deaths > dd else ("beaten" if not is_instance_valid(bs) or bs.state == Creature.S_DEAD else "still standing on %d%%" % int(bs.hp / bs.max_hp * 100.0)), now() - bt, bp - G.carried("potion")])
			if deaths == dd:
				await pf(60); await collect(3.0)
				for r in world.zone.pois:
					if r.kind == "relic": await use_poi(r); await pf(20); await collect(2.0)
		else: say("   the boss never showed")
	var seen_n := 0
	if not world.zone.is_empty() and world.zone.has("seen"):
		for b in (world.zone.seen as PackedByteArray): seen_n += int(b)
	var cleared := 0; var total := 0
	if not world.zone.is_empty():
		for q in world.zone.pois:
			if q.kind == "room":
				total += 1
				if world.poi_day("r_%s_%d" % [isle, int(q.i)]) == int(G.state.day): cleared += 1
	if deaths == d0 and not world.zone.is_empty():
		for q in world.zone.pois:
			if q.kind == "stairs" and String(q.id).ends_with(":out"): await use_poi(q); break
		if not world.zone.is_empty():
			for q in world.zone.pois:
				if q.kind == "stairs": await use_poi(q); break
	say("DUNGEON %s (%s): %.1f min inside, %d kills, %d bands cleared of %d, %d potions drunk, %d deaths, gold %+d, essence %+d, level %d to %d, chart seen %d cells" % [DB.BIOME[isle].name, "every band" if full else "straight for the leader", (gt() - t_in) / 60.0, G.state.stats.kills - k0, cleared, total, pot0 - G.carried("potion"), deaths - d0, int(G.state.gold) - g0, ess() - e0, lvl0, G.state.player.level, seen_n])

func _run() -> void:
	await get_tree().process_frame; await get_tree().process_frame
	sc = float(get_window().size.x) / 640.0 if rendered else 1.0; await pf(30); await shot("01_title")
	await press_button(main, "New Game"); await pf(20); await shot("02_new_game")
	await press_button(main, "Next: your character"); await pf(20); await shot("03_your_character")
	await press_button(main, "Next: shop logo"); await pf(20); await shot("03b_logo")
	await press_button(main, "Open the shop"); await pf(10)
	while main.world == null or main.world.player == null: await pf(1)
	world = main.world; p = world.player; await pf(40); var S := 4; var args := OS.get_cmdline_user_args()
	for a in args:
		if a.begins_with("--speed="): S = int(a.split("=")[1])
		if a.begins_with("--plan="):
			plan = {"arms": ["rush", "edge", "poise", "slam", "thirst", "mend", "vigor"], "shadow": ["step", "venom", "precision", "knives", "ambush", "mend"], "wild": ["wolf", "pack", "tap", "vines", "swift", "mend"], "arcane": ["firebolt", "focus", "nova", "flow", "spark", "mend"]}[a.split("=")[1]]
	if S > 1: OS.low_processor_usage_mode_sleep_usec = 50; Engine.max_fps = 0; Engine.max_physics_steps_per_frame = 1; Engine.physics_ticks_per_second = 60 * S; Engine.time_scale = float(S)
	if rendered: Engine.max_physics_steps_per_frame = 30                 # drawing is slow without a graphics card: let the game keep its pace between pictures
	await pf(4); T0 = now(); var home: String = G.state.start_biome
	G.toast.connect(func(t, _i = null): msgs.append([gt() / 60.0, "notice", String(t)]); say("      says: " + String(t)))
	G.news.connect(func(t, _i = null): msgs.append([gt() / 60.0, "report", String(t)]); say("      report: " + String(t)))
	await pf(120); await shot("04_first_look")
	mark2("new game: standing in the shop. %s" % state_line())
	if "--camcheck" in args:
		await outing(home); await pf(30)
		say("   at the dock: player %s, camera middle %s, limits L%d T%d R%d B%d, island rect %s (tiles)" % [Vector2i(p.position), Vector2i(world.cam.get_screen_center_position()), world.cam.limit_left, world.cam.limit_top, world.cam.limit_right, world.cam.limit_bottom, world.isle_rect(home)])
		await to_camp(home); await pf(30)
		say("   at the camp: player %s, camera middle %s, off by %d px; ground sprites near %d; freeze %.2f" % [Vector2i(p.position), Vector2i(world.cam.get_screen_center_position()), int(p.position.distance_to(world.cam.get_screen_center_position())), world.ground_root.get_child_count(), world.freeze])
		await shot("camcheck_camp"); get_tree().quit(); return
	if "--overland" in args:
		for a3 in args:
			if a3.begins_with("--level="): G.state.player.level = int(a3.split("=")[1]); G.recalc(); p.hp = G.max_hp()
		var spot := Vector2(590, 760)                                 # where to hunt, in the first zone's own tiles: --spot=x:y
		for a3 in args:
			if a3.begins_with("--spot="): spot = Vector2(float(a3.split("=")[1].split(":")[0]), float(a3.split("=")[1].split(":")[1]))
		var zi := 0                                                   # --zonei=N: hunt in zone N (0 the first), set down there instead of walking
		for a3 in args:
			if a3.begins_with("--zonei="): zi = int(a3.split("=")[1])
		if "--geared" in args:                                         # armor and a sword of the best grade this level may wear: what a tamer who has kept up would have
			var tier := 0
			for t3 in DB.GEAR_LEVEL.size():
				if int(DB.GEAR_LEVEL[t3]) <= int(G.state.player.level): tier = t3
			if tier > 0:
				if not G.state.player.has("gear"): G.state.player["gear"] = []
				for sl in ["head", "body", "hands", "feet"]: G.state.player.gear.append("%s_%d" % [sl, tier]); G.equip("%s_%d" % [sl, tier])
				G.state.player.wlv["sword"] = 1 + tier / 2             # honed half as often as upgraded
				if not G.state.player.has("wbest"): G.state.player["wbest"] = {}
				G.state.player.wbest["sword"] = tier
				if not G.state.player.has("wgrade"): G.state.player["wgrade"] = {}
				G.state.player.wgrade["sword"] = tier; G.recalc(); p.hp = G.max_hp()
			print("PLAY geared: grade ", tier, ", ", int(G.max_hp()), " health, weapon ", String(G.weapon_now().name))
		await learn(); await outing(home); var t_w := gt()
		if zi > 0:
			var put := (spot + Vector2(0, world.zone_y0(zi))) * 16.0 + Vector2(8, 8)
			for ring in 40:                                            # not inside a tree
				if world.free_at(put, 6.0): break
				put += Vector2(16, 0).rotated(ring * 2.4) * (1.0 + ring * 0.25)
			p.position = put; world._limits(); await pf(40)
		else: await travel((spot + Vector2(0, world.zone_y0(0))) * 16.0, 40.0, 1200.0)
		say("   (walked on to the hunting ground at %s in %.1f min; health %d)" % [str(spot), (gt() - t_w) / 60.0, int(p.hp)])
		phase("fighting"); var e_0 := ess(); var t_0 := gt(); var k_0: int = G.state.stats.kills; var f_0 := fights
		var want_f := 16
		for a3 in args:
			if a3.begins_with("--fights="): want_f = int(a3.split("=")[1])
		while fights - f_0 < want_f and gt() - t_0 < 60.0 + 26.0 * want_f and deaths == 0:
			await _alive(); var c0 = nearest_foe(620.0)
			if c0 == null: await travel(p.position + Vector2.RIGHT.rotated(randf() * TAU) * 220.0, 14.0, 6.0); continue
			if c0.position.distance_to(p.position) > 70.0: await travel(c0.position, 60.0, 15.0)
			if is_instance_valid(c0): await brawl(c0); await pf(20); await collect(1.5)
		fight_report("open country at level %d" % G.state.player.level)
		say("OVERLAND: %.1f min, %d kills, %d essence (%.2f a minute), %d deaths, health %d of %d" % [(gt() - t_0) / 60.0, G.state.stats.kills - k_0, ess() - e_0, float(ess() - e_0) / maxf(0.1, (gt() - t_0) / 60.0), deaths, int(p.hp), int(G.max_hp())])
		get_tree().quit(); return
	if "--bossrun" in args:
		for a3 in args:
			if a3.begins_with("--level="): G.state.player.level = int(a3.split("=")[1]); G.state.items["potion"] = 0; G.bag().items["potion"] = 3; G.recalc(); p.hp = G.max_hp()
		await learn()
		if await outing(home): await delve2(home, "--full" in args)
		await _wrap(); return
	if "--presstest" in args:
		var demo := []
		for dsp in ["ember_drake", "meadow_hopper", "sea_serpent"]: demo.append(G.make_inst(dsp, 1, 1.0))
		for jb in [["press", {"cards": demo, "inks": ["ink_m", "ink_y", "ink_k"]}], ["press", {"cards": demo, "inks": ["ink_k"]}], ["cut", {"stuff": "cards", "cards": demo}]]:
			world.hud.open(WorkWindow.new(world.hud, {"uid": -5, "type": "card_press", "fit": [], "lvl": 1}, {"title": String(jb[0]), "game": jb[0], "uses": {}, "makes": {}, "opts": jb[1], "can": func() -> bool: return true, "make": func(_g: int) -> String: return "it"})); await pf(12)
			say("   %s grade %d" % [String(jb[0]), await play_bench()]); world.hud.close_window(false); await pf(6)
		get_tree().quit(); return
	if "--paneltest" in args:                                        # a fixture in hand: click on floor that lies under a HUD panel, and see that it lands
		for k in ["wood", "stone"]: G.state.items[k] = 99
		await tap("build"); await pf(10); var bt = null
		for t in _tiles(world.hud.window):
			if t.id == "bench": bt = t
		if bt == null:
			for i in BuildWindow.SHELVES.size():
				if BuildWindow.SHELVES[i][1].has("bench"): await press_button(world.hud.window, BuildWindow.SHELVES[i][0] + "|"); await pf(8)
			for t in _tiles(world.hud.window):
				if t.id == "bench": bt = t
		await click_at(bt.get_global_rect().get_center()); await pf(8); await click_at(_find_button(world.hud.window, "Place it|").get_global_rect().get_center()); await pf(8)
		var n0: int = G.state.buildings.size(); var tried := 0; var landed := 0; var fr2: Rect2i = world.shop_rect()
		var br2: Rect2i = world.back_rect()
		for stand in [Vector2.ZERO, Vector2((fr2.end.x - 1) * 16.0, (fr2.end.y - 1) * 16.0), Vector2((fr2.position.x + 1) * 16.0, (fr2.end.y - 1) * 16.0)]:
			if stand != Vector2.ZERO: move_keys((stand - p.position).normalized()); await pf(90); move_keys(Vector2.ZERO); await pf(40)
			for rr in [fr2, br2]:
				for ty in range(rr.position.y, rr.end.y):
					for tx in range(rr.position.x, rr.end.x):
						if world.town.placing == "": continue
						mouse_world(Vector2(tx * 16 + 8, ty * 16 + 8)); await pf(2)
						var under = get_viewport().gui_get_hovered_control()
						if under == null or under is BaseButton or world.town.can_place(world.town.placing, world.town._place_tile()) != "": continue
						var c0: int = G.state.buildings.size(); tried += 1; await click(); await pf(3)
						if G.state.buildings.size() > c0: landed += 1; say("   placed under %s '%s' at screen %s" % [under.get_class(), String(under.get_parent().name) if under.get_parent() != null else "", str(cur)])
		say("PANELTEST: %d clicks on free floor under a panel, %d fixtures placed (placing now '%s', fixtures %d to %d)" % [tried, landed, world.town.placing, n0, G.state.buildings.size()])
		get_tree().quit(); return
	if "--buildtest" in args:
		for k in ["wood", "stone"]: G.state.items[k] = 99
		for t in ["Paper Vat", "Ink Mill", "Card Press", "Cutting Table"]: say("   build %s: %s" % [t, await build(t)])
		get_tree().quit(); return
	# ---- step 0: essence
	if not await outing(home): mark2("FAILED to reach the island")
	mark2("landed on %s" % DB.BIOME[home].name); await pf(60); await shot("05_island")
	phase("travel"); await to_camp(home); await shot("05b_camp")
	phase("fighting"); var e_ok := await take_essence(2, 240.0); mark2("first essence: %d carried" % ess() if e_ok else "FAILED to take essence"); await shot("06_after_fight")
	phase("gathering"); await gather("fiber", 12, 150.0); await gather("wood", 8, 150.0); await gather("stone", 3, 150.0)
	phase("travel"); mark2("back in the shop" if await trip_home() else "FAILED to get home"); say("   " + state_line()); await learn()
	# ---- the line, one station at a time, as the task line asks
	await ensure("Paper Vat", "paper_mill", home)
	phase("making: paper"); var pg := await work("paper_mill", 2); mark2("paper made by hand, grades %s" % str(pg)); await shot("07_paper_done")
	await ensure("Ink Mill", "ink_vat", home)
	phase("making: ink"); var ng := await grind_all(); mark2("ink ground: %d batches" % ng); say("   " + state_line())
	await ensure("Card Press", "card_press", home); await ensure("Cutting Table", "card_cutter", home)
	if G.count("paper") < 1 and G.count("fiber") >= 3: phase("making: paper"); await work("paper_mill", 2)
	phase("making: imbue"); var im := await imbue_all(); mark2("imbued %d sheets" % im)
	phase("making: print")
	if await work_key("card_press"): await shot("08_press_bench"); await play_bench(); await shot("09_press_result"); await leave_bench()
	phase("making: cut")
	if await work_key("card_cutter"): await play_bench(); await shot("10_cut_result"); await leave_bench()
	mark2("FIRST CARD: %d in the binder" % G.state.cards.size() if G.state.cards.size() > 0 else "NO CARD after the whole line. " + state_line())
	for c in G.state.cards: say("   card: %s, %s work, worth %d" % [G.inst_name(c), String(DB.QUALITY[clampi(int(c.get("q", 3)), 1, 5)]), G.card_value(c)])
	if not has_b("market_stall"): await ensure(String(DB.BUILDINGS.market_stall.name), "market_stall", home)
	phase("selling"); var got := await stock_and_sell(240.0); mark2("first sale: %d gold in" % got); await shot("11_shop_open")
	if "--short" in args: await _wrap(); return
	# ---- the loop: out, fight, gather, home, make, sell
	for round_i in 3:
		var g0: int = G.state.gold; var t0 := gt(); var made0: int = int(G.state.stats.get("made", 0))
		if not await outing(home): break
		phase("fighting"); await take_essence(4, 200.0)
		if world.in_shop(): mark2("died on round %d and woke in the shop" % (round_i + 1)); continue
		phase("gathering"); await gather("fiber", 18, 120.0)
		for pig in ["woad", "berries", "marigold", "soot"]:
			if G.have(pig) < 3: await gather(pig, 5, 90.0)
		phase("travel"); if not await trip_home(): break
		await learn(); await make_cards()
		phase("selling"); await stock_and_sell(200.0); phase("")
		mark2("round %d: %.1f min, %d cards made, %+d gold. %s" % [round_i + 1, (gt() - t0) / 60.0, int(G.state.stats.get("made", 0)) - made0, int(G.state.gold) - g0, state_line()])
	fight_report("open country")
	# ---- the dungeon: first the way the game points, then (another day) every band
	for run_i in 2:
		if world.route_goal(home).is_empty(): break
		if not await outing(home): continue
		var d0 := deaths; await delve2(home, run_i == 1); fight_report("the dungeon, run %d" % (run_i + 1))
		if deaths > d0 or world.in_shop(): await _back_on_feet()
		else: phase("travel"); await trip_home()
		await learn()
		if run_i == 0: await bedtime()
	# ---- a second island
	var isles: Array = world.centers.keys().filter(func(k): return k != home and DB.BIOME.has(k)); isles.sort_custom(func(a, b): return int(G.biome_level.get(a, 1)) < int(G.biome_level.get(b, 1)))
	if not isles.is_empty() and await outing(isles[0]):
		mark2("landed on %s (danger %d)" % [DB.BIOME[isles[0]].name, int(G.biome_level.get(isles[0], 1))]); await shot("13_second_island")
		phase("fighting"); await take_essence(2, 180.0); fight_report(String(DB.BIOME[isles[0]].name)); phase("travel"); await trip_home()
	await _wrap()

func _wrap() -> void:
	phase("")
	say("------ where the time went (game minutes)")
	for k in clock: say("   %-18s %5.1f" % [k, float(clock[k]) / 60.0])
	var kinds := {}
	for m in msgs: kinds[m[1]] = int(kinds.get(m[1], 0)) + 1
	var longest := ""; 
	for m in msgs:
		if String(m[2]).length() > longest.length(): longest = String(m[2])
	say("------ messages: %d in %.1f game minutes (%s); most on screen at once %d; longest: '%s' (%d letters)" % [msgs.size(), gt() / 60.0, str(kinds), on_screen_max, longest, longest.length()])
	for m in msgs:
		if m[1] == "tip": say("   tip at %.1f min: %s" % [m[0], m[2]])
	say("------ abilities used: %s; skills learned: %s; bar %s" % [str(casts), str(G.state.player.get("skills", {})), str(G.skill_bar())])
	say("------ totals: %.1f game minutes, day %d, %d fights, %d deaths, %d kills, %d cards made, %d sold, gold %d, level %d, journal step %d, task '%s'" % [gt() / 60.0, int(G.state.day), fights, deaths, G.state.stats.kills, int(G.state.stats.get("made", 0)), int(G.state.stats.get("sold", 0)), G.state.gold, G.state.player.level, G.state.journal, task()])
	var f := FileAccess.open("/tmp/play/critic39_%s.txt" % ("short" if "--short" in OS.get_cmdline_user_args() else "full"), FileAccess.WRITE); f.store_string("\n".join(lines)); f.close()
	get_tree().quit()
