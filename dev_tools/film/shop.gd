const SETS := {
	"museum": ["navy", "", [["d_dragon_skull", 10, 0], ["d_fossil", 14, 0], ["d_boar_head", 19, 0], ["d_plush_shelf", 22, 0], ["d_skeleton", 1, 4], ["d_dragon_egg", 6, 3], ["d_geode", 8, 3], ["d_slime_lamp", 0, 3], ["d_slime_lamp", 25, 3], ["d_beast_rug", 16, 5], ["d_paper_dragon", 20, 5], ["d_chess_table", 20, 7], ["d_stone_guardian", 4, 13], ["d_stone_guardian", 20, 13], ["d_big_plush", 23, 4], ["d_beast_rug", 3, 8]]],
	"tavern": ["", "", [["d_boar_head", 19, 0], ["d_shields", 14, 0], ["d_antlers", 22, 0], ["d_wine_rack", 24, 1], ["d_hearth", 0, 2], ["d_tavern_table", 5, 3], ["d_tavern_table", 5, 7], ["d_rag_rug", 0, 5], ["d_settle", 0, 5], ["d_gramophone", 19, 2], ["d_chess_table", 17, 5], ["d_beanbag", 24, 5], ["d_cactus", 25, 4], ["d_harvest_table", 20, 7], ["d_lantern_hook", 10, 0]]],
	"print": ["green", "", [["d_type_case", 14, 0], ["d_ink_shelf", 10, 0], ["d_paint_tide", 19, 0], ["d_paint_dry", 22, 0], ["d_antique_press", 1, 4], ["d_card_tower", 5, 4], ["d_drying_line", 3, 7], ["d_big_rug", 18, 6], ["d_giant_card", 19, 3], ["d_prize_machine", 23, 3], ["d_palm", 25, 7], ["d_palm", 0, 8], ["d_armchair", 18, 6], ["d_armchair", 20, 6]]],
	"grand": ["", "parquet", [["d_stained_glass", 13, 0], ["d_grand_piano", 1, 4], ["d_marble_bust", 5, 3], ["d_marble_bust", 8, 3], ["d_koi_pond", 21, 6], ["d_mushroom_lamp", 25, 6], ["d_flower_arch", 21, 2], ["d_model_railway", 5, 7], ["d_floating_books", 16, 5], ["d_rune_circle", 15, 6], ["d_telescope", 19, 4], ["d_treasure_chest", 1, 8]]]}
func clear_decor() -> void:
	for b in G.state.buildings.duplicate(): if Decor.is_decor(String(b.type)): w.town._remove_node(b); G.state.buildings.erase(b)
func put_piece(id: String, t: Vector2i, rot := 0) -> Dictionary:
	w.town.place_rot = rot; var why: String = w.town.can_place(id, t, rot, true)
	if why != "": print("HARV cannot ", id, " ", why); return {}
	return G.state.buildings[-1] if w.town.place_at(id, t) else {}
func dress(nm: String, noisy := false) -> void:
	clear_decor(); G.state["finish"] = {}; var fin: Array = SETS[nm]; var fr: Rect2i = w.shop_rect()
	if fin[0] != "": w.town.set_finish("front", "wall", fin[0])
	if fin[1] != "": w.town.set_finish("front", "floor", fin[1])
	for it in fin[2]: put_piece(String(it[0]), fr.position + Vector2i(int(it[1]), int(it[2])))
	w.town.net_look()
func cam_on(q: Vector2, z := 1.0) -> void: p.position = q; p.vel = Vector2.ZERO; w._limits(); w.cam.zoom = Vector2(z, z); w._limits(); w.cam.zoom = Vector2(z, z); w.cam.reset_smoothing()
func stock_cards(n := 40) -> void:
	var pool := ["thunder_ram", "gem_serpent", "ember_drake", "frost_lynx", "elder_morel", "storm_hawk", "lava_golem", "shard_lizard", "moss_wolf", "winter_elk", "sun_cobra", "maple_stag", "star_stag", "crystal_golem", "ice_golem", "thistle_boar", "prism_moth", "capling"]
	for i in n: G.state.cards.append({"uid": G.uid(), "sp": pool[i % pool.size()], "v": [0, 1, 2, 1, 3, 2, 4][i % 7], "mods": [], "lvl": 1, "grade": "essence", "gen": 0, "stall": false, "show": false, "bond": 0, "bonus": 1.0, "mint": false, "art": 1000 + i * 31})
func fr2() -> int: return Engine.get_process_frames()
func run(k) -> void:
	setup(k); G.state.hall_level = 2; w.enter_shop(false); w.rebuild_shop(); await wait(0.5); G.state.time = DB.DAY_LEN * (1.0 + 15.0 / 24.0); G.state["shop_open"] = false; var fr: Rect2i = w.shop_rect(); main.cursor.self_modulate.a = 0.0; bare()
	for b in G.state.buildings.filter(func(b): return b.type == "market_stall"): w.town._remove_node(b); G.state.buildings.erase(b)
	stock_cards(60); G.state.journal = DB.JOURNAL.size(); print("HARV room ", fr)
	if want("decor"):
		clear_decor(); G.state["finish"] = {}; cam_on(Vector2(fr.position.x + fr.size.x * 0.5, fr.position.y + 4.6) * 16.0, 4.0 / 3.0); p.visible = false; await wait(0.8); mark("decor", true); await wait(0.35)
		w.town.set_finish("front", "wall", "navy"); ev("wall"); for i in 6: await frame()
		w.town.set_finish("front", "floor", "parquet"); ev("floor"); for i in 6: await frame()
		var line: Array = [["market_stall", 5, 6], ["market_stall", 5, 9], ["market_stall", 17, 9]] + (SETS.museum[2] as Array).filter(func(q): return not (q[0] == "d_beast_rug" and q[1] == 3) and not (q[0] in ["d_dragon_skull", "d_boar_head", "d_plush_shelf"])) + [["d_palm", 11, 9], ["d_armchair", 14, 9], ["d_giant_card", 13, 3]]
		for it in line:
			var b := put_piece(String(it[0]), fr.position + Vector2i(int(it[1]), int(it[2]))); if not b.is_empty() and b.type == "market_stall": G.case_fill(b, "best")
			ev("piece " + String(it[0])); for i in 4: await frame()
		await wait(1.2); mark("decor", false); p.visible = true
	if want("build"):                                                   # the Build screen itself: a piece from the list, carried over, set down
		clear_decor(); G.state["finish"] = {}; bare(false); quiet(); hud.toasts.visible = false; G.state.hall_level = 4; w.town.set_finish("front", "wall", "navy"); w.town.set_finish("front", "floor", "parquet")
		for q in [["market_stall", 5, 7], ["market_stall", 5, 10]]: var b := put_piece(String(q[0]), fr.position + Vector2i(int(q[1]), int(q[2]))); if not b.is_empty() and b.type == "market_stall": G.case_fill(b, "best")
		DecorScreen.tab = "decor"; DecorScreen.kind = "showpiece"; DecorScreen.theme_set = ""; p.position = Vector2(fr.position.x + fr.size.x * 0.5, fr.position.y + 6.0) * 16.0; p.visible = false; hud.open_decor(); await wait(0.6); var ds = hud.decor; warp = true; at = Vector2(250, 250); hand(true); _send(at); await wait(0.2)
		print("HARV rows ", ds.shelf.rows.map(func(r): return [r.id, int(r.get_global_rect().position.y), G.build_lock(r.id), DecorShelf.ready_(r.id)])); mark("build", true)
		for it in [["d_skeleton", 1, 4], ["d_grove_tree", 22, 4], ["d_aquarium", 17, 4], ["d_grand_piano", 19, 7]]:
			var t0 := fr2(); var row = null; for r in ds.shelf.rows: if r.id == it[0]: row = r
			if row == null: print("HARV no row ", it); continue
			await glide(spot(row) + Vector2(-26, 3), 0.33); await click(0.04); if w.town.placing != it[0]: print("HARV not picked up: ", it[0], " but ", w.town.placing)
			var fx: Dictionary = DB.fix(String(it[0]), 0); var goal: Vector2 = Vector2(fr.position.x + int(it[1]) + int(fx.tw) / 2.0, fr.position.y + int(it[2]) + int(fx.th) - 0.4) * 16.0
			await glide(w.get_viewport().get_canvas_transform() * goal, 0.36, -0.12); print("HARV at ", it, " ghost tile ", w.town._place_tile() - fr.position, " why ", w.town.can_place(String(it[0]), w.town._place_tile())); await click(0.04); ev("set " + String(it[0]))
			if w.town.placing != "": w.town.stop_placing(); ds.picked = ""
			while fr2() - t0 < 30: await frame()
		await wait(0.8); mark("build", false); warp = false; hand(false); if hud.decor != null: hud.decor.close()
		G.state.hall_level = 2
		p.visible = true; bare()
	if want("styles"):
		for b in G.state.buildings.filter(func(q): return q.type == "market_stall"): w.town._remove_node(b); G.state.buildings.erase(b)
		p.visible = false; cam_on(Vector2(fr.position.x + fr.size.x * 0.5, fr.position.y + 4.6) * 16.0, 4.0 / 3.0); await wait(0.5); mark("styles", true)
		for nm in ["tavern", "print", "grand", "museum"]: dress(nm); ev("style " + nm); await wait(1.0)
		mark("styles", false); p.visible = true
	if want("models"):
		var br: Rect2i = w.back_rect(); for b in G.state.buildings.duplicate(): if br.has_point(Vector2i(int(b.tx), int(b.ty))) and String(b.type) != "imbue_altar": w.town._remove_node(b); G.state.buildings.erase(b)
		var got := []; var x := br.position.x + 2
		for ty in ["paper_mill", "ink_vat", "card_press", "card_cutter"]:
			var done := false
			for yy in range(br.position.y + 2, br.end.y - 2):
				if done: break
				for xx in range(x, br.end.x - 2):
					if w.town.can_place(ty, Vector2i(xx, yy), 0, true) == "": var b := put_piece(ty, Vector2i(xx, yy)); if not b.is_empty(): got.append(b); done = true; x = xx + int(DB.fix(ty, 0).tw) + 1; break
		print("HARV stations ", got.map(func(b): return [b.type, b.tx, b.ty, b.lvl])); var mid := Vector2.ZERO
		for b in got: mid += w.town.mid_of(b) / got.size()
		p.visible = false; cam_on(mid + Vector2(0, 14), 2.0); await wait(0.6); mark("models", true); await wait(0.5)
		for lv in range(2, 6):
			for b in got: b.lvl = lv; w.town.restyle(b); G.changed.emit(); FxSheet.play(w.fx_root, "gleam", w.town.mid_of(b) + Vector2(0, -8), "magic_gold"); Sfx.play("place", 0.5)
			Sfx.play("build", 0.9); ev("level %d" % lv); await wait(0.5)
		await wait(0.8); mark("models", false); p.visible = true
		if want("work"):
			G.add_hands(4); G.fill_posts(); for id in DB.ITEM_ORDER: G.state.items[id] = 900
			for b in got:
				if b.type == "ink_vat": for m in ["woad", "berries", "marigold", "soot"]: Loads.put(b, m, 60)
				elif b.type == "paper_mill": Loads.put(b, "", 60)
			p.position = w.town.mid_of(got[0]) + Vector2(-14, 70); p.visible = false; cam_on(mid + Vector2(0, 14), 2.0); Engine.time_scale = 6.0; await wait(3.0); Engine.time_scale = 1.0; await wait(0.3); mark("work", true)
			for i in 100:
				for b in got: w.town._seen[int(b.uid)] = Time.get_ticks_msec() / 1000.0
				await frame()
			mark("work", false)
	if want("crowd"):
		if not want("decor") or true: dress("museum"); for q in [[5, 6], [5, 9], [17, 9], [10, 7], [10, 10]]: var b := put_piece("market_stall", fr.position + Vector2i(q[0], q[1])); if not b.is_empty(): G.case_fill(b, "best")
		G.state["shop_open"] = true; G.gap_scale = 0.01; w.town.cust_t = 0.0; Engine.time_scale = 7.0; cam_on(Vector2(fr.position.x + fr.size.x * 0.5, fr.position.y + 8.0) * 16.0, 4.0 / 3.0); p.position = w.town.till() - w.town.till_dir() * 14.0; p.aim = w.town.till_dir(); await wait(5.0); Engine.time_scale = 1.0
		print("HARV in shop ", w.town.customers.size(), " queue ", w.town.queue.size()); mark("crowd", true); await wait(4.0); mark("crowd", false); G.gap_scale = 1.0
	print("HARV done"); pk.get_tree().quit()
