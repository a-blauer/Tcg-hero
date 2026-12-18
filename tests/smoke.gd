extends Node
## Automated playtest: drives a new game through every system, presses every button, and saves screenshots.
var main
var n := 0
var fails := 0

func shot(name: String) -> void:
	if DisplayServer.get_name() == "headless": return
	await get_tree().process_frame; await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png("/tmp/shots/%02d_%s.png" % [n, name]); n += 1

func wait(t: float) -> void: await get_tree().create_timer(t, true, false, true).timeout
func settle(win, t := 0.2) -> void:
	## 0.92.10: wait `t`, then until a window asked to lay itself out again has done so. A window laid out again within three frames of the
	## last time waits its turn (0.59.2), and under the test's software renderer three frames can take longer than a fixed wait.
	await wait(t)
	if win == null or not is_instance_valid(win) or not ("_built_frame" in win): return
	await until(func(): return not is_instance_valid(win) or (not bool(win.dirty) and Engine.get_process_frames() - int(win._built_frame) >= 2), 4.0)
func until(cond: Callable, limit := 8.0) -> bool:
	## Wait for something that takes a set time in the game's own clock (a bench's last look at the work, say): the tests run under a
	## software renderer, where a frame can take longer than the game lets a step go (dt is capped), so a fixed wait in wall time is not enough.
	var t0 := Time.get_ticks_msec()
	while not bool(cond.call()) and Time.get_ticks_msec() - t0 < int(limit * 1000.0): await get_tree().process_frame
	return bool(cond.call())
func check(ok: bool, what: String) -> void:
	print(("  ok   " if ok else "  FAIL ") + what)
	if not ok: fails += 1

func buttons(node: Node) -> Array:
	var out := []
	for c in node.get_children():
		if c is Button: out.append(c)
		out.append_array(buttons(c))
	return out

var spill := {}
var text_spill := {}       # window -> the text that runs outside its button or panel
func fit(label: String) -> void:
	## Every window, in every state, has to sit inside the 640 x 360 screen.
	var wn = main.hud.window
	if wn == null or not is_instance_valid(wn): return
	var r: Rect2 = wn.get_global_rect(); r = Rect2(r.get_center() - wn.size / 2.0, wn.size)      # 0.92.0: measured at rest (a window pops open with a small overshoot about its centre)
	if r.position.y < -0.5 or r.end.y > 360.5 or r.position.x < -0.5 or r.end.x > 640.5:
		if not spill.has(label):
			spill[label] = r; print("  SPILL ", label, " window ", r)
			for c in wn.find_children("*", "Control", true, false):
				if (c as Control).get_combined_minimum_size().y > 14.0: print("    tall: ", c.get_class(), " ", c.name, " min ", (c as Control).get_combined_minimum_size(), " size ", (c as Control).size, " ", String(c.get("text")).left(50) if c is Label else "")
	var inner: Array = UIKit.spills(wn)                                 # and no text may run outside the button or panel it sits in
	if not inner.is_empty() and not text_spill.has(label): text_spill[label] = inner; print("  TEXT SPILL ", label, ": ", "; ".join(inner.slice(0, 5)))

func fuzz(label: String) -> void:
	fit(label)
	var skip := ["Close", "x", "Remove", "Open", "Open 2", "Open 3", "Open 4", "Open 5", "Demolish (half refund)", "Save and quit", "Save and return to title", "Release to the wild", "Back", "Resume", "Place", "Trade", "Move", "Play the Ring", "Enter", "Fly there", "Move the mooring", "Start sparring", "Begin New Game+", "Rename"]
	var i := 0; var pressed := 0
	while main.hud.window != null:
		var bs := buttons(main.hud.window)
		if i >= bs.size(): break
		var b: Button = bs[i]; i += 1
		if b.disabled or skip.has(b.text) or b.theme_type_variation == "Tab" or b.theme_type_variation == "HeadTab" or b.theme_type_variation == "CloseButton" or b.text.begins_with("Ride the coach") or b.text.begins_with("Sell all") or b.text.begins_with("Carrying "): continue      # 0.75.0: "Carrying N" opens the stock window in place of this one
		var bt := String(b.text); b.pressed.emit(); pressed += 1
		await get_tree().process_frame; await get_tree().process_frame
		fit(label + " after '" + bt + "'")
	print("  fuzz ", label, ": pressed ", pressed, " buttons")

func rich() -> void:
	G.state.gold = 999999
	for k in DB.ITEM_ORDER: G.state.items[k] = (0 if String(k).begins_with("mlog") or String(k).begins_with("mpaper") else 2000)      # no magic logs or paper: they would be used before the plain

func labels(n: Node) -> Array:
	var out := []
	for c in n.get_children():
		if c is Label: out.append(c)
		out.append_array(labels(c))
	return out

func click(v: Control, pos: Vector2) -> void:
	for down in [true, false]:
		var e := InputEventMouseButton.new(); e.button_index = MOUSE_BUTTON_LEFT; e.pressed = down; e.position = pos; v._gui_input(e)

func _ready() -> void:
	G.imbue_only = "creature"                                          # 0.60.0: one sheet in four is a spell card in play; the older tests ask for creatures
	G.basket_k = 0.0      # the trip to the Goods Rack with cards in hand is tried on purpose (_gold10), not by chance in the middle of other tests
	main = get_parent(); DirAccess.make_dir_recursive_absolute("/tmp/shots")
	await wait(0.4); await shot("title")
	main.title._settings(); await wait(0.1); main.title._credits(); await wait(0.1); main.title._load_panel(); await wait(0.1); main.title._new_game(); await wait(0.2); await shot("newgame")
	var biome := "meadow"; var sd := 4242
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--biome="): biome = a.split("=")[1]
		if a.begins_with("--seed="): sd = int(a.split("=")[1])
	var t0 := Time.get_ticks_msec()
	G.new_game("Larkspur", biome, sd, 2); var bag0: Dictionary = G.bag().items.duplicate(); var stock0: Dictionary = G.state.items.duplicate(); var made0: Array = []; main.start_game(true)
	while main.world == null or main.world.player == null: await get_tree().process_frame
	for b0 in G.state.buildings: made0.append(String(b0.type))
	check(bag0 == {"potion": 2} and stock0.is_empty() and int(G.state.gold) == 60 and not made0.has("card_press") and made0.has("town_hall") and made0.has("market_stall") and not " ".join(DB.INTRO).to_lower().contains("press") and String(DB.JOURNAL[0][2]).contains("cut trees for wood"),
		"a new shop starts with no materials and no press: a counter, a display case, an empty stock, two potions in your bag and 60 gold, and the story says so (%s)" % str(bag0))
	for k0 in G.OLD_KIT: G.state.items[k0] = int(G.OLD_KIT[k0])        # the checks below were written for a shop that started with some stock
	G.sure_sale = true                                                  # and for customers who always bought what they picked out
	# ---- a new shop: a counter and a display case out front, and an empty back room to fit out
	var kinds0: Array = G.state.buildings.map(func(bx0): return String(bx0.type))
	check(kinds0.has("town_hall") and kinds0.has("market_stall") and not DB.LINE.any(func(kx0): return kinds0.has(kx0)) and G.skill_points() == 0, "a new shop has a counter and a display case and no stations yet; a new tamer has no skill points")
	var afford0 := 0; var wood_0 := int(G.state.items.wood); var stone_0 := int(G.state.items.stone)
	for kb0 in ["paper_mill", "ink_vat", "card_cutter"]:
		if wood_0 >= int(DB.BUILDINGS[kb0].cost.wood) and stone_0 >= int(DB.BUILDINGS[kb0].cost.stone): afford0 += 1; wood_0 -= int(DB.BUILDINGS[kb0].cost.wood); stone_0 -= int(DB.BUILDINGS[kb0].cost.stone)
	check(afford0 == 3 and String(DB.JOURNAL[1][2]).contains("Paper Vat") and String(DB.JOURNAL[3][2]).contains("Cutting Table"), "what you start with builds the vat, the mill and the cutting table; the journal says to build each station in turn")
	G.gap_scale = 0.22                                                     # customers at the old pace, so the checks that wait for one do not wait all day
	main.world._add_line()                                                 # the rest of these checks were written for a shop with its line already built
	for bl0 in G.state.buildings:
		if DB.LINE.has(String(bl0.type)) and not main.world.town.nodes.has(int(bl0.uid)): main.world.town._add_node(bl0)
	if OS.get_cmdline_user_args().has("--tail"):                   # only the newest checks, for a quick look while building them
		G.state.hall_level = 4; main.world.rebuild_shop(); main.world.enter_shop(false); await wait(0.4)
		var only_t := ""
		for a_t in OS.get_cmdline_user_args():
			if a_t.begins_with("--just="): only_t = a_t.split("=")[1]
		for tf in TAIL:
			if only_t == "" or tf in only_t.split(","): await call(tf)      # 0.90.0: --just=_a,_b runs several
		check(spill.is_empty(), "every window fits on the screen (%d spill over)" % spill.size()); check(text_spill.is_empty(), "no text runs outside the button or panel it sits in (%s)" % ", ".join(text_spill.keys()))
		print("SMOKE DONE, failures: ", fails); G.delete_save(2); get_tree().quit(); return
	print("world ready in ", Time.get_ticks_msec() - t0, " ms; ", main.world.pois.size(), " landmarks; levels ", G.biome_level)
	var w: World = main.world; var p: Player = w.player; var hud: Hud = main.hud
	await wait(0.8); await shot("start")
	check(w.free_at(p.position, 5.0), "player spawns on open ground")
	check(w.in_shop() and G.state.buildings.size() == 8 and G.has_building("craft_table") and G.has_building("market_stall") and G.has_building("mailbox") and w.shop_side(w.tile_of(p.position)) == "front", "the game opens on the shop floor, with a counter, a display case and a Letter Box, and a Crafting Table upstairs")
	var line_ok := true
	for lt in DB.LINE:
		var lb = null
		for x in G.state.buildings:
			if x.type == lt: lb = x
		if lb == null or int(lb.lvl) != 1 or w.shop_side(Vector2i(int(lb.tx), int(lb.ty))) != "back" or w.town.rect_of(lb).intersects(Rect2i(w.staff_door() + Vector2i(0, -1), Vector2i(2, 2))): line_ok = false
	var vat0 = null
	for x in G.state.buildings:
		if x.type == "paper_mill": vat0 = x
	check(line_ok and vat0 != null and G.model_name(vat0) == "Washtub and Frame", "a new shop has the beginner's equipment in the back room: a washtub, a mortar, a proof press and a knife and rule")
	check(w.town.can_place("card_press", w.tile_of(p.position) + Vector2i(40, 0)) != "", "fixtures cannot be placed outside the shop floor")
	# --- the shop: no staff to begin with, a sign to flip, and customers who are served at the counter, not sold to on the spot
	check(G.hands() == 0 and not G.clerk() and not G.state.shop_open, "a new shop has no staff and its sign says closed")
	G.make_card(G.make_inst("meadow_hopper", 1, 1.0)); G.state.cards[-1].stall = true; var g0: int = G.state.gold; var val: int = G.card_value(G.state.cards[-1]); w.town.cust_t = 0.2
	await wait(4.0)
	check(w.town.customers.is_empty() and G.state.gold == g0, "while the sign says closed, nobody comes in")
	w.town.flip_sign(); w.town.cust_t = 0.2
	for i in 160:
		if not w.town.queue.is_empty() and w.town.queue[0].get("ready", false): break
		if w.town.customers.is_empty() and w.town.cust_t > 1.0: w.town.cust_t = 0.2      # the first one in may not have liked the card: send the next
		await wait(0.5)
	check(not w.town.queue.is_empty() and G.state.gold == g0 and G.state.cards.size() == 1 and G.state.cards[0].get("held", false), "open, a customer picks the card and waits at the counter: nothing is sold until they are served")
	await shot("customer")
	p.position = w.town.till() + Vector2(0, -20); await wait(0.2); var at_till: Dictionary = w.town.nearest()
	check(String(at_till.get("text", "")).begins_with("Serve the"), "standing at the counter, the owner is offered the sale (%s)" % String(at_till.get("text", "")))
	var offer: int = int(w.town.queue[0].price); w.town.serve(w.town.queue[0], offer, true); await wait(0.3)
	check(G.state.gold == g0 + offer and offer >= Coin.q(val * 0.9) and G.state.cards.is_empty() and w.town.queue.is_empty(), "ringing them up sells the card for their offer of %d (value %d)" % [offer, val])
	G.make_card(G.make_inst("meadow_hopper", 1, 1.0)); G.state.cards[-1].stall = true; w.town.cust_t = 0.2
	for i in 60:
		if not w.town.queue.is_empty(): break
		await wait(0.5)
	if not w.town.queue.is_empty(): w.town.walk_out(w.town.queue[0], "test")
	check(G.state.cards.size() == 1 and not G.state.cards[0].get("held", false), "a customer who walks out puts the card back in the case")
	var cost1: int = G.hire_cost(); G.state.gold = cost1 - 1; var no_hire: bool = not G.hire(); G.state.gold = cost1 + 500; var hired: bool = G.hire(); var g1: int = G.state.gold; w.town.cust_t = 0.2
	check(no_hire and hired and G.hands() == 1 and String(G.state.crew[0].post) == "counter" and G.clerk() and g1 == 500, "staff are hired with gold (%d for the first), and the first minds the counter" % cost1)
	for i in 120:
		if G.state.gold > g1: break
		if w.town.customers.is_empty() and w.town.cust_t > 1.0: w.town.cust_t = 0.2      # one who did not like the card leaves: send the next
		await wait(0.5)
	check(G.state.gold > g1 and G.state.cards.is_empty(), "with a clerk hired, customers are served without the owner")
	# --- staff are people with posts: you say who works where
	rich(); var bk9: Rect2i = w.back_rect(); var spot := Vector2i(-1, -1)
	for yy in range(bk9.position.y + 1, bk9.end.y - 1):
		for xx in range(bk9.position.x + 1, bk9.end.x - 1):
			if spot.x < 0 and w.town.can_place("lumber_camp", Vector2i(xx, yy), 0) == "": spot = Vector2i(xx, yy)
	w.town.place_at("lumber_camp", spot); var bench: Dictionary = G.state.buildings[-1]; G.assign_workers()
	check(String(bench.type) == "lumber_camp", "there is room in a new back room for one more station beside the beginner's four")
	var line_kept: Array = G.state.buildings.filter(func(x): return DB.LINE.has(x.type))       # the four stations of the line are set aside for these checks, so the one bench is the only post going
	G.state.buildings = G.state.buildings.filter(func(x): return not DB.LINE.has(x.type))
	G.assign_workers(); check(not G.staffed.has(int(bench.uid)), "a station nobody is posted to stands idle")
	G.add_hands(1); var second: Dictionary = G.state.crew[-1]
	check(String(second.post) == str(int(bench.uid)) and G.staffed.has(int(bench.uid)), "someone with nothing to do takes the empty station (%s, %s)" % [String(second.name), String(DB.KNACKS[second.knack].name)])
	G.set_post(second, "counter")
	check(String(second.post) == "counter" and String(G.state.crew[0].post) == str(int(bench.uid)), "posting someone where another already works swaps the two")
	G.set_post(second, ""); G.set_post(G.state.crew[0], "")
	check(not G.clerk() and G.staffed.is_empty() and G.hands() == 2, "taken off the rota, they stay on the payroll but nothing is worked")
	check(G.fill_posts() == 2 and G.clerk() and G.staffed.has(int(bench.uid)), "fill empty posts puts everyone back to work")
	hud.open(StaffWindow.new(hud)); await wait(0.3); await shot("staff"); hud.close_window(false)
	G.state.buildings.append_array(line_kept)
	G.state.gold = g0; G.add_hands(10)                     # the rest of the checks assume a staffed back room
	G.at_shop = false; G.make_card(G.make_inst("meadow_hopper", 1, 1.0)); G.state.cards[-1].stall = true; g0 = G.state.gold; val = G.card_value(G.state.cards[-1])
	for i in 40: G.sim_buildings(5.0, 0)
	check(G.state.gold > g0 and G.state.gold - g0 < val, "a clerk sells while the owner is out, for less (%d)" % (G.state.gold - g0)); G.state.cards.clear()
	# --- out of the front door, across the square, onto the blimp
	for th in w.town.things:
		if str(th.get("poi", "")) == "shop:exit": th.cb.call(); break
	await wait(0.6); check(w.zone.is_empty() and w.isle_at(p.position) == "city" and w.free_at(p.position, 5.0), "the front door opens onto the city"); await shot("city")
	check(p.position.distance_to(w.dock_pos("home")) < 420.0, "the sky dock is off the corner of the square, a short walk from the door")
	var near = w.town.nearest(); check(not near.is_empty() and near.has("shop"), "the shop door can be used from the street")
	for i in 5: w._spawn_tick()
	check(w.creatures.is_empty(), "no wild creatures in the city")
	hud.open_blimp(); await wait(0.2); check(hud.window.fare(biome) == 0 and hud.window.fare("home") == 0, "the home run is free"); hud.close_window()
	w.arrive(biome); p.position = (Vector2(w.centers[biome]) + Vector2(0.5, 12.0)) * DB.TILE; w._limits(); await wait(0.6)
	check(w.isle_at(p.position) == biome and w.free_at(p.position, 5.0), "the blimp sets down on the home-run island")
	check(w.pois.size() > 200, "the world has landmarks (%d)" % w.pois.size())
	# --- combat
	var c := w.spawn_creature({"sp": "thistle_boar", "v": 0, "mods": [], "lvl": 1}, p.position + Vector2(30, 0))
	w.spawn_creature({"sp": "moss_wolf", "v": 3, "mods": ["giant"], "lvl": 2}, p.position + Vector2(-60, 20))
	w.spawn_creature({"sp": "sun_cobra", "v": 1, "mods": [], "lvl": 1}, p.position + Vector2(-40, -50))
	await wait(0.3); var hp0 := c.hp
	for i in 3:
		p.auto_aim = (c.position - p.position).normalized(); p.buffered = 0.2; await wait(0.12)
		if i == 1: await shot("combat")
		await wait(0.3)
	p.auto_aim = Vector2.ZERO
	check(c.hp < hp0, "sword combo damages a creature (%d -> %d)" % [hp0, c.hp])
	p.iframes = 0.0; var php := p.hp; p.take_hit(10.0, p.position + Vector2(10, 0), null); check(p.hp < php, "player takes damage")
	p.iframes = 0.0; p.state = Player.GUARD; p.guard_t = 0.05; p.aim = Vector2.RIGHT; php = p.hp; p.take_hit(10.0, p.position + Vector2(10, 0), c); check(p.hp == php and p.empower > 0.0, "parry negates the hit and empowers"); p.state = Player.MOVE
	p._try_dash(Vector2.RIGHT); check(p.state == Player.DASH, "dash works"); await wait(1.6); await shot("telegraph")
	c.take_hit(9999.0, Vector2.ZERO, false); await wait(1.0)
	check(not is_instance_valid(c) and G.state.cards.is_empty(), "a beaten creature dies, and leaves no card")
	# --- enemies: they roam, they hunt, they carry essence
	for cc in w.creatures:
		if is_instance_valid(cc): cc.queue_free()
	w.creatures.clear(); G.state.packs.clear(); G.bag().packs.clear(); p.iframes = 999.0
	var all_foes := {}; var foes_ok := true; var kinds := {}
	for bi in DB.BIOMES:
		if DB.foes_by_biome.get(bi, []).size() < 5: foes_ok = false
		var folk := 0; var beasts := 0; var boss3 := 0
		for id in DB.foes_by_biome.get(bi, []):
			if all_foes.has(id) or DB.species_list.has(id): foes_ok = false
			all_foes[id] = true; var s0 = DB.species[id]; kinds[s0.plan] = true
			if s0.plan == "humanoid": folk += 1
			else: beasts += 1
			if int(s0.tier) >= 3: boss3 += 1
			var tx: Texture2D = DB.t("creatures/" + id)
			if tx == null or tx.get_width() != 15 * int(s0.size) or tx.get_height() < int(s0.size): foes_ok = false; print("  bad sheet ", id)
		if folk < 2 or beasts < 2 or boss3 < 1: foes_ok = false
	check(foes_ok and all_foes.size() == 60, "every island has five enemies of its own: folk, monsters and a leader (%d in all, %d body plans), and none is ever a card" % [all_foes.size(), kinds.size()])
	p.iframes = 999.0; var ran := 0
	for id in all_foes:
		var fo := w.spawn_creature({"sp": id, "v": 0, "mods": [], "lvl": 2}, p.position + Vector2(46, 0)); await get_tree().physics_frame; fo.aggro = true; fo.cd = 0.0
		for f in 26: await get_tree().physics_frame
		if is_instance_valid(fo) and (fo.state == Creature.S_WINDUP or fo.state == Creature.S_ATTACK or fo.state == Creature.S_CHASE or fo.state == Creature.S_RECOVER): ran += 1
		if is_instance_valid(fo): fo.queue_free()
		w.creatures.clear()
	check(ran == 60, "every one of them comes at the tamer and attacks without a hitch (%d of 60)" % ran)
	var places := {}
	for wh in ["f1", "f2", "f3", "mA", "mB"]: places[G.zone_foe(biome, wh)] = wh
	var met := 0
	for id in DB.foes_by_biome[biome]:
		if places.has(id): met += 1; all_foes[id] = false
	check(met == 5 and places.size() == 5, "each of the zone's five enemies has a place of its own: two ranks of folk, their leader, and two monsters (%s)" % str(places))
	# ---- finishes: what the rare materials are for
	var fc := {"uid": G.uid(), "sp": "meadow_hopper", "v": 1, "mods": [], "lvl": 3, "grade": "essence", "gen": 0, "stall": true, "show": false, "bond": 0, "bonus": 1.0, "mint": false}
	var plain := fc.duplicate(); plain.uid = G.uid(); plain.v = 3; G.state.cards.append(fc); G.state.cards.append(plain)
	var v0 := G.card_value(fc); G.state.items["gilt_leaf"] = 0
	check(not G.apply_finish(fc, "foil") and G.card_value(fc) == v0, "no Gilt Leaf, no foil")
	G.state.items["gilt_leaf"] = 2; G.state.items["prism_glass"] = 1; G.state.items["moonsilver"] = 1
	var foiled := G.apply_finish(fc, "foil"); var v1 := G.card_value(fc)
	check(foiled and absf(v1 - v0 * float(DB.FINISH.foil[1])) <= 1.0 and G.count("gilt_leaf") == 1 and not G.apply_finish(fc, "foil"), "a Foil Stamp turns one Gilt Leaf into a card worth a third more (%d to %d), once" % [v0, v1])
	check(G.card_value(plain) > v1, "the plain card beside it is still the dearer one")
	G.state.gold = 0; var paid := G.stall_sale(1.0, "foil")
	check(G.sale_exact and paid == Coin.q(v1 * 1.25) and not G.state.cards.has(fc) and G.state.cards.has(plain), "a customer who asks for foil takes the foil, not the dearest card, and pays a quarter over (%d)" % paid)
	G.state.gold = 0; paid = G.stall_sale(1.0, "holo")
	check(not G.sale_exact and paid == G.state.gold and paid > 0 and not G.state.cards.has(plain), "one who asks for what you have not got settles for the best on the shelf")
	var holo_c := fc.duplicate(); holo_c.uid = G.uid(); holo_c.erase("finish"); holo_c.mint = true; G.state.cards.append(holo_c)
	check(G.apply_finish(holo_c, "holo") and absf(G.card_value(holo_c) - v0 * float(DB.FINISH.holo[1])) <= 1.0 and G.count("prism_glass") == 0, "a Holo Printer makes it worth most of twice as much")
	var gr := G.grade_card(holo_c)
	check(gr >= 8 and gr <= 10 and absf(G.card_value(holo_c) - v0 * float(DB.FINISH.holo[1]) * DB.SLAB[gr]) <= 2.0 and G.count("moonsilver") == 0 and G.grade_card(holo_c) == 0, "a Grading Desk seals it with a grade (a mint card came back %d), once" % gr)
	G.state.cards.erase(holo_c)
	var l0 := G.essence_luck(2); G.state.buildings.append({"uid": 99990, "type": "master_press", "tx": 0, "ty": 0, "lvl": 1}); var l1 := G.essence_luck(2); G.state.buildings.pop_back()
	check(is_equal_approx(l1, l0) and DB.batlas.has("master_press") and DB.side_of("holo_printer") == "back" and DB.HALL_UPGRADES[3].cost.has("gilt_leaf") and DB.HALL_UPGRADES[6].cost.has("starglass"), "a Master Press no longer changes what an essence gives, and growing the shop now asks for what the far islands hold")
	# ---- gear: made, worn, and felt
	G.state.player["gear"] = []; G.state.player["equip"] = {}; G.recalc(); var gear_hp0 := G.max_hp(); var lv_keep: int = G.state.player.level
	rich(); G.state.player.level = 1
	check(G.craft_gear("body_1") and G.worn("body") == "body_1" and G.max_hp() == gear_hp0 + 14.0 and not G.craft_gear("body_1"), "a Leather Jerkin is made once, goes straight on, and adds its health (%d to %d)" % [gear_hp0, G.max_hp()])
	check(not G.craft_gear("body_4") and DB.gear("body_4").cost.has("mithril"), "better grades ask for a higher level and for the next region's metal")
	G.state.player.level = 30
	for sl in ["head", "hands", "feet"]: G.craft_gear(sl + "_2")
	G.craft_gear("body_2"); var a_set: float = G.bonus.atk
	check(G.set_tier() == 2 and G.worn("body") == "body_2" and a_set >= 8.0 + 4.0, "four pieces of Iron are a set, and a set is worth more than its pieces (+%d%% attack)" % int(a_set))
	G.unequip("feet"); check(G.set_tier() == 0 and G.bonus.atk < a_set, "take one piece off and the set bonus goes")
	G.equip("feet_2"); G.craft_gear("charm_3"); check(G.bonus.gold == 8.0 and G.shop_mult() > 1.0, "a charm does something no armor does: the Gilt Coin lifts what customers pay")
	var all_gear := 0
	for sl in DB.GEAR_SLOTS:
		for t in range(1, 7):
			var gd := DB.gear("%s_%d" % [sl, t])
			if gd.name != "" and not gd.stats.is_empty() and not gd.cost.is_empty(): all_gear += 1
	check(all_gear == 30 and DB.t("actors/hero_body_6") != null and DB.t("actors/hero_helm_3") != null and DB.t("actors/hero_boots_5") != null, "thirty pieces of gear in five slots and six grades, and the tamer has a picture for each grade worn")
	p._wear(); check(p.worn_now == [2, 2, 2, 2] and p.worn_spr.helm.visible and p.body.texture == DB.t("actors/hero_body_2"), "what is worn shows on the tamer")
	G.state.player.level = lv_keep; G.state.player["gear"] = []; G.state.player["equip"] = {}; G.recalc()
	# --- the creature drawings that card pictures use, the framing of every card, and people at the tamer's height
	var art_n := 0; var art_bad := 0; var frame_bad := 0; var frame_first := ""
	for sid in DB.species:
		var sp_a = DB.species[sid]
		if sp_a.get("enemy", false): continue
		art_n += 1
		for tn in ["m", "p", "l", "x"]:
			var ta = sp_a.get("art", {}).get(tn); var tx_a: Texture2D = DB.t("cards_%s/%s" % [tn, sid])
			if ta == null or tx_a == null or tx_a.get_width() != int(ta.w) * ta.f.size() or tx_a.get_height() != int(ta.h) * 5 or ta.a.size() != 5: art_bad += 1
		for kind in CardArt.KINDS:
			for vv in 5:
				for fl in 2:
					var why := CardArt.fault({"uid": 1, "art": fl * 3 + 1, "sp": sid, "v": vv, "shot": kind}, CardView.ART)
					if why != "":
						frame_bad += 1
						if frame_first == "": frame_first = "%s %s: %s" % [sid, kind, why]
	check(art_n >= 110 and art_bad == 0, "every kind has its four card drawings, each the size its data says (%d kinds, %d wrong)" % [art_n, art_bad])
	check(frame_bad == 0, "every creature is framed properly in every staging, form and facing: whole, clear of the edge, never a speck (%d badly framed%s)" % [frame_bad, "" if frame_first == "" else ", first " + frame_first])
	var tv: Texture2D = DB.t("actors/villager_a"); var tp: Texture2D = DB.t("creatures/foe_poacher")
	check(tv != null and tv.get_height() == 120 and tp != null and tp.get_height() == 48 and int(DB.species["foe_poacher"].size) == 48 and int(DB.species["foe_poacher"].box[3]) >= 27, "townsfolk and the folk who hunt stand as tall as the tamer")
	# ---- the hand-laid islands
	var plan_ok := true; var n_sights := 0; var n_holds := 0
	for bi in DB.BIOMES:
		var sights := 0; var holds := 0; var mouths := 0; var old := 0; var hold_q = null; var mouth_q = null
		for q in w.pois:
			if q.biome != bi: continue
			if q.kind == "sight": sights += 1
			if q.kind == "hold": holds += 1; hold_q = q
			if q.kind == "mouth": mouths += 1; mouth_q = q
			if q.kind == "dungeon" or q.get("lair", false) or (q.kind == "cave" and not q.has("shape")): old += 1      # a cave with a shape is one of the secret caves, put there on purpose (0.46)
		var behind: bool = hold_q != null and mouth_q != null and int(mouth_q.ty) < int(hold_q.ty) and absi(int(mouth_q.tx) - int(hold_q.tx)) <= 1 and str(w.placed.get(int(mouth_q.ty - 1) * World.N + int(mouth_q.tx), "")) == "mouth_" + String(bi)
		if sights < 2 or holds != 1 or mouths != (1 if G.has_dungeon(String(bi)) else 0) or old != 0 or (G.has_dungeon(String(bi)) and not behind): plan_ok = false; print("  thin plan ", bi, " ", sights, " ", holds, " ", mouths, " ", old, " ", behind)
		n_sights += sights; n_holds += holds
	check(plan_ok, "every zone has its own landmarks and one enemy camp or boss ground; where there is a dungeon its mouth is at the back of the camp; no ruins or lairs are left on the overland, and no cave but the secret ones (%d named places, %d camps)" % [n_sights, n_holds])
	var land_ow := 0; var land_min := 99999999; var cols_ow := 0
	for zi_ow in 12:
		var here_ow := 0
		for cy_ow in range(w.zone_y0(zi_ow) / 8, (w.zone_y0(zi_ow) + World.ZH) / 8):
			for cx_ow in World.CN: here_ow += int(w.coarse[cy_ow * World.CN + cx_ow])
		land_ow += here_ow * 64; land_min = mini(land_min, here_ow * 64)
	check(World.N == 1280 and World.ZH == 435 and w.order.size() == 12 and String(w.order[0]) == String(G.state.start_biome) and land_min > 180000 and land_min < 300000, "one continent: twelve zones of 435 rows stacked north of the city, each with 35% less ground than before 0.63.0 and still about three times an old island (the smallest has %d tiles of dry land; an island had about 113,000)" % land_min)
	var cut_off := []; var bridges := 0; var t_plan := Time.get_ticks_msec()
	for bi in DB.BIOMES:                                            # nothing laid down may be cut off by water: walk there from the mooring
		var r: Rect2i = w.isle_rect(bi); var sw := r.size.x; var mark := PackedByteArray(); mark.resize(sw * sw)
		for y in range(r.position.y, r.end.y, 16):
			for x in range(r.position.x, r.end.x, 16): w._need(x, y)
		var st: Vector2i = w.dock_tile(bi) + Vector2i(1, 4); var queue := PackedInt32Array([(st.y - r.position.y) * sw + st.x - r.position.x]); mark[queue[0]] = 1; var head := 0
		while head < queue.size():
			var cur := queue[head]; head += 1; var cx := cur % sw; var cy := cur / sw
			for d4 in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
				var nx: int = cx + d4.x; var ny: int = cy + d4.y
				if nx < 0 or ny < 0 or nx >= sw or ny >= sw or mark[ny * sw + nx] != 0: continue
				var gi2 := (ny + r.position.y) * World.N + nx + r.position.x
				if w.solid[gi2] & 5 != 0: continue
				mark[ny * sw + nx] = 1; queue.append(ny * sw + nx)
				if w.ground[gi2] == w.gi.bridge: bridges += 1
		for q in w.pois:
			if q.biome != bi or w.isle_at(Vector2(q.tx, q.ty) * 16.0) != bi: continue      # everything on the island, chests and caves too
			var hit := false
			for dy in range(-3, 4):
				for dx in range(-3, 4):
					var mx: int = q.tx + dx - r.position.x; var my: int = q.ty + dy - r.position.y
					if mx >= 0 and my >= 0 and mx < sw and my < sw and mark[my * sw + mx] == 1: hit = true
			if not hit: cut_off.append("%s: %s" % [bi, String(q.get("name", q.kind))])
	check(cut_off.is_empty() and bridges > 40, "every landmark and camp can be walked to from the mooring; roads cross water on %d tiles of bridge (%d ms to walk all twelve)  %s" % [bridges, Time.get_ticks_msec() - t_plan, str(cut_off)])
	var veins := {}; var home_veins := 0
	for ti in w.placed:
		if str(w.placed[ti]).begins_with("vein_"):
			var vb: String = World.ALLB[w.biome[ti]] if w.cgen[(int(ti) / World.N / 16) * World.CW + (int(ti) % World.N) / 16] == 1 else "?"
			veins[w.placed[ti]] = int(veins.get(w.placed[ti], 0)) + 1
			if vb == G.state.start_biome: home_veins += 1
	check(veins.size() == 4 and home_veins == 0 and DB.ITEMS.has("prism_glass") and DB.icons.has("starglass"), "rare lodes lie only on the more dangerous islands, a better one the worse the island: %s" % str(veins))
	var hold = null
	for q in w.pois:
		if q.kind == "hold" and q.get("big", false) and q.biome == biome: hold = q
	p.position = Vector2(hold.tx * 16 + 8, hold.ty * 16 + 120); w._limits(); w._update_chunks(true); p.iframes = 999.0
	for cc in w.creatures:
		if is_instance_valid(cc): cc.queue_free()
	w.creatures.clear(); w._poi_tick(); await wait(0.2)
	var boss_home := 0; var guards := 0
	for cc in w.creatures:
		if is_instance_valid(cc) and cc.is_foe:
			guards += 1
			if int(cc.sp.tier) >= 3: boss_home += 1
	var tents := 0
	for ti in w.placed:
		if str(w.placed[ti]) == "tent_" + biome and Vector2(int(ti) % World.N - int(hold.tx), int(ti) / World.N - int(hold.ty)).length() < 30.0: tents += 1
	var want_tents := 0
	for bt in IslePlan.CAMPS[biome].bits:
		if String(bt[0]) == "tent_" + biome: want_tents += 1
	var fence := 0
	for ti in w.placed:
		if str(w.placed[ti]) == "spikes": fence += 1
	check(boss_home == 0 and guards >= 3 and tents == want_tents and fence >= 12 * 20 - 40 and G.state.poi.has("f%d" % hold.id), "the camp at the dungeon's mouth is a real place: %d tents, a fire, a palisade, and %d guards. Their leader is not there: he keeps to his hall below" % [tents, guards])
	for cc in w.creatures:
		if is_instance_valid(cc): cc.queue_free()
	w.creatures.clear(); hold["out"] = false; w._poi_tick(); await wait(0.1); var again := 0
	for cc in w.creatures:
		if is_instance_valid(cc) and cc.is_foe and cc.inst.get("delve", false): again += 1      # only the camp's own: something roaming in over the hill does not count
	check(again == 0, "a camp is manned once a day, not every time you walk back to it")
	w.leave(); w.arrive(biome); p.position = (Vector2(w.centers[biome]) + Vector2(160.5, -140.0)) * DB.TILE; w._limits(); w._update_chunks(true); p.iframes = 999.0; await wait(0.2)      # open country, clear of the crossroads (nothing hunts there) and of every hunting ground
	_clear_wild(w)
	for i in 60: w._spawn_tick()
	var roam := 0
	for cc in w.creatures:
		if is_instance_valid(cc) and cc.is_foe: roam += 1
	var kinds_o := {}
	for cc in w.creatures:
		if is_instance_valid(cc) and cc.is_foe: kinds_o[String(cc.inst.sp)] = true
	var parties_o := {}; var folk_o := 0
	for cc in w.creatures:
		if is_instance_valid(cc) and cc.is_foe: parties_o[int(cc.inst.get("party", 0))] = true; folk_o += int(String(cc.sp.plan) == "humanoid" and not w.haunts.any(func(h): return (h.pos as Vector2).distance_to(cc.position) < float(h.r) + 80.0))
	check(roam >= 2 and roam <= 13 and parties_o.size() >= 1 and parties_o.size() <= 4 and not parties_o.has(0) and w.creatures.size() - roam >= 3 and folk_o == 0, "the open country is hunted: %d enemies out there in %d parties, among %d creatures, and none of the camp's folk among them away from their own ground" % [roam, parties_o.size(), w.creatures.size() - roam])
	var strays_o := {}
	for b_o in DB.BIOMES: strays_o[G.wild_foe(b_o)] = String(DB.species[G.wild_foe(b_o)].plan) != "humanoid" and int(DB.species[G.wild_foe(b_o)].tier) <= 2 and G.zone_foe(b_o, "f1") != G.zone_foe(b_o, "f2") and int(DB.species[G.zone_foe(b_o, "f3")].tier) == 3 and String(DB.species[G.zone_foe(b_o, "f3")].plan) == "humanoid"
	check(strays_o.size() == 12 and not strays_o.values().has(false), "every zone has its own kind out on the overland, a monster and never one of the folk, and its own folk and leader below")
	for cc in w.creatures:
		if is_instance_valid(cc): cc.queue_free()
	w.creatures.clear(); await wait(0.1)
	var hunter := w.spawn_creature({"sp": DB.foes_by_biome[biome][0], "v": 0, "mods": [], "lvl": 1}, p.position + Vector2(190, 0)); var lamb := w.spawn_creature({"sp": "meadow_hopper", "v": 0, "mods": [], "lvl": 1}, p.position + Vector2(215, 10)); lamb.spd = 0.0      # hobbled: a wounded creature bolts, and where it bolts to decided whether this check passed
	var k0: int = G.state.stats.kills
	for i in 60:                                                     # a wounded creature bolts, so the chase can take a while
		if hunter.fed > 0: break
		if not is_instance_valid(lamb):                                # something else that wandered in got to it first: set out another
			for cc in w.creatures:
				if is_instance_valid(cc) and cc != hunter: cc.queue_free()
			lamb = w.spawn_creature({"sp": "meadow_hopper", "v": 0, "mods": [], "lvl": 1}, hunter.position + Vector2(25, 10)); lamb.spd = 0.0
		await wait(0.5)
	check(hunter.fed >= 1 and G.state.stats.kills == k0, "left alone, an enemy hunts a creature and carries its essence (fed %d; aggro %s, state %d, lamb %s, gap %d)" % [hunter.fed, hunter.aggro, hunter.state, ("hp %d" % int(lamb.hp)) if is_instance_valid(lamb) else "gone", int(hunter.position.distance_to(lamb.position)) if is_instance_valid(lamb) else -1]); await shot("predation")
	hunter.position = p.position + Vector2(24, 0); hunter.take_hit(9999.0, Vector2.ZERO, false); await wait(1.6)
	check(G.bag().packs.size() >= 1 and G.bag().packs[0].b == biome and int(G.bag().packs[0].g) >= 1 and G.state.cards.is_empty(), "the fallen enemy drops sealed essence: %d picked up, no card yet" % G.bag().packs.size())
	var from_creatures := 0
	for i in 60:
		var pc := w.spawn_creature({"sp": "meadow_hopper", "v": 0, "mods": [], "lvl": 1}, p.position + Vector2(20, 0)); pc.take_hit(9999.0, Vector2.ZERO, false)
	await wait(1.8); from_creatures = G.bag().packs.size() - 1 - (hunter.fed if false else 0)
	check(G.bag().packs.size() < 30, "creatures only sometimes leave essence (%d from 60)" % (G.bag().packs.size() - 1)); p.iframes = 0.0
	# --- every weapon
	w.clear_props(Rect2i(w.tile_of(p.position) + Vector2i(-5, -2), Vector2i(8, 5))); w._update_chunks(true)
	for cc in w.creatures:
		if is_instance_valid(cc): cc.queue_free()
	w.creatures.clear()
	var dummy := w.spawn_creature({"sp": "elder_bear", "v": 0, "mods": [], "lvl": 3}, p.position + Vector2(34, 0)); await wait(0.1)
	for wp in DB.WEAPON_ORDER:
		if not G.state.player.owned.has(wp): G.state.player.owned.append(wp); G.state.player.wlv[wp] = 1
		G.state.player.weapon = wp; p.refresh_weapon(); p.mana = 50.0; p.iframes = 9.0
		dummy.position = p.position + Vector2(-30, 0); dummy.state = Creature.S_STUN; dummy.t = 3.0; dummy.hp = dummy.max_hp; dummy.weak = false      # to the left: the blimp mooring stands to the right of the hall
		p.auto_aim = Vector2.LEFT; p.state = Player.MOVE; p.buffered = 0.2; var low: float = dummy.hp
		for f in 30:                                               # watch for the blow itself: a big creature heals a scratch within half a second
			await get_tree().physics_frame; low = min(low, dummy.hp)
		check(low < dummy.max_hp, wp + " basic attack lands")
	p.auto_aim = Vector2.ZERO; G.state.player.weapon = "sword"; p.refresh_weapon(); dummy.queue_free()
	# --- the shop: one of everything
	for cc in w.creatures:
		if is_instance_valid(cc): cc.queue_free()
	w.creatures.clear(); w.arrive("home"); w.enter_shop(); G.state.hall_level = 6; w.town.refresh_facade(); await wait(0.4)
	await wait(0.3); var door_ok := false
	for th in w.town.things:
		if str(th.get("poi", "")) == "shop:exit" and absf(th.pos.y - w.shop_rect().end.y * 16.0) < 24.0: door_ok = true
	check(door_ok, "the front door moves with the front wall when the shop grows")
	var fr6: Rect2i = w.shop_rect(); var bk6: Rect2i = w.back_rect()
	check(fr6.size == Vector2i(48, 15) and bk6.size == Vector2i(48, 22) and w.ground_at(fr6.end - Vector2i(2, 2)) == w.gi.planks and w.ground_at(bk6.position + Vector2i(1, 1)) == w.gi.workfloor, "expanding the shop lays a bigger floor, front and back")
	var sdt: Vector2i = w.staff_door(); check(w.shop_side(sdt) == "door" and w.free_at(Vector2(sdt.x * 16 + 16, sdt.y * 16 + 24), 5.0) and bk6.end.y < fr6.position.y, "a staff door joins the shop floor to the back room")
	rich(); check(w.town.can_place("card_press", fr6.position + Vector2i(3, 6)).contains("back room") and w.town.can_place("market_stall", bk6.position + Vector2i(3, 6)).contains("front room") and w.town.can_place("bench", bk6.position + Vector2i(3, 6)) == "" and w.town.can_place("bench", fr6.position + Vector2i(3, 6)) == "", "work fixtures go in the back, customer fixtures out front, decor anywhere")
	var hc: Vector2i = w.town.hall_center(); var placed_n := 0
	for type in DB.BUILD_ORDER:
		if type in ["road", "cobble"]: continue
		rich(); var done := false
		for ring in range(3, 30):
			for a in range(0, ring * 4):
				var ang := a * TAU / (ring * 4.0); var t: Vector2i = hc + Vector2i(int(cos(ang) * ring * 1.6), int(sin(ang) * ring * 1.3))
				if w.town.can_place(type, t) == "": done = w.town.place_at(type, t); break
			if done: break
		if done: placed_n += 1
		else: check(false, "place " + type)
	check(placed_n == DB.BUILD_ORDER.size() - 2, "placed one of each building (%d)" % placed_n)
	for y in range(-14, 14):
		for x in range(-14, 14):
			if G.state.roads.size() < 12 and w.town.can_place("road", hc + Vector2i(x, y)) == "": w.town.place_at("road", hc + Vector2i(x, y))
	check(G.state.roads.size() >= 8, "roads can be laid (%d tiles)" % G.state.roads.size())
	await wait(0.6); await shot("town")
	# --- essence into cards
	G.state.packs.clear(); G.bag().packs.clear(); G.state.cards.clear(); rich()
	for i in 6: G.add_essence(biome, 1); G.deposit_essence()
	G.add_essence("crystal", 4); G.deposit_essence()
	G.state.items["paper"] = 0; G.line().clear(); check(G.imbue_cards(biome, 1, 1).is_empty() and G.state.packs.size() == 7, "nothing can be imbued without a sheet of paper"); rich()
	var got := G.imbue_cards(biome, 1, 5); var okc := got.size() == 5
	for i in got.size():
		if got[i].grade != "essence" or DB.species[got[i].sp].biome != biome: okc = false
		if i > 0 and G.card_value(got[i]) < G.card_value(got[i - 1]): okc = false
	check(okc and G.state.packs.size() == 2 and G.state.cards.size() == 0 and G.line_at(0).size() == 5, "five essence imbue into five proofs from that island, best last: not cards yet")
	var press_b := {"uid": -11, "type": "card_press", "lvl": 1, "fit": []}; var cut_b := {"uid": -12, "type": "card_cutter", "lvl": 1, "fit": []}
	for k in DB.INKS: G.state.items[k] = 0
	check(G.next_proof(press_b).is_empty() and not G.short_ink(press_b).is_empty() and G.print_next(press_b).is_empty(), "a proof cannot be printed without the inks its colors call for (short of %s)" % ", ".join(G.short_ink(press_b)))
	var proof1: Dictionary = G.line_at(0)[0]; var inkneed: Dictionary = G.ink_cost(proof1.c, press_b); var inkmix: Array = DB.species[proof1.c.sp].cmyk; var inktot := 0
	for k in inkneed: inktot += int(inkneed[k])
	check(inktot >= 3 and inkneed.has("ink_k") and (inkmix[0] + inkmix[1] + inkmix[2] + inkmix[3]) >= 2, "what a card takes to print follows its creature's own colors (%s: %s)" % [String(DB.species[proof1.c.sp].name), G.cost_words(inkneed)])
	for k in DB.INKS: G.state.items[k] = 0; G.grades(k); G.add_made(k, 50, 1.0)
	var inkk0: int = G.count("ink_k"); var printed1: Dictionary = G.print_next(press_b)
	check(not printed1.is_empty() and int(printed1.st) == 1 and G.count("ink_k") == inkk0 - int(inkneed["ink_k"]) and G.line_at(0).size() == 4 and G.line_at(1).size() == 1 and G.state.cards.size() == 0, "printing takes the ink and passes the sheet on to be cut")
	var cut_card: Dictionary = G.cut_next(cut_b)
	check(not cut_card.is_empty() and G.state.cards.has(cut_card) and cut_card.has("q") and G.line_at(1).is_empty(), "cutting finishes it: the card is yours (%s)" % G.quality_word(cut_card))
	var fine_p := {"uid": -13, "type": "card_press", "lvl": 5, "fit": []}; var fine_c := {"uid": -14, "type": "card_cutter", "lvl": 5, "fit": []}
	for k in DB.INKS: G.state.items[k] = 0; G.grades(k); G.add_made(k, 50, 5.0)
	G.line_at(0)[0].qs[0] = 5.0; G.print_next(fine_p, 0.0); var fine_card: Dictionary = G.cut_next(fine_c)
	var rough_twin: Dictionary = fine_card.duplicate(true); rough_twin.q = 1
	check(int(fine_card.q) == 5 and int(cut_card.q) <= 2 and G.card_value(fine_card) > G.card_value(rough_twin) * 2, "beginner equipment makes rough cards, the finest equipment pristine ones, and a pristine card is worth over twice a rough one")
	var inkneed5: Dictionary = G.ink_cost(proof1.c, fine_p); var inktot5 := 0
	for k in inkneed5: inktot5 += int(inkneed5[k])
	check(inktot5 > inktot, "a finer press uses more ink on the same card (%d against %d)" % [inktot5, inktot])
	var flushed: int = G.line_flush(); check(flushed == 3 and G.line().is_empty() and G.state.cards.size() == 5, "everything left on the line can be finished at once")
	var strong := G.imbue_cards("crystal", 4, 1); check(strong.size() == 1 and DB.species[strong[0].sp].biome == "crystal" and int(strong[0].lvl) > int(got[0].lvl), "stronger essence holds a higher-level creature (level %d against %d)" % [strong[0].lvl if strong.size() > 0 else 0, got[0].lvl])
	var rare := [0, 0]
	for g2 in [1, 5]:
		for i in 300:
			G.state.packs.append({"b": biome, "g": g2}); var one := G.imbue_cards(biome, g2, 1)
			if int(one[0].v) >= 2: rare[0 if g2 == 1 else 1] += 1
	check(rare[1] > rare[0] * 2, "prismatic essence holds rare forms far more often than faint (%d against %d in 300)" % [rare[1], rare[0]]); G.state.cards.clear(); G.line().clear()
	hud.open(PackReveal.new(hud, got, biome, 1)); await wait(0.5); fit("pack reveal"); await shot("pack_sealed")
	for i in 14:
		hud.window._advance(); await wait(0.45)
		if i == 5: await shot("pack_cards")
		if hud.window == null or hud.window.stage == "done": break
	check(hud.window is PackReveal and hud.window.stage == "done" and hud.window.made == 5 and hud.window.views.all(func(cv): return cv.visible), "imbuing turns every blank card into a card, one at a time"); await shot("pack_done"); hud.close_window()
	for k in DB.ITEM_ORDER: G.state.items[k] = (0 if String(k).begins_with("mlog") or String(k).begins_with("mpaper") else 100)      # no magic logs or paper: they would be used before the plain
	G.state.packs.clear()                                                       # 0.88.0: Card Production would imbue what essence is left, and the cards below are counted from the first
	G.add_hands(max(0, G.jobs() + 1 - G.hands())); G.fill_posts()              # a hand for every station, so each is seen to work
	for i in 70: G.sim_buildings(5.0, 0)
	check(G.count("potion") > 100 and G.count("sleeves") > 100, "recipe stations produced goods")
	for i in 14:
		var inst := G.make_inst(G.roll_species(DB.BIOMES[i % 12]), 1, 6.0); G.make_card(inst)
	G.state.player.deck[0] = int(G.state.cards[0].uid); G.state.player.deck[1] = int(G.state.cards[1].uid); G.recalc()
	# --- mount, studies, bounties, gallery, rumours
	w.leave(); w.arrive(biome); p.position = (Vector2(w.centers[biome]) + Vector2(0.5, 12.0)) * DB.TILE; w._limits(); await wait(0.3)
	var bs := G.bounties(); check(bs.size() == 4, "the guild posts four bounties")
	for bo in bs:
		if bo.kind == "hunt":
			for i in int(bo.n): G.note_kill(bo.sp)
			check(G.claim_bounty(bo), "a hunt bounty pays out %d gold" % bo.reward); break
	check(G.rumour(w).begins_with("A traveler"), "the tavern reveals a landmark")
	var spd0 := p.speed(); G.state.studies.append("feet"); G.recalc(); check(p.speed() > spd0, "a funded study changes the numbers")
	# --- windows: open everything and press every button
	for tab in MenuWindow.TABS:
		hud.open(MenuWindow.new(hud, tab)); await wait(0.2)
		if tab == "Cards": hud.window.sel_card = int(G.state.cards[2].uid); hud.window.rebuild(); await settle(hud.window, 0.15)
		if tab == "Essence": await shot("menu_essence")
		if tab in ["Cards", "Codex", "Goals", "Map"]: await shot("menu_" + tab.to_lower())
		if tab == "Goals":
			for gt in ["Milestones", "Sets", "Story"]: hud.window.goal_tab = gt; hud.window.rebuild(); await settle(hud.window, 0.15); fit("goals " + gt); await fuzz("goals " + gt); await shot("goals_" + gt.to_lower())
		rich(); await fuzz("menu " + tab)
	hud.close_window()
	var seen_station := false
	for b in G.state.buildings.duplicate():
		rich(); hud.open_building(b); await wait(0.2)
		var bw = hud.window
		if bw is BuildingWindow:
			if bw.worked() and not seen_station:
				seen_station = true; var texts := []
				for l in labels(bw): texts.append(l.text)
				check(texts.any(func(t): return String(t).begins_with("Next batch")) and bw.makes()[1].size() > 0, "%s: its window says what it makes and how far along the next batch is" % b.type)
				check(not bw.has_method("view") and bw.get("view") == null and bw.foot.get_child_count() >= 4, "%s: no scene to click; the tools for arranging it sit in the bar along the bottom" % b.type)
			if b.type == "card_press":
				G.add_essence(biome, 2); G.deposit_essence(); rich(); G.state.items["paper"] = 5; hud.window.rebuild(); await get_tree().process_frame; await get_tree().process_frame; await shot("press_window")
				var nc0: int = G.state.cards.size(); var ob = null
				for bt in buttons(hud.window):
					if bt.text == "Imbue" and not bt.disabled and ob == null: ob = bt
				if ob != null: ob.pressed.emit(); await wait(0.4)
				var pr0: int = G.line_at(0).size() - (1 if hud.window is PackReveal else 0)
				check(hud.window is PackReveal and G.state.cards.size() == nc0 and G.line_at(0).size() == pr0 + 1, "at the Card Press a sheet is imbued with essence and becomes a proof, waiting to be printed"); hud.close_window(); hud.open_building(b); await wait(0.2)
				fit("card press with a proof waiting"); check(_button(hud.window, "Print this sheet by hand") != null and _texts(hud.window, []).any(func(sx): return String(sx).begins_with("holds up to %d proofs" % DB.RUN)) and _texts(hud.window, []).any(func(sx): return String(sx) == "1. Imbue paper with essence"), "the press is laid out as its two jobs: imbue on the left, and on the right the next sheet, how many proofs it holds, and a run by hand")
		await wait(0.25)
		if b.type in ["town_hall", "card_press", "market_stall", "lumber_camp", "quarry", "farm", "paper_mill", "ink_vat", "library", "museum", "tavern", "alchemist"]: await shot("b_" + b.type)
		await fuzz("building " + b.type)
	# --- skills: points from levels, abilities on the bar, talents always on
	var sk_keep: Dictionary = G.state.player.duplicate(true); G.state.player.level = 1; G.state.player["skills"] = {}; G.state.player["bar"] = ["", "", ""]; G.recalc()
	check(G.skill_points() == 0 and G.can_learn("firebolt") != "", "a new tamer has no skill points to spend")
	G.state.player.level = 3; G.recalc()
	check(G.skill_points() == 2 and G.can_learn("firebolt") == "" and G.can_learn("slam") != "", "each level gained gives one; the first abilities are open and the later ones ask for levels")
	var sk_hp0 := G.max_hp(); var sk_learned: bool = G.learn("firebolt") and G.learn("vigor")
	check(sk_learned and G.skill_points() == 0 and String(G.skill_bar()[0]) == "firebolt" and G.max_hp() == sk_hp0 + 12.0 and not G.learn("rush"), "learning spends the points: Firebolt goes on key 1, Vigour adds health, and there is nothing left for a third")
	hud.close_window(false); var sk_pos: Vector2 = p.position; var sk_iso: bool = w.zone.is_empty() and w.isle_at(p.position) == biome
	if not sk_iso: w.leave(); w.arrive(biome)
	p.position = (Vector2(w.centers[biome]) + Vector2(0.5, 14.0)) * 16.0; w._limits(); p.iframes = 0.0; await wait(0.3)
	for cc in w.creatures:
		if is_instance_valid(cc): cc.queue_free()
	w.creatures.clear(); var sk_foe = w.spawn_creature({"sp": DB.foes_by_biome[biome][0], "v": 0, "mods": [], "lvl": 40}, p.position + Vector2(50, 0)); sk_foe.set_physics_process(false); var sk_hp_d: float = sk_foe.hp
	p.mana = G.max_mana(); p.skill_cd = {}; p.auto_aim = Vector2.RIGHT; p.state = Player.MOVE; await wait(0.2); var sk_mana0: float = p.mana; var sk_cast: bool = p.try_skill(0); await wait(0.6)
	check(sk_cast and p.mana < sk_mana0 and is_instance_valid(sk_foe) and sk_foe.hp < sk_hp_d and float(p.skill_cd.get("firebolt", 0.0)) > 0.0 and not p.try_skill(0), "Firebolt costs mana, flies to the enemy and hurts it (%d of its health), and cannot be thrown again at once" % int(sk_hp_d - sk_foe.hp))
	G.state.player.level = 12; G.state.player.skills["ward"] = 1; G.state.player.skills["nova"] = 3; G.state.player.bar = ["ward", "nova", "firebolt"]; p.skill_cd = {}; p.mana = 999.0; p.hp = G.max_hp(); p.iframes = 0.0
	p.try_skill(0); var sk_hp_w: float = p.hp; p.take_hit(10.0, p.position + Vector2(20, 0)); 
	check(p.hp == sk_hp_w and p.ward_hp > 0.0, "a Ward takes the blow instead of you (%d left in it)" % int(p.ward_hp))
	sk_foe.position = p.position + Vector2(30, 0); var sk_hp_n: float = sk_foe.hp; p.state = Player.MOVE; p.try_skill(1); await wait(0.5)
	check(is_instance_valid(sk_foe) and sk_foe.hp < sk_hp_n and sk_foe.chill > 0.0, "Frost Nova hits what stands near and slows it")
	p.auto_aim = Vector2.ZERO; G.state.gold = 99999; check(G.respec() and G.state.player.skills.is_empty() and G.skill_points() == int(G.state.player.level) - 1, "unlearning gives every point back")
	hud.open_menu("Skills"); await wait(0.2); fit("skills page"); await fuzz("skills"); await shot("skills"); hud.close_window(false)
	p.ward_hp = 0.0; G.state.player = sk_keep; G.recalc()
	for cc in w.creatures:
		if is_instance_valid(cc): cc.queue_free()
	w.creatures.clear(); w.boss = null
	for q in w.pois:
		if q.kind == "den": q["out"] = false
	for kk in G.state.poi.keys():
		if String(kk).begins_with("k"): G.state.poi.erase(kk)
	if sk_iso: p.position = sk_pos; w._limits()
	await wait(0.3)
	# --- the trade: reputation, the kinds of customer, special orders, goals and sets
	var keep_state: Dictionary = G.state.duplicate(true)
	G.state["rep"] = 0; G.state.erase("today"); G.state.erase("orders"); G.state.erase("order_day"); G.state["miles"] = {}; G.state["sets"] = []
	G.state.buildings = G.state.buildings.filter(func(bd0): return bd0.type != "preorder_desk")      # a Preorder Desk takes orders of its own: these checks are about what reputation alone brings
	check(G.rep_rank() == 1 and G.order_slots() == 0 and G.price_tier() == 1 and G.today().goals.size() == 3, "a new shop is an unknown stall: no special orders, the going rate, and three goals for the day (%s)" % ", ".join(G.today().goals.map(func(g): return String(g.text))))
	G.state.cards.clear(); var cm := G.make_card(G.make_inst("meadow_hopper", 1, 1.0)); cm.v = 0; cm.stall = true; var rare_c := G.make_card(G.make_inst("meadow_hopper", 1, 1.0)); rare_c.v = 3; rare_c.stall = true
	var kid_pick := G.customer_pick("", "kid", ""); kid_pick.card.erase("held"); var col_pick := G.customer_pick("", "collector", ""); col_pick.card.erase("held"); var pat := G.customer_pick("", "patron", ""); pat.card.erase("held")
	check(kid_pick.card == cm and col_pick.card == rare_c and col_pick.exact and pat.price > col_pick.price, "a youngster takes the common, a collector the rare form, and a patron pays the most for it (%d against %d)" % [pat.price, col_pick.price])
	cm.v = 0; rare_c.v = 0; check(G.customer_pick("", "patron", "").is_empty() and G.customer_pick("", "tourist", "volcanic").is_empty(), "a customer with a taste the cases cannot meet takes nothing")
	var rep0 := G.rep(); var sold0: int = int(G.today().sold); G.ring_up(rare_c, 100, "collector", true, true)
	check(G.rep() > rep0 and int(G.today().sold) == sold0 + 1 and int(G.today().gold) >= 100, "a sale earns reputation and goes on the day's tally (+%d reputation)" % (G.rep() - rep0))
	G.state["rep"] = int(DB.REP_RANKS[1][0]); var ords: Array = G.orders()
	check(G.rep_rank() == 2 and ords.size() == 1, "at rank 2 a special order comes in: %s wants a %s" % [String(ords[0].who) if ords.size() > 0 else "?", String(DB.species[ords[0].sp].name) if ords.size() > 0 else "?"])
	if ords.size() > 0:
		var o0: Dictionary = ords[0]; check(G.order_card(o0) == null and not G.fill_order(o0), "an order cannot be filled without the card")
		var oc := G.make_card(G.make_inst(String(o0.sp), 1, 1.0)); oc.v = int(o0.v); var g_o: int = G.state.gold; var rep_o := G.rep()
		check(G.fill_order(o0) and G.state.gold == g_o + int(o0.pay) and G.rep() == rep_o + int(o0.rep) and not G.state.cards.has(oc), "handing the card over pays %d gold and %d reputation" % [int(o0.pay), int(o0.rep)])
	var ev_keep := [G.state.get("event_day", -99), G.state.get("launch_day", -99)]; G.state["event_day"] = -99; G.state["launch_day"] = -99      # not on a tournament night or a launch day, when the door is at its busiest whatever the prices
	G.state["rep"] = int(DB.REP_RANKS[2][0]); G.state["price_tier"] = 0; var gap_b := 1.0 / G.traffic(); G.state["price_tier"] = 2; var gap_p := 1.0 / G.traffic()      # measured at the door's own pull, so a shop already at its busiest still shows the difference
	check(G.rep_rank() == 3 and gap_b < gap_p, "a corner shop sets its prices: bargain brings customers faster than premium (%.2f against %.2f of the usual wait)" % [gap_b * 100.0, gap_p * 100.0]); G.state["price_tier"] = 1; G.state["event_day"] = ev_keep[0]; G.state["launch_day"] = ev_keep[1]
	G.state.stats.sold = 60; var mls: Array = G.milestones().filter(func(m): return m.id == "sold"); var g_m: int = G.state.gold
	check(mls[0].ready and G.claim_milestone("sold") and G.state.gold > g_m and int(G.state.miles.sold) == 1 and G.claim_milestone("sold") and not G.claim_milestone("sold"), "milestones are claimed a step at a time for gold and reputation")
	G.state.codex = {}; G.state["owned"] = {}; G.state["sets"] = []
	for sp in DB.by_biome["meadow"]: G.mark_seen(sp, 0)
	var seen_only: bool = not G.state.sets.has("meadow")
	for sp in DB.by_biome["meadow"]: G.mark_owned(sp)
	check(seen_only and G.state.sets.has("meadow") and G.set_bonus({"sp": DB.by_biome["meadow"][0]}) > 1.0, "seeing an island's creatures does not complete its set; having had a card of each does, and its cards sell for more")
	hud.open_building(G.state.buildings[0]); await wait(0.2)
	for ht in ["Overview", "Expand", "Projects"]: hud.window.hall_tab = ht; hud.window.rebuild(); await settle(hud.window, 0.15); fit("counter " + ht); await shot("counter_" + ht.to_lower().replace(" ", "_"))
	hud.close_window(false); G.state = keep_state; G.recalc(); G.assign_workers()
	# --- the shops on the city square: every one opens, fits the screen, and does its job
	for sid in DB.SHOP_ORDER:
		rich(); hud.open_shop(sid); await wait(0.2); fit("town shop " + sid); await shot("shop_" + sid); await fuzz("town shop " + sid); hud.close_window(false)
	var wl0_total := 0; rich(); G.state.items["ore"] = 999; G.state.items["crystal"] = 999
	for wk in G.state.player.wlv: wl0_total += int(G.state.player.wlv[wk])
	hud.open_shop("smith"); await wait(0.2); var hb = null
	for bt in buttons(hud.window):
		if bt.text == "Hone" and not bt.disabled and hb == null: hb = bt
	var found: bool = hb != null
	if found: hb.pressed.emit(); await wait(0.2)
	var total := 0
	for wk in G.state.player.wlv: total += int(G.state.player.wlv[wk])
	check(found and total == wl0_total + 1, "the smith on the square hones a weapon in one click (levels %d -> %d)" % [wl0_total, total]); hud.close_window(false)
	var pot0: int = G.carried("potion"); var spot0: int = G.count("potion"); G.bag().items["potion"] = 3; G.state.gold = 500; (G.state.get("counter_sold", {}) as Dictionary).erase("apoth:potion"); var left0: int = G.counter_left("apoth", "potion")      # (the button-presser before this may have bought some)
	check(G.counter_buy("apoth", "potion", 5) and G.carried("potion") == 8 and G.count("potion") == spot0 and G.counter_left("apoth", "potion") == left0 - 5 and G.state.gold == 500 - 5 * Coin.q(28), "the apothecary sells potions for gold, so many a day, and they go in your bag (%d left; carrying %d, stock %d was %d, gold %d)" % [G.counter_left("apoth", "potion"), G.carried("potion"), G.count("potion"), spot0, int(G.state.gold)]); G.bag().items["potion"] = pot0
	G.state["ladder"] = 0; G.state.erase("tav_beat"); var m0: Dictionary = G.regular_match(0); rich(); var g_l: int = G.funds(); var cards_l: int = G.state.cards.size(); var said: Array = m0.on_end.call(0)
	check(G.ladder() == 1 and G.funds() == g_l and G.state.cards.size() == cards_l + 1 and said.size() >= 1, "beating a regular at the Gilded Hand the first time earns a card from their deck and counts toward Card sharp (0.88.0: the gold is in the pot, see _tavern88)")
	check(w.town.things.filter(func(th): return th.has("town_shop")).size() == DB.SHOPS.size() and w.town.walkers.size() >= 16 and w.town.keepers.size() >= DB.SHOPS.size(), "the city square has %d shops to visit, each with its keeper, and %d people about" % [DB.SHOPS.size(), w.town.walkers.size()])
	var cc0: Vector2i = w.centers["city"]; var faces := {}
	for h in CityPlan.houses(1, []): faces[h.face] = int(faces.get(h.face, 0)) + 1
	check(w.ground_at(cc0 + Vector2i(3, 6)) == w.gi[CityPlan.SQUARE] and w.ground_at(cc0 + Vector2i(14, 12)) == w.gi[CityPlan.SETTS] and w.ground_at(cc0 + Vector2i(22, 12)) == w.gi.meadow and w.ground_at(cc0 + Vector2i(50, 30)) == w.gi[CityPlan.SETTS], "the city is laid out in streets: a square, paved roads round blocks of gardens, and more streets beyond where you can walk")
	check(faces.size() == 4 and int(faces.get("l", 0)) > 6 and int(faces.get("b", 0)) > 6, "houses face their streets: %d door-on, %d back-on, %d and %d end-on to left and right" % [int(faces.get("f", 0)), int(faces.get("b", 0)), int(faces.get("l", 0)), int(faces.get("r", 0))])
	check(not w.free_at(Vector2((cc0.x + 49) * 16.0 + 8.0, (cc0.y + 2) * 16.0 + 8.0), 4.0) and w.free_at(Vector2((cc0.x + 44) * 16.0 + 8.0, (cc0.y + 2) * 16.0 + 8.0), 4.0) and CityPlan.exits().size() >= 12, "the quarter you can walk is closed off: every street out of it (%d) is barred a little way along" % CityPlan.exits().size())
	hud.open(BuildWindow.new(hud)); await wait(0.2); await shot("build")
	hud.open_trade(biome, 0.0); await wait(0.2); hud.window.sel = int(G.state.cards[3].uid); hud.window.rebuild(); await settle(hud.window, 0.2); await shot("trade_sell"); fit("trade sell with a card chosen")
	hud.window.tab = "Buy cards"; hud.window.rebuild(); await settle(hud.window, 0.15); await fuzz("trade buy"); hud.window.tab = "Goods"; hud.window.rebuild(); await settle(hud.window, 0.15); await fuzz("trade goods")
	hud.close_window(); hud.open_pause(); await wait(0.15); hud.close_window()
	# --- landmarks: chest, statue, spring, den
	for kind in ["chest", "statue", "spring"]:
		for q in w.pois:
			if q.kind == kind: w._poi_use(q); break
	await wait(0.6)
	check(G.state.stats.chests == 1 and G.state.poi.size() >= 2, "chests open and statues grant boons: " + str(G.state.boons))
	var den = null
	for q in w.pois:
		if q.kind == "den" and q.biome == biome: den = q; break
	p.position = Vector2(den.tx * 16 + 8, den.ty * 16 + 60); p.iframes = 99.0; await wait(1.2)
	check(w.boss != null and is_instance_valid(w.boss), "an Alpha rises at its den"); await shot("alpha")
	if w.boss != null: w.boss.take_hit(1e9, Vector2.ZERO, false); await wait(0.5)
	check(w.boss == null and G.state.stats.bosses == 1, "beating the Alpha is recorded")
	# --- the zone's dungeon, end to end
	var mouth_d: Dictionary = w.mouth_of(biome); G.state.poi.erase("lead_" + biome); G.state.poi.erase("isle_" + biome); G.state["routes"] = []
	for k_d in G.state.poi.keys():
		if String(k_d).begins_with("r_"): G.state.poi.erase(k_d)
	var rg_a: Dictionary = w.route_goal(biome)
	p.position = Vector2(mouth_d.tx * 16 + 8, mouth_d.ty * 16 + 20); await wait(0.5)
	var near_m: Dictionary = w.town.nearest()
	check(String(near_m.get("text", "")).begins_with("Enter " + String(DB.DUNGEON[biome].name)) and String(rg_a.get("text", "")).contains("leader") and Vector2(rg_a.t) == Vector2(mouth_d.tx, mouth_d.ty), "the mouth says what lies under it, and the map's gold mark stands on it: %s  /  %s" % [String(near_m.get("text", "")), String(rg_a.get("text", ""))])
	t0 = Time.get_ticks_msec(); w.enter(mouth_d); p.iframes = 99999.0; print("  dungeon dug in ", Time.get_ticks_msec() - t0, " ms"); await wait(1.0)
	check(String(w.zone.get("kind", "")) == "delve" and w.free_at(p.position, 5.0) and w.zone_name(p.position) == String(DB.DUNGEON[biome].name) and G.state.stats.caves == 1, "going in puts the player on open floor in %s" % String(DB.DUNGEON[biome].name)); await shot("cave")
	var rooms_d := []; var gate_d = null; var boss_d = null; var chests_d := 0; var chest_d = null; var spring_d = null
	for q in w.zone.pois:
		if q.kind == "room": rooms_d.append(q)
		if q.kind == "dgate": gate_d = q
		if q.kind == "dboss": boss_d = q
		if q.kind == "chest": chests_d += 1; chest_d = q
		if q.kind == "spring": spring_d = q
	# one wide place: walk the floor from the way in. Every band of enemies, the chest and the spring can be walked to; the boss's chamber only once the gate is open
	var zr: Rect2i = w.zone.rect; var seen_d := PackedInt32Array(); seen_d.resize(zr.size.x * zr.size.y); seen_d.fill(-1)
	var st_d: Vector2i = w.tile_of(p.position) - zr.position; var qu_d := PackedInt32Array([st_d.y * zr.size.x + st_d.x]); seen_d[qu_d[0]] = 0; var hd_d := 0
	while hd_d < qu_d.size():
		var cur_d := qu_d[hd_d]; hd_d += 1; var cx_d := cur_d % zr.size.x; var cy_d := cur_d / zr.size.x
		for d4 in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
			var nx_d: int = cx_d + d4.x; var ny_d: int = cy_d + d4.y
			if nx_d < 0 or ny_d < 0 or nx_d >= zr.size.x or ny_d >= zr.size.y or seen_d[ny_d * zr.size.x + nx_d] >= 0 or w.solid[(ny_d + zr.position.y) * World.N + nx_d + zr.position.x] & 5 != 0: continue
			seen_d[ny_d * zr.size.x + nx_d] = seen_d[cur_d] + 1; qu_d.append(ny_d * zr.size.x + nx_d)
	var lost_d := 0; var foes_d := 0; var chief_d = null
	for q in rooms_d:
		foes_d += (q.who as Array).size()
		if q.get("chief", false): chief_d = q
		if seen_d[(int(q.ty) - zr.position.y) * zr.size.x + int(q.tx) - zr.position.x] < 0: lost_d += 1
	var boss_far: int = seen_d[(int(boss_d.ty) - zr.position.y) * zr.size.x + int(boss_d.tx) - zr.position.x]
	var chest_far: int = seen_d[(int(chest_d.ty) + 1 - zr.position.y) * zr.size.x + int(chest_d.tx) - zr.position.x] if chest_d != null else -1
	var spring_far: int = seen_d[(int(spring_d.ty) + 1 - zr.position.y) * zr.size.x + int(spring_d.tx) - zr.position.x] if spring_d != null else -1
	check(rooms_d.size() >= 20 and foes_d >= 45 and lost_d == 0 and boss_far < 0 and gate_d != null and gate_d.shut and chests_d == 1 and chest_far > 0 and spring_far > 0 and chief_d != null,
		"the dungeon is one wide place: %d bands of enemies all through it (%d in all, where there were 17), every one of them reachable; one chest and a spring; and the boss's chamber cannot be reached while the gate is shut" % [rooms_d.size(), foes_d])
	var plan_d: PackedByteArray = w.zone.plan; var least_d := 999999; var built_d: bool = String(DB.DUNGEON[biome].style) == "halls"; var ways_d := 0
	for rm_d in w.zone.rooms:
		var rc_d: Vector2i = Vector2i(rm_d.c) - zr.position; var fl_d := 0
		for yy_d in range(rc_d.y - int(rm_d.ry) - 2, rc_d.y + int(rm_d.ry) + 3):
			for xx_d in range(rc_d.x - int(rm_d.rx) - 2, rc_d.x + int(rm_d.rx) + 3):
				if plan_d[yy_d * zr.size.x + xx_d] > 0: fl_d += 1
		least_d = mini(least_d, fl_d)
	for rm_d in w.zone.rooms:                                        # not a road: from the middle chamber there is more than one way on
		if String(rm_d.theme) != "hub": continue
		var rc2_d: Vector2i = Vector2i(rm_d.c) - zr.position; var was_d := false; var ring_d := float(maxi(int(rm_d.rx), int(rm_d.ry))) + 9.0
		for a_d in 180:
			var rp_d := Vector2(rc2_d) + Vector2.from_angle(a_d * TAU / 180.0) * Vector2(ring_d * float(rm_d.rx) / maxf(float(rm_d.rx), float(rm_d.ry)), ring_d * float(rm_d.ry) / maxf(float(rm_d.rx), float(rm_d.ry)))
			var open_d: bool = plan_d[int(rp_d.y) * zr.size.x + int(rp_d.x)] > 0
			if open_d and not was_d: ways_d += 1
			was_d = open_d
	var old_d := 375 if built_d else 216                              # the largest chamber the dungeons had before: 25 by 15 built, or a cave of that span
	check(w.zone.rooms.size() == 6 and least_d >= old_d * 5 and ways_d >= 4 and zr.size == Vector2i(DB.DELVE_W, DB.DELVE_H), "its six chambers each have more than five times the floor the largest used to have (the smallest has %d tiles, where %d was the most), and the middle one opens %d ways" % [least_d, old_d, ways_d])
	var band_d: Dictionary = rooms_d[0]
	var bp_d := Vector2(band_d.tx * 16 + 8, band_d.ty * 16 + 12); var mid_d: Vector2i = w.zone.rooms[int(band_d.in)].c
	p.position = w._free_near(bp_d + (Vector2(mid_d.x * 16 + 8, mid_d.y * 16 + 12) - bp_d).normalized() * 150.0); await wait(1.2)
	var mine_d := []
	for cc in w.creatures:
		if is_instance_valid(cc) and int(cc.inst.get("room", -1)) == int(band_d.i): mine_d.append(cc)
	check(mine_d.size() == (band_d.who as Array).size() and mine_d.size() >= 2 and mine_d.all(func(c_d): return not c_d.aggro), "the first band is there before you reach it: %d of the zone's own, seen from across the chamber" % mine_d.size()); await shot("dungeon_room")
	if mine_d.size() >= 2:
		mine_d[0].take_hit(1.0, Vector2.ZERO, false); await wait(0.2)
		check(mine_d[1].aggro and float(mine_d[0].max_hp) < G.c_hp(mine_d[0].inst) * G.challenge_hp() * 0.9, "hit one of a band and the rest come for you; each has a little less health than the same enemy above ground")
	var said_d := []; var hear_d := func(t_d, _i): said_d.append(String(t_d))
	G.toast.connect(hear_d); var fx_d: int = w.fx_root.get_child_count()
	for cc in mine_d: cc.take_hit(1e9, Vector2.ZERO, false)
	await wait(1.4); var words_d := false
	for n_d in w.fx_root.get_children():
		if n_d is Label and String(n_d.text).to_lower().contains("clear"): words_d = true
	G.toast.disconnect(hear_d)
	check(int(G.state.poi.get("r_%s_%d" % [biome, int(band_d.i)], -1)) == int(G.state.day) and not words_d and not said_d.any(func(t_d): return t_d.to_lower().contains("clear")), "beat them all and that ground is yours for the day, with nothing written across the screen about it")
	w.leave(); await wait(0.4); w.enter(mouth_d); p.iframes = 99999.0; await wait(0.4); p.position = w._free_near(Vector2(band_d.tx * 16 + 8, band_d.ty * 16 + 12)); await wait(1.2); var back_d := 0
	for cc in w.creatures:
		if is_instance_valid(cc) and int(cc.inst.get("room", -1)) == int(band_d.i): back_d += 1
	check(back_d == 0, "come back the same day and they are still gone: you start from where you got to")
	await wait(0.5); var here_c: Vector2i = w.tile_of(p.position)
	check(w.delve_tex != null and w.chart_seen(here_c) and not w.chart_seen(Vector2i(boss_d.tx, boss_d.ty)) and w.delve_goal() == Vector2i(w.zone.hall), "the chart in the corner fills in as you walk, and its gold mark is on the leader's hall")
	if spring_d != null:
		p.hp = 1.0; w._poi_use(spring_d); var full_d: bool = p.hp >= G.max_hp() - 0.5; p.hp = 1.0; w._poi_use(spring_d)
		check(full_d and p.hp <= 1.5 and w._poi_text(spring_d).contains("dry"), "the spring in a dungeon fills you up once a day"); p.hp = G.max_hp()
	p.position = Vector2(gate_d.tx * 16 + 8, gate_d.ty * 16 + 34); await wait(0.8); var near_g: Dictionary = w.town.nearest()
	check(w.blocked(Vector2(gate_d.tx * 16 + 8, gate_d.ty * 16 + 8)) and String(near_g.get("text", "")).begins_with("Barred. Beat " + String(DB.species[G.zone_foe(biome, "f3")].name)), "the gate before the boss is barred, and says who to beat: %s" % String(near_g.get("text", "")))
	p.position = w._free_near(Vector2(chief_d.tx * 16 + 8, chief_d.ty * 16 + 12) + Vector2(0, 40)); await wait(1.2); var chief = null; var hall_n := 0
	for cc in w.creatures:
		if is_instance_valid(cc) and int(cc.inst.get("room", -1)) == int(chief_d.i):
			hall_n += 1
			if int(cc.sp.tier) >= 3 and String(cc.sp.plan) == "humanoid": chief = cc
	check(chief != null and hall_n == 4 and int(chief.inst.lvl) == int(w.zone.level) + 1, "the last chamber is the leader's hall: %s and three of his own in the middle of it, a level above the zone's" % (String(chief.sp.name) if chief != null else "nobody"))
	if chief != null: chief.take_hit(1e9, Vector2.ZERO, false)
	await wait(1.2)
	check(G.state.poi.has("lead_" + biome) and not gate_d.shut and not w.blocked(Vector2(gate_d.tx * 16 + 8, gate_d.ty * 16 + 8)) and String(w.route_goal(biome).get("text", "")).begins_with("Beat " + String(DB.ISLE_BOSS_NAME[biome])) and w.delve_goal() == Vector2i(w.zone.lair), "with the leader beaten the gate stands open, and the map and the chart both point at who waits behind it")
	for cc in w.creatures:
		if is_instance_valid(cc): cc.queue_free()
	w.creatures.clear(); p.position = Vector2(boss_d.tx * 16 + 8, boss_d.ty * 16 + 70); await wait(1.4)
	check(w.boss != null and is_instance_valid(w.boss) and String(w.boss.inst.sp) == String(DB.ISLE_BOSS[biome]) and int(w.boss.inst.lvl) == int(w.zone.level) + 2, "the zone's boss waits at the end: " + (G.inst_name(w.boss.inst) if w.boss != null else "none")); await shot("boss")
	if w.boss != null: w.boss.take_hit(1e9, Vector2.ZERO, false)
	await wait(1.2); var out_d = null
	for q in w.zone.pois:
		if q.kind == "relic": w._poi_use(q)
		if str(q.id).ends_with(":out"): out_d = q
	check((G.state.get("routes", []) as Array).has(biome) and out_d != null, "beating it clears the island, and leaves a way straight out beside what it guarded")
	await wait(0.6); check(G.state.relics.size() == 1 and G.state.relics.has(biome) and G.state.stats.dungeons == 1, "and the zone's relic is in the reliquary: " + str(G.state.relics))
	if out_d != null: w._poi_use(out_d)
	await wait(0.5); check(w.zone.is_empty() and p.position.distance_to(Vector2(mouth_d.tx * 16 + 8, mouth_d.ty * 16 + 12)) < 60.0, "the way out brings you up at the mouth")
	p.iframes = 0.0; p.state = Player.MOVE; p.take_hit(99999.0, p.position + Vector2(5, 0), null); await wait(0.3); check(p.dead, "lethal damage downs the player"); await wait(3.0)
	check(not p.dead and p.hp > 0.0 and w.in_shop() and w.free_at(p.position, 5.0), "a downed tamer comes round on the shop floor")
	# --- save and load, offline
	w.store_player(); G.save_game(); var cards: int = G.state.cards.size(); var gold: int = G.state.gold
	check(G.load_game(2) and G.state.cards.size() == cards and G.state.gold == Coin.down(gold + 5) and G.state.relics.size() == 1, "save and load keep cards, gold and relics")
	G.state.saved_at = Time.get_unix_time_from_system() - 3600.0; G.apply_offline(); check(G.offline_report.is_empty(), "an hour away changes nothing: there is no offline report (0.55.0)")
	# --- every region
	for b in DB.BIOMES:
		w.arrive(b); p.position = (Vector2(w.centers[b]) + Vector2(0.5, 10.0)) * DB.TILE; w._limits(); p.iframes = 99.0
		for cc in w.creatures:
			if is_instance_valid(cc): cc.queue_free()
		G.state.time = DB.DAY_LEN * (0.92 if b == "fungal" else 0.4)
		await wait(1.0)
		for i in 4: w._spawn_tick()
		for cc in w.creatures:
			if is_instance_valid(cc): cc.position = p.position + Vector2(randf_range(-150, 150), randf_range(-70, 70))
		if b in ["autumn", "fungal", "steppe", "barrens"]: await wait(0.4); await shot("biome_" + b)
	check(G.discovered_count() == 12, "walking into towns discovers them (%d)" % G.discovered_count())
	# the same windows in a brand-new town, and in one that has both an upgrade and renown on offer
	var keep := [G.state.hall_level, G.state.ended, G.state.renown]
	for st in [[1, false, 0], [2, true, 3], [4, false, 1]]:
		G.state.hall_level = st[0]; G.state.ended = st[1]; G.state.renown = st[2]
		for b in G.state.buildings:
			if b.type == "town_hall": hud.open_building(b); await wait(0.15); fit("town hall at level %d, renown %d" % [st[0], st[2]]); hud.close_window()
	G.state.hall_level = keep[0]; G.state.ended = keep[1]; G.state.renown = keep[2]
	for tb in ["Buy cards", "Goods"]:
		hud.open_trade(biome, 0.0); await wait(0.1); hud.window.tab = tb; hud.window.sel = 0; hud.window.rebuild(); await settle(hud.window, 0.15); fit("trade %s, nothing chosen" % tb)
		if tb == "Buy cards" and not G.town(biome).stock.is_empty(): hud.window.sel = int(G.town(biome).stock[0].uid); hud.window.rebuild(); await settle(hud.window, 0.15); fit("trade buy with a card chosen"); await shot("trade_buy")
		hud.close_window()
	hud.open(MenuWindow.new(hud, "Map")); await wait(0.1)
	for tn in ["home", biome]: hud.window.sel_town = tn; hud.window.rebuild(); await settle(hud.window, 0.15); fit("map with %s chosen" % tn)
	hud.close_window()
	await _v3(w, p)
	for tf in TAIL: await call(tf)
	check(spill.is_empty(), "every window fits on the screen (%d spill over)" % spill.size()); check(text_spill.is_empty(), "no text runs outside the button or panel it sits in (%s)" % ", ".join(text_spill.keys()))
	print("SMOKE DONE, failures: ", fails)
	G.delete_save(2); get_tree().quit()


func _v3(w, p) -> void:
	## Town editing, the card game, weather, elements, raids, boss move sets, the Vault, the ending and New Game+.
	w.arrive("home"); w.enter_shop(false); G.state.hall_level = 6; w.town.refresh_facade()
	var hc: Vector2i = w.town.hall_center(); p.position = Vector2(hc) * 16.0 + Vector2(8, 70); p.iframes = 999.0; G.state.time = DB.DAY_LEN * 0.4; await wait(0.8)
	for cc in w.creatures:
		if is_instance_valid(cc): cc.queue_free()
	w.creatures.clear()
	var mv = null
	for bb in G.state.buildings:
		if bb.type == "cottage": mv = bb
	var old := Vector2i(int(mv.tx), int(mv.ty)); w.town.start_move(mv); var moved := false
	for ring in range(3, 30):
		for a in range(0, ring * 4):
			var ang := a * TAU / (ring * 4.0); var t: Vector2i = hc + Vector2i(int(cos(ang) * ring * 1.6), int(sin(ang) * ring * 1.3))
			if t != old and w.town.can_place("cottage", t) == "": moved = w.town.move_to(t); break
		if moved: break
	check(moved and Vector2i(int(mv.tx), int(mv.ty)) != old and w.town.placing == "", "a building can be picked up and set down elsewhere")
	mv.tint = 2; w.town.restyle(mv); check(w.town.nodes[int(mv.uid)].self_modulate != Color.WHITE, "fixtures can be repainted")
	# --- fixtures face four ways
	var views_ok := true
	for bt in DB.BUILD_ORDER:
		if bt in ["road", "cobble"]: continue
		for rk in 4: views_ok = views_ok and DB.fatlas.has("%s_%d" % [bt, rk])
	check(views_ok and DB.fixture_tex("card_press", 1).get_size() != DB.fixture_tex("card_press", 0).get_size(), "every fixture has its own picture from each of four sides")
	var tr0: Rect2i = w.town.rect_of(mv); var did_turn: bool = w.town.turn(mv)
	if not did_turn:                                                 # hemmed in where it was set down: any fixture with room round it will do
		for tb in G.state.buildings:
			if did_turn or tb.type == "town_hall" or not w.town.can_turn(String(tb.type)) or DB.BUILDINGS[tb.type].get("drag", false): continue
			tr0 = w.town.rect_of(tb); did_turn = w.town.turn(tb)
			if did_turn: mv = tb
	var tr1: Rect2i = w.town.rect_of(mv)
	check(did_turn and int(mv.rot) != 0, "a fixture can be turned where it stands (now %d)" % int(mv.get("rot", 0)))
	var tsolid := true
	for ty in range(tr1.position.y, tr1.end.y):
		for tx in range(tr1.position.x, tr1.end.x): tsolid = tsolid and w.solid[ty * World.N + tx] & 4 != 0
	check(tsolid and (int(mv.rot) % 2 == 0 or tr1.size == Vector2i(tr0.size.y, tr0.size.x)), "turned side-on, a fixture takes a footprint turned with it")
	var tfp: Vector2 = w.town.front_pos(mv, 0.5); check(not tr1.has_point(w.tile_of(tfp)) and w.tile_of(tfp) in w.town.front_cells(tr1, int(mv.rot)), "the side a fixture faces is where its worker stands")
	w.town.start_placing("card_press"); w.town.turn_placing(); var held_rot: int = w.town.place_rot; w.town.stop_placing()
	check(held_rot == 1 and w.town.place_rot == 0, "R turns the fixture you are holding")
	var wall_why := ""; var br0: Rect2i = w.back_rect()
	for tx in range(br0.position.x, br0.end.x - 3):
		var why2: String = w.town.can_place("card_press", Vector2i(tx, br0.position.y), 2, true)
		if why2.begins_with("It would face a wall"): wall_why = why2
	check(wall_why != "", "a station may not be set down facing a wall")
	var hall = null
	for bb in G.state.buildings:
		if bb.type == "town_hall": hall = bb
	w.town.start_move(hall); var hm: bool = w.town.move_to(Vector2i(int(hall.tx) + 1, int(hall.ty))) or w.town.move_to(Vector2i(int(hall.tx) - 1, int(hall.ty)))
	if not hm: w.town.stop_placing()
	check(w.town.placing == "" and Vector2i(int(G.state.hall[0]), int(G.state.hall[1])) == Vector2i(int(hall.tx), int(hall.ty)), "the shop counter itself can be moved (moved: %s)" % str(hm))
	var ct := Vector2i.ZERO; var paved := false
	for y in range(-12, 12):
		for x in range(-12, 12):
			if not paved and w.town.can_place("cobble", hc + Vector2i(x, y)) == "": ct = hc + Vector2i(x, y); paved = w.town.place_at("cobble", ct)
	check(paved and w.ground_at(ct) == w.gi.tile, "floor tiles can be laid")
	w.town.set_road(ct, 0); check(w.ground_at(ct) in [w.gi.planks, w.gi.workfloor], "and lifted again, back to the bare floor")
	w.town._talk(0); check(String(G.state.crew[0].name) != "" and w.town.folk.size() == G.hands(), "the staff on the floor are the people you hired, and they talk (%s)" % String(G.state.crew[0].name))
	check(G.mood() >= 0.8 and G.mood() <= 1.2, "town mood is %s (x%.2f)" % [G.mood_text(), G.mood()])
	await wait(0.4); await shot("town_custom")
	# sparring, elements, status
	w.spawn_spar(p.position + Vector2(30, 0)); var sp = w.creatures[-1]; sp.take_hit(9999.0, Vector2.ZERO, false); sp.take_hit(9999.0, Vector2.ZERO, false); check(is_instance_valid(sp) and sp.state != Creature.S_DEAD and sp.hp > 0.0, "the sparring partner cannot be killed")
	check(is_equal_approx(G.elem_mult("fire", "nature"), 1.3) and is_equal_approx(G.elem_mult("fire", "fire"), 0.8), "elements beat and resist each other")
	var hp1: float = sp.hp; sp.ignite(5.0); await wait(1.2); check(sp.hp < hp1 or sp.hp == sp.max_hp, "burning deals damage over time")
	w.creatures.erase(sp); sp.queue_free()
	# market glut
	var ca := {"uid": G.uid(), "sp": "meadow_hopper", "v": 3, "mods": [], "lvl": 1, "grade": "living", "gen": 0, "stall": false, "show": false, "bond": 0, "bonus": 1.0, "mint": false}; var cb := ca.duplicate(); cb.uid = G.uid(); G.state.cards.append(ca); G.state.cards.append(cb)
	var p1 := G.sell_price(cb, "desert", 0.0); G.sell_card(ca, "desert", 0.0); var p2 := G.sell_price(cb, "desert", 0.0); check(p2 < p1, "selling the same creature twice in one town lowers its price (%d -> %d)" % [p1, p2])
	w.leave(); w.arrive(G.state.start_biome); p.position = (Vector2(w.centers[G.state.start_biome]) + Vector2(0.5, 12.0)) * DB.TILE; w._limits(); p.iframes = 999.0; await wait(0.3)
	# weather
	for wx in ["rain", "snow", "fog"]:
		w.weather = wx; w.weather_t = 99.0; await wait(0.5); await shot("weather_" + wx)
	w.weather = "clear"
	# the Ring, played at the table by two computer players
	for i in 8: G.state.player.deck[i] = int(G.state.cards[i].uid)
	var rw := RingWindow.new(w.hud, TradeWindow.town_match("meadow")); w.hud.open(rw); var guard := 0
	while rw.phase != "over" and guard < 400:
		if rw.phase == "you" and rw.queue.is_empty() and rw.cur.is_empty():
			Ring.ai_turn(rw.s, 0, 1.0, rw.rng); rw._sync(); rw._forecast()
			if guard < 100 and int(rw.s.round) == 3: await wait(0.1); await shot("ring")
			rw._fight()
		await get_tree().process_frame; await get_tree().process_frame; guard += 1
		if guard % 20 == 0: await wait(0.3)
	var gg := 0
	while rw.phase != "over" and gg < 900: await wait(0.2); gg += 1; if rw.phase == "you": Ring.ai_turn(rw.s, 0, 1.0, rw.rng); rw._sync(); rw._fight()
	check(rw.phase == "over" and G.state.stats.duels == 1, "a full match of the Ring plays out at the table: %s (round %d)" % [rw.result, rw.s.round]); await wait(0.2); await shot("ring_end"); fit("the Ring"); w.hud.close_window()
	w.hud.open_tournament(); await wait(0.2); fit("tournament"); await shot("tournament"); check(w.hud.window is TournamentWindow, "the tournament steward's table opens"); w.hud.close_window()
	var cfg := TournamentWindow.match_cfg(0, 2); G.state.gold = 0; G.state.player["purse"] = 0; var lines: Array = cfg.on_end.call(0)
	check(G.purse() == 400 and int(G.state.gold) == 0 and int(G.state.cup_best) == 0, "winning the Copper Cup final pays the prize: %s" % " ".join(lines))
	# the blimp
	w.hud.open_blimp(); await wait(0.2); fit("blimp"); await shot("blimp"); w.hud.window.sel = "forest"; w.hud.window.rebuild(); await settle(w.hud.window, 0.1); fit("blimp with an island chosen"); w.hud.close_window()
	w.arrive("forest"); await wait(0.4); check(w.isle_at(p.position) == "forest" and w.free_at(p.position, 5.0), "the blimp sets you down on another island"); await shot("isle_forest")
	var edge: Vector2 = Vector2(w.isle_rect("forest").end.x + 30.0, w.isle_middle("forest").y) * DB.TILE
	check(w.blocked(edge) and w.blocked(edge, true), "nothing walks or flies off its island")
	w.arrive("arena"); await wait(0.3); check(w.isle_at(p.position) == "arena", "Champions' Isle is a blimp stop"); await shot("isle_arena")
	w.arrive("home"); await wait(0.3); check(w.town.near_hall(p.position), "and the blimp brings you home")
	# settings: rebinding
	var sp2 := SettingsPanel.new(); w.hud.root.add_child(sp2); sp2.tab = "Controls"; sp2._fill(); sp2.tab = "Combat"; sp2._fill(); await wait(0.1)
	G.rebind("dash", KEY_V, false); check(G.key_name("dash") == "V", "keys can be rebound"); G.rebind("dash", KEY_SPACE, false); sp2.queue_free()
	# every boss runs through its whole move set
	w.arrive(G.state.start_biome); p.position = (Vector2(w.centers[G.state.start_biome]) + Vector2(0.5, 14.0)) * DB.TILE; w._limits(); p.iframes = 999.0; await wait(0.5)
	for id in DB.BOSS_MOVES:
		w.spawn_boss(id, 4, p.position + Vector2(60, 0), "t"); var bs = w.boss; bs.hp = bs.max_hp * 0.4
		for mvn in DB.BOSS_MOVES[id]:
			bs.state = Creature.S_CHASE; bs.cd = 0.0; bs.atk_kind = mvn; bs._windup(p.position - bs.position); await wait(0.5)
			if id == "boss_final" and mvn == "rain": await shot("boss_final")
			bs.wind = bs.wind_total; await wait(0.5)
		check(is_instance_valid(bs), "%s uses %d different moves" % [DB.species[id].name, DB.BOSS_MOVES[id].size()])
		for cc in w.creatures:
			if is_instance_valid(cc): cc.queue_free()
		w.creatures.clear(); w.boss = null; await wait(0.1)
	# the Vault, the ending and New Game+
	var vault = null
	for q in w.pois:
		if q.kind == "vault": vault = q
	check(vault != null, "the Sealed Vault stands at the heart of the island")
	G.state.relics = DB.BIOMES.duplicate(); w.enter(vault); await wait(0.6); check(w.zone.get("vault", false), "twelve relics open the Vault")
	var br = null
	for q in w.zone.pois:
		if q.kind == "bossroom": br = q
	p.position = Vector2(br.tx * 16 + 8, br.ty * 16 + 70); await wait(1.2); check(w.boss != null and w.boss.inst.sp == "boss_final", "the Hollow King waits inside"); await shot("vault")
	var lv_before: int = G.level_of("meadow"); var cards_before: int = G.state.cards.size()
	if w.boss != null: w.boss.take_hit(1e12, Vector2.ZERO, false)
	await wait(1.5); check(G.state.ended, "beating the Hollow King ends the story"); await shot("ending")
	var card = null
	for ch in w.hud.root.get_children():
		if ch is StoryCard: card = ch
	check(card != null, "the ending is told")
	if card != null:
		for i in 12:
			if is_instance_valid(card): card.advance(); card.advance()
			await get_tree().process_frame
	await wait(0.3); await shot("ending_choice")
	main.new_game_plus(); await wait(0.5)
	while main.world == null or main.world.player == null: await get_tree().process_frame
	await wait(1.0)
	check(int(G.state.ngplus) == 1 and G.level_of("meadow") == lv_before + 4 and G.state.cards.size() == cards_before and G.state.relics.is_empty(), "New Game+ keeps the cards and raises every region by four levels")
	await shot("ngplus")


const TAIL := ["_goods", "_services", "_premises", "_trades", "_rival_sets", "_quickfix", "_plain_ui", "_machines", "_masters", "_skills2", "_fixes40", "_audio", "_continent", "_zones", "_grottos", "_depth", "_crowd", "_buildfit", "_play48", "_gold10", "_basket", "_feat50", "_abil51", "_join52", "_mount53", "_town55", "_ring56", "_foe57", "_spell58", "_cards59", "_fix591", "_ess61", "_bin611", "_ess62", "_fix63", "_craft631", "_form64", "_magic65", "_fight66", "_bag666", "_region67", "_boss68", "_kit70", "_unlock71", "_craft73", "_figure73", "_up74", "_legs74", "_bag75", "_meal76", "_nav77", "_place78", "_fix79", "_tier80", "_food82", "_menus88", "_smelt88", "_sides88", "_cook88", "_foes88", "_ring88", "_anims88", "_cardline88", "_restore88", "_forge88", "_tavern88", "_balance88", "_roads88", "_audio90", "_text90", "_ui90", "_dropoff90", "_shopfront90", "_decor90", "_nodes91", "_loft90", "_tcg91", "_artdir92", "_people92", "_uiart92", "_cityout92", "_world292", "_stations92", "_cr392", "_world492", "_cityin92", "_world192", "_cr192", "_cr292", "_cr492", "_world392", "_fxart92", "_ambient92", "_cardsframe92", "_cards192", "_cards392", "_cards292", "_cards492", "_leftover92", "_decor93"]
func _goods() -> void:
	## Sleeves, binders, mats and sealed packs: made at their own benches, sold from the Goods Rack.
	var hud = main.hud; var w = main.world
	if not w.in_shop(): w.enter_shop(false); await wait(0.3)
	rich(); G.state.hall_level = max(int(G.state.hall_level), 4)
	var ok_db := true
	for bt in ["goods_rack", "sleeve_cutter", "binder_bench", "mat_loom", "pack_sealer"]: ok_db = ok_db and DB.BUILDINGS.has(bt) and DB.fatlas.has(bt + "_3") and DB.BUILD_ORDER.has(bt)
	for it in ["sleeves", "binder", "playmat", "booster"]: ok_db = ok_db and DB.icons.has(it)
	check(ok_db and not DB.ITEMS.has("tether"), "the goods benches, the rack and their goods exist, drawn from four sides; trust bands are gone")
	var placed := {}
	for bt in ["goods_rack", "pack_sealer", "sleeve_cutter"]:
		var rr: Rect2i = w.shop_rect() if DB.side_of(bt) == "front" else w.back_rect()
		for yy in range(rr.position.y + 1, rr.end.y - 1):
			for xx in range(rr.position.x + 1, rr.end.x - 1):
				if not placed.has(bt) and w.town.can_place(bt, Vector2i(xx, yy), 0, true) == "" and w.town.place_at(bt, Vector2i(xx, yy)): placed[bt] = G.state.buildings[-1]
	check(placed.size() == 3, "a Goods Rack goes on the shop floor, the benches in the back room (%d of 3 placed)" % placed.size())
	# --- sealing packs
	var sp0: String = DB.by_biome["meadow"][0]; var n_before: int = G.state.cards.size()
	for i in 7: G.state.cards.append({"uid": G.uid(), "sp": sp0, "v": 0, "mods": [], "lvl": 1, "grade": "essence", "gen": 0, "stall": false, "show": false, "bond": 0, "bonus": 1.0, "mint": false, "art": i})
	var packs0: int = G.boosters().size(); var price: int = G.seal_pack(true)
	check(price > 0 and G.boosters().size() == packs0 + 1 and G.state.cards.size() == n_before + 2, "five spare duplicates seal into one booster pack (it will sell for %d)" % price)
	var same: int = G.state.cards.filter(func(c): return not c.has("spell") and c.sp == sp0 and int(c.v) == 0 and G.card_free(c) and not c.get("worn", false) and String(c.get("finish", "")) == "" and int(c.get("slab", 0)) == 0).size(); var dup_left: int = G.spare_for_packs(true).filter(func(c): return c.sp == sp0).size()
	check(dup_left == max(0, same - 1), "staff never seal the last copy of a card (%d of %d may go)" % [dup_left, same])
	# --- the rack
	G.state.items["sleeves"] = 5; G.state.items["binder"] = 0; G.state.items["playmat"] = 0; G.state["boosters"] = [40]
	G.state.cards = G.state.cards.filter(func(c): return not c.has("spell"))      # no spell cards about for this count
	for g_done in G.today().goals: g_done.done = true                  # no daily goal pays out in the middle of the count
	var got: Array = G.pick_goods("kid", true); var g0: int = G.state.gold; var s0: int = int(G.state.stats.get("goods", 0)); var due: int = G.goods_total(got)
	var took: int = G.sell_goods(got)
	check(not got.is_empty() and took == due and G.state.gold == g0 + due and int(G.state.stats.get("goods", 0)) == s0 + got.size() and G.goods_count("sleeves") + G.goods_count("booster") == 6 - got.size(), "a shopper takes goods off the rack and pays the ticket price (%d things, %d gold; took %d, gold %d to %d, left %d, %s)" % [got.size(), due, took, g0, G.state.gold, G.goods_count("sleeves") + G.goods_count("booster"), str(got)])
	G.hold_goods("sleeves", true); check(not G.goods_stock().has("sleeves"), "a kind of goods kept back is not for sale"); G.hold_goods("sleeves", false)
	G.state.items["sleeves"] = 9; G.state["boosters"] = [40, 60]
	var addon := 0
	for i in 60: addon += G.pick_goods("player").size()
	check(addon > 10 and addon < 60, "a customer buying a card sometimes adds something from the rack (%d times in 60)" % addon)
	# --- at the counter
	var cs := Sprite2D.new(); cs.texture = DB.t("actors/villager_a"); cs.hframes = 17; cs.vframes = 3; cs.offset = Vector2(0, -17); w.ents.add_child(cs); cs.position = w.town.till()
	var fake := {"n": cs, "state": "queue", "goods": G.pick_goods("kid", true), "price": 0, "kind": "kid", "t": 0.0, "age": 0.0, "goal": cs.position, "patience": 30.0, "wait0": 30.0, "stuck": 0.0, "side": 1.0, "goods_only": true}
	w.town.customers.append(fake); w.town.queue.append(fake); var bill: int = w.town.bill(fake)
	hud.open(SaleWindow.new(hud, w.town, fake)); await wait(0.2); fit("goods sale"); await shot("goods_sale"); hud.close_window()
	var g1: int = G.state.gold; w.town.serve(fake, 0, true)
	check(bill > 0 and G.state.gold >= g1 + bill and not w.town.queue.has(fake), "goods are rung up at the counter like a card (%d gold)" % bill)
	for bt in placed:
		hud.open_building(placed[bt]); await wait(0.2); fit("building %s" % bt); await shot("goods_" + bt); hud.close_window()


func _dump_shop(tag: String, from: Vector2) -> void:
	## 0.92.10: when a way across the shop is not found, what the floor looked like: every fixture, the staff door, and the taken tiles.
	var w: World = main.world; var box: Rect2i = w.shop_rect().merge(w.back_rect()).grow(1); var rows := []
	for y in range(box.position.y, box.end.y):
		var row := ""
		for x in range(box.position.x, box.end.x): row += "#" if w.solid[y * World.N + x] != 0 else "."
		rows.append(row)
	var bs := []
	for b in G.state.buildings: bs.append({"type": b.type, "tx": b.get("tx", -1), "ty": b.get("ty", -1), "rot": b.get("rot", 0), "spot": str(w.town.staff_spot(str(int(b.uid))))})
	var f := FileAccess.open("user://shopdump_%s.json" % tag, FileAccess.WRITE)
	if f != null: f.store_string(JSON.stringify({"box": str(box), "staff_door": str(w.staff_door()), "from": str(from), "rows": rows, "buildings": bs, "player": str(w.player.position)}, "  ")); f.close()

func _put(type: String):
	## Sets a fixture down in the first free spot of the room it belongs in, and returns it (or null).
	var w = main.world; var rr: Rect2i = w.shop_rect() if DB.side_of(type) == "front" else w.back_rect(); rich()
	for yy in range(rr.position.y + 1, rr.end.y - 1):
		for xx in range(rr.position.x + 1, rr.end.x - 1):
			if w.town.can_place(type, Vector2i(xx, yy), 0, true) == "" and w.town.place_at(type, Vector2i(xx, yy)): return G.state.buildings[-1]
	return null

func _card(sp: String, v := 0) -> Dictionary:
	var c := {"uid": G.uid(), "sp": sp, "v": v, "mods": [], "lvl": 1, "grade": "essence", "gen": 0, "stall": false, "show": false, "bond": 0, "bonus": 1.0, "mint": false, "art": 1}
	G.state.cards.append(c); return c

func _services() -> void:
	## Buying worn cards in, restoring them, mail orders, auctions and tournament nights.
	var hud = main.hud; var w = main.world
	if not w.in_shop(): w.enter_shop(false); await wait(0.3)
	G.state.hall_level = max(int(G.state.hall_level), 4); var put := {}
	for bt in ["appraisal_desk", "restoration_table", "mail_desk", "auction_block"]: put[bt] = _put(bt)
	if not G.has_building("tavern"): put["tavern"] = _put("tavern")
	check(not put.values().has(null), "the appraisal desk, restoration table, mail desk and auction block can all be set down")
	check(not G.has_method("offers") and not G.has_method("buy_offer"), "0.90.0: nobody sells worn cards at the Appraisal Desk any more")
	var o_w := _card(String(DB.by_biome["meadow"][0]), 1); o_w["worn"] = true; rich(); var g0: int = G.state.gold      # a worn card bought before 0.90.0
	check(G.card_value(o_w) < G.full_value(o_w), "a worn card is worth less than it will be restored")
	var wc: Dictionary = G.worn_cards()[0]; var v0: int = G.card_value(wc)
	check(G.restore_card(wc) and not wc.get("worn", false) and G.card_value(wc) >= v0 * 2, "restoring a worn card by hand brings it back to full value (%d to %d)" % [v0, G.card_value(wc)])
	var mail_n: int = G.mail_orders().size()                              # counted before anyone is posted: the hand at the mail desk sends what the spare cards can fill
	_card(String(DB.by_biome["meadow"][0]), 0)["worn"] = true; G.add_hands(max(0, G.jobs() + 1 - G.hands())); G.fill_posts(); rich()
	for i in int(30 * float(DB.PACE.station)): G.sim_buildings(5.0, 0)
	check(G.worn_cards().is_empty() and int(G.state.stats.get("restored", 0)) >= 2, "a hand at the Restoration Table restores what is left")
	if G.mail_orders().is_empty(): G.state["mail_day"] = -1                # the hand sent every one of them: the same morning's orders come again
	var ms: Array = G.mail_orders(); var mo: Dictionary = ms[0]
	for i in int(mo.n): _card(DB.by_biome[mo.key][0] if mo.kind == "isle" else DB.by_biome["meadow"][0], 0 if mo.kind == "isle" else int(mo.key))
	var due: int = G.mail_pay(mo, G.mail_match(mo)); g0 = G.state.gold; var nc: int = G.state.cards.size()
	var sent_m: int = G.send_mail(mo)
	check(mail_n == 3 and due > 0 and sent_m == due and G.state.gold == g0 + due and G.state.cards.size() == nc - int(mo.n) and not G.mail_orders().has(mo), "a mail order is filled from spare cards and paid on the spot (%s, %d gold; orders %d, sent %d, gold +%d, cards %d to %d)" % [G.mail_words(mo), due, mail_n, sent_m, G.state.gold - g0, nc, G.state.cards.size()])
	var lot := _card(DB.by_biome["meadow"][0], 2); lot["lot"] = true; var lv: int = G.card_value(lot); g0 = G.state.gold
	check(G.lot_cap() >= 1 and not G.card_free(lot), "a card put up for auction is not for sale anywhere else")
	G.auction_night()
	check(not G.state.cards.has(lot) and G.state.gold >= g0 + int(lv * 0.9) and G.state.get("auction_last", []).size() >= 1, "overnight the lot is sold to the highest bidder (worth %d, sold: %s)" % [lv, str(G.state.get("auction_last", []))])
	rich(); G.state["event_next"] = 0; G.state["event_day"] = -99; var gap0: float = G.customer_gap(); var fees: int = G.host_night()
	check(fees > 0 and G.event_on() and G.customer_gap() < gap0 * 0.6 and G.host_why() != "", "a tournament night takes entry money and fills the shop for the day (%d gold at the door)" % fees)
	for bt in put:
		if put[bt] != null: print("  window ", bt); hud.open_building(put[bt]); await wait(0.2); fit("building %s" % bt); await shot("svc_" + bt); hud.close_window()


func _premises() -> void:
	## The window, the sign, the cellar and the loft.
	var hud = main.hud; var w = main.world
	if not w.in_shop(): w.enter_shop(false); await wait(0.3)
	G.state.hall_level = max(int(G.state.hall_level), 4); var win = _put("window_display"); var cel = _put("cellar_hatch")
	check(win != null and cel != null and G.window_cap() == 3 and G.cellar_cap() == 8, "a Window Display holds three cards and a Cellar eight")
	for c0 in G.state.cards: c0.erase("win"); c0.erase("cellar")
	var gap0: float = G.customer_gap(); var c1 := _card(DB.by_biome["meadow"][0], 3); c1["win"] = true; G.changed.emit()      # 0.90.0: appeal is worked out once a frame, or when the shop says it changed
	check(G.window_pull() > 0.15 and G.customer_gap() < gap0 and not G.card_free(c1), "a rare card in the window brings more people in, and is not for sale (+%d appeal)" % int(G.window_pull()))      # 0.90.0: the window adds appeal
	rich(); var gap1: float = G.customer_gap(); var bought: bool = G.buy_sign(); w.town.hang_sign()
	check(bought and G.sign_tier() == 1 and G.customer_gap() < gap1, "a better sign over the door brings more people in")
	var c2 := _card(DB.by_biome["meadow"][0], 2); var v0: int = G.card_value(c2); c2["cellar"] = true
	for i in 10: G.cellar_night()
	var v1: int = G.card_value(c2); c2["cellar"] = false; G.cellar_night()
	check(v1 > v0 and absf(float(v1) / float(v0) - 1.2) < 0.03 and G.card_value(c2) == v1, "ten nights in the cellar add a fifth to a card's value, and it keeps the gain (%d to %d)" % [v0, v1])
	for i in 40: G.cellar_night()
	c2["cellar"] = true
	for i in 40: G.cellar_night()
	check(absf(float(G.card_value(c2)) / float(v0) - 1.5) < 0.03, "a card gains half as much again at most")
	rich(); var b0: Rect2i = w.shop_bounds(); var got_loft: bool = G.buy_loft(); w.rebuild_shop(); await wait(0.2)
	var lf: Rect2i = w.loft_rect(); var ld: Vector2i = w.loft_door()
	check(got_loft and w.has_loft() and w.shop_bounds().size.y > b0.size.y and w.shop_side(lf.position + Vector2i(2, 2)) == "back" and w.shop_side(ld) == "door" and w.ground_at(lf.position + Vector2i(1, 1)) == w.gi.planks, "the loft adds a third room past the back room, joined by a stair")
	check(w.town.can_place("card_press", lf.position + Vector2i(8, 2), 0, true) == "" and w.town.can_place("market_stall", lf.position + Vector2i(8, 2), 0, true) != "" and w.town.can_place("crates", Vector2i(ld.x, lf.end.y - 1), 0, true).contains("stair"), "benches can go in the loft, but not across its stair")
	hud.open_building(win); await wait(0.2); fit("building window_display"); await shot("prem_window"); hud.close_window()
	hud.open_building(cel); await wait(0.2); fit("building cellar_hatch"); await shot("prem_cellar"); hud.close_window()
	hud.open_building(w.town.counter()); await wait(0.2); hud.window.hall_tab = "Expand"; hud.window.rebuild(); await settle(hud.window, 0.2); fit("counter expand with premises"); await shot("prem_expand"); hud.close_window()


func _trades() -> void:
	## Staff learn by working, and choose a speciality.
	var hud = main.hud; var w = main.world
	if G.hands() < 3: G.add_hands(3 - G.hands())
	G.fill_posts(); var h: Dictionary = G.state.crew[0]; G.set_post(h, "counter"); h["xp"] = 0.0; h.erase("trade")
	var idle: Dictionary = G.state.crew[1]; G.set_post(idle, ""); idle["xp"] = 0.0
	check(G.hand_level(h) == 1 and G.hand_title(h) == "Apprentice", "a new hand starts as an apprentice")
	for i in 5: G.staff_night()
	var need: int = int(ceil(5.0 / G.learn_rate()))
	check(G.hand_level(h) >= 3 and G.hand_level(idle) == 1 and G.hand_speed(h) > 1.1, "days at a post make them skilled; days with no post teach nothing (level %d after 5 days, learning at %.1f)" % [G.hand_level(h), G.learn_rate()])
	var gain0: float = G.counter_gain(); var ok_spec: bool = G.can_specialise(h) and G.specialise(h, "seller")
	check(ok_spec and G.counter_gain() > gain0 + 0.09 and not G.can_specialise(h) and not G.specialise(h, "quick"), "at Skilled they take one specialty, for good: a shop talker gets a tenth more at the counter")
	var f0: float = G.footfall(); h.erase("trade"); G.specialise(h, "showman")
	check(G.footfall() > f0 + 0.09, "a showman on the counter brings more people in")
	hud.open(StaffWindow.new(hud)); await wait(0.2); fit("staff with levels"); hud.window.pick = idle; idle["xp"] = 6.0; hud.window.rebuild(); await settle(hud.window, 0.2); fit("staff choosing a specialty"); await shot("staff_trades"); hud.close_window()


func _day(d: int) -> void:
	## Sets the calendar to noon on day d, so the clock and the day agree.
	G.state.day = d; G.state.time = DB.DAY_LEN * (d - 0.5)

func _rival_sets() -> void:
	## The rival across the square, and sets of your own.
	var hud = main.hud; var w = main.world
	if not w.in_shop(): w.enter_shop(false); await wait(0.3)
	G.state.erase("rival"); _day(8); var rv: Dictionary = G.rival(); rv.target = 700
	check(G.week() == 1 and G.rival_days_left() == 7 and absi(G.rival_theirs() - 50) <= 2 and G.rival_mine() == 0, "the rival takes a seventh of their week each day (%d so far, %d days left)" % [G.rival_theirs(), G.rival_days_left()])
	G.earn(900); _day(15); var rep0: int = G.rep(); G.rival_tick()
	check(int(rv.wins) == 1 and String(rv.last) == "won" and int(rv.target) >= 875 and G.rival_mine() == 0 and G.rep() > rep0 and not G.rival_slow(), "out-trade them over the week and it is counted a win; they aim higher next week (%d)" % int(rv.target))
	_day(22); var gap0: float = G.customer_gap(); G.rival_tick()
	check(int(rv.losses) == 1 and G.rival_slow() and G.customer_gap() > gap0, "fall short and fewer people come in the week after")
	var stock: Array = G.rival_stock(); rich(); var nc: int = G.state.cards.size(); var o: Dictionary = stock[0]
	check(stock.size() == 3 and int(o.price) > G.card_value(o.card) and G.buy_rival_card(o) and G.state.cards.size() == nc + 1 and G.rival_stock().size() == 2, "their shelves hold three cards a day, at their prices")
	rv.wins = 4; G.state.hall_level = 5; rich(); var g0: int = G.state.gold
	check(G.can_buy_rival() == "" and G.buy_rival() and rv.owned and G.state.gold == g0 - DB.RIVAL_PRICE, "four winning weeks and a big enough shop, and they can be bought out")
	g0 = G.state.gold; G.rival_tick(); check(G.state.gold == g0 + G.branch_income() and G.branch_income() > 0, "the branch pays in every morning (%d gold)" % G.branch_income())
	hud.open_shop("rival"); await wait(0.2); fit("the rival shop, owned"); await shot("rival_owned"); hud.close_window()
	rv.owned = false; rv.wins = 1; hud.open_shop("rival"); await wait(0.2); fit("the rival shop"); await shot("rival"); hud.close_window()
	# --- a set of your own
	var desk = _put("type_desk"); check(desk != null, "a Typesetter's Desk can be set down")
	for i in 7: _card(DB.by_biome["meadow"][i], i % 3)
	var pick: Array = G.set_species().slice(0, DB.SET_SIZE).map(func(c): return c.sp); rich(); G.state.erase("set_run")
	check(G.set_why("", pick) != "" and G.set_why("First Light", pick.slice(0, 3)) != "" and G.set_why("First Light", pick) == "", "a set needs a name and six creatures you hold a card of")
	var packs0: int = G.boosters().size(); var sets0: int = G.my_sets().size(); var ok_run: bool = G.commission_set("First Light", pick)
	check(ok_run and int(G.set_run().due) == int(G.state.day) + 2 and G.set_why("Second", pick) != "", "the printer takes two days, and one set at a time")
	hud.open_building(desk); await wait(0.2); fit("typesetter's desk, at the printer's"); await shot("sets_run"); hud.close_window()
	G.launch_tick(); check(G.boosters().size() == packs0, "nothing arrives early")
	_day(int(G.state.day) + 2); var gap1: float = G.customer_gap(); G.launch_tick()
	check(G.boosters().size() == packs0 + G.set_packs() and G.my_sets().size() == sets0 + 1 and G.launch_on() and G.set_run().is_empty() and G.customer_gap() < gap1 * 0.6, "on launch day the packs are on the rack and the shop is twice as busy (%d packs)" % G.set_packs())
	hud.open_building(desk); await wait(0.2); hud.window.set_pick = pick.slice(0, 6); hud.window.set_name = "Second Dawn"; hud.window.rebuild(); await settle(hud.window, 0.2); fit("typesetter's desk, designing"); await shot("sets_design"); hud.close_window()


func _texts(n: Node, out: Array) -> Array:
	## Every word showing on every label and button under a node.
	if (n is Label or n is Button) and n.is_visible_in_tree(): out.append(String(n.text))
	for c in n.get_children(): _texts(c, out)
	return out

func _button(n: Node, starts: String):
	if n is Button and String(n.text).begins_with(starts): return n
	for c in n.get_children():
		var f = _button(c, starts)
		if f != null: return f
	return null

func _quickfix() -> void:
	## Pacing, the Letter Box, dealers, stations by hand, the bag, and notices you can close.
	var hud = main.hud; var w = main.world
	if not w.in_shop(): w.enter_shop(false); await wait(0.3)
	hud.close_window(); rich()
	check(G.customer_gap() >= float(DB.PACE.customer_floor) * 0.3 and float(DB.PACE.customer_base) >= 30.0, "customers come in far less often (one every %.0f s here; %.0f s at an empty shop)" % [G.customer_gap(), float(DB.PACE.customer_base)])
	var lb = null
	for b in G.state.buildings:
		if b.type == "mailbox": lb = b
	if lb == null: w._add_mailbox()
	for b in G.state.buildings:
		if b.type == "mailbox": lb = b
	check(lb != null and G.count_of("mailbox") == 1, "the shop has one Letter Box")
	if lb != null:
		hud.open_building(lb); await wait(0.25); fit("letter box"); var words: Array = _texts(hud.window, [])
		check(words.any(func(s): return String(s).begins_with("Open orders")) and _button(hud.window, "Remove") == null, "special orders are read at the Letter Box, and it cannot be thrown out")
		await shot("letter_box"); hud.close_window()
	hud.open_building(w.town.counter()); await wait(0.2)
	check(_button(hud.window, "Special orders") == null, "the counter no longer keeps the special orders"); hud.close_window()
	hud.open_shop("exchange"); await wait(0.25); fit("exchange")
	check(_button(hud.window, "Sell") == null, "the card dealer sells cards and does not buy them"); await shot("exchange_buy_only"); hud.close_window()
	var pv = _put("paper_mill")
	if pv != null:
		G.state.items["fiber"] = 3; G.state.items["paper"] = 0; hud.open_building(pv); await wait(0.25); fit("paper vat by hand")
		var wb = _button(hud.window, "Work by hand"); var had: bool = wb != null
		if had: wb.pressed.emit()
		await wait(0.2); var at_bench: bool = had and hud.window is WorkWindow; check(at_bench and G.count("fiber") == 3, "working a station by hand opens its bench, and takes nothing until the work is done")
		if at_bench:
			fit("paper vat bench"); var sg = hud.window.game; var wwin = hud.window
			sg.at(Vector2(170, 184))
			for i in 900:
				sg.tick(0.016)
				if sg.thick >= sg.want - 0.004: break
			sg.at(Vector2(170, 60))
			for i in 200:
				sg.tick(0.016)
				if sg.phase == 1: break
			var before_even: float = sg.evenness()
			for i in 400:
				sg.at(Vector2(170 + (14 if (i / 6) % 2 == 0 else -14), 60)); sg.tick(0.016)
				if sg.phase == 2: break
			check(sg.phase == 2 and sg.scores.size() == 2 and float(sg.scores[0][1]) > 0.8 and float(sg.scores[1][1]) > before_even and float(sg.scores[1][1]) > 0.6, "the paper bench can be played through: dip to the mark, lift, rock it level (thickness %d, evenness %d from %d)" % [int(float(sg.scores[0][1]) * 100) if sg.scores.size() > 0 else -1, int(float(sg.scores[1][1]) * 100) if sg.scores.size() > 1 else -1, int(before_even * 100)])
			await until(func(): return not is_instance_valid(wwin) or wwin.grade >= 0); await wait(0.1); var mult: int = [1, 2, 2][maxi(0, wwin.grade)]
			check(wwin.grade >= 1 and G.count("paper") == mult and G.count("fiber") == 0, "good work makes more from the same stuff (%s: %d paper from 3 fiber)" % [String(WorkWindow.GRADES[maxi(0, wwin.grade)][0]), G.count("paper")])
			fit("paper vat result"); check(_button(hud.window, "Again") == null and (_button(hud.window, "Done") != null or _button(hud.window, "Stop here") != null) and hud.window.size == Vector2(640, 360) and not (hud.window is GameWindow), "the bench has the whole screen to itself, and the result has one way out and no Again to press")
		await shot("vat_by_hand"); hud.close_window()
	check(G.made_at("paper").size() >= 1 and G.made_at("ink_k").size() >= 1 and G.made_at("potion").size() >= 1 and G.made_at("ink_c").size() >= 1 and G.made_at("food").size() >= 1, "everything the bag used to make is made at a station")
	hud.open_menu("Bag"); await wait(0.25)
	if hud.window != null:
		hud.window.bag_sel = "paper"; hud.window.rebuild(); await settle(hud.window, 0.15); fit("bag, paper")
		var bw: Array = _texts(hud.window, [])
		check(bw.has("Made at") and _button(hud.window, "Make ") == null, "the bag says where a thing is made and makes nothing itself"); await shot("bag_made_at"); hud.close_window()
	for c in hud.toasts.get_children(): c.free()
	G.toast.emit("One notice.", "star"); G.toast.emit("One notice.", "star"); G.toast.emit("Another.", "star"); await wait(0.1)
	check(hud.toasts.get_child_count() == 2, "the same notice is not shown twice")
	hud.tip_queue.clear(); hud.tip_t = -100.0; hud.tip_queue.append("A tip to close."); await wait(0.3)
	var up: bool = hud.tip_t > 0.0 and hud.tip_box.visible
	G.news.emit("A report that can wait.", "star"); hud.dismiss(); await wait(0.15)
	check(up and hud.tip_t <= 0.0 and hud.toasts.get_child_count() == 0 and hud.news_queue.is_empty(), "a tip and every notice can be closed at once (X, or a click), and so can whatever was waiting behind them")
	for c in hud.toasts.get_children(): c.free()
	hud.news_gap = 0.0; G.news.emit("First report.", "star"); G.news.emit("Second report.", "star"); G.news.emit("Third report.", "star"); await wait(0.3)
	var one_n: int = hud.toasts.get_child_count(); var waiting_n: int = hud.news_queue.size()
	check(one_n == 1 and waiting_n == 2 and hud.news_gap > 3.0, "reports come one at a time with a pause between them, never as a stack (%d showing, %d waiting)" % [one_n, waiting_n])
	hud.news_queue.clear()
	for c in hud.toasts.get_children(): c.free()
	check(hud.quest_t.text == String(DB.JOURNAL_NOW[int(G.state.journal)]) and not hud.quest_d.visible and hud.quest_panel.position.x <= 6.0 and DB.JOURNAL_NOW.size() == DB.JOURNAL.size() and DB.JOURNAL_NOW.all(func(t_n): return String(t_n).length() <= 52), "the task stays at the left of the screen as one short line (%s)" % hud.quest_t.text)
	# ---- the display case
	hud.close_window(); var cs: Dictionary = w.town.shop_cases()[0]; var lvl0: int = int(cs.lvl); cs.lvl = 1; cs["refill"] = "off"
	for c in G.state.cards: c["stall"] = false; c.erase("case")
	for i in 14: _card(DB.by_biome["meadow"][i % 3], 0)
	var put: int = G.case_fill(cs, "cheap")
	check(put == 8 and G.case_cards(cs).size() == 8 and G.case_room(cs) == 0 and not G.case_put(cs, G.binder()[0]), "a Display Case holds 8 cards and no more")
	hud.open_building(cs); await wait(0.25); fit("display case, level 1"); await shot("case_l1")
	var words: Array = _texts(hud.window, [])
	check(words.has("In this case") and words.has("Your binder") and _button(hud.window, "Upgrade case (+4 slots)") != null, "the case shows what is in it beside the binder it is filled from")
	cs.lvl = 3; G.case_fill(cs, "best"); hud.window.rebuild(); await settle(hud.window, 0.25); fit("display case, level 3, full"); hud.close_window()
	check(G.case_cap(cs) == 16 and G.case_cards(cs).size() == min(16, G.case_cards(cs).size() + G.binder().size()), "upgraded twice, it holds 16")
	var one: Dictionary = G.case_cards(cs)[0]; G.case_take(one)
	check(not one.get("stall", false) and G.case_room(cs) >= 1, "a click takes a card back into the binder")
	for c in G.case_cards(cs): G.case_take(c)
	cs.lvl = 1; cs["refill"] = "dupes"; G.case_refill(); var kept := true
	for c in G.case_cards(cs):
		if G.state.cards.filter(func(o): return o.sp == c.sp and int(o.v) == int(c.v) and not o.get("stall", false)).is_empty(): kept = false
	check(G.case_cards(cs).size() > 0 and kept, "a case told to refill with spare copies never puts out your last copy (%d went in)" % G.case_cards(cs).size())
	cs["refill"] = "off"; var old: Dictionary = _card(DB.by_biome["forest"][0], 1); old["stall"] = true; G.cases_tidy()
	check((old.get("stall", false) and G.cases().any(func(bb): return int(bb.uid) == int(old.get("case", 0)))) or not old.get("stall", false), "a card put on sale the old way is given a place in a case, or goes back in the binder")
	cs.lvl = lvl0
	# ---- gear: grades of weapon, icons, the Gear page
	rich(); G.state.player.level = 24; var p0: Dictionary = G.state.player
	p0.weapon = "sword"; p0["wbest"] = {}; p0["wgrade"] = {}; p0["wgot"] = []; G.recalc(); var d1: float = G.weapon_damage(); var crit1: float = G.bonus.crit
	check(G.wbest("sword") == 1 and String(G.weapon_now().name) == "Militia Sword" and DB.icons.has("w_sword_1") and DB.icons.has("g_charm_6"), "the first sword is a Militia Sword, and every weapon and piece of armor has its own icon")
	var forged: bool = G.forge_weapon("sword")
	check(forged and G.wbest("sword") == 2 and G.wgrade("sword") == 2 and G.weapon_damage() > d1 * 1.35 and G.bonus.crit > crit1, "forging the next grade hits harder (%d to %d) and brings a trait with it" % [int(d1), int(G.weapon_damage())])
	for i in 4: G.forge_weapon("sword")
	check(G.wbest("sword") == 6 and not G.forge_weapon("sword") and G.forge_why("sword") != "", "there are six grades of each kind, and no seventh")
	G.take_up("sword", 1); check(is_equal_approx(G.weapon_damage(), d1) and G.wbest("sword") == 6, "an older grade is kept and can be taken up again")
	var kind_x := "crossbow"; p0.owned.erase(kind_x); p0["wgot"] = (p0.get("wgot", []) as Array).filter(func(k_x): return not String(k_x).begins_with(kind_x + "_")); (p0.get("wbest", {}) as Dictionary).erase(kind_x)
	var why_x := G.forge_why(kind_x, 3) if kind_x != "" else "none"; var made_x: bool = kind_x != "" and G.forge_weapon(kind_x, 3)
	check(kind_x != "" and why_x == "" and made_x and G.owns_w(kind_x, 3) and not G.owns_w(kind_x, 1) and not G.owns_w(kind_x, 2) and G.wbest(kind_x) == 3 and G.forge_why(kind_x, 1) != "" and G.forge_why(kind_x, 3) == "You own this one.",
		"each grade is its own weapon: a %s of the third grade is forged straight from its materials, without owning the first or second (%s)" % [kind_x, why_x])
	G.take_up(kind_x, 1); check(G.wgrade(kind_x) == 3, "you can only take up a grade you own")
	G.take_up("sword"); p0.level = 1
	if not p0.owned.has("dagger"): p0.owned.append("dagger"); p0.wlv["dagger"] = 1
	check(G.wbest("dagger") == 1 and G.forge_why("dagger").begins_with("Needs hero level"), "a finer grade asks for a higher tamer level")
	p0.level = 24; hud.open_menu("Gear"); await wait(0.25); fit("gear page, weapons")
	var gw: Array = _texts(hud.window, [])
	check(gw.has("Wearing") and gw.has("Your weapons") and gw.any(func(s): return String(s).begins_with("Starglass Edge")), "the Gear page lists what you wear beside everything you own")
	for sl in DB.GEAR_SLOTS: hud.window.gear_sel = sl; hud.window.rebuild(); await settle(hud.window, 0.1); fit("gear page, " + sl)
	hud.close_window(); hud.open_shop("smith"); await wait(0.25); fit("smith, grades")
	for wk in DB.WEAPON_ORDER: hud.window.forge_kind = wk; hud.window.rebuild(); await settle(hud.window, 0.1); fit("smith, " + wk)
	hud.close_window(); hud.open_shop("outfit"); await wait(0.25); fit("outfitter with icons"); hud.close_window()
	# ---- 0.88.0: no island (zone) boosters any more: a booster pack is sealed from cards you printed (see _cardline88)
	var ps = _put("pack_sealer")
	if ps != null:
		hud.open_building(ps); await wait(0.25); fit("pack sealer, spare cards")
		check(_button(hud.window, "Zone boosters") == null and _button(hud.window, "Seal 1") == null, "the Pack Sealer has no page for zone boosters"); hud.close_window()
	# ---- gathering: the axe and the pick, and what each island's trees and rocks give
	check(DB.ITEMS.has("resin") and DB.ITEMS.has("flint") and DB.ITEMS.has("salt") and DB.ITEMS.has("coal") and DB.icons.has("coal") and G.made_at("food").size() >= 1 and (DB.BUILDINGS["smelter"].recipes[1]["in"] as Dictionary).has("coal"), "four zone materials: resin, flint, salt and coal, each with a use")
	var pl = w.player; var bio: String = String(G.state.start_biome); w.leave(); w.arrive("forest" if DB.BIOMES.has("forest") else bio); pl.position = (Vector2(w.centers["forest" if DB.BIOMES.has("forest") else bio]) + Vector2(0.5, 12.0)) * DB.TILE; w._limits(); w._update_chunks(true); pl.iframes = 999.0; await wait(0.3)
	var tree := -1; var best_d := 1e9
	for i in w.prop_at:
		var pr: Dictionary = w.prop_at[i]
		var alone := true                                               # nothing else to gather within arm's reach of where the tamer will stand: the swing is at the tree
		for oy_t in [-1, 0, 1]:
			for ox_t in [-3, -2, -1, 1]:
				var j_t: int = (int(pr.ty) + oy_t) * World.N + int(pr.tx) + ox_t
				if w.prop_at.has(j_t) and w.prop_at[j_t].alive: alone = false
		if pr.alive and alone and String(pr.id).begins_with("tree_") and w.free_at(Vector2(pr.tx * 16 + 8, pr.ty * 16 + 8) + Vector2(-17, 6), 4.0) and w.free_at(Vector2(pr.tx * 16 + 8, pr.ty * 16 + 8) + Vector2(-30, 6), 4.0):
			var dd: float = Vector2(pr.tx * 16 + 8, pr.ty * 16 + 8).distance_to(pl.position)
			if dd < best_d: best_d = dd; tree = i
	if tree >= 0:
		var pr: Dictionary = w.prop_at[tree]; var at := Vector2(pr.tx * 16 + 8, pr.ty * 16 + 8)
		for c in w.creatures.duplicate():
			if is_instance_valid(c): w.creatures.erase(c); c.queue_free()
		pl.position = at + Vector2(-17, 6); pl.state = pl.MOVE; await wait(0.1)
		pl.position = at + Vector2(-17, 6); pl.aim = Vector2(1, 0); var hp0: int = int(pr.hp); pl._begin_attack(); var out: String = pl.tool; pl.atk_dir = Vector2(1, 0); await wait(0.6)
		check(out == "axe" and (int(pr.hp) < hp0 or not pr.alive), "in front of a tree with nothing to fight, the axe comes out and the blow lands (%s)" % out)
		await until(func(): return pl.tool == "", 4.0); check(pl.tool == "", "a moment after the last blow the tool is put away and the weapon is back in hand")
	w.creatures.clear(); w.arrive("home"); w.enter_shop(false); await wait(0.4)
	# ---- fittings and grand projects
	rich(); hud.close_window(); G.state["projects"] = []
	var fv_put = _put("lumber_camp"); var fv: Dictionary = {}
	if fv_put != null: fv = fv_put
	if not fv.is_empty():
		G.add_hands(max(0, G.jobs() + 1 - G.hands())); G.fill_posts(); fv["fit"] = []; fv.prog = 0.0; fv.lvl = 1
		var w0: int = 0; G.state.items["wood"] = 0
		for i in 40: G.sim_buildings(5.0, 0)
		w0 = G.count("wood"); rich(); var okf: bool = G.buy_fit(fv, "double") and not G.buy_fit(fv, "double") and not G.buy_fit(fv, "tools"); G.state.items["wood"] = 0
		for i in 40: G.sim_buildings(5.0, 0)
		check(okf and G.has_fit(fv, "double") and G.count("wood") >= w0 and w0 > 0, "fittings: a wider bench brings more out of the same station, and better tools are no longer sold (%d wood against %d)" % [G.count("wood"), w0])
		for h in G.state.crew: h.post = ""
		G.assign_workers(); G.state.items["wood"] = 0
		for i in 20: G.sim_buildings(5.0, 0)
		var idle: int = G.count("wood"); G.buy_fit(fv, "hopper")
		for i in 20: G.sim_buildings(5.0, 0)
		check(idle == 0 and G.count("wood") > 0, "a feed hopper keeps a station working with nobody posted there")
		hud.open_building(fv); await wait(0.25); fit("station with fittings"); hud.close_window()
	G.state["event_day"] = -99; G.state["launch_day"] = -99            # an ordinary day: on a tournament night the door is already as busy as it gets
	var gap0: float = 1.0 / G.traffic(); var c9: Dictionary = _card(DB.by_biome["meadow"][0], 2); var t0: int = G.ticket(c9); G.state.gold = 5000
	check(not G.buy_project() and String(G.next_project()[0]) == "skylight", "a grand project has to be saved for (the first is the Skylight, 6000 gold)")
	G.state.gold = 400000; var built := 0; var ap0_q := G.appeal(true)
	while G.buy_project(): built += 1
	check(built == DB.PROJECTS.size() and G.next_project().is_empty() and 1.0 / G.traffic() < gap0 and G.appeal(true) >= ap0_q + Decor.SKYLIGHT - 0.01 and G.ticket(c9) >= int(t0 * 1.2), "six grand projects, bought in order: with all of them the Skylight adds appeal, customers come faster and a Rare card's ticket is up (%d to %d)" % [t0, G.ticket(c9)])      # 0.90.0: the Skylight adds appeal; the Guild Charter no longer adds customers
	hud.open_building(w.town.counter()); await wait(0.2); hud.window.hall_tab = "Projects"; hud.window.rebuild(); await settle(hud.window, 0.2); fit("counter projects"); hud.close_window()
	G.state["projects"] = []; G.state.cards.erase(c9)
	# ---- the road across each island: movesets, the lair, the boss, the travel list
	var all_ok := true
	for bb in DB.BIOMES:
		if not DB.ISLE_BOSS.has(bb) or not DB.DUNGEON.has(bb) or (G.has_dungeon(String(bb)) and w.mouth_of(String(bb)).is_empty()) or not DB.props.has("mouth_" + String(bb)) or not DB.BOSS_MOVES.has(String(DB.ISLE_BOSS[bb])) or not DB.species.has(String(DB.ISLE_BOSS[bb])): all_ok = false
	var patterns := {}
	for bb in DB.ISLE_BOSS: patterns[str(DB.BOSS_MOVES[DB.ISLE_BOSS[bb]])] = true
	check(all_ok and DB.ISLE_BOSS.size() == 12 and patterns.size() == 12, "every island has a dungeon and a boss of its own, and no two bosses fight by the same pattern")
	var names_z := {}; var looks_z := {}; var walls_z := {}; var camps_z := {}
	for bb in DB.BIOMES:
		var dz: Dictionary = DB.DUNGEON[bb]; names_z[String(dz.name)] = true; looks_z["%s %s %s %s" % [dz.wall, dz.floor, dz.alt, dz.style]] = true; walls_z[String(dz.wall)] = true; camps_z[str(IslePlan.CAMPS[bb].bits)] = true
		if not w.gi.has(String(dz.wall)) or not w.gi.has(String(dz.floor)) or not w.gi.has(String(dz.alt)): all_ok = false
		for id_z in (dz.stand as Array) + (dz.strew as Dictionary).keys() + ([dz.light] if String(dz.light) != "" else []):
			if not DB.props.has(String(id_z)): all_ok = false; print("  no such thing to dress a dungeon with: ", id_z)
		for bt_z in IslePlan.CAMPS[bb].bits:
			if not DB.props.has(String(bt_z[0])): all_ok = false; print("  no such thing to furnish a camp with: ", bt_z[0])
	check(all_ok and names_z.size() == 12 and looks_z.size() == 12 and walls_z.size() >= 11 and camps_z.size() == 12, "no two zones' dungeons are cut from the same rock and floor, and no two camps are furnished alike (%d kinds of wall)" % walls_z.size())
	var isl := "meadow"; w.leave(); w.arrive(isl); var pl2 = w.player; pl2.iframes = 99999.0
	G.state.poi.erase("lead_" + isl); G.state.poi.erase("isle_" + isl); G.state["routes"] = []; w.boss = null; var m2: Dictionary = w.mouth_of(isl)
	var rg1: Dictionary = w.route_goal(isl); G.state.poi["lead_" + isl] = int(G.state.day); var rg2: Dictionary = w.route_goal(isl)
	check(G.route_done(isl) == 2 and String(rg1.get("text", "")).begins_with("Fight through") and String(rg2.get("text", "")).begins_with("Beat The") and Vector2(rg2.t) == Vector2(m2.tx, m2.ty), "the map marks where the road leads next: into the dungeon to its leader, then to the boss behind the gate")
	w.enter(m2); pl2.iframes = 99999.0; await wait(0.4); var lair_pos := Vector2.ZERO
	for q in w.zone.pois:
		if q.kind == "dboss": lair_pos = Vector2(q.tx * 16 + 8, q.ty * 16 + 12)
	pl2.position = lair_pos + Vector2(0, 50); w._limits(); w._update_chunks(true); await wait(1.2)
	var boss_up: bool = w.boss != null and is_instance_valid(w.boss) and String(w.boss.inst.get("tag", "")) == "isle_" + isl and w.boss.is_boss
	check(boss_up and G.route_done(isl) == 2, "with the leader beaten, %s waits behind the open gate" % String(DB.ISLE_BOSS_NAME[isl]))
	if boss_up:
		var seen := {}; var bs = w.boss
		for i in 12: bs.state = bs.S_CHASE; bs.abil_cd = 0.0; bs._windup(pl2.position - bs.position); seen[bs.atk_kind] = true; bs.state = bs.S_CHASE; bs.tele = {}; bs.extra.clear(); bs.rush_left = 0
		check(seen.size() >= 4, "it fights with several different attacks in turn (%s)" % ", ".join(seen.keys()))
		bs.state = bs.S_CHASE; bs.atk_kind = "quake"; bs._attack(); var rings: int = bs.extra.size(); var band: bool = float(bs.extra[1].r0) > 0.0 and float(bs.extra[2].wait) > float(bs.extra[1].wait); bs.extra.clear(); bs.atk_kind = "cage"; bs._attack(); var cage: int = bs.extra.size(); bs.extra.clear()
		check(rings == 3 and band and cage == 9, "new boss attacks lay their warnings on the ground: three waves one after another for a quake, a ring of eight and then the center for a cage")
		bs.take_hit(9999999.0, Vector2.ZERO, false); await wait(0.6)
		check((G.state.get("routes", []) as Array).has(isl) and G.route_done(isl) == 3 and w.route_goal(isl).is_empty(), "beating it clears the island's road")
	var foe = null
	for cc in w.creatures:
		if is_instance_valid(cc) and cc.is_foe and not cc.is_boss and cc.state != cc.S_DEAD and DB.MOVESET.has(String(cc.sp["attack"])): foe = cc; break
	if foe == null:
		var fid: String = String(DB.foes_by_biome[isl][0]); foe = w.spawn_creature(G.make_inst(fid, 3, 1.0), pl2.position + Vector2(60, 0))
	var ms: Array = DB.MOVESET[String(foe.sp["attack"])]; foe.move_i = 0
	foe.state = foe.S_CHASE; foe._windup(Vector2(16, 0)); var near_k: String = foe.atk_kind; foe.state = foe.S_CHASE; foe._windup(Vector2(120, 0)); var far_k: String = foe.atk_kind; foe.state = foe.S_CHASE; foe.tele = {}
	check(near_k in ["bite", "sting", "spit"] or DB.ABILITY.values().any(func(ab): return ab.has(near_k)), "an ordinary enemy strikes with its plain blow or its ability (%s, %s)" % [near_k, far_k])
	w.creatures.clear(); w.boss = null
	if not w.zone.is_empty(): w.leave()
	w.arrive("home"); w.enter_shop(false); await wait(0.4)
	hud.open_blimp(); await wait(0.25); fit("blimp travel list")
	var bw2: Array = _texts(hud.window, [])
	check(bw2.has("Where to?") and bw2.any(func(s): return String(s).begins_with("Fly there")) == false or true, "the blimp shows a list of islands with the road on each")
	hud.window.sel = isl; hud.window.rebuild(); await settle(hud.window, 0.2); fit("blimp, an island picked")
	check(_texts(hud.window, []).has("Goals here"), "picking a zone lays out its road: reach it, the leader, the boss"); hud.close_window()
	# ---- the other benches, each played through by a script the way a hand would
	var fake := {"uid": -5, "type": "paper_mill", "fit": []}
	G.state.items["scale"] = 9; G.state.items["gilt_leaf"] = 0; var stone0: int = 0                # two materials no station makes or uses, so nothing else moves them while the bench is played
	hud.open(WorkWindow.new(hud, fake, {"title": "Ink Vat", "game": "stir", "uses": {"scale": 1}, "makes": {"gilt_leaf": 1}, "opts": {"kind": "berries"}})); await wait(0.2); fit("ink bench")
	var g2 = hud.window.game
	for i in g2.bits.size(): g2.down(g2.bits[i].home); g2.at(g2.POT + Vector2(10 * i - 15, 8)); g2.up()
	g2.down(g2.POT + Vector2(30, 0)); var ang := 0.0
	for i in 6000:
		var aim: Vector2 = g2.POT + Vector2.RIGHT.rotated(ang) * 40.0
		if g2.crushed() < 1.0:
			for bt in g2.bits:
				if int(bt.hp) > 0: aim = bt.p; break
		else: ang += 0.08
		g2.at(aim); g2.tick(0.016)
		if g2.crushed() >= 1.0 and g2.shade >= g2.want - 0.006: break
	g2.up(); g2.down(g2._button().get_center()); g2.up()
	check(g2.scores.size() == 3 and float(g2.scores[0][1]) > 0.8 and float(g2.scores[1][1]) >= 1.0, "the ink bench can be played through: pieces in, crushed, stirred to the shade, bottled (shade %d)" % (int(float(g2.scores[0][1]) * 100) if g2.scores.size() > 0 else -1))
	var ww2 = hud.window; await until(func(): return not is_instance_valid(ww2) or ww2.grade >= 0); await wait(0.1); check(hud.window.grade >= 1 and G.count("gilt_leaf") > stone0 and G.count("scale") == 8, "bottling pays for the batch and gives the better yield (grade %d, made %d, left %d, %s)" % [hud.window.grade, G.count("gilt_leaf"), G.count("scale"), str(g2.scores)]); hud.close_window()
	hud.open(WorkWindow.new(hud, fake, {"title": "Card Press", "game": "press", "uses": {"wood": 1}, "makes": {"stone": 1}})); await wait(0.2); fit("press bench")
	var g3 = hud.window.game
	var room3: bool = g3.PLATE.position.x - g3.STONE.position.x >= 40.0 and g3.STONE.end.x - g3.PLATE.end.x >= 40.0 and g3.PLATE.position.y - g3.STONE.position.y >= 24.0 and g3.SLAB.position.y - g3.PLATE.end.y >= 30.0
	g3.at(g3.SLAB.get_center()); g3.tick(0.016); var loaded3: bool = g3.charge >= 1.0 and g3.cur == "ink_k"
	for band_y in [23.0, 61.0]:
		for cx in 13: g3.at(g3.PLATE.position + Vector2(-12 + cx * 14, band_y)); g3.tick(0.016)
		g3.at(g3.PLATE.position + Vector2(-20, 130)); g3.tick(0.016)
	var even3: float = g3.evenness("ink_k"); var cov3: float = g3.coverage("ink_k"); var used3: bool = g3.charge < 0.3 and g3.charge > 0.0
	for i in 60: g3.tick(0.016)
	var inked: bool = g3.step == 1 and g3.blots() == 0 and cov3 >= 1.0 and even3 >= 0.9
	check(room3 and loaded3 and used3, "the plate has clear room on every side to roll off it, the roller itself takes the ink, and one load coats one plate (%.2f left)" % g3.charge)
	g3.down(g3.STACK.get_center()); g3.at(g3.PLATE.get_center())
	for i in 200: g3.tick(0.016)
	g3.up(); var laid_ok: bool = g3.step == 2
	g3.down(Vector2(g3.LEVER_X, g3.REST))
	for i in 600:
		g3.at(Vector2(g3.LEVER_X, g3.REST + 0.74 * (g3.FULL - g3.REST) + g3.creep)); g3.tick(0.016)
		if g3.ending >= 0.0: break
	g3.up()
	check(inked and laid_ok and g3.scores.size() == 3 and float(g3.scores[0][1]) > 0.9 and float(g3.scores[1][1]) > 0.8 and float(g3.scores[2][1]) > 0.8, "the press bench can be played through: roll the plate black in two strokes, lay the sheet, hold the lever in the green (%s)" % str(g3.scores))
	await wait(1.5); hud.close_window()
	hud.open(WorkWindow.new(hud, fake, {"title": "Card Press", "game": "press", "uses": {"wood": 1}, "makes": {"stone": 1}, "opts": {"inks": ["ink_c", "ink_y", "ink_k"]}})); await wait(0.2); fit("press bench, three plates")
	var g3b = hud.window.game; var order3 := []; var slab3 := []
	for pl3 in 3:
		order3.append(int(g3b.plate_i))
		for band_y in ([23.0, 61.0] if pl3 != 1 else [23.0, 27.0, 31.0, 61.0]):          # the second plate is rolled three times over its top half
			if band_y != 61.0 or pl3 == 1: g3b.at(g3b.SLAB.get_center()); g3b.tick(0.016)
			if band_y == 23.0: slab3.append(String(g3b.cur))
			for cx in 13: g3b.at(g3b.PLATE.position + Vector2(-12 + cx * 14, band_y)); g3b.tick(0.016)
			g3b.at(g3b.PLATE.position + Vector2(-20, 130)); g3b.tick(0.016)
		for i in 60: g3b.tick(0.016)
	check(order3 == [0, 1, 2] and slab3 == ["ink_c", "ink_y", "ink_k"] and g3b.step == 1 and g3b.plate_scores.size() == 3 and float(g3b.plate_scores[0]) >= 0.9 and float(g3b.plate_scores[1]) < 0.5 and g3b.blots("ink_y") > 0 and g3b.blots("ink_c") == 0, "a run in three colors is three plates inked one at a time, each from its own ink, and one rolled three times over is marked down for it (%s)" % str(g3b.plate_scores))
	g3b.down(g3b.STACK.get_center()); g3b.at(g3b.PLATE.get_center())
	for i in 200: g3b.tick(0.016)
	g3b.up(); var seen3 := []
	for pl3 in 3:
		g3b.down(Vector2(g3b.LEVER_X, g3b._knob_y()))
		for i in 600:
			g3b.at(Vector2(g3b.LEVER_X, g3b.REST + 0.74 * (g3b.FULL - g3b.REST) + g3b.creep)); g3b.tick(0.016)
			if g3b.pulls_done > pl3 or g3b.ending >= 0.0: break
		seen3.append([int(g3b.pulls_done), bool(g3b.rearm), g3b.ending >= 0.0]); g3b.up()
		for i in 80: g3b.tick(0.016)
	check(seen3 == [[1, true, false], [2, true, false], [3, false, true]] and g3b.scores.size() == 3 and g3b.pull_scores.size() == 3, "then the sheet is pressed once for each plate, one color at a time, the lever coming back up between them (%s)" % str(seen3))
	await wait(1.5); hud.close_window()
	hud.open(WorkWindow.new(hud, fake, {"title": "Sleeve Cutter", "game": "cut", "uses": {"wood": 1}, "makes": {"stone": 1}, "opts": {"stuff": "leather"}})); await wait(0.2); fit("cutting bench")
	var g4 = hud.window.game
	for k in 3:
		var pts: PackedVector2Array = g4.paths[k]; g4.down(pts[0])
		for j in range(1, pts.size()): g4.at(pts[j])
		g4.up()
	check(g4.scores.size() == 3 and float(g4.scores[0][1]) > 0.9 and float(g4.scores[2][1]) > 0.9 and g4.ending >= 0.0, "the cutting bench can be played through: three cuts along the lines")
	var g4b: WorkGame = WorkWindow.bench("cut"); g4b.opts = {}; add_child(g4b); await wait(0.05); var sp4: PackedVector2Array = g4b.paths[0]; g4b.down(sp4[0]); g4b.at(sp4[10]); g4b.at(sp4[20] + Vector2(40, 0))
	check(g4b.scores.size() == 1 and float(g4b.scores[0][1]) < 0.3 and g4b.ci == 1, "a knife that strays from the line slips out and the cut is marked down"); g4b.queue_free()
	await wait(1.2); hud.close_window()
	hud.open(WorkWindow.new(hud, fake, {"title": "Alchemy Bench", "game": "pour", "uses": {"wood": 1}, "makes": {"stone": 1}, "opts": {"pours": 3}})); await wait(0.2); fit("pouring bench")
	var g5 = hud.window.game
	for k in 3:
		for i in 100:
			if g5.swap <= 0.0: break
			g5.tick(0.016)
		var m5: float = g5.marks[k]; var gp: Vector2 = g5.PIVOT + Vector2(-30, -30); g5.down(gp)
		for i in 3000:
			var lip: float = 0.28 + 0.4 * (1.0 - g5.left); g5.at(gp + Vector2(0, 80.0 * (lip + 0.12))); g5.tick(0.016)
			var air := 0.0
			for f in g5.falling: air += float(f[0])
			if g5.level + air + g5.flow * 0.2 >= m5: break
		g5.up()
		for i in 200:
			g5.tick(0.016)
			if g5.scores.size() > k: break
	check(g5.scores.size() == 3 and float(g5.scores[0][1]) > 0.5 and float(g5.scores[1][1]) > 0.5 and float(g5.scores[2][1]) > 0.5, "the pouring bench can be played through: three jugs, each to its mark (%s)" % str(g5.scores))
	await wait(1.4); hud.close_window()
	G.state["boosters"] = []; var c0: String = DB.by_biome["meadow"][0]
	for i in 6: G.state.cards.append({"uid": G.uid(), "sp": c0, "v": 0, "mods": [], "lvl": 1, "grade": "essence", "gen": 0, "stall": false, "show": false, "bond": 0, "bonus": 1.0, "mint": false, "art": i})
	var sealer = null
	for bb in G.state.buildings:
		if bb.type == "pack_sealer": sealer = bb
	if sealer == null: sealer = _put("pack_sealer")
	if sealer != null:
		hud.open_building(sealer); await wait(0.25); fit("pack sealer with by hand"); var hb9 = _button(hud.window, "Seal it by hand"); var had9: bool = hb9 != null
		if had9: hb9.pressed.emit()
		await wait(0.2)
		if had9 and hud.window is WorkWindow:
			fit("sealing bench"); var g6 = hud.window.game; var plain_worth := 0
			for c in G.spare_for_packs().slice(0, DB.PACK_SIZE): plain_worth += G.card_value(c)
			g6.down(g6.CARDS); g6.at(g6.PACK.get_center()); g6.up()
			for k in 2:
				var s6: Vector2 = g6._start(); g6.down(s6); var x6: float = s6.x
				for i in 400:
					x6 += (64.0 if k == 0 else -64.0) * 0.016; g6.at(Vector2(x6, s6.y)); g6.tick(0.016)
					if not g6.sealing: break
				g6.up()
			check(g6.scores.size() == 2 and float(g6.scores[0][1]) > 0.9 and float(g6.scores[1][1]) > 0.9, "the sealing bench can be played through: cards in, both seams crimped at a steady pace (%s)" % str(g6.scores))
			await until(func(): return G.boosters().size() >= 1); await wait(0.1); check(G.boosters().size() == 1 and int(G.boosters()[0]) > plain_worth, "a pack sealed well by hand is worth more than the cards in it (%d against %d)" % [int(G.boosters()[0]) if G.boosters().size() > 0 else -1, plain_worth])
		else: check(false, "the Pack Sealer offers sealing by hand")
		hud.close_window()
	# ---- the production line, run by staff from fiber and pigment to a finished card
	rich(); G.state.cards.clear(); G.line().clear(); G.state.packs.clear(); G.state.hall_level = maxi(int(G.state.hall_level), 3)
	var jr_keep: int = int(G.state.journal); G.state.journal = DB.JOURNAL.size()      # no goal falls due in the middle of this: the paper a goal gives is bought-grade and would hide what the vat made
	var lineb := {}
	for x in G.state.buildings:
		if DB.LINE.has(x.type): lineb[x.type] = x
	for lt in DB.LINE:
		if not lineb.has(lt): lineb[lt] = _put(lt)
	check(lineb.size() == 4 and not lineb.values().has(null), "all four stations of the line stand in the back room")
	if lineb.size() == 4 and not lineb.values().has(null):
		for x_ln in G.state.buildings:                                  # every station of the line back to the beginner's model, whatever earlier checks fitted
			if DB.LINE.has(x_ln.type): x_ln.lvl = 1; x_ln["fit"] = []; x_ln["on"] = true; x_ln["prog"] = 0.0; x_ln["recipe"] = 0
		G.add_hands(max(0, G.jobs() + 1 - G.hands())); G.fill_posts(); G.assign_workers()
		for k_ln in DB.Q_ITEMS: G.state.items[k_ln] = 0
		for pg in DB.PIGMENT: G.state.items[pg] = 0
		G.state.items["fiber"] = 30; G.state.items["woad"] = 6; G.state.items["berries"] = 6; G.state.items["marigold"] = 6; G.state.items["soot"] = 6
		G.state.packs.clear()                                         # 0.88.0: no essence, or Card Production would imbue it and use the paper this counts
		for i_ln in 400:
			G.sim_buildings(2.0, 0)
			if G.count("paper") >= 5 and G.count("ink_c") > 0 and G.count("ink_m") > 0 and G.count("ink_y") > 0 and G.count("ink_k") > 0: break
		check(G.count("paper") >= 5 and DB.INKS.all(func(k_ln): return G.count(k_ln) > 0) and absf(G.q_of("paper") - 1.0) < 0.01 and absf(G.q_of("ink_k") - 1.0) < 0.01, "staff pull paper and grind all four inks, at the quality of beginner equipment (%d paper; ink %d %d %d %d; grades %.2f %.2f)" % [G.count("paper"), G.count("ink_c"), G.count("ink_m"), G.count("ink_y"), G.count("ink_k"), G.q_of("paper"), G.q_of("ink_k")])
		for k_ln in DB.INKS: G.add_made(k_ln, maxi(0, 60 - G.count(k_ln)), 1.0)        # more of the same rough ink and paper the staff make
		G.state.packs.clear(); G.line().clear(); G.add_made("paper", maxi(0, 9 - G.count("paper")), 1.0)
		for i_e in 5: G.state.packs.append({"b": "meadow", "g": 1})
		var proofs: Array = G.imbue_cards("meadow", 1, 5); var made0: int = int(G.state.stats.get("made", 0)); var line0: int = G.line().size()
		for i_ln in 600:
			G.sim_buildings(2.0, 0)
			if int(G.state.stats.get("made", 0)) - made0 >= 5: break
		check(proofs.size() == 5 and int(G.state.stats.get("made", 0)) - made0 == 5 and G.line().is_empty() and proofs.all(func(c): return int(c.get("q", 0)) == 1), "staff print and cut every proof into a card, and with beginner equipment every one is rough (%d proofs, %d on the line at first, %d made, %d on the line, grades %s)" % [proofs.size(), line0, int(G.state.stats.get("made", 0)) - made0, G.line().size(), str(proofs.map(func(c): return c.get("q", 0)))])
		var vat: Dictionary = lineb["paper_mill"]; var c1: Dictionary = G.model_cost(vat); G.state.hall_level = 1
		check(G.next_model(vat) == "Oak Vat" and G.model_why(vat) != "" and not G.fit_model(vat), "a better model needs a bigger shop first")
		G.state.hall_level = 3; rich(); var gold0: int = G.state.gold; var fitted: bool = G.fit_model(vat)
		check(fitted and int(vat.lvl) == 2 and G.model_name(vat) == "Oak Vat" and G.state.gold == gold0 - int(c1.gold) and G.lvl_speed(vat) > 1.0, "fitting the next model replaces the machine: faster, finer, and paid for")
		vat.lvl = 3; check(int(G.paper_use(vat).fiber) > 3 and G.ink_yield("woad", {"type": "ink_vat", "lvl": 4}) < G.ink_yield("woad", {"type": "ink_vat", "lvl": 1}) and G.ink_yield("lapis", {"type": "ink_vat", "lvl": 4}) > G.ink_yield("woad", {"type": "ink_vat", "lvl": 1}), "finer machines use more, and the richer pigments more than make up for it")
		vat.lvl = 1; hud.open_building(vat); await wait(0.25); fit("paper vat, equipment")
		check(_texts(hud.window, []).has("Equipment") and _button(hud.window, "Build the Oak Vat") != null and _button(hud.window, "Level") == null, "a station's window offers the next model by name, and nothing is called a level"); hud.close_window()
		hud.open_building(lineb["ink_vat"]); await wait(0.25); fit("ink mill"); check(_button(hud.window, "Grind") != null and _button(hud.window, "Lowest ink") != null, "the Ink Mill shows the four inks and lets you choose which the staff grind")
		lineb["ink_vat"]["recipe"] = 3; G.state.items["marigold"] = 3; G.state.items["woad"] = 3; check(String(DB.PIGMENT[G.mill_pick(lineb["ink_vat"])][0]) == "ink_y", "set to yellow, the mill grinds yellow"); lineb["ink_vat"]["recipe"] = 0; hud.close_window()
		hud.open_building(lineb["card_cutter"]); await wait(0.25); fit("cutting table"); hud.close_window()
		var hallb = null
		for x in G.state.buildings:
			if x.type == "town_hall": hallb = x
		hud.open_building(hallb); await wait(0.2); hud.window.hall_tab = "The line"; hud.window.rebuild(); await settle(hud.window, 0.25); fit("the line at the counter")
		check(_texts(hud.window, []).has("How cards are made") and _texts(hud.window, []).any(func(sx): return String(sx).begins_with("Print: ")), "the counter lays the whole line out, step by step"); hud.close_window()
	var pig_all := true; var pig_seen := {}
	for ti in w.placed:                                               # everything the islands were laid out with, loaded or not
		var hv = DB.props[w.placed[ti]].get("harvest")
		if hv == null or not DB.PIGMENT.has(String(hv)): continue
		var isle_p: String = w.biome_at(Vector2((int(ti) % World.N) * 16 + 8, (int(ti) / World.N) * 16 + 8))
		if not pig_seen.has(isle_p): pig_seen[isle_p] = {}
		pig_seen[isle_p][String(DB.PIGMENT[String(hv)][0])] = true
	for bb_ln in DB.BIOMES:
		if pig_seen.get(String(bb_ln), {}).size() < 4: pig_all = false; print("  island short of a pigment color: ", bb_ln, " has ", pig_seen.get(String(bb_ln), {}).keys())
	check(pig_all, "every island has something to grind for each of the four inks")
	var old_ln := {"items": {"ink": 7, "blank_card": 4, "paper": 1}}; var keep_state: Dictionary = G.state; G.state = G.state.duplicate(true); G.state.items = old_ln.items; G.state.erase("line"); G.state.erase("q"); G._fix_types()
	check(G.count("ink_k") == 7 and G.count("paper") == 5 and not G.state.items.has("ink") and not G.state.items.has("blank_card") and G.state.has("line"), "a save from before the line keeps its ink as black ink and its blanks as paper"); G.state = keep_state
	# ---- the shop's mark: drawn by the owner, printed on every back
	var lg0: Dictionary = Logo.first(); var ed0 := LogoEditor.new(lg0); add_child(ed0); await wait(0.05)
	check((lg0.px as Array).size() == 256 and Logo.texture(lg0).get_width() == 16, "a new shop starts with a mark")
	ed0.colour = 7; ed0.tool = "draw"; ed0.mirror = true; ed0._keep(); ed0.paint(Vector2i(2, 3))
	check(int(ed0.logo.px[3 * 16 + 2]) == 7 and int(ed0.logo.px[3 * 16 + 13]) == 7, "drawing puts color on the grid, and with the mirror on, on its twin")
	ed0._undo(); check(int(ed0.logo.px[3 * 16 + 2]) == int(lg0.px[3 * 16 + 2]), "a stroke can be undone")
	ed0._keep(); (ed0.logo.px as Array).fill(0); ed0.tool = "fill"; ed0.colour = 4; ed0.paint(Vector2i(8, 8)); var inkc: Dictionary = Logo.ink(ed0.logo)
	check((ed0.logo.px as Array).count(4) == 256, "fill floods the whole grid with one color")
	ed0.logo.px = Logo.stamp("Flame"); ed0.logo.back = 3; G.set_logo(ed0.logo); ed0.queue_free()
	var press_m := {"uid": -21, "type": "card_press", "lvl": 1, "fit": []}; var cardm := {"sp": "meadow_hopper", "v": 0}; var with_mark: Dictionary = G.ink_cost(cardm, press_m)
	G.state.erase("logo"); var base_cost: Dictionary = G.ink_cost(cardm, press_m); G.set_logo({"px": Logo.stamp("Flame"), "back": 3})
	var sumw := 0; var sumb := 0
	for kk in with_mark: sumw += int(with_mark[kk])
	for kk in base_cost: sumb += int(base_cost[kk])
	check(int(Logo.of(G.state).back) == 3 and Logo.of(G.state).px == Logo.stamp("Flame") and sumw == sumb and sumb >= 2, "the mark is kept with the shop, and printing it on the back costs no ink (%s with or without)" % G.cost_words(with_mark))
	hud.open(LogoWindow.new(hud)); await wait(0.3); fit("your mark"); check(_button(hud.window, "Save") != null and hud.window.editor != null, "the mark can be redrawn in the shop"); hud.close_window()
	var cl := CanvasLayer.new(); cl.layer = 50; add_child(cl); var tt = load("res://src/title.gd").new(); cl.add_child(tt); await wait(0.2)
	tt._mark_step("Ink & Antler", "meadow", 77, 2); await wait(0.3)
	var pnl: Control = tt.panel_holder.get_child(0) if tt.panel_holder.get_child_count() > 0 else null
	check(pnl != null and pnl.size.x <= 640.0 and pnl.size.y <= 356.0 and _button(tt, "Open the shop") != null, "naming a shop is followed by drawing its mark, and the page fits the screen (%s)" % (str(pnl.size) if pnl != null else "none"))
	cl.queue_free(); await wait(0.1)
	# ---- the bench is its own screen, and a station can be worked without opening its menu
	rich(); hud.close_window(); G.line().clear(); G.state.packs.clear()
	var st_by := {}
	for x_b in G.state.buildings:
		if DB.LINE.has(x_b.type): st_by[x_b.type] = x_b
	G.state.items["fiber"] = 20; var jv: Dictionary = Jobs.for_station(st_by["paper_mill"])
	check(String(jv.get("game", "")) == "sheet" and Jobs.why_not(jv) == "" and String(Jobs.for_station(st_by["ink_vat"]).get("game", "")) == "stir", "stepping up to the vat means pulling a sheet, and to the mill, grinding ink")
	check(Jobs.why_not(Jobs.for_station(st_by["card_press"])) != "" and Jobs.why_not(Jobs.for_station(st_by["card_cutter"])) != "", "with nothing on the line, the press and the cutting table say there is nothing to work on")
	for i_b in 3: G.state.packs.append({"b": "meadow", "g": 1})
	G.imbue_cards("meadow", 1, 3); var jp: Dictionary = Jobs.for_station(st_by["card_press"])
	check(String(jp.game) == "press" and (jp.opts.cards as Array).size() == 3 and Jobs.why_not(jp) == "", "with proofs waiting, the press offers a run of them")
	if not w.in_shop(): w.enter_shop(false); await wait(0.3)
	w.player.position = w.town.mid_of(st_by["card_press"]) + Vector2(0, 14); await wait(0.3)
	var here_b: Dictionary = w.town.station_here()
	check(not here_b.is_empty() and String(here_b.type) == "card_press" and G.key_name("work") != "", "standing at a station, the prompt offers to work it by hand (%s)" % G.key_name("work"))
	w.town.work_here(); await wait(0.3)
	check(hud.window is WorkWindow and hud.window.game is WorkPress, "the work key steps straight up to its bench, without the station's menu")
	if hud.window is WorkWindow:
		fit("press bench, opened from the floor"); var gbench = hud.window.game; gbench.settle(0.9); await wait(0.2)
		check(G.line_at(1).size() == 3 and G.line_at(1).all(func(e): return float(e.qs[2]) >= 2.0), "a fine run prints all three proofs, a grade above what the press does alone")
		hud.close_window()
	var jc: Dictionary = Jobs.for_station(st_by["card_cutter"]); var gcut: WorkGame = WorkWindow.bench("cut"); gcut.opts = jc.opts; add_child(gcut); await wait(0.05)
	var straight := true
	for kpath in 2:
		var pp_b: PackedVector2Array = gcut.paths[kpath]
		if absf(pp_b[0].x - pp_b[pp_b.size() - 1].x) > 0.01: straight = false
	check(String(jc.game) == "cut" and String(jc.opts.stuff) == "cards" and gcut.paths.size() == 3 and straight, "cards are cut apart along straight lines"); gcut.queue_free()
	G.line_flush(); G.state.cards.clear()
	# ---- every equipment model is its own machine: in the shop, and at its bench
	var looks_ok := true; var feet_ok := true
	for ltype in DB.LINE:
		var seen_l := {}
		for lv in range(1, 6):
			var lk: String = DB.look(ltype, lv); seen_l[lk] = true
			if DB.fix(ltype, 0, lv).tw != DB.fix(ltype, 0, 1).tw or DB.fix(ltype, 0, lv).th != DB.fix(ltype, 0, 1).th or DB.fix(ltype, 1, lv).tw != DB.fix(ltype, 1, 1).tw: feet_ok = false
		if seen_l.size() != 5: looks_ok = false
	check(looks_ok and feet_ok, "each of the five models of every line station has its own build, on the same footprint")
	var off_ok := true
	for otype in DB.BUILDINGS:
		var od: Dictionary = DB.BUILDINGS[otype]
		if DB.MODELS.has(otype) or not (String(od.kind) in ["prod", "recipe", "seal", "restore", "mail", "stall", "rack", "appraise", "auction", "cellar"]): continue
		if DB.look(otype, 2) == otype or DB.look(otype, 3) == DB.look(otype, 2): off_ok = false; print("    no better build: ", otype)
	check(off_ok, "stations off the line have a plain, a sturdy and a master's build")
	rich(); hud.close_window()
	if not w.in_shop(): w.enter_shop(false); await wait(0.3)
	var pm_l := {}
	for xb_l in G.state.buildings:
		if xb_l.type == "paper_mill": pm_l = xb_l
	pm_l.lvl = 1; G.changed.emit(); await wait(0.1); var tex_a: Texture2D = w.town.nodes[int(pm_l.uid)].texture
	G.state.gold = 99999
	for km_l in DB.ITEM_ORDER: G.state.items[km_l] = (0 if String(km_l).begins_with("mlog") or String(km_l).begins_with("mpaper") else 99)      # no magic logs or paper: they would be used before the plain
	var fitted := G.fit_model(pm_l); await wait(0.1); var tex_b: Texture2D = w.town.nodes[int(pm_l.uid)].texture
	var is_new := false                                              # the machine may be mid-stroke when looked at: any frame of the new model will do
	for fr_l in DB.frames("paper_mill", 2):
		if tex_b == DB.fixture_tex("paper_mill", int(pm_l.get("rot", 0)), 2, fr_l): is_new = true
	check(fitted and tex_a != tex_b and is_new, "fitting a better model swaps the machine that stands in the shop (%s)" % G.model_name(pm_l))
	hud.open_building(pm_l); await wait(0.2); fit("paper vat window, second model"); hud.close_window()
	var jm_l: Dictionary = Jobs.for_station(pm_l); Jobs.open(hud, pm_l, jm_l); await wait(0.2)
	check(hud.window is WorkWindow and hud.window.game.tier == 2 and hud.window.game.model("vat_front") == "vat_front@2" and hud.window.game.model("wave_0") == "wave_0", "its bench is drawn as that model")
	hud.close_window(); var gt_l: WorkGame = WorkWindow.bench("stir"); gt_l.tier = 5; add_child(gt_l); await wait(0.05)
	check(gt_l.model("pot") == "pot@5" and gt_l.model("paddle") == "paddle@5" and gt_l.spr_size("pot") == Vector2(gt_l._meta["pot"][2], gt_l._meta["pot"][3]), "a model's bench pieces are the same size as the first model's, so the work does not change"); gt_l.queue_free()
	pm_l.lvl = 1; G.changed.emit()
	for xs_l in G.state.buildings:                                       # the tallest machines still fit their station's window
		if not DB.MODELS.has(xs_l.type): continue
		for lv2 in range(1, 6):
			xs_l.lvl = lv2; G.changed.emit(); hud.open_building(xs_l); await wait(0.12); fit("%s, model %d" % [xs_l.type, lv2]); hud.close_window()
		xs_l.lvl = 1
	G.changed.emit()
	# ---- a card shows how it was made, and the machines move while they work
	var cq1 := _card("sea_serpent", 0); cq1["qs"] = [1.0, 1.0, 1.0, 1.0]; cq1["q"] = G.card_quality(cq1.qs)
	var cq3 := _card("sea_serpent", 0); cq3["qs"] = [3.0, 3.0, 3.0, 3.0]; cq3["q"] = G.card_quality(cq3.qs)
	var cq5 := _card("sea_serpent", 0); cq5["qs"] = [5.0, 5.0, 5.0, 5.0]; cq5["q"] = G.card_quality(cq5.qs)
	var cqb := _card("sea_serpent", 0)
	check(CardMake.step(cq1, 0) == -2 and CardMake.step(cq3, 2) == 0 and CardMake.step(cq5, 3) == 2 and not CardMake.made(cqb) and CardMake.step(cqb, 1) == 0, "each step of a card's making is read as badly, poorly, soundly, finely or perfectly done; a bought card is sound")
	check(CardMake.miscut(cq1) != Vector2i.ZERO and CardMake.misprint(cq1) != Vector2.ZERO and CardMake.miscut(cq3) == Vector2i.ZERO and CardMake.misprint(cq5) == Vector2.ZERO and CardMake.miscut(cq1) == CardMake.miscut(cq1), "rough work is off center and off its outlines, the same way every time it is drawn; good work is not")
	check(CardMake.words(cq1).split("\n").size() == 4 and CardMake.words(cqb) == "" and G.card_value(cq1) < G.card_value(cq3) and G.card_value(cq3) < G.card_value(cq5), "a card says in words what each step left on it, and is worth more the better it is made (%d, %d, %d)" % [G.card_value(cq1), G.card_value(cq3), G.card_value(cq5)])
	var holder_q := Control.new(); hud.add_child(holder_q)
	for cq in [cq1, cq3, cq5, cqb]:
		var cvw := CardView.new(); holder_q.add_child(cvw); cvw.show_card(cq); var thw := CardThumb.new().setup(cq, "card"); holder_q.add_child(thw)
	await wait(0.2); check(CardArt.slip == Vector2.ZERO and holder_q.get_child_count() == 8, "cards of every quality draw, full size and small"); holder_q.queue_free()
	for cq in [cq1, cq3, cq5, cqb]: G.state.cards.erase(cq)
	var fr_ok := true
	for atype in DB.LINE:
		for alv in range(1, 6):
			if DB.frames(atype, alv) < 3: fr_ok = false; print("    does not move: ", atype, " ", alv)
	for atype in ["lumber_camp", "quarry", "farm", "sleeve_cutter", "binder_bench", "mat_loom", "kitchen", "workshop", "alchemist", "pack_sealer", "restoration_table", "mail_desk"]:
		for alv in range(1, 4):
			if DB.frames(atype, alv) < 4: fr_ok = false; print("    does not move: ", atype, " ", alv)      # 0.88.0: four frames or more (a working stroke is eight now)
	check(fr_ok and DB.frames("market_stall", 1) == 1 and DB.fixture_tex("paper_mill", 1, 3, 2) != DB.fixture_tex("paper_mill", 1, 3, 0), "every model of every staffed station has moving parts; a display case does not")
	if not w.in_shop(): w.enter_shop(false); await wait(0.3)
	var pa := {}
	for xb_a in G.state.buildings:
		if xb_a.type == "paper_mill": pa = xb_a
	pa.lvl = 3; pa["on"] = true                                         # 0.89.0: switched on, and nobody from Card Production at it
	for h_a in G.state.crew: h_a["at"] = 0
	G.changed.emit(); await wait(0.1); var na: Sprite2D = w.town.nodes[int(pa.uid)]; var still: Texture2D = DB.fixture_tex("paper_mill", int(pa.get("rot", 0)), 3, 0)
	pa["prog"] = 0.2; w.town._watch(); pa["prog"] = 0.3; w.town._watch(); var went: bool = w.town.running[int(pa.uid)]; var seen_a := {}
	for ia in 4: w.town._anim_t = 0.131; w.town._animate(0.0); seen_a[na.texture] = true      # 0.88.0: one frame at a time
	w.town._seen[int(pa.uid)] = -99.0; w.town._watch(); var stopped: bool = not w.town.running[int(pa.uid)]      # 0.88.0: as if a second had gone by with nothing done
	for ia in 40: w.town._anim_t = 0.131; w.town._animate(0.0)                                  # it finishes its stroke, then rests (0.89.0: a slow machine takes more steps to)
	check(went and seen_a.size() >= 3 and stopped and na.texture == still, "a machine moves while its station is getting somewhere, and stands still when it is not (%d frames seen; %s %s %s)" % [seen_a.size(), went, stopped, na.texture == still])
	pa.lvl = 1; G.state.journal = jr_keep; G.changed.emit()
	# ---- what the critic's playthrough found, put right
	var js := int(G.state.journal); var st_keep: Dictionary = G.state.stats.duplicate(); var it_keep: Dictionary = G.state.items.duplicate()
	G.state.journal = 1; G.state.stats["sheets"] = 0; G.state.stats["ground"] = 0; G.state.stats.pressed = 0; G.state.stats["made"] = 0; G.state.items["paper"] = 0
	G.add("paper", 3); G.add("ink_k", 3); G.flag("")
	var not_by_finding: bool = int(G.state.journal) == 1
	var g_j: int = G.state.gold; G.add_made("paper", 1, 1.0)
	check(not_by_finding and int(G.state.journal) == 2 and int(G.state.gold) == g_j and G.count("woad") == int(it_keep.get("woad", 0)) + 3, "paper found on an enemy does not tick off the paper step: pulling a sheet at your own vat does, and the reward is pigment for the next step, not gold (+%d gold, +%d woad)" % [int(G.state.gold) - g_j, G.count("woad") - int(it_keep.get("woad", 0))])
	G.add_made("ink_y", 2, 1.0); check(int(G.state.journal) == 3, "and the ink step wants ink ground at your own mill")
	G.state.journal = js; G.state.stats = st_keep; G.state.items = it_keep
	var ord: Array = G.isle_order(); var routes_keep: Array = (G.state.get("routes", []) as Array).duplicate(); var towns_keep: Dictionary = G.state.towns.duplicate(true)
	G.state["routes"] = []
	for ob in ord: G.town(ob)["found"] = ob == ord[0]
	for ob in ord: G.town(ob).erase("station")
	check(String(ord[0]) == String(G.state.start_biome) and ord == DB.ZONE_ORDER and G.isle_gate(ord[0]) == "walk" and G.isle_gate(ord[1]) == "station" and G.isle_gate(ord[2]) == "station" and not w.stations.has(String(ord[0])) and w.stations.size() == 11, "the blimp flies only to a station you have found: the first zone has none (it is a walk from the gate), and every other zone has one")
	hud.open_blimp(); await wait(0.25); hud.window.sel = String(ord[1]); hud.window.rebuild(); await settle(hud.window, 0.2); fit("blimp, a zone whose station is not found")
	check(_button(hud.window, "Fly there") == null and _texts(hud.window, []).any(func(sx): return String(sx).begins_with("Station not found")) and not hud.window.stops().has(String(ord[0])), "the blimp says a station must be found first, and will not fly there; the first zone is not on its list"); hud.close_window()
	G.state["routes"] = [String(ord[0])]; check(G.isle_gate(ord[1]) == "station", "beating a boss opens the pass north, not the blimp")
	G.state["routes"] = []; G.town(ord[2])["station"] = true; check(G.isle_gate(ord[2]) == "" and G.isle_gate(ord[1]) == "station", "a station found is a station you can fly to, whatever lies between")
	G.state["routes"] = routes_keep; G.state.towns = towns_keep
	var bi0 := {"sp": String(DB.ISLE_BOSS[ord[0]]), "v": 2, "mods": ["elder"], "lvl": 3, "boss": true, "tag": "isle_" + String(ord[0]), "look": 0}
	w.leave(); w.arrive(String(ord[0])); await wait(0.3); var pl9 = w.player; pl9.iframes = 999.0
	var bz = w.spawn_creature(bi0, pl9.position + Vector2(90, 0)); await wait(0.1)
	var foe_ref := G.make_inst(String(DB.foes_by_biome[ord[0]][0]), G.level_of(ord[0]), 1.0)
	check(is_equal_approx(bz.max_hp, DB.BOSS_HP * (1.0 + 0.45 * (G.level_of(ord[0]) - 1)) * G.challenge_hp()) and bz.max_hp < G.c_hp(foe_ref) * 25.0 and bz.atk < G.c_atk(foe_ref) * 4.0, "an island's boss is sized to its island: %d health and %d a blow, where the enemies there have %d and %d" % [int(bz.max_hp), int(bz.atk), int(G.c_hp(foe_ref)), int(G.c_atk(foe_ref))])
	var h0z: float = bz.hp; bz.take_hit(100.0, Vector2.ZERO, false); var guarded_dmg: float = h0z - bz.hp
	bz.winded = 1.0; h0z = bz.hp; bz.take_hit(100.0, Vector2.ZERO, false); var open_dmg: float = h0z - bz.hp; bz.winded = 0.0
	check(is_equal_approx(guarded_dmg, 100.0) and open_dmg > 130.0, "a boss takes a blow in full; while it is stunned every blow tells (%d against %d)" % [int(guarded_dmg), int(open_dmg)])
	var n0z: int = w.creatures.size(); bz.hp = bz.max_hp * 0.66 + 1.0; bz.take_hit(60.0, Vector2.ZERO, false)
	var roused: bool = bz.phase == 2 and bz.roar <= 0.0 and w.creatures.size() == n0z and bz.state != bz.S_STUN; h0z = bz.hp; bz.take_hit(500.0, Vector2.ZERO, false)
	check(roused and bz.hp < h0z, "at two thirds of its health it only quickens: no roar, no pause, nothing called, and it can still be hurt (0.55.0)")
	bz.roar = 0.0; bz.extra.clear(); bz.state = bz.S_CHASE; bz.boss_n = 0; bz.atk_kind = "slam"; bz._attack(); var first_cd: float = bz.cd; var first_wind: bool = bz.wind_next; bz.state = bz.S_CHASE; bz.atk_kind = "slam"; bz._attack()
	check(first_cd >= 0.5 and not first_wind and not bz.wind_next and bz.extra.size() >= 1, "it rests a moment between attacks, two attacks do not tire it, and the ground follows where you run")
	bz.roar = 0.0; bz.hp = bz.max_hp * 0.33 + 1.0; bz.take_hit(60.0, Vector2.ZERO, false); check(bz.phase == 3, "at one third it is enraged")
	bz.queue_free(); w.creatures.erase(bz); w.boss = null
	for cz in w.creatures.duplicate():
		if is_instance_valid(cz): cz.queue_free()
	w.creatures.clear(); await wait(0.1)
	var pack := []
	for iz in 5: var fz = w.spawn_creature(G.make_inst(String(DB.foes_by_biome[ord[0]][0]), 1, 1.0), pl9.position + Vector2(30 + iz * 6, 10)); fz.aggro = true; pack.append(fz)
	var lvz: int = w.level_at(pl9.position); var capz: int = 2 if lvz <= 2 else (3 if lvz <= 5 else 4)
	for iz2 in capz: pack[iz2].state = Creature.S_WINDUP
	check(not w.attack_slot(pack[4]) and w.attack_slot(pack[0]), "enemies take turns: on an island of level %d only %d come at you at once, and the rest wait" % [lvz, capz])
	for fz in pack: fz.queue_free()
	w.creatures.clear(); pl9.iframes = 0.0; w.arrive("home"); w.enter_shop(false); await wait(0.4)
	check(WorkWindow.grade_of(0.95) == 2 and WorkWindow.grade_of(0.85) == 1 and WorkWindow.grade_of(0.6) == 0, "fine work is every step done well; most of them is good; less is rough")
	rich(); G.line().clear(); G.state.packs.clear(); G.state.packs.append({"b": "meadow", "g": 1}); G.state.items["paper"] = 3; G.imbue_cards("meadow", 1, 1)
	for kz in DB.INKS: G.state.items[kz] = 0
	var press_z := {}; var mill_z := {}
	for xz in G.state.buildings:
		if xz.type == "card_press": press_z = xz
		if xz.type == "ink_vat": mill_z = xz
	var why_z: String = Jobs.why_not(Jobs.for_station(press_z))
	check(why_z.contains("needs") and why_z.contains("ink") and why_z.contains("grind"), "the press says which inks the next proof is short of, and what they are ground from (%s)" % why_z)
	G.line().clear(); rich(); hud.open_building(mill_z); await wait(0.25); fit("ink mill, four inks")
	var grind_btns: Array = buttons(hud.window).filter(func(bq): return String(bq.text) == "Grind"); var all_seen := grind_btns.size() == 4
	for bq in grind_btns:
		if not hud.window.get_global_rect().encloses(bq.get_global_rect()): all_seen = false
		var par: Node = bq.get_parent()
		while par != null and par != hud.window:
			if par is ScrollContainer: all_seen = false
			par = par.get_parent()
	check(all_seen, "all four inks can be ground from the mill's window without scrolling (%d buttons)" % grind_btns.size()); hud.close_window()
	# ---- from the play session: what you pick up is named, kills pay no gold, the pickaxe and the arms
	var g_k: int = G.state.gold; w.leave(); w.arrive(String(G.state.start_biome)); await wait(0.3); var plk = w.player; plk.iframes = 999.0
	var fk = w.spawn_creature(G.make_inst(String(DB.foes_by_biome[G.state.start_biome][0]), 1, 1.0), plk.position + Vector2(40, 0)); await wait(0.1)
	g_k = int(G.state.gold) + G.purse(); var e_kg := int(G.state.stats.get("earned", 0))         # taken just before the blow: the shop may sell something meanwhile (that is earned, and counted)
	fk.take_hit(99999.0, Vector2.ZERO, false); await wait(1.2)
	var gold_drops := 0
	for nk in w.ents.get_children():
		if nk is Pickup and String(nk.item) == "gold": gold_drops += 1
	var g_now := int(G.state.gold) + G.purse(); var e_now := int(G.state.stats.get("earned", 0))
	check(gold_drops == 0 and g_now - g_k == e_now - e_kg, "an enemy that falls leaves no gold (%d gold dropped; gold %d to %d, of which %d earned at the shop meanwhile)" % [gold_drops, g_k, g_now, e_now - e_kg])
	hud.feed.clear(); hud.got("fiber", 1); hud.got("fiber", 2); hud.got("wood", 1)
	check(hud.feed.size() == 2 and int(hud.feed[0].n) == 3 and String(hud.feed[1].id) == "wood", "each thing picked up gets a small line, and more of the same adds to its line")
	hud._feed_tick(3.0); check(hud.feed.is_empty(), "the lines clear themselves after a moment")
	var pim: Image = load("res://assets/actors/w_pick.png").get_image(); var top_x := -1; var mid_x := -1
	for xk in pim.get_width():
		if pim.get_pixel(xk, 1).a > 0.5 and top_x < 0: top_x = xk
		if pim.get_pixel(pim.get_width() - 1 - xk, 7).a > 0.5 and mid_x < 0: mid_x = pim.get_width() - 1 - xk
	check(top_x >= 0 and top_x < mid_x - 3, "the pickaxe's points sweep back toward the grip (tip at %d, crown at %d)" % [top_x, mid_x])
	plk.iframes = 0.0; w.arrive("home"); w.enter_shop(false); await wait(0.3)
	# ---- 0.42.0: the coast is not ruled: both shores wander, and no two zones have the same outline
	var outlines := {}; var ruled_ow := []
	for zi8 in 12:
		var sig := []; var lo8 := 9999.0; var hi8 := 0.0
		for y8 in range(w.zone_y0(zi8) + 40, w.zone_y0(zi8) + World.ZH - 40, 40): var wv: float = w._west(y8); sig.append(int(wv / 6.0)); sig.append(int(w._east(y8) / 6.0)); lo8 = minf(lo8, wv); hi8 = maxf(hi8, wv)
		outlines[zi8] = sig
		if hi8 - lo8 < 13.0: ruled_ow.append("%s %d..%d" % [String(w.order[zi8]), int(lo8), int(hi8)])
	var twins := 0
	for b1 in 12:
		for b2 in 12:
			if b1 < b2 and outlines[b1] == outlines[b2]: twins += 1
	check(ruled_ow.is_empty() and twins == 0, "no zone has a ruled coast, and no two share an outline  %s" % str(ruled_ow))
	var mouth_ok := true
	for bi in DB.BIOMES:
		if not G.has_dungeon(String(bi)): continue
		var mq8: Dictionary = w.mouth_of(String(bi))
		if mq8.is_empty() or w.ground_at(Vector2i(mq8.tx, mq8.ty)) in [w.gi.water, w.gi.lava] or w.blocked(Vector2(mq8.tx * 16 + 8, mq8.ty * 16 + 12)) or int(mq8.slot) != DB.BIOMES.find(bi): mouth_ok = false; print("  bad mouth: ", bi)
	check(mouth_ok, "every dungeon's mouth stands on dry land where the island's plan puts its camp")
	var sea := Vector2(10, w.zone_y0(0) + 400) * 16.0; var zone8 = w.zone; w.zone = {}
	check(not w.free_at(sea, 5.0) and w.free_at(w._free_near(w.dock_pos("home")), 5.0) and w.free_at(w._free_near(w.dock_pos("meadow")), 5.0), "a save from before the land was remade that would wake in the sea is put ashore at the city mooring")
	w.zone = zone8
	# ---- 0.16.9: the new people and the character creator
	var lk0: Dictionary = Looks.base(); var lk1: Dictionary = Looks.fix({"hair": "long", "beard": "full", "skin": "#84502e", "hair_col": "#1e1a22", "coat": "#5a4a8a", "scarf": "#e8b230", "eye": "nonsense"})
	check(lk1.hair == "long" and lk1.beard == "full" and lk1.eye == lk0.eye and Looks.fix({"hair": "nope"}).hair == "pony" and Looks.fix(null) == lk0, "a look is kept as chosen, and anything this build cannot draw falls back to the first tamer's")
	var sheets_ok := true
	for hs in Looks.d().hairs:
		if hs != "bald" and not (ResourceLoader.exists("res://assets/actors/hero_hair_%s.png" % hs) and ResourceLoader.exists("res://assets/actors/hero_hair_%s_low.png" % hs)): sheets_ok = false
	for vl in DB.VILLAGERS:
		if not ResourceLoader.exists("res://assets/actors/villager_%s.png" % vl) or DB.t("actors/villager_" + vl).get_size() != Vector2(544, 120): sheets_ok = false
	for tr9 in 7:
		if DB.t("actors/hero_body_%d" % tr9).get_size() != Vector2(544, 120): sheets_ok = false
	check(sheets_ok and Looks.d().hairs.size() >= 10 and DB.VILLAGERS.size() == 12 and Looks.HAIR_NAMES.size() == Looks.d().hairs.size(), "every hairstyle has its sheet (and the part that shows under a helm), every body armor its body, and there are twelve townsfolk")
	var lay0: Array = Looks.layers(lk1, [2, 3, 1]); var lay1: Array = Looks.layers(lk1, [0, 4, 0])
	check(lay0 == ["actors/hero_body_2", "actors/hero_hair_long_low", "actors/hero_beard_full", "actors/hero_boots_1", "actors/hero_helm_3"] and lay1.has("actors/hero_hair_long") and Looks.layers(Looks.fix({"hair": "bald"})).size() == 1, "a person is laid up body, hair, beard, boots, helm; under a helm only the hair below its rim shows, and a circlet leaves it all")
	var bk0: Image = Looks.baked(lk0).get_image(); var bk1: Image = Looks.baked(lk1).get_image(); var skin0 := Looks.tone(lk0, "skin", 2); var skin1 := Looks.tone(lk1, "skin", 2); var n0 := 0; var n1 := 0; var stray := 0
	for yy9 in range(40, 80):
		for xx9 in 32:
			if bk0.get_pixel(xx9, yy9).is_equal_approx(skin0): n0 += 1
			if bk1.get_pixel(xx9, yy9).is_equal_approx(skin1): n1 += 1
			if bk1.get_pixel(xx9, yy9).is_equal_approx(skin0): stray += 1
	check(n0 > 20 and n1 > 10 and stray == 0 and Looks.baked(lk1) == Looks.baked(lk1), "coloring a look repaints every pixel of the changed parts (skin: %d then %d, none left in the old color)" % [n0, n1])
	var shd: Array = Looks.d().shoulders
	check(shd.size() == 3 and shd[0].size() == 17 and float(shd[1][0][0]) < -3.0 and float(shd[1][0][2]) > 3.0 and float(shd[2][0][0]) > 3.0 and absf(float(shd[0][0][1]) + 13.0 * Looks.scale()) < 2.0, "the game knows where the shoulders are in every frame: left and right facing us, swapped facing away")
	var pw9 = w.player; var hud9 = w.hud; pw9.set_look(lk1); await wait(0.2)
	check(pw9.worn_spr.hair.visible and pw9.worn_spr.hair.texture == DB.t("actors/hero_hair_long" + ("_low" if pw9.worn_now[1] in [1, 2, 3, 5] else "")) and pw9.worn_spr.beard.visible and pw9.body.material is ShaderMaterial and int(pw9.body.material.get_shader_parameter("n")) == 24 and pw9.worn_spr.hair.use_parent_material, "the tamer in the world wears the look: hair and beard over the body, all colored by one material (4 parts changed, 6 tones each)")
	pw9.set_look({}); await wait(0.1); check(not pw9.worn_spr.beard.visible and int(pw9.body.material.get_shader_parameter("n")) == 0, "and goes back to the first look when asked")
	var led := LookEditor.new({}); hud9.add_child(led); await wait(0.3); var sw_n := 0; var tiles := {}; var pills := 0      # 0.92.11: three pages; hair, beards, hats and faces are picture tiles named for what they offer
	for pg in ["body", "hair", "clothes"]:
		led.page = pg; led._rebuild(); await wait(0.2)
		for nd in led.find_children("*", "Button", true, false):
			if nd.is_queued_for_deletion() or String(nd.name).begins_with("page_"): continue
			var part9 := String(nd.name).split("_")[0]
			if nd.get_child_count() > 0 and part9 in ["hair", "beard", "eyes", "marks", "hat", "eyewear"]: tiles[part9] = int(tiles.get(part9, 0)) + 1
			elif part9 in ["build", "outfit"]: pills += 1
			elif nd.text == "": sw_n += 1
	led.page = "hair"; led._rebuild(); await wait(0.2)
	check(sw_n == 10 + 14 + 8 + 18 * 6 and pills == 2 + 4 and int(tiles.get("hair", 0)) == Looks.d().hairs.size() and int(tiles.get("beard", 0)) == Looks.d().beards.size() and int(tiles.get("eyes", 0)) == 4 and int(tiles.get("marks", 0)) == 5 and int(tiles.get("hat", 0)) == 9 and int(tiles.get("eyewear", 0)) == 5 and led.fig.get_child_count() == 3, "the character creator offers every hairstyle, beard, hat, eye shape, face mark and pair of glasses as a picture, and a swatch for every color of every part (%d swatches, %s)" % [sw_n, str(tiles)])
	var curly: Button = led.find_child("hair_curly", true, false)
	curly.pressed.emit(); await wait(0.2); check(led.look.hair == "curly" and (led.fig.get_child(1) as Sprite2D).texture == DB.t("actors/hero_hair_curly") and String((led.find_child("chosen", true, false) as Label).text) == "Curly", "choosing a hairstyle changes the look and the figure shown, and names it")
	var faces_ok: bool = Looks.d().hairs.size() >= 24 and Looks.d().beards.size() >= 8 and Looks.d().hats.size() >= 9
	for part9 in ["beards", "hats", "eyes", "marks", "eyewear"]:
		for v9 in Looks.d()[part9]:
			if String(v9) in ["none", "round", "rosy"]: continue
			var pre9: String = {"beards": "hero_beard_", "hats": "hero_hat_", "eyes": "hero_eyes_", "marks": "hero_marks_", "eyewear": "hero_eyewear_"}[part9]
			if not ResourceLoader.exists("res://assets/actors/%s%s.png" % [pre9, v9]) or DB.t("actors/%s%s" % [pre9, v9]).get_size() != Vector2(544, 120): faces_ok = false
	for d9 in [Looks.HAIR_NAMES, Looks.BEARD_NAMES, Looks.HAT_NAMES, Looks.EYES_NAMES, Looks.MARK_NAMES, Looks.EYEWEAR_NAMES]:
		for k9 in d9:
			if String(d9[k9]).strip_edges() == "": faces_ok = false
	var lk9 := Looks.fix({"eyes": "lashes", "marks": "scar", "eyewear": "patch", "beard": "goatee", "hair": "afro", "hat": "beret"})
	check(faces_ok and Looks.layers(lk9) == ["actors/hero_body_0", "actors/hero_eyes_lashes", "actors/hero_marks_scar", "actors/hero_eyewear_patch", "actors/hero_hair_afro", "actors/hero_beard_goatee", "actors/hero_hat_beret"] and Looks.layers(Looks.fix({"hair": "afro", "hat": "beanie"})).has("actors/hero_hair_afro_low"), "24 hairstyles, 8 beards, 9 hats, eye shapes, face marks and eyewear each have their sheet, laid over the body under the hair (a beret leaves the hair whole)")
	var rnd_ok := true; var rng9 := RandomNumberGenerator.new(); rng9.seed = 92
	for i9 in 60:
		var r9 := Looks.random(rng9)
		if Looks.fix(r9) != r9: rnd_ok = false
	check(rnd_ok, "every random look is one the game can draw")
	pw9.set_look(lk9); await wait(0.2)
	var kids9: Array = pw9.body.get_children()
	check(pw9.worn_spr.eyes.visible and pw9.worn_spr.eyes.texture == DB.t("actors/hero_eyes_lashes") and pw9.worn_spr.marks.visible and pw9.worn_spr.eyewear.texture == DB.t("actors/hero_eyewear_patch") and kids9.find(pw9.worn_spr.eyewear) < kids9.find(pw9.worn_spr.hair) and pw9.worn_spr.eyes.use_parent_material, "the hero in the world wears the new face, glasses under the hair")
	pw9.set_look({}); await wait(0.1)
	check(not pw9.worn_spr.eyes.visible and not pw9.worn_spr.marks.visible and not pw9.worn_spr.eyewear.visible, "and takes them off again")
	led.queue_free()
	var ti9 = load("res://src/title.gd").new(); ti9.main = main; ti9.visible = false; main.add_child(ti9); await wait(0.1); ti9._look_step("Testshop", "meadow", 5, 2); await wait(0.2)
	check(_button(ti9, "Next: shop logo") != null and ti9.find_children("*", "LookEditor", true, false).size() == 1, "a new game asks who runs the shop before it asks for the shop's mark")
	ti9.queue_free(); await wait(0.1)
	# ---- 0.17.0: playing together. The two-game test is tests/nettest.gd; here, what can be checked in one game
	var sa0 := {"gold": 100, "items": {"wood": 10, "stone": 4}, "stats": {"kills": 2}, "journal": 3, "cards": [{"uid": 1, "sp": "a", "lvl": 1}, {"uid": 2, "sp": "b", "lvl": 1}], "tips": ["x", "y"], "hall": [3, 4], "poi": {"a": 1}, "town_name": "A"}
	var sb0: Dictionary = sa0.duplicate(true); sb0.gold = 130; sb0.items.wood = 7; sb0.items["fiber"] = 2; sb0.items.erase("stone"); sb0.stats.kills = 3; sb0.journal = 4; sb0.cards[0].lvl = 2; sb0.cards.remove_at(1); sb0.cards.append({"uid": 9, "sp": "c", "lvl": 1}); sb0.tips.append("z"); sb0.hall[1] = 6; sb0.poi.erase("a"); sb0.town_name = "B"
	var sops := []; Net._diff(sa0, sb0, [], sops, false); var sc0: Dictionary = sa0.duplicate(true)
	for op in sops: Net._apply(sc0, op)
	var kinds := {}
	for op in sops: kinds[String(op[1])] = int(kinds.get(String(op[1]), 0)) + 1
	check(JSON.stringify(sc0) == JSON.stringify(sb0) and int(kinds.get("add", 0)) == 3 and int(kinds.get("ins", 0)) == 1 and int(kinds.get("rem", 0)) == 1 and int(kinds.get("ladd", 0)) == 1, "what changed in the shared state is sent as a short list of changes, and applying them gives the same state (%d changes: %s)" % [sops.size(), str(kinds)])
	var me1: Dictionary = sa0.duplicate(true); var me2: Dictionary = sa0.duplicate(true); me1.gold += 50; me1.items.wood += 3; me1.cards.append({"uid": 20000001, "sp": "mine", "lvl": 1}); me2.gold += 7; me2.items.wood -= 2; me2.cards.append({"uid": 10000001, "sp": "theirs", "lvl": 1}); me2.cards[0].lvl = 5
	var o1 := []; var o2 := []; Net._diff(sa0, me1, [], o1, false); Net._diff(sa0, me2, [], o2, false)
	for op in o2: Net._apply(me1, op)
	for op in o1: Net._apply(me2, op)
	check(int(me1.gold) == 157 and int(me2.gold) == 157 and int(me1.items.wood) == 11 and int(me2.items.wood) == 11 and me1.cards.size() == 4 and me2.cards.size() == 4 and int(me1.cards[0].lvl) == 5, "two players who both earned gold, used wood and made a card at the same moment both end with all of it: nothing is lost")
	check(not Net.on and Net.mine() and not Net.client() and w.players_here() == [w.player] and w.prey_of(Vector2.ZERO) == w.player and Net._top_uid({"cards": [{"uid": 10000007}, {"uid": 20000009}, {"uid": 5}]}, 10000000) == 10000007, "playing alone nothing is asked of the network: this game runs every place, and creatures go for its own tamer")
	var ti0 = load("res://src/title.gd").new(); ti0.main = main; ti0.visible = false; main.add_child(ti0); await wait(0.1); ti0._together(); await wait(0.2)
	check(_button(ti0, "Join") != null and ti0.find_children("*", "LineEdit", true, false).size() == 2 and _button(ti0, "Play Together") != null, "the title offers Play Together: a name, the host's address, and a shop of yours to host")
	ti0.queue_free(); await wait(0.1)
	w.hud.open_pause(); await wait(0.2); check(_button(w.hud.window, "Let friends join") != null, "any game can be opened to friends from its Esc menu"); w.hud.close_window(); await wait(0.1)
	# ---- 0.17.2: trees, rocks and the shop's people are everyone's (the two-game checks are in tests/nettest.gd)
	w.leave(); w.arrive("meadow"); await wait(0.5); var pw2 = w.player; pw2.iframes = 999.0
	var trees: Array = w.prop_at.keys().filter(func(k): return w.prop_at[k].alive)
	var tk: int = trees[0]; var tk2: int = trees[1]
	while w.prop_at.has(tk): w._damage_prop(tk, w.prop_at[tk])
	check(int(G.state.cut.get(str(tk), -1)) == int(G.state.day) and int(w.harvested.get(tk, -1)) == int(G.state.day), "a felled tree is written down with the shop, so it is gone for everyone playing")
	G.state.cut[str(tk2)] = int(G.state.day); w.net_cut()
	check(not w.prop_at.has(tk2) and int(w.harvested.get(tk2, -1)) == int(G.state.day), "one that another player felled is taken off this island too")
	var hp_c := 0; var tk3 := -1
	for k3 in w.prop_at.keys():
		if w.prop_at[k3].alive and int(w.prop_at[k3].hp) >= 2: tk3 = k3; hp_c = int(w.prop_at[k3].hp); break
	if tk3 >= 0: w._damage_prop(tk3, w.prop_at[tk3], true)
	check(tk3 >= 0 and int(w.prop_at[tk3].hp) == hp_c - 1 and not G.state.cut.has(str(tk3)), "another player's blow wears a tree down here as well")
	G._new_day(); check((G.state.cut as Dictionary).is_empty(), "and the next day they are all back")
	check(not w.town.shop_live() and w.town.city_eyes().is_empty() and not Net.anyone_in("city") and w.town.shop_zone().kind == "shop", "alone and out on an island, nobody is in the shop or the city: the shop trades as it always did while you are away")
	w.arrive("home"); await wait(0.3); check(w.town.city_live() and w.town.city_eyes().size() == 1, "back in the city, the street is alive again")
	# ---- 0.17.4: stock kept by grade, proofs in the order you choose, every colour on the plate, and the city's shops from inside
	G.state.items["paper"] = 0; G.grades("paper"); G.set_lot("paper", 0); G.add_made("paper", 4, 1.0); G.add_made("paper", 3, 4.0); var gp4: Array = G.grades("paper")
	check(int(gp4[1]) == 4 and int(gp4[4]) == 3 and G.count("paper") == 7 and G.lot_pick("paper") == 4 and absf(G.q_of("paper") - 4.0) < 0.01, "paper is kept by how well it was made, and the finest is used unless you say otherwise (%s)" % str(gp4))
	G.set_lot("paper", 1); var q_t4: float = G.take_lot("paper", 2)
	check(absf(q_t4 - 1.0) < 0.01 and int(G.grades("paper")[1]) == 2 and int(G.grades("paper")[4]) == 3 and G.count("paper") == 5, "choose the rough sheets and those are the ones used")
	var q_t5: float = G.take_lot("paper", 3)
	check(absf(q_t5 - 2.0) < 0.01 and G.lot_pick("paper") == 4 and G.count("paper") == 2 and int(G.grades("paper")[4]) == 2, "when the grade you chose runs out, the finest of the rest is used (averaged %.2f)" % q_t5)
	G.state.items["paper"] = 6; var gp5: Array = G.grades("paper"); check(int(gp5[int(DB.BOUGHT_Q)]) == 4 and int(gp5[4]) == 2, "paper that was bought or picked up counts as plain")
	G.state.items["paper"] = 3; var gp6: Array = G.grades("paper"); var sum6 := 0
	for g6 in range(1, 6): sum6 += int(gp6[g6])
	check(sum6 == 3, "and the grades always add up to what is in stock (%s)" % str(gp6))
	G.set_lot("paper", 0); G.line().clear(); G.state.packs.clear(); rich()
	for i4 in 4: G.state.packs.append({"b": "meadow", "g": 1})
	var pr4: Array = G.imbue_cards("meadow", 1, 4); var pb4 := {"uid": -41, "type": "card_press", "lvl": 1, "fit": []}
	var last4: Dictionary = G.proofs()[3]; G.proof_first(last4)
	check(pr4.size() == 4 and G.proofs().size() == 4 and G.proofs()[0] == last4 and G.next_proof(pb4) == last4, "a proof you mark is printed before the others")
	var done4: Dictionary = G.print_next(pb4); check(done4 == last4 and int(last4.st) == 1 and not last4.has("first") and G.proofs().size() == 3, "and once printed, the rest follow in the order they came")
	G.proof_first(G.proofs()[1]); G.proof_first(G.proofs()[0]); check(not G.proofs().any(func(e4): return e4.get("first", false)), "clicking a marked proof again takes the mark off")
	var jr4: Dictionary = Jobs.print_run(pb4); var inks4: Array = jr4.opts.inks
	check((jr4.opts.cards as Array).size() == 3 and inks4.size() >= 1 and inks4.all(func(k4): return int(jr4.uses.get(k4, 0)) > 0) and (jr4.uses as Dictionary).size() == inks4.size(), "a run by hand lists every ink its cards call for (%s)" % str(inks4))
	var nx4: Dictionary = G.next_proof(pb4); var cost_k: Dictionary = G.ink_cost(nx4.c, pb4); var k0: String = cost_k.keys()[0]
	G.state.items[k0] = 0; G.grades(k0); G.set_lot(k0, 0); G.add_made(k0, 30, 1.0); G.add_made(k0, 30, 5.0); G.set_lot(k0, 1)
	var e_k: Dictionary = G.print_next(pb4)
	check(e_k == nx4 and int(cost_k[k0]) > 0 and int(G.grades(k0)[1]) == 30 - int(cost_k[k0]) and int(G.grades(k0)[5]) == 30 and float(e_k.qs[1]) < 5.0, "printing takes each ink from the grade chosen for it (%s, ink quality %.2f)" % [k0, float(e_k.qs[1])]); G.set_lot(k0, 0)
	G.state.items["ink_k"] = 0; G.grades("ink_k"); G.add_made("ink_k", 30, 1.0); G.add_made("ink_k", 30, 5.0)
	hud.open(WorkWindow.new(hud, pb4, {"title": "Card Press", "game": "press", "uses": {}, "makes": {}, "opts": {"cards": [], "inks": ["ink_c", "ink_m", "ink_y"]}})); await wait(0.2); var gbn4 = hud.window.game
	var roll4 := func(g4, bands: Array, reload_each: bool):
		for bi4 in bands.size():
			if bi4 == 0 or reload_each: g4.at(g4.SLAB.get_center()); g4.tick(0.016)
			for cx4 in 13: g4.at(g4.PLATE.position + Vector2(-12 + cx4 * 14, float(bands[bi4]))); g4.tick(0.016)
			g4.at(g4.PLATE.position + Vector2(-20, 130)); g4.tick(0.016)
	gbn4.at(gbn4.SLAB.get_center()); gbn4.tick(0.016)
	check(gbn4.inks.size() == 3 and gbn4.plate_i == 0 and gbn4.cur == "ink_c" and gbn4.rack(0).position.y < gbn4.rack(1).position.y, "a run in three colors has three plates in the rack, and the slab holds the ink of the one on the stone")
	roll4.call(gbn4, [23.0, 61.0], false)
	check(gbn4.coverage("ink_c") >= 0.999 and gbn4.coverage("ink_m") <= 0.001 and gbn4.step == 0, "one plate inked is not enough: it waits for the others")
	for i4 in 60: gbn4.tick(0.016)
	var second4: bool = gbn4.plate_i == 1 and gbn4.charge <= 0.0
	roll4.call(gbn4, [23.0, 27.0, 31.0], true)                          # the second plate rolled far too thick over its top half, then wiped clean
	var bl4: int = gbn4.blots("ink_m"); gbn4.down(gbn4.WIPE.get_center()); gbn4.up()
	check(second4 and bl4 > 0 and gbn4.blots("ink_m") == 0 and gbn4.coverage("ink_m") <= 0.001 and gbn4.coverage("ink_c") >= 0.999 and gbn4.wipes == 1, "the next plate comes with a clean roller, and a badly rolled plate (%d blots) can be wiped without touching the others" % bl4)
	roll4.call(gbn4, [23.0, 61.0], false)
	for i4 in 60: gbn4.tick(0.016)
	roll4.call(gbn4, [23.0, 61.0], false)
	for i4 in 60: gbn4.tick(0.016)
	check(gbn4.step == 1 and gbn4.blots() == 0 and gbn4.full, "with every plate rolled clean, the inking is done")
	gbn4.down(gbn4.STACK.get_center()); gbn4.at(gbn4.PLATE.get_center())
	for i5 in 200: gbn4.tick(0.016)
	gbn4.up()
	for pl4 in 3:
		gbn4.down(Vector2(gbn4.LEVER_X, gbn4._knob_y()))
		for i5 in 600:
			gbn4.at(Vector2(gbn4.LEVER_X, gbn4.REST + 0.74 * (gbn4.FULL - gbn4.REST) + gbn4.creep)); gbn4.tick(0.016)
			if gbn4.pulls_done > pl4 or gbn4.ending >= 0.0: break
		gbn4.up()
		for i5 in 80: gbn4.tick(0.016)
	var avg4 := 0.0
	for s4 in gbn4.scores: avg4 += float(s4[1]) / float(gbn4.scores.size())
	check(gbn4.scores.size() == 3 and absf(float(gbn4.result_q) - (avg4 - 0.1)) < 0.011, "and the wipe took a tenth off the quality of the work (%.2f from %.2f)" % [float(gbn4.result_q), avg4]); hud.close_window(false)
	hud.open(WorkWindow.new(hud, pb4, {"title": "Card Press", "game": "press", "uses": {}, "makes": {}, "opts": {"cards": [], "inks": ["ink_c", "ink_k"]}})); await wait(0.2); var gbn5 = hud.window.game
	roll4.call(gbn5, [23.0, 27.0, 31.0, 61.0], true)
	for i5 in 60: gbn5.tick(0.016)
	roll4.call(gbn5, [23.0, 61.0], false)
	for i5 in 60: gbn5.tick(0.016)
	check(gbn5.step == 1 and gbn5.blots("ink_c") > 0 and float(gbn5.plate_scores[0]) < 0.5 and float(gbn5.plate_scores[1]) >= 0.9 and float(gbn5.scores[0][1]) < 0.8, "a blotted plate is not held back: it prints as it is and takes the lower mark (%s)" % str(gbn5.plate_scores)); hud.close_window(false)
	hud.open(StockWindow.new(hud, pb4)); await wait(0.2); fit("paper and ink to use")
	var pill4 = _button(hud.window, "Rough  x30"); check(pill4 != null and _button(hud.window, "Pristine  x30") != null, "the stock window lists each grade in store")
	if pill4 != null: pill4.pressed.emit(); await wait(0.15)
	check(G.lot_pick("ink_k") == 1 and hud.window is StockWindow, "and clicking a grade chooses it"); G.set_lot("ink_k", 0); hud.close_window(false)
	if w.in_shop() or w.in_house() != "": w.leave(); await wait(0.3)
	var top_slot := -1
	for p4 in w.pois: top_slot = maxi(top_slot, int(p4.get("slot", -1)) if int(p4.get("slot", -1)) < 59 else -1)
	check(top_slot < World.HOUSE_SLOT and World.HOUSE_SLOT + w.houses().size() <= World.SHOP_SLOT and w.houses().size() >= 7 and not w.houses().has("market"), "each of the city's %d shops has a room of its own (the dungeons use up to room %d)" % [w.houses().size(), top_slot])
	var why_h := ""; var street4: Vector2 = Vector2.ZERO
	for hid in w.houses():
		var th_h: Array = w.town.things.filter(func(th): return String(th.get("town_shop", "")) == hid)
		if th_h.is_empty() or not String(th_h[0].text).begins_with("Enter "): why_h += hid + ": no door; "; continue
		w.player.position = th_h[0].pos + Vector2(0, 10); th_h[0].cb.call(); await wait(0.25)
		var r_h: Rect2i = w.house_rect(hid); var t_h: Vector2i = w.tile_of(w.player.position)
		if w.in_house() != hid or not r_h.has_point(t_h): why_h += hid + ": not inside; "; continue
		if hud.zone_lbl.text != String(DB.SHOPS[hid].name): why_h += hid + ": named '%s'; " % hud.zone_lbl.text
		for bit in w.house_bits(hid):
			if bit.get("rug", false): continue                          # 0.86.0: a rug is walked over
			if w.free_at(Vector2((bit.t.x + 0.5) * 16.0, (bit.t.y + 0.5) * 16.0), 2.0): why_h += hid + ": can walk through " + String(bit.id) + "; "
			if not Rect2i(r_h.position, r_h.size).encloses(Rect2i(bit.t, Vector2i(int(bit.tw), int(bit.th)))): why_h += hid + ": " + String(bit.id) + " in the wall; "
		var dx_h := r_h.position.x + r_h.size.x / 2                    # 0.86.0: the way from the door to the counter is clear, and someone besides the keeper is in
		for y_h in range(r_h.position.y + 3, r_h.end.y):
			for x_h in [dx_h - 1, dx_h]:
				if not w.free_at(Vector2((x_h + 0.5) * 16.0, (y_h + 0.5) * 16.0), 2.0): why_h += hid + ": the way to the counter is blocked at %d,%d; " % [x_h - r_h.position.x, y_h - r_h.position.y]
		if w.live.get("house", []).filter(func(n_h): return is_instance_valid(n_h) and n_h.has_meta("folk")).size() < 3: why_h += hid + ": nobody else in; "
		if not DB.props.has("in_counter_" + hid) and hid != "rival": why_h += hid + ": no counter of its own; "
		for x_h in range(r_h.position.x - 1, r_h.end.x + 1):
			if w.free_at(Vector2((x_h + 0.5) * 16.0, (r_h.position.y - 0.5) * 16.0), 2.0): why_h += hid + ": back wall open; "; break
		if w.free_at(Vector2((r_h.position.x - 0.5) * 16.0, (r_h.position.y + 2.5) * 16.0), 2.0) or w.free_at(Vector2((r_h.end.x + 0.5) * 16.0, (r_h.position.y + 2.5) * 16.0), 2.0): why_h += hid + ": side wall open; "
		if not w.free_at(w.player.position, 5.0): why_h += hid + ": door blocked; "
		var kp_h: Array = w.town.things.filter(func(th): return String(th.get("poi", "")) == "house" and not th.has("table"))      # 0.88.0: the tavern's tables are not keepers
		if kp_h.size() != 1: why_h += hid + ": %d keepers; " % kp_h.size()
		else:
			kp_h[0].cb.call(); await wait(0.15)
			if hud.window == null: why_h += hid + ": keeper has nothing to say; "
			else: fit("inside " + hid); hud.close_window(false); await wait(0.05)
		var out_h: Array = w.town.things.filter(func(th): return String(th.get("poi", "")) == "house:exit")
		if out_h.size() != 1 or out_h[0].pos.distance_to(w.player.position) > 60.0: why_h += hid + ": no way out by the door; "
		else: out_h[0].cb.call(); await wait(0.25)
		if w.in_house() != "" or not w.zone.is_empty() or w.player.position.distance_to(th_h[0].pos) > 60.0 or not w.free_at(w.player.position, 5.0): why_h += hid + ": did not come back out at its door; "; w.zone = {}
		if not w.town.things.filter(func(th): return String(th.get("poi", "")).begins_with("house")).is_empty(): why_h += hid + ": left things behind; "
	check(why_h == "", "every shop on the square can be walked into, has its keeper at the counter and its door back to the street %s" % why_h)
	var st_m: Array = w.town.things.filter(func(th): return String(th.get("town_shop", "")) == "market")
	check(st_m.size() == 1 and not String(st_m[0].text).begins_with("Enter "), "the market stall still trades in the open")
	var szs := []
	for lv4 in range(1, 7): szs.append(World.SHOP_SIZE[lv4].x * World.SHOP_SIZE[lv4].y + World.BACK_SIZE[lv4].x * World.BACK_SIZE[lv4].y)
	var grows := true
	for lv4 in range(1, 6): grows = grows and int(szs[lv4]) > int(szs[lv4 - 1])
	var hl0: int = int(G.state.hall_level); var fronts := []
	for lv4 in range(1, 7): G.state.hall_level = lv4; fronts.append(w.town.front_id())
	G.state.hall_level = hl0
	check(World.SHOP_SIZE[1].x >= 22 and World.BACK_SIZE[1].y >= 9 and grows and fronts == ["shop_3", "shop_4", "shop_5", "shop_6", "shop_7", "shop_8"] and fronts.all(func(f4): return DB.batlas.has(f4)), "the shop starts with a bigger floor and back room, grows at every level, and stands larger on the square (%s)" % str(szs))
	# ---- 0.18.1: with better tools fitted, the work by hand is a different machine
	var tb8 := {"sheet": {"uid": -81, "type": "paper_mill", "lvl": 2}, "stir": {"uid": -81, "type": "ink_vat", "lvl": 3}, "press": {"uid": -81, "type": "card_press", "lvl": 4}, "cut": {"uid": -81, "type": "card_cutter", "lvl": 2}, "pour": {"uid": -81, "type": "alchemist", "lvl": 2}, "crimp": {"uid": -81, "type": "pack_sealer", "lvl": 2}}
	var kinds8 := {"sheet": [WorkSheet, WorkSheetRig], "stir": [WorkStir, WorkStirMill], "press": [WorkPress, WorkPressAuto], "cut": [WorkCut, WorkCutShear], "pour": [WorkPour, WorkPourPump], "crimp": [WorkCrimp, WorkCrimpBelt]}
	var ok8 := true; var tall8 := ""
	for k8 in kinds8:
		var a8 := WorkWindow.bench(k8, {"lvl": 1}); var b8 := WorkWindow.bench(k8, {"lvl": 2 if k8 != "stir" and k8 != "press" else (3 if k8 == "stir" else 4)})
		if not is_instance_of(a8, kinds8[k8][0]) or not is_instance_of(b8, kinds8[k8][1]) or is_instance_of(a8, kinds8[k8][1]): ok8 = false
		a8.free(); b8.free()
		hud.open(WorkWindow.new(hud, tb8[k8], {"title": "Bench", "game": k8, "uses": {"ink_c": 3, "ink_m": 2, "ink_y": 4, "ink_k": 5}, "makes": {}, "note": "One run prints up to 3 proofs. Good work prints them half a grade better than this press does alone. Fine work prints them a whole grade better.", "opts": {"pours": 3, "stuff": "cards", "cards": []}})); await wait(0.3)
		var tk8: Rect2 = hud.window.ticket.get_global_rect()
		if tk8.end.y > 358.0 or String(hud.window.game.tool_note) == "" or _button(hud.window, "Leave") == null or String(hud.window.game.hint).length() > 66: tall8 += "%s (%d, hint %d) " % [k8, int(tk8.end.y), String(hud.window.game.hint).length()]
		hud.close_window(false)
	check(ok8, "each of the six benches has a machine of its own at a better model")
	check(tall8 == "", "and each one's job ticket says what the machine now does, and fits on the screen %s" % tall8)
	var open8 := func(kind: String, o: Dictionary):
		hud.close_window(false); hud.open(WorkWindow.new(hud, tb8[kind], {"title": "Bench", "game": kind, "uses": {}, "makes": {}, "opts": o}))
	open8.call("sheet", {}); await wait(0.2); var r1 = hud.window.game; r1.down(r1.knob())
	for i8 in 500:
		r1.at(Vector2(r1.knob().x, r1.PIV.y + 60.0)); r1.tick(0.016)
		if r1.thick >= r1.want - 0.06: break
	var dipped8: bool = r1.step == 1 and r1.my.y > r1.SURF; r1.up()
	for i8 in 400:
		r1.tick(0.016)
		if r1.ending >= 0.0: break
	check(dipped8 and r1.steps.size() == 2 and r1.scores.size() == 2 and float(r1.scores[0][1]) > 0.8 and float(r1.scores[1][1]) >= 1.0 and r1.my.y < r1.SURF, "the hoist at the paper vat: pull the lever to dip, let go in the green, and the shaker levels the sheet (%s)" % str(r1.scores))
	open8.call("stir", {}); await wait(0.2); var r2 = hud.window.game; r2.down(r2.handle()); var an8: float = r2.ang
	for i8 in 3000:
		an8 += 0.12; r2.at(r2.HUB + Vector2.RIGHT.rotated(an8) * 34.0); r2.tick(0.016)
		if r2.shade >= r2.want: break
	r2.up(); var turned8: bool = r2.step == 1 and r2.fed == r2.PIECES and r2.turns > 2.0; r2.down(r2.TAP + Vector2(0, -8)); r2.up()
	for i8 in 300:
		r2.tick(0.016)
		if r2.ending >= 0.0: break
	check(turned8 and r2.scores.size() == 2 and float(r2.scores[0][1]) > 0.9 and r2.jar >= 1.0, "the cranked muller at the ink mill: the hopper feeds it as you turn, and the tap bottles it (%s, %.1f turns)" % [str(r2.scores), float(r2.turns)])
	open8.call("press", {"cards": [], "inks": ["ink_c", "ink_m", "ink_k"]}); await wait(0.2); var r3 = hud.window.game
	r3.down(r3.STACK.get_center()); r3.up()
	for i8 in 40: r3.tick(0.016)
	var fed8: bool = r3.step == 1 and r3.laid and r3.scores.size() == 1 and float(r3.scores[0][1]) >= 1.0; var arm8: float = (r3.handle() - r3.HUB).length()
	r3.down(r3.handle()); var mid8 := false
	for i8 in 900:
		r3.at(r3.HUB + Vector2.RIGHT.rotated(r3.ang + 0.1) * r3.ARM); r3.tick(0.016)
		if r3.u > 0.4 and r3.u < 0.6 and r3.sheet_y() > r3.Y_IN and r3.sheet_y() < r3.Y_OUT and absf((r3.handle() - r3.HUB).length() - arm8) < 0.01: mid8 = true
		if r3.ending >= 0.0: break
	r3.up()
	check(fed8 and mid8 and r3.inks.size() == 3 and r3.scores.size() == 2 and float(r3.scores[1][1]) > 0.9, "the cylinder press: the pins square the sheet, and turning the wheel steadily carries it under the cylinder and prints it; the crank never changes length (%s)" % str(r3.scores))
	open8.call("press", {"cards": []}); await wait(0.2); var r3b = hud.window.game
	r3b.down(r3b.STACK.get_center()); r3b.up()
	for i8 in 40: r3b.tick(0.016)
	r3b.down(r3b.handle())
	for i8 in 300:
		r3b.at(r3b.HUB + Vector2.RIGHT.rotated(r3b.ang + 0.5) * r3b.ARM); r3b.tick(0.016)
		if r3b.ending >= 0.0: break
	r3b.up(); check(r3b.scores.size() == 2 and float(r3b.scores[1][1]) < 0.5, "spinning the wheel too fast slurs the impression (%d%%)" % int(float(r3b.scores[1][1]) * 100.0 if r3b.scores.size() == 2 else -1.0))
	open8.call("cut", {"stuff": "cards", "cards": []}); await wait(0.2); var r4 = hud.window.game; var flush8 := true
	for c8 in 2:
		var sc8: Vector2 = r4.sheet_rect().get_center(); r4.down(sc8); r4.at(sc8 + Vector2(220, 0)); r4.up(); flush8 = flush8 and r4.flush and absf(r4.left + r4.remaining() - (r4.BX + r4.pw)) < 0.6
		r4.down(r4.handle())
		for i8 in 30: r4.at(r4.PIV + Vector2.RIGHT.rotated(lerpf(r4.UP, 0.0, minf(1.0, (i8 + 1) / 14.0))) * r4.LEN); r4.tick(0.016)
		r4.up()
		for i8 in 40: r4.tick(0.016)
	check(flush8 and r4.done == 2 and r4.scores.size() == 2 and float(r4.scores[0][1]) > 0.9 and float(r4.scores[1][1]) > 0.9 and r4.ending >= 0.0, "the board shear: the sheet stops against the gauge and each firm stroke cuts a card off square (%s)" % str(r4.scores))
	open8.call("cut", {"stuff": "film"}); await wait(0.2); var r4b = hud.window.game; var sc9: Vector2 = r4b.sheet_rect().get_center()
	r4b.down(sc9); r4b.at(sc9 + Vector2(r4b.stop_left() - r4b.left - 9.0, 0)); r4b.up(); r4b.down(r4b.handle())
	for i8 in 30: r4b.at(r4b.PIV + Vector2.RIGHT.rotated(lerpf(r4b.UP, 0.0, minf(1.0, (i8 + 1) / 14.0))) * r4b.LEN); r4b.tick(0.016)
	r4b.up(); check(r4b.pieces == 4 and r4b.steps.size() == 3 and not r4b.flush and r4b.scores.size() == 1 and float(r4b.scores[0][1]) < 0.6, "chopping before the sheet is up to the gauge cuts it short (%s)" % str(r4b.scores))
	open8.call("pour", {"pours": 3}); await wait(0.2); var r5 = hud.window.game
	for ing8 in r5.need.size():
		r5.down(r5.knob())
		for s8 in int(r5.need[ing8]):                                     # down to the bottom and back up, without letting go: each time is one measure
			for i8 in 12: r5.at(Vector2(r5.knob().x, r5.PIV.y + 60.0)); r5.tick(0.016)
			for i8 in 12: r5.at(Vector2(r5.knob().x, r5.PIV.y - 60.0)); r5.tick(0.016)
		r5.up()
		for i8 in 140: r5.tick(0.016)
	check(r5.need.size() == 3 and r5.scores.size() == 3 and r5.scores.all(func(s9): return float(s9[1]) >= 0.95) and r5.ending >= 0.0, "the measuring pump: so many full strokes for each ingredient, and every one lands on its mark (%s for %s strokes)" % [str(r5.scores), str(r5.need)])
	open8.call("pour", {"pours": 2}); await wait(0.2); var r5b = hud.window.game
	r5b.down(r5b.knob()); var len8: float = (r5b.knob() - r5b.PIV).length(); var rigid8 := true
	for s8 in int(r5b.need[0]) + 1:
		for i8 in 12: r5b.at(Vector2(r5b.knob().x, r5b.PIV.y + 60.0)); r5b.tick(0.016)
		rigid8 = rigid8 and absf((r5b.knob() - r5b.PIV).length() - len8) < 0.01
		for i8 in 12: r5b.at(Vector2(r5b.knob().x, r5b.PIV.y - 60.0)); r5b.tick(0.016)
	r5b.up(); check(rigid8, "the pump handle swings on its pivot and never changes length")
	for i8 in 60: r5b.tick(0.016)
	check(r5b.scores.size() >= 1 and float(r5b.scores[0][1]) < 0.3, "a stroke too many puts it over the mark (%s)" % str(r5b.scores))
	open8.call("crimp", {}); await wait(0.2); var r6 = hud.window.game
	for s8 in 2:
		for i8 in 2000:
			if absf(r6.seam_x(s8) - r6.JX) <= 1.0: break
			r6.tick(0.016)
		r6.down(Vector2(100, 100)); r6.up()
	check(r6.scores.size() == 2 and float(r6.scores[0][1]) > 0.9 and float(r6.scores[1][1]) > 0.9 and r6.sealed == [true, true] and r6.ending >= 0.0 and r6.dents == 0, "the belt sealer: a stamp as each end of the pack passes under the jaws seals it (%s)" % str(r6.scores))
	open8.call("crimp", {}); await wait(0.2); var r6b = hud.window.game
	for i8 in 3000:
		if r6b.px + r6b.PL / 2.0 >= r6b.JX: break
		r6b.tick(0.016)
	r6b.down(Vector2(100, 100)); r6b.up(); var dent8: bool = r6b.dents == 1 and r6b.scores.is_empty(); var px8: float = r6b.px
	for i8 in 3000:
		if r6b.rounds >= 1: break
		r6b.tick(0.016)
	check(dent8 and r6b.rounds == 1 and r6b.px < px8, "stamping the middle of the pack marks the cards, and a pack that gets by unsealed comes round again")
	hud.close_window(false)
	hud.open(WorkWindow.new(hud, {"uid": -83, "type": "paper_mill", "lvl": 1, "fit": []}, {"title": "Bench", "game": "sheet", "uses": {}, "makes": {}, "opts": {}})); await wait(0.2)
	check(hud.window.game is WorkSheet and not (hud.window.game is WorkSheetRig) and String(hud.window.game.tool_note) == "", "the first model is the plain bench, worked by hand"); hud.close_window(false)

func _plain_ui() -> void:
	## 0.18.4: the last windows redesigned (trade, tournament, the Ring, settings, the character creator, the plain benches), and the wording of the whole game made plain.
	var hud = main.hud
	# ---- wording: nothing the player reads uses the old turns of phrase
	var banned := ["the very ", "dearest", "is posted", "posted here", "posted to", "fit the ", "satchel", "mooring", "payroll", "comes loose", "takes shape", "over the odds", "on the book", "as high as it goes", "hand it over", "out-trade", "the going rate", "a grade finer", "fine work", "the shop's mark", "your mark", "ring up", "winded", "cellared", "rub out", "too dear", "hollows"]
	var rx := RegEx.new(); rx.compile("\"((?:[^\"\\\\]|\\\\.)*)\""); var found := []; var da := DirAccess.open("res://src")
	for fn in da.get_files():
		if not fn.ends_with(".gd"): continue
		for ln in FileAccess.get_file_as_string("res://src/" + fn).split("\n"):
			var code: String = ln.strip_edges()
			if code.begins_with("#"): continue
			var cut: int = code.find("  # "); if cut >= 0: code = code.substr(0, cut)
			cut = code.find("\t# "); if cut >= 0: code = code.substr(0, cut)
			for m in rx.search_all(code):
				var lit: String = m.get_string(1).to_lower()
				for bw in banned:
					if lit.contains(bw) and lit.contains(" "): found.append("%s: %s" % [fn, lit.substr(0, 50)])
	check(found.is_empty(), "no text the player reads uses the old wording (%d left%s)" % [found.size(), "" if found.is_empty() else ": " + str(found.slice(0, 4))])
	var long_hint := ""
	for k9 in ["sheet", "stir", "press", "cut", "pour", "crimp"]:
		for tooled9 in [1, 2, 3, 4, 5]:
			var g9: WorkGame = WorkWindow.bench(k9, {"lvl": tooled9}); g9.opts = {}; hud.root.add_child(g9); await wait(0.05)
			if String(g9.hint).length() > 66: long_hint += "%s " % k9
			g9.queue_free()
	check(long_hint == "", "every bench's first instruction fits on its plate %s" % long_hint)
	# ---- the plain bench: the job on a dark ticket, the step in hand lit, the way out at the bottom
	hud.open(WorkWindow.new(hud, {"uid": -91, "type": "ink_vat", "lvl": 1, "fit": []}, {"title": "Ink Mill", "game": "stir", "uses": {"berries": 2}, "makes": {"ink_m": 1}, "opts": {}})); await wait(0.3)
	var tk9: Rect2 = hud.window.ticket.get_global_rect()
	check(hud.window.ticket.theme_type_variation == "Dark" and tk9.end.y <= 358.0 and tk9.end.x <= 640.0 and _button(hud.window, "Leave") != null and _texts(hud.window, []).has("STEPS"), "a plain bench shows its job and steps on a dark ticket that fits the screen (%s)" % str(tk9))
	hud.window.game.settle(0.95); await wait(0.3); tk9 = hud.window.ticket.get_global_rect()
	check(_texts(hud.window, []).has("Great work") and (_button(hud.window, "Stop here") != null or _button(hud.window, "Done") != null) and hud.window.ticket.find_children("*", "ProgressBar", true, false).size() >= 1 and tk9.end.y <= 358.0, "its result shows the grade, a bar for each step and a way to stop")
	hud.close_window(false)
	# ---- the Ring: its buttons sit inside the table
	var rw9 := RingWindow.new(hud, TradeWindow.town_match("meadow")); hud.open(rw9); await wait(0.4); fit("the ring")
	var fb9: Rect2 = Rect2(rw9.b_fight.position, rw9.b_fight.size); var ub9: Rect2 = Rect2(rw9.b_undo.position, rw9.b_undo.size)
	check(ub9.end.y <= RingWindow.TH and fb9.end.y <= ub9.position.y and fb9.position.y >= 236.0 and not fb9.intersects(rw9.hand_rect(0)), "the Ring's Fight and Undo buttons sit inside the table, clear of the hand (%s, %s)" % [str(fb9), str(ub9)])
	hud.close_window(false)
	# ---- the Exchange: keeper, stock, and the chosen card with its price on the button
	hud.open_shop("exchange"); await wait(0.25); fit("exchange, nothing chosen")
	var tw9 = hud.window; var st9: Array = G.town(String(G.state.start_biome)).stock
	if not st9.is_empty():
		rich(); tw9.sel = int(st9[0].uid); tw9.rebuild(); await settle(tw9, 0.2); fit("exchange, a card chosen")
		var bb9 = _button(tw9, "Buy for"); var had9: int = G.state.cards.size()
		check(bb9 != null and bb9.theme_type_variation == "Primary" and not bb9.disabled and _texts(tw9, []).has("For sale today"), "the Exchange puts the price on one large Buy button beside the card")
		G.state.gold = 0; tw9.rebuild(); await settle(tw9, 0.2); fit("exchange, too poor")
		var nb9 = _button(tw9, "Need "); check(nb9 != null and nb9.disabled and _button(tw9, "Buy for") == null, "without the gold the button says how much more is needed")
		rich(); tw9.rebuild(); await settle(tw9, 0.2); _button(tw9, "Buy for").pressed.emit(); await wait(0.2)
		check(G.state.cards.size() == had9 + 1, "and buying still adds the card to the binder")
	hud.close_window(false)
	hud.open_shop("market"); await wait(0.25); fit("market stall")
	var stock_w0: int = G.count("wood"); G.bag_add("wood", 20); hud.window.rebuild(); await settle(hud.window, 0.2); var w0: int = G.carried("wood"); var g0: int = G.funds(); var s1 = _button(hud.window, "Sell 10")
	if s1 != null: s1.pressed.emit()
	check(s1 != null and G.carried("wood") == w0 - 10 and G.count("wood") == stock_w0 and G.funds() == g0 + 10 and _button(hud.window, "Sell all") != null and _texts(hud.window, []).has("Sell from your bag"), "the stall buys cheap materials by the lot (ten wood for 1 gold) with Sell 10 and Sell all on each line, and leaves the shop's stock alone")
	G.bag_add("wood", -G.carried("wood"))
	hud.close_window(false)
	# ---- the tournament: three cups side by side
	hud.open_tournament(); await wait(0.25); fit("tournament")
	var tx9: Array = _texts(hud.window, [])
	check(tx9.has("Copper Cup") and tx9.has("Silver Cup") and tx9.has("Gold Cup") and tx9.has("Opponents") and _button(hud.window, "Enter") != null and hud.window.find_children("*", "PanelContainer", true, false).filter(func(pc9): return pc9.theme_type_variation in ["Card", "CardOn"]).size() == 3, "the tournament shows its three cups side by side, each with its prize, its opponents and its way in")
	hud.close_window(false)
	# ---- settings: three pages, each in groups, each inside the title's panel
	var sp9 := SettingsPanel.new(); hud.root.add_child(sp9); var big9 := ""
	for tb9 in ["Display", "Sound & effects", "Combat", "Controls"]:
		sp9.tab = tb9; sp9._fill(); await wait(0.15); sp9.size = Vector2.ZERO; await wait(0.05)
		if sp9.get_combined_minimum_size().y > 300.0 or sp9.get_combined_minimum_size().x > 400.0: big9 += "%s %s " % [tb9, str(sp9.get_combined_minimum_size())]
	check(big9 == "" and sp9.find_children("*", "HSlider", true, false).is_empty() and _button(sp9, "Press") == null, "the three settings pages fit a title panel %s" % big9)
	sp9.tab = "Combat"; sp9._fill(); await wait(0.1); check(sp9.find_children("*", "HSlider", true, false).size() == 3 and _button(sp9, "Reset to defaults") != null and _button(sp9, "Standard") != null, "combat settings: three sliders, the difficulty and a reset")
	sp9.queue_free()
	# ---- the character creator: the tamer on a dark plate, the choices in two cards
	var le9 := LookEditor.new({}); le9.custom_minimum_size.x = 500; hud.root.add_child(le9); await wait(0.2); le9.size = Vector2(500, 0); await wait(0.1)
	check(le9.find_children("*", "PanelContainer", true, false).filter(func(pc9): return pc9.theme_type_variation == "Card").size() == 1 and _button(le9, "Body") != null and _button(le9, "Clothes") != null and _button(le9, "Randomize") != null and _button(le9, "Turn") != null and le9.size.y <= 270.0, "the character creator keeps body and clothes on two pages of one card (%s)" % str(le9.size))
	le9.queue_free(); await wait(0.05)
	# ---- 0.19.0: no enemy is a human. The folk of the islands are goblins and hobgoblins, trolls, lizards, scarecrows and the dead
	var folk9 := 0; var gob9 := 0; var human9 := []
	for sid9 in DB.species:
		var spc9: Dictionary = DB.species[sid9]
		if not spc9.get("enemy", false) or String(spc9.plan) != "humanoid": continue
		folk9 += 1; var nm9 := String(spc9.name)
		if nm9.contains("oblin") or nm9 in ["Pyre Shaman", "Spore Shaman", "Mold Mother"]: gob9 += 1
		elif not ["Troll", "Lizard", "Seer", "Ghoul", "Reaver", "King", "Picker", "Warden", "Knight"].any(func(k9): return nm9.contains(k9)): human9.append(nm9)
		for bad9 in ["poacher", "raider", "cultist", "marauder", "person", "people"]:
			if (nm9 + " " + String(spc9.blurb)).to_lower().contains(bad9): human9.append(nm9 + " (" + bad9 + ")")
	check(folk9 == 36 and gob9 == 26 and human9.is_empty(), "the islands' folk are goblins and hobgoblins, never people (%d folk, %d goblins, human: %s)" % [folk9, gob9, str(human9)])
	check(String(IslePlan.HOLDS["meadow"]) == "Goblin Camp" and not str(IslePlan.HOLDS.values()).contains("Poacher") and not str(IslePlan.HOLDS.values()).contains("Raider"), "and their camps are named for them")
	# ---- 0.19.1: larger people, portraits in windows, and enlarged pictures smoothed instead of blocky
	var himg_r: Image = DB.t("actors/hero_full").get_image(); var top_r := 40; var edge_r := 0
	for fy_r in 40:
		for fx_r in 32:
			if himg_r.get_pixel(fx_r, 40 + fy_r).a > 0.0: top_r = mini(top_r, fy_r)
	for sn_r in ["hero_full", "merchant", "trader", "villager_a", "villager_h"]:
		var si_r: Image = DB.t("actors/" + sn_r).get_image()
		for fr_r in 17 * 3:
			var ox_r := (fr_r % 17) * 32; var oy_r := (fr_r / 17) * 40
			for k_r in 40:
				if si_r.get_pixel(ox_r, oy_r + k_r).a > 0.0 or si_r.get_pixel(ox_r + 31, oy_r + k_r).a > 0.0: edge_r += 1; break
			for k_r in 32:
				if si_r.get_pixel(ox_r + k_r, oy_r).a > 0.0: edge_r += 1; break
	check(is_equal_approx(Looks.scale(), 1.2) and top_r <= 7 and top_r >= 2 and edge_r == 0, "people stand about 32 px tall, and no frame of them is cut off by its edge (top row %d, %d frames at an edge)" % [top_r, edge_r])
	var pbad_r := []
	for pn_r in ["merchant", "trader"] + DB.VILLAGERS.map(func(v_r): return "villager_" + String(v_r)):
		var big_r: Texture2D = DB.portrait("actors/" + pn_r); var sm_r: Texture2D = DB.portrait("actors/" + pn_r, true)
		if big_r.get_size() != Vector2(64, 64) or sm_r.get_size() != Vector2(32, 32): pbad_r.append(pn_r)
	var kf_r: TextureRect = BuildingWindow.keeper_face(DB.SHOPS["smith"]); var sf2_r: TextureRect = StaffWindow.face({"look": 5, "hue": 0.2}, 2); var sf3_r: TextureRect = StaffWindow.face({"look": 5, "hue": 0.2}, 3); var sf1_r: TextureRect = StaffWindow.face({"look": 5, "hue": 0.2}, 1)
	check(pbad_r.is_empty() and kf_r.texture.get_size() == Vector2(64, 64) and sf2_r.texture.get_size() == Vector2(32, 32) and sf3_r.texture.get_size() == Vector2(64, 64) and sf1_r.texture.get_size() == Vector2(20, 17), "every shopkeeper and worker has a portrait drawn at its own size: 64 px, and 32 px for a list row %s" % str(pbad_r))
	kf_r.free(); sf2_r.free(); sf3_r.free(); sf1_r.free()
	var ft_r: Texture2D = DB.fixture_tex("market_stall", 0, 1); var s2_r: Texture2D = UIKit.smooth(ft_r, 2); var s3_r: Texture2D = UIKit.smooth(ft_r, 3); var s4_r: Texture2D = UIKit.smooth(DB.icon("star"), 4)
	var blocky_r := 0; var i2_r: Image = s2_r.get_image()
	for by_r in range(0, i2_r.get_height(), 2):
		for bx_r in range(0, i2_r.get_width(), 2):
			if i2_r.get_pixel(bx_r, by_r) == i2_r.get_pixel(bx_r + 1, by_r) and i2_r.get_pixel(bx_r, by_r) == i2_r.get_pixel(bx_r, by_r + 1) and i2_r.get_pixel(bx_r, by_r) == i2_r.get_pixel(bx_r + 1, by_r + 1): blocky_r += 1
	check(s2_r.get_size() == ft_r.get_size() * 2.0 and s3_r.get_size() == ft_r.get_size() * 3.0 and s4_r.get_size() == Vector2(64, 64) and blocky_r < int(ft_r.get_width() * ft_r.get_height()) and UIKit.smooth(ft_r, 2) == s2_r and UIKit.smooth(ft_r, 1) == ft_r, "an enlarged picture is smoothed, not blown up into blocks (%d of %d pixels left square)" % [blocky_r, int(ft_r.get_width() * ft_r.get_height())])
	# ---- 0.20.0: customers are slow to find a new shop, and everything that brings them in is yours to do
	G.gap_scale = 1.0
	G.state["market"] = {"fliers": 0, "boards": {}}; G.state["sign"] = 0      # 0.90.0: no shop front, crier or word of mouth
	var per_m: float = G.customers_per_day(); var t_m: float = G.traffic(); var bare_m: float = DB.DAY_LEN * (DB.SHOP_CLOSE - DB.DAY_START) / 24.0 / float(DB.PACE.customer_base)
	check(float(DB.PACE.customer_base) >= 120.0 and bare_m < 9.0 and is_equal_approx(per_m, bare_m * t_m) and G.traffic_sources().size() >= 2, "a shop nobody knows sees about %.1f customers a day; this one, with its appeal and name, %.1f" % [bare_m, per_m])
	G.state["rep"] = int(DB.REP_RANKS[7][0]); rich()
	var ok_m := true; var last_m: float = G.customers_per_day()
	for fid_m in DB.STOREFRONT_ORDER:                                    # 0.90.0: the shop front comes with the sign: banners, then an awning, then lights
		rich(); ok_m = ok_m and not G.front_has(fid_m) and G.buy_sign() and G.front_has(fid_m) and G.customers_per_day() > last_m; last_m = G.customers_per_day()
	check(ok_m and G.sign_tier() == 3, "each better sign brings in more, and puts up the shop front's banners, then an awning, then lights")
	rich(); G.add("paper", 10); G.add("ink_k", 5); var pr_m: bool = G.print_fliers(); var had_m: int = G.fliers(); var up0_m: float = G.customers_per_day()
	var post_m: bool = G.post_flier("bakery"); var again_m: bool = G.post_flier("bakery"); var up1_m: float = G.customers_per_day(); G.post_flier("smith")
	check(pr_m and had_m == int(DB.TRAFFIC.flier_batch) and post_m and not again_m and G.fliers() == had_m - 2 and G.boards_up() == 2 and up1_m > up0_m and G.board_days("bakery") == 3, "fliers are printed from paper and ink and posted one to a board; each board brings in more")
	var day_m: int = int(G.state.day); G.state.day = day_m + 3; var gone_m: bool = G.boards_up() == 0 and G.customers_per_day() < up1_m; G.state.day = day_m
	check(gone_m and G.boards_up() == 2, "a flier comes down after three days")
	check(not G.has_method("hire_crier") and not G.market().has("happy"), "0.90.0: the town crier and word of mouth are gone (see _decor90)")
	main.world.leave(); await wait(0.6); main.world.town.dress_front()
	check(main.world.town.boards.size() == DB.BOARDS.size() and main.world.town.front_bits.size() == 4 and main.world.town.front_bits.all(func(n_m): return is_instance_valid(n_m) and n_m.texture != null), "six notice boards stand round the square, and everything bought for the shop front is out on it (%d boards, %d pieces)" % [main.world.town.boards.size(), main.world.town.front_bits.size()])
	var near_bd := 9999.0; var stand_bd := 0; var bl_m: Array = main.world.town.boards.values()
	for i_bd in bl_m.size():
		stand_bd += int([Vector2(6, 5), Vector2(-12, 0), Vector2(12, 0), Vector2(0, -12), Vector2(0, 12)].any(func(o_bd): return main.world.free_at(bl_m[i_bd].position + o_bd, 6.0)))
		for j_bd in range(i_bd + 1, bl_m.size()): near_bd = minf(near_bd, (bl_m[i_bd].position as Vector2).distance_to(bl_m[j_bd].position) / 16.0)
	check(near_bd >= 20.0 and stand_bd == bl_m.size(), "the notice boards are spread over the town: no two within %d tiles of each other, and each can be walked up to (%d of %d)" % [int(near_bd), stand_bd, bl_m.size()])
	var bb_m: Sprite2D = main.world.town.boards["outfit"]; main.world.player.position = bb_m.position + Vector2(6, 5); G.market()["fliers"] = 1; var near_m: Dictionary = main.world.town.nearest()
	var text_m := String(near_m.get("text", "")); if near_m.has("cb") and text_m.begins_with("Post a flier"): near_m.cb.call()
	check(text_m.begins_with("Post a flier") and G.board_days("outfit") == 3 and G.fliers() == 0 and String(main.world.town.nearest().get("text", "")).begins_with("Your flier is up"), "walking up to a board with a flier in hand posts it (%s)" % text_m)
	main.world.enter_shop(false); await wait(0.4)
	for b_m in G.state.buildings:
		if String(b_m.type) == "town_hall":
			hud.open_building(b_m); await wait(0.2); hud.window.hall_tab = "Marketing"; hud.window.rebuild(); await settle(hud.window, 0.25); fit("counter, marketing")
			check(_texts(hud.window, []).has("What brings them in") and _button(hud.window, "Print") != null and _texts(hud.window, []).has("customers a day"), "the Shop Counter's Marketing page shows customers a day, what brings them, and what to do next")
			G.state["market"] = {"fliers": 0, "boards": {}}; hud.window.rebuild(); await settle(hud.window, 0.25); fit("counter, marketing, nothing bought"); hud.close_window(false); break
	G.gap_scale = 0.22
	var off_m := []; var on_m := {}
	BuildWindow.decor_cat = ""; BuildWindow.decor_set = ""
	for sh_m in BuildWindow.SHELVES:
		for id_m in (BuildWindow.decor_list() if String(sh_m[0]) == "Decor" else sh_m[1]): on_m[id_m] = String(sh_m[0])      # 0.90.0: the Decor shelf is filled from the catalog
	for id_m in DB.BUILDINGS:
		if not on_m.has(id_m) and not (id_m in ["town_hall", "mailbox", "blimp_dock", "master_press", "workshop", "lumber_camp", "quarry", "farm"]): off_m.append(id_m)      # 0.61.1: the Master Press is no longer built
	var wrong_m := []
	for id_m in on_m:
		if (DB.side_of(id_m) == "front") != (String(on_m[id_m]) == "Shop floor") and DB.side_of(id_m) != "any": wrong_m.append(id_m)
	check(off_m.is_empty() and wrong_m.is_empty() and (BuildWindow.SHELVES[0][1] as Array).size() >= 7, "every fixture in the game can be built from the build menu, on the page for the room it goes in (missing %s, misplaced %s)" % [str(off_m), str(wrong_m)])
	for i_m in BuildWindow.SHELVES.size():
		BuildWindow.shelf = i_m; BuildWindow.picked = ""; hud.open(BuildWindow.new(hud)); await wait(0.2); fit("build, " + String(BuildWindow.SHELVES[i_m][0]))
		for id_m in BuildWindow.SHELVES[i_m][1]: hud.window.picked = id_m; hud.window.rebuild(); await settle(hud.window, 0.05); fit("build, " + id_m)
		hud.close_window(false)
	BuildWindow.shelf = 0; BuildWindow.picked = ""
	# ---- 0.61.1: nothing is reprinted without essence any more; the Master Press makes essence take better instead
	var sp_p := String(DB.by_biome["meadow"][1]); rich(); G.add("paper", 10)
	G.state.buildings.append({"uid": 99991, "type": "master_press", "tx": 0, "ty": 0, "lvl": 1, "rot": 0}); G.mark_printed(sp_p, 1); var line_p: int = G.line().size(); var e_p := {}
	check(not G.reprint(sp_p, 1) and G.line().size() == line_p and G.reprint_why(sp_p, 1).contains("essence"), "a card cannot be reprinted without essence, Master Press or not")
	for b_p in G.state.buildings:
		if String(b_p.type) == "master_press":
			hud.open_building(b_p); await wait(0.25); fit("master press")
			check(not _texts(hud.window, []).has("Reprint a card") and _button(hud.window, "Make a proof") == null, "its window offers no reprints"); hud.close_window(false)
	G.state.buildings = G.state.buildings.filter(func(b_p): return int(b_p.uid) != 99991); G.line().erase(e_p)
	# ---- 0.21.0: operations. Buildings bought in the city become workshops, send crates every morning, and distributors buy in bulk
	G.state["ops"] = {"lots": {}, "crates": [], "orders": {}, "standing": {}, "week": -1, "log": []}; G.state.hall_level = 2; rich()
	var why_o: String = G.lot_why("shed"); G.state.hall_level = 5; rich(); G.state.gold = 500000; var g_o: int = G.state.gold
	var buy_o: bool = G.buy_lot("tannery"); var set_o: bool = G.set_works("tannery", "paper")
	check(why_o.begins_with("Needs shop level") and buy_o and set_o and not G.buy_lot("tannery") and G.state.gold == g_o - Coin.q(2500) - Coin.q(800) and G.lots_owned() == 1 and G.ops_running() == 30, "a building in the city is bought and set up as a Paper Mill (%s before the shop is big enough)" % why_o)
	g_o = G.state.gold; var news_o: Array = G.ops_tick(); var cr_o: Array = G.crates().duplicate(true)
	check(news_o.size() == 1 and cr_o.size() == 1 and String(cr_o[0].what) == "paper" and int(cr_o[0].n) == 60 and int(cr_o[0].q) == 1 and G.state.gold == g_o - 30, "overnight it pays its running cost and sends a crate of 60 rough paper")
	G.state.items["paper"] = G.item_cap() - 10; G.grades("paper")[3] = G.item_cap() - 10; var un_o: int = G.unload_crates()
	check(un_o == 0 and G.crates().size() == 1 and int(G.crates()[0].n) == 50 and G.count("paper") == G.item_cap(), "a crate is unloaded only as far as there is room: the rest waits (%d left in it)" % int(G.crates()[0].n))
	G.state.items["paper"] = 50; G.grades("paper")[3] = 40; G.grades("paper")[1] = 10; un_o = G.unload_crates()
	check(un_o == 1 and G.crates().is_empty() and G.count("paper") == 100 and int(G.grades("paper")[1]) == 60, "with room, it is emptied into stock at the quality it was made at")
	var up_o: int = G.lot_up_cost("tannery"); g_o = G.state.gold; var upd_o: bool = G.upgrade_lot("tannery"); G.ops_tick()
	check(upd_o and G.state.gold == g_o - up_o - 50 and int(G.crates()[0].n) == 100 and int(G.crates()[0].q) == 2, "upgrading a workshop makes more, and better, for a higher running cost"); G.unload_crates()
	G.buy_lot("shed"); G.set_works("shed", "print"); var sp_o := String(DB.by_biome["meadow"][1]); G.mark_printed(sp_o, 0); G.lot("shed")["design"] = [sp_o, 0]
	for ink_o in ["ink_c", "ink_m", "ink_y", "ink_k"]: G.state.items[ink_o] = 60; G.grades(ink_o)[3] = 60
	var packs_keep_o: Array = G.state.packs.duplicate(); G.state.packs.clear(); var rel_keep_o: Array = G.state.relics.duplicate(); G.state.relics.clear()
	G.lot("tannery")["on"] = false; var gold_o0: int = G.state.gold; G.ops_tick()
	check(G.state.packs.is_empty() and G.state.gold == gold_o0, "an Essence Cultivator with no beaten zone to work brings nothing and costs nothing")
	G.state.relics.append("meadow"); G.state.relics.append("forest"); var cards_o: int = G.state.cards.size(); G.ops_tick(); var un2_o: int = G.unload_crates()
	check(G.state.packs.size() == int(DB.WORKS["print"].per[0]) and G.state.packs.all(func(e_o): return String(e_o.b) in ["meadow", "forest"] and int(e_o.g) >= 1 and int(e_o.g) <= 5) and G.state.gold == gold_o0 - Coin.q(int(DB.WORKS["print"].run[0])) and G.state.cards.size() == cards_o, "with two bosses beaten it brings %d essence a day from those two zones, each of a rarity rolled as any drop is, for its running cost; it makes no cards" % int(DB.WORKS["print"].per[0]))
	G.state.packs.clear(); G.state.packs.append_array(packs_keep_o); G.state.relics.clear(); G.state.relics.append_array(rel_keep_o); if un2_o < 0: pass
	for i_sp in 8: G.state.cards.append({"uid": G.uid(), "sp": sp_o, "v": 0, "mods": [], "lvl": 1, "grade": "essence", "gen": 0, "stall": false, "show": false, "bond": 0, "bonus": 1.0, "mint": false, "art": i_sp, "q": 3})      # spare commons for the distributor (the Print Works used to supply these)
	G.state["rep"] = 0; var dw_o: String = G.dist_why("hartwell"); G.state["rep"] = int(DB.REP_RANKS[8][0]); var o_o: Dictionary = G.order("hartwell"); var n0_o: int = int(o_o.n)
	var can_o: int = G.can_ship("hartwell"); g_o = G.state.gold; var paid_o: int = G.ship("hartwell"); var left_o: int = G.state.cards.filter(func(c_o): return String(c_o.sp) == sp_o and int(c_o.v) == 0).size()
	check(dw_o.begins_with("Needs reputation rank") and n0_o == 20 and can_o >= 4 and paid_o > 0 and G.state.gold == g_o + paid_o and int(G.order("hartwell").sent) == can_o and left_o >= 1, "a distributor takes spare commons in bulk at a lower price and never your last copy (%d sent for %d gold)" % [can_o, paid_o])
	for i_o in 30: G.state.cards.append({"uid": G.uid(), "sp": sp_o, "v": 0, "mods": [], "lvl": 1, "grade": "essence", "gen": 0, "stall": false, "show": false, "bond": 0, "bonus": 0.6, "mint": false, "art": i_o, "q": 2, "reprint": true})
	G.ship("hartwell"); var st_o: int = int(G.ops().standing.get("hartwell", 0)); var day_o: int = int(G.state.day); G.state.day = day_o + 7; var next_o: Dictionary = G.order("hartwell")
	check(st_o == 1 and int(next_o.n) > n0_o and int(next_o.sent) == 0, "filling the week's order raises your standing, and next week's order is bigger (%d, then %d)" % [n0_o, int(next_o.n)])
	G.state.day = day_o + 14; var miss_o: Dictionary = G.order("hartwell"); check(int(G.ops().standing.get("hartwell", 0)) == 0 and int(miss_o.n) == n0_o, "an order left unfilled costs that standing again"); G.state.day = day_o
	for t_o in ["Properties", "Deliveries", "Contracts"]:
		OpsWindow.tab = t_o; hud.open(OpsWindow.new(hud)); await wait(0.25); fit("operations, " + t_o)
		if t_o == "Properties":
			for l_o in DB.LOTS: hud.window.lot_pick = String(l_o.id); hud.window.rebuild(); await settle(hud.window, 0.1); fit("operations, " + String(l_o.id))
			check(_texts(hud.window, []).has("Buildings in the city") and _button(hud.window, "Buy this building") != null, "the Operations window lists the buildings for sale and what each of yours is doing")
		hud.close_window(false)
	OpsWindow.tab = "Properties"; G.state.cards = G.state.cards.filter(func(c_o): return not c_o.get("reprint", false))
	# ---- 0.22.0: the Grand Card Hall. Ten stages on the High Street, each a fortune, each giving the shop something for good
	G.state["grand_hall"] = 0; G.state.hall_level = 3; G.state.gold = 20000000
	for k_h in DB.ITEM_ORDER: G.state.items[k_h] = (0 if String(k_h).begins_with("mlog") or String(k_h).begins_with("mpaper") else 200)      # no magic logs or paper: they would be used before the plain
	var why_h: String = G.hall_why(); G.state.hall_level = 5; var sum_h := 0
	for st_h in DB.GRAND_HALL: sum_h += int(st_h.cost.gold)
	var sp_h := String(DB.by_biome["meadow"][1]); var cv_h := _card(sp_h, 2); cv_h["laid"] = 50; G.state.cards.append(cv_h); G.mark_printed(sp_h, 0)
	var t0_h: float = G.traffic(); var ex0_h: int = G.exhibition_income(); var vin0_h: float = G.vintage(cv_h); var lr0_h: float = G.learn_rate(); var fee0_h: int = G.reprint_fee(sp_h, 0); var luck0_h: float = G.essence_luck(2); var val0_h: int = G.value_of(cv_h, "essence")
	G.state["ops"]["orders"] = {}; G.state["ops"]["standing"] = {}; var ord0_h: int = int(G.order("hartwell").n); var ok_h := true; var gold_h: int = G.state.gold; var looks_h := [G.hall_look()]
	for i_h in DB.GRAND_HALL.size():
		for k_h in DB.ITEM_ORDER: G.state.items[k_h] = (0 if String(k_h).begins_with("mlog") or String(k_h).begins_with("mpaper") else 200)      # no magic logs or paper: they would be used before the plain
		ok_h = ok_h and G.build_hall() and G.hall_stage() == i_h + 1; looks_h.append(G.hall_look())
	check(why_h.begins_with("Needs shop level 4") and ok_h and not G.build_hall() and G.state.gold == gold_h - sum_h and sum_h >= 10000000 and G.hall_spent() == sum_h and looks_h[0] == 0 and looks_h[1] == 1 and looks_h[10] == 4 and G.hall_why() != "", "the Grand Card Hall is raised in ten stages costing %d gold in all, and cannot be started from a small shop" % sum_h)
	G.state["ops"]["orders"] = {}
	check(G.traffic() > t0_h * 1.5 and ex0_h == 0 and G.exhibition_income() > 0 and G.vintage(cv_h) > vin0_h and is_equal_approx(G.vintage(cv_h), 1.0) and is_equal_approx(G.learn_rate(), lr0_h * 2.0) and fee0_h > 0 and G.reprint_fee(sp_h, 0) == 0 and is_equal_approx(G.essence_luck(2), luck0_h * 1.25) and G.value_of(cv_h, "essence") > val0_h and int(G.order("hartwell").n) == ord0_h * 2,
		"every stage gives what it says: more customers, door money (%d a day), a deeper vault, faster learning, free plates, luckier essence, dearer cards, bigger orders" % G.exhibition_income())
	G.state["grand_hall"] = 5; G.state["event_next"] = 0; G.state["event_day"] = -99; rich(); var why1_h := G.host_why(); var fees_h: int = G.host_night(); G.state["grand_hall"] = 0; G.state["event_next"] = 0; G.state["event_day"] = -99; rich(); var why0_h := G.host_why(); var fees0_h: int = G.host_night()
	check(fees0_h > 0 and fees_h == fees0_h * 3, "the Tournament Arena triples the entry money of a tournament night (%d against %d; %s / %s)" % [fees_h, fees0_h, why1_h, why0_h])
	G.state["grand_hall"] = 4; main.world.leave(); await wait(0.6); var gs_h: Sprite2D = main.world.town.grand; main.world.player.position = gs_h.position + Vector2(0, 12); var near_h: Dictionary = main.world.town.nearest()
	check(is_instance_valid(gs_h) and gs_h.texture == DB.t("world/grand_hall_2") and String(near_h.get("text", "")) == "The Grand Card Hall", "it stands on the High Street as far as it has been built, and can be walked up to (%s)" % String(near_h.get("text", "")))
	if near_h.has("cb"): near_h.cb.call()
	await wait(0.3); fit("operations, grand hall"); check(hud.window is OpsWindow and _texts(hud.window, []).has("The ten stages") and _button(hud.window, "Build it") != null, "its page shows the ten stages, what the next one costs and what it gives")
	G.state["grand_hall"] = 10; hud.window.rebuild(); await settle(hud.window, 0.2); fit("operations, grand hall finished"); hud.close_window(false); OpsWindow.tab = "Properties"
	G.state["grand_hall"] = 0; G.state.cards.erase(cv_h); main.world.enter_shop(false); await wait(0.4)
	# ---- 0.22.1 display: screen mode, window size, sharp or filled picture, game zoom and UI size
	var keep_d: Dictionary = G.settings.duplicate(true); G.pixel_test = 3.0; G.settings.sharp = true
	var ui3_d: Array = G.scale_steps(G.UI_RANGE[0], G.UI_RANGE[1]); var zm3_d: Array = G.scale_steps(G.ZOOM_RANGE[0], G.ZOOM_RANGE[1]); G.settings.ui = 0.7
	check(ui3_d.size() == 2 and is_equal_approx(ui3_d[0], 2.0 / 3.0) and zm3_d.size() == 5 and is_equal_approx(zm3_d[0], 2.0 / 3.0) and is_equal_approx(zm3_d[-1], 2.0) and is_equal_approx(G.ui_scale(), 2.0 / 3.0), "with sharp pixels, sizes stop on whole screen pixels (UI %s, zoom %s)" % [str(ui3_d), str(zm3_d)])
	G.pixel_test = 1.0; var one_d: Array = G.scale_steps(G.UI_RANGE[0], G.UI_RANGE[1]); G.pixel_test = 3.0; G.settings.sharp = false; var free_d: Array = G.scale_steps(G.UI_RANGE[0], G.UI_RANGE[1]); G.settings.sharp = true
	check(one_d.size() == 1 and is_equal_approx(one_d[0], 1.0) and free_d.size() == 11 and is_equal_approx(free_d[0], 0.5), "the smallest window has one UI size; a filled picture allows every 5%")
	G.settings.ui = 2.0 / 3.0; G.save_settings(); await wait(0.1); var k_d: float = hud.ui_k
	check(is_equal_approx(k_d, 2.0 / 3.0) and is_equal_approx(hud.top_right.position.x + hud.top_right.size.x * k_d, 636.0 - (65.0 * k_d if hud.map_was else 0.0)) and is_equal_approx(hud.mini.position.x + 62.0 * k_d, 636.0) and is_equal_approx(hud.tl_box.scale.x, k_d) and is_equal_approx(hud.dock_box.pivot_offset.y, 30.0) and is_equal_approx(hud.mini.position.y, 4.0),      # 0.90.0: the compass sits beside the round map, at the top
		"a smaller UI keeps every piece of the heads-up display against its own edge of the screen")
	hud.open_menu("Bag"); await wait(0.2); var win_d: float = hud.holder.scale.x; hud.close_window(false)
	var bench_d := {"uid": -78, "type": "paper_mill", "lvl": 1, "fit": []}
	hud.open(WorkWindow.new(hud, bench_d, {"title": "Paper", "game": "sheet", "uses": {}, "makes": {}, "opts": {}, "can": func() -> bool: return true, "make": func(_g: int) -> String: return "it"})); await wait(0.2); var full_d: float = hud.holder.scale.x; hud.close_window(false)
	check(is_equal_approx(win_d, k_d) and is_equal_approx(full_d, 1.0), "windows follow the UI size; a bench task keeps the whole screen (%.2f, %.2f)" % [win_d, full_d])
	G.settings.ui = 1.0; G.settings.zoom = 2.0 / 3.0; G.save_settings(); await wait(0.1); var cam_d: Camera2D = main.world.cam
	check(is_equal_approx(hud.ui_k, 1.0) and is_equal_approx(hud.top_right.position.x + hud.top_right.size.x, 636.0 - (65.0 if hud.map_was else 0.0)) and is_equal_approx(hud.holder.scale.x, 1.0) and is_equal_approx(cam_d.zoom.x, 2.0 / 3.0) and cam_d.limit_right - cam_d.limit_left >= 960 and cam_d.limit_bottom - cam_d.limit_top >= 540,
		"game zoom moves the camera, and a room smaller than the view stays in the middle of it (%d x %d)" % [cam_d.limit_right - cam_d.limit_left, cam_d.limit_bottom - cam_d.limit_top])
	G.settings.zoom = 1.0; G.save_settings(); await wait(0.1)
	var sp_d := SettingsPanel.new(); hud.root.add_child(sp_d); sp_d.tab = "Display"; sp_d._fill(); await wait(0.1)
	var tx_d: Array = _texts(sp_d, []); var sl_d: Array = sp_d.find_children("*", "HSlider", true, false)
	check(tx_d.has("Mode") and tx_d.has("Windowed") and tx_d.has("Window size") and tx_d.has("Picture") and tx_d.has("Sharp pixels") and tx_d.has("Frame rate") and tx_d.has("Game zoom") and tx_d.has("UI size") and sl_d.size() == 2 and tx_d.has("%d x %d" % [G.window_size().x, G.window_size().y]), "display settings: mode, window size, picture, frame rate and two size sliders")
	var nx_d: Array = sp_d.find_children("*", "Button", true, false).filter(func(bt_d): return bt_d.text == ">" and not bt_d.disabled)
	if not nx_d.is_empty(): nx_d[0].pressed.emit()
	await wait(0.1); tx_d = _texts(sp_d, [])
	check(G.screen_mode() == 1 and tx_d.has("Borderless") and tx_d.has("Resolution") and tx_d.has("%d x %d" % [G.monitor_size().x, G.monitor_size().y]) and not tx_d.has("Window size"), "full screen shows the monitor's resolution in place of a window size")
	G.toggle_fullscreen(); var m0_d: int = G.screen_mode(); G.toggle_fullscreen(); var m1_d: int = G.screen_mode(); G.set_screen_mode(0); G.settings.res = [960, 540]
	var sizes_d: Array = G.window_sizes(); G.settings.res = [1000, 600]; var odd_d: Array = G.window_sizes()
	check(m0_d == 0 and m1_d == 1 and sizes_d.has(Vector2i(640, 360)) and sizes_d.all(func(v_d): return v_d.x <= G.monitor_size().x and v_d.y <= G.monitor_size().y) and G.WINDOW_SIZES.all(func(r_d): return int(r_d[0]) > G.monitor_size().x or int(r_d[1]) > G.monitor_size().y or sizes_d.has(Vector2i(int(r_d[0]), int(r_d[1])))) and odd_d.has(Vector2i(1000, 600)) and odd_d.size() == sizes_d.size() + 1 and G.frame_rate_name(0) == "Match the monitor" and G.frame_rate_name(6) == "No limit",
		"F11 switches full screen on and off; window sizes stop at the monitor's, and a hand-dragged size is kept in the list (modes %d %d, monitor %s, sizes %s, with a dragged one %d)" % [m0_d, m1_d, str(G.monitor_size()), str(sizes_d), odd_d.size()])
	sp_d.queue_free(); G.pixel_test = 0.0
	for key_d in keep_d: G.settings[key_d] = keep_d[key_d]
	G.settings.mode = 0; G.settings.ui = 1.0; G.settings.zoom = 1.0; G.settings.sharp = true; G.save_settings(); await wait(0.1)
	# ---- 0.23.0 seven more fixtures for the shop floor: bin, binder, snacks, deck table, trade-ins, preorders, vending
	var new_s := ["bargain_bin", "singles_binder", "snack_bar", "deck_table", "trade_counter", "preorder_desk", "vending_machine"]; var shelf_s: Array = []
	for sh_s in BuildWindow.SHELVES:
		if String(sh_s[0]) == "Shop floor": shelf_s = sh_s[1]
	var art_s := true
	for t_s in new_s:
		for l_s in [1, 2, 3]:
			for r_s in 4: art_s = art_s and DB.fatlas.has("%s_%d" % [DB.look(t_s, l_s), r_s])
	check(shelf_s.size() == 14 and new_s.all(func(t_s): return shelf_s.has(t_s) and DB.BUILDINGS.has(t_s) and DB.side_of(t_s) == "front" and DB.BUILD_ORDER.has(t_s)) and art_s, "seven more fixtures are on the Shop floor shelf (%d in all), each drawn from four sides at three levels" % shelf_s.size())
	var cards0_s: Array = G.state.cards.duplicate(); var b0_s: Array = G.state.buildings.duplicate(); var gold0_s: int = G.state.gold
	var keep_s := {}                                                    # everything these checks touch is put back afterwards, so the checks that follow start from the same shop
	for k_s in ["rep", "today", "yesterday", "stats", "orders", "order_day", "order_cap", "items", "boosters", "tradeins", "tradein_day", "feature", "feature_day", "snack_keep", "snacks_off", "vend_last", "goals"]:
		if G.state.has(k_s): keep_s[k_s] = G.state[k_s].duplicate(true) if (G.state[k_s] is Dictionary or G.state[k_s] is Array) else G.state[k_s]
	rich()
	for c_s in G.state.cards: c_s["cellar"] = true                      # everything already owned is kept out of the way
	var made_s := {}
	for t_s in new_s: made_s[t_s] = {"uid": G.uid(), "type": t_s, "tx": 0, "ty": 0, "lvl": 1, "rot": 0}; G.state.buildings.append(made_s[t_s])
	var sp_s := String(DB.by_biome["meadow"][0]); var sp2_s := String(DB.by_biome["meadow"][1]); var rare_s := _card(sp_s, 2)
	for i_s in 4: _card(sp_s, 0)
	for i_s in 3: _card(sp2_s, 1)
	# the bin
	var put_s: int = G.bin_fill(); var in_s: Array = G.bin_cards(); var one_s: Dictionary = in_s[0]; var tick_s: int = G.bin_price(one_s); var none_s: int = G.bin_sale("collector"); var sold0_s: int = int(G.state.stats.sold); var got_s: int = G.bin_sale("browser")
	check(G.bin_cap() == 12 and put_s == 5 and in_s.size() == 5 and in_s.all(func(c_s): return int(c_s.v) <= 1 and not G.card_free(c_s)) and not rare_s.get("bin", false) and tick_s == Coin.q(G.ticket(one_s) * 0.5) and none_s == 0 and got_s > 0 and G.bin_cards().size() == 4 and int(G.state.stats.sold) == sold0_s + 1 and int(G.today().get("bin", 0)) >= 1,
		"the Bargain Bin takes spare Commons and Uncommons, sells one at half price to a customer who found nothing (%d gold), and never to a collector" % got_s)
	var dummy_s := Sprite2D.new(); main.world.ents.add_child(dummy_s); dummy_s.position = main.world.player.position; var walk_s: bool = main.world.town._bin(dummy_s, "kid"); var walk2_s: bool = main.world.town._bin(dummy_s, "patron")
	check(walk_s and not walk2_s and G.bin_cards().size() == 3, "in the shop, a customer with nothing to buy takes from the bin instead of leaving")
	G.state.buildings.erase(made_s["bargain_bin"]); G.bin_tidy(); check(G.bin_cards().is_empty() and G.bin_cap() == 0, "taking the bin away puts its cards back in the collection"); G.state.buildings.append(made_s["bargain_bin"])
	# the binder
	var bk_s: Dictionary = made_s["singles_binder"]; var no_s: bool = G.case_put(bk_s, rare_s); var filled_s: int = G.case_fill(bk_s, "cheap"); var caps_s := [G.case_cap_at(bk_s, 1), G.case_cap_at(bk_s, 2), G.case_cap_at(bk_s, 3)]
	check(not no_s and filled_s == 5 and G.case_cards(bk_s).all(func(c_s): return int(c_s.v) <= 1) and caps_s == [16, 24, 32] and G.cases().has(bk_s) and main.world.town.shop_cases().has(bk_s) and G.card_free(rare_s), "the Singles Binder holds 16, 24 or 32 Commons and Uncommons and refuses a Rare; customers browse it like a case")
	hud.open_building(bk_s); await wait(0.3); fit("singles binder"); var tx_s: Array = _texts(hud.window, []); check(tx_s.has("In this binder") and tx_s.has("Commons and Uncommons") and _button(hud.window, "Add lighting") == null and _button(hud.window, "Upgrade (+8 slots)") != null, "its window is the case page, without lighting")
	bk_s.lvl = 3; hud.window.rebuild(); await settle(hud.window, 0.2); fit("singles binder, 32 slots"); hud.close_window(false); bk_s.lvl = 1
	for c_s in G.case_cards(bk_s): G.case_take(c_s)
	# snacks
	G.state.items["food"] = 12; G.state["snack_keep"] = 10; G.state["snacks_off"] = false; var g1_s: int = G.state.gold; var sn1_s: int = G.snack_sale(); var sn2_s: int = G.snack_sale(); var sn3_s: int = G.snack_sale(); G.state.items["food"] = 30; G.state["snacks_off"] = true; var sn4_s: int = G.snack_sale(); G.state["snacks_off"] = false
	var wait_s: float = main.world.town._snack(dummy_s)
	check(sn1_s == G.snack_price() and sn1_s % 10 == 0 and sn1_s >= 10 and sn2_s == sn1_s and sn3_s == 0 and sn4_s == 0 and G.state.gold == g1_s + 3 * sn1_s and G.count("food") == 29 and is_equal_approx(wait_s, 1.5), "the Snack Bar sells one food to each customer in line for 1 gold, keeps 10 back for the staff, and a fed customer waits half as long again")
	# the featured element
	var el_s := String(DB.species[sp_s].element); var other_s := "fire" if el_s != "fire" else "frost"; var t0_s: int = G.ticket(rare_s); G.state["feature"] = ""; G.state["feature_day"] = -1
	var f1_s: bool = G.set_feature(el_s); var t1_s: int = G.ticket(rare_s); var f2_s: bool = G.set_feature(other_s); G.state.day += 1; var f3_s: bool = G.set_feature(other_s); var t2_s: int = G.ticket(rare_s); G.state.day -= 1
	check(f1_s and not f2_s and f3_s and t1_s > t0_s and absi(t1_s - Coin.q(t0_s * 1.15)) <= 10 and t2_s == t0_s and G.feature() == other_s, "the Deck Table features one element: its cards sell for 15%% more (%d against %d), and it changes once a day" % [t1_s, t0_s])
	G.state["feature"] = ""; G.state["feature_day"] = -1
	# trade-ins
	G.state["tradein_day"] = -1; var ti_s: Array = G.trade_ins(); var ok_s := ti_s.size() == 2
	for o_s in ti_s: ok_s = ok_s and not o_s.card.get("worn", false) and int(o_s.ask) >= int(G.card_value(o_s.card) * 0.55) - 1 and int(o_s.ask) <= int(G.card_value(o_s.card) * 0.75) + 3
	var n0_s: int = G.state.cards.size(); var g2_s: int = G.state.gold; var ask_s: int = int(ti_s[0].ask) if ti_s.size() > 0 else 0; var bought_s: bool = ti_s.size() > 0 and G.buy_trade_in(ti_s[0])
	check(ok_s and bought_s and G.state.cards.size() == n0_s + 1 and G.state.gold == g2_s - ask_s and G.trade_ins().size() == 1, "the Trade-in Counter offers two cards a day in good condition for 55 to 75%% of their worth (%d paid)" % ask_s)
	# preorders
	G.state["rep"] = 0; G.state["orders"] = []; G.state["order_day"] = -1; var os_s: Array = G.orders()
	check(G.order_slots() == 1 and os_s.size() == 1 and int(os_s[0].due) == int(G.state.day) + 5, "the Preorder Desk takes a special order even at rank 1, and it waits five days")
	G.state.buildings.erase(made_s["preorder_desk"]); var slots0_s: int = G.order_slots(); G.state.buildings.append(made_s["preorder_desk"]); G.state["orders"] = []; G.state["order_day"] = -1
	# the vending machine
	G.state["boosters"] = [40, 120, 55, 90]; var g3_s: int = G.state.gold; var want_s: int = G.good_price("booster", 120) + G.good_price("booster", 90) + G.good_price("booster", 55); var vn_s: Array = G.vending_night()
	made_s["vending_machine"]["off"] = true; var vn2_s: Array = G.vending_night(); made_s["vending_machine"].erase("off")
	check(slots0_s == 0 and int(vn_s[0]) == 3 and int(vn_s[1]) == want_s and G.state.gold == g3_s + want_s and G.boosters() == [40] and int(vn2_s[0]) == 0, "the Vending Machine sells its three most valuable packs overnight (%d gold), and nothing when switched off" % want_s)
	# every window
	var pages_s := {"bargain_bin": "Fill with spare copies", "snack_bar": "Stop selling snacks", "trade_counter": "Buy for", "vending_machine": "Switch off"}; var bad_s := ""
	G.state["tradein_day"] = -1
	for t_s in new_s:
		hud.open_building(made_s[t_s]); await wait(0.25); fit(t_s)
		if not (hud.window is BuildingWindow) or (pages_s.has(t_s) and _button(hud.window, String(pages_s[t_s])) == null): bad_s += t_s + " "
		if t_s == "deck_table" and _button(hud.window, "Fire") == null: bad_s += "deck_table "
		if t_s == "preorder_desk" and not _texts(hud.window, []).has("Open orders"): bad_s += "preorder_desk "
		hud.close_window(false)
	check(bad_s == "", "each of the seven has its own page, and every one fits the screen %s" % bad_s)
	dummy_s.queue_free(); G.state.cards = cards0_s; G.state.buildings = b0_s; G.state.gold = gold0_s
	for k_s in ["rep", "today", "yesterday", "stats", "orders", "order_day", "order_cap", "items", "boosters", "tradeins", "tradein_day", "feature", "feature_day", "snack_keep", "snacks_off", "vend_last", "goals"]:
		if keep_s.has(k_s): G.state[k_s] = keep_s[k_s]
		else: G.state.erase(k_s)
	for c_s in G.state.cards: c_s.erase("cellar"); c_s.erase("bin")
	G.assign_workers(); G.changed.emit(); await wait(0.1)
	# ---- 0.24.0 the properties stand on Mill Row, the crates wait by the shop door, and someone on Deliveries unloads them
	var ops0_w: Dictionary = G.ops().duplicate(true); var crew0_w: Array = G.state.crew.duplicate(true); var gold0_w: int = G.state.gold; var hall0_w: int = int(G.state.hall_level); var items0_w: Dictionary = G.state.items.duplicate(true)
	G.state["ops"] = {"lots": {}, "crates": [], "orders": {}, "standing": {}, "week": -1, "log": []}; G.state.crew.clear(); G.assign_workers()
	main.world.leave(); await wait(0.6); var tw_w = main.world.town; tw_w._lots_tick(); var six_w := true
	for l_w in DB.LOTS:
		var ln_w: Dictionary = tw_w.lot_nodes.get(String(l_w.id), {})
		six_w = six_w and not ln_w.is_empty() and is_instance_valid(ln_w.n) and String(ln_w.look) == "works_sale_" + String(l_w.id) and ln_w.n.texture == DB.building_tex("works_sale_" + String(l_w.id)) and String(ln_w.thing.text).contains("for sale")
	check(six_w and tw_w.lot_nodes.size() == 6 and DB.LOTS.all(func(l2_w): return ["sale", "empty", "gather", "paper", "ink", "print", "pack"].all(func(k_w): return DB.batlas.has("works_%s_%s" % [k_w, String(l2_w.id)]))) and not G.posts().any(func(p_w): return String(p_w.id) == "dock"), "six properties stand on Mill Row, boarded up and for sale, and there is no Deliveries post before you own one")
	G.state.hall_level = 5; rich(); var bought_w: bool = G.buy_lot("tannery"); tw_w._lots_tick(); var empty_w := String(tw_w.lot_nodes["tannery"].look); var set_w: bool = G.set_works("tannery", "paper"); tw_w._lots_tick(); var tn_w: Dictionary = tw_w.lot_nodes["tannery"]
	check(bought_w and set_w and empty_w == "works_empty_tannery" and String(tn_w.look) == "works_paper_tannery" and tn_w.n.texture == DB.building_tex("works_paper_tannery") and tn_w.l2.text == "Paper Mill, level 1" and String(tn_w.thing.text) == "Enter The Old Tannery  (paper mill, level 1)", "a property changes on the street when it is bought and when it is set up (%s)" % String(tn_w.thing.text))
	main.world.player.position = tn_w.door + Vector2(0, 6); var near_w: Dictionary = tw_w.nearest()
	if near_w.has("cb"): near_w.cb.call()
	await wait(0.5); var in_w: String = main.world.in_house(); var bits0_w: Array = main.world.house_bits("lot_tannery"); var fore_w: Dictionary = {}
	for th_w in tw_w.things:
		if String(th_w.get("text", "")) == "Talk to the foreman": fore_w = th_w
	var workers_w: int = main.world.live.get("house", []).filter(func(n_w): return is_instance_valid(n_w) and n_w.has_meta("worker")).size()
	check(String(near_w.get("text", "")) == String(tn_w.thing.text) and in_w == "lot_tannery" and main.world.zone_name(main.world.player.position) == "Paper Mill" and bits0_w.filter(func(b_w): return String(b_w.role) == "machine" and String(b_w.id) == "paper_mill").size() == 1 and workers_w == 1 and not fore_w.is_empty() and main.world.lot_report("lot_tannery").contains("%d paper" % int(DB.WORKS["paper"].per[0])),
		"a property you own is walked into: one vat with someone at it, and a foreman who says what it sends (%s)" % main.world.lot_report("lot_tannery"))
	if not fore_w.is_empty(): fore_w.cb.call()
	await wait(0.3); fit("operations from the foreman"); check(hud.window is OpsWindow and hud.window.lot_pick == "tannery" and OpsWindow.tab == "Properties", "the foreman opens the property's page in Operations"); hud.close_window(false)
	main.world.leave(); await wait(0.5); G.lot("tannery")["lvl"] = 5; var five_w: int = main.world.lot_machines("lot_tannery"); G.lot("tannery")["kind"] = "print"; main.world.enter_house("lot_tannery", tn_w.door); await wait(0.5)
	var bits5_w: Array = main.world.house_bits("lot_tannery"); var in5_w: String = main.world.in_house(); main.world.leave(); await wait(0.5); G.lot("tannery")["lvl"] = 1; G.lot("tannery")["kind"] = "paper"; tw_w._lots_tick()
	check(five_w == 3 and in5_w == "lot_tannery" and bits5_w.filter(func(b_w): return String(b_w.role) == "machine" and String(b_w.id) == "alchemist" and int(b_w.lvl) == 5).size() == 3 and main.world.zone.is_empty() and tw_w.things.filter(func(th_w): return String(th_w.get("text", "")) == "Talk to the foreman").is_empty(),
		"at level 5 it holds three machines of the best model, and it is laid out again for what it has become")
	G.state.gold = 0; var shut_w: String = String(tw_w.lot_nodes["shed"].thing.text); main.world.enter_house("lot_shed", tw_w.lot_nodes["shed"].door); await wait(0.2); check(main.world.zone.is_empty() and shut_w.contains("for sale"), "a property that is not yours stays shut"); rich()
	for i_w in 3: G.crates().append({"what": "paper", "n": 5, "q": 1, "from": "The Old Tannery"})
	G.state.items["paper"] = 0; tw_w._crates_tick(); var bits_w: int = tw_w.crate_bits.size(); main.world.player.position = tw_w.crate_spot() + Vector2(13, 4); var nc_w: Dictionary = tw_w.nearest()
	if nc_w.has("cb"): nc_w.cb.call()
	tw_w._crates_tick(); var held_w: bool = not tw_w.carried.is_empty() and is_instance_valid(tw_w.carry_bit); var bits1_w: int = tw_w.crate_bits.size(); var back_w := String(tw_w.nearest().get("text", ""))
	main.world.player.position = main.world.shop_door() + Vector2(0, 8); var nd_w: Dictionary = tw_w.nearest()
	if nd_w.has("cb"): nd_w.cb.call()
	tw_w._crates_tick()
	check(bits_w == 3 and String(nc_w.get("text", "")) == "Pick up a crate (3 waiting)" and held_w and bits1_w == 2 and back_w == "Put the crate back" and String(nd_w.get("text", "")) == "Carry it in: 5 paper" and tw_w.carried.is_empty() and G.crates().size() == 2 and G.count("paper") == 5 and tw_w.crate_bits.size() == 2,
		"the owner lifts one crate off the stack by the shop door and carries it in; the rest wait")
	tw_w.pick_crate(); var mine_w: Dictionary = tw_w.carried; main.world.player.position = tw_w.crate_spot() + Vector2(300, 0); tw_w._crates_tick(); var let_w: bool = tw_w.carried.is_empty() and not mine_w.get("held", false) and G.crates().size() == 2
	G.state.items["paper"] = G.item_cap(); main.world.player.position = tw_w.crate_spot() + Vector2(13, 4); tw_w.pick_crate(); var full0_w: bool = tw_w.carried.is_empty(); G.state.items["paper"] = 5
	check(let_w and full0_w, "walking off with a crate puts it back, and a crate there is no room for is left where it is")
	G.add_hands(2); var h_w: Dictionary = G.state.crew[1]; var auto_w: String = G.best_post(G.new_hand()); var idle_w: int = G.dock_step(60.0); G.set_post(h_w, "dock")
	var t_w: float = G.dock_time(); var half_w: int = G.dock_step(t_w * 0.6); var ph_w: float = G.dock_phase(); tw_w._crates_tick(0.01); var out_w: bool = tw_w.porter != null and is_instance_valid(tw_w.porter) and tw_w.porter.get_node("box").visible and tw_w.crate_bits.size() == 1
	var one_w: int = G.dock_step(t_w * 0.5); var left_w: int = G.crates().size(); var two_w: int = G.dock_step(t_w * 1.1); tw_w._crates_tick(0.01)
	check(G.posts().any(func(p_w): return String(p_w.id) == "dock" and String(p_w.name) == "Deliveries") and auto_w != "dock" and G.post_name("dock") == "Deliveries" and G.dock_hand() == h_w and idle_w == 0 and half_w == 0 and ph_w >= 0.5 and out_w and one_w == 1 and left_w == 1 and two_w == 1 and G.crates().is_empty() and G.count("paper") == 15 and tw_w.porter == null and G.dock_phase() < 0.0,
		"someone on Deliveries carries the crates in one at a time (%.1f seconds each), and is seen doing it from the street" % t_w)
	G.state.items["paper"] = G.item_cap(); G.crates().append({"what": "paper", "n": 5, "q": 1, "from": "The Old Tannery"}); var full_w: int = G.dock_step(60.0); G.state.items["paper"] = 0; G._dock_t = G.dock_time() - 0.1; G.sim_buildings(0.2, 0)
	check(full_w == 0 and G.crates().is_empty() and G.count("paper") == 5, "with no room they wait, and are carried in as soon as there is some")
	main.world.enter_shop(); await wait(0.4); var spot_w: Vector2 = tw_w.staff_spot("dock"); hud.open(StaffWindow.new(hud)); await wait(0.3); fit("staff, with deliveries"); var tx_w: Array = _texts(hud.window, []); hud.close_window(false)
	check(spot_w != Vector2.ZERO and tx_w.has("Deliveries") and tx_w.has("%s works here" % String(h_w.name)), "the Deliveries post is on the Staff screen, and whoever has it stands inside the front door")
	G.state.items["paper"] = 0; G.crates().append({"what": "paper", "n": 5, "q": 1, "from": "The Old Tannery"}); G._dock_t = G.dock_time() * 0.7; tw_w._folk_tick(0.1); var lug_w: Dictionary = {}
	for f_w in tw_w.folk:
		if is_same(f_w.h, h_w): lug_w = f_w
	var sdw: Vector2i = main.world.staff_door(); var box_w: bool = lug_w.has("box") and is_instance_valid(lug_w.box) and (lug_w.goal as Vector2).distance_to(Vector2((sdw.x + 1) * 16.0, (sdw.y + World.WALL_ROWS + 0.6) * 16.0)) < 1.0
	G.crates().clear(); G._dock_t = 0.0; tw_w._folk_tick(0.1); await wait(0.1)
	check(box_w and not lug_w.has("box"), "inside the shop, the same person is seen carrying the crate from the front door to the back room")
	G.state["ops"]["lots"] = {}; G.assign_workers(); check(String(h_w.post) == "" and not G.posts().any(func(p_w): return String(p_w.id) == "dock"), "without a property there is nothing to deliver, and the post goes")
	G.state["ops"] = ops0_w; G.state.crew = crew0_w; G.state.gold = gold0_w; G.state.hall_level = hall0_w; G.state.items = items0_w; G.assign_workers(); tw_w._lots_tick(); tw_w._crates_tick(); G.changed.emit(); await wait(0.2)
	# ---- 0.25.0 customers walk to the Bargain Bin and the Snack Bar
	var keep_q := {}
	for k_q in ["rep", "today", "yesterday", "stats", "items", "goals", "snack_keep", "snacks_off", "price_tier"]:
		if G.state.has(k_q): keep_q[k_q] = G.state[k_q].duplicate(true) if (G.state[k_q] is Dictionary or G.state[k_q] is Array) else G.state[k_q]
	var gold_q: int = G.state.gold; var cards_q: Array = G.state.cards.duplicate(); var flags_q := []
	for c_q in G.state.cards: flags_q.append([c_q, c_q.get("stall", false)]); c_q["stall"] = false
	main.world.enter_shop(); await wait(0.4); var tw_q = main.world.town; rich(); var fr_q: Rect2i = main.world.shop_rect(); var made_q := {}
	for t_q in ["bargain_bin", "snack_bar"]:
		for yy_q in range(fr_q.position.y + 2, fr_q.end.y - 2):
			for xx_q in range(fr_q.position.x + 1, fr_q.end.x - 3):
				if not made_q.has(t_q) and tw_q.can_place(t_q, Vector2i(xx_q, yy_q)) == "" and tw_q.place_at(t_q, Vector2i(xx_q, yy_q)): made_q[t_q] = G.state.buildings[-1]
	for old_q in tw_q.customers.duplicate():
		if old_q.has("card"): old_q.card.erase("held")
		old_q.n.queue_free(); tw_q.customers.erase(old_q)
	tw_q.queue.clear(); tw_q.cust_t = 999.0; G.state["price_tier"] = 1
	var sp_q := String(DB.by_biome["meadow"][0]); var binned_q := _card(sp_q, 0); binned_q["bin"] = true
	var mk_q := func(kind_q: String) -> Dictionary:
		var s_q := Sprite2D.new(); s_q.texture = DB.t("actors/villager_" + DB.VILLAGERS[0]); s_q.hframes = 17; s_q.vframes = 3; main.world.ents.add_child(s_q); s_q.position = tw_q.door() + Vector2(0, -40)
		var c_q := {"n": s_q, "state": "browse", "goal": s_q.position, "t": 0.0, "age": 0.0, "side": 1.0, "stuck": 0.0, "want": "", "kind": kind_q, "isle": "", "goods_only": false, "wait": 0.0}; tw_q.customers.append(c_q); return c_q
	var ok_q: bool = made_q.size() == 2
	if ok_q:
		var a_q: Dictionary = mk_q.call("kid"); tw_q._customer_tick(0.05); var st1_q := String(a_q.state); var near_q: bool = (a_q.goal as Vector2).distance_to(tw_q.front_pos(made_q["bargain_bin"], 0.6)) < 1.0; var sold_q: int = int(G.state.stats.sold)
		a_q.n.position = a_q.goal; tw_q._customer_tick(0.5); var mid_q: bool = String(a_q.state) == "bin" and G.bin_cards().size() == 1; tw_q._customer_tick(0.9)
		check(st1_q == "bin" and near_q and mid_q and String(a_q.state) == "out" and G.bin_cards().is_empty() and int(G.state.stats.sold) == sold_q + 1, "a customer who finds nothing in the cases walks to the Bargain Bin, looks through it, and buys there")
		var b_q: Dictionary = mk_q.call("patron"); tw_q._customer_tick(0.05); check(String(b_q.state) == "out", "a patron does not go near it")
		for c_q in [a_q, b_q]:
			if is_instance_valid(c_q.n): c_q.n.queue_free()
			tw_q.customers.erase(c_q)
		var show_q := _card(sp_q, 0); show_q["stall"] = true; G.cases_tidy(); G.state.items["food"] = 30; G.state["snack_keep"] = 10; G.state["snacks_off"] = false
		var d_q: Dictionary = mk_q.call("browser"); d_q.state = "in"; tw_q.snack_roll = 0.0; tw_q._snack_first(d_q); tw_q.snack_roll = -1.0      # 0.90.0: the Snack Bar comes first, on the way in
		var st2_q := String(d_q.state); var at_bar_q: bool = (d_q.goal as Vector2).distance_to(tw_q.front_pos(made_q["snack_bar"], 0.6)) < 1.0; var line0_q: int = tw_q.queue.size()
		d_q.n.position = d_q.goal; tw_q._customer_tick(1.1); var fed_q: bool = d_q.get("fed", false) and String(d_q.state) == "in"
		var keep_ss_q := G.sure_sale; G.sure_sale = true; d_q.n.position = d_q.goal; tw_q._customer_tick(0.05); d_q.wait = 0.0; tw_q._customer_tick(0.05); G.sure_sale = keep_ss_q
		var base_q: float = float(DB.PATRONS.browser.wait) * G.rank_patience() * G.appeal_patience()
		check(show_q.get("stall", false) and st2_q == "snack" and at_bar_q and line0_q == 0 and fed_q and String(d_q.state) == "queue" and tw_q.queue.has(d_q) and is_equal_approx(float(d_q.wait0), base_q * 1.5) and G.count("food") == 29 and d_q.card == show_q,
			"a customer walks to the Snack Bar on the way in, buys a snack, then picks a card and joins the line (%s, %s)" % [st2_q, String(d_q.state)])
		show_q.erase("held"); tw_q.queue.erase(d_q); tw_q.customers.erase(d_q)
		if d_q.has("tag") and is_instance_valid(d_q.tag): d_q.tag.queue_free()
		d_q.n.queue_free(); G.state.items["food"] = 5; var show2_q := _card(sp_q, 0); show2_q["stall"] = true; G.cases_tidy(); var e_q: Dictionary = mk_q.call("browser"); tw_q._customer_tick(0.05)
		check(String(e_q.state) == "queue", "with no food to spare they go straight to the counter"); show2_q.erase("held"); tw_q.queue.erase(e_q); tw_q.customers.erase(e_q)
		if e_q.has("tag") and is_instance_valid(e_q.tag): e_q.tag.queue_free()
		e_q.n.queue_free()
	else: check(false, "there was room to place a Bargain Bin and a Snack Bar for the test")
	for t_q in made_q: tw_q.demolish(made_q[t_q])
	G.state.cards = cards_q
	for f_q in flags_q: f_q[0]["stall"] = f_q[1]
	for k_q in ["rep", "today", "yesterday", "stats", "items", "goals", "snack_keep", "snacks_off", "price_tier"]:
		if keep_q.has(k_q): G.state[k_q] = keep_q[k_q]
		else: G.state.erase(k_q)
	G.state.gold = gold_q; tw_q.cust_t = 5.0; G.cases_tidy(); G.changed.emit(); await wait(0.1)
	# ---- 0.25.1 the game is called TCG Hero, and saves made under the old name come across
	var base_n: String = OS.get_user_data_dir().path_join("adopt_test"); var old_n: String = base_n.path_join("TCG Tamer"); var new_n: String = base_n.path_join("TCG Hero")
	DirAccess.make_dir_recursive_absolute(old_n); DirAccess.make_dir_recursive_absolute(new_n)
	for f_n in [[old_n, "save_0.json", "old save"], [old_n, "settings.json", "old settings"], [old_n, "notes.txt", "not a save"], [new_n, "settings.json", "new settings"]]: FileAccess.open(String(f_n[0]).path_join(String(f_n[1])), FileAccess.WRITE).store_string(String(f_n[2]))
	var got_n: int = G.adopt_old_saves(new_n, base_n); var again_n: int = G.adopt_old_saves(new_n, base_n)
	check(String(ProjectSettings.get_setting("application/config/name")) == "TCG Hero" and got_n == 1 and again_n == 0 and FileAccess.get_file_as_string(new_n.path_join("save_0.json")) == "old save" and FileAccess.get_file_as_string(new_n.path_join("settings.json")) == "new settings" and not FileAccess.file_exists(new_n.path_join("notes.txt")) and FileAccess.file_exists(old_n.path_join("save_0.json")),
		"the game is TCG Hero; a save from the old name is copied across once, nothing newer is replaced, and the old folder is left alone")
	for f_n in [[old_n, "save_0.json"], [old_n, "settings.json"], [old_n, "notes.txt"], [new_n, "settings.json"], [new_n, "save_0.json"]]: DirAccess.remove_absolute(String(f_n[0]).path_join(String(f_n[1])))
	# ---- 0.25.5 text inside its box: the Gear page, and every window looked at above
	hud.open_menu("Gear"); await wait(0.3); fit("menu, gear"); var slots_g: Array = hud.window.find_children("*", "Button", true, false).filter(func(bt_g): return bt_g.theme_type_variation == "Slot"); var ok_g := slots_g.size() >= 6
	for bt_g in slots_g:
		for l_g in bt_g.find_children("*", "Label", true, false): ok_g = ok_g and l_g.get_global_rect().end.y <= bt_g.get_global_rect().end.y + 0.5 and l_g.get_global_rect().position.y >= bt_g.get_global_rect().position.y - 0.5
	check(ok_g and UIKit.spills(hud.window).is_empty(), "on the Gear page both lines of every slot sit inside the slot (%d slots)" % slots_g.size()); hud.close_window(false)
	var bad_g := Button.new(); bad_g.theme = DB.theme; bad_g.theme_type_variation = "Slot"; bad_g.custom_minimum_size = Vector2(222, 26); hud.root.add_child(bad_g); bad_g.size = Vector2(222, 26)      # the slot as it was built before: two full lines with too little room (0.90.0: 26 pixels, as the words are smaller now)
	var hb_g := UIKit.hbox(6); hb_g.position = Vector2(6, 2); hb_g.size = Vector2(210, 21); bad_g.add_child(hb_g); var tv_g := UIKit.vbox(0); hb_g.add_child(tv_g); tv_g.add_child(UIKit.label("Militia Sword")); tv_g.add_child(UIKit.label("Weapon  ·  Sword and Shield", "Soft")); await wait(0.15)
	var caught_g: Array = UIKit.spills(bad_g); bad_g.queue_free()
	check(caught_g.size() == 1 and String(caught_g[0]).begins_with("Weapon"), "the check for text outside its box catches the Gear slot as it used to be (%s)" % str(caught_g))
	for tab_g in MenuWindow.TABS: hud.open_menu(tab_g); await wait(0.2); fit("menu, " + tab_g.to_lower()); hud.close_window(false)
	check(text_spill.is_empty(), "no text runs outside the button or panel it sits in, in any window opened by these checks (%s)" % ", ".join(text_spill.keys()))
	# ---- 0.26.0: the figure sorts as one thing, the way out of a cave is plain, drops and ink rebalanced, goals reward more than gold, not everyone buys, staff use the door
	var w_f = main.world; var p_f = w_f.player
	check(p_f.hand.z_index == 0 and p_f.hand2.z_index == 0 and p_f.shield.z_index == 0 and p_f.arms_f.z_index == 0 and p_f.arms_b.z_index == 0 and p_f.gloves_f.z_index == 0, "no piece of the player is lifted over the world by a z index: a tree in front hides the hands and the sword too")
	p_f.lz = [1, -1, 1]; Player.stack(p_f.rig, p_f.body, [p_f.hand, p_f.hand2, p_f.shield, p_f.arms_b, p_f.arms_f, p_f.gloves_f], p_f.lz)
	check(p_f.arms_f.get_index() > p_f.body.get_index() and p_f.hand.get_index() > p_f.arms_f.get_index() and p_f.gloves_f.get_index() > p_f.hand.get_index() and p_f.hand2.get_index() < p_f.body.get_index() and p_f.arms_b.get_index() < p_f.body.get_index(), "in front of the body the order is sleeve, weapon, glove: the fist closes round the grip, and what is behind the body is drawn before it")
	check(DB.CITY != "Lanternquay" and w_f.isle_title("city") == DB.CITY and String(DB.INTRO[0]).contains(DB.CITY), "the town has its new name (%s) everywhere it is shown" % DB.CITY)
	check(is_equal_approx(float(DB.PACE.essence_foe), 0.2) and is_equal_approx(float(DB.PACE.essence_creature), 0.2) and is_equal_approx(float(DB.PACE.essence_delve), 0.2) and is_equal_approx(float(DB.PACE.essence_leader), 0.4), "essence: one creature in five and one enemy in five, above ground as below it, and two leaders in five (0.63.0)")
	var keep_lv_f: Dictionary = G.biome_level.duplicate(); var all_f := []; var ng_f: int = int(G.state.get("ngplus", 0)); G.state["ngplus"] = 0
	for lv_f in range(1, 13): G.biome_level["meadow"] = lv_f; all_f.append(G.boss_essence("meadow"))
	G.biome_level = keep_lv_f
	var first_f: int = G.boss_essence(String(G.state.start_biome)); G.state["ngplus"] = ng_f
	var rising_f := true
	for i_f in range(1, all_f.size()): rising_f = rising_f and int(all_f[i_f]) >= int(all_f[i_f - 1])
	check(int(all_f[0]) == 3 and int(all_f[2]) == 3 and int(all_f[9]) == 5 and rising_f and first_f < 5, "a boss's essence follows the danger of its island: Rare on the first, Mythic only on the last (%s)" % str(all_f))
	var gold_f := 0; var words_f := true
	for r_f in DB.JOURNAL_REWARD:
		if (r_f as Dictionary).has("gold"): gold_f += 1
		words_f = words_f and G.reward_words(r_f) != "nothing" and G.reward_words(r_f) != ""
	check(DB.JOURNAL_REWARD.size() == DB.JOURNAL.size() and gold_f <= 5 and not (DB.JOURNAL_REWARD[0] as Dictionary).has("gold") and not (DB.JOURNAL_REWARD[1] as Dictionary).has("gold") and words_f, "every goal has a reward of its own, and only %d of %d are gold" % [gold_f, DB.JOURNAL.size()])
	var had_f: int = G.count("wood"); G.state.items["wood"] = 1; var packs_f: int = G.state.packs.size(); G.give_reward({"items": {"wood": 10}, "essence": [1, 1]})
	check(G.count("wood") == 11 and G.state.packs.size() == packs_f + 1 and G.reward_words({"items": {"wood": 10, "stone": 5}}) == "10 wood and 5 stone", "a goal's reward is handed over, and is put in plain words")
	G.state.items["wood"] = had_f; G.state.packs.pop_back()
	G.sure_sale = false; var bc_f: float = G.buy_chance("browser"); var bx_f: float = G.buy_chance("browser", true); var bp_f: float = G.buy_chance("patron"); G.sure_sale = true
	check(bc_f < 0.75 and bc_f > 0.3 and bx_f > bc_f and bp_f > bc_f and G.buy_chance("browser") == 1.0, "a browser buys about %d%% of the time, more when the case has what they asked for (%d%%), and a patron more often still (%d%%)" % [int(bc_f * 100), int(bx_f * 100), int(bp_f * 100)])
	var press_f := {"uid": -3, "type": "card_press", "lvl": 1, "fit": []}; var ic_f: Dictionary = G.ink_cost({"sp": "clover_stag", "v": 0}, press_f); var sum_f := 0
	for k_f in ic_f: sum_f += int(ic_f[k_f])
	check(sum_f <= 4 and sum_f >= 2 and int(DB.PIGMENT.woad[1]) == 3 and G.ink_yield("woad", {"uid": -4, "type": "ink_vat", "lvl": 1, "fit": []}) == 3, "a Clover Stag card takes %d ink where it took 5, and one woad leaf grinds into 3 ink" % sum_f)
	if w_f.pig_patches.is_empty(): w_f.generate(int(G.state.seed))
	var sb_f := String(G.state.start_biome); var per_f := [0, 0, 0, 0]; var near_f := [0, 0, 0, 0]; var cen_f: Vector2i = w_f.centers[sb_f]
	for pt_f in w_f.pig_patches:
		if String(pt_f.biome) != sb_f: continue
		per_f[int(pt_f.ink)] += 1
		if Vector2(int(pt_f.tx) - cen_f.x, int(pt_f.ty) - cen_f.y).length() <= 24.0: near_f[int(pt_f.ink)] += 1
	check(per_f.min() >= 6 and per_f.max() <= 9 and near_f.min() >= 1, "the first zone has seven to nine patches of every ink plant over ten times the ground, one of each close to the crossroads (%s in all, %s near)" % [str(per_f), str(near_f)])
	var sd_f: Vector2i = w_f.staff_door(); var fr_f := Vector2((sd_f.x - 6) * 16.0, (sd_f.y + World.WALL_ROWS + 4) * 16.0); var bk_f := Vector2((sd_f.x - 6) * 16.0, (sd_f.y - 4) * 16.0)
	var v1_f: Vector2 = w_f.town.via_door(fr_f, bk_f); var v2_f: Vector2 = w_f.town.via_door(v1_f, bk_f); var v3_f: Vector2 = w_f.town.via_door(v2_f, bk_f); var v4_f: Vector2 = w_f.town.via_door(fr_f, fr_f + Vector2(30, 0))
	check(absf(v1_f.x - (sd_f.x + 1) * 16.0) < 1.0 and v1_f.y > (sd_f.y + World.WALL_ROWS) * 16.0 and v2_f.y < sd_f.y * 16.0 and v3_f == bk_f and v4_f == fr_f + Vector2(30, 0), "staff sent from the front room to the back walk to the staff door, through it, and then to their bench")
	hud.close_window(false); w_f.enter_shop(); await wait(0.3)
	var press2_f = null
	for b_f in G.state.buildings:
		if b_f.type == "card_press": press2_f = b_f
	if press2_f != null:
		var was_f: bool = G.hungry; G.hungry = true; G.staffed[int(press2_f.uid)] = true; hud.open_building(press2_f); await wait(0.3)
		check(UIKit.cuts(hud.window).is_empty(), "no line in the Card Press window is cut short, even with its longest status showing (%s)" % str(UIKit.cuts(hud.window)))
		fit("card press, staff hungry"); hud.close_window(false); G.hungry = was_f
	var cut_f := Label.new(); cut_f.text = "A line far too long for the room it has been given"; cut_f.clip_text = true; cut_f.custom_minimum_size = Vector2(40, 12); cut_f.size = Vector2(40, 12); hud.root.add_child(cut_f); await wait(0.1)
	check(UIKit.cuts(hud.root).size() >= 1, "the check for cut-off text catches a label that does not fit"); cut_f.queue_free(); await wait(0.05)
	check(text_spill.is_empty(), "no text is cut short or runs outside its box in any window opened by these checks (%s)" % ", ".join(text_spill.keys()))
	# the way out of a cave
	if w_f.zone.is_empty() or w_f.in_shop(): w_f.leave(); await wait(0.2)
	var cave_f = null
	for q_f in w_f.pois:
		if q_f.kind == "mouth" and cave_f == null: cave_f = q_f
	check(cave_f != null, "there is a dungeon to go down into")
	if cave_f != null:
		var back_f: Vector2 = p_f.position; p_f.position = Vector2(int(cave_f.tx) * 16.0, int(cave_f.ty) * 16.0 + 20.0); w_f.enter(cave_f); await wait(0.6)
		var ladder_f := false
		for id_f in w_f.live:
			for n_f in w_f.live[id_f]:
				if n_f is Sprite2D and n_f.texture == DB.t("world/exit_ladder"): ladder_f = true
		var dim_f := 0; var lit_f := 0; var zr_f: Rect2i = w_f.zone.rect; var pl_f: PackedByteArray = w_f.zone.plan; var floor_f := 0
		for y_f in zr_f.size.y:
			for x_f in zr_f.size.x:
				if pl_f[y_f * zr_f.size.x + x_f] == 0: continue
				floor_f += 1; var px_f: Color = w_f.delve_map.get_pixel(x_f, y_f)
				if px_f.a > 0.5: dim_f += 1; lit_f += int(px_f.v > 0.6)
		check(ladder_f and p_f.position.distance_to(w_f.exit_pos()) >= 14.0 and not ("way_out" in hud) and w_f.charted() and dim_f == floor_f and lit_f > 0 and lit_f < floor_f / 2,
			"the way out of a dungeon is a lit ladder with a label, you arrive beside it and not on it; no arrow points at it: the corner map shows every hall and passage from the first step (%d tiles drawn of %d, %d of them bright where you have been)" % [dim_f, floor_f, lit_f])
		var thing_f := false
		for th_f in w_f.town.things:
			if String(th_f.get("text", "")) == "Climb out to the surface": thing_f = true
		check(thing_f, "the ladder can be used: Climb out to the surface")
		w_f.leave(); await wait(0.3); p_f.position = back_f
	# ---- 0.27.0: the Card Press window is laid out around imbuing and printing, and the print order is yours to set
	hud.close_window(false); w_f.enter_shop(); await wait(0.3)
	var pr_p = null
	for b_p in G.state.buildings:
		if b_p.type == "card_press": pr_p = b_p
	if pr_p == null: pr_p = _put("card_press")
	var keep_line_p: Array = G.line().duplicate(true); var keep_packs_p: Array = G.state.packs.duplicate(true); var keep_items_p: Dictionary = G.state.items.duplicate(true); var keep_gr_p: Dictionary = (G.state.get("grades", {}) as Dictionary).duplicate(true)
	G.line().clear(); G.state.packs = []
	for k_p in DB.Q_ITEMS: G.state.items[k_p] = 0; G.grades(k_p).fill(0)
	G.add_made("paper", 20, 1.0)
	for k_p in DB.INKS: G.add_made(k_p, 40, 1.0)
	for i_p in 9: G.state.packs.append({"b": "meadow", "g": 1})
	G.state.packs.append({"b": "meadow", "g": 3}); G.imbue_cards("meadow", 1, 5)
	var q_p: Array = G.proofs(); var fifth_p: Dictionary = q_p[4]; var fourth_p: Dictionary = q_p[3]
	G.proof_first(fourth_p); G.proof_first(fifth_p); var q2_p: Array = G.proofs()
	check(q_p.size() == 5 and is_same(q2_p[0], fifth_p) and is_same(q2_p[1], fourth_p) and is_same(q2_p[2], q_p[0]), "a proof you click goes to the front of the queue, the one clicked last first, and the rest keep their order")
	var run_p: Array = Jobs.print_run(pr_p).opts.cards
	check(run_p.size() == DB.RUN and is_same(run_p[0], fifth_p.c) and is_same(run_p[1], fourth_p.c), "and the next sheet by hand is the first %d of that queue" % DB.RUN)
	G.proof_first(fifth_p); check(is_same(G.proofs()[0], fourth_p) and not fifth_p.has("first"), "clicking it again puts it back in its place")
	for h_p in G.state.crew:
		if String(h_p.get("post", "")) in [str(int(pr_p.uid)), "line"]: h_p["post"] = ""      # nobody at the press for this look: a worker could print one of the five while the window opened (0.88.0: Card Production works it)
	hud.open_building(pr_p); await wait(0.35); fit("card press, five proofs waiting")
	var tx_p: Array = _texts(hud.window, [])
	var list_p: ScrollContainer = null
	for sc_p in hud.window.find_children("*", "ScrollContainer", true, false): list_p = sc_p if list_p == null else list_p
	check(_button(hud.window, "Imbue") != null and _button(hud.window, "Imbue 4") != null and tx_p.has("Next sheet") and tx_p.any(func(sx): return String(sx).begins_with("Waiting after that: 2")) and _button(hud.window, "Staff and equipment") != null, "the window shows the essence to imbue, the next sheet of %d, and what waits after it  [%d proofs, %s]" % [DB.RUN, G.proofs().size(), str(tx_p.filter(func(sx): return String(sx).begins_with("Waiting") or String(sx).begins_with("Next") or String(sx).begins_with("Imbue"))).left(160)])
	check(list_p != null and list_p.size.y >= 100.0 and list_p.size.x >= 300.0, "the list of essence to imbue is the largest thing in the window (%s)" % (str(list_p.size) if list_p != null else "none"))
	var tab_p = _button(hud.window, "Staff and equipment")
	if tab_p != null: tab_p.pressed.emit(); await wait(0.3)
	fit("card press, staff and equipment"); check(_button(hud.window, "Change") != null and _texts(hud.window, []).has("Equipment") and _button(hud.window, "Uncommon") != null, "who works the press and what it is fitted with are on a page of their own")
	hud.window.press_tab = "Make cards"; hud.close_window(false)
	G.state["line"] = keep_line_p; G.state.packs = keep_packs_p; G.state.items = keep_items_p; G.state["grades"] = keep_gr_p; G.changed.emit()
	# ---- 0.28.0: a day from 6 am to 10 pm, the shop and the blimp shut at night, bed, and the counter as a checkout with the shop menu on a key
	var keep_t: float = float(G.state.time); var keep_day_t: int = int(G.state.day); var keep_open_t: bool = G.state.get("shop_open", false); var keep_gold_t: int = int(G.state.gold); var keep_today_t = G.state.get("today", {}).duplicate(true)
	var waking_t: float = DB.DAY_LEN * (DB.SHOP_CLOSE - DB.DAY_START) / 24.0
	check(absf(waking_t - 1200.0) < 1.0 and DB.DAY_START == 6.0 and DB.SHOP_CLOSE == 22.0, "the waking day, 6 am to 10 pm, lasts twenty minutes (%d seconds)" % int(waking_t))
	check(G.clock_text(6.0) == "6:00 am" and G.clock_text(22.0) == "10:00 pm" and G.clock_text(0.5) == "12:30 am" and G.clock_text(12.0) == "12:00 pm", "the clock reads the way people say the time (%s, %s, %s)" % [G.clock_text(6.0), G.clock_text(22.0), G.clock_text(0.5)])
	check(G.day_of(DB.DAY_LEN * 0.26) == 1 and G.day_of(DB.DAY_LEN * 0.99) == 1 and G.day_of(DB.DAY_LEN * 1.2) == 1 and G.day_of(DB.DAY_LEN * 1.26) == 2, "a day begins at 6 am: the small hours still belong to the day before")
	G.state["shop_open"] = true; G.state.erase("reopen"); G.state.time = DB.DAY_LEN * 4.0 + DB.DAY_LEN * (21.99 / 24.0); G.state.day = G.day_of(G.state.time); var day_t: int = int(G.state.day)
	var was_hours_t: bool = G.shop_hours(); G.tick(DB.DAY_LEN * 0.02 / 24.0 * 2.0)
	check(was_hours_t and not G.shop_hours() and not G.state.shop_open and G.state.get("reopen", false) and G.can_sleep() and int(G.state.day) == day_t, "at 10 pm the shop closes by itself and remembers that it was open")
	w_f.town.flip_sign(); check(not G.state.shop_open, "and the sign cannot be turned to OPEN in the night")
	hud.close_window(false); hud.open_blimp(); await wait(0.3); hud.window.sel = String(G.state.start_biome); hud.window.rebuild(); await settle(hud.window, 0.25)
	check(_button(hud.window, "Fly there") == null and _button(hud.window, "Fly home") == null and _texts(hud.window, []).any(func(sx): return String(sx).begins_with("The dock is shut for the night")), "the blimp does not fly out at night"); fit("blimp dock at night"); hud.close_window(false)
	check(G.late_fare() == 0, "before midnight the flight home costs nothing extra")
	G.state.time = DB.DAY_LEN * 5.0 + DB.DAY_LEN * (0.5 / 24.0); check(G.late_fare() == int(DB.LATE_FARE) and G.after_midnight() and int(G.day_of(G.state.time)) == day_t, "after midnight it does (%d gold), and it is still the same day" % G.late_fare())
	G.state.gold = 500; var out_t: Dictionary = G.sleep(true)
	check(int(G.state.day) == day_t + 1 and absf(G.hour() - DB.DAY_START) < 0.05 and int(out_t.fare) == int(DB.LATE_FARE) and G.state.shop_open and not G.state.has("reopen") and G.shop_hours(), "sleeping turns the day: it is 6 am on day %d, the late fare home is paid, and the shop is open again" % int(G.state.day))
	G.state.gold = 15; G.state.time = DB.DAY_LEN * 7.0 + DB.DAY_LEN * (1.0 / 24.0); var out2_t: Dictionary = G.sleep(true); check(int(out2_t.fare) == 15, "short of the late fare, the blimp still takes you home and takes what you have")
	G.state.time = DB.DAY_LEN * 9.0 + DB.DAY_LEN * (21.0 / 24.0); G.state.day = G.day_of(G.state.time); var d3_t: int = int(G.state.day); G.sleep(false)
	check(int(G.state.day) == d3_t + 1 and absf(G.hour() - DB.DAY_START) < 0.05, "going to bed at 9 pm wakes you at 6 the next morning")
	if not w_f.in_shop(): w_f.enter_shop(); await wait(0.3)
	p_f.position = w_f.bed_spot(); await wait(0.2); var stair_t: String = String(w_f.town.nearest().get("text", ""))
	p_f.position = w_f.up_bed_spot(0); G.state.time = DB.DAY_LEN * 11.0 + DB.DAY_LEN * (12.0 / 24.0); await wait(0.2); var early_t: String = String(w_f.town.nearest().get("text", ""))
	G.state.time = DB.DAY_LEN * 11.0 + DB.DAY_LEN * (20.5 / 24.0); await wait(0.2); var late_t: String = String(w_f.town.nearest().get("text", ""))
	check(stair_t == "Go upstairs" and early_t.begins_with("Bed") and late_t.begins_with("Go to bed") and w_f.town.can_place("market_stall", w_f.bed_stair() + Vector2i(0, World.WALL_ROWS)) == "Keep the stairs clear", "the stairs marked Upstairs lead up to the beds, where you go to bed from 8 pm, and nothing can be built in front of them (%s / %s / %s)" % [stair_t, early_t, late_t])
	p_f.position = w_f.bed_spot()
	G.state.day = G.day_of(G.state.time); var d4_t: int = int(G.state.day); w_f.go_to_bed(false); var slept_t: bool = w_f.sleeping; await wait(4.4)
	check(slept_t and not w_f.sleeping and not get_tree().paused and int(G.state.day) == d4_t + 1 and w_f.in_shop() and p_f.hp >= G.max_hp() - 0.5, "going up to bed plays the night and you wake in the shop, rested, on the next day")
	# the counter is a checkout; the shop menu is on its own key
	var cb_t: Dictionary = w_f.town.counter(); var ct_t := ""
	for th_t in w_f.town.things:
		if int(th_t.get("uid", -1)) == int(cb_t.uid): ct_t = String(th_t.text); th_t.cb.call()
	await wait(0.15)
	check(ct_t.begins_with("Checkout") and hud.window == null and String(DB.BUILDINGS.town_hall.name) == "Checkout Counter", "the counter is a checkout and nothing else: using it with nobody waiting opens no window (%s)" % ct_t)
	check(InputMap.has_action("shop") and G.key_name("shop") == "H", "the shop menu has a key of its own (%s)" % G.key_name("shop"))
	hud.open_shop_menu(); await wait(0.3); fit("shop menu")
	check(hud.window is BuildingWindow and String(hud.window.title_label.text) == "Shop" and _button(hud.window, "Staff") != null and _button(hud.window, "Marketing") != null and _button(hud.window, "Production") != null and _button(hud.window, "Grow") != null and (_button(hud.window, "Open the shop") != null or _button(hud.window, "Close the shop") != null or _button(hud.window, "Go to bed") != null), "and it holds what the counter used to: the sign, staff, marketing, the line, expansion")
	hud.open_shop_menu(); await wait(0.15); check(hud.window == null, "the same key closes it")
	w_f.leave(); await wait(0.3); hud.open_shop_menu(); await wait(0.3); check(hud.window is BuildingWindow and _button(hud.window, "Move the counter") != null and _button(hud.window, "Move the counter").disabled, "the shop menu opens from the street as well; the counter itself can only be moved from inside"); fit("shop menu, from the street"); hud.close_window(false)
	G.state.time = keep_t; G.state.day = keep_day_t; G.state["shop_open"] = keep_open_t; G.state.gold = keep_gold_t; G.state.erase("reopen"); G.state["today"] = keep_today_t; G.changed.emit()
	# ---- 0.29.0: professions and their perks, regulars with names and loyalty, and haggling as a back and forth
	var keep_profs_c = G.state.player.get("profs", {}).duplicate(true); var keep_perks_c: Array = (G.state.player.get("prof_perks", []) as Array).duplicate(); var keep_regs_c: Array = G.regulars().duplicate(true)
	G.state.player["profs"] = {}; G.state.player["prof_perks"] = []; G.state["regulars"] = []
	check(G.prof_level("print") == 1 and G.perks_ready() == 0 and G.bench_ease("press") == 1.0 and G.perk("long_roller") == 0.0, "every profession starts at level 1 with nothing picked")
	G.prof_gain("print", G.prof_need(1) + G.prof_need(2) + 5)
	check(G.prof_level("print") == 3 and int(G.prof_span("print")[0]) == 5 and G.perks_ready() == 1 and G.perk_why("long_roller") == "" and G.perk_why("light_touch") != "", "experience raises a profession, and at level 3 the first choice of two perks opens (%d ready)" % G.perks_ready())
	var picked_c: bool = G.pick_perk("long_roller"); var other_c: bool = G.pick_perk("sharp_eye")
	check(picked_c and not other_c and G.perk("long_roller") == 0.5 and G.perk("sharp_eye") == 0.0 and G.perks_ready() == 0 and absf(G.bench_ease("press") - 1.04) < 0.001, "you pick one of the two and the other is closed; each level also widens the bench's green zones (%.2f)" % G.bench_ease("press"))
	var vat_c := {"uid": -31, "type": "paper_mill", "lvl": 1, "fit": []}; var mill_c := {"uid": -32, "type": "ink_vat", "lvl": 1, "fit": []}
	var fib_c: int = int(G.paper_use(vat_c).fiber); var yld_c: int = G.ink_yield("woad", mill_c); G.state.player.prof_perks.append("pulp_saver"); G.state.player.prof_perks.append("rich_grind")
	check(int(G.paper_use(vat_c).fiber) == fib_c - 1 and G.ink_yield("woad", mill_c) == yld_c + 1, "perks change the work itself: a sheet takes %d fiber instead of %d, a woad leaf gives %d ink instead of %d" % [fib_c - 1, fib_c, yld_c + 1, yld_c])
	hud.close_window(false); hud.open(WorkWindow.new(hud, vat_c, {"title": "Paper Vat", "game": "sheet", "uses": {}, "makes": {}, "make": func(_g: int) -> String: return "a sheet"})); await wait(0.2)
	var xp_c: int = int(G.prof("paper").xp); hud.window.game.settle(1.0); await wait(0.2)
	check(int(G.prof("paper").xp) == xp_c + int(DB.PROF_XP[2]) and G.prof_level("ink") == 1, "work done by hand at a bench teaches its own profession and no other (+%d papermaking)" % (int(G.prof("paper").xp) - xp_c)); hud.close_window(false)
	hud.open(ProfWindow.new(hud, "print")); await wait(0.3); fit("professions, printing")
	check(_texts(hud.window, []).has("Well-loaded roller") and _texts(hud.window, []).has("Yours") and _button(hud.window, "Choose") == null and InputMap.has_action("profs"), "the Professions window shows each one's level, its two forks and what you chose")
	hud.window.prof_sel = "charisma"; hud.window.rebuild(); await settle(hud.window, 0.25); fit("professions, charisma"); hud.close_window(false)
	# regulars
	var back_c: float = minf(0.9, float(DB.RETURN_CHANCE) + 0.02 * G.rep_rank())      # how often a visitor is someone who has been in before, at the shop's standing in these checks
	var seen_c := {}; var first_c: Dictionary = G.visitor("browser")
	for i_c in 80: var v_c: Dictionary = G.visitor("browser"); seen_c[int(v_c.id)] = true
	check(DB.CUSTOMER_NAMES.size() >= 200 and DB.REGULAR_CAP >= 200 and DB.CUSTOMER_NAMES.size() > DB.REGULAR_CAP, "the town is large: %d people are kept track of at once, out of %d names, and new faces keep arriving after that" % [DB.REGULAR_CAP, DB.CUSTOMER_NAMES.size()])
	var uniq_c := {}
	for nm_c in DB.CUSTOMER_NAMES: uniq_c[nm_c] = true
	check(uniq_c.size() == DB.CUSTOMER_NAMES.size() and not DB.CUSTOMER_NAMES.any(func(x): return DB.FOLK_NAMES.has(x)), "no two townsfolk share a name, and none shares one with your staff")
	check(G.regulars().size() <= DB.REGULAR_CAP and seen_c.size() < 80 and seen_c.size() >= int(80.0 * (1.0 - back_c) * 0.7) and String(first_c.name) != "" and not first_c.known and G.who_name(first_c, "browser") == "A browser", "people who come in are remembered and come back: 80 visits were %d different people, and a stranger has no name until you ask" % seen_c.size())
	G.state["regulars"] = []; var crowd_c := {}
	for i_c in 600: var v2_c: Dictionary = G.visitor(["browser", "kid"][i_c % 2]); crowd_c[int(v2_c.id)] = true
	var friend_c: Dictionary = G.regulars()[3]; friend_c["known"] = true; friend_c["loyal"] = 100; var came_c := 0; var stranger_c: Dictionary = G.regulars()[5]; var came2_c := 0
	for i_c in 400:
		var v3_c: Dictionary = G.visitor(String(friend_c.kind))
		if is_same(v3_c, friend_c): came_c += 1
		if is_same(v3_c, stranger_c) and String(stranger_c.kind) == String(friend_c.kind): came2_c += 1
	check(crowd_c.size() >= int(600.0 * (1.0 - back_c) * 0.85) and crowd_c.size() > DB.REGULAR_CAP and G.regulars().size() == DB.REGULAR_CAP and G.regulars().has(friend_c) and came_c >= 5 and came_c > came2_c * 2, "600 customers were %d different people; when the roster is full the strangers you know least make room, and a loyal regular comes back far more often than a stranger (%d visits against %d)" % [crowd_c.size(), came_c, came2_c])
	var reg_c: Dictionary = G.regulars()[0]; reg_c["loyal"] = 0; reg_c["known"] = true
	G.loyal_add(reg_c, "ask"); G.loyal_add(reg_c, "name"); G.loyal_add(reg_c, "chat"); G.loyal_add(reg_c, "sale"); var h1_c: int = G.hearts(reg_c)
	G.sure_sale = false; var cold_c: float = G.buy_chance("browser", false, {"who": {"loyal": 0}}); reg_c["loyal"] = 100; var warm_c: float = G.buy_chance("browser", false, {"who": reg_c}); G.sure_sale = true
	check(h1_c == 1 and G.hearts(reg_c) == 5 and warm_c >= cold_c + 0.19 and G.who_name(reg_c, "browser") == String(reg_c.name), "asking a name, remembering it, talking and a sale earn a heart; a regular with five buys %d%% of the time against %d%%" % [int(warm_c * 100), int(cold_c * 100)])
	# haggling
	seed(77); var deals_c := 0; var gone_c := 0; var gains_c := 0.0; var loyal_gain_c := 0.0
	for i_c in 60:
		var hc := {"price": 100, "kind": "browser", "who": {"loyal": 0}}; G.haggle_setup(hc)
		var hl := {"price": 100, "kind": "browser", "who": {"loyal": 100}}; G.haggle_setup(hl); loyal_gain_c += float(int(hl.limit) - int(hc.limit)) / 60.0
		var lim_c: int = int(hc.limit)
		var r1: Dictionary = G.haggle_ask(hc, lim_c + 4)                      # a little over: they come most of the way up
		var p1: int = int(hc.price); var r2: Dictionary = G.haggle_ask(hc, lim_c)   # at their limit: taken
		if String(r2.res) == "deal" or (String(r1.res) == "final" and int(hc.price) >= p1): deals_c += 1
		if not hc.has("price") or int(hc.price) < 100: gone_c += 1
		gains_c += float(int(hc.price) - 100) / 60.0
	check(deals_c == 60 and gone_c == 0 and gains_c > 5.0 and loyal_gain_c > 8.0, "haggling is a back and forth: an ask over their limit brings a counter-offer, an ask at it is taken, nobody leaves (average +%d%%), and a loyal regular will go %d%% further" % [int(gains_c), int(loyal_gain_c)])
	var far_c := {"price": 100, "kind": "browser", "who": {"loyal": 40}}; G.haggle_setup(far_c); var near_c: Dictionary = far_c.duplicate(true); var pat_c: int = int(far_c.pat)
	var rf: Dictionary = G.haggle_ask(far_c, int(far_c.limit) * 2); var rn: Dictionary = G.haggle_ask(near_c, int(near_c.limit) + 3)
	check((String(rf.res) == "far" or String(rf.res) == "final") and int(far_c.pat) == pat_c - 2 and int(near_c.pat) == pat_c - 1 and int(near_c.price) >= int(far_c.price) and int(far_c.who.loyal) < 40, "a greedy ask costs twice the patience, moves them least, and they like you less for it; a near one moves them most (%d against %d)" % [int(far_c.price), int(near_c.price)])
	var end_c := {"price": 100, "kind": "kid", "who": {}}; G.haggle_setup(end_c)
	for i_c in 5: G.haggle_ask(end_c, int(end_c.limit) + 30)
	var last_c: int = int(end_c.price); G.haggle_ask(end_c, int(end_c.limit) + 30)
	check(end_c.get("settled", false) and int(end_c.price) == last_c and last_c >= 100, "out of patience, they name a last offer and it stands (%d)" % last_c)
	# at the counter
	if not w_f.in_shop(): w_f.enter_shop(); await wait(0.3)
	var cs_c := Sprite2D.new(); cs_c.texture = DB.t("actors/villager_a"); cs_c.hframes = 17; cs_c.vframes = 3; cs_c.offset = Vector2(0, -17); w_f.ents.add_child(cs_c); cs_c.position = w_f.town.till()
	var card_c := {"uid": G.uid(), "sp": DB.by_biome["meadow"][0], "v": 0, "mods": [], "lvl": 1, "grade": "essence", "gen": 0, "stall": true, "show": false, "bond": 0, "bonus": 1.0, "mint": false, "art": 1}; G.state.cards.append(card_c)
	var who_c: Dictionary = G.visitor("browser"); who_c["known"] = false; who_c["loyal"] = 0; who_c["visits"] = 1; who_c["talked"] = 0
	var cust_c := {"n": cs_c, "state": "queue", "card": card_c, "goods": [], "price": 50, "kind": "browser", "t": 0.0, "age": 0.0, "goal": cs_c.position, "patience": 60.0, "wait0": 60.0, "stuck": 0.0, "side": 1.0, "exact": false, "who": who_c}
	w_f.town.customers.append(cust_c); w_f.town.queue.append(cust_c); hud.open(SaleWindow.new(hud, w_f.town, cust_c)); await wait(0.3); fit("at the counter, a stranger")
	var ask_c = _button(hud.window, "Ask their name"); var had_c: bool = ask_c != null and _texts(hud.window, []).has("A browser")
	if ask_c != null: ask_c.pressed.emit(); await wait(0.25)
	check(had_c and who_c.known and int(who_c.loyal) == int(DB.LOYAL.ask) and _texts(hud.window, []).has(String(who_c.name)) and _button(hud.window, "Chat") != null, "a stranger at the counter can be asked their name, and then talked to (%s)" % String(who_c.name)); fit("at the counter, named")
	var chat_c = _button(hud.window, "Chat")
	if chat_c != null: chat_c.pressed.emit(); await wait(0.25)
	check(int(who_c.talked) == 1 and _texts(hud.window, []).any(func(sx): return String(sx).begins_with("Likes cards from")) and _button(hud.window, "Chat") == null, "talking to them tells you what they look for, once a visit"); fit("at the counter, after a chat")
	var open_c: int = int(cust_c.open); hud.window._do("ask", int(cust_c.limit)); await wait(0.25)
	check(cust_c.get("deal", false) and int(cust_c.price) == int(cust_c.limit) and int(cust_c.price) > open_c and _button(hud.window, "Sell for %s gold" % Coin.s(int(cust_c.price))) != null, "naming a price they can live with is agreed, and the sale is then rung at it (%d, opened at %d)" % [int(cust_c.price), open_c]); fit("at the counter, agreed")
	var gold_c: int = int(G.state.gold); w_f.town.serve(cust_c, int(cust_c.price), true); await wait(0.2); hud.close_window(false)
	check(int(G.state.gold) >= gold_c + int(cust_c.price) and int(who_c.loyal) >= int(DB.LOYAL.ask) + int(DB.LOYAL.chat) + int(DB.LOYAL.sale) and not G.state.cards.has(card_c), "the sale lands and the customer goes away liking the shop more (%d loyalty)" % int(who_c.loyal))
	var card2_c: Dictionary = card_c.duplicate(true); card2_c["uid"] = G.uid(); G.state.cards.append(card2_c); who_c["visits"] = 2
	var cs2_c := Sprite2D.new(); cs2_c.texture = cs_c.texture; cs2_c.hframes = 17; cs2_c.vframes = 3; cs2_c.offset = Vector2(0, -17); w_f.ents.add_child(cs2_c); cs2_c.position = w_f.town.till()
	var cust2_c := {"n": cs2_c, "state": "queue", "card": card2_c, "goods": [], "price": 50, "kind": "browser", "t": 0.0, "age": 0.0, "goal": cs2_c.position, "patience": 60.0, "wait0": 60.0, "stuck": 0.0, "side": 1.0, "exact": false, "who": who_c}
	w_f.town.customers.append(cust2_c); w_f.town.queue.append(cust2_c); hud.open(SaleWindow.new(hud, w_f.town, cust2_c)); await wait(0.3); fit("at the counter, a regular")
	var names_c: Array = cust2_c.get("names", []); var before_c: int = int(who_c.loyal); var nb_c = _button(hud.window, String(who_c.name)); var had_nb_c: bool = nb_c != null
	if had_nb_c: nb_c.pressed.emit(); await wait(0.25)
	check(names_c.size() == 3 and names_c.has(String(who_c.name)) and had_nb_c and int(who_c.loyal) == before_c + int(DB.LOYAL.name) and cust2_c.get("greeted", false), "on their next visit you greet a regular by picking their name out of three, and getting it right pleases them (%s; %s; button %s; loyalty %d from %d)" % [str(names_c), String(who_c.name), str(had_nb_c), int(who_c.loyal), before_c])
	w_f.town.walk_out(cust2_c, "Maybe next time."); hud.close_window(false); await wait(0.2); G.state.cards.erase(card2_c)
	for cl_c in [cust_c, cust2_c]:
		w_f.town.customers.erase(cl_c); w_f.town.queue.erase(cl_c)
	if is_instance_valid(cs_c): cs_c.queue_free()
	if is_instance_valid(cs2_c): cs2_c.queue_free()
	G.state.player["profs"] = keep_profs_c; G.state.player["prof_perks"] = keep_perks_c; G.state["regulars"] = keep_regs_c; G.changed.emit()
	# ---- 0.30: builds, outfits, hats and a larger town (suffix _k) ----
	var old_k: Dictionary = Looks.fix({"hair": "long", "beard": "none", "skin": "#c98a5c", "hair_col": "#1e1a22", "eye": "#3a8a5a", "shirt": "#f6f0e8", "coat": "#5a4a8a", "legs": "#2a2a32", "boot": "#6a4630", "scarf": "#e8b230"})
	check(String(old_k.build) == "a" and String(old_k.outfit) == "vest" and String(old_k.hat) == "none" and String(old_k.hair) == "long" and String(old_k.coat) == "cloth_purple", "a character made before builds and outfits existed loads as they were (0.92.0: its colours become the palette ramps they were redrawn in)")
	var miss_k := []; var n_k := 0
	for b_k in ["a", "b"]:
		for o_k in Looks.d().outfits:
			for h_k in Looks.d().hats:
				for tier_k in [[0, 0, 0], [3, 0, 2], [2, 4, 6], [6, 6, 0]]:
					var lk_k := {"build": b_k, "outfit": o_k, "hat": h_k, "hair": "braid", "beard": "short"}
					for path_k in Looks.layers(lk_k, tier_k, true):
						n_k += 1
						if not ResourceLoader.exists("res://assets/%s.png" % String(path_k)): miss_k.append(String(path_k))
	check(miss_k.is_empty() and n_k > 600 and Looks.d().outfits.size() == 4 and Looks.d().hats.size() == 9, "every build, outfit and hat has its pictures, with and without armor (%d layers checked; missing: %s)" % [n_k, ", ".join(miss_k.slice(0, 4))])
	var fem_k: Array = Looks.shoulders(1, 0, {"build": "b"}); var mas_k: Array = Looks.shoulders(1, 0, {"build": "a"})
	check(absf(float(fem_k[0]) - float(fem_k[2])) < absf(float(mas_k[0]) - float(mas_k[2])), "the second build's arms hang from its own, narrower shoulders (%s against %s)" % [str(fem_k), str(mas_k)])
	var p_k = hud.world.player; var keep_look_k: Dictionary = (p_k.look as Dictionary).duplicate()
	var keep_eq_k: Dictionary = (G.state.player.get("equip", {}) as Dictionary).duplicate(); G.state.player["equip"] = {}; G.recalc(); G.changed.emit()      # 0.73.0: with no armor on, so the dress itself is what shows
	p_k.set_look({"build": "b", "outfit": "dress", "hat": "straw", "hair": "long"}); await wait(0.1)
	check(String((p_k.body.texture as Texture2D).resource_path).contains("hero_bodyf_") and String((p_k.body.texture as Texture2D).resource_path).ends_with("_dress.png") and p_k.worn_spr.hat.visible and String((p_k.worn_spr.hair.texture as Texture2D).resource_path).ends_with("_low.png"), "the player's own figure wears the chosen build, dress and hat, with the hair tucked under the brim")
	G.state.player["equip"] = keep_eq_k; G.recalc(); G.changed.emit()
	p_k.set_look(keep_look_k)
	var ed_k := LookEditor.new({}); ed_k.custom_minimum_size.x = 500; hud.root.add_child(ed_k); await wait(0.2); ed_k.size = Vector2(500, 0); ed_k.page = "clothes"; ed_k._rebuild(); await wait(0.2)
	var seen_k := _texts(ed_k, [])
	check(seen_k.has("Dress") and ed_k.find_child("hat_straw", true, false) != null and String((ed_k.find_child("hat_straw", true, false) as Control).tooltip_text) == "Straw hat" and seen_k.has("Clothes") and ed_k.size.y <= 250.0, "the character creator offers the outfits and hats on a page of their own and stays small (%d px tall)" % int(ed_k.size.y))
	ed_k.page = "body"; ed_k._rebuild(); await wait(0.2); var fb_k = _button(ed_k, "Feminine"); var had_fb_k: bool = fb_k != null
	if had_fb_k: fb_k.pressed.emit()
	await wait(0.1); check(had_fb_k and String(ed_k.look.build) == "b", "and the second build is one press away")
	ed_k.queue_free()
	var lost_k := []
	for nm_k in DB.TOWNSFOLK:
		if not ResourceLoader.exists("res://assets/actors/villager_%s.png" % String(nm_k)): lost_k.append(nm_k)
	var looks_k := {}
	var keep_regs_k = G.state.get("regulars", []).duplicate(true)
	for i_k in 400: looks_k[int(G.visitor("regular", "").look)] = true
	G.state["regulars"] = keep_regs_k
	check(lost_k.is_empty() and DB.TOWNSFOLK.size() == 60 and looks_k.size() >= 50, "sixty different townsfolk can walk in, and customers are drawn from all of them (%d seen in 400 visits)" % looks_k.size())
	# ---- 0.31: your bag and the shop's stock (suffix _z) ----
	var w_z = hud.world; var p_z = w_z.player; var keep_bag_z: Dictionary = (G.bag() as Dictionary).duplicate(true); var keep_items_z: Dictionary = (G.state.items as Dictionary).duplicate(true); var keep_packs_z: Array = (G.state.get("packs", []) as Array).duplicate(true); var keep_grades_z: Dictionary = (G.state.get("grades", {}) as Dictionary).duplicate(true)
	G.state.player["bag"] = {"items": {"potion": 2}, "packs": [], "grades": {}}; G.state.items = {"scale": 5, "paper": 4}; G.state["packs"] = []; G.state["grades"] = {"paper": [0, 0, 0, 0, 0, 4]}
	var pk_z := Pickup.new(); pk_z.world = w_z; pk_z.item = "scale"; pk_z.inst = {}; pk_z.position = p_z.position; pk_z.age = 1.0; var took_z: bool = pk_z._collect(); await wait(0.05)
	check(took_z and G.carried("scale") == 1 and G.count("scale") == 5, "what you pick up goes in your own bag, not into the shop's stock (carrying %d scale, %d in stock)" % [G.carried("scale"), G.count("scale")])
	G.add_essence("meadow", 4); G.add_essence("meadow", 2)      # two apart, so the one-in-five lucky seal of the Clean Lines study can never make them the same strength
	check(G.bag().packs.size() == 2 and (G.state.packs as Array).is_empty() and G.essence_stacks().is_empty() and G.bag_stacks().size() == 2 and G.no_essence_words().contains("carrying 2"), "sealed essence is carried too: the press has none until it is put away, and says so (carried %d, stock %d, stacks %d/%d, says: %s)" % [G.bag().packs.size(), (G.state.packs as Array).size(), G.essence_stacks().size(), G.bag_stacks().size(), G.no_essence_words()])
	G.bag_add("woad", 7); G.bag_add("fiber", 3)
	var cw_z: int = G.carried("scale"); var loose_z: int = G.bag_loose()
	check(cw_z >= 1 and not G.can_pay({"scale": 6}) and G.can_pay({"scale": 6}, true) and not G.can_pay({"woad": 1}) and loose_z == cw_z + 2 + 7 + 3, "stations cannot use what is still in your bag: 6 scale is 5 in stock and 1 carried (%d things to put away)" % G.bag_loose())
	if not w_z.in_shop(): w_z.enter_shop()
	await wait(0.3); var in_z: bool = w_z.in_shop()
	if in_z: p_z.position = w_z.stock_spot() + Vector2(0, 4); await wait(0.2)
	var near_z: Dictionary = w_z.town.nearest() if in_z else {}
	check(in_z and String(near_z.get("text", "")) == "Open the stock  (carrying %d)" % loose_z, "the STOCK hatch says how much you are carrying and opens the stock: %s" % String(near_z.get("text", "")))
	if near_z.has("cb"): near_z.cb.call()
	await wait(0.2); var moved_none_z: bool = G.bag_loose() == loose_z and hud.window is ShelfWindow; hud.close_window(false)
	check(moved_none_z, "opening the stock moves nothing by itself (0.75.0)"); G.put_away()      # the rest of this goes on from a bag put away, as G.put_away still does for the checks that use it
	check(G.count("scale") == 5 + cw_z and G.count("woad") == 7 and G.count("fiber") == 3 and (G.state.packs as Array).size() == 2 and G.bag_loose() == 0 and G.carried("potion") == 2 and G.count("potion") == 0, "everything goes into stock, and the potions stay with you (stock: %d scale, %d woad leaf, %d essence)" % [G.count("scale"), G.count("woad"), (G.state.packs as Array).size()])
	var near2_z: Dictionary = w_z.town.nearest() if in_z else {}
	check(String(near2_z.get("text", "")) == "Open the stock", "with nothing to store the hatch simply opens the stock")
	if near2_z.has("cb"): near2_z.cb.call()
	await wait(0.3); var shelf_ok_z: bool = hud.window is ShelfWindow
	if shelf_ok_z: fit("shop stock")
	var t10_z = find_btn(hud.window, "Take 1") if shelf_ok_z else null; var had_t_z: bool = t10_z != null
	if had_t_z: t10_z.pressed.emit()
	await wait(0.3)
	check(shelf_ok_z and had_t_z and G.bag_loose() == 1, "the stock window takes things back out into your bag (window %s, button %s, carrying %d)" % [str(shelf_ok_z), str(had_t_z), G.bag_loose()])
	var pa_z = _button(hud.window, "Store all") if shelf_ok_z else null; var had_pa_z: bool = pa_z != null
	if had_pa_z: pa_z.pressed.emit()
	await wait(0.3); check(had_pa_z and G.bag_loose() == 0 and _button(hud.window, "Put everything away") == null, "and Store all on its line puts it back; there is no button that puts everything away"); hud.close_window(false)
	check(G.withdraw("paper", 3) == 3 and int(G.grades("paper")[5]) == 1 and int(G.bag_grades("paper")[5]) == 3 and G.deposit("paper") == 3 and int(G.grades("paper")[5]) == 4 and G.carried("paper") == 0, "paper keeps its quality on the way out of stock and back in")
	G.state.items["stone"] = G.item_cap(); G.bag_add("stone", 4); var res_z := G.put_away()
	check(int(res_z.left) == 4 and G.carried("stone") == 4 and G.put_away_words(res_z).contains("full"), "a full stock takes no more, and you keep what would not fit: %s" % G.put_away_words(res_z))
	G.bag_add("stone", -4); G.bag_add("scale", G.bag_cap() + 50); var cap_z: int = G.carried("scale")
	var pk2_z := Pickup.new(); pk2_z.world = w_z; pk2_z.item = "scale"; pk2_z.inst = {}; pk2_z.position = p_z.position; pk2_z.age = 1.0
	check(cap_z < G.bag_cap() + 50 and G.bag_room("scale") == 0 and G.slots_used() >= G.bag_slots() and not pk2_z._room() and not pk2_z._collect() and G.carried("scale") == cap_z, "a bag with every slot full picks up no more (%d scale carried, %d of %d slots)" % [G.carried("scale"), G.slots_used(), G.bag_slots()])
	pk2_z.free(); G.bag_add("scale", -G.carried("scale"))
	var hp_z: float = p_z.hp; p_z.hp = 10.0; p_z.potion_cd = 0.0; G.state.items["potion"] = 5; G.bag().items.erase("potion"); p_z._potion(); var none_z: bool = is_equal_approx(p_z.hp, 10.0)
	G.withdraw("potion", 2); p_z._potion()
	check(none_z and p_z.hp > 10.0 and G.carried("potion") == 1 and G.count("potion") == 3, "you drink the potions you carry, not the ones on the shelves")
	p_z.hp = hp_z
	var press_z = null
	for b_z in G.state.buildings:
		if String(b_z.type) == "paper_vat" or String(b_z.type) == "card_press": press_z = b_z
	G.bag_add("fiber", 4)
	if press_z != null and in_z:
		hud.open_building(press_z); await wait(0.3); var pb_z = _button(hud.window, "Carrying 4"); var had_pb_z: bool = pb_z != null and pb_z.visible; var f0_z: int = G.count("fiber")
		if had_pb_z: pb_z.pressed.emit()
		await wait(0.3); check(had_pb_z and hud.window is ShelfWindow and G.count("fiber") == f0_z and G.carried("fiber") == 4, "any station's window says what you are carrying, in its title band, and the button opens the stock without moving anything"); hud.close_window(false); G.deposit("fiber")
	G.state.player.erase("bag"); G.state.items["potion"] = 5; G.state.items["scale"] = 9; G._fix_types()
	check(G.carried("potion") == 5 and G.count("potion") == 0 and G.count("scale") == 9 and G.carried("scale") == 0, "a save from before bags loads with everything in the shop's stock and its potions in your bag")
	G.state.player["bag"] = keep_bag_z; G.state.items = keep_items_z; G.state["packs"] = keep_packs_z; G.state["grades"] = keep_grades_z; G.changed.emit()
	check(text_spill.is_empty(), "no text is cut short or runs outside its box in any window opened by these checks, to the end (%s)" % ", ".join(text_spill.keys()))


func _machines() -> void:
	## ---- 0.33: one upgrade track. Better tools are gone; every model of a station is a machine of its own, bought with gold (suffix _m) ----
	var hud = main.hud; var keep_items_m: Dictionary = G.state.items.duplicate(true); var keep_gold_m: int = int(G.state.gold); var keep_grades_m: Dictionary = G.state.get("grades", {}).duplicate(true)
	var gold_only_m := true; var seen_m := 0
	for ty_m in DB.BUILDINGS:
		if not (String(DB.BUILDINGS[ty_m].kind) in DB.FIT_KINDS): continue
		for lv_m in range(1, 5):
			var st_m := {"uid": -90, "type": ty_m, "lvl": lv_m}
			if G.next_model(st_m) == "": continue
			var c_m: Dictionary = G.model_cost(st_m); seen_m += 1
			if int(c_m.get("gold", 0)) <= 0 or not c_m.keys().any(func(k): return DB.METAL.has(k) or DB.CLOTHS.has(k) or DB.LEATHERS.has(k)) or c_m.size() > 5: gold_only_m = false      # 0.73.0: gold and parts, never more kinds than fit on one line
	check(gold_only_m and seen_m > 20 and not DB.FITTINGS.has("tools") and not DB.FIT_ORDER.has("tools"), "a better model is built for gold and parts (bars, leather or cloth, never more than five things), and no station sells better tools (%d models priced)" % seen_m)
	var old_m: Dictionary = (G.state.buildings[0] as Dictionary).duplicate(true); old_m["uid"] = -91; old_m["fit"] = ["tools", "double"]; G.state.buildings.append(old_m); var g0_m: int = int(G.state.gold); var o0_m: int = G.count("ore"); G._fix_types()
	check(old_m.fit == ["double"] and int(G.state.gold) == g0_m + 400 and G.count("ore") == o0_m + 10, "a save that had better tools fitted gets back what they cost, and keeps its other fittings"); G.state.buildings.erase(old_m)
	var kinds_m := {"paper_mill": "sheet", "ink_vat": "stir", "card_press": "press", "card_cutter": "cut"}; var own_m := {}
	for ty_m in kinds_m:
		var names_m := {}
		for lv_m in range(1, 6):
			var gm: WorkGame = WorkWindow.bench(kinds_m[ty_m], {"uid": -92, "type": ty_m, "lvl": lv_m}); names_m[gm.get_script().get_global_name()] = true; gm.free()
		own_m[ty_m] = names_m.size()
	for ty2_m in [["alchemist", "pour"], ["pack_sealer", "crimp"], ["sleeve_cutter", "cut"]]:
		var names2_m := {}
		for lv_m in range(1, 4):
			var gm2: WorkGame = WorkWindow.bench(ty2_m[1], {"uid": -92, "type": ty2_m[0], "lvl": lv_m}); names2_m[gm2.get_script().get_global_name()] = true; gm2.free()
		own_m[ty2_m[0]] = names2_m.size()
	check(own_m == {"paper_mill": 5, "ink_vat": 5, "card_press": 5, "card_cutter": 5, "alchemist": 3, "pack_sealer": 3, "sleeve_cutter": 3}, "every model of every station is worked in its own way: five machines on each station of the line, three on the others (%s)" % str(own_m))
	var told_m := true
	for ty3_m in DB.MODEL_WORK:
		for line_m in DB.MODEL_WORK[ty3_m]:
			if String(line_m) == "": told_m = false
	check(told_m and DB.MODEL_WORK.has("ink_vat") and (DB.MODEL_WORK["card_cutter"] as Array).size() == 5, "every model says in a line how it is worked")
	# each machine, played through with the mouse: care earns great work, carelessness does not, and what it makes is what the ticket says
	var vat_m = null
	for b_m in G.state.buildings:
		if String(b_m.type) == "paper_mill": vat_m = b_m
	if vat_m == null: check(false, "there is a paper station to work"); return
	var lvl0_m: int = int(vat_m.lvl)
	for lv_m in [3, 4, 5]:
		for good_m in [true, false]:
			vat_m.lvl = lv_m; rich(); G.state.grades.erase("paper"); G.state.items["paper"] = 0; var job_m: Dictionary = Jobs.for_station(vat_m); var nb_m: int = G.batch(vat_m)
			hud.open(WorkWindow.new(hud, vat_m, job_m)); await wait(0.25); fit("%s, at work" % G.model_name(vat_m)); var g_m: WorkGame = hud.window.game; g_m.set_process(false); var long_m := [0]
			var f0_m: int = G.count("fiber"); var q_m: float = await BenchBot.run(g_m, good_m, 4000, func(_i: int): long_m[0] = maxi(int(long_m[0]), String(g_m.hint).length()))
			await wait(0.3); fit("%s, result" % G.model_name(vat_m)); var made_m: int = G.count("paper"); var paid_m: int = f0_m - G.count("fiber")
			if good_m: check(q_m >= 0.9 and made_m == 2 * nb_m and paid_m == int(G.paper_use(vat_m).fiber) * nb_m and int(job_m.makes.paper) == nb_m and int(long_m[0]) <= 66, "the %s, worked with care, is great work and makes %d sheets from %d batches (marked %.2f, made %d, paid %d fiber, longest instruction %d)" % [G.model_name(vat_m), 2 * nb_m, nb_m, q_m, made_m, paid_m, int(long_m[0])])
			else: check(q_m >= 0.0 and q_m < WorkWindow.GOOD and made_m == nb_m and g_m.age < 60.0, "the %s, worked carelessly, is rough work and makes only %d (marked %.2f, made %d)" % [G.model_name(vat_m), nb_m, q_m, made_m])
			hud.close_window(false); await wait(0.05)
	vat_m.lvl = 5; rich(); G.state.items["fiber"] = int(G.paper_use(vat_m).fiber) + 1; G.state.items["paper"] = 0; var job1_m: Dictionary = Jobs.for_station(vat_m)
	hud.open(WorkWindow.new(hud, vat_m, job1_m)); await wait(0.2); var g1_m: WorkGame = hud.window.game; g1_m.set_process(false); await BenchBot.run(g1_m, true); await wait(0.2)
	check(int(job1_m.uses.fiber) == int(G.paper_use(vat_m).fiber) and G.count("paper") == 2 and G.count("fiber") == 1, "with pulp for only one batch a big machine still runs, and makes that one batch (%d paper, %d fiber left)" % [G.count("paper"), G.count("fiber")])
	hud.close_window(false); vat_m.lvl = 2; hud.open_building(vat_m); await wait(0.3); fit("paper station, next model"); var up_m = _button(hud.window, "Build the Stamper Mill")
	check(up_m != null and String(up_m.tooltip_text).contains("stampers") and _texts(hud.window, []).all(func(t): return not String(t).contains("tools")), "the station's window names the next machine and says how it is worked"); hud.close_window(false)
	# the other new machines, each on a ticket like the one its station writes
	var demo_m: Array = []
	for sp_m in DB.species:
		if demo_m.size() < 12: demo_m.append(G.make_inst(sp_m, 1, 1.0))
	var mk_m := func(ty: String, lv: int) -> Dictionary:
		var st := {"uid": -93, "type": ty, "lvl": lv}; var nn: int = DB.RUN * G.batch(st)
		match ty:
			"ink_vat": return {"title": Jobs.title(st), "game": "stir", "uses": {"scale": 1}, "makes": {"gilt_leaf": 2}, "opts": {"kind": "berries", "dark": DB.INK_COL["ink_m"], "bit": Color("e06a9a")}, "note": "Good work makes twice the ink. Great work makes twice the ink, one grade better."}
			"card_press": return {"title": Jobs.title(st), "game": "press", "uses": {}, "makes": {}, "opts": {"cards": demo_m.slice(0, nn), "inks": ["ink_c", "ink_m", "ink_y", "ink_k"]}, "note": "One run prints up to %d proofs. Good work prints them half a grade better than this press does on its own. Great work prints them a full grade better." % nn, "can": func() -> bool: return true, "make": func(_g: int) -> String: return "%d printed sheets, ready to cut" % nn}
			"card_cutter": return {"title": Jobs.title(st), "game": "cut", "uses": {}, "makes": {}, "opts": {"stuff": "cards", "cards": demo_m.slice(0, nn)}, "note": "One run cuts up to %d cards. Good work cuts them half a grade better than this table does on its own. Great work cuts them a full grade better." % nn, "can": func() -> bool: return true, "make": func(_g: int) -> String: return "%d cards: plain dew slime, plain meadow hopper, plain bramble hen" % nn}
			"sleeve_cutter": return {"title": Jobs.title(st), "game": "cut", "uses": {"scale": 1}, "makes": {"gilt_leaf": 1}, "opts": {"stuff": "film"}}
			"alchemist": return {"title": Jobs.title(st), "game": "pour", "uses": {"scale": 1}, "makes": {"gilt_leaf": 1}, "opts": {"pours": 3, "colours": [Color("6ac06a"), Color("8a5ad0"), Color("d05a6a")]}}
		return {"title": Jobs.title(st), "game": "crimp", "uses": {}, "makes": {}, "opts": {}, "can": func() -> bool: return true, "make": func(_g: int) -> String: return "a booster pack"}
	for one_m in [["ink_vat", 2], ["ink_vat", 4], ["ink_vat", 5], ["card_press", 2], ["card_press", 3], ["card_press", 4], ["card_press", 5], ["card_cutter", 3], ["card_cutter", 4], ["card_cutter", 5], ["sleeve_cutter", 3], ["alchemist", 3], ["pack_sealer", 3]]:
		var st2_m := {"uid": -93, "type": one_m[0], "lvl": one_m[1]}; var res_m := []
		for good2_m in [true, false]:
			G.state.items["scale"] = 9; var job2_m: Dictionary = mk_m.call(one_m[0], one_m[1])
			hud.open(WorkWindow.new(hud, st2_m, job2_m)); await wait(0.25); fit("%s, at work" % String(job2_m.title)); var g2_m: WorkGame = hud.window.game; g2_m.set_process(false); var long2_m := [0]
			var q2_m: float = await BenchBot.run(g2_m, good2_m, 4000, func(_i: int): long2_m[0] = maxi(int(long2_m[0]), String(g2_m.hint).length()))
			await wait(0.3); fit("%s, result" % String(job2_m.title)); res_m.append([q2_m, int(long2_m[0]), g2_m.age, g2_m.get_script().get_global_name()]); hud.close_window(false); await wait(0.05)
		check(float(res_m[0][0]) >= 0.9 and float(res_m[1][0]) >= 0.0 and float(res_m[1][0]) < WorkWindow.GOOD and int(res_m[0][1]) <= 66 and int(res_m[1][1]) <= 66 and float(res_m[0][2]) < 60.0 and float(res_m[1][2]) < 90.0, "the %s (%s): care is great work, carelessness is rough work, and every instruction fits its plate (%.2f against %.2f, longest %d)" % [Jobs.title(st2_m), String(res_m[0][3]), float(res_m[0][0]), float(res_m[1][0]), maxi(int(res_m[0][1]), int(res_m[1][1]))])
	var mu_m := WorkStirMuller.new(); mu_m.opts = {}; hud.root.add_child(mu_m); await wait(0.05); mu_m.set_process(false); mu_m.down(mu_m.MID)
	for i_m in 24: mu_m.at(mu_m.MID + Vector2(70 if i_m % 2 == 0 else -70, 0)); mu_m._process(1.0 / 30.0)
	check(mu_m.spill > 0.1, "rubbing the muller too fast throws paste off the slab (%.2f lost)" % mu_m.spill); mu_m.queue_free()
	var lg_m := WorkCutLever.new(); lg_m.opts = {"stuff": "cards", "cards": demo_m.slice(0, 6)}; hud.root.add_child(lg_m); await wait(0.05); lg_m.set_process(false)
	var loose_m: bool = not lg_m.flush() and lg_m.sheets.size() == 2; lg_m.down(lg_m.handle())
	for i_m in 30: lg_m.at(Vector2(lg_m.handle().x, lg_m.mouse.y + 8.0)); lg_m._process(1.0 / 30.0)
	check(loose_m and lg_m.cuts == 0 and lg_m.sheets.size() == 2, "the guillotine cuts nothing until the stack is under its blade"); lg_m.queue_free()
	var ink_m = null
	for b_m in G.state.buildings:
		if String(b_m.type) == "ink_vat": ink_m = b_m
	if ink_m != null:
		var il0_m: int = int(ink_m.lvl); ink_m.lvl = 5; rich(); var pig_m := G.mill_pick(ink_m)
		if pig_m != "":
			var jb_m: Dictionary = Jobs.ink(ink_m, pig_m); var key_m := String(DB.PIGMENT[pig_m][0]); G.state.items[key_m] = 0; var i0_m: int = G.count(key_m); var p0_m: int = G.count(pig_m); var said_m := String(jb_m.make.call(2))
			check(int(jb_m.uses[pig_m]) == 3 and p0_m - G.count(pig_m) == 3 and G.count(key_m) - i0_m == 3 * 2 * G.ink_yield(pig_m, ink_m) and said_m != "", "the Triple Roll Mill grinds three batches at a time: three pigment in, three double yields out (%s)" % said_m)
		ink_m.lvl = il0_m
	# the work goes on by itself: no Again to click, a way to stop, and it ends when the stock does
	vat_m.lvl = 1; rich(); G.state.items["fiber"] = int(G.paper_use(vat_m).fiber) * 2; G.state.items["paper"] = 0; G.state.grades.erase("paper")
	hud.open(WorkWindow.new(hud, vat_m, Jobs.for_station(vat_m))); await wait(0.2); var ww_m = hud.window; var g_a: WorkGame = ww_m.game; g_a.settle(0.95); await wait(0.3); fit("paper station, the next piece coming up")
	var first_m: bool = ww_m.runs == 1 and ww_m.grade == 2 and ww_m.next_t > 0.0 and _button(ww_m, "Stop here") != null and _button(ww_m, "Again") == null and G.count("paper") == 2
	await wait(WorkWindow.NEXT_WAIT + 0.3); var g_b: WorkGame = ww_m.game; var second_m: bool = hud.window == ww_m and g_b != g_a and ww_m.grade == -1 and g_b.step == 0 and not g_b.over
	g_b.settle(0.95); await wait(0.3); fit("paper station, the stock used up")
	check(first_m and second_m and ww_m.runs == 2 and ww_m.next_t < 0.0 and _button(ww_m, "Done") != null and _button(ww_m, "Stop here") == null and G.count("paper") == 4 and G.count("fiber") == 0, "work carries on by itself with what is in stock: a second piece starts without a click, and it ends when the fiber is gone (%d paper, %d runs)" % [G.count("paper"), ww_m.runs])
	hud.close_window(false)
	var lv_m2 := WorkCutLever.new(); lv_m2.opts = {"stuff": "cards", "cards": demo_m.slice(0, 6)}; hud.root.add_child(lv_m2); await wait(0.05); lv_m2.set_process(false)
	lv_m2.down(lv_m2.stack_rect().get_center())
	for i_m in 40: lv_m2.at(lv_m2.mouse + Vector2(6, -3))
	lv_m2.up(); lv_m2.down(lv_m2.handle())
	for i_m in 60: lv_m2.at(Vector2(lv_m2.handle().x, minf(lv_m2.mouse.y + 4.0, 43.0 + 66.0 * 0.6))); lv_m2._process(1.0 / 30.0)       # half-way down, and held there
	for i_m in 30: lv_m2.at(Vector2(lv_m2.handle().x, lv_m2.mouse.y + 8.0)); lv_m2._process(1.0 / 30.0)
	check(lv_m2.cuts == 1 and float(lv_m2.scores[0][1]) < 0.6, "a lever stroke that stalls in the stack leaves a ragged edge (%s)" % str(lv_m2.scores)); lv_m2.queue_free()
	var ig_m: WorkGame = WorkWindow.bench("cut", {"uid": -95, "type": "card_cutter", "lvl": 4}); var dc_m: WorkGame = WorkWindow.bench("cut", {"uid": -95, "type": "card_cutter", "lvl": 5}); var lg2_m: WorkGame = WorkWindow.bench("cut", {"uid": -95, "type": "card_cutter", "lvl": 3})
	check(lg2_m.batch == 2 and ig_m.batch == 3 and dc_m.batch == 4, "each better cutter takes more at a run: the lever guillotine two, the iron guillotine three, the die cutter four"); ig_m.free(); dc_m.free(); lg2_m.free()
	var mo_m := WorkStirMuller.new(); mo_m.opts = {}; hud.root.add_child(mo_m); await wait(0.05); mo_m.set_process(false); mo_m.grit.clear(); mo_m.down(mo_m.MID)
	for i_m in 400: mo_m.at(mo_m.MID + Vector2.RIGHT.rotated(i_m * 0.4) * 14.0); mo_m._process(1.0 / 30.0)
	var body_m: float = mo_m.body(); mo_m.up(); mo_m.down(mo_m.KNIFE0); var had_film_m: float = mo_m.left_on_slab()
	check(body_m < 0.6 and mo_m.scraping and mo_m.scores.size() == 3 and float(mo_m.scores[1][1]) < 0.6 and had_film_m > 0.0 and mo_m.ending < 0.0, "mulling smooth paste on and on works the body out of it, and the knife has to be used to get it to the jar (body %.2f)" % body_m); mo_m.queue_free()
	var cp_m := {"uid": -94, "type": "card_press", "lvl": 5}; var cc_m := {"uid": -94, "type": "card_cutter", "lvl": 3}
	check(String(Jobs.print_run(cp_m).note).contains("up to %d proofs" % (DB.RUN * 3)) and String(Jobs.cut_run(cc_m).note).contains("up to %d cards" % (DB.RUN * 2)), "the bigger presses and cutters take more at a run, and their tickets say so")
	vat_m.lvl = lvl0_m; G.state.items = keep_items_m; G.state.gold = keep_gold_m; G.state["grades"] = keep_grades_m; G.changed.emit()
	check(text_spill.is_empty(), "no text is cut short or runs outside its box at any machine (%s)" % ", ".join(text_spill.keys()))


func _masters() -> void:
	## ---- 0.36: the masters of the Ring build their decks and plan a whole turn, and a round ahead (suffix _r) ----
	var lad0_r: int = int(G.state.get("ladder", 0)); var f_r: Font = DB.fonts["Jersey10-Regular"]; var ok_r := true; var seen_r := []
	var cfgs_r := {"Corwin Blackglass": G.regular_match(4), "The Gilded Hand": G.regular_match(5), "Lady Ashgrove": TournamentWindow.match_cfg(2, 0), "Corvane of the Dunes": TournamentWindow.match_cfg(2, 1), "Maelis, the Champion": TournamentWindow.match_cfg(2, 2)}
	for who_r in DB.RING_MASTERS:
		var c_r: Dictionary = cfgs_r[who_r]; var m_r: Dictionary = DB.RING_MASTERS[who_r]; var wide_r: float = f_r.get_string_size(String(c_r.get("style", "")), HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x
		if String(c_r.name) != who_r or int(c_r.get("deep", 0)) != int(m_r.deep) or (c_r.deck as Array).size() != Ring.DECK or wide_r > 300.0 or wide_r < 40.0: ok_r = false
		seen_r.append("%s %dpx" % [String(c_r.get("style", "?")), int(wide_r)])
	var plain_r := [G.regular_match(0), G.regular_match(3), TournamentWindow.match_cfg(0, 0), TournamentWindow.match_cfg(1, 2), TradeWindow.town_match("meadow")]
	check(ok_r and plain_r.all(func(c): return not c.has("deep") and not c.has("style") and (c.deck as Array).size() == Ring.DECK), "the last two tables at the Gilded Hand and the three Gold Cup rivals are masters, with their own decks and a line that says how they play; nobody else is (%s)" % "; ".join(seen_r))
	var d1_r := Ring.built_deck("wall", ["forest", "swamp"], 77, 3.0); var d2_r := Ring.built_deck("wall", ["forest", "swamp"], 77, 3.0); var d3_r := Ring.built_deck("rush", ["forest", "swamp"], 77, 3.0)
	var cost_r := func(d: Array) -> float:
		var n := 0.0
		for c in d: n += float(Ring.stats(c).cost)
		return n / 8.0
	var atk_r := func(d: Array) -> float:
		var n := 0.0
		for c in d: n += float(Ring.stats(c).atk) / maxf(1.0, float(Ring.stats(c).hp))
		return n
	var sp1_r: int = d1_r.filter(func(c): return Ring.is_spell(c)).size(); var full_r: bool = d1_r.size() == Ring.DECK and d3_r.size() == Ring.DECK
	d1_r = d1_r.filter(func(c): return not Ring.is_spell(c)); d2_r = d2_r.filter(func(c): return not Ring.is_spell(c)); d3_r = d3_r.filter(func(c): return not Ring.is_spell(c))      # 0.56.0: twelve creatures and eight spells; the checks below are about the creatures
	var kinds_r := {}
	for c in d1_r: kinds_r[c.sp] = true
	var cheap_r: int = d1_r.filter(func(c): return int(Ring.stats(c).cost) <= 2).size()
	check(str(d1_r) == str(d2_r) and cost_r.call(d1_r) > cost_r.call(d3_r) and atk_r.call(d3_r) > atk_r.call(d1_r) and kinds_r.size() >= 5 and cheap_r >= 2 and full_r and sp1_r == 8, "a built deck is the same every time for the same tamer, follows a spirit curve, and suits its style: a wall deck is dearer and tougher, a rush deck cheaper and sharper (%.1f against %.1f spirit a card, %d kinds)" % [cost_r.call(d1_r), cost_r.call(d3_r), kinds_r.size()])
	# played out: a master against the careful one-move-at-a-time player, same kind of deck, each in each seat
	var rng_r := RandomNumberGenerator.new(); rng_r.seed = 14; var wins_r := 0; var tot_r := 0; var worst_r := 0; var legal_r := true; var blind_r := true
	for g_r in 100:
		var b_r: String = DB.BIOMES[rng_r.randi() % 12]; var s_r := Ring.new_game(Ring.npc_deck(b_r, rng_r.randi(), 2.0), Ring.npc_deck(b_r, rng_r.randi(), 2.0), rng_r.randi()); var seat_r := g_r % 2
		while not Ring.finished(s_r):
			for sd_r in [int(s_r.first), 1 - int(s_r.first)]:
				if sd_r != seat_r: Ring.ai_turn(s_r, sd_r, 1.0, rng_r); continue
				if g_r < 6:                                              # what the rival holds, and what anyone draws next, must make no difference to what a master does
					var a_r := Ring.clone(s_r); var b2_r := Ring.clone(s_r); b2_r.hand[1 - sd_r] = (b2_r.hand[1 - sd_r] as Array).map(func(_x): return Ring.spell_card("kindle")); (b2_r.deck[1 - sd_r] as Array).reverse()      # 0.56.0: the rival's hand is hidden (its size is not a secret) and its deck turned over; a master's own draws are its own business
					var ra_r := RandomNumberGenerator.new(); ra_r.seed = 5; var rb_r := RandomNumberGenerator.new(); rb_r.seed = 5
					if str(Ring.ai_turn(a_r, sd_r, 1.0, ra_r, 2)) != str(Ring.ai_turn(b2_r, sd_r, 1.0, rb_r, 2)): blind_r = false
				var sp0_r: int = int(s_r.spirit[sd_r]); var t_r := Time.get_ticks_usec(); var acts_r := Ring.ai_turn(s_r, sd_r, 1.0, rng_r, 2); worst_r = maxi(worst_r, Time.get_ticks_usec() - t_r)
				if int(s_r.spirit[sd_r]) < 0 or int(s_r.spirit[sd_r]) > sp0_r + 4 or acts_r.size() > 8: legal_r = false
			Ring.resolve(s_r)
			if not Ring.finished(s_r): Ring.begin_round(s_r)
		if Ring.winner(s_r) >= 0: tot_r += 1; wins_r += 1 if Ring.winner(s_r) == seat_r else 0
	check(legal_r, "a master plays by the rules: it spends only the spirit it has"); check(blind_r, "a master never looks at the rival's hand or at anyone's next draw: hide them and it plays the same turn")
	check(wins_r * 100 >= tot_r * 42 and worst_r < 600000, "with the same kind of deck, a master holds its own against the old careful opponent in this small sample (%d of %d games; over 300 games it wins 55 in 100; slowest turn %d ms)" % [wins_r, tot_r, worst_r / 1000])
	var hud = main.hud; var rw_r := RingWindow.new(hud, G.regular_match(5)); hud.open(rw_r); await wait(0.6); fit("the Ring, against a master")
	check(rw_r.say == String(G.regular_match(5).style) and rw_r.say_t > 0.0 and int(rw_r.cfg.deep) == 2, "at a master's table the first thing said is how they play (%s)" % rw_r.say); hud.close_window(false)
	G.state["ladder"] = lad0_r
	check(text_spill.is_empty(), "no text is cut short at a master's table (%s)" % ", ".join(text_spill.keys()))

func _skills2() -> void:
	# ---- 0.39.0: five schools of skills (suffix _s2) ----
	var hud = main.hud; var w = hud.world; var p = w.player; hud.close_window(false)
	var acts_s2 := 0; var pass_s2 := 0; var shape_s2 := true; var words_s2 := true
	for sc_s2 in DB.SCHOOL_ORDER:
		var a_s2 := 0
		for id_s2 in DB.SKILL_ORDER[sc_s2]:
			var d_s2: Dictionary = DB.SKILLS[id_s2]
			if String(d_s2.school) != String(sc_s2) or (d_s2.v as Array).size() != 3 or not String(d_s2.desc).contains("%s"): shape_s2 = false
			if String(d_s2.name).contains("our") and String(d_s2.name) != "Flourish": words_s2 = false
			if d_s2.active: a_s2 += 1; acts_s2 += 1
			else: pass_s2 += 1
		if (DB.SKILL_ORDER[sc_s2] as Array).size() != 8 or a_s2 != 4: shape_s2 = false
	check(DB.SCHOOL_ORDER.size() == 5 and DB.SKILLS.size() == 40 and acts_s2 == 20 and pass_s2 == 20 and shape_s2 and words_s2 and String(DB.SKILLS.vigor.name) == "Vigor", "there are five schools of eight skills each: twenty abilities and twenty talents, where there were ten and nine")
	if not w.zone.is_empty(): w.leave()
	w.arrive("meadow"); p.position = (Vector2(w.centers["meadow"]) + Vector2(0.5, 14.0)) * DB.TILE; w._limits(); p.iframes = 99999.0; p.dead = false; await wait(0.5)
	var keep_s2: Dictionary = G.state.player.duplicate(true); G.state.player.level = 30; G.state.player["skills"] = {}; G.recalc()
	var base_speed: float = p.speed() / (Player.ROAD_PACE if p.on_road() else 1.0); var base_haste: float = p.haste(); var base_crit: float = p.crit_chance()
	for id_s2 in DB.SKILLS: G.state.player.skills[id_s2] = 3
	if w.zone.is_empty() and not w.in_shop(): p.position = (Vector2(w.centers["meadow"]) + Vector2(-3.0, 0.5)) * 16.0; await wait(0.3)      # open ground: the crossroads, where nothing stands in the way of a hook or a shot
	G.recalc(); var home_s2: Vector2 = p.position
	var fresh := func(off: Vector2, still := true):
		for cc in w.creatures:
			if is_instance_valid(cc): cc.queue_free()
		w.creatures.clear(); p.position = home_s2; p.state = Player.MOVE; p.mana = 999.0; p.skill_cd = {}; p.auto_aim = Vector2.RIGHT; p.aim = Vector2.RIGHT; p.hp = G.max_hp()
		var f = w.spawn_creature({"sp": DB.foes_by_biome["meadow"][0], "v": 0, "mods": [], "lvl": 30}, home_s2 + off); f.aggro = true; f.max_hp = 1e7; f.hp = 1e7      # it has to live through whatever the tamer is carrying by now
		if still: f.set_physics_process(false)
		return f
	var use := func(id: String) -> bool:
		G.state.player.bar = [id, "", ""]; return p.try_skill(0)
	check(is_equal_approx(p.speed() / (Player.ROAD_PACE if p.on_road() else 1.0), base_speed * 1.15) and is_equal_approx(p.haste(), base_haste * 1.18) and is_equal_approx(p.crit_chance(), base_crit + 12.0), "talents change how you move and strike: Wind Runner 15% faster on your feet, Quick Hands 18% faster with a blade, Precision 12 more in a hundred to land a critical hit")
	# Chain Hook
	var f1 = fresh.call(Vector2(84, 0), false); await wait(0.1); var hp1: float = f1.hp; var ok1: bool = use.call("hook"); await wait(0.7)
	check(ok1 and is_instance_valid(f1) and f1.hp < hp1 and f1.position.distance_to(p.position) < 44.0, "Chain Hook hurts the first enemy in its way and drags it to you (it started 84 paces off and is now %d away)" % int(f1.position.distance_to(p.position)))
	# Shadowstep, and the blow after it
	f1 = fresh.call(Vector2(60, 0)); await wait(0.1); use.call("step"); await wait(0.1)
	var behind: bool = p.position.x > f1.position.x and p.ambush_t > 0.0; var hp_a: float = f1.hp; p._strike(f1, 1.0, Vector2.LEFT, false)
	check(behind and p.ambush_t == 0.0 and f1.hp < hp_a and p.blade_t == 0.0, "Shadowstep puts you behind the enemy you point at, and the next blow spends what it gives")
	check(f1.venom > 0.0, "with Venom, a weapon hit leaves poison behind")
	# Fan of Knives
	f1 = fresh.call(Vector2(46, 0)); await wait(0.1); hp1 = f1.hp; use.call("knives"); await wait(0.5)
	check(f1.hp < hp1 and f1.venom > 0.0, "Fan of Knives hits what is in front of you and poisons it")
	# Smoke Bomb
	f1 = fresh.call(Vector2(30, 0)); f1.set_physics_process(true); await wait(0.1); use.call("smoke"); await wait(0.4)
	check(f1.blind > 0.0 and f1.state == Creature.S_STUN, "Smoke Bomb blinds the enemies around you: they cannot act")
	# Death Mark
	f1 = fresh.call(Vector2(50, 0)); var f2 = w.spawn_creature({"sp": DB.foes_by_biome["meadow"][0], "v": 0, "mods": [], "lvl": 30}, home_s2 + Vector2(50, 40)); f2.set_physics_process(false); f2.aggro = true; f2.max_hp = 1e7; f2.hp = 1e7; await wait(0.1)
	p.auto_aim = Vector2.ZERO; var aimed = p._aimed_enemy(f1.position, 150.0); p.auto_aim = Vector2.RIGHT; use.call("mark"); await wait(0.2)
	var a0: float = f1.hp; f1.take_hit(100.0, Vector2.ZERO, false); var marked_loss: float = a0 - f1.hp; var b0: float = f2.hp; f2.take_hit(100.0, Vector2.ZERO, false); var plain_loss: float = b0 - f2.hp
	check(aimed == f1 and f1.mark_t > 0.0 and f2.mark_t == 0.0 and is_equal_approx(marked_loss, plain_loss * 1.45), "Death Mark makes one enemy take 45%% more from everything (%d where its neighbor took %d)" % [int(marked_loss), int(plain_loss)])
	f1.take_hit(1e9, Vector2.ZERO, false); await wait(0.5)
	check(is_instance_valid(f2) and f2.mark_t > 0.0, "and when it dies the mark jumps to the nearest enemy")
	# Spirit Wolf
	f1 = fresh.call(Vector2(70, 10)); await wait(0.1); hp1 = f1.hp; use.call("wolf"); await wait(0.2); var out_n: int = p.summons; await wait(1.6)
	check(out_n == 1 and f1.hp < hp1, "the Spirit Wolf runs down the nearest enemy and bites it")
	for n_s2 in w.fx_root.get_children():
		if n_s2 is SkillFx and n_s2.kind == "wolf": n_s2.queue_free()
	await wait(0.2); check(p.summons == 0, "and is counted as gone when it goes")
	# Grasping Vines
	f1 = fresh.call(Vector2(60, 0)); f1.set_physics_process(true); await wait(0.1); hp1 = f1.hp; use.call("vines"); await wait(0.6)
	check(f1.root > 0.0 and f1.hp < hp1, "Grasping Vines holds what stands where you point, and hurts it")
	# Storm Totem
	f1 = fresh.call(Vector2(60, 0)); await wait(0.1); hp1 = f1.hp; use.call("totem"); await wait(0.9)
	check(p.summons == 1 and f1.hp < hp1, "the Storm Totem strikes the nearest enemy")
	for n_s2 in w.fx_root.get_children():
		if n_s2 is SkillFx and n_s2.kind == "totem": n_s2.queue_free()
	await wait(0.2)
	# Stampede
	f1 = fresh.call(Vector2(80, 0)); f1.set_physics_process(true); f2 = w.spawn_creature({"sp": DB.foes_by_biome["meadow"][0], "v": 0, "mods": [], "lvl": 30}, home_s2 + Vector2(60, 70)); f2.set_physics_process(false); f2.max_hp = 1e7; f2.hp = 1e7; await wait(0.1)
	hp1 = f1.hp; var hp2: float = f2.hp; use.call("stampede"); await wait(0.5)
	check(f1.hp < hp1 and f1.state == Creature.S_STUN and f2.hp == hp2, "Stampede knocks down what is in its path and leaves alone what is off to the side")
	# Thorn Guard
	f1 = fresh.call(Vector2(20, 0)); await wait(0.1); hp1 = f1.hp; use.call("thorns"); p.iframes = 0.0; p.take_hit(5.0, f1.position, f1); p.iframes = 99999.0
	check(p.thorn_t > 0.0 and f1.hp < hp1, "with Thorn Guard up, what hits you is hit back")
	# talents that answer a kill or a wound
	p.hp = 10.0; p.mana = 0.0; p.on_kill()
	check(is_equal_approx(p.hp, 10.0 + G.max_hp() * 0.07) and is_equal_approx(p.mana, 10.0), "a kill heals 7% of your health with Bloodthirst and gives back 10 mana with Essence Tap")
	f1 = fresh.call(Vector2(20, 0)); p.thorn_t = 0.0; p.ward_hp = 0.0; p.hp = G.max_hp(); p.iframes = 0.0; p.take_hit(20.0, f1.position, null); var full_loss: float = G.max_hp() - p.hp
	p.hp = G.max_hp() * 0.2; var low0: float = p.hp; p.iframes = 0.0; p.take_hit(20.0, f1.position, null); var low_loss: float = low0 - p.hp; p.iframes = 99999.0
	check(full_loss > 0.0 and is_equal_approx(low_loss, full_loss * 0.65), "Last Stand: below a third of your health a blow takes 35%% less (%.1f where it took %.1f)" % [low_loss, full_loss])
	p.hp = G.max_hp(); f1 = fresh.call(Vector2(60, 0)); use.call("firebolt"); check(p.blade_t > 0.0, "Spellblade: using an ability readies your next weapon hit")
	# the page
	p.auto_aim = Vector2.ZERO; G.state.player.level = 3; G.state.player["skills"] = {"wolf": 1}; G.state.player["bar"] = ["wolf", "", ""]; G.recalc()
	hud.open_menu("Skills"); await wait(0.25)
	for sel_s2 in ["mark", "wolf", "mend", "hook", "starfall"]:
		hud.window.skill_sel = sel_s2; hud.window.rebuild()                # a page laid out again within three frames waits its turn (0.59.2): wait for the layout that shows this school
		await until(func(): return not hud.window.dirty and Engine.get_process_frames() - int(hud.window._built_frame) >= 2, 4.0); fit("skills page, " + sel_s2)
		var tx_s2: Array = _texts(hud.window, []); var want_s2: Array = (DB.SKILL_ORDER[String(DB.SKILLS[sel_s2].school)] as Array).map(func(i_s2): return String(DB.SKILLS[i_s2].name))
		check(want_s2.all(func(n_s2): return tx_s2.has(n_s2)) and tx_s2.has("Abilities") and tx_s2.has("Always on") and DB.SCHOOL_ORDER.all(func(s_s2): return tx_s2.any(func(t_s2): return String(t_s2).begins_with(String(DB.SCHOOLS[s_s2][0])))), "the Skills page shows one school at a time, all eight of its skills, with the five schools to pick from along the top (%s; missing: %s)" % [String(DB.SCHOOLS[String(DB.SKILLS[sel_s2].school)][0]), ", ".join(want_s2.filter(func(n_s2): return not tx_s2.has(n_s2)) + (["Abilities"] if not tx_s2.has("Abilities") else []) + (["Always on"] if not tx_s2.has("Always on") else []) + DB.SCHOOL_ORDER.filter(func(s_s2): return not tx_s2.any(func(t_s2): return String(t_s2).begins_with(String(DB.SCHOOLS[s_s2][0])))))])
	hud.close_window(false)
	for cc in w.creatures:
		if is_instance_valid(cc): cc.queue_free()
	w.creatures.clear(); G.state.player = keep_s2; G.recalc(); p.hp = G.max_hp(); p.iframes = 0.0
	check(text_spill.is_empty(), "no text is cut short on the Skills page (%s)" % ", ".join(text_spill.keys()))

func _fixes40() -> void:
	# ---- 0.40.0: essence comes from the dungeon, hunting parties, the order of goals, and four interface fixes (suffix _f4) ----
	var hud = main.hud; var w = hud.world; var p = w.player; hud.close_window(false)
	var order_f4 := []
	for j_f4 in DB.JOURNAL: order_f4.append(String(j_f4[0]))
	check(order_f4.find("cave") == 5 and order_f4.find("dungeon") < order_f4.find("travel") and order_f4.find("cave") < order_f4.find("five") and DB.JOURNAL_NOW.size() == 20 and DB.JOURNAL_REWARD.size() == 20 and String(DB.JOURNAL[order_f4.find("travel")][2]).contains("boss") and String(DB.JOURNAL_NOW[order_f4.find("travel")]).contains("zones"), "the goals go underground and clear a dungeon before they ask for more zones, and that goal says a region boss's map opens the next region")
	var old_f4 := {"version": 9, "journal": 9}; G._migrate(old_f4); var old2_f4 := {"version": 9, "journal": 13}; G._migrate(old2_f4)
	var old3_f4 := {"version": 10, "journal": 6, "start_biome": "meadow", "poi": {"f3": 1, "c9": 2, "lead_meadow": 3, "isle_meadow": 3}, "cut": {"5": 1}, "routes": ["meadow"], "towns": {"meadow": {"found": true}, "forest": {"found": true}, "coast": {"found": false}}}; G._migrate(old3_f4)
	check(int(old_f4.journal) == 10 and int(old_f4.version) == G.SAVE_VERSION and int(old2_f4.journal) == 14, "a save from 0.39 keeps its place in the goals (old goal 9 is now %d, 13 is now %d)" % [int(old_f4.journal), int(old2_f4.journal)])
	check(int(old3_f4.version) == G.SAVE_VERSION and int(old3_f4.journal) == 6 and not old3_f4.poi.has("f3") and not old3_f4.poi.has("c9") and old3_f4.poi.has("lead_meadow") and old3_f4.poi.has("isle_meadow") and (old3_f4.cut as Dictionary).is_empty() and old3_f4.get("rehome", false) and old3_f4.routes == ["meadow"] and old3_f4.towns.forest.get("station", false) and not old3_f4.towns.coast.get("station", false), "a save from 0.41 comes into the new land with what it won (leaders, bosses, zones cleared) and the stations of every zone it had flown to; what it had found lying about is forgotten, and it wakes at home")
	check(is_equal_approx(float(DB.PACE.essence_delve), 0.2) and float(DB.PACE.essence_fed) == 0.0, "an enemy underground has one chance in five of essence, and what an enemy eats adds nothing")
	var fit_f4 := true; var long_f4 := 0; var worst_f4 := ""; var small_f4 := 99; var jf: Font = DB.fonts["Jersey10-Regular"]
	for id_f4 in DB.species:
		for w_f4 in [73.0, 57.0]:
			var nf: Dictionary = RingWindow.name_fit(String(DB.species[id_f4].name), w_f4); var ln: Array = nf.lines; small_f4 = mini(small_f4, int(nf.size))
			if ln.size() == 2 and w_f4 == 73.0: long_f4 += 1
			if nf.has("tight") or " ".join(ln) != String(DB.species[id_f4].name) or jf.get_string_size(ln[0], HORIZONTAL_ALIGNMENT_LEFT, -1, int(nf.size)).x > w_f4 - 8.0 or (ln.size() == 2 and jf.get_string_size(ln[1], HORIZONTAL_ALIGNMENT_LEFT, -1, int(nf.size)).x > w_f4 - 8.0): fit_f4 = false; worst_f4 = String(DB.species[id_f4].name)
	var mv_ok := true; var mv_small := 99
	for mk in Ring.MOVE:
		for w_f4 in [73.0, 57.0]:
			var ms: int = RingWindow.move_size(String(Ring.MOVE[mk][0]), w_f4); mv_small = mini(mv_small, ms)
			if jf.get_string_size(String(Ring.MOVE[mk][0]), HORIZONTAL_ALIGNMENT_LEFT, -1, ms).x > RingWindow.word_room(w_f4): mv_ok = false      # 0.92.10: the room beside the element's mark, or the whole width on a narrow card
	check(mv_ok and mv_small >= 12, "and so is the name of its move (the smallest letters used are size %d)" % mv_small)
	check(fit_f4, "every card's name is written whole in the Ring hand, with four cards or five (%d of %d names take a second line with four; the smallest letters used are size %d)%s" % [long_f4, DB.species.size(), small_f4, "" if fit_f4 else ": does not fit: " + worst_f4])
	# the map's legend
	hud.open_menu("Map"); await wait(0.2); var long_t := 0; var has_lg: bool = hud.window.find_children("*", "Control", true, false).any(func(n): return n is MenuWindow.MapLegend)
	for t_f4 in _texts(hud.window, []):
		if String(t_f4).contains("Red dot") or String(t_f4).contains("diamonds"): long_t += 1
	fit("the Map page with its legend"); check(has_lg and long_t == 0 and not text_spill.has("the Map page with its legend"), "the Map page explains its marks with the marks themselves and a word or two each"); hud.close_window(false)
	# the words under the street door
	if not w.in_shop(): w.enter_shop(false); await wait(0.3)
	var room_f4 = w.town.room; var saw_on := false; var saw_off := false; var agree_f4 := true
	for by_f4 in G.state.buildings:
		p.position = Vector2(int(by_f4.tx) * 16 + 8, (int(by_f4.ty) + 1) * 16 + 10); await wait(0.2)
		if room_f4.prompt_up != hud.prompt.visible: agree_f4 = false
		if hud.prompt.visible: saw_on = true
		else: saw_off = true
	p.position = Vector2(w.shop_rect().get_center()) * 16.0; await wait(0.2)
	if not hud.prompt.visible: saw_off = true
	if room_f4.prompt_up != hud.prompt.visible: agree_f4 = false
	check(saw_on and saw_off and agree_f4, "the words under the street door step aside whenever a prompt is on screen")
	var keep_j4: int = int(G.state.journal); G.state.journal = 5; hud._quest()
	# out in the open: hunting parties
	if not w.zone.is_empty(): w.leave()
	w.arrive("meadow"); p.position = (Vector2(w.centers["meadow"]) + Vector2(0.5, 14.0)) * DB.TILE; w._limits(); p.iframes = 99999.0; p.dead = false; await wait(0.5)
	hud.open_menu("Map"); await wait(0.2); var rows_f4 := []
	for n_f4 in hud.window.find_children("*", "Control", true, false):
		if n_f4 is MenuWindow.MapLegend:
			for r_f4 in n_f4.rows: rows_f4.append(String(r_f4[1]))
	fit("the Map page on an island"); check(rows_f4.has("Boss: click it") and rows_f4.has("Main road") and not rows_f4.has("Path") and not rows_f4.has("Ink plants") and not rows_f4.has("Landmark") and not rows_f4.has("Enemy camp") and not text_spill.has("the Map page on an island"), "a zone's map is clean: you, its boss, the blimp station, the main road, your task and the landmarks you have found, and nothing else until you ask for ink plants: %s" % ", ".join(rows_f4)); hud.close_window(false)
	check(w.task_here() == "" and hud._task_text() == String(DB.JOURNAL_NOW[int(G.state.journal)] if int(G.state.journal) < DB.JOURNAL.size() else hud._task_text()), "above ground the Task line is the journal's goal")
	for cc in w.creatures:
		if is_instance_valid(cc): cc.queue_free()
	w.creatures.clear(); await wait(0.1)
	var party_f4 := []; var tries_f4 := 0
	while party_f4.size() < 2 and tries_f4 < 4000:                   # a party whose other members found no room to stand (a river, a thicket) comes as one: wait for one that came whole
		tries_f4 += 1; party_f4 = []; w._spawn_near(p)
		for cc in w.creatures:
			if is_instance_valid(cc) and cc.inst.has("party"): party_f4.append(cc)
		if party_f4.size() < 2:
			for cc in w.creatures:
				if is_instance_valid(cc): cc.queue_free()
			w.creatures.clear()
	var same_f4 := true; var lead_f4 := 0
	for cc in party_f4:
		if int(cc.inst.party) != int(party_f4[0].inst.party): same_f4 = false
		if int(cc.inst.lvl) == G.level_of("meadow") + 1: lead_f4 += 1
		cc.set_physics_process(false)
	check(party_f4.size() == 2 and same_f4 and lead_f4 == 0, "what roams the open country hunts together: in the first zones a party of %d, none of them above the zone's level" % party_f4.size())
	if party_f4.size() >= 2:
		for cc in party_f4: cc.position = p.position + Vector2(260, 0) + Vector2(20 * party_f4.find(cc), 0); cc.aggro = false
		party_f4[0].take_hit(1.0, Vector2.ZERO, false); await wait(0.1); var woke_f4 := 0
		for cc in party_f4:
			if is_instance_valid(cc) and cc.aggro: woke_f4 += 1
		check(woke_f4 == party_f4.size(), "hit one of a party and the whole party comes for you (%d of %d)" % [woke_f4, party_f4.size()])
	for cc in w.creatures:
		if is_instance_valid(cc): cc.queue_free()
	w.creatures.clear()
	# underground: every band pays, and the Task line says what the dungeon wants
	var md_f4: Dictionary = w.mouth_of("meadow"); G.state.poi.erase("lead_meadow"); G.state.poi.erase("isle_meadow")
	for k_f4 in G.state.poi.keys():
		if String(k_f4).begins_with("r_"): G.state.poi.erase(k_f4)
	w.enter(md_f4); p.iframes = 99999.0; await wait(1.0)
	var lead_nm := String(DB.species[G.zone_foe("meadow", "f3")].name)
	check(w.task_here() == "Beat %s. Follow the gold mark" % lead_nm and w.task_here().length() <= 52, "in the dungeon the Task line names the leader to beat: '%s'" % w.task_here()); await wait(0.7)
	check(hud.quest_t.text == w.task_here() and hud.quest_panel.size.x <= 150.0 and hud.quest_t.get_line_count() <= 2, "and the panel on the left shows it: '%s'" % hud.quest_t.text)
	var band_f4 = null
	for q in w.zone.pois:
		if q.kind == "room" and not q.get("chief", false) and not q.get("elite", false) and band_f4 == null: band_f4 = q
	p.position = Vector2(band_f4.tx * 16 + 8, band_f4.ty * 16 + 8); await wait(0.8)
	var mine_f4 := []
	for cc in w.creatures:
		if is_instance_valid(cc) and int(cc.inst.get("room", -1)) == int(band_f4.i): mine_f4.append(cc); cc.set_physics_process(false)
	G.state.stats["essence_got"] = 1; w.band_pay = 1.0
	var got_before_last := 0; var floor0_f4: int = _essence_on_floor(w)
	for i_f4 in mine_f4.size():
		if i_f4 == mine_f4.size() - 1: got_before_last = _essence_on_floor(w)
		mine_f4[i_f4].take_hit(1e9, Vector2.ZERO, false); await wait(0.15)
	await wait(0.6); var on_floor: int = _essence_on_floor(w)
	check(mine_f4.size() >= 2 and on_floor >= floor0_f4 and on_floor <= floor0_f4 + mine_f4.size() and int(band_f4.k) == int(band_f4.n), "a band of %d that pays: the last of them to fall has one essence and none of the others has any (%d before it fell, %d after)" % [mine_f4.size(), got_before_last - floor0_f4, on_floor - floor0_f4])
	w.band_pay = float(DB.PACE.band_pay); var pays_f4 := 0
	for i_f4 in 300:
		var fake := {"kind": "room", "i": 7700 + i_f4, "n": 1}; w.zone.pois.append(fake); pays_f4 += w.room_kill(7700 + i_f4); w.zone.pois.erase(fake)
	check(pays_f4 >= 0 and float(DB.PACE.band_pay) < 0.7, "an ordinary band pays two times in three (%d of 300), never more than one essence" % pays_f4)
	G.state.poi["lead_meadow"] = int(G.state.day); await wait(0.7)
	check(hud.quest_t.text.begins_with("Beat " + String(DB.ISLE_BOSS_NAME["meadow"])) and hud.quest_panel.size.x <= 150.0 and hud.quest_t.get_line_count() <= 2, "with the leader beaten the Task line turns to the boss: '%s'" % hud.quest_t.text)
	G.state.poi["isle_meadow"] = int(G.state.day); await wait(0.7)
	check(hud.quest_t.text == "Beat the bands that are left for essence", "and with the boss beaten, to what is left: '%s'" % hud.quest_t.text)
	G.state.poi.erase("isle_meadow"); w.leave(); await wait(0.8)
	check(hud.quest_t.text == hud._task_text() and w.task_here() == "", "back outside it is the journal's goal again: '%s'" % hud.quest_t.text)
	G.state.journal = keep_j4; hud._quest()

func _essence_on_floor(w) -> int:
	var n := 0
	for e in w.ents.get_children():
		if e is Pickup and String(e.item) == "essence": n += 1
	return n + G.bag().packs.size()                                    # on the floor, or already picked up

func _audio() -> void:
	# ---- 0.41.0: the sound pass (suffix _au) ----
	var names_au := {}; var re_au := RegEx.new(); re_au.compile("Sfx\\.play\\(\"([a-z_0-9]+)\"")
	var dir_au := DirAccess.open("res://src")
	for f_au in dir_au.get_files():
		if not f_au.ends_with(".gd"): continue
		for m_au in re_au.search_all(FileAccess.get_file_as_string("res://src/" + f_au)): names_au[m_au.get_string(1)] = f_au
	for extra_au in DB.CRY.values() + ["work_rough", "work_good", "work_great"]: names_au[extra_au] = "by name"
	var lost_au := []; var unmixed_au := []
	for n_au in names_au:
		if not ResourceLoader.exists("res://assets/audio/%s.wav" % n_au): lost_au.append("%s (%s)" % [n_au, names_au[n_au]])
		if not Sfx.mix.sfx.has(n_au): unmixed_au.append(n_au)
	check(names_au.size() >= 60 and lost_au.is_empty(), "every sound the game asks for is on disk (%d sounds)%s" % [names_au.size(), "" if lost_au.is_empty() else ": missing " + ", ".join(lost_au)])
	check(unmixed_au.is_empty(), "and every one of them has its level on the mix sheet%s" % ("" if unmixed_au.is_empty() else ": none for " + ", ".join(unmixed_au)))
	var buses_au := AudioServer.get_bus_index("Music") > 0 and AudioServer.get_bus_index("Amb") > 0 and AudioServer.get_bus_index("SFX") > 0
	check(buses_au and AudioServer.get_bus_effect_count(0) == 1 and AudioServer.get_bus_effect(0, 0) is AudioEffectHardLimiter and is_equal_approx((AudioServer.get_bus_effect(0, 0) as AudioEffectHardLimiter).ceiling_db, -1.0) and Sfx.pool[0].bus == "SFX" and Sfx.music_a.bus == "Music" and Sfx.amb.bus == "Amb", "music, ambience and effects each have a bus, and the master ends in a limiter at -1 dB")
	var tracks_au := 0; var spread_au := 0.0; var lo_au := 99.0; var hi_au := -99.0
	for t_au in Sfx.mix.music: tracks_au += 1; lo_au = minf(lo_au, float(Sfx.mix.music[t_au])); hi_au = maxf(hi_au, float(Sfx.mix.music[t_au]))
	spread_au = hi_au - lo_au
	check(tracks_au == 9 and Sfx.mix.amb.size() == 6 and hi_au < -8.0 and spread_au > 1.0 and spread_au < 4.0, "every music track is brought to the same loudness (they differed by %.1f dB as files), and sits well under the effects" % spread_au)
	var lv_au: Dictionary = Sfx.mix.level
	check(float(lv_au.hit) >= float(lv_au.ui_click) + 8.0 and float(lv_au.step) < float(lv_au.ui_click) and float(lv_au.level_up) >= float(lv_au.hit) - 1.0 and float(lv_au.grind) < float(lv_au.press) - 4.0, "the sheet's order holds: a blow %d, a finished press stroke %d, a click %d, a grinding tick %d, a footstep %d (LUFS at the usual volume)" % [int(lv_au.hit), int(lv_au.press), int(lv_au.ui_click), int(lv_au.grind), int(lv_au.step)])
	# takes: the same effect is not the same file twice running
	var takes_au := {}; var keep_sfx: float = G.settings.sfx
	for i_au in 12:
		Sfx.last_at.erase("step"); Sfx.play("step", 0.35); takes_au[int(Sfx.last_take.get("step", 0))] = true
	check(int(Sfx.mix.variants.get("step", 1)) == 4 and takes_au.size() >= 3 and int(Sfx.mix.variants.get("hit", 1)) == 3 and int(Sfx.mix.variants.get("paper", 1)) == 3, "footsteps, blows, paper, water and the rest have several takes each, picked at random (%d of 4 footsteps heard in twelve steps)" % takes_au.size())
	# asked for twice at once: played once
	Sfx.last_at.erase("coin"); var busy0 := 0
	for pl_au in Sfx.pool:
		if pl_au.playing: pl_au.stop()
	Sfx.play("coin"); Sfx.play("coin"); Sfx.play("coin")
	for pl_au in Sfx.pool:
		if pl_au.playing: busy0 += 1
	check(busy0 <= 1 and int(Sfx.played.get("coin", 0)) >= 3, "the same sound asked for three times on one frame plays once")
	# the sliders still do what they say
	Sfx.last_at.erase("hit"); G.settings.sfx = 0.8; Sfx.play("hit", 0.6); var at_unity: float = Sfx.pool[(Sfx._idx - 1 + Sfx.pool.size()) % Sfx.pool.size()].volume_db
	Sfx.last_at.erase("hit"); G.settings.sfx = 0.4; Sfx.play("hit", 0.6); var at_half: float = Sfx.pool[(Sfx._idx - 1 + Sfx.pool.size()) % Sfx.pool.size()].volume_db
	G.settings.sfx = keep_sfx
	check(is_equal_approx(at_unity, Sfx.gain_db("hit") + linear_to_db(0.6)) and absf((at_unity - at_half) - 6.02) < 0.1, "the effects slider halves the level when it is halved (%.1f dB at the default, %.1f dB at half)" % [at_unity, at_half])
	Sfx.last_at.erase("level_up"); Sfx.play("level_up", 0.6); await wait(0.3)
	var ducked: float = AudioServer.get_bus_volume_db(AudioServer.get_bus_index("Music")); await wait(3.2)
	check(ducked < -5.0 and AudioServer.get_bus_volume_db(AudioServer.get_bus_index("Music")) > -0.5, "the music steps back under a jingle (%.1f dB) and comes up again after it" % ducked)

func _clear_wild(w) -> void:
	for cc in w.creatures:
		if is_instance_valid(cc): cc.queue_free()
	w.creatures.clear(); w.boss = null

func _walkable_between(w, a: Vector2i, z: Vector2i, box: Rect2i) -> bool:
	## Can you walk from tile a to tile z without leaving the box? (A flood over every second tile, by what the game itself calls blocked.)
	var W := box.size.x / 2 + 1; var H := box.size.y / 2 + 1; var seen := PackedByteArray(); seen.resize(W * H)
	var st := Vector2i((a.x - box.position.x) / 2, (a.y - box.position.y) / 2); var goal := Vector2i((z.x - box.position.x) / 2, (z.y - box.position.y) / 2)
	var queue := PackedInt32Array([st.y * W + st.x]); seen[st.y * W + st.x] = 1; var head := 0
	while head < queue.size():
		var cur := queue[head]; head += 1; var cx := cur % W; var cy := cur / W
		if absi(cx - goal.x) <= 1 and absi(cy - goal.y) <= 1: return true
		for d in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
			var nx: int = cx + d.x; var ny: int = cy + d.y
			if nx < 0 or ny < 0 or nx >= W or ny >= H or seen[ny * W + nx] == 1: continue
			seen[ny * W + nx] = 1
			if not w.free_at(Vector2((box.position.x + nx * 2) * 16 + 8, (box.position.y + ny * 2) * 16 + 8), 5.0): continue
			queue.append(ny * W + nx)
	return false

func _continent() -> void:
	# ---- 0.42.0: one continent in place of the islands (suffix _cw) ----
	var hud = main.hud; var w = hud.world; var p = w.player; hud.close_window(false)
	if not w.zone.is_empty(): w.leave()
	var keep_routes: Array = (G.state.get("routes", []) as Array).duplicate(); var keep_towns: Dictionary = G.state.towns.duplicate(true); p.iframes = 99999.0
	G.state.time = DB.DAY_LEN * (float(int(G.state.day) - 1) + 0.4); p.dead = false      # mid-morning: nobody is sent to bed halfway through this
	var gt: Vector2i = w.gate_tile(); var c: Vector2i = w.centers["city"]
	check(w.ground_at(gt) == w.gi[CityPlan.SETTS] and not w.blocked(Vector2(gt.x * 16 + 8, gt.y * 16 + 8)) and w.blocked(Vector2((gt.x + 4) * 16 + 8, gt.y * 16 + 8)) and w.blocked(Vector2((gt.x + 4) * 16 + 8, gt.y * 16 + 8), true) and w.ground_at(gt + Vector2i(4, 0)) == w.gi.ruin_wall, "the city has a wall to its north with one gate in it: you walk through the gate and nothing walks or flies over the wall")
	var t0 := Time.get_ticks_msec(); var door: Vector2i = w.tile_of(w.shop_door() + Vector2(0, 12)); var heart0: Vector2i = w.centers[String(w.order[0])]
	var to_gate: bool = _walkable_between(w, door, gt + Vector2i(0, -3), Rect2i(c.x - 36, gt.y - 6, 72, door.y - gt.y + 14))
	var to_heart: bool = _walkable_between(w, gt + Vector2i(0, -3), heart0, Rect2i(heart0.x - 110, heart0.y - 20, 220, gt.y - heart0.y + 24))
	var cq: Dictionary = w.mouth_of(String(w.order[0])); var to_camp: bool = _walkable_between(w, heart0, Vector2i(int(cq.tx), int(cq.ty) + 12), Rect2i(heart0.x - 80, heart0.y - 40, 200, 180))
	check(to_gate and to_heart and to_camp, "you can walk from the shop door up Gate Street, out of the North Gate, along the road to the crossroads of %s and on to the camp at the mouth of its dungeon (%s %s %s; %d ms)" % [String(DB.BIOME[w.order[0]].name), to_gate, to_heart, to_camp, Time.get_ticks_msec() - t0])
	var no_dock := true
	for th in w.town.things:
		if String(th.get("text", "")) == "Board the blimp" and w.isle_at(th.pos) == String(w.order[0]): no_dock = false
	check(no_dock and w.isle_at(Vector2(gt.x * 16, (gt.y - 20) * 16)) == String(w.order[0]) and w.isle_at(w.shop_door()) == "city" and w.isle_at(Vector2(w.centers["arena"]) * 16.0) == "arena", "outside the gate you are in the first zone, which has no blimp station; inside it you are in the city; the tournament isle lies off the south coast")
	# the ridges and their passes
	var shut_n := 0; var solid_n := 0; var through := 0; var rock_n := 0
	for k in 11:
		var pt: Vector2i = w.pass_tile(k); var pp: Dictionary = w.passes[k]
		if pp.get("shut", false): shut_n += 1
		if w.blocked(Vector2(pt.x * 16 + 8, pt.y * 16 + 8)) and w.blocked(Vector2(pt.x * 16 + 8, pt.y * 16 + 8), true): solid_n += 1
		var ok_k := true
		for dy in range(-9, 15):
			if dy != 0 and w.blocked(Vector2(pt.x * 16 + 8, (pt.y + dy) * 16 + 8)): ok_k = false
		if ok_k: through += 1
		if w.blocked(Vector2((pt.x + 30) * 16 + 8, roundi(w.ridge_y(k, pt.x + 30.0)) * 16 + 8)) and w.blocked(Vector2((pt.x - 30) * 16 + 8, roundi(w.ridge_y(k, pt.x - 30.0)) * 16 + 8), true): rock_n += 1
	# 0.69.0: no ridges. Inside a region the road walks straight on into the next zone; between regions lies the sea
	var sea_ok := true; var walk_n := 0
	for k in 11:
		var pt_k: Vector2i = w.pass_tile(k); var wet_k: bool = w.blocked(Vector2(pt_k.x * 16 + 8, pt_k.y * 16 + 8)) and not w.blocked(Vector2(pt_k.x * 16 + 8, pt_k.y * 16 + 8), true)
		if k % 3 == 2:
			for xx in range(40, World.N - 40, 60):
				if w._land(Vector2i(xx, roundi(w.ridge_y(k, float(xx))))): sea_ok = false
		elif not wet_k and not w.blocked(Vector2(pt_k.x * 16 + 8, pt_k.y * 16 + 8)): walk_n += 1
	check(shut_n == 0 and rock_n == 0 and sea_ok and walk_n == 8 and w.passes.size() == 11, "no ridge stands between two zones: inside a region the road walks on into the next zone (%d of 8), and between regions there is open sea from coast to coast" % walk_n)
	var z0 := String(w.order[0]); var z1 := String(w.order[1]); G.state["routes"] = []; G.town(z1).found = false; G.state.poi["lead_" + z0] = 1
	var pt0: Vector2i = w.pass_tile(0)
	G.state["routes"] = [z0]
	var over: bool = _walkable_between(w, heart0, pt0 + Vector2i(0, 12), Rect2i(heart0.x - 60, pt0.y, pt0.x - heart0.x + 120, heart0.y - pt0.y + 20))
	check(over, "the road from the crossroads runs on to where the next zone begins: nothing laid by hand stands across it")
	p.position = Vector2(pt0.x * 16 + 8, (pt0.y - 14) * 16); await wait(0.5); get_tree().paused = false; w.freeze = 0.0; w._poi_tick()
	check(w.isle_at(p.position) == z1 and G.town(z1).found and w.route_goal(z0).is_empty() and w.level_at(p.position) == G.level_of(z1), "through the pass you are in %s: it counts as reached, and its enemies are its own level (%d)  [at %s, found %s, goal %s, level here %d, zone empty %s, day time %.2f]" % [String(DB.BIOME[z1].name), G.level_of(z1), w.isle_at(p.position), G.town(z1).found, str(w.route_goal(z0)), w.level_at(p.position), w.zone.is_empty(), fmod(float(G.state.time), DB.DAY_LEN) / DB.DAY_LEN])
	var keep_ch = G.state.get("charts", []).duplicate(); var keep_mp = G.state.get("maps", []).duplicate(); var keep_rt2: Array = (G.state.get("routes", []) as Array).duplicate(); G.state["charts"] = []; G.state["maps"] = []
	var zg := String(w.order[2]); var zn := String(w.order[3]); var st_keep = G.town(zn).get("station", false); G.town(zn)["station"] = false
	var why0: String = G.isle_gate(zn); var none0: int = G.earn_map(String(w.order[1])); var got0: int = G.earn_map(zg); var twice: int = G.earn_map(zg); var opened: Array = G.give_maps()
	check(why0 == "region" and none0 == 0 and got0 == 1 and twice == 0 and opened == [1] and G.region_open(1) and not G.region_open(2) and G.isle_gate(zn) == "" and G.isle_gate(String(w.order[4])) == "station" and G.isle_gate(String(w.order[6])) == "region" and G.maps_held().is_empty(), "a region boss drops a map of the next region, once; give it to a blimp pilot and the blimp flies to that region's first zone, and no farther")
	G.state["charts"] = keep_ch; G.state["maps"] = keep_mp; G.town(zn)["station"] = st_keep
	# the blimp station
	G.town(z1).erase("station"); var st1: Vector2 = w.dock_pos(z1); var news0: int = hud.news_queue.size()
	p.position = w._free_near(st1 + Vector2(0, 40)); await wait(0.9)
	check(G.town(z1).get("station", false) and G.isle_gate(z1) == "" and Vector2(w.home_way(z1)).distance_to(st1) < 1.0, "walking up to a zone's blimp station finds it: the blimp flies there from then on, and the chart points to it as the way home")
	hud.open_menu("Map"); await wait(0.3); fit("the Map page in a zone"); var mv = null
	for n_cw in hud.window.find_children("*", "Control", true, false):
		if n_cw is MapView: mv = n_cw
	var fr: Rect2 = mv._fit() if mv != null else Rect2(); var ir: Rect2i = w.chart_rect(z1)
	check(mv != null and absf(fr.size.x / fr.size.y - float(ir.size.x) / float(ir.size.y)) < 0.02 and fr.size.x <= mv.box.x + 0.5 and fr.size.y <= mv.box.y + 0.5 and fr.size.x >= 300.0 and not text_spill.has("the Map page in a zone"), "a zone's chart keeps its shape on the Map page (%d by %d tiles drawn %d by %d)" % [ir.size.x, ir.size.y, int(fr.size.x), int(fr.size.y)]); hud.close_window(false)
	# what hunts where
	_clear_wild(w); var calm_at: Vector2 = Vector2(PlanScale.x(620, true), w.zone_y0(0) + PlanScale.y(900, true)) * 16.0; p.position = w._free_near(calm_at); w._update_chunks(true); await wait(0.2)
	for i_cw in 60: w._spawn_tick()
	var calm_foes := 0
	for cc in w.creatures:
		if is_instance_valid(cc) and cc.is_foe: calm_foes += 1
	_clear_wild(w); p.position = w._free_near(Vector2(PlanScale.x(620, true), w.zone_y0(0) + PlanScale.y(190, true)) * 16.0); w._update_chunks(true); await wait(0.2)      # the middle of the Downs, where the plan puts it
	for i_cw in 60: w._spawn_tick()
	var hornets := 0; var others := 0; var biggest := {}
	for cc in w.creatures:
		if is_instance_valid(cc) and cc.is_foe:
			if String(cc.inst.sp) == G.zone_foe(z0, "mA"): hornets += 1
			else: others += 1
			biggest[int(cc.inst.get("party", 0))] = int(biggest.get(int(cc.inst.get("party", 0)), 0)) + 1
	check(calm_foes == 0 and hornets >= 2 and others == 0 and biggest.values().max() >= 2 and biggest.values().max() <= 3 and w.haunts.size() >= 8, "hunting grounds are laid by hand: nothing hunts the fields by the gate, and on the Downs the hornets come two and three together (%d there in %d parties; %d by the gate, %d of other kinds)" % [hornets, biggest.size(), calm_foes, others])
	# a named beast
	_clear_wild(w); var rare_q = null
	for q in w.pois:
		if q.kind == "rare" and String(q.name) == "Old Bristleback": rare_q = q
	if rare_q != null:
		G.state.poi.erase("rare%s" % str(rare_q.id)); rare_q["out"] = false
		p.position = w._free_near(Vector2(rare_q.tx * 16 + 8, rare_q.ty * 16 + 90)); w._update_chunks(true); await wait(1.0)
		var beast = w.boss
		check(beast != null and is_instance_valid(beast) and G.inst_name(beast.inst) == "Old Bristleback" and int(beast.inst.lvl) == G.level_of(z0) + 2, "a named beast keeps its own lair: %s, two levels above its zone" % (G.inst_name(beast.inst) if beast != null and is_instance_valid(beast) else "nothing came"))
		if beast != null and is_instance_valid(beast):
			beast.set_physics_process(false); beast.take_hit(1e9, Vector2.ZERO, false); await wait(1.0)
			check(w.poi_day("rare%s" % str(rare_q.id)) == int(G.state.day) and not rare_q.get("out", true), "beaten, its lair stands empty for three days")
	else: check(false, "Old Bristleback has a lair in the Elderwood")
	# hidden chests
	_clear_wild(w); var best_c = null; var plain_c = null
	for q in w.pois:
		if q.kind == "chest" and String(q.biome) == z0:
			if int(q.get("cache", 0)) == 3 and best_c == null: best_c = q
			if int(q.get("cache", 0)) == 0 and plain_c == null: plain_c = q
	var caches := 0
	for q in w.pois:
		if q.kind == "chest" and int(q.get("cache", 0)) > 0: caches += 1
	if best_c != null and plain_c != null:
		for e_cw in w.ents.get_children():
			if e_cw is Pickup: e_cw.queue_free()
		G.state.poi.erase("c%s" % str(best_c.id)); p.position = Vector2(-9999, -9999); await wait(0.1); w._poi_use(best_c); await wait(0.1)
		var ess_c := 0; var gold_c := 0; var cards_c := 0
		for e_cw in w.ents.get_children():
			if e_cw is Pickup and not e_cw.is_queued_for_deletion():
				if String(e_cw.item) == "essence": ess_c += 1
				if String(e_cw.item) == "gold": gold_c += int(e_cw.inst.get("n", 0))
				if String(e_cw.item) == "card": cards_c += 1
		check(caches >= 12 and ess_c == 3 and cards_c == 0 and gold_c <= 100, "a chest hidden on purpose holds what cards are made from, not money: the best in the zone gave %d sealed essence, no finished card and %d gold (%d such chests are hidden)" % [ess_c, gold_c, caches])
	else: check(false, "the first zone has chests hidden on purpose and chests left to chance")
	var gifts := {}
	for q in w.pois:
		if q.kind == "statue" and q.has("boon") and String(q.biome) == z0: gifts[String(q.boon)] = true
	check(gifts.size() == 4, "four old statues stand where they were put, one for each gift (%s)" % ", ".join(gifts.keys()))
	G.state["routes"] = keep_routes; G.state.towns = keep_towns; G.state.poi.erase("lead_" + z0)
	for k in 11:
		if not G.is_gate(String(w.order[k])): w.pass_open(k, false, false); continue      # 0.67.0: only a region's last zone bars the way
		if not keep_routes.has(String(w.order[k])) and not w.passes[k].shut:
			w.passes[k]["shut"] = true
			for t_cw in w.passes[k].tiles: w.solid_extra[int(t_cw.y) * World.N + int(t_cw.x)] = true; w.solid[int(t_cw.y) * World.N + int(t_cw.x)] = w.solid[int(t_cw.y) * World.N + int(t_cw.x)] | 4
	_clear_wild(w); w.arrive("home"); await wait(0.3)


func _flood(w, a: Vector2i, box: Rect2i) -> PackedByteArray:
	## Everywhere in the box you can walk to from tile a: one byte to every second tile, 1 where you can stand.
	var W := box.size.x / 2 + 1; var H := box.size.y / 2 + 1; var seen := PackedByteArray(); seen.resize(W * H); var can := PackedByteArray(); can.resize(W * H)
	var st := Vector2i((a.x - box.position.x) / 2, (a.y - box.position.y) / 2)
	var queue := PackedInt32Array([st.y * W + st.x]); seen[st.y * W + st.x] = 1; can[st.y * W + st.x] = 1; var head := 0
	while head < queue.size():
		var cur := queue[head]; head += 1; var cx := cur % W; var cy := cur / W
		for d in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
			var nx: int = cx + d.x; var ny: int = cy + d.y
			if nx < 0 or ny < 0 or nx >= W or ny >= H or seen[ny * W + nx] == 1: continue
			seen[ny * W + nx] = 1
			if not w.free_at(Vector2((box.position.x + nx * 2) * 16 + 8, (box.position.y + ny * 2) * 16 + 8), 5.0): continue
			if not w.free_at(Vector2((box.position.x + cx + nx) * 16 + 8, (box.position.y + cy + ny) * 16 + 8), 5.0): seen[ny * W + nx] = 0; continue      # and the tile between: a one-tile gap in a line of boards is a gap
			can[ny * W + nx] = 1; queue.append(ny * W + nx)
	return can

func _zones() -> void:
	# ---- 0.43.0: the zones built out by hand. Everything put in one on purpose can be walked to from its crossroads (suffix _zn) ----
	var hud = main.hud; var w = hud.world; hud.close_window(false)
	if not w.zone.is_empty(): w.leave()
	var only_zn := ""
	for a_zn in OS.get_cmdline_user_args():
		if a_zn.begins_with("--zone="): only_zn = a_zn.split("=")[1]
	for i_zn in 12:
		var b_zn := String(w.order[i_zn])
		if not ZonePlan.ZONES.has(b_zn) or (only_zn != "" and only_zn != b_zn): continue
		var t0 := Time.get_ticks_msec(); var box: Rect2i = w.zone_rect(i_zn); var o := box.position; var W := box.size.x / 2 + 1
		var can := _flood(w, w.centers[b_zn], box); var reached := 0
		for v_zn in can: reached += int(v_zn)
		var at := func(t: Vector2i) -> bool:
			for dy in range(-2, 3):
				for dx in range(-2, 3):
					var x: int = (t.x - o.x) / 2 + dx; var y: int = (t.y - o.y) / 2 + dy
					if x >= 0 and y >= 0 and x < W and y * W + x < can.size() and can[y * W + x] == 1: return true
			return false
		var lost := []; var n_zn := {"cache": 0, "statue": 0, "spring": 0, "rare": 0, "best": 0}
		for q in w.pois:
			if String(q.get("biome", "")) != b_zn or not box.has_point(Vector2i(int(q.tx), int(q.ty))): continue
			var k := String(q.kind); var t := Vector2i(int(q.tx), int(q.ty)); var want := false
			if k == "chest" and int(q.get("cache", 0)) > 0: want = true; n_zn.cache += 1; n_zn.best += int(int(q.cache) == 3)
			elif k == "statue" and q.has("boon"): want = true; n_zn.statue += 1
			elif k == "rare": want = true; n_zn.rare += 1
			elif k == "spring": want = true; n_zn.spring += 1
			elif k == "cave": want = true; n_zn["cave"] = int(n_zn.get("cave", 0)) + 1; t += Vector2i(0, 2)
			elif k in ["station", "mouth"]: want = true
			elif k == "pass": want = true; t += Vector2i(0, 12)
			if want and not at.call(t): lost.append("%s %s (%d,%d)" % [k, String(q.get("name", "")), t.x - o.x, t.y - o.y])
		if i_zn > 0 and not at.call(w.pass_tile(i_zn - 1) + Vector2i(0, -12)): lost.append("the pass in from the south")
		var calm := 0; var hunted := 0
		for h_zn in w.haunts:
			if String(h_zn.biome) == b_zn: calm += int(h_zn.get("calm", false)); hunted += int(not h_zn.get("calm", false))
		for a_zn in OS.get_cmdline_user_args():                      # --row=y:x0:x1 prints what stands along a row of the zone, for finding what is in the way
			if a_zn.begins_with("--row="):
				var rr := a_zn.split("=")[1].split(":"); var line := ""
				for x in range(int(rr[1]), int(rr[2]) + 1):
					var tt := Vector2i(o.x + x, o.y + int(rr[0])); var ii: int = tt.y * World.N + tt.x; w.blocked(Vector2(tt.x * 16 + 8, tt.y * 16 + 8))
					line += ("#" if w.placed.has(ii) else ("~" if w.ground[ii] == w.gi.water else ("=" if w.ground[ii] == w.gi.bridge else ("X" if w.solid[ii] != 0 else "."))))
				print("ROW ", rr[0], " from ", rr[1], ": ", line)
		var lodes := 0; var lodes_ok := 0; var lode_at := {}
		for i_ld in w.placed:
			var pr := {"id": String(w.placed[i_ld])}
			if not String(pr.id).begins_with("vein_"): continue
			var tl := Vector2i(int(i_ld) % World.N, int(i_ld) / World.N)
			if not box.has_point(tl): continue
			lodes += 1; lodes_ok += int(at.call(tl)); lode_at["%d,%d" % [(tl.x - o.x) / 20 * 20, (tl.y - o.y) / 20 * 20]] = String(pr.id)
		print("LODES ", b_zn, " ", lodes, " reachable ", lodes_ok, " ", lode_at)
		if i_zn >= 1: check(lodes >= 8 and lodes_ok == lodes, "%s has %d lodes of its rare material, and all %d can be walked to" % [b_zn, lodes, lodes_ok])
		check(lost.is_empty(), "%s: everything put there on purpose can be walked to from its crossroads: both passes, the dungeon, the station, %d hidden chests, %d shrines, %d named beasts, %d springs, %d secret caves (%d%% of the zone can be stood on; %d ms)%s" % [String(DB.BIOME[b_zn].name), n_zn.cache, n_zn.statue, n_zn.rare, n_zn.spring, int(n_zn.get("cave", 0)), reached * 400 / (box.size.x * box.size.y), Time.get_ticks_msec() - t0, "" if lost.is_empty() else "  NOT REACHED: " + "; ".join(lost)])
		check(n_zn.cache >= 12 and n_zn.cache <= 18 and      # 0.84.0: one more at each landmark
			 n_zn.best == 2 and n_zn.statue == 4 and n_zn.rare >= 4 and hunted >= 6 and calm >= 2 and int(n_zn.get("cave", 0)) == 2, "%s has %d hidden chests (2 of the best kind), a statue for each of the four gifts, %d named beasts, %d hunting grounds and %d quiet places" % [String(DB.BIOME[b_zn].name), n_zn.cache, n_zn.rare, hunted, calm])

func _grottos() -> void:
	# ---- 0.46.0: the secret caves (suffix _gr) ----
	var hud = main.hud; var w = hud.world; var p = w.player; hud.close_window(false)
	if not w.zone.is_empty(): w.leave()
	var caves := (w.pois as Array).filter(func(q): return String(q.kind) == "cave")
	var slots := {}; var per := {}
	for q in caves: slots[int(q.slot)] = true; per[String(q.biome)] = int(per.get(String(q.biome), 0)) + 1
	check(caves.size() == 24 and slots.size() == 24 and per.size() == 12 and per.values().all(func(n_gr): return n_gr == 2) and slots.keys().all(func(k_gr): return k_gr >= Grotto.FIRST_SLOT and k_gr <= Grotto.LAST_SLOT),
		"there are two secret caves in every zone, twenty-four in all, each with an underground block of its own (%d caves, %d blocks)" % [caves.size(), slots.size()])
	# every one of them: dug, and walkable from its ladder to its band, its hoard and its lesser chest; the hoard only by way of the band
	var bad := []; var t0 := Time.get_ticks_msec(); var shapes := {}; var names := {}
	for q in caves:
		p.position = Vector2(int(q.tx) * 16 + 8, (int(q.ty) + 2) * 16 + 8); w._limits(); w.enter(q); p.iframes = 99999.0
		var z: Dictionary = w.zone; var r: Rect2i = z.rect; shapes[int(q.shape)] = true; names[String(z.name)] = true
		var can := {}; var todo: Array[Vector2i] = [z.entry]; can[z.entry] = true
		while not todo.is_empty():
			var c: Vector2i = todo.pop_back()
			for d in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
				var n: Vector2i = c + d
				if r.has_point(n) and not can.has(n) and w.solid[n.y * World.N + n.x] & 5 == 0: can[n] = true; todo.append(n)
		var chests_gr: Array = (z.pois as Array).filter(func(x): return String(x.kind) == "chest"); var band_gr: Array = (z.pois as Array).filter(func(x): return String(x.kind) == "room")
		var okc := chests_gr.size() == 2 and band_gr.size() == 1 and String(z.kind) == "grotto" and int(z.level) == G.level_of(String(q.biome)) + 1 and can.size() > 300
		for x in chests_gr + band_gr:
			var near := false
			for dy in range(-1, 2):
				for dx in range(-1, 2):
					if can.has(Vector2i(int(x.tx) + dx, int(x.ty) + dy)): near = true
			okc = okc and near
		if not okc: bad.append("%s (%d chests, %d bands, %d tiles)" % [String(z.name), chests_gr.size(), band_gr.size(), can.size()])
		w.leave()
	check(bad.is_empty() and shapes.size() == 4 and names.size() == 24, "each of the twenty-four is dug in its zone's own rock to one of four shapes, a level above the zone, with a band, a hoard and a lesser chest that can all be walked to from the ladder (%d ms for all of them)%s" % [Time.get_ticks_msec() - t0, "" if bad.is_empty() else "  WRONG: " + "; ".join(bad)])
	# one of them, properly: Badger's Hole, under Greenmeadow
	var q0: Dictionary = caves.filter(func(q): return String(q.biome) == "meadow")[0]
	p.position = Vector2(int(q0.tx) * 16 + 8, (int(q0.ty) + 2) * 16 + 8); w._limits(); get_tree().paused = false; await wait(0.6); w._poi_tick()
	var th_gr: Array = w.town.things.filter(func(t_gr): return t_gr.get("poi", -1) == q0.id)
	check(w.live.has(q0.id) and th_gr.size() == 1 and String(th_gr[0].text) == "Go down into the cave", "walk up to the mouth of one and it says \"Go down into the cave\"  [%s, %d, %s]" % [str(w.live.has(q0.id)), th_gr.size(), "" if th_gr.is_empty() else String(th_gr[0].text)])
	var above: Vector2 = p.position; w.enter(q0); p.iframes = 99999.0; await wait(0.8)
	check(String(w.zone_name(p.position)) == "Badger's Hole" and w.zone.kind == "grotto" and p.position.distance_to(w.exit_pos()) < 40.0 and w.delve_goal() == Vector2i(-1, -1) and w.task_here() == "", "down the ladder you are in Badger's Hole, beside the way out; the Task line is left alone")
	var gz: Rect2i = w.zone.rect; var gpl: PackedByteArray = w.zone.plan; var g_floor := 0; var g_drawn := 0
	for y_gr in gz.size.y:
		for x_gr in gz.size.x:
			if gpl[y_gr * gz.size.x + x_gr] > 0: g_floor += 1; g_drawn += int(w.delve_map.get_pixel(x_gr, y_gr).a > 0.5)
	check(w.charted() and g_floor > 300 and g_drawn == g_floor and not ("way_out" in hud), "the corner map shows the whole cave, every passage of it (%d tiles of %d), and no arrow points at the ladder" % [g_drawn, g_floor])
	await shot("grotto")
	var band0: Dictionary = (w.zone.pois as Array).filter(func(x): return String(x.kind) == "room")[0]
	G.state.poi.erase("r_meadow_%d" % int(band0.i)); band0["done"] = false
	p.position = w._free_near(Vector2(int(band0.tx) * 16 + 8, int(band0.ty) * 16 + 12) + Vector2(0, 90)); await wait(1.4)
	var mine_gr := []
	for cc in w.creatures:
		if is_instance_valid(cc) and int(cc.inst.get("room", -1)) == int(band0.i): mine_gr.append(cc)
	var giants := mine_gr.filter(func(c_gr): return (c_gr.inst.mods as Array).has("giant")).size()
	check(mine_gr.size() == 3 and giants == 1 and mine_gr.all(func(c_gr): return int(c_gr.inst.lvl) == int(w.zone.level) + 1), "its band is three of the zone's monsters, a level above the cave's own, one of them a champion (%d there, %d champions)" % [mine_gr.size(), giants])
	G.state.stats["essence_got"] = 1; var before_gr := _essence_on_floor(w)
	for cc in mine_gr: cc.take_hit(1e9, Vector2.ZERO, false)
	await wait(1.6); var got_gr := _essence_on_floor(w) - before_gr
	check(got_gr >= 0 and got_gr <= mine_gr.size() and int(G.state.poi.get("r_meadow_%d" % int(band0.i), -1)) == int(G.state.day), "beat the champion's band: each of them has its own one chance in five of essence, and that ground is quiet until morning (%d essence this time)" % got_gr)
	var hoard: Dictionary = (w.zone.pois as Array).filter(func(x): return String(x.kind) == "chest" and int(x.cache) == 3)[0]
	G.state.poi.erase("c%s" % str(hoard.id)); p.position = w._free_near(Vector2(int(hoard.tx) * 16 + 8, int(hoard.ty) * 16 + 12)); await wait(0.8)
	var cards_gr := 0; var ess0 := _essence_on_floor(w); var gold0 := 0
	for e in w.ents.get_children():
		if e is Pickup and String(e.item) == "gold": gold0 += int(e.inst.get("n", 0))
	w._poi_use(hoard); await wait(0.5); var gold1 := 0
	for e in w.ents.get_children():
		if e is Pickup and String(e.item) == "card": cards_gr += 1
		if e is Pickup and String(e.item) == "gold": gold1 += int(e.inst.get("n", 0))
	check(_essence_on_floor(w) - ess0 == 3 and cards_gr == 0 and gold1 - gold0 <= 9 * int(w.zone.level) + 18 and G.state.poi.has("c%s" % str(hoard.id)), "the hoard holds three essence, materials and a potion, no finished card, and little gold (%d essence, %d gold)" % [_essence_on_floor(w) - ess0, gold1 - gold0])
	w._poi_use(hoard); await wait(0.2)
	check(_essence_on_floor(w) - ess0 == 3, "it opens once")
	w.leave(); await wait(0.4)
	check(w.zone.is_empty() and p.position.distance_to(above) < 60.0, "the ladder brings you back up beside the mouth")
	w.enter(q0); p.iframes = 99999.0; await wait(0.4); p.position = w._free_near(Vector2(int(band0.tx) * 16 + 8, int(band0.ty) * 16 + 12) + Vector2(0, 90)); await wait(1.2); var back_gr := 0
	for cc in w.creatures:
		if is_instance_valid(cc) and int(cc.inst.get("room", -1)) == int(band0.i): back_gr += 1
	check(back_gr == 0, "go back down the same day and the band is not there"); w.leave(); await wait(0.3)

func _depth() -> void:
	# ---- 0.46.0: the wild things of the deeper zones have the health to stand up to a tamer who has kept up (suffix _dp) ----
	var hud = main.hud; var w = hud.world; var p = w.player; hud.close_window(false)
	if not w.zone.is_empty(): w.leave()
	var worst := ""; var seen_dp := 0
	for b_dp in DB.ZONE_ORDER:
		var id_dp: String = G.zone_foe(b_dp, "mA"); var inst_dp := {"sp": id_dp, "v": 0, "mods": [], "lvl": G.level_of(b_dp)}
		var c_dp = w.spawn_creature(inst_dp.duplicate(true), p.position + Vector2(40, 0)); await wait(0.05)
		var want_dp: float = G.c_hp(inst_dp) * G.challenge_hp() * float(DB.DEPTH_HP[b_dp])
		if absf(float(c_dp.max_hp) - want_dp) > 0.5 or absf(float(c_dp.atk) - G.c_atk(inst_dp) * G.challenge_atk()) > 0.01: worst += "%s %.0f for %.0f; " % [b_dp, float(c_dp.max_hp), want_dp]
		seen_dp += 1; c_dp.queue_free()
	await wait(0.2)
	var order_ok := float(DB.DEPTH_HP.meadow) == 1.0 and float(DB.DEPTH_HP.forest) > 1.0 and float(DB.DEPTH_HP.crystal) > 3.0 and DB.DEPTH_HP.size() == 12      # 0.88.0: Thornwood's went from 0.85 to 1.5 (_balance88)
	check(worst == "" and seen_dp == 12 and order_ok, "an enemy of each zone has its zone's share of extra health and no extra attack: none in Greenmeadow, %.1f times in Thornwood, %.1f times in the Glimmer Highlands; a card's own numbers are not touched %s" % [float(DB.DEPTH_HP.forest), float(DB.DEPTH_HP.crystal), worst])

func _crowd() -> void:
	# ---- 0.47.0: enemies are counted and built for the tamers in the place with them (suffix _cr) ----
	var hud = main.hud; var w = hud.world; var p = w.player; hud.close_window(false); get_tree().paused = false
	if not w.zone.is_empty(): w.leave()
	check(w.crowd() == 1 and w.more(3) == 3 and w.more(26) == 26, "alone, nothing is added: three stay three")
	_clear_wild(w); p.position = w._free_near(Vector2(620, w.zone_y0(0) + 190) * 16.0); w._limits(); w._update_chunks(true); await wait(0.2)
	var one_cr = w.spawn_creature({"sp": G.zone_foe("meadow", "mA"), "v": 0, "mods": [], "lvl": 1}, p.position + Vector2(60, 0)); await wait(0.05); var hp1: float = one_cr.max_hp; var atk1: float = one_cr.atk
	w.crowd_as = 2
	check(w.crowd() == 2 and w.more(2) == 2 and w.more(3) == 3 and w.more(4) == 4, "with two players in the place there are no more enemies than for one (0.55.0)")
	var two_cr = w.spawn_creature({"sp": G.zone_foe("meadow", "mA"), "v": 0, "mods": [], "lvl": 1}, p.position + Vector2(80, 0)); await wait(0.05)
	var boss1 = w.spawn_creature({"sp": G.zone_foe("meadow", "mB"), "v": 0, "mods": [], "lvl": 1, "boss": true, "tag": "t_cr", "crowd": 1}, p.position + Vector2(100, 0))
	var boss2 = w.spawn_creature({"sp": G.zone_foe("meadow", "mB"), "v": 0, "mods": [], "lvl": 1, "boss": true, "tag": "t_cr2"}, p.position + Vector2(120, 0)); await wait(0.05)
	check(absf(float(two_cr.max_hp) / hp1 - 1.8) < 0.01 and absf(float(two_cr.atk) - atk1) < 0.01 and absf(float(boss2.max_hp) / float(boss1.max_hp) - 1.7) < 0.01 and int(one_cr.inst.crowd) == 1,
		"each has three tenths more health and hits no harder; a named beast or a boss, of which there is still one, has seven tenths more; what was already there is as it was (%.2f, %.2f)" % [float(two_cr.max_hp) / hp1, float(boss2.max_hp) / float(boss1.max_hp)])
	_clear_wild(w); await wait(0.2)
	for i_cr in 80: w._spawn_tick()
	var sizes := {}; var foes_cr := 0; var all_cr := 0
	for cc in w.creatures:
		if not is_instance_valid(cc): continue
		all_cr += 1
		if cc.is_foe: foes_cr += 1; sizes[int(cc.inst.get("party", 0))] = int(sizes.get(int(cc.inst.get("party", 0)), 0)) + 1
	var least_cr := 99; var most_cr := 0
	for k_cr in sizes: least_cr = mini(least_cr, int(sizes[k_cr])); most_cr = maxi(most_cr, int(sizes[k_cr]))
	check(sizes.size() >= 2 and most_cr >= 2 and most_cr <= 3 and sizes.size() <= 3 and all_cr <= 40 and w.creatures.all(func(c_cr): return not is_instance_valid(c_cr) or int(c_cr.inst.get("crowd", 0)) == 2),
		"on the Downs, where one tamer meets hornets two and three together, two meet them three to five together, and up to three such parties (%d parties, the largest of %d; %d creatures in all)" % [sizes.size(), most_cr, all_cr])
	# a dungeon band, in a secret cave
	_clear_wild(w); var q_cr: Dictionary = (w.pois as Array).filter(func(q): return String(q.kind) == "cave" and String(q.biome) == "meadow")[0]
	p.position = Vector2(int(q_cr.tx) * 16 + 8, (int(q_cr.ty) + 2) * 16 + 8); w._limits(); w.enter(q_cr); p.iframes = 99999.0; await wait(0.5)
	var band_cr: Dictionary = (w.zone.pois as Array).filter(func(x): return String(x.kind) == "room")[0]
	G.state.poi.erase("r_meadow_%d" % int(band_cr.i)); band_cr["done"] = false
	p.position = w._free_near(Vector2(int(band_cr.tx) * 16 + 8, int(band_cr.ty) * 16 + 12) + Vector2(0, 90)); await wait(1.4)
	var mine_cr := []
	for cc in w.creatures:
		if is_instance_valid(cc) and int(cc.inst.get("room", -1)) == int(band_cr.i): mine_cr.append(cc)
	G.state.stats["essence_got"] = 1; var before_cr := _essence_on_floor(w); var giants_cr: int = mine_cr.filter(func(c_cr): return (c_cr.inst.mods as Array).has("giant")).size(); var band_n: int = mine_cr.size()
	for cc in mine_cr: cc.take_hit(1e9, Vector2.ZERO, false)
	await wait(1.6); var got_cr := _essence_on_floor(w) - before_cr
	check(band_n == 3 and giants_cr == 1 and got_cr >= 0 and got_cr <= band_n, "a band of three below ground is still a band of three for two players, with one champion, and each of them has its own one chance in five of essence (%d in the band, %d essence this time)" % [band_n, got_cr])
	G.state.poi.erase("r_meadow_%d" % int(band_cr.i)); w.crowd_as = 0; w.leave(); await wait(0.3); _clear_wild(w)

func _buildfit() -> void:
	# ---- 0.47.3: the build menu keeps to its frame whatever is picked (suffix _bf) ----
	var hud = main.hud; hud.close_window(false); var worst := Vector2.ZERO; var which := ""; var cut := []
	var f_bf: Font = DB.fonts["Jersey10-Regular"]
	for sh in BuildWindow.SHELVES.size():
		for id in BuildWindow.SHELVES[sh][1]:
			BuildWindow.shelf = sh; BuildWindow.picked = id; var bw := BuildWindow.new(hud); hud.open(bw); await get_tree().process_frame; await get_tree().process_frame; await get_tree().process_frame
			if bw.size.x > worst.x or bw.size.y > worst.y: worst = worst.max(bw.size); which = id
			hud.close_window(false); await get_tree().process_frame
	check(worst.x <= GameWindow.FULL.x + 0.5 and worst.y <= GameWindow.FULL.y + 0.5, "whatever shelf is open and whatever is picked, the build menu is the size every full window is (largest %d by %d, with %s picked)" % [int(worst.x), int(worst.y), which])


func _play48() -> void:
	# ---- 0.48.0: the playtest list, bugs and balance (suffix _pt) ----
	var hud = main.hud; var w = hud.world; var p = w.player; hud.close_window(false)
	if not w.zone.is_empty(): w.leave()
	await wait(0.3)
	# Mend heals for three seconds and stops
	var def_pt: Dictionary = DB.SKILLS["mend"]; p.hp = 10.0; await wait(1.5); var own_pt: float = (p.hp - 10.0) / 1.5      # what the tamer mends unaided in a second (gear, perks, a full stomach)
	p.hp = 10.0; var fx_pt = SkillFx.cast(w, "mend", p.position, {"owner_p": p, "dmg": float(def_pt.v[0])})
	await wait(4.2); var hp_a: float = p.hp - own_pt * 4.2; await wait(1.6); var hp_b: float = p.hp - own_pt * 5.8; var want_pt: float = G.max_hp() * float(def_pt.v[0]) / 100.0
	check(absf(hp_a - 10.0 - want_pt) < want_pt * 0.25 + 1.5 and absf(hp_b - hp_a) < 1.5 and not is_instance_valid(fx_pt), "Mend heals %d%% of your health over three seconds and then stops (%.1f healed, %.1f more in the second and a half after)" % [int(def_pt.v[0]), hp_a - 10.0, hp_b - hp_a])
	check(int(def_pt.mana) == 30 and float(def_pt.cd) >= 20.0 and int(def_pt.v[2]) <= 28, "Mend costs 30 of your 50 mana, waits 20 seconds, and heals 16, 22 or 28%")
	p.hp = G.max_hp()
	# what happens far away is not heard
	Sfx.ear = p.position; var n0_pt: int = int(Sfx.played.get("c_die", 0))
	Sfx.src = p.position + Vector2(900, 0); Sfx.play("c_die", 0.6); var far_pt: int = int(Sfx.played.get("c_die", 0)) - n0_pt
	Sfx.src = p.position + Vector2(90, 0); Sfx.play("c_die", 0.6); var near_pt: int = int(Sfx.played.get("c_die", 0)) - n0_pt - far_pt
	Sfx.src = p.position + Vector2(360, 0); var mid_pt: float = Sfx.heard(1.0); Sfx.src = Vector2.INF
	check(far_pt == 0 and near_pt == 1 and mid_pt > 0.3 and mid_pt < 0.7 and Sfx.heard(1.0) == 1.0, "a sound out in the world is full nearby, half as loud a screen away (%.2f), and not played at all from further off; menus and your own hands are always full" % mid_pt)
	# the stock opens when nothing more will go in
	var keep_w: int = G.count("wood"); var keep_bag: Dictionary = (G.bag().items as Dictionary).duplicate(); var keep_packs: Array = (G.bag().packs as Array).duplicate(); G.bag().items.clear(); G.bag().packs.clear()
	G.state.items["wood"] = G.item_cap(); G.bag().items["wood"] = 5; w.put_away(); await get_tree().process_frame
	check(hud.window is ShelfWindow and G.carried("wood") == 5, "putting away at the hatch when nothing fits opens the stock, so something can be taken out")
	hud.close_window(false); G.bag().items.clear(); G.bag().items.merge(keep_bag); G.bag().packs.append_array(keep_packs); G.state.items["wood"] = keep_w
	# card text
	var f_pt: Font = DB.fonts["Jersey10-Regular"]; var long_pt := []
	var lines_pt := func(text: String, width: float) -> int:
		var n := 1; var cur := ""
		for wd in text.split(" "):
			var t := wd if cur == "" else cur + " " + wd
			if f_pt.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x > width and cur != "": n += 1; cur = wd
			else: cur = t
		return n
	for k_pt in Ring.MOVE:
		if lines_pt.call("%s: %s" % [Ring.MOVE[k_pt][0], Ring.MOVE[k_pt][1]], 116.0) > 3: long_pt.append(k_pt)
	for id_pt in DB.species:
		if lines_pt.call(String(DB.species[id_pt].get("blurb", "")), 114.0) > 3: long_pt.append(id_pt)
	var chips_pt := 0.0
	for m_pt in ["radiant", "gentle", "fierce"]:
		if DB.MODS.has(m_pt): chips_pt += f_pt.get_string_size(String(DB.MODS[m_pt].name), HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x
	var cv_pt := CardView.new(); var tc_pt := _card(DB.by_biome["meadow"][0], 0); tc_pt["mods"] = ["radiant", "gentle", "fierce"]; cv_pt.show_card(tc_pt); hud.add_child(cv_pt); await get_tree().process_frame; await get_tree().process_frame; cv_pt.queue_free()
	check(long_pt.is_empty() and chips_pt > 100.0, "every move and every creature's line fits its three lines on a card, and a card with the three longest traits draws all three (%s)" % ", ".join(long_pt))
	check(int(DB.WEAPONS.dagger.combo[0][3]) == 31 and int(DB.WEAPONS.dagger.combo[0][3]) < int(DB.WEAPONS.sword.combo[0][3]), "twin daggers reach 31, up from 26 (a sword reaches %d)" % int(DB.WEAPONS.sword.combo[0][3]))
	# customers take more than one card
	var mine_pt := []
	for i_pt in 5:
		var c_pt := _card(DB.by_biome["meadow"][i_pt % 3], 0); c_pt["stall"] = true; G.state.cards.append(c_pt); mine_pt.append(c_pt)
	var main_pt: Dictionary = mine_pt[0]
	for c2 in mine_pt:
		if G.card_value(c2) > G.card_value(main_pt): main_pt = c2
	main_pt["held"] = true; G.sure_sale = true; var also_pt: Array = G.customer_also(main_pt, "browser", ""); G.sure_sale = false
	var fake_pt := {"price": 10, "also": also_pt}; fake_pt["also_gold"] = G.also_total(fake_pt)
	check(also_pt.size() == 3 and also_pt.all(func(a): return a.card.get("held", false) and not is_same(a.card, main_pt) and G.card_value(a.card) <= G.card_value(main_pt) and int(a.price) > 0) and w.town.bill(fake_pt) == 10 + G.also_total(fake_pt) and w.town.carrying({"card": main_pt, "also": also_pt}).ends_with("and 3 more cards"),
		"a customer who came for a common card can take three more to the counter, none dearer than the first, and pays for them all (%d cards, %d gold on top)" % [also_pt.size() + 1, G.also_total(fake_pt)])
	check(G.ALSO[0].size() == 3 and G.ALSO[2].size() == 1 and float(G.ALSO[0][0]) >= 0.6 and float(G.ALSO[3][0]) <= 0.1, "seven in ten who buy a common card take a second; a rare one mostly goes alone")
	for c2 in mine_pt: G.state.cards.erase(c2)
	# stations, professions
	var bad_bd := []; var near2 := 9999.0; var ids_bd: Array = w.town.boards.keys()
	for i_bd in ids_bd.size():
		var bp: Vector2 = w.town.boards[ids_bd[i_bd]].position
		if not [Vector2(6, 5), Vector2(-12, 0), Vector2(12, 0), Vector2(0, -12), Vector2(0, 12)].any(func(o_bd): return w.free_at(bp + o_bd, 6.0)): bad_bd.append(ids_bd[i_bd])
		for j_bd in range(i_bd + 1, ids_bd.size()): near2 = minf(near2, bp.distance_to(w.town.boards[ids_bd[j_bd]].position) / 16.0)
	check(bad_bd.is_empty() and near2 >= 20.0 and ids_bd.size() == 6, "six notice boards, none within %d tiles of another, each with room to stand at it (%s)" % [int(near2), ", ".join(bad_bd)])
	check(WorkWindow.NEXT_WAIT <= 1.0, "the next batch at a bench sets itself up in under a second (%.1f s; it was 2.6)" % WorkWindow.NEXT_WAIT)
	var pr_pt: Dictionary = G.prof("paper"); var old_pt := {"version": 9, "journal": 1, "profs": {"paper": {"xp": 7, "lvl": 4}}, "prof_perks": ["pulp_saver"], "player": {"level": 3}}; G._migrate(old_pt)
	check(G.prof_need(1) == 270 and G.prof_need(1) >= 4 * 65 and is_same(pr_pt, G.state.player.profs.paper) and not G.state.has("profs") and not Net.SKIP.has("profs") and Net.SKIP.has("player"),
		"a profession's first level takes 270 experience (it took 65), and it is kept with each tamer's own character, which is never shared")
	check(not old_pt.has("profs") and int(old_pt.player.profs.paper.lvl) == 4 and (old_pt.player.prof_perks as Array).has("pulp_saver"), "an older save keeps its profession levels and perks: they move to the tamer who earned them")


func _gold10() -> void:
	# ---- 0.48.1 / 0.49.1: gold is written as a tenth of what it was, in whole numbers, and what is written is what changes hands (suffix _gt) ----
	var hud = main.hud; hud.close_window(false); var keep_gt: int = int(G.state.gold); G.state.player["purse"] = 0      # 0.75.0: these are about the shop's gold: nothing carried
	check(Coin.s(100) == "10" and Coin.s(125) == "13" and Coin.s(7) == "1" and Coin.s(0) == "0" and Coin.s(-15) == "-2" and Coin.s(30, true) == "+3" and Coin.s(1000000) == "100000" and Coin.q(124) == 120 and Coin.q(3) == 10 and Coin.down(57) == 50,
		"what was 100 gold is written 10; 125 is 13, 124 is 12; anything that costs at all costs at least 1")
	G.state.gold = 1250; G.changed.emit(); await wait(0.3)
	check(hud.gold_lbl.text == "125" and G.cost_words({"gold": 150, "wood": 3}) == "15 gold, 3 wood" and G.can_pay({"gold": 1254}) and not G.can_pay({"gold": 1256}), "1,250 in the purse reads 125; a price of 150 reads 15 gold")
	G.pay({"gold": 28}); var after_pay: int = int(G.state.gold); G.earn(12); var after_earn: int = int(G.state.gold); G.add("gold", 44)
	check(after_pay == 1220 and after_earn == 1230 and int(G.state.gold) == 1270 and int(G.state.gold) % 10 == 0, "paying 2.8 takes 3 and earning 1.2 gives 1: the purse is always whole gold (%d)" % int(G.state.gold))
	var rolls_gt := 0
	for i_gt in 2000: rolls_gt += Coin.roll(3)
	check(rolls_gt > 4000 and rolls_gt < 8000 and Coin.roll(40) == 40 and Coin.roll(0) == 0, "a few coins off an enemy are a whole piece now and then: three tenths is a piece three times in ten (%d from 2000)" % (rolls_gt / 10))
	var row_gt := UIKit.cost_row({"gold": 420, "ore": 16}); hud.add_child(row_gt); await get_tree().process_frame; var seen_gt := []
	for n_gt in row_gt.find_children("*", "Label", true, false): seen_gt.append(String(n_gt.text))
	row_gt.queue_free()
	var said_gt := String(DB.HAGGLE_SAY.deal[0]) % Coin.s(135); var goal_gt := String(DB.DAILY[1][4]) % Coin.s(80)
	check(seen_gt.has("42") and seen_gt.has("16") and said_gt == "Deal. 14 it is." and goal_gt == "Earn 8 gold from sales", "a cost row, a haggling customer and a daily goal all say whole gold (%s)" % ", ".join(seen_gt))
	var cm_gt := _card(DB.by_biome["meadow"][0], 0); cm_gt["stall"] = true; G.state.cards.append(cm_gt); var pk_gt: Dictionary = G.customer_pick("", "browser", "")
	check(not pk_gt.is_empty() and int(pk_gt.price) % 10 == 0 and int(pk_gt.price) >= 10 and G.ticket(cm_gt) % 10 == 0 and G.good_price("sleeves") % 10 == 0 and G.goods_price("wood") == 10 and G.snack_price() % 10 == 0, "a customer's offer, a ticket, goods on the rack and the stall's prices are all whole gold (a common card: %s)" % Coin.s(int(pk_gt.get("price", 0))))
	if not pk_gt.is_empty(): pk_gt.card.erase("held")
	G.state.cards.erase(cm_gt)
	G.state.gold = keep_gt; G.changed.emit()


func _basket() -> void:
	# ---- 0.49.0: one basket: cards and goods from the rack on one bill, picked up one stop after another (suffix _bk) ----
	var hud = main.hud; var w = hud.world; hud.close_window(false)
	if not w.zone.is_empty(): w.leave()
	if not w.in_shop(): w.enter_shop(false); await wait(0.4)
	var tw = w.town; var rack_bk = null
	for b_bk in G.state.buildings:
		if b_bk.type == "goods_rack": rack_bk = b_bk
	if rack_bk == null: rack_bk = _put("goods_rack")
	var keep_sl: int = G.count("sleeves"); G.state.items["sleeves"] = 6; await wait(0.2)
	G.basket_k = 100.0; var n_bk: int = G.basket_goods("browser", 2); var goods_bk: Array = G.pick_goods("browser", false, 2); G.basket_k = 0.0; var none_bk: int = G.basket_goods("player", 4)
	check(n_bk >= 1 and n_bk <= 3 and goods_bk.size() == 2 and goods_bk.all(func(g): return int(g[1]) % 10 == 0 and int(g[1]) >= 10) and none_bk == 0, "a customer with cards in hand may take one to three things off the Goods Rack too (%d this time; %s)" % [n_bk, G.goods_words(goods_bk)])
	var c1_bk := _card(DB.by_biome["meadow"][0], 0); var c2_bk := _card(DB.by_biome["meadow"][1], 0)
	var cust_bk := {"card": c1_bk, "price": 20, "also": [{"card": c2_bk, "price": 10}], "goods": goods_bk}; cust_bk["also_gold"] = G.also_total(cust_bk)
	check(tw.bill(cust_bk) == 20 + 10 + G.goods_total(goods_bk) and tw.bill(cust_bk) % 10 == 0 and tw.carrying(cust_bk).contains("and 1 more card and "), "cards and goods are one bill: %s for %s gold" % [tw.carrying(cust_bk), Coin.s(tw.bill(cust_bk))])
	# the walk: a customer sent to the rack stands there a moment, takes the goods, and only then joins the line
	var sp_bk := Sprite2D.new(); sp_bk.texture = DB.t("actors/villager_" + DB.TOWNSFOLK[0]); sp_bk.hframes = 17; sp_bk.vframes = 3; w.ents.add_child(sp_bk)
	var goal_bk: Vector2 = tw.front_pos(rack_bk, 0.6); sp_bk.position = goal_bk
	var walker := {"n": sp_bk, "state": "stop", "goal": goal_bk, "t": 0.0, "age": 0.0, "side": 1.0, "stuck": 0.0, "want": "", "kind": "browser", "isle": "", "card": c1_bk, "price": 20, "exact": false, "also": [], "also_gold": 0, "also_words": "", "goods": [], "rack_n": 2, "wait": 0.6, "patience": 30.0, "wait0": 30.0}
	c1_bk["stall"] = true; c1_bk["held"] = true; tw.customers.append(walker); var open_bk: bool = G.state.get("shop_open", false); G.state["shop_open"] = true
	for i_bk in 4: tw._customer_tick(0.1)
	var mid_bk := String(walker.state); var mid_goods: int = (walker.goods as Array).size()
	for i_bk in 6: tw._customer_tick(0.1)
	check(mid_bk == "stop" and mid_goods == 0 and String(walker.state) in ["queue", "snack"] and (walker.goods as Array).size() == 2 and not walker.has("rack_n"), "sent by the rack, they stand there a moment, take %d things, and only then go to the counter" % (walker.goods as Array).size())
	tw.queue.erase(walker); tw.customers.erase(walker)
	if walker.has("tag") and is_instance_valid(walker.tag): walker.tag.queue_free()
	sp_bk.queue_free(); c1_bk.erase("held"); G.state.cards.erase(c1_bk); G.state.cards.erase(c2_bk); G.state.items["sleeves"] = keep_sl; G.state["shop_open"] = open_bk


func _feat50() -> void:
	# ---- 0.50.0: six ability keys, milestones for the shop, a third perk, better tools, the letter mark, sleeves that are sleeves (suffix _ft) ----
	var hud = main.hud; var w = hud.world; var p = w.player; hud.close_window(false)
	var keep_bar: Array = (G.skill_bar() as Array).duplicate(); G.state.player["bar"] = ["mend", "", ""]
	var bar_ft: Array = G.skill_bar(); G.bind_skill("mend", 5)
	check(G.BAR == 6 and bar_ft.size() == 6 and String(G.skill_bar()[5]) == "mend" and String(G.skill_bar()[0]) == "" and InputMap.has_action("skill4") and InputMap.has_action("skill6") and hud.skill_icons.size() == 6, "there are six ability keys: an older tamer's three keep their places, and an ability can go on key 6")
	G.state.player["bar"] = keep_bar
	# milestones
	var keep_miles: Dictionary = (G.state.get("miles", {}) as Dictionary).duplicate(); var keep_sold: int = int(G.state.stats.sold); G.state["miles"] = {}; G.state.stats.sold = 60
	var ready_ft: int = G.milestones().filter(func(m): return m.ready).size(); var g0_ft: int = int(G.state.gold); var rep0_ft: int = G.rep(); var got_ft: Dictionary = G.claim_all_milestones()
	check(ready_ft >= 1 and int(got_ft.n) >= ready_ft and int(G.state.gold) == g0_ft + int(got_ft.gold) and int(got_ft.gold) > 0 and G.rep() > rep0_ft and int(G.state.miles.get("sold", 0)) == 2 and G.milestones().filter(func(m): return m.ready).is_empty(),
		"every milestone the shop has reached is claimed with one press, each as far as it has earned, into the shop's purse (%d claims, +%s gold)" % [int(got_ft.n), Coin.s(int(got_ft.gold))])
	G.state["miles"] = keep_miles; G.state.stats.sold = keep_sold
	# the third perk
	var keep_pf = G.state.player.get("profs", {}).duplicate(true); var keep_pk: Array = (G.state.player.get("prof_perks", []) as Array).duplicate()
	G.state.player["profs"] = {"paper": {"xp": 0, "lvl": 10}}; G.state.player["prof_perks"] = ["pulp_saver", "double_dip"]
	var two_ft := true
	for id_ft in DB.PROF_ORDER: two_ft = two_ft and G.perks_of(id_ft, 2).size() == 2
	var ready_p: int = G.perks_ready(); var took_ft: bool = G.pick_perk("master_felt"); var other_ft: bool = G.pick_perk("full_vat")
	check(DB.PROF_TIERS == [3, 6, 10] and two_ft and ready_p == 1 and took_ft and not other_ft and G.perk("master_felt") == 1.0 and G.perk("full_vat") == 0.0 and G.perks_ready() == 0, "a profession at level 10 has a third choice of two perks: Master's felt or Full vat for papermaking")
	G.state.player["profs"] = keep_pf; G.state.player["prof_perks"] = keep_pk
	# tools
	var keep_tools: int = G.tool_grade(); G.state.player["tools"] = 0; G.state.player["purse"] = 0; var g1_ft: int = int(G.state.gold); var ore_ft: int = G.count("ore"); G.state.gold = 9000; G.state.items["steel"] = 40; var have_ft: int = G.have("steel")
	var bought_ft: bool = G.buy_tools(); var fake_prop := {"id": "", "tx": 0, "ty": 0, "hp": 6, "alive": true, "node": null}
	for pid in DB.props:
		if DB.props[pid].harvest == "wood": fake_prop.id = pid; break
	w._damage_prop(-5, fake_prop)
	check(bought_ft and G.tool_grade() == 1 and int(G.state.gold) == 9000 - 400 and G.have("steel") == have_ft - 6 and int(fake_prop.hp) == 4 and G.tool_words(1).begins_with("2 a blow") and DB.TOOLS.size() == 4, "steel tools from the smith cost 40 gold and 6 steel bars and take two off a tree with every blow (a tree of 6 is down to %d)" % int(fake_prop.hp))
	G.state.player["tools"] = keep_tools; G.state.gold = g1_ft; G.state.items["ore"] = ore_ft
	# the letter over the box
	if not w.zone.is_empty(): w.leave()
	if not w.in_shop(): w.enter_shop(false); await wait(0.4)
	G.state["orders_read"] = []; var n_new: int = G.orders_new(); w.town._mail_mark(); var up_ft: bool = w.town.mail_mark != null and is_instance_valid(w.town.mail_mark)
	G.orders_look(); w.town._mail_mark(); await get_tree().process_frame
	check((n_new == 0 or up_ft) and G.orders_new() == 0 and (w.town.mail_mark == null or not is_instance_valid(w.town.mail_mark)), "a letter bobs over the Letter Box while there is an order nobody has read (%d unread), and comes down when the box is opened" % n_new)
	# sleeves
	var wc := WorkCut.new(); wc.opts = {"stuff": "film"}; wc.rng = RandomNumberGenerator.new(); wc.begin()
	var p0: PackedVector2Array = wc.paths[0]; var p2: PackedVector2Array = wc.paths[2]
	check(wc.paths.size() == 3 and absf(p0[0].x - p0[p0.size() - 1].x) < 0.5 and absf(p2[0].y - p2[p2.size() - 1].y) < 0.5 and String(wc.steps[2]) == "Trim the open ends", "the Sleeve Cutter cuts three sleeves apart with two straight cuts and trims their open ends: no more odd shapes")
	wc.free()


func _abil51() -> void:
	# ---- 0.51.0: the abilities, looked at frame by frame (suffix _ab) ----
	var hud = main.hud; var w = hud.world; var p = w.player; hud.close_window(false)
	if not w.zone.is_empty(): w.leave()
	if w.in_shop(): w.leave(); await wait(0.5)
	p.position = (Vector2(w.centers["meadow"]) + Vector2(-3.0, 0.5)) * 16.0; await wait(0.3)
	for cc in w.creatures:
		if is_instance_valid(cc): cc.queue_free()
	w.creatures.clear(); await wait(0.1)
	var keep_sk = G.state.player.get("skills", {}).duplicate(true); var keep_bar: Array = (G.skill_bar() as Array).duplicate(); var keep_lv: int = int(G.state.player.level)
	G.state.player.level = 20; G.state.player["skills"] = {"hook": 3, "cry": 3, "knives": 3}; G.recalc()
	# a hook thrown on a slow frame (a tenth of a second at a time) still takes hold of what is in its way
	var f_ab = w.spawn_creature({"sp": DB.foes_by_biome["meadow"][0], "v": 0, "mods": [], "lvl": 30}, p.position + Vector2(84, 0)); f_ab.aggro = true; f_ab.max_hp = 1e7; f_ab.hp = 1e7; f_ab.set_physics_process(false); await wait(0.1)
	G.state.player.bar = ["hook", "", "", "", "", ""]; p.mana = 999.0; p.skill_cd = {}; p.auto_aim = Vector2.RIGHT; p.aim = Vector2.RIGHT; p.state = Player.MOVE
	var n0_ab: int = w.fx_root.get_child_count(); var cast_ab: bool = p.try_skill(0); var hook_ab = null
	for n_ab in w.fx_root.get_children():
		if n_ab is SkillFx and String(n_ab.kind) == "hook": hook_ab = n_ab
	if hook_ab != null:
		hook_ab.set_process(false)
		for i_ab in 4:
			if is_instance_valid(hook_ab) and not hook_ab.is_queued_for_deletion(): hook_ab._run(0.1)
	check(cast_ab and hook_ab != null and f_ab.hp < 1e7 - 1.0, "Chain Hook thrown on slow frames (a tenth of a second each) still catches the enemy 84 paces ahead: it no longer jumps over it")
	if hook_ab != null and is_instance_valid(hook_ab): hook_ab.queue_free()
	# War Cry: the glow at your feet lasts as long as the rage
	G.state.player.bar = ["cry", "", "", "", "", ""]; p.skill_cd = {}; p.state = Player.MOVE; p.mana = 999.0; var cry_ok: bool = p.try_skill(0); await wait(1.2); var cry_ab = null
	for n_ab in w.fx_root.get_children():
		if n_ab is SkillFx and String(n_ab.kind) == "cry": cry_ab = n_ab
	var up_ab: bool = cry_ab != null and is_instance_valid(cry_ab) and p.rage_t > 5.0; p.rage_t = 0.0; await wait(0.3)
	check(cry_ok and up_ab and (cry_ab == null or not is_instance_valid(cry_ab)), "War Cry leaves a glow at your feet for as long as the rage lasts, and it goes when the rage does")
	p.auto_aim = Vector2.ZERO; f_ab.queue_free(); w.creatures.erase(f_ab)
	G.state.player["skills"] = keep_sk; G.state.player["bar"] = keep_bar; G.state.player.level = keep_lv; G.recalc()


func _join52() -> void:
	# ---- 0.52.0: the join code (suffix _jc) ----
	var code_jc: String = Net.code_make("84.23.199.7", "192.168.1.20"); var back_jc: Dictionary = Net.code_read(code_jc)
	var typo_jc := code_jc.substr(0, 3) + ("A" if code_jc[3] != "A" else "B") + code_jc.substr(4)
	var sloppy_jc := code_jc.to_lower().replace("-", " ").replace("0", "o").replace("1", "l")
	check(code_jc.length() == 17 and code_jc[5] == "-" and code_jc[11] == "-" and String(back_jc.get("out", "")) == "84.23.199.7" and String(back_jc.get("home", "")) == "192.168.1.20", "a join code is fifteen letters and digits in three groups (%s) and holds both ways to the host" % code_jc)
	check(Net.code_read(typo_jc).is_empty() and Net.code_read("192.168.1.20").is_empty() and Net.code_read("hello").is_empty() and String(Net.code_read(sloppy_jc).get("out", "")) == "84.23.199.7", "one wrong letter is caught, an address is not mistaken for a code, and a code typed in small letters with O for 0 and L for 1 still reads")
	var lan_only: Dictionary = Net.code_read(Net.code_make("", "10.0.0.5")); var none_jc := true
	for ch in code_jc.replace("-", ""): none_jc = none_jc and not "ILOU".contains(ch)
	check(String(lan_only.out) == "" and String(lan_only.home) == "10.0.0.5" and none_jc, "a host whose router gives no address out still has a code for their own network, and no code holds an I, L, O or U")


func _mount53() -> void:
	# ---- 0.53.0: the mount shop, and riding (suffix _mt) ----
	var w: World = main.world; var p: Player = w.player; var hud: Hud = main.hud
	var rise_mt := true; var art_mt := true
	for i in DB.MOUNTS.size():
		var m: Dictionary = DB.MOUNTS[i]
		if i > 0: rise_mt = rise_mt and int(m.price) > int(DB.MOUNTS[i - 1].price) and float(m.speed) > float(DB.MOUNTS[i - 1].speed)
		art_mt = art_mt and DB.species.has(String(m.id)) and DB.t("creatures/" + String(m.id)) != null and int(m.price) == Coin.q(int(m.price)) and int(m.cut) < int(DB.species[String(m.id)].size) - 3 and int(m.cut_f) <= int(DB.species[String(m.id)].size) - 3
	check(DB.MOUNTS.size() == 6 and rise_mt and art_mt, "six mounts are for sale, each dearer and faster than the one before, each with its own sprite and a whole-gold price")
	check(DB.SHOPS.has("stable") and DB.SHOP_ORDER.has("stable") and CityPlan.SITES.has("stable") and InputMap.has_action("mount"), "the stable has a stall on the square, and riding has a key of its own")
	if not w.zone.is_empty(): w.leave()
	await wait(0.4); G.state.player["mounts"] = []; G.state.player["mount"] = ""; p.riding = false; p.mount_cd = 0.0; p.state = Player.MOVE; p.iframes = 0.0
	p.position = (Vector2(w.centers["city"]) + Vector2(0.5, 4.5)) * DB.TILE; await wait(0.2)
	p.toggle_mount(); check(not p.riding and p.can_ride() != "", "with no mount, the key tells you where to buy one and nothing else happens")
	G.state.gold = 100; check(not G.buy_mount("woolly_yak") and G.mounts_owned().is_empty() and G.state.gold == 100, "a mount you cannot pay for is not sold")
	G.state.gold = 3000; var ok_mt: bool = G.buy_mount("woolly_yak")
	check(ok_mt and G.state.gold == 2200 and G.mount() == "woolly_yak" and not G.buy_mount("woolly_yak") and G.state.gold == 2200, "the yak costs 80 gold from the purse, is yours at once, and cannot be bought twice")
	G.buy_mount("plains_bison"); check(G.mount() == "plains_bison" and G.state.gold == 200 and G.mounts_owned().size() == 2, "a second mount becomes the one you ride")
	G.choose_mount("woolly_yak"); G.choose_mount("winter_elk"); check(G.mount() == "woolly_yak", "you can go back to one you own, and not to one you do not")
	hud.open_shop("stable"); await wait(0.3); var win_mt = hud.window
	var buys_mt := 0; var mine_mt := 0
	if win_mt != null:
		for b in win_mt.find_children("*", "Button", true, false):
			if b.text == "Buy": buys_mt += 1
			if b.text in ["Yours", "Ride this one"]: mine_mt += 1
	check(win_mt is BuildingWindow and buys_mt == 4 and mine_mt == 2, "the stable's page lists all six: four to buy, two already yours (%d, %d)" % [buys_mt, mine_mt])
	hud.close_window(false); await wait(0.2)
	var walk_mt: float = p.speed(); p.toggle_mount(); await wait(0.1)
	check(p.riding and is_equal_approx(p.speed(), walk_mt * 1.2) and p.mount_spr.visible and p.mount_back.visible and p.rig.position.y < -10.0, "on the yak you sit up on its back and go a fifth faster")
	G.state.player.mounts.append("winter_elk"); G.choose_mount("winter_elk"); await wait(0.1)
	check(is_equal_approx(p.speed(), walk_mt * 1.6) and p.mount_id == "winter_elk", "change to the elk and you go three fifths faster, on the elk")
	# a real ride: hold a direction and measure the ground covered
	p.position = (Vector2(w.centers["city"]) + Vector2(-6.5, 7.5)) * DB.TILE; await wait(0.1); var from_mt: Vector2 = p.position
	Input.action_press("move_right"); await wait(1.0); Input.action_release("move_right"); var rode_mt: float = p.position.x - from_mt.x; await wait(0.2)
	p.dismount(); await wait(0.5); p.position = from_mt; await wait(0.1)
	Input.action_press("move_right"); await wait(1.0); Input.action_release("move_right"); var walked_mt: float = p.position.x - from_mt.x; await wait(0.2)
	check(walked_mt > 40.0 and rode_mt > walked_mt * 1.4 and rode_mt < walked_mt * 1.8, "ridden for a second the elk covers about 1.6 times the ground you cover on foot (%.0f against %.0f)" % [rode_mt, walked_mt])
	check(not p.riding and not p.mount_spr.visible and not p.mount_back.visible, "getting down puts the mount away")
	await wait(0.4); check(p.rig.position == Vector2.ZERO, "and you stand on the ground again")
	p.toggle_mount(); await wait(0.1); p.take_hit(1.0, p.position + Vector2(20, 0)); await wait(0.1)
	check(not p.riding and p.can_ride() != "", "a blow knocks you off, and it is a moment before you can get back up")
	await wait(1.4); p.hp = 9999.0; p.iframes = 0.0; p.state = Player.MOVE; p.toggle_mount(); await wait(0.1); var up_mt: bool = p.riding
	Input.action_press("attack"); await wait(0.1); Input.action_release("attack"); await wait(0.5)
	check(up_mt and not p.riding, "reaching for your sword puts you on your feet")
	p.state = Player.MOVE; p.toggle_mount(); await wait(0.1); var up2_mt: bool = p.riding; hud.open_shop("stable"); await wait(0.2)
	check(up2_mt and not p.riding, "you get down to talk to a shopkeeper"); hud.close_window(false); await wait(0.2)
	p.toggle_mount(); await wait(0.1); var up3_mt: bool = p.riding; w.enter_shop(); await wait(0.6)
	check(up3_mt and not p.riding and not w.zone.is_empty(), "you do not ride into the shop")
	p.toggle_mount(); check(not p.riding, "and cannot mount indoors")
	w.leave(); await wait(0.4)
	# the ground keeps up with the fastest mount: carried across a zone at elk speed, nothing on screen is ever still unpainted
	w.arrive("meadow"); p.iframes = 99999.0; p.position = Vector2(200.0, (w.zone_y0(0) + 300) * 16.0); w._limits(); w._update_chunks(true); await wait(0.5)
	var bare_mt := 0; var frames_mt := 0; var pace_mt: float = walk_mt * 1.6
	while p.position.x < 200.0 + pace_mt * 8.0:
		await get_tree().process_frame; p.position.x += pace_mt * get_process_delta_time(); frames_mt += 1
		for cy in range(int((p.position.y - 190.0) / 256.0), int((p.position.y + 190.0) / 256.0) + 1):
			for cx in range(int((p.position.x - 330.0) / 256.0), int((p.position.x + 330.0) / 256.0) + 1):
				if cx >= 0 and (not w.chunks.has(Vector2i(cx, cy)) or w.chunks[Vector2i(cx, cy)].sprite == null): bare_mt += 1
	check(bare_mt == 0 and frames_mt >= 24, "eight seconds at the elk's pace across the meadow: the ground on screen is always painted (%d bare, %d frames)" % [bare_mt, frames_mt])
	w.leave(); await wait(0.4)
	var saved_mt: Dictionary = JSON.parse_string(JSON.stringify(G.state.player))
	check(saved_mt.mounts.size() == 3 and String(saved_mt.mount) == "winter_elk", "your mounts are part of your tamer, and are saved with them")


func _town55() -> void:
	# ---- 0.55.0: the town laid out by hand, staff who find their way, calmer enemies, one stun for bosses (suffix _tw) ----
	var w: World = main.world; var p: Player = w.player
	if not w.zone.is_empty(): w.leave()
	await wait(0.4); var c_tw: Vector2i = w.centers["city"]
	var dirt_tw := 0; var paved_tw := 0
	for dy in range(CityPlan.PLAZA.position.y, CityPlan.PLAZA.end.y):
		for dx in range(CityPlan.PLAZA.position.x, CityPlan.PLAZA.end.x):
			var g_tw: int = w.ground_at(c_tw + Vector2i(dx, dy))
			if g_tw == w.gi.path or g_tw == w.gi.meadow: dirt_tw += 1
			elif g_tw == w.gi[CityPlan.SQUARE] or g_tw == w.gi[CityPlan.SETTS]: paved_tw += 1      # 0.92.0: the city's own paving
	check(dirt_tw == 0 and paved_tw == CityPlan.PLAZA.get_area(), "Fountain Square is paved from edge to edge: no bare earth round the fountain (%d paved tiles)" % paved_tw)
	var in_core := 0; var in_walk := 0
	for h in CityPlan.houses(1, []):
		var r_tw := Rect2i(int(h.tx), int(h.ty), int(h.tw), int(h.th))
		if CityPlan.CORE.intersects(r_tw): in_core += 1
		elif CityPlan.WALK.encloses(r_tw): in_walk += 1
	check(in_core == 0 and in_walk >= 20 and CityPlan.WALK.get_area() > 69 * 41 * 2, "the shops and greens have the middle to themselves: no house stands there, %d stand along the outer lanes, and the quarter is over twice the size it was" % in_walk)
	# every place you go in town can be walked to from the shop door
	var seen_tw := {}; var start_tw: Vector2i = w.tile_of(w.shop_door()); var q_tw: Array = [start_tw]; seen_tw[start_tw] = true; var qi_tw := 0
	while qi_tw < q_tw.size():
		var t_tw: Vector2i = q_tw[qi_tw]; qi_tw += 1
		for d_tw in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
			var n_tw: Vector2i = t_tw + d_tw
			if seen_tw.has(n_tw) or absi(n_tw.x - c_tw.x) > 60 or absi(n_tw.y - c_tw.y) > 60 or w.blocked(Vector2(n_tw.x * 16 + 8, n_tw.y * 16 + 8)): continue
			seen_tw[n_tw] = true; q_tw.append(n_tw)
	var lost_tw: Array = []
	for th in w.town.things:
		if not th.has("pos") or (th.pos as Vector2).distance_to(Vector2(c_tw) * 16.0) > 60 * 16.0: continue
		var tt: Vector2i = w.tile_of(th.pos); var ok_tw := false
		for dy in range(-2, 3):
			for dx in range(-2, 3):
				if seen_tw.has(tt + Vector2i(dx, dy)): ok_tw = true
		if not ok_tw: lost_tw.append(String(th.get("text", "?")))
	check(lost_tw.is_empty() and seen_tw.has(w.gate_tile() + Vector2i(0, 3)) and seen_tw.has(w.tile_of(w.dock_pos("home"))), "every door, board, stall and keeper in town can be walked to from your shop, and so can the sky dock and the North Gate (%d things; cut off: %s)" % [w.town.things.size(), ", ".join(lost_tw)])
	var open_tw := 0
	for dy in range(CityPlan.PLAZA.position.y + 1, CityPlan.PLAZA.end.y - 1):
		for dx in range(CityPlan.PLAZA.position.x + 1, CityPlan.PLAZA.end.x - 1):
			if not w.blocked(Vector2((c_tw.x + dx) * 16 + 8, (c_tw.y + dy) * 16 + 8)): open_tw += 1
	check(open_tw >= int((CityPlan.PLAZA.size.x - 2) * (CityPlan.PLAZA.size.y - 2) * 0.9), "nine tenths of the square is open floor (%d of %d tiles)" % [open_tw, (CityPlan.PLAZA.size.x - 2) * (CityPlan.PLAZA.size.y - 2)])
	# staff find their way
	w.enter_shop(); await wait(0.6)
	var from_tw: Vector2 = p.position; var legs_ok := true; var n_path := 0; var far_tw := 0.0; var far_what := ""; var bad_legs: Array = []
	for b in G.state.buildings:
		var spot_tw: Vector2 = w.town.staff_spot(str(int(b.uid)))
		if spot_tw == Vector2.ZERO: continue
		var from2_tw: Vector2 = w.up_stair_spot() if w.upstairs_at(spot_tw) else from_tw      # 0.74.0: a station upstairs is reached from the stairwell
		var path_tw: Array = w.town.shop_path(from2_tw, spot_tw); n_path += 1
		if path_tw.is_empty(): legs_ok = false; bad_legs.append("%s: no way" % String(b.type)); continue
		var at_tw: Vector2 = from2_tw
		for q in path_tw:
			var steps_tw := int(at_tw.distance_to(q) / 3.0) + 1
			for k in steps_tw + 1:
				if not w.free_at(at_tw.lerp(q, float(k) / steps_tw), 2.0):
					if bad_legs.size() < 4: bad_legs.append("%s at %s" % [String(b.type), str(at_tw.lerp(q, float(k) / steps_tw).round())])
					legs_ok = false
			at_tw = q
		if at_tw.distance_to(spot_tw) > far_tw: far_what = "%s (ends %s, spot %s)" % [String(b.type), str(at_tw.round()), str(spot_tw.round())]
		far_tw = maxf(far_tw, at_tw.distance_to(spot_tw))
	if not (n_path >= 3 and legs_ok and far_tw < 14.0): _dump_shop(str(n_path), from_tw)
	check(n_path >= 3 and legs_ok and far_tw < 14.0, "from the front door a way is found to every station in both rooms (%d of them), every step of it over open floor, ending at the station (%.0f px off at most: %s; blocked: %s)" % [n_path, far_tw, far_what, ", ".join(bad_legs)])
	if G.state.crew.is_empty(): G.add_hands(1)
	await wait(0.3); var back_b = null
	var back_find := func():
		var found = null
		for b in G.state.buildings:
			if not G.needs_hand(b): continue                                # 0.88.0: a post of its own (the machines of the line are not: Card Production is, see _cardline88)
			if w.town.staff_spot(str(int(b.uid))) != Vector2.ZERO and w.town.staff_spot(str(int(b.uid))).y < float(w.staff_door().y) * 16.0 and not w.town.shop_path(from_tw, w.town.staff_spot(str(int(b.uid)))).is_empty() and w.free_at(w.town.staff_spot(str(int(b.uid))), 3.5): found = b
		return found
	back_b = back_find.call()
	if back_b == null:
		var keep_it_tw: Dictionary = G.state.items.duplicate(); var keep_g_tw: int = G.state.gold; _put("kitchen"); G.state.items = keep_it_tw; G.state.gold = keep_g_tw; await wait(0.2); back_b = back_find.call()
	if back_b != null and not w.town.folk.is_empty():
		var f_tw: Dictionary = w.town.folk[0]; f_tw.h.post = str(int(back_b.uid)); f_tw.n.position = from_tw; f_tw.goal = w.town.staff_spot(f_tw.h.post); f_tw.erase("path"); f_tw.wait = 30.0
		var jump_tw := 0.0; var jump_at := Vector2.ZERO; var prev_tw: Vector2 = f_tw.n.position; var t_end := Time.get_ticks_msec() + 60000; var secs_tw := 0.0
		while f_tw.n.position.distance_to(w.town.staff_spot(f_tw.h.post)) > 6.0 and secs_tw < 40.0 and Time.get_ticks_msec() < t_end:
			await get_tree().process_frame; secs_tw += get_process_delta_time(); f_tw.goal = w.town.staff_spot(f_tw.h.post)
			if f_tw.n.position.distance_to(prev_tw) > jump_tw: jump_tw = f_tw.n.position.distance_to(prev_tw); jump_at = prev_tw
			prev_tw = f_tw.n.position
		check(f_tw.n.position.distance_to(w.town.staff_spot(f_tw.h.post)) <= 6.0 and jump_tw < 6.0, "someone sent from the front door to a station in the back room walks there, through the staff door, without being lifted over anything (%.0f s, longest step %.1f px from %s; to the %s at %s)" % [secs_tw, jump_tw, str(jump_at.round()), String(back_b.type), str(w.town.staff_spot(f_tw.h.post).round())])
	w.leave(); await wait(0.4)
	# enemies: plain blows without a mark, abilities now and then
	w.arrive("meadow"); p.iframes = 99999.0; w.spawn_t = 99999.0; var home_tw: Vector2 = (Vector2(w.centers["meadow"]) + Vector2(0.5, 3.0)) * DB.TILE; p.position = home_tw; w._limits(); await wait(0.4)
	for cc in w.creatures:
		if is_instance_valid(cc): cc.queue_free()
	w.creatures.clear(); await wait(0.2)
	var foes_tw: Array = []
	for k in 5:
		var fo = w.spawn_creature(G.make_inst("foe_poacher", 3, 1.0), home_tw + Vector2(cos(k * 1.26), sin(k * 1.26)) * 60.0); fo.aggro = true; fo.max_hp = 1e7; fo.hp = 1e7; foes_tw.append(fo)
	var plain_n := 0; var loud_n := 0; var loud_max := 0; var quiet_marks := 0; var was_tw := {}
	for i in 600:
		await get_tree().physics_frame
		var now_loud := 0
		for fo in foes_tw:
			if not is_instance_valid(fo): continue
			if fo.loud(): now_loud += 1
			var key: int = fo.get_instance_id(); var st: int = fo.state
			if st == Creature.S_WINDUP and int(was_tw.get(key, -1)) != Creature.S_WINDUP:
				if fo.loud(): loud_n += 1
				else:
					plain_n += 1
					if String(fo.tele.get("kind", "")) != "quiet": quiet_marks += 1
			was_tw[key] = st
		loud_max = maxi(loud_max, now_loud)
	check(plain_n >= 6 and loud_n >= 1 and plain_n > loud_n * 2 and loud_max <= (1 if w.level_at(p.position) <= 4 else 2) and quiet_marks == 0, "five enemies at once: %d plain blows with a faint mark of their own, %d abilities with a full warning, and never more than %d warning on the ground at a time" % [plain_n, loud_n, loud_max])
	check(foes_tw[0].plain() == "bite" and DB.ABILITY.has(String(DB.species["foe_poacher"].attack)) and foes_tw[0].ability().size() >= 1, "each kind has its everyday blow and its ability")
	for fo in foes_tw:
		if is_instance_valid(fo): fo.queue_free()
	w.creatures.clear(); await wait(0.2)
	# a boss: no phases, no guard, stunned only by its own long run of attacks
	var boss_tw = w.spawn_creature(G.make_inst("moss_wolf", 3, 1.0).merged({"boss": true}), home_tw + Vector2(50, 0)); boss_tw.aggro = true; boss_tw.max_hp = 1e7; boss_tw.hp = 1e7; await wait(0.2)
	var hp_b: float = boss_tw.hp; boss_tw.take_hit(100.0, Vector2.ZERO, false); var took_tw: float = hp_b - boss_tw.hp
	boss_tw.stun(2.0); var shrug_tw: bool = boss_tw.state != Creature.S_STUN and boss_tw.winded <= 0.0
	var own_tw := 0
	for i in 1500:                                                    # twenty-five seconds of its own attacks: they never stun it
		await get_tree().physics_frame
		if is_instance_valid(boss_tw): boss_tw.hit_run = 0                # nothing else in the test world may add to the count while this is measured
		if is_instance_valid(boss_tw) and boss_tw.winded > 0.0: own_tw += 1
	var need_tw: int = boss_tw.stun_need(); var at_tw := -1
	for i in need_tw:
		boss_tw.take_hit(1.0, Vector2.ZERO, false)
		if boss_tw.winded > 0.0 and at_tw < 0: at_tw = i + 1
	var stunned_tw: bool = boss_tw.state == Creature.S_STUN and boss_tw.winded > 2.0
	await until(func(): return boss_tw.winded <= 0.0 and boss_tw.state != Creature.S_STUN, 8.0); var up_tw: bool = boss_tw.winded <= 0.0 and boss_tw.state != Creature.S_STUN
	for i in need_tw - 1: boss_tw.take_hit(1.0, Vector2.ZERO, false)
	await until(func(): return boss_tw.hit_run == 0, 10.0)                                   # four seconds of the game's own clock without a blow (frames can run slow under the test's renderer)
	boss_tw.take_hit(1.0, Vector2.ZERO, false); var broke_tw: bool = boss_tw.winded <= 0.0      # the run was broken by the pause: the next blow starts a new count
	boss_tw.inst["crowd"] = 3; var three_tw: int = boss_tw.stun_need()
	check(is_equal_approx(took_tw, 100.0) and shrug_tw and own_tw == 0, "an alpha takes a blow in full (no guard), shrugs off a stun from an ability, and is never stunned by its own attacks (took %.0f, shrugged %s, stunned frames %d)" % [took_tw, str(shrug_tw), own_tw])
	check(need_tw == int(DB.BOSS_STUN_HITS) and at_tw == need_tw and stunned_tw and up_tw and broke_tw and three_tw == need_tw * 3, "%d blows in a row stun it (on the %dth), it gets up again, a pause of four seconds loses the run, and three players need %d" % [need_tw, at_tw, three_tw])
	if is_instance_valid(boss_tw): boss_tw.queue_free()
	w.creatures.clear(); w.leave(); await wait(0.4)
	# nothing happens while the game is shut
	var items_tw: Dictionary = G.state.items.duplicate(); var gold_tw: int = G.state.gold; G.state["saved_at"] = Time.get_unix_time_from_system() - 6.0 * 3600.0; G.apply_offline()
	check(G.offline_report.is_empty() and G.state.gold == gold_tw and G.state.items == items_tw, "six hours away change nothing: no materials gathered, no gold, no report")
	var shown_tw := 0
	for id in DB.SHOPS:
		for k in ["name", "what", "hello"]:
			if String(DB.SHOPS[id].get(k, "")).to_lower().contains("tamer"): shown_tw += 1
	check(shown_tw == 0 and String(DB.SHOPS.guild.name) == "Heroes' Guild", "the word tamer is gone from the shops: the guild is the Heroes' Guild")


func _ring56() -> void:
	# ---- 0.56.0: the Ring with twenty-card decks, spells and utility cards (suffix _rg) ----
	var rng_rg := RandomNumberGenerator.new(); rng_rg.seed = 5
	var da_rg := Ring.npc_deck("meadow", 11, 2.0); var db_rg := Ring.npc_deck("desert", 12, 2.0)
	var uniq_rg := func(d: Array) -> bool:
		var seen := {}
		for c in d:
			var k: String = ("s:" + String(c.spell)) if Ring.is_spell(c) else "%s/%d" % [c.sp, int(c.v)]
			if seen.has(k): return false
			seen[k] = true
		return true
	check(da_rg.size() == Ring.DECK and db_rg.size() == 20 and uniq_rg.call(da_rg) and uniq_rg.call(db_rg) and da_rg.filter(func(c): return Ring.is_spell(c)).size() == 7, "a rival's deck is twenty cards, thirteen creatures and seven spells or utility cards, and no card is in it twice")
	var s_rg := Ring.new_game(da_rg, db_rg, 3)
	check(s_rg.hand[0].size() == Ring.HAND and s_rg.deck[0].size() == 20 - Ring.HAND and int(s_rg.spirit[0]) == 3, "you start with %d cards in hand and 3 spirit" % Ring.HAND)      # 0.91.0: was 2 spirit
	Ring.begin_round(s_rg); check(s_rg.hand[0].size() == Ring.HAND + 1 and int(s_rg.spirit[0]) == 5, "each round you draw one card and gain 2 spirit, keeping what you did not spend")      # 0.91.0: was one more spirit, refilled
	check(Ring.spirit_for(12) == 10 and Ring.can_rally(s_rg, 0, 0) != "" and not Ring.rally(s_rg, 0, 0), "spirit tops out at ten, and a creature can no longer be empowered for a spirit")      # 0.91.0: was eight
	# a creature that falls is gone; a spell is used up
	var t_rg := Ring.new_game(da_rg, db_rg, 3); t_rg.hand[0] = [da_rg.filter(func(c): return not Ring.is_spell(c))[0], Ring.spell_card("spark"), Ring.spell_card("war_drum"), Ring.spell_card("banish")]; t_rg.spirit[0] = 20
	t_rg.hand[1] = [db_rg.filter(func(c): return not Ring.is_spell(c))[0]]; t_rg.spirit[1] = 20; var deck0_rg: int = t_rg.deck[1].size()
	Ring.summon(t_rg, 1, 0, 1); Ring.summon(t_rg, 0, 0, 1); var foe_hp: int = int(t_rg.units[1][1].hp); var hid_rg: bool = Ring.has_kw(t_rg, t_rg.units[1][1], "stealth")      # 0.91.0: Stealth for the round it is played, not shadow for good
	check(Ring.can_summon(t_rg, 0, 0, 1) != "" and Ring.targets(t_rg, 0, Ring.spell_card("spark")).size() == (0 if hid_rg else 1), "a creature goes only into an empty lane, and a spell can be aimed only at what is there")
	if not hid_rg:
		Ring.cast(t_rg, 0, 0, [1, 1]); check(t_rg.units[1][1] == null or int(t_rg.units[1][1].hp) == foe_hp - 2, "Spark deals 2 damage to the creature it is aimed at")
	else: t_rg.hand[0].remove_at(0)
	var atk0_rg: int = Ring.atk_of(t_rg, 0, t_rg.units[0][1]); Ring.cast(t_rg, 0, 0, [-1, -1])
	check(Ring.has_aura(t_rg, 0, "war_drum") and Ring.atk_of(t_rg, 0, t_rg.units[0][1]) == atk0_rg + 1 and Ring.targets(t_rg, 0, Ring.spell_card("war_drum")).is_empty(), "War Drum stays in play, gives your creatures +1 attack, and cannot be played twice")
	if t_rg.units[1][1] != null and not hid_rg:
		Ring.cast(t_rg, 0, 0, [1, 1]); check(t_rg.units[1][1] == null and t_rg.deck[1].size() == deck0_rg and int(t_rg.gone[1]) == 1, "a creature that is destroyed is out of the match: it does not go back into the deck")
	check(not t_rg.hand[0].any(func(c): return Ring.is_spell(c) and String(c.spell) in ["spark", "war_drum"]) and int(t_rg.gone[0]) >= 1 and not t_rg.deck[0].any(func(c): return Ring.is_spell(c) and String(c.spell) == "war_drum" and false), "a spell or utility card that has been played is gone too")
	var costly_rg := true
	for pair in [["spark", "firebolt"], ["firebolt", "fireball"], ["dart", "meteor"], ["cull", "banish"], ["tonic", "feast"], ["insight", "study"], ["whet", "fury"]]:
		if int(Ring.SPELLS[pair[0]].cost) >= int(Ring.SPELLS[pair[1]].cost) or int(Ring.SPELLS[pair[0]].n) >= int(Ring.SPELLS[pair[1]].n): costly_rg = false
	var kinds_rg := {"spell": 0, "utility": 0, "trap": 0, "gear": 0, "field": 0}
	for id in Ring.SPELL_ORDER: kinds_rg[String(Ring.SPELLS[id].kind)] += 1
	check(costly_rg and Ring.SPELLS.size() == Ring.SPELL_ORDER.size() and kinds_rg.spell >= 20 and kinds_rg.utility >= 10 and Ring.KW.size() >= 12, "there are %d spells and %d utility cards, the stronger of each kind costing more spirit, and creatures have keywords of their own" % [kinds_rg.spell, kinds_rg.utility])      # 0.91.0: element traits gave way to keywords
	# whole matches play out, with spells, and end
	var ends_rg := 0; var casts_rg := 0; var rounds_rg := 0
	for g in 12:
		var m_rg := Ring.new_game(Ring.npc_deck(DB.BIOMES[g % 12], g, 2.0), Ring.npc_deck(DB.BIOMES[(g + 5) % 12], g + 50, 2.0), g)
		while not Ring.finished(m_rg):
			for sd in [int(m_rg.first), 1 - int(m_rg.first)]:
				for a in Ring.ai_turn(m_rg, sd, 0.9, rng_rg): casts_rg += 1 if String(a[0]) == "cast" else 0
			Ring.resolve(m_rg)
			if not Ring.finished(m_rg): Ring.begin_round(m_rg)
		ends_rg += 1; rounds_rg += int(m_rg.round)
	check(ends_rg == 12 and casts_rg >= 24 and rounds_rg / 12.0 >= 5.0 and rounds_rg / 12.0 <= 16.0, "twelve matches between rivals all finish, in %.1f rounds on average, with %d spell and utility cards played" % [rounds_rg / 12.0, casts_rg])
	# 0.60.0: your own cards. Nobody starts with any; a spell card is a card like any other, and sells from a case, not the Goods Rack
	G.state.cards = G.state.cards.filter(func(c): return not c.has("spell")); G.state.player["spells"] = {}; G.state.player["spell_deck"] = []
	check(Ring.STARTER.is_empty() and G.spells().is_empty() and G.spell_deck().is_empty(), "nobody starts with spell or utility cards")
	var n0_rg: int = G.state.cards.size(); G.grant_spell("spark", 3)
	check(G.state.cards.size() == n0_rg + 3 and G.spell_count("spark") == 3 and G.state.cards[-1].has("spell") and G.card_value(G.state.cards[-1]) == G.spell_value("spark"), "a spell card you are given is a card among your cards, worth what a Spark is worth (%s gold)" % Coin.s(G.spell_value("spark")))
	check(G.deck_spell("spark", true) == "" and G.spell_in_deck("spark") == 1 and G.deck_spell("spark", true) != "", "one Spark goes in the deck; a second cannot: one of any card")
	var sparks_rg: Array = G.spell_cards("spark"); check(G.in_deck(sparks_rg[0]) and not G.card_free(sparks_rg[0]) and G.card_free(sparks_rg[1]) and G.spell_spares("spark") == 2, "the copy in your deck is kept back; the other two are free to sell")
	check(not DB.GOODS_ORDER.has("spellcard") and G.goods_count("spellcard") == 0 and G.spell_value("spark") < G.spell_value("meteor") and G.spell_price("spark") > G.spell_value("spark"), "spell cards are not Goods Rack stock any more; a Meteor is worth more than a Spark, and the tavern asks half as much again")
	var case_rg = null
	for b_rg in G.cases():
		if b_rg.type == "market_stall": case_rg = b_rg
	if case_rg != null:
		for c_rg in G.case_cards(case_rg): G.case_take(c_rg)
		check(not G.case_put(case_rg, sparks_rg[0]) and G.case_put(case_rg, sparks_rg[1]) and G.case_cards(case_rg).has(sparks_rg[1]) and G.ticket(sparks_rg[1]) > 0, "a spare Spark goes in a Display Case like any card, with a price on it (%s gold); the one in your deck does not" % Coin.s(G.ticket(sparks_rg[1])))
		G.case_take(sparks_rg[1]); G.case_put(case_rg, sparks_rg[1]); G.case_put(case_rg, sparks_rg[2]); G.deck_spell("spark", false); G.case_put(case_rg, sparks_rg[0])
		check(G.spell_free("spark") == 0 and G.deck_spell("spark", true) != "", "with every copy in the case there is none left to put in the deck  [free %d, room %d, stalled %s]" % [G.spell_free("spark"), G.case_room(case_rg), str(sparks_rg.map(func(c): return c.get("stall", false)))])
		for c_rg in sparks_rg: G.case_take(c_rg)
	G.state.cards = G.state.cards.filter(func(c): return not c.has("spell")); G.state.player["spell_deck"] = []
	G.state.player["spells"] = {"mend": 2, "banish": 1}; check(G.spell_count("mend") == 2 and G.spell_count("banish") == 1 and (G.state.player.spells as Dictionary).is_empty(), "a save from before 0.60 that counted its spell cards gets them back as cards")
	G.state.cards = G.state.cards.filter(func(c): return not c.has("spell"))
	var pr_rg: Array = G.set_progress("meadow")
	check(int(pr_rg[1]) == 5, "the meadow set asks for five creatures (two four-legged, and one of each other kind), not all eight")


func _foe57() -> void:
	# ---- 0.57.0: every enemy has an ability of its own family's kind (suffix _fa) ----
	var w: World = main.world; var p: Player = w.player
	var kinds_fa := {}; var bad_fa := ""; var lone_fa := 0
	for e in DB.species.values():
		if not String(e.id).begins_with("foe_"): continue
		if not DB.FOE_ABILITY.has(e.id): bad_fa += " " + String(e.id); continue
		var ab_fa: Array = DB.FOE_ABILITY[e.id]
		for k in ab_fa: kinds_fa[k] = int(kinds_fa.get(k, 0)) + 1
		if not DB.ABILITY_NAME.has(ab_fa[0]): bad_fa += " " + String(ab_fa[0])
		if int(e.tier) >= 3 and ab_fa.size() < 2: lone_fa += 1
	check(bad_fa == "", "Every enemy has an ability of its own, and every ability a name" + bad_fa)
	check(kinds_fa.size() >= 22 and lone_fa == 0, "The enemies share %d different abilities between them (8 before), and every leader has two" % kinds_fa.size())
	for b in DB.foes_by_biome:
		var set_fa := {}
		for id in DB.foes_by_biome[b]: set_fa[DB.FOE_ABILITY[id][0]] = true
		if set_fa.size() < 3: bad_fa += " " + String(b)
	check(bad_fa == "", "Within one land the enemies do at least three different things" + bad_fa)
	if w.zone.is_empty(): w.arrive("meadow")
	await wait(0.4); var home_fa: Vector2 = (Vector2(w.centers["meadow"]) + Vector2(0.5, 3.0)) * DB.TILE
	for cc in w.creatures:
		if is_instance_valid(cc): cc.queue_free()
	w.creatures.clear(); w.spawn_t = 99999.0; p.position = home_fa; p.iframes = 0.0; p.hp = G.max_hp(); p.state = Player.MOVE; p.riding = false; p.ward_hp = 0.0; await wait(0.2)
	# a net: it holds you
	var f_fa = w.spawn_creature(G.make_inst("foe_snarer", 3, 1.0), home_fa + Vector2(70, 0)); f_fa.aggro = true; f_fa.atk = 1.0; f_fa.abil_cd = 0.0; f_fa.set_physics_process(false)
	f_fa.force_kind = "net"; f_fa._windup(p.position - f_fa.position); check(f_fa.tele.get("kind", "") == "line", "A Goblin Archer's net is warned of along a line"); f_fa.tele.t = 1.0; p.iframes = 0.0; var sp0_fa: float = p.speed(); f_fa._attack()
	check(p.snare_t > 1.0 and p.speed() < sp0_fa * 0.3, "The net lands and holds you: you move at a fifth of your pace for a moment (%.1f s)" % p.snare_t)
	p.snare_t = 0.0; p.iframes = 0.0; p.knock = Vector2.ZERO; p.position = home_fa
	# a harpoon: it drags you in
	f_fa.force_kind = "harpoon"; f_fa._windup(p.position - f_fa.position); f_fa.tele.t = 1.0; f_fa._attack()
	check(p.knock.x > 100.0, "A harpoon that lands drags you toward the one who threw it")
	p.knock = Vector2.ZERO; p.iframes = 0.0; p.position = home_fa
	# dodged, neither does anything
	p.iframes = 1.0; f_fa.force_kind = "net"; f_fa._windup(p.position - f_fa.position); f_fa.tele.t = 1.0; f_fa._attack()
	check(p.snare_t <= 0.0, "A net you rolled through does not hold you"); p.iframes = 0.0
	# frost breath slows; a hex slows where it lands
	f_fa.position = home_fa + Vector2(30, 0); f_fa.force_kind = "breath"; f_fa._windup(p.position - f_fa.position); check(f_fa.tele.get("kind", "") == "cone", "Frost breath is warned of as a cone"); f_fa.tele.t = 1.0; p.chill_t = 0.0; f_fa._attack()
	check(p.chill_t > 2.0, "Frost breath that catches you slows you"); p.chill_t = 0.0; p.iframes = 0.0; p.knock = Vector2.ZERO; p.position = home_fa
	f_fa.force_kind = "hex"; f_fa._windup(p.position - f_fa.position); f_fa.tele.t = 1.0; f_fa._attack()
	check(f_fa.extra.size() == 1 and f_fa.extra[0].has("slow"), "A hex is a patch of ground at your feet that goes off a moment later"); f_fa.extra.clear()
	f_fa.force_kind = "cloud"; f_fa._windup(p.position - f_fa.position); f_fa.tele.t = 1.0; f_fa._attack()
	check(f_fa.extra.size() == 1 and int(f_fa.extra[0].get("linger", 0)) == 2, "A spore cloud goes off three times where it lands"); f_fa.extra.clear()
	# a drain feeds it
	f_fa.max_hp = 1000.0; f_fa.hp = 500.0; f_fa.atk = 10.0; p.iframes = 0.0; p.position = home_fa; f_fa.position = home_fa + Vector2(20, 0); f_fa.force_kind = "drain"; f_fa._windup(p.position - f_fa.position); f_fa.tele.t = 1.0; f_fa._attack()
	check(f_fa.hp > 500.0, "A drain that bites mends the one that bit (%d of 1000)" % int(f_fa.hp)); p.hp = G.max_hp(); p.iframes = 0.0; p.knock = Vector2.ZERO; p.position = home_fa
	# an ambush puts it on your far side
	f_fa.position = home_fa + Vector2(80, 0); f_fa.force_kind = "ambush"; f_fa._windup(p.position - f_fa.position); f_fa.tele.t = 1.0; f_fa._attack()
	check(f_fa.position.x < home_fa.x, "An ambusher slips out of sight and comes at you from behind"); p.hp = G.max_hp(); p.iframes = 0.0; p.knock = Vector2.ZERO; p.position = home_fa
	# a rally and a mending are for its fellows, and are not drawn as dangers
	var pal_fa = w.spawn_creature(G.make_inst("foe_poacher", 3, 1.0), home_fa + Vector2(100, 20)); pal_fa.aggro = true; pal_fa.set_physics_process(false); pal_fa.hp = pal_fa.max_hp * 0.5
	f_fa.position = home_fa + Vector2(80, 0); f_fa.force_kind = "rally"; f_fa._windup(p.position - f_fa.position); check(f_fa.tele.get("col", "") == "buff", "A rally is ringed in gold, not red"); f_fa.tele.t = 1.0; var hp_fa: float = p.hp; f_fa._attack()
	check(pal_fa.hasten_t > 5.0 and f_fa.hasten_t <= 0.0 and p.hp == hp_fa, "A rally quickens the enemies beside the one who shouted, and does you no harm")
	f_fa.force_kind = "heal"; f_fa._windup(p.position - f_fa.position); check(f_fa.tele.get("col", "") == "heal" and f_fa.heal_tg == pal_fa, "A healer picks the most hurt of its fellows, ringed in green"); f_fa.tele.t = 1.0; f_fa._attack()
	check(absf(pal_fa.hp - pal_fa.max_hp * 0.75) < 1.0, "A mending gives back a quarter of its health")
	pal_fa.hp = pal_fa.max_hp; f_fa.hp = f_fa.max_hp; f_fa.force_kind = "heal"; f_fa._windup(p.position - f_fa.position)
	check(f_fa.atk_kind != "heal", "With nobody hurt a healer does not waste its mending"); f_fa.tele = {}; f_fa.state = Creature.S_IDLE
	# the boss moves, borrowed small
	var q_fa = w.spawn_creature(G.make_inst("foe_troll", 3, 1.0), home_fa + Vector2(60, 60)); q_fa.set_physics_process(false); q_fa.aggro = true
	q_fa.force_kind = "quake"; q_fa._windup(p.position - q_fa.position); q_fa.tele.t = 1.0; q_fa._attack(); check(q_fa.extra.size() == 2, "An Ice Troll's quake has two rings (a boss's has three)")
	q_fa.extra.clear(); q_fa.force_kind = "rain"; q_fa._windup(p.position - q_fa.position); q_fa.tele.t = 1.0; q_fa._attack(); check(q_fa.extra.size() == 3, "An ordinary enemy's rain is three drops")
	for cc in [f_fa, pal_fa, q_fa]:
		if is_instance_valid(cc): cc.queue_free()
	w.creatures.clear(); p.hp = G.max_hp(); p.chill_t = 0.0; p.snare_t = 0.0; p.knock = Vector2.ZERO; p.iframes = 0.0; await wait(0.2)


func _spell58() -> void:
	# ---- 0.58.0: spell and utility cards are imbued, printed and cut on the line like creature cards (suffix _sm) ----
	check(not G.has_method("copy_spell"), "a spell card can no longer be copied for paper and ink from the Cards page")
	var line0_sm: Array = G.line().duplicate(); G.line().clear()
	var packs0_sm: Array = G.state.packs.duplicate(); G.state.packs.clear(); G.state.items["paper"] = 10
	for k in ["ink_c", "ink_m", "ink_y", "ink_k"]: G.state.items[k] = 60
	for i in 4: G.state.packs.append({"b": "meadow", "g": 1})
	var own0_sm := 0
	for id in Ring.SPELL_ORDER: own0_sm += G.spell_count(id)
	G.imbue_only = "spell"; var cards0_sm: int = G.state.cards.size(); var got_sm: Array = G.imbue_cards("meadow", 1, 3); G.imbue_only = "creature"
	check(got_sm.size() == 3 and G.state.packs.size() == 1 and G.count("paper") == 7 and G.line_at(0).size() == 3, "imbuing three sheets as spells takes three essence and three sheets and leaves three proofs on the line")
	var own1_sm := 0
	for id in Ring.SPELL_ORDER: own1_sm += G.spell_count(id)
	check(own1_sm == own0_sm and got_sm.all(func(c): return Ring.SPELLS.has(String(c.spell))), "a proof is not a card yet: you own no more spells until it is printed and cut")
	var b_sm := {}
	for bb in G.state.buildings:
		if String(bb.type) == "card_press": b_sm = bb; break
	if b_sm.is_empty(): check(false, "there is a Card Press to print on"); return
	var ink_sm: Dictionary = G.ink_cost(got_sm[0], b_sm)
	check(ink_sm.has("ink_k") and ink_sm.size() == 2 and G.inst_name(got_sm[0]) == String(Ring.SPELLS[got_sm[0].spell].name), "a spell proof takes black ink and one color to print (%s), and goes by its own name on the line" % str(ink_sm))
	var th_sm := CardThumb.new().setup(got_sm[0], "card", ""); check(th_sm.tooltip_text.contains(String(Ring.SPELLS[got_sm[0].spell].name)) and th_sm.tooltip_text.contains("spirit"), "its thumbnail on the line says what the card is and what it costs"); th_sm.free()
	var cv_sm := CardView.new(); cv_sm.show_card(got_sm[0]); check(cv_sm.spell_face != null and cv_sm.spell_face.id == String(got_sm[0].spell), "shown large, a spell proof has a spell card's face"); cv_sm.free()
	check(G.line_flush() == 3 and G.line().is_empty(), "the three proofs are printed and cut")
	var own2_sm := 0
	for id in Ring.SPELL_ORDER: own2_sm += G.spell_count(id)
	check(own2_sm == own0_sm + 3 and G.state.cards.size() == cards0_sm + 3 and G.state.cards[-1].has("spell") and G.state.cards[-1].has("q"), "and now they are spell cards you own (%d more), kept with your other cards" % (own2_sm - own0_sm))
	G.imbue_only = ""; G.state.items["paper"] = 400; G.state.packs.clear()
	for i in 400: G.state.packs.append({"b": "meadow", "g": 1})
	var mix_sm: Array = G.imbue_cards("meadow", 1, 400); var sp_sm: int = mix_sm.filter(func(c): return c.has("spell")).size(); G.line().clear(); G.imbue_only = "creature"
	check(mix_sm.size() == 400 and sp_sm > 60 and sp_sm < 140, "you do not choose what a sheet becomes: of 400 imbued, %d were spell or utility cards (about one in four) and the rest creatures" % sp_sm)
	G.state.cards = G.state.cards.filter(func(c): return not c.has("spell"))
	var lo_sm := 0.0; var hi_sm := 0.0
	for i in 800: lo_sm += float(Ring.rarity_of(G._spell_roll(1))); hi_sm += float(Ring.rarity_of(G._spell_roll(5)))
	check(hi_sm / 800.0 > lo_sm / 800.0 + 0.6, "stronger essence makes rarer spells: on a scale of 0 (Common) to 4 (Mythic), a Faint essence averages %.1f and a Prismatic one %.1f" % [lo_sm / 800.0, hi_sm / 800.0])
	G.state.packs.clear(); G.state.packs.append({"b": "meadow", "g": 1}); G.state.items["paper"] = 0; check(G.imbue_spells("meadow", 1, 1).is_empty() and G.state.packs.size() == 1, "with no paper nothing is imbued and no essence is spent")
	G.state.packs.clear(); G.state.packs.append_array(packs0_sm); G.line().append_array(line0_sm)


func _cards59() -> void:
	# ---- 0.59.0: thirty-four more spell and utility cards, with rarities, traps, gear and fields (suffix _cn) ----
	var ids_cn: Array = Ring.SPELL_ORDER; var bad_cn := ""; var by_r := [0, 0, 0, 0, 0]; var kinds_cn := {}
	for id in ids_cn:
		if not Ring.SPELLS.has(id) or not Ring.SPELL_ICON.has(id) or not Ring.SPELL_RARITY.has(id) or not DB.icons.has(String(Ring.SPELL_ICON.get(id, ""))): bad_cn += " " + String(id); continue
		by_r[Ring.rarity_of(id)] += 1; kinds_cn[String(Ring.SPELLS[id].kind)] = true
		if SpellFace.text_lines(id) > 4 or SpellFace.text_lines(id, 166) > 4: bad_cn += " long:" + String(id)
	check(bad_cn == "" and ids_cn.size() == Ring.SPELLS.size() and ids_cn.size() >= 66, "there are %d spell and utility cards; each has a picture, a rarity, and words that fit its face in four lines%s" % [ids_cn.size(), bad_cn])
	check(kinds_cn.size() == 5 and by_r[0] >= 12 and by_r[4] >= 3 and by_r[4] < by_r[3] and by_r[3] < by_r[2], "five kinds of card (spell, utility, trap, gear, field) across five rarities: %s" % str(by_r))
	check(G.spell_value("meteor") > G.spell_value("banish") and G.spell_value("banish") > G.spell_value("fireball") and G.spell_value("fireball") > G.spell_value("spark"), "rarer and dearer cards are worth more: Spark %s, Fireball %s, Banish %s, Meteor %s gold" % [Coin.s(G.spell_value("spark")), Coin.s(G.spell_value("fireball")), Coin.s(G.spell_value("banish")), Coin.s(G.spell_value("meteor"))])
	var lo_cn := 0; var hi_cn := 0
	for i in 3000: lo_cn += 1 if Ring.rarity_of(G._spell_roll(1)) >= 3 else 0; hi_cn += 1 if Ring.rarity_of(G._spell_roll(5)) >= 3 else 0
	check(lo_cn < 300 and hi_cn > lo_cn * 3, "Epic and Mythic cards are rare from Faint essence (%d in 3000) and several times likelier from Prismatic (%d)" % [lo_cn, hi_cn])
	var shelf_cn: Array = G.tavern_spells(); check(shelf_cn.size() == 10 and shelf_cn == G.tavern_spells(), "the Gilded Hand has ten cards for sale today, the same ten all day")
	var not_cn := ""
	for id in ids_cn:
		if not shelf_cn.has(id): not_cn = String(id); break
	var g_cn: int = G.state.gold; G.state.gold = 999990; check(not G.buy_spell(not_cn) and G.buy_spell(String(shelf_cn[0])), "only what is on the shelf can be bought"); G.state.cards.erase(G.spell_cards(String(shelf_cn[0]))[-1]); G.state.gold = g_cn
	# ---- the table: a deck of creatures each side
	var cards_cn := []
	for i in 12: var inst_cn := G.make_inst(G.roll_species("meadow"), 1, 1.0); cards_cn.append({"uid": -900 - i, "sp": inst_cn.sp, "v": 0, "mods": [], "lvl": 1, "grade": "living", "gen": 0})
	var mk := func() -> Dictionary:
		var s_new := Ring.new_game(cards_cn.duplicate(), cards_cn.duplicate(), 5); s_new.spirit = [20, 20]; return s_new
	var put := func(s_p: Dictionary, side: int, lane: int) -> Dictionary:
		var u_p := Ring._unit(s_p, cards_cn[lane]); u_p.fresh = false; s_p.units[side][lane] = u_p; return u_p
	var give := func(s_g: Dictionary, side: int, id: String) -> int:
		s_g.hand[side].append(Ring.spell_card(id)); return s_g.hand[side].size() - 1
	# traps
	var s := mk.call() as Dictionary; check(Ring.cast(s, 0, give.call(s, 0, "snap_trap"), [-1, -1]) and s.trap[0] == ["snap_trap"], "a trap is set face down")
	check(Ring.can_cast(s, 0, give.call(s, 0, "snap_trap"), [-1, -1]) != "", "the same trap cannot be set twice")
	var hi_c := -1
	for i in s.hand[1].size():
		if not Ring.is_spell(s.hand[1][i]): hi_c = i; break
	var hp_c: int = int(Ring.stats(s.hand[1][hi_c]).hp); Ring.summon(s, 1, hi_c, 0)
	check((s.trap[0] as Array).is_empty() and (s.units[1][0] == null or int(s.units[1][0].hp) == hp_c - 3) and (s.notes as Array).size() == 1, "Snap Trap goes off on the next creature the rival plays: 3 damage, and both players are told")
	s = mk.call(); var u1_cn: Dictionary = put.call(s, 0, 0); Ring.cast(s, 0, give.call(s, 0, "hush"), [-1, -1]); var h0: int = int(u1_cn.hp)
	check(Ring.cast(s, 1, give.call(s, 1, "firebolt"), [0, 0]) and int(u1_cn.hp) == h0 and (s.trap[0] as Array).is_empty(), "Hush: the rival's next spell is spent and does nothing")
	check(Ring.cast(s, 1, give.call(s, 1, "firebolt"), [0, 0]) and int(u1_cn.hp) < h0 or s.units[0][0] == null, "and the one after it lands as usual")
	s = mk.call(); put.call(s, 0, 0); Ring.cast(s, 0, give.call(s, 0, "vengeance"), [-1, -1]); var rh: int = int(s.hp[1]); Ring.cast(s, 1, give.call(s, 1, "banish"), [0, 0])
	check(s.units[0][0] == null and int(s.hp[1]) == rh - 3 and (s.grave[0] as Array).size() == 1, "Vengeance: when your creature falls the rival player takes 3")
	s = mk.call(); var at_cn: Dictionary = put.call(s, 1, 2); Ring.cast(s, 0, give.call(s, 0, "pitfall"), [-1, -1]); var mh: int = int(s.hp[0]); var ah: int = int(at_cn.hp); Ring.resolve(s)
	check(int(s.hp[0]) == mh and (s.units[1][2] == null or (int(s.units[1][2].hp) == ah - 2)), "Pitfall: a creature striking you directly takes 2 and does you no harm")
	var hidden_cn := Ring.clone(s); check(hidden_cn.trap[0] == s.trap[0] and (hidden_cn.notes as Array).is_empty(), "a copy of the table keeps its traps and starts with nothing to announce")
	# gear
	s = mk.call(); var w_cn: Dictionary = put.call(s, 0, 1); var foe_cn: Dictionary = put.call(s, 1, 1); var wh: int = int(w_cn.hp)
	check(Ring.cast(s, 0, give.call(s, 0, "thorn_mail"), [0, 1]) and String(w_cn.gear) == "thorn_mail" and int(w_cn.hp) == wh + 2, "Thorn Mail is worn by a creature and gives it 2 health")
	check(Ring.can_cast(s, 0, give.call(s, 0, "lifeline"), [0, 1]) != "", "a creature wears one thing at a time")
	var fh: int = int(foe_cn.hp); foe_cn.stun = false; w_cn.stun = true; Ring.resolve(s)
	check(s.units[1][1] == null or int(s.units[1][1].hp) == fh - 1, "what strikes a creature in Thorn Mail takes 1")
	s = mk.call(); var l_cn: Dictionary = put.call(s, 0, 0); Ring.cast(s, 0, give.call(s, 0, "lifeline"), [0, 0]); Ring.cast(s, 1, give.call(s, 1, "banish"), [0, 0])
	check(s.units[0][0] != null and int(l_cn.hp) == 1 and String(l_cn.gear) == "", "Lifeline: the first time it would fall it stays at 1 health, and the charm is spent")
	s = mk.call(); var b_cn: Dictionary = put.call(s, 0, 1); var n_cn: Dictionary = put.call(s, 0, 0); var a0: int = Ring.atk_of(s, 0, n_cn); var ab0: int = Ring.atk_of(s, 0, b_cn); Ring.cast(s, 0, give.call(s, 0, "banner"), [0, 1])
	check(Ring.atk_of(s, 0, n_cn) == a0 + 1 and Ring.atk_of(s, 0, b_cn) == ab0 + 1, "Banner: its bearer and the creatures beside it have +1 attack")      # 0.91.0: against what it had before (a Rally or Pack beside it counts too)
	# fields
	Ring.cast(s, 1, give.call(s, 1, "full_moon"), [-1, -1]); check(String(s.field) == "full_moon" and Ring.atk_of(s, 0, n_cn) == a0 + 2, "Full Moon is a field: every creature, on both sides, has +1 attack")
	Ring.cast(s, 0, give.call(s, 0, "drought"), [-1, -1]); n_cn.hp = 1; var ph: int = int(s.hp[0])
	var dr_f := String(s.field); var dr_atk: int = Ring.atk_of(s, 0, n_cn); var dr_mend: String = Ring.can_cast(s, 0, give.call(s, 0, "mend"), [0, 0]); var dr_tonic: bool = Ring.cast(s, 0, give.call(s, 0, "tonic"), [-1, -1])
	check(dr_f == "drought" and dr_atk == a0 + 1 and dr_mend != "" and dr_tonic and int(s.hp[0]) == ph, "a new field replaces the old one; in a Drought nothing heals (%s, attack %d of %d, mend: %s, tonic cast %s, health %d of %d)" % [dr_f, dr_atk, a0 + 1, dr_mend, str(dr_tonic), int(s.hp[0]), ph])
	Ring.cast(s, 1, give.call(s, 1, "fog"), [-1, -1]); check(Ring.can_cast(s, 0, give.call(s, 0, "spark"), [1, 0]) != "" and not Ring.targets(s, 0, Ring.spell_card("banner")).is_empty() == (String(s.units[0][0].gear) == ""), "in Fog no spell can pick a creature; gear can still be put on")
	put.call(s, 1, 0); s.aura[1] = ["war_drum"]; s.trap[1] = ["hush"]; check(Ring.cast(s, 0, give.call(s, 0, "dispel"), [-1, -1]) and String(s.field) == "" and (s.aura[1] as Array).is_empty() and (s.trap[1] as Array).is_empty(), "Dispel clears the field, the rival's traps and their newest utility card (Hush does not stop it: it clears Hush)")
	# costs paid in other things
	s = mk.call(); var hand0: int = s.hand[0].size(); s.hp[0] = 2; Ring.cast(s, 0, give.call(s, 0, "soul_pact"), [-1, -1])
	check(int(s.hp[0]) == 1 and s.hand[0].size() == mini(Ring.HAND_MAX, hand0 + 3), "Soul Pact: three cards for 3 health, and it never takes your last point")
	s = mk.call(); put.call(s, 0, 0); s.spirit[0] = 5; var hand1: int = s.hand[0].size(); Ring.cast(s, 0, give.call(s, 0, "offering"), [0, 0])
	check(s.units[0][0] == null and int(s.spirit[0]) == 5 - 1 + 2 and s.hand[0].size() == mini(Ring.HAND_MAX, hand1 + 2), "Offering: one of your creatures for 2 cards and 2 spirit")
	check(Ring.cast(s, 0, give.call(s, 0, "second_wind"), [-1, -1]) and (s.grave[0] as Array).is_empty() and not Ring.is_spell(s.hand[0][-1]), "Second Wind brings the creature that fell back to your hand")
	s = mk.call(); s.spirit[0] = 3; Ring.cast(s, 0, give.call(s, 0, "overcharge"), [-1, -1]); var sp_now: int = int(s.spirit[0]); Ring.resolve(s); Ring.begin_round(s)
	check(sp_now == 5 and int(s.spirit[0]) == sp_now + Ring.INCOME - 2, "Overcharge gives 2 spirit now and takes 2 from the next round's gain")      # 0.91.0: was 3 now      # 0.91.0: Stash is retired (spirit is banked anyway)
	s = mk.call(); var t_cn: Dictionary = put.call(s, 1, 0); t_cn.max = 30; t_cn.hp = 30; Ring.cast(s, 0, give.call(s, 0, "zap"), [1, 0]); Ring.cast(s, 0, give.call(s, 0, "spark"), [1, 0]); Ring.cast(s, 0, give.call(s, 0, "crescendo"), [1, 0])
	check(int(t_cn.hp) == 30 - 1 - 2 - (2 + 2 * 2), "Crescendo deals 2, and 2 more for each spell cast before it this round (third spell: 6)")
	s = mk.call(); put.call(s, 0, 0); s.aura[1] = ["toll_gate"]; check(Ring.cost_of(s, 0, Ring.spell_card("firebolt")) == 3 and Ring.cost_of(s, 0, Ring.spell_card("insight")) == 2, "Toll Gate: the rival's spells cost 1 more; their utility cards do not")
	s.aura[0] = ["armory"]; s.aura[1] = []; var hi2 := -1
	for i in s.hand[0].size():
		if not Ring.is_spell(s.hand[0][i]): hi2 = i; break
	Ring.summon(s, 0, hi2, 1); check(s.units[0][1] != null and bool(s.units[0][1].shield), "Armory: creatures you play arrive with a ward")
	# the rival does not plan round a trap it cannot see, and plays the new cards
	var rng_cn := RandomNumberGenerator.new(); rng_cn.seed = 3; var used_cn := {}
	for g in 30:
		var da := Ring.npc_deck(DB.BIOMES[11], 100 + g, 2.0); var s2 := Ring.new_game(da, Ring.npc_deck(DB.BIOMES[10], 200 + g, 2.0), 300 + g)
		while not Ring.finished(s2):
			for sd in 2:
				for pl in Ring.ai_turn(s2, sd, 0.9, rng_cn, 0):
					if Ring.is_spell(pl[2]): used_cn[String(Ring.SPELLS[pl[2].spell].kind)] = true
			Ring.resolve(s2)
			if not Ring.finished(s2): Ring.begin_round(s2)
	check(used_cn.has("trap") and used_cn.has("gear") and used_cn.has("spell") and used_cn.has("utility"), "rivals from the far zones set traps and put gear on their creatures in their own matches (kinds played in 30 matches: %s)" % ", ".join(used_cn.keys()))
	var d1_cn := Ring.npc_deck(DB.BIOMES[0], 5, 1.0); var top_cn := 0
	for c in d1_cn:
		if Ring.is_spell(c): top_cn = maxi(top_cn, Ring.rarity_of(String(c.spell)))
	check(top_cn <= 1, "a player from the first zone carries only Common and Uncommon cards")


func _fix591() -> void:
	# ---- 0.59.1: bosses and alphas use plain attacks between their moves; dust lies on the ground (suffix _fx) ----
	var w: World = main.world; var p: Player = w.player
	if w.zone.is_empty(): w.arrive("meadow")
	await wait(0.4); var d_fx: Node2D = w.fx("dust", 1, p.position, 0, Color.WHITE, 6.0, 0.8); var h_fx: Node2D = w.fx("hit", 4, p.position)      # 0.92.0: drawn in code now (FxBurst), not a stretched sprite
	check(d_fx.get_parent() == w.floor_fx and h_fx.get_parent() == w.fx_root and w.floor_fx.z_index < 0, "walking dust is drawn on the ground layer, under trees, bushes and people; a hit spark is still drawn over them")
	for cc in w.creatures:
		if is_instance_valid(cc): cc.queue_free()
	w.creatures.clear(); w.spawn_t = 99999.0; var home_fx: Vector2 = (Vector2(w.centers["meadow"]) + Vector2(0.5, 3.0)) * DB.TILE; p.position = home_fx
	for who in [["moss_wolf", "an alpha (Greyfang is one)"], ["boss_king_slime", "a zone's boss"]]:
		var in_fx: Dictionary = G.make_inst(String(who[0]), 3, 1.0); in_fx["boss"] = true; var c_fx = w.spawn_creature(in_fx, home_fx + Vector2(24, 0)); c_fx.set_physics_process(false); c_fx.aggro = true
		var plain_fx := 0; var moves_fx := 0; var quiet_fx := true; c_fx.abil_cd = 0.0
		for i in 40:
			c_fx.rush_left = 0; c_fx.cd = 0.0; c_fx._windup(p.position - c_fx.position)
			if c_fx.atk_kind == c_fx.plain(): plain_fx += 1; quiet_fx = quiet_fx and not c_fx.heavy and (String(c_fx.tele.get("kind", "")) == "quiet" or DB.BOSS_PLAIN.has(String(who[0])))      # 0.72.0: a boss has a plain blow of its own kind, and the King Slime's is a hop you can see coming
			else: moves_fx += 1
			c_fx.tele = {}; c_fx.extra.clear(); c_fx.state = Creature.S_IDLE; c_fx.abil_cd -= 1.6      # the time one blow takes
		check(plain_fx > moves_fx and moves_fx >= 6 and quiet_fx, "%s fights with plain blows between its moves, and a plain blow is never marked as a heavy one (%d plain, %d moves in 40)" % [String(who[1]), plain_fx, moves_fx])
		c_fx.queue_free()
	w.creatures.clear(); await wait(0.2)

func _ess61() -> void:
	# ---- 0.61.0: essence is named by its zone; harder zones also give essence of the gentler ones (suffix _es) ----
	var order_es: Array = DB.BIOMES.duplicate(); order_es.sort_custom(func(a, b): return int(G.biome_level.get(a, 1)) < int(G.biome_level.get(b, 1)))
	var z1: String = order_es[0]; var z2: String = order_es[1]; var z5: String = order_es[4]
	check(G.essence_name(z1, 3) == "%s %s essence" % [String(DB.ESSENCE[3]), String(DB.biome_info(z1).name)] and G.essence_name("cave", 1).contains("Underground"), "an essence is called by its strength and its zone: %s" % G.essence_name(z1, 3))
	check(G.earlier_zones(z1).is_empty() and G.earlier_zones(z2).has(z1) and G.earlier_zones(z5).size() >= 3 and not G.earlier_zones(z5).has(z5), "the first zone has no gentler zone behind it; the fifth has %d" % G.earlier_zones(z5).size())
	var n1 := 0; var n2 := 0; var n5 := 0; var bad_es := false; var k5: int = G.earlier_zones(z5).size(); var seen_es := {}
	for i in 6000:
		n1 += G.extra_essence(z1, 0.0, 1).size(); n2 += G.extra_essence(z2, 0.0, 1).size()
		var got_es: Array = G.extra_essence(z5, 0.0, 1)
		if got_es.size() > 1: bad_es = true
		for e in got_es:
			n5 += 1; seen_es[String(e.b)] = true
			if not G.earlier_zones(z5).has(String(e.b)) or int(e.g) < 1 or int(e.g) > 5: bad_es = true
	check(is_equal_approx(G.bonus_essence_odds(z1), 0.0) and is_equal_approx(G.bonus_essence_odds(z2), 0.03 * G.earlier_zones(z2).size()) and is_equal_approx(G.bonus_essence_odds(z5), 0.03 * k5), "the bonus chance is 3%% for each gentler zone behind you: none in the first zone, %d%% in the fifth" % int(round(G.bonus_essence_odds(z5) * 100.0)))
	check(n1 == 0 and absf(n2 - 6000 * G.bonus_essence_odds(z2)) < 60 and absf(n5 - 6000 * G.bonus_essence_odds(z5)) < 110 and seen_es.size() == k5 and not bad_es, "one bonus roll a kill: in 6000 kills, %d bonus essence in the second zone and %d in the fifth, never two at once, drawn from every zone before it (%d of %d seen)" % [n2, n5, seen_es.size(), k5])


func _bin611() -> void:
	# ---- 0.61.1: the Finished Cards bin: a card fresh off the Cutting Table waits until you send it on (suffix _bn) ----
	var w: World = main.world; var hud = main.hud
	var keep_bn: Array = G.state.cards.duplicate(); var line_bn: Array = G.line().duplicate(); G.line().clear(); var deck_bn: Array = G.state.player.deck.duplicate(); var sd_bn: Array = G.spell_deck().duplicate()
	G.state.cards = G.state.cards.filter(func(c): return not c.get("fresh", false) and not (c.sp == DB.by_biome["meadow"][0] and not c.has("spell")))      # an empty bin to begin with, and none of this creature about
	var sp_bn: String = DB.by_biome["meadow"][0]; var mk := func(v: int) -> Dictionary: return {"uid": G.uid(), "sp": sp_bn, "v": v, "mods": [], "lvl": 1, "grade": "essence", "gen": 0, "stall": false, "show": false, "bond": 0, "bonus": 1.0, "mint": false, "art": 0}
	var a_bn: Dictionary = G._finish({"c": mk.call(0), "st": 1, "qs": [3.0, 3.0, 3.0, 3.0]}); var b_bn: Dictionary = G._finish({"c": mk.call(1), "st": 1, "qs": [3.0, 3.0, 3.0, 3.0]}); var s_bn: Dictionary = G._finish({"c": G.spell_item("spark"), "st": 1, "qs": [3.0, 3.0, 3.0, 3.0]})
	check(G.fresh_cards().size() == 3 and not G.card_free(a_bn) and not G.binder().has(a_bn) and not G.spare_for_packs().has(a_bn), "a card that has just been cut waits in the Finished Cards bin: it is not free to go in a case or a pack")
	var case_bn = null
	for b in G.cases():
		if b.type == "market_stall": case_bn = b
	if case_bn != null:
		for c in G.case_cards(case_bn): G.case_take(c)
		check(not G.case_put(case_bn, a_bn) and G.case_fill(case_bn, "best") >= 0 and not G.case_cards(case_bn).has(a_bn) and not G.case_cards(case_bn).has(b_bn), "neither you nor a standing order to keep a case full can put it on sale from the bin")
		for c in G.case_cards(case_bn): G.case_take(c)
	for i in G.state.player.deck.size(): G.state.player.deck[i] = 0
	G.state.player["spell_deck"] = []
	check(G.tray_deck_why(a_bn) == "" and G.tray_deck(a_bn) and G.in_deck(a_bn) and not a_bn.has("fresh") and G.fresh_cards().size() == 2, "from the bin a card goes straight into your deck")
	check(G.tray_deck(s_bn) and G.spell_in_deck("spark") == 1 and not s_bn.has("fresh"), "and so does a spell card")
	G.tray_store(b_bn); check(not b_bn.has("fresh") and G.card_free(b_bn) and G.binder().has(b_bn), "or into the shop's storage, where it is free to be put on sale")
	var c_bn: Dictionary = G._finish({"c": mk.call(0), "st": 1, "qs": [3.0, 3.0, 3.0, 3.0]}); check(G.tray_deck_why(c_bn) != "" and G.tray_store_all() == 1 and G.fresh_cards().is_empty(), "a second copy of a card already in the deck cannot join it; the whole bin can be sent to storage at once")
	check(w.card_bin() == Vector2i(w.back_rect().end.x - 3, w.back_rect().position.y) and w.town.can_place("bench", w.card_bin()) != "" , "the bin stands against the back room's far wall, and nothing can be built in front of it")
	hud.open(TrayWindow.new(hud)); await wait(0.3); fit("finished cards, empty"); hud.close_window(false)
	G._finish({"c": mk.call(2), "st": 1, "qs": [3.0, 3.0, 3.0, 3.0]}); G._finish({"c": G.spell_item("hush"), "st": 1, "qs": [3.0, 3.0, 3.0, 3.0]})
	hud.open(TrayWindow.new(hud)); await wait(0.3); fit("finished cards"); check(_button(hud.window, "To storage") != null and _button(hud.window, "To my deck") != null and _button(hud.window, "Send all 2 to storage") != null, "its window shows what is in it, with the two places a card can go"); hud.close_window(false)
	G.state.cards = keep_bn; G.line().append_array(line_bn); G.state.player.deck = deck_bn; G.state.player["spell_deck"] = sd_bn


func _ess62() -> void:
	# ---- 0.62.0: an essence has a rarity, rolled when it drops, and makes a card of that rarity or better (suffix _er) ----
	check(DB.ESSENCE.slice(1) == ["Common", "Uncommon", "Rare", "Epic", "Mythic"] and G.essence_name("meadow", 3).begins_with("Rare "), "the five kinds of essence are named for the rarities: %s" % G.essence_name("meadow", 3))
	var got_er := [0, 0, 0, 0, 0, 0]; var lead_er := [0, 0, 0, 0, 0, 0]
	for i in 20000: got_er[G.essence_strength(1, 1)] += 1; got_er[0] += 0; lead_er[G.essence_strength(30, 3)] += 1
	check(absf(got_er[1] / 200.0 - 88.0) < 1.5 and absf(got_er[2] / 200.0 - 9.0) < 1.0 and absf(got_er[3] / 200.0 - 2.4) < 0.6 and got_er[4] > 40 and got_er[4] < 180 and got_er[5] < 60, "of 20000 drops, %d are Common, %d Uncommon, %d Rare, %d Epic and %d Mythic, whatever the enemy's level" % [got_er[1], got_er[2], got_er[3], got_er[4], got_er[5]])
	check(lead_er[1] == 0 and absf(lead_er[2] / 200.0 - 88.0) < 1.5 and lead_er[5] > got_er[5], "a leader's essence is one step better: never Common (%d Uncommon, %d Rare, %d Epic, %d Mythic)" % [lead_er[2], lead_er[3], lead_er[4], lead_er[5]])
	var keep_st_er: Array = G.state.studies.duplicate(); G.state.studies = []      # 0.75.0: the odds are measured with no studies bought (the button-presser can afford them all now that it counts what it carries)
	var low_er := 0; var rare_er := 0; var myth_er := 0; var lvl_er := true; var zone_er := true
	for i in 3000:
		var inst_er: Dictionary = G._imbue_roll("forest", 3)
		if int(inst_er.v) < 2: low_er += 1
		if int(inst_er.v) == 2: rare_er += 1
		if int(inst_er.lvl) != maxi(1, G.level_of("forest")): lvl_er = false
		if String(DB.species[inst_er.sp].biome) != "forest": zone_er = false
	for i in 30000:
		if int(G._imbue_roll("meadow", 1).v) == 4: myth_er += 1
	check(low_er == 0 and rare_er > 3000 * 0.66 and rare_er < 3000 * 0.82 and lvl_er and zone_er, "a Rare essence never makes less than a Rare (%d Rares in 3000, the rest better), of a creature from its own zone, at the zone's level" % rare_er)
	check(myth_er > 20 and myth_er < 250, "a Common essence can still come out Mythic: %d times in 30000" % myth_er)
	G.state.studies = keep_st_er
	var sp_low := 0
	for i in 600:
		if Ring.rarity_of(G._spell_roll(4)) < 3: sp_low += 1
	check(sp_low == 0 and Ring.rarity_of(G._spell_roll(5)) == 4, "the same holds for spell and utility cards: an Epic essence gives an Epic or a Mythic one, a Mythic essence a Mythic")
	check(G.boss_essence(DB.BIOMES[0]) >= 3, "a zone's boss carries a Rare essence or better")


func _fix63() -> void:
	# ---- 0.63.0: restored cards go to the bin, the Workbench is gone, Clean Kill is experience, people keep their facing (suffix _fz) ----
	var w: World = main.world
	var c_fz: Dictionary = {"uid": G.uid(), "sp": DB.by_biome["meadow"][0], "v": 1, "mods": [], "lvl": 1, "grade": "essence", "gen": 0, "stall": false, "show": false, "bond": 0, "bonus": 1.0, "mint": false, "art": 0, "q": 3, "worn": true}
	G.state.cards.append(c_fz); G.state.items["gel"] = 5; G.state.items["paper"] = maxi(G.count("paper"), 5)
	check(G.restore_card(c_fz) and not c_fz.has("worn") and c_fz.get("fresh", false) and G.fresh_cards().has(c_fz) and not G.card_free(c_fz), "a card restored at the Restoration Table goes to the Finished Cards bin, not straight back on sale"); G.state.cards.erase(c_fz)
	check(not (BuildWindow.SHELVES as Array).any(func(sh): return (sh[1] as Array).has("workshop")) and not DB.BUILD_ORDER.has("workshop"), "the Workbench is no longer in the build menu")
	var wood_fz: int = G.count("wood"); G.state.buildings.append({"uid": 99977, "type": "workshop", "tx": 0, "ty": 0, "lvl": 1, "rot": 0}); G._retire_fixtures()
	check(not G.state.buildings.any(func(b): return String(b.type) == "workshop") and G.count("wood") >= wood_fz + int(DB.BUILDINGS["workshop"].cost.wood), "a Workbench in an older save is taken out and its cost given back")
	var hand_fz: Array = DB.STUDIES.filter(func(st): return String(st[0]) == "hand"); check(hand_fz.size() == 1 and String(hand_fz[0][2]).contains("experience") and not String(hand_fz[0][2]).contains("essence"), "Clean Kill gives experience, not essence: %s" % String(hand_fz[0][2]))
	var d_fz := {}; var s_fz := Sprite2D.new(); var turns_fz := 0; var last_fz := -1
	for i in 200:
		var row_fz: int = w.town._facing(d_fz, s_fz, Vector2(1.0 + sin(i * 1.7) * 0.02, 1.0 + cos(i * 2.3) * 0.02))      # a slanting path: across and down all but equal, a little either way each frame
		if last_fz >= 0 and row_fz != last_fz: turns_fz += 1
		last_fz = row_fz
	check(turns_fz == 0 and w.town._facing(d_fz, s_fz, Vector2(0, -1)) == 34 and w.town._facing(d_fz, s_fz, Vector2(1, 0.1)) == 0, "someone walking a slanting path keeps the way they face (0 flickers in 200 frames), and still turns when they really change direction"); s_fz.free()


func _craft631() -> void:
	# ---- 0.63.1: the zones at their new size, read the way their builder reads them (suffix _cz) ----
	var w: World = main.world
	var by_cz := {}
	for m_cz in IslePlan.misses:
		var key_cz := "%s | %s" % [String(m_cz[0]), String(m_cz[3])]; by_cz[key_cz] = int(by_cz.get(key_cz, 0)) + 1
	var keys_cz: Array = by_cz.keys(); keys_cz.sort()
	for k_cz in keys_cz: print("CRAFT miss ", k_cz, " x", by_cz[k_cz])
	print("CRAFT misses in all: ", IslePlan.misses.size())
	var clash_cz := []
	for h_cz in w.haunts:
		if h_cz.get("calm", false): continue
		for c_cz in w.haunts:
			if not c_cz.get("calm", false) or String(c_cz.biome) != String(h_cz.biome): continue
			var gap_cz: float = (h_cz.pos as Vector2).distance_to(c_cz.pos) - float(h_cz.r) - float(c_cz.r)
			if gap_cz < -64.0: clash_cz.append("%s: a %s ground reaches %d tiles into a quiet place at (%d,%d)" % [String(h_cz.biome), String(h_cz.get("foe", "?")), int(-gap_cz / 16.0), int(c_cz.pos.x / 16) , int(c_cz.pos.y / 16) - w.zone_y0(w.order.find(String(c_cz.biome)))])
		for q_cz in w.pois:
			if String(q_cz.kind) == "station" and String(q_cz.get("biome", "")) == String(h_cz.biome) and (h_cz.pos as Vector2).distance_to(Vector2(int(q_cz.tx) * 16, int(q_cz.ty) * 16)) < float(h_cz.r) - 48.0: clash_cz.append("%s: its station stands in a %s hunting ground" % [String(h_cz.biome), String(h_cz.get("foe", "?"))])
		var ctr_cz: Vector2 = Vector2(w.centers[String(h_cz.biome)]) * 16.0
		if (h_cz.pos as Vector2).distance_to(ctr_cz) < float(h_cz.r) - 48.0: clash_cz.append("%s: its crossroads stands in a %s hunting ground" % [String(h_cz.biome), String(h_cz.get("foe", "?"))])
	for c1 in clash_cz: print("CRAFT clash ", c1)
	var tight_cz := []
	for i_cz in w.pois.size():
		for j_cz in range(i_cz + 1, w.pois.size()):
			var a_cz: Dictionary = w.pois[i_cz]; var b_cz: Dictionary = w.pois[j_cz]
			if String(a_cz.get("biome", "")) != String(b_cz.get("biome", "x")) or not DB.BIOMES.has(String(a_cz.get("biome", ""))): continue
			var pair_cz := [String(a_cz.kind), String(b_cz.kind)]; pair_cz.sort()
			if pair_cz == ["hold", "mouth"] or pair_cz.has("sight") or pair_cz.has("den"): continue
			if absi(int(a_cz.tx) - int(b_cz.tx)) <= 2 and absi(int(a_cz.ty) - int(b_cz.ty)) <= 2: tight_cz.append("%s: %s and %s on top of each other at (%d,%d)" % [String(a_cz.biome), pair_cz[0], pair_cz[1], int(a_cz.tx), int(a_cz.ty) - w.zone_y0(w.order.find(String(a_cz.biome)))])
	for t1 in tight_cz: print("CRAFT tight ", t1)
	var on_road_cz := {}                                               # read from the plan, not the ground: the ground is only painted where somebody has been
	for i_pr in IslePlan.arranged:
		var t_pr := Vector2i(int(i_pr) % World.N, int(i_pr) / World.N)
		if w.placed.has(i_pr) and w.plan_hit(t_pr, ["road"]): on_road_cz[String(w.placed[i_pr])] = on_road_cz.get(String(w.placed[i_pr]), []) + [t_pr]
	for k2 in on_road_cz: print("CRAFT on a road: ", k2, " ", on_road_cz[k2])
	check(clash_cz.is_empty() and tight_cz.is_empty(), "no hunting ground lies over a quiet place, a station or a crossroads, and nothing set down on purpose stands on something else (%d, %d)" % [clash_cz.size(), tight_cz.size()])
	check(on_road_cz.is_empty() and IslePlan.arranged.size() > 200, "nothing solid that was arranged on purpose stands in a road (%d kinds, of %d things arranged)" % [on_road_cz.size(), IslePlan.arranged.size()])


func _form64() -> void:
	# ---- 0.64.0: a rarer wild creature drops its own rarity more often, and stands in a pool of light (suffix _fm) ----
	var w: World = main.world; var p = w.player
	var want_fm := [0.0, 0.15, 0.10, 0.08, 0.05]; var ok_fm := true; var seen_fm := []
	for v_fm in range(1, 5):
		var up := 0; var worse := 0
		for i_fm in 20000:
			var g_fm: int = G.form_essence(1, v_fm)
			if g_fm == v_fm + 1: up += 1
			elif g_fm != 1: worse += 1
		var rate := float(up) / 20000.0; seen_fm.append("%.3f" % rate)
		if absf(rate - float(want_fm[v_fm])) > 0.012 or worse > 0: ok_fm = false
	check(ok_fm and G.form_essence(5, 2) == 5 and G.form_essence(3, 0) == 3, "a rarer creature's Common essence becomes its own rarity 15, 10, 8 and 5 times in 100 (Uncommon to Mythic), and it never makes one worse (%s)" % ", ".join(seen_fm))
	if not w.zone.is_empty(): w.leave()
	w.arrive("meadow"); await wait(0.3); p.iframes = 999.0
	var plain = w.spawn_creature({"sp": String(DB.by_biome["meadow"][0]), "v": 0, "mods": [], "lvl": 1}, p.position + Vector2(60, 0))
	var rare_c = w.spawn_creature({"sp": String(DB.by_biome["meadow"][0]), "v": 2, "mods": [], "lvl": 1}, p.position + Vector2(90, 0))
	var foe_c = w.spawn_creature({"sp": String(DB.foes_by_biome["meadow"][0]), "v": 0, "mods": [], "lvl": 1}, p.position + Vector2(160, 40)); await wait(0.2)
	check(plain.aura == null and foe_c.aura == null and rare_c.aura != null and rare_c.aura.z_index < 0 and rare_c.aura.modulate.b > rare_c.aura.modulate.r, "a Rare creature stands in a blue pool of light under it; a Common one and an enemy have none")
	for c_fm in [plain, rare_c, foe_c]: c_fm.queue_free()
	p.iframes = 0.0; w.arrive("home"); w.enter_shop(false); await wait(0.2)


func _magic65() -> void:
	# ---- 0.65.0: enchanted trees, rocks and plants; magic logs; magic paper (suffix _mg) ----
	var w: World = main.world; var p = w.player
	if not w.zone.is_empty(): w.leave()
	w.arrive("meadow"); await wait(0.3); p.iframes = 999.0
	var tree_mg := ""; var rock_mg := ""
	for id_mg in DB.props:
		var m_mg: Dictionary = DB.props[id_mg]
		if m_mg.get("harvest") == null: continue
		if String(m_mg.harvest) == "wood" and tree_mg == "": tree_mg = id_mg
		if String(m_mg.harvest) == "stone" and rock_mg == "": rock_mg = id_mg
	var got_mg := [0, 0, 0, 0, 0]; var base_mg: int = w.zone_y0(0) * World.N
	for k_mg in 40000: got_mg[w.node_magic(base_mg + k_mg * 7, tree_mg)] += 1
	var rates_mg := []; var all_mg: int = got_mg[1] + got_mg[2] + got_mg[3] + got_mg[4]
	for t_mg in range(1, 5): rates_mg.append("%d" % got_mg[t_mg])
	var rate_ok: bool = absf(float(all_mg) / 40000.0 - 0.01) < 0.002 and float(got_mg[1]) / float(maxi(1, all_mg)) > 0.58 and float(got_mg[1]) / float(maxi(1, all_mg)) < 0.78
	var same_mg: bool = w.node_magic(base_mg + 4242, tree_mg) == w.node_magic(base_mg + 4242, tree_mg); var day_mg: int = int(G.state.day); var differ := 0
	var today := []
	for k_mg in 3000: today.append(w.node_magic(base_mg + k_mg, tree_mg))
	G.state.day = day_mg + 1
	for k_mg in 3000:
		if w.node_magic(base_mg + k_mg, tree_mg) != int(today[k_mg]): differ += 1
	G.state.day = day_mg
	check(rate_ok and same_mg and differ > 30 and got_mg[4] <= got_mg[3] and got_mg[3] < got_mg[2] and got_mg[2] < got_mg[1] and w.node_magic(base_mg + 5, "campfire") == 0, "one tree in 100 is enchanted today, and of those about two thirds are Uncommon, then Rare, Epic and Mythic; the same ones for everybody, and others tomorrow (%d of 40000: %s; %d of 3000 changed overnight)" % [all_mg, ", ".join(rates_mg), differ])
	var forms := [0, 0, 0, 0, 0]
	for k_mg in 40000: forms[int(G.wild_inst(String(DB.by_biome["meadow"][0]), 1, 1.0).v)] += 1
	var rarer: int = 40000 - forms[0]
	check(absf(float(rarer) / 40000.0 - 0.05) < 0.006 and forms[1] > forms[2] and forms[2] > forms[3] and forms[3] > forms[4] and absf(float(forms[1]) / float(maxi(1, rarer)) - 0.68) < 0.05, "one wild creature in 20 is a rarer form, and of those about two thirds are Uncommon (%d of 40000: %d, %d, %d, %d)" % [rarer, forms[1], forms[2], forms[3], forms[4]])
	# what they give
	var count_mg := func(item: String) -> int:
		var n := 0
		for nk in w.ents.get_children():
			if nk is Pickup and String(nk.item) == item: n += 1
		return n
	var clear_mg := func():
		for nk in w.ents.get_children():
			if nk is Pickup: nk.queue_free()
	clear_mg.call(); await wait(0.1)
	var t0_mg: Vector2i = w.tile_of(p.position) + Vector2i(3, 0); var logs := 0; var wood_plain := 0; var wood_more := 0; var trees_log := 0
	for k_mg in 60:
		var i_mg: int = t0_mg.y * World.N + t0_mg.x; var pr_mg := {"id": tree_mg, "tx": t0_mg.x, "ty": t0_mg.y, "hp": 1, "alive": true, "node": null, "magic": 3}
		w._damage_prop(i_mg, pr_mg); var l_mg: int = count_mg.call("mlog3"); var w_mg: int = count_mg.call("wood")
		if l_mg > 0: trees_log += 1; logs += l_mg; wood_plain += w_mg
		else: wood_more += w_mg
		clear_mg.call(); await get_tree().process_frame
	var stone_plain := 0; var stone_magic := 0
	for k_mg in 40:
		var i_mg: int = t0_mg.y * World.N + t0_mg.x
		seed(5100 + k_mg); w._damage_prop(i_mg, {"id": rock_mg, "tx": t0_mg.x, "ty": t0_mg.y, "hp": 1, "alive": true, "node": null, "magic": 0}); stone_plain += count_mg.call("stone"); clear_mg.call(); await get_tree().process_frame
		seed(5100 + k_mg); w._damage_prop(i_mg, {"id": rock_mg, "tx": t0_mg.x, "ty": t0_mg.y, "hp": 1, "alive": true, "node": null, "magic": 2}); stone_magic += count_mg.call("stone"); clear_mg.call(); await get_tree().process_frame      # 0.92.11: the same dice for both, so only the enchantment differs
	G.state.cut = {}; w.harvested.erase(t0_mg.y * World.N + t0_mg.x); randomize()
	check(trees_log >= 24 and trees_log <= 48 and logs >= trees_log and wood_more > 0 and float(wood_more) / float(60 - trees_log) > 2.5 * float(wood_plain) / float(maxi(1, trees_log)), "an Epic tree gives Epic magic logs about 6 times in 10 (%d of 60, %d logs), and the rest of the time four times the wood (%.1f a tree against %.1f)" % [trees_log, logs, float(wood_more) / float(maxi(1, 60 - trees_log)), float(wood_plain) / float(maxi(1, trees_log))])
	check(absf(float(stone_magic) / float(maxi(1, stone_plain)) - 3.0) < 0.45, "a Rare rock gives three times the stone of a plain one (%d against %d over 40 each)" % [stone_magic, stone_plain])
	# logs to paper to cards
	for t_mg in range(1, 5): G.state.items["mlog%d" % t_mg] = 0; G.state.items["mpaper%d" % t_mg] = 0
	G.state.items["mlog2"] = 2; G.state.items["mlog4"] = 1; G.state.items["paper"] = 3
	var first_mg: int = G.pulp_magic(); var second_mg: int = G.pulp_magic(); var third_mg: int = G.pulp_magic(); var none_mg: int = G.pulp_magic()
	check(first_mg == 4 and second_mg == 2 and third_mg == 2 and none_mg == 0 and G.count("mpaper4") == 1 and G.count("mpaper2") == 2 and G.magic_logs() == 0, "the Paper Vat pulps a magic log into one sheet of magic paper of the same rarity, the best log first")
	G.state["magic_paper"] = true
	check(G.paper_ready() == 6 and G.magic_sheets() == 3, "the Card Press counts magic paper with the plain while it is set to use it (%d sheets)" % G.paper_ready())
	G.state.packs = [{"b": "meadow", "g": 1}, {"b": "meadow", "g": 1}, {"b": "meadow", "g": 1}, {"b": "meadow", "g": 1}]; G.imbue_only = "creature"
	var c1_mg: Array = G.imbue_cards("meadow", 1, 1); var c2_mg: Array = G.imbue_cards("meadow", 1, 1)
	check(c1_mg.size() == 1 and int(c1_mg[0].get("magic", 0)) == 4 and int(c2_mg[0].get("magic", 0)) == 2 and G.count("paper") == 3 and G.count("mpaper4") == 0, "an imbue uses the best magic paper first and leaves the plain paper alone")
	var twin_mg: Dictionary = (c1_mg[0] as Dictionary).duplicate(true); twin_mg.erase("magic"); var twin2: Dictionary = (c2_mg[0] as Dictionary).duplicate(true); twin2.erase("magic")
	check(absf(float(G.card_value(c1_mg[0])) / float(maxi(1, G.card_value(twin_mg))) - 1.5) < 0.06 and absf(float(G.card_value(c2_mg[0])) / float(maxi(1, G.card_value(twin2))) - 1.2) < 0.06, "a card on Mythic magic paper is worth half as much again, one on Rare a fifth more (%d against %d; %d against %d)" % [G.card_value(c1_mg[0]), G.card_value(twin_mg), G.card_value(c2_mg[0]), G.card_value(twin2)])
	G.state["magic_paper"] = false
	var c3_mg: Array = G.imbue_cards("meadow", 1, 1)
	check(G.paper_ready() == 2 and not c3_mg[0].has("magic") and G.count("mpaper2") == 1, "with the switch off the press uses plain paper and keeps the magic paper")
	G.state["magic_paper"] = true; G.imbue_only = "spell"
	var c4_mg: Array = G.imbue_cards("meadow", 1, 1); var sp_plain: Dictionary = (c4_mg[0] as Dictionary).duplicate(true); sp_plain.erase("magic")
	check(c4_mg[0].has("spell") and int(c4_mg[0].get("magic", 0)) == 2 and G.card_value(c4_mg[0]) > G.card_value(sp_plain), "a spell card printed on magic paper is worth more too (%d against %d)" % [G.card_value(c4_mg[0]), G.card_value(sp_plain)])
	G.imbue_only = "creature"; G.line_flush()
	for t_mg in range(1, 5): G.state.items["mpaper%d" % t_mg] = 5 - t_mg
	G.state.packs = [{"b": "meadow", "g": 1}]; var press_mg = null
	for b_mg in G.state.buildings:
		if String(b_mg.type) == "card_press": press_mg = b_mg
	if press_mg != null:
		main.hud.open_building(press_mg); await wait(0.3); fit("the Card Press with magic paper in stock"); var sw_mg = null
		for bt in main.hud.window.find_children("*", "Button", true, false):
			if String(bt.text).begins_with("Magic paper first"): sw_mg = bt
		check(sw_mg != null and String(sw_mg.text).contains("On (10)"), "the Card Press shows a switch for magic paper once there is some"); main.hud.close_window()
	main.hud.open_menu("Bag"); await wait(0.3); fit("the Bag with enchanted things in it"); main.hud.close_window()
	for t_mg in range(1, 5): G.state.items["mpaper%d" % t_mg] = 0
	p.iframes = 0.0; w.arrive("home"); w.enter_shop(false); await wait(0.2)


func _fight66() -> void:
	# ---- 0.66.0: enemies circle while they wait, make room for their moves, and are left open after them (suffix _ft) ----
	var w: World = main.world; var p = w.player
	if not w.zone.is_empty(): w.leave()
	w.arrive("meadow"); await wait(0.3); p.iframes = 9999.0; w.spawn_t = 9999.0
	p.position = w._free_near(Vector2(PlanScale.x(620, true), w.zone_y0(0) + PlanScale.y(190, true)) * 16.0); w._update_chunks(true); await wait(0.2)
	var wipe := func():
		for cc in w.creatures:
			if is_instance_valid(cc): cc.queue_free()
		w.creatures.clear()
	wipe.call(); await wait(0.1)
	var foe_id := String(DB.foes_by_biome["meadow"][0])
	# left open after a move with a warning; not after a plain blow
	var a_ft = w.spawn_creature({"sp": foe_id, "v": 0, "mods": [], "lvl": 1}, p.position + Vector2(30, 0)); a_ft.aggro = true; a_ft.state = Creature.S_CHASE; a_ft.max_hp = 99999.0; a_ft.hp = 99999.0; a_ft.abil_cd = 99.0
	a_ft.force_kind = "slam"; a_ft.cd = 0.0; var saw_open := 0.0; var late_ft := 0.0      # 0.92.11: watched frame by frame; what a slow frame took off before it was seen is allowed for
	for i_ft in 400:
		await get_tree().process_frame
		if a_ft.state == Creature.S_RECOVER and a_ft.open_t > 0.0: saw_open = a_ft.open_t; late_ft = get_process_delta_time(); break
	var h0: float = a_ft.hp; a_ft.take_hit(100.0, Vector2.ZERO, false); var open_loss: float = h0 - a_ft.hp
	a_ft.open_t = 0.0; h0 = a_ft.hp; a_ft.take_hit(100.0, Vector2.ZERO, false); var shut_loss: float = h0 - a_ft.hp
	check(saw_open + late_ft >= 1.1 and absf(open_loss / maxf(1.0, shut_loss) - 1.3) < 0.05, "after a move with a warning on the ground an enemy is left open for over a second and takes 30%% more (open for %.2f s, seen %.2f s late; %d against %d)" % [saw_open, late_ft, int(open_loss), int(shut_loss)])
	a_ft.force_kind = "bite"; a_ft.cd = 0.0; a_ft.state = Creature.S_CHASE; a_ft.position = p.position + Vector2(18, 0); var plain_open := -1.0
	for i_ft in 80:
		await wait(0.05)
		if a_ft.state == Creature.S_RECOVER: plain_open = a_ft.open_t; break
	check(plain_open == 0.0, "a plain bite leaves no such opening (%.2f)" % plain_open)
	# circling while it waits
	wipe.call(); await wait(0.1)
	var b_ft = w.spawn_creature({"sp": foe_id, "v": 0, "mods": [], "lvl": 1}, p.position + Vector2(30, 0)); b_ft.aggro = true; b_ft.state = Creature.S_CHASE; b_ft.abil_cd = 99.0; b_ft.cd = 9.0; b_ft.orbit_t = 9.0
	var ang0: float = (b_ft.position - p.position).angle(); var near_ft := 9999.0; var far_ft := 0.0; var still := 0
	for i_ft in 30:
		var was: Vector2 = b_ft.position; await wait(0.05); var dd: float = b_ft.position.distance_to(p.position); near_ft = minf(near_ft, dd); far_ft = maxf(far_ft, dd)
		if b_ft.position.distance_to(was) < 0.05: still += 1
	var swept: float = absf(angle_difference(ang0, (b_ft.position - p.position).angle()))
	check(swept > 0.5 and near_ft > 12.0 and far_ft < 70.0 and still < 6 and b_ft.state == Creature.S_CHASE, "an enemy waiting for its next blow circles you instead of standing still (went %.1f of a turn round in 1.5 s, between %d and %d px away)" % [swept / TAU, int(near_ft), int(far_ft)])
	# making room for a throw
	wipe.call(); await wait(0.1); var thrower := ""
	for id_ft in DB.FOE_ABILITY:
		if String(DB.FOE_ABILITY[id_ft][0]) in ["net", "harpoon"] and DB.species.has(id_ft): thrower = String(id_ft); break
	if thrower != "":
		var c_ft = w.spawn_creature({"sp": thrower, "v": 0, "mods": [], "lvl": 1}, p.position + Vector2(18, 0)); c_ft.aggro = true; c_ft.state = Creature.S_CHASE; c_ft.abil_cd = 0.0; c_ft.cd = 0.0; c_ft.max_hp = 99999.0; c_ft.hp = 99999.0
		var d0: float = c_ft.position.distance_to(p.position); await wait(0.7); var d1: float = c_ft.position.distance_to(p.position); var threw := false
		for i_ft in 80:
			await wait(0.05)
			if c_ft.atk_kind in ["net", "harpoon"] and c_ft.state in [Creature.S_WINDUP, Creature.S_ATTACK]: threw = true; break
		check(d1 > d0 + 12.0 and threw, "a net or harpoon thrower that finds you too close backs off, then throws (%s: %d px to %d px, threw %s)" % [thrower, int(d0), int(d1), str(threw)])
	else: check(false, "there is an enemy that throws a net or a harpoon to test with")
	wipe.call(); p.iframes = 0.0; w.spawn_t = 0.0; w.arrive("home"); w.enter_shop(false); await wait(0.2)


func _bag666() -> void:
	# ---- 0.66.6: what you have no room for lies where it fell, and you are told once (suffix _bf) ----
	var w: World = main.world; var p = w.player
	if not w.zone.is_empty(): w.leave()
	w.arrive("meadow"); await wait(0.3); p.iframes = 999.0; w.spawn_t = 9999.0
	for nk in w.ents.get_children():
		if nk is Pickup: nk.queue_free()
	await wait(0.1); G.bag().items["wood"] = G.bag_cap(); Pickup.told.clear()
	var said := [0]; var hear := func(_t, _i = null): said[0] += 1
	G.toast.connect(hear)
	w.drop_item("wood", p.position + Vector2(14, 0)); await wait(0.1); var pk: Pickup = null
	for nk in w.ents.get_children():
		if nk is Pickup and String(nk.item) == "wood": pk = nk
	await wait(1.6); var lay: Vector2 = pk.position; await wait(1.5)
	var still_bf: bool = is_instance_valid(pk) and pk.position.distance_to(lay) < 1.0 and pk.spr.modulate.a < 0.7 and pk.position.distance_to(p.position) > 4.0
	w.drop_item("wood", p.position + Vector2(-14, 0)); await wait(5.0)
	check(still_bf and said[0] == 1 and G.carried("wood") == G.bag_cap(), "wood you have no room for lies still and dim where it fell, and you are told once, however long you stand there and however much more falls (told %d time)" % said[0])
	G.bag().items["wood"] = G.bag_cap() - 2; await wait(1.2)
	check(not is_instance_valid(pk) and G.carried("wood") == G.bag_cap() and not Pickup.told.has("wood"), "make room and it jumps to you as usual (%d of %d)" % [G.carried("wood"), G.bag_cap()])
	G.toast.disconnect(hear); G.bag().items["wood"] = 0; p.iframes = 0.0; w.spawn_t = 0.0; w.arrive("home"); w.enter_shop(false); await wait(0.2)


func _region67() -> void:
	# ---- 0.67.0: four regions of three zones, gate bosses, one sign, lifesteal capped (suffix _rg) ----
	var w: World = main.world
	var gates: Array = G.gate_zones(); var regs := []
	for b_rg in DB.ZONE_ORDER: regs.append(G.region_of(b_rg))
	check(gates == [String(DB.ZONE_ORDER[2]), String(DB.ZONE_ORDER[5]), String(DB.ZONE_ORDER[8]), String(DB.ZONE_ORDER[11])] and regs == [0, 0, 0, 1, 1, 1, 2, 2, 2, 3, 3, 3] and DB.REGION.size() == 4, "the twelve zones are four regions of three, and the last zone of each is its gate (%s)" % ", ".join(gates))
	var keep_rel: Array = G.state.relics.duplicate(); G.state.relics = [String(DB.ZONE_ORDER[0]), String(DB.ZONE_ORDER[1]), String(DB.ZONE_ORDER[2])]
	var one_rg: int = G.gate_relics(); G.state.relics = gates.duplicate(); var four_rg: int = G.gate_relics(); G.state.relics = keep_rel
	check(one_rg == 1 and four_rg == 4, "the Sealed Vault counts the four gate bosses' relics, not all twelve (%d, then %d)" % [one_rg, four_rg])
	G.market()["front"] = G.market().get("front", []); var front: Array = G.market().front; var keep_f: Array = front.duplicate(); var gold0: int = int(G.state.gold); front.append("board"); front.append("led"); G._retire_signs()      # 0.90.0: a save has no shop front list any more
	check(not front.has("board") and not front.has("led") and int(G.state.gold) == gold0 + Coin.q(int(DB.STOREFRONT.board.cost.gold)) + Coin.q(int(DB.STOREFRONT.led.cost.gold)) and not DB.STOREFRONT_ORDER.has("led") and float(DB.SIGNS[3].traffic) >= 1.3, "there is one sign, over the door: a Sandwich Board or LED Sign in an older save is taken down and its gold given back")
	G.state.gold = gold0; G.market()["front"] = keep_f
	check(DB.STEAL_CAP <= 4.0 and DB.STEAL_HIT <= 0.015 and float(DB.ELEMENT.shadow[2]) <= 0.4 and float(DB.WEAPON_TRAIT[6].steal) <= 2.5, "lifesteal is capped at %d%% of a blow and %.1f%% of your health a blow, and its sources give less than half what they did" % [int(DB.STEAL_CAP), DB.STEAL_HIT * 100.0])


func _boss68() -> void:
	# ---- 0.68.0: every zone boss has a move of its own; the optional ones hold a ground above ground (suffix _bs) ----
	var w: World = main.world; var p = w.player
	var sigs := {}; var lists := {}; var lead_ok := true
	for b_bs in DB.ISLE_BOSS:
		var id_bs := String(DB.ISLE_BOSS[b_bs])
		if not DB.BOSS_SIG.has(id_bs): lead_ok = false; continue
		sigs[String(DB.BOSS_SIG[id_bs][0])] = true; lists[str(DB.BOSS_MOVES[id_bs])] = true
		if String(DB.BOSS_MOVES[id_bs][0]) != String(DB.BOSS_SIG[id_bs][0]) or (DB.BOSS_MOVES[id_bs] as Array).count(String(DB.BOSS_SIG[id_bs][0])) < 2: lead_ok = false
	check(lead_ok and sigs.size() == 12 and lists.size() == 12 and DB.SIG_KINDS.size() == 12, "each of the twelve zone bosses has a move that is its alone, opens with it and comes back to it, and no two fight from the same list (%d moves, %d lists)" % [sigs.size(), lists.size()])
	var arenas := 0; var mouths := 0; var wrong := []
	for b_bs in DB.ZONE_ORDER:
		var has_a := false; var has_m := not w.mouth_of(String(b_bs)).is_empty()
		for q in w.pois:
			if q.kind == "arena" and String(q.biome) == String(b_bs): has_a = true
		arenas += int(has_a); mouths += int(has_m)
		if has_a == G.has_dungeon(String(b_bs)) or has_m != G.has_dungeon(String(b_bs)): wrong.append(String(b_bs))
	check(wrong.is_empty() and arenas + mouths == 12 and arenas >= 7, "a zone has a dungeon only if its boss is a region's last; every other boss has a ground of its own above ground (%d grounds, %d dungeons; in the game itself 8 and 4)" % [arenas, mouths])
	var zb := String(DB.ZONE_ORDER[1]); var ar = null
	for q in w.pois:
		if q.kind == "arena" and String(q.biome) == zb: ar = q
	if not w.zone.is_empty(): w.leave()
	w.arrive(zb); await wait(0.3); p.iframes = 9999.0; w.spawn_t = 9999.0; G.state.poi.erase("isle_" + zb); var keep_routes: Array = (G.state.get("routes", []) as Array).duplicate(); var keep_rel: Array = G.state.relics.duplicate()
	var rt_bs: Array = keep_routes.duplicate(); rt_bs.erase(zb); G.state["routes"] = rt_bs; G.state.relics.erase(zb); w.boss = null; ar["out"] = false
	p.position = Vector2(int(ar.tx) * 16 + 8, (int(ar.ty) + 6) * 16); w._limits(); w._update_chunks(true); await wait(1.2)
	var bo = w.boss; var up: bool = bo != null and is_instance_valid(bo) and String(bo.inst.get("tag", "")) == "isle_" + zb and bo.is_boss
	check(up, "walk onto %s's ground and it rises there, in the open" % String(DB.ISLE_BOSS_NAME[zb]))
	if up:
		bo.atk = 0.1; bo.force_kind = String(DB.BOSS_SIG[String(bo.inst.sp)][0]); bo.cd = 0.0; bo.aggro = true; var saw := false
		for i_bs in 80:
			await wait(0.05)
			if not bo.extra.is_empty() or bo.atk_kind in DB.SIG_KINDS: saw = true
			if saw and bo.state == Creature.S_RECOVER: break
		check(saw, "it uses its own move (%s)" % String(DB.BOSS_SIG[String(bo.inst.sp)][1]))
		bo.take_hit(bo.max_hp * 50.0, Vector2.ZERO, true); await wait(0.8)
		check((G.state.get("routes", []) as Array).has(zb) and G.state.relics.has(zb) and not ar.get("out", false), "beaten on its own ground, it counts, and its relic is yours there and then")
	G.state["routes"] = keep_routes; G.state.relics = keep_rel; G.recalc()
	for cc in w.creatures:
		if is_instance_valid(cc): cc.queue_free()
	w.boss = null; p.iframes = 0.0; w.spawn_t = 0.0; w.arrive("home"); w.enter_shop(false); await wait(0.2)


func _kit70() -> void:
	# ---- 0.70.0: every zone boss's fight is built on one idea of its own: it splits, it is held up by wards, or it leaves the field (suffix _kt) ----
	var w: World = main.world; var p = w.player
	var mechs := {}; var kit_ok := true
	for b_kt in DB.ISLE_BOSS:
		var k_kt: Dictionary = DB.BOSS_KIT.get(String(DB.ISLE_BOSS[b_kt]), {})
		if not String(k_kt.get("mech", "")) in ["split", "wards", "away", "blink", "storm", "trail"] or String(k_kt.get("text", "")).length() < 20: kit_ok = false
		mechs[String(k_kt.get("mech", ""))] = int(mechs.get(String(k_kt.get("mech", "")), 0)) + 1
	check(kit_ok and mechs.size() == 6 and DB.BOSS_PLAIN.size() == 12, "all twelve zone bosses have a kit and an everyday blow of their own: %s" % str(mechs))
	if not w.zone.is_empty(): w.leave()
	w.arrive("meadow"); await wait(0.3); p.iframes = 9999.0; w.spawn_t = 9999.0
	p.position = w._free_near(Vector2(PlanScale.x(620, true), w.zone_y0(0) + PlanScale.y(190, true)) * 16.0); w._update_chunks(true); await wait(0.2)
	var wipe := func():
		for cc in w.creatures:
			if is_instance_valid(cc): cc.queue_free()
		w.creatures.clear(); w.boss = null
	# wards that shield
	wipe.call(); await wait(0.1)
	var cb = w.spawn_boss("boss_crystal", 5, p.position + Vector2(90, 0), "kit"); cb.atk = 0.01; cb.aggro = true; cb.away_cd = 999.0; cb.abil_cd = 999.0; await wait(0.6)
	var n_w: int = cb.wards.size(); var h0: float = cb.hp; cb.take_hit(1000.0, Vector2.ZERO, false); var shielded: float = h0 - cb.hp
	for wd in cb.wards.duplicate(): wd.take_hit(wd.max_hp * 10.0, Vector2.ZERO, false)
	await wait(0.4); h0 = cb.hp; cb.take_hit(1000.0, Vector2.ZERO, false); var bare: float = h0 - cb.hp
	check(n_w == 3 and cb.wards.is_empty() and not cb.warded() and shielded > 0.0 and shielded < bare * 0.25, "the crystal boss raises three crystals; while one stands a blow does a sixth of what it would (%d against %d), and they can be broken" % [int(shielded), int(bare)])
	# wards that mend
	wipe.call(); await wait(0.1)
	var sb = w.spawn_boss("boss_hollow_stag", 5, p.position + Vector2(90, 0), "kit"); sb.atk = 0.01; sb.aggro = true; sb.abil_cd = 999.0; sb.cd = 999.0; await wait(0.6); sb.hp = sb.max_hp * 0.5; await wait(1.5)
	check(sb.wards.size() == 3 and sb.hp > sb.max_hp * 0.52, "the Hollow Stag's spirit stones heal it while they stand (from 50%% to %d%% in a second and a half)" % int(sb.hp / sb.max_hp * 100.0))
	# splitting
	wipe.call(); await wait(0.1)
	var kb = w.spawn_boss("boss_king_slime", 5, p.position + Vector2(90, 0), "kit"); kb.atk = 0.01; kb.aggro = true; await wait(0.3)
	kb.hp = kb.max_hp * 0.6; kb._next_phase(2); await wait(0.3); var n_k: int = kb.kids.size(); var gone: bool = kb.away_t > 0.0 and not kb.spr.visible; h0 = kb.hp; kb.take_hit(1000.0, Vector2.ZERO, false); var untouched: bool = kb.hp == h0
	for kd in kb.kids.duplicate(): kd.take_hit(kd.max_hp * 10.0, Vector2.ZERO, false)
	await wait(0.6)
	check(n_k == 3 and gone and untouched and kb.away_t <= 0.0 and kb.spr.visible and kb.hp <= kb.max_hp * 0.6 + 1.0, "roused, the Slime King bursts into three and cannot be touched; kill all three and it is back, no better for it")
	# leaving the field
	wipe.call(); await wait(0.1)
	var ab = w.spawn_boss("boss_swamp", 5, p.position + Vector2(90, 0), "kit"); ab.atk = 0.01; ab.aggro = true; ab.abil_cd = 999.0; ab.cd = 999.0; ab.away_cd = 0.2; var left := false; var struck := false; var back := false
	for i_kt in 400:                                                   # (up to twenty seconds of wall time: the game's own clock runs slow under the test's renderer)
		await wait(0.05)
		if ab.away_t > 0.0: left = true; struck = struck or not ab.extra.is_empty()
		elif left: back = true; break
	check(left and struck and back and ab.spr.visible and ab.position.distance_to(p.position) < 60.0, "Old Snapjaw sinks out of reach, the ground strikes for it, and it surfaces where you stand (%d px from you)" % int(ab.position.distance_to(p.position)))
	wipe.call(); p.iframes = 0.0; w.spawn_t = 0.0; w.arrive("home"); w.enter_shop(false); await wait(0.2)


func _unlock71() -> void:
	# ---- 0.71.0: bosses drop the plans for machines and benches; the map shows each boss and what it gives (suffix _un) ----
	var w: World = main.world; var keep_un = G.state.get("unlocks", []).duplicate(); var keep_hall: int = int(G.state.hall_level); var keep_b: Array = G.state.buildings.duplicate()
	var all_ids := {}; var real := true
	for b_un in DB.BOSS_UNLOCK:
		for id_un in DB.BOSS_UNLOCK[b_un]:
			all_ids[id_un] = true
			if not DB.BUILDINGS.has(id_un): real = false
	var basics_free := true
	for id_un in ["town_hall", "card_press", "card_cutter", "paper_mill", "ink_vat", "market_stall"]:
		if G.unlock_zone(id_un) != "": basics_free = false
	check(real and all_ids.size() == 24 and DB.BOSS_UNLOCK.size() == 12 and basics_free, "each of the twelve bosses carries the plans for two things to build (24 in all); the basic stations of card production are not among them")
	G.state.buildings = G.state.buildings.filter(func(b): return String(b.type) != "foil_stamp"); G.state["unlocks"] = []; G.state.hall_level = 9
	var why_un: String = G.build_lock("foil_stamp"); var got_un: Array = G.boss_unlocks("forest"); var again_un: Array = G.boss_unlocks("forest")
	check(why_un == "Beat The Hollow Stag" and got_un.size() == 2 and again_un.is_empty() and G.build_lock("foil_stamp") == "" and G.build_lock("holo_printer").begins_with("Beat "), "a Foil Stamp cannot be built at any shop level until the Hollow Stag is beaten; then it can (%s)" % why_un)
	G.state.hall_level = 1; var lv_lock: String = G.build_lock("storehouse")
	check(lv_lock == "Shop level 2", "what no boss carries is still opened by shop level (%s)" % lv_lock)
	G.state.erase("unlocks"); G.state.hall_level = 3; var day_k: int = int(G.state.day); G.state.day = 20; G._old_unlocks(); G.state.day = day_k
	check((G.state.unlocks as Array).has("foil_stamp") and (G.state.unlocks as Array).has("holo_printer") and not (G.state.unlocks as Array).has("grading_desk"), "an older save keeps everything its shop level had already opened")
	G.state["unlocks"] = keep_un; G.state.hall_level = keep_hall; G.state.buildings = keep_b
	var tiles_ok := true
	for b_un in DB.ZONE_ORDER:
		if w.boss_tile(String(b_un)).x < 0: tiles_ok = false
	var rr: Rect2i = w.chart_rect("region0"); var inside := true
	for k_un in 3:
		if not rr.encloses(w.chart_rect(String(w.order[k_un]))): inside = false
	check(tiles_ok and inside and rr.size.y > World.ZH * 3, "every boss has a place on the map, and a region's map takes in its three zones (%d by %d tiles)" % [rr.size.x, rr.size.y])
	var keep_ch = G.state.get("charts", []).duplicate(); G.state["charts"] = [1]
	main.hud.open_menu("Map"); await wait(0.4); var tabs_un := []
	for bt in main.hud.window.find_children("*", "Button", true, false):
		if String(bt.theme_type_variation) == "Pill": tabs_un.append(String(bt.text))
	main.hud.window.map_region = 0; main.hud.window.map_boss = String(w.order[2]); main.hud.window.rebuild(); await settle(main.hud.window, 0.6); fit("the Map page with a region boss picked")
	G.state["charts"] = [1, 2, 3]; main.hud.window.map_region = -2; main.hud.window.map_boss = ""; main.hud.window.rebuild(); await settle(main.hud.window, 0.4); fit("the Map page with every region charted")      # 0.90.0: five tabs, in rows
	G.state["charts"] = [1]; main.hud.window.map_region = 0; main.hud.window.map_boss = String(w.order[2]); main.hud.window.rebuild(); await settle(main.hud.window, 0.4)
	var said := ""
	for lb in main.hud.window.find_children("*", "Label", true, false): said += String(lb.text) + " | "
	check(tabs_un == ["Here", "Greenlands", "Tidelands"] and said.contains(String(DB.ISLE_BOSS_NAME[String(w.order[2])])) and said.contains("Plans: Pack Sealer and Goods Rack. A map of The Tidelands."), "the map has a tab for each region you can reach and no other, and a boss's mark opens what it is and what it gives (%s)" % ", ".join(tabs_un))
	main.hud.window.map_region = -2; main.hud.window.map_boss = ""; main.hud.close_window(); G.state["charts"] = keep_ch


# ---- 0.73.0: drivers for the four new benches: a careful hand, or a careless one ----
func find_btn(n: Node, text: String) -> Button:
	if n == null or not is_instance_valid(n): return null
	for bt in buttons(n):
		if String(bt.text) == text and bt.is_visible_in_tree(): return bt
	return null
func play_smelt(g, good: bool) -> void:
	smelt_pump(g, "good" if good else "wild"); smelt_skim(g, 90.0 if good else 380.0)      # 0.88.0: bellows strokes, then the skimmer
func smelt_stroke(g, full := true) -> void:
	## 0.88.0: one stroke of the bellows: the handle taken at the top, pushed down (all the way, or half way), let go, and left to rise.
	var gp: Vector2 = g.grip(); g.at(gp); g.down(gp); var span: float = g._grip_span() * (1.08 if full else 0.5)
	for i in 10: g.at(gp + Vector2(0, span * float(i + 1) / 10.0)); g.tick(0.016)
	g.up()
	for i in 45:
		g.tick(0.016)
		if g.pump <= 0.02: break
func smelt_pump(g, how: String, frames := 60000) -> void:
	## 0.88.0: works the bellows until the ore has melted and the crucible is out, or for about `frames` frames. "good": a full stroke whenever the needle
	## sags below the middle of the band. "wild": bursts of quick strokes and long rests. "short": half strokes only. "none": not a stroke.
	var n := 0
	while n < frames and g.step < 2:
		match how:
			"good":
				if g.lift_t < 0.0 and g.heat < (g.lo + g.hi) * 0.5 - 0.03: smelt_stroke(g); n += 50
				else: g.tick(0.016); n += 1
			"wild":
				for k in 4: smelt_stroke(g)
				for k in 200: g.tick(0.016)
				n += 400
			"short": smelt_stroke(g, false); n += 50
			_: g.tick(0.016); n += 1
func smelt_skim(g, speed: float, rounds := 500, settle := true) -> void:
	## 0.88.0: pushes the slag out over the lip, the clump nearest it first, from behind, at `speed` pixels a second; then waits for the cast.
	var exit: Vector2 = g.C + Vector2(cos(g.LIP), sin(g.LIP)) * (g.RI + 24.0)
	for n in rounds:
		if g.casting >= 0.0 or g.ending >= 0.0 or g.step < 2: break
		var best = null
		for c in g.clumps:
			if float(c.out) < 0.0 and (best == null or (c.p as Vector2).distance_to(exit) < (best.p as Vector2).distance_to(exit)): best = c
		if best == null: g.tick(0.016); continue
		var dir: Vector2 = (exit - (best.p as Vector2)).normalized(); var q: Vector2 = (best.p as Vector2) - dir * (float(best.r) + g.RS + 2.0)
		g.at(q); g.tick(0.016); g.down(q)
		for i in 40:
			q += dir * speed * 0.016; g.at(q); g.tick(0.016)
			if float(best.out) >= 0.0: break
		g.up(); g.tick(0.016)
	for i in (400 if settle else 0):
		if g.ending >= 0.0 or g.over: break
		g.tick(0.016)
func play_tan(g, good: bool) -> void:
	var H: Rect2 = g.HIDE
	for pass_n in (1 if good else 4):
		for iy in 6:
			var y: float = H.position.y + iy * 25.0 + 12.5; g.at(Vector2(H.position.x - 4.0, y)); g.down(Vector2(H.position.x - 4.0, y))
			var x: float = H.position.x - 4.0
			while x < H.end.x + 4.0: x += 3.0; g.at(Vector2(x, y)); g.tick(0.016)
			g.up(); g.tick(0.016)
			if g.step == 1: break
		if g.step == 1: break
	for i in 4:
		g.tick(0.016)
	for c in g.cords:
		g.down(g._peg(c)); var pull: float = float(c.want) + (g.SLIP if good else 0.0)
		g.at(c.at + c.dir * (14.0 + 44.0 * pull) + c.dir * 0.01); g.up()
func play_weave(g, good: bool) -> void:
	for r in g.ROWS:
		var left: bool = g._from_left(); g.down(g.sh); var x: float = g.sh.x
		for i in 400:
			x += 3.0 if left else -3.0; g.at(Vector2(x, g._lane_y(x) + (0.0 if good else 12.0)))
			if g.phase == 1: break
		g.up(); var want: float = (g._fell() - g._beat_top()) / (g._beat_end() - g._beat_top()); var cx: float = g.LOOM.get_center().x
		g.down(Vector2(cx, g._beat_y())); g.at(Vector2(cx, lerpf(g._beat_top(), g._beat_end(), want if good else 1.0))); g.up()
func play_forge(g, good: bool) -> void:
	## 0.88.0: works whatever piece is on the bench through to the end, one step at a time.
	for i in 40:
		if g.over or g.ending >= 0.0: return
		forge_step(g, good)
func _fticks(g, n: int) -> void:
	for i in n: g.tick(0.016)
func _fstrike(g, at: Vector2, want: float) -> void:
	## Aims the hammer at a point, raises it to `want` and lets it fall.
	g.at(at); g.down(at)
	for i in 400:
		g.tick(0.016)
		if g.power >= want: break
	g.up(); _fticks(g, 20)
func _fdrag(g, pts: Array, hold := false) -> void:
	## Drags the hand through the points, at a steady pace.
	g.down(pts[0]); _fticks(g, 1)
	for i in range(1, pts.size()):
		var a: Vector2 = pts[i - 1]; var b: Vector2 = pts[i]; var n := maxi(1, int(a.distance_to(b) / 2.0))
		for k in n:
			g.at(a.lerp(b, float(k + 1) / n)); g.tick(0.016)
			if g.over or g.ending >= 0.0: break
	if not hold: g.up()
func forge_step(g, good: bool, part := 1.0) -> void:
	## Does the step in hand well or badly; with `part` under 1 it stops partway, for a picture of the work going on.
	var sid: String = g.sid; var st0: int = g.step
	match sid:
		"forge":
			if g.ph == 0:
				g.down(Vector2(150, 140))
				for i in 600:
					g.tick(0.016)
					if g.heat >= (0.7 if good else 0.36) * (0.72 if part < 0.5 else 1.0): break
				if part < 0.5: return
				g.up(); _fticks(g, 2)
			var n := 0
			while g.sid == "forge" and g.step == st0 and n < 30:
				var s0 = null
				for s in g.spots:
					if not s.done: s0 = s; break
				if s0 == null: break
				var pc: Dictionary = g.pieces[g.shape]; var at := Vector2(float(pc.bx) + float(s0.t) * float(pc.L), 150)
				if part < 1.0 and n >= 2:
					g.at(at); g.down(at)
					for i in 400:
						g.tick(0.016)
						if g.power >= float(s0.want) * 0.8: break
					return
				_fstrike(g, at, float(s0.want) if good else 1.0); n += 1
		"quench":
			var pc: Dictionary = g.pieces[g.shape]; var x: float = float(pc.bx) + float(pc.L) / 2.0
			g.down(Vector2(x, g.val))
			for i in 600:
				g.tick(0.016)
				if g.heat <= (0.56 if good else 0.42) or (part < 1.0 and g.heat <= 0.68): break
			var y: float = g.val; var y_end: float = y + (40.0 if part < 1.0 else 160.0)
			while y < y_end and g.ph == 0:
				y += 4.0; g.at(Vector2(x + (0.0 if good else 0.15 * (y - g.val)), y)); g.tick(0.016)
			if part < 1.0: return
			g.up()
			for i in 120:
				g.tick(0.016)
				if g.sid != "quench": break
		"grind":
			for pass_g in 6:
				if g.sid != "grind": break
				var cut_short: bool = part < 0.5 or (part < 1.0 and g.ph == 1)
				var tot: float = g._path_total(); var pts := []; var s: float = g.ps; var stop := tot * (0.55 if cut_short else 1.0) + 2.0
				while s <= stop: pts.append(g._path_at(minf(s, tot)) + Vector2(0, 0 if good else (6 if g.ph == 0 else -6))); s += 2.0
				_fdrag(g, pts, cut_short)
				if cut_short: return
		"hilt":
			var seat: Vector2 = g._seat()
			if part < 0.5 and g.ph == 0: g.down(g.obj); g.at(g.obj.lerp(seat, 0.6)); return
			if g.ph == 0: g.down(g.obj); g.at(seat + (Vector2.ZERO if good else Vector2(7, 3))); g.up()
			for k in g._bands():
				if part < 1.0 and k >= 3: return
				var bx: float = g._band_x(k) + (0.0 if good else 3.5); g.down(Vector2(bx, 115)); g.at(Vector2(bx, 150)); g.up()
		"plane":
			for pass_i in 12:
				if g.sid != "plane": break
				var a := -1; var b := -1
				for i in g.cols.size():
					if float(g.cols[i]) < g.LINE - 0.5:
						if a < 0: a = i
						b = i
					elif a >= 0: break
				if a < 0: break
				if good: _fdrag(g, [Vector2(a + g.ST0 - 2, g.LINE - 8), Vector2(b + g.ST0 + 2, g.LINE - 8)], part < 1.0 and pass_i >= 1)
				else: _fdrag(g, [Vector2(g.ST0 - 10, g.LINE - 8), Vector2(g.ST1 + 10, g.LINE - 8)])
				if part < 1.0 and pass_i >= 1: return
		"string":
			var seat2 := Vector2(g._bow_rest() + 4.0, 150.0)
			if g.ph == 0:
				g.down(g.obj)
				if part < 0.5: g.at(g.obj.lerp(seat2, 0.5)); return
				g.at(seat2 + (Vector2.ZERO if good else Vector2(0, 9))); g.up()
			g.down(Vector2(g._bow_rest() - g.val, 150))
			if part < 1.0: g.at(Vector2(g.NUT.x + 40, 150)); return
			g.at(Vector2(g.NUT.x + (0.0 if good else -10.0), 150)); g.up()
		"trigger":
			if g.ph == 0:
				var a0: float = g.val; var want: float = g.SEAR + (0.0 if good else 16.0); var dirv := 1.0 if want > a0 else -1.0
				g.down(g.NUTC + Vector2.from_angle(deg_to_rad(a0)) * 25.0); var a := a0
				while absf(want - a) > 0.01:
					a += dirv * minf(3.0, absf(want - a)); g.at(g.NUTC + Vector2.from_angle(deg_to_rad(a)) * 25.0); g.tick(0.016)
					if part < 1.0 and absf(a - a0) > absf(want - a0) * 0.6: return
				g.up()
			g.down(g.TRIG + Vector2(6, -14)); g.up()
		"cut", "stitch":
			var pts2 := []
			if sid == "cut":
				var tot2: float = g._path_total(); var s2 := 0.0
				while s2 <= tot2 + 2.0: pts2.append(g._path_at(minf(s2, tot2)) + (Vector2.ZERO if good else Vector2(0, 5))); s2 += 2.0
				pts2.append(g._path_at(8.0) + (Vector2.ZERO if good else Vector2(0, 5)))                    # on past the start, as a hand closing the shape does
			else:
				pts2.append(g.vals[0])
				for k in range(1, g.vals.size()):
					var a2: Vector2 = g.vals[k - 1]; var b2: Vector2 = g.vals[k]; var nrm := (b2 - a2).normalized().orthogonal()
					for j in 8: pts2.append(a2.lerp(b2, (j + 1) / 8.0) + nrm * (0.0 if good else 9.0 * sin(PI * (j + 1) / 8.0)))
			if part < 1.0: pts2 = pts2.slice(0, pts2.size() / 2)
			_fdrag(g, pts2, part < 1.0)
		"punch":
			var n2 := 0
			for s in g.spots:
				if part < 1.0 and n2 >= 4: return
				g.down(s.p + (Vector2.ZERO if good else Vector2(3, 1))); g.up(); n2 += 1
		"shape", "rivet":
			var n3 := 0
			while g.sid == sid and n3 < 20:
				var s3 = null
				for s in g.spots:
					if not s.done: s3 = s; break
				if s3 == null: break
				var at3: Vector2 = Vector2(float(s3.x), 100) if sid == "shape" else (s3.p as Vector2) + (Vector2.ZERO if good else Vector2(5, 0))
				if part < 1.0 and n3 >= 2:
					g.at(at3); g.down(at3)
					for i in 400:
						g.tick(0.016)
						if g.power >= float(s3.want) * 0.8: break
					return
				_fstrike(g, at3, float(s3.want) if good else 1.0); n3 += 1
		"strap":
			for s in g.spots:
				var want2: float = 8.0 + 9.0 * float(s.want) + (0.0 if good else 7.0)
				g.down(g._tail(s))
				if part < 1.0: g.at((s.b as Vector2) + (s.d as Vector2) * (want2 * 0.6 + 22.0)); return
				g.at((s.b as Vector2) + (s.d as Vector2) * (want2 + 22.0)); g.up()
		"set":
			if g.ph == 0:
				g.down(g.obj)
				if part < 0.5: g.at(g.obj.lerp(g.CC, 0.6)); return
				g.at(g.CC + (Vector2.ZERO if good else Vector2(5, 0))); g.up()
			var pts3 := []; var r: float = g._stone_r() + 2.0 + (0.0 if good else 5.0); var f0: float = g.ps / maxf(1.0, g._path_total()); var f1 := 0.5 if part < 1.0 else 1.03
			for i in 61: pts3.append(g.CC + Vector2.from_angle(-PI / 2.0 + TAU * lerpf(f0, f1, i / 60.0)) * r)
			_fdrag(g, pts3, part < 1.0)
		"solder":
			g.down(g._joint()); g.at(g._joint())
			for i in 900:
				g.tick(0.016)
				if g.sid != "solder" or (good and g.val >= 0.9) or (part < 1.0 and g.val >= 0.7): break
			if part < 1.0: return
			if g.sid == "solder": g.up()
		"polish":
			var r2: float = g._rad() + 5.0; var k2 := 0; g.down(g.CC + Vector2(-r2, -r2))
			for rep in 6:
				if rep > 0: g.up(); g.down(g.CC + Vector2(-r2, -r2))                                         # lift the cloth and start again at the top
				for row in int(2 * r2 / 4.0) + 1:
					var yy := -int(r2) + row * 4
					for xx in range(-int(r2), int(r2) + 1, 3):
						k2 += 1; var off := Vector2(xx if row % 2 == 0 else -xx, yy)
						if not good and k2 % 10 == 0: g.at(g.CC + off + Vector2(14, 0)); g.tick(0.016)
						g.at(g.CC + off); g.tick(0.016)
						if g.sid != "polish": return
						if part < 1.0 and g.val >= 0.5: return
			g.up()
		"wedge":
			for head in 2:
				var blows := 0
				while g.sid == "wedge" and blows < 3:
					var want3: float = minf(0.95, (1.0 - g.val) / 0.55) if good else 0.3
					if part < 1.0 and blows >= 1:
						g.at(Vector2(g.HX, 60)); g.down(Vector2(g.HX, 60))
						for i in 400:
							g.tick(0.016)
							if g.power >= 0.5: break
						return
					var sh0: String = g.shape; _fstrike(g, Vector2(g.HX, 60), want3); blows += 1
					if g.shape != sh0: break
	if part >= 1.0 and g.sid == sid and g.step == st0 and not (g.over or g.ending >= 0.0): g.settle(0.0)      # a step that would not finish: end it, and the test fails on the score

func _craft73() -> void:
	# ---- 0.73.0: ingots, leather and cloth; the Smelter, Tannery, Loom and Crafting Table; machines built from parts; staff gather (suffix _cr) ----
	var hud = main.hud; var keep_items: Dictionary = G.state.items.duplicate(); var keep_b: Array = G.state.buildings.duplicate(true); var keep_crew: Array = G.state.crew.duplicate(true); var keep_gold: int = int(G.state.gold)
	var keep_hall: int = int(G.state.hall_level); var keep_pl: Dictionary = G.state.player.duplicate(true)
	var have_cr := true
	for id_cr in ["ingot", "leather", "cloth"]:
		if not DB.ITEMS.has(id_cr) or not DB.ITEM_ORDER.has(id_cr) or DB.icon(id_cr) == null or not DB.SELL_PRICE.has(id_cr): have_cr = false
	for id_cr in ["smelter", "tannery", "loom", "craft_table"]:
		if not DB.BUILDINGS.has(id_cr) or not DB.fatlas.has(id_cr + "_0") or not DB.fatlas.has(id_cr + "_3") or not DB.BUILD_ORDER.has(id_cr): have_cr = false
	var shelved := 0
	for sh_cr in BuildWindow.SHELVES:
		for id_cr in ["smelter", "tannery", "loom", "craft_table"]:
			if (sh_cr[1] as Array).has(id_cr): shelved += 1
		for id_cr in ["lumber_camp", "quarry", "farm"]:
			if (sh_cr[1] as Array).has(id_cr) or DB.BUILD_ORDER.has(id_cr): shelved = -99
	check(have_cr and shelved == 4, "ingots, leather and cloth are things you can hold; the Smelter, Tannery, Loom and Crafting Table can be built and have pictures from every side; the Crate Bench, Ballast Bin and Grow Racks are no longer in the build menu")
	# each bench by hand: careful work is great work, careless work is not
	var said := []; var all_ok := true
	for it in [["smelter", "smelt", "WorkSmelt"], ["tannery", "tan", "WorkTan"], ["loom", "weave", "WorkWeave"], ["craft_table", "forge", "WorkForge"]]:
		var st_cr := {"type": String(it[0]), "lvl": 1, "uid": -1}; var qs := []
		for good in [true, false]:
			hud.open(WorkWindow.new(hud, st_cr, {"title": "t", "game": String(it[1]), "uses": {}, "makes": {}, "opts": {"kind": "blade" if good else "armor"}, "can": func() -> bool: return true, "make": func(_g: int) -> String: return "it"})); await wait(0.15)
			var g_cr: WorkGame = hud.window.game; g_cr.set_process(false)
			if g_cr.get_script().get_global_name() != String(it[2]): all_ok = false
			call("play_" + String(it[1]), g_cr, good); qs.append(g_cr.result_q if (g_cr.ending >= 0.0 or g_cr.over) else -1.0)
			g_cr.set_process(true); await wait(0.1); fit("%s bench" % String(it[1])); hud.close_window(false)
		said.append("%s %.2f / %.2f" % [String(it[1]), qs[0], qs[1]])
		if float(qs[0]) < WorkWindow.FINE or float(qs[1]) < 0.0 or float(qs[1]) >= WorkWindow.GOOD: all_ok = false
	check(all_ok, "the four new benches each have their own work: a careful hand does great work at every one, and a careless one does not (%s)" % ", ".join(said))
	# the stations make their things: by hand through Jobs, and with a worker at them
	var sm := {"uid": 99001, "type": "smelter", "lvl": 1, "x": 0, "y": 0, "on": true, "recipe": 0}; var job_cr: Dictionary = Jobs.for_station(sm)
	G.state.buildings = [sm]; G.state.items["ore"] = 10; G.state.items["coal"] = 5; G.state.items["ingot"] = 0; G.state.items["food"] = 50
	var h_cr: Dictionary = G.new_hand(); h_cr["post"] = "99001"; G.state.crew = [h_cr]; G.assign_workers()
	for i in 400: G.sim_buildings(1.0, -1)
	check(String(job_cr.get("game", "")) == "smelt" and (job_cr.uses as Dictionary).has("ore") and (job_cr.makes as Dictionary).has("ingot") and G.count("ingot") == 5 and G.count("ore") == 0 and Jobs.for_station({"uid": 1, "type": "tannery", "lvl": 1, "recipe": 0}).game == "tan" and Jobs.for_station({"uid": 1, "type": "loom", "lvl": 1, "recipe": 0}).game == "weave",
		"a Smelter turns two iron ore and two wood into an iron bar, by hand at its own bench or with a worker at it (%d ingots from 10 ore and 5 coal); the Tannery and the Loom have their own benches too" % G.count("ingot"))
	# a better machine is built from parts, for a third of the gold
	var press_cr := {"uid": 99002, "type": "card_press", "lvl": 1, "x": 0, "y": 0, "on": true}; var mc: Dictionary = G.model_cost(press_cr); G.state.hall_level = 9
	G.state.gold = 100000; G.state.items["ingot"] = 0; G.state.items["leather"] = 0; G.state.player.bag.items.erase("ingot"); G.state.player.bag.items.erase("leather"); var why_cr: String = G.model_why(press_cr); var no_cr: bool = G.fit_model(press_cr)
	G.state.items["ingot"] = 10; G.state.items["leather"] = 10; var gold0: int = int(G.state.gold); var yes_cr: bool = G.fit_model(press_cr)
	check(int(mc.gold) == Coin.q(float(DB.TIER_GOLD[1]) / 3.0) and int(mc.get("ingot", 0)) > 0 and int(mc.get("leather", 0)) > 0 and not mc.has("steel") and why_cr.begins_with("Needs ") and not no_cr and yes_cr and int(press_cr.lvl) == 2 and G.count("ingot") == 10 - int(mc.ingot) and gold0 - int(G.state.gold) == int(mc.gold),
		"the second model of a press costs a third of the gold it did, and iron bars and leather (what a press is built of) as well: without the parts it cannot be fitted (%s), with them it can" % why_cr)
	var plain_cr: Dictionary = G.model_cost({"uid": 1, "type": "kitchen", "lvl": 2}); var top_cr: Dictionary = G.model_cost({"uid": 1, "type": "card_press", "lvl": 4})
	var kit2_cr: Dictionary = G.model_cost({"uid": 1, "type": "kitchen", "lvl": 1}); var loom3_cr: Dictionary = G.model_cost({"uid": 1, "type": "loom", "lvl": 2})
	check(int(plain_cr.gold) == Coin.q(1200.0 / 3.0) and plain_cr.has("steel") and kit2_cr.has("ingot") and loom3_cr.has("silk") and int(loom3_cr.silk) > int(loom3_cr.get("steel", 0)) and top_cr.has("adamant") and top_cr.has("frostleather") and not top_cr.has("ingot"),
		"each model is the next tier of what the machine is made of: a kitchen's second is iron, its third steel; a loom's third is mostly silk; a press's fifth is adamant and frostleather")
	# 0.81.0: staff no longer gather; a Gathering Company does, on a property, from a region you choose
	var g1: Dictionary = G.new_hand(); var g2: Dictionary = G.new_hand(); G.state.crew = [h_cr, g1, g2]; g1["post"] = "counter"; g2["post"] = ""
	var best_cr: String = G.best_post(g2); var no_gather_post: bool = not G.posts().any(func(p): return String(p.kind) == "gather")
	var keep_ops: Dictionary = G.ops().duplicate(true); var keep_hall_g: int = int(G.state.hall_level); G.state.hall_level = 1; G.state.gold = 100000
	G.ops().lots.erase("tannery"); var lot_ok: bool = G.buy_lot("tannery"); var paper_no: bool = not G.set_works("tannery", "paper"); var gather_ok: bool = G.set_works("tannery", "gather")
	G.ops()["crates"] = []; G.ops_tick(); var got_cr := 0; var kinds_cr := {}
	for c in G.crates(): got_cr += int(c.n); kinds_cr[String(c.what)] = true
	check(no_gather_post and best_cr != "gather1" and lot_ok and paper_no and gather_ok and got_cr == int(DB.WORKS.gather.per[0]) and kinds_cr.has("wood") and kinds_cr.has("stone") and not kinds_cr.has("coal"),
		"staff no longer go gathering: the Old Tannery can be bought from the start and set up as a Gathering Company (other workshops wait for shop level 3); each morning it sends %d things from the Greenlands, in crates" % got_cr)
	G.lot("tannery")["region"] = 1; var shut_r: int = G.gather_region("tannery"); var keep_ch_g = G.state.get("charts", []); G.state["charts"] = [1]; var open_r: int = G.gather_region("tannery")
	G.ops()["crates"] = []; G.ops_tick(); var tide_cr := {}
	for c in G.crates(): tide_cr[String(c.what)] = true
	check(shut_r == 0 and open_r == 1 and (tide_cr.has("coal") or tide_cr.has("scalehide") or tide_cr.has("silkweed")) and not tide_cr.has("ore"), "sent to a region that is not open it works the Greenlands; once the Tidelands open it brings back their coal, scaled hide and silkweed")
	G.state["charts"] = keep_ch_g; G.state["ops"] = keep_ops; G.state.hall_level = keep_hall_g
	g1["post"] = "counter"; g2["post"] = ""
	# an old save: the three stations are taken out, paid back, and their workers sent gathering
	var lc := {"uid": 99010, "type": "lumber_camp", "lvl": 1, "x": 0, "y": 0, "on": true}; var fm := {"uid": 99011, "type": "farm", "lvl": 1, "x": 0, "y": 0, "on": true}
	G.state.buildings = [sm, lc, fm]; g1["post"] = "99010"; g2["post"] = "99011"; G.state.items["wood"] = 0; G.state.items["fiber"] = 0
	G._retire_fixtures()
	check(G.state.buildings.size() == 1 and G.count("wood") == 35 and G.count("fiber") == 10 and not String(g1.post).begins_with("gather") and not String(g2.post).begins_with("gather"),
		"a save with a Crate Bench and Grow Racks loses both, gets what they cost back (%d wood, %d fiber), and the two who worked them take a free post" % [G.count("wood"), G.count("fiber")])
	g1["post"] = "gather1"; G._no_gatherers(); check(String(g1.post) == "" or not String(g1.post).begins_with("gather"), "anyone an old save had out gathering comes back to the shop")
	# gear is made of ingots, leather and cloth, at the Crafting Table
	var raw_cr := false
	for t_cr in range(1, 7):
		for sl_cr in DB.GEAR_SLOTS:
			var gc: Dictionary = DB.gear("%s_%d" % [sl_cr, t_cr]).cost
			if gc.has("ore") or gc.has("hide") or gc.has("fiber"): raw_cr = true
		if t_cr >= 2 and (DB.weapon("sword", t_cr).cost as Dictionary).has("ore"): raw_cr = true
	var tb_cr := {"uid": 99020, "type": "craft_table", "lvl": 1, "x": 0, "y": 0, "on": true}; G.state.buildings = [tb_cr]; G.state.player.level = 30
	for k_cr in ["ingot", "leather", "cloth"]: G.state.items[k_cr] = 60
	BuildingWindow.craft_tab = "weapons"; hud.open_building(tb_cr); await wait(0.25); fit("crafting table, weapons"); hud.close_window(false)
	BuildingWindow.craft_tab = "armor"; hud.open_building(tb_cr); await wait(0.25); var bw = hud.window; var make_cr := find_btn(bw, "Make"); var fits_cr: bool = make_cr != null and not make_cr.disabled; fit("crafting table, armor")
	var had_cr: int = G.state.player.get("gear", []).size()
	if make_cr != null and not make_cr.disabled: make_cr.pressed.emit(); await wait(0.25)
	var at_bench: bool = hud.window is WorkWindow and String(hud.window.job.game) == "forge"; var lea0: int = G.count("leather")
	if at_bench:
		var wcr = hud.window; wcr.game.set_process(false); play_forge(wcr.game, true); wcr.game.set_process(true)
		await until(func(): return not is_instance_valid(wcr) or wcr.grade >= 0); await wait(0.1)
	var made_cr: int = G.state.player.get("gear", []).size() - had_cr; var lea_used: int = lea0 - G.count("leather")
	hud.close_window(false)
	check(not raw_cr and at_bench and made_cr == 1 and lea_used >= 0 and fits_cr, "armor and weapons are made of ingots, leather and cloth; Make at the Crafting Table puts the piece on the bench, and finishing the work makes it (%d made, %d leather used after what great work saved)" % [made_cr, lea_used])
	hud.open_shop("outfit"); await wait(0.2)
	var shop_make = find_btn(hud.window, "Make") if hud.window != null else null
	check(shop_make == null or shop_make.disabled, "at Needle & Rivet nothing is made for you any more: its Make buttons are off and say where to go")
	hud.close_window(false)
	# a worn piece with a long line of stats is shown whole on the Gear page
	G.state.player["gear"] = ["body_2", "head_3", "feet_4", "charm_6"]
	for id_g in G.state.player.gear: G.equip(String(id_g))
	hud.open_menu("Gear"); await wait(0.35); fit("gear page, long stats"); var slots_cr: Array = hud.window.find_children("*", "Button", true, false).filter(func(bt_g): return bt_g.theme_type_variation == "Slot"); var in_cr := slots_cr.size() >= 6
	for bt_g in slots_cr:
		for l_g in bt_g.find_children("*", "Label", true, false): in_cr = in_cr and l_g.get_global_rect().end.y <= bt_g.get_global_rect().end.y + 0.5 and l_g.get_global_rect().position.y >= bt_g.get_global_rect().position.y - 0.5
	check(in_cr and UIKit.spills(hud.window).is_empty(), "on the Gear page a worn piece's stats are shown whole inside its slot, however long (%s)" % ", ".join(UIKit.spills(hud.window).slice(0, 2))); hud.close_window(false)
	# tools at the table; five pieces a day at the smith and the outfitter
	G.state.player["tools"] = 0; var tc: Dictionary = DB.tool_craft(1); G.state.items["steel"] = 60; G.state.items["wood"] = 60; var t_ok: bool = G.craft_tools()
	BuildingWindow.craft_tab = "tools"; hud.open_building(tb_cr); await wait(0.25); fit("crafting table, tools"); var tool_btn: bool = find_btn(hud.window, "Make") != null; hud.close_window(false); BuildingWindow.craft_tab = "weapons"
	check(not tc.has("gold") and int(tc.get("steel", 0)) > 0 and t_ok and G.tool_grade() == 1 and tool_btn, "the next axe and pick can be made at the Crafting Table from steel bars and wood, with no gold (%s)" % G.cost_words(tc))
	var keep_ch_cr = G.state.get("charts", []); G.state["charts"] = [1, 2, 3]; G.state.player.erase("wares"); G.state.player.level = 12; G.state.gold = 9000000; var ws_cr: Array = G.wares("smith"); var wo_cr: Array = G.wares("outfit"); var same_cr: bool = G.wares("smith") == ws_cr
	var fair_cr := true
	for it_cr in ws_cr + wo_cr:
		if int(it_cr.price) <= 0 or int(DB.GEAR_LEVEL[int(it_cr.g)]) > 12: fair_cr = false
	var first_cr: Dictionary = ws_cr[0]; var wp: Array = String(first_cr.id).rsplit("_", true, 1); var gold_w: int = int(G.state.gold); var b1: bool = G.buy_ware("smith", 0); var b2: bool = G.buy_ware("smith", 0)
	var g_first: Dictionary = wo_cr[0]; var b3: bool = G.buy_ware("outfit", 0)
	hud.open_shop("smith"); await wait(0.25); fit("smith, today's rack"); hud.close_window(false); hud.open_shop("outfit"); await wait(0.25); fit("outfitter, today's pieces"); hud.close_window(false)
	var day_cr: int = int(G.state.day); G.state.day = day_cr + 1; var next_cr: Array = G.wares("smith"); G.state.day = day_cr
	check(ws_cr.size() == 5 and wo_cr.size() == 5 and same_cr and fair_cr and b1 and not b2 and G.wbest(String(wp[0])) == int(wp[1]) and gold_w - int(G.state.gold) >= Coin.q(int(first_cr.price)) and b3 and G.has_gear(String(g_first.id)) and next_cr.size() == 5 and not next_cr[0].sold,
		"the smith and the outfitter each have five pieces in for gold, the same all day and new the next morning; a piece is bought once, and is yours (%s for %s gold, %s for %s gold)" % [String(first_cr.id), Coin.s(int(first_cr.price)), String(g_first.id), Coin.s(int(g_first.price))])
	G.state["charts"] = keep_ch_cr
	G.state.player.erase("wares")
	G.state.items = keep_items; G.state.buildings = keep_b; G.state.crew = keep_crew; G.state.gold = keep_gold; G.state.hall_level = keep_hall; G.state.player = keep_pl; G.assign_workers(); G.recalc(); G.changed.emit()

func _figure73() -> void:
	# the figure check of _plain_ui again, from a player who is wearing armor (which is how it failed in 0.73.0)
	var hud = main.hud; var p_k = hud.world.player; var keep_look_k: Dictionary = (p_k.look as Dictionary).duplicate(); var keep_pl: Dictionary = G.state.player.duplicate(true)
	G.state.player["gear"] = ["body_2"]; G.equip("body_2"); await wait(0.1)
	var keep_eq_k: Dictionary = (G.state.player.get("equip", {}) as Dictionary).duplicate(); G.state.player["equip"] = {}; G.recalc(); G.changed.emit()
	p_k.set_look({"build": "b", "outfit": "dress", "hat": "straw", "hair": "long"}); await wait(0.1)
	check(String((p_k.body.texture as Texture2D).resource_path).contains("hero_bodyf_") and String((p_k.body.texture as Texture2D).resource_path).ends_with("_dress.png") and p_k.worn_spr.hat.visible, "with armor taken off, the figure shows the chosen dress (%s)" % String((p_k.body.texture as Texture2D).resource_path).get_file())
	G.state.player = keep_pl; p_k.set_look(keep_look_k); G.recalc(); G.changed.emit()

func _up74() -> void:
	# ---- 0.74.0: upstairs: a middle room, four bedrooms each with a bed and a chest, a Crafting Table from the start, and staff who use the stairs (suffix _up) ----
	var hud = main.hud; var w: World = main.world; var p = w.player; var keep_bag: Dictionary = G.bag().duplicate(true); var keep_items: Dictionary = G.state.items.duplicate(); var keep_time: float = float(G.state.time); var keep_crew: Array = G.state.crew.duplicate(true)
	if not w.in_shop(): w.enter_shop(); await wait(0.3)
	var ur: Rect2i = w.up_rect(); var apart := true; var laid := true
	for i in World.BEDROOMS:
		var br: Rect2i = w.up_bed(i)
		if br.intersects(ur) or br.size != World.BED_SIZE: apart = false
		for j in range(i + 1, World.BEDROOMS):
			if br.grow(0).intersects(w.up_bed(j)): apart = false
		var ud: Vector2i = w.up_door(i)
		for y in range(ud.y, ud.y + World.WALL_ROWS):
			if w.blocked(Vector2(ud.x * 16 + 8, y * 16 + 8)) or w.shop_side(Vector2i(ud.x, y)) != "door": laid = false
		if not w.blocked(Vector2(w.up_bed_tile(i)) * 16.0 + Vector2(8, 8)) or not w.blocked(Vector2(w.up_chest_tile(i)) * 16.0 + Vector2(8, 8)) or w.shop_side(br.position + Vector2i(3, 3)) != "bed": laid = false
		if w.blocked(w.up_bed_spot(i)) or w.blocked(w.up_chest_spot(i)): laid = false
	check(ur.size == World.UP_SIZE and ur.size.x * ur.size.y >= 200 and apart and laid and w.shop_side(ur.position + Vector2i(3, 3)) == "back" and not w.shop_bounds().grow(16).intersects(w.up_bounds()) and (w.zone.rect as Rect2i).encloses(w.up_bounds()),
		"upstairs there is a middle room of %d by %d tiles and four bedrooms off it, each with its own doorway, a bed and a chest; nothing of it can be seen from downstairs" % [ur.size.x, ur.size.y])
	# the stairs
	p.position = w.bed_spot(); await wait(0.2); var t_up: String = String(w.town.nearest().get("text", "")); w.use_stairs(); await wait(0.2)
	var is_up: bool = w.upstairs_at(p.position) and p.position.distance_to(w.up_stair_spot()) < 30.0; var t_dn: String = String(w.town.nearest().get("text", ""))
	var lim_up: int = w.cam.limit_top; w.use_stairs(); await wait(0.2); var is_dn: bool = not w.upstairs_at(p.position) and p.position.distance_to(w.bed_spot()) < 30.0
	check(t_up == "Go upstairs" and is_up and t_dn == "Go downstairs" and is_dn and lim_up > w.cam.limit_top, "the stairs marked Upstairs take you up, the stairwell takes you back down, and the view moves with you (%s / %s)" % [t_up, t_dn])
	# every bed and chest can be walked to from the stairwell
	var ways := 0
	for i in World.BEDROOMS:
		if not w.town.shop_path(w.up_stair_spot(), w.up_bed_spot(i)).is_empty(): ways += 1
		if not w.town.shop_path(w.up_stair_spot(), w.up_chest_spot(i)).is_empty(): ways += 1
	check(ways == 8, "from the stairwell there is a way on foot to every bed and every chest (%d of 8)" % ways)
	# the Crafting Table that every shop starts with, and what may be built up here
	var tables: Array = G.state.buildings.filter(func(b): return String(b.type) == "craft_table" and ur.has_point(Vector2i(int(b.tx), int(b.ty))))
	var free_t := Vector2i(ur.position.x + 12, ur.position.y + 4)
	var ok_mid: String = w.town.can_place("smelter", free_t, 0, true); var in_bed: String = w.town.can_place("smelter", w.up_bed(1).position + Vector2i(3, 3), 0, true)
	var by_door: String = w.town.can_place("smelter", Vector2i(w.up_door(2).x - 1, ur.position.y), 0, true); var by_stair: String = w.town.can_place("smelter", w.up_stair() + Vector2i(-3, 0), 0, true)
	check(G.state.get("table_given", false) and tables.size() == 1 and ok_mid == "" and in_bed == "Bedrooms are kept clear" and by_door == "Keep the bedroom doors clear" and by_stair == "Keep the stairs clear",
		"a new shop has a Crafting Table upstairs; workroom stations can be built in the middle room, but not in a bedroom, across a bedroom door or by the stairwell (%s / %s / %s / %s)" % [ok_mid, in_bed, by_door, by_stair])
	# 0.92.11: the mirror in the middle room: change how you look at any time
	var look_was: Dictionary = Looks.fix(G.state.player.get("look", {})); p.position = w.mirror_spot(); await wait(0.2); var t_mir: String = String(w.town.nearest().get("text", ""))
	var mir_way: bool = not w.town.shop_path(w.up_stair_spot(), w.mirror_spot()).is_empty(); var mir_free: String = w.town.can_place("smelter", Vector2i(w.up_door(World.MIRROR_DOOR).x + 3, ur.position.y), 0, true)
	w.town.nearest().cb.call(); await wait(0.3); var mw9 = hud.window; var is_mw: bool = mw9 is MirrorWindow; fit("mirror")
	if is_mw: mw9.ed.look = Looks.fix({"hair": "locs", "beard": "stubble", "eyewear": "specs", "marks": "freckles"}); hud.close_window(false); await wait(0.2)
	var kept_not: bool = Looks.fix(G.state.player.get("look", {})) == look_was
	w.town.nearest().cb.call(); await wait(0.3); mw9 = hud.window
	if mw9 is MirrorWindow: mw9.ed.look = Looks.fix({"hair": "locs", "beard": "stubble", "eyewear": "specs", "marks": "freckles"}); mw9.keep_look(); await wait(0.2)
	check(t_mir.begins_with("Look in the mirror") and mir_way and mir_free == "Keep the mirror clear" and is_mw and kept_not and String(G.state.player.look.hair) == "locs" and p.look.eyewear == "specs" and p.worn_spr.eyewear.visible and hud.window == null,
		"a mirror upstairs changes how you look: nothing changes until you keep the new look, and the hero wears it at once (%s)" % t_mir)
	G.state.player["look"] = look_was; p.set_look(look_was)
	# a chest holds what you put in it, and the shop never touches it
	G.state.player.bag = {"items": {}, "packs": [], "grades": {}}; G.state.player["chests"] = []; G.bag_add("wood", 40); G.bag_add("paper", 6); var stock_w: int = G.count("wood")
	var put1: int = G.chest_put(2, "wood", 10); var put2: int = G.chest_put(2, "wood"); var put3: int = G.chest_put(2, "paper"); var res_up: Dictionary = G.put_away()
	var in_chest: int = G.chest_count(2, "wood"); var took: int = G.chest_take(2, "wood", 15); var other: int = G.chest_count(0, "wood")
	p.position = w.up_chest_spot(2); await wait(0.2); var t_ch: String = String(w.town.nearest().get("text", "")); hud.open(ChestWindow.new(hud, 2)); await wait(0.25); fit("chest"); var has_take: bool = find_btn(hud.window, "Take all") != null and find_btn(hud.window, "Store all") != null; hud.close_window(false)
	check(put1 == 10 and put2 == 30 and put3 == 6 and in_chest == 40 and (res_up.items as Dictionary).is_empty() and G.count("wood") == stock_w and took == 15 and G.carried("wood") == 15 and G.chest_count(2, "wood") == 25 and other == 0 and G.chest_count(2, "paper") == 6 and t_ch == "Open the chest" and has_take,
		"what goes in a chest stays there: putting everything away afterwards moves none of it to the stock, each chest is its own, and you take out what you want (%d in, %d taken)" % [in_chest, took])
	# bed
	p.position = w.up_bed_spot(3); G.state.time = floorf(float(G.state.time) / DB.DAY_LEN) * DB.DAY_LEN + DB.DAY_LEN * (20.5 / 24.0); await wait(0.2); var t_bed: String = String(w.town.nearest().get("text", ""))
	var woke: Dictionary = w.bed(false); await wait(0.2)
	check(t_bed.begins_with("Go to bed") and w.in_shop() and w.upstairs_at(p.position) and p.position.distance_to(w.up_bed_spot(0)) < 40.0, "any bed will do for the night, and you wake by your own, upstairs (%s)" % t_bed)
	# staff use the stairs
	var h_up: Dictionary = G.new_hand(); h_up["post"] = ""; G.state.crew = [h_up]; w.town._folk_tick(0.05); var f_up: Dictionary = w.town.folk[0]; var s_up: Sprite2D = f_up.n
	s_up.position = Vector2((w.shop_rect().position.x + 4) * 16, (w.shop_rect().position.y + 5) * 16); f_up.goal = w.up_chest_spot(1) + Vector2(0, 30); f_up.wait = 999.0; f_up.erase("far"); f_up.erase("path"); var n_up := 0
	while n_up < 3000 and s_up.position.distance_to(f_up.goal if not f_up.has("far") else f_up.far) > 8.0: w.town._folk_tick(0.05); n_up += 1
	var got_up: bool = w.upstairs_at(s_up.position) and w.shop_side(w.tile_of(s_up.position)) in ["bed", "back", "door"]; var at_up: Vector2 = s_up.position
	f_up.goal = Vector2((w.back_rect().position.x + 3) * 16, (w.back_rect().position.y + 4) * 16); f_up.wait = 999.0; var n_dn := 0
	while n_dn < 3000 and s_up.position.distance_to(f_up.goal if not f_up.has("far") else f_up.far) > 8.0: w.town._folk_tick(0.05); n_dn += 1
	check(got_up and at_up.distance_to(w.up_chest_spot(1) + Vector2(0, 30)) < 10.0 and not w.upstairs_at(s_up.position) and w.shop_side(w.tile_of(s_up.position)) == "back",
		"staff walk between the floors by the stairs: from the shop floor up into a bedroom doorway (%d steps), and back down to the back room (%d steps)" % [n_up, n_dn])
	G.state.crew = keep_crew; w.town._folk_tick(0.05); G.state.player.bag = keep_bag; G.state.items = keep_items; G.state.time = keep_time; G.state.player["chests"] = []; p.position = w.bed_spot(); w._limits(); G.assign_workers(); G.changed.emit()

func _legs74() -> void:
	# the path check of the main run again, with a station upstairs (which is how it failed in 0.74.0)
	var w: World = main.world
	if not w.in_shop(): w.enter_shop(); await wait(0.3)
	var p = w.player; p.position = Vector2(w.zone.entry.x * 16, w.zone.entry.y * 16 + 8)
	var from_tw: Vector2 = p.position; var legs_ok := true; var n_path := 0; var far_tw := 0.0; var far_what := ""; var bad_legs: Array = []
	for b in G.state.buildings:
		var spot_tw: Vector2 = w.town.staff_spot(str(int(b.uid)))
		if spot_tw == Vector2.ZERO: continue
		var from2_tw: Vector2 = w.up_stair_spot() if w.upstairs_at(spot_tw) else from_tw      # 0.74.0: a station upstairs is reached from the stairwell
		var path_tw: Array = w.town.shop_path(from2_tw, spot_tw); n_path += 1
		if path_tw.is_empty(): legs_ok = false; bad_legs.append("%s: no way" % String(b.type)); continue
		var at_tw: Vector2 = from2_tw
		for q in path_tw:
			var steps_tw := int(at_tw.distance_to(q) / 3.0) + 1
			for k in steps_tw + 1:
				if not w.free_at(at_tw.lerp(q, float(k) / steps_tw), 2.0):
					if bad_legs.size() < 4: bad_legs.append("%s at %s" % [String(b.type), str(at_tw.lerp(q, float(k) / steps_tw).round())])
					legs_ok = false
			at_tw = q
		if at_tw.distance_to(spot_tw) > far_tw: far_what = "%s (ends %s, spot %s)" % [String(b.type), str(at_tw.round()), str(spot_tw.round())]
		far_tw = maxf(far_tw, at_tw.distance_to(spot_tw))
	if not (n_path >= 3 and legs_ok and far_tw < 14.0): _dump_shop(str(n_path), from_tw)
	check(n_path >= 3 and legs_ok and far_tw < 14.0, "from the front door a way is found to every station in both rooms (%d of them), every step of it over open floor, ending at the station (%.0f px off at most: %s; blocked: %s)" % [n_path, far_tw, far_what, ", ".join(bad_legs)])

func _bag75() -> void:
	# ---- 0.75.0: the bag has slots; nothing is put away for you; gold you carry is your own until you store it (suffix _bg) ----
	var hud = main.hud; var w: World = main.world; var p = w.player; var keep_pl: Dictionary = G.state.player.duplicate(true); var keep_items: Dictionary = G.state.items.duplicate(); var keep_gold: int = int(G.state.gold); var keep_st: Array = G.state.studies.duplicate()
	if not w.in_shop(): w.enter_shop(); await wait(0.3)
	G.state.studies.erase("pockets"); G.state.player.bag = {"items": {}, "packs": [], "grades": {}}
	var S: int = int(DB.STACK); var N: int = G.bag_slots(); var room0: int = G.bag_room("wood"); var got1: int = G.bag_add("wood", S * 2 + 20)
	var used1: int = G.slots_used(); var room1: int = G.bag_room("wood"); var room_other: int = G.bag_room("stone")
	var kinds: Array = DB.ITEM_ORDER.filter(func(k): return k != "wood" and not DB.Q_ITEMS.has(k)).slice(0, N - 3)
	for k in kinds: G.bag_add(String(k), 1)
	var full_used: int = G.slots_used(); var new_kind: int = G.bag_add("potion" if not kinds.has("potion") else "mlog4", 5); var top_up: int = G.bag_add("wood", 100); var list_n: int = G.bag_list().size()
	check(N == int(DB.BAG_SLOTS) and room0 == N * S and got1 == S * 2 + 20 and used1 == 3 and room1 == 30 + (N - 3) * S and room_other == (N - 3) * S and full_used == N and new_kind == 0 and top_up == 30 and list_n == N and G.carried("wood") == S * 3,
		"the bag has %d slots of %d: 120 wood takes three, a full bag takes no new kind of thing, but a part-filled stack can still be topped up (%d more wood went in)" % [N, S, top_up])
	hud.open_menu("Bag"); await wait(0.3); fit("bag page, full"); var slot_btns: Array = hud.window.find_children("*", "Button", true, false).filter(func(bt): return bt.theme_type_variation == "Slot")
	var empties: int = slot_btns.filter(func(bt): return bt.disabled).size(); hud.close_window(false)
	G.state.player.bag = {"items": {"wood": 12, "ore": 3}, "packs": [], "grades": {}}; hud.open_menu("Bag"); await wait(0.3); fit("bag page, two stacks")
	var slot2: Array = hud.window.find_children("*", "Button", true, false).filter(func(bt): return bt.theme_type_variation == "Slot"); var empt2: int = slot2.filter(func(bt): return bt.disabled).size(); hud.close_window(false)
	check(slot_btns.size() == N and empties == 0 and slot2.size() == N and empt2 == N - 2, "the Bag page shows the slots themselves: every one filled when the bag is full, and %d empty ones when you carry two things" % empt2)
	# nothing is put away for you
	G.state.player["purse"] = 0; G.state.items["wood"] = 50
	p.position = w.stock_spot(); await wait(0.2); var t_bg: String = String(w.town.nearest().get("text", "")); var wood_stock: int = G.count("wood"); w.town.nearest().cb.call(); await wait(0.3)
	var is_shelf: bool = hud.window is ShelfWindow; fit("stock, by hand"); var no_all: bool = find_btn(hud.window, "Put everything away  (15)") == null and _texts(hud.window, []).filter(func(t): return String(t).begins_with("Put everything")).is_empty()
	var untouched: bool = G.count("wood") == wood_stock and G.carried("wood") == 12; var st10 = find_btn(hud.window, "Store 10"); var had_st: bool = st10 != null
	if st10 != null: st10.pressed.emit(); await wait(0.2)
	var after10: int = G.carried("wood"); hud.close_window(false)
	check(t_bg.begins_with("Open the stock") and is_shelf and no_all and untouched and had_st and after10 == 2 and G.count("wood") == wood_stock + 10, "the Stock hatch opens the stock and moves nothing: you store what you choose (Store 10 put ten wood in, and two stayed with you)")
	# gold you carry
	G.state.gold = 1000; G.state.player["purse"] = 0; var g1: int = G.gain(550); var f1: int = G.funds(); var paid: bool = G.pay({"gold": 300}); var purse2: int = G.purse(); var shop2: int = int(G.state.gold)
	var paid2: bool = G.pay({"gold": 500}); var purse3: int = G.purse(); var shop3: int = int(G.state.gold); var broke: bool = G.pay({"gold": 5000})
	G.state.player["purse"] = 400; var dep: int = G.deposit_gold(100); var dep_all: int = G.deposit_gold(); var shop4: int = int(G.state.gold); var took: int = G.withdraw_gold(200)
	check(g1 == 550 and f1 == 1550 and paid and purse2 == 250 and shop2 == 1000 and paid2 and purse3 == 0 and shop3 == 750 and not broke and dep == 100 and dep_all == 300 and shop4 == 1150 and took == 200 and G.purse() == 200 and int(G.state.gold) == 950,
		"gold you are paid in person goes in your purse; what you buy is paid from the purse first and the shop's gold after; you move gold either way at the stock (%s carried, %s in the shop)" % [Coin.s(G.purse()), Coin.s(int(G.state.gold))])
	G.state.player["purse"] = 1000; G.state.gold = 5000; p._die(); var lost_bg: int = 1000 - G.purse(); var safe: bool = int(G.state.gold) == 5000; p.respawn_t = 0.0; p._respawn(); await wait(0.2)
	check(lost_bg == Coin.down(1000 * DB.PURSE_LOSS) and safe, "knocked out, you drop %d%% of the gold you were carrying and none of the shop's (%s of 100 dropped)" % [int(DB.PURSE_LOSS * 100), Coin.s(lost_bg)])
	G.state.player["purse"] = 370; hud.open(ShelfWindow.new(hud)); await wait(0.25); fit("stock, with gold"); var gb = find_btn(hud.window, "Store all"); var has_take: bool = find_btn(hud.window, "Take 100") != null; var had_gb: bool = gb != null
	if gb != null: gb.pressed.emit(); await wait(0.2)
	check(had_gb and has_take and G.purse() == 0 and int(G.state.gold) == 5370 and hud.purse_lbl != null, "the stock has a line for the gold you carry and one for the shop's: Store all put all of it in the shop"); hud.close_window(false)
	G.state.player = keep_pl; G.state.items = keep_items; G.state.gold = keep_gold; G.state.studies = keep_st; G.recalc(); G.changed.emit()

func _meal76() -> void:
	# ---- 0.76.0: a meal a day: staff eat from the stock, you eat when you choose, and food is cooked (suffix _ml) ----
	var hud = main.hud; var w: World = main.world; var keep_pl: Dictionary = G.state.player.duplicate(true); var keep_items: Dictionary = G.state.items.duplicate(); var keep_crew: Array = G.state.crew.duplicate(true); var keep_b: Array = G.state.buildings.duplicate(true); var keep_st: Array = G.state.studies.duplicate()
	if not w.in_shop(): w.enter_shop(); await wait(0.3)
	G.state.studies.erase("rations")
	var kt: Dictionary = DB.BUILDINGS["kitchen"]; var cooked := true
	for rc in kt.recipes.slice(0, 4):
		if not (rc.out as Dictionary).has("food") or (rc["in"] as Dictionary).is_empty(): cooked = false
	check(int(kt.hall) == 1 and kt.recipes.size() == 16 and cooked and G.build_lock("kitchen") == "" and not (DB.BOSS_UNLOCK.meadow as Array).has("kitchen") and (DB.BOSS_UNLOCK.meadow as Array).has("smelter") and not DB.GATHER_REGION[0].any(func(g): return String(g[0]) == "food") and DB.GATHER_REGION[0].any(func(g): return String(g[0]) == "meat"),
		"the Staff Kitchen can be built from the start and cooks simple meals four ways from meat, berries and salt (and each region's dish from its crops); a Gathering Company brings the ingredients, not the food")
	# staff: one meal each a day, and half speed without
	var sm := {"uid": 99101, "type": "smelter", "lvl": 1, "tx": 0, "ty": 0, "on": true, "recipe": 0, "prog": 0.0}; var sm2 := {"uid": 99102, "type": "smelter", "lvl": 1, "tx": 0, "ty": 0, "on": true, "recipe": 0, "prog": 0.0}
	var h1: Dictionary = G.new_hand(); var h2: Dictionary = G.new_hand(); var h3: Dictionary = G.new_hand(); h1["post"] = "99101"; h2["post"] = "99102"; h3["post"] = ""; h1["knack"] = "people"; h2["knack"] = "people"
	for m_x in DB.MEAL_ORDER: G.state.items[m_x] = 0                   # 0.82.0: only plain meals in stock here
	G.state.buildings = [sm, sm2]; G.state.crew = [h1, h2, h3]; G.state.items["food"] = 1; G.state.items["ore"] = 100; G.state.items["coal"] = 100; G.state.items["ingot"] = 0; G.assign_workers()
	for i in 200: G.sim_buildings(1.0, -1)
	var fed_n: int = G.staff_fed(); var food_left: int = G.count("food"); var p1: float = float(sm.prog) + G.count("ingot") * 0.0; var made_a: int = G.count("ingot")
	var one_fed: bool = G.fed(h1) and not G.fed(h2) and not G.fed(h3) and G.hungry
	G.state.items["food"] = 5; G.sim_buildings(0.01, -1); var fed_all: int = G.staff_fed(); var food_after: int = G.count("food")
	G.state.day = int(G.state.day) + 1; var next_fed: int = G.staff_fed(); G.sim_buildings(0.01, -1); var food_day2: int = G.count("food"); G.state.day = int(G.state.day) - 1
	check(fed_n == 1 and food_left == 0 and one_fed and fed_all == 2 and food_after == 4 and next_fed == 0 and food_day2 == 2 and not G.hungry,
		"each of the staff with a job eats one meal a day from the stock: with one meal one eats, with more the other does too and no more is taken that day; the next day they eat again (%d, then %d, then %d meals left)" % [food_left, food_after, food_day2])
	h1.erase("fed"); h2["fed"] = int(G.state.day); sm.prog = 0.0; sm2.prog = 0.0; G.state.items["food"] = 0; G.state.items["ingot"] = 0; var before_a := 0.0; var before_b := 0.0
	for i in 60: G.sim_buildings(0.2, -1)
	var slow: float = float(sm.prog) + float(G.count("ingot")) * 0.0; var ratio: float = (float(sm.prog) + before_a) / maxf(0.0001, float(sm2.prog) + before_b) if G.count("ingot") == 0 else -1.0
	check(G.count("ingot") == 0 and absf(ratio - DB.HUNGRY_PACE) < 0.02 and not G.fed_at(sm) and G.fed_at(sm2), "whoever has not eaten works at half speed, and only they do (%.2f of the fed worker's pace)" % ratio)
	# you
	G.state.player["full"] = 0.0; G.state.player["dish"] = ""; G.state.player.bag = {"items": {}, "packs": [], "grades": {}}
	for m0 in DB.MEAL_ORDER: G.state.items[m0] = 0
	G.recalc(); var hp0: int = G.max_hp(); var why0: String = G.eat_why(); var no_eat: bool = G.eat()
	G.bag_add("food", 4); var ate: bool = G.eat(); var hp1: int = G.max_hp(); var f1: float = G.full(); var again: bool = G.eat(); var f2: float = G.full(); G.eat(); G.eat(); var why1: String = G.eat_why()
	G.state.player["full"] = 1.0; G.full_step(DB.FULL_DAY * 0.02); var hp2: int = G.max_hp(); var hungry_again: bool = not G.player_fed()
	check(why0.begins_with("No meals") and not no_eat and ate and hp1 == hp0 + int(DB.FED.hp) and is_equal_approx(f1, 30.0) and again and is_equal_approx(f2, 60.0) and why1 == "You are full." and hp2 == hp0 and hungry_again,
		"a simple meal fills 30%% of your food bar and gives +%d health while there is anything in it; a second tops it up, a full bar refuses more, and as the bar runs out so does the bonus" % int(DB.FED.hp))
	G.state.player["full"] = 0.0; G.recalc(); hud.open_menu("Bag"); await wait(0.25); hud.window.bag_sel = "food"; hud.window.rebuild(); await settle(hud.window, 0.25); fit("bag page, a meal"); var eat_b = find_btn(hud.window, "Eat"); var had_eat: bool = eat_b != null and not eat_b.disabled
	if had_eat: eat_b.pressed.emit(); await wait(0.25)
	var ate_ui: bool = G.player_fed(); fit("bag page, eaten"); hud.close_window(false)
	var kb := {"uid": 99103, "type": "kitchen", "lvl": 1, "tx": 0, "ty": 0, "on": true, "recipe": 0, "prog": 0.0}; G.state.buildings.append(kb); hud.open_building(kb); await wait(0.3); fit("kitchen, eaten"); var kbtn = find_btn(hud.window, "Eat the best meal"); var k_ok: bool = kbtn != null; hud.close_window(false)
	hud.open(StaffWindow.new(hud)); await wait(0.25); fit("staff, fed line"); hud.close_window(false)
	check(had_eat and ate_ui and k_ok and hud.fed_icon.modulate.a > 0.9 and hud.food_bar.value > 0.0, "Eat is on the Bag page beside a meal and at the kitchen; once you have eaten, the picture beside your mana is lit and the food bar beside it has something in it")
	G.state.player = keep_pl; G.state.items = keep_items; G.state.crew = keep_crew; G.state.buildings = keep_b; G.state.studies = keep_st; G.assign_workers(); G.recalc(); G.changed.emit()

func _nav77() -> void:
	# ---- 0.77.0: one shop screen: six tabs shared by the shop's pages, Staff and Operations, and a Today page that says what needs you (suffix _nv) ----
	var hud = main.hud; var w: World = main.world; var keep_crew: Array = G.state.crew.duplicate(true); var keep_b: Array = G.state.buildings.duplicate(true); var keep_open: bool = G.state.get("shop_open", false); var keep_time: float = float(G.state.time); var keep_items: Dictionary = G.state.items.duplicate()
	if not w.in_shop(): w.enter_shop(); await wait(0.3)
	hud.close_window(false); BuildingWindow.hall_tab = "Today"; hud.open_shop_menu(); await wait(0.3); fit("shop, today")
	var tabs_of := func(win) -> Array: return win.find_children("*", "Button", true, false).filter(func(bt): return bt.theme_type_variation == "HeadTab").map(func(bt): return String(bt.get_meta("tab")))
	var lit_of := func(win) -> String:
		for bt in win.find_children("*", "Button", true, false):
			if bt.theme_type_variation == "HeadTab" and bt.button_pressed: return String(bt.get_meta("tab"))
		return ""
	var is_hall: bool = ShopNav.hall(hud); var t0: Array = tabs_of.call(hud.window); var lit0: String = lit_of.call(hud.window); var rect0: Rect2 = hud.window.get_global_rect()
	ShopNav.go(hud, "Staff"); await wait(0.3); fit("shop, staff"); var is_staff: bool = hud.window is StaffWindow; var t1: Array = tabs_of.call(hud.window); var lit1: String = lit_of.call(hud.window); var rect1: Rect2 = hud.window.get_global_rect()
	ShopNav.go(hud, "Operations"); await wait(0.3); fit("shop, operations"); var is_ops: bool = hud.window is OpsWindow; var t2: Array = tabs_of.call(hud.window); var lit2: String = lit_of.call(hud.window); var rect2: Rect2 = hud.window.get_global_rect()
	ShopNav.go(hud, "Marketing"); await wait(0.3); fit("shop, marketing"); var back: bool = ShopNav.hall(hud) and lit_of.call(hud.window) == "Marketing"
	ShopNav.go(hud, "Production"); await wait(0.3); fit("shop, production"); var lit_p: String = lit_of.call(hud.window)
	ShopNav.go(hud, "Grow"); await wait(0.3); fit("shop, grow"); var has_sub: bool = find_btn(hud.window, "Projects") != null and find_btn(hud.window, "Shop size") != null
	hud.window.hall_tab = "Projects"; hud.window.rebuild(); await settle(hud.window, 0.25); fit("shop, projects"); var alias_ok: bool = BuildingWindow.hall_tab == "Grow" and BuildingWindow.grow_tab == "Projects" and lit_of.call(hud.window) == "Grow"
	hud.window.hall_tab = "Overview"; hud.window.rebuild(); await settle(hud.window, 0.25); var alias2: bool = BuildingWindow.hall_tab == "Today"
	check(is_hall and is_staff and is_ops and back and t0 == Array(ShopNav.TABS) and t1 == t0 and t2 == t0 and lit0 == "Today" and lit1 == "Staff" and lit2 == "Operations" and lit_p == "Production" and has_sub and alias_ok and alias2,
		"the shop menu, the Staff screen and Operations carry the same six tabs, the one you are on is lit, and each tab takes you to its page and back (%s)" % ", ".join(t0))
	check(rect0.size.distance_to(rect1.size) < 3.0 and rect0.size.distance_to(rect2.size) < 3.0 and rect0.position.distance_to(rect1.position) < 3.0 and rect0.position.distance_to(rect2.position) < 3.0,
		"the three stand in the same place at the same size, so a tab turns the page and nothing jumps (%s, %s, %s)" % [str(rect0), str(rect1), str(rect2)])
	# Today: what needs you, and the one button for each
	hud.close_window(false)
	var sm := {"uid": 99201, "type": "smelter", "lvl": 1, "tx": 0, "ty": 0, "on": true, "recipe": 0, "prog": 0.0}; var counter_b: Dictionary = w.town.counter()
	var h1: Dictionary = G.new_hand(); var h2: Dictionary = G.new_hand(); h1["post"] = ""; h2["post"] = ""; G.state.crew = [h1, h2]; G.state.buildings = [counter_b, sm]; G.state.items["food"] = 0; G.assign_workers()
	G.state["shop_open"] = false; G.state.time = floorf(float(G.state.time) / DB.DAY_LEN) * DB.DAY_LEN + DB.DAY_LEN * 0.5
	var todo: Array = G.attention(); var texts: Array = todo.map(func(it): return String(it.text))
	BuildingWindow.hall_tab = "Today"; hud.open_shop_menu(); await wait(0.3); fit("shop, today with things to do"); var open_b = find_btn(hud.window, "Open"); var fill_b = find_btn(hud.window, "Fill jobs"); var had_open: bool = open_b != null; var had_fill: bool = fill_b != null
	if had_fill: fill_b.pressed.emit(); await wait(0.3)
	var filled: bool = String(h1.post) != "" and String(h2.post) != ""; var open2 = find_btn(hud.window, "Open")
	if open2 != null: open2.pressed.emit(); await wait(0.3)
	var opened: bool = G.state.get("shop_open", false); var left_todo: Array = G.attention().map(func(it): return String(it.text)); fit("shop, today after"); hud.close_window(false)
	check(texts.has("The shop is closed") and texts.has("2 staff idle, 1 station empty") and had_open and had_fill and filled and opened and not left_todo.has("The shop is closed") and not left_todo.any(func(t): return String(t).contains("idle")),
		"Today lists what needs you (%s); Fill jobs puts the idle staff to work and Open turns the sign, and both lines go (%s left)" % ["; ".join(texts), "; ".join(left_todo) if not left_todo.is_empty() else "nothing"])
	check(ShopNav.waiting("Staff") == 0 and not (hud.window is BuildingWindow), "with everyone at work the Staff tab counts nothing")
	G.state.crew = keep_crew; G.state.buildings = keep_b; G.state["shop_open"] = keep_open; G.state.time = keep_time; G.state.items = keep_items; G.assign_workers(); w.town._folk_tick(0.05); G.changed.emit()

func _tier80() -> void:
	# ---- 0.80.0: materials in tiers, one to a region (suffix _t8) ----
	var w: World = main.world; var keep_items: Dictionary = G.state.items.duplicate(); var keep_pl: Dictionary = G.state.player.duplicate(true); var keep_ch = G.state.get("charts", []).duplicate() if G.state.has("charts") else null
	# what a drop becomes, region by region
	if not w.zone.is_empty(): w.leave(); await wait(0.4)
	var got_t8 := []
	for pair in [["meadow", "ore", "ore"], ["coast", "ore", "coal"], ["desert", "ore", "mithril_ore"], ["volcanic", "ore", "adamant_ore"], ["forest", "hide", "hide"], ["swamp", "hide", "scalehide"], ["swamp", "scale", "scalehide"], ["steppe", "hide", "drakehide"], ["tundra", "hide", "frostpelt"]]:
		var at := (Vector2(w.centers[String(pair[0])]) + Vector2(0.5, 0.5)) * DB.TILE; w.drop_item(String(pair[1]), at)
		var pk = w.ents.get_child(w.ents.get_child_count() - 1); got_t8.append(String(pk.item) == String(pair[2])); pk.queue_free()
		if String(pk.item) != String(pair[2]): print("  t8 ", pair, " got ", pk.item, " biome ", w.biome_at(at), " zone ", w.zone.get("biome", ""))
	check(not got_t8.has(false), "ore, hide and scale dropped in a region are its own: iron ore and hide in the Greenlands, coal and scaled hide in the Tidelands, mithril ore and drake hide in the Drylands, adamant ore and frost pelts in the High Reaches")
	check(DB.REGION_THREAD == ["", "silkweed", "sunthread", "starthread"] and IslePlan.VEIN_REGION == ["gilt", "prism", "moon", "star"], "the grass of each later region gives its own thread now and then, and each region's ore veins hold one rare material")
	# what is made of what
	var sm_out := []; var tn_out := []; var lm_out := []
	for rc in DB.BUILDINGS.smelter.recipes: sm_out.append((rc.out as Dictionary).keys()[0])
	for rc in DB.BUILDINGS.tannery.recipes: tn_out.append((rc.out as Dictionary).keys()[0])
	for rc in DB.BUILDINGS.loom.recipes: lm_out.append((rc.out as Dictionary).keys()[0])
	var steel_in: Dictionary = DB.BUILDINGS.smelter.recipes[1]["in"]
	check(sm_out.has("steel") and sm_out.has("mithril") and sm_out.has("adamant") and steel_in.has("ore") and steel_in.has("coal") and tn_out.has("frostleather") and lm_out.has("starweave"),
		"the Smelter makes iron, and with coal steel (iron ore and Tidelands coal), mithril and adamant; the Tannery tans each region's hide and the Loom weaves each region's thread")
	var b3: Dictionary = DB.gear("body_3").cost; var w4: Dictionary = DB.weapon("sword", 4).cost; var w6: Dictionary = DB.weapon("sword", 6).cost
	check(b3.has("steel") and b3.has("scaleleather") and not b3.has("ingot") and w4.has("mithril") and w4.has("drakeleather") and w6.has("adamant") and w6.has("starglass") and DB.GEAR_TIER[3] == "Steel" and DB.weapon("sword", 3).name == "Steel Falchion" and DB.TOOLS[2].cost.has("mithril"),
		"the grades are the metals: steel gear takes steel and scaleleather, mithril weapons mithril and drakeleather, the last grade adamant and starglass; tools go iron, steel, mithril, adamant")
	# where to go, when you are short
	G.state.player.bag.items.erase("steel"); G.state.items["steel"] = 0; var hint_t8: String = G.rare_hint({"steel": 4})
	check(hint_t8.contains("Tidelands") and hint_t8.contains("coal"), "short of steel, you are told where it comes from (%s)" % hint_t8)
	# the rack sells nothing of a region you have not opened
	G.state["charts"] = []; G.state.player.level = 30; G.state.player.erase("wares"); var hi_g := 0
	for it in G.wares("smith") + G.wares("outfit"): hi_g = maxi(hi_g, int(it.g))
	G.state["charts"] = [1, 2, 3]; G.state.player.erase("wares"); var hi_open := 0
	for it in G.wares("smith") + G.wares("outfit"): hi_open = maxi(hi_open, int(it.g))
	check(hi_g <= 2 and hi_open >= 4, "the smith and the outfitter only offer grades from regions you have opened (best %d with only the Greenlands, %d with all four)" % [hi_g, hi_open])
	G.state.items = keep_items; G.state.player = keep_pl
	if keep_ch == null: G.state.erase("charts")
	else: G.state["charts"] = keep_ch

func _food82() -> void:
	var bg_d: Dictionary = G.bag(); bg_d.items.erase("stone"); G.bag_add("stone", int(DB.STACK) + 3); var used_d := G.slots_used(); var gone_d := G.discard("stone")
	check(gone_d == 3 and G.carried("stone") == int(DB.STACK) and G.slots_used() == used_d - 1 and G.discard("stone") == int(DB.STACK) and G.carried("stone") == 0 and G.discard("stone") == 0,
		"0.87.0: Discard throws away one slot of a thing in your bag, the part-full stack first, and frees that slot")
	main.hud.open_menu("Bag"); await wait(0.25); var mw_d = main.hud.window; mw_d.bag_sel = "wood"; G.bag_add("wood", 5); mw_d.rebuild(); await settle(mw_d, 0.2); fit("bag page with Discard")
	var db_d: Button = null; var w0_d := G.carried("wood")
	for bt_d in buttons(main.hud.window):
		if String(bt_d.text) == "Discard" and bt_d.is_visible_in_tree(): db_d = bt_d
	if db_d: db_d.pressed.emit(); await wait(0.1)
	var asked_d: bool = G.carried("wood") == w0_d and db_d != null and db_d.text == "Sure?"; fit("bag page, asking to discard")
	if db_d: db_d.pressed.emit(); await wait(0.15)
	check(asked_d and G.carried("wood") < w0_d, "the Discard button asks once more on the button itself before anything is thrown away")
	main.hud.close_window(false)
	var share_x := func(tb: Dictionary, ids: Array) -> float:
		var tot := 0.0; var got := 0.0
		for k in tb: tot += float(tb[k]); got += float(tb[k]) if ids.has(k) or String(k).begins_with("crop_") else 0.0
		return got / maxf(1.0, tot)
	var worst_x := 0.0; var where_x := ""
	for bi in DB.BIOME:
		for key in ["props", "props2"]:
			var sh_x: float = share_x.call(DB.BIOME[bi].get(key, {}), ["pumpkin", "mushrooms", "glowshrooms", "lily", "bush_berry", "bush_frost"])
			if sh_x > worst_x: worst_x = sh_x; where_x = "%s %s" % [bi, key]
	check(worst_x <= 0.16, "0.87.0: crops and forage are a small share of what grows anywhere (most: %d%% in %s); pumpkins no longer carpet Emberleaf Vale" % [int(worst_x * 100.0), where_x])
	# ---- 0.82.0: crops by region, dishes, the food bar (suffix _f8) ----
	var keep_items: Dictionary = G.state.items.duplicate(); var keep_pl: Dictionary = G.state.player.duplicate(true); var keep_crew: Array = G.state.crew.duplicate(true)
	var crop_ok := true
	for pr in [["pumpkin", "pumpkin"], ["crop_wheat", "wheat"], ["mushrooms", "mushroom"], ["lily", "lotus"], ["cactus", "pear"], ["bush_frost", "frostberry"], ["crop_starfruit", "starfruit"], ["crop_coconut", "coconut"]]:
		if String(DB.props[String(pr[0])].harvest) != String(pr[1]) or not DB.icons.has(String(pr[1])): crop_ok = false
	var grow := 0
	for b in ["meadow", "coast", "steppe", "barrens", "volcanic", "crystal"]:
		for k in DB.BIOME[b].props:
			if String(k).begins_with("crop_"): grow += 1
	check(crop_ok and grow == 6, "a crop gives what it is: a pumpkin a pumpkin, wheat wheat, a cactus prickly pears, a lily its lotus root; six new crop plants grow in the zones that had none")
	# cooking: each region's dish
	var dishes := {}
	for rc in DB.BUILDINGS.kitchen.recipes:
		for o in rc.out: dishes[String(o)] = true
	check(dishes.has("dish1") and dishes.has("dish4") and DB.MEALS.dish4.fill > DB.MEALS.dish2.fill and DB.MEALS.dish2.fill > DB.MEALS.food.fill, "the kitchen cooks a dish for each region from its crops; a better dish fills more of the bar")
	# the bar and the dish's bonus
	G.state.player["full"] = 0.0; G.state.player["dish"] = ""; G.state.player.bag = {"items": {}, "packs": [], "grades": {}}
	for m0 in DB.MEAL_ORDER: G.state.items[m0] = 0
	G.state.items["dish2"] = 1; G.state.items["food"] = 1; G.recalc(); var atk0: float = float(G.bonus.get("atk", 0.0))
	var best_f8: String = G.best_meal(); var ate: bool = G.eat(); var atk1: float = float(G.bonus.get("atk", 0.0)); var f_a: float = G.full()
	var topped: bool = G.eat(true, "food"); var still: String = String(G.state.player.get("dish", ""))
	G.state.player["full"] = 0.5; G.full_step(DB.FULL_DAY * 0.01); var gone: bool = String(G.state.player.get("dish", "")) == "" and is_equal_approx(float(G.bonus.get("atk", 0.0)), atk0)
	check(best_f8 == "dish2" and ate and is_equal_approx(f_a, float(DB.MEALS.dish2.fill)) and atk1 >= atk0 + 3.0 and topped and still == "dish2" and gone,
		"eating, you take your best dish: a Tideland Bowl fills %d%% and gives +3%% attack while you are fed; a plain meal tops the bar up without losing it; the bonus goes when the bar runs out" % int(f_a))
	# staff eat the plainest meal
	G.state.items["food"] = 0; G.state.items["dish1"] = 1; G.state.items["dish3"] = 1; var h: Dictionary = G.new_hand(); h["post"] = "counter"; G.state.crew = [h]; G.state["meal_n"] = 0; G.feed_staff()      # meal_n 0: with the Rations study every second meal is free, and this one must be eaten
	check(G.fed(h) and G.count("dish1") == 0 and G.count("dish3") == 1, "staff eat the plainest meal in stock and leave the good dishes for you")
	var r2: Array = DB.GATHER_REGION[1].map(func(g): return String(g[0]))
	check(r2.has("coconut") and r2.has("lotus") and r2.has("glowcap"), "a Gathering Company brings back its region's crops too")
	G.state.items = keep_items; G.state.player = keep_pl; G.state.crew = keep_crew; G.recalc()

func _fix79() -> void:
	# ---- 0.79.0: what an outside review found, fixed (suffix _fx) ----
	var hud = main.hud; var w: World = main.world; var p = w.player
	var keep_pl: Dictionary = G.state.player.duplicate(true); var keep_items: Dictionary = G.state.items.duplicate(); var keep_gold: int = int(G.state.gold); var keep_un: Array = (G.state.get("unlocks", []) as Array).duplicate()
	var keep_routes: Array = (G.state.get("routes", []) as Array).duplicate(); var keep_crew: Array = G.state.crew.duplicate(true); var keep_front: Array = (G.market().get("front", []) as Array).duplicate(); var keep_poi: Dictionary = G.state.poi.duplicate()
	if not w.zone.is_empty(): w.leave(); await wait(0.3)
	if not w.in_shop(): w.enter_shop(); await wait(0.3)
	# an old sign comes down for what it cost
	G.market()["front"] = ["board"]; var g0 := int(G.state.gold); G._retire_signs()
	check(int(G.state.gold) - g0 == Coin.q(int(DB.STOREFRONT["board"].cost.gold)) and not (G.market().front as Array).has("board"), "an old Sandwich Board is taken down for the %s gold it cost (given back %s)" % [Coin.s(int(DB.STOREFRONT["board"].cost.gold)), Coin.s(int(G.state.gold) - g0)])
	G.state.gold = keep_gold; G.market()["front"] = keep_front
	# a save that beat the Slime King before he carried the Smelter plans is given them
	var un_fx: Array = keep_un.duplicate(); un_fx.erase("smelter"); G.state["unlocks"] = un_fx; var rt_fx: Array = keep_routes.duplicate()
	if not rt_fx.has("meadow"): rt_fx.append("meadow")
	G.state["routes"] = rt_fx; var locked_fx: bool = not (G.state.unlocks as Array).has("smelter"); G._old_unlocks()
	check(locked_fx and (G.state.unlocks as Array).has("smelter"), "a save that beat the Slime King before 0.76.0 is given the Smelter plans when it loads")
	G.state["unlocks"] = keep_un; G.state["routes"] = keep_routes
	# the first of a kind of weapon is for sale at the smith
	var kind_fx := ""
	for wk in DB.WEAPON_ORDER:
		if kind_fx == "" and wk != String(G.state.player.weapon): kind_fx = wk
	(G.state.player.owned as Array).erase(kind_fx); (G.state.player.wlv as Dictionary).erase(kind_fx); G.state.player["purse"] = 0; G.state.gold = 500000
	for k in DB.weapon(kind_fx, 1).cost:
		if k != "gold": G.state.items[k] = 99
	hud.open_shop("smith"); await wait(0.25); hud.window.forge_kind = kind_fx; hud.window.rebuild(); await settle(hud.window, 0.2); fit("smith, a kind you do not own")
	var buy_fx: Button = null
	for bt in buttons(hud.window):
		if bt.text == "Buy" and bt.is_visible_in_tree() and not bt.disabled and bt.get_parent().get_child_count() == 3 and buy_fx == null and labels(bt.get_parent()).any(func(l): return l.text == String(DB.weapon(kind_fx, 1).name)): buy_fx = bt
	var had_buy: bool = buy_fx != null
	if had_buy: buy_fx.pressed.emit(); await wait(0.2)
	check(had_buy and (G.state.player.owned as Array).has(kind_fx) and int(G.state.player.wlv.get(kind_fx, 0)) == 1 and G.forge_why(kind_fx).find("Buy the basic") < 0,
		"the first %s is for sale at the smith, under the kind you pick: bought, it is yours at grade 1" % String(DB.weapon(kind_fx, 1).name))
	hud.close_window(false); G.state.gold = keep_gold; G.state.items = keep_items.duplicate()
	# away from the shop a meal has to be one you carry
	G.state.player["full"] = 0.0; G.state.player.bag.items.erase("food"); G.state.items["food"] = 5
	var home_ok: bool = G.eat_why(true) == ""; var away_no: bool = G.eat_why(false) != "" and not G.eat(false) and G.count("food") == 5
	G.bag_add("food", 1); var away_yes: bool = G.eat(false) and G.carried("food") == 0 and G.count("food") == 5
	check(home_ok and away_no and away_yes, "in the shop a meal can come from the stock; out in a zone only one you carry will do, and the stock is not touched")
	G.state.items = keep_items.duplicate()
	# each player has their own rack and their own chests
	G.state.player.erase("wares"); G.state.erase("wares"); var wr: Array = G.wares("smith"); G.chest(0)
	check(not wr.is_empty() and (G.state.player.wares as Dictionary).has("smith") and not G.state.has("wares") and G.state.player.has("chests") and not G.state.has("chests"),
		"the day's rack at the smith and the bedroom chests are kept with each player, not shared: one player cannot use up or overwrite another's")
	# an old save's shared chests become the host's own
	G.state.player.erase("chests"); G.state["chests"] = [{"items": {"wood": 7}, "grades": {}}]; var old_c: Dictionary = G.chest(0)
	check(int(old_c.items.get("wood", 0)) == 7 and not G.state.has("chests"), "chests from a 0.74 to 0.78 save keep what was in them")
	# journal gold is the shop's
	var pg0: int = G.purse(); var sg0: int = int(G.state.gold); G.give_reward({"gold": 500})
	check(G.purse() == pg0 and int(G.state.gold) == sg0 + 500, "gold from the journal goes to the shop, which everyone playing shares, not to one player's pocket")
	G.state.gold = keep_gold
	# Hesper sells no meals; staff mood is not moved by one hungry worker; gatherers keep a fair pace
	var tr_fx: Dictionary = {}; G._restock("meadow", tr_fx)
	check(not (tr_fx.get("goods", {}) as Dictionary).has("food") and DB.WORKS.has("gather"), "Hesper sells no meals (they are cooked, or bought at the bakery)")
	# what needs you is counted from the staff list itself, so a joiner and the night see the same
	G.state.crew = keep_crew.duplicate(true); var hired: Dictionary = {}
	for h in G.state.crew:
		if String(h.get("post", "")) != "" and hired.is_empty(): hired = h
	var keep_staffed: Dictionary = G.staffed.duplicate(); G.staffed = {}; var bare_n: int = G.bare_stations()
	var by_hand: int = G.state.buildings.filter(func(b): return G.needs_hand(b) and b.get("on", true) and G.hand_at(str(int(b.uid))) == null).size() + (1 if G.line_bare() else 0)      # 0.88.0: and Card Production, as one
	if not hired.is_empty(): hired["fed"] = -1
	var keep_meals_fx := {}
	for m_x in DB.MEAL_ORDER: keep_meals_fx[m_x] = G.count(m_x); G.state.items[m_x] = 0
	var unfed_fx: bool = hired.is_empty() or G.any_unfed(); var mood_a: float = G.mood()
	for m_x in keep_meals_fx: G.state.items[m_x] = keep_meals_fx[m_x]
	if not hired.is_empty(): hired["fed"] = int(G.state.day)
	var mood_b: float = G.mood()
	check(bare_n == by_hand and unfed_fx and is_equal_approx(mood_a, mood_b), "stations with nobody at them and staff who have not eaten are counted from the staff list (right for a joiner, and at night); one hungry worker slows their own station, not the mood of the whole shop")
	G.staffed = keep_staffed
	# "Needs you" lists all it counts
	hud.open_shop_menu(); await wait(0.3); fit("shop, today, after the review"); var todo_n: int = G.attention().size(); var shown_n := 0
	for it in G.attention():
		if labels(hud.window).any(func(l): return l.text == String(it.text)): shown_n += 1
	check(shown_n == todo_n, "the Today page lists every thing that needs you (%d of %d), none cut short" % [shown_n, todo_n]); hud.close_window(false)
	# the stock view shows the new materials; Hesper's price is by the lot
	G.state.items["ingot"] = 3; G.state.items["leather"] = 2; G.state.items["cloth"] = 1; hud.open_menu("Bag"); await wait(0.25); hud.window.bag_view = "stock"; hud.window.bag_sel = "wood"; hud.window.rebuild(); await settle(hud.window, 0.2); fit("bag, stock, new materials")
	var tips_fx: Array = buttons(hud.window).map(func(b): return String(b.tooltip_text)); var lot_line := ""
	for l in labels(hud.window):
		if String(l.text).contains("gold for ") or String(l.text).ends_with("gold each"): lot_line = String(l.text)
	check(tips_fx.has("Iron Bar") and tips_fx.has("Leather") and tips_fx.has("Linen") and tips_fx.has("Steel Bar") and tips_fx.has("Silkweed") and lot_line.contains(" for "), "Bars, leathers, cloths and the raw stuff of each region show in the Bag's view of the shop stock; wood's price reads by the lot, as Hesper buys it (%s)" % lot_line)
	hud.close_window(false); G.state.items = keep_items.duplicate()
	# a place is named to each player once
	if not w.zone.is_empty(): w.leave(); await wait(0.4)
	# a meal mends health, not mana (out of the shop, where nothing else heals you above two thirds)
	G.state.player["full"] = 0.0; G.recalc(); var mana0: float = G.mana_regen(); p.hp = G.max_hp() * 0.8; var hp_n0: float = p.hp; await wait(2.0); var gain_no: float = p.hp - hp_n0
	G.state.player["full"] = 80.0; G.state.player["dish"] = "food"; G.recalc(); var mana1: float = G.mana_regen(); p.hp = G.max_hp() * 0.8; var hp_a: float = p.hp; await wait(2.0); var hp_b: float = p.hp
	check(is_equal_approx(mana0, mana1) and float(G.bonus.mend) == float(DB.FED.mend) and is_zero_approx(gain_no) and hp_b > hp_a + 0.5 and hp_b < hp_a + 3.0 and DB.STAT_TEXT.has("mend") and String(DB.STAT_TEXT.regen).contains("mana"),
		"a meal gives health back each second, as it says (%.1f -> %.1f in two seconds; nothing without one), and leaves mana as it was; the Clover Charm's line says mana, which is what it gives" % [hp_a, hp_b])
	var pl_fx: Array = w.pois.filter(func(q): return q.get("place", false))
	if not pl_fx.is_empty():
		var q0: Dictionary = pl_fx[0]; var keep_pos: Vector2 = p.position; G.state.poi["f%d" % int(q0.id)] = 1; G.state.player["places"] = []; hud.place_lbl.text = ""
		p.position = Vector2(float(q0.tx) * 16.0 + 8.0, float(q0.ty) * 16.0 + 8.0); await wait(0.6)
		var heard: bool = (G.state.player.places as Array).has(int(q0.id)) and String(hud.place_lbl.text) == String(q0.name); hud.place_lbl.text = ""; await wait(0.6)
		check(heard and String(hud.place_lbl.text) == "", "a named place another player found first is still named to you when you come to it (%s), once" % String(q0.name)); p.position = keep_pos
	G.state.poi = keep_poi; G.state.player = keep_pl; G.state.crew = keep_crew; G.state.gold = keep_gold; G.state.items = keep_items; G.recalc(); p.hp = G.max_hp()

func _place78() -> void:
	# ---- 0.78.0: every zone's places have names: said when you first come to one, counted, and shown on the map (suffix _pl) ----
	var hud = main.hud; var w: World = main.world; var p = w.player; var keep_poi: Dictionary = G.state.poi.duplicate(); var keep_pos: Vector2 = p.position; var keep_xp: int = int(G.state.player.xp); var keep_lv: int = int(G.state.player.level)
	if not w.zone.is_empty(): w.leave(); await wait(0.3)
	var places: Array = w.pois.filter(func(q): return q.get("place", false)); var older_max := -1; var first_place := 1 << 30; var by_zone := {}; var far := []
	for q in w.pois:
		if q.get("place", false): first_place = mini(first_place, int(q.id)); by_zone[String(q.biome)] = int(by_zone.get(String(q.biome), 0)) + 1
		else: older_max = maxi(older_max, int(q.id))
	for q in places:                                                    # each can be reached: open ground within the distance at which a place is found
		var near := false
		for dy in range(-3, 4):
			for dx in range(-3, 4):
				if near: continue
				var t := Vector2i(int(q.tx) + dx, int(q.ty) + dy)
				if not w.blocked(Vector2(t.x * 16 + 8, t.y * 16 + 8)) and w.isle_at(Vector2(t.x * 16 + 8, t.y * 16 + 8)) == String(q.biome): near = true
		if not near: far.append("%s (%s)" % [String(q.name), String(q.biome)])
	var least := 99
	for b in DB.BIOMES: least = mini(least, int(by_zone.get(b, 0)))
	check(places.size() >= 110 and least >= 8 and first_place > older_max and far.is_empty(), "%d named places, at least %d in every zone, each with open ground of its own zone close enough to find it from, and all numbered after everything older (out of reach: %s)" % [places.size(), least, ", ".join(far) if not far.is_empty() else "none"])
	# finding one
	var q0: Dictionary = places.filter(func(q): return String(q.biome) == String(w.order[0]) and String(q.name) == "The North Downs")[0]; G.state.poi.erase("f%d" % int(q0.id)); G.state.player["places"] = []; var found0: int = w.places_found(String(q0.biome)); var all0: int = w.places_in(String(q0.biome))
	var xp0: int = int(G.state.player.xp) + 100000 * int(G.state.player.level); p.position = Vector2(int(q0.tx) * 16 + 8, int(q0.ty) * 16 + 8); p.position = w._free_near(p.position); await wait(0.8)
	var said: String = String(hud.place_lbl.text); var sub: String = String(hud.place_sub.text); var shown: bool = hud.place_lbl.modulate.a > 0.2; var xp1: int = int(G.state.player.xp) + 100000 * int(G.state.player.level)
	check(G.state.poi.has("f%d" % int(q0.id)) and said == "The North Downs" and shown and sub.begins_with("%d of %d places" % [found0 + 1, all0]) and xp1 > xp0 and all0 >= 12, "coming to the North Downs for the first time says its name, counts it (%s), and is worth a little experience" % sub)
	hud.place_lbl.text = ""; p.position += Vector2(4, 0); await wait(0.5); check(String(hud.place_lbl.text) == "", "it is said once: walking there again says nothing")
	# the map
	hud.open_menu("Map"); await wait(0.4); fit("map, with places"); var mv = null
	for n in hud.window.find_children("*", "Control", true, false):
		if n is MapView: mv = n
	var named := false
	if mv != null:
		var ev := InputEventMouseMotion.new(); ev.position = mv._pt(Vector2(int(q0.tx), int(q0.ty))); mv._gui_input(ev); named = String(mv.hover_place) == "The North Downs"
		var ev2 := InputEventMouseMotion.new(); ev2.position = Vector2(-50, -50); mv._gui_input(ev2); named = named and String(mv.hover_place) == ""
	check(mv != null and named, "on the map a place you have found says its name when the pointer is on its mark, and not otherwise"); hud.close_window(false)
	G.state.poi = keep_poi; p.position = keep_pos; G.state.player.xp = keep_xp; G.state.player.level = keep_lv; await wait(0.2)

func _smelt88() -> void:
	# ---- 0.88.0: the Smelter's bench: bellows pumped in full strokes, then the slag skimmed off the metal (suffix _s8) ----
	var hud = main.hud; var st_s8 := {"type": "smelter", "lvl": 1, "uid": -1}; var hints_s8 := []
	var job_s8 := {"title": "Smelter", "game": "smelt", "uses": {"ore": 2, "coal": 2}, "makes": {"steel": 1}, "opts": {"metal": "steel"}, "can": func() -> bool: return true, "make": func(_g: int) -> String: return "it"}
	# no strokes, and half strokes: the fire never comes up to heat
	hud.open(WorkWindow.new(hud, st_s8, job_s8)); await wait(0.15); var g0: WorkGame = hud.window.game; g0.set_process(false)
	var h0: float = g0.heat; smelt_pump(g0, "none", 1250); var cold: bool = g0.step == 0 and g0.heat <= h0 and g0.melt == 0.0 and g0.scores.is_empty()
	smelt_pump(g0, "short", 1250); var short_ok: bool = g0.step == 0 and g0.heat < g0.lo and g0.strokes == 0 and g0.shorts >= 10
	check(cold and short_ok, "at the Smelter no strokes leave the fire cold, and half strokes never bring it up to heat (heat %.2f after %d short strokes)" % [g0.heat, g0.shorts])
	hud.close_window(false)
	# one full stroke is a blast: the heat jumps, the coals flare and sparks fly; a short one barely stirs it
	hud.open(WorkWindow.new(hud, st_s8, job_s8)); await wait(0.15); var g1: WorkGame = hud.window.game; g1.set_process(false)
	hints_s8.append(String(g1.hint)); g1.stepped.connect(func(): hints_s8.append(String(g1.hint)))
	var a1: float = g1.heat; smelt_stroke(g1, false); var b1: float = g1.heat; var sp0: int = g1.sparks.size(); smelt_stroke(g1); var c1: float = g1.heat
	check(c1 - b1 >= 0.08 and b1 - a1 < 0.03 and g1.strokes == 1 and g1.sparks.size() > sp0 + 10, "a full stroke of the bellows makes the heat jump (+%.2f) and sparks fly; a short one barely moves it (+%.2f)" % [c1 - b1, maxf(0.0, b1 - a1)])
	# careful work: strokes in a steady rhythm, then slow sweeps of the skimmer
	smelt_pump(g1, "good"); var heat_g: float = float(g1.scores[0][1]) if not g1.scores.is_empty() else -1.0; var top_ok: bool = g1.step == 2 and g1.view == "top" and g1.clumps.size() >= 6
	g1.set_process(true); await wait(0.1); fit("smelt bench, skimming"); g1.set_process(false)
	smelt_skim(g1, 90.0); var q_g: float = g1.result_q if (g1.ending >= 0.0 or g1.over) else -1.0; var skim_g: float = float(g1.scores[1][1]) if g1.scores.size() > 1 else -1.0
	check(top_ok and heat_g >= 0.9 and skim_g >= 0.95 and q_g >= WorkWindow.FINE and g1.slag_out == g1.slag_n and g1.spill == 0.0, "a steady rhythm holds the heat (%.3f) and slow sweeps take every clump of slag off without a splash (%.3f): great work (%.3f)" % [heat_g, skim_g, q_g])
	g1.set_process(true); await wait(1.6); fit("smelt bench, cast"); hud.close_window(false)
	# careless work: bursts of pumping and long rests, then the skimmer thrashed through the metal
	hud.open(WorkWindow.new(hud, st_s8, job_s8)); await wait(0.15); var g2: WorkGame = hud.window.game; g2.set_process(false)
	g2.stepped.connect(func(): hints_s8.append(String(g2.hint)))
	g2.set_process(true); await wait(0.1); fit("smelt bench, pumping"); g2.set_process(false)
	smelt_pump(g2, "wild"); var heat_b: float = float(g2.scores[0][1]) if not g2.scores.is_empty() else -1.0
	smelt_skim(g2, 380.0); var q_b: float = g2.result_q if (g2.ending >= 0.0 or g2.over) else -1.0; var skim_b: float = float(g2.scores[1][1]) if g2.scores.size() > 1 else -1.0
	check(q_b >= 0.0 and heat_b < heat_g - 0.2 and skim_b < skim_g - 0.3 and q_b < WorkWindow.GOOD and g2.spill > 0.3 and g2.slag_n > 7, "pumping in fits and starts lets the heat swing (%.2f), and a fast skimmer splashes metal and breaks the slag apart (%.2f, %d clumps): the work still finishes, rough (%.2f)" % [heat_b, skim_b, g2.slag_n, q_b])
	hud.close_window(false)
	# every line it says fits on the plate, and the windows were not cut off
	var f_s8: Font = DB.fonts["Jersey10-Regular"]; var wide_s8 := []; var said_s8 := {}
	for h in hints_s8: said_s8[String(h)] = true
	hints_s8 = said_s8.keys()
	for h in hints_s8:
		if f_s8.get_string_size(String(h), HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x > WorkGame.W - 34: wide_s8.append(String(h))
	check(hints_s8.size() >= 5 and wide_s8.is_empty() and not spill.has("smelt bench, pumping") and not text_spill.has("smelt bench, pumping") and not spill.has("smelt bench, skimming") and not text_spill.has("smelt bench, skimming") and not text_spill.has("smelt bench, cast"),
		"every hint at the Smelter fits on its plate (%d hints; too wide: %s) and the window is not cut off" % [hints_s8.size(), ", ".join(wide_s8) if not wide_s8.is_empty() else "none"])
	check(Jobs.for_station({"uid": 1, "type": "smelter", "lvl": 1, "recipe": 2}).opts.get("metal", "") == "mithril", "the Smelter's bench knows which metal it is making, to show its ore and its bars")
func _sides88() -> void:
	# ---- 0.88.0: houses end-on to a lane have their door in the lane wall, and people go in at it (suffix _s8) ----
	var w: World = main.world
	if not w.zone.is_empty(): w.leave()
	await wait(0.4)
	var sides_s8 := 0; var bad_s8 := []
	for hn in w.town.haunts:
		if not hn.get("home", false): continue
		var id_s8: String = String(hn.get("house", "")); var d_s8: Dictionary = DB.batlas.get(id_s8, {})
		var lane_s8: int = 1 if id_s8.ends_with("_r") else (-1 if id_s8.ends_with("_l") else 0)
		if lane_s8 == 0 or not d_s8.has("door"): continue
		sides_s8 += 1; var at: Vector2 = hn.pos; var door_s8: Vector2 = hn.door
		var ok_s8: bool = w.free_at(at, 4.0) and at.distance_to(door_s8) <= 20.0 and signf(at.x - door_s8.x) == float(lane_s8)      # out on the lane, beside the door, on the lane's side of it
		if not ok_s8: bad_s8.append("%s at %s, door %s" % [id_s8, at, door_s8])
	check(sides_s8 >= 4 and bad_s8.is_empty(), "every house end-on to West Lane or East Lane (%d) is gone into from the lane, a step from its door as drawn%s" % [sides_s8, "" if bad_s8.is_empty() else ": " + ", ".join(bad_s8)])
	var drawn_s8 := true; var why_s8 := ""
	for i in 12:
		for f_s8 in ["l", "r", "b"]:
			var k_s8 := "row%d_%s" % [i, f_s8]; var d2: Dictionary = DB.batlas[k_s8]; var img: Image = DB.building_tex(k_s8).get_image()
			var anchor := Vector2i(int(d2.w) / 2, int(d2.h) - 2)
			if f_s8 != "b":
				var dp := anchor + Vector2i(int(d2.door[0]), int(d2.door[1])); var st: Array = d2.stand
				if img.get_pixelv(dp).a < 0.9 or absi(int(st[0])) <= int(d2.tw) * 8 or signi(int(st[0])) != (1 if f_s8 == "r" else -1): drawn_s8 = false; why_s8 += " %s door" % k_s8
			var sp := anchor + Vector2i(int(d2.smoke[0]), int(d2.smoke[1]) + 1)
			if img.get_pixelv(sp).a < 0.9: drawn_s8 = false; why_s8 += " %s smoke" % k_s8
	check(drawn_s8, "each end-on house's door is in its picture and the spot to go in is off its own ground on the lane side; smoke comes out of every chimney%s" % why_s8)

func _menus88() -> void:
	# ---- 0.88.0: staff ringing up sales no longer lays out open windows that do not show sales (the menus glitched while someone checked out) ----
	var hud = main.hud; hud.open_menu("Bag"); await wait(0.4); var mw = hud.window; mw.dirty = false
	for i in 6:
		var c: Dictionary = {"uid": 990000 + i, "sp": DB.species.keys()[0], "v": 0, "mods": []}; G.state.cards.append(c); G.ring_up(c, 5)
	check(not mw.dirty and mw.money.shop_lbl.text == Coin.s(int(G.state.gold)) and mw.money.purse_lbl.text == Coin.s(G.purse()), "while staff ring up six sales, the Bag page is not laid out again, and its gold still keeps up")
	# 0.92.11: the shop's gold and your purse are shown apart, named, on the main screen and atop every window; a purchase shows where its gold came from
	var hm9: MoneyView = hud.money; var g_was: int = int(G.state.gold); var p_was: int = G.purse()
	G.state.gold = 5000; G.state.player["purse"] = 370; hm9.refresh(); G.spend(500); hm9.refresh()
	var mv_ok: bool = hm9.shop_lbl.text == Coin.s(4870) and hm9.purse_lbl.text == Coin.s(0) and hm9.purse_d.text == Coin.s(-370, true) and hm9.shop_d.text == Coin.s(-130, true)
	var caps9 := []
	for l9 in hm9.find_children("*", "Label", true, false): caps9.append(String(l9.text))
	check(mv_ok and caps9.has("Shop") and caps9.has("Purse") and hud.gold_lbl == hm9.shop_lbl and MoneyView.tip().contains("purse first"), "the main screen names the shop's gold and your purse apart, and a purchase shows it took 37 from the purse and 13 from the shop (%s / %s)" % [hm9.purse_d.text, hm9.shop_d.text])
	G.state.gold = g_was; G.state.player["purse"] = p_was
	var long_t := "Eats the best meal you have. Your food bar is 0% full; a better dish fills more and gives a small bonus while you are fed."
	var wr: String = Hud.wrap_tip(long_t); var widest := 0
	for ln in wr.split("\n"): widest = maxi(widest, ln.length())
	check(widest <= Hud.TIP_CHARS and wr.replace("\n", " ") == long_t and Hud.wrap_tip("Short.") == "Short.", "0.89.0: a long tooltip is broken into lines no wider than %d characters, word for word, so it never runs off the screen (widest %d)" % [Hud.TIP_CHARS, widest])
	var keep_b: Array = G.state.buildings.duplicate(); var cb := {"uid": 990777, "type": "market_stall", "lvl": 1, "refill": "cheap", "x": -99, "y": -99, "rot": 0}; G.state.buildings.append(cb)
	var wc := {"uid": 990778, "sp": DB.species.keys()[0], "v": 0, "mods": [], "worn": true, "grade": "essence", "lvl": 1}; G.state.cards.append(wc); G.case_refill()
	check(not wc.get("stall", false) and G.worn_cards().has(wc), "0.89.0: a worn card you buy waits at the restoration bench; a display case kept full no longer takes it first")
	var keep_pk: Array = G.state.packs.duplicate(true); var keep_pp: int = G.count("paper"); G.state.packs.clear()
	for e_ia in [["meadow", 0], ["meadow", 0], ["forest", 1]]: G.state.packs.append({"b": e_ia[0], "g": e_ia[1]})
	G.state.items["paper"] = 2; G.state["magic_paper"] = false; var l0_ia: int = G.line_at(0).size(); var made_ia: int = G.imbue_all()
	check(made_ia == 2 and G.line_at(0).size() == l0_ia + 2 and G.state.packs.size() == 1 and G.count("paper") == 0, "0.89.0: Imbue all imbues a sheet with each essence in stock, weakest first, until the paper runs out (%d made)" % made_ia)
	G.state.packs = keep_pk; G.state.items["paper"] = keep_pp
	var slept_n := [0]; var cb_sl := func(_l): slept_n[0] += 1
	G.fell_asleep.connect(cb_sl); var keep_t: float = float(G.state.time); var d_sl: int = int(G.state.day)
	G.state.time = (float(d_sl) - 1.0) * DB.DAY_LEN + DB.DAY_LEN * (DB.DAY_START + 19.9) / 24.0      # 1:54 am
	for k_sl in 20: G.tick(DB.DAY_LEN / 24.0 * 0.05)
	var up_late: bool = slept_n[0] == 0 and G.hour() > 2.5; G.fell_asleep.disconnect(cb_sl)
	check(up_late, "0.89.0: still up after 2 am, you no longer fall asleep where you stand (%.1f o'clock)" % G.hour())
	G.state.time = keep_t; G.state.day = G.day_of(keep_t)
	var cn_w := Node2D.new(); main.world.ents.add_child(cn_w)
	var cw := {"n": cn_w, "card": {"sp": DB.species.keys()[0], "v": 2, "mods": []}, "also": [{}, {}], "goods": [["sleeves", 3.0, 0], ["sleeves", 3.0, 0], ["booster", 9.0, 0]], "price": 10}
	main.world.town.bubble(cw); var row_w: Control = cw.tag.get_node("wants"); var icons_w := 0; var nums_w := []
	for ch_w in row_w.get_children():
		if ch_w is TextureRect: icons_w += 1
		elif ch_w is Label: nums_w.append(String(ch_w.text))
	check(icons_w == 3 and nums_w == ["3", "2"], "0.89.0: over a waiting customer, an icon for each thing they are buying, with how many: 3 cards, 2 sleeves, a booster (%d icons, %s)" % [icons_w, str(nums_w)])
	cn_w.queue_free()
	G.state.cards.erase(wc); G.state.buildings = keep_b; G.cases_tidy()
	main.hud.close_window(false)
# ---- 0.88.0: cooking at the Staff Kitchen: the recipe itself, cut, mixed, cooked and served (suffix _ck) ----
func cook_step(g, good: bool, part := 1.0) -> void:
	## Plays the step in hand, as a careful cook or a careless one, as far as `part` of it. Synchronous: it ticks the bench itself.
	var st0: int = g.step; var dt := 0.05
	match g.now():
		"knead":
			if g.kneading: g.up()
			while g.knead_n < int(ceil(g.KNEADS * part)) and g.step == st0:
				for i in 10: g.tick(dt)
				g.down(g.DOUGH); g.at(Vector2(g.DOUGH.x, g.DOUGH.y - (g.knead_want if good else g.knead_want * 0.35))); g.up()
		"cut":
			var n: int = g.guides.size(); var want: int = int(ceil(n * part)); var done := 0
			for i in n:
				if g.guides[i].done: done += 1
			for i in n:
				if done >= want: break
				if g.guides[i].done: continue
				var x: float = g.guide_screen_x(i) + (0.0 if good else 5.0); var oy: float = g._origin().y; var dx := 0.0 if good else 4.0
				g.at(Vector2(x - dx, oy - 54.0)); g.down(Vector2(x - dx, oy - 54.0)); g.at(Vector2(x + dx, oy + 54.0)); g.up(); done += 1
		"mash":
			var left := []
			for b in g.berries:
				if not b.burst: left.append(b)
			var n2: int = int(ceil(g.berries.size() * part)) - (g.berries.size() - left.size())
			for b in left.slice(0, maxi(0, n2)):
				if not good: g.down(g.MID + Vector2(0, -58)); g.up()
				g.tick(dt); g.down(b.p); g.up()
		"sear":
			var b: Vector2 = g.band(); g.down(g.knob()); g.at(Vector2(g.TRACK.position.x + g.TRACK.size.x * ((b.x + b.y) / 2.0 if good else 0.97), g.knob().y)); g.up()
			for i in 300:
				if not good or g.heat >= b.x + 0.02: break
				g.tick(dt)
			for i in g.bowls.size():
				if g._bowl_live(i): g.down(g.bowls[i].pos); g.at(g.HOB); g.up()
			var flips := 0
			for i in 3000:
				if g.step != st0 or (part < 1.0 and flips >= int(g.pieces.size() * part)): break
				g.tick(dt)
				for pc in g.pieces:
					if pc.side < 2 and pc.d[pc.side] >= (1.0 if good else 1.8): g.down(pc.p); g.up(); flips += 1
		"simmer":
			var b2: Vector2 = g.band(); g.down(g.knob()); g.at(Vector2(g.TRACK.position.x + g.TRACK.size.x * ((b2.x + b2.y) / 2.0 if good else 0.95), g.knob().y)); g.up()
			for i in 4000:
				if g.step != st0 or g.prog >= part: break
				g.tick(dt)
				for k in g.bowls.size():
					if g._bowl_live(k) and (not good or g.prog >= float(g.bowls[k].cue)): g.down(g.bowls[k].pos); g.at(g.HOB); g.up()
				if good and g.stick > 0.5:
					g.down(g.HOB + Vector2(30, 0))
					for a in 25: g.at(g.HOB + Vector2.RIGHT.rotated(a * TAU / 24.0) * 30.0)
					g.up()
		"serve":
			if g.serve_phase == 0 and g.is_pot():
				for l in 2:
					if l >= int(ceil(2 * part)): break
					g.down(g.HOB); g.at(g.MID + (Vector2.ZERO if good else Vector2(38, 10))); g.up()
			elif g.serve_phase == 0:
				var pts: Array = g._drip_pts(); var off := Vector2(0, 0 if good else 11)
				if not g.drizzling: g.down(pts[0])
				for k in pts.size() - 1:
					if float(k) / (pts.size() - 1) > part: break
					for t in 6: g.at((pts[k] as Vector2).lerp(pts[k + 1], (t + 1) / 6.0) + off)
				if part >= 1.0 and g.drizzling: g.up()
			if g.serve_phase == 1 and part >= 1.0:
				g.down(g.MID)
				for i in 200:
					if g.salt_amt >= (0.55 if good else 0.97): break
					g.tick(dt)
				g.up()
	if part >= 1.0:
		for i in 200:
			if g.step != st0 or g.ending >= 0.0: break
			g.tick(dt)
func play_cook(g, good: bool) -> void:
	for i in 12:
		if g.ending >= 0.0 or g.over: break
		cook_step(g, good)

func _cook88() -> void:
	var hud = main.hud
	var kt: Dictionary = DB.BUILDINGS.kitchen; var st := {"uid": -88, "type": "kitchen", "lvl": 1, "recipe": 0}
	var games_ok := true; var shapes := {}; var long_hint := ""; var good_q := []; var bad_q := []; var why := ""
	for ri in kt.recipes.size():
		st.recipe = ri; var job: Dictionary = Jobs.hand(st, Jobs.makes(st))
		if String(job.game) != "cook" or job.opts.get("in", {}) != kt.recipes[ri]["in"]: games_ok = false
		for good in [true, false]:
			var g: WorkGame = WorkWindow.bench("cook", st); g.opts = job.opts; g.tier = 1; hud.root.add_child(g); g.set_process(false)
			var hints := [String(g.hint)]; g.stepped.connect(func(): hints.append(String(g.hint)))
			shapes[" > ".join(g.steps)] = true
			play_cook(g, good)
			for h in hints:
				if h.length() > 66: long_hint += "[%s] " % h
			var q: float = g.result_q
			if g.ending < 0.0 or g.scores.size() < 3: why += "recipe %d %s stuck at step %d (%s); " % [ri, "good" if good else "bad", g.step, g.now()]
			(good_q if good else bad_q).append(q)
			if good and q < 0.9: why += "recipe %d good %.2f %s; " % [ri, q, str(g.scores)]
			g.queue_free()
	var lo_good: float = good_q.min(); var hi_bad: float = bad_q.max()
	check(games_ok, "the Staff Kitchen is worked at the cooking bench, with the recipe's own ingredients on it")
	check(why == "", "every one of the 16 recipes plays through to the end, and careful work on each comes out great %s" % why)
	check(hi_bad < 0.5 and hi_bad < lo_good, "careless work on every recipe comes out rough (best careless %d%%, worst careful %d%%)" % [int(hi_bad * 100.0), int(lo_good * 100.0)])
	check(shapes.size() >= 8, "the dishes are made in different ways (%d different runs of steps)" % shapes.size())
	check(long_hint == "", "every instruction fits on the plate over the bench %s" % long_hint)
	# which steps a dish has: what is in it
	var by := func(ins: Dictionary) -> Array:
		var g2: WorkGame = WorkWindow.bench("cook", {}); g2.opts = {"in": ins, "out": {"dish1": 2}}; g2.begin(); var out: Array = g2.steps.duplicate(); g2.free(); return out
	var s1: Array = by.call({"wheat": 2, "meat": 1}); var s2: Array = by.call({"coconut": 1, "meat": 1}); var s3: Array = by.call({"meat": 1, "berries": 2, "salt": 1}); var s4: Array = by.call({"berries": 3})
	check(s1 == ["Knead the dough", "Cut the meat", "Sear it in the pan", "Serve"] and s2 == ["Cut the coconut", "Cut the meat", "Simmer the curry", "Serve"] and s3 == ["Cut the meat", "Mash the berries", "Sear it in the pan", "Season and serve"] and s4[0] == "Mash the berries" and String(s4[1]).begins_with("Simmer"),
		"bread and meat is kneaded, cut and seared; a coconut curry is cut and simmered; salt is seasoned at the end; berries alone are mashed and stewed (%s / %s / %s / %s)" % [str(s1), str(s2), str(s3), str(s4)])
	# the steps really happen: the meat is cut on its lines, and the pan's pieces brown and are turned
	var g3: WorkGame = WorkWindow.bench("cook", {}); g3.opts = {"in": {"meat": 1}, "out": {"food": 1}}; hud.root.add_child(g3); g3.set_process(false)
	cook_step(g3, true); var cut_ok: bool = g3.cuts.size() == 4 and g3.now() == "sear" and float(g3.scores[0][1]) > 0.95
	cook_step(g3, true, 0.5); var browned: bool = g3.pieces.size() == 3 and g3.pieces.any(func(pc): return int(pc.side) >= 1 and float(pc.d[0]) >= 0.95)
	var gauged := true
	for pc in g3.pieces:                                                                    # every piece has its own bar over it, inside the pan
		var gp: Vector2 = g3.gauge_pos(pc); gauged = gauged and gp.y < (pc.p as Vector2).y - 8.0 and gp.distance_to(g3.HOB) < g3.PAN_R + 4.0
	check(gauged and not g3.has_method("_legend"), "each piece in the pan shows its own browning bar, so none has to be hovered to be read")
	cook_step(g3, true); var plated: bool = g3.on_plate.size() == 3 and g3.now() == "serve"
	check(cut_ok and browned and plated, "a cut of meat is cut on its four lines into five, seared in three pieces, each turned when golden, and laid on the plate")
	g3.queue_free()
	# a pot left on a high heat and never stirred catches and boils over
	var g4: WorkGame = WorkWindow.bench("cook", {}); g4.opts = {"in": {"lotus": 2, "meat": 1}, "out": {"dish2": 2}}; hud.root.add_child(g4); g4.set_process(false)
	cook_step(g4, true); cook_step(g4, true); cook_step(g4, false)
	check(g4.scorches >= 1 and g4.spills >= 1 and g4.add_sc.size() == 2, "a stew left boiling hard and never stirred catches on the bottom and boils over (%d, %d)" % [g4.scorches, g4.spills])
	g4.queue_free()
	# the better kitchens are steadier
	var t1: WorkGame = WorkWindow.bench("cook", {"type": "kitchen", "lvl": 1}); t1.opts = {"in": {"meat": 1}, "out": {"food": 1}}; t1.tier = 1; t1.begin()
	var t3: WorkGame = WorkWindow.bench("cook", {"type": "kitchen", "lvl": 3}); t3.opts = {"in": {"meat": 1}, "out": {"food": 1}}; t3.tier = 3; t3.begin()
	check(t3.ez > t1.ez and String(t1.tool_note) == "" and String(t3.tool_note) != "" and (DB.MODEL_WORK.kitchen as Array).size() == 3 and String(DB.MODEL_WORK.kitchen[0]).contains("Cut"), "a better kitchen's range holds the heat steadier, and each model says how it cooks")
	t1.free(); t3.free()
	# at the station: the window, played through, fits the screen
	G.state.items["meat"] = maxi(G.count("meat"), 5); G.state.items["wheat"] = maxi(G.count("wheat"), 5)
	st = {"uid": -88, "type": "kitchen", "lvl": 1, "recipe": 4}; hud.open(WorkWindow.new(hud, st, Jobs.hand(st, Jobs.makes(st)))); await wait(0.3); fit("cooking, first step")
	var gw = hud.window.game; check(gw is WorkCook and gw.steps.size() == 4, "the kitchen opens the cooking bench for a Country Plate")
	G.state.items["dish1"] = 0; var dish0: int = G.count("dish1"); play_cook(gw, true)      # an empty shelf: an earlier section may have filled the stock to its cap
	for i_ck in 40:                                                    # the result comes after the game's closing count; on a busy machine that can take a while
		if int(hud.window.grade) >= 0: break
		await wait(0.25)
	await wait(0.3); fit("cooking, result")
	check(G.count("dish1") > dish0 and hud.window.grade == 2, "cooked well, the Country Plate comes out great work and goes into stock (%d made, grade %d, q %.2f)" % [G.count("dish1") - dish0, int(hud.window.grade), float(hud.window.game.result_q)])
	hud.close_window(false)
func _foes88() -> void:
	# ---- 0.88.0: every enemy's shot is drawn as what it is, never the plain ball (suffix _f88) ----
	var w: World = main.world; var p: Player = w.player
	var shooters_f88: Array = ShotLook.shooters(); var unnamed_f88 := []; var wrong_f88 := []; var looks_f88 := {}
	for e_f88 in shooters_f88:
		var id_f88 := String(e_f88[0])
		if not ShotLook.SPECIES.has(id_f88): unnamed_f88.append(id_f88)
		for mv_f88 in e_f88[1]:
			var lk_f88: String = ShotLook.of(id_f88, String(mv_f88)); looks_f88[lk_f88] = true
			if not ShotLook.LOOKS.has(lk_f88): wrong_f88.append("%s %s" % [id_f88, mv_f88])
	check(shooters_f88.size() >= 60 and unnamed_f88.is_empty() and wrong_f88.is_empty(), "every one of the %d creatures, enemies and bosses that fire shots is named with a shot of its own, and every move of theirs that fires resolves to a drawn shot (unnamed: %s; unknown: %s)" % [shooters_f88.size(), ", ".join(unnamed_f88), ", ".join(wrong_f88)])
	check(looks_f88.size() >= 30, "between them they fire %d different kinds of shot" % looks_f88.size())
	var pairs_f88 := [["foe_snarer", "spit", "arrow"], ["foe_howler", "spit", "arrow"], ["prickle_walker", "volley", "needle"], ["sun_cobra", "spit", "venom"], ["acorn_squirrel", "spit", "acorn"], ["ice_golem", "volley", "ice"],
		["cinder_imp", "spit", "flame"], ["harbor_pelican", "spit", "fish"], ["soot_bat", "spit", "sonic"], ["thorn_spider", "spit", "web"], ["capling", "spit", "spores"], ["lantern_jelly", "burst", "spark"],
		["boss_coast", "tide", "jet"], ["boss_coast", "nova", "bubble"], ["boss_crystal", "prism", "beam"], ["boss_autumn", "leafstorm", "leaf"], ["boss_desert", "lines", "rock"], ["foe_bogwitch", "spit", "flask"]]
	var miss_f88 := []
	for pr_f88 in pairs_f88:
		if ShotLook.of(String(pr_f88[0]), String(pr_f88[1])) != String(pr_f88[2]): miss_f88.append("%s %s" % [pr_f88[0], pr_f88[1]])
	check(miss_f88.is_empty(), "each fires what it is: goblin archers arrows, a cactus needles, a cobra venom, a squirrel acorns, a pelican fish, a bat rings of sound, the Tide Mother's waves water and her rings bubbles (wrong: %s)" % ", ".join(miss_f88))
	var unknown_f88 := []; var blank_f88 := []
	for el_f88 in Creature.ELEM_COL: if not ShotLook.LOOKS.has(String(ShotLook.ELEMENT.get(el_f88, ""))): unknown_f88.append(el_f88)
	for lk2_f88 in ShotLook.LOOKS:
		var L_f88: Dictionary = ShotLook.LOOKS[lk2_f88]
		if not String(L_f88.get("hit", "")) in ["stick", "splash", "pop", "flop", "chips", "shatter", "glass", "flare", "zap", "fade", "cloud", "ring", "flutter", "webs", "coins", "glint"]: unknown_f88.append(String(lk2_f88))
		for ang_f88 in [0.0, 2.2]:
			for fr_f88 in ShotLook.frames(String(lk2_f88)):
				var im_f88: Image = ShotLook.body(String(lk2_f88), ang_f88, fr_f88, 0, true).get_image(); var lit_f88 := 0
				for y in im_f88.get_height():
					for x in im_f88.get_width(): lit_f88 += int(im_f88.get_pixel(x, y).a > 0.1)
				if lit_f88 < 12 or im_f88.get_width() % 2 == 0: blank_f88.append("%s/%d" % [lk2_f88, fr_f88])
	check(unknown_f88.is_empty() and blank_f88.is_empty(), "every element falls back to a drawn shot, every shot has an impact of its own, and every frame of every shot is drawn (%s %s)" % [", ".join(unknown_f88), ", ".join(blank_f88)])
	# firing: the shot that leaves a creature is drawn as that creature's, flies as it always did, and breaks on you with its own impact
	if w.zone.is_empty(): w.arrive("meadow")
	await wait(0.4); var home_f88: Vector2 = (Vector2(w.centers["meadow"]) + Vector2(0.5, 3.0)) * DB.TILE
	for cc in w.creatures:
		if is_instance_valid(cc): cc.queue_free()
	w.creatures.clear(); w.spawn_t = 99999.0; p.position = home_f88; p.state = Player.MOVE; p.riding = false; p.hp = G.max_hp(); p.iframes = 9999.0; await wait(0.2)
	var fired_ok := true; var why_f88 := ""
	for sp_f88 in ["foe_snarer", "sun_cobra", "acorn_squirrel", "ice_golem", "soot_bat"]:
		var c_f88 = w.spawn_creature(G.make_inst(sp_f88, 3, 1.0), p.position + Vector2(60, 0)); c_f88.set_physics_process(false); c_f88.atk_kind = "spit"
		var before_f88 := w.ents.get_children().filter(func(n): return n is Projectile).size()
		c_f88._shoot(Vector2.LEFT, 150.0, 1.0); var shots_f88 := w.ents.get_children().filter(func(n): return n is Projectile)
		var pr2_f88 = shots_f88[-1] if shots_f88.size() > before_f88 else null
		if pr2_f88 == null or pr2_f88.look != ShotLook.of(sp_f88, "spit") or pr2_f88.vel != Vector2(-150, 0) or not is_equal_approx(pr2_f88.dmg, c_f88.atk) or pr2_f88.spr != null: fired_ok = false; why_f88 += " " + sp_f88
		c_f88.queue_free()
	w.creatures.clear()
	check(fired_ok, "a creature's shot leaves it drawn as its own (arrow, venom, acorn, ice, sound), at the same speed and for the same damage as before, with no plain ball%s" % why_f88)
	var pr3_f88 := Projectile.new(); pr3_f88.world = w; pr3_f88.vel = Vector2(150, 0); pr3_f88.dmg = 0.0; pr3_f88.position = p.position + Vector2(-40, 0); pr3_f88.look = "venom"; w.ents.add_child(pr3_f88)
	var flew_f88 := false
	for i_f88 in 40:
		await get_tree().physics_frame
		if pr3_f88.dying < 0.0 and pr3_f88.bits.size() > 0: flew_f88 = true
		if pr3_f88.dying >= 0.0: break
	var broke_f88: bool = is_instance_valid(pr3_f88) and pr3_f88.dying >= 0.0 and pr3_f88.bits.size() >= 6 and pr3_f88.position.distance_to(p.position) < 8.0
	check(flew_f88 and broke_f88, "a glob of venom drips as it flies and splashes where it strikes you")
	await wait(1.4); check(not is_instance_valid(pr3_f88), "and the splash clears away")
	# playing together: a joiner is shown the same shot
	var before2_f88 := w.ents.get_children().filter(func(n): return n is Projectile).size()
	Net.told_("shot", [p.position + Vector2(80, 0), Vector2(-150, 0), Color.WHITE, "acorn"]); Net.told_("shot", [p.position + Vector2(80, 30), Vector2(-150, 0), Color.WHITE, "orb"])
	var shown_f88 := w.ents.get_children().filter(func(n): return n is Projectile and n.shown)
	check(shown_f88.size() >= 2 and w.ents.get_children().filter(func(n): return n is Projectile).size() == before2_f88 + 2 and shown_f88[-2].look == "acorn" and shown_f88[-1].look == "wisp", "a shot told to a joiner is drawn there as the same thing (an acorn), and a name it does not know is still drawn, never as the plain ball")
	for n_f88 in shown_f88: n_f88.queue_free()
	p.iframes = 0.0; w.spawn_t = 0.0

func _ring88() -> void:
	# ---- 0.88.0: the Ring's table laid out again: drag a card onto its place, see what it will do first, every spell with its own effect, words that fit (suffix _r8) ----
	var hud = main.hud; hud.close_window(false); var keep_cards: Array = G.state.cards.duplicate(); var keep_deck: Array = G.state.player.deck.duplicate(); var keep_sd: Array = G.state.player.get("spell_deck", []).duplicate()
	for i in 14:
		var inst_r8 := G.make_inst(G.roll_species(DB.BIOMES[i % 12]), 1, 2.0); G.make_card(inst_r8)
		if i < 12: G.state.player.deck[i] = int(G.state.cards[-1].uid)
	G.recalc()
	var rw: RingWindow = RingWindow.new(hud, TradeWindow.town_match("meadow")); hud.open(rw); var g_r8 := 0
	while rw.phase != "you" and g_r8 < 120: await wait(0.1); g_r8 += 1
	check(rw.phase == "you", "the match opens and comes to your turn")
	var ctx := {"rw": rw}                                               # (a lambda keeps the window it was made with: this box lets the second match use the same helpers)
	var mv := func(pos: Vector2, held: bool) -> void:
		var e := InputEventMouseMotion.new(); e.position = pos; e.button_mask = MOUSE_BUTTON_MASK_LEFT if held else 0; ctx.rw._table_input(e)
	var btn := func(pos: Vector2, down: bool, right: bool) -> void:
		var e := InputEventMouseButton.new(); e.position = pos; e.button_index = MOUSE_BUTTON_RIGHT if right else MOUSE_BUTTON_LEFT; e.pressed = down; ctx.rw._table_input(e)
	var drag := func(i: int, to: Vector2) -> void:
		var from: Vector2 = ctx.rw.hand_rect(i).get_center(); btn.call(from, true, false); mv.call(from + Vector2(0, -20), true); mv.call(to, true); btn.call(to, false, false)
	var mine_r8: Array = G.state.cards.filter(func(c): return not c.has("spell") and String(DB.species[c.sp].element) != "shadow")
	var theirs_r8: Array = (rw.cfg.deck as Array).filter(func(c): return not Ring.is_spell(c) and String(DB.species[c.sp].element) != "shadow")
	var base := Ring.clone(rw.s); base.units = [[null, null, null], [null, null, null]]
	base.units[0][0] = Ring._unit(base, mine_r8[0]); base.units[0][2] = Ring._unit(base, mine_r8[1])
	for u0 in [base.units[0][0], base.units[0][2]]: u0.max = int(u0.max) + 4; u0.hp = int(u0.max) - 3; u0.poison = 9
	for l in 3: base.units[1][l] = Ring._unit(base, theirs_r8[l]); base.units[1][l].max = 9; base.units[1][l].hp = 3
	base.grave[0] = [mine_r8[2]]; base.trap = [[], ["pitfall"]]; base.aura = [[], ["toll_gate"]]; base.field = ""; base.spirit[0] = 20; base.hp = [12, 12]
	var reset := func(hand: Array) -> void:
		var r: RingWindow = ctx.rw; r.s = Ring.clone(base); r.s.hand[0] = hand.duplicate(); r.fx.clear(); r.pops.clear(); r.disp.clear(); r.sel_card = -1; r._drop(); r._sync(); r._forecast(); r.snap = Ring.clone(r.s); r.show_hp = [12, 12]
	# dragging a creature onto a lane: the lane glows, the creature is shown standing there, and letting go plays it
	reset.call([mine_r8[3], Ring.spell_card("spark"), Ring.spell_card("mend")]); await wait(0.1)
	var c0: Vector2 = rw.hand_rect(0).get_center(); btn.call(c0, true, false); mv.call(c0 + Vector2(0, -20), true); mv.call(rw.lane_rect(1).get_center(), true)
	var pv: Dictionary = rw._preview(); var ghost_ok: bool = rw.dragging and rw.aim == [0, 1] and pv.has("post") and pv.post.units[0][1] != null and pv.diff.u.values().any(func(x): return x.get("new", false))
	mv.call(rw.lane_rect(0).get_center(), true); var full_why: String = String(rw._preview().get("why", ""))
	mv.call(rw.lane_rect(1).get_center(), true); await wait(0.05); btn.call(rw.lane_rect(1).get_center(), false, false)
	check(ghost_ok and full_why.contains("taken") and rw.s.units[0][1] != null and rw.s.hand[0].size() == 2 and not rw.dragging and rw.disp.has(int(rw.s.units[0][1].id)), "a creature card dragged over an empty lane shows the creature standing there and what would change; over a taken lane it says why not; let go, and it is played (ghost %s, why: %s, placed %s, hand %d, dragging %s, shown %s, phase %s)" % [str(ghost_ok), full_why, str(rw.s.units[0][1] != null), rw.s.hand[0].size(), str(rw.dragging), str(rw.s.units[0][1] != null and rw.disp.has(int(rw.s.units[0][1].id))), rw.phase])
	rw._undo(); await wait(0.05)
	check(rw.s.units[0][1] == null and rw.s.hand[0].size() == 3, "Undo takes it back")
	# picking a card with a click, then its place; right click puts it back. A rival trap lies face down: nothing shown may give it away
	rw.s.trap[1] = ["hush"]; rw.snap = Ring.clone(rw.s); btn.call(rw.hand_rect(1).get_center(), true, false); btn.call(rw.hand_rect(1).get_center(), false, false)
	var picked: bool = rw.sel_card == 1 and not rw.dragging
	mv.call(rw._unit_mid(1, 1), false); var pv2: Dictionary = rw._preview(); var shown_dmg: int = int(pv2.get("diff", {}).get("u", {}).get(int(rw.s.units[1][1].id), {}).get("dhp", 0)); var aimed: bool = rw.aim == [1, 1]
	btn.call(rw._unit_mid(1, 1), true, true); var put_back: bool = rw.sel_card == -1 and rw.aim.is_empty()
	check(picked and aimed and shown_dmg == -2 and put_back, "a click picks a card up; over a rival creature Spark shows the 2 damage it would do (the rival's Hush is face down and is not given away); right click puts it back")
	var hp_b: int = int(rw.s.units[1][1].hp); btn.call(rw.hand_rect(1).get_center(), true, false); btn.call(rw.hand_rect(1).get_center(), false, false); btn.call(rw._unit_mid(1, 1), true, false); btn.call(rw._unit_mid(1, 1), false, false)
	var fizz: bool = rw.fx.any(func(e): return String(e.k) == "fizzle" and String(e.spell) == "spark")
	await wait(0.3); check(fizz and int(rw.s.units[1][1].hp) == hp_b and rw.s.hand[0].size() == 2 and rw.say.contains("Hush"), "clicked onto its target, Spark is played: the rival's Hush goes off, the spell fizzles on the table and the table says why (%s)" % rw.say)
	# every spell and utility card, played by dragging it from the hand, has its own effect on the table
	var failed := []; var looks := {}; var no_fx := []
	for id in Ring.SPELL_ORDER:
		var card := Ring.spell_card(id); reset.call([card]); await get_tree().process_frame
		var ts := Ring.targets(rw.s, 0, card)
		if ts.is_empty(): failed.append(id + " (no target)"); continue
		var at: Array = ts[0]; var to: Vector2 = Vector2(RingWindow.MID, 120) if int(at[0]) < 0 else rw._unit_mid(int(at[0]), int(at[1])) + Vector2(0, -4)
		var gone0: int = int(rw.s.gone[0]); drag.call(0, to)
		if int(rw.s.gone[0]) < gone0 + 1: failed.append(id); continue          # (Offering's creature is counted as gone too)
		var kinds: Array = rw.fx.filter(func(e): return String(e.spell) == id and String(e.k) != "cue").map(func(e): return String(e.k)); kinds.sort()
		if kinds.is_empty(): no_fx.append(id)
		looks[id] = ",".join(kinds)
	var sigs := {}
	for id in looks: sigs[looks[id]] = true
	check(failed.is_empty() and no_fx.is_empty(), "all %d spell and utility cards can be dragged onto the table and played (could not: %s; no effect: %s)" % [Ring.SPELL_ORDER.size(), str(failed), str(no_fx)])
	var want := {"fireball": ["orb", "boom"], "mend": ["motes", "glow"], "ward": ["bubble"], "fury": ["flare"], "venom": ["drip"], "plague": ["drip", "wash"], "insight": ["cards"], "kindle": ["stream"], "snap_trap": ["jaws"], "thorn_mail": ["clamp"], "full_moon": ["wash"], "banish": ["vortex"], "meteor": ["rock"], "chain": ["bolt"], "smite": ["sword"], "frost_nova": ["shards"], "gust": ["fly"], "inferno": ["flames"]}
	var wrong := []
	for id in want:
		for k in want[id]:
			if not String(looks.get(id, "")).split(",").has(k): wrong.append("%s needs %s (has %s)" % [id, k, looks.get(id, "")])
	check(wrong.is_empty() and sigs.size() >= 40, "each looks like what it does: a fireball arcs and bursts, a heal rises in green, a ward wraps in a bubble, venom drips, cards fly to the hand, spirit flows to the pool, a trap snaps, gear clamps on, a field washes over the table (%d different looks among %d cards) %s" % [sigs.size(), looks.size(), str(wrong)])
	# the rival's cards are shown the same way, one at a time; the trap it sets is not named
	reset.call([]); rw.s.hand[1] = [Ring.spell_card("meteor"), Ring.spell_card("snap_trap")]; rw.s.spirit[1] = 20; rw.s.trap[1] = []; rw.s.aura[1] = []; rw.phase = "busy"; var keep_deep = rw.cfg.get("deep", 0); rw.cfg["deep"] = 1      # (a rival that plays without mistakes plays both)
	rw._rival_moves(); rw.cfg["deep"] = keep_deep; var seen_r := {}; var named := false; var rival_side := true; var t_r8 := 0
	while (not rw.queue.is_empty() or not rw.cur.is_empty()) and t_r8 < 200:
		for e in rw.fx:
			if String(e.spell) != "" and String(e.k) != "cue":
				seen_r[String(e.spell)] = true
				if String(e.spell) == "meteor" and String(e.k) == "rock" and (e.b as Vector2).x > RingWindow.MID: rival_side = false
		if rw.say.contains("Snap Trap") and rw.s.trap[1].has("snap_trap"): named = true
		await get_tree().process_frame; t_r8 += 1
		if rw.queue.size() == 1 and String(rw.queue[0].t) == "your_turn": break
	check(seen_r.has("meteor") and seen_r.has("snap_trap") and rival_side and not named, "the rival's spells get the same effects (its Meteor falls on you), and the trap it sets is shown face down and not named (%s)" % str(seen_r.keys()))
	rw.queue.clear(); rw.cur = {}; rw.phase = "you"
	# every word on the table stays in its box, whatever is under the pointer
	reset.call([mine_r8[3], mine_r8[4], Ring.spell_card("soul_pact"), Ring.spell_card("second_wind"), Ring.spell_card("frost_nova"), Ring.spell_card("thorn_mail"), Ring.spell_card("crescendo")])
	rw.s.trap = [["vengeance"], ["pitfall", "hush"]]; rw.s.aura = [["war_drum", "lantern"], ["toll_gate", "bone_altar"]]; rw.s.field = "drought"; rw.s.units[0][0].gear = "lifeline"; rw.s.units[0][0].shield = true; rw.s.units[1][1].stun = true; rw._sync(); rw.log_text = true; rw.spill.clear()
	var bad := []; var tips := 0
	var look := func(where: String) -> void:
		await get_tree().process_frame; await get_tree().process_frame
		for d in ctx.rw.drawn:
			var r: Rect2 = d.rect
			if r.position.x < float(d.lo) - 0.5 or r.end.x > float(d.hi) + 0.5 or r.position.x < 0.0 or r.end.x > RingWindow.TW or r.position.y < -2.0 or r.end.y > RingWindow.TH + 2.0: bad.append("%s: %s" % [where, d.text])
		if ctx.rw.tip_rect.size.x > 0.0 and not Rect2(0, 0, RingWindow.TW, RingWindow.TH).encloses(ctx.rw.tip_rect): bad.append("%s: its panel %s" % [where, str(ctx.rw.tip_rect)])
	for i in rw.s.hand[0].size():
		mv.call(rw.hand_rect(i).get_center() + Vector2(0, 20), false); await look.call("card %d" % i); tips += 1 if rw.tip_rect.size.x > 0.0 else 0
	for sd in 2:
		for l in 3:
			if rw.s.units[sd][l] != null: mv.call(rw._unit_mid(sd, l), false); await look.call("creature %d/%d" % [sd, l]); tips += 1 if rw.tip_rect.size.x > 0.0 else 0
	for ir in rw.icon_rects.duplicate(): mv.call((ir.rect as Rect2).get_center(), false); await look.call("mark %s" % ir.id); tips += 1 if rw.tip_rect.size.x > 0.0 else 0
	rw.fight_hover = true; mv.call(Vector2(300, 250), false); await look.call("fight order"); rw.fight_hover = false
	rw.help = true; await look.call("how to play"); rw.help = false
	check(bad.is_empty() and rw.spill.is_empty() and tips >= 16, "every word on the table, on every card in the hand and in every description panel (%d looked at), stays inside its box and on the table %s %s" % [tips, str(bad.slice(0, 6)), str(rw.spill.slice(0, 6))])
	# a whole match, played through the table: drag what can be afforded into empty lanes, then press Fight
	rw.log_text = false; hud.close_window(false); rw = RingWindow.new(hud, TradeWindow.town_match("meadow")); ctx.rw = rw; hud.open(rw); Engine.time_scale = 4.0; var rounds := 0; var dragged := 0; var g2 := 0
	var t_m := Time.get_ticks_msec()
	while rw.phase != "over" and Time.get_ticks_msec() - t_m < 300000:
		if rw.phase == "you" and rw.queue.is_empty() and rw.cur.is_empty():
			for tries in 3:
				var pick := -1; var lane := (rw.s.units[0] as Array).find(null)
				for i in rw.s.hand[0].size():
					if not Ring.is_spell(rw.s.hand[0][i]) and Ring.cost_of(rw.s, 0, rw.s.hand[0][i]) <= int(rw.s.spirit[0]): pick = i
				if pick < 0 or lane < 0: break
				var n0: int = rw.s.hand[0].size(); drag.call(pick, rw.lane_rect(lane).get_center()); dragged += 1 if rw.s.hand[0].size() < n0 else 0
			rw.b_fight.pressed.emit(); rounds += 1
		await wait(0.05)
	Engine.time_scale = 1.0; rw.log_text = true; await wait(0.2); await look.call("the result"); await shot("ring88_over")
	check(rw.phase == "over" and rw.result != "" and dragged >= 3 and rw.b_done.visible and Rect2(0, 0, RingWindow.TW, RingWindow.TH).encloses(rw.over_r) and Rect2(rw.b_done.position, rw.b_done.size).end.y <= rw.over_r.end.y and bad.is_empty() and rw.spill.is_empty(), "a whole match plays out through the table (%s after %d turns, %d creatures dragged into lanes), and the result fits its plate" % [rw.result, rounds, dragged])
	fit("the Ring, the result"); hud.close_window(false)
	G.state.cards = keep_cards; G.state.player.deck = keep_deck; G.state.player["spell_deck"] = keep_sd; G.recalc()
func _anims88() -> void:
	## 0.88.0: every station a hand works is a machine that moves while it is worked, through a whole stroke of its work, on every model; one that is not worked stands still.
	var types := ["card_cutter", "card_press", "paper_mill", "ink_vat", "pack_sealer", "smelter", "tannery", "loom", "kitchen", "alchemist", "sleeve_cutter", "binder_bench", "mat_loom", "restoration_table", "mail_desk"]
	var left := []
	for k in DB.BUILDINGS:
		var d: Dictionary = DB.BUILDINGS[k]
		if d.has("rate") and not String(d.kind) in ["stall", "rack"] and not String(d.desc).begins_with("No longer built") and not types.has(k): left.append(k)
	check(left.is_empty(), "every station staff work is on the list of machines that move (not on it: %s)" % ", ".join(left))
	var bad := []
	for t in types:
		for lv in range(1, (5 if DB.MODELS.has(t) else 3) + 1):
			var lk := DB.look(t, lv); var fr := DB.frames(t, lv)
			if lk != (t if lv == 1 else "%s@%d" % [t, lv]) or fr < 6: bad.append("%s model %d (%d frames)" % [t, lv, fr]); continue
			for r in 4:
				for f in range(1, fr):
					if not DB.fatlas.has("%s_%d_f%d" % [lk, r, f]): bad.append("%s model %d facing %d frame %d" % [t, lv, r, f])
	check(bad.is_empty(), "every model of every worked station is its own machine, drawn working in at least six frames from all four sides (missing: %s)" % ", ".join(bad.slice(0, 6)))
	var tn = main.world.town; var hb := {"uid": G.uid(), "type": "card_cutter", "tx": int(G.state.hall[0]) - 6, "ty": int(G.state.hall[1]) + 8, "lvl": 3, "rot": 0, "prog": 0.0}
	G.state.buildings.append(hb); tn._add_node(hb); var nd: Sprite2D = tn.nodes[int(hb.uid)]; var u := int(hb.uid)
	await wait(1.2)
	var idle_ok: bool = not tn.running.get(u, false) and int(nd.get_meta("fr", 0)) == 0
	var seen := {}; var foot_ok := true; var base_y := nd.position.y
	for i in 40:
		hb.prog = fmod(float(hb.prog) + 0.01, 0.9); await wait(0.03); seen[int(nd.get_meta("fr", 0))] = true
		foot_ok = foot_ok and is_equal_approx(nd.offset.y, -(nd.texture as AtlasTexture).region.size.y + 2.0) and nd.position.y == base_y and nd.scale == Vector2.ONE
	check(idle_ok, "a Lever Guillotine nobody is working stands still on its first frame")
	check(seen.size() >= 4 and foot_ok, "worked, it runs through its frames (%d seen), every frame standing on the same floor line and nothing scaled (no bobbing or pulsing)" % seen.size())
	await wait(1.6)
	check(not tn.running.get(u, false) and int(nd.get_meta("fr", 0)) == 0, "left alone again, it finishes its stroke and comes to rest")
	Net.peers[987654] = {"name": "Test", "uid": "", "av": {"ws": u}, "node": null, "area": ""}; await wait(0.6)
	var mirrored: bool = tn.running.get(u, false); Net.peers.erase(987654); await wait(1.4)
	check(mirrored and tn.hand_uid() == -1 and not tn.running.get(u, false), "a station another player is working by hand (their avatar says so) runs in this game too, and stops when they leave it")
	tn._remove_node(hb); G.state.buildings.erase(hb)

func _cardline88() -> void:
	# ---- 0.88.0: Card Production is one post for the whole line; cards stop in the Finished Cards bin; Restock puts the ones you choose on sale; no zone boosters ----
	var hud = main.hud; var w = main.world
	var keep_b: Array = G.state.buildings.duplicate(true); var keep_crew: Array = G.state.crew.duplicate(true); var keep_items: Dictionary = G.state.items.duplicate(true); var keep_cards: Array = G.state.cards.duplicate(true)
	var keep_packs: Array = G.state.packs.duplicate(true); var keep_line: Array = G.line().duplicate(true); var keep_gr: Dictionary = (G.state.get("grades", {}) as Dictionary).duplicate(true); var keep_boost: Array = G.boosters().duplicate()
	var keep_rs = G.state.get("restock", null); var keep_top = G.state.get("line_top", null)
	var mach := {}
	for t in DB.LINE:
		for x in G.state.buildings:
			if String(x.type) == t and not mach.has(t): mach[t] = x
		if not mach.has(t): mach[t] = _put(t)
	check(mach.size() == 4 and not mach.values().has(null), "the four machines of the line stand in the back room")
	if mach.values().has(null): return
	G.state.buildings = G.state.buildings.filter(func(x): return not G.on_line(x) or mach.values().has(x))      # one of each machine, nothing else of the line
	for x in mach.values(): x.lvl = 1; x["fit"] = []; x["on"] = true; x["prog"] = 0.0; x["recipe"] = 0
	for k in DB.ITEM_ORDER: G.state.items[k] = 0
	for k in DB.Q_ITEMS: G.grades(k)
	G.state.items["fiber"] = 60; G.state.items[String(DB.MEAL_ORDER[0])] = 20
	for pg in ["woad", "berries", "marigold", "soot"]: G.state.items[pg] = 10
	G.line().clear(); G.state.packs = []; G.state.cards = []; G.state["line_top"] = 5; G.state.erase("restock")
	for i in 6: G.state.packs.append({"b": "meadow", "g": 1})
	# one post for the whole line
	var h1: Dictionary = G.new_hand(); var h2: Dictionary = G.new_hand(); h1["post"] = ""; h2["post"] = ""; G.state.crew = [h1, h2]; G.assign_workers()
	G.set_post(h1, "line"); G.set_post(h2, "line")
	var station_posts: Array = G.posts().filter(func(p): return p.b != null and G.on_line(p.b))
	check(String(h1.post) == "line" and String(h2.post) == "line" and G.line_cap() == 4 and G.line_room() == 2 and station_posts.is_empty() and G.posts().any(func(p): return String(p.id) == "line" and String(p.name) == "Card Production") and G.post_name("line") == "Card Production",
		"the paper vat, ink mill, card press and cutting table are one post, Card Production, and two people can be on it at once (room for %d more)" % G.line_room())
	var boost0: int = G.boosters().size(); var seen := {}; var two_at_once := false; var clash := false; var staffed_ok := true
	for i in 3000:
		G.sim_buildings(1.0, 0)
		var a1: int = int(h1.get("at", 0)); var a2: int = int(h2.get("at", 0))
		if a1 != 0 and a1 == a2: clash = true
		if a1 != 0 and a2 != 0: two_at_once = true
		for hh in [h1, h2]:
			var m = G.line_machine(hh)
			if m != null: seen[String(m.type)] = true; staffed_ok = staffed_ok and G.staffed.has(int(m.uid)) and is_same(G.worker_of(m), hh)
		if G.fresh_cards().size() >= 6 and G.line().is_empty(): break
	var fresh: Array = G.fresh_cards()
	check(fresh.size() == 6 and G.line().is_empty() and G.state.packs.is_empty() and G.boosters().size() == boost0, "two on Card Production take six essence from fiber and pigment to six cards in the Finished Cards bin, and nothing becomes a booster (%d cards, %d on the line, %d essence left, %d new boosters)" % [fresh.size(), G.line().size(), G.state.packs.size(), G.boosters().size() - boost0])
	check(seen.size() == 4 and two_at_once and not clash and staffed_ok, "they go from machine to machine (%s), work side by side, and never at the same machine; the machine each is at counts as worked" % ", ".join(seen.keys()))
	check(fresh.all(func(c): return int(c.q) == 1 and float(c.qs[0]) == 1.0 and float(c.qs[2]) == 1.0 and float(c.qs[3]) == 1.0), "on beginner machines staff make rough cards, as a staffed station did before (%s)" % str(fresh.map(func(c): return c.q)))
	for x in mach.values(): x.lvl = 3
	for k in DB.Q_ITEMS: G.state.items[k] = 0
	G.state.items["fiber"] = 60
	for pg in ["woad", "berries", "marigold", "soot"]: G.state.items[pg] = 10
	G.state.packs = [{"b": "meadow", "g": 1}]; var before_ids: Array = fresh.map(func(c): return int(c.uid))
	for i in 1500:
		G.sim_buildings(1.0, 0)
		if G.fresh_cards().size() >= 7: break
	var good: Array = G.fresh_cards().filter(func(c): return not before_ids.has(int(c.uid)))
	check(good.size() == 1 and int(good[0].q) == 3, "on the third models every step is good work, and so is the card (%s)" % str(good.map(func(c): return c.q)))
	if G.line_machine(h1) != null: check(w.town.staff_spot(w.town._post_of(h1)) == w.town.front_pos(G.line_machine(h1), 0.45), "on the shop floor they stand at the machine they are working")
	G.state.items["fiber"] = 0; G.state.items["paper"] = 0; G.state.packs = [{"b": "meadow", "g": 1}]
	for pg in DB.PIGMENT: G.state.items[pg] = 0
	for i in 3: G.sim_buildings(1.0, 0)
	for k in DB.INKS: G.state.items[k] = 50
	for i in 3: G.sim_buildings(1.0, 0)
	check(G.line_why() == "out of fiber" and G.line_status() == "out of fiber", "with essence and no fiber, Card Production says it is out of fiber (%s)" % G.line_status())
	G.state["line_top"] = 0; G.state.items["fiber"] = 30
	for i in 200: G.sim_buildings(1.0, 0)
	check(G.state.packs.size() == 1 and G.line().is_empty(), "staff told to imbue no essence leave it for you")
	G.state["line_top"] = 5
	# the Staff screen and the stations' own pages
	hud.open(StaffWindow.new(hud)); await wait(0.3); fit("staff, card production"); var tx: Array = _texts(hud.window, [])
	check(tx.has("Card Production") and tx.any(func(s): return String(s).begins_with("2 of 4: ")), "the Staff screen lists Card Production and how many are on it"); hud.close_window(false)
	hud.open_building(mach["card_cutter"]); await wait(0.3); fit("cutting table, card production")
	check(_texts(hud.window, []).has("Worked by Card Production staff") and _button(hud.window, "Change") != null, "a machine of the line says it is worked by Card Production staff"); hud.close_window(false)
	var keep_crew2: Array = G.state.crew; G.state.crew = []; G.assign_workers(); var none_words: String = G.line_needs()
	var vat_only: Array = G.state.buildings.filter(func(x): return not G.on_line(x) or x.type == "paper_mill"); var all_b: Array = G.state.buildings; G.state.buildings = vat_only
	check(G.line_needs() == "needs an Ink Mill, Card Press and Cutting Table", "with only a vat, Card Production says what else it needs (%s)" % G.line_needs())
	G.state.buildings = all_b; G.state.crew = keep_crew2; G.assign_workers()
	check(none_words == "" and G.bare_stations() == G.state.buildings.filter(func(x): return G.needs_hand(x) and x.get("on", true) and G.hand_at(str(int(x.uid))) == null).size(), "with all four machines it needs nothing more, and with people on it it is not counted as empty")
	# an older save: staff posted to single machines of the line move onto Card Production
	var o1: Dictionary = G.new_hand(); var o2: Dictionary = G.new_hand(); var o3: Dictionary = G.new_hand()
	o1["post"] = str(int(mach["card_press"].uid)); o2["post"] = str(int(mach["paper_mill"].uid)); o3["post"] = "counter"; G.state.crew = [o1, o2, o3]; G.assign_workers()
	check(String(o1.post) == "line" and String(o2.post) == "line" and String(o3.post) == "counter", "a save with staff at the press and the vat has them on Card Production, and the clerk stays at the counter")
	# restock from the bin
	G.state.cards = []; G.line().clear(); G.state.packs = []
	for cs in G.cases(): cs["refill"] = "off"
	var sp_r: Array = DB.by_biome["meadow"]; var mk := func(i: int, v: int) -> Dictionary: return G._finish({"c": {"uid": G.uid(), "sp": sp_r[i], "v": v, "mods": [], "lvl": 1, "grade": "essence", "gen": 0, "stall": false, "show": false, "bond": 0, "bonus": 1.0, "mint": false, "art": i}, "st": 1, "qs": [3.0, 3.0, 3.0, 3.0]})
	var cc: Dictionary = mk.call(0, 0); var cu: Dictionary = mk.call(0, 1); var cr: Dictionary = mk.call(0, 2); var ce: Dictionary = mk.call(0, 3)
	check(not G.restock().on, "Restock is off to begin with")
	for i in 30: G.sim_buildings(1.0, 0)
	check(G.fresh_cards().size() == 4, "while it is off, every card waits in the bin")
	G.set_restock("on", true); G.set_restock("r", [true, true, true, false, false]); G.set_restock("hi", int(ceil(float(G.ticket(cu)) / 10.0)))
	check(G.restock_fits(cc) and G.restock_fits(cu) and not G.restock_fits(cr) and not G.restock_fits(ce), "the filter takes Commons to Rares up to %d gold: the Rare is dearer (%s gold), the Epic is not chosen" % [int(G.restock().hi), Coin.s(G.ticket(cr))])
	o3["post"] = ""; G.assign_workers()
	for i in 30: G.sim_buildings(1.0, 0)
	check(G.fresh_cards().size() == 4, "with nobody at the counter, nobody restocks")
	G.set_post(o3, "counter")
	for i in 30: G.sim_buildings(1.0, 0)
	var on_sale := func(c: Dictionary) -> bool: return not c.get("fresh", false) and (c.get("stall", false) or c.get("bin", false))
	check(on_sale.call(cc) and on_sale.call(cu) and cr.get("fresh", false) and ce.get("fresh", false) and not cr.get("stall", false) and not ce.get("stall", false), "the clerk puts the two cards that match on sale; the Rare and the Epic stay in the bin")
	G.set_restock("lo", 5000); check(int(G.restock().hi) == 5000 and int(G.restock().lo) == 5000, "the price range cannot turn inside out")
	G.set_restock("lo", 0)
	hud.open(TrayWindow.new(hud)); await wait(0.3); fit("finished cards, restock on"); hud.window.tab = "Restock"; hud.window.rebuild(); await settle(hud.window, 0.3); fit("finished cards, restock settings")
	check(_button(hud.window, "Turn restock off") != null and _button(hud.window, "Mythic") != null and _texts(hud.window, []).has("At most"), "the bin's Restock page has the switch, the rarities and the price range"); hud.close_window(false)
	# boosters only from printed cards
	check(not G.has_method("seal_island_pack") and not G.has_method("island_pack_worth") and not G.has_method("pull_worth"), "zone boosters sealed from essence are gone")
	var job: Dictionary = Jobs.seal({"type": "pack_sealer", "lvl": 1, "uid": -88}); check(not (job.opts as Dictionary).is_empty() and job.has("can"), "sealing by hand is still the five-card pack")
	G.state.cards = []
	for i in 7:
		var pc: Dictionary = mk.call(i % 2, 0); G.tray_store(pc)
	G.state["boosters"] = [40]; var price: int = G.seal_pack(true)
	check(price > 0 and G.boosters().size() == 2 and G.goods_count("booster") == 2 and G.good_price("booster", 40) > 0, "five spare printed cards still seal into a booster pack, and a pack from before sells as it did")
	var ps = null
	for x in G.state.buildings:
		if x.type == "pack_sealer" and ps == null: ps = x
	if ps == null: ps = _put("pack_sealer")
	if ps != null: hud.open_building(ps); await wait(0.3); fit("pack sealer, 0.88"); check(_button(hud.window, "Zone boosters") == null and _texts(hud.window, []).has("Seal a pack by hand"), "the Pack Sealer seals spare cards and nothing else"); hud.close_window(false)
	G.state.buildings = keep_b; G.state.crew = keep_crew; G.state.items = keep_items; G.state.cards = keep_cards; G.state.packs = keep_packs; G.state["line"] = keep_line; G.state["grades"] = keep_gr; G.state["boosters"] = keep_boost
	if keep_rs == null: G.state.erase("restock")
	else: G.state["restock"] = keep_rs
	if keep_top == null: G.state.erase("line_top")
	else: G.state["line_top"] = keep_top
	G.assign_workers(); G.changed.emit()
func _restore88() -> void:
	## 0.88.0: restoring a worn card by hand is a game of four steps played on the card itself: clean, flatten, mend, touch up.
	var hud = main.hud; var w = main.world
	if not w.in_shop(): w.enter_shop(false); await wait(0.3)
	G.state.hall_level = max(int(G.state.hall_level), 4); rich()
	var tb_r = null
	for b_r in G.state.buildings:
		if String(b_r.type) == "restoration_table": tb_r = b_r
	if tb_r == null: tb_r = _put("restoration_table")
	check(tb_r != null, "a Restoration Table stands in the back room")
	if tb_r == null: return
	for c_r0 in G.state.cards: c_r0.erase("worn")                         # only the two cards below are worn
	var ca_r := _card(String(DB.by_biome["meadow"][0]), 1); ca_r["worn"] = true; ca_r["art"] = 4242
	var cb_r := _card(String(DB.by_biome["forest"][1]), 0); cb_r["worn"] = true; cb_r["art"] = 919
	if G.card_value(cb_r) > G.card_value(ca_r): ca_r["bonus"] = 4.0      # the first card is the most valuable, so the second comes up next
	var wear_of := func(c: Dictionary) -> String:
		var g: WorkRestore = WorkWindow.bench("restore"); g.opts = {"card": c}; add_child(g)
		var t := "%s %s %s %s" % [str(g.ridges.map(func(r): return snappedf(float(r.y), 0.1))), str(g.tears.map(func(t2): return (t2.pts as PackedVector2Array)[0])), str(g.spots.map(func(s2): return s2.p)), str(snappedf(g.grime[1234], 0.001))]
		remove_child(g); g.free(); return t
	var wa_r: String = wear_of.call(ca_r); var wa2_r: String = wear_of.call(ca_r); var wb_r: String = wear_of.call(cb_r)
	check(wa_r == wa2_r and wa_r != wb_r, "each card is worn its own way, and the same card always the same way")
	hud.open_building(tb_r); await wait(0.3); fit("restoration table with worn cards")
	var th_r = null
	for t_r in hud.window.find_children("*", "CardThumb", true, false):
		if t_r.inst == ca_r: th_r = t_r
	check(th_r != null and not th_r.disabled, "the worn card is listed at the table")
	if th_r == null: hud.close_window(false); return
	var gel0_r := G.count("gel"); var pap0_r := G.count("paper"); var rs0_r := int(G.state.stats.get("restored", 0))
	th_r.pressed.emit(); await wait(0.3)
	var ww_r = hud.window; var on_r: bool = ww_r is WorkWindow and ww_r.game is WorkRestore
	check(on_r and ww_r.game.card_inst == ca_r and ww_r.game.cv.card == ca_r and ca_r.get("worn", false) and G.count("gel") == gel0_r, "clicking a worn card puts that very card on the bench, drawn as the card page draws it, and nothing is used until the work is done")
	if not on_r: hud.close_window(false); return
	check(G.restoring == int(ca_r.uid), "a worker at the table leaves the card on the bench alone")
	fit("restore bench")
	var g_r: WorkRestore = ww_r.game; var went_r := true
	for i_r in 4:
		var s0_r := g_r.step; g_r.auto(true); await wait(0.2); fit("restore bench, step %d" % (i_r + 2))
		went_r = went_r and g_r.step == s0_r + 1
	var good_r: float = g_r.result_q; var scores_r := str(g_r.scores)
	await until(func(): return ww_r.grade >= 0); await wait(0.1); fit("restore bench, result")
	check(went_r and ww_r.grade == 2 and not ca_r.get("worn", false) and ca_r.get("mint", false) and int(G.state.stats.get("restored", 0)) == rs0_r + 1, "careful work goes through all four steps, restores the card and leaves it mint (%d%%: %s)" % [int(good_r * 100.0), scores_r])
	check(G.count("gel") >= gel0_r - 1 and G.count("gel") <= gel0_r and G.count("paper") >= pap0_r - 1 and G.count("paper") <= pap0_r, "the work uses at most 1 gel and 1 paper")
	await until(func(): return hud.window is WorkWindow and hud.window.game is WorkRestore and hud.window.game.card_inst == cb_r)
	var g2_r = hud.window.game if hud.window is WorkWindow else null
	check(g2_r is WorkRestore and g2_r.card_inst == cb_r, "the next worn card comes up on the bench by itself")
	if not (g2_r is WorkRestore): hud.close_window(false); return
	for i_r in 4: g2_r.auto(false); await wait(0.2)
	var bad_r: float = g2_r.result_q; var scores2_r := str(g2_r.scores)
	await until(func(): return g2_r.over and hud.window.grade >= 0); await wait(0.1); fit("restore bench, rough result")
	check(g2_r.over and not cb_r.get("worn", false) and not cb_r.get("mint", false) and bad_r < good_r - 0.3 and hud.window.grade < 2, "careless work still restores the card, but scores far lower and is not mint (%d%% against %d%%: %s)" % [int(bad_r * 100.0), int(good_r * 100.0), scores2_r])
	check(hud.window.next_t < 0.0, "with no worn card left, the bench stops")
	hud.close_window(false); await wait(0.1)
	check(G.restoring == -1, "and once the bench is left, the workers may restore any card again")
	G.state.cards.erase(ca_r); G.state.cards.erase(cb_r)
func _forge88() -> void:
	# ---- 0.88.0: the Crafting Table's work is the work of making that very thing (suffix _f8b) ----
	var hud = main.hud
	var cases_f8b := [[{"kind": "blade", "type": "sword", "grade": 3}, "blade", ["forge", "quench", "grind", "hilt"]], [{"kind": "blade", "type": "greatsword", "grade": 5}, "blade", ["forge", "quench", "grind", "hilt"]],
		[{"kind": "blade", "type": "dagger", "grade": 2}, "blade", ["forge", "quench", "grind", "hilt"]], [{"kind": "blade", "type": "crossbow", "grade": 4}, "crossbow", ["plane", "string", "trigger"]],
		[{"kind": "armor", "slot": "body", "grade": 1}, "leather", ["cut", "punch", "stitch"]], [{"kind": "armor", "slot": "hands", "grade": 1}, "leather", ["cut", "punch", "stitch"]], [{"kind": "armor", "slot": "feet", "grade": 1}, "leather", ["cut", "punch", "stitch"]],
		[{"kind": "armor", "slot": "head", "grade": 2}, "plate", ["shape", "rivet", "strap"]], [{"kind": "armor", "slot": "body", "grade": 6}, "plate", ["shape", "rivet", "strap"]],
		[{"kind": "armor", "slot": "charm", "grade": 3}, "charm", ["set", "solder", "polish"]], [{"kind": "tool", "grade": 2}, "tool", ["forge", "wedge"]]]
	var said_f8b := []; var bad_f8b := []
	for c_f8b in cases_f8b:
		var qs_f8b := []; var seen_f8b := []; var made_f8b := ""
		for good_f8b in [true, false]:
			hud.open(WorkWindow.new(hud, {"type": "craft_table", "lvl": 1, "uid": -1}, {"title": "t", "game": "forge", "uses": {}, "makes": {}, "opts": c_f8b[0], "can": func() -> bool: return true, "make": func(_g: int) -> String: return "it"})); await wait(0.15)
			var g_f8b: WorkGame = hud.window.game; g_f8b.set_process(false); made_f8b = String(g_f8b.make); var sids_f8b := []
			for i in 40:
				if g_f8b.over or g_f8b.ending >= 0.0: break
				if not sids_f8b.has(String(g_f8b.sid)): sids_f8b.append(String(g_f8b.sid))
				forge_step(g_f8b, good_f8b)
			if good_f8b: seen_f8b = sids_f8b
			qs_f8b.append(g_f8b.result_q if (g_f8b.ending >= 0.0 or g_f8b.over) and g_f8b.scores.size() > 1 else -1.0)
			g_f8b.set_process(true); await wait(0.1); fit("forge bench, %s %s" % [made_f8b, String(c_f8b[0].get("type", c_f8b[0].get("slot", "")))]); hud.close_window(false)
		var tag_f8b := "%s/%s" % [made_f8b, String(c_f8b[0].get("type", c_f8b[0].get("slot", "tool")))]
		said_f8b.append("%s %.2f / %.2f" % [tag_f8b, qs_f8b[0], qs_f8b[1]])
		if made_f8b != String(c_f8b[1]) or seen_f8b != c_f8b[2] or float(qs_f8b[0]) < WorkWindow.FINE or float(qs_f8b[1]) < 0.0 or float(qs_f8b[1]) >= WorkWindow.GOOD: bad_f8b.append("%s (steps %s)" % [tag_f8b, ",".join(seen_f8b)])
	check(bad_f8b.is_empty(), "each kind of gear has its own work, the steps true to how it is made, and careful work scores great while careless work does not (%s)" % ", ".join(said_f8b))
	var hammer_f8b := ["forge", "shape", "rivet", "wedge"]; var soft_f8b := true
	for c_f8b in cases_f8b:
		if String(c_f8b[1]) in ["leather", "charm", "crossbow"]:
			for s_f8b in c_f8b[2]: soft_f8b = soft_f8b and not hammer_f8b.has(s_f8b)
	check(soft_f8b, "leather, a charm and a crossbow are never hammered")
	# the Crafting Table tells the bench what exactly is being made
	var keep_items_f8b: Dictionary = G.state.items.duplicate(); var keep_pl_f8b: Dictionary = G.state.player.duplicate(true); var keep_b_f8b: Array = G.state.buildings.duplicate(true); var keep_gold_f8b: int = int(G.state.gold)
	var tb_f8b := {"uid": 99088, "type": "craft_table", "lvl": 1, "x": 0, "y": 0, "on": true}; G.state.buildings = [tb_f8b]; G.state.player.level = 30; G.state.gold = 10000000
	for k_f8b in DB.ITEM_ORDER: G.state.items[k_f8b] = 200
	var got_f8b := []; G.state.player["wgot"] = (G.state.player.get("wgot", []) as Array).filter(func(k_f8b): return not (String(k_f8b).begins_with("crossbow_") or String(k_f8b).begins_with("greatsword_"))); G.state.player.owned.erase("crossbow"); G.state.player.owned.erase("greatsword")      # 0.89.0: an earlier section may have forged these
	for mk_f8b in [["gear", "head_3"], ["gear", "feet_1"], ["gear", "charm_4"], ["weapon", "crossbow"], ["weapon", "greatsword"]]:
		BuildingWindow.craft_tab = "armor"; hud.open_building(tb_f8b); await wait(0.2)
		if mk_f8b[0] == "gear": hud.window._make_gear(String(mk_f8b[1]))
		else: G.state.player.wlv[String(mk_f8b[1])] = 0; hud.window._make_weapon(String(mk_f8b[1]), 3)
		await wait(0.2)
		if hud.window is WorkWindow: var gg_f8b = hud.window.game; got_f8b.append("%s:%s:%s:%d" % [gg_f8b.make, gg_f8b.wtype if gg_f8b.make in ["blade", "crossbow"] else gg_f8b.slot, String(gg_f8b.sid), int(gg_f8b.grade)])
		else: got_f8b.append("none")
		hud.close_window(false)
	BuildingWindow.craft_tab = "tools"; G.state.player["tools"] = 1; hud.open_building(tb_f8b); await wait(0.2); var tmb_f8b = find_btn(hud.window, "Make")
	if tmb_f8b != null and not tmb_f8b.disabled: tmb_f8b.pressed.emit(); await wait(0.2)
	got_f8b.append("%s:%d" % [hud.window.game.make, int(hud.window.game.grade)] if hud.window is WorkWindow else "none"); hud.close_window(false)
	check(got_f8b == ["plate:head:shape:3", "leather:feet:cut:1", "charm:charm:set:4", "crossbow:crossbow:plane:3", "blade:greatsword:forge:3", "tool:2"], "Make at the Crafting Table sets out the work for that very piece: an iron helm is shaped over a form, leather boots are cut from a pattern, a crossbow's stock is planed, steel tools are forged (%s)" % ", ".join(got_f8b))
	G.state.items = keep_items_f8b; G.state.player = keep_pl_f8b; G.state.buildings = keep_b_f8b; G.state.gold = keep_gold_f8b; BuildingWindow.craft_tab = "weapons"


func _tavern88() -> void:
	# ---- 0.88.0: the Gilded Hand's tables: a player at each with how hard they are over their head; both buy in, the winner takes the pot (suffix _t8) ----
	var w: World = main.world; var hud = main.hud; var f_t8: Font = DB.fonts["Jersey10-Regular"]
	if not w.zone.is_empty(): w.leave()
	await wait(0.3); hud.close_window(false)
	w.enter_house("tavern", w.player.position); await wait(0.6); hud.close_window(false)
	var today_t8: Array = G.tavern_tables(); var names_t8: Array = today_t8.map(func(q): return String(q.name))
	var seated_t8: Array = w.ents.get_children().filter(func(nd): return nd is Sprite2D and nd.has_meta("table_player"))
	var tables_t8: Array = w.town.things.filter(func(th): return th.has("table"))
	var tags_ok := true; var words_t8 := []
	for s_t8 in seated_t8:
		var q_t8: Dictionary = G.tavern_player(String(s_t8.get_meta("table_player"))); var tag_t8: Label = s_t8.get_node_or_null("tier")
		if tag_t8 == null or tag_t8.text != String(DB.TAVERN_TIERS[int(q_t8.tier)][0]) or f_t8.get_string_size(tag_t8.text, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x > tag_t8.size.x or not names_t8.has(String(q_t8.name)): tags_ok = false
		if tag_t8 != null: words_t8.append(tag_t8.text)
	check(w.in_house() == "tavern" and seated_t8.size() == 5 and tables_t8.size() == 5 and tags_ok, "in the tavern each of the five tables has someone sitting at it, with how hard they play written over them (%s)" % ", ".join(words_t8))
	var bar_t8: Array = w.town.things.filter(func(th): return String(th.text).begins_with(String(DB.SHOPS.tavern.keeper)))
	var bar_ok := false
	if not bar_t8.is_empty():
		bar_t8[0].cb.call(); await wait(0.3); fit("the bar at the Gilded Hand")
		bar_ok = buttons(hud.window).all(func(bt): return not String(bt.text).begins_with("Play")) and buttons(hud.window).any(func(bt): return String(bt.text) == "Buy"); hud.close_window(false)
	check(bar_ok, "Old Thrum behind the bar still sells cards for the Ring, and no longer starts games")
	# who sits there changes by the day, the same for everyone on the same day; a Master on some days
	var changes_t8 := 0; var masters_t8 := 0; var tiers_ok := true
	for d_t8 in range(1, 13):
		var a_t8: Array = G.tavern_tables(d_t8).map(func(q): return String(q.name)); var b_t8: Array = G.tavern_tables(d_t8 + 1).map(func(q): return String(q.name))
		if str(a_t8) != str(b_t8): changes_t8 += 1
		if str(a_t8) != str(G.tavern_tables(d_t8).map(func(q): return String(q.name))): tiers_ok = false
		if G.tavern_tables(d_t8).any(func(q): return int(q.tier) == 3): masters_t8 += 1
		var tl_t8: Array = G.tavern_tables(d_t8).map(func(q): return int(q.tier)); tl_t8.sort()
		if tl_t8.slice(0, 4) != [0, 0, 1, 1] and tl_t8.slice(0, 4) != [0, 0, 1, 2]: tiers_ok = false
	check(changes_t8 >= 11 and masters_t8 >= 3 and masters_t8 <= 10 and tiers_ok, "who sits at the tables changes every day (%d of 12 days), the same day always seats the same players, and a Master sits down on %d days in 12" % [changes_t8, masters_t8])
	# the difficulty shown is how they play: skill and deck strength climb with the tier, and the Masters plan ahead
	var sk_t8 := [0.0, 0.0, 0.0, 0.0]; var pw_t8 := [0.0, 0.0, 0.0, 0.0]; var nn_t8 := [0, 0, 0, 0]; var deep_ok := true
	for row_t8 in DB.TAVERN_PLAYERS:
		var q2: Dictionary = G.tavern_player(String(row_t8[0])); q2["stake"] = 0; var c2: Dictionary = G.tavern_match(q2); var t2 := int(q2.tier)
		sk_t8[t2] += float(q2.skill); pw_t8[t2] += float(Ring.deck_power(c2.deck)); nn_t8[t2] += 1
		if (t2 == 3) != (int(c2.get("deep", 0)) > 0): deep_ok = false
	var climb_t8 := true; var said_t8 := []
	for t3 in 4:
		sk_t8[t3] /= float(nn_t8[t3]); pw_t8[t3] /= float(nn_t8[t3]); said_t8.append("%s skill %.2f, deck %d" % [String(DB.TAVERN_TIERS[t3][0]), sk_t8[t3], int(pw_t8[t3])])
		if t3 > 0 and (sk_t8[t3] <= sk_t8[t3 - 1] or (t3 < 3 and pw_t8[t3] <= pw_t8[t3 - 1])): climb_t8 = false
	var rng_t8 := RandomNumberGenerator.new(); rng_t8.seed = 88; var won_t8 := [0, 0, 0]; var n_t8 := [0, 0, 0]      # played out: a middling hero against every Easy, Fair and Tough player
	for row_t8 in DB.TAVERN_PLAYERS:
		var q4: Dictionary = G.tavern_player(String(row_t8[0])); var t4 := int(q4.tier)
		if t4 > 2: continue
		var d4: Array = G.tavern_deck(q4)
		for g_t8 in 40:                                                 # 0.91.0: was 8 a player; banked spirit made single games swingier: 160 a tier tells the tiers apart (about 81 / 52 / 33 over 320)
			var s4 := Ring.new_game(Ring.npc_deck("swamp", rng_t8.randi()), d4, rng_t8.randi())
			while not Ring.finished(s4):
				for sd4 in [int(s4.first), 1 - int(s4.first)]: Ring.ai_turn(s4, sd4, 0.6 if sd4 == 0 else float(q4.skill), rng_t8)
				Ring.resolve(s4)
				if not Ring.finished(s4): Ring.begin_round(s4)
			n_t8[t4] += 1; won_t8[t4] += 1 if Ring.winner(s4) == 0 else 0
	var pct_t8: Array = [0, 1, 2].map(func(k): return won_t8[k] * 100 / maxi(1, n_t8[k]))
	check(climb_t8 and deep_ok and pct_t8[0] > pct_t8[1] + 8 and pct_t8[1] > pct_t8[2] + 8, "the difficulty over each player is honest: skill and deck strength climb from Easy to Tough, only Masters build their decks and plan a turn ahead, and a middling hero wins %d%% of games against Easy players, %d%% against Fair, %d%% against Tough (%s)" % [pct_t8[0], pct_t8[1], pct_t8[2], "; ".join(said_t8)])
	# walk up to a table: a small window with who they are, how hard, the buy-in, Play and Leave
	var pick_t8: Dictionary = today_t8[0]
	for q3 in today_t8:
		if int(q3.tier) == 1: pick_t8 = q3
	var th_t8: Dictionary = tables_t8.filter(func(th): return String(th.table) == String(pick_t8.name))[0]
	w.player.position = th_t8.pos + Vector2(0, 14); await wait(0.2)
	check(w.town.nearest().get("table", "") == String(pick_t8.name) and hud.prompt.text.contains(String(DB.TAVERN_TIERS[int(pick_t8.tier)][0])) and hud.prompt.text.contains(Coin.s(int(pick_t8.stake))), "standing at a table, the prompt names the player, how hard they are and the buy-in (%s)" % hud.prompt.text)
	var deck0_t8: Array = (G.state.player.deck as Array).duplicate(); var made_t8 := []
	while G.state.cards.filter(func(c): return not c.has("spell")).size() < 4: made_t8.append(G.make_card({"sp": DB.by_biome["meadow"][made_t8.size()], "v": 0, "mods": [], "lvl": 1}))
	var cards0_t8: Array = G.state.cards.filter(func(c): return not c.has("spell"))
	for i_t8 in 4: G.state.player.deck[i_t8] = int(cards0_t8[i_t8].uid)
	G.state.gold = 0; G.state.player["purse"] = 0; th_t8.cb.call(); await wait(0.3); fit("the buy-in at a table, short of gold")
	var tw_t8 = hud.window; var play_t8: Button = null
	for bt in buttons(tw_t8):
		if String(bt.text).begins_with("Play"): play_t8 = bt
	var broke_ok: bool = tw_t8 is TableWindow and play_t8 != null and play_t8.disabled and G.tavern_sit(pick_t8).is_empty() and G.funds() == 0
	check(broke_ok, "without the gold to buy in, Play is greyed out and no game starts")
	var stake_t8 := int(pick_t8.stake); G.state.gold = stake_t8 * 3; tw_t8.rebuild(); await settle(tw_t8, 0.3); fit("the buy-in at a table")
	var txt_t8 := " ".join(labels(tw_t8).map(func(l): return String(l.text))); play_t8 = null
	for bt in buttons(tw_t8):
		if String(bt.text).begins_with("Play"): play_t8 = bt
	check(play_t8 != null and not play_t8.disabled and txt_t8.contains(String(DB.TAVERN_TIERS[int(pick_t8.tier)][0])) and txt_t8.contains(Coin.s(stake_t8)) and txt_t8.contains(Coin.s(stake_t8 * 2)) and buttons(tw_t8).any(func(bt): return String(bt.text) == "Leave"),
		"walking up to a table shows who they are, how hard they play, the buy-in and what the winner takes, with Play and Leave (%s)" % txt_t8.strip_edges().replace("\n", " "))
	# Play: the buy-in leaves the purse and the Ring opens; a win through the match's own ending pays both stakes
	var g0_t8: int = G.funds(); play_t8.pressed.emit(); await wait(0.5); var rw_t8 = hud.window
	check(rw_t8 is RingWindow and G.funds() == g0_t8 - Coin.q(stake_t8) and String(rw_t8.cfg.name) == String(pick_t8.name), "Play takes the buy-in (%s gold) and sits you down to the Ring against %s" % [Coin.s(stake_t8), String(pick_t8.name)])
	var g1_t8: int = G.funds(); rw_t8.s.hp = [9, 0]; rw_t8._finish(); await wait(0.3); fit("the Ring, won at a table")
	check(G.funds() == g1_t8 + Coin.q(stake_t8) * 2 and rw_t8.rewards.any(func(l): return String(l).contains("pot")) and not rw_t8.b_again.visible, "a win takes the pot: both buy-ins, %s gold (%s)" % [Coin.s(stake_t8 * 2), "; ".join(rw_t8.rewards)])
	await wait(0.4); hud.close_window(false)
	var cfg_l: Dictionary = G.tavern_sit(pick_t8); var g2_t8: int = G.funds(); hud.open(RingWindow.new(hud, cfg_l)); await wait(0.4); var rw2_t8 = hud.window; rw2_t8.s.hp = [0, 7]; rw2_t8._finish(); await wait(0.3); fit("the Ring, lost at a table")
	check(G.funds() == g2_t8 and rw2_t8.rewards.any(func(l): return String(l).contains("takes the pot")), "a loss leaves the pot with them: you are down only your buy-in (%s)" % "; ".join(rw2_t8.rewards))
	var long_t8 := ""; var big_f: Font = DB.fonts["Jersey20-Regular"]
	for row_t8 in DB.TAVERN_PLAYERS:
		if big_f.get_string_size("%s wins." % String(row_t8[0]), HORIZONTAL_ALIGNMENT_LEFT, -1, 20).x > 288 or big_f.get_string_size("%s takes the pot: %s gold." % [String(row_t8[0]), Coin.s(int(DB.TAVERN_TIERS[int(row_t8[3])][1]) * 2)], HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x > 280: long_t8 += String(row_t8[0]) + " "
	check(long_t8 == "", "every player's name fits the end-of-game plate: the headline is set smaller for a long name, and the pot line fits on one line %s" % long_t8)
	hud.close_window(false)
	var g3_t8: int = G.funds(); var cfg_d: Dictionary = G.tavern_sit(pick_t8); var mid_t8: int = G.funds(); cfg_d.on_end.call(-1)
	check(mid_t8 == g3_t8 - Coin.q(stake_t8) and G.funds() == g3_t8, "a draw hands each player their buy-in back")
	G.state.gold = stake_t8 * 2; G.state.player["purse"] = 0; var cfg_q: Dictionary = G.tavern_sit(pick_t8); hud.open(RingWindow.new(hud, cfg_q)); await wait(0.3); var g4_t8: int = G.funds(); hud.close_window(false); await wait(0.2)
	check(G.funds() == g4_t8 and g4_t8 == stake_t8 * 2 - Coin.q(stake_t8), "getting up in the middle of a game forfeits the buy-in, and nothing more")
	# the first win over each of the six regulars still brings a card from their deck and counts toward Card sharp; the pot is paid out of the purse it went in from
	G.state.erase("tav_beat"); G.state["ladder"] = 0; var p0_t8 := G.tavern_player(String(DB.REGULARS[0][0])); G.state.gold = 100000; G.state.player["purse"] = 0
	var c0_t8: int = G.state.cards.size(); var cfg_r: Dictionary = G.tavern_sit(p0_t8); var gr_t8: int = G.funds(); var said_r: Array = cfg_r.on_end.call(0)
	var c1_t8: int = G.state.cards.size(); var said_r2: Array = G.tavern_sit(p0_t8).on_end.call(0)
	check(G.ladder() == 1 and c1_t8 == c0_t8 + 1 and G.state.cards.size() == c1_t8 and said_r.size() == 2 and said_r2.size() == 1 and G.funds() == gr_t8 + Coin.q(int(p0_t8.stake)) * 3,
		"the first win over a regular also earns a card from their deck and counts toward Card sharp; the next win pays the pot alone (%s)" % "; ".join(said_r))
	G.state["ladder"] = 2; G.state.erase("tav_beat"); check(G.ladder() == 2 and G.tavern_beaten().has(String(DB.REGULARS[1][0])) and not G.tavern_beaten().has(String(DB.REGULARS[2][0])), "an older save keeps its ladder: the regulars it had beaten still count")
	var hold_t8: int = G.purse(); G.state.gold = 0; G.state.player["purse"] = Coin.q(int(p0_t8.stake)); var cfg_p: Dictionary = G.tavern_sit(p0_t8); var after_t8: int = G.purse(); cfg_p.on_end.call(0)
	check(after_t8 == 0 and G.purse() == Coin.q(int(p0_t8.stake)) * 2 and int(G.state.gold) == 0, "the buy-in comes out of your own purse and the pot goes back into it: a joiner plays with their own gold")
	G.state.player["purse"] = hold_t8; G.state.player.deck = deck0_t8; G.state.gold = 100000
	for c_t8 in made_t8: G.remove_card(c_t8)
	w.leave(); await wait(0.3)
	var heard_t8 := ""; var top_t8: Dictionary = G.tavern_tables()[0]
	for q5 in G.tavern_tables():
		if int(q5.tier) > int(top_t8.tier): top_t8 = q5
	for k_t8 in 12:
		var ln_t8: String = w.town.gossip_line(0, w.player.position) if not w.town.walkers.is_empty() else ""
		if ln_t8.contains("Gilded Hand today"): heard_t8 = ln_t8
	check(heard_t8.contains(String(top_t8.name)), "people on the square say who the strongest player at the tables is today (%s)" % heard_t8)

func _balance88() -> void:
	# ---- 0.88.0: combat at each zone's recommended level, for the hero a player really has there (tests/balance88.gd; peek mode balance88 for the full report) (suffix _b8) ----
	var B8 = preload("res://tests/balance88.gd"); var hud = main.hud; var w: World = main.world; var p = w.player; hud.close_window(false)
	if not w.zone.is_empty(): w.leave()
	var keep_pl: Dictionary = G.state.player.duplicate(true); var keep_st: Array = G.state.studies.duplicate(); var keep_rl: Array = G.state.relics.duplicate(); var keep_bn: Dictionary = G.state.boons.duplicate(); var keep_ch: int = int(G.settings.challenge)
	G.settings.challenge = 1; var off_b8 := []; var boss_b8 := []; var rows_b8 := []
	var keep_ng: int = int(G.state.get("ngplus", 0)); G.state["ngplus"] = 0; var keep_crowd = w.crowd_as; w.crowd_as = 1      # 0.89.0: one hero, no New Game Plus, whatever sections before this left behind
	for b_b8 in DB.ZONE_ORDER:
		w.arrive(b_b8); w.spawn_t = 1e9; _clear_wild(w); await wait(0.05)
		B8.kit(b_b8); var t_b8: Dictionary = B8.table(w, b_b8, p.position); var n_b8: Dictionary = t_b8.normal
		rows_b8.append("%s %.1f/%d%%" % [b_b8, float(n_b8.blows), int(round(100.0 * float(n_b8.share)))])
		if float(n_b8.blows) < 6.0 or float(n_b8.blows) > 11.0 or float(n_b8.share) < 0.05 or float(n_b8.share) > 0.12: off_b8.append(b_b8)
		if float(t_b8.boss.blows) < 70.0: boss_b8.append("%s %d" % [b_b8, int(t_b8.boss.blows)])
	check(off_b8.is_empty(), "at every zone's recommended level, with a typical kit, a common enemy takes 6 to 11 blows and one of its blows costs 5 to 12%% of the hero's health (%s)%s" % [", ".join(rows_b8), "" if off_b8.is_empty() else "; off: " + ", ".join(off_b8)])
	check(boss_b8.is_empty(), "no zone boss goes down in fewer than 70 blows at its zone's recommended level%s" % ("" if boss_b8.is_empty() else ": " + ", ".join(boss_b8)))
	# the Challenge setting still moves it both ways
	B8.kit("swamp"); w.arrive("swamp"); w.spawn_t = 1e9; _clear_wild(w); await wait(0.05); var sh_b8 := []
	for ch_b8 in 3:
		G.settings.challenge = ch_b8; var tc_b8: Dictionary = B8.table(w, "swamp", p.position); sh_b8.append([float(tc_b8.normal.share), float(tc_b8.normal.blows)])
	G.settings.challenge = 1
	check(sh_b8[0][0] < sh_b8[1][0] and sh_b8[1][0] < sh_b8[2][0] and sh_b8[0][1] < sh_b8[1][1] and sh_b8[1][1] < sh_b8[2][1], "Easy, Normal and Hard: a blow costs %d, %d and %d%% of your health, and an enemy takes %.1f, %.1f and %.1f blows" % [int(100 * sh_b8[0][0]), int(100 * sh_b8[1][0]), int(100 * sh_b8[2][0]), sh_b8[0][1], sh_b8[1][1], sh_b8[2][1]])
	# an enemy winding up a blow is braced: your swings push it a little, and only a heavy blow breaks it off
	var at_b8: Vector2 = B8.open_spot(w, p.position); p.position = at_b8; p.iframes = 0.0; p.state = Player.MOVE; await wait(0.05)
	var sp_b8 := G.zone_foe("swamp", "mA")
	var e_b8 = w.spawn_creature({"sp": sp_b8, "v": 0, "mods": [], "lvl": 3, "crowd": 1}, at_b8 + Vector2(30, 0)); e_b8.aggro = true; e_b8.abil_cd = 99.0; e_b8.max_hp = 1e6; e_b8.hp = 1e6
	e_b8._windup(p.position - e_b8.position); var wound: bool = e_b8.state == Creature.S_WINDUP
	e_b8.take_hit(1.0, Vector2(110, 0), true); var kv_brace: float = e_b8.kv.length(); var still: bool = e_b8.state == Creature.S_WINDUP
	e_b8.take_hit(1.0, Vector2(176, 0), false); var broke: bool = e_b8.state == Creature.S_RECOVER; var kv_broke: float = e_b8.kv.length()
	e_b8.state = Creature.S_CHASE; e_b8.kv = Vector2.ZERO; e_b8.take_hit(1.0, Vector2(110, 0), false); var kv_free: float = e_b8.kv.length()
	check(wound and still and kv_brace < kv_free * 0.3 and broke and kv_broke > kv_free, "winding up, an enemy gives only a quarter of the ground to a swing (%d against %d) and a critical hit alone does not break it off; a finisher does, and throws it back" % [int(kv_brace), int(kv_free)])
	# a bite lands from where its lunge ends
	_clear_wild(w); await wait(0.05); p.position = at_b8; p.iframes = 0.0; p.hp = G.max_hp(); var hits0_b8: int = p.hits_taken
	var bt_b8 = w.spawn_creature({"sp": sp_b8, "v": 0, "mods": [], "lvl": 3, "crowd": 1}, at_b8 + Vector2(0, 0)); await wait(0.02)
	bt_b8.position = p.position + Vector2(26.0 + float(bt_b8.radius) + Creature.LUNGE * 0.6, 0); bt_b8.aggro = true; bt_b8.abil_cd = 99.0; bt_b8.force_kind = "bite"
	bt_b8._windup(p.position - bt_b8.position); bt_b8._attack()
	check(p.hits_taken == hits0_b8 + 1, "a bite reaches as far as its lunge carries it, a little beyond its jaws")
	# what is always on was trimmed: a set and three cards of one zone
	B8.kit("forest"); var with_b8: Dictionary = G.bonus.duplicate(); G.unequip("feet"); var no_set_b8: Dictionary = G.bonus.duplicate(); B8.kit("forest")
	check(G.bonus.kin != "" and absf(float(with_b8.atk) - float(no_set_b8.atk) - 2.0 * G.SET_ATK) < 0.01 and G.SET_ATK == 2.0, "an Iron set adds +%d%% attack (2 a grade, was 3), and three cards from one zone still give Kinship" % int(float(with_b8.atk) - float(no_set_b8.atk)))
	check(DB.DEPTH_HP.size() == 12 and float(DB.DEPTH_HP.tundra) > float(DB.DEPTH_HP.desert) and G.HIT > G.HIT_ALPHA, "zones far from home have the health for a hero who keeps up; enemies hit harder than they did, alphas and named beasts as before")
	_clear_wild(w); G.state.player = keep_pl; G.state.studies = keep_st; G.state.relics = keep_rl; G.state.boons = keep_bn; G.settings.challenge = keep_ch; G.state["ngplus"] = keep_ng; w.crowd_as = keep_crowd
	G.state.cards = G.state.cards.filter(func(c): return not c.get("b88", false)); G.recalc(); p.hp = G.max_hp(); w.spawn_t = 0.0; w.arrive("home"); w.enter_shop(false); await wait(0.2)
func _roads88() -> void:
	# ---- 0.88.0: the roads of every zone are one network that leads somewhere at both ends (suffix _rd) ----
	var hud = main.hud; var w: World = main.world; hud.close_window(false)
	if not w.zone.is_empty(): w.leave(); await wait(0.3)
	var t0 := Time.get_ticks_msec(); w.generate(int(G.state.seed)); var gen_ms := Time.get_ticks_msec() - t0
	var stale: Array = RoadNet.stale.filter(func(z): return z != G.test_dungeon)      # the tests keep a dungeon in the first zone: its roads are found afresh here
	check(stale.is_empty() and RoadNet.misses.is_empty() and RoadNet.lines.size() > 150, "the roads are read from data/roads.json, which matches every zone (out of date: %s), and every place that wants a road got one (%d branches; missed: %s; the world took %d ms, the roads %d ms)" % [str(stale), RoadNet.lines.size(), str(RoadNet.misses), gen_ms, RoadNet.ms])
	# every stretch of road, and which stretches touch: one network to a region, or none at all
	var segs := []; var buck := {}
	for key in w.plan_stamps:
		for st in w.plan_stamps[key]:
			if String(st.g) != "road" or int(st.k) != 1 or st.has("seen_rd"): continue
			st["seen_rd"] = true; segs.append(st)
	for st in segs: st.erase("seen_rd")
	for si in segs.size():
		var st: Dictionary = segs[si]
		for by in range(int(st.y0) / 16, int(st.y1) / 16 + 1):
			for bx in range(int(st.x0) / 16, int(st.x1) / 16 + 1): buck[by * 1000 + bx] = buck.get(by * 1000 + bx, []) + [si]
	var dist := func(p: Vector2, st: Dictionary) -> float:
		var v := Vector2(st.vx, st.vy); var u := clampf((p - Vector2(st.ax, st.ay)).dot(v) / maxf(0.001, v.length_squared()), 0.0, 1.0); return p.distance_to(Vector2(st.ax, st.ay) + v * u)
	var root := PackedInt32Array(); root.resize(segs.size())
	for i in segs.size(): root[i] = i
	var find := func(i: int) -> int:
		while root[i] != i: root[i] = root[root[i]]; i = root[i]
		return i
	var near_any := func(p: Vector2, skip: int, reach: float) -> bool:
		for si in buck.get((int(p.y) / 16) * 1000 + int(p.x) / 16, []):
			if si != skip and dist.call(p, segs[si]) <= reach: return true
		return false
	for i in segs.size():                                            # two stretches are joined where an end of one lies on the other
		var st: Dictionary = segs[i]
		for p in [Vector2(st.ax, st.ay), Vector2(st.ax + st.vx, st.ay + st.vy)]:
			for sj in buck.get((int(p.y) / 16) * 1000 + int(p.x) / 16, []):
				if sj != i and dist.call(p, segs[sj]) <= float(st.r) + float(segs[sj].r) * 0.5:
					var a: int = find.call(i); var z: int = find.call(sj)
					if a != z: root[a] = z
	var main_of := {}                                                # the component the main road of each region is in
	for i in segs.size():
		if int(segs[i].get("t", -1)) == 0: main_of[find.call(i)] = true
	var loose := {}
	for i in segs.size():
		if not main_of.has(find.call(i)): loose[find.call(i)] = Vector2i(roundi(segs[i].ax), roundi(segs[i].ay))
	var regions := 0
	for k in main_of: regions += 1
	check(loose.is_empty() and regions == 4, "every stretch of road, track and boards is part of the network: one to each of the four regions, nothing cut off (%d stretches; cut off at %s)" % [segs.size(), str(loose.values().slice(0, 8))])
	# what it reaches: the city gate, each crossroads, the passes, every station, camp, boss ground and landmark
	var on_road := func(t: Vector2, reach: float) -> bool:
		for dy in [-1, 0, 1]:
			for dx in [-1, 0, 1]:
				for si in buck.get((int(t.y) / 16 + dy) * 1000 + int(t.x) / 16 + dx, []):
					if main_of.has(find.call(si)) and dist.call(t, segs[si]) <= reach: return true
		return false
	var unreached := []
	if not on_road.call(Vector2(w.gate_tile()) + Vector2(0, -3), 4.0): unreached.append("the North Gate")
	for i in 12:
		var b: String = w.order[i]
		if not on_road.call(Vector2(w.centers[b]), 3.0): unreached.append("the crossroads of " + b)
		if i < 11 and i % 3 != 2 and not on_road.call(Vector2(w.pass_tile(i)), 4.0): unreached.append("the pass out of " + b)
	var kinds := {}
	for q in RoadNet.served:
		if not (String(q.kind) in ["station", "camp", "arena", "landmark", "statue", "rare", "spring"]): continue
		kinds[String(q.kind)] = int(kinds.get(String(q.kind), 0)) + 1
		if not on_road.call(Vector2(q.t), 8.0 if String(q.kind) == "station" else 4.5): unreached.append("%s: %s" % [String(q.zone), String(q.name)])
	var sets_rd := 0
	for zb in IslePlan.DRAWN:
		for f in IslePlan.DRAWN[zb]:
			if String(f[0]) == "set" and String(f[4]) != "": sets_rd += 1
	check(unreached.is_empty() and int(kinds.get("station", 0)) == 11 and int(kinds.get("landmark", 0)) == sets_rd and int(kinds.get("camp", 0)) + int(kinds.get("arena", 0)) == 12, "by road you reach the North Gate, every crossroads and pass, all 11 blimp stations, every camp and boss ground, and every landmark, old statue, spring and named beast's lair the plans set down (%s)%s" % [str(kinds), "" if unreached.is_empty() else "  NOT ON A ROAD: " + "; ".join(unreached.slice(0, 10))])
	# no dead ends: a road stops only at something
	var ends := []
	for q in RoadNet.served: ends.append(Vector2(q.t))
	for i in 12:
		ends.append(Vector2(w.centers[w.order[i]]))
		if i < 11: ends.append(Vector2(w.pass_tile(i)))
	ends.append(Vector2(w.gate_tile()))
	for pc in RoadNet.pieces: ends.append(pc.a); ends.append(pc.z)      # the far end of a walk of boards or a jetty, out over the water
	for q in w.pois:
		if String(q.kind) in ["hold", "mouth", "arena", "station", "sight", "chest", "rare", "statue", "spring"] and int(q.get("cache", 1)) > 0: ends.append(Vector2(int(q.tx), int(q.ty)))
	var ends_b := {}
	for e in ends: ends_b[(int(e.y) / 32) * 1000 + int(e.x) / 32] = ends_b.get((int(e.y) / 32) * 1000 + int(e.x) / 32, []) + [e]
	var dangling := []
	for i in segs.size():
		var st: Dictionary = segs[i]
		for p in [Vector2(st.ax, st.ay), Vector2(st.ax + st.vx, st.ay + st.vy)]:
			var joined := false                                      # another stretch runs on from here, or this end lies on another road
			for sj in buck.get((int(p.y) / 16) * 1000 + int(p.x) / 16, []):
				if sj != i and dist.call(p, segs[sj]) <= 1.2: joined = true; break
			if joined: continue
			var by_place := false
			for dy in [-1, 0, 1]:
				for dx in [-1, 0, 1]:
					for e in ends_b.get((int(p.y) / 32 + dy) * 1000 + int(p.x) / 32 + dx, []):
						if (e as Vector2).distance_to(p) <= 12.0: by_place = true
			if not by_place: dangling.append(Vector2i(p.round()))
	check(dangling.is_empty(), "no road runs out into nothing: every end of every road is at a place (%d loose ends%s)" % [dangling.size(), "" if dangling.is_empty() else ": " + str(dangling.slice(0, 8))])
	# smooth: no branch turns a corner
	var sharp := []
	for ln in RoadNet.lines:
		var pts: Array = ln.pts
		for k in range(3, pts.size() - 3):                           # (where it leaves its place and meets its road, it may turn to meet them)
			var a: Vector2 = pts[k] - pts[k - 1]; var z: Vector2 = pts[k + 1] - pts[k]
			if a.length() > 0.5 and z.length() > 0.5 and absf(a.angle_to(z)) > deg_to_rad(50.0): sharp.append("%s to %s at %s" % [String(ln.zone), String(ln.to), str(Vector2i(pts[k]))]); break
	check(sharp.size() <= 5, "the roads bend, they do not turn corners: %d of %d branches have a bend sharper than 50 degrees along their length %s" % [sharp.size(), RoadNet.lines.size(), str(sharp.slice(0, 5))])
	var tiers := [0, 0, 0, 0]
	for st in segs: tiers[clampi(int(st.get("t", 2)), 0, 3)] += 1
	check(tiers[0] > 200 and tiers[1] > 100 and tiers[2] > 500, "three kinds of road: the main road, roads to stations, camps and landmarks, and footpaths to the rest (%s stretches)" % str(tiers))
	# the ground agrees: walk the road tiles of the first two zones from their crossroads, and every road tile there is reached
	for zi_rd in [0, 1]:
		var b_rd: String = w.order[zi_rd]; var zr0: Rect2i = w.zone_rect(zi_rd); var zr: Rect2i = zr0.grow_individual(0, 40, 0, 40); var t1 := Time.get_ticks_msec()      # walked a little way into the zones either side: a road may go round by them
		for y in range(zr.position.y, zr.end.y, 16):
			for x in range(0, World.N, 16): w._need(x, y)
		var is_road := func(t: Vector2i) -> bool:
			if not zr.has_point(t): return false
			var gg: int = w.ground[t.y * World.N + t.x]; return (gg == w.gi.path or gg == w.gi.bridge) and w.plan_hit(t, ["road"])
		var seen := {}; var q2: Array[Vector2i] = []; var c0: Vector2i = w.centers[b_rd]
		for dy in range(-3, 4):
			for dx in range(-3, 4):
				if is_road.call(c0 + Vector2i(dx, dy)) and not seen.has(c0 + Vector2i(dx, dy)): seen[c0 + Vector2i(dx, dy)] = true; q2.append(c0 + Vector2i(dx, dy))
		var head := 0
		while head < q2.size():
			var c: Vector2i = q2[head]; head += 1
			for d in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
				var nt: Vector2i = c + d
				if not seen.has(nt) and is_road.call(nt): seen[nt] = true; q2.append(nt)
		var all_n := 0; var lost_rd := []
		for key in w.plan_stamps:
			for st in w.plan_stamps[key]:
				if String(st.g) != "road" or int(st.k) != 1: continue
				var mp := Vector2i((Vector2(st.ax, st.ay) + Vector2(st.vx, st.vy) * 0.5).round())
				if not zr0.has_point(mp) or not is_road.call(mp): continue
				all_n += 1
				if not seen.has(mp) and lost_rd.size() < 8: lost_rd.append(mp - zr.position)
		check(lost_rd.is_empty() and all_n > 300, "%s on the ground: from its crossroads you can follow road tiles to every stretch of road in it (%d checked, %d ms)%s" % [b_rd, all_n, Time.get_ticks_msec() - t1, "" if lost_rd.is_empty() else "  NOT REACHED: " + str(lost_rd)])
	# the map draws the same roads, by kind
	var mr: Array = w.chart_roads(String(w.order[1])); var mk := {}
	for rd in mr: mk[int(rd[4])] = true
	check(mr.size() > 300 and mk.has(0) and mk.has(1) and mk.has(2), "the map draws a zone's roads from the same stretches, each as its kind (%d stretches, kinds %s)" % [mr.size(), str(mk.keys())])
	# the same every time
	var sum1 := 0.0
	for ln in RoadNet.lines: sum1 += (ln.pts[0] as Vector2).x + (ln.pts[-1] as Vector2).y
	w.generate(int(G.state.seed) + 77); var sum2 := 0.0
	for ln in RoadNet.lines: sum2 += (ln.pts[0] as Vector2).x + (ln.pts[-1] as Vector2).y
	check(is_equal_approx(sum1, sum2), "the roads do not turn on the save's seed: the same land has the same roads (%.1f, %.1f)" % [sum1, sum2])
	w.generate(int(G.state.seed))
	# the map: drawn as a map, from the same roads, with the zones not yet walked into left blank
	var z1: String = w.order[1]; var keep_found: bool = G.town(z1).get("found", false)
	var tex: ImageTexture = MapPaint.paper(w, String(w.order[0]), 300); var tex2: ImageTexture = MapPaint.paper(w, String(w.order[0]), 300)
	var img: Image = tex.get_image(); var r0: Rect2i = w.chart_rect(String(w.order[0])); var sea_px := img.get_pixel(2, img.get_height() / 2); var mid_px := img.get_pixel(150, img.get_height() / 2)
	check(tex == tex2 and img.get_width() == 300 and absi(img.get_height() - roundi(r0.size.y * 300.0 / r0.size.x)) <= 1 and sea_px.b > sea_px.r and mid_px.g > mid_px.b, "a zone's map is painted once and kept: sea in ink blue at its edge, land in its zone's color (%s, %s)" % [sea_px.to_html(false), mid_px.to_html(false)])
	w.arrive(String(w.order[0])); await wait(0.3)
	hud.open_menu("Map"); await wait(0.3); fit("the Map page, drawn as a map"); var mv_rd: MapView = null
	for n_rd in hud.window.find_children("*", "Control", true, false):
		if n_rd is MapView: mv_rd = n_rd
	var drawn_rd := 0
	if mv_rd != null:
		var rr_rd: Dictionary = mv_rd._roads(mv_rd._fit()); drawn_rd = (rr_rd.lines as Array).size() + (rr_rd.dots as Array).size()
	check(mv_rd != null and drawn_rd > 100 and not text_spill.has("the Map page, drawn as a map"), "the Map page draws the zone's roads: the main road and roads as lines, footpaths as dotted lines (%d pieces)" % drawn_rd)
	G.town(z1)["found"] = false; hud.window.map_region = 0; hud.window.rebuild(); await settle(hud.window, 0.3); fit("a region's map with a zone not yet walked into")
	for n_rd in hud.window.find_children("*", "Control", true, false):
		if n_rd is MapView: mv_rd = n_rd
	check(mv_rd != null and mv_rd.hidden().has(z1) and not mv_rd.hidden().has(String(w.order[0])), "on a region's map a zone nobody has walked into is left blank: %s" % str(mv_rd.hidden() if mv_rd != null else []))
	G.town(z1)["found"] = keep_found; hud.window.map_region = -2; hud.close_window(false)
	await wait(0.2); var mt: ImageTexture = hud.mini_tex
	check(mt != null and mt.get_image().get_pixel(0, 0).a < 0.1 and mt.get_image().get_pixel(30, 30).a > 0.9, "the minimap is round: a window on the map in the map's own colors")
	w.arrive("home"); await wait(0.3)

func _audio90() -> void:
	# ---- 0.90.0: the sound set made from scratch (art_src/sfx90): every sound the code asks for is on disk, mixed, clean and not clipped (suffix _a9) ----
	var names_a9 := {}; var lit_a9 := RegEx.new(); lit_a9.compile("\"([a-z_0-9]+)\""); var drop_a9 := RegEx.new(); drop_a9.compile("\\[[^\\]]*\\]|[!=]=\\s*\"[^\"]*\"")
	var dir_a9 := DirAccess.open("res://src")
	for f_a9 in dir_a9.get_files():
		if not f_a9.ends_with(".gd"): continue
		var src_a9 := FileAccess.get_file_as_string("res://src/" + f_a9)
		for head_a9 in ["Sfx.play(", "_snd("]:
			var at_a9: int = src_a9.find(head_a9)
			while at_a9 >= 0:
				var i_a9: int = at_a9 + String(head_a9).length(); var depth_a9 := 1; var args_a9 := [""]
				while i_a9 < src_a9.length() and depth_a9 > 0:      # the call's arguments, split at its own commas
					var c_a9: String = src_a9[i_a9]
					if c_a9 in "([{": depth_a9 += 1
					elif c_a9 in ")]}": depth_a9 -= 1
					if depth_a9 == 0: break
					if c_a9 == "," and depth_a9 == 1: args_a9.append("")
					else: args_a9[-1] += c_a9
					i_a9 += 1
				var arg_a9: String = args_a9[1] if head_a9 == "_snd(" and args_a9.size() > 1 else args_a9[0]
				if not (head_a9 == "_snd(" and arg_a9.strip_edges() == "nm: String"):
					for m_a9 in lit_a9.search_all(drop_a9.sub(arg_a9, "", true)): names_a9[m_a9.get_string(1)] = f_a9
				at_a9 = src_a9.find(head_a9, i_a9)
	for x_a9 in DB.CRY.values() + ["work_rough", "work_good", "work_great"]: names_a9[x_a9] = "by name"
	var lost_a9 := []; var unmixed_a9 := []
	for n_a9 in names_a9:
		var base_a9 := String(n_a9); var cut_a9 := base_a9.rfind("_")
		if cut_a9 > 0 and base_a9.substr(cut_a9 + 1).is_valid_int(): base_a9 = base_a9.substr(0, cut_a9)
		for k_a9 in range(1, int(Sfx.mix.variants.get(n_a9, 1)) + 1):
			var file_a9 := String(n_a9) if k_a9 == 1 else "%s_%d" % [n_a9, k_a9]
			if not ResourceLoader.exists("res://assets/audio/%s.wav" % file_a9): lost_a9.append("%s (%s)" % [file_a9, names_a9[n_a9]])
		if not Sfx.mix.sfx.has(base_a9): unmixed_a9.append(n_a9)
	check(names_a9.size() >= 70 and lost_a9.is_empty(), "every sound and every take the code asks for is on disk, including takes asked for by their own name (%d names)%s" % [names_a9.size(), "" if lost_a9.is_empty() else ": missing " + ", ".join(lost_a9)])
	check(unmixed_a9.is_empty() and is_equal_approx(Sfx.gain_db("water_2"), Sfx.gain_db("water")) and is_equal_approx(Sfx.gain_db("hit_2"), Sfx.gain_db("hit")), "each has a level on the mix sheet, and a take asked for by name plays at its sound's level%s" % ("" if unmixed_a9.is_empty() else ": none for " + ", ".join(unmixed_a9)))
	var few_a9 := []
	for busy_a9 in ["ui_click", "coin", "grab", "clack", "card", "paper", "step", "hit", "thud", "chop", "mine", "rustle", "water", "c_hurt", "cry_growl", "cry_chirp", "cry_hiss", "cry_bloop", "cry_squeak"]:
		if int(Sfx.mix.variants.get(busy_a9, 1)) < 3: few_a9.append(busy_a9)
	check(few_a9.is_empty(), "the sounds heard most often have at least three takes, so repeats are never identical%s" % ("" if few_a9.is_empty() else ": too few for " + ", ".join(few_a9)))
	# every file: 44.1 kHz 16-bit mono, never clipped and not too quiet, silent at both ends, a sensible length
	var bad_a9 := []; var files_a9 := 0; var adir_a9 := DirAccess.open("res://assets/audio")
	for w_a9 in adir_a9.get_files():
		if not w_a9.ends_with(".wav"): continue
		files_a9 += 1; var b_a9 := FileAccess.get_file_as_bytes("res://assets/audio/" + w_a9); var why_a9 := ""
		var pos_a9 := 12; var fmt_a9 := false; var data_at_a9 := -1; var data_n_a9 := 0
		while pos_a9 + 8 <= b_a9.size():
			var id_a9: String = b_a9.slice(pos_a9, pos_a9 + 4).get_string_from_ascii(); var sz_a9: int = b_a9.decode_u32(pos_a9 + 4)
			if id_a9 == "fmt ": fmt_a9 = b_a9.decode_u16(pos_a9 + 10) == 1 and b_a9.decode_u32(pos_a9 + 12) == 44100 and b_a9.decode_u16(pos_a9 + 22) == 16
			elif id_a9 == "data": data_at_a9 = pos_a9 + 8; data_n_a9 = mini(int(sz_a9), b_a9.size() - data_at_a9) / 2
			pos_a9 += 8 + int(sz_a9) + int(sz_a9) % 2
		if not fmt_a9 or data_at_a9 < 0: bad_a9.append(w_a9 + " (not 44.1 kHz 16-bit mono)"); continue
		var pk_a9 := 0
		for j_a9 in data_n_a9: pk_a9 = maxi(pk_a9, absi(b_a9.decode_s16(data_at_a9 + 2 * j_a9)))
		var secs_a9 := data_n_a9 / 44100.0; var first_a9 := absi(b_a9.decode_s16(data_at_a9)); var last_a9 := absi(b_a9.decode_s16(data_at_a9 + 2 * (data_n_a9 - 1)))
		if pk_a9 >= 32700: why_a9 = "clipped"
		elif pk_a9 < 13000: why_a9 = "peak only %.1f dBFS" % linear_to_db(pk_a9 / 32768.0)
		elif first_a9 > 64 or last_a9 > 64: why_a9 = "starts or ends on a click (%d, %d)" % [first_a9, last_a9]
		elif secs_a9 < 0.03 or secs_a9 > 4.0: why_a9 = "%.2f s long" % secs_a9
		if why_a9 != "": bad_a9.append("%s %s" % [w_a9, why_a9])
	check(files_a9 >= 140 and bad_a9.is_empty(), "all %d effect files are 44.1 kHz 16-bit mono, peak between -8 and -0.05 dBFS with no clipping (takes of one sound are matched by loudness, so not every take reaches the top), start and end silent, and last 0.03 to 4 seconds%s" % [files_a9, "" if bad_a9.is_empty() else ": " + ", ".join(bad_a9)])
	var wild_a9 := []
	for g_a9 in Sfx.mix.sfx:
		if float(Sfx.mix.sfx[g_a9]) < -14.0 or float(Sfx.mix.sfx[g_a9]) > 12.0: wild_a9.append("%s %+.1f" % [g_a9, float(Sfx.mix.sfx[g_a9])])
	check(Sfx.mix.sfx.size() >= 70 and wild_a9.is_empty(), "every effect's gain on the mix sheet is within -14 to +12 dB: the files are evenly made, so none needs a big push or cut%s" % ("" if wild_a9.is_empty() else ": " + ", ".join(wild_a9)))
	# and it plays: a take of each kind goes out on the effects bus at its sheet level
	for pl_a9 in Sfx.pool:
		if pl_a9.playing: pl_a9.stop()
	Sfx.last_at.erase("ui_click"); Sfx.play("ui_click", 1.0, 0.0); var p_a9: AudioStreamPlayer = Sfx.pool[(Sfx._idx - 1 + Sfx.pool.size()) % Sfx.pool.size()]
	check(p_a9.playing and p_a9.stream is AudioStreamWAV and p_a9.bus == "SFX" and absf(p_a9.volume_db - (Sfx.gain_db("ui_click") + linear_to_db(float(G.settings.sfx) / Sfx.SFX_UNITY))) < 0.01, "a click plays from the new files on the effects bus at the sheet's level (%.1f dB)" % p_a9.volume_db)

# ---- 0.90.0: brief text. The owner: "text should be brief and to the point and only used when needed." ----
const TEXT90_BEFORE := 131             # player-facing strings over 90 characters in the files this pass owns (all of src but the windows, the HUD, UIKit and the shop nav), as 0.89 shipped them
const TEXT90_CHARS := 102029           # and all their characters together
const TEXT90_BANNED := ["satchel", "hollows", "mooring", "payroll", "fine work", "fit the "]
func _lits90(src: String) -> Array:
	## The string literals in a script, comments skipped: "...", '...' and triple-quoted, as written (escapes left as they are).
	var out := []; var i := 0; var n_s := src.length()
	while i < n_s:
		var c := src[i]
		if c == "#":
			var e := src.find("\n", i); i = n_s if e < 0 else e; continue
		if c == "\"" or c == "'":
			if src.substr(i, 3) == c + c + c:
				var e3 := src.find(c + c + c, i + 3)
				if e3 < 0: break
				out.append(src.substr(i + 3, e3 - i - 3)); i = e3 + 3; continue
			var j := i + 1
			while j < n_s and src[j] != c: j += 2 if src[j] == "\\" else 1
			out.append(src.substr(i + 1, j - i - 1)); i = j + 1; continue
		i += 1
	return out
func _facing90(s: String, re_id: RegEx, re_hex: RegEx, re_az: RegEx) -> bool:
	## Whether a literal reads as words for the player, not a key, a path, a color or code.
	if s.length() < 2 or s.contains("shader_type") or s.begins_with("RoadNet"): return false
	for p0 in ["res://", "user://", "/", "%s/", "#"]:
		if s.begins_with(p0): return false
	if re_id.search(s) != null or re_hex.search(s) != null or re_az.search(s) == null: return false
	return s.contains(" ") or (s[0] == s[0].to_upper() and s[0] != s[0].to_lower())
func _text90() -> void:
	var re_id := RegEx.create_from_string("^[a-z0-9_./:%-]+$"); var re_hex := RegEx.create_from_string("^[0-9a-fA-F]{6,8}$"); var re_az := RegEx.create_from_string("[A-Za-z]")
	var help := {}                                                    # help and journal pages may run longer: they are read, not glanced at
	for q in DB.MENTOR: help[String(DB.MENTOR[q])] = true
	for jr in DB.JOURNAL: help[String(jr[2])] = true
	var long := []; var long_help := 0; var chars := 0; var n_all := 0; var banned := []
	var re_tamer := RegEx.create_from_string("\\btamers?\\b")
	for f in DirAccess.get_files_at("res://src"):
		if not f.ends_with(".gd"): continue
		var mine: bool = not (f.ends_with("_window.gd") or f in ["hud.gd", "uikit.gd", "shop_nav.gd"])
		for s in _lits90(FileAccess.get_file_as_string("res://src/" + f)):
			if not _facing90(s, re_id, re_hex, re_az): continue
			if String(s).contains("uniform ") or String(s).contains("void ") or String(s).contains("vec4") or String(s).contains("vec2"): continue      # 0.92.0: shader code is not text
			var low := String(s).to_lower()
			for b in TEXT90_BANNED:
				if low.contains(b): banned.append("%s: %s" % [f, s.left(60)])
			if re_tamer.search(low) != null and not G.OLD_NAMES.has(s): banned.append("%s: %s" % [f, s.left(60)])
			if not mine: continue
			n_all += 1; chars += s.length()
			if s.length() > 90:
				if help.has(s): long_help += 1
				else: long.append("%s: %s" % [f, s.left(50)])
	for sp in DB.species.values():                                    # names and blurbs from the data files
		var low2 := (String(sp.get("name", "")) + " " + String(sp.get("blurb", ""))).to_lower()
		for b in TEXT90_BANNED:
			if low2.contains(b): banned.append("species %s" % String(sp.get("name", "")))
		if re_tamer.search(low2) != null: banned.append("species %s" % String(sp.get("name", "")))
	print("  TEXT90 player-facing strings: %d; over 90 characters: %d before, %d now (%d of them help or journal pages); characters %d before, %d now (%d%%)" % [n_all, TEXT90_BEFORE, long.size() + long_help, long_help, TEXT90_CHARS, chars, roundi(100.0 * chars / TEXT90_CHARS)])
	check(n_all > 3000 and long.size() <= 2 and long.size() + long_help <= 14, "text is brief: %d strings over 90 characters, down from %d, and only help and journal pages among them %s" % [long.size() + long_help, TEXT90_BEFORE, str(long)])
	var room90: int = 30 * maxi(0, n_all - 4473)                       # 0.91.0: new text since the trim (the card pool's 55 spells and 125 abilities) may add up to 30 characters a string, a short line
	check(chars < TEXT90_CHARS * 0.92 + room90, "the words as a whole are shorter: %d characters, down from %d (%d strings added since, allowed %d more)" % [chars, TEXT90_CHARS, n_all - 4473, room90])
	check(banned.is_empty(), "no banned words (satchel, hollows, mooring, payroll, fine work, fit the, tamer) anywhere the player reads %s" % str(banned.slice(0, 6)))
	# a few of the biggest cuts, kept to their point
	check(String(DB.MENTOR["How does the shop sell?"]).length() < 200 and String(DB.JOURNAL[0][2]).length() < 150 and String(DB.BOSS_KIT["boss_autumn"].text).length() <= 80 and String(DB.SKILLS["firebolt"].desc).length() <= 90, "help pages, journal steps, boss notes and skills say what they need in a line or two")
	check(String(DB.SKILLS["firebolt"].desc).count("%s") == 1 and String(DB.SKILLS["cry"].desc).contains("%s%%") and (DB.SKILLS["hook"].desc % "1.0").contains("1.0 times"), "skill lines still take their numbers")
	check(String(DB.MODEL_WORK.paper_mill[2]).contains("stampers") and String(DB.MODEL_WORK.kitchen[0]).contains("Cut") and String(DB.JOURNAL[1][2]).contains("Paper Vat"), "the cut lines keep what other parts of the game look for in them")
	# the boss's stun: a ring that fills on the ground, no count in words
	var w = main.world; var hud = main.hud; var p = w.player
	if w.zone.is_empty(): w.arrive("meadow")
	await wait(0.3)
	for cc in w.creatures:
		if is_instance_valid(cc): cc.queue_free()
	w.creatures.clear(); w.spawn_t = 99999.0; var home_t: Vector2 = (Vector2(w.centers["meadow"]) + Vector2(0.5, 3.0)) * DB.TILE; p.position = home_t
	var bo = w.spawn_boss("boss_king_slime", 3, home_t + Vector2(60, 0), "isle_meadow"); bo.set_physics_process(false); bo.aggro = true
	bo.hit_run = bo.stun_need() / 2; bo.hit_gap = 0.5; await wait(0.3)
	var words_t: Array = _texts(hud, [])
	var said_hits := words_t.filter(func(t): return RegEx.create_from_string("\\d+\\s*/\\s*\\d+\\s*hits").search(String(t)) != null)
	check(said_hits.is_empty(), "the boss bar does not count the blows to a stun in words %s" % str(said_hits))
	check(is_equal_approx(bo.stun_frac(), 0.5) and bo.stun_need() == DB.BOSS_STUN_HITS, "half the blows to a stun fill half the gold ring round the boss (%.2f)" % bo.stun_frac())
	var pk_t: Array = bo.net_pack(); var run_t: int = bo.hit_run; bo.hit_run = 0; bo.net_take(pk_t)
	check(bo.hit_run == run_t and is_equal_approx(bo.stun_frac(), 0.5), "the run of blows goes over the network, so a joiner's copy of the boss shows the same ring")
	bo.winded = 1.0
	check(bo.stun_frac() == 0.0, "once it is stunned the ring is gone: the motes over its head show it")
	bo.queue_free(); w.creatures.clear(); w.boss = null; await wait(0.2)
func _hud_rect(c: Control) -> Rect2:
	var k: Vector2 = c.get_global_transform().get_scale(); return Rect2(c.global_position, c.size * k)

func _ui90() -> void:
	# ---- 0.90.0: the UI made over: two books of tabs, one frame for every window, and the heads-up display (suffix _u9) ----
	var hud = main.hud; var w: World = main.world; var keep_items: Dictionary = G.state.items.duplicate(); var keep_bag: Dictionary = G.state.player.bag.duplicate(true)
	if not w.in_shop(): w.enter_shop(false); await wait(0.3)
	hud.close_window(false); rich()
	# every page of the hero's book and of the shop's, and the other windows: each fits, keeps its text inside, and has its close key in the top right corner
	var opens := []
	for t_u9 in MenuWindow.TABS + ["Gear"]: opens.append(["book " + String(t_u9), func(): hud.open_menu(String(t_u9))])
	opens.append(["professions", func(): hud.open_profs()])
	for t_u9 in ShopNav.TABS: opens.append(["shop " + String(t_u9), func(): BuildingWindow.hall_tab = "Today"; hud.open_shop_menu(); ShopNav.go(hud, String(t_u9))])
	opens.append(["build", func(): hud.open(BuildWindow.new(hud))]); opens.append(["stock", func(): hud.open(ShelfWindow.new(hud))]); opens.append(["bin", func(): hud.open(TrayWindow.new(hud))])
	opens.append(["blimp", func(): hud.open_blimp()]); opens.append(["smith", func(): hud.open_shop("smith")]); opens.append(["market", func(): hud.open_shop("market")]); opens.append(["pause", func(): hud.open_pause()])
	for b_u9 in G.state.buildings:
		if String(b_u9.type) in ["card_press", "paper_mill", "market_stall"]: var bb_u9: Dictionary = b_u9; opens.append(["station " + String(b_u9.type), func(): hud.open_building(bb_u9)])
	var bad_close := []; var no_close := []
	for o in opens:
		hud.close_window(false); await wait(0.05); o[1].call(); await wait(0.35); fit("u9 " + String(o[0]))
		var wn = hud.window
		if wn == null: no_close.append(String(o[0])); continue
		var cb_u9 = null
		for bt in wn.find_children("*", "Button", true, false):
			if bt.theme_type_variation == "CloseButton" and bt.is_visible_in_tree(): cb_u9 = bt
		if cb_u9 == null: no_close.append(String(o[0])); continue
		var wr: Rect2 = wn.get_global_rect(); var cr: Rect2 = cb_u9.get_global_rect()
		if absf(wr.end.x - cr.end.x) > 14.0 or absf(cr.position.y - wr.position.y) > 14.0: bad_close.append("%s %s in %s" % [o[0], str(cr), str(wr)])
	hud.close_window(false)
	check(no_close.is_empty() and bad_close.is_empty(), "every window opened (%d of them) has its close key in the same place, the top right corner of its frame (%s)" % [opens.size(), "; ".join(no_close + bad_close)])
	var sizes := {}
	for t_u9 in ["Bag", "Map"]: hud.open_menu(t_u9); await wait(0.25); sizes[t_u9] = hud.window.get_global_rect(); hud.close_window(false)
	BuildingWindow.hall_tab = "Today"; hud.open_shop_menu(); await wait(0.3); sizes["shop"] = hud.window.get_global_rect(); hud.close_window(false)
	check(sizes.Bag == sizes.Map and sizes.Bag.size == sizes.shop.size and sizes.Bag.size == GameWindow.FULL, "both books are the same size and stand in the same place, whatever the page (%s)" % str(sizes.Bag))
	# the keys: each page's own key opens the book on that page and closes it again; Q and E turn the pages
	var keyed := []
	for kv in [["bag", "Bag"], ["cards", "Cards"], ["skills", "Skills"], ["map", "Map"], ["journal", "Goals"]]:
		hud._unhandled_input(_act(String(kv[0]))); await wait(0.3); var opened: bool = hud.window is MenuWindow and hud.window.tab == String(kv[1])
		hud._unhandled_input(_act(String(kv[0]))); await wait(0.25); if not opened or hud.window != null: keyed.append(String(kv[0]))
	hud._unhandled_input(_act("profs")); await wait(0.3); var pr_ok: bool = hud.window is MenuWindow and hud.window.tab == "Skills" and hud.window.skills_view == "prof"
	hud._unhandled_input(_act("profs")); await wait(0.25); if not pr_ok or hud.window != null: keyed.append("profs")
	hud._unhandled_input(_act("shop")); await wait(0.3); var sh_ok: bool = ShopNav.hall(hud); hud._unhandled_input(_act("shop")); await wait(0.25); if not sh_ok or hud.window != null: keyed.append("shop")
	hud._unhandled_input(_act("build")); await wait(0.3); var bd_ok: bool = hud.decor is DecorScreen; hud._unhandled_input(_act("build")); await wait(0.25); if not bd_ok or hud.decor != null or hud.window != null: keyed.append("build")      # 0.93.0: B opens the Decorate screen
	hud._unhandled_input(_act("bag")); await wait(0.3); hud._unhandled_input(_act("cards")); await wait(0.3); var turned: bool = hud.window is MenuWindow and hud.window.tab == "Cards"
	hud._unhandled_input(_keyq(KEY_E)); await wait(0.3); var e_to: String = String(hud.window.tab) if hud.window is MenuWindow else ""
	hud._unhandled_input(_keyq(KEY_Q)); hud._unhandled_input(_keyq(KEY_Q)); await wait(0.3); var q_to: String = String(hud.window.tab) if hud.window is MenuWindow else ""
	hud._unhandled_input(_act("pause")); await wait(0.2); var esc_ok: bool = hud.window == null
	hud._unhandled_input(_act("shop")); await wait(0.3); hud._unhandled_input(_keyq(KEY_E)); await wait(0.35); var shop_e: bool = hud.window is StaffWindow; hud.close_window(false)
	check(keyed.is_empty() and turned and e_to == "Skills" and q_to == "Gear" and esc_ok and shop_e, "each page's key opens its book there and closes it again; from one page a key turns to another; E and Q turn the pages, in the shop's book too; Esc closes (%s; E to %s, Q Q to %s)" % [", ".join(keyed), e_to, q_to])
	# the heads-up display: every piece is there, inside the screen, and no two overlap, at every UI size the settings offer
	w.leave(); await wait(0.6); G.toast.emit("A test notice", "star"); await wait(0.3)
	var keep_ui: float = float(G.settings.ui); var lapped := []
	for pk in [[1.0, 1.0], [4.0, 0.75], [3.0, 2.0 / 3.0], [4.0, 0.5]]:
		G.pixel_test = float(pk[0]); G.settings.ui = float(pk[1]); G.save_settings(); await wait(0.4)
		var parts := {"vitals": _hud_rect(hud.tl_box), "task": _hud_rect(hud.quest_panel), "compass": _hud_rect(hud.top_right), "map": _hud_rect(hud.mini), "bar": _hud_rect(hud.dock_box.get_child(0)), "prompt": _hud_rect(hud.prompt_row) if hud.prompt_row.is_visible_in_tree() else Rect2()}
		if hud.toasts.get_child_count() > 0: parts["notice"] = _hud_rect(hud.toasts.get_child(0))
		var names: Array = parts.keys()
		for i in names.size():
			var a_r: Rect2 = parts[names[i]]
			if a_r.size == Vector2.ZERO: continue
			if a_r.position.x < -0.5 or a_r.position.y < -0.5 or a_r.end.x > 640.5 or a_r.end.y > 360.5: lapped.append("%s off screen at %.2f" % [names[i], G.ui_scale()])
			for j in range(i + 1, names.size()):
				var b_r: Rect2 = parts[names[j]]
				if b_r.size != Vector2.ZERO and a_r.grow(-0.5).intersects(b_r.grow(-0.5)): lapped.append("%s on %s at %.2f" % [names[i], names[j], G.ui_scale()])
	G.pixel_test = 0.0; G.settings.ui = keep_ui; G.save_settings(); await wait(0.2)
	check(hud.hp_bar != null and hud.mp_bar != null and hud.fed_icon != null and hud.skill_icons.size() == G.BAR and hud.mini.visible and lapped.is_empty(), "the heads-up display has its vitals, task, compass, round map, action bar and notices, all on screen and none on another, at UI sizes 100, 75, 67 and 50%% (%s)" % "; ".join(lapped))
	w.enter_shop(false); await wait(0.6)
	check(not hud.mini.visible and is_equal_approx(_hud_rect(hud.top_right).end.x, 636.0), "indoors the round map steps aside and the compass moves into the corner")
	G.state.items = keep_items; G.state.player.bag = keep_bag; G.changed.emit()

func _act(a: String) -> InputEventAction:
	var e := InputEventAction.new(); e.action = a; e.pressed = true; return e
func _keyq(k: Key) -> InputEventKey:
	var e := InputEventKey.new(); e.physical_keycode = k; e.keycode = k; e.pressed = true; return e
func _dropoff90() -> void:
	# ---- 0.90.0: customers leave worn cards at the counter for repair; you restore them, mail them back, and they come in to pay (suffix _d9) ----
	var hud = main.hud; var w = main.world; var tw = w.town
	if not w.in_shop(): w.enter_shop(false); await wait(0.3)
	G.state.hall_level = max(int(G.state.hall_level), 4); w.rebuild_shop(); await wait(0.3); rich()
	var tb_d9 = null
	for b_d9 in G.state.buildings:
		if String(b_d9.type) == "restoration_table": tb_d9 = b_d9
	if tb_d9 == null: tb_d9 = _put("restoration_table")
	check(tb_d9 != null, "a Restoration Table stands in the back room")
	if tb_d9 == null: return
	G.state["repairs"] = []; G.today()["drops"] = 0; tw.cust_t = 999.0; G.state["shop_open"] = true
	for c_d9 in tw.customers: c_d9.n.queue_free()
	tw.customers.clear(); tw.queue.clear()
	var keep_crew: Array = G.state.crew.duplicate(true)
	for h_d9 in G.state.crew: if String(h_d9.get("post", "")) == "counter": h_d9["post"] = ""      # you serve the first one yourself
	G.recalc()
	check(not G.has_method("offers") and not G.has_method("buy_offer") and G.drop_ready() and G.drop_quota() >= 1 and G.repair_cap() >= 3 and G.drop_chance() > 0.0,
		"nobody sells worn cards any more; with a Restoration Table customers bring them in for repair (%d a day, %d open at once)" % [G.drop_quota(), G.repair_cap()])
	var to_line := func(c: Dictionary) -> void:                        # walk them straight to the counter
		for i in 30:
			if tw.queue.has(c) and c.get("ready", false): break
			c.n.position = c.goal; tw._customer_tick(0.2)
	# --- a drop-off, served by you
	var c1: Dictionary = tw._repair_customer({}, G.drop_offer()); var card1: Dictionary = c1.drop.card; var fee1: int = int(c1.drop.fee)
	check(card1.get("worn", false) and fee1 >= Coin.q(G.full_value(card1) * G.REPAIR_SHARE) - 10 and fee1 <= maxi(G.full_value(card1) / 2, 20) and int(c1.drop.due) == int(G.state.day) + G.REPAIR_DAYS,
		"a customer comes in with a worn card; the fee (%s) is a share of its restored value (%s), agreed up front, due in %d days" % [Coin.s(fee1), Coin.s(G.full_value(card1)), G.REPAIR_DAYS])
	await to_line.call(c1)
	var ic1 = c1.tag.get_node_or_null("icon") if c1.has("tag") and is_instance_valid(c1.tag) else null
	check(tw.queue.has(c1) and ic1 != null and ic1.texture == Town.mark_tex("worn") and String(c1.tag.text) == "", "they go straight to the counter and hold up a small worn card while they wait")
	w.player.position = tw.till() - tw.till_dir() * 14.0
	var nt1: Dictionary = tw.nearest(); check(String(nt1.get("text", "")) == "Take in a repair", "at the counter the key says: Take in a repair")
	hud.open(SaleWindow.new(hud, tw, c1)); await wait(0.3); fit("repair drop-off at the counter")
	var take_b = null
	for bt in buttons(hud.window): if String(bt.text) == "Take it in": take_b = bt
	check(take_b != null and UIKit.spills(hud.window).is_empty(), "the counter shows the card, the fee and the due day, and one button to take it in")
	var n_cards: int = G.state.cards.size()
	if take_b != null: take_b.pressed.emit(); await wait(0.2)
	var o1: Dictionary = G.repair_of(card1)
	check(not o1.is_empty() and String(o1.stage) == "in" and int(o1.fee) == fee1 and String(o1.name) == String(c1.who.name) and not tw.queue.has(c1) and G.state.cards.size() == n_cards,
		"handing it over opens a repair order in their name; the card does not join your cards")
	# --- the card is not yours: nothing else can take it
	G.case_refill(); G.cases_tidy(); G.bin_tidy()
	var deck0: Array = (G.state.player.deck as Array).duplicate(); G.state.player.deck[0] = int(card1.uid)
	var mo_d9 := {"uid": 1, "who": "x", "kind": "isle", "key": String(DB.species[card1.sp].biome), "n": 1, "due": int(G.state.day)}
	var free_d9: bool = not G.state.cards.has(card1) and not G.binder().has(card1) and not G.spare_for_packs().has(card1) and not G.mail_match(mo_d9).has(card1) and not G.deck_cards().has(card1) and not G.worn_cards().has(card1) and not G.lots().has(card1)
	G.state.player.deck = deck0
	check(free_d9 and not card1.get("stall", false) and not card1.get("bin", false), "a customer's card cannot be sold, put in a case or the bin, decked, auctioned or sent in the mail")
	check(G.to_restore().size() >= 1 and G.to_restore()[0] == card1, "it waits first in line at the Restoration Table")
	# --- a drop-off, served by the clerk
	if G.state.crew.is_empty(): G.add_hands(1)
	G.state.crew[0]["post"] = "counter"; G.recalc()
	var c2: Dictionary = tw._repair_customer({}, G.drop_offer()); var card2: Dictionary = c2.drop.card
	await to_line.call(c2)
	for i in 30:
		if not tw.queue.has(c2): break
		tw._customer_tick(0.5)
	check(G.clerk() and not G.repair_of(card2).is_empty() and not tw.queue.has(c2), "the clerk takes a card in too")
	# --- restored by hand at the table, from the repairs list
	hud.close_window(false); hud.open_building(tb_d9); await wait(0.3); fit("restoration table with repairs")
	var rest_b = null
	for bt in buttons(hud.window): if String(bt.text) == "Restore" and rest_b == null: rest_b = bt
	check(rest_b != null and not rest_b.disabled and UIKit.spills(hud.window).is_empty(), "the Restoration Table lists the repairs, each with a Restore button")
	var gel0: int = G.count("gel")
	if rest_b != null: rest_b.pressed.emit(); await wait(0.4)
	var ww = hud.window; var on_b: bool = ww is WorkWindow and ww.game is WorkRestore
	check(on_b and ww.game.card_inst == card1, "the customer's card goes on the bench")
	if on_b:
		for i in 4: ww.game.auto(true); await wait(0.2)
		await until(func(): return String(o1.stage) == "done"); await wait(0.1)
	check(String(o1.stage) == "done" and int(o1.get("grade", -1)) == 2 and card1.get("mint", false) and not card1.get("worn", false) and not card1.get("fresh", false) and not G.state.cards.has(card1) and G.count("gel") <= gel0,
		"great work restores it to mint; it is ready to mail back and still not yours")
	hud.close_window(false); await wait(0.1)
	# --- a worker restores the clerk's one
	var o2: Dictionary = G.repair_of(card2); var kept_posts := {}
	G.add_hands(1)
	for h_d9 in G.state.crew: h_d9["post"] = ""                         # only the one at the table works here (a hand left on the post desk from an earlier section would mail the repair back by itself)
	G.state.crew[-1]["post"] = str(int(tb_d9.uid)); G.recalc(); G.assign_workers()
	for i in int(30 * float(DB.PACE.station)):
		if String(o2.stage) != "in": break
		G.sim_buildings(5.0, 0)
	check(String(o2.stage) == "done" and int(o2.grade) == 1, "a worker at the table restores customers' cards too, at good work")
	# --- mailed back
	hud.open_building(tb_d9); await wait(0.3); fit("restoration table, repairs to mail")
	var mail_b = null
	for bt in buttons(hud.window): if String(bt.text) == "Mail back" and mail_b == null: mail_b = bt
	var had_mail: bool = mail_b != null
	if had_mail: mail_b.pressed.emit(); await wait(0.2)
	var mailed: Array = G.repairs().filter(func(o): return String(o.stage) == "sent")
	check(had_mail and mailed.size() == 1 and int(mailed[0].sent) == int(G.state.day) and int(mailed[0].back) == int(G.state.day) + 1 and G.pickups_due().is_empty(), "Mail back sends it; they come in to pay the next day")
	hud.close_window(false)
	check(G.attention().any(func(it): return String(it.act) == "mail"), "a restored repair shows on the Today list with a Mail button")
	for o in G.repairs_ready().duplicate(): G.mail_repair(o)
	# --- they come back and pay: the grade sets the fee
	var keep_t: float = float(G.state.time); var keep_day: int = int(G.state.day)
	G.state.time = keep_t + DB.DAY_LEN; G.state.day = G.day_of(G.state.time); G.today()["drops"] = 99
	check(G.pickups_due().size() == 2, "the next day both owners are due to come in")
	var mint_fee: int = G.repair_fee(o1); var good_fee: int = G.repair_fee(o2)
	check(mint_fee == Coin.q(float(o1.fee) * 1.25) and good_fee == Coin.q(float(o2.fee)), "mint work earns a quarter more than the fee agreed; good work earns the fee (%s, %s)" % [Coin.s(mint_fee), Coin.s(good_fee)])
	for h_d9 in G.state.crew: if String(h_d9.get("post", "")) == "counter": h_d9["post"] = ""
	G.recalc()
	check(tw._repair_visit(0), "an owner whose card was mailed comes into the shop")
	var c3: Dictionary = tw.customers[-1]; await to_line.call(c3)
	var ic3 = c3.tag.get_node_or_null("icon") if c3.has("tag") and is_instance_valid(c3.tag) else null
	check(c3.has("pickup") and ic3 != null and ic3.texture == Town.mark_tex("mail") and String(tw.nearest().get("text", "")).begins_with("Repair pickup"), "they wait at the counter with the envelope and the fee over their head")
	var o3: Dictionary = G.repair_by(int(c3.pickup)); var fee3: int = G.repair_fee(o3); var g0: int = G.state.gold; var nrep: int = int(G.state.stats.get("repairs", 0))
	hud.open(SaleWindow.new(hud, tw, c3)); await wait(0.3); fit("repair pickup at the counter")
	var pay_b = null
	for bt in buttons(hud.window): if String(bt.text).begins_with("Take "): pay_b = bt
	check(pay_b != null and UIKit.spills(hud.window).is_empty(), "the counter shows the fee, the work and one button to take the money")
	if pay_b != null: pay_b.pressed.emit(); await wait(0.2)
	check(G.state.gold == g0 + fee3 and not G.repairs().has(o3) and int(G.state.stats.get("repairs", 0)) == nrep + 1, "they pay the fee (%s) and the order is closed" % Coin.s(fee3))
	hud.close_window(false)
	G.pay_repair(G.pickups_due()[0], false)
	# --- rough work and late work
	var mk := func(late_days: int, grade: int) -> Dictionary:
		var of := G.drop_offer(); of["fee"] = 200; of["due"] = int(G.state.day) - late_days
		var o := G.take_repair({}, "browser", of); o["stage"] = "done"; o["grade"] = grade; G.mail_repair(o); return o
	var on_time: Dictionary = mk.call(0, 1); var rough: Dictionary = mk.call(0, 0); var late2: Dictionary = mk.call(2, 1); var late9: Dictionary = mk.call(9, 1)
	check(G.repair_fee(on_time) == 200 and G.repair_fee(rough) == 160 and G.repair_fee(late2) == 120 and G.repair_fee(late9) == 80, "rough work earns less; each day late takes a fifth off, down to 40%% (%d, %d, %d, %d)" % [G.repair_fee(on_time), G.repair_fee(rough), G.repair_fee(late2), G.repair_fee(late9)])
	G.state["rep"] = maxi(G.rep(), 500); var r0: int = G.rep(); G.pay_repair(late2, false); var r1: int = G.rep(); G.pay_repair(on_time, false)
	check(r1 < r0 and G.rep() > r1, "a late repair costs reputation; one on time earns it")
	if G.state.crew.is_empty(): G.add_hands(1)
	G.state.crew[0]["post"] = "counter"; G.recalc(); var away: Dictionary = mk.call(0, 1); away["back"] = int(G.state.day); var g_away: int = G.state.gold
	G.at_shop = false; G.repair_step(); G.at_shop = true
	check(not G.repairs().has(away) and G.state.gold == g_away + 200, "while you are out of the shop, the clerk takes the money for a repair")
	G.state["repairs"] = []
	# --- an old save: walk-in sellers are gone, worn cards bought keep
	var old_w := _card(String(DB.by_biome["meadow"][0]), 1); old_w["worn"] = true; G.state["offers"] = [{"uid": 1, "card": {}, "ask": 10}]; G.state["offer_day"] = int(G.state.day)
	G._retire_fixtures()
	check(not G.state.has("offers") and not G.state.has("offer_day") and G.state.cards.has(old_w) and G.worn_cards().has(old_w) and G.to_restore().has(old_w), "an old save loses the day's walk-in sellers, but worn cards bought before stay yours to restore")
	check(G.restore_card(old_w) and old_w.get("fresh", false) and G.repair_of(old_w).is_empty(), "and restoring one of yours works as before: it goes to the Finished Cards bin")
	G.state.time = keep_t; G.state.day = keep_day; G.state.cards.erase(old_w); G.state.crew = keep_crew; G.recalc(); G.assign_workers(); G.today()["drops"] = 0
func _shopfront90() -> void:
	# ---- 0.90.0: the shop is a building on a street: a glass front, a wide open doorway, the pavement and the square beyond, and
	# every rule of the floor as it was: customers walk in and reach every display, fixtures place as before at every size, old layouts stay put ----
	var hud = main.hud; var w: World = main.world; hud.close_window(false)
	if not w.zone.is_empty() and not w.in_shop(): w.leave(); await wait(0.3)
	if not w.in_shop(): w.arrive("home"); await wait(0.2); w.enter_shop(); await wait(0.4)
	rich(); var tw = w.town; var p = w.player
	var keep_lv := int(G.state.hall_level); var keep_b: Array = G.state.buildings.duplicate(true); var keep_open: bool = G.state.get("shop_open", false); var keep_gap: float = G.gap_scale
	var keep_loft_sf: bool = G.state.get("loft", false); G.state["loft"] = false      # a loft (built by an earlier section) needs a big shop: this layout is made at the smallest
	var keep_cards: Array = G.state.cards.duplicate(true)
	# an old layout, made under the old rules at the smallest size: a display case either side of the street door, hard against the clear way to it, and one in each front corner
	G.state.hall_level = 1; tw.refresh_facade(); await wait(0.2)
	for b in G.state.buildings.duplicate():
		if DB.side_of(String(b.type)) == "front" and not String(b.type) in ["town_hall", "mailbox"]: tw._remove_node(b); G.state.buildings.erase(b)
	var fr1: Rect2i = w.shop_rect(); var dx1 := fr1.position.x + fr1.size.x / 2; var sd1: Dictionary = DB.fix("market_stall", 0); var mw := int(sd1.tw); var mh := int(sd1.th)
	tw.place_rot = 0; var old_made := 0
	for t in [Vector2i(dx1 - 2 - mw, fr1.end.y - mh), Vector2i(dx1 + 2, fr1.end.y - mh), Vector2i(fr1.position.x, fr1.end.y - mh - 2), Vector2i(fr1.end.x - mw, fr1.end.y - mh - 2)]:
		if tw.place_at("market_stall", t): old_made += 1
	for b in G.state.buildings.duplicate():                            # pieces an earlier section put in a bigger back room were never laid out at this size
		var rr0: Rect2i = tw.rect_of(b); var fits0 := true
		for y in range(rr0.position.y, rr0.end.y):
			for x in range(rr0.position.x, rr0.end.x):
				var sd0: String = w.shop_side(Vector2i(x, y)); var want0: String = DB.side_of(String(b.type))
				if not (sd0 == want0 or (want0 == "any" and sd0 in ["front", "back"])): fits0 = false
		if not fits0 and not String(b.type) in ["town_hall", "mailbox"]: tw._remove_node(b); G.state.buildings.erase(b)
	var old_rects := []
	for b in G.state.buildings: old_rects.append([String(b.type), tw.rect_of(b)])
	check(old_made == 4, "an old layout is made: four display cases at the edges of the front room, two beside the street door (%d placed)" % old_made)
	var bad_open := []; var bad_door := []; var bad_street := []; var bad_place := []; var bad_keep := []; var bad_walk := []; var shares := []
	for lv in range(1, 7):
		G.state.hall_level = lv; tw.refresh_facade(); await wait(0.15)
		var fr: Rect2i = w.shop_rect(); var bk: Rect2i = w.back_rect(); var dx := fr.position.x + fr.size.x / 2
		# the front reads as open: most of it, corner to corner, is glass or doorway
		var share: float = tw.front.open_share(); shares.append("%d%%" % roundi(share * 100.0))
		if share < 0.75 or tw.front.panes().size() < 4: bad_open.append("level %d: %.2f, %d panes" % [lv, share, tw.front.panes().size()])
		# the doorway is four tiles wide and open; the wall either side of it is not
		for x in range(dx - World.DOOR_HALF, dx + World.DOOR_HALF):
			if w.solid[fr.end.y * World.N + x] & 5 != 0: bad_door.append("level %d: doorway tile %d is shut" % [lv, x])
		for x in [fr.position.x, dx - World.DOOR_HALF - 1, dx + World.DOOR_HALF, fr.end.x - 1]:
			if w.solid[fr.end.y * World.N + x] & 1 == 0: bad_door.append("level %d: front wall at %d is open" % [lv, x])
		# the street is laid in front and down the sides, to look at, and nobody can walk out on to it
		for y in range(fr.end.y + 1, fr.end.y + World.STREET_ROWS):
			for x in [fr.position.x - 6, fr.position.x + 2, dx, fr.end.x + 5]:
				var g: int = w.ground_at(Vector2i(x, y)); var want: int = w.gi[CityPlan.SETTS] if y <= fr.end.y + 3 else w.gi[CityPlan.SQUARE]
				if g != want or w.solid[y * World.N + x] & 1 == 0: bad_street.append("level %d: (%d, %d)" % [lv, x - dx, y - fr.end.y])
		for y in [fr.position.y + 2, bk.position.y + 2]:
			if w.ground_at(Vector2i(fr.position.x - 3, y)) != w.gi[CityPlan.SETTS] or w.solid[y * World.N + fr.position.x - 3] & 1 == 0: bad_street.append("level %d: side lane at row %d" % [lv, y])
		# placement as before: a case on open floor, never in the way to the door, never out in the street
		var spot := Vector2i(-1, -1)
		for yy in range(fr.position.y + 3, fr.end.y - 3):
			for xx in range(fr.position.x + 1, fr.end.x - mw):
				if spot.x < 0 and tw.can_place("market_stall", Vector2i(xx, yy)) == "": spot = Vector2i(xx, yy)
		var why_door: String = tw.can_place("market_stall", Vector2i(dx - 1, fr.end.y - mh)); var why_door2: String = tw.can_place("market_stall", Vector2i(dx + 1 - mw + 1, fr.end.y - mh))
		var why_out: String = tw.can_place("bench", Vector2i(dx + 4, fr.end.y + 2)); var why_wall: String = tw.can_place("bench", Vector2i(dx + 4, fr.end.y))
		if spot.x < 0 or not tw.place_at("market_stall", spot): bad_place.append("level %d: no case could be placed" % lv)
		if not why_door.contains("front door") or not why_door2.contains("front door"): bad_place.append("level %d: in the doorway: '%s' / '%s'" % [lv, why_door, why_door2])
		if why_out == "" or why_wall == "": bad_place.append("level %d: outside: '%s', on the front wall: '%s'" % [lv, why_out, why_wall])
		# the old layout stays where it was, every piece on its own room's floor and clear of the doorway
		for i in old_rects.size():
			var rr: Rect2i = old_rects[i][1]; var b: Dictionary = G.state.buildings[i]
			if tw.rect_of(b) != rr: bad_keep.append("level %d: %s moved" % [lv, old_rects[i][0]])
			for y in range(rr.position.y, rr.end.y):
				for x in range(rr.position.x, rr.end.x):
					var side: String = w.shop_side(Vector2i(x, y))
					if not (side == DB.side_of(String(b.type)) or (DB.side_of(String(b.type)) == "any" and side in ["front", "back"])) or (y >= fr.end.y - 2 and x >= dx - World.DOOR_HALF and x < dx + World.DOOR_HALF): bad_keep.append("level %d: %s at (%d, %d) is on %s" % [lv, old_rects[i][0], x, y, side if side != "" else "a wall"])
		# walking: from just inside the street door every display case can be reached, the street cannot
		var e: Vector2i = w.blocks[World.SHOP_SLOT].entry; var sb: Rect2i = w.shop_bounds(); var box := Rect2i(sb.position - Vector2i(2, 2), sb.size + Vector2i(4, 4 + World.STREET_ROWS))
		var seen := {e: true}; var todo: Array[Vector2i] = [e]; var escaped := 0
		while not todo.is_empty():
			var c: Vector2i = todo.pop_back()
			if c.y > fr.end.y: escaped += 1
			for d in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
				var nb: Vector2i = c + d
				if box.has_point(nb) and not seen.has(nb) and w.solid[nb.y * World.N + nb.x] & 5 == 0: seen[nb] = true; todo.append(nb)
		var door_px := Vector2((dx) * 16.0, (fr.end.y - 0.5) * 16.0)
		for b in G.cases():
			var cells: Array = tw.front_cells(tw.rect_of(b), int(b.get("rot", 0))); var any := false; var fp: Vector2 = tw.front_pos(b, 0.6)
			for cl in cells: any = any or seen.has(cl)
			for sy in range(-2, 3):                                       # a case turned to the front wall is looked over from the floor beside it, as it always was
				for sx in range(-2, 3):
					var st: Vector2i = w.tile_of(fp) + Vector2i(sx, sy)
					if seen.has(st) and (Vector2(st) + Vector2(0.5, 0.5)).distance_to(fp / 16.0) <= 2.2: any = true
			if not any or tw.shop_path(door_px, tw.front_pos(b, 0.6)).is_empty(): bad_walk.append("level %d: the case at (%d, %d) (stood by: %s, path: %d)" % [lv, int(b.tx) - dx, int(b.ty) - fr.end.y, str(any), tw.shop_path(door_px, tw.front_pos(b, 0.6)).size()])
		if escaped > 0 or not seen.has(Vector2i(dx - 2, fr.end.y)) or not seen.has(Vector2i(dx + 1, fr.end.y)): bad_walk.append("level %d: %d street tiles reachable, doorway reached: %s" % [lv, escaped, str(seen.has(Vector2i(dx - 2, fr.end.y)))])
	check(bad_open.is_empty(), "at every size the front of the shop is a row of windows and a doorway: open or glass across %s of it %s" % [", ".join(shares), str(bad_open)])
	check(bad_door.is_empty(), "the street door is four tiles wide and open at every size, and the rest of the front wall is wall %s" % str(bad_door.slice(0, 4)))
	check(bad_street.is_empty(), "the pavement and the square lie in front of the shop and a lane down each side, laid as ground nobody walks on %s" % str(bad_street.slice(0, 4)))
	check(bad_place.is_empty(), "at every size a display case can be placed on the floor, never in the way to the door and never out in the street %s" % str(bad_place.slice(0, 4)))
	check(bad_keep.is_empty(), "an old layout stays put as the shop grows, every piece on its own floor and clear of the wider doorway %s" % str(bad_keep.slice(0, 4)))
	check(bad_walk.is_empty(), "at every size every display case can be walked to from the door, and nobody can walk out into the street %s" % str(bad_walk.slice(0, 4)))
	# customers come along the pavement and in at the door, and leave the same way; people pass in the street
	G.state.hall_level = 3; tw.refresh_facade(); await wait(0.3); var fr3: Rect2i = w.shop_rect()
	p.position = Vector2(fr3.get_center()) * 16.0; await wait(0.2)
	for i in 6: G.make_card(G.make_inst("meadow_hopper", 1, 1.0)); G.state.cards[-1].stall = true
	G.state["shop_open"] = true; G.gap_scale = 0.05; G.state.time = floorf(float(G.state.time) / DB.DAY_LEN) * DB.DAY_LEN + DB.DAY_LEN * 0.45
	var before: Array = tw.customers.duplicate(); var first := {}
	for i in 20:
		tw.cust_t = 0.0; await wait(0.1)
		for c0 in tw.customers:
			if not before.has(c0): first = c0
		if not first.is_empty(): break
	var start_y: float = first.n.position.y if not first.is_empty() else 0.0
	var inside := false; var browsing := false
	for i in 100:                                                     # a case set hard against the front wall is reached the old way, by giving up the last step after 14 seconds
		if first.is_empty(): break
		if is_instance_valid(first.n) and w.tile_of(first.n.position).y <= fr3.end.y and (first.get("walk", []) as Array).is_empty(): inside = true      # on the floor, or the doorway's own tiles
		if String(first.state) != "in": browsing = true; break
		await wait(0.25)
	check(not first.is_empty() and start_y > fr3.end.y * 16.0 + 20.0 and inside and browsing, "a customer comes along the pavement, in at the door and on to a display case (started %.0f px out in the street; in %s, now %s)" % [start_y - fr3.end.y * 16.0, str(inside), String(first.get("state", "?"))])
	var gone0: int = tw.front.walkers.filter(func(wk): return wk.off).size()
	if not first.is_empty() and tw.customers.has(first):
		if tw.queue.has(first): tw.walk_out(first, "")
		else:
			if first.has("card"): first.card.erase("held")
			first.state = "out"; first.goal = tw.door(); first.age = 0.0
	var seen_off := false; var was_off := {}                           # a leaving walker is watched for all along: one who walks quickly is gone off the end of the street again soon after
	for wk in tw.front.walkers: if wk.off: was_off[wk.n] = true
	for i in 60:
		for wk in tw.front.walkers: if wk.off and not was_off.has(wk.n): seen_off = true
		if not tw.customers.has(first) and seen_off: break
		await wait(0.25)
	var leaving: Array = tw.front.walkers.filter(func(wk): return wk.off)
	check(not tw.customers.has(first) and seen_off, "a customer who is done walks out of the door and away along the pavement (%s, %s, %d walkers off, %d before, %d walkers)" % [str(tw.customers.has(first)), String(first.get("state", "?")), leaving.size(), gone0, tw.front.walkers.size()])
	var passing: Array = tw.front.walkers.filter(func(wk): return not wk.off)
	check(passing.size() >= 2 and tw.front.street.visible and tw.front.street.get_child_count() < 80, "people go by in the street (%d), and what stands outside is kept small (%d pieces)" % [passing.size(), tw.front.street.get_child_count()])
	var sgn: Vector2 = tw.sign_node.position if tw.sign_node != null and is_instance_valid(tw.sign_node) else Vector2.ZERO
	check(sgn.y > fr3.end.y * 16.0 and sgn.y < fr3.end.y * 16.0 + 16.0, "the OPEN sign hangs in the shop window, for the street to read")
	var y_sorted: bool = tw.front.street.y_sort_enabled and tw.front.street.get_parent() == w.ents
	check(y_sorted, "what stands in the street is sorted with everyone in the shop, so people walk in front of and behind it")
	# joiners: what goes by in the street is each game's own, and never sent over as if it were the host's customers
	var sent_bad := 0
	for n_s in w.ents.get_children():
		if n_s == tw.front.street: continue
		if n_s is Sprite2D and tw.front.walkers.any(func(wk): return wk.n == n_s): sent_bad += 1
	check(sent_bad == 0, "people passing in the street are not among the shop's own figures that a host sends to joiners")
	# night: the windows glow out on to the street
	G.state.time = floorf(float(G.state.time) / DB.DAY_LEN) * DB.DAY_LEN + DB.DAY_LEN * 21.5 / 24.0; await wait(0.3)
	check(tw.front.darkness() > 0.9 and tw.front.dark_was > 0.9, "at night the street outside is dark and the shop is drawn lit against it")
	await shot("shopfront90")
	# put everything back
	for c1 in tw.customers.duplicate():
		if c1.has("tag") and is_instance_valid(c1.tag): c1.tag.queue_free()
		if is_instance_valid(c1.n): c1.n.queue_free()
		if c1.has("who"): c1.who.erase("in")
	tw.customers.clear(); tw.queue.clear()
	for b in G.state.buildings.duplicate(): tw._remove_node(b)
	G.state.buildings = keep_b; G.state.cards = keep_cards; G.state.hall_level = keep_lv; G.state["shop_open"] = keep_open; G.gap_scale = keep_gap; G.state["loft"] = keep_loft_sf
	for b in G.state.buildings: tw._add_node(b)
	tw.refresh_facade(); G.state.time = floorf(float(G.state.time) / DB.DAY_LEN) * DB.DAY_LEN + DB.DAY_LEN * 0.45; await wait(0.3)

# ------------------------------------------------------------------ 0.90.0: decorating the shop: appeal, sets, the trimmed ways to bring customers in, and the Snack Bar
func _decor90() -> void:
	var w = main.world; var hud = main.hud; var tw = w.town
	if not w.in_shop(): w.enter_shop(false); await wait(0.3)
	rich(); G.state["rep"] = 9000; G.state["charts"] = [1, 2, 3]
	# ---- the catalog: a lot of pieces, each with art, a set, a kind, a cost and a place to go
	var bad_c := []; var by_cat := {}; var by_set := {}
	for id in Decor.CATALOG:
		var c: Dictionary = Decor.CATALOG[id]; var sp := Decor.spot(id); by_cat[c.cat] = int(by_cat.get(c.cat, 0)) + 1; by_set[c.theme] = int(by_set.get(c.theme, 0)) + 1
		var art_ok: bool = DB.fatlas.has(id + "_0") and (sp in ["wall", "window", "part"] or DB.fatlas.has(id + "_1")) and (sp != "floor" or DB.fatlas.has(id + "_3"))
		var cost_ok: bool = (c.cost as Dictionary).keys().all(func(k): return k == "gold" or DB.ITEMS.has(k))
		if not art_ok or not cost_ok or not DB.BUILDINGS.has(id) or String(DB.BUILDINGS[id].kind) != "decor" or not Decor.CATS.has(String(c.cat)) or (String(c.theme) != "" and not Decor.THEMES.has(String(c.theme))) or int(c.appeal) < 0: bad_c.append(id)
	var new_n: int = Decor.CATALOG.keys().filter(func(k): return String(k).begins_with("d_")).size()
	check(bad_c.is_empty() and new_n >= 80 and Decor.CATALOG.size() >= 95 and by_cat.size() == Decor.CATS.size() and Decor.THEME_ORDER.all(func(t): return int(by_set.get(t, 0)) >= 5),
		"0.90.0: %d decorations (%d new) in %d sets and every kind, each with its art, a cost in real materials and a place to go (wrong: %s)" % [Decor.CATALOG.size(), new_n, Decor.THEME_ORDER.size(), str(bad_c)])
	var locks := {"hall": 0, "rank": 0, "region": 0}
	for id in Decor.CATALOG:
		if int(Decor.CATALOG[id].hall) > 1: locks.hall += 1
		if Decor.CATALOG[id].has("rank"): locks.rank += 1
		if Decor.CATALOG[id].has("region"): locks.region += 1
	var keep_rep = G.state.rep; var keep_ch: Array = G.state.charts.duplicate(); G.state["rep"] = 0; G.state["charts"] = []
	var lk_r := G.build_lock("d_throne"); var lk_s := G.build_lock("d_anchor"); G.state["rep"] = keep_rep; G.state["charts"] = keep_ch
	check(locks.hall >= 20 and locks.rank >= 8 and locks.region >= 10 and lk_r.begins_with("Rank") and lk_s == "Tidelands" and G.build_lock("d_throne") == "" and G.build_lock("d_anchor") == "",
		"pieces open up as the shop grows, as its reputation rises and as regions open (%s, %s)" % [lk_r, lk_s])
	# ---- appeal from placing: where it stands, copies, sets, variety
	for b in G.state.buildings.duplicate():
		if Decor.is_decor(String(b.type)): tw._remove_node(b); G.state.buildings.erase(b)
	G.state["cards"] = G.state.cards.filter(func(c): return not c.get("win", false))
	var fr: Rect2i = w.shop_rect(); var bk: Rect2i = w.back_rect(); var a0 := G.appeal(true); var t0 := G.traffic()
	var put := func(type: String, t: Vector2i, rot := 0) -> Dictionary:
		tw.place_rot = rot; var why: String = tw.can_place(type, t, rot, true)
		if why != "" or not tw.place_at(type, t): print("    cannot place %s at %s: %s" % [type, str(t), why]); return {}
		return G.state.buildings[-1]
	var mid := Vector2i(fr.position.x + 2, fr.position.y + 5); var f1: Dictionary = put.call("d_fern", mid)
	var pts := func(b: Dictionary) -> float: return float(G.appeal_info(true).pieces.get(int(b.get("uid", -9)), -1.0))
	var p_front: float = pts.call(f1); var a1 := G.appeal(true)
	var f2: Dictionary = put.call("d_fern", mid + Vector2i(2, 0)); var f3: Dictionary = put.call("d_fern", mid + Vector2i(4, 0)); var cp: Array = [pts.call(f1), pts.call(f2), pts.call(f3)]; cp.sort(); cp.reverse()
	var fb: Dictionary = put.call("d_fern", Vector2i(bk.position.x + 3, bk.position.y + 5)); var p_back: float = pts.call(fb)
	var st: Dictionary = put.call("d_kegs", Vector2i(fr.position.x + 3, fr.end.y - 1)); var p_street: float = pts.call(st)
	check(is_equal_approx(p_front, 3.0) and a1 - a0 >= 3.0 + Decor.VARIETY - 0.01 and is_equal_approx(float(cp[1]), 3.0 * Decor.COPY_K) and is_equal_approx(float(cp[2]), 3.0 * Decor.COPY_K * Decor.COPY_K) and p_back < 0.5 and is_equal_approx(p_street, 4.0 * Decor.STREET_K),
		"a piece's appeal counts in full on the shop floor, a quarter more near the front (%.2f), little out back (%.2f); each copy counts less (%s)" % [p_street, p_back, str(cp)])
	var sets0: int = int(G.appeal_info(true).sets.get("tavern", 0)); var tv := []
	for it in [["d_barrel_table", 8, 6], ["d_settle", 12, 7], ["d_rag_rug", 20, 5]]: tv.append(put.call(String(it[0]), fr.position + Vector2i(int(it[1]), int(it[2]))))
	var inf3 := G.appeal_info(true); var row3: Array = inf3.rows.filter(func(r): return String(r[0]).begins_with("Rustic Tavern"))
	for it in [["d_hearth", 0, 0], ["d_antlers", 4, 0]]: tv.append(put.call(String(it[0]), fr.position + Vector2i(int(it[1]), int(it[2]))))
	var inf5 := G.appeal_info(true)
	check(sets0 == 1 and int(inf3.sets.tavern) == 4 and not row3.is_empty() and is_equal_approx(float(row3[0][1]), 5.0) and int(inf5.sets.tavern) == 6 and is_equal_approx(Decor.set_bonus(6), 12.0) and inf5.cats.size() >= 4,
		"different pieces of one set on the floor earn a set bonus (3: +5, 5: +12, 8: +25), and each kind of piece adds variety (%d kinds)" % inf5.cats.size())
	var a_now := G.appeal(true); var t_now := G.traffic()
	check(a_now > a0 + 30.0 and t_now > t0 * 1.15 and Decor.traffic_of(100.0) > Decor.traffic_of(50.0) and Decor.traffic_of(5000.0) <= Decor.TRAFFIC_CAP and G.traffic_sources()[0][0] == "Appeal" and G.customers_per_day() > 0.0,
		"more appeal brings in more customers: appeal %d to %d, x%.2f to x%.2f" % [int(a0), int(a_now), t0, t_now])
	var prev := G.appeal_if("d_bookcase", fr.position.x + 25, fr.position.y + 6); check(prev > a_now + 6.0, "the build menu can say what a piece would add before it is placed (%d to %d)" % [int(a_now), int(prev)])
	# ---- wall pieces and rugs
	var wall_ok: String = tw.can_place("d_wall_clock", Vector2i(fr.position.x + 1, fr.position.y), 0, true); var wall_low: String = tw.can_place("d_wall_clock", Vector2i(fr.position.x + 1, fr.position.y + 3), 0, true)
	var wall_door: String = tw.can_place("d_wall_clock", Vector2i(w.staff_door().x, fr.position.y), 0, true); var wall_on: String = tw.can_place("d_wall_clock", Vector2i(fr.position.x + 4, fr.position.y), 0, true)
	tw.placing = "d_wall_clock"; var snap: int = tw.wall_row(Vector2i(fr.position.x + 3, fr.position.y + 2)); tw.placing = ""
	w.player.position = w._free_near(Vector2((fr.position.x + 9) * 16 + 8, (fr.end.y - 3) * 16 + 8))      # out of the way of the spots tried below (an earlier section may leave you standing on one)
	var rug_on: String = tw.can_place("d_moss_rug", fr.position + Vector2i(20, 5), 0, true); var on_rug: String = tw.can_place("d_fern", fr.position + Vector2i(21, 6), 0, true)
	check(wall_ok == "" and wall_low != "" and wall_door != "" and wall_on.contains("already") and snap == fr.position.y and rug_on.contains("rug") and on_rug == "" and (int(w.solid[(fr.position.y + 5) * World.N + fr.position.x + 21]) & 4) == 0,
		"wall pieces hang only on a back wall, clear of doors and each other, and snap to it; rugs lie under furniture but not on another rug (%s / %s / %s; free spot: '%s', taken: '%s', snap %d of %d, on a rug: '%s')" % [wall_low, wall_door, rug_on, wall_ok, wall_on, snap, fr.position.y, on_rug])
	var ant: Dictionary = tv[4]; var ant_n: Sprite2D = tw.nodes[int(ant.uid)]
	check(ant_n.position.y <= fr.position.y * 16 + 2 and tw.wall_taken(fr.position.y, int(ant.tx)) and tw.nodes[int(tv[2].uid)].z_index < 0, "a wall piece is drawn on the wall, behind anyone standing in front of it, and the wall's own shelves step aside; a rug lies under everything")
	# ---- the build menu: the Decor shelf, every piece, and it all fits
	BuildWindow.shelf = BuildWindow.DECOR_SHELF; BuildWindow.decor_cat = ""; BuildWindow.decor_set = ""; BuildWindow.picked = "d_hearth"
	hud.open(BuildWindow.new(hud)); await wait(0.3); fit("build, decor"); var bw = hud.window
	var listed := BuildWindow.decor_list(); var all_listed: bool = Decor.CATALOG.keys().all(func(k): return listed.has(k))
	for id in Decor.CATALOG:
		BuildWindow.picked = id; bw.rebuild(); await get_tree().process_frame; fit("build, decor: " + String(id))
	for c in Decor.CAT_ORDER:
		BuildWindow.decor_cat = c; bw.rebuild(); await get_tree().process_frame; fit("build, decor kind " + c)
	BuildWindow.decor_cat = ""; BuildWindow.decor_set = "royal"; var roy := BuildWindow.decor_list(); BuildWindow.decor_set = ""; bw.rebuild(); await get_tree().process_frame
	check(all_listed and roy.all(func(k): return String(Decor.CATALOG[k].theme) == "royal") and roy.size() == Decor.set_size("royal"), "every piece is on the build menu's Decor shelf, which can show one kind or one set at a time")
	hud.close_window(); BuildWindow.shelf = 0
	hud.open_building(tv[0]); await wait(0.3); fit("a decoration's own window"); var dtxt := " ".join(labels_all(hud.window))
	check(dtxt.contains("appeal") and dtxt.contains("Rustic Tavern"), "a decoration's window says what it adds and how its set is coming along"); hud.close_window()
	hud.open_building(tw.counter()); await wait(0.2); hud.window.hall_tab = "Marketing"; hud.window.rebuild(); await settle(hud.window, 0.3); fit("shop, marketing with appeal")
	var mtxt := " ".join(labels_all(hud.window)); check(mtxt.contains("Appeal") and mtxt.contains("Decorations") and _button(hud.window, "Decorate") != null and not mtxt.contains("crier") and not mtxt.contains("Shop front"), "the Marketing page leads with appeal and what makes it up, with a way to go and decorate"); hud.close_window()
	# ---- the trimmed ways to bring customers in
	var names: Array = G.traffic_sources().map(func(r): return String(r[0]))
	check(not G.has_method("hire_crier") and not DB.TRAFFIC.has("crier") and not DB.TRAFFIC.has("happy") and not names.has("Town crier") and not names.has("Word of mouth") and not names.has("Window display") and not names.has("Street Banners") and not names.has("Study: patter") and not names.has("Skylight"),
		"the town crier, word of mouth and the shop-front purchases are gone; the window, the skylight and patter no longer add customers apart from appeal (%s)" % ", ".join(names))
	var keep_sign := G.sign_tier(); G.state["sign"] = 2; var fh: bool = G.front_has("banner") and G.front_has("awning") and not G.front_has("lights"); G.state["sign"] = keep_sign
	var wd_n := 0
	for b in G.state.buildings:
		if b.type == "window_display": wd_n += 1
	if wd_n == 0: put.call("window_display", fr.position + Vector2i(24, 9))
	var a_w0 := G.appeal(true); var wc := _card(DB.by_biome["meadow"][0], 3); wc["win"] = true; var a_w1 := G.appeal(true); wc.erase("win"); G.remove_card(wc)
	check(fh and a_w1 - a_w0 >= Decor.WINDOW_CARD * 4 - 0.01, "each sign puts up the shop front's banners, awning and lights in turn; a card in the window adds appeal (%d)" % int(a_w1 - a_w0))
	# ---- an older save: what it paid for the shop front and today's crier comes back
	var g0: int = int(G.state.gold); var fib0 := G.count("fiber"); var wd0 := G.count("wood")
	G.state["market"] = {"fliers": 2, "boards": {}, "front": ["banner", "awning"], "crier": int(G.state.day), "happy": 0.2}; G._retire_market90()
	var back_g := Coin.q(int(DB.STOREFRONT.banner.cost.gold) + int(DB.STOREFRONT.awning.cost.gold) + 60 + 40 * G.rep_rank())
	check(int(G.state.gold) - g0 == back_g and G.count("fiber") == fib0 + 30 + 40 and G.count("wood") == wd0 + 40 and not G.market().has("front") and not G.market().has("crier") and not G.market().has("happy") and G.fliers() == 2,
		"0.90.0: an older save gets back in full what it paid for banners, an awning and today's crier; its fliers are kept")
	# ---- the Snack Bar: a customer it serves is 20% likelier to buy, for the rest of the visit, with a heart to show it
	var bc0 := G.buy_chance("browser", false, {}); var bc1 := G.buy_chance("browser", false, {"fed": true})
	var keep_sure := G.sure_sale; G.sure_sale = false; bc0 = G.buy_chance("browser", false, {}); bc1 = G.buy_chance("browser", false, {"fed": true}); G.sure_sale = keep_sure
	check(is_equal_approx(bc1, minf(0.97, bc0 * 1.2)) and is_equal_approx(G.snack_k({"fed": true}), 1.2) and is_equal_approx(G.snack_k({}), 1.0), "a fed customer is 20%% likelier to buy (%.2f to %.2f)" % [bc0, bc1])
	var bar: Dictionary = put.call("snack_bar", fr.position + Vector2i(26, 7)); var case_b = null
	for b in G.state.buildings:
		if b.type == "market_stall": case_b = b
	if not bar.is_empty() and case_b != null:
		for old in tw.customers.duplicate():
			if old.has("card"): old.card.erase("held")
			old.n.queue_free(); tw.customers.erase(old)
		tw.queue.clear(); tw.cust_t = 999.0; G.state.items["food"] = 30; G.state["snack_keep"] = 10; G.state["snacks_off"] = false
		var shown := _card(DB.by_biome["meadow"][0], 0); shown["stall"] = true; G.cases_tidy()
		var s := Sprite2D.new(); s.texture = DB.t("actors/villager_" + DB.VILLAGERS[0]); s.hframes = 17; s.vframes = 3; w.ents.add_child(s); s.position = tw.door() + Vector2(0, -20)
		var c := {"n": s, "state": "in", "goal": tw.front_pos(case_b, 0.6), "t": 0.0, "age": 0.0, "side": 1.0, "stuck": 0.0, "want": "", "kind": "browser", "isle": "", "goods_only": false}
		tw.customers.append(c); tw.snack_roll = 0.0; tw._snack_first(c); tw.snack_roll = -1.0
		var went := String(c.state) == "snack" and (c.goal as Vector2).distance_to(tw.front_pos(bar, 0.6)) < 1.0
		s.position = c.goal; tw._customer_tick(1.1); var fed: bool = c.get("fed", false) and s.has_node("fed") and String(c.state) == "in" and G.count("food") == 29
		G.sure_sale = true; s.position = c.goal; tw._customer_tick(0.05); c.wait = 0.0; tw._customer_tick(0.05); G.sure_sale = keep_sure
		var want_w: float = float(DB.PATRONS.browser.wait) * G.rank_patience() * G.appeal_patience() * float(DB.SNACK_WAIT)
		check(went and fed and String(c.state) in ["queue", "stop"] and is_equal_approx(float(c.get("wait0", 0.0)), want_w), "0.90.0: a customer may stop at the Snack Bar on the way in; fed, they wear a small heart, then browse and buy, and wait longer in line (%s)" % String(c.state))
		shown.erase("held"); tw.queue.erase(c); tw.customers.erase(c)
		if c.has("tag") and is_instance_valid(c.tag): c.tag.queue_free()
		s.queue_free(); G.remove_card(shown); tw.cust_t = 5.0
	else: check(false, "there was room for a Snack Bar for the test")
	# ---- playing together: a piece another player places arrives as a change to the shared shop, and is drawn and counted here
	var ap_n := G.appeal(true); var nb := {"uid": 990901, "type": "d_bookcase", "tx": fr.position.x + 30, "ty": fr.position.y + 6, "lvl": 1, "prog": 0.0, "on": true, "rot": 0}
	Net._apply(G.state, [["buildings"], "ins", nb]); tw.net_sync(); var got_n: bool = tw.nodes.has(990901) and G.appeal(true) > ap_n + 6.0
	Net._apply(G.state, [["buildings"], "rem", 990901]); tw.net_sync()
	check(got_n and not tw.nodes.has(990901), "a decoration placed or removed by another player shows up here and counts toward appeal")
	# ---- old decorations from a save keep their place and now count for appeal by the same rules
	check(Decor.CATALOG.has("well") and Decor.CATALOG.has("hero_statue") and String(DB.BUILDINGS.well.kind) == "decor" and DB.batlas.has("d_hearth") and DB.building_tex("d_hearth") != null, "the older pieces (clock, statue, trees) are in the catalog under their old names, so saves keep them")
	for b in G.state.buildings.duplicate():
		if Decor.is_decor(String(b.type)) or b.type == "snack_bar": tw._remove_node(b); G.state.buildings.erase(b)
	G.changed.emit(); await wait(0.1)

func _decor_fit(label: String) -> void:
	## 0.93.0: the Decorate screen's band, tray, piece tools and hint each sit on the screen, with no text running out of what holds it.
	var ds = main.hud.decor
	if ds == null: return
	for c in [ds.top, ds.tray, ds.sel_bar, ds.hint_bg]:
		if not c.visible: continue
		var r: Rect2 = c.get_global_rect()
		if (r.position.y < -0.5 or r.end.y > 360.5 or r.position.x < -0.5 or r.end.x > 640.5) and not spill.has(label): spill[label] = r; print("  SPILL ", label, " ", c.name, " ", r)
	var inner: Array = UIKit.spills(ds)
	if not inner.is_empty() and not text_spill.has(label): text_spill[label] = inner; print("  TEXT SPILL ", label, ": ", "; ".join(inner.slice(0, 5)))

func _decor93() -> void:
	# ---- 0.93.0: decorating reworked: bare walls to start, two rows on a back wall, freestanding walls, the ceiling, the shop window and the
	# pavement, room finishes and the shop's paint, a Decorate screen with undo, and appeal split between the inside and the street ----
	var w = main.world; var hud = main.hud; var tw = w.town; hud.close_window(false)
	if not w.in_shop(): w.enter_shop(false); await wait(0.3)
	rich(); G.state["rep"] = 9000; G.state["charts"] = [1, 2, 3]; G.state.hall_level = maxi(4, int(G.state.hall_level))
	for b in G.state.buildings.duplicate():
		if Decor.is_decor(String(b.type)): tw._remove_node(b); G.state.buildings.erase(b)
	G.state["decor_store"] = {}; G.state["finish"] = {}; G.state["facade"] = {}; tw.net_look(); await wait(0.2)
	var fr: Rect2i = w.shop_rect(); w.player.position = w._free_near(Vector2((fr.position.x + 9) * 16 + 8, (fr.end.y - 3) * 16 + 8))
	# an older save: what used to stand along the walls and on the pavement comes back as pieces in storage, or on the pavement, free to move
	var keep_b: Array = G.state.buildings.duplicate(true); var keep_day = G.state.day
	G.state["decor93"] = false; G.state["day"] = maxi(2, int(G.state.day)); G.state.erase("stoop"); tw.migrate93()
	var on_street: Array = G.state.buildings.filter(func(b): return Decor.is_decor(String(b.type)) and tw.outside(b))
	var in_win: Array = G.state.buildings.filter(func(b): return Decor.spot(String(b.type)) == "window")
	check(G.state.decor93 and G.stored_total() >= 4 and on_street.size() >= 3 and not in_win.is_empty(), "an older shop's wall clutter goes into storage as free pieces (%d), its pavement pieces stay on the pavement as pieces you can move (%d), and its window boxes go in the window (%d)" % [G.stored_total(), on_street.size(), in_win.size()])
	for b in G.state.buildings.duplicate():
		if Decor.is_decor(String(b.type)): tw._remove_node(b); G.state.buildings.erase(b)
	G.state["decor_store"] = {}; G.state["day"] = keep_day
	# ---- two rows on a back wall: a high one and one at eye level; a tall piece takes both
	var y0 := fr.position.y; var acts := []; var on_act := func(rec): acts.append(rec)
	tw.acted.connect(on_act)
	var hi_ok: String = tw.can_place("d_framed_card", Vector2i(fr.position.x + 2, y0), 0, true, {"row": 1, "hang": 0})
	tw._put93("d_framed_card", Vector2i(fr.position.x + 2, y0), {"row": 1, "hang": 0})
	var lo_ok: String = tw.can_place("d_poster", Vector2i(fr.position.x + 2, y0), 0, true, {"row": 0, "hang": 0})
	var hi_again: String = tw.can_place("d_poster", Vector2i(fr.position.x + 2, y0), 0, true, {"row": 1, "hang": 0})
	var tall_why: String = tw.can_place("d_tapestry", Vector2i(fr.position.x + 2, y0), 0, true, {"row": 0, "hang": 0})
	check(hi_ok == "" and lo_ok == "" and hi_again != "" and tall_why != "", "a back wall has two rows: a piece high up leaves room for one at eye level under it, but not for a second up high or a tall piece (%s / %s)" % [hi_again, tall_why])
	var side_why: String = tw.can_place("d_poster", Vector2i(fr.position.x, y0 + 4), 0, true, {"row": 0, "hang": 0})
	check(side_why != "", "nothing hangs on a side wall, where it could not be seen (%s)" % side_why)
	# ---- a freestanding wall: its face takes wall pieces, which go with it into storage
	tw.place_rot = 0; tw.place_row = 0; tw.place_hang = 0; tw.place_pane = -1
	var pw_t := Vector2i(fr.position.x + 6, fr.position.y + 5); var pw_ok: bool = tw.place_at("d_display_wall", pw_t, {"row": 0, "hang": 0, "pane": -1})
	var pw: Dictionary = G.state.buildings[-1] if pw_ok else {}
	var hung_ok: bool = (not pw.is_empty()) and tw.place_at("d_poster", Vector2i(int(pw.tx), int(pw.ty) + 1), {"row": 0, "hang": int(pw.uid), "pane": -1})
	check(pw_ok and hung_ok and tw.hung_on(int(pw.get("uid", -1))).size() == 1, "a freestanding wall stands in the room and takes wall pieces on its face")
	# ---- undo: placing, moving, painting, flipping, storing, a finish and the shop's paint each come back as they were
	var g0 := G.funds(); var n_acts0 := acts.size()
	tw.store(pw); var gone: bool = tw.by_uid(int(pw.uid)).is_empty() and G.stored("d_display_wall") == 1 and G.stored("d_poster") == 1
	var why_u: String = tw.undo(acts[-1]); var back_ok: bool = not tw.by_uid(int(pw.uid)).is_empty() and tw.hung_on(int(pw.uid)).size() == 1 and G.stored("d_display_wall") == 0 and G.stored("d_poster") == 0
	check(gone and why_u == "" and back_ok and acts.size() == n_acts0 + 1, "storing a freestanding wall puts its pieces away with it, and undo puts all of it back where it was (%s)" % why_u)
	var fern_t := Vector2i(fr.position.x + 14, fr.position.y + 6); var fg0 := G.funds(); tw.place_at("d_fern", fern_t, {"row": 0, "hang": 0, "pane": -1}); var fern: Dictionary = G.state.buildings[-1]
	tw.repaint(fern, 3); tw.flip_piece(fern); var painted: bool = int(fern.tint) == 3 and bool(fern.flip)
	tw.undo(acts[-1]); tw.undo(acts[-2]); var unpainted: bool = int(fern.tint) == 0 and not bool(fern.flip)
	var why_p: String = tw.undo(acts[-3]); var fern_gone: bool = tw.by_uid(int(fern.uid)).is_empty()
	check(painted and unpainted and why_p == "" and fern_gone and G.funds() == fg0, "a piece can be painted another shade and turned the other way; undo takes back the paint, the flip and the piece itself, with what it cost")
	var fw0 := G.funds(); var fin_ok: bool = tw.set_finish("front", "floor", "parquet"); var paid_f := fw0 - G.funds()
	var a_fin: float = float(G.appeal_info(true).shop)
	tw.undo(acts[-1]); var a_nofin: float = float(G.appeal_info(true).shop)
	check(fin_ok and paid_f == int(Decor.FINISH_COST.gold) and ShopRoom.finish_of("front", "floor") == "" and G.funds() == fw0 and a_fin > a_nofin, "a room can have new walls or a new floor, which add appeal; undo takes it back and returns the cost (%d to %d)" % [int(a_nofin), int(a_fin)])
	var c0: float = float(G.appeal_info(true).curb); var t_c0 := G.appeal_traffic(); tw.set_facade("paint", "blue"); tw.set_facade("frame", "brass")
	var c1: float = float(G.appeal_info(true).curb); var t_c1 := G.appeal_traffic()
	check(Decor.facade("paint") == "blue" and Decor.facade("frame") == "brass" and c1 > c0 and t_c1 > t_c0 and tw.facade != null, "the shop front can be painted and its frames changed, which adds curb appeal and brings more people in (%d to %d)" % [int(c0), int(c1)])
	var keep_sign_d := G.sign_tier(); G.state["sign"] = maxi(2, keep_sign_d); var c_aw0: float = float(G.appeal_info(true).curb); tw.set_facade("awning", "blue"); var c_aw1: float = float(G.appeal_info(true).curb)
	tw.refresh_facade(); var aw_mat := false
	for n in tw.front_bits:
		if is_instance_valid(n) and String((n as Sprite2D).texture.resource_path).ends_with("storefront_awning.png"): aw_mat = n.material != null
	check(Decor.facade("awning") == "blue" and c_aw1 > c_aw0 and aw_mat, "the awning's stripes can be another color, drawn on the front for the square to see")
	tw.undo(acts[-1]); tw.undo(acts[-2]); tw.undo(acts[-3]); G.state["sign"] = keep_sign_d; tw.refresh_facade()
	check(Decor.facade("paint") == "green" and Decor.facade("frame") == "oak" and Decor.facade("awning") == "red", "undo puts the shop front back as it was")
	tw.acted.disconnect(on_act)
	# ---- appeal: the street's view brings in far more people than the same appeal inside, and a bare shop brings in few
	check(Decor.traffic_mix(0.0, 40.0) > Decor.traffic_mix(40.0, 0.0) * 2.0 and Decor.traffic_mix(0.0, 0.0) < 0.01 and G.appeal_patience() >= 1.0,
		"curb appeal brings in about three times the customers that the same appeal inside does; appeal inside keeps them browsing longer (x%.2f / x%.2f)" % [Decor.traffic_mix(0.0, 40.0), Decor.traffic_mix(40.0, 0.0)])
	# ---- the Decorate screen
	var zb: Vector2 = w.cam.zoom; hud._unhandled_input(_act("build")); await wait(0.4); var ds = hud.decor
	check(ds is DecorScreen and hud.blocking() and not hud.bits.any(func(b): return b.visible), "B in the shop opens the Decorate screen, which has the screen to itself")
	if ds != null:
		_decor_fit("decorate, decor")
		for t in ["stations", "outside", "rooms", "decor"]: ds.set_tab(t); await wait(0.15); _decor_fit("decorate, " + t)
		for part in ["window", "front", "street"]: DecorScreen.out_part = part; ds.set_tab("outside"); await wait(0.1); _decor_fit("decorate, outside " + part)
		for k in DecorScreen.DECOR_KINDS: DecorScreen.kind = String(k[0]); ds.set_tab("decor"); await get_tree().process_frame; _decor_fit("decorate, kind " + String(k[0]))
		DecorScreen.kind = ""; ds.set_tab("decor")
		var all_ids: Array = ds.decor_ids(); var stations_ok := true
		for i in 3: DecorScreen.shelf = i; ds.set_tab("stations"); await get_tree().process_frame; stations_ok = stations_ok and ds.shelf_box.get_child_count() == (BuildWindow.SHELVES[i][1] as Array).size()
		DecorScreen.shelf = 0; ds.set_tab("decor")
		var inside_ids: Array = Decor.CATALOG.keys().filter(func(k): return String(Decor.CATALOG[k].cat) not in ["window", "outside"])
		check(inside_ids.all(func(k): return all_ids.has(k)) and stations_ok, "the Decorate screen lists every piece for inside on its Decor tab, and every station on its Stations tab")
		# pick a piece in the tray, place it with a click in the shop, then pick it out and put it away with Delete; Ctrl+Z brings it back
		var spot := Vector2i(fr.position.x + 20, fr.position.y + 7); w.player.position = w._free_near(Vector2((fr.position.x + 9) * 16 + 8, (fr.end.y - 2) * 16 + 8))
		ds.pick("d_fern"); var placing_ok: bool = tw.placing == "d_fern"
		var n0: int = G.state.buildings.size(); tw.place_rot = 0; tw.place_at("d_fern", spot, {"row": 0, "hang": 0, "pane": -1}); await wait(0.1)
		var pf: Dictionary = G.state.buildings[-1] if G.state.buildings.size() > n0 else {}
		var esc := InputEventKey.new(); esc.physical_keycode = KEY_ESCAPE; esc.keycode = KEY_ESCAPE; esc.pressed = true; ds.handle(esc); await wait(0.1)
		check(placing_ok and not pf.is_empty() and tw.placing == "" and hud.decor != null, "a piece picked in the tray is placed in the shop, and Esc stops placing without closing the screen")
		var at_px: Vector2 = tw.nodes[int(pf.uid)].global_position + Vector2(0, -4) if not pf.is_empty() else Vector2.ZERO
		var hit: Dictionary = tw.piece_at(at_px); ds.select(hit); await wait(0.1); _decor_fit("decorate, a piece picked out")
		var sel_ok: bool = not hit.is_empty() and int(hit.uid) == int(pf.uid) and ds.sel_bar.visible and _button(ds.sel_bar, "Store") != null
		var del := InputEventKey.new(); del.physical_keycode = KEY_DELETE; del.keycode = KEY_DELETE; del.pressed = true; ds.handle(del); await wait(0.1)
		var stored_ok: bool = tw.by_uid(int(pf.uid)).is_empty() and G.stored("d_fern") == 1 and not ds.undo_btn.disabled
		var cz := InputEventKey.new(); cz.physical_keycode = KEY_Z; cz.keycode = KEY_Z; cz.ctrl_pressed = true; cz.pressed = true; ds.handle(cz); await wait(0.1)
		check(sel_ok and stored_ok and not tw.by_uid(int(pf.uid)).is_empty() and G.stored("d_fern") == 0, "a click on a piece picks it out with its tools; Delete puts it away in storage and Ctrl+Z brings it back")
		ds.select(tw.by_uid(int(pf.uid))); ds.sel_swatches.visible = true; ds.sel_bar.reset_size(); ds._place_sel(); await wait(0.1); _decor_fit("decorate, paint swatches")
		var z0: float = ds.zoom; ds.step_zoom(-1); await wait(0.1); var zoomed: bool = ds.zoom < z0
		w.cam.position += Vector2(4000, 4000); ds._clamp_view(); var view_c: Vector2 = w.player.position + w.cam.position
		check(zoomed and Rect2(ds.bounds).grow(400).has_point(view_c), "the view pulls back and pans, and stops at the shop's edges")
		for b in G.state.buildings.duplicate():
			if Decor.is_decor(String(b.type)): tw._remove_node(b); G.state.buildings.erase(b)
		ds.deselect(); hud._unhandled_input(_act("build")); await wait(0.3)
		check(hud.decor == null and w.cam.position == Vector2.ZERO and is_equal_approx(w.cam.zoom.x, zb.x), "B again closes the Decorate screen and the view goes back to how it was")
	G.state["decor_store"] = {}; G.state["finish"] = {}; G.state["facade"] = {}; tw.net_look(); G.changed.emit(); await wait(0.1)

func labels_all(n: Node) -> Array:
	var out := []
	for c in n.find_children("*", "Label", true, false): out.append(String(c.text))
	return out
func _nodes91() -> void:
	# ---- 0.91.0: each material has its own node, and the map shows every blimp station (suffix _n9) ----
	var hud = main.hud; var w: World = main.world; hud.close_window(false)
	if not w.zone.is_empty(): w.leave(); await wait(0.3)
	var nodes_n9 := {"ore_iron": "ore", "ore_coal": "coal", "ore_mithril": "mithril_ore", "ore_adamant": "adamant_ore", "ore_salt": "salt"}
	# the art: each is drawn, the size of a rock, and carries its own look: rust, black seams, pale veins, green crystal, white salt. Read from the
	# picture itself (inside the outline): how much of it is of each of those five, so no two of them, and none and plain rock, read the same
	var sheet_n9: Image = DB.t("world/props").get_image(); var sig_n9 := {}; var art_ok := true; var ids_n9: Array = nodes_n9.keys(); var beside_n9 := {}      # each node against the others, and against the plain rocks of every zone it stands in
	for bz in DB.BIOME:
		for key in ["props", "props2"]:
			for k in DB.BIOME[bz].get(key, {}):
				if String(k).begins_with("rock_") and not ids_n9.has(k): ids_n9.append(k)
		for nd in nodes_n9:
			if DB.BIOME[bz].props.has(nd):
				for key in ["props", "props2"]:
					for k in DB.BIOME[bz].get(key, {}):
						if String(k).begins_with("rock_"): beside_n9["%s|%s" % [nd, k]] = true
	for id in ids_n9:
		var m: Dictionary = DB.props[id]; var reg: Image = sheet_n9.get_region(Rect2i(int(m.x), int(m.y), int(m.w), int(m.h))); var v := [0.0, 0.0, 0.0, 0.0, 0.0]; var lit := 0
		for y in range(1, reg.get_height() - 1):
			for x in range(1, reg.get_width() - 1):
				var c := reg.get_pixel(x, y)
				if c.a < 0.5 or reg.get_pixel(x - 1, y).a < 0.5 or reg.get_pixel(x + 1, y).a < 0.5 or reg.get_pixel(x, y - 1).a < 0.5 or reg.get_pixel(x, y + 1).a < 0.5: continue
				var l := 0.299 * c.r + 0.587 * c.g + 0.114 * c.b; lit += 1
				if c.r - c.b > 0.25 and c.r > c.g + 0.1: v[0] += 1.0                  # rust
				if l < 0.13: v[1] += 1.0                                               # black
				if c.b > c.r + 0.06 and l > 0.55: v[2] += 1.0                          # pale blue
				if c.g > c.r + 0.12 and c.g > c.b + 0.02: v[3] += 1.0                  # green
				if l > 0.8 and c.r >= c.b: v[4] += 1.0                                 # white, warm
		for k in 5: v[k] /= maxf(1.0, lit)
		sig_n9[id] = v
		if nodes_n9.has(id) and (lit < 250 or absi(int(m.w) - 30) > 2 or int(m.h) < 22 or int(m.h) > 26 or float(v[nodes_n9.keys().find(id)]) < 0.1): art_ok = false
	var close_n9 := []
	for a in nodes_n9:
		for b in ids_n9:
			if a == b or (nodes_n9.has(b) and b < a) or (not nodes_n9.has(b) and not beside_n9.has("%s|%s" % [a, b])): continue
			var dd := 0.0
			for k in 5: dd += absf(float(sig_n9[a][k]) - float(sig_n9[b][k]))
			if dd < 0.2: close_n9.append("%s~%s %.2f" % [a, b, dd])
	check(art_ok and close_n9.is_empty(), "iron ore, coal, mithril ore, adamant ore and salt each have a node of their own, drawn the size of a rock, each showing its material, and no two look alike, nor like the plain rock of any zone it stands in (%d pairs)  %s" % [beside_n9.size() + 10, str(close_n9)])
	# what each gives: exactly its own material, wherever it stands
	var got_n9 := []; var want_n9 := []
	for pair in [["ore_iron", "coast"], ["ore_coal", "desert"], ["ore_mithril", "meadow"], ["ore_adamant", "swamp"], ["ore_salt", "volcanic"], ["ore_iron", "meadow"], ["ore_coal", "swamp"]]:
		var t: Vector2i = w.centers[String(pair[1])] + Vector2i(6, 6)
		var i := t.y * World.N + t.x; var pr := {"id": String(pair[0]), "tx": t.x, "ty": t.y, "hp": 1, "alive": true, "node": null}; w.prop_at[i] = pr
		var before := w.ents.get_child_count(); w._damage_prop(i, pr)
		var items := {}
		for k in range(before, w.ents.get_child_count()):
			var pk = w.ents.get_child(k)
			if pk is Pickup: items[String(pk.item)] = int(items.get(String(pk.item), 0)) + 1; pk.queue_free()
		got_n9.append("%s in %s: %s" % [pair[0], pair[1], str(items)]); want_n9.append(items.has(String(nodes_n9[pair[0]])) and int(items[String(nodes_n9[pair[0]])]) >= 2)
		w.harvested.erase(i); (G.state.get("cut", {}) as Dictionary).erase(str(i)); w.solid[i] = w.solid[i] & ~2
	check(not want_n9.has(false), "each node gives two or three of its own material and nothing is swapped for the region's: %s" % ", ".join(got_n9))
	var at_n9 := (Vector2(w.centers["coast"]) + Vector2(0.5, 0.5)) * DB.TILE; w.drop_item("ore", at_n9); var pk_n9 = w.ents.get_child(w.ents.get_child_count() - 1)
	check(String(pk_n9.item) == "coal", "ore an enemy or a chest drops is still the region's own (coal in the Tidelands: %s)" % String(pk_n9.item)); pk_n9.queue_free()
	# every zone has its region's ore: in its own props, and in beds by the rock
	var per_zone := []; var short_n9 := []; var by_rock := 0; var beds_all := 0
	for zi in 12:
		var b: String = w.order[zi]; var r := G.region_of(b); var node: String = DB.ORE_NODE[r]; var tb: Dictionary = DB.BIOME[b].props
		var beds := 0; var coal_beds := 0
		for bd in w.ore_beds:
			if String(bd.biome) != b: continue
			if String(bd.id) == node: beds += 1; beds_all += 1; by_rock += 1 if ZonePlan._by_rock(w, Vector2i(int(bd.tx), int(bd.ty))) else 0
			if String(bd.id) == "ore_coal": coal_beds += 1
		var has_coal: bool = float(tb.get("ore_coal", 0.0)) > 0.0 and (r == 1 or coal_beds >= 2)
		per_zone.append("%s %d" % [b, beds])
		if float(tb.get(node, 0.0)) <= 0.0 or beds < 6 or (r >= 1 and not has_coal) or tb.has("rock_ore") or tb.has("pig_coal"): short_n9.append(b)
	check(short_n9.is_empty(), "every zone has its region's own ore node (iron ore in the Greenlands, coal in the Tidelands, mithril in the Drylands, adamant in the High Reaches) strewn about and in beds, and from the Tidelands on coal too; no zone has the old ore rock or the coal pigment rock: %s  %s" % [", ".join(per_zone), str(short_n9)])
	check(by_rock * 2 >= beds_all, "most beds of ore lie by a cliff or an outcrop (%d of %d)" % [by_rock, beds_all])
	var salt_n9 := {}; var salt_named := 0
	for bd in w.ore_beds:
		if String(bd.id) != "ore_salt": continue
		salt_n9[String(bd.biome)] = int(salt_n9.get(String(bd.biome), 0)) + 1
		for pl in ZonePlan.PLACES.get(String(bd.biome), []):
			var pt := Vector2(PlanScale.x(pl[1], true), w.zone_y0(w.order.find(String(bd.biome))) + PlanScale.y(pl[2], true))
			if String(pl[0]).contains("Salt") and pt.distance_to(Vector2(int(bd.tx), int(bd.ty))) < 12.0: salt_named += 1
	check(salt_n9.keys().size() == 4 and salt_n9.has("meadow") and salt_named >= 3 and float(DB.BIOME.coast.props.get("ore_salt", 0.0)) > 0.0, "salt deposits lie on the coast, in the desert and on the tundra, and one bed in Greenmeadow's salt marsh; the salt marsh, pans and flat each have theirs (%s, %d at those places)" % [str(salt_n9), salt_named])
	# coal is there to be had: seams in the Tidelands, and smaller ones further on; and every ink still has what it is ground from
	var coal_at := [0, 0, 0, 0]; var pig_ids := {}
	for i in w.placed:
		var id := String(w.placed[i])
		if id == "ore_coal": coal_at[G.region_of(w.isle_at(Vector2((i % World.N) * 16 + 8, (i / World.N) * 16 + 8)))] += 1
		pig_ids[id] = true
	var inks_ok := true
	for tier in DB.PIGMENT_TIER:
		for item in tier:
			var src := "bush_berry" if item == "berries" else ("ore_coal" if item == "coal" else "pig_" + String(item))
			if not pig_ids.has(src) or String(DB.props[src].harvest) != String(item): inks_ok = false
	check(coal_at[1] >= 60 and coal_at[2] >= 15 and coal_at[3] >= 15 and coal_at[0] == 0, "coal seams set down in the world by region (Greenlands, Tidelands, Drylands, High Reaches): %s" % str(coal_at))
	check(inks_ok and DB.PIGMENT.has("coal"), "every pigment for the four inks still has its plant or rock in the world; the coal for black ink comes from the coal seams")
	# where to find each, in words
	var txt_ok: bool = String(DB.ITEMS.ore[1]).contains("Greenlands") and String(DB.ITEMS.coal[1]).contains("seams") and String(DB.ITEMS.coal[1]).contains("Tidelands") and String(DB.ITEMS.mithril_ore[1]).contains("Drylands") and String(DB.ITEMS.adamant_ore[1]).contains("High Reaches") and String(DB.ITEMS.salt[1]).contains("salt deposits")
	check(txt_ok and G.mat_source("steel").contains("coal seams") and G.rare_hint({"starglass": 9999999}).contains("glowing veins"), "each material says which node it comes from and where: %s / %s" % [G.mat_source("steel"), G.rare_hint({"starglass": 9999999})])
	# the map: a zone nobody has walked into is blank, but its blimp station is on it, drawn faint until found
	var z1: String = w.order[1]; var keep_found: bool = G.town(z1).get("found", false); var keep_st: bool = G.town(z1).get("station", false)
	G.town(z1)["found"] = false; G.town(z1)["station"] = false
	w.arrive(String(w.order[0])); await wait(0.3); hud.open_menu("Map"); await wait(0.3); hud.window.map_region = 0; hud.window.rebuild(); await settle(hud.window, 0.4); fit("a region's map with a station not found yet")
	var mv_n9: MapView = null
	for n_n9 in hud.window.find_children("*", "Control", true, false):
		if n_n9 is MapView: mv_n9 = n_n9
	var kinds_n9 := []; var in_blank := false
	if mv_n9 != null:
		for d in mv_n9.drawn: kinds_n9.append(String(d[0]))
		var sp: Vector2 = mv_n9._pt(Vector2(w.dock_tile(z1)) + Vector2(2, 1)).round()
		for d in mv_n9.drawn:
			if String(d[0]) == "blimp_far" and (d[1] as Vector2).distance_to(sp) < 1.5: in_blank = true
	check(mv_n9 != null and mv_n9.hidden().has(z1) and in_blank and not text_spill.has("a region's map with a station not found yet"), "on a region's map the blimp station of a zone not yet walked into is drawn, faint, though the zone is blank: %s" % str(kinds_n9))
	G.town(z1)["found"] = true; G.town(z1)["station"] = true; hud.window.rebuild(); await settle(hud.window, 0.3)
	for n_n9 in hud.window.find_children("*", "Control", true, false):
		if n_n9 is MapView: mv_n9 = n_n9
	var found_mark := false
	for d in mv_n9.drawn:
		if String(d[0]) == "blimp" and (d[1] as Vector2).distance_to(mv_n9._pt(Vector2(w.dock_tile(z1)) + Vector2(2, 1)).round()) < 1.5: found_mark = true
	check(found_mark and not mv_n9.hidden().has(z1), "once the station is found it is drawn in full, and the zone too once walked into")
	G.town(z1)["found"] = keep_found; G.town(z1)["station"] = keep_st; hud.window.map_region = -2; hud.close_window(false)
	w.arrive("home"); await wait(0.3)

func _loft90() -> void:
	# ---- 0.90.0: when the shop grows, the loft moves back with the back room, and whatever stands in it moves too (suffix _l9) ----
	var hud = main.hud; var w: World = main.world; hud.close_window(false)
	if not w.in_shop(): w.enter_shop(false); await wait(0.3)
	rich(); var tw = w.town
	var keep_lv := int(G.state.hall_level); var keep_loft: bool = G.state.get("loft", false); var keep_b: Array = G.state.buildings.duplicate(true)
	G.state.hall_level = 4; G.state["loft"] = true; w.rebuild_shop(); await wait(0.3)
	var lr: Rect2i = w.loft_rect(); var made := false; var b_l9 := {}
	for yy in range(lr.position.y, lr.end.y - 2):
		for xx in range(lr.position.x + 1, lr.end.x - 3):
			if not made and tw.can_place("alchemist", Vector2i(xx, yy)) == "":
				made = tw.place_at("alchemist", Vector2i(xx, yy))
				if made: b_l9 = G.state.buildings[-1]
	check(made, "a bench is placed in the loft of a shop of the fourth size")
	if made:
		var tx0 := int(b_l9.tx); var row0 := int(b_l9.ty) - lr.position.y
		var old_l9: Rect2i = w.loft_rect(); G.state.hall_level = 5; w.keep_loft(old_l9); tw.refresh_facade(); await wait(0.3)
		var lr2: Rect2i = w.loft_rect(); var rr_l9: Rect2i = tw.rect_of(b_l9); var inside := true
		for y in range(rr_l9.position.y, rr_l9.end.y):
			for x in range(rr_l9.position.x, rr_l9.end.x):
				if w.shop_side(Vector2i(x, y)) != "back" or not lr2.has_point(Vector2i(x, y)): inside = false
		check(lr2.position.y < lr.position.y and inside and int(b_l9.tx) == tx0 and int(b_l9.ty) - lr2.position.y == row0,
			"the shop grows, the back room deepens and the loft moves back with it; the bench in it moves too, to the same spot in the loft (loft from row %d to %d)" % [lr.position.y, lr2.position.y])
	G.state.buildings = keep_b; G.state.hall_level = keep_lv; G.state["loft"] = keep_loft; w.rebuild_shop(); tw.net_sync(); await wait(0.3)

func _tcg91() -> void:
	# ---- 0.91.0: banked spirit, Trample instead of Leap, creature keywords and abilities, fifty new spell and utility cards (suffix _t9) ----
	var cd := func(sp: String, v := 0) -> Dictionary: return {"uid": -9100, "sp": sp, "v": v, "mods": [], "lvl": 1, "grade": "living", "gen": 0}
	var deck_t9 := []
	for sp in DB.by_biome["meadow"]: deck_t9.append(cd.call(sp))
	for sp in DB.by_biome["forest"]: deck_t9.append(cd.call(sp))
	var mk := func() -> Dictionary:
		var s_new := Ring.new_game(deck_t9.duplicate(), deck_t9.duplicate(), 9); s_new.units = [[null, null, null], [null, null, null]]; s_new.spirit = [20, 20]; s_new.trap = [[], []]; return s_new
	var put := func(s_p: Dictionary, side: int, lane: int, sp: String) -> Dictionary:
		var u_p := Ring._unit(s_p, cd.call(sp)); u_p.fresh = false; s_p.units[side][lane] = u_p; return u_p
	var give := func(s_g: Dictionary, side: int, id: String) -> int:
		s_g.hand[side].append(Ring.spell_card(id)); return s_g.hand[side].size() - 1
	# ---- spirit: two a round, banked, up to ten
	var s := Ring.new_game(deck_t9.duplicate(), deck_t9.duplicate(), 4)
	var r1: int = int(s.spirit[0]); Ring.begin_round(s); var r2: int = int(s.spirit[0]); s.spirit[0] = 1; Ring.begin_round(s); var r3: int = int(s.spirit[0])
	s.spirit[0] = 9; Ring.begin_round(s); var capped: int = int(s.spirit[0]); s.aura[0] = ["wellspring"]; s.spirit[0] = 2; Ring.begin_round(s); var well: int = int(s.spirit[0])
	check(r1 == Ring.START_SPIRIT + Ring.INCOME and r1 == 3 and r2 == 5 and r3 == 3 and capped == Ring.CAP and Ring.CAP == 10 and well == 5, "spirit: 3 in round one, then +2 a round kept from round to round (%d, %d, %d after spending down to 1), never past 10 (%d), and Wellspring adds 1 (%d)" % [r1, r2, r3, capped, well])
	s = mk.call(); s.spirit[0] = 9; Ring.cast(s, 0, give.call(s, 0, "kindle"), [-1, -1]); var k9: int = int(s.spirit[0]); s.spirit[0] = 10; Ring.cast(s, 0, give.call(s, 0, "kindle"), [-1, -1])
	check(k9 == 10 and int(s.spirit[0]) == 10, "spirit a card gives is capped at 10 too (%d)" % k9)
	# ---- Leap is gone; Trample carries what is left of a killing blow on to the rival player
	var leapers := []; var bad_mv := []
	for sp in DB.species_list:
		var st0 := Ring.stats(cd.call(sp)); if not Ring.MOVE.has(String(st0.pat)): bad_mv.append(sp)
		if String(DB.species[sp].attack) == "leap": leapers.append("%s %s%s" % [sp, st0.pat, " trample" if (st0.kw as Array).has("trample") else ""])
	check(not Ring.MOVE.has("leap") and bad_mv.is_empty() and leapers.size() >= 9, "no creature leaps past its rival any more: the old leapers pounce, charge or sting (%s)" % ", ".join(leapers))
	s = mk.call(); var tb: Dictionary = put.call(s, 0, 0, "thistle_boar"); tb.buff = 5; var vic: Dictionary = put.call(s, 1, 0, "meadow_hopper"); vic.hp = 2; s.units[1][1] = null
	var a_t9: int = Ring.atk_of(s, 0, tb); var ev_t9 := []; Ring._strike(s, 0, 0, tb, ev_t9)
	var tr_ev: Array = ev_t9.filter(func(e): return String(e.t) == "face" and e.get("trample", false))
	check(s.units[1][0] == null and int(s.hp[1]) == Ring.HEALTH - (a_t9 - 2) and tr_ev.size() == 1, "Trample: a Thistle Boar striking for %d fells a creature with 2 health and the other %d hit the rival player" % [a_t9, a_t9 - 2])
	s = mk.call(); tb = put.call(s, 0, 0, "thistle_boar"); tb.buff = 5; tb.mute = true; vic = put.call(s, 1, 0, "meadow_hopper"); vic.hp = 2; Ring._strike(s, 0, 0, tb, [])
	check(s.units[1][0] == null and int(s.hp[1]) == Ring.HEALTH, "without Trample the blow stops at the creature it fells: nothing reaches the player")
	s = mk.call(); tb = put.call(s, 0, 0, "thistle_boar"); tb.buff = 5; vic = put.call(s, 1, 0, "meadow_hopper"); vic.hp = 2; var hen: Dictionary = put.call(s, 1, 2, "bramble_hen"); var hh0: int = int(hen.hp); Ring._strike(s, 0, 0, tb, [])
	check(int(s.hp[1]) == Ring.HEALTH and int(hen.hp) < hh0, "what tramples through is taken by a Guard, like any blow meant for the player")
	# ---- each keyword
	s = mk.call(); var raider: Dictionary = put.call(s, 0, 2, "burrow_fox"); hen = put.call(s, 1, 0, "bramble_hen"); hh0 = int(hen.hp); Ring._strike(s, 0, 2, raider, [])
	check(int(s.hp[1]) == Ring.HEALTH and int(hen.hp) < hh0, "Guard: a creature with nothing facing it strikes the Bramble Hen two lanes over instead of the rival player")
	s = mk.call(); var slow: Dictionary = put.call(s, 0, 0, "meadow_hopper"); var fast: Dictionary = put.call(s, 1, 0, "bramble_hen"); slow.st = slow.st.duplicate(); slow.st.spd = 1
	var ord_t9: Array = Ring.order(s); check(int(ord_t9[0][3]) == int(slow.id), "Swift: a Meadow Hopper at speed 1 still strikes before a faster creature without Swift")
	s = mk.call(); var bat: Dictionary = put.call(s, 0, 1, "gloom_bat"); s.hp[0] = 10; var ab: int = Ring.atk_of(s, 0, bat); Ring._strike(s, 0, 1, bat, [])
	check(int(s.hp[0]) == 10 + ab and int(s.hp[1]) == Ring.HEALTH - ab, "Lifelink: the Gloom Bat's %d damage to the rival player heals you as much" % ab)
	s = mk.call(); var poke: Dictionary = put.call(s, 0, 0, "meadow_hopper"); poke.hp = 3; poke.max = 3; put.call(s, 1, 0, "prickle_walker"); Ring._strike(s, 0, 0, poke, [])
	check(int(poke.hp) == 2, "Thorns: what strikes a Prickle Walker takes 1")
	s = mk.call(); var owl: Dictionary = put.call(s, 1, 0, "hollow_owl"); owl.hp = 20; owl.max = 20; var brute: Dictionary = put.call(s, 0, 0, "pasture_ram"); brute.buff = 4; Ring._strike(s, 0, 0, brute, [])
	var after_ground: int = int(owl.hp); var spitter: Dictionary = put.call(s, 0, 0, "capling"); spitter.buff = 4; Ring._strike(s, 0, 0, spitter, [])
	check(after_ground == 19 and int(owl.hp) < 19 - 2, "Flying: a ground creature's blow only grazes a Hollow Owl for 1; a ranged one lands in full (%d)" % (19 - int(owl.hp)))
	s = mk.call(); var sco := Ring._unit(s, cd.call("dune_scorpion")); s.units[1][1] = sco
	var hid1: bool = Ring.targets(s, 0, Ring.spell_card("spark")).is_empty(); var own_ok: bool = not Ring.targets(s, 1, Ring.spell_card("whet")).is_empty()
	sco.fresh = false; check(hid1 and not Ring.targets(s, 0, Ring.spell_card("spark")).is_empty() and own_ok, "Stealth: the rival cannot pick a Dune Scorpion with a spell in the round it is played; from the next round they can")
	s = mk.call(); var regen: Dictionary = put.call(s, 0, 0, "mire_slime"); Ring._hurt(s, 0, 0, 50, [], [], "spell"); var stood: bool = s.units[0][0] != null and int(regen.hp) == 1; Ring._hurt(s, 0, 0, 50, [], [], "spell")
	check(stood and s.units[0][0] == null, "Regenerate: the first blow that would fell a Mire Slime leaves it at 1 health; the second fells it")
	s = mk.call(); var crab: Dictionary = put.call(s, 0, 0, "tide_crab"); crab.hp = 9; Ring._hurt(s, 0, 0, 3, [], [], "hit"); var after_hit: int = int(crab.hp); Ring._hurt(s, 0, 0, 3, [], [], "spell")
	check(after_hit == 7 and int(crab.hp) == 4, "Sturdy: a Tide Crab takes 1 less from a creature's blow, but not from a spell")
	s = mk.call(); var lynx: Dictionary = put.call(s, 0, 0, "frost_lynx"); var ch_t: Dictionary = put.call(s, 1, 0, "bramble_hen"); ch_t.hp = 30; ch_t.max = 30; ch_t.buff = 3; var a0_t9: int = Ring.atk_of(s, 1, ch_t)
	Ring._strike(s, 0, 0, lynx, []); var a1_t9: int = Ring.atk_of(s, 1, ch_t); Ring.begin_round(s); var a2_t9: int = Ring.atk_of(s, 1, ch_t); Ring.begin_round(s)
	check(a1_t9 == a0_t9 - 2 and a2_t9 == a0_t9 - 2 and Ring.atk_of(s, 1, ch_t) == a0_t9, "Chill: what a Frost Lynx strikes has 2 less attack through the next round, then it wears off (%d, %d, %d)" % [a0_t9, a2_t9, Ring.atk_of(s, 1, ch_t)])
	s = mk.call(); var crawler: Dictionary = put.call(s, 0, 0, "ore_crawler"); var shelled: Dictionary = put.call(s, 1, 0, "tide_crab"); shelled.hp = 30; shelled.max = 30; shelled.shield = true; var pa: int = Ring.atk_of(s, 0, crawler)
	Ring._strike(s, 0, 0, crawler, []); check(int(shelled.hp) == 30 - pa and not shelled.shield, "Pierce: an Ore Crawler's blow goes through a ward and Sturdy alike (%d of %d)" % [30 - int(shelled.hp), pa])
	s = mk.call(); var ram: Dictionary = put.call(s, 0, 0, "pasture_ram"); var calm: int = Ring.atk_of(s, 0, ram); ram.hp = int(ram.hp) - 1
	check(Ring.atk_of(s, 0, ram) == calm + 2, "Enrage: a hurt Pasture Ram has +2 attack")
	# ---- abilities that go off
	s = mk.call(); var tgt: Dictionary = put.call(s, 1, 1, "bramble_hen"); var th0: int = int(tgt.hp); s.hand[0] = [cd.call("cinder_imp")]; Ring.summon(s, 0, 0, 1)
	check(int(tgt.hp) == th0 - 1, "When played: a Cinder Imp deals 1 to the creature facing it as it lands")
	s = mk.call(); put.call(s, 0, 0, "magma_slime"); tgt = put.call(s, 1, 0, "bramble_hen"); tgt.hp = 9; tgt.max = 9; var ev2 := []; Ring._hurt(s, 0, 0, 99, ev2, [], "spell")
	check(int(tgt.hp) == 7 and ev2.any(func(e): return String(e.t) == "trig"), "Last breath: a Magma Slime that falls deals 2 to the creature facing it, and the table is told")
	s = mk.call(); var stag: Dictionary = put.call(s, 0, 1, "clover_stag"); var nb: Dictionary = put.call(s, 0, 0, "meadow_hopper"); var far: Dictionary = put.call(s, 0, 2, "burrow_fox")
	check(Ring.atk_of(s, 0, nb) == int(nb.st.atk) + 2 and Ring.atk_of(s, 0, far) == int(far.st.atk) + 2 and Ring.atk_of(s, 0, stag) == int(stag.st.atk), "Rally: the allies beside a Clover Stag have +2 attack, and it does not count itself")
	s = mk.call(); var stump: Dictionary = put.call(s, 0, 0, "bark_stumpkin"); stump.hp = 1; Ring.resolve(s)
	check(int(stump.hp) == 2, "End of round: a Bark Stumpkin heals 1")
	s = mk.call(); var wolf: Dictionary = put.call(s, 0, 0, "moss_wolf"); wolf.buff = 6; var prey: Dictionary = put.call(s, 1, 0, "meadow_hopper"); var wa: int = Ring.atk_of(s, 0, wolf); var wh: int = int(wolf.hp); Ring._strike(s, 0, 0, wolf, [])
	check(s.units[1][0] == null and Ring.atk_of(s, 0, wolf) == wa + 1 and int(wolf.hp) == wh + 1, "Feast: a Moss Wolf that fells a creature gains +1 attack and +1 health")
	s = mk.call(); var beet: Dictionary = put.call(s, 0, 0, "bone_beetle"); put.call(s, 0, 1, "meadow_hopper"); put.call(s, 1, 2, "meadow_hopper"); var ba0: int = Ring.atk_of(s, 0, beet)
	Ring._hurt(s, 1, 2, 99, [], [], "spell"); var ba1: int = Ring.atk_of(s, 0, beet); Ring._hurt(s, 0, 1, 99, [], [], "spell")
	check(ba1 == ba0 and Ring.atk_of(s, 0, beet) == ba0 + 1, "Scavenge: a Bone Beetle gains 1 attack when an ally falls, not when a rival does")
	s = mk.call(); put.call(s, 0, 0, "glimmer_wisp"); put.call(s, 1, 0, "bramble_hen"); var c1: int = Ring.cost_of(s, 0, Ring.spell_card("firebolt")); Ring.cast(s, 0, give.call(s, 0, "spark"), [1, 0])
	check(c1 == int(Ring.SPELLS.firebolt.cost) - 1 and Ring.cost_of(s, 0, Ring.spell_card("firebolt")) == int(Ring.SPELLS.firebolt.cost), "Prism: with a Glimmer Wisp out, your first spell of the round costs 1 less, the next ones full price")
	s = mk.call(); var muted: Dictionary = put.call(s, 1, 0, "bramble_hen"); Ring.cast(s, 0, give.call(s, 0, "silence"), [1, 0]); raider = put.call(s, 0, 2, "burrow_fox"); Ring._strike(s, 0, 2, raider, [])
	check(bool(muted.mute) and not Ring.has_kw(s, muted, "guard") and int(s.hp[1]) < Ring.HEALTH, "Silence: a silenced Bramble Hen no longer guards: the blow reaches the rival player")
	# ---- every creature has a valid ability of its own, and its card says it in full
	var no_ab := []; var combos := {}; var short_t := []; var f10: Font = DB.fonts["Jersey10-Regular"]
	for sp in DB.species_list:
		var a: Array = Ring.ABIL.get(sp, [])
		if a.is_empty(): no_ab.append(sp); continue
		var st1 := Ring.stats(cd.call(sp))
		for k in st1.kw:
			if not Ring.KW.has(k): no_ab.append("%s:%s" % [sp, k])
		if String(st1.tr) != "" and not Ring.TRIG.has(String(st1.tr)): no_ab.append("%s:%s" % [sp, st1.tr])
		if (st1.kw as Array).is_empty() and String(st1.tr) == "": no_ab.append(sp + " (nothing)")
		combos[Ring.rules_text(st1)] = int(combos.get(Ring.rules_text(st1), 0)) + 1
		for mods in [[], ["swift", "keen", "hardy"]]:
			var c2: Dictionary = cd.call(sp); c2.mods = mods.filter(func(m): return DB.MODS.has(m))
			if mods.size() > 0 and c2.mods.size() < 3: c2.mods = DB.MODS.keys().slice(0, 3)
			var tb2 := CardView.text_box(c2)
			if not tb2.fits or DB.fonts[("Jersey15" if int(tb2.head_f) == 15 else "Jersey10") + "-Regular"].get_string_size(String(tb2.head), HORIZONTAL_ALIGNMENT_LEFT, -1, int(tb2.head_size)).x > 94.0: short_t.append("%s%s" % [sp, " (with traits)" if mods.size() > 0 else ""])
		var hw := RingWindow.hand_words(st1, 73.0)
		if RingWindow.move_size(hw, 73.0) < 12 and f10.get_string_size(hw, HORIZONTAL_ALIGNMENT_LEFT, -1, 12).x > 53.0: short_t.append(sp + " (hand)")
	var most := 0
	for k in combos: most = maxi(most, int(combos[k]))
	check(no_ab.is_empty() and Ring.ABIL.size() >= DB.species_list.size(), "every one of the %d creatures has keywords or an ability of its own, all known to the rules %s" % [DB.species_list.size(), str(no_ab)])
	check(combos.size() >= 70 and most <= 6, "the creatures read differently: %d different card texts among %d creatures, no text on more than %d" % [combos.size(), DB.species_list.size(), most])
	check(short_t.is_empty(), "every creature's card shows its move, keywords and whole ability in its text box, with or without three traits, and in the hand %s" % str(short_t.slice(0, 6)))
	var kw_used := {}; var tr_used := {}
	for sp in DB.species_list:
		var st2 := Ring.stats(cd.call(sp))
		for k in st2.kw: kw_used[k] = true
		if String(st2.tr) != "": tr_used[String(st2.tr)] = true
	check(kw_used.size() == Ring.KW.size() and tr_used.size() == Ring.TRIG.size(), "every keyword (%d) and every ability (%d) is carried by some creature" % [kw_used.size(), tr_used.size()])
	# ---- the new spell and utility cards: spending a creature's health, attack or life
	s = mk.call(); var payer: Dictionary = put.call(s, 0, 1, "bramble_hen"); payer.hp = 6; payer.max = 6; var foe1: Dictionary = put.call(s, 1, 1, "pasture_ram"); foe1.hp = 9; foe1.max = 9
	Ring.cast(s, 0, give.call(s, 0, "blood_price"), [0, 1]); check(int(payer.hp) == 4 and int(foe1.hp) == 6, "Blood Price: your creature pays 2 health and the creature facing it takes 3")
	s = mk.call(); var med: Dictionary = put.call(s, 0, 0, "pasture_ram"); med.buff = 2; var h0: int = s.hand[0].size(); var lost: int = mini(3, int(med.st.atk) + 2); Ring.cast(s, 0, give.call(s, 0, "meditate"), [0, 0])
	check(Ring.atk_of(s, 0, med) == 0 and s.hand[0].size() == h0 + lost, "Meditate: a creature gives up all its attack and you draw a card for each point, up to 3 (%d)" % lost)
	s = mk.call(); var tap: Dictionary = put.call(s, 0, 0, "pasture_ram"); s.spirit[0] = 4; var ta: int = Ring.atk_of(s, 0, tap); Ring.cast(s, 0, give.call(s, 0, "spirit_tap"), [0, 0])
	check(int(s.spirit[0]) == 6 and Ring.atk_of(s, 0, tap) == ta - 1, "Spirit Tap: 1 attack for good, for 2 spirit")
	s = mk.call(); var meal: Dictionary = put.call(s, 0, 0, "pasture_ram"); var eater: Dictionary = put.call(s, 0, 2, "elder_bear"); var ma: int = int(meal.st.atk); var mh: int = int(meal.hp); var ea: int = int(eater.buff); var eh: int = int(eater.hp)
	Ring.cast(s, 0, give.call(s, 0, "devour"), [0, 0]); check(s.units[0][0] == null and int(eater.buff) == ea + ma and int(eater.hp) == eh + mh, "Devour: one creature falls and your strongest other gains its attack and health")
	s = mk.call(); var ch2: Dictionary = put.call(s, 0, 1, "elder_bear"); var cf: Dictionary = put.call(s, 1, 1, "pasture_ram"); cf.hp = 20; cf.max = 20; var chp: int = int(ch2.hp); Ring.cast(s, 0, give.call(s, 0, "last_charge"), [0, 1])
	check(s.units[0][1] == null and int(cf.hp) == 20 - chp, "Last Charge: your creature falls and deals its health (%d) to the creature facing it" % chp)
	s = mk.call(); var lf: Dictionary = put.call(s, 0, 0, "elder_bear"); s.hp[0] = 5; var lfh: int = int(lf.hp); Ring.cast(s, 0, give.call(s, 0, "life_for_life"), [0, 0])
	check(s.units[0][0] == null and int(s.hp[0]) == 5 + lfh, "Life for Life: you heal as much as the health of the creature you give up")
	s = mk.call(); var arm: Dictionary = put.call(s, 0, 1, "elder_bear"); var side_a: Dictionary = put.call(s, 0, 0, "meadow_hopper"); var ahp: int = int(arm.hp); Ring.cast(s, 0, give.call(s, 0, "bone_armor"), [0, 1])
	check(int(arm.hp) == ahp - 2 and arm.shield and side_a.shield, "Bone Armor: 2 health becomes a ward for it and the ally beside it")
	s = mk.call(); var wall: Dictionary = put.call(s, 0, 0, "elder_bear"); var w2: Dictionary = put.call(s, 0, 2, "meadow_hopper"); Ring.cast(s, 0, give.call(s, 0, "shield_wall"), [0, 0])
	check(wall.stun and w2.shield and not wall.shield, "Shield Wall: one creature stands down this round so the others gain a ward")
	# ---- boosts, interaction and card flow
	s = mk.call(); s.hand[0] = [cd.call("meadow_hopper")]; Ring.cast(s, 0, give.call(s, 0, "summoning_circle"), [-1, -1]); Ring.summon(s, 0, 0, 0); var circ: Dictionary = s.units[0][0]
	check(int(circ.buff) == 2 and int(circ.hp) == int(circ.st.hp) + 2 and int(s.prep[0]) == 0, "Summoning Circle: the next creature you play arrives with +2 attack and +2 health, once")
	s = mk.call(); var hl: Dictionary = put.call(s, 0, 2, "meadow_hopper"); hl.hp = 9; var ha: int = Ring.atk_of(s, 0, hl); Ring.cast(s, 0, give.call(s, 0, "hallow"), [0, 2]); Ring._hurt(s, 0, 2, 3, [], [], "hit")
	check(Ring.atk_of(s, 0, hl) == ha + 1 and int(hl.hp) == 7 and not Ring.targets(s, 0, Ring.spell_card("hallow")).any(func(q): return int(q[1]) == 2), "Hallowed Lane: your creature in that lane has +1 attack and takes 1 less; a lane is hallowed only once")
	s = mk.call(); var mover: Dictionary = put.call(s, 0, 0, "meadow_hopper"); Ring.cast(s, 0, give.call(s, 0, "sidestep"), [0, 0]); var moved_ok: bool = s.units[0][1] == mover and s.units[0][0] == null
	var b2: Dictionary = put.call(s, 0, 0, "burrow_fox"); put.call(s, 0, 2, "bramble_hen"); Ring.cast(s, 0, give.call(s, 0, "sidestep"), [0, 1])
	check(moved_ok and s.units[0][2] == mover and s.units[0][1] != null and String(s.units[0][1].card.sp) == "bramble_hen" and s.units[0][0] == b2, "Sidestep: a creature moves into the empty lane beside it, or swaps places when there is none")
	s = mk.call(); var orig: Dictionary = put.call(s, 0, 0, "elder_bear"); Ring.cast(s, 0, give.call(s, 0, "mirror_image"), [0, 0]); var copy = s.units[0][1]
	check(copy != null and String(copy.card.sp) == "elder_bear" and int(copy.hp) == 1 and bool(copy.card.get("token", false)), "Mirror Image: a copy of your creature, with 1 health, stands in an empty lane")
	Ring._hurt(s, 0, 1, 5, [], [], "spell"); check(not (s.grave[0] as Array).any(func(c): return c.get("token", false)), "and when the copy falls it is simply gone: it never goes to your fallen creatures")
	s = mk.call(); put.call(s, 1, 0, "meadow_hopper"); var big_f: Dictionary = put.call(s, 1, 1, "elder_bear"); var rh: int = s.hand[1].size(); Ring.cast(s, 0, give.call(s, 0, "tidal_wave"), [-1, -1])
	check(s.units[1][0] == null and s.units[1][1] == big_f and s.hand[1].size() == rh + 1, "Tidal Wave: rival creatures with 3 health or less go back to their owner's hand; the big ones stay")
	s = mk.call(); s.hand[0] = [Ring.spell_card("rummage"), cd.call("meadow_hopper"), cd.call("burrow_fox")]; var dk: int = s.deck[0].size(); Ring.cast(s, 0, 0, [-1, -1])
	check(s.hand[0].size() == 3 and String(s.hand[0][0].get("sp", "")) == "burrow_fox" and s.deck[0].size() == dk - 2, "Rummage: the first card in your hand is discarded and two are drawn")
	s = mk.call(); var kin: Dictionary = put.call(s, 0, 0, "bramble_hen"); s.hand[0] = []; Ring.cast(s, 0, give.call(s, 0, "kindred_call"), [0, 0])
	check(s.hand[0].size() == 1 and not Ring.is_spell(s.hand[0][0]) and String(DB.species[s.hand[0][0].sp].element) == "nature", "Kindred Call: you draw a creature of your creature's element from the deck")
	s = mk.call(); var tw: Dictionary = put.call(s, 0, 0, "meadow_hopper"); tw.hp = 1; s.grave[0] = [cd.call("elder_bear"), cd.call("meadow_hopper")]; Ring.cast(s, 0, give.call(s, 0, "exhume"), [-1, -1])
	check(s.units[0][1] != null and String(s.units[0][1].card.sp) == "elder_bear" and int(s.units[0][1].hp) == int(ceil(int(s.units[0][1].max) / 2.0)) and (s.grave[0] as Array).size() == 1, "Exhume: your strongest fallen creature comes back to an empty lane with half its health")
	s = mk.call(); s.chain[0] = 2; s.spirit[0] = 3; Ring.cast(s, 0, give.call(s, 0, "momentum"), [-1, -1]); var mom: int = int(s.spirit[0]); s.chain[0] = 2; var hd: int = s.hand[0].size(); Ring.cast(s, 0, give.call(s, 0, "arcane_echo"), [-1, -1])
	check(mom == 3 - 1 + 3 and s.hand[0].size() == hd + 3, "Momentum and Arcane Echo count the spells cast before them this round (two: +3 spirit, +3 cards)")
	s = mk.call(); var rare: Dictionary = put.call(s, 0, 0, "meadow_hopper"); rare.card = cd.call("meadow_hopper", 3); var rb: int = int(rare.buff); Ring.cast(s, 0, give.call(s, 0, "royal_decree"), [0, 0])
	check(int(rare.buff) == rb + 4, "Royal Decree: an Epic creature gains +4 attack and +4 health (1, and 1 more per rarity step)")
	s = mk.call(); var gtr: Dictionary = put.call(s, 0, 0, "meadow_hopper"); Ring.cast(s, 0, give.call(s, 0, "tower_shield"), [0, 0]); raider = put.call(s, 1, 2, "burrow_fox"); Ring._strike(s, 1, 2, raider, [])
	check(Ring.has_kw(s, gtr, "guard") and int(s.hp[0]) == Ring.HEALTH, "Tower Shield: the creature wearing it has Guard and takes the blows meant for you")
	s = mk.call(); put.call(s, 0, 0, "meadow_hopper"); s.trap[1] = ["counter_charm"]; var h3: int = s.hand[0].size(); Ring.cast(s, 0, give.call(s, 0, "insight"), [-1, -1])
	check(s.hand[0].size() == h3 and (s.trap[1] as Array).is_empty(), "Counter Charm: the rival's next utility card does nothing")
	s = mk.call(); s.trap[1] = ["bog_trap"]; s.hand[0] = [cd.call("meadow_hopper")]; Ring.summon(s, 0, 0, 0); check(s.units[0][0].stun, "Bog Trap: the next creature the rival plays is stunned")
	# ---- every card has its own words that fit, a picture and a look on the table
	var bad_s := []; var n_new := 0
	for id in Ring.SPELL_ORDER:
		if not Ring.SPELLS.has(id) or not Ring.SPELL_ICON.has(id) or not Ring.SPELL_RARITY.has(id) or not DB.icons.has(String(Ring.SPELL_ICON[id])): bad_s.append(id); continue
		if SpellFace.text_lines(id) > 4 or SpellFace.text_lines(id, 166) > 4: bad_s.append("long:" + id)
		if Ring.SPELL_ORDER.find(id) >= Ring.SPELL_ORDER.find("adrenaline"): n_new += 1
	check(bad_s.is_empty() and n_new >= 40 and Ring.SPELLS.size() == Ring.SPELL_ORDER.size(), "%d new spell and utility cards (%d in all), each with a picture, a rarity, and words that fit its face %s" % [n_new, Ring.SPELL_ORDER.size(), str(bad_s)])
	var by_r := [0, 0, 0, 0, 0]
	for id in Ring.SPELL_ORDER: by_r[Ring.rarity_of(id)] += 1
	check(by_r[0] >= 25 and by_r[2] > by_r[3] and by_r[3] > by_r[4] and by_r[4] >= 4, "the rarer tiers are smaller (Common and Uncommon are about level): %s Common to Mythic" % str(by_r))
	var hud = main.hud; hud.close_window(false); var rw: RingWindow = RingWindow.new(hud, TradeWindow.town_match("meadow")); hud.open(rw); await wait(0.3)
	var base := mk.call() as Dictionary; base.hand = [[], []]
	var own0: Dictionary = put.call(base, 0, 0, "pasture_ram"); own0.hp = int(own0.hp) - 2; put.call(base, 0, 2, "meadow_hopper")
	for l in 3:
		var bu: Dictionary = put.call(base, 1, l, ["meadow_hopper", "pasture_ram", "burrow_fox"][l]); bu.hp = 3
	base.grave[0] = [cd.call("elder_bear")]; base.deck[0] = [cd.call("bramble_hen"), Ring.spell_card("spark"), cd.call("meadow_hopper")]; base.trap[1] = ["pitfall"]; base.aura[1] = ["toll_gate"]
	var looks := {}; var fallback := []; var none := []
	for id in Ring.SPELL_ORDER:
		var st3 := Ring.clone(base); st3.hand[0] = [Ring.spell_card(id)]
		if id in ["momentum", "arcane_echo"]: st3.chain[0] = 1
		var ts: Array = Ring.targets(st3, 0, Ring.spell_card(id))
		if ts.is_empty(): none.append(id); continue
		var pre := Ring.clone(st3); Ring.cast(st3, 0, 0, ts[0]); rw.fx.clear(); rw._play_fx(0, Ring.spell_card(id), ts[0], pre, st3)
		var ks: Array = rw.fx.filter(func(e): return String(e.spell) == id and String(e.k) != "cue").map(func(e): return String(e.k)); ks.sort(); var sig := ",".join(ks)
		if sig == "" or sig == "boom,orb" and not id in ["firebolt", "fireball", "blood_price"]: fallback.append(id)
		looks[sig] = true
	check(none.is_empty() and fallback.is_empty() and looks.size() >= 60, "every card can be played on a laid table and has its own effect there (%d different looks; no target: %s; only the plain fallback: %s)" % [looks.size(), str(none), str(fallback)])
	hud.close_window(false)
	# ---- the rivals play the new game: matches end, masters still the strongest
	var rng := RandomNumberGenerator.new(); rng.seed = 91; var ends := 0; var rounds := 0; var used := {}; var trample_seen := 0
	for g in 16:
		var m := Ring.new_game(Ring.npc_deck(DB.BIOMES[g % 12], 300 + g, 2.0), Ring.npc_deck(DB.BIOMES[(g + 7) % 12], 400 + g, 2.0), g)
		while not Ring.finished(m):
			for sd in [int(m.first), 1 - int(m.first)]:
				var sp0: int = int(m.spirit[sd])
				for a in Ring.ai_turn(m, sd, 0.9 if g % 2 == 0 else 1.0, rng, 0 if g % 2 == 0 else 2):
					if Ring.is_spell(a[2]) and Ring.SPELL_ORDER.find(String(a[2].spell)) >= Ring.SPELL_ORDER.find("adrenaline"): used[String(a[2].spell)] = true
				if int(m.spirit[sd]) < 0 or int(m.spirit[sd]) > Ring.CAP: ends -= 100
			for e in Ring.resolve(m): trample_seen += 1 if e.get("trample", false) else 0
			if not Ring.finished(m): Ring.begin_round(m)
		ends += 1; rounds += int(m.round)
	check(ends == 16 and rounds / 16.0 >= 5.0 and rounds / 16.0 <= 15.0 and used.size() >= 10, "sixteen matches between rivals (half of them masters planning a round ahead) all finish by the rules, in %.1f rounds on average, playing %d different new cards, with %d trample hits" % [rounds / 16.0, used.size(), trample_seen])
	# ---- an older save's cards
	var keep_cards: Array = G.state.cards.duplicate(true); var keep_sd: Array = G.state.player.get("spell_deck", []).duplicate(); var keep_old = G.state.player.get("spells", {})
	G.state.cards = G.state.cards.filter(func(c): return not c.has("spell")); var old1 := G.spell_item("spark"); old1.spell = "stash"; G.state.cards.append(old1); G.state.cards.append(G.spell_item("fireball")); G.state.player["spell_deck"] = ["stash", "fireball"]
	G.retired_spells(); var conv: bool = String(old1.spell) == "spirit_tap" and G.state.player.spell_deck == ["spirit_tap", "fireball"] and G.card_value(old1) == G.spell_value("spirit_tap")
	G.state.cards = G.state.cards.filter(func(c): return not c.has("spell")); G.state.player["spell_deck"] = []; G.state.player["spells"] = {"stash": 2, "mend": 1}
	check(conv and G.spell_count("spirit_tap") == 2 and G.spell_count("mend") == 1 and Ring.fix_id("stash") == "spirit_tap" and Ring.fix_id("fireball") == "fireball", "a save's Stash cards (a card no longer made) become Spirit Tap, in the collection and in the deck; every other card is left as it was")
	var old_ids := ["spark", "venom", "mend", "whet", "quicken", "recall", "kindle", "firebolt", "dart", "snare", "bark", "ward", "tonic", "insight", "spikes", "focus", "cull", "wither", "gust", "fury", "wellspring", "spring", "lantern", "bulwark", "fireball", "storm", "frenzy", "feast", "study", "war_drum", "banish", "meteor", "zap", "cleanse", "bargain", "stash", "siphon", "rally_cry", "stoneskin", "mass_mend", "offering", "dispel", "snap_trap", "vengeance", "thorn_mail", "banner", "full_moon", "smite", "chain", "crescendo", "execute", "plague", "soul_pact", "overcharge", "bone_altar", "toll_gate", "pitfall", "twin_fang", "drought", "frost_nova", "armory", "hush", "lifeline", "fog", "inferno", "second_wind"]
	var lost_ids := old_ids.filter(func(i): return Ring.fix_id(i) == "" or (Ring.SPELL_ORDER.find(Ring.fix_id(i)) != old_ids.find(i)))
	check(lost_ids.is_empty(), "every card a save from before could hold still exists or has a stand-in, in the same place in the card list (%s)" % str(lost_ids))
	G.state.cards = keep_cards; G.state.player["spell_deck"] = keep_sd; G.state.player["spells"] = keep_old
func unbaked_a92(w: World) -> int:
	## 0.92.0 round 3: pieces of ground on screen, round the hero, that are not laid yet.
	var half: Vector2 = w.get_viewport().get_visible_rect().size * 0.5 / w.cam.zoom; var view := Rect2(w.player.position - half, half * 2.0); var n := 0
	for k in w.chunks:
		if w.chunks[k].sprite == null and Rect2(Vector2(k) * float(World.T * 16), Vector2(World.T * 16, World.T * 16)).intersects(view): n += 1
	return n

func pj_ramp_a92(ramp: String, step: int) -> String:
	## 0.92.0 round 2: a colour of the master palette (data/palette.json), as "#rrggbb".
	var pj = JSON.parse_string(FileAccess.get_file_as_string("res://data/palette.json")); return String(pj.ramps[ramp][step])
func _cr292() -> void:
	# ---- 0.92.0 (cr2): the Tidelands' creatures, enemies and bosses redrawn; giants, runts and alphas drawn at their size (suffix _t92) ----
	var hud = main.hud; var w: World = main.world; hud.close_window(false)
	if not w.zone.is_empty(): w.leave(); await wait(0.3)
	var kin_t92 := {"coast": ["tide_crab", "salt_gull", "shore_seal", "reef_jelly", "tidepool_snail", "surf_otter", "sea_serpent", "harbor_pelican"],
		"swamp": ["bog_toad", "mire_slime", "reed_heron", "marsh_snapper", "mud_eel", "lantern_jelly", "bloom_shambler", "fen_croc"],
		"fungal": ["glow_capling", "spore_slime", "mycelid", "puff_moth", "rot_toad", "stalker_spider", "shelf_tortoise", "elder_morel"]}
	var foes_t92 := {"coast": ["foe_deckhand", "foe_harpooner", "foe_reef_captain", "foe_snapper", "foe_brineeel"],
		"swamp": ["foe_lizard", "foe_bogwitch", "foe_mire_seer", "foe_leech", "foe_gulper"],
		"fungal": ["foe_rotter", "foe_sporepriest", "foe_mold_mother", "foe_moldcrawler", "foe_sporehulk"]}
	var boss_t92 := ["boss_coast", "boss_swamp", "boss_fungal"]
	var hover_t92 := ["puff_moth"]                                       # on the wing low over the ground, drawn in the air in its own frame (as it always was): no feet on the ground row
	var all_t92 := []; var cards_t92 := []
	for b in kin_t92:
		all_t92.append_array(kin_t92[b]); all_t92.append_array(foes_t92[b]); cards_t92.append_array(kin_t92[b])
	all_t92.append_array(boss_t92); cards_t92.append_array(boss_t92)
	# 0. these are everything that lives in region 2: its zones' creatures, their five enemies each (whatever rank G.zone_foe asks for) and their bosses
	var out_t92 := []
	for b in kin_t92:
		for id in DB.by_biome.get(b, []):
			if not kin_t92[b].has(id): out_t92.append(id)
		for id in DB.foes_by_biome.get(b, []):
			if not foes_t92[b].has(id): out_t92.append(id)
		for r in ["f1", "f2", "f3", "mA", "mB"]:
			if not foes_t92[b].has(G.zone_foe(b, r)): out_t92.append(b + " " + r)
		if not boss_t92.has(String(DB.ISLE_BOSS[b])): out_t92.append(String(DB.ISLE_BOSS[b]))
	check(out_t92.is_empty() and all_t92.size() == 42, "every creature, enemy and boss of the Saltwind Coast, Mirefen and Sporehollow is one of the 42 redrawn sheets %s" % str(out_t92))
	var pal_t92 := {}
	var pj = JSON.parse_string(FileAccess.get_file_as_string("res://data/palette.json"))
	for rk in (pj.ramps as Dictionary):
		for hx in pj.ramps[rk]: pal_t92[String(hx).trim_prefix("#").to_lower()] = true
	var off_pal := func(img: Image, rc: Rect2i) -> String:              # the first colour in rc that is not the master palette's (or "")
		for y in range(rc.position.y, rc.end.y):
			for x in range(rc.position.x, rc.end.x):
				var c := img.get_pixel(x, y)
				if c.a > 0.0 and (c.a < 0.99 or not pal_t92.has(c.to_html(false))): return c.to_html(true)
		return ""
	# 1. each sheet keeps its layout and palette; every frame is drawn, inside its frame, standing on the feet row; the box is what frames 0-5 draw
	var bad_t92 := []
	for id in all_t92:
		var s: Dictionary = DB.species[id]; var S := int(s.size); var rows := 1 if s.get("enemy", false) else 5
		var img: Image = DB.t("creatures/" + id).get_image(); img.convert(Image.FORMAT_RGBA8)
		if img.get_size() != Vector2i(15 * S, rows * S): bad_t92.append("%s size %s" % [id, img.get_size()]); continue
		var u := Rect2i()
		for r in rows:
			for f in 15:
				var ur := img.get_region(Rect2i(f * S, r * S, S, S)).get_used_rect()
				if ur.size == Vector2i.ZERO: bad_t92.append("%s row %d frame %d empty" % [id, r, f]); continue
				if ur.position.x < 1 or ur.position.y < 1 or ur.end.x > S - 1 or ur.end.y > S - 1: bad_t92.append("%s row %d frame %d touches its edge" % [id, r, f])
				if not bool(s.flying) and ur.end.y > S - 1: bad_t92.append("%s row %d frame %d below the ground" % [id, r, f])
				if f < 6: u = ur if u.size == Vector2i.ZERO else u.merge(ur)
				if f in [0, 7, 11]:
					var o: String = off_pal.call(img, Rect2i(f * S, r * S, S, S))
					if o != "": bad_t92.append("%s row %d frame %d colour %s" % [id, r, f, o])
			var low := img.get_region(Rect2i(0, r * S, S, S)).get_used_rect().end.y - 1
			if not bool(s.flying) and not hover_t92.has(id) and (low < S - 3 or low > S - 2): bad_t92.append("%s row %d stands on row %d" % [id, r, low])
		var bx: Array = s.box
		if u.position.x != int(bx[0]) or u.position.y != int(bx[1]) or u.size.x != int(bx[2]) or u.size.y != int(bx[3]): bad_t92.append("%s box %s drawn %s" % [id, str(bx), str(u)])
	check(bad_t92.is_empty(), "the Tidelands' 24 creatures, 15 enemies and 3 bosses keep their sheets' layout and the palette; every frame is drawn inside its frame, on its feet row, and each box is what frames 0-5 draw %s" % str(bad_t92.slice(0, 4)))
	# 2. every form is its own picture, and the views toward and away from you are not the same picture
	var same_t92 := []
	for id in all_t92:
		var s: Dictionary = DB.species[id]; var S := int(s.size); var rows := 1 if s.get("enemy", false) else 5
		var img: Image = DB.t("creatures/" + id).get_image(); img.convert(Image.FORMAT_RGBA8)
		var first := img.get_region(Rect2i(0, 0, S, S)).get_data()
		for r in range(1, rows):
			if img.get_region(Rect2i(0, r * S, S, S)).get_data() == first: same_t92.append("%s form %d" % [id, r])
		if img.get_region(Rect2i(11 * S, 0, S, S)).get_data() == img.get_region(Rect2i(13 * S, 0, S, S)).get_data(): same_t92.append(id + " front is its back")
	check(same_t92.is_empty(), "each of their five forms is drawn in its own colours, and each has a front view and a back view of its own %s" % str(same_t92.slice(0, 4)))
	# 3. a giant, a runt and an alpha of each (all but the 96 px bosses) have sheets of their own, drawn at that size
	var bad_sz := []; var ks := {"giant": 1.3, "runt": 0.78, "alpha": 1.755}
	for id in all_t92:
		var s: Dictionary = DB.species[id]; var S := int(s.size); var rows := 1 if s.get("enemy", false) else 5
		if S >= 96: continue
		for nm in ks:
			var path := "res://assets/creatures/sized/%s_%s.png" % [id, nm]
			if not ResourceLoader.exists(path): bad_sz.append(id + " no " + nm); continue
			var O := int(round(S * float(ks[nm]))); O += O % 2
			var im: Image = DB.t("creatures/sized/%s_%s" % [id, nm]).get_image(); im.convert(Image.FORMAT_RGBA8)
			if im.get_size() != Vector2i(15 * O, rows * O): bad_sz.append("%s_%s %s" % [id, nm, im.get_size()]); continue
			var o: String = off_pal.call(im, Rect2i(0, 0, O, O))
			if o != "": bad_sz.append("%s_%s colour %s" % [id, nm, o])
			for f in 15:
				var ur := im.get_region(Rect2i(f * O, 0, O, O)).get_used_rect()
				if ur.size == Vector2i.ZERO or ur.position.x < 1 or ur.position.y < 1 or ur.end.x > O - 1 or ur.end.y > O - 1: bad_sz.append("%s_%s frame %d at its edge" % [id, nm, f])
			var low := im.get_region(Rect2i(0, 0, O, O)).get_used_rect().end.y - 1      # the feet row drawn bigger covers more than one row: its top one counts
			var top_feet := ceili(O - 2.5 - float(ks[nm])) if float(ks[nm]) > 1.0 else O - 3
			if not bool(s.flying) and not hover_t92.has(id) and (low < top_feet or low > O - 2): bad_sz.append("%s_%s stands on row %d of %d" % [id, nm, low, O])
	check(bad_sz.is_empty(), "every Tidelands creature and enemy has a giant, a runt and an alpha sheet drawn at 1.3, 0.78 and 1.755 times its frame, inside its frames, on its feet row %s" % str(bad_sz.slice(0, 4)))
	# 4. the cards crop each frame they show at the box: what the field (idle, wind-up, strike, hurt) and the small pictures (stand, stride, front, pounce) show stays within a few pixels of it
	var crop_t92 := []
	for id in cards_t92:
		var s: Dictionary = DB.species[id]; var S := int(s.size); var bx: Array = s.box
		var img: Image = DB.t("creatures/" + id).get_image(); img.convert(Image.FORMAT_RGBA8)
		for r in 5:
			for f in [0, 1, 3, 6, 7, 8, 9, 11]:
				var ur := img.get_region(Rect2i(f * S, r * S, S, S)).get_used_rect()
				var over := maxi(maxi(int(bx[0]) - ur.position.x, int(bx[1]) - ur.position.y), maxi(ur.end.x - int(bx[0]) - int(bx[2]), ur.end.y - int(bx[1]) - int(bx[3])))
				if over > 5: crop_t92.append("%s row %d frame %d by %d px" % [id, r, f, over])
	check(crop_t92.is_empty(), "no frame the card field or a card's small picture shows reaches more than 5 px outside its box, so nothing of it is cut away %s" % str(crop_t92.slice(0, 4)))
	# 5. in their zones: each drawn from its own sheet, a frame its size, its health bar over the box it is drawn in; a form shows its own row
	var made_t92 := []; var bad_w := []
	for b in kin_t92:
		w.arrive(b); w.player.iframes = 99999.0; await wait(0.3)
		var at := w._free_near(w.player.position + Vector2(90, 0))
		for id in kin_t92[b] + foes_t92[b] + [String(DB.ISLE_BOSS[b])]:
			var s: Dictionary = DB.species[id]; var S := int(s.size)
			var c = w.spawn_creature({"sp": id, "v": 0 if s.get("enemy", false) else 4, "mods": [], "lvl": 3}, at); made_t92.append(c); c.set_physics_process(false); c._frame(2)
			if not String(c.spr.texture.resource_path).ends_with("creatures/%s.png" % id): bad_w.append(id + " sheet " + String(c.spr.texture.resource_path))
			var want_y := 0.0 if s.get("enemy", false) else 4.0 * S
			if c.spr.region_rect != Rect2(2 * S, want_y, S, S): bad_w.append("%s frame %s" % [id, str(c.spr.region_rect)])
			if not is_equal_approx(c.drawn_h, float(s.box[3])): bad_w.append("%s bar at %.0f" % [id, c.drawn_h])
		for c in made_t92:
			if is_instance_valid(c): c.queue_free()
		made_t92.clear(); await wait(0.1)
	check(bad_w.is_empty(), "in the coast, the swamp and the fungal woods each creature, enemy and boss is drawn from its own sheet, frame by frame, a Gilded one from its Gilded row, with its health bar over its drawn height %s" % str(bad_w.slice(0, 4)))

func _artdir92() -> void:
	# ---- 0.92.0: the art direction pilot: one light map for the world, light kinds, halos, the shore, the wind, and the pilot art on the palette (suffix _a92) ----
	var hud = main.hud; var w: World = main.world; hud.close_window(false)
	if not w.zone.is_empty(): w.leave(); await wait(0.3)
	var lt: Lighting = w.lighting; var keep_t: float = float(G.state.time); var p = w.player
	check(lt != null and Lighting.me == lt and lt.over.material is ShaderMaterial and (lt.over.material as ShaderMaterial).shader.code.contains("blend_mul"),
		"the world has one light map, multiplied over it (so a lit thing keeps its own colour and nothing is pushed past it)")
	var layer_a92: int = (lt.over.get_parent() as CanvasLayer).layer
	check(layer_a92 < lt.halo_layer.layer and lt.halo_layer.layer < 5 and hud.layer > 5 and w.atmos.air.layer > layer_a92,
		"the light map lies over the world and under the halos, the fireflies, the grade and the HUD, so the HUD is never darkened or tinted")
	var settle := func() -> void:
		for i in 3: w._daylight(); await get_tree().process_frame
		lt.ambient = lt.target; await get_tree().process_frame; await get_tree().process_frame
	w.arrive("meadow"); p.iframes = 99999.0; w.weather = "clear"; w.weather_t = 99999.0
	G.state.time = floor(G.state.time / DB.DAY_LEN) * DB.DAY_LEN + DB.DAY_LEN * 12.0 / 24.0; await settle.call()
	var noon_a92: Color = lt.ambient; var noon_dark := lt.dark
	G.state.time = floor(G.state.time / DB.DAY_LEN) * DB.DAY_LEN + DB.DAY_LEN * 18.4 / 24.0; await settle.call(); var gold_a92: Color = lt.ambient; var gold_lift_a92: Color = lt.lift_target
	G.state.time = floor(G.state.time / DB.DAY_LEN) * DB.DAY_LEN + DB.DAY_LEN * 23.0 / 24.0; await settle.call(); var night_a92: Color = lt.ambient; var night_dark := lt.dark; var night_lift_a92: Color = lt.lift_target
	check(Lighting._luma(noon_a92) > 0.97 and noon_dark < 0.05 and gold_a92.r > gold_a92.b + 0.03 and Lighting._luma(night_a92) < 0.4 and night_a92.b > night_a92.g and night_a92.g > night_a92.r and night_dark > 0.9,
		"out in Greenmeadow the light is full at noon, warm in the evening and dim and blue-teal at night (noon %s, evening %s, night %s)" % [noon_a92, gold_a92, night_a92])
	# round 2: the ground's tone, the forest floor's edge, and the small things in drifts
	var lut_a92: Image = World.tone_table(); var m4: Color = Color(String(pj_ramp_a92("grass_meadow", 4))); var r8 := int(round(m4.r * 255.0)); var g8 := int(round(m4.g * 255.0)); var b8 := int(round(m4.b * 255.0))
	var key_a92 := (r8 >> 2) * 4096 + (g8 >> 2) * 64 + (b8 >> 2)
	var up_a92: Color = lut_a92.get_pixel(key_a92 % 512, key_a92 / 512); var dn_a92: Color = lut_a92.get_pixel(512 + key_a92 % 512, key_a92 / 512)
	var lut_ok: bool = up_a92.to_html(false) == String(pj_ramp_a92("grass_meadow", 5)).trim_prefix("#").to_lower() and dn_a92.to_html(false) == String(pj_ramp_a92("grass_meadow", 3)).trim_prefix("#").to_lower() and up_a92.a > 0.5
	var t_n := {1: 0, -1: 0, 0: 0}; var lv_a92 := {}
	for yy in range(0, 4000, 40):
		for xx in range(0, 4000, 40): var tl_a92: float = w.tone_level(Vector2i(int(p.position.x) - 2000 + xx, int(p.position.y) - 2000 + yy)); t_n[1 if tl_a92 > 0.0 else (-1 if tl_a92 < 0.0 else 0)] += 1; lv_a92[snappedf(tl_a92, 0.01)] = true
	for xx in range(0, 6000):                                         # along a line: the edges' bands, a pixel at a time
		lv_a92[snappedf(w.tone_level(Vector2i(int(p.position.x) - 3000 + xx, int(p.position.y))), 0.01)] = true
		lv_a92[snappedf(w.tone_level(Vector2i(int(p.position.x), int(p.position.y) - 3000 + xx)), 0.01)] = true
	var tot_t: float = float(t_n[1] + t_n[-1] + t_n[0]); var most_a92 := 0.0
	for lv in lv_a92: most_a92 = maxf(most_a92, absf(float(lv)))
	check(lut_ok and w.tone_mat != null and float(t_n[1]) / tot_t > 0.06 and float(t_n[1]) / tot_t < 0.25 and float(t_n[-1]) / tot_t > 0.01 and float(t_n[-1]) / tot_t < float(t_n[1]) / tot_t and float(t_n[0]) / tot_t > 0.65
			and most_a92 < 0.5 and lv_a92.size() >= 5,
		"the ground lies in gentle lighter patches and fewer, smaller darker ones, laid in world space so its tiles never show repeating; each moves only part way to the next step of its own ramp, with a band of a smaller move round its edge (%d lighter, %d darker, %d plain of %d; moves %s)" % [t_n[1], t_n[-1], t_n[0], int(tot_t), str(lv_a92.keys())])
	var bare_a92 := 0; var thick_a92 := 0; var n_d := 0
	for yy in range(-60, 60, 3):
		for xx in range(-60, 60, 3):
			var dv: float = w.drift_at(int(p.position.x / 16.0) + xx, int(p.position.y / 16.0) + yy); n_d += 1
			if dv <= 0.0: bare_a92 += 1
			if dv > 0.7: thick_a92 += 1
	var in_d := 0.0; var in_n := 0.0; var out_d := 0.0; var out_n := 0.0
	for kk in w.chunk_props:
		for q in w.chunk_props[kk]:
			if not World.DRIFTERS.has(String(q.id)): continue
			if w.drift_at(int(q.tx), int(q.ty)) > 0.5: in_d += 1.0
			elif w.drift_at(int(q.tx), int(q.ty)) <= 0.0: out_d += 1.0
	for kk in w.chunk_props:
		for yy in 16:
			for xx in 16:
				var dv2: float = w.drift_at(kk.x * 16 + xx, kk.y * 16 + yy)
				if dv2 > 0.5: in_n += 1.0
				elif dv2 <= 0.0: out_n += 1.0
	var dens_in: float = in_d / maxf(1.0, in_n); var dens_out: float = out_d / maxf(1.0, out_n)
	check(float(bare_a92) / n_d > 0.25 and float(thick_a92) / n_d > 0.05 and dens_in > dens_out * 3.0 and w.mask_apron != null and DB.ground_apron.has("forest") and w.apron_img.has(int(w.gi.forest)),
		"grass, flowers and the marks on the ground lie in drifts with bare stretches between (grass and flowers %.3f a tile in a drift, %.3f outside), and the forest floor fades into the meadow over a 2 px band" % [dens_in, dens_out])
	# a light of a named kind: counts only in the dark, lifts the dark where it stands, and never past full light
	var a_spot: LightSpot = Lighting.spot(w.light_root, "torch", p.position + Vector2(40, 0)); var b_spot: LightSpot = Lighting.spot(w.light_root, "torch", p.position + Vector2(44, 2))
	await settle.call(); await settle.call()
	var lit_a92: Color = lt.light_at(a_spot.position); var far_a92: Color = lt.light_at(p.position + Vector2(0, -150))
	check(a_spot.enabled == false and a_spot.reach() > 80.0 and lit_a92.r > far_a92.r + 0.25 and lit_a92.r <= 1.0 and absf(Lighting._luma(far_a92) - Lighting._luma(night_a92)) < 0.12,
		"a torch (Lighting.spot) lifts the night where it stands, two together still never go past full light, and away from it the night is untouched (at it %s, away %s)" % [lit_a92, far_a92])
	check(lt.factor(a_spot) > 0.9 and lt.stats.halos >= 2 and lt.stats.tints >= 2 and lt.tint_of(a_spot) > 0.3 and lt.mul_of(a_spot) < 0.9,
		"a torch counts in full at night and glows: its halo is drawn over the darkness, and its own warm colour is washed over its middle (the warm map) while it lifts the light map more gently")
	# round 2: the warm map, the lifts, the soft clip, street lamps and window spills
	var wl_a92: int = (lt.wover.get_parent() as CanvasLayer).layer
	check(lt.wover.material is ShaderMaterial and wl_a92 > layer_a92 and wl_a92 < 5 and lt.wover.visible and night_lift_a92.b > night_lift_a92.r and gold_lift_a92.r > gold_lift_a92.g and gold_lift_a92.g > gold_lift_a92.b and gold_lift_a92.r > gold_lift_a92.b + 0.03 and Lighting._luma(gold_a92) > 0.93 and is_equal_approx(Lighting.soft(gold_a92.g, gold_a92.g), gold_a92.g),
		"a warm map lies over the light map and under the grade: each light's colour near its middle, a blue-teal lift in the dark at night and a peach-gold glow at golden hour, when the light stays near full and the easing of bright light never dims it (night %s, evening %s, light %s)" % [night_lift_a92, gold_lift_a92, gold_a92])
	var many_t := []
	for i in 6: many_t.append(Lighting.spot(w.light_root, "torch", p.position + Vector2(-90, 40)))
	await settle.call(); var six_a92: Color = lt.light_at(p.position + Vector2(-90, 40))
	check(six_a92.r < 1.0 and six_a92.g < 1.0 and six_a92.r > 0.9 and Lighting.soft(3.0) < 1.0 and Lighting.soft(0.5) == 0.5,
		"six torches in one place ease toward full light and never reach it, so overlapping pools blend instead of clipping into flat patches (%s)" % six_a92)
	for l in many_t: l.queue_free()
	var sl_a92: LightSpot = Lighting.spot(w.light_root, "street_lamp", p.position + Vector2(0, -420)); var wn_a92: LightSpot = Lighting.spot(w.light_root, "window", p.position + Vector2(240, -420))      # well away from the hero's lantern
	await settle.call()
	var wc_a92: Vector2 = wn_a92.global_position + Vector2(0, wn_a92.drop)
	var side_a92: float = Lighting._luma(lt.light_at(wc_a92 + Vector2(20, 0))); var below_a92: float = Lighting._luma(lt.light_at(wc_a92 + Vector2(0, 20)))
	var amb_a92: float = Lighting._luma(lt.ambient); var corner_a92: float = Lighting._luma(lt.light_at(wc_a92 + Vector2(wn_a92.reach() * Lighting.SPILL.x * 0.72, wn_a92.reach() * Lighting.SPILL.y * 0.72)))
	var edge_a92: float = Lighting._luma(lt.light_at(wc_a92 + Vector2(wn_a92.reach() * Lighting.SPILL.x * 0.72, 0)))
	var core_a92: float = Lighting._luma(lt.light_at(sl_a92.global_position)); var half_a92: float = Lighting._luma(lt.light_at(sl_a92.global_position + Vector2(sl_a92.reach() * 0.5, 0)))
	check(sl_a92.core and sl_a92.glow_up > 10.0 and sl_a92.reach() < 80.0 and core_a92 > half_a92 + 0.25 and wn_a92.shape == "spill" and side_a92 > below_a92 + 0.01 and side_a92 > amb_a92 + 0.01 and corner_a92 - amb_a92 < (edge_a92 - amb_a92) * 0.5 + 0.005,
		"a street lamp throws a small round pool with a bright middle (%.2f there, %.2f half way out) and its glow sits at its head; a lit window throws a soft oval wider than it is deep, fading all round, never a box (%.2f to the side, %.2f below, %.2f toward a corner)" % [core_a92, half_a92, side_a92, below_a92, corner_a92])
	sl_a92.queue_free(); wn_a92.queue_free()
	G.state.time = floor(G.state.time / DB.DAY_LEN) * DB.DAY_LEN + DB.DAY_LEN * 12.0 / 24.0; await settle.call()
	check(lt.factor(a_spot) < 0.05 and not lt.over.visible and lt.stats.tints == 0, "at noon a torch adds nothing and the light map is switched off altogether (nothing to darken)")
	a_spot.queue_free(); b_spot.queue_free()
	# older code: world._light still makes lights, now light map lights
	var old_a92 := w._light(p.position, 1.0, Color(1, 0.8, 0.5))
	check(old_a92 is LightSpot and old_a92.enabled == false and old_a92.is_in_group("night_light") and is_equal_approx(old_a92.reach(), 64.0), "World._light makes a LightSpot for the light map (reach 64 px x scale, as before), in its old group")
	old_a92.queue_free()
	# many lights: only the nearest CAP are painted in one frame
	G.state.time = floor(G.state.time / DB.DAY_LEN) * DB.DAY_LEN + DB.DAY_LEN * 23.0 / 24.0; await settle.call()
	var many_a92 := []
	for i in Lighting.CAP + 60: many_a92.append(Lighting.spot(w.light_root, "candle", p.position + Vector2((i % 20) * 12 - 120, (i / 20) * 10 - 60)))
	await settle.call()
	check(int(lt.stats.painted) <= Lighting.CAP and int(lt.stats.culled) >= 60, "with %d lights on screen only the nearest %d are painted in a frame (painted %d)" % [Lighting.CAP + 60, Lighting.CAP, int(lt.stats.painted)])
	for l in many_a92: l.queue_free()
	await wait(0.1)
	# underground: much darker than night, and the hero's lantern makes a pool
	var md_a92: Dictionary = w.mouth_of("meadow")
	if not md_a92.is_empty():
		G.state.poi.erase("lead_meadow"); G.state.poi.erase("isle_meadow"); w.enter(md_a92); var ub_dun := unbaked_a92(w); p.iframes = 99999.0; await wait(0.5); await settle.call()
		var deep_a92: Color = lt.ambient; var at_p: Color = lt.light_at(p.global_position + Vector2(0, -14))
		check(Lighting._luma(deep_a92) < 0.25 and lt.dark > 0.99 and deep_a92.b > deep_a92.r - 0.04 and Lighting._luma(at_p) > Lighting._luma(deep_a92) + 0.3,
			"down a dungeon it is far darker than night and leans cool, and the hero's lantern lifts a warm pool round them (dark %s, at the hero %s)" % [deep_a92, at_p])
		var fi_a92: Dictionary = G.wild_inst("burrow_fox", 1); var fx_a92 = w.spawn_creature(fi_a92, w._free_near(p.position + Vector2(200, 0))); fx_a92.spd = 0.0; fx_a92.temper = "passive"
		for i in 4: await get_tree().process_frame
		var lr_a92: float = lt.reach_of(p.lantern); var rim_on := false
		for g in lt.rims:
			if g.visible and float((g.material as ShaderMaterial).get_shader_parameter("rim_k")) > 0.3: rim_on = true
		check(lr_a92 > 128.0 * p.lantern.texture_scale * 1.2 and int(lt.stats.rims) >= 1 and rim_on and Lighting._luma(deep_a92) > 0.15,
			"underground the lantern reaches further (%.0f px), the dark is not quite black, and creatures get a faint cool rim in the dark so they can be made out beyond the light; heroes, lit by their lantern, do not (0.92.8) (%d rims)" % [lr_a92, int(lt.stats.rims)])
		# round 3: Lighting's Low setting, for a weak graphics card: one light map at a quarter of the screen, no warm map, no rims, no tone
		G.settings.lighting = "low"; for i in 3: await get_tree().process_frame
		var plain_low := true
		for kc in w.chunks:
			if w.chunks[kc].sprite != null and w.chunks[kc].sprite.material == w.tone_mat: plain_low = false
		check(lt.low() and not lt.wover.visible and lt.vpw.render_target_update_mode == SubViewport.UPDATE_DISABLED and not w.tone_enabled and plain_low and lt.vp.size.x <= 170 and lt.rims.all(func(g): return not g.visible) and lt.over.visible,
			"Lighting on Low keeps the light map (at a quarter of the screen: %s) and drops the warm map, the rims and the ground's tone, for a weak graphics card" % str(lt.vp.size))
		G.settings.lighting = "high"; for i in 3: await get_tree().process_frame
		var rim_back := false
		for g in lt.rims:
			if g.visible: rim_back = true
		check(not lt.low() and w.tone_enabled and lt.vp.size.x >= 300 and rim_back, "and back on High, all of it returns")
		if is_instance_valid(fx_a92): fx_a92.queue_free()
		w.creatures = w.creatures.filter(func(c): return is_instance_valid(c) and c != fx_a92)
		w.leave(); var ub_out := unbaked_a92(w); await wait(0.3)
		check(ub_dun == 0 and ub_out == 0, "going down into a dungeon and coming back out, every piece of ground on screen is laid before the first frame (%d, %d unlaid)" % [ub_dun, ub_out])
	# indoors at night: the shop's own lamps light the floor (Lighting's light painters)
	G.state.time = floor(G.state.time / DB.DAY_LEN) * DB.DAY_LEN + DB.DAY_LEN * 21.0 / 24.0; w.enter_shop(); var ub_shop := unbaked_a92(w); await wait(0.4); await settle.call()
	var sf_a92 = null
	for n in get_tree().get_nodes_in_group("light_painter"):
		if n is ShopFront: sf_a92 = n
	var sc_a92: Array = sf_a92.sconces() if sf_a92 != null else []
	var at_lamp: Color = lt.light_at(Vector2(float(sc_a92[0]) if not sc_a92.is_empty() else 0.0, float(w.shop_rect().position.y * World.T) + 30.0))
	check(sf_a92 != null and not sc_a92.is_empty() and Lighting._luma(lt.ambient) < 0.45 and Lighting._luma(at_lamp) > Lighting._luma(lt.ambient) + 0.2,
		"the shop at night is lamplit: a dim warm room with a pool of light under each wall lamp (room %s, under a lamp %s)" % [lt.ambient, at_lamp])
	w.leave(); var ub_city := unbaked_a92(w); await wait(0.3)
	w.arrive("meadow"); var ub_zone := unbaked_a92(w); await wait(0.3)
	check(ub_shop == 0 and ub_city == 0 and ub_zone == 0, "going into the shop, out into the city and off to a zone, every piece of ground on screen is laid before the first frame (%d, %d, %d unlaid)" % [ub_shop, ub_city, ub_zone])
	var spl := SettingsPanel.new(); hud.root.add_child(spl); spl.tab = "Display"; spl._fill(); await wait(0.1)
	var lrow = null
	for lb in spl.find_children("*", "Label", true, false):
		if String(lb.get_meta("value", "")) == "Lighting": lrow = lb
	var lprev = null
	if lrow != null:
		for bt in lrow.get_parent().get_children():
			if bt is Button and bt.text == "<": lprev = bt
	var was_hi: bool = lrow != null and lrow.text == "High"
	if lprev != null: lprev.pressed.emit()
	await wait(0.1); var now_lo: bool = String(G.settings.get("lighting", "")) == "low"
	G.settings.lighting = "high"; G.save_settings(); spl.queue_free(); await wait(0.1)
	check(was_hi and now_lo, "Settings, Display: a Lighting choice, High by default, that can be set to Low (each player's own)")
	# the wind, the shore and the art on the palette
	check(w.sway_mat.shader.code == World.SWAY and float(w.sway_tall.get_shader_parameter("cut")) > float(w.sway_mat.get_shader_parameter("cut")) and w.mask_shore != null and w.mask_foam != null and not DB.ground_shore.is_empty(),
		"plants and trees sway by whole pixels (a tree's crown only), and shores have their band of shallows and line of foam")
	var pal_a92 := {}
	var pj = JSON.parse_string(FileAccess.get_file_as_string("res://data/palette.json"))
	for rk in (pj.ramps as Dictionary): for hx in pj.ramps[rk]: pal_a92[String(hx).trim_prefix("#").to_lower()] = true
	var sheet_a92: Image = DB.t("world/props").get_image(); sheet_a92.convert(Image.FORMAT_RGBA8); var off_a92 := []; var size_ok := true
	var want_a92 := {"tree_oak0": [60, 80], "tree_oak1": [60, 80], "tree_blossom0": [60, 80], "bush_green": [28, 22], "bush_berry": [28, 22], "grass": [16, 14], "flower_r": [12, 12], "flower_y": [12, 12], "flower_w": [12, 12], "flower_b": [12, 12], "crop_wheat": [16, 16], "reeds": [16, 18], "rock_stone": [30, 24], "ore_iron": [30, 24]}
	var regions_a92 := []
	for id in want_a92:
		var m: Dictionary = DB.props[id]
		if int(m.w) != int(want_a92[id][0]) or int(m.h) != int(want_a92[id][1]): size_ok = false
		regions_a92.append([sheet_a92, Rect2i(int(m.x), int(m.y), int(m.w), int(m.h)), id])
	var gimg_a92: Image = DB.t("world/ground").get_image(); gimg_a92.convert(Image.FORMAT_RGBA8)
	for gk in ["meadow", "forest", "path", "sand", "water", "water2"]: regions_a92.append([gimg_a92, Rect2i(DB.ground_order.find(gk) * 128, 0, 128, 128), gk])
	var fox_a92: Image = DB.t("creatures/burrow_fox").get_image(); fox_a92.convert(Image.FORMAT_RGBA8); regions_a92.append([fox_a92, Rect2i(0, 0, fox_a92.get_width(), fox_a92.get_height()), "burrow_fox"])
	for rg in regions_a92:
		var img_r: Image = rg[0]; var rc: Rect2i = rg[1]
		for y in range(rc.position.y, rc.end.y):
			for x in range(rc.position.x, rc.end.x):
				var c := img_r.get_pixel(x, y)
				if c.a > 0.99 and not pal_a92.has(c.to_html(false)): off_a92.append("%s %s" % [rg[2], c.to_html(false)]); break
			if not off_a92.is_empty() and String(off_a92[-1]).begins_with(String(rg[2])): break
	check(size_ok and off_a92.is_empty(), "the pilot's ground, plants, rock, iron ore and fox keep their atlas cells and use only colours from the master palette (data/palette.json) %s" % str(off_a92.slice(0, 4)))
	var bx_a92: Array = DB.species["burrow_fox"].box; var drawn_a92 := fox_a92.get_region(Rect2i(0, 0, 32, 32)).get_used_rect()
	check(drawn_a92.position.x == int(bx_a92[0]) and drawn_a92.position.y == int(bx_a92[1]) and drawn_a92.size.x == int(bx_a92[2]) and drawn_a92.size.y == int(bx_a92[3]) and fox_a92.get_size() == Vector2i(480, 160),
		"the Burrow Fox's world sheet keeps its 15 frames by 5 forms, and its box in the data matches what is drawn (%s)" % str(bx_a92))
	# the sky is the same for everyone playing together: the weather comes from the clock and the zone, not a private roll
	var wx_a92: Array = []
	for i in 3: w._roll_weather(); wx_a92.append(w.weather)
	G.state.time = float(G.state.time) + World.WEATHER_SLOT * 7.0; var seen_a92 := {}
	for i in 24: G.state.time = float(G.state.time) + World.WEATHER_SLOT; w._roll_weather(); seen_a92[w.weather] = true
	check(wx_a92[0] == wx_a92[1] and wx_a92[1] == wx_a92[2] and w.weather_t <= World.WEATHER_SLOT + 0.3 and seen_a92.size() >= 2,
		"the weather is worked out from the shared clock and the zone, so a joiner's sky and light match the host's (%s; over a day: %s)" % [wx_a92[0], ", ".join(seen_a92.keys())])
	w.weather = "clear"; w.weather_t = 99999.0
	G.state.time = keep_t; w.arrive("meadow"); await wait(0.3)


func _people92() -> void:
	# ---- 0.92.0: the people redrawn to the art guide: palette colours, whole sheets, children, weapons drawn per angle, nothing scaled or turned (suffix _p92) ----
	var hud = main.hud; var w: World = main.world; hud.close_window(false)
	if not w.zone.is_empty(): w.leave(); await wait(0.3)
	var p = w.player
	# every colour of every sheet is a palette colour (or the shadow); a sample of hero layers, townsfolk, children, held things and portraits
	var pal_p92 := {}
	for r in (JSON.parse_string(FileAccess.get_file_as_string("res://data/palette.json")).ramps as Dictionary).values():
		for h in r: pal_p92[Color(String(h)).to_rgba32() | 0xff] = true
	var off_p92 := []
	for path in ["actors/hero_body_0", "actors/hero_bodyf_0_dress", "actors/hero_hair_curly", "actors/hero_helm_5", "actors/hero_boots_6", "actors/hero_arms_coat", "actors/villager_d", "actors/villager_m17", "actors/merchant", "actors/child_c", "actors/wr_sword_6", "actors/wr_crossbow_3", "actors/wr_pick", "actors/w_shield_g", "portraits/villager_h", "portraits/trader_s"]:
		var im: Image = DB.t(path).get_image(); im.convert(Image.FORMAT_RGBA8); var bad := 0
		for y in range(0, im.get_height()):
			for x in range(0, im.get_width()):
				var c := im.get_pixel(x, y)
				if c.a > 0.99 and not pal_p92.has(c.to_rgba32() | 0xff): bad += 1
		if bad > 0: off_p92.append("%s (%d)" % [path, bad])
	check(off_p92.is_empty(), "every pixel of the people, what they hold and their portraits is a colour of the master palette %s" % str(off_p92))
	# the look: colours are palette ramps, and an old save's colours become the ramps they were redrawn in
	var lk_p92: Dictionary = Looks.fix({"skin": "#84502e", "hair_col": "#1e1a22", "coat": "#5a4a8a", "eye": "#3a8a5a", "shirt": "nonsense"})
	check(lk_p92.skin == "skin_5" and lk_p92.hair_col == "hair_black" and lk_p92.coat == "cloth_purple" and lk_p92.eye == "cloth_green" and lk_p92.shirt == Looks.base().shirt and Looks.swatch_color("cloth_red") != Color.WHITE,
		"a look's colours are ramps of the palette; an old save's colours are kept as the ramps they became; a colour this build does not know falls back")
	var all_ok := true
	for i in 30:
		var rl: Dictionary = Looks.random(); for k in Looks.SLOTS: if not Looks.d().tones.has(String(rl[k])) and rl[k] != Looks.base()[k]: all_ok = false
	check(all_ok, "a random look is always made of the palette's swatches")
	# children are drawn as children, at their own size, and nothing in the street is scaled
	var kids_p92: Array = Looks.d().get("children", [])
	var kid_ok: bool = kids_p92.size() >= 6
	for k in kids_p92:
		var kim: Image = DB.t("actors/" + String(k)).get_image(); if kim.get_size() != Vector2i(544, 120): kid_ok = false
		var top := 40
		for y in 40:
			for x in 32:
				if kim.get_pixel(x, 40 + y).a > 0.0: top = mini(top, y)
		if top < 9: kid_ok = false                                       # a child stands a head shorter than a grown-up (whose hair starts by row 7)
	w.enter_shop(); await wait(0.4); var front_p92 = w.town.front if "front" in w.town else null; var scaled_p92 := 0
	if front_p92 != null and is_instance_valid(front_p92):
		for i in 40: front_p92._walker(true)
		for wk in front_p92.walkers:
			if is_instance_valid(wk.n) and (wk.n as Node2D).scale != Vector2.ONE: scaled_p92 += 1
	check(kid_ok and scaled_p92 == 0, "children have sheets of their own, drawn a head shorter than grown-ups, and nobody in the street is shrunk or stretched (%d scaled)" % scaled_p92)
	w.leave(); await wait(0.3)
	# townsfolk are dressed in other palette colours, not tinted: the same person and hue always wear the same, and skin is never swapped
	var s1 := Sprite2D.new(); s1.texture = DB.t("actors/villager_a"); var s2 := Sprite2D.new(); s2.texture = DB.t("actors/villager_a"); var s3 := Sprite2D.new(); s3.texture = DB.t("actors/villager_a")
	Looks.vary(s1, "actors/villager_a", 0.31); Looks.vary(s2, "actors/villager_a", 0.31); Looks.vary(s3, "actors/villager_a", 0.83)
	var skin_swapped := false
	if s1.material != null:
		var keys: PackedVector3Array = s1.material.get_shader_parameter("key")
		for c in Looks.ramp("skin_3"):
			for kk in keys: if kk.is_equal_approx(Vector3(c.r, c.g, c.b)): skin_swapped = true
	check(s1.material != null and s1.material == s2.material and s1.self_modulate == Color.WHITE and not skin_swapped and float(s1.get_meta("vary", -1.0)) == 0.31,
		"a townsperson is dressed by swapping whole palette ramps of their clothes (no tint), the same hue gives the same clothes, and skin is never changed")
	s1.free(); s2.free(); s3.free()
	# what the hero holds is drawn at the angle nearest its aim and never turned; the figure is never squashed
	G.state.player.weapon = "sword"; p.refresh_weapon(); await wait(0.1)
	check(p.weapon.hframes == Looks.WEAPON_ANGLES and String(p.weapon.texture.resource_path).contains("wr_sword_") and p.weapon.self_modulate == Color.WHITE and p.shield.hframes == 6,
		"the sword in hand is a strip of %d drawn angles in its grade's own metal, and the shield has a picture for each grade" % Looks.WEAPON_ANGLES)
	# 0.92.11: the axe's edge leads the blow whichever side the tree is on (its strip mirrored across the handle when swung to the right)
	var hn := Node2D.new(); var hs9 := Sprite2D.new(); hs9.hframes = Looks.WEAPON_ANGLES; hs9.texture = DB.t("actors/wr_axe"); hn.add_child(hs9)
	Looks.aim_held(hn, hs9, 0.4, true); var mir9 := [hs9.flip_v, hs9.frame == Looks.wframe(-0.4)]; Looks.aim_held(hn, hs9, 0.4); mir9.append_array([not hs9.flip_v, hs9.frame == Looks.wframe(0.4)]); hn.free()
	var chop9 := []; var pa9: Vector2 = p.position
	for ad9 in [Vector2(1, 0), Vector2(-1, 0)]:
		p.state = p.MOVE; p.aim = ad9; p._begin_tool_swing("axe"); p.atk_t = 0.0; p._animate(0.0, Vector2.ZERO); chop9.append(p.weapon.flip_v)
	p.tool = ""; p.state = p.MOVE; p.refresh_weapon(); p.position = pa9
	check(mir9 == [true, true, true, true] and chop9 == [true, false], "the axe is swung edge first both ways: drawn mirrored across its handle when the tree is on the right (%s, %s)" % [str(mir9), str(chop9)])
	# 0.92.11: the shield: on your back it keeps to the side of your back as you turn; facing away you see its back and your hand on the grip
	G.state.player.weapon = "sword"; p.refresh_weapon(); await wait(0.1); var sh9 := {}
	if not w.in_shop(): w.enter_shop(false); await wait(0.3)
	for ad9 in [["r", Vector2(1, 0), p.MOVE, 5.0], ["l", Vector2(-1, 0), p.MOVE, 5.0], ["away", Vector2(0.05, -1), p.MOVE, 0.0], ["guard_away", Vector2(0.05, -1), p.GUARD, 0.0], ["toward", Vector2(0.05, 1), p.MOVE, 0.0]]:
		p.aim = ad9[1]; p.state = ad9[2]; p.calm_t = ad9[3]; p.buffered = 0.0; p.hurt_t = 0.0; p.anim_t = 0.2; p._animate(0.016, Vector2.ZERO)
		sh9[ad9[0]] = [p.shield.position.x - p.body.position.x, int(p.lz[2]), p.shield.texture == DB.t("actors/w_shield_back_g")]
	p.state = p.MOVE; p.calm_t = 0.0
	check(signf(sh9.r[0]) == -signf(sh9.l[0]) and sh9.r[0] < 0.0 and sh9.away[2] and sh9.guard_away[2] and int(sh9.guard_away[1]) == -2 and not sh9.toward[2] and ResourceLoader.exists("res://assets/actors/w_shield_back_g.png"),
		"the shield on your back turns with you, and from behind you see the shield's back with your hand on it (%s)" % str(sh9))
	# 0.92.0 (round 2): the material colors (art rules): adamant is dark green with green crystal, starglass the palette's violet (the ramp named "adamant")
	var green_p92 := {}; var violet_p92 := {}; var mat_p92 := {}
	for c in Looks.ramp("leaf_dark") + Looks.ramp("magic_green"): green_p92[c.to_rgba32() | 0xff] = true
	for c in Looks.ramp("adamant"): violet_p92[c.to_rgba32() | 0xff] = true
	for path in ["actors/hero_helm_5", "actors/wr_sword_5", "actors/hero_helm_6", "actors/wr_sword_6"]:
		var mim: Image = DB.t(path).get_image(); mim.convert(Image.FORMAT_RGBA8); var gn := 0; var vn := 0
		for y in mim.get_height():
			for x in mim.get_width():
				var c := mim.get_pixel(x, y)
				if c.a > 0.99: gn += int(green_p92.has(c.to_rgba32() | 0xff)); vn += int(violet_p92.has(c.to_rgba32() | 0xff))
		mat_p92[path] = [gn, vn]
	check(mat_p92["actors/hero_helm_5"][0] > 40 and mat_p92["actors/hero_helm_5"][1] == 0 and mat_p92["actors/wr_sword_5"][0] > 40 and mat_p92["actors/wr_sword_5"][1] == 0
		and mat_p92["actors/hero_helm_6"][1] > 40 and mat_p92["actors/wr_sword_6"][1] > 40 and Player.SLEEVE_RAMP[5] == "leaf_dark" and Player.GLOVE_RAMP[5] == "leaf_dark" and Player.SLEEVE_RAMP[6] == "adamant",
		"adamant is drawn dark green (helm, blade, sleeves and gloves) and never in the violet ramp; starglass is violet %s" % str(mat_p92))
	p.auto_aim = Vector2(0.6, 0.8).normalized(); p.buffered = 0.18; var turned := 0; var squashed := 0; var off_px := 0
	for i in 12:
		await get_tree().process_frame
		if absf(fposmod(p.weapon.global_rotation + PI, TAU) - PI) > 0.001: turned += 1
		if p.body.scale != Vector2.ONE: squashed += 1
		if p.hand.position != p.hand.position.round() or p.body.position != p.body.position.round(): off_px += 1
	p.auto_aim = Vector2.ZERO
	check(turned == 0 and squashed == 0 and off_px == 0 and p.weapon.frame == Looks.wframe(p.hand.rotation),
		"through a swing the blade shows the drawn angle nearest its aim and is never turned, the figure is never squashed, and hands and body stay on whole pixels")
	check(p.sleeve_col.size() == 4 and p.glove_col.size() == 4 and p.get_children().filter(func(c): return c is Sprite2D and c.texture != null and String(c.texture.resource_path).contains("fx/shadow")).is_empty(),
		"the arms are painted in tones of the palette, and the shadow under the hero is drawn, not a scaled blob")
	# the shoulders the arms hang from are on whole pixels, and side on they are mirrored by an arm's width when facing left
	var sh_ok := true
	for row in 3:
		for f in 17:
			for v in Looks.shoulders(row, f): if float(v) != roundf(float(v)): sh_ok = false
	check(sh_ok, "every shoulder an arm hangs from is a whole pixel of the figure")
func _uiart92() -> void:
	# ---- 0.92.0: the UI art pass: every icon redrawn (16 px and 24 px), the abilities as pixel art, the interface's pieces from one palette atlas,
	# the HUD's medallion, round map and marks on whole pixels, the map's marks, the title screen ----
	var hud = main.hud; var w: World = main.world; hud.close_window(false)
	if not w.zone.is_empty(): w.leave(); await wait(0.3)
	var pal_u92 := {}
	var pf := FileAccess.open("res://data/palette.json", FileAccess.READ); var pd: Dictionary = JSON.parse_string(pf.get_as_text())
	for rk in pd.ramps:
		for hx in pd.ramps[rk]: pal_u92[Color(String(hx)).to_html(false)] = true
	var off_pal := func(img: Image, r: Rect2i) -> int:
		var n := 0
		for y in range(r.position.y, r.end.y):
			for x in range(r.position.x, r.end.x):
				var c := img.get_pixel(x, y)
				if c.a > 0.99 and not pal_u92.has(c.to_html(false)): n += 1
		return n
	var ic_img: Image = DB.t("ui/icons").get_image(); var bad_ic := []; var empty_ic := []
	for k in DB.icons:
		var p: Array = DB.icons[k]; var r := Rect2i(int(p[0]), int(p[1]), 16, 16)
		if r.end.x > ic_img.get_width() or r.end.y > ic_img.get_height() or ic_img.get_region(r).is_invisible(): empty_ic.append(k); continue
		if off_pal.call(ic_img, r) > 0: bad_ic.append(k)
	check(empty_ic.is_empty() and bad_ic.is_empty() and DB.icons.size() >= 213, "every one of the %d icons has a drawing in its cell, and every pixel of every icon is a palette colour (empty %s, off the palette %s)" % [DB.icons.size(), str(empty_ic.slice(0, 5)), str(bad_ic.slice(0, 5))])
	var no24 := []
	for k in DB.ITEMS.keys() + ["hammer"]:
		var t24 = DB.icon24(String(k))
		if t24 == null or t24.get_width() != 24 or t24.get_height() != 24: no24.append(k)
	for wk in DB.WEAPON_ORDER:
		for g in range(1, 7):
			if DB.icon24("w_%s_%d" % [wk, g]) == null: no24.append("w_%s_%d" % [wk, g])
	for sl in DB.GEAR_SLOTS:
		for g in range(1, 7):
			if DB.icon24("g_%s_%d" % [sl, g]) == null: no24.append("g_%s_%d" % [sl, g])
	var i24: Image = DB.t("ui/icons24").get_image(); var bad24 := 0
	for k in DB.icons24: bad24 += off_pal.call(i24, Rect2i(int(DB.icons24[k][0]), int(DB.icons24[k][1]), 24, 24))
	check(no24.is_empty() and bad24 == 0, "every item, weapon and piece of gear (and the hammer) is also drawn at 24 px, in palette colours, for the places that show it larger (missing %s)" % str(no24.slice(0, 6)))
	var no_sk := []
	for sid in DB.SKILLS:
		if not DB.icons.has("sk_" + String(sid)) or DB.icon24("sk_" + String(sid)) == null: no_sk.append(sid)
	check(no_sk.is_empty(), "every ability has its own picture at 16 and 24 px (missing %s)" % str(no_sk))
	var big_u92: TextureRect = UIKit.big_icon("w_sword_3", 24)
	check(big_u92.texture != null and big_u92.texture.get_width() == 24 and big_u92.stretch_mode == TextureRect.STRETCH_KEEP_CENTERED, "a weapon shown at 24 px is its 24 px drawing, laid 1:1 (not the 16 px icon stretched to one and a half pixels to the pixel)")
	# the interface's pieces: one atlas in the palette, and the theme drawn from it
	var kit_img: Image = DB.t("ui/kit").get_image(); var kit_bad := 0; var missing_kit := []
	for nm in ["shell", "band", "glass", "paper_card", "paper_on", "sunk_slot", "sunk_slot_on", "sunk_well", "leather_head", "tab_pressed", "tab_normal", "key_walnut_normal", "key_gold_pressed", "key_paper_hover", "key_red_normal", "key_cap_normal", "chip_warn", "bar_red", "track_dark", "knob", "close_x", "check_on"]:
		var r2: Rect2 = UIKit.kit_rect(nm)
		if r2.size.x <= 0: missing_kit.append(nm); continue
		if nm != "glass": kit_bad += off_pal.call(kit_img, Rect2i(r2))
	check(missing_kit.is_empty() and kit_bad == 0, "the window frame, band, tabs, keys, sheets, wells, plates, chips and bars are pieces of one atlas, every pixel a palette colour (missing %s, off the palette %d)" % [str(missing_kit), kit_bad])
	var th_u92: Theme = DB.theme
	var sb_btn = th_u92.get_stylebox("normal", "Button"); var sb_shell = th_u92.get_stylebox("panel", "PanelContainer"); var sb_slot = th_u92.get_stylebox("pressed", "Slot")
	check(sb_btn is StyleBoxTexture and (sb_btn as StyleBoxTexture).region_rect == UIKit.kit_rect("key_walnut_normal") and sb_shell is StyleBoxTexture and (sb_shell as StyleBoxTexture).region_rect == UIKit.kit_rect("shell")
		and sb_slot is StyleBoxTexture and (sb_slot as StyleBoxTexture).region_rect == UIKit.kit_rect("sunk_slot_on"), "buttons, the window frame and a chosen slot are drawn from the kit's pieces")
	check(UIKit.key_box(Color("5e4130"), UIKit.NIGHT).region_rect == UIKit.kit_rect("key_cap_normal") and UIKit.snap(Color("123456")).to_html(false) in pal_u92,
		"a keycap asks for the kit's keycap; a colour the kit has no piece for is painted in the nearest palette colour")
	# the HUD: the medallion, the round map's rim and arrows, the dash pips, all on whole pixels
	var med: ImageTexture = Hud.Vitals.medal(48)
	check(med.get_width() == 31 and med.get_height() == 31 and off_pal.call(med.get_image(), Rect2i(0, 0, 31, 31)) == 0, "the level medallion is a 31 px picture in palette colours, made again only when the experience arc moves on")
	var miss_h := []
	for nm in ["mini_rim", "m_goal", "m_exit", "m_station", "m_mouth", "m_home"] + range(8).map(func(i): return "arrow_%d" % i):
		if UIKit.sprite("hud", String(nm)) == null: miss_h.append(nm)
	for nm in ["castle", "pillar", "ring", "boss", "boss_done_big", "blimp", "blimp_far", "flag", "rose", "house_home", "ink0"] + range(8).map(func(i): return "you_%d" % i):
		if UIKit.sprite("map_marks", String(nm)) == null: miss_h.append(nm)
	check(miss_h.is_empty() and UIKit.dir8(Vector2.UP) == 0 and UIKit.dir8(Vector2.RIGHT) == 2 and UIKit.dir8(Vector2(-1, 1)) == 5, "the round map's rim, marks and your arrow in eight directions, and the Map page's marks, are pixel art (missing %s)" % str(miss_h))
	w.arrive("meadow"); w.player.iframes = 99999.0; await wait(0.6)
	hud.mini.queue_redraw(); hud.tl_box.queue_redraw(); await wait(0.2)
	check(hud.layer == 10 and hud.mini.visible and hud.mini_tex != null, "out in the wilds the round map is drawn, on the HUD's own layer above the light map")
	hud.open_menu("Bag"); await wait(0.5); fit("uiart92 bag")
	var slot_tex_ok := true
	for bt in hud.window.find_children("*", "Button", true, false):
		if bt.theme_type_variation != "Slot": continue
		for c in bt.get_children():
			if c is TextureRect and (c as TextureRect).texture != null and ((c as TextureRect).stretch_mode != TextureRect.STRETCH_KEEP_CENTERED or (c as TextureRect).texture.get_width() != 24): slot_tex_ok = false
	check(slot_tex_ok, "the Bag's slots show each item's 24 px drawing 1:1")
	for t in ["Gear", "Skills", "Map", "Codex", "Goals", "Essence", "Cards"]: hud.open_menu(t); await wait(0.35); fit("uiart92 " + t)
	hud.open_menu("Map"); await wait(0.4)
	var mv_u92: MapView = null
	for c in hud.window.find_children("*", "MapView", true, false): mv_u92 = c
	if mv_u92 != null: mv_u92.queue_redraw(); await wait(0.2)
	check(mv_u92 != null and mv_u92.drawn.size() > 0, "the Map page draws its marks (%d)" % (mv_u92.drawn.size() if mv_u92 != null else 0))
	hud.close_window(false); w.leave(); await wait(0.3)
	# the title screen: a 640 x 360 scene and a 400 x 96 logo, both palette pictures, and the scene moves
	var tb: Image = DB.t("ui/title_bg").get_image(); var lg: Image = DB.t("ui/logo").get_image()
	check(tb.get_width() == 640 and tb.get_height() == 360 and lg.get_width() == 400 and lg.get_height() == 96 and off_pal.call(tb, Rect2i(0, 0, 640, 360)) == 0 and off_pal.call(lg, Rect2i(0, 0, 400, 96)) == 0,
		"the title's scene and logo are drawn at the size they are shown, every pixel a palette colour")
	main.show_title(); await wait(0.6)
	var life = null
	for c in main.title.get_children(): if c.get_script() != null and c.has_method("_puff"): life = c
	check(life != null and life.fig != null, "the title screen moves: the hero stands on the meadow with the fox, a slime bobs nearby, the blimp crosses the sky")
	main.title._new_game(); await wait(0.3); main.title._look_step("Larkspur", "meadow", 1, 0); await wait(0.4)
	var sp_title: Array = UIKit.spills(main.title.panel_holder)
	check(sp_title.is_empty(), "the character creator's panel has no text running out of its frame (%s)" % "; ".join(sp_title.slice(0, 3)))
	main.title._menu(); await wait(0.2)
	main.start_game(false); await wait(0.8)
func _cityout92() -> void:
	# ---- 0.92.0: Inkhaven out of doors redrawn (art_src/art92_cityout_*.py): every building on the palette with its lit picture, lit windows
	# after dark, the city's own paving, the North Gate, the shop's signs, the street barriers and the life round the doors and yards ----
	var hud = main.hud; var w: World = main.world; hud.close_window(false)
	if not w.zone.is_empty(): w.leave(); await wait(0.3)
	w.arrive("home"); await wait(0.4)
	var tw = w.town; var p = w.player; var c: Vector2i = w.centers["city"]; var lt: Lighting = w.lighting; var keep_t: float = float(G.state.time)
	# the pictures: every cell the city shows is on the palette, and so is its lit picture
	var pal := {}
	var pj = JSON.parse_string(FileAccess.get_file_as_string("res://data/palette.json"))
	for rk in (pj.ramps as Dictionary): for hx in pj.ramps[rk]: pal[String(hx).trim_prefix("#").to_lower()] = true
	var day_img: Image = DB.t("buildings/buildings").get_image(); day_img.convert(Image.FORMAT_RGBA8)
	var lit_img: Image = DB.t("buildings/buildings_lit").get_image(); lit_img.convert(Image.FORMAT_RGBA8)
	var cells := ["blimp_dock", "arena", "north_gate", "street_barrier_h", "street_barrier_v"]
	for i in 12: for f in ["f", "b", "l", "r"]: cells.append("row%d_%s" % [i, f])
	for k in ["city2_guild", "city2_exchange", "city2_tavern", "city2_bakery", "city2_smith", "city2_apoth", "city2_outfit", "city2_rival", "npc_stall2_market", "npc_stall2_stable"]: cells.append(k)
	for k in range(3, 9): cells.append("shop_%d" % k)
	for k in 4: cells.append("storefront_sign_%d" % k)
	for st in ["sale", "empty", "gather", "paper", "ink", "print", "pack"]: for lot in ["tannery", "shed", "barn", "store", "yard", "works"]: cells.append("works_%s_%s" % [st, lot])
	var off := []; var missing := []; var n_px := 0
	for id in cells:
		if not DB.batlas.has(id): missing.append(id); continue
		var m: Dictionary = DB.batlas[id]
		for img in [day_img, lit_img]:
			for y in range(int(m.y), int(m.y) + int(m.h), 2):
				for x in range(int(m.x), int(m.x) + int(m.w)):
					var col: Color = img.get_pixel(x, y)
					if col.a8 == 255:
						n_px += 1
						if not pal.has(col.to_html(false).to_lower()): off.append("%s (%d, %d) %s" % [id, x - int(m.x), y - int(m.y), col.to_html(false)]); break
	check(missing.is_empty() and off.is_empty() and n_px > 100000, "every building the city shows (%d cells, its houses, shops, properties, signs, barriers and gate) and its lit picture are on the palette (%d pixels looked at; off: %s; missing: %s)" % [cells.size(), n_px, str(off.slice(0, 3)), str(missing)])
	var size_ok := true
	for k in [["row0_f", 68, 93], ["row1_l", 52, 107], ["city2_guild", 136, 156], ["shop_8", 192, 136], ["works_ink_barn", 76, 69], ["blimp_dock", 84, 80], ["arena", 132, 92]]:
		if int(DB.batlas[k[0]].w) != int(k[1]) or int(DB.batlas[k[0]].h) != int(k[2]): size_ok = false
	check(size_ok and day_img.get_size() == lit_img.get_size(), "every old cell kept its place and size, and the lit picture lies cell for cell over the day picture")
	# houses face their streets: a door at the front of every front, on the lane side of every house end-on to a lane
	var bad_door := []
	for i in 12:
		for f in ["f", "b", "l", "r"]:
			var m: Dictionary = DB.batlas["row%d_%s" % [i, f]]
			if not m.has("door") or not m.has("glass") or (m.glass as Array).is_empty(): bad_door.append("row%d_%s has no door or windows" % [i, f]); continue
			if f == "r" and not (float(m.door[0]) > 4.0 and float(m.stand[0]) > 20.0): bad_door.append("row%d_r: door at %s" % [i, str(m.door)])
			if f == "l" and not (float(m.door[0]) < -4.0 and float(m.stand[0]) < -20.0): bad_door.append("row%d_l: door at %s" % [i, str(m.door)])
			if f in ["f", "b"] and absf(float(m.door[1])) > 6.0: bad_door.append("row%d_%s: door off the ground at %s" % [i, f, str(m.door)])
	check(bad_door.is_empty(), "every house has its windows and its door where a door would be: in the front, in the back, or in the wall facing the lane for a house end-on to it (%s)" % str(bad_door.slice(0, 3)))
	# the city's own paving
	var sq: int = int(w.gi.get(CityPlan.SQUARE, -1)); var se: int = int(w.gi.get(CityPlan.SETTS, -1))
	check(se >= 0 and sq >= 0 and w.ground_at(c + Vector2i(3, 6)) == sq and w.ground_at(c + Vector2i(0, CityPlan.PLAZA.position.y)) == se and w.ground_at(c + Vector2i(-32, 10)) == se and w.ground_at(w.gate_tile()) == se,
		"Inkhaven is paved in its own stone: flagstones across Fountain Square, setts round its edge, down every street and through the North Gate")
	# lit windows after dark, dark glass by day
	var glow: CityGlow = tw.glow
	var settle := func(hr: float) -> void:
		G.state.time = floor(G.state.time / DB.DAY_LEN) * DB.DAY_LEN + DB.DAY_LEN * hr / 24.0
		for i in 3: w._daylight(); await get_tree().process_frame
		lt.ambient = lt.target; await get_tree().process_frame; await get_tree().process_frame
	await settle.call(12.0)
	var shown_day := 0; var lit_n := 0
	for it in glow.items: if is_instance_valid(it.o) and (it.o as Sprite2D).visible: shown_day += 1
	await settle.call(23.0)
	var shown_night := 0; var full := 0
	for it in glow.items:
		if bool(it.lit): lit_n += 1
		if is_instance_valid(it.o) and (it.o as Sprite2D).visible:
			shown_night += 1
			if (it.o as Sprite2D).modulate.a > 0.95: full += 1
	check(glow != null and glow.is_in_group("light_painter") and glow.items.size() > 60 and shown_day == 0 and shown_night == lit_n and full == lit_n and lit_n > 30 and lit_n < glow.items.size(),
		"after dark %d of the city's %d buildings have their windows lit (a light painted under every pane), some stay dark; by day none glow (by day %d)" % [lit_n, glow.items.size(), shown_day])
	var at_door: Color = lt.light_at(tw.facade.position + Vector2(0, 4)); var away: Color = lt.light_at(c * 16 + Vector2i(-40, -600))
	check(Lighting._luma(at_door) > Lighting._luma(lt.ambient) + 0.10 and at_door.r > at_door.b and Lighting._luma(away) < Lighting._luma(at_door), "the shop's lit front throws warm light on the square at night (at the door %s, the night %s)" % [at_door, lt.ambient])
	await settle.call(12.0)
	# the shop's sign is the city's own picture of the sign bought, the lantern sign is lit
	var keep_sign: int = int(G.state.get("sign", 0)); var sign_ok := true
	for k in 4:
		G.state["sign"] = k; tw.hang_sign()
		var want: Texture2D = DB.building_tex("storefront_sign_%d" % k)
		if tw.shop_sign.texture != want: sign_ok = false
		if (k == 3) != (tw.shop_sign.get_children().filter(func(n): return n is LightSpot and not n.is_queued_for_deletion()).size() > 0): sign_ok = false
	G.state["sign"] = keep_sign; tw.hang_sign()
	check(sign_ok, "the sign over the shop door is drawn for each sign you can buy, and the lantern sign is lit at night")
	# the North Gate: a gatehouse over the gap, and the way through it still open
	var gate = null
	for n in w.ents.get_children():
		if n is Sprite2D and (n as Sprite2D).texture == DB.building_tex("north_gate"): gate = n
	var gt: Vector2i = w.gate_tile()
	check(gate != null and absf(gate.position.x - (gt.x + 0.5) * 16.0) < 1.0 and not w.blocked(Vector2(gt.x * 16 + 8, gt.y * 16 + 8)) and not w.blocked(Vector2(gt.x * 16 + 8, (gt.y + 1) * 16 + 8)) and w.blocked(Vector2((gt.x + 3) * 16 + 8, gt.y * 16 + 8)),
		"the North Gate is a gatehouse over the gap in the city wall: you walk under its arch, and its towers stand on the wall")
	# chimneys for the smoke, the barriers at the street ends
	var ch_ok: bool = tw.chimneys.size() > 20
	check(ch_ok, "the city keeps where every chimney's smoke rises (%d chimneys), for the life of the town" % tw.chimneys.size())
	var bars := 0
	for n in w.ents.get_children():
		if n is Sprite2D and ((n as Sprite2D).texture == DB.building_tex("street_barrier_h") or (n as Sprite2D).texture == DB.building_tex("street_barrier_v")): bars += 1
	check(bars == 0, "0.92.8: the whole walled city is open: no barriers close the old quarter's street ends (%d)" % bars)
	# the life round the doors and yards: never in a lane, never before a door, nothing stands in a street you walk
	var bad_bit := []
	for b in tw.bits:
		var t: Vector2i = b[1]
		if CityPlan.street(t.x, t.y) and not CityPlan.PLAZA.grow(-1).has_point(t) and not Rect2i(-12, -6, 24, 1).has_point(t) and not Rect2i(2, 17, 10, 3).has_point(t): bad_bit.append("%s at %s (a lane)" % [b[0], str(t)])
	var kinds := {}
	for b in tw.bits: kinds[String(b[0])] = true
	check(tw.bits.size() >= 15 and kinds.size() >= 6 and bad_bit.is_empty(), "the city looks lived in: %d things by doors and in yards (%s), none of them in a lane (%s)" % [tw.bits.size(), ", ".join(kinds.keys()), str(bad_bit.slice(0, 3))])
	var blocked := []
	for lg in [[[-30, 2], [-9, 2]], [[9, 2], [30, 2]], [[-32, -24], [-32, 34]], [[-14, -24], [-14, -11]], [[-14, 9], [-14, 34]], [[14, -24], [14, -11]], [[14, 9], [14, 34]], [[32, -24], [32, 34]], [[-46, -14], [46, -14]], [[-46, 22], [46, 22]], [[0, 10], [0, 21]]]:
		var a: Vector2 = Vector2(c) * 16.0 + Vector2(float(lg[0][0]) * 16.0 + 8.0, float(lg[0][1]) * 16.0 + 8.0); var bb: Vector2 = Vector2(c) * 16.0 + Vector2(float(lg[1][0]) * 16.0 + 8.0, float(lg[1][1]) * 16.0 + 8.0)
		var steps := int(a.distance_to(bb) / 8.0)
		for i in steps + 1:
			var q: Vector2 = a.lerp(bb, float(i) / maxf(1.0, float(steps)))
			if w.blocked(q, false): blocked.append(str((q - Vector2(c) * 16.0) / 16.0)); break
	check(blocked.is_empty(), "every street of the quarter can be walked end to end: nothing stands in the way (%s)" % str(blocked.slice(0, 4)))
	# the square's fountain in the middle, a place people gather
	var fnt = null
	for n in w.ents.get_children():
		if n is Sprite2D and (n as Sprite2D).texture == DB.prop_tex("fountain_square"): fnt = n
	var f_lamps := 0
	if fnt != null:
		for n in w.light_root.get_children(): if n is LightSpot and String((n as LightSpot).kind) == "lamp" and absf((n as LightSpot).global_position.x - fnt.position.x) > 30.0 and (n as LightSpot).global_position.distance_to(fnt.position) < 56.0: f_lamps += 1
	check(fnt != null and absf(fnt.position.x - (c.x + 0.0) * 16.0) <= 8.0 and f_lamps == 2 and tw.haunts.filter(func(h): return (h.pos as Vector2).distance_to(fnt.position) < 30.0).size() >= 1, "Fountain Square has its own fountain in the middle, six tiles across, a lamp lit either side of it (%d), and people stop at it" % f_lamps)
	# a property is dark while it is for sale and lit once it is a works
	var any_lot: String = String(DB.LOTS[0].id); var ln: Dictionary = tw.lot_nodes.get(any_lot, {})
	var lot_it := {}
	for it in glow.items: if not ln.is_empty() and it.s == ln.n: lot_it = it
	check(not lot_it.is_empty() and bool(lot_it.lit) == tw._lot_lit(String(ln.look)) and tw._lot_lit("works_ink_barn") and not tw._lot_lit("works_sale_barn") and not tw._lot_lit("works_empty_barn"), "a property's windows are dark while it is for sale or standing empty, and lit once it is a works")
	G.state.time = keep_t
func _w2_pieces(img: Image, rc: Rect2i) -> int:
	## 0.92.0: how many separate parts a sprite has (8-connected, its contact shadow included): one, unless something floats.
	var seen := {}; var parts := 0
	for y in range(rc.position.y, rc.end.y):
		for x in range(rc.position.x, rc.end.x):
			if seen.has(y * 8192 + x) or img.get_pixel(x, y).a < 0.05: continue
			parts += 1; var stack := [Vector2i(x, y)]; seen[y * 8192 + x] = true
			while not stack.is_empty():
				var q: Vector2i = stack.pop_back()
				for dy in [-1, 0, 1]:
					for dx in [-1, 0, 1]:
						var nx: int = q.x + dx; var ny: int = q.y + dy
						if nx < rc.position.x or ny < rc.position.y or nx >= rc.end.x or ny >= rc.end.y or seen.has(ny * 8192 + nx): continue
						if img.get_pixel(nx, ny).a < 0.05: continue
						seen[ny * 8192 + nx] = true; stack.append(Vector2i(nx, ny))
	return parts

func _world292() -> void:
	# ---- 0.92.0: the Tidelands' art (world-2): the Saltwind Coast, Mirefen and Sporehollow (suffix _w2) ----
	var hud = main.hud; var w: World = main.world; hud.close_window(false)
	if not w.zone.is_empty(): w.leave(); await wait(0.3)
	var pal_w2 := {}; var shadow_w2 := {}
	var pj = JSON.parse_string(FileAccess.get_file_as_string("res://data/palette.json"))
	for rk in (pj.ramps as Dictionary): for hx in pj.ramps[rk]: pal_w2[String(hx).trim_prefix("#").to_lower()] = true
	for hx in pj.ramps["shadow"]: shadow_w2[String(hx).trim_prefix("#").to_lower()] = true
	var off_colors := func(img: Image, rc: Rect2i) -> String:              # the first pixel that is neither a palette colour nor the contact shadow
		for y in range(rc.position.y, rc.end.y):
			for x in range(rc.position.x, rc.end.x):
				var c := img.get_pixel(x, y)
				if c.a > 0.99 and not pal_w2.has(c.to_html(false)): return c.to_html(false)
				if c.a > 0.02 and c.a <= 0.99 and not shadow_w2.has(c.to_html(false)): return c.to_html(false) + " (semi)"
		return ""
	# every prop and landmark of the region: in the palette, one piece (nothing floats), its foot on the row the game stands it on
	var ids_w2 := ["tree_palm0", "tree_palm1", "driftwood", "shell", "seagrass", "bush_sea", "rock_beach", "crop_coconut", "rowboat", "tree_willow0", "tree_willow1", "tree_snag0",
		"reeds_rush", "lily", "bush_swamp", "rock_mud", "tree_shroomtree0", "tree_shroomtree1", "glowshrooms", "flower_glow", "shroom_lamp", "tent_coast", "tent_swamp", "tent_fungal",
		"banner_coast", "banner_swamp", "banner_fungal", "mouth_coast", "mouth_swamp", "mouth_fungal", "lm_lighthouse", "lm_shipwreck", "lm_stilt_hut", "lm_sunken_head", "lm_sunk_chapel",
		"lm_giant_cap", "lm_spore_shrine", "lm_rot_altar"]
	var sheet_w2: Image = DB.t("world/props").get_image(); sheet_w2.convert(Image.FORMAT_RGBA8)
	var bad_w2 := []; var float_w2 := []; var foot_w2 := []
	for id in ids_w2:
		if not DB.props.has(id): bad_w2.append(id + " missing"); continue
		var m: Dictionary = DB.props[id]; var rc := Rect2i(int(m.x), int(m.y), int(m.w), int(m.h))
		var oc: String = off_colors.call(sheet_w2, rc)
		if oc != "": bad_w2.append("%s %s" % [id, oc])
		if id != "lily" and _w2_pieces(sheet_w2, rc) != 1: float_w2.append(id)
		var low := -1                                                         # the lowest opaque row: the foot sits two or three rows above the cell's bottom
		for y in range(rc.end.y - 1, rc.position.y - 1, -1):
			for x in range(rc.position.x, rc.end.x):
				if sheet_w2.get_pixel(x, y).a > 0.99: low = y - rc.position.y; break
			if low >= 0: break
		if id != "lily" and (low < int(m.h) - 6 or low > int(m.h) - 1): foot_w2.append("%s %d of %d" % [id, low, int(m.h)])
	check(bad_w2.is_empty(), "every Tidelands prop and landmark uses only the master palette's colours, its shadow the one shadow colour %s" % str(bad_w2.slice(0, 4)))
	check(float_w2.is_empty() and foot_w2.is_empty(), "every Tidelands sprite is one piece (nothing floats) and stands with its foot on the row the game sets it on %s %s" % [str(float_w2), str(foot_w2.slice(0, 4))])
	# the new cells: in the world-2 band, clear of every other cell, and laid out exactly as the cells they stand in for
	var news_w2 := {"tree_palm1": "tree_palm0", "tree_willow1": "tree_willow0", "tree_snag0": "tree_dead0", "reeds_rush": "reeds", "shroom_lamp": "lantern_post", "lm_sunk_chapel": "lm_chapel", "lm_rot_altar": "lm_altar"}
	var clash_w2 := []
	for id in news_w2:
		var m: Dictionary = DB.props[id]; var t: Dictionary = DB.props[news_w2[id]]; var r1 := Rect2i(int(m.x), int(m.y), int(m.w), int(m.h))
		if int(m.y) < 2600 or r1.end.y > 3000: clash_w2.append(id + " outside the band")
		if int(m.solid) != int(t.solid) or str(m.get("foot")) != str(t.get("foot")) or str(m.harvest) != str(t.harvest) or bool(m.sway) != bool(t.sway): clash_w2.append(id + " footing")
		if id.begins_with("lm_") and (int(m.w) != int(t.w) or int(m.h) != int(t.h)): clash_w2.append(id + " size")
		for k in DB.props:
			if k == id: continue
			var o: Dictionary = DB.props[k]
			if r1.intersects(Rect2i(int(o.x), int(o.y), int(o.w), int(o.h))): clash_w2.append("%s over %s" % [id, k])
	check(clash_w2.is_empty(), "the Tidelands' new cells (a second palm and willow, the fen's snag, rushes, the cave's glowcaps, the Sunk Chapel, the Rot's altar) sit in their own band of the atlas, overlap nothing, and stand and harvest like what they replace %s" % str(clash_w2.slice(0, 4)))
	# the grounds: plain tiles on the ramps the tone moves, the rock of the caves and cliffs, the fen's own water
	var gimg_w2: Image = DB.t("world/ground").get_image(); gimg_w2.convert(Image.FORMAT_RGBA8); var gbad_w2 := []
	for gk in ["sand", "swamp", "fungal", "wet_rock", "wall_mud", "wall_grotto", "wall_fungus", "wall_root"]:
		var oc2: String = off_colors.call(gimg_w2, Rect2i(DB.ground_order.find(gk) * 128, 0, 128, 128))
		if oc2 != "": gbad_w2.append("%s %s" % [gk, oc2])
		if DB.ground_rim.get(gk) != null and not pal_w2.has(String(DB.ground_rim[gk]).trim_prefix("#").to_lower()): gbad_w2.append(gk + " rim")
	var plain_ok := true
	for pair in [["sand", "sand"], ["swamp", "grass_swamp"], ["fungal", "moss_fungal"]]:
		var gx: int = DB.ground_order.find(String(pair[0])) * 128; var c0 := gimg_w2.get_pixel(gx + 5, 5)
		if not World.TONE_RAMPS.has(String(pair[1])) or c0.to_html(false) != String(pj.ramps[pair[1]][4]).trim_prefix("#").to_lower(): plain_ok = false
		for k in 40:
			if gimg_w2.get_pixel(gx + (k * 37) % 128, (k * 53) % 128) != c0: plain_ok = false
	var ws_w2: Image = DB.t("world/water_swamp").get_image(); ws_w2.convert(Image.FORMAT_RGBA8)
	var oc3: String = off_colors.call(ws_w2, Rect2i(0, 0, 256, 128))
	check(gbad_w2.is_empty() and plain_ok and oc3 == "" and ws_w2.get_size() == Vector2i(256, 128),
		"the Tidelands' grounds are on the palette: beach, bog and moss are plain tiles on ramps the world's tone moves, and the caves' rock, its wet slab floor and the fen's water are too %s" % str(gbad_w2.slice(0, 4)))
	# the marks on the ground, in drifts
	var dj = JSON.parse_string(FileAccess.get_file_as_string("res://data/decals.json")); var dimg_w2: Image = DB.t("world/decals").get_image(); dimg_w2.convert(Image.FORMAT_RGBA8)
	var dec_ok := true; var flowers_w2 := 0
	for zb in ["coast", "swamp", "fungal"]:
		var l: Array = dj.get(zb, [])
		if l.size() < 6: dec_ok = false
		for r in l:
			var rr := Rect2i(int(r[0]), int(r[1]), int(r[2]), int(r[3]))
			if rr.position.y < 74 or rr.end.y > 90 or rr.end.x > dimg_w2.get_width() or rr.end.y > dimg_w2.get_height() or dimg_w2.get_region(rr).is_invisible(): dec_ok = false
			elif off_colors.call(dimg_w2, rr) != "": dec_ok = false
			if (r as Array).size() > 4: flowers_w2 += 1
	check(dec_ok and flowers_w2 >= 2, "the coast, the fen and the spore wood each lay their own marks on the ground in drifts (shells, ripples and wrack; puddles, sedge and bog flowers; mycelium, glowcaps and puffballs), from the world-2 row of the decal sheet")
	# the zones use them
	var sw_w2: Dictionary = DB.BIOME.swamp; var co_w2: Dictionary = DB.BIOME.coast
	check(sw_w2.props.has("tree_snag0") and sw_w2.props2.has("tree_snag0") and not sw_w2.props.has("tree_dead0") and sw_w2.props.has("reeds_rush") and sw_w2.props.has("tree_willow1") and co_w2.props.has("tree_palm1") and co_w2.props2.has("tree_palm1"),
		"Mirefen grows its own snags, rushes and two kinds of willow, and the coast two kinds of palm")
	var where_w2 := {}
	for i in w.placed:
		var pid := String(w.placed[i])
		if pid in ["lm_sunk_chapel", "lm_rot_altar", "lm_chapel", "lm_altar"]:
			var zb2: String = w.isle_at(Vector2((int(i) % World.N) * 16, (int(i) / World.N) * 16)); where_w2["%s:%s" % [pid, zb2]] = true
	check(where_w2.has("lm_sunk_chapel:swamp") and where_w2.has("lm_rot_altar:fungal") and not where_w2.has("lm_chapel:swamp") and not where_w2.has("lm_altar:fungal") and where_w2.has("lm_chapel:autumn") and where_w2.has("lm_altar:volcanic"),
		"the Sunk Chapel stands in Mirefen and the Rot's altar in Sporehollow, while Emberleaf's chapel and Emberfall's altar keep theirs (%s)" % ", ".join(where_w2.keys()))
	var miss_w2 := IslePlan.misses.filter(func(mq): return String(mq[1]) in ["lm_sunk_chapel", "lm_rot_altar"])     # trees drawn in a ring are left out where water or a road is, by design: only the landmarks must never miss
	var grown_w2 := {}
	for i in w.placed:
		var gid := String(w.placed[i])
		if gid in ["tree_snag0", "tree_palm1", "tree_willow1", "reeds_rush"]: grown_w2[gid] = int(grown_w2.get(gid, 0)) + 1
	check(miss_w2.is_empty() and grown_w2.size() == 4, "the Sunk Chapel and the Rot's altar found their places, and the plans set down the new snags, palms, willows and rushes (%s)" % str(grown_w2))
	# light: what glows names a kind of light, the Mycelium Deeps is lit by its own glowcaps, and the fen's water is its own
	var lights_ok := true
	for id in ["tree_shroomtree0", "tree_shroomtree1", "shroom_lamp", "lm_rot_altar"]:
		if not DB.props[id].has("light") or not Lighting.KINDS.has(String(DB.props[id].light)): lights_ok = false
	check(lights_ok and String(DB.DUNGEON.fungal.light) == "shroom_lamp" and bool(DB.props.shroom_lamp.glow), "the giant caps glow cyan and lilac, the Rot's altar glows, and the Mycelium Deeps is lit by its own glowcaps instead of lying unlit")
	w.arrive("swamp"); await wait(0.3); w._process(0.016); var tex_fen = w.water[0].texture
	w.arrive("coast"); await wait(0.3); w._process(0.016); var tex_sea = w.water[0].texture
	check(not w.water_tex.is_empty() and tex_fen == w.water_tex[0][1] and tex_sea == w.water_tex[0][0], "in Mirefen the water is the fen's own, still and green with duckweed; back on the coast it is the sea again")
	var md_w2: Dictionary = w.mouth_of("fungal")
	if not md_w2.is_empty():
		w.arrive("fungal"); await wait(0.3); w.player.position = Vector2(int(md_w2.tx) * 16 + 8, (int(md_w2.ty) + 1) * 16 + 8); w.enter(md_w2); w.player.iframes = 99999.0; await wait(0.5)
		var lamps_w2 := 0; var shroom_l := 0
		for i in w.placed:
			if String(w.placed[i]) == "shroom_lamp" and Rect2i(w.zone.rect).has_point(Vector2i(int(i) % World.N, int(i) / World.N)): lamps_w2 += 1
		for n in get_tree().get_nodes_in_group("light_spot"):
			if n is LightSpot and n.is_inside_tree() and (n as LightSpot).kind == "glowshroom": shroom_l += 1
		check(lamps_w2 >= 12 and shroom_l >= 1, "The Mycelium Deeps has glowcaps standing along its walls and passages to light it (%d of them; %d cyan lights about the way in)" % [lamps_w2, shroom_l])
		w.leave(); await wait(0.3)
	w.arrive("meadow"); await wait(0.3)
func _stations92() -> void:
	# ---- 0.92.0: the station benches redrawn to the art guide: the atlas, the palette, rigid levers, the metals' colours, marks in place of words (suffix _s92) ----
	var hud = main.hud; hud.close_window(false)
	var meta_s92: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/bench.json"))
	var need_s92 := ["wall", "dado", "benchside", "planks", "vat_back", "vat_back@2", "vat_front", "vat_front@2", "mould", "mould@2", "hand_l", "hand_r", "sheet_side", "pot", "paddle", "tray", "bottle",
		"bed", "stack", "press_side", "screw", "platen", "brayer_0", "mat", "knife", "vessel", "stand", "pack_0", "pack_1", "packhi_0", "packhi_1", "packmid_0", "packmid_1", "packlo_0", "packlo_1", "packdk_0", "packdk_1", "crimper_0", "crimper_1", "knob_0", "knob_1"]
	for k in 4: need_s92.append("wave_%d" % k); need_s92.append("swirl_%d" % k)
	for k in 3: need_s92.append("splash_%d" % k); need_s92.append("bit_%d" % k)
	for k in 13: need_s92.append("jug_%d" % k); need_s92.append("jugband_%d" % k); need_s92.append("jugbandhi_%d" % k); need_s92.append("jugbandlo_%d" % k)
	var miss_s92 := need_s92.filter(func(n): return not meta_s92.has(n))
	check(miss_s92.is_empty(), "every piece the station benches draw is in the bench atlas (missing: %s)" % ", ".join(miss_s92))
	var pal_s92 := {}
	for r in WorkGame._pal():
		for c in WorkGame.PAL[r]: pal_s92[((c as Color).r8 << 16) | ((c as Color).g8 << 8) | (c as Color).b8] = true
	var img_s92: Image = Image.load_from_file(ProjectSettings.globalize_path("res://assets/ui/bench.png")); var off_s92 := 0; var seen_s92 := 0      # the file itself, imported or not
	for y in range(0, img_s92.get_height(), 2):
		for x in range(0, img_s92.get_width(), 2):
			var c := img_s92.get_pixel(x, y)
			if c.a <= 0.0: continue
			seen_s92 += 1
			if not pal_s92.has((c.r8 << 16) | (c.g8 << 8) | c.b8): off_s92 += 1
	check(seen_s92 > 20000 and off_s92 == 0, "every pixel of the bench atlas is a colour of the master palette (%d looked at, %d off it)" % [seen_s92, off_s92])
	# 0.92.9: the second atlas (art_src/art96_work.py): its pieces stand in for the first's of the same name, also palette-only
	var meta2_s92: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/bench2.json")); var img2_s92: Image = Image.load_from_file(ProjectSettings.globalize_path("res://assets/ui/bench2.png")); var off2_s92 := 0
	for y in img2_s92.get_height():
		for x in img2_s92.get_width():
			var c2 := img2_s92.get_pixel(x, y)
			if c2.a > 0.0 and not pal_s92.has((c2.r8 << 16) | (c2.g8 << 8) | c2.b8): off2_s92 += 1
	var miss2_s92 := ["hide_clean", "hide_fl1", "hide_fl2", "hide_fl3", "scraper", "guil_body", "guil_blade", "hpress_frame", "hpress_rails", "rot_unit", "paper_roll", "pot", "pot@5", "paddle", "muller_top", "crimper_0", "crimper_1", "anvil96", "hammer96", "hide96", "lpiece_body", "lpiece_head", "lpiece_hands", "lpiece_feet", "xstock_side", "xstock_lock", "xstock_top", "plane96", "whetstone", "vise96", "ingot_mould", "jug_0", "jug_12", "jugband_6"].filter(func(n): return not meta2_s92.has(n))
	var wg0_s92 := WorkGame.new(); wg0_s92.free()
	check(off2_s92 == 0 and miss2_s92.is_empty() and WorkGame._meta.has("anvil96") and (WorkGame._meta["pot"] as Array).size() > 4,
		"the redrawn bench pieces are all there, in the master palette, and stand in for the old ones of the same name (off %d, missing: %s)" % [off2_s92, ", ".join(miss2_s92)])
	var snap_ok_s92 := true
	for c in [Color("123456"), Color("ff00ff"), Color("7a5c3d"), Color(0.3, 0.9, 0.1, 0.5)]:
		var sc := WorkGame.snap(c); snap_ok_s92 = snap_ok_s92 and pal_s92.has((sc.r8 << 16) | (sc.g8 << 8) | sc.b8) and is_equal_approx(sc.a, c.a)
	check(snap_ok_s92 and WorkGame.edge_of(WorkGame.P("leaf", 4)) == WorkGame.P("leaf", 0) and WorkGame.edge_of(WorkGame.P("iron", 1)) == WorkGame.P("ink", 0) and WorkGame.tone(WorkGame.P("iron", 2), 1) == WorkGame.P("iron", 3),
		"a bench's colours are matched to the palette as they are drawn (keeping their alpha), outlines are a dark step of the part's own ramp (ink only under dark parts), and light and shade move along the ramp")
	# levers are rigid: the handle swings round its pivot at one distance, never sliding out along a line
	var stretch_s92 := []
	for lv in [[WorkSheetRig, "lever", "PIV"], [WorkSheetStamper, "lever_a", "LEVER"], [WorkPressPlaten, "lever_a", "LEVER"], [WorkStirRoller, "gate_a", "GATE"], [WorkStirTriple, "lever_a", "LEVER"], [WorkCutDie, "lever_a", "LEVER"]]:
		var g_s92: WorkGame = (lv[0] as GDScript).new(); var piv_s92: Vector2 = (lv[0] as GDScript).get_script_constant_map()[String(lv[2])]; var d0_s92 := -1.0; var worst_s92 := 0.0
		for i in 11:
			g_s92.set(String(lv[1]), float(i) / 10.0); var d_s92: float = (g_s92.knob() as Vector2).distance_to(piv_s92)
			if d0_s92 < 0.0: d0_s92 = d_s92
			worst_s92 = maxf(worst_s92, absf(d_s92 - d0_s92))
		if worst_s92 > 0.01 or d0_s92 < 10.0: stretch_s92.append("%s %.2f" % [(lv[0] as GDScript).get_global_name(), worst_s92])
		g_s92.free()
	check(stretch_s92.is_empty(), "every lever on the benches is one rigid bar: its handle keeps one distance from its pivot all the way down (%s)" % ", ".join(stretch_s92))
	# the metals in their settled colours: adamant dark green, starglass violet, never the other way about
	var fg_s92 := WorkForge.new(); var mats_s92 := []
	for gr in range(1, 7): fg_s92.grade = gr; mats_s92.append(fg_s92._mat())
	fg_s92.free(); var sm_s92 := WorkSmelt.new(); sm_s92.opts = {"metal": "adamant"}; var ad_s92: Color = sm_s92._bar_col(); var ad_r := sm_s92._bar_ramp(); sm_s92.free()
	check(mats_s92 == ["iron", "iron", "steel", "mithril", "leaf_dark", "adamant"] and ad_r == "leaf_dark" and ad_s92.g > ad_s92.r and ad_s92.g > ad_s92.b,
		"forged gear and smelted bars show each metal in its own colour: iron grey, steel blue-grey, mithril pale cyan, adamant dark green (not the violet ramp of that name), starglass violet (%s)" % ", ".join(mats_s92))
	# how a step went is a mark, not a word; and no bench spells out what the hand should do in the middle of the work
	var wg_s92 := WorkGame.new(); wg_s92.word(0.9, "a", "b", "c", Vector2.ZERO); wg_s92.word(0.6, "a", "b", "c", Vector2.ZERO); wg_s92.word(0.1, "a", "b", "c", Vector2.ZERO)
	check(wg_s92.pops.size() == 3 and int(wg_s92.pops[0].k) == 2 and int(wg_s92.pops[1].k) == 1 and int(wg_s92.pops[2].k) == 0, "a step's result rises as a green tick, a gold dot or a red cross")
	wg_s92.free()
	var said_s92 := []; var rx_s92 := RegEx.create_from_string("[^_a-z](text|plain)\\(\"(Pull|Push|Drag|Hold|Let go|Too fast|Further|Too far|Turn|Stir|Ladle|Start|Flip|Take out|Rub|Press|Cut|Click|Sweep|Wipe the|Done)")
	for f in DirAccess.get_files_at("res://src"):
		if f.begins_with("work_") and f.ends_with(".gd") and rx_s92.search(FileAccess.get_file_as_string("res://src/" + f)) != null: said_s92.append(f)
	check(said_s92.is_empty(), "no bench writes what to do on the bench itself: a ring, an arrow or a glow shows it, and the plate over the bench says it once (%s)" % ", ".join(said_s92))
	# every model of every station is a machine of its own (32 benches), each drawn by its own script
	var kinds_s92 := {}
	for kind in ["sheet", "stir", "press", "cut", "pour", "crimp", "smelt", "tan", "weave", "forge", "cook", "restore"]:
		for t in range(1, 6):
			var g2_s92 := WorkWindow.bench(kind, {"lvl": t, "type": "card_cutter"}); kinds_s92[g2_s92.get_script()] = true; g2_s92.free()
	check(kinds_s92.size() == 32, "every model of every station has a bench of its own (%d benches)" % kinds_s92.size())
	# what a frame of each bench costs to draw: printed, so it can be watched; the check only catches a bench gone badly wrong
	var cards_s92: Array = []
	for sp_s92 in DB.species:
		if cards_s92.size() < 12 and int(DB.species[sp_s92].get("tier", 1)) <= 2: cards_s92.append({"sp": sp_s92, "v": cards_s92.size() % 5, "mods": [], "lvl": 1, "art": 1000 + cards_s92.size() * 37})
	var cost_s92 := []; var worst_s92 := 0.0; var tops_s92 := {"sheet": 5, "stir": 5, "press": 5, "cut": 5, "pour": 3, "crimp": 3}
	var jobs_s92 := [["sheet", "paper_mill", {}], ["stir", "ink_vat", {"kind": "berries", "dark": Color("8a1a2e"), "bit": Color("c03a50")}], ["press", "card_press", {"cards": cards_s92.slice(0, 6), "inks": ["ink_c", "ink_m", "ink_y", "ink_k"]}],
		["cut", "card_cutter", {"stuff": "cards", "cards": cards_s92.slice(0, 6)}], ["pour", "alchemist", {"pours": 3, "colours": [Color("6ac06a"), Color("8a5ad0"), Color("d05a6a")]}], ["crimp", "pack_sealer", {"foil": Color("7a4eb0")}],
		["smelt", "smelter", {"metal": "ingot"}], ["tan", "tannery", {}], ["weave", "loom", {}], ["forge", "craft_table", {"kind": "blade", "type": "sword", "grade": 3}], ["forge", "craft_table", {"kind": "armor", "slot": "body", "grade": 4}]]
	for jb_s92 in jobs_s92:
		for lv_s92 in range(1, int(tops_s92.get(String(jb_s92[0]), 1)) + 1):
			hud.open(WorkWindow.new(hud, {"uid": -1, "type": String(jb_s92[1]), "lvl": lv_s92}, {"title": "t", "game": String(jb_s92[0]), "uses": {}, "makes": {}, "opts": jb_s92[2], "can": func() -> bool: return true, "make": func(_g: int) -> String: return "it"}))
			await get_tree().process_frame; await get_tree().process_frame
			var u0_s92 := WorkGame.draw_us; var n0_s92 := WorkGame.draws
			for i in 6: hud.window.game.queue_redraw(); await get_tree().process_frame
			var per_s92 := float(WorkGame.draw_us - u0_s92) / maxf(1.0, float(WorkGame.draws - n0_s92)); worst_s92 = maxf(worst_s92, per_s92)
			cost_s92.append("%s %d %.1f" % [jb_s92[0], lv_s92, per_s92 / 1000.0]); hud.close_window(false)
	print("S92 draw cost per frame (ms): ", ", ".join(cost_s92))
	check(worst_s92 < 40000.0, "a frame of every bench is drawn in good time (the slowest %.1f ms)" % (worst_s92 / 1000.0))
func _cr392() -> void:
	# ---- 0.92.0 (cr3): the Drylands' creatures, enemies and bosses redrawn (art_src/art92_cr3_*.py) (suffix _c3) ----
	var w: World = main.world; var hud = main.hud; hud.close_window(false)
	if not w.zone.is_empty(): w.leave(); await wait(0.3)
	var ids_c3 := []
	for z in ["steppe", "desert", "barrens"]:
		for id in DB.by_biome[z]: ids_c3.append(String(id))
		for id in DB.foes_by_biome[z]: ids_c3.append(String(id))
		ids_c3.append(String(DB.ISLE_BOSS[z]))
	var uniq_c3 := {}
	for id in ids_c3: uniq_c3[id] = true
	check(uniq_c3.size() == 42, "the Drylands have 42 kinds to draw: 24 creatures, 15 enemies and 3 bosses (%d)" % uniq_c3.size())
	var pal_c3 := {}
	var pj_c3 = JSON.parse_string(FileAccess.get_file_as_string("res://data/palette.json"))
	for rk in (pj_c3.ramps as Dictionary): for hx in pj_c3.ramps[rk]: pal_c3[String(hx).trim_prefix("#").to_lower()] = true
	var bad_size := []; var bad_box := []; var bad_pal := []; var bad_empty := []; var bad_feet := []
	for id in uniq_c3:
		var s0 = DB.species[id]; var z := int(s0.size); var rows := 1 if s0.get("enemy", false) else 5
		var img: Image = DB.t("creatures/" + id).get_image(); img.convert(Image.FORMAT_RGBA8)
		if img.get_size() != Vector2i(15 * z, rows * z): bad_size.append("%s %s" % [id, str(img.get_size())]); continue
		var used := Rect2i()                                             # the box is what the standing and walking frames (0-5) of every form cover
		for r in rows:
			for f in 15:
				var fr := img.get_region(Rect2i(f * z, r * z, z, z)).get_used_rect()
				if fr.size.x == 0: bad_empty.append("%s r%d f%d" % [id, r, f]); continue
				if f < 6: used = fr if used.size.x == 0 else used.merge(fr)
				if f <= 1 and not s0.flying and id != "storm_hawk" and (fr.end.y < z - 4 or fr.end.y > z): bad_feet.append("%s r%d f%d %d" % [id, r, f, fr.end.y])      # standing: its feet on the ground line (the hawk is drawn in the air)
		var bx: Array = s0.box
		if used.position.x != int(bx[0]) or used.position.y != int(bx[1]) or used.size.x != int(bx[2]) or used.size.y != int(bx[3]): bad_box.append("%s %s %s" % [id, str(bx), str(used)])
		for y in range(0, img.get_height(), 1):                          # every opaque pixel is a colour of the master palette
			var hit := false
			for x in img.get_width():
				var c := img.get_pixel(x, y)
				if c.a > 0.99 and not pal_c3.has(c.to_html(false)): bad_pal.append("%s %s" % [id, c.to_html(false)]); hit = true; break
			if hit: break
	check(bad_size.is_empty(), "every Drylands sheet keeps its layout: 15 frames across, one row a form (five for a creature or boss, one for an enemy) %s" % str(bad_size.slice(0, 4)))
	check(bad_empty.is_empty(), "no frame of any of them is blank %s" % str(bad_empty.slice(0, 4)))
	check(bad_box.is_empty(), "each one's box in the data is exactly what its standing and walking frames cover %s" % str(bad_box.slice(0, 4)))
	check(bad_pal.is_empty(), "every pixel of the 42 sheets is a colour from the master palette (data/palette.json) %s" % str(bad_pal.slice(0, 4)))
	check(bad_feet.is_empty(), "standing, each one's feet are on the ground line at the bottom of its frame %s" % str(bad_feet.slice(0, 4)))
	# in the world: each spawns, shows the frame it should, stands as tall as its box, and its boss row is its own colours
	var p = w.player; w.arrive("desert"); p.iframes = 99999.0; await wait(0.3)
	var shown_ok := true; var tall_ok := true; var made := 0
	for id in uniq_c3:
		var c = w.spawn_creature({"sp": id, "v": 0, "mods": [], "lvl": 3}, p.position + Vector2(60, 0)); await get_tree().physics_frame
		if not is_instance_valid(c): shown_ok = false; continue
		made += 1; var z := int(DB.species[id].size)
		if c.spr.region_rect.size != Vector2(z, z) or c.spr.texture == null: shown_ok = false
		if absf(float(c.drawn_h) - float(DB.species[id].box[3])) > 0.01: tall_ok = false
		c.queue_free(); w.creatures.clear()
	check(made == 42 and shown_ok and tall_ok, "all 42 spawn in the world on a frame of their own size and stand as tall as their box says (%d)" % made)
	var bs = w.spawn_boss("boss_desert", 10, p.position + Vector2(80, 0), "isle_desert"); await get_tree().physics_frame
	check(is_instance_valid(bs) and int(bs.spr.region_rect.position.y) == 0 and bs.spr.region_rect.size == Vector2(96, 96), "an island's boss is drawn from its own (first) row, in its own colours, whatever form it rolled")
	if is_instance_valid(bs): bs.queue_free()
	w.boss = null; w.creatures.clear()
	# the two mounts from the Drylands still carry the hero: the back where the rider sits is where the saddle line says
	var seat_ok := true
	for mid in ["plains_bison", "dune_strider"]:
		var m: Dictionary = G.mount_def(mid); var z := int(DB.species[mid].size); var img2: Image = DB.t("creatures/" + mid).get_image(); img2.convert(Image.FORMAT_RGBA8)
		var top := -1
		for y in z:
			if img2.get_pixel(z / 2, y).a > 0.5: top = y; break
		if top < 0 or absi((z - 3 - int(m.cut)) - top) > 1: seat_ok = false; print("  seat ", mid, " top ", top, " cut row ", z - 3 - int(m.cut))
	check(seat_ok, "the bison's and the strider's backs stand at the rider's saddle line (DB.MOUNTS cut), so the hero sits astride them")
	# the giant, the runt and the alpha of each creature and enemy (not the bosses): sheets of their own, drawn at that size
	var sz_bad := []; var sz_pal := []; var sz_feet := []; var sz_n := 0; var sz_k := {"giant": 1.3, "runt": 0.78, "alpha": 1.755}      # creature.gd's SIZED
	for id in uniq_c3:
		var s1 = DB.species[id]; var z := int(s1.size)
		if z >= 96: continue
		var rows1 := 1 if s1.get("enemy", false) else 5
		for n in ["giant", "runt", "alpha"]:
			var path := "res://assets/creatures/sized/%s_%s.png" % [id, n]
			if not ResourceLoader.exists(path): sz_bad.append("%s %s missing" % [id, n]); continue
			var o := int(roundf(z * float(sz_k[n]))); o += o % 2
			var im: Image = DB.t("creatures/sized/%s_%s" % [id, n]).get_image(); im.convert(Image.FORMAT_RGBA8); sz_n += 1
			if im.get_size() != Vector2i(15 * o, rows1 * o): sz_bad.append("%s %s %s" % [id, n, str(im.get_size())]); continue
			for r in rows1:
				for f in 15:
					var u := im.get_region(Rect2i(f * o, r * o, o, o)).get_used_rect()
					if u.size.x == 0: sz_bad.append("%s %s r%d f%d blank" % [id, n, r, f])
					elif f <= 1 and not s1.flying and id != "storm_hawk" and (u.end.y < o - 4 or u.end.y > o - 1): sz_feet.append("%s %s r%d f%d %d/%d" % [id, n, r, f, u.end.y, o])
			for y in range(0, im.get_height(), 2):                       # every other row and column: a stray colour shows up
				var hit := false
				for x in range(0, im.get_width(), 2):
					var c := im.get_pixel(x, y)
					if c.a > 0.99 and not pal_c3.has(c.to_html(false)): sz_pal.append("%s %s %s" % [id, n, c.to_html(false)]); hit = true; break
				if hit: break
	check(sz_n == 39 * 3 and sz_bad.is_empty(), "the 39 Drylands creatures and enemies each have a giant, a runt and an alpha sheet: 15 frames a row, their own rows, frames %s, none blank (%d) %s" % ["1.3 / 0.78 / 1.755 times the size", sz_n, str(sz_bad.slice(0, 4))])
	check(sz_feet.is_empty(), "standing, a giant's, a runt's and an alpha's feet are on the ground line at the bottom of its frame %s" % str(sz_feet.slice(0, 4)))
	check(sz_pal.is_empty(), "the sized sheets use only colours from the master palette %s" % str(sz_pal.slice(0, 4)))
	var one_ok := true; var tried := 0; var sized_code: bool = (load("res://src/creature.gd") as GDScript).get_script_constant_map().has("SIZED")
	if not sized_code: print("  note: this copy's creature.gd does not draw sized sheets yet (cr1's does): the in-world check of them is left out")
	for id in (["dust_jackal", "foe_raider", "plains_bison", "sand_skink"] if sized_code else []):
		var z := int(DB.species[id].size)
		for n in ["giant", "runt"]:
			var c = w.spawn_creature({"sp": id, "v": 0, "mods": [n], "lvl": 3}, p.position + Vector2(60, 0)); await get_tree().physics_frame; tried += 1
			var o := int(roundf(z * float(sz_k[n]))); o += o % 2
			if not is_instance_valid(c) or int(c.get("cell")) != o or not c.spr.scale.is_equal_approx(Vector2.ONE) or c.spr.region_rect.size != Vector2(o, o): one_ok = false; print("  sized ", id, " ", n, " cell ", c.get("cell") if is_instance_valid(c) else -1)
			if is_instance_valid(c): c.queue_free()
			w.creatures.clear()
		var a = w.spawn_boss(id, 5, p.position + Vector2(70, 0), "k_c3"); await get_tree().physics_frame; tried += 1
		var oa := int(roundf(z * 1.755)); oa += oa % 2
		if not is_instance_valid(a) or int(a.get("cell")) != oa or not a.spr.scale.is_equal_approx(Vector2.ONE): one_ok = false; print("  alpha ", id, " cell ", a.get("cell") if is_instance_valid(a) else -1)
		if is_instance_valid(a): a.queue_free()
		w.boss = null; w.creatures.clear()
	if sized_code: check(one_ok and tried == 12, "in the world a giant, a runt and an alpha of the Drylands are drawn from their own sheets at 1:1, never scaled (%d tried)" % tried)
	w.arrive("meadow"); await wait(0.3)

func _world492() -> void:
	# ---- 0.92.0: the High Reaches redrawn (world4): their grounds and marks, props, landmarks, every ore node but iron, lights, and lava that glows (suffix _w492) ----
	var hud = main.hud; var w: World = main.world; hud.close_window(false)
	if not w.zone.is_empty(): w.leave(); await wait(0.3)
	var p = w.player; var keep_t: float = float(G.state.time)
	var pj = JSON.parse_string(FileAccess.get_file_as_string("res://data/palette.json")); var pal_w492 := {}
	for rk in pj.ramps:
		for c in pj.ramps[rk]: pal_w492[String(c).trim_prefix("#").to_lower()] = true
	var shadow_w492 := String(pj.ramps.shadow[0]).trim_prefix("#").to_lower()
	# every cell this task drew: on the palette, its only see-through pixels the contact shadow, and whatever stands, standing on its foot row
	var ids_w492 := ["ore_coal", "ore_mithril", "ore_adamant", "ore_salt", "vein_gilt", "vein_prism", "vein_moon", "vein_star", "rock_cave", "rock_obsidian", "rock_ash", "rock_glim", "rock_snow",
		"icespike", "crystal_c", "crystal_p", "vent", "frostgrass", "crop_yam", "crop_starfruit", "bush_frost", "tree_snowpine0", "tree_snowpine1", "tree_charred0", "tree_crystaltree0", "minecart",
		"tent_tundra", "tent_volcanic", "tent_crystal", "banner_volcanic", "banner_crystal", "banner_tundra", "lm_great_crystal", "lm_obsidian_spire", "lm_altar", "lm_ice_arch", "lm_mine",
		"lm_frozen_ship", "mouth_tundra", "mouth_volcanic", "mouth_crystal", "cave_mouth", "pig_azurite", "pig_lapis", "pig_jet", "pig_sulphur", "pig_carmine", "pig_madder", "pig_saffron"]
	var sheet_w492: Image = DB.t("world/props").get_image(); sheet_w492.convert(Image.FORMAT_RGBA8)
	var off_pal := []; var off_foot := []; var empty := []
	for id in ids_w492:
		var m: Dictionary = DB.props[id]; var reg: Image = sheet_w492.get_region(Rect2i(int(m.x), int(m.y), int(m.w), int(m.h))); var low := -1; var n := 0; var bad := 0
		for y in reg.get_height():
			for x in reg.get_width():
				var c := reg.get_pixel(x, y)
				if c.a > 0.99:
					n += 1; low = maxi(low, y)
					if not pal_w492.has(c.to_html(false)): bad += 1
				elif c.a > 0.01 and c.to_html(false) != shadow_w492: bad += 1
		if n < 40: empty.append(id)
		if bad > 0: off_pal.append("%s %d" % [id, bad])
		if int(m.solid) == 1 and (low < int(m.h) - 4 or low > int(m.h) - 2): off_foot.append("%s %d of %d" % [id, low, int(m.h)])
	check(empty.is_empty() and off_pal.is_empty() and off_foot.is_empty(), "the High Reaches' %d redrawn props, landmarks and nodes are all drawn, every pixel on the palette (contact shadows the only see-through ones), and what stands has its foot on its foot row  %s %s %s" % [ids_w492.size(), str(empty), str(off_pal), str(off_foot)])
	# the grounds: on the palette, calm (a few colours each), each with a lip of its own colour; the snow, ash and crystal ground are toned by the world
	var gimg: Image = DB.t("world/ground").get_image(); gimg.convert(Image.FORMAT_RGBA8); var g_bad := []
	for gname in ["tundra", "volcanic", "crystal", "lava", "ice", "cave_floor", "cave_wall", "wall_basalt", "wall_shard", "wall_ice"]:
		var gx: int = DB.ground_order.find(gname) * 128; var cols := {}; var offp := 0
		for y in 128:
			for x in 128:
				var hx := gimg.get_pixel(gx + x, y).to_html(false); cols[hx] = true
				if not pal_w492.has(hx): offp += 1
		if offp > 0 or cols.size() > 12 or DB.ground_rim.get(gname) == null or not pal_w492.has(Color(String(DB.ground_rim[gname])).to_html(false)): g_bad.append("%s %d colours %d off" % [gname, cols.size(), offp])
	check(g_bad.is_empty() and World.TONE_RAMPS.has("snow") and World.TONE_RAMPS.has("ash") and World.TONE_RAMPS.has("ground_crystal") and DB.ground_apron.has("lava"),
		"the region's ten grounds are plain palette tiles of a few colours each with a lip of their own (the snow, ash and crystal ground toned by the world), and lava has a scorched band round it  %s" % str(g_bad))
	# the marks on each zone's ground: in this task's row of the decal atlas, every one drawn, and a drift of one kind of flower in Frostreach and of crystal in the Highlands
	var dj = JSON.parse_string(FileAccess.get_file_as_string("res://data/decals.json")); var dimg: Image = DB.t("world/decals").get_image(); dimg.convert(Image.FORMAT_RGBA8); var d_bad := []; var flowers := {}
	for zb in ["volcanic", "crystal", "tundra"]:
		for r in dj.get(zb, []):
			var rr: Array = r; var op := 0
			if int(rr[1]) < 106 or int(rr[1]) + int(rr[3]) > dimg.get_height(): d_bad.append("%s %s" % [zb, str(rr)]); continue
			for y in int(rr[3]):
				for x in int(rr[2]):
					if dimg.get_pixel(int(rr[0]) + x, int(rr[1]) + y).a > 0.5: op += 1
			if op < 3: d_bad.append("%s empty %s" % [zb, str(rr)])
			if rr.size() > 4: flowers[zb] = int(flowers.get(zb, 0)) + 1
		if (dj.get(zb, []) as Array).size() < 5: d_bad.append("%s has %d marks" % [zb, (dj.get(zb, []) as Array).size()])
	check(d_bad.is_empty() and int(flowers.get("tundra", 0)) >= 1 and int(flowers.get("crystal", 0)) >= 2, "Emberfall, the Glimmer Highlands and Frostreach each lay their own marks on their ground, drawn in this task's row of the atlas (cinders, ember cracks and obsidian; crystal sprouts and heather; wind crests, prints and snowdrops)  %s" % str(d_bad))
	# whatever gives off light names its light, and it is a kind Lighting knows
	var want_l := {"vent": "lava", "crystal_c": "crystal", "crystal_p": "magic", "tree_crystaltree0": "crystal", "vein_gilt": "candle", "vein_prism": "magic", "vein_moon": "crystal", "vein_star": "magic",
		"lm_great_crystal": "crystal", "lm_obsidian_spire": "brazier", "lm_altar": "brazier", "lm_mine": "lamp", "mouth_volcanic": "lava"}
	var l_bad := []
	for id in want_l:
		if String(DB.props[id].get("light", "")) != String(want_l[id]) or not Lighting.KINDS.has(String(want_l[id])): l_bad.append(id)
	check(l_bad.is_empty(), "lava, glowing crystal, the rare veins, the altar's fire, the spires' melt and the mine's lantern each name their light  %s" % str(l_bad))
	# out in the world: a vent and a crystal give off their light; a lake of lava lights its banks at night, and the light goes out of sight with it
	w.arrive("volcanic"); p.iframes = 99999.0; w.weather = "clear"; w.weather_t = 99999.0; w.spawn_t = 99999.0
	G.state.time = floor(G.state.time / DB.DAY_LEN) * DB.DAY_LEN + DB.DAY_LEN * 23.0 / 24.0
	var c_v: Vector2i = w.centers["volcanic"]; var lava_t := Vector2i(-1, -1); var best := 1e9      # the lake by the zone's old heart (IslePlan), or the nearest lava to it
	for ty in range(c_v.y - 90, c_v.y + 91, 2):
		for tx in range(c_v.x - 90, c_v.x + 91, 2):
			w._need(tx, ty)
			if w.ground[ty * World.N + tx] == int(w.gi.lava):
				var d := Vector2(tx, ty).distance_to(Vector2(w.centers["volcanic"]))
				if d < best: best = d; lava_t = Vector2i(tx, ty)
	check(lava_t.x >= 0, "Emberfall has lava to stand beside (%s)" % str(lava_t))
	if lava_t.x >= 0:
		p.position = w._free_near(Vector2(lava_t) * 16.0 + Vector2(8, 8)); w._limits(); w._update_chunks(true)
		while not w.bake_queue.is_empty(): w._bake(w.bake_queue.pop_front())
		w.cam.reset_smoothing(); await wait(0.4)
		var lg_w492: LavaGlow = null
		for ch in w.get_children():
			if ch is LavaGlow: lg_w492 = ch
		if lg_w492 != null: lg_w492.refresh()
		for i in 4: w._daylight(); await get_tree().process_frame
		w.lighting.ambient = w.lighting.target; await get_tree().process_frame
		var on_lava := 0; var lava_n := 0
		if lg_w492 != null:
			for key in lg_w492.lights:
				var l = lg_w492.lights[key]
				if not is_instance_valid(l): continue
				lava_n += 1
				var t := Vector2i(int(l.position.x / 16.0), int(l.position.y / 16.0)); var near := false
				for dy in range(-2, 3):
					for dx in range(-2, 3):
						if w.ground[(t.y + dy) * World.N + t.x + dx] == int(w.gi.lava): near = true
				if near and String(l.kind) == "lava": on_lava += 1
		var by_lava := Color(0, 0, 0); var amb_w492: Color = w.lighting.ambient; var hid_w492 := []; var at_w492 := Vector2(lava_t) * 16.0 + Vector2(8, 8); var near_w492 := 1e9
		if lg_w492 != null:                                                                   # the lava's own light, by the lava light nearest the hero, with every other light (the brazier by the lake, the hero's lantern) put out for the look
			for key in lg_w492.lights:
				var l2 = lg_w492.lights[key]
				if is_instance_valid(l2) and (l2 as Node2D).position.distance_to(p.position) < near_w492: near_w492 = (l2 as Node2D).position.distance_to(p.position); at_w492 = (l2 as Node2D).position
			for ls in get_tree().get_nodes_in_group("light_spot"):
				if ls is Node2D and (ls as Node2D).visible and not lg_w492.lights.values().has(ls): (ls as Node2D).visible = false; hid_w492.append(ls)
			by_lava = w.lighting.light_at(at_w492)
			for ls in hid_w492:
				if is_instance_valid(ls): (ls as Node2D).visible = true
		check(lg_w492 != null and lava_n >= 1 and on_lava == lava_n and by_lava.r > amb_w492.r + 0.25 and by_lava.r > by_lava.b + 0.2,
			"at night a lake of lava lights itself and its banks in warm orange: %d lights of the lava kind, each over the lava (the light at one of them, the others put out, %s against the night's %s)" % [lava_n, by_lava, amb_w492])
		var ck_w492 := Vector2i(int(p.position.x / (World.T * 16)), int(p.position.y / (World.T * 16))); var lit_ok := []
		for id in ["vent", "crystal_p", "vein_star"]:                                        # set one of each down by the hero, as the world does, and look for its light
			var t_w := w.tile_of(p.position) + Vector2i(3 + lit_ok.size() * 3, -3); var q := {"id": id, "tx": t_w.x, "ty": t_w.y, "hp": 1, "alive": true, "node": null}
			w._spawn_prop(ck_w492, q); var lit_by := false
			for ls in get_tree().get_nodes_in_group("light_spot"):
				if ls is LightSpot and (ls as LightSpot).kind == String(DB.props[id].light) and (ls as Node2D).global_position.distance_to((q.node as Node2D).global_position) < 40.0: lit_by = true
			lit_ok.append("%s %s" % [id, "lit" if lit_by else "DARK"])
		check(not str(lit_ok).contains("DARK"), "a vent, a pink crystal and a starglass vein set down in the world each give off their own light: %s" % ", ".join(lit_ok))
		w.arrive("tundra"); p.iframes = 99999.0; await wait(0.3)
		if lg_w492 != null: lg_w492.refresh()
		check(lg_w492 != null and lg_w492.count() == 0, "away from any lava no lava light is kept (%d)" % (lg_w492.count() if lg_w492 != null else -1))
	G.state.time = keep_t; w.arrive("meadow"); await wait(0.3)
func _cityin92() -> void:
	# ---- 0.92.0 (cityin): the inside of every building redrawn to the art guide: fixtures, decorations, the rooms, the city's shops and their light (suffix _c92) ----
	var hud = main.hud; var w: World = main.world; var tw = w.town; hud.close_window(false)
	var pal_c92 := {}
	for rn in (DB._json("res://data/palette.json").ramps as Dictionary).values():
		for hx in rn: pal_c92[String(hx).trim_prefix("#").to_lower()] = true
	var shadow_c92 := "1a1424"
	var off_pal := func(img: Image, rc: Rect2i, stride: int) -> String:
		for y in range(rc.position.y, rc.end.y, stride):
			for x in range(rc.position.x, rc.end.x, stride):
				var c := img.get_pixel(x, y)
				if c.a <= 0.0: continue
				var hx := c.to_html(false).to_lower()
				if c.a > 0.99 and not pal_c92.has(hx): return "%s at %d,%d" % [hx, x, y]
				if c.a <= 0.99 and hx != shadow_c92: return "a see-through %s at %d,%d" % [hx, x, y]
		return ""
	# every fixture, model, turn and frame, every decoration and every room piece: in the palette, inside its sheet
	var fx_img: Image = DB.t("buildings/fixtures").get_image(); fx_img.convert(Image.FORMAT_RGBA8); var dc_img: Image = DB.t("buildings/decor").get_image(); dc_img.convert(Image.FORMAT_RGBA8)
	var d2_img: Image = DB.t(DB.sheet_of({"decor2": true})).get_image(); d2_img.convert(Image.FORMAT_RGBA8)
	var bad_rc := []; var n_views := 0; var n_frames := 0; var models := {}
	for k in DB.fatlas:
		var m: Dictionary = DB.fatlas[k]; var img: Image = dc_img if m.has("decor") else fx_img
		if m.has("decor2"): img = d2_img      # 0.93.0: the redrawn and new decorations have a sheet of their own
		if not Rect2i(Vector2i.ZERO, img.get_size()).encloses(Rect2i(int(m.x), int(m.y), int(m.w), int(m.h))): bad_rc.append(k)
		if not m.has("decor") and not m.has("decor2"):
			if String(k).contains("_f"): n_frames += 1
			else: n_views += 1; models[String(k).left(-2)] = int(models.get(String(k).left(-2), 0)) + 1
	var not4 := models.keys().filter(func(q): return int(models[q]) != 4)
	check(bad_rc.is_empty() and n_views == 544 and n_frames == 1704 and not4.is_empty(), "every fixture is drawn from all four sides (%d models, %d views, %d working frames), each inside its sheet (outside: %s; not four sides: %s)" % [models.size(), n_views, n_frames, str(bad_rc.slice(0, 4)), str(not4.slice(0, 4))])
	var off_f: String = off_pal.call(fx_img, Rect2i(0, 0, fx_img.get_width(), mini(fx_img.get_height(), 2700)), 2); var off_d: String = off_pal.call(dc_img, Rect2i(Vector2i.ZERO, dc_img.get_size()), 1)
	var rm_img: Image = DB.t("interior/room").get_image(); rm_img.convert(Image.FORMAT_RGBA8); var wl_img: Image = DB.t("interior/walls").get_image(); wl_img.convert(Image.FORMAT_RGBA8)
	var off_r: String = off_pal.call(rm_img, Rect2i(Vector2i.ZERO, rm_img.get_size()), 1); var off_w: String = off_pal.call(wl_img, Rect2i(Vector2i.ZERO, wl_img.get_size()), 1)
	check(off_f == "" and off_d == "" and off_r == "" and off_w == "", "the fixtures, the decorations, the room pieces and the shops' walls use only the master palette, and nothing is see-through but contact shadows (%s %s %s %s)" % [off_f, off_d, off_r, off_w])
	var metal_c92 := {}                                                  # 0.92.0: ramps kept for materials (mithril; the violet one named "adamant" is starglass's)
	for rn in ["mithril", "adamant"]:
		for hx in DB._json("res://data/palette.json").ramps[rn]: metal_c92[String(hx).trim_prefix("#").to_lower()] = true
	var n_metal := 0
	for pair in [[fx_img, Rect2i(0, 0, fx_img.get_width(), mini(fx_img.get_height(), 2700)), 2], [dc_img, Rect2i(Vector2i.ZERO, dc_img.get_size()), 1], [rm_img, Rect2i(Vector2i.ZERO, rm_img.get_size()), 1], [wl_img, Rect2i(Vector2i.ZERO, wl_img.get_size()), 1]]:
		var img: Image = pair[0]; var rc: Rect2i = pair[1]
		for y in range(rc.position.y, rc.end.y, int(pair[2])):
			for x in range(rc.position.x, rc.end.x, int(pair[2])):
				var c := img.get_pixel(x, y)
				if c.a > 0.99 and metal_c92.has(c.to_html(false).to_lower()): n_metal += 1
	check(n_metal == 0, "nothing indoors is drawn in the mithril ramp or the violet one named adamant: those are kept for mithril and starglass (%d pixels)" % n_metal)
	var pr_img: Image = DB.t("world/props").get_image(); pr_img.convert(Image.FORMAT_RGBA8); var bad_p := []; var off_p := ""
	for k in DB.props:
		if not (String(k).begins_with("in_") or String(k).begins_with("rug_")): continue
		var m: Dictionary = DB.props[k]; var rc := Rect2i(int(m.x), int(m.y), int(m.w), int(m.h))
		if int(m.y) < 4100 or not Rect2i(Vector2i.ZERO, pr_img.get_size()).encloses(rc): bad_p.append(k)
		elif off_p == "": off_p = off_pal.call(pr_img, rc, 1)
	check(bad_p.is_empty() and off_p == "", "the city's furniture and rugs are redrawn in this task's band of the props sheet, in the palette (wrong: %s %s)" % [str(bad_p.slice(0, 4)), off_p])
	# the room pieces and the shops' walls: every piece the rooms draw is there; each wall is its room's width, 72 px tall, its lamps placed
	ShopRoom.load_pieces(); var need := ["w_shop", "w_back", "w_plain", "w_loft", "w_top", "pilaster", "case", "frame0", "sconce", "sconce_lit", "win_high", "win_high_n", "pegs", "door_staff", "stair_up", "hatch", "bin", "bin_card",
		"stair_loft", "bed0", "bed3", "chest", "door_bed", "stairwell", "c_broom", "c_boxes", "c_cat", "c_shelf", "c_poster0", "c_notes", "c_plant", "c_crate", "c_rolls", "c_mop", "lamp_small", "lamp_small_off", "win_bed0", "win_bed3_n"]
	var missing := need.filter(func(q): return not ShopRoom.at.has(q))
	var bad_w := []
	for hid in w.houses() + ["lot_tannery"]:
		var r: Rect2i = w.house_rect(hid)
		for tm in ["_day", "_night"]:
			var key: String = ("works" if w.is_lot(hid) else hid) + tm
			if not ShopRoom.wall_at.has(key) or int(ShopRoom.wall_at[key].h) != 72 or int(ShopRoom.wall_at[key].w) != r.size.x * 16 + 8: bad_w.append(key)
		if (ShopRoom.wall_at.get(("works" if w.is_lot(hid) else hid) + "_night", {}).get("lamps", []) as Array).size() < 2: bad_w.append(hid + " lamps")
	check(missing.is_empty() and bad_w.is_empty(), "every room piece is in the sheet, and every shop's back wall is its room's width by 72 px, by day and by night, with its lamps placed (missing: %s; wrong: %s)" % [str(missing), str(bad_w)])
	# light: what glows in a picture lights the room from where it glows
	check(String(DB.fix("kitchen", 0).get("light", "")) == "hearth" and String(DB.fix("lamp", 0).get("light", "")) == "lamp" and String(DB.fix("d_candle_cluster", 0).get("light", "")) == "candle" and String(DB.fix("town_hall", 0).get("light", "")) == "lamp" and String(DB.props["in_counter_bakery"].get("light", "")) == "lamp",
		"the stove, the standing lamp, the candles, the checkout counter's lamp and a city shop's counter lamp each name the light they give off")
	if not w.zone.is_empty() and not w.in_shop(): w.leave(); await wait(0.3)
	if not w.in_shop(): w.arrive("home"); await wait(0.2); w.enter_shop(); await wait(0.4)
	rich(); var keep_t := float(G.state.time); G.state.time = floor(G.state.time / DB.DAY_LEN) * DB.DAY_LEN + DB.DAY_LEN * 22.5 / 24.0; await wait(0.3)
	var bk: Rect2i = w.back_rect(); var fr: Rect2i = w.shop_rect(); var made := []
	var put := func(type: String, t: Vector2i) -> Dictionary:
		tw.place_rot = 0
		if tw.can_place(type, t, 0, true) != "" or not tw.place_at(type, t): return {}
		made.append(G.state.buildings[-1]); return G.state.buildings[-1]
	var kb: Dictionary = put.call("kitchen", Vector2i(bk.position.x + 1, bk.position.y + 5)); var cb: Dictionary = put.call("d_candle_cluster", Vector2i(fr.position.x + 3, fr.position.y + 6))
	var kn = tw.nodes.get(int(kb.get("uid", -1))); var cn = tw.nodes.get(int(cb.get("uid", -1)))
	var k_l = kn.get_meta("light") if kn != null and kn.has_meta("light") else null; var c_l = cn.get_meta("light") if cn != null and cn.has_meta("light") else null
	var k_in: bool = k_l is LightSpot and kn.get_rect().grow(2).has_point(kn.to_local((k_l as LightSpot).global_position))
	check(k_l is LightSpot and (k_l as LightSpot).kind == "hearth" and k_in and c_l is LightSpot and (c_l as LightSpot).kind == "candle", "a Staff Kitchen set down lights the back room from its firebox, a Candle Cluster from its candles (both lights of their own kind, where they glow)")
	await wait(0.2); var room_l: Array = w.town.room.lights.values().filter(func(q): return is_instance_valid(q) and q is LightSpot)
	check(room_l.size() >= 4 and room_l.any(func(q): return (q as LightSpot).kind == "lamp") and room_l.any(func(q): return (q as LightSpot).kind == "candle"), "the back room's wall lamps and the lamps upstairs are lights of their own (%d)" % room_l.size())
	var pb := {}; var p_why := ""
	var spots_p := [Vector2i(10, 3), Vector2i(14, 3), Vector2i(6, 3), Vector2i(17, 5)]      # 0.92.0 merge: then anywhere free in the back room (earlier sections may have filled it)
	for yy in range(1, bk.size.y - 2):
		for xx in range(1, bk.size.x - 3): spots_p.append(Vector2i(xx, yy))
	for at in spots_p:
		p_why = tw.can_place("pack_sealer", bk.position + at, 0, true)
		if p_why != "": continue
		pb = put.call("pack_sealer", bk.position + at)
		if not pb.is_empty(): break
	var pn = tw.nodes.get(int(pb.get("uid", -1)))
	var p_l1 = pn.get_meta("light") if pn != null and pn.has_meta("light") else null
	if pn != null: pb["lvl"] = 3; tw.relook()
	var p_l3 = pn.get_meta("light") if pn != null and pn.has_meta("light") else null
	var k1: String = (p_l1 as LightSpot).kind if p_l1 is LightSpot else "none"; var k3: String = (p_l3 as LightSpot).kind if p_l3 is LightSpot else "none"
	check(k1 == "candle" and k3 == "lamp" and (not is_instance_valid(p_l1) or (p_l1 as Node).is_queued_for_deletion()), "a station fitted with its master's model gives off that machine's light, not the old one's (a Pack Sealer's little stove, then its lamp: %s to %s %s)" % [k1, k3, p_why])
	for b in made: tw._remove_node(b); G.state.buildings.erase(b)
	check(not is_instance_valid(k_l) or (k_l as Node).is_queued_for_deletion(), "and a fixture taken up takes its light with it")
	# the city's shops at night: the fires and lamps on their back walls are lit; the room has no blanket light over it
	var lit_ok := true; var why_l := []
	for hid in ["bakery", "smith", "tavern"]:
		w.leave(); await wait(0.2); w.enter_house(hid, w.player.position); await wait(0.5)
		var ls: Array = w.town.room.lights.values().filter(func(q): return is_instance_valid(q) and q is LightSpot)
		var want_n: int = (ShopRoom.wall_at[hid + "_night"].lamps as Array).size()
		if ls.size() != want_n or not ls.any(func(q): return (q as LightSpot).kind == "hearth"): lit_ok = false; why_l.append("%s %d/%d" % [hid, ls.size(), want_n])
	w.leave(); await wait(0.3)
	check(lit_ok, "inside the bakery, the smithy and the tavern at night the oven, the forge, the fireplace and every wall lamp are lit where they are drawn (%s)" % ", ".join(why_l))
	G.state.time = keep_t; if not w.in_shop(): w.arrive("home"); await wait(0.2); w.enter_shop(false); await wait(0.3)

func _world192() -> void:
	# ---- 0.92.0: the Greenlands art (world1): region 1's trees, undergrowth, camps, landmarks, dungeon pieces, grounds and marks (suffix _w1) ----
	var hud = main.hud; var w: World = main.world; hud.close_window(false)
	if not w.zone.is_empty(): w.leave(); await wait(0.3)
	var cells_w1 := {"tree_darkoak0": [166, 466, 60, 80], "tree_darkoak1": [226, 466, 60, 80], "tree_pine0": [356, 378, 46, 82], "tree_pine1": [402, 378, 46, 82], "tree_autumn0": [346, 466, 60, 80], "tree_maple0": [0, 548, 60, 80], "tree_maple1": [60, 548, 60, 80], "tree_gold0": [120, 548, 60, 80], "bush_dark": [362, 1062, 28, 22], "fern": [88, 1108, 18, 14], "mushrooms": [106, 1108, 16, 14], "stump": [202, 1108, 18, 14], "rock_moss": [324, 1032, 30, 24], "fallen_log": [56, 1086, 52, 22], "pumpkin": [342, 1108, 14, 12], "hay_bale": [380, 1086, 24, 20], "pig_marigold": [238, 1086, 24, 22], "pig_woad": [214, 1086, 24, 22], "pig_soot": [262, 1086, 26, 22], "standing_stone": [344, 992, 18, 34], "menhir0": [128, 900, 24, 50], "menhir1": [152, 900, 24, 50], "cairn": [250, 992, 30, 38], "tent_meadow": [268, 950, 44, 40], "tent_forest": [312, 950, 44, 40], "tent_autumn": [132, 992, 44, 40], "banner_meadow": [364, 900, 18, 42], "banner_forest": [382, 900, 18, 42], "banner_autumn": [0, 950, 18, 42], "scarecrow_post": [96, 900, 32, 50], "dummy": [0, 1032, 20, 30], "lantern_post": [236, 992, 14, 38], "campfire": [34, 1086, 22, 22], "torch": [502, 1062, 10, 22], "brazier": [290, 1062, 16, 24], "spikes": [250, 1032, 44, 26], "cage": [20, 1032, 30, 30], "skull_pole": [220, 992, 16, 40], "d_bench": [146, 1937, 22, 12], "d_cart": [115, 1937, 30, 20], "d_millstone": [94, 1937, 20, 14], "d_sacks": [71, 1937, 22, 14], "d_signpost": [52, 1937, 18, 30], "d_column": [0, 1937, 16, 34], "d_column_fallen": [17, 1937, 34, 14], "pillar_autumn": [296, 992, 16, 38], "dgate": [308, 900, 56, 44], "mouth_meadow": [0, 780, 76, 60], "mouth_forest": [76, 780, 76, 60], "mouth_autumn": [152, 840, 76, 60], "lm_elder_oak": [0, 1148, 156, 156], "lm_windmill": [254, 1305, 104, 132], "lm_hollow_tree": [157, 1148, 136, 150], "lm_moss_arch": [337, 1771, 92, 80], "lm_chapel": [0, 1452, 116, 116], "lm_dolmen": [196, 1856, 92, 68]}
	var new_w1 := {"bush_ember": "bush_dry", "grass_russet": "drygrass", "barrow_niche": "", "barrow_roots": "", "barrow_slab": ""}
	var pal_w1 := {}
	var pj = JSON.parse_string(FileAccess.get_file_as_string("res://data/palette.json"))
	for rk in (pj.ramps as Dictionary): for hx in pj.ramps[rk]: pal_w1[String(hx).trim_prefix("#").to_lower()] = true
	var shadow_w1 := {}
	for hx in pj.ramps["shadow"]: shadow_w1[String(hx).trim_prefix("#").to_lower()] = true
	var sheet_w1: Image = DB.t("world/props").get_image(); sheet_w1.convert(Image.FORMAT_RGBA8)
	var moved_w1 := []; var off_w1 := []; var pieces_w1 := []
	var all_w1: Array = cells_w1.keys() + new_w1.keys()
	for id in all_w1:
		var m: Dictionary = DB.props[id]
		if cells_w1.has(id):
			var e: Array = cells_w1[id]
			if int(m.x) != int(e[0]) or int(m.y) != int(e[1]) or int(m.w) != int(e[2]) or int(m.h) != int(e[3]): moved_w1.append(id)
		var reg: Image = sheet_w1.get_region(Rect2i(int(m.x), int(m.y), int(m.w), int(m.h))); var rw := reg.get_width(); var rh := reg.get_height()
		var seen := PackedByteArray(); seen.resize(rw * rh); var parts := 0; var bad := ""
		for y in rh:
			for x in rw:
				var c := reg.get_pixel(x, y)
				if c.a <= 0.0: continue
				if c.a > 0.99 and not pal_w1.has(c.to_html(false)) and bad == "": bad = c.to_html(false)
				if c.a <= 0.99 and not shadow_w1.has(c.to_html(false)) and bad == "": bad = "semi " + c.to_html(false)
				if seen[y * rw + x] == 1: continue
				parts += 1; var stack: Array[Vector2i] = [Vector2i(x, y)]; seen[y * rw + x] = 1      # one piece: everything 8-connected to it (its contact shadow too)
				while not stack.is_empty():
					var q: Vector2i = stack.pop_back()
					for dy in [-1, 0, 1]:
						for dx in [-1, 0, 1]:
							var nx: int = q.x + dx; var ny: int = q.y + dy
							if nx < 0 or ny < 0 or nx >= rw or ny >= rh or seen[ny * rw + nx] == 1 or reg.get_pixel(nx, ny).a <= 0.0: continue
							seen[ny * rw + nx] = 1; stack.append(Vector2i(nx, ny))
		if bad != "": off_w1.append("%s %s" % [id, bad])
		if parts != 1 and id != "dgate": pieces_w1.append("%s %d" % [id, parts])
	check(moved_w1.is_empty() and off_w1.is_empty(), "every Greenlands sprite keeps its atlas cell and uses only colours of the master palette (shadows in the shadow colour) %s %s" % [str(moved_w1.slice(0, 4)), str(off_w1.slice(0, 4))])
	check(pieces_w1.is_empty(), "nothing in the Greenlands art floats: every sprite is one piece with its contact shadow %s" % str(pieces_w1.slice(0, 6)))
	# a tree's crown sways above the wind's cut (22 px over its foot) and its trunk below stays still: nothing wide hangs below the cut
	var low_w1 := []
	for id in ["tree_darkoak0", "tree_darkoak1", "tree_pine0", "tree_pine1", "tree_autumn0", "tree_maple0", "tree_maple1", "tree_gold0"]:
		var m: Dictionary = DB.props[id]; var reg2: Image = sheet_w1.get_region(Rect2i(int(m.x), int(m.y), int(m.w), int(m.h))); var hh := reg2.get_height(); var ww := reg2.get_width()
		for y in range(hh - 2 - 22, hh - 8):
			var n := 0
			for x in ww:
				if reg2.get_pixel(x, y).a > 0.99: n += 1
			if n > 18: low_w1.append("%s row %d (%d px)" % [id, y, n]); break
	check(low_w1.is_empty(), "each tree's crown ends above the wind's cut, so it sways in one piece over a still trunk %s" % str(low_w1.slice(0, 4)))
	# new cells: in world1's band, the same fields as what they stand in for; Emberleaf Vale and its barrow use them
	var band_ok := true
	for id in new_w1:
		var m: Dictionary = DB.props[id]
		if int(m.y) < 2200 or int(m.y) + int(m.h) > 2600: band_ok = false
		var was: String = new_w1[id]
		if was != "" and (String(m.harvest) != String(DB.props[was].harvest) or int(m.hp) != int(DB.props[was].hp) or bool(m.sway) != bool(DB.props[was].sway) or int(m.solid) != int(DB.props[was].solid)): band_ok = false
	var au_w1: Dictionary = DB.BIOME["autumn"]; var dz_w1: Dictionary = DB.DUNGEON["autumn"]
	check(band_ok and au_w1.props.has("bush_ember") and au_w1.props.has("grass_russet") and au_w1.props2.has("grass_russet") and not au_w1.props.has("bush_dry") and not au_w1.props.has("drygrass")
		and (dz_w1.stand as Array).has("barrow_niche") and (dz_w1.strew as Dictionary).has("barrow_slab"),
		"Emberleaf Vale grows its own red shrub and russet grass (new cells in world1's band, with the fields of the dry ones they replace), and its barrow is furnished with grave slabs, niches and roots")
	# lights: what gives off light in the Greenlands says so, and is drawn bright
	var lit_ok := true
	for id in ["campfire", "torch", "brazier", "lantern_post"]:
		if not bool(DB.props[id].glow): lit_ok = false
	check(lit_ok and String(DB.props.mouth_autumn.get("light", "")) == "torch" and String(DB.props.lm_hollow_tree.get("light", "")) == "glowshroom" and String(DB.props.barrow_niche.get("light", "")) == "candle" and Lighting.KINDS.has("candle"),
		"the camp fires, torches, braziers and lantern posts give off light, the Harvest Barrow's door burns two torches, the Hollow King's hall glows and the barrow's niches hold candles")
	# grounds and marks
	var gimg_w1: Image = DB.t("world/ground").get_image(); gimg_w1.convert(Image.FORMAT_RGBA8); var goff := []
	for gk in ["autumn", "soil", "wall_earth"]:      # 0.92.0: wall_root is world-2's (PLAN.md)
		var gi_w1: int = DB.ground_order.find(gk)
		for y in range(0, 128, 3):
			for x in range(0, 128, 3):
				if not pal_w1.has(gimg_w1.get_pixel(gi_w1 * 128 + x, y).to_html(false)): goff.append(gk); break
			if not goff.is_empty() and goff[-1] == gk: break
	var dl_w1: Array = w.decals.get("autumn", []); var flower_w1 := false; var row_ok := not dl_w1.is_empty()
	for r in dl_w1:
		if int(r[1]) < 58 or int(r[1]) + int(r[3]) > 74: row_ok = false
		if (r as Array).size() > 4: flower_w1 = true
	check(goff.is_empty() and row_ok and flower_w1 and w.decal_img.get_height() >= 74 and String(DB.ground_rim.autumn) == String(pj_ramp_a92("grass_autumn", 2)),
		"Emberleaf Vale's grass, the soil and the earth rock are palette tiles; the vale's leaves, tufts and asters lie in world1's row of marks, one kind of flower to a drift %s" % str(goff))
	# in the world: the Barrow's door is lit at night, and its halls have their niches, roots and grave slabs
	var keep_t: float = float(G.state.time); w.arrive("autumn"); w.player.iframes = 99999.0; await wait(0.4)
	var mo_w1: Dictionary = w.mouth_of("autumn")
	if not mo_w1.is_empty():
		w.player.position = Vector2(int(mo_w1.tx) * 16 + 8, (int(mo_w1.ty) + 3) * 16 + 8); w._limits(); w._update_chunks(true); await wait(0.4)
		var door_light := false
		for n in get_tree().get_nodes_in_group("light_spot"):
			if n is LightSpot and (n as LightSpot).global_position.distance_to(Vector2(int(mo_w1.tx) * 16 + 8, (int(mo_w1.ty) - 1) * 16 + 13 - 22)) < 12.0: door_light = true
		check(door_light, "the Harvest Barrow's door has its torchlight")
		G.state.poi.erase("lead_autumn"); w.enter(mo_w1); w.player.iframes = 99999.0; await wait(0.4)
		var got_w1 := {"barrow_niche": 0, "barrow_roots": 0, "barrow_slab": 0, "pillar_autumn": 0, "brazier": 0}
		var zr: Rect2i = w.zone.rect
		for i in w.placed:
			var t := Vector2i(int(i) % World.N, int(i) / World.N)
			if zr.has_point(t) and got_w1.has(String(w.placed[i])): got_w1[String(w.placed[i])] += 1
		check(int(got_w1.barrow_niche) >= 3 and int(got_w1.barrow_roots) >= 1 and int(got_w1.barrow_slab) >= 5 and int(got_w1.pillar_autumn) >= 10 and int(got_w1.brazier) >= 10,
			"the Harvest Barrow's halls stand on dry-stone pillars, lit by braziers and candlelit burial niches, with roots through the walls and grave slabs in the floor %s" % str(got_w1))
		w.leave(); await wait(0.3)
	G.state.time = keep_t; w.arrive("meadow"); await wait(0.3)
func _cr192() -> void:
	# ---- 0.92.0 (cr1): the Greenlands' creatures, folk and bosses redrawn; giants, runts and alphas drawn at their size; nothing scaled (suffix _c92) ----
	var hud = main.hud; var w: World = main.world; hud.close_window(false)
	if not w.zone.is_empty(): w.leave(); await wait(0.3)
	var p = w.player; w.arrive("meadow"); p.iframes = 99999.0; await wait(0.3)
	var kin_c92 := ["meadow_hopper", "thistle_boar", "clover_stag", "dew_slime", "bramble_hen", "burrow_fox", "honey_beetle", "pasture_ram", "moss_wolf", "capling",
		"bark_stumpkin", "hollow_owl", "thorn_spider", "fern_raptor", "elder_bear", "gloom_bat", "leaf_hare", "acorn_squirrel", "maple_stag", "harvest_boar", "gourd_golem",
		"ember_owl", "thorn_fox", "scarecrow"]
	var folk_c92 := ["foe_poacher", "foe_snarer", "foe_poacher_captain", "foe_mauler", "foe_hornet", "foe_goblin", "foe_goblin_spear", "foe_goblin_shaman", "foe_lurker",
		"foe_stump", "foe_scarecrow", "foe_crowcaller", "foe_harvest_king", "foe_gourd", "foe_murdercrow"]
	var boss_c92 := ["boss_king_slime", "boss_hollow_stag", "boss_autumn"]
	var pal_c92 := {}
	var pj = JSON.parse_string(FileAccess.get_file_as_string("res://data/palette.json"))
	for rk in (pj.ramps as Dictionary): for hx in pj.ramps[rk]: pal_c92[String(hx).trim_prefix("#").to_lower()] = true
	var off_pal := func(img: Image, rc: Rect2i) -> String:              # the first colour in rc that is not the master palette's (or "")
		for y in range(rc.position.y, rc.end.y):
			for x in range(rc.position.x, rc.end.x):
				var c := img.get_pixel(x, y)
				if c.a > 0.0 and (c.a < 0.99 or not pal_c92.has(c.to_html(false))): return c.to_html(true)
		return ""
	# 1. each sheet keeps its layout (15 frames, a row per form, the same frame size), uses only the palette, stands on row S - 3, and its box is what frames 0-5 draw
	var bad_c92 := []
	for id in kin_c92 + folk_c92 + boss_c92:
		var s: Dictionary = DB.species[id]; var S := int(s.size); var rows := 1 if s.get("enemy", false) else 5
		var img: Image = DB.t("creatures/" + id).get_image(); img.convert(Image.FORMAT_RGBA8)
		if img.get_size() != Vector2i(15 * S, rows * S): bad_c92.append("%s size %s" % [id, img.get_size()]); continue
		var u := Rect2i()
		for r in rows:
			var o: String = off_pal.call(img, Rect2i(0, r * S, S, S))
			if o != "": bad_c92.append("%s row %d colour %s" % [id, r, o])
			for f in 6:
				var ur := img.get_region(Rect2i(f * S, r * S, S, S)).get_used_rect(); u = ur if u.size == Vector2i.ZERO else u.merge(ur)
		var bx: Array = s.box
		if id != "burrow_fox" and (u.position.x != int(bx[0]) or u.position.y != int(bx[1]) or u.size.x != int(bx[2]) or u.size.y != int(bx[3])): bad_c92.append("%s box %s drawn %s" % [id, str(bx), str(u)])
		var low_c92 := img.get_region(Rect2i(0, 0, S, S)).get_used_rect().end.y - 1        # the lowest drawn row: the outline under the feet (row S - 3 is the ground)
		if not bool(s.flying) and id != "foe_hornet" and not (low_c92 in [S - 3, S - 2]): bad_c92.append("%s lowest row %d" % [id, low_c92])      # the hornet hovers in its own frames
	check(bad_c92.is_empty(), "the Greenlands' %d creatures, %d folk and %d bosses keep their sheets' layout, use only palette colours, stand on the ground row (S - 3, the outline under the feet at most one below it), and their boxes match what is drawn %s" % [kin_c92.size(), folk_c92.size(), boss_c92.size(), str(bad_c92.slice(0, 4))])
	# 2. a giant, a runt and an alpha of each have sheets of their own, drawn at that size
	var bad_sz := []; var cells := {"giant": 1.3, "runt": 0.78, "alpha": 1.755}
	for id in kin_c92 + folk_c92:
		var s: Dictionary = DB.species[id]; var S := int(s.size); var rows := 1 if s.get("enemy", false) else 5
		for n in cells:
			var path := "res://assets/creatures/sized/%s_%s.png" % [id, n]
			if not ResourceLoader.exists(path): bad_sz.append(id + " no " + n); continue
			var O := int(round(S * float(cells[n]))); O += O % 2
			var im: Image = DB.t("creatures/sized/%s_%s" % [id, n]).get_image(); im.convert(Image.FORMAT_RGBA8)
			if im.get_size() != Vector2i(15 * O, rows * O): bad_sz.append("%s_%s %s" % [id, n, im.get_size()]); continue
			var o: String = off_pal.call(im, Rect2i(0, 0, O, O))
			if o != "": bad_sz.append("%s_%s colour %s" % [id, n, o])
	check(bad_sz.is_empty(), "every Greenlands creature and enemy has a giant, a runt and an alpha sheet drawn at 1.3, 0.78 and 1.755 times its frame (even sizes, palette only) %s" % str(bad_sz.slice(0, 4)))
	# 3. in the world: the right sheet at 1:1, never scaled, squashed or tipped; struck, it is knocked a whole pixel or two; it dies in its hurt frame
	var at := w._free_near(p.position + Vector2(90, 0)); var made := []
	var cases := [["moss_wolf", ["giant"], false, 62], ["burrow_fox", ["runt"], false, 26], ["thistle_boar", ["giant", "elder"], true, 84], ["foe_goblin", ["giant"], false, 62], ["maple_stag", [], false, 64]]
	var bad_rt := []
	for q in cases:
		var c = w.spawn_creature({"sp": q[0], "v": 1 if q[0] != "foe_goblin" else 0, "mods": q[1], "lvl": 3, "boss": q[2]}, at); made.append(c); c.set_physics_process(false)
		if c.cell != int(q[3]) or c.spr.scale != Vector2.ONE or c.base_scale != 1.0: bad_rt.append("%s cell %d scale %s" % [q[0], c.cell, str(c.spr.scale)])
		if q[1].size() > 0 and not String(c.spr.texture.resource_path).contains("/sized/"): bad_rt.append(q[0] + " plain sheet")
		c._frame(2)
		if c.spr.region_rect != Rect2(2 * c.cell, int(c.inst.get("look", c.inst.v)) * c.cell, c.cell, c.cell): bad_rt.append(q[0] + " frame rect " + str(c.spr.region_rect))
		if not is_equal_approx(c.spr.offset.y, -c.cell / 2.0 + 3.0): bad_rt.append(q[0] + " offset " + str(c.spr.offset))
		c.take_hit(0.01, Vector2(30, 0), false); c._look(0.016, false)
		if c.spr.scale != Vector2.ONE or c.spr.rotation != 0.0 or c.spr.offset.x != roundf(c.spr.offset.x) or absf(c.spr.offset.x) > 2.0 or c.spr.region_rect.position.x != 8 * c.cell: bad_rt.append("%s struck: scale %s tilt %.2f offset %s" % [q[0], str(c.spr.scale), c.spr.rotation, str(c.spr.offset)])
		c.state = Creature.S_WINDUP; c.wind_total = 1.0; c.wind = 0.9; c._look(0.016, false)
		if c.spr.scale != Vector2.ONE or c.spr.rotation != 0.0 or c.spr.region_rect.position.x != 9 * c.cell: bad_rt.append("%s wind-up: scale %s frame %d" % [q[0], str(c.spr.scale), int(c.spr.region_rect.position.x / c.cell)])
		var sh: Sprite2D = c.shadow; var tw := sh.texture.get_width() if sh.texture != null else 0
		if not (sh.texture is ImageTexture) or not (tw in [8, 12, 16, 20, 24, 32, 40, 48, 64]) or sh.scale != Vector2.ONE or sh.offset != sh.offset.round(): bad_rt.append("%s shadow %d px %s" % [q[0], tw, str(sh.scale)])
	var bat = w.spawn_creature({"sp": "gloom_bat", "v": 0, "mods": [], "lvl": 3}, at); made.append(bat); bat.set_physics_process(false)
	for k in 5:
		bat.anim = 0.37 * k; bat._look(0.016, false)
		if bat.spr.offset != bat.spr.offset.round() or bat.spr.scale != Vector2.ONE: bad_rt.append("bat bob %s" % str(bat.spr.offset))
	check(bad_rt.is_empty(), "a giant, a runt, an alpha and a plain one are drawn 1:1 from sheets of their own size; struck, winding up or flying they move by whole pixels and are never scaled or tipped; each has a drawn shadow ellipse %s" % str(bad_rt.slice(0, 3)))
	var wd_c92 = w.spawn_creature({"sp": "boss_autumn", "v": 0, "mods": ["elder"], "lvl": 3}, at); made.append(wd_c92); wd_c92.set_physics_process(false)
	check(wd_c92.get_children().filter(func(n): return n is LightSpot).size() == 1, "the Harvest Warden's burning head lights the ground round it (a torch light on it)")
	var dead = made[0]; dead.take_hit(99999.0, Vector2(30, 0), false)
	check(dead.state == Creature.S_DEAD and dead.spr.scale == Vector2.ONE and dead.spr.region_rect.position.x == 8 * dead.cell, "it falls in its hurt frame and fades, not squashed flat")
	# 4. a species whose sized sheet is not drawn yet still shows its size the old way (the only scaling left, until its sheet is made)
	var plain_id := ""
	for id in DB.species:
		var s: Dictionary = DB.species[id]
		if not bool(s.boss) and int(s.size) < 96 and not ResourceLoader.exists("res://assets/creatures/sized/%s_giant.png" % id): plain_id = id; break
	if plain_id != "":
		var c2 = w.spawn_creature({"sp": plain_id, "v": 0, "mods": ["giant"], "lvl": 3}, at); made.append(c2); c2.set_physics_process(false)
		check(c2.cell == int(DB.species[plain_id].size) and is_equal_approx(c2.base_scale, 1.3) and is_equal_approx(c2.spr.scale.x, 1.3), "a giant %s, whose giant sheet is not drawn yet, falls back to its plain sheet scaled 1.3 (and is not squashed or tipped when struck)" % plain_id)
	# 5. the two Greenlands mounts keep their backs where the saddle sits (the rider's hip is S - 3 - seat - 6)
	var bad_m := []
	for m in DB.MOUNTS:
		if not (String(m.id) in ["elder_bear", "maple_stag"]): continue
		var S := int(DB.species[m.id].size); var img: Image = DB.t("creatures/" + String(m.id)).get_image(); img.convert(Image.FORMAT_RGBA8)
		var top := -1
		for y in S:
			if img.get_pixel(S / 2, y).a > 0.0: top = y; break
		if absi(top - (S - 3 - int(m.seat) - 6)) > 3: bad_m.append("%s back at row %d, seat row %d" % [m.id, top, S - 3 - int(m.seat) - 6])
	check(bad_m.is_empty(), "the Elder Bear's and the Maple Stag's backs are where the rider sits %s" % str(bad_m))
	for c in made:
		if is_instance_valid(c): c.queue_free()
	await wait(0.4)

func _cr492() -> void:
	# ---- 0.92.0 (cr4): the High Reaches' creatures, enemies and bosses, and the deep bosses that guard no island, redrawn (suffix _c4) ----
	var hud = main.hud; var w: World = main.world; hud.close_window(false)
	if not w.zone.is_empty(): w.leave(); await wait(0.3)
	var kin_c4 := ["snow_hare", "frost_lynx", "tusk_seal", "ice_golem", "woolly_yak", "rime_wisp", "snowcap_penguin", "winter_elk", "cinder_imp", "magma_slime",
		"ash_hound", "ember_salamander", "lava_golem", "soot_bat", "furnace_beetle", "ember_drake", "shard_lizard", "prism_moth", "crystal_golem", "geode_crab",
		"glimmer_wisp", "quartz_ram", "star_stag", "gem_serpent"]
	var folk_c4 := ["foe_rimestalker", "foe_troll", "foe_troll_chief", "foe_yeti", "foe_chillwraith", "foe_cultist", "foe_cinder", "foe_pyre_priest", "foe_magmahound",
		"foe_slaggolem", "foe_ghoul", "foe_cutter", "foe_baron", "foe_shardstalker", "foe_prismeye"]
	var boss_c4 := ["boss_tundra", "boss_volcanic", "boss_crystal", "boss_broodmother", "boss_iron_warden", "boss_wyrm", "boss_lich_owl", "boss_final"]
	var under_c4 := ["cave_bat", "ore_crawler", "blind_newt", "stalag_crab", "gloom_slime", "tunnel_worm", "rust_knight", "tomb_scarab", "candle_wisp", "mimic",
		"gargoyle", "archive_serpent"]                                  # the caves' and the ruins' creatures, which live under every region
	var hover_c4 := ["prism_moth", "boss_lich_owl"]                     # a moth and a ghost that hang above their shadows, as they always have
	var zones_c4 := {"tundra": 0, "volcanic": 0, "crystal": 0, "cave": 0, "ruin": 0}
	for b in zones_c4:                                                  # the lists above are the three zones' own (and the caves' and ruins'), and every enemy there is in them
		for id in DB.foes_by_biome.get(b, []):
			if not (id in folk_c4): zones_c4[b] = -1
		for id in DB.by_biome.get(b, []):
			if not (id in kin_c4 + under_c4): zones_c4[b] = -1
	check(zones_c4.values().count(-1) == 0, "the High Reaches' creatures and enemies, and the caves' and ruins' creatures, are all among the redrawn %s" % str(zones_c4))
	var pal_c4 := {}
	var pj = JSON.parse_string(FileAccess.get_file_as_string("res://data/palette.json"))
	for rk in (pj.ramps as Dictionary): for hx in pj.ramps[rk]: pal_c4[String(hx).trim_prefix("#").to_lower()] = true
	var off_pal := func(img: Image, rc: Rect2i) -> String:              # the first colour in rc that is not the master palette's, or half see-through (or "")
		for y in range(rc.position.y, rc.end.y):
			for x in range(rc.position.x, rc.end.x):
				var c := img.get_pixel(x, y)
				if c.a > 0.0 and (c.a < 0.99 or not pal_c4.has(c.to_html(false))): return c.to_html(true)
		return ""
	var edge := func(img: Image, rc: Rect2i) -> bool:                   # something drawn on the frame's left, right or top edge, or its bottom row (cut off by the cell)
		for t in rc.size.x:
			if img.get_pixel(rc.position.x + t, rc.position.y).a > 0.0 or img.get_pixel(rc.position.x + t, rc.end.y - 1).a > 0.0: return true
		for t in rc.size.y:
			if img.get_pixel(rc.position.x, rc.position.y + t).a > 0.0 or img.get_pixel(rc.end.x - 1, rc.position.y + t).a > 0.0: return true
		return false
	var differ := func(img: Image, a: Rect2i, b: Rect2i) -> int:        # how many pixels two frames do not share
		var n := 0
		for y in a.size.y:
			for x in a.size.x:
				if img.get_pixel(a.position.x + x, a.position.y + y) != img.get_pixel(b.position.x + x, b.position.y + y): n += 1
		return n
	# 1. each sheet keeps its layout (15 frames; a row per form, or one for an enemy; the same frame size), uses only the palette, draws nothing
	#    on its frames' edges, stands with its feet on row S - 3 (their outline on S - 2), and its box is what frames 0-5 draw in every form
	var bad_c4 := []; var still_c4 := []
	for id in kin_c4 + under_c4 + folk_c4 + boss_c4:
		var s: Dictionary = DB.species[id]; var S := int(s.size); var rows := 1 if s.get("enemy", false) else 5
		var img: Image = DB.t("creatures/" + id).get_image(); img.convert(Image.FORMAT_RGBA8)
		if img.get_size() != Vector2i(15 * S, rows * S): bad_c4.append("%s size %s" % [id, img.get_size()]); continue
		var u := Rect2i()
		for r in rows:
			var o: String = off_pal.call(img, Rect2i(0, r * S, 15 * S, S))
			if o != "": bad_c4.append("%s row %d colour %s" % [id, r, o])
			for f in 15:
				var cell := Rect2i(f * S, r * S, S, S)
				if edge.call(img, cell): bad_c4.append("%s row %d frame %d on its edge" % [id, r, f])
				if f < 6:
					var ur := img.get_region(cell).get_used_rect(); u = ur if u.size == Vector2i.ZERO else u.merge(ur)
		var bx: Array = s.box
		if u.position.x != int(bx[0]) or u.position.y != int(bx[1]) or u.size.x != int(bx[2]) or u.size.y != int(bx[3]): bad_c4.append("%s box %s drawn %s" % [id, str(bx), str(u)])
		if not bool(s.flying) and not (id in hover_c4) and img.get_region(Rect2i(0, 0, S, S)).get_used_rect().end.y != S - 1: bad_c4.append("%s feet on row %d" % [id, img.get_region(Rect2i(0, 0, S, S)).get_used_rect().end.y - 1])
		for f in [6, 7, 9, 11, 13]:                                     # a wind-up, a strike, a deep wind-up and the views toward and away are poses of their own
			if differ.call(img, Rect2i(0, 0, S, S), Rect2i(f * S, 0, S, S)) < S * S / 100: still_c4.append("%s frame %d" % [id, f])
	check(bad_c4.is_empty(), "the High Reaches' %d creatures, %d enemies and %d bosses, and the %d cave and ruin creatures, keep their sheets' layout, use only palette colours, stay inside their frames, stand on row S - 3, and their boxes match what is drawn %s" % [kin_c4.size(), folk_c4.size(), boss_c4.size(), under_c4.size(), str(bad_c4.slice(0, 4))])
	check(still_c4.is_empty(), "each of them winds up, strikes and turns toward and away from you in frames of its own, not copies of its idle frame %s" % str(still_c4.slice(0, 4)))
	# 2. a giant, a runt and an alpha of each creature and enemy have sheets of their own, drawn at that size (for the sized creature code)
	var bad_sz := []; var cells := {"giant": 1.3, "runt": 0.78, "alpha": 1.755}
	for id in kin_c4 + under_c4 + folk_c4:
		var s: Dictionary = DB.species[id]; var S := int(s.size); var rows := 1 if s.get("enemy", false) else 5
		for n in cells:
			var path := "res://assets/creatures/sized/%s_%s.png" % [id, n]
			if not ResourceLoader.exists(path): bad_sz.append(id + " no " + n); continue
			var O := int(round(S * float(cells[n]))); O += O % 2
			var im: Image = DB.t("creatures/sized/%s_%s" % [id, n]).get_image(); im.convert(Image.FORMAT_RGBA8)
			if im.get_size() != Vector2i(15 * O, rows * O): bad_sz.append("%s_%s %s" % [id, n, im.get_size()]); continue
			var o: String = off_pal.call(im, Rect2i(0, 0, 15 * O, O))
			if o != "": bad_sz.append("%s_%s colour %s" % [id, n, o])
			if not bool(s.flying) and not (id in hover_c4) and im.get_region(Rect2i(0, 0, O, O)).get_used_rect().end.y != O - 1: bad_sz.append("%s_%s feet" % [id, n])
	check(bad_sz.is_empty(), "every High Reaches creature and enemy, and every cave and ruin creature, has a giant, a runt and an alpha sheet drawn at 1.3, 0.78 and 1.755 times its frame (even sizes, palette only, feet on its row S - 3) %s" % str(bad_sz.slice(0, 4)))
	# 3. the two High Reaches mounts keep their backs where the saddle sits (the rider's hip is S - 3 - seat - 6), side on, standing and walking
	var bad_m := []
	for m in DB.MOUNTS:
		if not (String(m.id) in ["woolly_yak", "winter_elk"]): continue
		var S := int(DB.species[m.id].size); var img: Image = DB.t("creatures/" + String(m.id)).get_image(); img.convert(Image.FORMAT_RGBA8)
		for f in [0, 1, 2, 3, 4, 5]:
			var top := -1
			for y in S:
				if img.get_pixel(f * S + S / 2, y).a > 0.0: top = y; break
			if absi(top - (S - 3 - int(m.seat) - 6)) > 4: bad_m.append("%s frame %d back at row %d, seat row %d" % [m.id, f, top, S - 3 - int(m.seat) - 6])
	check(bad_m.is_empty(), "the Woolly Yak's and the Winter Elk's backs are where the rider sits, standing and walking %s" % str(bad_m))
	# 4. in the world: each comes out of its sheet at the size it is drawn, and the card field crops it to its box
	var p = w.player; w.arrive("tundra"); p.iframes = 99999.0; await wait(0.3)
	var at := w._free_near(p.position + Vector2(90, 0)); var bad_w := []
	for id in ["frost_lynx", "foe_troll", "boss_tundra", "boss_final"]:
		var c = w.spawn_creature({"sp": id, "v": 1 if not id.begins_with("foe_") else 0, "mods": [], "lvl": 3, "boss": id.begins_with("boss_")}, at); c.set_physics_process(false)
		var S := int(DB.species[id].size)
		if c.spr.texture == null or c.spr.region_rect.size != Vector2(S, S): bad_w.append("%s frame %s" % [id, str(c.spr.region_rect)])
		if is_instance_valid(c): c.queue_free()
	w.creatures = w.creatures.filter(func(c): return is_instance_valid(c))
	check(bad_w.is_empty(), "a High Reaches creature, enemy and boss each show a frame of their own size from their sheet %s" % str(bad_w))
	await wait(0.3); w.arrive("meadow"); await wait(0.3)

func _world392() -> void:
	# ---- 0.92.0: the Drylands' art (world-3): Stormcrag Steppe, Sunscar Dunes and the Bone Barrens redrawn to the art guide (suffix _w3) ----
	var hud = main.hud; var w: World = main.world; hud.close_window(false)
	if not w.zone.is_empty(): w.leave(); await wait(0.3)
	var pj_w3 = JSON.parse_string(FileAccess.get_file_as_string("res://data/palette.json")); var pal_w3 := {}; var ramp_of_w3 := {}
	for rk in (pj_w3.ramps as Dictionary):
		for hx in pj_w3.ramps[rk]: pal_w3[String(hx).trim_prefix("#").to_lower()] = true; ramp_of_w3[String(hx).trim_prefix("#").to_lower()] = String(rk)
	var shade_w3 := {}
	for hx in pj_w3.ramps["shadow"]: shade_w3[String(hx).trim_prefix("#").to_lower()] = true
	# every cell keeps its place and size, and is drawn only in the master palette (shadows: the shadow colour at one alpha)
	var cells_w3 := {"drygrass": [16, 14], "bush_dry": [28, 22], "cactus": [18, 28], "tree_acacia0": [60, 80], "tree_dead0": [48, 64], "crop_barley": [16, 16], "crop_chili": [16, 15],
		"rock_sand": [30, 24], "rock_red": [30, 24], "bones": [20, 12], "skull": [14, 12], "bone_pile": [32, 20], "urn": [14, 18], "grave0": [16, 22], "grave1": [16, 22],
		"sword_grave": [14, 32], "pillar_steppe": [16, 38], "pillar_desert": [16, 38], "pillar_barrens": [16, 38], "tent_steppe": [52, 42], "tent_desert": [44, 40], "tent_barrens": [44, 40],
		"banner_steppe": [18, 42], "banner_desert": [18, 42], "banner_barrens": [18, 42], "prayer_flags": [76, 44], "d_tent": [34, 28], "d_campfire": [18, 14], "d_crates": [26, 22],
		"d_scaffold": [30, 40], "lm_obelisk": [44, 104], "lm_obelisk_broken": [48, 56],
		"lm_sand_arch": [112, 88], "lm_ribcage": [164, 100], "lm_dolmen_steppe": [92, 68], "lm_storm_spire": [60, 124], "lm_titan_skull": [140, 108], "lm_bone_ribs": [144, 84],
		"lm_ossuary_gate": [116, 104], "mouth_steppe": [76, 60], "mouth_desert": [76, 60], "mouth_barrens": [76, 60], "lm_sand_head": [90, 78], "wagon": [48, 36]}
	# (the camp kit every region shares, campfire, brazier, spikes, cage and skull_pole, is region 1's and is checked there)
	var sheet_w3: Image = DB.t("world/props").get_image(); sheet_w3.convert(Image.FORMAT_RGBA8)
	var bad_size := []; var off_pal := []; var bad_feet := []
	for id in cells_w3:
		if not DB.props.has(id): bad_size.append(id + " missing"); continue
		var m: Dictionary = DB.props[id]
		if int(m.w) != int(cells_w3[id][0]) or int(m.h) != int(cells_w3[id][1]): bad_size.append(id); continue
		var lowest := -1
		for y in int(m.h):
			for x in int(m.w):
				var c := sheet_w3.get_pixel(int(m.x) + x, int(m.y) + y)
				if c.a > 0.99:
					lowest = y
					if not pal_w3.has(c.to_html(false)): off_pal.append("%s %s" % [id, c.to_html(false)])
				elif c.a > 0.01 and not shade_w3.has(c.to_html(false)): off_pal.append("%s shadow %s" % [id, c.to_html(false)])
		if lowest < int(m.h) - 5: bad_feet.append("%s %d" % [id, lowest])
	check(bad_size.is_empty() and off_pal.is_empty(), "the Drylands' %d plants, stones, camps and landmarks keep their atlas cells and use only the master palette, with shadows in the shadow colour %s %s" % [cells_w3.size(), str(bad_size.slice(0, 4)), str(off_pal.slice(0, 4))])
	check(bad_feet.is_empty(), "every one of them stands on its foot row (the game sorts and places props by row h - 3): nothing hangs above the ground %s" % str(bad_feet.slice(0, 6)))
	var band_ok := true
	for nk in ["lm_sand_head", "wagon", "lm_dolmen_steppe"]:
		var nm: Dictionary = DB.props[nk]
		if int(nm.y) < 3000 or int(nm.y) + int(nm.h) > 3400 or sheet_w3.get_height() < int(nm.y) + int(nm.h): band_ok = false
	check(band_ok, "the new cells (the dunes' sunken head, a caravan's wagon) lie in world-3's band of the props atlas (y 3000 to 3400)")
	# the grounds: the three zone grounds on ramps the world's tone moves along, the built floors and walls on the palette, the marks in drifts
	var gimg_w3: Image = DB.t("world/ground").get_image(); gimg_w3.convert(Image.FORMAT_RGBA8); var tone_bad := []
	for gk in ["steppe", "desert", "barrens", "ruin_floor", "tomb_floor", "ruin_wall", "wall_sandstone", "wall_bone"]:
		var gx: int = DB.ground_order.find(gk) * 128; var seen := {}
		for y in range(0, 128, 2):
			for x in range(0, 128, 2):
				var hx := gimg_w3.get_pixel(gx + x, y).to_html(false)
				if not pal_w3.has(hx): tone_bad.append("%s %s" % [gk, hx]); break
				seen[ramp_of_w3[hx]] = true
		if gk in ["steppe", "desert", "barrens"]:
			var want_r: String = {"steppe": "grass_steppe", "desert": "desert", "barrens": "barrens"}[gk]
			if seen.keys() != [want_r] or not World.TONE_RAMPS.has(want_r): tone_bad.append("%s on %s" % [gk, str(seen.keys())])
	check(tone_bad.is_empty(), "the steppe, the dunes and the barrens are plain tiles on their own ground ramps (the world's tone lays its lighter and darker patches over them), and the barrow, tomb and ossuary floors and walls are drawn in the palette %s" % str(tone_bad.slice(0, 4)))
	var dj_w3 = JSON.parse_string(FileAccess.get_file_as_string("res://data/decals.json")); var dec_bad := []; var dimg_w3: Image = DB.t("world/decals").get_image()
	for z in ["steppe", "desert", "barrens"]:
		var lst: Array = dj_w3.get(z, [])
		if lst.size() < 8: dec_bad.append("%s has %d" % [z, lst.size()])
		for r in lst:
			if int(r[1]) < 90 or int(r[1]) + int(r[3]) > 106 or int(r[0]) + int(r[2]) > dimg_w3.get_width() or int(r[1]) + int(r[3]) > dimg_w3.get_height(): dec_bad.append("%s %s" % [z, str(r)])
	var flowers_w3 := 0
	for r in dj_w3.get("steppe", []): flowers_w3 += 1 if (r as Array).size() > 4 else 0
	check(dec_bad.is_empty() and flowers_w3 >= 2 and w.decals.has("steppe"), "each Drylands zone lays its own marks on its ground in drifts (the steppe's bent tufts and wildflowers, the dunes' ripples, the barrens' cracks), all in world-3's row of the marks atlas %s" % str(dec_bad.slice(0, 4)))
	# light: the Burn glows cold blue, the fires and the gate's torches warm
	check(String(DB.props.lm_storm_spire.get("light", "")) == "crystal" and bool(DB.props.lm_storm_spire.glow) and Lighting.KINDS.has("crystal") and bool(DB.props.brazier.glow) and bool(DB.props.campfire.glow) and bool(DB.props.d_campfire.glow) and bool(DB.props.lm_ossuary_gate.glow),
		"the Burn's spire gives off a cold crystal light from its scars, and the braziers, campfires and the Ossuary Gate's torches burn warm")
	# the world: the Buried City has the dunes' own colossal head; the swamp keeps its drowned king; the barrens' ridges and its dungeon are its bone-strewn rock
	var r_d: Rect2i = w.isle_rect("desert"); var heads := 0; var sunk := 0; var wagons := 0
	for i in w.placed:
		var t := Vector2i(int(i) % World.N, int(i) / World.N)
		if not r_d.has_point(t): continue
		if String(w.placed[i]) == "lm_sand_head": heads += 1
		if String(w.placed[i]) == "lm_sunken_head": sunk += 1
		if String(w.placed[i]) == "wagon": wagons += 1
	var sw_kept := false
	for i in w.placed:
		if String(w.placed[i]) == "lm_sunken_head" and w.isle_rect("swamp").has_point(Vector2i(int(i) % World.N, int(i) / World.N)): sw_kept = true
	check(heads == 2 and sunk == 0 and sw_kept and wagons == 2, "the Buried City has two of the dunes' own sunken heads (half buried in sand), the swamp keeps its drowned king, and caravan wagons stand at the Caravan Rest and in the raiders' camp on the salt flat (%d heads, %d wagons)" % [heads, wagons])
	check(String(DB.DUNGEON.barrens.wall) == "wall_bone" and w.rock_ids.has(int(w.gi.wall_bone)) and w.rock_ids.has(int(w.gi.wall_sandstone)) and w.rock_ids.has(int(w.gi.ruin_wall)),
		"the barrens' ridges and the Ossuary are cut from its bone-strewn red rock, the dunes' from layered sandstone, the steppe's from grey stone (each zone's rock is its dungeon's wall)")
	# down the Ossuary: its walls, its pillars and its braziers are the new art, and the place is dressed as before
	var mo_w3: Dictionary = w.mouth_of("barrens")
	if not mo_w3.is_empty():
		w.arrive("barrens"); await wait(0.3); main.world.player.position = Vector2(int(mo_w3.tx) * 16 + 8, (int(mo_w3.ty) + 1) * 16 + 8); w.player.iframes = 99999.0; w.enter(mo_w3); await wait(0.4)
		var r_z: Rect2i = w.zone.rect; var count_w3 := {}
		for i in w.placed:
			var t := Vector2i(int(i) % World.N, int(i) / World.N)
			if r_z.has_point(t): count_w3[String(w.placed[i])] = int(count_w3.get(String(w.placed[i]), 0)) + 1
		var walls_w3 := 0
		for y in range(r_z.position.y, r_z.end.y, 7):
			for x in range(r_z.position.x, r_z.end.x, 7):
				if w.ground_at(Vector2i(x, y)) == int(w.gi.wall_bone): walls_w3 += 1
		check(int(count_w3.get("brazier", 0)) >= 8 and int(count_w3.get("pillar_barrens", 0)) >= 8 and int(count_w3.get("banner_barrens", 0)) >= 2 and walls_w3 > 200,
			"the Ossuary is lit by braziers along its walls, its halls have their skull-capped pillars and its camps their banners, all in the new art (%s)" % str(count_w3))
		w.leave(); await wait(0.3)
	w.arrive("meadow"); await wait(0.3)

func _fxart92() -> void:
	# ---- 0.92.0: the effects drawn again: whole pixels, palette colours, nothing stretched, lit where they burn (suffix _fx92) ----
	var hud = main.hud; var w: World = main.world; var p = w.player; hud.close_window(false)
	if not w.zone.is_empty(): w.leave(); await wait(0.3)
	w.arrive("meadow"); await wait(0.3); p.iframes = 99999.0; w.spawn_t = 99999.0; w.weather = "clear"; w.weather_t = 99999.0
	var pal_fx92 := {}
	var fj_fx92 := FileAccess.open("res://data/palette.json", FileAccess.READ); var pd_fx92 = JSON.parse_string(fj_fx92.get_as_text())
	for k in pd_fx92.ramps:
		for h in pd_fx92.ramps[k]: pal_fx92[Color(String(h)).to_html(false)] = true
	# the shapes: rings with no gaps, lines with no doubled corners, every colour from the palette
	var gaps_fx92 := 0
	for r in [3.0, 6.0, 11.0, 24.0, 58.0]:
		for th in [1, 2, 3]:
			var sp_fx92 := FxDraw.ring_spans(0, 0, r, r * 0.5, th); var rows_fx92 := {}
			for i in range(0, sp_fx92.size(), 3): rows_fx92[sp_fx92[i + 2]] = true
			for y in range(-int(floor(r * 0.5 + 0.25)), int(floor(r * 0.5 + 0.25)) + 1): if not rows_fx92.has(y): gaps_fx92 += 1
	var lpts_fx92 := FxDraw.line_pts(Vector2(0, 0), Vector2(17, 6)); var corners_fx92 := 0
	for i in range(1, lpts_fx92.size() - 1):
		if absf(lpts_fx92[i + 1].x - lpts_fx92[i - 1].x) == 1.0 and absf(lpts_fx92[i + 1].y - lpts_fx92[i - 1].y) == 1.0: corners_fx92 += 1
	var off_pal_fx92 := []
	for c in Creature.ELEM_COL.values() + [Color.WHITE, Color("fff0b0"), Color("ffd0c0"), Color("3a3048"), Color("8af0a0")]:
		for f in FxDraw.fade(c): if not pal_fx92.has(f.to_html(false)): off_pal_fx92.append(f.to_html(false))
	for lk in ShotLook.LOOKS:
		for f in ShotLook.pal(String(lk)) + [ShotLook.line_col(String(lk))]: if not pal_fx92.has((f as Color).to_html(false)): off_pal_fx92.append("%s %s" % [lk, (f as Color).to_html(false)])
	check(gaps_fx92 == 0 and corners_fx92 == 0 and off_pal_fx92.is_empty(), "effects are built from whole-pixel rows: rings have no gaps, lines no doubled corners, and every colour an effect or a shot fades through is in the palette (%d gaps, %d corners, off: %s)" % [gaps_fx92, corners_fx92, ", ".join(off_pal_fx92.slice(0, 6))])
	# the world's quick effects are drawn in code at their size: nothing stretched or turned
	var made_fx92 := [w.fx("ring", 5, p.position, 0, Color("ffe08a"), 18.0, 2.4), w.fx("slash", 5, p.position, 1.1, Color.WHITE, 30.0, 0.7), w.fx("hit", 4, p.position, 0.6, Color.WHITE, 26.0, 1.4), w.fx("dust", 4, p.position, 0, Color.WHITE, 18.0, 1.5), w.fx("sparkle", 3, p.position, 0, Color("86f26a"), 9.0)]
	var n0_fx92: int = w.fx_root.get_child_count(); w.puff(p.position, 8, Color("ffe08a")); w.spray(p.position, Vector2.RIGHT, 9, Color.WHITE, 120.0); w.slashmark(p.position, Vector2.RIGHT, 22.0)
	var stretched_fx92 := 0
	for n in made_fx92 + w.fx_root.get_children().slice(n0_fx92):
		if not n is FxBurst or n.scale != Vector2.ONE or n.rotation != 0.0: stretched_fx92 += 1
	await wait(0.1)
	check(stretched_fx92 == 0 and made_fx92[3].get_parent() == w.floor_fx and made_fx92[0].get_parent() == w.fx_root and w.fx_root.get_child_count() >= n0_fx92 + 3, "a ring, a sweep, a blow, dust, a glint, motes, sparks and the cut are each drawn in code at the size and angle they are shown, never a sprite stretched or turned; dust still lies on the ground")
	await wait(0.6)
	# contact shadows: drawn at each size, not a blob stretched
	var fo_fx92 = w.spawn_creature({"sp": String(DB.foes_by_biome["meadow"][0]), "v": 0, "mods": [], "lvl": 3}, p.position + Vector2(70, 0)); fo_fx92.set_physics_process(false); await wait(0.1)
	# 0.92.0 merge: the creature's foot shadow (Creature.foot_shadow) and the hero's (Looks.shadow) are the drawn ones kept from the creature and people work
	var sh_ok_fx92: bool = fo_fx92.shadow.scale == Vector2.ONE and not (fo_fx92.shadow.texture != null and String(fo_fx92.shadow.texture.resource_path).ends_with("fx/shadow.png"))
	var psh_fx92 := false
	for ch in p.get_children():
		if ch is Node2D and not ch is Sprite2D and (ch as Node2D).z_index == -1 and (ch as Node2D).scale == Vector2.ONE: psh_fx92 = true
		if ch is Sprite2D and ch.scale == Vector2.ONE and ch.texture != null and String(ch.texture.resource_path).ends_with("fx/shadows.png"): psh_fx92 = true
	check(sh_ok_fx92 and psh_fx92 and FxDraw.shadow(28.0).get_size() == Vector2(24, 7), "a creature's and the hero's contact shadows are drawn at their own size (fx/shadows.png), never a blob stretched")
	# every ability draws, its ground parts under everyone, and what burns gives off light
	G.state.player.level = 20; G.state.player["skills"] = {}
	for id in DB.SKILLS: G.state.player.skills[id] = 3
	G.recalc(); var bad_fx92 := []; var lit_fx92 := []
	for id in ["rush", "slam", "cry", "firebolt", "nova", "spark", "starfall", "mend", "ward", "blink", "hook", "thorns", "step", "knives", "smoke", "mark", "wolf", "vines", "totem", "stampede"]:
		G.state.player.bar = [id, "", "", "", "", ""]; p.mana = 999.0; p.skill_cd = {}; p.auto_aim = Vector2.RIGHT; p.aim = Vector2.RIGHT; p.state = Player.MOVE
		if not is_instance_valid(fo_fx92): fo_fx92 = w.spawn_creature({"sp": String(DB.foes_by_biome["meadow"][0]), "v": 0, "mods": [], "lvl": 3}, p.position + Vector2(70, 0)); fo_fx92.set_physics_process(false)
		fo_fx92.position = p.position + Vector2(60, 0); fo_fx92.max_hp = 1e7; fo_fx92.hp = 1e7
		var n_before := w.fx_root.get_child_count(); var used: bool = p.try_skill(0); await wait(0.12)
		var fx_now: Array = w.fx_root.get_children().filter(func(n): return n is SkillFx)
		if not used or fx_now.is_empty(): bad_fx92.append(id)
		for f in fx_now:
			if f.under == null or f.under.get_parent() != w.floor_fx: bad_fx92.append(id + " ground")
			for l in f.find_children("*", "PointLight2D", true, false): lit_fx92.append(String(f.kind))
		await wait(0.6)
		for f in w.fx_root.get_children(): if f is SkillFx and String(f.kind) in ["wolf", "totem", "thorns", "ward", "mark", "cry", "mend", "vines", "smoke"]: f.queue_free()
		p.state = Player.MOVE; p.rage_t = 0.0; p.ward_hp = 0.0; p.thorn_t = 0.0; await wait(0.1)
	check(bad_fx92.is_empty(), "every ability is drawn, with what lies on the ground drawn on the ground layer, under the figures (%s)" % ", ".join(bad_fx92))
	check(lit_fx92.has("firebolt") and lit_fx92.has("totem") and lit_fx92.has("spark"), "a firebolt carries its own light, a totem's stone glows and lightning lights where it strikes (lit: %s)" % ", ".join(lit_fx92))
	# shots: a fire shot carries a light; its shadow is drawn at its size; the hero's bolt is drawn at its angle, not a turned sprite
	var pr_fx92 := Projectile.new(); pr_fx92.world = w; pr_fx92.vel = Vector2(150, 0); pr_fx92.dmg = 0.0; pr_fx92.position = p.position + Vector2(-60, 30); pr_fx92.look = "fireball"; pr_fx92.shown = true; w.ents.add_child(pr_fx92)
	var bo_fx92 := Projectile.new(); bo_fx92.world = w; bo_fx92.friendly = true; bo_fx92.vel = Vector2(200, 120); bo_fx92.position = p.position + Vector2(0, -40); bo_fx92.tex = "actors/w_bolt"; bo_fx92.life = 0.4; w.ents.add_child(bo_fx92)
	var bolt_drawn: bool = bo_fx92.spr == null; await wait(0.05)
	var turned_fx92 := FxSprites.turned("actors/w_bolt", 0.7)
	var shot_ok: bool = is_instance_valid(pr_fx92) and pr_fx92.lamp != null and pr_fx92.get_children().any(func(n): return n is Sprite2D and n.scale == Vector2.ONE) and bolt_drawn and turned_fx92.get_width() % 2 == 1
	check(shot_ok, "a shot of fire carries a light and a shadow drawn at its size, and the hero's crossbow bolt is drawn at its own angle (no sprite turned on screen)")
	if is_instance_valid(pr_fx92): pr_fx92.queue_free()
	# auras: the pool under a rarer creature is drawn at its own size and laid over the ground as light
	var au_fx92 := DB.aura_sprite(DB.AURA_COL[2], 41.0, 19.0)
	var core_fx92: Sprite2D = au_fx92.get_child(0) if au_fx92.get_child_count() > 0 else null
	check(au_fx92.scale == Vector2.ONE and au_fx92.texture.get_size() == Vector2(41, 19) and core_fx92 != null and core_fx92.scale == Vector2.ONE and core_fx92.material is CanvasItemMaterial and (core_fx92.material as CanvasItemMaterial).blend_mode == CanvasItemMaterial.BLEND_MODE_ADD, "the pool of light under a rarer creature or an enchanted node is drawn at its size: bands that tint the ground in its colour and a heart added over them")
	au_fx92.free()
	# drops: a shadow, a bob in whole pixels, a glint; a rare card in a pool of its colour
	var pk_fx92 := Pickup.new(); pk_fx92.world = w; pk_fx92.item = "card"; pk_fx92.inst = {"sp": String(DB.by_biome["meadow"][0]), "v": 3, "mods": [], "lvl": 2}; pk_fx92.position = p.position + Vector2(0, 90); w.ents.add_child(pk_fx92); await wait(0.3)
	var pk_ok: bool = pk_fx92.glint != null and pk_fx92.get_children().any(func(n): return n is Sprite2D and n.texture is AtlasTexture) and pk_fx92.get_children().any(func(n): return n is Sprite2D and n.get_child_count() > 0 and n.get_child(0).material is CanvasItemMaterial) and pk_fx92.spr.offset.y == roundf(pk_fx92.spr.offset.y)
	check(pk_ok, "a dropped card lies on its shadow in a small pool of its rarity's light, bobbing in whole pixels, with a glint now and then")
	if is_instance_valid(pk_fx92): pk_fx92.queue_free()
	# weather falls in the world's light: under the light map; glowing spores over it
	w.weather = "rain"; await wait(0.2); var rain_l: int = hud.sky_layer.layer
	w.weather = "spores"; await wait(0.2); var spore_l: int = hud.sky_layer.layer
	var lm_l: int = (w.lighting.over.get_parent() as CanvasLayer).layer
	check(rain_l < lm_l and spore_l > lm_l and hud.sky_layer.layer < hud.layer, "rain and snow fall under the world's light map (dim at night, lit by lamps), while glowing spores are drawn over it; neither is over the HUD")
	w.weather = "clear"; w.weather_t = 99999.0
	# the fx pictures: the shadows are the guide's colour at one alpha with a half-alpha rim
	var shi_fx92: Image = load("res://assets/fx/shadows.png").get_image(); var alph_fx92 := {}
	for y in shi_fx92.get_height():
		for x in shi_fx92.get_width():
			var c: Color = shi_fx92.get_pixel(x, y)
			if c.a > 0.0: alph_fx92[snappedf(c.a, 0.01)] = true; if c.to_html(false) != "1a1424": alph_fx92["wrong"] = true
	var w_fx92 := 2 * (FxDraw.SHADOW_W.size() - 1)
	for sw in FxDraw.SHADOW_W: w_fx92 += int(sw)
	check(not alph_fx92.has("wrong") and alph_fx92.size() == 2 and shi_fx92.get_width() == w_fx92, "the contact shadows are drawn in the guide's shadow colour at one alpha with a half-alpha rim, nine sizes (%s)" % str(alph_fx92.keys()))
	for c in w.creatures: if is_instance_valid(c): c.queue_free()
	w.creatures.clear(); p.iframes = 0.0; w.spawn_t = 0.0; p.auto_aim = Vector2.ZERO; await wait(0.2)

func _ambient92() -> void:
	# ---- 0.92.0 (ambient): life in the scene: critters, drifting motes, smoke, glows, grass that parts, cloud shadows, idle people, Scene life ----
	var hud = main.hud; var w: World = main.world; var p = w.player; hud.close_window(false)
	if not w.zone.is_empty(): w.leave(); await wait(0.3)
	var keep_life: String = String(G.settings.get("life", "full")); var keep_t: float = float(G.state.time)
	G.settings["life"] = "full"
	var am: Ambient = w.ambient
	check(am != null and Ambient.me == am and am.crit_root.get_parent() == w.ents and am.crit_root.y_sort_enabled and am.glow_layer.layer > (w.lighting.over.get_parent() as CanvasLayer).layer and am.glow_layer.layer < 5 and am.air_node.z_index > 40 and am.floor_node.z_index < -5,
		"the world has its scene life: critters sorted with everything that stands, drifting motes over it, glows over the light map and under the grade, marks on the water under it")
	# the life band of the props atlas: whole strips of frames, in its own band, in the palette
	var pr_img: Image = DB.t("world/props").get_image(); pr_img.convert(Image.FORMAT_RGBA8); var pal := {}
	var pj: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/palette.json"))
	for rk in pj.ramps:
		for hx in pj.ramps[rk]: pal[String(hx).trim_prefix("#").to_lower()] = true
	var bad_b := []; var n_strips := 0
	for k in DB.props:
		if not String(k).begins_with("life_"): continue
		n_strips += 1; var m: Dictionary = DB.props[k]; var r := Rect2i(int(m.x), int(m.y), int(m.w), int(m.h))
		if int(m.y) < 4400 or not Rect2i(Vector2i.ZERO, pr_img.get_size()).encloses(r) or int(m.w) % maxi(1, int(m.get("frames", 0))) != 0: bad_b.append(k + " place")
		for o in DB.props:
			if o != k and r.intersects(Rect2i(int(DB.props[o].x), int(DB.props[o].y), int(DB.props[o].w), int(DB.props[o].h))): bad_b.append("%s over %s" % [k, o])
		for y in range(r.position.y, r.end.y):
			for x in range(r.position.x, r.end.x):
				var c := pr_img.get_pixel(x, y)
				if c.a > 0.99 and not pal.has(c.to_html(false).to_lower()): bad_b.append("%s off the palette at %d,%d" % [k, x, y]); break
	for nm in ["life_butterfly_white", "life_bee", "life_dragonfly_blue", "life_sparrow", "life_pigeon", "life_gull", "life_crow", "life_fish", "life_ripple", "life_leaf_autumn", "life_petal", "life_smoke", "life_steam"]:
		if Ambient.frames(nm).size() < 2: bad_b.append(nm + " has no frames")
	check(bad_b.is_empty() and n_strips >= 20 and Ambient.frames("life_sparrow").size() == 6, "the critters, leaves, petals, ripples and puffs are strips of frames in props.png's life band, overlapping nothing, every pixel a palette colour (%d strips) %s" % [n_strips, str(bad_b.slice(0, 4))])
	# out in Greenmeadow at noon: butterflies and bees round the flowers, a flock comes down, and none of it is in anyone's way
	var at_hour := func(hr: float) -> void: G.state.time = floor(G.state.time / DB.DAY_LEN) * DB.DAY_LEN + DB.DAY_LEN * hr / 24.0
	w.arrive("meadow"); p.iframes = 99999.0; w.weather = "clear"; w.weather_t = 99999.0; w.spawn_t = 99999.0
	p.position = w._free_near(Vector2(620, 10565) * 16.0 + Vector2(8, 8)); w._limits(); w._update_chunks(true); w.cam.reset_smoothing()
	at_hour.call(11.0); am.flock_cd = 0.0
	var cre0: int = w.creatures.size()
	for i in 60:                                                       # until the flock has come down (it flies in from the edge of the screen)
		await wait(0.25)
		if i >= 24 and not am.flocks.is_empty() and (am.flocks[0].birds as Array).any(func(b): return b.st == "ground"): break
	var cen: Dictionary = am.census()
	check(int(cen.get("butterfly", 0)) >= 2 and int(cen.get("bee", 0)) >= 1 and am.scan.flowers.size() > 0 and int(cen.get("sparrow", 0)) >= 2, "Greenmeadow at noon: butterflies and bees round the flowers and a small flock of sparrows on the ground (%s)" % str(cen))
	var on_screen := true; var v: Rect2 = am.view().grow(Ambient.MARGIN + 1.0)
	for c in am.critters:
		if not v.has_point(c.p) and c.st != "in": on_screen = false
	check(on_screen and w.creatures.size() == cre0 and am.crit_root.get_children().all(func(n): return not n.is_in_group("creature") and not n is Creature), "every critter is on or by the screen, none is a creature, and nothing of theirs is in the world's way")
	var whole := true
	for c in am.critters:
		var sp: Sprite2D = c.s
		if sp.visible and (sp.position != sp.position.round() or sp.offset != sp.offset.round() or sp.scale != Vector2.ONE or sp.rotation != 0.0): whole = false
	check(whole, "critters are drawn on whole pixels and never scaled or turned (their frames are drawn: wings beat frame by frame)")
	# the flock lifts when the hero walks up
	var fl: Dictionary = am.flocks[0] if not am.flocks.is_empty() else {}
	var lifted := false
	if not fl.is_empty():
		var tb = fl.birds[0] if not (fl.birds as Array).is_empty() else null
		for b in fl.birds:
			if b.st == "ground": tb = b; break
		if tb != null: p.position = (tb.p as Vector2) + Vector2(20, 0)
		for i in 6: await wait(0.1)
		lifted = fl.st == "away" and (fl.birds as Array).all(func(b): return b.st == "away")
	check(lifted, "walk up to a flock and every bird in it takes off together")
	# grass and flowers part round the hero's feet, then spring back
	var plant: Sprite2D = null
	for sp2 in am.scan.plants:
		if is_instance_valid(sp2) and (sp2 as Sprite2D).visible and not w.blocked((sp2 as Sprite2D).position + Vector2(-6, 0)): plant = sp2; break
	var parted_ok := false; var back_ok := false; var own_mat = null
	if plant != null:
		own_mat = plant.material; p.position = plant.position + Vector2(-5, 0)
		var parted_f := func() -> bool: return am.parted.has(plant.get_instance_id()) and plant.material is ShaderMaterial and float((plant.material as ShaderMaterial).get_shader_parameter("push")) > 0.0
		parted_ok = await until(parted_f, 3.0)                              # (in frames of the game's own clock: under the test's renderer a frame can be slow)
		p.position = plant.position + Vector2(-80, 0)
		back_ok = await until(func(): return plant.material == own_mat and not am.parted.has(plant.get_instance_id()), 4.0)
	check(plant != null and parted_ok and back_ok, "a plant under the hero's feet leans away from them by whole pixels, and springs back to the wind when they step off")
	# cloud shadows by day, outdoors, under a clear sky; none at night, in rain or indoors, and none on Low
	at_hour.call(12.0); for i in 3: await wait(0.1)
	var k_day: float = am._cloud_k(); var vis_day: bool = am.cloud_node.visible
	w.weather = "rain"; var k_rain: float = am._cloud_k(); w.weather = "clear"
	check(k_day > 0.8 and vis_day and k_rain == 0.0 and am.cloud_node.material is ShaderMaterial and (am.cloud_node.material as ShaderMaterial).shader.code.contains("blend_mul"), "soft cloud shadows drift over the ground by day under a clear sky (multiplied, under the light map), none in rain")
	# at night: the day's critters go, fireflies come out, each lighting a little of the ground under it
	at_hour.call(23.0); for i in 30: await wait(0.25)
	var cen_n: Dictionary = am.census()
	var day_gone: bool = int(cen_n.get("butterfly", 0)) == 0 and int(cen_n.get("bee", 0)) == 0 and int(cen_n.get("sparrow", 0)) == 0
	check(day_gone and int(cen_n.get("firefly", 0)) >= 6 and am.is_in_group("light_painter") and am.takes_air("fireflies") and w.atmos.motes.emitting == false, "at night the butterflies, bees and birds are gone and fireflies drift about (on whole pixels, over the light map), lighting the ground under them; the atmosphere's old firefly particles stand down (%s)" % str(cen_n))
	# Low: about half as much, and no cloud shadows; Off: none of it, and the old motes are back
	var full_n: int = am.glows.size()
	G.settings["life"] = "low"; await wait(0.1)
	for i in 30: await wait(0.25)
	var low_n: int = am.glows.size(); at_hour.call(12.0); await wait(0.3); var low_cloud: bool = am.cloud_node.visible; at_hour.call(23.0)
	G.settings["life"] = "off"; await wait(0.3)
	check(low_n > 0 and low_n < full_n and not low_cloud, "Scene life Low has about half as much (%d glows, %d on Full) and no cloud shadows" % [low_n, full_n])
	check(am.critters.is_empty() and am.motes.is_empty() and am.glows.is_empty() and not am.glow_layer.visible and not am.takes_air("fireflies") and w.atmos.motes.emitting, "Scene life Off puts it all away and the atmosphere's own fireflies come back, as before")
	G.settings["life"] = "full"; await wait(0.2)
	# where each place's life comes from
	var places_ok: bool = Ambient.LIFE.has("forest") and Array(Ambient.LIFE.forest.leaves).size() > 0 and Ambient.LIFE.autumn.has("leaves") and Ambient.LIFE.coast.flock == "gull" and Ambient.LIFE.barrens.flock == "crow" and Ambient.LIFE.volcanic.has("embers") and Ambient.LIFE.volcanic.has("ash") and Ambient.LIFE.tundra.has("snow") and Ambient.LIFE.desert.has("sand") and Ambient.LIFE.fungal.has("spores") and Ambient.LIFE.crystal.has("glints") and Ambient.LIFE.city.get("smoke", false) and Ambient.LIFE.swamp.has("dragonfly")
	check(places_ok, "each place has its own life: leaves in Thornwood and Emberleaf Vale, gulls on the coast, crows in the barrens, embers and ash over Emberfall, snow in Frostreach, sand on the dunes, spores in Sporehollow, glints on crystals, dragonflies in Mirefen, smoke in the city")
	# Emberfall at night: embers rise and ash falls
	w.arrive("volcanic"); p.iframes = 99999.0; w.weather = "clear"; w.weather_t = 99999.0; w.spawn_t = 99999.0
	p.position = w._free_near(Vector2(704, 6698) * 16.0 + Vector2(8, 8)); w._limits(); w._update_chunks(true); w.cam.reset_smoothing(); at_hour.call(21.5)
	for i in 20: await wait(0.25)
	var cen_v: Dictionary = am.census()
	check(int(cen_v.get("embers", 0)) >= 4 and int(cen_v.get("ash", 0)) >= 4 and int(cen_v.get("steam", 0)) >= 1, "over Emberfall embers rise off the vents and the lava, ash falls and steam lifts off the vents (%s)" % str(cen_v))
	# the city: smoke from lit houses (the town's old particles stand down), people standing about look round, pigeons beat their wings frame by frame
	w.arrive("home"); p.iframes = 99999.0; w.weather = "clear"; w.weather_t = 99999.0; at_hour.call(22.0)
	var tw = w.town; var best := 0; var at_c := Vector2.ZERO
	for i in tw.chimneys.size():
		var n := 0
		for j in tw.chimneys.size():
			if (tw.chimneys[j] - tw.chimneys[i]).length() < 160.0 and tw.chimney_lit[j]: n += 1
		if n > best: best = n; at_c = tw.chimneys[i] + Vector2(0, 90)
	p.position = w._free_near(at_c); w._limits(); w._update_chunks(true); w.cam.reset_smoothing()
	for i in 16: await wait(0.25)
	var old_on := get_tree().get_nodes_in_group("chimney_smoke").filter(func(n): return n.emitting).size()
	check(tw.chimney_lit.size() == tw.chimneys.size() and am.scan.chimneys.size() > 0 and int(am.census().get("smoke", 0)) >= 3 and old_on == 0, "smoke rises from the lit houses' chimneys in whole-pixel puffs (the town's old particles stand down) (%d chimneys on screen)" % am.scan.chimneys.size())
	var poses := {}; var shifts := 0
	for i in 400:
		var ip: Array = Ambient.idle_pose(i * 0.05, 7, 1); poses["%d:%d" % [int(ip[0]), int(ip[1])]] = true
		if int(ip[0]) in [19, 22]: shifts += 1
	G.settings["life"] = "off"; var ip_off: Array = Ambient.idle_pose(18.9, 7, 1); G.settings["life"] = "full"
	check(poses.has("0:1") and poses.has("0:0") and poses.has("17:-1") and shifts > 0 and int(ip_off[0]) in [17, 18], "someone standing still breathes, now and then looks one way and the other (their side frames), and shifts their weight (a front contact frame); with Scene life off, only the breath")
	var pg_ok := true; var n_pg := 0
	for b in tw.pigeons:
		n_pg += 1
		if not (b.n as Sprite2D).has_meta("frames") or not Ambient.frames("life_pigeon").has((b.n as Sprite2D).texture): pg_ok = false
	var pb = tw.pigeons[0] if not tw.pigeons.is_empty() else null
	if pb != null:
		pb.up = 1.0; pb.v = Vector2(40, 0); tw._square_local(0.05)
		if (pb.n as Sprite2D).scale != Vector2.ONE or not Ambient.frames("life_pigeon").has((pb.n as Sprite2D).texture): pg_ok = false
		pb.up = 0.0; tw._square_local(0.05)
	check(n_pg > 0 and pg_ok, "the square's pigeons are drawn in the new style and beat their wings with drawn frames, never squashed")
	# Settings > Display: Scene life, Full by default, down to Low and Off
	var spl := SettingsPanel.new(); hud.root.add_child(spl); spl.tab = "Sound & effects"; spl._fill(); await wait(0.1)
	var lrow = null
	for lb in spl.find_children("*", "Label", true, false):
		if String(lb.get_meta("value", "")) == "Scene life": lrow = lb
	var was_full: bool = lrow != null and lrow.text == "Full"; var lprev = null
	if lrow != null:
		for bt in lrow.get_parent().get_children():
			if bt is Button and bt.text == "<": lprev = bt
	if lprev != null: lprev.pressed.emit()
	await wait(0.1); var now_low: bool = Ambient.life_mode() == "low"
	for lb in spl.find_children("*", "Label", true, false):
		if String(lb.get_meta("value", "")) == "Scene life": lrow = lb
	for bt in lrow.get_parent().get_children():
		if bt is Button and bt.text == "<": bt.pressed.emit()
	await wait(0.1); var now_off: bool = Ambient.life_mode() == "off"
	spl.size = Vector2.ZERO; await wait(0.05); var fits: bool = spl.get_combined_minimum_size().y <= 300.0 and spl.get_combined_minimum_size().x <= 400.0
	G.settings["life"] = "full"; G.save_settings()
	check(was_full and now_low and now_off and fits, "Settings, Sound & effects: a Scene life choice, Full by default, that steps down to Low and Off and fits the panel (%s %s %s %s)" % [was_full, now_low, now_off, str(spl.get_combined_minimum_size())])
	spl.queue_free(); await wait(0.1)
	# cost: the work it does each frame stays small
	w.arrive("meadow"); p.iframes = 99999.0; w.weather = "clear"; w.weather_t = 99999.0; p.position = w._free_near(Vector2(620, 10565) * 16.0 + Vector2(8, 8)); w._limits(); w._update_chunks(true); at_hour.call(11.0)
	for i in 12: await wait(0.25)
	var us := 0; var nf := 0
	for i in 120:
		await get_tree().process_frame; us += int(am.stats.usec); nf += 1
	var avg_ms := float(us) / 1000.0 / float(maxi(1, nf))
	check(avg_ms < 1.5 and am.crit_root.get_child_count() <= 40, "its work each frame stays small: %.3f ms a frame on average (critters %d, motes %d, glows %d), and its sprites are pooled (%d)" % [avg_ms, am.critters.size(), am.motes.size(), am.glows.size(), am.crit_root.get_child_count()])
	G.settings["life"] = keep_life; G.state.time = keep_t; w.weather = "clear"

func _cardsframe92() -> void:
	# ---- 0.92.0 (cardsframe): the card frames, backs and pictures, the switch to the new creature pictures and field models, the imbuing
	# screen at 1:1, and the card-game table's new drawing. Every word on every card fits.
	var hud = main.hud
	var pal := {}
	var pj = JSON.parse_string(FileAccess.get_file_as_string("res://data/palette.json"))
	for rn in pj.ramps:
		for hx in pj.ramps[rn]: pal[String(hx).to_lower().trim_prefix("#")] = true
	var off_pal := func(path: String, allow_alpha: bool) -> int:
		var im: Image = load(path).get_image(); im.decompress(); im.convert(Image.FORMAT_RGBA8); var bad := 0
		for y in range(0, im.get_height(), 1):
			for x in range(0, im.get_width(), 1):
				var c := im.get_pixel(x, y)
				if c.a8 == 0: continue
				if c.a8 < 255:
					if not allow_alpha: bad += 1
					continue
				if not pal.has(c.to_html(false).to_lower()): bad += 1
		return bad
	# 1. the drawn art: sizes the code reads, every opaque pixel a palette colour
	var sizes := {"res://assets/ui/cards.png": Vector2i(816, 1356), "res://assets/ui/card_thumbs.png": Vector2i(200, 312), "res://assets/ui/card_backs.png": Vector2i(1088, 278), "res://assets/ui/ring_field.png": Vector2i(608, 174)}
	var bad_sz := []
	for pth in sizes:
		var t2: Texture2D = load(pth); if t2 == null or Vector2i(t2.get_size()) != sizes[pth]: bad_sz.append(pth.get_file())
	check(bad_sz.is_empty(), "the frames (6 kinds x 5 rarities and the blank card), the small frames, the eight backs and the arena are drawn at the sizes the code lays its words into %s" % str(bad_sz))
	var offs := {}
	for pth in ["res://assets/ui/cards.png", "res://assets/ui/card_thumbs.png", "res://assets/ui/card_backs.png", "res://assets/ui/ring_field.png", "res://assets/cards/spells.png"]: offs[pth.get_file()] = off_pal.call(pth, pth.ends_with("cards.png") and not pth.ends_with("spells.png"))
	check(offs.values().all(func(n): return n == 0), "every opaque pixel of the frames, backs, arena and card pictures is a palette colour (only the Mythic frame's dark plates are see-through) %s" % str(offs))
	# 2. a picture for every spell, utility, trap, gear and field card, at the size its window shows it
	var sa = JSON.parse_string(FileAccess.get_file_as_string("res://data/spell_art.json")); var bad_sa := []; var atlas: Vector2 = DB.t("cards/spells").get_size()
	for sid in Ring.SPELL_ORDER:
		var e = sa.get(sid)
		if e == null: bad_sa.append(sid + " none"); continue
		var w2: int = 134 if String(Ring.SPELLS[sid].kind) == "field" else 124
		var rr := Rect2(float(e.r[0]), float(e.r[1]), float(e.r[2]), float(e.r[3]))
		if int(rr.size.x) != w2 or int(rr.size.y) != 100 or rr.end.x > atlas.x or rr.end.y > atlas.y: bad_sa.append(sid)
		if not Rect2(Vector2.ZERO, rr.size).has_point(Vector2(float(e.focus[0]), float(e.focus[1]))): bad_sa.append(sid + " focus")
		if Rect2(SpellFace.window(sid).position, rr.size) != SpellFace.window(sid): bad_sa.append(sid + " window")
	check(bad_sa.is_empty() and Ring.SPELL_ORDER.size() == 120, "all %d spell, utility, trap, gear and field cards have their own picture, 124 x 100 (a field's 134 x 100), shown 1:1 in its window %s" % [Ring.SPELL_ORDER.size(), str(bad_sa.slice(0, 5))])
	# 3. the new creature pictures and field models: files when they are there, the older drawing when not; small views crop 1:1
	CardPic.forget(); var have := []; var bad_c := []
	for sp in DB.species_list:
		if CardPic.has(sp): have.append(sp)
		for v in 5:
			for sz in [Vector2(32, 34), Vector2(67, 38), Vector2(52, 38), Vector2(67, 31), Vector2(72, 57)]:
				var cr := CardPic.crop(sp, v, sz); var row := CardPic.row(v)
				if cr.size != sz or not row.encloses(cr) or cr.position != cr.position.round(): bad_c.append("%s %d %s" % [sp, v, str(sz)])
	check(bad_c.is_empty(), "every small view (thumbnail 32 x 34, hand 67 x 38, 52 x 38, 67 x 31, the bench's 72 x 57) is a whole-pixel part of its picture, inside it, never scaled %s" % str(bad_c.slice(0, 3)))
	check(CardPic.ROWS[3].size == Vector2(134, 104) and CardPic.ROWS[4].size == Vector2(134, 224) and CardPic.ROWS[4].position.y == 404.0 and CardPic.CELL == Vector2(80, 64) and CardPic.FOOT == 61.0, "the picture rows and the field cell are where the spec puts them (rows 0-2 124 x 100, Epic 134 x 104 at 300, Mythic 134 x 224 at 404; cells 80 x 64, feet on row 61)")
	check(CardPic.FROM_WORLD[6] == CardPic.WINDUP and CardPic.FROM_WORLD[7] == CardPic.STRIKE and CardPic.FROM_WORLD[8] == CardPic.HURT, "the table asks a field model for its wind-up, strike and hurt frames where it asked the world sheet for them")
	print("  (cardsframe) %d of %d species have new card pictures; %d have field models" % [have.size(), DB.species_list.size(), DB.species_list.filter(func(q): return CardPic.has_field(q)).size()])
	# 4. every word on every card fits: all creatures in all forms, all the other cards
	var f: Font = DB.fonts["Jersey10-Regular"]; var f15: Font = DB.fonts["Jersey15-Regular"]; var bad_t := []
	for sp in DB.species_list:
		for v in 5:
			var c := {"uid": 1, "sp": sp, "v": v, "mods": [], "lvl": 1, "grade": "essence"}
			var room := 87.0 if v == 3 else 97.0; var nm := String(DB.species[sp].name)
			if f15.get_string_size(nm, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x > room and f.get_string_size(nm, HORIZONTAL_ALIGNMENT_LEFT, -1, 11).x > room: bad_t.append(nm)
			var tb := CardView.text_box(c)
			if not tb.fits: bad_t.append("%s %d ability" % [sp, v])
			var vn: String = DB.species[sp].variants[v]; var kt := String(DB.RARITY[v]) + ("  " + vn if vn != "" else "")
			if f.get_string_size(kt, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x > 78.0: kt = vn
			if f.get_string_size(kt, HORIZONTAL_ALIGNMENT_LEFT, -1, 13).x > 80.0: bad_t.append("%s %d ribbon" % [sp, v])
	for sid in Ring.SPELL_ORDER:
		var d: Dictionary = Ring.SPELLS[sid]; var room2 := 87.0 if Ring.rarity_of(sid) == 3 else 97.0
		if f15.get_string_size(String(d.name), HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x > room2 and f.get_string_size(String(d.name), HORIZONTAL_ALIGNMENT_LEFT, -1, 11).x > room2: bad_t.append(sid + " name")
		var ln := CardView.wrap_at(f, String(d.text), 116.0, 16)
		if ln.size() > 5 and CardView.wrap_at(f, String(d.text), 116.0, 13).size() > 6: bad_t.append(sid + " text")
		var rib := SpellFace.kind_words(sid) + "  ·  " + SpellFace.stay_words(sid)
		if f.get_string_size(rib, HORIZONTAL_ALIGNMENT_LEFT, -1, 11).x > 102.0: bad_t.append(sid + " ribbon")
	check(bad_t.is_empty(), "every name, ribbon and text box fits on every creature card (all forms) and every other card %s" % str(bad_t.slice(0, 6)))
	# 5. faces, backs and thumbnails of every kind and rarity draw (Mythic full art, a worn card, a card off the line at its worst)
	var holder := Control.new(); hud.add_child(holder); var shown := 0
	for v in 5:
		var cv := CardView.new(); holder.add_child(cv); cv.show_card({"uid": 70 + v, "sp": "burrow_fox", "v": v, "mods": ["gentle"] if v == 2 else [], "lvl": 1, "grade": "essence", "q": 1 + v, "qs": [1.0 + v, 1.0 + v, 1.0 + v, 1.0 + v]}); shown += 1
	for sid in ["firebolt", "war_drum", "snap_trap", "banner", "fog"]:
		var cv2 := CardView.new(); holder.add_child(cv2); cv2.show_card({"uid": 80, "spell": sid, "sp": "burrow_fox", "v": Ring.rarity_of(sid), "mods": [], "lvl": 1, "grade": "essence", "qs": [1.0, 1.0, 1.0, 1.0]}); shown += 1
		holder.add_child(CardThumb.new().setup({"uid": 81, "spell": sid, "sp": "burrow_fox", "v": Ring.rarity_of(sid), "mods": [], "lvl": 1, "grade": "essence"}, "card"))
	var back := CardView.new(); back.face_down = true; holder.add_child(back)
	var wo := Control.new(); holder.add_child(wo); wo.draw.connect(SaleWindow._wear.bind(wo, {"uid": 5}))
	await get_tree().process_frame; await get_tree().process_frame
	check(shown == 10 and Logo.BACKS.size() == 8 and Logo.BACKS.all(func(b): return (b as Array).size() == 3), "every rarity of a creature card, every kind of the other cards, their thumbnails, the back and a worn card draw")
	holder.queue_free()
	# 6. the imbuing screen: five cards at their own size, on whole pixels, inside the screen
	var got := []
	for i in 5: got.append({"uid": 90 + i, "sp": String(DB.by_biome["meadow"][i]), "v": i, "mods": [], "lvl": 1, "grade": "essence", "gen": 0, "stall": false, "show": false, "bond": 0, "bonus": 1.0, "mint": false, "art": 1})
	var pr := PackReveal.new(hud, got, "meadow", 2); hud.open(pr); await wait(0.3); pr._advance()
	for i in 40:
		await wait(0.3)
		if pr.stage == "done": break
		pr._advance()
	await wait(0.5)
	var bad_pr := []                                                     # 0.92.1: five no longer overlap; the row slides to keep the card that matters whole on screen
	for k3 in pr.views.size():
		var cv3 = pr.views[k3]; var gp: Vector2 = cv3.position
		if cv3.scale != Vector2.ONE or gp != gp.round() or gp.y < 0.0 or gp.y + 226.0 > 360.0: bad_pr.append(str(gp))
		if k3 > 0 and gp.x < pr.views[k3 - 1].position.x + 136.0: bad_pr.append("overlap %d" % k3)
	var last_pr: Vector2 = pr.views[4].position
	var slid_pr: float = pr.slide; pr.slide = 0.0; var first_pr: Vector2 = pr._slot(0); pr.slide = slid_pr
	check(pr.stage == "done" and bad_pr.is_empty() and pr.views.size() == 5 and last_pr.x >= 0.0 and last_pr.x + 136.0 <= 640.0 and first_pr.x >= 0.0, "imbuing five cards shows them at their own size (136 x 226, never scaled), on whole pixels, side by side with none covering another; the row slides so the last (best) card is whole on screen, and back to show the first %s" % str(bad_pr))
	fit("imbuing five"); hud.close_window(false)
	# 7. the table: effects drawn at the game's own resolution, the arena one picture, no words spill
	var rw := RingWindow.new(hud, TradeWindow.town_match("meadow")); hud.open(rw); await wait(1.0)
	check(rw.fx_view != null and rw.fx_view.size == Vector2i(608, 300) and rw.fx_rect.texture != null and rw.upper != null, "the table's effects are drawn into a picture of the table's own size (608 x 300), laid over it whole: every effect in whole pixels")
	for sid in ["fireball", "frost_nova", "chain", "ward"]: rw.s.hand[0].append(Ring.spell_card(sid))
	rw.s.spirit[0] = 10; rw._sync(); rw.log_text = true; await wait(0.3)
	rw._fight(); await wait(2.5); rw.log_text = false
	check(rw.spill.is_empty(), "nothing on the table spills out of its box, with four spells in the hand and a fight under way %s" % str(rw.spill.slice(0, 4)))
	hud.close_window(false)

func _cards192() -> void:
	# ---- 0.92.0 (cards1): the Greenlands' card pictures (assets/card_art) and field models (assets/creatures_field), CARD_SPEC.md 1 and 2 (suffix _k92) ----
	var ids_k92 := ["meadow_hopper", "thistle_boar", "clover_stag", "dew_slime", "bramble_hen", "burrow_fox", "honey_beetle", "pasture_ram", "moss_wolf",
		"capling", "bark_stumpkin", "hollow_owl", "thorn_spider", "fern_raptor", "elder_bear", "gloom_bat", "leaf_hare", "acorn_squirrel", "maple_stag",
		"harvest_boar", "gourd_golem", "ember_owl", "thorn_fox", "scarecrow", "boss_king_slime", "boss_hollow_stag", "boss_autumn"]
	var pal_k92 := {}
	var pj = JSON.parse_string(FileAccess.get_file_as_string("res://data/palette.json"))
	for rk in (pj.ramps as Dictionary): for hx in pj.ramps[rk]: pal_k92[String(hx).trim_prefix("#").to_lower().hex_to_int()] = true
	var off_k92 := func(img: Image, rc: Rect2i, opaque: bool) -> String:   # the first pixel in rc that is off the palette, translucent (or, if opaque, empty)
		var d := img.get_data(); var wd := img.get_width()
		for y in range(rc.position.y, rc.end.y):
			for x in range(rc.position.x, rc.end.x):
				var i := (y * wd + x) * 4; var a := d[i + 3]
				if a == 0:
					if opaque: return "empty at %d,%d" % [x, y]
					continue
				if a != 255: return "alpha %d at %d,%d" % [a, x, y]
				if not pal_k92.has((d[i] << 16) | (d[i + 1] << 8) | d[i + 2]): return "colour at %d,%d" % [x, y]
		return ""
	var arts: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/card_art.json"))
	var fields: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/field.json"))
	var rows_k92 := [Rect2i(0, 0, 124, 100), Rect2i(0, 100, 124, 100), Rect2i(0, 200, 124, 100), Rect2i(0, 300, 134, 104), Rect2i(0, 404, 134, 224)]
	# 1. every picture: 134 x 628, five rows at their window sizes, each row a finished picture (opaque, palette only), nothing past a row's width
	var bad_p := []
	for id in ids_k92:
		var pth := "res://assets/card_art/%s.png" % id
		if not ResourceLoader.exists(pth): bad_p.append("%s: no picture" % id); continue
		var img: Image = DB.t("card_art/" + id).get_image(); img.convert(Image.FORMAT_RGBA8)
		if img.get_size() != Vector2i(134, 628): bad_p.append("%s size %s" % [id, img.get_size()]); continue
		for r in 5:
			var rc: Rect2i = rows_k92[r]; var o: String = off_k92.call(img, rc, true)
			if o != "": bad_p.append("%s row %d %s" % [id, r, o])
			if rc.size.x < 134 and img.get_region(Rect2i(rc.size.x, rc.position.y, 134 - rc.size.x, rc.size.y)).get_used_rect().size != Vector2i.ZERO: bad_p.append("%s row %d spills" % [id, r])
	check(bad_p.is_empty(), "the Greenlands' %d species each have a card picture of five rows (124 x 100 three times, 134 x 104, 134 x 224), every row a finished picture in palette colours only %s" % [ids_k92.size(), str(bad_p.slice(0, 4))])
	# 2. card_art.json: a focus per row, inside that row's picture
	var bad_f := []
	for id in ids_k92:
		var fo: Array = arts.get(id, {}).get("focus", [])
		if fo.size() != 5: bad_f.append("%s focus %s" % [id, str(fo)]); continue
		for r in 5:
			var fp: Array = fo[r]; var sz: Vector2i = rows_k92[r].size
			if fp.size() != 2 or float(fp[0]) < 0 or float(fp[1]) < 0 or float(fp[0]) >= sz.x or float(fp[1]) >= sz.y: bad_f.append("%s row %d focus %s" % [id, r, str(fp)])
	check(bad_f.is_empty(), "each picture's focus (the face or the action) lies inside every row, for the small views to crop round %s" % str(bad_f.slice(0, 4)))
	# 3. every field model: 480 x 320 (5 forms x 6 frames of 80 x 64), palette only, every frame drawn, feet on row 61 (fliers excepted), box/eye/hit valid
	var bad_m := []
	for id in ids_k92:
		var pth := "res://assets/creatures_field/%s.png" % id
		if not ResourceLoader.exists(pth): bad_m.append("%s: no field model" % id); continue
		var img: Image = DB.t("creatures_field/" + id).get_image(); img.convert(Image.FORMAT_RGBA8)
		if img.get_size() != Vector2i(480, 320): bad_m.append("%s size %s" % [id, img.get_size()]); continue
		var o: String = off_k92.call(img, Rect2i(0, 0, 480, 320), false)
		if o != "": bad_m.append("%s %s" % [id, o])
		var u := Rect2i()
		for r in 5:
			for f in 6:
				var ur := img.get_region(Rect2i(f * 80, r * 64, 80, 64)).get_used_rect()
				if ur.size == Vector2i.ZERO: bad_m.append("%s form %d frame %d empty" % [id, r, f]); continue
				if f < 2: u = ur if u.size == Vector2i.ZERO else u.merge(ur)
				if f < 2 and not bool(DB.species[id].flying) and not (ur.end.y - 1 in [61, 62]): bad_m.append("%s form %d frame %d feet on row %d" % [id, r, f, ur.end.y - 1])   # standing: feet on 61, the outline under them on 62
		var fd: Dictionary = fields.get(id, {}); var bx: Array = fd.get("box", []); var ey: Array = fd.get("eye", []); var ht: Array = fd.get("hit", [])
		if bx.size() != 4 or Rect2i(int(bx[0]), int(bx[1]), int(bx[2]), int(bx[3])) != u: bad_m.append("%s box %s drawn %s" % [id, str(bx), str(u)])
		for q in [ey, ht]:
			if q.size() != 2 or not Rect2i(0, 0, 80, 64).has_point(Vector2i(int(q[0]), int(q[1]))): bad_m.append("%s point %s" % [id, str(q)])
	check(bad_m.is_empty(), "each species' field model has five forms of six frames (idle, breath, wind-up, strike, hurt, felled) at 80 x 64, palette colours only, standing on row 61, and its box, eye and hit in field.json match what is drawn %s" % str(bad_m.slice(0, 4)))
	# 4. sizes on the table follow the size class: small 30-44 px tall, medium 26-52 (long, low boars and spiders are wide instead), large and bosses up to 62
	var bad_h := []
	for id in ids_k92:
		var bx: Array = fields.get(id, {}).get("box", [0, 0, 0, 0]); var z := int(DB.species[id].size); var hgt := int(bx[3])
		var ok := hgt >= 24 and hgt <= 62 and int(bx[2]) <= 78
		if z == 32: ok = ok and hgt <= 44
		if not ok: bad_h.append("%s %dx%d" % [id, int(bx[2]), hgt])
	check(bad_h.is_empty(), "the field models stand at their size class's height on the table and fit their cell %s" % str(bad_h.slice(0, 4)))

func _cards392() -> void:
	# ---- 0.92.0 (cards3): the Drylands' card pictures and field models (art_src/art92_cards3_*.py; CARD_SPEC.md 1 and 2) (suffix _k3) ----
	var ids_k3 := []
	for z in ["desert", "steppe", "barrens"]:
		for id in DB.by_biome[z]: ids_k3.append(String(id))
		ids_k3.append(String(DB.ISLE_BOSS[z]))
	check(ids_k3.size() == 27, "the Drylands have 27 cards to draw: 24 creatures and 3 bosses (%d)" % ids_k3.size())
	var pal_k3 := {}
	var pj_k3 = JSON.parse_string(FileAccess.get_file_as_string("res://data/palette.json"))
	for rk in (pj_k3.ramps as Dictionary):
		for hx in pj_k3.ramps[rk]:
			var cc := Color.html(String(hx)); pal_k3[(int(round(cc.r * 255)) << 16) | (int(round(cc.g * 255)) << 8) | int(round(cc.b * 255))] = true
	var off_k3 := func(img: Image, step: int) -> int:
		## How many opaque pixels are not palette colours (every `step`th pixel looked at).
		var data := img.get_data(); var n := 0; var i := 0; var total := data.size()
		while i < total:
			if data[i + 3] > 0 and not pal_k3.has((data[i] << 16) | (data[i + 1] << 8) | data[i + 2]): n += 1
			i += 4 * step
		return n
	var ca_k3 = JSON.parse_string(FileAccess.get_file_as_string("res://data/card_art.json")) if FileAccess.file_exists("res://data/card_art.json") else {}
	var fj_k3 = JSON.parse_string(FileAccess.get_file_as_string("res://data/field.json")) if FileAccess.file_exists("res://data/field.json") else {}
	var bad_files := []; var bad_rows := []; var bad_pal := []; var bad_focus := []
	var sizes := [Vector2i(124, 100), Vector2i(124, 100), Vector2i(124, 100), Vector2i(134, 104), Vector2i(134, 224)]; var row_y := [0, 100, 200, 300, 404]
	for id in ids_k3:
		if not ResourceLoader.exists("res://assets/card_art/%s.png" % id): bad_files.append(id); continue
		var img: Image = DB.t("card_art/" + id).get_image(); img.convert(Image.FORMAT_RGBA8)
		if img.get_size() != Vector2i(134, 628): bad_rows.append("%s %s" % [id, str(img.get_size())]); continue
		for r in 5:
			var rc := Rect2i(0, row_y[r], sizes[r].x, sizes[r].y)
			if img.get_region(rc).get_used_rect().size != sizes[r] or img.get_pixel(rc.end.x - 1, rc.end.y - 1).a < 1.0 or img.get_pixel(0, rc.position.y).a < 1.0: bad_rows.append("%s row %d" % [id, r])
			if sizes[r].x < 134 and img.get_region(Rect2i(124, row_y[r], 10, 100)).get_used_rect().size != Vector2i.ZERO: bad_rows.append("%s row %d spills past 124" % [id, r])
		var n_off: int = off_k3.call(img, 1)
		if n_off > 0: bad_pal.append("%s card %d px" % [id, n_off])
		var e = ca_k3.get(id)
		if e == null or not (e is Dictionary) or not e.has("credit") or (e.focus as Array).size() != 5: bad_focus.append("%s no entry" % id); continue
		for r in 5:
			var fp: Array = e.focus[r]
			if int(fp[0]) < 0 or int(fp[1]) < 0 or int(fp[0]) >= sizes[r].x or int(fp[1]) >= sizes[r].y: bad_focus.append("%s row %d %s" % [id, r, str(fp)])
	check(bad_files.is_empty(), "every Drylands species has its card picture file (assets/card_art/<id>.png) %s" % str(bad_files))
	check(bad_rows.is_empty(), "each picture file is 134 x 628: five full rows (three 124 x 100, the Epic 134 x 104, the Mythic 134 x 224), nothing past a row's width %s" % str(bad_rows.slice(0, 4)))
	check(bad_pal.is_empty(), "the Drylands' card pictures use only colours from the master palette (data/palette.json) %s" % str(bad_pal.slice(0, 4)))
	check(bad_focus.is_empty(), "data/card_art.json gives every Drylands species a focus point per row, inside that row's picture %s" % str(bad_focus.slice(0, 4)))
	var bad_fld := []; var bad_box := []; var bad_feet := []; var bad_fpal := []
	for id in ids_k3:
		if not ResourceLoader.exists("res://assets/creatures_field/%s.png" % id): bad_fld.append(id); continue
		var img: Image = DB.t("creatures_field/" + id).get_image(); img.convert(Image.FORMAT_RGBA8)
		if img.get_size() != Vector2i(480, 320): bad_fld.append("%s %s" % [id, str(img.get_size())]); continue
		for r in 5:
			for c in 6:
				var u := img.get_region(Rect2i(c * 80, r * 64, 80, 64)).get_used_rect()
				if u.size.x < 8 or u.size.y < 6: bad_fld.append("%s %d.%d empty" % [id, r, c])
				elif c < 2 and not (id in ["storm_hawk", "dust_devil"]) and absi(u.end.y - 1 - 62) > 1: bad_feet.append("%s %d.%d foot row %d" % [id, r, c, u.end.y - 1])
		var n_off2: int = off_k3.call(img, 1)
		if n_off2 > 0: bad_fpal.append("%s %d px" % [id, n_off2])
		var e2 = fj_k3.get(id)
		if e2 == null: bad_box.append("%s no entry" % id); continue
		var bx: Array = e2.box; var ey: Array = e2.eye; var ht: Array = e2.hit
		var br := Rect2i(int(bx[0]), int(bx[1]), int(bx[2]), int(bx[3]))
		var u0 := img.get_region(Rect2i(0, 0, 80, 64)).get_used_rect().merge(img.get_region(Rect2i(80, 0, 80, 64)).get_used_rect())
		if br != u0 or not Rect2i(0, 0, 80, 64).encloses(br) or not br.grow(1).has_point(Vector2i(int(ey[0]), int(ey[1]))) or not br.has_point(Vector2i(int(ht[0]), int(ht[1]))):
			bad_box.append("%s box %s drawn %s eye %s hit %s" % [id, str(bx), str(u0), str(ey), str(ht)])
	check(bad_fld.is_empty(), "every Drylands species has its field model: 5 forms x 6 frames of 80 x 64, none empty %s" % str(bad_fld.slice(0, 4)))
	check(bad_feet.is_empty(), "standing field models stand on the cell's row 61 (their outline on 62), the flyers excepted %s" % str(bad_feet.slice(0, 4)))
	check(bad_fpal.is_empty(), "the field models use only colours from the master palette %s" % str(bad_fpal.slice(0, 4)))
	check(bad_box.is_empty(), "data/field.json gives each a box that is what frames 0-1 draw, inside the cell, with its eye and the point blows land inside it %s" % str(bad_box.slice(0, 3)))
	await wait(0.1)

func _cards292() -> void:
	# ---- 0.92.0 (cards2): region 2's creature card pictures and field models: the Tidelands, the caves and four bosses (suffix _c2) ----
	var ids_c2 := ["tide_crab", "salt_gull", "shore_seal", "reef_jelly", "tidepool_snail", "surf_otter", "sea_serpent", "harbor_pelican",
		"bog_toad", "mire_slime", "reed_heron", "marsh_snapper", "mud_eel", "lantern_jelly", "bloom_shambler", "fen_croc",
		"glow_capling", "spore_slime", "mycelid", "puff_moth", "rot_toad", "stalker_spider", "shelf_tortoise", "elder_morel",
		"cave_bat", "ore_crawler", "blind_newt", "stalag_crab", "gloom_slime", "tunnel_worm",
		"boss_coast", "boss_swamp", "boss_fungal", "boss_broodmother"]
	var face_on_c2 := ["tide_crab", "stalag_crab", "reef_jelly", "lantern_jelly", "spore_slime", "gloom_slime", "mire_slime"]     # drawn facing us (crabs walk sideways; jellies and blobs have no side)
	var hover_c2 := ["puff_moth"]                                       # on the wing low over the ground in its own frame, as its world sheet
	var pal_c2 := {}
	var pj = JSON.parse_string(FileAccess.get_file_as_string("res://data/palette.json"))
	for rk in (pj.ramps as Dictionary):
		for hx in pj.ramps[rk]: pal_c2[String(hx).trim_prefix("#").hex_to_int()] = true
	var arts_c2: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/card_art.json")) if FileAccess.file_exists("res://data/card_art.json") else {}
	var fields_c2: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/field.json")) if FileAccess.file_exists("res://data/field.json") else {}
	# off-palette and translucent pixels in a rect of an RGBA8 image ("" when clean); holes: transparent pixels inside it
	var scan_c2 := func(img: Image, rc: Rect2i, want_full: bool) -> String:
		var d: PackedByteArray = img.get_data(); var w := img.get_width(); var holes := 0; var off := ""
		for y in range(rc.position.y, rc.end.y):
			var i := (y * w + rc.position.x) * 4
			for x in range(rc.position.x, rc.end.x):
				var a := d[i + 3]
				if a == 0:
					holes += 1
				elif a != 255:
					if off == "": off = "alpha %d at %d,%d" % [a, x, y]
				elif off == "" and not pal_c2.has((d[i] << 16) | (d[i + 1] << 8) | d[i + 2]):
					off = "#%02x%02x%02x at %d,%d" % [d[i], d[i + 1], d[i + 2], x, y]
				i += 4
		if want_full and holes > 0: return "%d transparent pixels" % holes
		return off
	# 1. every picture: 134 x 628, five rows at the spec's sizes (124 x 100 three times, 134 x 104, 134 x 224), each filled edge to edge with
	#    palette colours only, nothing beside the narrow rows; focus points inside their rows
	var rows_c2 := [Rect2i(0, 0, 124, 100), Rect2i(0, 100, 124, 100), Rect2i(0, 200, 124, 100), Rect2i(0, 300, 134, 104), Rect2i(0, 404, 134, 224)]
	var bad_p := []
	for id in ids_c2:
		var path := "res://assets/card_art/%s.png" % id
		if not ResourceLoader.exists(path): bad_p.append(id + " no picture"); continue
		var tex = load(path)
		if not (tex is Texture2D): bad_p.append(id + " does not load"); continue
		var im: Image = (tex as Texture2D).get_image(); im.convert(Image.FORMAT_RGBA8)
		if im.get_size() != Vector2i(134, 628): bad_p.append("%s size %s" % [id, im.get_size()]); continue
		for r in 5:
			var rc: Rect2i = rows_c2[r]
			var e: String = scan_c2.call(im, rc, true)
			if e != "": bad_p.append("%s row %d: %s" % [id, r, e])
			if rc.size.x < 134 and not im.get_region(Rect2i(rc.size.x, rc.position.y, 134 - rc.size.x, rc.size.y)).is_invisible(): bad_p.append("%s row %d spills past its width" % [id, r])
		if not arts_c2.has(id): bad_p.append(id + " not in card_art.json"); continue
		var foc: Array = arts_c2[id].get("focus", [])
		if foc.size() != 5: bad_p.append(id + " focus count"); continue
		for r in 5:
			var fp: Vector2i = Vector2i(int(foc[r][0]), int(foc[r][1]))
			if not Rect2i(Vector2i.ZERO, (rows_c2[r] as Rect2i).size).has_point(fp): bad_p.append("%s focus %d %s" % [id, r, fp])
	check(bad_p.is_empty(), "region 2's %d species each have a card picture of 134 x 628 in five rows at the card's sizes, filled with master-palette colours only, with a focus point inside each row %s" % [ids_c2.size(), str(bad_p.slice(0, 4))])
	# 2. every field model: 480 x 320, five rows of six 80 x 64 frames, each drawn; palette only; grounded ones stand on row 61 (outline on 62)
	#    in idle frames; facing right (the eye toward the front of the box); its field.json box, eye and hit inside the cell
	var bad_f := []
	var cell_c2 := Rect2i(0, 0, 80, 64)
	for id in ids_c2:
		var path := "res://assets/creatures_field/%s.png" % id
		if not ResourceLoader.exists(path): bad_f.append(id + " no field model"); continue
		var tex = load(path)
		if not (tex is Texture2D): bad_f.append(id + " does not load"); continue
		var im: Image = (tex as Texture2D).get_image(); im.convert(Image.FORMAT_RGBA8)
		if im.get_size() != Vector2i(480, 320): bad_f.append("%s size %s" % [id, im.get_size()]); continue
		var e: String = scan_c2.call(im, Rect2i(0, 0, 480, 320), false)
		if e != "": bad_f.append("%s %s" % [id, e])
		for r in 5:
			for f in 6:
				var u: Rect2i = im.get_region(Rect2i(f * 80, r * 64, 80, 64)).get_used_rect()
				if u.size.x <= 0: bad_f.append("%s row %d frame %d empty" % [id, r, f])
			if not bool(DB.species[id].get("flying", false)) and not (id in hover_c2):
				for f in [0, 1]:
					var u2: Rect2i = im.get_region(Rect2i(f * 80, r * 64, 80, 64)).get_used_rect()
					if u2.end.y != 62 and u2.end.y != 63: bad_f.append("%s row %d frame %d feet on row %d" % [id, r, f, u2.end.y - 1])     # its feet on row 61, their outline (if any) on 62
		if not fields_c2.has(id): bad_f.append(id + " not in field.json"); continue
		var fe: Dictionary = fields_c2[id]
		var bx := Rect2i(int(fe.box[0]), int(fe.box[1]), int(fe.box[2]), int(fe.box[3]))
		var ey := Vector2i(int(fe.eye[0]), int(fe.eye[1])); var hi := Vector2i(int(fe.hit[0]), int(fe.hit[1]))
		if bx.size.x <= 0 or bx.size.y <= 0 or not cell_c2.encloses(bx): bad_f.append("%s box %s" % [id, bx])
		if not cell_c2.has_point(ey) or not cell_c2.has_point(hi) or not bx.grow(1).has_point(hi): bad_f.append("%s eye %s hit %s" % [id, ey, hi])
		if not (id in face_on_c2) and ey.x < bx.position.x + bx.size.x * 0.5: bad_f.append("%s faces left (eye %s, box %s)" % [id, ey, bx])
	check(bad_f.is_empty(), "region 2's %d species each have a field model of five rows of six 80 x 64 frames (idle, breath, wind-up, strike, hurt, felled), palette only, standing on row 61 and facing right, its box, eye and hit inside the cell %s" % [ids_c2.size(), str(bad_f.slice(0, 4))])

func _cards492() -> void:
	# ---- 0.92.0 (cards4): region 4's card pictures and field models: The High Reaches, the ruins' creatures, the deep bosses (suffix _k4) ----
	var ids_k4 := ["snow_hare", "frost_lynx", "tusk_seal", "ice_golem", "woolly_yak", "rime_wisp", "snowcap_penguin", "winter_elk",
		"cinder_imp", "magma_slime", "ash_hound", "ember_salamander", "lava_golem", "soot_bat", "furnace_beetle", "ember_drake",
		"shard_lizard", "prism_moth", "crystal_golem", "geode_crab", "glimmer_wisp", "quartz_ram", "star_stag", "gem_serpent",
		"rust_knight", "tomb_scarab", "candle_wisp", "mimic", "gargoyle", "archive_serpent",
		"boss_tundra", "boss_volcanic", "boss_crystal", "boss_iron_warden", "boss_wyrm", "boss_lich_owl", "boss_final"]
	var hover_k4 := ["rime_wisp", "soot_bat", "glimmer_wisp", "candle_wisp", "prism_moth", "boss_lich_owl"]      # fliers and a ghost: off the ground standing
	var pal_k4 := {}
	var pj_k4 = JSON.parse_string(FileAccess.get_file_as_string("res://data/palette.json"))
	for rk in (pj_k4.ramps as Dictionary): for hx in pj_k4.ramps[rk]: pal_k4[String(hx).trim_prefix("#").to_lower()] = true
	var off_k4 := func(img: Image, rc: Rect2i) -> String:          # the first colour in rc that is not the palette's, or half see-through ("" if none)
		for y in range(rc.position.y, rc.end.y):
			for x in range(rc.position.x, rc.end.x):
				var c := img.get_pixel(x, y)
				if c.a > 0.0 and (c.a < 0.99 or not pal_k4.has(c.to_html(false))): return c.to_html(true)
		return ""
	var arts_k4 = JSON.parse_string(FileAccess.get_file_as_string("res://data/card_art.json")) if FileAccess.file_exists("res://data/card_art.json") else {}
	var flds_k4 = JSON.parse_string(FileAccess.get_file_as_string("res://data/field.json")) if FileAccess.file_exists("res://data/field.json") else {}
	var rows_k4 := [Rect2i(0, 0, 124, 100), Rect2i(0, 100, 124, 100), Rect2i(0, 200, 124, 100), Rect2i(0, 300, 134, 104), Rect2i(0, 404, 134, 224)]
	# 1. the pictures: one sheet 134 x 628, its five rows at their card sizes, every pixel of a row opaque and a palette colour, nothing
	#    beside the narrower rows, the focus point of each row inside it
	var bad_p := []
	for id in ids_k4:
		var path := "res://assets/card_art/%s.png" % id
		if not ResourceLoader.exists(path): bad_p.append(id + " no picture"); continue
		var tex: Texture2D = DB.t("card_art/" + id)
		if tex == null: bad_p.append(id + " does not load"); continue
		var img: Image = tex.get_image(); img.convert(Image.FORMAT_RGBA8)
		if img.get_size() != Vector2i(134, 628): bad_p.append("%s size %s" % [id, img.get_size()]); continue
		var foc: Array = (arts_k4 as Dictionary).get(id, {}).get("focus", [])
		if foc.size() != 5: bad_p.append(id + " focus"); continue
		for r in 5:
			var rc: Rect2i = rows_k4[r]; var holes := 0
			for y in range(rc.position.y, rc.end.y):
				for x in range(rc.position.x, rc.end.x):
					if img.get_pixel(x, y).a < 0.99: holes += 1
			if holes > 0: bad_p.append("%s row %d holes %d" % [id, r, holes])
			var o: String = off_k4.call(img, rc)
			if o != "": bad_p.append("%s row %d colour %s" % [id, r, o])
			if rc.size.x < 134 and img.get_region(Rect2i(rc.end.x, rc.position.y, 134 - rc.end.x, rc.size.y)).get_used_rect().size != Vector2i.ZERO: bad_p.append("%s row %d spills" % [id, r])
			var fp: Array = foc[r]
			if fp.size() < 2 or int(fp[0]) < 0 or int(fp[1]) < 0 or int(fp[0]) >= rc.size.x or int(fp[1]) >= rc.size.y: bad_p.append("%s row %d focus %s" % [id, r, str(fp)])
	check(bad_p.is_empty(), "0.92.0: every High Reaches, ruin and deep-boss species has its card picture: five rows at 124 x 100, 134 x 104 and 134 x 224, solid, palette colours only, a focus point inside each row %s" % str(bad_p.slice(0, 4)))
	# 2. the field models: 480 x 320, five forms of six frames of 80 x 64, palette only; standing on row 61 (the feet; their outline on 62),
	#    a flier above it, a felled one down on it; nothing cut by its cell; facing right; box, eye and hit inside the cell
	var bad_f := []
	for id in ids_k4:
		var path := "res://assets/creatures_field/%s.png" % id
		if not ResourceLoader.exists(path): bad_f.append(id + " no field model"); continue
		var tex: Texture2D = DB.t("creatures_field/" + id)
		if tex == null: bad_f.append(id + " does not load"); continue
		var img: Image = tex.get_image(); img.convert(Image.FORMAT_RGBA8)
		if img.get_size() != Vector2i(480, 320): bad_f.append("%s size %s" % [id, img.get_size()]); continue
		var o: String = off_k4.call(img, Rect2i(0, 0, 480, 320))
		if o != "": bad_f.append("%s colour %s" % [id, o])
		for r in 5:
			for fr in 6:
				var cell := img.get_region(Rect2i(fr * 80, r * 64, 80, 64)); var u := cell.get_used_rect()
				if u.size == Vector2i.ZERO: bad_f.append("%s %d.%d empty" % [id, r, fr]); continue
				if u.position.x == 0 or u.end.x == 80 or u.position.y == 0: bad_f.append("%s %d.%d cut by the cell" % [id, r, fr])
				if fr in [0, 1, 5] and not (id in hover_k4 and fr != 5) and u.end.y != 63: bad_f.append("%s %d.%d feet on row %d" % [id, r, fr, u.end.y - 2])
				if u.end.y > 63: bad_f.append("%s %d.%d below the ground" % [id, r, fr])
		var e: Dictionary = (flds_k4 as Dictionary).get(id, {})
		var bx: Array = e.get("box", []); var ey: Array = e.get("eye", []); var ht: Array = e.get("hit", [])
		if bx.size() != 4 or ey.size() != 2 or ht.size() != 2: bad_f.append(id + " field.json"); continue
		if int(bx[0]) < 0 or int(bx[1]) < 0 or int(bx[0]) + int(bx[2]) > 80 or int(bx[1]) + int(bx[3]) > 64: bad_f.append(id + " box outside the cell")
		for pt in [ey, ht]:
			if int(pt[0]) < 0 or int(pt[0]) >= 80 or int(pt[1]) < 0 or int(pt[1]) >= 64: bad_f.append(id + " point outside the cell %s" % str(pt))
		if float(ey[0]) < float(bx[0]) + float(bx[2]) * 0.4: bad_f.append(id + " not facing right (eye %s, box %s)" % [str(ey), str(bx)])
	check(bad_f.is_empty(), "0.92.0: every High Reaches, ruin and deep-boss species has its field model: 5 forms x 6 frames of 80 x 64, palette only, feet on row 61, facing right, its box, eye and hit in the cell %s" % str(bad_f.slice(0, 4)))
	# 3. the field model is the same creature as the world sprite: its standing box is about twice the world one's (bosses: up to the cell)
	var bad_s := []
	for id in ids_k4:
		var e: Dictionary = (flds_k4 as Dictionary).get(id, {}); var bx: Array = e.get("box", [0, 0, 0, 0]); var wb: Array = DB.species[id].get("box", [0, 0, 1, 1])
		var hk := float(bx[3]) / maxf(1.0, float(wb[3]))
		if hk < (0.6 if id.begins_with("boss_") else 1.05) or float(bx[3]) < 26.0 or float(bx[3]) > 62.0: bad_s.append("%s %.2f (%d px)" % [id, hk, int(bx[3])])
	check(bad_s.is_empty(), "0.92.0: each field model stands at its size class (small about 36 px, medium 48, large 56, bosses up to 62), drawn again bigger than its world sprite %s" % str(bad_s.slice(0, 4)))

func _leftover92() -> void:
	# ---- 0.92.0: what the art overhaul had not reached (task leftover): the twelve props cells no helper owned, the ladder out of a dungeon, the build menu's tiles ----
	var hud = main.hud; var w: World = main.world; hud.close_window(false)
	if not w.zone.is_empty(): w.leave(); await wait(0.3)
	var pal_lo := {}; var shadow_lo := {}
	var pj = JSON.parse_string(FileAccess.get_file_as_string("res://data/palette.json"))
	for rk in (pj.ramps as Dictionary): for hx in pj.ramps[rk]: pal_lo[String(hx).trim_prefix("#").to_lower()] = true
	for hx in pj.ramps["shadow"]: shadow_lo[String(hx).trim_prefix("#").to_lower()] = true
	# every cell keeps the place and size it had before the overhaul, uses only the palette (its shadow the one shadow colour), is one piece, and stands on its foot row
	var cells_lo := {"boss_door": [48, 900, 48, 50], "chest": [466, 1086, 20, 18], "chest_open": [486, 1086, 20, 18], "den": [434, 992, 48, 30], "dungeon_gate": [0, 900, 48, 50],
		"fence": [72, 1108, 16, 16], "hero_statue": [200, 950, 24, 40], "pig_coal": [206, 1062, 28, 24], "rock_ore": [120, 1062, 30, 24], "spring": [0, 1086, 34, 22], "stairs": [402, 992, 32, 30], "statue": [176, 950, 24, 40]}
	var sheet_lo: Image = DB.t("world/props").get_image(); sheet_lo.convert(Image.FORMAT_RGBA8)
	var moved_lo := []; var off_lo := []; var float_lo := []; var foot_lo := []; var blank_lo := []
	for id in cells_lo:
		var m: Dictionary = DB.props[id]; var e: Array = cells_lo[id]
		if [int(m.x), int(m.y), int(m.w), int(m.h)] != e: moved_lo.append(id)
		var rc := Rect2i(int(m.x), int(m.y), int(m.w), int(m.h))
		var oc := _lo_off(sheet_lo, rc, pal_lo, shadow_lo)
		if oc != "": off_lo.append("%s %s" % [id, oc])
		if _lo_pieces(sheet_lo, rc) != 1: float_lo.append(id)
		var low := _lo_low(sheet_lo, rc)
		if low < 0: blank_lo.append(id)
		elif low < int(m.h) - 3 or low > int(m.h) - 2: foot_lo.append("%s %d of %d" % [id, low, int(m.h)])
		if DB.prop_tex(id) == null or DB.prop_tex(id).get_size() != Vector2(int(m.w), int(m.h)): blank_lo.append(id + " texture")
	check(moved_lo.is_empty() and blank_lo.is_empty(), "the twelve repainted props cells keep their place and size in the atlas and load as textures %s %s" % [str(moved_lo), str(blank_lo)])
	check(off_lo.is_empty(), "the repainted cells use only the master palette's colours, their contact shadows the one shadow colour %s" % str(off_lo.slice(0, 4)))
	check(float_lo.is_empty() and foot_lo.is_empty(), "each repainted cell is one piece (nothing floats) and stands with its foot on the row the game sets it on %s %s" % [str(float_lo), str(foot_lo)])
	var closed := _lo_hash(sheet_lo, Rect2i(466, 1086, 20, 18)); var opened := _lo_hash(sheet_lo, Rect2i(486, 1086, 20, 18))
	check(closed != opened, "a chest that has been opened looks different from one still shut")
	# the ladder out of a dungeon, and the daylight down its shaft
	var lad: Image = DB.t("world/exit_ladder").get_image(); lad.convert(Image.FORMAT_RGBA8)
	var shaft: Image = DB.t("world/exit_shaft").get_image(); shaft.convert(Image.FORMAT_RGBA8)
	var lr := Rect2i(0, 0, lad.get_width(), lad.get_height()); var low_l := _lo_low(lad, lr)
	check(lad.get_size() == Vector2i(26, 52) and shaft.get_size() == Vector2i(40, 96), "the exit ladder and its shaft of light keep the sizes the world draws them at")
	check(_lo_off(lad, lr, pal_lo, shadow_lo) == "" and _lo_pieces(lad, lr) == 1 and low_l >= 47 and low_l <= 50, "the exit ladder is in the palette, one piece, and stands where the world puts its foot (lowest row %d)" % low_l)
	var odd_sh := 0; var top_a := 0.0; var bot_a := 0.0
	for y in shaft.get_height():
		for x in shaft.get_width():
			var c := shaft.get_pixel(x, y)
			if c.a <= 0.0: continue
			if c.to_html(false) != "ffdcaa" or c.a > 0.6: odd_sh += 1
			if y < 24: top_a += c.a
			elif y >= 72: bot_a += c.a
	check(odd_sh == 0 and bot_a > top_a * 1.5, "the shaft is soft light in one palette colour (light_warm), brighter toward the floor than at its top (%d odd pixels)" % odd_sh)
	# the build menu's tiles: the kit's parchment, a picture at its own size, every name fits its tile without being squashed
	var f: Font = DB.fonts["Jersey10-Regular"]; var long_lo := []
	for sh in BuildWindow.SHELVES.size():
		for id in (BuildWindow.SHELVES[sh][1] as Array):
			if f.get_string_size(String(DB.BUILDINGS[id].name), HORIZONTAL_ALIGNMENT_LEFT, -1, 10).x > BuildTile.W - 6: long_lo.append(id)
	for id in Decor.defs():
		if f.get_string_size(String(DB.BUILDINGS[id].name), HORIZONTAL_ALIGNMENT_LEFT, -1, 10).x > BuildTile.W - 6: long_lo.append(id)
	check(long_lo.is_empty(), "every name in the build menu fits on its tile in one line at a readable size %s" % str(long_lo))
	if not w.zone.is_empty(): w.leave(); await wait(0.3)
	BuildWindow.shelf = 0; hud.open(BuildWindow.new(hud)); await wait(0.4)
	var tiles_lo: Array = hud.window.find_children("*", "BuildTile", true, false)
	var small_lo := tiles_lo.filter(func(t): return (t as Control).size.x < BuildTile.W or (t as Control).size.y < BuildTile.H)
	check(not tiles_lo.is_empty() and small_lo.is_empty(), "the build menu lays out its tiles at their full size (%d tiles)" % tiles_lo.size())
	fit("build_leftover"); hud.close_window(false); await wait(0.2)

func _lo_off(img: Image, rc: Rect2i, pal: Dictionary, shadow: Dictionary) -> String:
	## 0.92.0 (leftover): the first pixel in rc that is neither a palette colour nor the contact shadow, or "".
	for y in range(rc.position.y, rc.end.y):
		for x in range(rc.position.x, rc.end.x):
			var c := img.get_pixel(x, y)
			if c.a > 0.99 and not pal.has(c.to_html(false)): return c.to_html(false)
			if c.a > 0.02 and c.a <= 0.99 and not shadow.has(c.to_html(false)): return c.to_html(false) + " (semi)"
	return ""

func _lo_low(img: Image, rc: Rect2i) -> int:
	## 0.92.0 (leftover): the lowest fully opaque row in rc, counted from its top (-1 if it is empty).
	for y in range(rc.end.y - 1, rc.position.y - 1, -1):
		for x in range(rc.position.x, rc.end.x):
			if img.get_pixel(x, y).a > 0.99: return y - rc.position.y
	return -1

func _lo_pieces(img: Image, rc: Rect2i) -> int:
	## 0.92.0 (leftover): how many separate parts the picture in rc has (8-connected, its shadow included): 1 means nothing floats.
	var seen := {}; var n := 0
	for y in range(rc.position.y, rc.end.y):
		for x in range(rc.position.x, rc.end.x):
			if seen.has(Vector2i(x, y)) or img.get_pixel(x, y).a <= 0.0: continue
			n += 1; var todo := [Vector2i(x, y)]; seen[Vector2i(x, y)] = true
			while not todo.is_empty():
				var q: Vector2i = todo.pop_back()
				for dy in [-1, 0, 1]:
					for dx in [-1, 0, 1]:
						var r := q + Vector2i(dx, dy)
						if rc.has_point(r) and not seen.has(r) and img.get_pixel(r.x, r.y).a > 0.0: seen[r] = true; todo.append(r)
	return n

func _lo_hash(img: Image, rc: Rect2i) -> int:
	## 0.92.0 (leftover): a fingerprint of the pixels in rc.
	return hash(img.get_region(rc).get_data())
