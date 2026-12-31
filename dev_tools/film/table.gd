func card(sp: String, v := 0, art := 5) -> Dictionary: return {"uid": G.uid(), "sp": sp, "v": v, "mods": [], "lvl": 1, "grade": "essence", "gen": 0, "stall": false, "show": false, "bond": 0, "bonus": 1.0, "mint": v >= 3, "art": art}
func spell(id: String) -> Dictionary: return {"spell": id, "v": 2}
func drag_card(rw, i: int, lane: int, side := 0, secs := 0.42) -> void:
	var a: Vector2 = rw.hand_rect(i).get_center() + Vector2(0, -8); await glide(a, 0.28); await press_(); await wait(0.06); var b: Vector2 = rw.slot_rect(side, lane).get_center(); await glide(b, secs, -0.10); await wait(0.05); await release_()
func until_you(rw, limit := 30.0) -> void:
	var t := 0.0
	while is_instance_valid(rw) and rw.phase == "busy" and t < limit: await wait(0.1); t += 0.1
func lit(on: bool) -> void: (pk.get_tree().root as Viewport).canvas_cull_mask = 0xFFFFFFFF if on or OS.get_environment("DARK") == "" else 0      # (DARK=1: only what the film needs is drawn)
func foe(rw) -> void:
	## Notes what the table is showing: what the other player puts down, above all.
	var was := ""
	while is_instance_valid(rw):
		var k: String = String(rw.cur.get("k", "")) if rw.cur is Dictionary else ""
		if k != was: was = k; ev("table " + (k if k != "" else "-"))
		await frame()
func after(n: int, on: bool) -> void:
	for i in n: await frame()
	lit(on)
func run(k) -> void:
	setup(k); G.state.hall_level = 3; w.rebuild_shop(); w.enter_shop(false); await wait(0.4); hud.toasts.visible = false; G.state.player["cls"] = "knight"; G.state.player.level = 18; G.recalc()
	G.state["biomes_seen"] = DB.ZONE_ORDER.duplicate()
	if want("sit"):
		w.leave(); await wait(0.2); w.enter_house("tavern", p.position); await wait(0.5); bare(); mark("sit", true); await wait(2.0); mark("sit", false); bare(false)
	if want("ring"):
		G.settings["ring_pace"] = 1; var who: Dictionary = {}
		for q in DB.TAVERN_PLAYERS: if int(q[3]) == 2: who = G.tavern_player(String(q[0])); break
		who["pack"] = 3; who["tier"] = 2; var cfg: Dictionary = G.tavern_match(who); var rw := RingWindow.new(hud, cfg); hud.open(rw); await frame(); rw.rng.seed = 11; rw.s["seed"] = 4242
		rw.queue.clear(); rw.cur = {}; var s: Dictionary = rw.s; s.first = 1; s.spirit = [10, 8]; s.max = [10, 8] if s.has("max") else [10, 8]; s.hp = [18, 11]; rw.show_hp = [18, 11]
		s.hand[1] = [card("lava_golem", 2), card("dune_scorpion", 1), card("frost_lynx", 3)]; s.hand[0] = [card("ember_drake", 4), spell("inferno"), card("gem_serpent", 3), spell("meteor"), card("thunder_ram", 2)]
		print("HARV who ", who.get("name"), " keys ", s.keys()); rw._open_round(); at = Vector2(414, 268); hand(true); _send(at); mark("ring", true); lit(true); foe(rw); await until_you(rw); ev("my turn"); await wait(0.25)
		await drag_card(rw, 0, 1); ev("drake down"); await wait(1.3); lit(false); s = rw.s; var gi := -1
		for i in s.hand[0].size(): if String(s.hand[0][i].get("sp", "")) == "gem_serpent": gi = i
		if gi >= 0: await drag_card(rw, gi, 2); ev("serpent down"); await wait(0.8)
		await glide(rw.b_fight.get_global_rect().get_center(), 0.3); await click(); ev("fight"); after(76, true); after(150, false); await until_you(rw); ev("round 2")
		s = rw.s; s.spirit[0] = 12; s.hp[1] = mini(int(s.hp[1]), 6); rw.show_hp[1] = int(s.hp[1])
		for id in ["inferno", "meteor"]:
			s = rw.s; var hi := -1
			for i in s.hand[0].size(): if String(s.hand[0][i].get("spell", "")) == id: hi = i
			if hi < 0: s.hand[0].append(spell(id)); hi = s.hand[0].size() - 1; await frame()
			ev("cast " + id); lit(true); await drag_card(rw, hi, 1, 1); await wait(2.0); lit(false)
		ev("cast done"); s = rw.s; print("HARV hp ", s.hp)
		if rw.phase == "you" and is_instance_valid(rw.b_fight): await glide(rw.b_fight.get_global_rect().get_center(), 0.3); await click()
		var t := 0.0
		while t < 9.0 and rw.phase != "over": await wait(0.1); t += 0.1
		ev("over"); await wait(1.2); var po = null
		for q in hud.root.find_children("*", "Control", true, false): if q is PackOpen: po = q
		if po != null:
			lit(true); ev("pack"); await glide(Vector2(332, 178), 0.3); await click(); ev("torn")
			while po.cards.is_empty(): await frame()
			var best: Array = [["thistle_boar", 1], ["capling", 1], ["maple_stag", 2], ["storm_hawk", 3], ["star_stag", 4]]      # a lucky one: the last card is a Mythic
			for i in po.cards.size(): (po.cards[i] as Dictionary).erase("spell"); po.cards[i].merge({"sp": best[i][0], "v": best[i][1], "mods": [], "lvl": 1, "art": 900 + i * 41}, true)
			await wait(1.2); lit(false); var last: int = po.cards.size() - 1
			while po.at < last:
				if po.turned: await wait(0.25); await click(); await wait(0.2)
				else: await frame()
			lit(true); await wait(0.9); await click(); ev("flip")
			while not po.turned: await frame()
			ev("turned"); await wait(1.8)
		await wait(0.6); mark("ring", false); hud.close_window(false)
	if want("altar"):
		G.state.packs = []; for i in 3: G.state.packs.append({"uid": G.uid(), "b": G.ESS, "g": 2})
		G.state.packs.append({"uid": G.uid(), "b": G.ESS, "g": 5}); var al := {}
		for b in G.state.buildings: if b.type == "imbue_altar": al = b
		hud.open_building(al); await wait(0.5); mark("altar", true); var lb := btn(hud.window, "Learn a card")
		if lb != null: await glide(spot(lb), 0.45); await wait(0.15); await click(); ev("learn")
		await wait(4.0); mark("altar", false); hud.close_window(false)
	print("HARV done"); pk.get_tree().quit()
