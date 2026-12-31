func fr2() -> int: return Engine.get_process_frames()
func pay_all() -> void: for h in G.state.crew: h["paid"] = int(G.state.day)
func somebody(kind: String, look_sheet: String, card_: Dictionary, price: int) -> Dictionary:
	var s := Sprite2D.new(); s.texture = DB.t("actors/" + look_sheet); s.hframes = 17; s.vframes = Looks.ROWS; s.offset = Vector2(0, -17); w.ents.add_child(s); s.position = w.town.till(); var who: Dictionary = G.visitor(kind)
	who["known"] = true; who["loyal"] = 60; who["visits"] = 5; who["talked"] = 1
	var c := {"n": s, "state": "queue", "card": card_, "goods": [], "price": price, "kind": kind, "t": 0.0, "age": 0.0, "goal": s.position, "patience": 90.0, "wait0": 90.0, "stuck": 0.0, "side": 1.0, "exact": true, "who": who, "ready": true}
	w.town.customers.append(c); w.town.queue.append(c); return c
func mk(sp: String, v: int, fin := "") -> Dictionary:
	var c := {"uid": G.uid(), "sp": sp, "v": v, "mods": [], "lvl": 1, "grade": "essence", "gen": 0, "stall": true, "show": false, "bond": 0, "bonus": 1.0, "mint": true, "art": 7}
	if fin != "": c["finish"] = fin
	G.state.cards.append(c); return c
func run(k) -> void:
	setup(k); G.state.hall_level = 3; w.enter_shop(false); w.rebuild_shop(); await wait(0.5); G.state.time = DB.DAY_LEN * (1.0 + 15.0 / 24.0); G.state["shop_open"] = false; var fr: Rect2i = w.shop_rect(); stock_cards(80); G.state.journal = DB.JOURNAL.size()
	G.state["biomes_seen"] = DB.ZONE_ORDER.duplicate(); hud.toasts.visible = false; hand(true); var al := {}
	for b in G.state.buildings: if b.type == "imbue_altar": al = b
	if want("short"):
		G.state.packs = [{"uid": G.uid(), "b": G.ESS, "g": 4}] if false else []; quiet(); for i in 3: G.state.packs.append({"uid": G.uid(), "b": G.ESS, "g": 1})
		at = Vector2(250, 250); _send(at); hud.open_building(al); await wait(0.4); mark("short", true); await wait(0.25)
		var lb := btn(hud.window, "Learn a card")
		if lb != null: await glide(spot(lb), 0.5)
		await wait(1.6); mark("short", false); hud.close_window(false); await wait(0.2)
	if want("learn"):
		for sp in DB.species: if sp != "sea_serpent" and DB.species[sp].has("biome"): G.mark_printed(String(sp), 4)
		for id in Ring.SPELLS: (G.state.get_or_add("found_spells", {}) as Dictionary)[id] = 1
		for b in DB.BIOMES: G.town(b)["found"] = true
		G.imbue_only = "creature"; G.state.packs = []; for i in 2: G.state.packs.append({"uid": G.uid(), "b": G.ESS, "g": 5})
		for i in 3: G.state.packs.append({"uid": G.uid(), "b": G.ESS, "g": 4})
		for i in 5: G.state.packs.append({"uid": G.uid(), "b": G.ESS, "g": 3})
		at = Vector2(300, 260); _send(at); hud.open_building(al); await wait(0.5); mark("learn", true); var lb := btn(hud.window, "Learn a card")
		if lb != null: await glide(spot(lb), 0.4); await wait(0.1); await click(); ev("learn")
		await glide(Vector2(470, 300), 0.3); await wait(0.1); await click(); ev("reveal"); await wait(3.0); mark("learn", false); hud.close_window(false); await wait(0.2)
	for q in [["sale", "ember_drake", 3, "holo", "collector", 7600], ["sale2", "sea_serpent", 4, "", "patron", 24000]]:
		if not want(String(q[0])): continue
		if G.state.buildings.filter(func(b): return String(b.type) == "d_skeleton").is_empty(): dress("museum")
		var c1 := mk(String(q[1]), int(q[2]), String(q[3])); var sh := "villager_a"; var cu := somebody(String(q[4]), sh, c1, int(q[5])); cu["greeted"] = true; at = Vector2(430, 300); _send(at); p.position = w.town.till() - w.town.till_dir() * 14.0
		G.haggle_setup(cu); cu.lot = int(q[5]); cu.open = int(q[5]); cu.limit = int(int(q[5]) * 1.4); cu.margin = 0.4
		hud.open(SaleWindow.new(hud, w.town, cu)); await wait(0.5); mark(String(q[0]), true); await wait(0.45); var keys_ := []
		for b in hud.window.find_children("*", "Button", true, false): if (b as Button).is_visible_in_tree() and String(b.text).replace(",", "").is_valid_int(): keys_.append(b)
		print("HARV asks ", keys_.map(func(b): return b.text))
		if keys_.size() > 1: await glide(spot(keys_[2 if q[0] == "sale2" else 1]), 0.35); await wait(0.08); await click(); ev("ask")
		await wait(0.55); var sb := btn(hud.window, "Sell for")
		if sb != null: await glide(spot(sb), 0.35); await wait(0.08); await click(); ev("sold")
		await wait(1.8); mark(String(q[0]), false); hud.close_window(false); await wait(0.2)
	hand(false)
	if want("work2"):
		var br: Rect2i = w.back_rect(); for b in G.state.buildings.duplicate(): if br.has_point(Vector2i(int(b.tx), int(b.ty))) and String(b.type) != "imbue_altar": w.town._remove_node(b); G.state.buildings.erase(b)
		var got := []; var x := br.position.x + 2
		for ty in ["paper_mill", "ink_vat", "card_press", "card_cutter"]:
			var done := false
			for yy in range(br.position.y + 2, br.end.y - 2):
				if done: break
				for xx in range(x, br.end.x - 2):
					if w.town.can_place(ty, Vector2i(xx, yy), 0, true) == "": var b := put_piece(ty, Vector2i(xx, yy)); if not b.is_empty(): got.append(b); done = true; x = xx + int(DB.fix(ty, 0).tw) + 1; break
		for b in got: b.lvl = 5; w.town.restyle(b)
		var mid := Vector2.ZERO; for b in got: mid += w.town.mid_of(b) / got.size()
		G.add_hands(3); print("HARV hands ", G.fill_posts(), " ", G.state.crew.map(func(h): return [h.get("name"), h.get("post"), h.get("paid")])); pay_all(); for id in DB.ITEM_ORDER: G.state.items[id] = 900
		for b in got:
			if b.type == "ink_vat": for m in ["woad", "berries", "marigold", "soot"]: Loads.put(b, m, 60)
			elif b.type == "paper_mill": Loads.put(b, "", 60)
		p.visible = false; bare(); cam_on(w.town.mid_of(got[2]) + Vector2(6, 6), 8.0 / 3.0); Engine.time_scale = 5.0; await wait(9.0); Engine.time_scale = 1.0; await wait(0.3); mark("work2", true)
		for i in 120:
			for b in got: w.town._seen[int(b.uid)] = Time.get_ticks_msec() / 1000.0
			await frame()
		mark("work2", false); p.visible = true; bare(false)
	if want("work3"):                                                   # three helpers, each at a machine: paper, ink, the press
		var bq: Rect2i = w.back_rect(); for b in G.state.buildings.duplicate(): if bq.has_point(Vector2i(int(b.tx), int(b.ty))): w.town._remove_node(b); G.state.buildings.erase(b)
		var row := []; var x2 := bq.position.x + 3
		for ty in ["paper_mill", "ink_vat", "card_press"]:
			var ok_ := false
			for xx in range(x2, bq.end.x - 2):
				if ok_: break
				if w.town.can_place(ty, Vector2i(xx, bq.position.y + 3), 0, true) == "": var b := put_piece(ty, Vector2i(xx, bq.position.y + 3)); if not b.is_empty(): row.append(b); ok_ = true; x2 = xx + int(DB.fix(ty, 0).tw) + 1
		print("HARV row ", row.map(func(b): return [b.type, b.tx, b.ty])); for b in row: b.lvl = 3; w.town.restyle(b)
		G.state.crew = []; G.add_hands(3); pay_all(); for h in G.state.crew: h["post"] = ""
		G.set_post(G.state.crew[0], str(int(row[0].uid))); G.set_post(G.state.crew[1], str(int(row[1].uid))); G.set_post(G.state.crew[2], "line"); pay_all()
		for m in ["woad", "berries", "marigold", "soot"]: Loads.put(row[1], m, 90)
		Loads.put(row[0], "", 90); for sp in ["ember_drake", "thunder_ram", "moss_wolf"]: G.mark_printed(sp, 1); print("HARV queued ", G.reprint("%s:1" % sp, 6).size())
		for id in DB.ITEM_ORDER: G.state.items[id] = 6 if id == "paper" else 40      # (short of paper, ink enough to print with: work at each of them)
		var mid3 := Vector2.ZERO; for b in row: mid3 += w.town.mid_of(b) / row.size()
		p.visible = false; bare(); cam_on(mid3 + Vector2(0, 10), 8.0 / 3.0); Engine.time_scale = 5.0; await wait(12.0); Engine.time_scale = 1.0; await wait(0.3); print("HARV posts ", G.state.crew.map(func(h): return [h.get("name"), h.get("post"), h.get("job", "")])); 
		for f in w.town.folk: var sp3: Vector2 = w.town.staff_spot(w.town._post_of(f.h)); print("HARV spot ", f.h.name, " ", sp3, " from ", f.n.position); if sp3 != Vector2.ZERO: f.n.position = sp3; f.goal = sp3
		await wait(0.8); mark("work3", true)
		for i in 100:
			for b in row: w.town._seen[int(b.uid)] = Time.get_ticks_msec() / 1000.0
			await frame()
		mark("work3", false); p.visible = true; bare(false)
	if want("crowd2"):
		dress("museum"); for q in [[5, 6], [5, 9], [17, 9], [10, 7], [10, 10], [14, 7]]: var b := put_piece("market_stall", fr.position + Vector2i(q[0], q[1])); if not b.is_empty(): G.case_fill(b, "best")
		bare(); if G.state.crew.is_empty(): G.add_hands(3); G.fill_posts()
		pay_all(); G.state["shop_open"] = true; G.gap_scale = 0.004; w.town.cust_t = 0.0; Engine.time_scale = 4.0; p.visible = false; cam_on(Vector2(fr.position.x + fr.size.x * 0.5, fr.position.y + 5.4) * 16.0, 4.0 / 3.0)
		for i in 260:
			if i % 5 == 0: w.town.cust_t = 0.0
			await frame()
			if w.town.customers.size() >= 10: break
		Engine.time_scale = 1.0; for i in 12: await frame()
		print("HARV in shop ", w.town.customers.size(), " queue ", w.town.queue.size()); mark("crowd2", true); var gold0 := int(G.state.gold)
		for i in 330:
			await frame()
			if int(G.state.gold) != gold0: gold0 = int(G.state.gold); ev("gold")
		mark("crowd2", false); G.gap_scale = 1.0; p.visible = true; bare(false); G.state["shop_open"] = false
	if want("crowd3"):                                                  # the same with something in the cases for every budget: people look, choose and go to pay
		G.sure_sale = true; dress("museum"); for q in [[5, 6], [5, 9], [17, 9], [10, 7], [10, 10], [14, 7]]: var b := put_piece("market_stall", fr.position + Vector2i(q[0], q[1])); if not b.is_empty(): G.case_fill(b, "mix")
		bare(); if G.state.crew.is_empty(): G.add_hands(3); G.fill_posts()
		pay_all(); G.state["shop_open"] = true; G.gap_scale = 0.004; w.town.cust_t = 0.0; Engine.time_scale = 4.0; p.visible = false; cam_on(Vector2(fr.position.x + fr.size.x * 0.5, fr.position.y + 5.4) * 16.0, 4.0 / 3.0)
		for i in 200:
			if i % 5 == 0: w.town.cust_t = 0.0
			await frame()
			if w.town.customers.size() >= 9: break
		Engine.time_scale = 1.0; for i in 12: await frame()
		print("HARV in shop ", w.town.customers.size(), " queue ", w.town.queue.size()); mark("crowd3", true); var gold1 := int(G.state.gold)
		for i in 240:
			if i % 24 == 0: w.town.cust_t = 0.0
			await frame()
			if int(G.state.gold) != gold1: gold1 = int(G.state.gold); ev("gold")
		mark("crowd3", false); G.gap_scale = 1.0; p.visible = true; bare(false); G.state["shop_open"] = false; G.sure_sale = false
	if want("till"):                                                    # the counter on a busy afternoon: two sales, a beat and three beats in
		dress("museum"); for q in [[5, 6], [5, 9], [17, 9], [10, 7]]: var b := put_piece("market_stall", fr.position + Vector2i(q[0], q[1])); if not b.is_empty(): G.case_fill(b, "best")
		var tw = w.town; for c in tw.customers: if is_instance_valid(c.n): c.n.queue_free()
		tw.customers.clear(); tw.queue.clear(); G.state["shop_open"] = true; G.gap_scale = 1e6; tw.cust_t = 1e6; bare(); hud.toasts.visible = false; var i5 := 0
		for q5 in [["browser", "c", "thunder_ram", 2, 1840], ["collector", "f", "storm_hawk", 3, 4120], ["browser", "a", "maple_stag", 2, 2260], ["patron", "h", "frost_lynx", 3, 5380], ["browser", "d", "gem_serpent", 2, 1520]]:
			var sh5 := "villager_" + String(q5[1]) if ResourceLoader.exists("res://assets/actors/villager_%s.png" % q5[1]) else "villager_a"; var c5 := somebody(String(q5[0]), sh5, mk(String(q5[2]), int(q5[3])), int(q5[4])); c5["exact"] = i5 == 1; G.haggle_setup(c5); c5["ready"] = i5 == 0
			c5.n.position = tw.till() + tw.till_dir() * tw.line_gap() * i5; c5.goal = c5.n.position; tw.bubble(c5); i5 += 1
		cam_on(Vector2(fr.position.x + fr.size.x * 0.5, fr.position.y + 8.0) * 16.0, 4.0 / 3.0); p.visible = true; p.position = tw.till() - tw.till_dir() * 14.0; p.aim = tw.till_dir(); await wait(0.9); mark("till", true); var t5 := fr2()
		for at5 in [13, 43]:
			while fr2() - t5 < at5: await frame()
			var c6: Dictionary = tw.queue[0]; tw.serve(c6, int(c6.price), true); ev("sold")
		while fr2() - t5 < 90: await frame()
		mark("till", false); G.gap_scale = 1.0; bare(false); G.state["shop_open"] = false
	if want("tourney"):
		dress("tavern"); for b in G.state.buildings.filter(func(q): return q.type == "market_stall" or q.type == "tavern"): w.town._remove_node(b); G.state.buildings.erase(b)
		clear_decor(); var n := 0
		var mid2 := Vector2.ZERO
		for q in [[4, 5], [11, 5], [18, 5], [4, 9], [11, 9], [18, 9]]:
			var t2: Vector2i = fr.position + Vector2i(q[0], q[1]); w.town.place_rot = 0
			if w.town.can_place("tavern", t2, 0, true) == "" and w.town.place_at("tavern", t2): n += 1; mid2 += w.town.mid_of(G.state.buildings[-1])
		mid2 /= maxf(1.0, n)
		var ppl := []; for k6 in DB.HOST_SEATS * n: ppl.append({"name": "P%d" % k6, "rate": 0.4, "look": k6 * 3, "hue": fmod(k6 * 0.13, 1.0), "arrive": 8.0, "st": "seated", "seat": k6, "paid": 0, "place": 0})
		G.state["host"] = {"day": int(G.state.day), "tier": 0, "seed": 5, "phase": "reg", "you": -1, "people": ppl, "fees": 0, "sales": 0, "prizes": 0, "size": 0, "draws": [], "wins": [], "matches": [], "semis": [], "log": []}; w.town._clear_sitters(); bare(); p.visible = false
		cam_on(mid2 + Vector2(0, -6), 2.0); await wait(1.2); print("HARV tables ", n, " sitters ", w.town.sitters.size()); mark("tourney", true); await wait(2.4); mark("tourney", false); p.visible = true; bare(false); G.state.erase("host"); w.town._clear_sitters()
	if want("tourney2"):
		for id in DB.ITEM_ORDER: G.state.items[id] = 900
		G.state.day = G.day_of(G.state.time); await wait(0.4)
		for b in G.state.buildings.filter(func(q): return q.type == "market_stall" or q.type == "tavern" or q.type == "goods_rack"): w.town._remove_node(b); G.state.buildings.erase(b)
		dress("museum"); clear_decor(); var n4 := 0; var mid4 := Vector2.ZERO
		for ty4 in [4, 8]:
			var x4 := 7; var in_row := 0
			while x4 < fr.size.x - 4 and in_row < 2:
				var t4: Vector2i = fr.position + Vector2i(x4, ty4); w.town.place_rot = 0
				if w.town.can_place("tavern", t4, 0, true) == "" and w.town.place_at("tavern", t4): n4 += 1; in_row += 1; mid4 += w.town.mid_of(G.state.buildings[-1]); x4 += 7
				else: x4 += 1
		mid4 /= maxf(1.0, n4); for q4 in [["d_boar_head", 19, 0], ["d_shields", 14, 0], ["d_gramophone", 24, 3], ["d_palm", 25, 8], ["d_palm", 0, 9]]: put_piece(String(q4[0]), fr.position + Vector2i(int(q4[1]), int(q4[2])))
		var pp4 := []; for k6 in DB.HOST_SEATS * n4: pp4.append({"name": "P%d" % k6, "rate": 0.4, "look": k6 * 3, "hue": fmod(k6 * 0.13, 1.0), "arrive": 8.0, "st": "seated", "seat": k6, "paid": 0, "place": 0})
		G.state["shop_open"] = true; G.gap_scale = 1e6; w.town.cust_t = 1e6
		G.state["host"] = {"day": int(G.state.day), "tier": 0, "seed": 5, "phase": "reg", "you": -1, "people": pp4, "fees": 0, "sales": 0, "prizes": 0, "size": 0, "draws": [], "wins": [], "matches": [], "semis": [], "log": []}; w.town._clear_sitters(); bare(); p.visible = false
		cam_on(mid4 + Vector2(0, -8), 2.0); await wait(1.2); print("HARV tables ", n4, " sitters ", w.town.sitters.size()); mark("tourney2", true); await wait(2.4); mark("tourney2", false); p.visible = true; bare(false); G.state.erase("host"); w.town._clear_sitters()
	if want("fronts"):
		w.leave(); await wait(0.4); G.state.time = DB.DAY_LEN * (1.0 + 11.0 / 24.0); w.weather = "clear"; bare(); p.visible = false; p.position = w.shop_door() + Vector2(0, -26); p.aim = Vector2.UP; p.auto_aim = Vector2.UP; w.cam.zoom = Vector2(2, 2); w.cam.reset_smoothing(); G.state.hall_level = 1; w.town.refresh_facade(); await wait(1.2); mark("fronts", true); await wait(0.5)
		for lv in range(2, 7):
			G.state.hall_level = lv; w.town.refresh_facade(); FxSheet.play(w.fx_root, "gleam", w.shop_door() + Vector2(-26, -30), "magic_gold"); FxSheet.play(w.fx_root, "gleam", w.shop_door() + Vector2(30, -44), "magic_gold"); w.puff(w.shop_door() + Vector2(-30, 2), 8, Color("d8c8a0"), 20.0, 0.4); w.puff(w.shop_door() + Vector2(30, 2), 8, Color("d8c8a0"), 20.0, 0.4); Sfx.play("build", 0.8); ev("front %d" % lv); await wait(0.5)
		await wait(1.0); mark("fronts", false); bare(false); w.cam.zoom = Vector2.ONE; p.auto_aim = Vector2.ZERO
	if want("hall"):
		if w.in_shop(): w.leave(); await wait(0.4)
		G.state.time = DB.DAY_LEN * (1.0 + 11.0 / 24.0); w.weather = "clear"; bare(); G.state["grand_hall"] = 0; w.town.grand_sync(); var g: Sprite2D = w.town.grand; p.position = g.position + Vector2(-20, 48); p.aim = Vector2.UP; p.auto_aim = Vector2.UP; w.cam.reset_smoothing(); await wait(1.6); mark("hall", true); await wait(0.25)
		for k2 in range(1, 13):
			G.state["grand_hall"] = k2; w.town.grand_sync(); w.puff(g.position + Vector2(randf_range(-60, 60), 0), 10, Color("d8c8a0"), 26.0, 0.4); Sfx.play("build", 0.7); ev("stage %d" % k2); await wait(0.25)
		await wait(1.8); mark("hall", false); bare(false)
	print("HARV done"); pk.get_tree().quit()
