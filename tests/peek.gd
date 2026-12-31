extends Node
## Quick looks at the new screens.  xvfb-run ... godot --path . -- --peek [--only=a,b]
var main; var n := 0
var PEEK: String = OS.get_environment("PEEK_DIR") if OS.get_environment("PEEK_DIR") != "" else "/tmp/peek"      # where screenshots go: set PEEK_DIR to keep two runs apart
func shot(name: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png((PEEK + "/%s.png") % name)
func wait(t: float) -> void: await get_tree().create_timer(t, true, false, true).timeout
func _key(action: String) -> InputEventAction:
	var e := InputEventAction.new(); e.action = action; e.pressed = true; return e

func _all(n: Node) -> Array:
	var out := [n]
	for c in n.get_children(): out.append_array(_all(c))
	return out

class AuditSheet extends Control:
	var cards := []
	func _draw() -> void:
		draw_rect(Rect2(Vector2.ZERO, size), Color("2a2430"))
		for i in cards.size():
			var win := Rect2((i % 12) * 128 + 2, (i / 12) * 104 + 2, 124, 100); CardArt.paint(self, cards[i], win, 0.0)
			draw_string(ThemeDB.fallback_font, win.position + Vector2(2, 9), String(DB.species[cards[i].sp].name), HORIZONTAL_ALIGNMENT_LEFT, -1, 8, Color(1, 1, 1, 0.9))
			if CardArt.fault(cards[i], win) != "": draw_rect(win, Color(1, 0.2, 0.2), false, 2.0)

func _size(name: String, wn) -> void:
	var r: Rect2 = wn.get_global_rect(); print("SIZE %s %s%s" % [name, str(r), "  SPILL" if (r.position.y < -0.5 or r.end.y > 360.5 or r.position.x < -0.5 or r.end.x > 640.5) else ""])
	var in_sp: Array = UIKit.spills(wn)
	if not in_sp.is_empty(): print("TEXT SPILL %s: %s" % [name, "; ".join(in_sp.slice(0, 6))])
func rich_bag() -> void:
	G.state.gold = 9999999
	for k in DB.ITEM_ORDER: G.state.items[k] = 999
func only_has(k: String) -> bool:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--only="): return k in a.split("=")[1].split(",")
	return false
func want(k: String) -> bool:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--only="): return k in a.split("=")[1].split(",")
	return true
func _ready() -> void:
	G.ask_class = false; G.all_week = true                          # 1.1.0: no class unless a test picks one; 2.1.0: nor weekends
	main = get_parent(); DirAccess.make_dir_recursive_absolute(PEEK)
	G.new_game("Larkspur", "meadow", 4242, 9)
	for k0 in G.OLD_KIT: G.state.items[k0] = int(G.OLD_KIT[k0])      # these runs were written for a shop that started with some stock
	main.start_game(true)
	while main.world == null or main.world.player == null: await get_tree().process_frame
	var w = main.world; var hud = main.hud; var p = w.player
	if OS.get_cmdline_user_args().has("--only=isles"):                  # every island's chart, and where its named places fell
		var t0i := Time.get_ticks_msec(); w.generate(int(G.state.seed)); print("ISLES generate ms ", Time.get_ticks_msec() - t0i)
		var out := {}
		for nm in (DB.BIOMES + ["city", "arena", "vault"]):
			var img: Image = w.isle_map(nm).get_image(); img.save_png((PEEK + "/isle_%s.png") % nm); var r: Rect2i = w.isle_rect(nm); var pts := []
			for q in w.pois:
				if w.isle_at(Vector2(q.tx, q.ty) * 16.0) == nm: pts.append([q.kind, (q.tx - r.position.x) / 2, (q.ty - r.position.y) / 2, String(q.get("name", ""))])
			var cc: Vector2i = w.centers[nm]; out[nm] = {"pts": pts, "c": [(cc.x - r.position.x) / 2, (cc.y - r.position.y) / 2], "w": r.size.x / 2}
		var fo := FileAccess.open(PEEK + "/isles.json", FileAccess.WRITE); fo.store_string(JSON.stringify(out)); fo.close()
		w.map_tex.get_image().save_png(PEEK + "/chart.png")
		var tw := Time.get_ticks_msec()
		w._build_map()
		print("ISLES walkable ms ", Time.get_ticks_msec() - tw)
		if OS.get_cmdline_user_args().has("--walk"):
			for bi in DB.BIOMES:                                            # walk from the mooring: everything on the island must be reachable on foot
				var r: Rect2i = w.isle_rect(bi); var sw := r.size.x; var mark := PackedByteArray(); mark.resize(sw * sw); var land_n := 0; var got_n := 0
				for y in range(r.position.y, r.end.y, 16):
					for x in range(r.position.x, r.end.x, 16): w._need(x, y)
				var st: Vector2i = w.dock_tile(bi) + Vector2i(1, 4); var queue := PackedInt32Array([(st.y - r.position.y) * sw + st.x - r.position.x]); mark[queue[0]] = 1; var head := 0
				while head < queue.size():
					var cur := queue[head]; head += 1; var cx := cur % sw; var cy := cur / sw
					for d4 in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
						var nx: int = cx + d4.x; var ny: int = cy + d4.y
						if nx < 0 or ny < 0 or nx >= sw or ny >= sw or mark[ny * sw + nx] != 0: continue
						if w.solid[(ny + r.position.y) * World.N + nx + r.position.x] & 5 != 0: continue
						mark[ny * sw + nx] = 1; queue.append(ny * sw + nx)
				for y in sw:
					for x in sw:
						if w.solid[(y + r.position.y) * World.N + x + r.position.x] & 1 == 0:
							land_n += 1
							if mark[y * sw + x] == 1: got_n += 1
				var lost := []
				for q in w.pois:
					if q.biome != bi or w.isle_at(Vector2(q.tx, q.ty) * 16.0) != bi: continue
					var hit := false
					for dy in range(-3, 4):
						for dx in range(-3, 4):
							var mx: int = q.tx + dx - r.position.x; var my: int = q.ty + dy - r.position.y
							if mx >= 0 and my >= 0 and mx < sw and my < sw and mark[my * sw + mx] == 1: hit = true
					if not hit: lost.append("%s %s" % [q.kind, String(q.get("name", ""))])
				print("ISLES ", bi, " land ", land_n, " walkable ", got_n, " (", snappedf(100.0 * got_n / maxf(1.0, land_n), 0.1), "%)  cut off: ", lost)
		get_tree().quit(); return
	if OS.get_cmdline_user_args().has("--only=foes"):                   # the islands' folk on the new figure, beside the tamer
		w.leave(); w.arrive("meadow"); p.iframes = 99999.0; await wait(0.5); w.spawn_t = 9999.0
		for c in w.creatures:
			if is_instance_valid(c): c.queue_free()
		var fi := 0
		for fid in ["foe_poacher", "foe_snarer", "foe_poacher_captain", "foe_goblin", "foe_troll", "foe_deckhand", "foe_rotter", "foe_khan", "foe_warlord", "foe_cultist"]:
			var fc = w.spawn_creature(G.make_inst(fid, 1, 1.0), p.position + Vector2(-110 + (fi % 5) * 52, -46 + (fi / 5) * 76)); fc.set_physics_process(false); fc._frame(0 if fi % 2 == 0 else 11); fi += 1
		await wait(0.8); await shot("foes"); print("FOESPOS ", (w.get_viewport().get_canvas_transform() * p.position) * 2.0)
		get_tree().quit(); return
	if OS.get_cmdline_user_args().has("--only=inside"):                 # the bigger shop, the city's shops from inside, the stock chooser and the colour inking
		await wait(1.0); await shot("in_shop")
		w.leave(); await wait(0.8); await shot("in_street")
		for hid in ["tavern", "apoth", "smith", "exchange"]:
			var th0: Array = w.town.things.filter(func(t): return t.get("town_shop", "") == hid)
			th0[0].cb.call(); await wait(0.7); await shot("in_" + hid); w.leave(); await wait(0.4)
		w.enter_shop(false); await wait(0.3)
		G.add_made("paper", 4); G.add_made("paper", 3); G.add_made("ink_c", 6); G.add_made("ink_m", 5); G.add_made("ink_y", 9); G.add_made("ink_k", 30); G.state.packs = [{"b": "meadow", "g": 2}, {"b": "meadow", "g": 2}, {"b": "meadow", "g": 3}, {"b": "meadow", "g": 2}]
		Kit.cards("meadow", 2, 3); Kit.cards("meadow", 3, 1); G.proof_first(G.proofs()[2])
		var press9 := {"uid": G.uid(), "type": "card_press", "lvl": 1, "fit": [], "x": w.back_rect().position.x + 3, "y": w.back_rect().position.y + 2, "rot": 0}; G.state.buildings.append(press9)
		hud.open_building(press9); await wait(0.5); await shot("in_press"); print("INSIDE press window ", hud.window.get_global_rect()); hud.close_window(false)
		for k9 in DB.Q_ITEMS: G.state.items[k9] = 2000
		for i9 in 6: G.state.packs.append({"b": "meadow", "g": 1 + i9 % 3})
		for sp9 in DB.species:                                           # a proof that takes all four inks, at the head of the queue
			var mix9: Array = DB.species[sp9].cmyk
			if int(mix9[0]) > 0 and int(mix9[1]) > 0 and int(mix9[2]) > 0 and int(mix9[3]) > 0: G.proofs()[0].c.sp = sp9; break
		Kit.cards("meadow", 1, 2); Kit.cards("meadow", 2, 2); Kit.cards("meadow", 3, 2); G.add_essence("meadow", 1); G.deposit_essence(); G.add_essence("meadow", 2); G.deposit_essence(); G.add_essence("crystal", 3); G.deposit_essence()
		hud.open_building(press9); await wait(0.5); await shot("in_press_full"); print("INSIDE press window, full ", hud.window.get_global_rect()); hud.close_window(false)
		G.add_made("paper", 5); G.add_made("paper", 6); G.add_made("ink_k", 8); G.add_made("ink_c", 4)
		var jb: Dictionary = Jobs.print_run(press9); print("INSIDE inks ", jb.opts.inks, " uses ", jb.uses)
		hud.open(WorkWindow.new(hud, press9, jb)); await wait(0.4); var g9 = hud.window.game
		for wi in g9.inks.size():
			if wi == g9.inks.size() - 1: break
			g9.at(g9.well(wi).get_center()); g9.tick(0.016)
			for band_y in ([21.0, 63.0] if wi == 0 else [21.0]):
				for cx in 10: g9.at(g9.PLATE.position + Vector2(7 + cx * 14, band_y)); g9.tick(0.016)
		g9.at(g9.PLATE.position + Vector2(60, 50)); g9.tick(0.016); await wait(0.3); await shot("in_inking")
		for wi in g9.inks.size():                                         # the rest, with the last colour rolled far too thick
			for rep in (3 if wi == g9.inks.size() - 1 else 1):
				for band_y in [21.0, 63.0]:
					g9.at(g9.well(wi).get_center()); g9.tick(0.016)
					for cx in 10: g9.at(g9.PLATE.position + Vector2(7 + cx * 14, band_y)); g9.tick(0.016)
		g9.at(g9.wipe_at(g9.inks.size() - 1).get_center()); g9.tick(0.016); await wait(0.3); await shot("in_blot")
		hud.close_window(false); w.leave(); await wait(0.5)
		for lv9 in [3, 6]:
			G.state.hall_level = lv9; w.town.refresh_facade(); p.position = w.shop_door() + Vector2(0, 30); await wait(0.7); await shot("in_front%d" % lv9)
		get_tree().quit(); return
	if OS.get_cmdline_user_args().has("--only=blimpsize"):
		var ord9: Array = G.isle_order(); G.state["routes"] = []
		for ob9 in ord9: G.town(ob9)["found"] = ob9 == ord9[0]
		for k9 in ord9.size(): hud.open_blimp(); await wait(0.2); hud.window.sel = String(ord9[k9]); hud.window.rebuild(); await wait(0.2); _size("blimp_" + String(ord9[k9]), hud.window); if k9 == 1: await shot("blimp_locked")
		for nm9 in ["home", "arena", "vault"]: hud.window.sel = nm9; hud.window.rebuild(); await wait(0.2); _size("blimp_" + nm9, hud.window)
		get_tree().quit(); return
	if OS.get_cmdline_user_args().has("--only=display"):                # the display settings, and the game at other zooms and UI sizes
		var keep_d: Dictionary = G.settings.duplicate(true)
		for a_d in OS.get_cmdline_user_args():
			if a_d.begins_with("--res="): var p_d := a_d.substr(6).split("x"); G.settings.res = [int(p_d[0]), int(p_d[1])]
		G.settings.sharp = not OS.get_cmdline_user_args().has("--fill"); G.save_settings(); await wait(0.6); print("DISPLAY window ", get_window().size, " pixel scale ", G.pixel_scale(), " ui steps ", G.scale_steps(0.5, 1.0), " zoom steps ", G.scale_steps(0.66, 2.0))
		await shot("d_shop_start"); main.world.leave(); await wait(1.0); await shot("d_street_100")
		G.settings.ui = 0.5; G.save_settings(); await wait(0.4); print("DISPLAY ui ", G.ui_scale()); await shot("d_street_ui_small")
		G.toast.emit("A test message for the corner", "star"); G.tip("peek_d", "A tip, to see where it sits at this size."); await wait(1.2); await shot("d_street_ui_small_toast")
		hud.open_building(G.state.buildings[0]); await wait(0.5); await shot("d_window_ui_small"); hud.close_window(false)
		hud.open_pause(); await wait(0.3); await shot("d_pause_ui_small")
		for bt_d in hud.window.find_children("*", "Button", true, false):
			if bt_d.text == "Settings": bt_d.pressed.emit(); break
		await wait(0.4); hud.window.reset_size(); await wait(0.1); print("SIZE pause_settings ", hud.window.size, " SPILL" if hud.window.size.y > 360.0 or hud.window.size.x > 640.0 else ""); await shot("d_pause_settings"); hud.close_window(false)
		G.settings.ui = 1.0; G.settings.zoom = 0.66; G.save_settings(); await wait(0.6); print("DISPLAY zoom ", G.view_zoom()); await shot("d_street_zoom_out")
		main.world.enter_shop(); await wait(2.0); await shot("d_shop_zoom_out")
		G.settings.zoom = 1.5; G.save_settings(); await wait(0.6); print("DISPLAY zoom ", G.view_zoom()); await shot("d_shop_zoom_in")
		G.settings.zoom = 1.0; G.save_settings(); await wait(0.6); await shot("d_shop_zoom_100")
		main.show_title(); await wait(0.8); var tt_d = main.title; tt_d._settings(); await wait(0.5); await shot("d_settings_display"); print("SIZE title_settings_display ", tt_d.panel_holder.get_child(0).size)
		G.settings.ui = 0.5; G.save_settings(); await wait(0.4); for sp_d in tt_d.panel_holder.find_children("*", "SettingsPanel", true, false): sp_d._fill()
		await wait(0.3); await shot("d_settings_display_ui_small")
		for key_d in keep_d: G.settings[key_d] = keep_d[key_d]
		G.settings.ui = 1.0; G.settings.zoom = 1.0; G.settings.sharp = true; G.settings.mode = 0; G.settings.res = [1280, 720]; G.save_settings(); await wait(0.2)
		get_tree().quit(); return
	if OS.get_cmdline_user_args().has("--only=millrow"):                # the six properties on Mill Row, for sale and then at work; the crates by the shop door; the Deliveries post
		var w_m = main.world; w_m.leave(); await wait(1.0); var c_m: Vector2i = w_m.centers["city"]; G.state["time"] = 11.0 * 60.0 if false else G.state.time
		for bit_m in hud.bits: bit_m.modulate.a = 0.0
		hud.quest_panel.modulate.a = 0.0
		w_m.player.position = Vector2((c_m.x - 22) * 16.0, (c_m.y + 22) * 16.0); await wait(1.6); await shot("mr_west_for_sale"); print("PROMPT ", w_m.town.nearest().get("text", "none"))
		G.state.hall_level = 5; G.state.gold = 900000
		for pr_m in [["tannery", "paper"], ["shed", "ink"], ["barn", ""], ["store", "print"], ["yard", "pack"]]:
			print("BUY ", pr_m[0], " ", G.buy_lot(String(pr_m[0])), " ", (G.set_works(String(pr_m[0]), String(pr_m[1])) if String(pr_m[1]) != "" else "left empty"))
		await wait(0.8); await shot("mr_west_owned"); print("PROMPT ", w_m.town.nearest().get("text", "none"))
		w_m.player.position = Vector2((c_m.x + 24) * 16.0, (c_m.y + 22) * 16.0); await wait(1.6); await shot("mr_east_owned"); print("PROMPT ", w_m.town.nearest().get("text", "none"))
		for i_m in 5: G.crates().append({"what": "paper", "n": 30, "q": 1, "from": "The Old Tannery"})
		w_m.player.position = w_m.shop_door() + Vector2(30, 22); await wait(1.2); await shot("mr_crates_at_door"); print("PROMPT ", w_m.town.nearest().get("text", "none"))
		G.add_hands(2); G.set_post(G.state.crew[1], "dock"); print("POSTS ", G.posts().map(func(p_m): return p_m.name), " dock ", G.post_name("dock"))
		for bit_m in hud.bits: bit_m.modulate.a = 1.0
		hud.open(StaffWindow.new(hud)); await wait(0.5); await shot("mr_staff_deliveries"); _size("staff_deliveries", hud.window); hud.close_window(false)
		G.state.items["paper"] = 0; var un_m: int = G.dock_step(G.dock_time() * 2.0 + 0.1); print("DOCK carried in ", un_m, " left ", G.crates().size()); await wait(0.6)
		OpsWindow.tab = "Deliveries"; hud.open(OpsWindow.new(hud)); await wait(0.4); await shot("mr_deliveries"); _size("ops_deliveries_dock", hud.window); hud.close_window(false); OpsWindow.tab = "Properties"
		hud.open_menu("Map"); await wait(0.5); await shot("mr_map"); hud.close_window(false)
		for bit_m in hud.bits: bit_m.modulate.a = 0.0
		# carrying: the owner with a crate, then the porter on the street
		for h_m in G.state.crew: h_m.post = "counter" if h_m == G.state.crew[0] else ""
		G.state.items["paper"] = 0; w_m.player.position = w_m.town.crate_spot() + Vector2(13, 6); await wait(0.5); print("PROMPT ", w_m.town.nearest().get("text", "none")); w_m.town.pick_crate(); await wait(0.4)
		w_m.player.position = w_m.shop_door() + Vector2(6, 10); await wait(0.5); print("PROMPT ", w_m.town.nearest().get("text", "none")); await shot("mr_carrying"); w_m.town.put_crate(); await wait(0.3); print("CARRIED IN, paper ", G.count("paper"), " crates ", G.crates().size())
		G.set_post(G.state.crew[1], "dock"); w_m.player.position = w_m.shop_door() + Vector2(-30, 26); G._dock_t = G.dock_time() * 0.72; await wait(0.35); await shot("mr_porter"); print("PORTER ", w_m.town.porter != null, " phase ", G.dock_phase())
		w_m.enter_shop(); await wait(1.0); G.state.items["paper"] = 0
		for i_m in 3: G.crates().append({"what": "paper", "n": 30, "q": 1, "from": "The Old Tannery"})
		for k_m in 26: G._dock_t = G.dock_time() * 0.75; await wait(0.1)
		await shot("mr_lugging_inside"); G.crates().clear(); w_m.leave(); await wait(0.8)
		# inside each kind of works, new and fully upgraded
		for pr_m in [["tannery", 1], ["shed", 3], ["store", 5], ["yard", 5], ["barn", 1]]:
			G.lot(String(pr_m[0]))["lvl"] = int(pr_m[1]); var ln_m: Dictionary = w_m.town.lot_nodes[String(pr_m[0])]
			w_m.player.position = ln_m.door + Vector2(0, 6); await wait(0.4); print("PROMPT ", w_m.town.nearest().get("text", "none")); w_m.town.nearest().cb.call(); await wait(1.3)
			print("INSIDE ", w_m.in_house(), " name ", w_m.zone_name(w_m.player.position), " prompt ", w_m.town.nearest().get("text", "none")); await shot("mr_inside_" + String(pr_m[0])); w_m.leave(); await wait(0.8)
		get_tree().quit(); return
	if OS.get_cmdline_user_args().has("--only=stations"):               # the seven newer shop floor fixtures, standing in a grown shop, and each one's window
		G.state.hall_level = 5; main.world.rebuild_shop(); await wait(0.8); var w_s = main.world; var fr_s: Rect2i = w_s.shop_rect(); G.state.gold = 50000
		for k_s in DB.ITEM_ORDER: G.state.items[k_s] = 400
		var n_s := 0; print("FLOOR ", fr_s)
		for t_s in ["bargain_bin", "singles_binder", "snack_bar", "deck_table", "trade_counter", "preorder_desk", "vending_machine"]:
			var put_s := false; var at_s := Vector2i(fr_s.position.x + fr_s.size.x / 2 - 5 + (n_s % 4) * 5, fr_s.position.y + 6 + (n_s / 4) * 4); n_s += 1
			for dx_s in [0, 1, -1, 2, -2]:
				if not put_s and w_s.town.can_place(t_s, at_s + Vector2i(dx_s, 0)) == "": put_s = w_s.town.place_at(t_s, at_s + Vector2i(dx_s, 0))
			print("PLACED ", t_s, " ", put_s, " ", at_s)
		for i in 14: G.state.cards.append({"uid": G.uid(), "sp": DB.by_biome["meadow"][i % 4], "v": i % 2, "mods": [], "lvl": 1, "grade": "essence", "gen": 0, "stall": false, "show": false, "bond": 0, "bonus": 1.0, "mint": false, "art": i})
		G.state["boosters"] = [40, 55, 90, 120].map(func(v): return {"uid": G.uid(), "v": v}); G.state["feature"] = "nature"; G.bin_fill(); G.state["rep"] = 400
		main.world.player.position = Vector2((fr_s.position.x + fr_s.size.x / 2.0) * 16.0, (fr_s.position.y + 9.0) * 16.0); for bit_s in hud.bits: bit_s.modulate.a = 0.0
		hud.quest_panel.modulate.a = 0.0; await wait(1.5); await shot("st_floor")
		for b in G.state.buildings:
			if b.type in ["bargain_bin", "singles_binder", "snack_bar", "deck_table", "trade_counter", "preorder_desk", "vending_machine"]:
				if b.type == "singles_binder": G.case_fill(b, "cheap")
				hud.open_building(b); await wait(0.45); await shot("st_" + b.type); _size("st_" + b.type, hud.window); hud.close_window(false)
		get_tree().quit(); return
	if OS.get_cmdline_user_args().has("--only=title"):                  # the title screen and what opens from it
		main.show_title(); await wait(0.8); await shot("title_menu"); var tt = main.title
		tt._new_game(); await wait(0.4); await shot("title_new"); tt._menu(); await wait(0.1)
		tt._together(); await wait(0.4); await shot("title_together"); tt._menu(); await wait(0.1)
		tt._look_step("Larkspur", "meadow", 1, 0); await wait(0.5); await shot("title_look"); print("SIZE title_look ", tt.panel_holder.get_child(0).size); tt._menu(); await wait(0.1)
		tt._mark_step("Larkspur", "meadow", 1, 0); await wait(0.5); await shot("title_logo"); print("SIZE title_logo ", tt.panel_holder.get_child(0).size); tt._menu(); await wait(0.1)
		tt._settings(); await wait(0.4); await shot("title_settings"); print("SIZE title_settings ", tt.panel_holder.get_child(0).size)
		for sp9 in tt.panel_holder.find_children("*", "SettingsPanel", true, false):
			for tb9 in ["Sound & effects", "Combat", "Controls"]: sp9.tab = tb9; sp9._fill(); await wait(0.3); await shot("title_settings_" + tb9.to_lower().replace(" & ", "_")); print("SIZE title_settings_%s " % tb9, tt.panel_holder.get_child(0).size)
		tt._menu(); await wait(0.1)
		if tt.has_method("_load_panel"): tt._load_panel(); await wait(0.4); await shot("title_load")
		get_tree().quit(); return
	if OS.get_cmdline_user_args().has("--only=tools"):                  # the six benches as they are with better tools fitted, each part-way through
		var tb := {"uid": -77, "type": "paper_mill", "lvl": 4}
		var some: Array = []
		for sp8 in ["dew_slime", "meadow_hopper", "bramble_hen"]: some.append(G.make_inst(sp8, 1, 1.0))
		var open_t := func(kind: String, o: Dictionary, title: String):
			hud.close_window(false); hud.open(WorkWindow.new(hud, tb, {"title": title, "game": kind, "uses": {"wood": 1}, "makes": {"stone": 1}, "opts": o}))
		open_t.call("sheet", {}, "Paper Vat"); await wait(0.5); await shot("tool_sheet_0"); var g = hud.window.game
		g.down(g.knob()); for i in 50: g.at(g.knob() + Vector2(0, 30)); g.tick(0.016)
		await wait(0.1); await shot("tool_sheet_1"); g.up(); for i in 60: g.tick(0.016)
		await wait(0.1); await shot("tool_sheet_2")
		open_t.call("stir", {}, "Ink Mill"); await wait(0.5); g = hud.window.game; await shot("tool_stir_0")
		g.down(g.handle()); for i in 150: g.at(g.HUB + Vector2.RIGHT.rotated(-0.9 + i * 0.13) * 34.0); g.tick(0.016)
		await wait(0.1); await shot("tool_stir_1"); g.up(); g.down(g.TAP + Vector2(0, -8)); g.up(); for i in 20: g.tick(0.016)
		await wait(0.05); await shot("tool_stir_2")
		open_t.call("press", {"cards": some, "inks": ["ink_c", "ink_y", "ink_k"]}, "Card Press"); await wait(0.5); g = hud.window.game; await shot("tool_press_0")
		g.down(g.STACK.get_center()); for i in 40: g.at(g.BOARD.get_center() + Vector2(12, 6)); g.tick(0.016)
		g.up(); for i in 30: g.tick(0.016)
		await wait(0.1); await shot("tool_press_1")
		g.down(Vector2(g.LEVER_X, g.REST)); for i in 22: g.at(Vector2(g.LEVER_X, g.REST + i * 2.0)); g.tick(0.016)
		await wait(0.02); await shot("tool_press_2")
		for i in 24: g.at(Vector2(g.LEVER_X, g.REST + 44 + i * 2.0)); g.tick(0.016)
		await wait(0.02); await shot("tool_press_3")
		for i in 40: g.at(Vector2(g.LEVER_X, g.REST + 92 + i * 1.6)); g.tick(0.016)
		g.up(); for i in 50: g.tick(0.016)
		await wait(0.1); await shot("tool_press_4")
		open_t.call("cut", {"stuff": "cards", "cards": some}, "Cutting Table"); await wait(0.5); g = hud.window.game; await shot("tool_cut_0")
		g.down(g.sheet_rect().get_center()); for i in 30: g.at(g.sheet_rect().get_center() + Vector2(6, 0)); g.tick(0.016)
		g.up(); await wait(0.1); await shot("tool_cut_1")
		g.down(g.handle()); for i in 12: g.at(g.PIV + Vector2.RIGHT.rotated(lerpf(g.UP, 0.0, (i + 1) / 20.0)) * g.LEN); g.tick(0.016)
		await wait(0.02); await shot("tool_cut_2")
		for i in 10: g.at(g.PIV + Vector2.RIGHT.rotated(lerpf(g.UP, 0.0, (i + 12) / 20.0)) * g.LEN); g.tick(0.016)
		for i in 8: g.tick(0.016)
		await wait(0.02); await shot("tool_cut_3"); g.up()
		open_t.call("cut", {"stuff": "leather"}, "Binder Bench"); await wait(0.5); await shot("tool_cut_4")
		open_t.call("pour", {"pours": 3, "colours": [Color("6ac06a"), Color("8a5ad0"), Color("d05a6a")]}, "Alchemy Bench"); await wait(0.5); g = hud.window.game; await shot("tool_pour_0")
		g.down(g.knob()); for i in 20: g.at(g.knob() + Vector2(0, 20)); g.tick(0.016)
		await wait(0.02); await shot("tool_pour_1"); g.up(); for i in 8: g.tick(0.016)
		await wait(0.02); await shot("tool_pour_2")
		open_t.call("crimp", {}, "Pack Sealer"); await wait(0.5); g = hud.window.game
		while g.seam_x(0) < g.JX - 40.0: g.tick(0.016)
		await wait(0.02); await shot("tool_crimp_0")
		while g.seam_x(0) < g.JX - 1.0: g.tick(0.016)
		g.down(Vector2(100, 100)); g.up(); await wait(0.02); await shot("tool_crimp_1")
		while g.seam_x(1) < g.JX - 30.0: g.tick(0.016)
		await wait(0.02); await shot("tool_crimp_2")
		get_tree().quit(); return
	if OS.get_cmdline_user_args().has("--only=together"):               # the Play Together screen, and the Esc menu while hosting
		var cl2 := CanvasLayer.new(); cl2.layer = 120; main.add_child(cl2); var ti2 = load("res://src/title.gd").new(); ti2.main = main; cl2.add_child(ti2); await wait(0.4); ti2._together(); await wait(0.5); await shot("together_title")
		cl2.queue_free(); await wait(0.2); Net.host_start(); await wait(0.2); hud.open_pause(); await wait(0.4); await shot("together_pause"); hud.close_window()
		get_tree().quit(); return
	if OS.get_cmdline_user_args().has("--only=look3"):                  # 0.92.11: the creator's three pages, with picture tiles for hair, beards, hats and faces
		var cl3 := CanvasLayer.new(); cl3.layer = 120; main.add_child(cl3); var bg3 := ColorRect.new(); bg3.color = Color("2a2030"); bg3.size = Vector2(640, 360); cl3.add_child(bg3)
		var cc3 := CenterContainer.new(); cc3.size = Vector2(640, 360); cc3.theme = DB.theme; cl3.add_child(cc3)
		var pn3 := PanelContainer.new(); pn3.custom_minimum_size = Vector2(520, 0); cc3.add_child(pn3); var vv3 := UIKit.vbox(4); pn3.add_child(vv3)
		var hh3 := UIKit.hbox(); vv3.add_child(hh3); hh3.add_child(UIKit.label("Larkspur: create your character", "Title")); hh3.add_child(UIKit.spacer()); hh3.add_child(UIKit.button("Back", func(): pass))
		var ed3 := LookEditor.new({"hair": "wavy", "hair_col": "hair_black", "skin": "skin_4", "eyes": "lashes", "marks": "freckles", "eyewear": "glasses"}); vv3.add_child(ed3)
		var ft3 := UIKit.hbox(6); vv3.add_child(ft3); ft3.add_child(UIKit.label("Step 2 of 3", "Caption")); ft3.add_child(UIKit.spacer()); ft3.add_child(UIKit.button("Next: shop logo", func(): pass, "Primary"))
		for pg in ["body", "hair", "clothes"]:
			ed3.page = pg; ed3._rebuild(); await wait(0.6); await shot("look3_" + pg); _size("look3_" + pg, pn3)
		ed3.look = Looks.fix({"build": "a", "hair": "spiky", "beard": "chops", "hat": "beanie", "hair_col": "hair_blond", "eyewear": "shades"}); ed3.page = "hair"; ed3._rebuild(); await wait(0.6); await shot("look3_hair2"); _size("look3_hair2", pn3)
		ed3.page = "clothes"; ed3._rebuild(); await wait(0.6); await shot("look3_clothes2"); _size("look3_clothes2", pn3)
		cl3.queue_free(); await wait(0.2)
		var ed_m := LookEditor.new({}); ed_m.custom_minimum_size.x = 500; hud.root.add_child(ed_m); await wait(0.2); ed_m.size = Vector2(500, 0)
		for pg in ["body", "hair", "clothes"]:
			ed_m.page = pg; ed_m._rebuild(); await wait(0.3); ed_m.size = Vector2(500, 0); await wait(0.1); print("EDSIZE ", pg, " ", ed_m.size); await shot("look3_ed_" + pg)
		ed_m.queue_free()
		var crowd := []                                                     # a line of heroes in the shop, each a different look
		var looks9 := [{"hair": "afro", "hair_col": "hair_black", "skin": "skin_5", "beard": "goatee"}, {"build": "b", "hair": "buns", "hair_col": "cloth_pink", "outfit": "dress", "eyes": "lashes"},
			{"hair": "quiff", "beard": "moustache", "eyewear": "specs", "outfit": "coat"}, {"build": "b", "hair": "locs", "skin": "skin_6", "hair_col": "wood_dark", "eyewear": "shades"},
			{"hair": "receding", "beard": "long", "hair_col": "salt", "hat": "wizard", "outfit": "coat"}, {"build": "b", "hair": "pigtails", "hair_col": "hair_ginger", "marks": "freckles", "hat": "beret"},
			{"hair": "mullet", "beard": "stubble", "eyewear": "patch", "marks": "scar"}, {"build": "b", "hair": "spiky", "hair_col": "cloth_teal", "hat": "headscarf"}]
		for i in looks9.size():
			var fg := Looks.figure(looks9[i], [0, 0, 0], true); fg.position = p.position + Vector2(-70 + i * 20, 10); fg.z_index = 5; w.ents.add_child(fg); Looks.pose(fg, 17 + (i % 2)); crowd.append(fg)
		await wait(1.0); await shot("look3_crowd")
		for i in crowd.size(): Looks.pose(crowd[i], 0 if i % 2 == 0 else 34)
		await wait(0.3); await shot("look3_crowd_turned")
		get_tree().quit(); return
	if OS.get_cmdline_user_args().has("--only=look"):                   # the character creator, and the new people in the shop and the street
		var cl := CanvasLayer.new(); cl.layer = 120; main.add_child(cl); var bg := ColorRect.new(); bg.color = Color("2a2030"); bg.size = Vector2(640, 360); cl.add_child(bg)
		var cc := CenterContainer.new(); cc.size = Vector2(640, 360); cc.theme = DB.theme; cl.add_child(cc)
		for li in 2:
			UIKit.clear(cc); await wait(0.1)
			var pn := PanelContainer.new(); pn.custom_minimum_size = Vector2(520, 0); cc.add_child(pn); var vv := UIKit.vbox(4); pn.add_child(vv)
			var hh := UIKit.hbox(); vv.add_child(hh); hh.add_child(UIKit.label("Larkspur: create your character", "Title")); hh.add_child(UIKit.spacer()); hh.add_child(UIKit.button("Back", func(): pass))
			var ed := LookEditor.new({} if li == 0 else {"hair": "long", "beard": "none", "skin": "#c98a5c", "hair_col": "#1e1a22", "eye": "#3a8a5a", "shirt": "#f6f0e8", "coat": "#5a4a8a", "legs": "#2a2a32", "boot": "#6a4630", "scarf": "#e8b230"}); vv.add_child(ed)
			vv.add_child(UIKit.button("Next: shop logo", func(): pass, "GoldButton")); await wait(0.7); await shot("look_creator" if li == 0 else "look_creator2"); print("LOOK panel size ", pn.size)
			ed.page = "clothes"; ed.look.build = "b"; ed.look.outfit = "dress" if li == 0 else "coat"; ed.look.hat = "straw" if li == 0 else "none"; ed._rebuild(); await wait(0.5); await shot("look_clothes" if li == 0 else "look_clothes2"); print("LOOK panel size ", pn.size)
		cl.queue_free(); await wait(0.2)
		for li in 3:
			p.set_look([{"build": "b", "outfit": "tunic", "hat": "bandana", "hair": "braid"}, {"build": "b", "outfit": "dress", "hat": "straw", "hair": "long", "beard": "none", "skin": "#c98a5c", "hair_col": "#1e1a22", "eye": "#3a8a5a", "shirt": "#f6f0e8", "coat": "#5a4a8a", "legs": "#2a2a32", "boot": "#6a4630", "scarf": "#e8b230"}, {"hair": "messy", "beard": "full", "skin": "#fbe0c8", "hair_col": "#d8a040", "eye": "#3f6fb0", "shirt": "#3a6ab0", "coat": "#2a2a32", "legs": "#6a4630", "boot": "#2a2a32", "scarf": "#b8482a"}][li])
			var ai := 0
			for av in [Vector2(60, 30), Vector2(-60, 30), Vector2(8, 90), Vector2(40, -80)]:
				var sp0: Vector2 = w.get_viewport().get_canvas_transform() * p.position
				get_viewport().warp_mouse(sp0 + av * 2.0); var mm := InputEventMouseMotion.new(); mm.position = sp0 + av * 2.0; mm.global_position = mm.position; Input.parse_input_event(mm)
				await wait(1.5 if ai == 0 else 0.5); await shot("look_%d_%d" % [li, ai]); ai += 1; print("LOOKPOS ", (w.get_viewport().get_canvas_transform() * p.position) * 2.0)
		G.state.shop_open = true; await wait(14.0); await shot("look_shop"); w.leave(); await wait(1.0); await shot("look_street")
		get_tree().quit(); return
	if OS.get_cmdline_user_args().has("--only=stock"):                  # the stock hatch, what it says when you carry things, the stock window, and the Bag page
		G.bag_add("wood", 14); G.bag_add("woad", 6); G.bag_add("fiber", 9); G.bag_add("paper", 2); G.add_essence("meadow", 1); G.add_essence("meadow", 2); G.add("stone", 31); G.add("marigold", 12); G.add("ink_k", 5); G.add("food", 20)
		p.position = w.stock_spot() + Vector2(-4, 6); await wait(7.5); await shot("stock_hatch"); print("STOCK prompt: ", w.town.nearest().get("text", ""))
		hud.open(ShelfWindow.new(hud)); await wait(0.6); await shot("stock_window"); print("STOCK window ", hud.window.size, " spills ", UIKit.spills(hud.window)); hud.close_window()
		w.put_away(); await wait(0.5); await shot("stock_put"); print("STOCK prompt after: ", w.town.nearest().get("text", ""))
		hud.open(ShelfWindow.new(hud)); await wait(0.6); await shot("stock_window2"); print("STOCK window ", hud.window.size, " spills ", UIKit.spills(hud.window)); hud.close_window()
		G.bag_add("wood", 7); G.bag_add("madder", 3); hud.open_menu("Bag"); await wait(0.6); await shot("stock_bag"); print("STOCK bag ", hud.window.size, " spills ", UIKit.spills(hud.window))
		hud.window.bag_view = "stock"; hud.window.rebuild(); await wait(0.5); await shot("stock_bag2"); print("STOCK bag ", hud.window.size, " spills ", UIKit.spills(hud.window)); hud.close_window()
		hud.open_menu("Essence"); await wait(0.5); await shot("stock_essence"); print("STOCK essence ", hud.window.size, " spills ", UIKit.spills(hud.window)); hud.close_window()
		var bk_s: Rect2i = w.back_rect(); var press_b := {"uid": G.uid(), "type": "card_press", "lvl": 1, "fit": [], "x": bk_s.position.x + 3, "y": bk_s.position.y + 2, "tx": bk_s.position.x + 3, "ty": bk_s.position.y + 2, "rot": 0}; G.state.buildings.append(press_b)
		G.state.packs.clear(); G.state.items["paper"] = 0; G.bag_add("paper", 3)
		if press_b != null: G.add_essence("meadow", 1); hud.open_building(press_b); await wait(0.6); await shot("stock_press"); print("STOCK press ", hud.window.size, " spills ", UIKit.spills(hud.window)); hud.close_window()
		get_tree().quit(); return
	if only_has("start") and OS.get_cmdline_user_args().has("--only=start"):      # a brand new game: the bare back room and the first journal step
		await wait(1.0); await shot("start_front")
		var br: Rect2i = w.back_rect(); p.position = Vector2((br.position.x + br.size.x * 0.5) * 16.0, (br.position.y + br.size.y * 0.6) * 16.0); await wait(0.8); await shot("start_back")
		Input.action_press("build") if InputMap.has_action("build") else null; await wait(0.1)
		if InputMap.has_action("build"): Input.action_release("build")
		await wait(0.6); await shot("start_build")
		get_tree().quit(); return
	w._add_line()
	for bl0 in G.state.buildings:
		if DB.LINE.has(String(bl0.type)) and not w.town.nodes.has(int(bl0.uid)): w.town._add_node(bl0)
	G.state.gold = 5000
	for k in DB.ITEM_ORDER: G.state.items[k] = 200
	for i in 12:
		var inst := G.make_inst(G.roll_species(DB.BIOMES[i % 12]), 1, 4.0); G.make_card(inst)
		if i < 8: G.state.player.deck[i] = int(G.state.cards[-1].uid)
	await wait(1.0)
	if want("craft73"):                                                # 0.73.0: the four new benches, each caught mid-work, and the Crafting Table's page
		var sm = load("res://tests/smoke.gd").new(); sm.main = main
		for it in ([] if OS.get_cmdline_user_args().has("--pages") else [["smelter", "smelt", "Smelter"], ["tannery", "tan", "Tannery"], ["loom", "weave", "Loom"], ["craft_table", "forge", "Steel Sword"], ["craft_table", "forge", "Iron Vest"]]):
			var armor: bool = String(it[2]) == "Iron Vest"
			hud.open(WorkWindow.new(hud, {"type": String(it[0]), "lvl": 1, "uid": -1}, {"title": String(it[2]), "game": String(it[1]), "uses": {"ore": 2, "coal": 1} if it[1] == "smelt" else {"hide": 1}, "makes": {"ingot": 1} if it[1] == "smelt" else {}, "opts": {"kind": "armor" if armor else "blade"}, "can": func() -> bool: return true, "make": func(_g: int) -> String: return "it"})); await wait(0.3)
			var g: WorkGame = hud.window.game; var tag := "c73_%s%s" % [String(it[1]), "_armor" if armor else ""]
			await wait(0.1); await shot(tag + "_0")
			match String(it[1]):
				"smelt":                                               # 0.88.0: mid-pump, then mid-skim
					g.set_process(false); sm.smelt_pump(g, "good", 400); sm.smelt_stroke(g); g.set_process(true); await wait(0.05); await shot(tag + "_1")
					g.set_process(false); sm.smelt_pump(g, "good"); sm.smelt_skim(g, 90.0, 3); g.set_process(true); await wait(0.05); await shot(tag + "_2")
				"tan":
					var H: Rect2 = g.HIDE
					for iy in [0, 1]:
						var y: float = H.position.y + iy * 25.0 + 12.5; g.at(Vector2(H.position.x - 4.0, y)); g.down(Vector2(H.position.x - 4.0, y)); var x: float = H.position.x - 4.0
						while x < H.end.x - (60.0 if iy == 1 else -4.0): x += 3.0; g.at(Vector2(x, y)); g.tick(0.016)
						if iy == 0: g.up()
					await wait(0.05); await shot(tag + "_1"); g.up(); sm.play_tan(g, true); g.set_process(false)
					g.over = false; g.ending = -1.0; g.cords[3].done = false; g.cords[3].pull = 0.0; g.down(g._peg(g.cords[3])); g.at(g.cords[3].at + g.cords[3].dir * 40.0); g.queue_redraw()
					await wait(0.05); await shot(tag + "_2")
				"weave":
					g.down(g.sh); var x2: float = g.sh.x
					for i in 45: x2 += 3.0; g.at(Vector2(x2, g._lane_y(x2)))
					await wait(0.05); await shot(tag + "_1")
					for i in 80: x2 += 3.0; g.at(Vector2(x2, g._lane_y(x2)))
					g.up(); g.down(Vector2(196, g._beat_y())); g.at(Vector2(196, g._beat_y() + 70.0)); await wait(0.05); await shot(tag + "_2")
				"forge":                                                   # 0.88.0: the bench sets out its own steps now; the 0.88 driver works them
					g.set_process(false); sm.forge_step(g, true, 0.3); g.set_process(true); await wait(0.05); await shot(tag + "_1")
					g.set_process(false); sm.forge_step(g, true); sm.forge_step(g, true, 0.6); g.set_process(true); await wait(0.05); await shot(tag + "_2")
			hud.close_window(false)
		G.state.hall_level = 3; G.state.player.level = 20
		var tb := {"uid": 99020, "type": "craft_table", "lvl": 1, "x": 0, "y": 0, "on": true}; G.state.buildings.append(tb)
		BuildingWindow.craft_tab = "weapons"; hud.open_building(tb); await wait(0.3); await shot("c73_table_weapons")
		BuildingWindow.craft_tab = "armor"; hud.window.rebuild(); await wait(0.3); await shot("c73_table_armor"); hud.close_window(false)
		hud.open_shop("smith"); await wait(0.3); await shot("c73_smith"); hud.close_window(false)
		hud.open_shop("outfit"); await wait(0.3); await shot("c73_outfit"); hud.close_window(false)
		BuildingWindow.craft_tab = "tools"; hud.open_building(tb); await wait(0.3); await shot("c73_table_tools"); hud.close_window(false)
	if want("forge88"):                                                # 0.88.0: the Crafting Table's work for each kind of piece, every step at its start and partway through
		var sm8 = load("res://tests/smoke.gd").new(); sm8.main = main
		var only8 := ""
		for a8 in OS.get_cmdline_user_args():
			if a8.begins_with("--f88="): only8 = a8.split("=")[1]
		for c8 in [[{"kind": "blade", "type": "sword", "grade": 3}, "sword", true], [{"kind": "blade", "type": "greatsword", "grade": 5}, "greatsword", false], [{"kind": "blade", "type": "dagger", "grade": 2}, "dagger", false],
				[{"kind": "blade", "type": "crossbow", "grade": 4}, "crossbow", true], [{"kind": "armor", "slot": "body", "grade": 1}, "lea_body", true], [{"kind": "armor", "slot": "hands", "grade": 1}, "lea_hands", false],
				[{"kind": "armor", "slot": "feet", "grade": 1}, "lea_feet", false], [{"kind": "armor", "slot": "head", "grade": 1}, "lea_head", false], [{"kind": "armor", "slot": "head", "grade": 2}, "pl_head", true],
				[{"kind": "armor", "slot": "body", "grade": 4}, "pl_body", false], [{"kind": "armor", "slot": "hands", "grade": 3}, "pl_hands", false], [{"kind": "armor", "slot": "feet", "grade": 6}, "pl_feet", false],
				[{"kind": "armor", "slot": "charm", "grade": 1}, "charm1", true], [{"kind": "armor", "slot": "charm", "grade": 3}, "charm3", false], [{"kind": "armor", "slot": "charm", "grade": 6}, "charm6", false], [{"kind": "tool", "grade": 2}, "tool", true]]:
			if only8 != "" and not String(c8[1]) in only8.split(","): continue
			hud.open(WorkWindow.new(hud, {"type": "craft_table", "lvl": 1, "uid": -1}, {"title": "Making: " + String(c8[1]), "game": "forge", "uses": {"ingot": 4, "leather": 2}, "makes": {}, "opts": c8[0], "can": func() -> bool: return true, "make": func(_g: int) -> String: return "it"})); await wait(0.3)
			var g8: WorkGame = hud.window.game
			for i8 in 8:
				if g8.over or g8.ending >= 0.0: break
				var nm8 := "f88_%s_%d%s" % [String(c8[1]), g8.step, String(g8.sid)]
				if bool(c8[2]): g8.at(Vector2(380, 250)); await wait(0.15); await shot(nm8 + "_a")
				var two8: bool = String(g8.sid) in ["forge", "grind", "hilt", "string", "set"]
				g8.set_process(false); sm8.forge_step(g8, true, 0.3 if two8 else 0.6); g8.set_process(true); await wait(0.12); await shot(nm8 + "_b")
				if two8: g8.set_process(false); sm8.forge_step(g8, true, 0.7); g8.set_process(true); await wait(0.12); await shot(nm8 + "_c")
				g8.set_process(false); sm8.forge_step(g8, true); g8.pops.clear(); g8.set_process(true); await wait(0.05)
			await wait(0.5); await shot("f88_%s_done" % String(c8[1])); await wait(3.0); await shot("f88_%s_result" % String(c8[1])); hud.close_window(false)
	if want("up74"):                                                   # 0.74.0: upstairs: the middle room, a bedroom, the chest, and the stairs from below
		if not w.in_shop(): w.enter_shop()
		await wait(0.4); p.position = w.bed_spot(); await wait(0.5); await shot("up_0_stairs_below")
		w.use_stairs(); await wait(0.6); await shot("up_1_arrived")
		var ur: Rect2i = w.up_rect(); p.position = Vector2((ur.position.x + ur.size.x / 2.0) * 16, (ur.position.y + 4) * 16); await wait(0.6); await shot("up_2_middle")
		p.position = w.up_bed_spot(0) + Vector2(10, 14); await wait(0.6); await shot("up_3_bedroom")
		p.position = w.up_chest_spot(3); await wait(0.6); await shot("up_4_chest_prompt")
		G.bag_add("wood", 30); G.bag_add("ore", 12); G.bag_add("paper", 5); hud.open(ChestWindow.new(hud, 3)); await wait(0.3); G.chest_put(3, "wood", 10); await wait(0.3); await shot("up_5_chest"); hud.close_window(false)
	if only_has("mirror92"):                                           # 0.92.11: the mirror upstairs, its prompt, its window on each page, and the new look kept
		if not w.in_shop(): w.enter_shop()
		await wait(0.4); p.position = w.bed_spot(); await wait(0.3); w.use_stairs(); await wait(0.6)
		p.position = w.mirror_spot() + Vector2(40, 40); await wait(1.0); await shot("mirror_wall")
		p.position = w.mirror_spot(); await wait(1.2); await shot("mirror_prompt"); print("MIRROR prompt: ", w.town.nearest().get("text", ""))
		var mw = MirrorWindow.new(hud); hud.open(mw); await wait(0.6)
		for pg in ["body", "hair", "clothes"]:
			mw.ed.page = pg; mw.ed._rebuild(); await wait(0.5); await shot("mirror_" + pg); _size("mirror_" + pg, mw)
		mw.ed.look = Looks.fix({"hair": "afro", "hair_col": "hair_black", "skin": "skin_5", "beard": "goatee", "eyewear": "glasses", "outfit": "coat", "coat": "cloth_teal"}); mw.ed._rebuild(); await wait(0.3)
		mw.keep_look(); await wait(1.0); await shot("mirror_kept"); print("MIRROR kept: ", G.state.player.look.hair, " ", p.look.hair, " ", p.worn_spr.eyewear.visible)
	if want("bag75"):                                                  # 0.75.0: the slot bag, the stock window with gold, the HUD with carried gold
		if not w.in_shop(): w.enter_shop()
		G.state.player.bag = {"items": {"wood": 120, "ore": 14, "hide": 6, "berries": 33, "potion": 2, "dust": 4, "ingot": 7}, "packs": []}; G.state.player["purse"] = 370; G.changed.emit()
		await wait(0.4); hud.open_menu("Bag"); await wait(0.4); await shot("bag_0_slots"); hud.close_window(false)
		hud.open(ShelfWindow.new(hud)); await wait(0.4); await shot("bag_1_stock"); hud.close_window(false); await wait(0.2); await shot("bag_2_hud")
	if want("shop77"):                                                 # the shop menu, staff and operations, page by page
		if not w.in_shop(): w.enter_shop()
		G.state.hall_level = 3; G.state.gold = 60000
		for i in 4: G.hire()
		await wait(0.4)
		G.state.crew[0]["post"] = ""; G.state.crew[1]["post"] = ""; G.state["shop_open"] = false; G.state.time = floorf(float(G.state.time) / DB.DAY_LEN) * DB.DAY_LEN + DB.DAY_LEN * 0.5
		for t in ["Today", "Marketing", "Production", "Grow", "Projects"]:
			BuildingWindow.new(hud, w.town.counter()).free(); hud.open_shop_menu(); await wait(0.2); hud.window.hall_tab = t; hud.window.rebuild(); await wait(0.35); await shot("shop_" + t.to_lower().replace(" ", "_")); hud.close_window(false)
		hud.open(StaffWindow.new(hud)); await wait(0.35); await shot("shop_staff"); hud.close_window(false)
		hud.open(OpsWindow.new(hud)); await wait(0.35); await shot("shop_ops"); hud.close_window(false)
	if want("tier80"):                                                 # 0.80.0: the Smelter's recipes, the Loom's, and a machine whose next model wants steel
		if not w.in_shop(): w.enter_shop()
		G.state.gold = 60000; G.state.hall_level = 6
		for k in ["ore", "coal", "mithril_ore", "hide", "scalehide", "fiber", "silkweed", "ingot", "leather"]: G.state.items[k] = 12
		for t8 in [["smelter", "p80_smelter"], ["loom", "p80_loom"], ["tannery", "p80_tannery"]]:
			var st8 := {"uid": 99080 + t8[1].length(), "type": String(t8[0]), "lvl": 1, "x": 0, "y": 0, "on": true, "recipe": 1}; G.state.buildings.append(st8)
			hud.open_building(st8); await wait(0.35); await shot(String(t8[1])); hud.close_window(false); G.state.buildings.erase(st8)
		var pr8 := {"uid": 99088, "type": "card_press", "lvl": 2, "x": 0, "y": 0, "on": true, "fit": []}; G.state.buildings.append(pr8)
		hud.open_building(pr8); await wait(0.35); await shot("p80_press"); hud.close_window(false); G.state.buildings.erase(pr8)
		hud.open_menu("Bag"); await wait(0.25); hud.window.bag_view = "stock"; hud.window.bag_sel = "coal"; hud.window.rebuild(); await wait(0.35); await shot("p80_bag"); hud.close_window(false)
	if want("gather81"):                                               # 0.81.0: the Gathering Company on the Operations page, and the crates it sends
		G.state.gold = 60000; G.state["charts"] = [1]
		if not G.lot_owned("tannery"): G.buy_lot("tannery")
		G.lot("tannery")["kind"] = ""; await wait(0.2); hud.open(OpsWindow.new(hud)); await wait(0.35); await shot("g81_setup")
		G.set_works("tannery", "gather"); G.lot("tannery")["region"] = 1; hud.window.rebuild(); await wait(0.35); await shot("g81_company")
		G.ops()["crates"] = []; G.ops_tick(); hud.window.tab = "Deliveries"; hud.window.rebuild(); await wait(0.35); await shot("g81_crates"); hud.close_window(false)
	if want("food82"):                                                 # 0.82.0: a dish in the Bag, the kitchen's dishes, the food bar, and crops in the fields
		if not w.in_shop(): w.enter_shop()
		for k in ["dish1", "dish2", "dish3", "dish4", "wheat", "pumpkin", "coconut", "chili", "starfruit", "meat"]: G.state.items[k] = 6
		G.state.player["full"] = 0.0; G.eat(true, "dish2"); await wait(0.3)
		hud.open_menu("Bag"); await wait(0.25); hud.window.bag_view = "stock"; hud.window.bag_sel = "dish3"; hud.window.rebuild(); await wait(0.35); await shot("f82_bag"); hud.close_window(false)
		var kb8 := {"uid": 99182, "type": "kitchen", "lvl": 1, "x": 0, "y": 0, "on": true, "recipe": 8}; G.state.buildings.append(kb8)
		hud.open_building(kb8); await wait(0.35); await shot("f82_kitchen"); hud.close_window(false); G.state.buildings.erase(kb8)
		for zb in ["meadow", "steppe", "crystal"]:
			w.leave(); w.arrive(zb); p.iframes = 9999.0; var spot8 := Vector2.ZERO
			for i8 in w.prop_at: 
				var pr8: Dictionary = w.prop_at[i8]
				if String(pr8.id).begins_with("crop_") and spot8 == Vector2.ZERO: spot8 = Vector2(pr8.tx * 16 + 8, pr8.ty * 16 + 30)
			if spot8 != Vector2.ZERO: p.position = spot8
			w._limits(); w._update_chunks(true); w.cam.reset_smoothing(); await wait(0.8); await shot("f82_field_" + zb)
	if want("cardline88"):                                             # 0.88.0: Card Production on the Staff screen, the bin's Restock page, and the staff working the line
		if not w.in_shop(): w.enter_shop()
		await wait(0.3)
		if not G.has_building("card_press"):
			w._add_line()
			for bl in G.state.buildings:
				if DB.LINE.has(String(bl.type)) and not w.town.nodes.has(int(bl.uid)): w.town._add_node(bl)
		G.state.gold = 90000; G.state.time = DB.DAY_LEN * (float(G.state.day - 1) + 0.45)
		for k in ["fiber", "woad", "berries", "marigold", "soot"]: G.state.items[k] = 40
		G.state.items[String(DB.MEAL_ORDER[0])] = 20
		for i in 8: G.state.packs.append({"b": "meadow", "g": 1 + int(i == 3)})
		G.add_hands(3); G.fill_posts(); G.state.shop_open = false
		for i in 40: G.sim_buildings(5.0, 0)
		var lh: Array = G.line_hands(); print("CL88 posts ", G.state.crew.map(func(h): return [h.name, h.post, h.get("job", ""), G.line_doing(h)]), " fresh ", G.fresh_cards().size(), " status ", G.line_status())
		hud.open(StaffWindow.new(hud)); await wait(0.3)
		if not lh.is_empty(): hud.window.pick = lh[0]; hud.window.rebuild(); await wait(0.3)
		await shot("cl88_staff"); _size("staff", hud.window); hud.close_window(false)
		var hn = G.new_hand(); hn["post"] = ""; G.state.crew.append(hn); hud.open(StaffWindow.new(hud)); await wait(0.3); hud.window.pick = hn; hud.window.rebuild(); await wait(0.3); await shot("cl88_staff_idle"); _size("staff without a job", hud.window); hud.close_window(false); G.state.crew.erase(hn)
		G.set_restock("on", true); G.set_restock("r", [true, true, false, false, false]); G.set_restock("hi", 20)
		hud.open(TrayWindow.new(hud)); await wait(0.3); await shot("cl88_bin"); _size("bin", hud.window)
		hud.window.tab = "Restock"; hud.window.rebuild(); await wait(0.3); await shot("cl88_restock"); _size("restock", hud.window); hud.close_window(false)
		var cutter = null; var press = null
		for bl in G.state.buildings:
			if bl.type == "card_cutter": cutter = bl
			if bl.type == "card_press": press = bl
		hud.open_building(cutter); await wait(0.3); await shot("cl88_cutter"); _size("cutter", hud.window); hud.close_window(false)
		hud.open_building(press); await wait(0.3); await shot("cl88_press"); _size("press", hud.window); hud.close_window(false)
		hud.window.press_tab = "Staff and equipment"; hud.window.rebuild(); await wait(0.3); await shot("cl88_press_staff"); _size("press staff", hud.window); hud.window.press_tab = "Make cards"; hud.close_window(false)
		hud.open_shop_menu(); await wait(0.3); ShopNav.go(hud, "Production"); await wait(0.4); await shot("cl88_production"); _size("production", hud.window); hud.close_window(false)
		var bk: Rect2i = w.back_rect(); p.position = Vector2((bk.position.x + 6) * 16, (bk.position.y + 5) * 16); w.cam.reset_smoothing(); hud.visible = false
		for k in 3:
			await wait(5.0); await shot("cl88_floor_%d" % k)
			print("CL88 floor ", k, " ", G.state.crew.map(func(h): return [h.name, h.post, h.get("at", 0), G.line_doing(h)]))
			for i in 6: G.sim_buildings(5.0, 0)
		hud.visible = true
	if want("smelt88"):                                                # 0.88.0: the Smelter worked by hand: the bellows mid-stroke, the heat held, the slag being skimmed, the cast
		if not w.in_shop(): w.enter_shop()
		var sm8 = load("res://tests/smoke.gd").new(); sm8.main = main
		for k in ["ore", "coal", "wood", "mithril_ore"]: G.state.items[k] = 20
		var st88 := {"uid": 99188, "type": "smelter", "lvl": 1, "x": 0, "y": 0, "on": true, "recipe": 1}; G.state.buildings.append(st88)
		Jobs.open(hud, st88, Jobs.for_station(st88)); await wait(0.4); var g88: WorkGame = hud.window.game; await shot("s88_0_start")
		g88.set_process(false); sm8.smelt_stroke(g88); sm8.smelt_stroke(g88)
		var gp88: Vector2 = g88.grip(); g88.at(gp88); g88.down(gp88)                      # a third stroke, caught just as it hits the stop
		for i in 10: g88.at(gp88 + Vector2(0, g88._grip_span() * 1.08 * float(i + 1) / 10.0)); g88.tick(0.016)
		for i in 5: g88.tick(0.016)
		g88.pops.clear(); g88.set_process(true); await wait(0.02); await shot("s88_1_stroke"); g88.set_process(false); g88.up()
		for i in 4000:
			if g88.melt >= 0.45: break
			if g88.heat < (g88.lo + g88.hi) * 0.5 - 0.03: sm8.smelt_stroke(g88)
			else: g88.tick(0.016)
		gp88 = g88.grip(); g88.at(gp88); g88.down(gp88)
		for i in 5: g88.at(gp88 + Vector2(0, g88._grip_span() * float(i + 1) / 10.0)); g88.tick(0.016)
		g88.pops.clear(); g88.set_process(true); await wait(0.02); await shot("s88_2_hold"); g88.set_process(false); g88.up()
		sm8.smelt_pump(g88, "good"); g88.at(Vector2(330, 230)); g88.tick(0.016); g88.set_process(true); await wait(0.2); await shot("s88_3_skim_start")
		g88.set_process(false); sm8.smelt_skim(g88, 90.0, 4)
		var b88: Vector2 = g88.blade; g88.down(b88)
		for i in 6: g88.at(b88 + Vector2(-1.2 * i, 0.8 * i)); g88.tick(0.016)
		g88.pops.clear(); g88.set_process(true); await wait(0.02); await shot("s88_4_skim"); g88.set_process(false); g88.up()
		g88.at(g88.C + Vector2(10, -20)); g88.tick(0.016); g88.down(g88.blade)
		for i in 8: g88.at(g88.blade + Vector2(-7.0, 7.0)); g88.tick(0.016)
		g88.pops.clear(); g88.set_process(true); await wait(0.02); await shot("s88_5_fast"); g88.set_process(false); g88.up()
		sm8.smelt_skim(g88, 90.0, 500, false)
		for i in 50: g88.tick(0.016)
		g88.pops.clear(); g88.set_process(true); await wait(0.02); await shot("s88_6_cast"); g88.set_process(false)
		for i in 120: g88.tick(0.016)
		g88.set_process(true); await wait(0.02); await shot("s88_7_done")
		hud.close_window(false); G.state.buildings.erase(st88)
		hud.open(WorkWindow.new(hud, {"type": "smelter", "lvl": 1, "uid": -1}, {"title": "Smelter", "game": "smelt", "uses": {"mithril_ore": 2, "coal": 1}, "makes": {"mithril": 1}, "opts": {"metal": "mithril"}, "can": func() -> bool: return true, "make": func(_g: int) -> String: return "it"})); await wait(0.3)
		var g89: WorkGame = hud.window.game; g89.set_process(false)
		for i in 4000:
			if g89.melt >= 0.7: break
			if g89.heat < (g89.lo + g89.hi) * 0.5 - 0.03: sm8.smelt_stroke(g89)
			else: g89.tick(0.016)
		g89.pops.clear(); g89.set_process(true); await wait(0.05); await shot("s88_8_mithril_melt"); hud.close_window(false)
	if want("biomes"):                                                 # 0.83.0: each zone's open country, for the art: two spots away from the crossroads, no HUD
		var pick8 := ""
		for a8 in OS.get_cmdline_user_args():
			if a8.begins_with("--zones="): pick8 = a8.split("=")[1]
		hud.close_window(false); hud.visible = false; hud.toasts.visible = false
		for zb in DB.ZONE_ORDER:
			if pick8 != "" and not (zb in pick8.split(",")): continue
			if not w.zone.is_empty(): w.leave()
			w.arrive(zb); p.iframes = 99999.0; w.weather = "clear"; w.weather_t = 99999.0; G.state.time = floor(G.state.time / DB.DAY_LEN) * DB.DAY_LEN + DB.DAY_LEN * 11.0 / 24.0
			for off in [Vector2(-40, -30), Vector2(36, 28)]:
				p.position = w._free_near((Vector2(w.centers[zb]) + off) * 16.0); w._limits(); w._update_chunks(true); w.cam.reset_smoothing(); await wait(0.9)
				for c8 in w.creatures:
					if is_instance_valid(c8) and c8.position.distance_to(p.position) < 400.0: c8.queue_free()
				await wait(0.1); await shot("bio_%s_%d" % [zb, int(off.x)])
		hud.visible = true
	if want("staff82"):
		G.state.gold = 60000
		if not G.lot_owned("tannery"): G.buy_lot("tannery")
		G.set_works("tannery", "gather"); G.ops()["crates"] = []; G.ops_tick()
		for i in 5: G.hire()
		hud.open(StaffWindow.new(hud)); await wait(0.4); print("STAFF SIZE ", hud.window.get_rect()); await shot("s82_staff"); hud.close_window(false)
	if want("roads88"):                                                # 0.88.0: the roads: every zone's network as data for a chart, the Map page, and where roads meet places on the ground
		var wr = hud.world; hud.close_window(false); if not wr.zone.is_empty(): wr.leave()
		var dump := {}
		for zb in DB.ZONE_ORDER:
			var r8: Rect2i = wr.isle_rect(zb); wr.isle_map(zb).get_image().save_png(PEEK + "/rd_isle_%s.png" % zb)
			var segs := []
			for rd in wr.chart_roads(zb): segs.append([rd[0].x, rd[0].y, rd[1].x, rd[1].y, rd[2], rd[3], rd[4]])
			var pz := []
			for q in wr.pois:
				if String(q.get("biome", "")) == zb: pz.append([String(q.kind), String(q.get("name", "")), int(q.tx), int(q.ty)])
			var sv := []
			for q in RoadNet.served:
				if String(q.zone) == zb: sv.append([String(q.kind), String(q.name), q.t.x, q.t.y, int(q.tier)])
			dump[zb] = {"rect": [r8.position.x, r8.position.y, r8.size.x, r8.size.y], "segs": segs, "pois": pz, "served": sv, "heart": [wr.centers[zb].x, wr.centers[zb].y]}
		print("ROADS88 misses: ", RoadNet.misses, " stale: ", RoadNet.stale, " ms ", RoadNet.ms)
		var tp := Time.get_ticks_msec(); MapPaint.paper(wr, "meadow", 306); var tq := Time.get_ticks_msec(); MapPaint.paper(wr, "region1", 120); var tc := Time.get_ticks_msec(); MapPaint.paper(wr, "city", 300)
		print("ROADS88 map paint ms: zone ", tq - tp, " region ", tc - tq, " city ", Time.get_ticks_msec() - tc)
		var fd := FileAccess.open(PEEK + "/roads88.json", FileAccess.WRITE); fd.store_string(JSON.stringify(dump)); fd.close()
		if only_has("roads88"):
			for q in wr.pois: G.state.poi["f%d" % q.id] = 1
			for zb in ["meadow", "forest", "desert", "tundra"]:
				wr.arrive(zb); p.iframes = 99999.0; await wait(0.4); hud.open_menu("Map"); await wait(0.5); await shot("rd_map_" + zb); hud.close_window(false)
			wr.arrive("meadow"); p.iframes = 99999.0; await wait(0.4)
			hud.open_menu("Map"); await wait(0.3); hud.window.map_region = 0; hud.window.rebuild(); await wait(0.4); await shot("rd_map_region0"); hud.window.map_region = -2; hud.window.map_boss = ""; hud.close_window(false)
			wr.arrive("forest"); p.position = wr._free_near(Vector2(wr.centers["forest"]) * 16.0 + Vector2(300, 200)); wr._limits(); wr._update_chunks(true); wr.cam.reset_smoothing(); await wait(1.0); await shot("rd_hud_forest")
			wr.arrive("home"); await wait(0.5); wr.leave(); await wait(0.6); hud.open_menu("Map"); await wait(0.5); await shot("rd_map_city"); hud.close_window(false)
			hud.visible = false; hud.toasts.visible = false; G.state.time = floor(G.state.time / DB.DAY_LEN) * DB.DAY_LEN + DB.DAY_LEN * 11.0 / 24.0
			var spots := []
			for q in RoadNet.served:
				if String(q.kind) in ["landmark", "station", "camp", "arena"] and String(q.zone) in ["meadow", "forest", "autumn", "desert"]: spots.append(q)
			spots = spots.slice(0, 8)
			for k8 in [0, 4]:                                           # where the road crosses from one zone into the next
				spots.append({"zone": "pass%d" % k8, "name": "to " + String(wr.order[k8 + 1]), "t": Vector2(wr.pass_tile(k8)) + Vector2(0, 4)})
			for q in spots:
				wr.weather = "clear"; wr.weather_t = 99999.0
				p.position = wr._free_near(Vector2(q.t) * 16.0 + Vector2(8, 72)); wr._limits(); wr._update_chunks(true); wr.cam.reset_smoothing(); await wait(0.9)
				for c8 in wr.creatures:
					if is_instance_valid(c8): c8.queue_free()
				await wait(0.1); await shot("rd_ground_%s_%s" % [String(q.zone), String(q.name).to_lower().replace(" ", "_").replace("'", "")])
			hud.visible = true
	if want("lm84"):                                                   # 0.84.0: every landmark where it stands, no HUD, midday, clear sky
		var pick9 := ""
		for a9 in OS.get_cmdline_user_args():
			if a9.begins_with("--zones="): pick9 = a9.split("=")[1]
		var sets := {}
		for zb in IslePlan.DRAWN:
			for f in IslePlan.DRAWN[zb]:
				if String(f[0]) == "set": sets[String(f[4])] = true
		hud.close_window(false); hud.visible = false; hud.toasts.visible = false
		for zb in DB.ZONE_ORDER:
			if pick9 != "" and not (zb in pick9.split(",")): continue
			if not w.zone.is_empty(): w.leave()
			w.arrive(zb); p.iframes = 99999.0; w.weather = "clear"; w.weather_t = 99999.0; G.state.time = floor(G.state.time / DB.DAY_LEN) * DB.DAY_LEN + DB.DAY_LEN * 11.0 / 24.0
			for q in w.pois:
				if String(q.get("biome", "")) != zb or String(q.get("kind", "")) != "sight" or not sets.has(String(q.get("name", ""))): continue
				p.position = w._free_near(Vector2(q.tx * 16 + 8, q.ty * 16 + 64)); w._limits(); w._update_chunks(true); w.cam.reset_smoothing(); await wait(0.9)
				for c9 in w.creatures:
					if is_instance_valid(c9) and c9.position.distance_to(p.position) < 400.0: c9.queue_free()
				await wait(0.1); await shot("lm_" + String(q.name).to_lower().replace(" ", "_").replace("'", ""))
		hud.visible = true
	if want("fix79"):                                                  # 0.79.0: the smith with a kind you do not own; the Bag's stock view; the hatch
		if not w.in_shop(): w.enter_shop()
		G.state.gold = 60000; var kd := ""
		for wk in DB.WEAPON_ORDER:
			if kd == "" and wk != String(G.state.player.weapon): kd = wk
		(G.state.player.owned as Array).erase(kd); (G.state.player.wlv as Dictionary).erase(kd); await wait(0.4)
		hud.open_shop("smith"); await wait(0.25); hud.window.forge_kind = kd; hud.window.rebuild(); await wait(0.35); await shot("fix_smith"); hud.close_window(false)
		G.state.items["ingot"] = 3; G.state.items["leather"] = 2; G.state.items["cloth"] = 1; G.state.items["wood"] = 40
		hud.open_menu("Bag"); await wait(0.25); hud.window.bag_view = "stock"; hud.window.bag_sel = "wood"; hud.window.rebuild(); await wait(0.35); await shot("fix_bag_stock"); hud.close_window(false)
		for i in 3: G.hire()
		G.state["shop_open"] = false; hud.open_shop_menu(); await wait(0.4); await shot("fix_today"); hud.close_window(false)
	if only_has("terrain99"):                                          # 0.99.0: the ground round each outpost of the zones asked for, as text, to draw its village on
		var zs9: Array = ["autumn"]
		for a_z in OS.get_cmdline_user_args():
			if a_z.begins_with("--zone="): zs9 = Array(a_z.split("=")[1].split(","))
		DirAccess.make_dir_recursive_absolute("/tmp/terrain")
		if OS.get_cmdline_user_args().has("--whole"):                 # 0.99.2: the whole zone, one character for every 3 x 3 tiles
			for zb in zs9:
				var zr: Rect2i = w.zone_rect(maxi(0, w.order.find(zb))); var rows := PackedStringArray(); print("ZR ", zr)
				for y in range(zr.position.y, zr.end.y, 3):
					var row := ""
					for x in range(zr.position.x, zr.end.x, 3):
						var t := Vector2i(x, y); var c := "."
						if not w._land(t) or w.plan_wet(t): c = "~"
						elif w.plan_hit(t, ["rock"]): c = "#"
						elif w.plan_hit(t, ["road"]): c = "="
						row += c
					rows.append(row)
				for o in w.pois:
					var oy: int = (int(o.ty) - zr.position.y) / 3; var ox: int = (int(o.tx) - zr.position.x) / 3
					if oy >= 0 and oy < rows.size() and ox >= 0 and ox < rows[oy].length(): rows[oy] = rows[oy].substr(0, ox) + ("O" if String(o.kind) == "outpost" else "P") + rows[oy].substr(ox + 1)
				var f := FileAccess.open("/tmp/terrain/whole_%s.txt" % zb, FileAccess.WRITE); f.store_string("# %s x0 %d y0 %d step 3\n" % [zb, zr.position.x, zr.position.y] + "\n".join(rows) + "\n"); f.close()
		for zb in zs9:
			for q in w.pois.filter(func(x): return String(x.kind) == "outpost" and String(x.biome) == zb):
				var rows := PackedStringArray(); var R := Vector2i(40, 30)
				for y in range(int(q.ty) - R.y, int(q.ty) + R.y + 1):
					var row := ""
					for x in range(int(q.tx) - R.x, int(q.tx) + R.x + 1):
						var t := Vector2i(x, y); var c := "."
						if x == int(q.tx) and y == int(q.ty): c = "@"
						elif w.plan_hit(t, ["lava"]): c = "^"
						elif not w._land(t) or w.plan_wet(t): c = "~"
						elif w.plan_hit(t, ["rock"]): c = "#"
						elif w.plan_hit(t, ["road"]): c = "="
						elif w.placed.has(y * World.N + x) and String(w.placed[y * World.N + x]).begins_with("tree"): c = "T"
						for o in w.pois:
							if o != q and int(o.tx) == x and int(o.ty) == y: c = "P"
						row += c
					rows.append(row)
				var f := FileAccess.open("/tmp/terrain/%s.txt" % String(q.key), FileAccess.WRITE); f.store_string("# %s at %d,%d (%s) x0 %d y0 %d\n" % [q.key, q.tx, q.ty, q.biome, int(q.tx) - R.x, int(q.ty) - R.y] + "\n".join(rows) + "\n"); f.close()
				print("TERRAIN ", q.key)
		get_tree().quit(); return
	if only_has("villages98"):                                         # 0.98.0: each village of the zones asked for (--zone=meadow): from above, then walking in from the gate to the hall, its yards, and the map
		if not w.zone.is_empty(): w.leave()
		await wait(0.4); G.state.time = DB.DAY_LEN * 0.45; hud.visible = true
		var zs8: Array = ["meadow"]; var only8 := ""
		for a_z in OS.get_cmdline_user_args():
			if a_z.begins_with("--zone="): zs8 = Array(a_z.split("=")[1].split(","))
			if a_z.begins_with("--post="): only8 = a_z.split("=")[1]
		p.iframes = 99999.0
		for ms in IslePlan.misses:
			if String(ms[0]).contains("village"): print("VILLAGEMISS ", ms)
		for zb in zs8:
			for q in w.pois.filter(func(x): return String(x.kind) == "outpost" and String(x.biome) == zb and x.get("village", false)):
				if only8 != "" and String(q.key) != only8: continue
				var nm := String(q.key); var c8 := Vector2(int(q.tx) * 16 + 8, int(q.ty) * 16 + 8)
				for o in w.pois:                                           # 0.99.0: anything else the zone put down inside the village
					if o != q and not o.has("lock") and absi(int(o.tx) - int(q.tx)) <= int(q.hw) and absi(int(o.ty) - int(q.ty)) <= int(q.hh): print("VILLAGEPOI ", nm, " ", o.kind, " ", int(o.tx) - int(q.tx), ",", int(o.ty) - int(q.ty))
				if OS.get_cmdline_user_args().has("--dbg"):
					var dt := Vector2i(int(q.tx) - 5, int(q.ty)); var hits := []
					for st in w.plan_stamps.get((dt.y / World.BUCKET) * 1000 + dt.x / World.BUCKET, []):
						if w._plan_in(st, dt.x, dt.y): hits.append([st.g, st.k, st.n])
					print("DBG ", nm, " ground ", w.ground[dt.y * World.N + dt.x], " stamps ", hits, " gi soil ", w.gi.soil, " path ", w.gi.path)
				p.position = c8; w.cam.reset_smoothing(); await wait(2.0)
				hud.visible = false; w.cam.zoom = Vector2(0.5, 0.5); await wait(1.6); await shot("v98_%s_above" % nm); w.cam.zoom = Vector2.ONE; hud.visible = true
				var ch: Array = q.get("chief", [0, -6])
				for view in [["gate", Vector2(int(q.gate[0]) * 16, (int(q.gate[1]) - 6) * 16)], ["square", Vector2(0, 40)], ["hall", Vector2(int(ch[0]) * 16, (int(ch[1]) + 4) * 16)],
						["west", Vector2(-int(q.hw) * 16 * 0.55, 0)], ["east", Vector2(int(q.hw) * 16 * 0.55, 0)]]:
					p.position = w._free_near(c8 + view[1]); w.cam.reset_smoothing(); await wait(1.6)
					await shot("v98_%s_%s" % [nm, view[0]])
			hud.open_menu("Map"); await wait(0.6); await shot("v98_%s_map" % zb); hud.close_window(false); await wait(0.2)
		get_tree().quit(); return
	if only_has("posts97"):                                            # 0.97.0: each outpost of the zones asked for (--zone=meadow,forest), from in front of its gate and from inside, then the map
		if not w.zone.is_empty(): w.leave()
		await wait(0.4); G.state.time = DB.DAY_LEN * 0.45; hud.visible = true
		var zs: Array = ["meadow"]
		for a_z in OS.get_cmdline_user_args():
			if a_z.begins_with("--zone="): zs = Array(a_z.split("=")[1].split(","))
		p.iframes = 99999.0
		for ms in IslePlan.misses:
			if String(ms[0]).contains("outpost"): print("POSTMISS ", ms)
		for zb in zs:
			for q in w.pois.filter(func(x): return String(x.kind) == "outpost" and String(x.biome) == zb):
				var nm := String(q.name).to_lower().replace(" ", "_").replace("'", "")
				for view in [["gate", Vector2(0, int(q.hh) * 16 + 60)], ["in", Vector2(0, 8)], ["side", Vector2(int(q.hw) * 16 - 40, -20)]]:
					p.position = w._free_near(Vector2(int(q.tx) * 16 + 8, int(q.ty) * 16 + 8) + view[1]); w.cam.reset_smoothing(); await wait(1.4)
					await shot("post_%s_%s_%s" % [zb, nm, view[0]])
			hud.open_menu("Map"); await wait(0.6); await shot("post_%s_map" % zb); hud.close_window(false); await wait(0.2)
	if want("place78"):                                                # 0.78.0: a place's name as you come to it, and on the map
		if not w.zone.is_empty(): w.leave()
		await wait(0.4)
		for nm in ["Mirror Tarn", "Thornkeep"]:
			var q: Dictionary = w.pois.filter(func(x): return String(x.get("name", "")) == nm)[0]; G.state.poi.erase("f%d" % int(q.id))
			p.position = w._free_near(Vector2(int(q.tx) * 16 + 8, int(q.ty) * 16 + 8)); await wait(1.2); await shot("place_" + nm.to_lower().replace(" ", "_"))
		hud.open_menu("Map"); await wait(0.5)
		for n in hud.window.find_children("*", "Control", true, false):
			if n is MapView:
				var q2: Dictionary = w.pois.filter(func(x): return String(x.get("name", "")) == "Thornkeep")[0]; var ev := InputEventMouseMotion.new(); ev.position = n._pt(Vector2(int(q2.tx), int(q2.ty))); n._gui_input(ev)
		await wait(0.3); await shot("place_map"); hud.close_window(false)
	if want("hone"):
		G.state.hall_level = 3; w.town.refresh_facade(); G.state.items["ore"] = 999
		print("HONE placed ", w.town.place_at("forge", w.back_rect().position + Vector2i(2, 1)), " wlv ", G.state.player.wlv)
		hud.open_building(G.state.buildings[-1]); await wait(0.3)
		for bt in _all(hud.window):
			if bt is Button: print("HONE button '", bt.text, "' disabled ", bt.disabled)
			if bt is Button and bt.text == "Hone" and not bt.disabled: bt.pressed.emit(); break
		await wait(0.3); print("HONE after ", G.state.player.wlv, " gold ", G.state.gold); hud.close_window()
	if want("skills"):                                                 # every ability, caught at two moments, with enemies to land on
		w.leave(); w.arrive("meadow"); p.position = (Vector2(w.centers["meadow"]) + Vector2(0.5, 14.0)) * DB.TILE; w._limits(); p.iframes = 9999.0; hud.visible = true; await wait(0.6)
		G.state.player.level = 20; G.state.player["skills"] = {}
		for id in DB.SKILLS: G.state.player.skills[id] = 3
		G.recalc(); G.state.time = DB.DAY_LEN * 3.45
		var sk_ids: Array = ["rush", "slam", "cry", "firebolt", "nova", "spark", "starfall", "mend", "ward", "blink", "hook", "thorns", "step", "knives", "smoke", "mark", "wolf", "vines", "totem", "stampede"]
		for a_s in OS.get_cmdline_user_args():
			if a_s.begins_with("--skill="): sk_ids = Array(a_s.split("=")[1].split(","))
		for id in sk_ids:
			for cc in w.creatures:
				if is_instance_valid(cc): cc.queue_free()
			w.creatures.clear(); await wait(0.15); p.position = (Vector2(w.centers["meadow"]) + Vector2(0.5, 14.0)) * DB.TILE; w.cam.reset_smoothing()
			for k in 6:
				var a := TAU * k / 6.0; var fo = w.spawn_creature({"sp": DB.foes_by_biome["meadow"][k % 3], "v": 0, "mods": [], "lvl": 30}, p.position + Vector2(cos(a), sin(a) * 0.6) * (40.0 if id in ["slam", "nova", "cry", "smoke", "thorns"] else 62.0) + (Vector2(30, 0) if id in ["rush", "firebolt", "spark", "starfall", "blink", "hook", "knives", "mark", "step", "vines", "stampede", "wolf", "totem"] else Vector2.ZERO)); fo.set_physics_process(false); fo.aggro = true
			G.state.player.bar = [id, "", ""]; p.mana = 999.0; p.skill_cd = {}; p.auto_aim = Vector2.RIGHT; p.state = Player.MOVE; await wait(0.3)
			p.try_skill(0)
			var times: Array = {"rush": [0.10, 0.12], "slam": [0.24, 0.2], "cry": [0.2, 0.2], "firebolt": [0.12, 0.2], "nova": [0.2, 0.3], "spark": [0.06, 0.1], "starfall": [0.7, 0.5], "mend": [0.5, 1.0], "ward": [0.5, 0.2], "blink": [0.06, 0.12], "hook": [0.14, 0.12], "thorns": [0.5, 0.5], "step": [0.08, 0.2], "knives": [0.12, 0.14], "smoke": [0.3, 1.0], "mark": [0.3, 1.0], "wolf": [0.6, 0.9], "vines": [0.45, 0.8], "totem": [0.56, 1.0], "stampede": [0.2, 0.16]}[id]
			await wait(times[0]); await shot("skill_%s_a" % id); await wait(times[1]); await shot("skill_%s_b" % id); await wait(1.6)
		p.auto_aim = Vector2.ZERO; hud.open_menu("Skills"); await wait(0.5); await shot("skills_page"); hud.window.skill_sel = "nova"; hud.window.rebuild(); await wait(0.4); await shot("skills_page2"); hud.window.skill_sel = "step"; hud.window.rebuild(); await wait(0.4); await shot("skills_page3"); print("SKILLS spills ", UIKit.spills(hud.window)); hud.window.skill_sel = "wolf"; hud.window.rebuild(); await wait(0.4); await shot("skills_page4"); G.state.player.level = 3; G.state.player["skills"] = {"wolf": 1}; hud.window.skill_sel = "mend"; hud.window.rebuild(); await wait(0.4); await shot("skills_page5"); print("SKILLS spills ", UIKit.spills(hud.window)); hud.close_window(false); await wait(0.4); await shot("skills_hud")
	if only_has("ring170"):                                            # 1.7.0: the card table's looks, a page of them at a time, at four moments
		var F := OS.get_environment("PEEK_DIR"); G.settings.ring_pace = 1; var rf := RingWindow.new(hud, TradeWindow.town_match("meadow")); hud.open(rf); await wait(2.0)
		var P := [[["boom", "ff8a2a", {"r": 30.0}], ["boom", "ffe46a", {"r": 13.0}], ["drip", "a060e0", {"r": 16.0}], ["bubble", "8ad0ff", {"r": 26.0}], ["shards", "cff0ff", {"r": 20.0}], ["vines", "5ac060", {"r": 26.0, "n": 6}]],
			[["vortex", "7a3ad0", {"r": 30.0}], ["slash", "ff5a5a", {}], ["claws", "ff6a3a", {}], ["jaws", "c8c0b8", {"r": 26.0}], ["motes", "5aff8a", {"r": 18.0, "n": 18, "plus": true}], ["flare", "ff5a3a", {"r": 22.0}]],
			[["orb", "ff7a1a", {"arc": 40.0, "sz": 7.0}], ["bolt", "cfe8ff", {"w": 2.0}], ["rock", "ff7a2a", {}], ["stream", "6aa8ff", {"n": 12}], ["beam", "ff5a6a", {}], ["ring", "ffd07a", {"r": 90.0}]],
			[["flames", "ff7a1a", {"side": 1}], ["trample", "8a6a48", {}], ["ripple", "6ab8f0", {}], ["glint", "fff6c0", {"r": 12.0}], ["shatter", "bfe6ff", {"r": 24.0}], ["smoke", "5a4a60", {"r": 24.0}]]]
		for pg in P.size():
			rf.fx.clear()
			for i in 6:
				var at := Vector2(208.0 + (i % 3) * 112.0, 80.0 + (i / 3) * 132.0); var b: Vector2 = Vector2(1, 1) if P[pg][i][0] == "slash" else (at + Vector2(70, -50) if pg == 2 else at + (Vector2(80, 60) if P[pg][i][0] == "trample" else Vector2.ZERO))
				rf._fx(P[pg][i][0], 0.0, 1.2, at, b, Color(String(P[pg][i][1])), P[pg][i][2])
			for k in 4: await wait(0.22); await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("%s/rt%d_%d.png" % [F, pg, k])
			await wait(0.6)
		print("RING170 done")
	if only_has("foes170"):                                            # 1.7.0: a zone's enemies in the open: standing, coming, winding up and striking, and its boss
		var F := OS.get_environment("PEEK_DIR"); w.leave(); w.arrive("meadow"); hud.visible = false; G.state.time = DB.DAY_LEN * 0.45; w.spawn_t = 99999.0; p.iframes = 99999.0
		p.position = (Vector2(w.centers["meadow"]) + Vector2(0.5, 5.0)) * 16.0; w._limits(); w._update_chunks(true); w.cam.reset_smoothing(); await wait(1.0)
		for cc in w.creatures: if is_instance_valid(cc): cc.queue_free()
		w.creatures.clear(); var ids := ["foe_poacher", "foe_snarer", "foe_poacher_captain", "foe_mauler", "foe_hornet"]; var cs := []
		for i in ids.size(): var c = w.spawn_creature(G.make_inst(ids[i], 3, 1.0), p.position + Vector2(-190 + i * 80, -60)); c.set_physics_process(false); c.hp = 9999.0; c.max_hp = 9999.0; cs.append(c)
		var fr170 := [0, 3, 6, 7, 11, 13]
		for k in fr170.size():
			for c in cs: c._frame(fr170[k])
			if fr170[k] == 7: for c in cs: FxSheet.blow(w, c.blow_kind(), c.position + Vector2(0, -c.radius * 0.6) + Vector2(14, 0), Vector2.RIGHT, String(c.sp.element))
			await wait(0.06); await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("%s/e%d.png" % [F, k])
		for c in cs: c.queue_free()
		w.creatures.clear(); var bs = w.spawn_creature(G.make_inst("boss_king_slime", 5, 1.0), p.position + Vector2(-90, -20)); await wait(0.4); bs.set_physics_process(false); bs._frame(7); await wait(0.2); await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("%s/e6.png" % F)
		print("FOES done")
	if only_has("rings171"):                                            # 1.7.0: the ground of all thirty-six fights, drawn in letters: # is something in the way inside the ring
		w.leave(); w.arrive("meadow"); w.cam.position_smoothing_enabled = false
		for id in BossBook.ALL:
			var t: Vector2i = w.boss_spot(String(id)); if t.x < 0 or (int(String(id).get_slice("_", 1)) == 3 and G.has_dungeon(String(id).get_slice("_", 0))): continue
			var rx := int(float(BossBook.ALL[id].get("rx", 200.0)) / 16.0) + 1; var ry := int(float(BossBook.ALL[id].get("ry", 136.0)) / 16.0) + 1; p.position = Vector2(t) * 16.0; w._limits(); w._update_chunks(true); await wait(0.3); var bad := 0; var rows := []
			for y in range(-ry, ry + 1):
				var row := ""
				for x in range(-rx, rx + 1):
					var ins := Vector2(x * 16.0 / float(BossBook.ALL[id].get("rx", 200.0)), y * 16.0 / float(BossBook.ALL[id].get("ry", 136.0))).length() < 1.0; var hit: bool = w.blocked(Vector2(t.x + x, t.y + y) * 16.0 + Vector2(8, 8)); row += "#" if hit and ins else ("x" if hit else ("." if ins else " ")); bad += 1 if hit and ins else 0
				rows.append(row)
			print("RING %s at %s in the way: %d" % [id, t, bad])
			if OS.get_cmdline_user_args().has("--shots"):
				hud.visible = false; w.spawn_t = 99999.0; G.state.time = DB.DAY_LEN * 0.45; w.cam.zoom = Vector2.ONE * 0.75; for cc in w.creatures: if is_instance_valid(cc): cc.queue_free()
				w.creatures.clear(); w.boss = null; w.cam.reset_smoothing(); await wait(0.8); await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("%s/r_%s.png" % [OS.get_environment("PEEK_DIR"), id])
			if bad > 0: for r in rows: print("RING   ", r)
		get_tree().quit(); return
	if only_has("boss171"):                                             # 1.7.0: a boss's fight, played by BossBot on the boss's own ground (--boss=meadow_1,meadow_2; --shots to film it; --level=8 for the hero's level)
		var F := OS.get_environment("PEEK_DIR"); var ids: Array = BossBook.ALL.keys(); var shots := OS.get_cmdline_user_args().has("--shots"); var lv := 0
		for a in OS.get_cmdline_user_args():
			if a.begins_with("--boss="): ids = Array(a.split("=")[1].split(","))
			if a.begins_with("--level="): lv = int(a.split("=")[1])
		w.spawn_t = 99999.0; w.cam.position_smoothing_enabled = false; G.state.poi.clear()
		for id in ids:
			var pg := BossBook.page(id); var z := String(pg.zone); w.leave(); w.arrive(z); w.spawn_t = 99999.0; G.state.time = DB.DAY_LEN * 0.45; var spot := Vector2.INF
			for q in w.pois:
				if String(q.get("biome", "")) != z: continue
				if (int(pg.rank) == 3 and String(q.kind) == "arena") or (int(pg.rank) == 2 and String(q.kind) == "rare" and String(q.get("lair", "")) == String(pg.at)): spot = Vector2(int(q.tx) * 16 + 8, int(q.ty) * 16 + 8)
				if int(pg.rank) == 1 and String(q.kind) == "outpost" and String(q.get("key", "")) == String(pg.at): spot = Vector2((int(q.tx) + int(q.chief[0])) * 16 + 8, (int(q.ty) + int(q.chief[1])) * 16 + 10)
			if spot == Vector2.INF and int(pg.rank) == 3:          # a region's last lord: at the bottom of its dungeon
				var mo: Dictionary = w.mouth_of(z); if not mo.is_empty(): w.enter(mo); await wait(0.8); for q in w.zone.pois: if q.kind == "dboss": q["done"] = true
				if not mo.is_empty(): spot = (Vector2(w.zone.lair) + Vector2(0.5, 0.5)) * 16.0
			if spot == Vector2.INF: spot = (Vector2(w.centers[z]) + Vector2(0.5, 6.0)) * 16.0; print("BOSS ", id, " has no ground of its own up here")
			G.state.player.level = lv if lv > 0 else G.rec_level(G.level_of(z)) + 1; var gr := clampi(int(floor(float(DB.ZONE_GRADE[G.zone_index(z)]) * (1.0 if int(pg.rank) == 3 else 0.92))), 1, 6)
			G.add_weapon("sword", gr); G.state.player.weapon = "sword"; G.state.player.wlv["sword"] = 1 + mini(5, G.zone_index(z) / 2)
			if not G.state.player.has("gear"): G.state.player["gear"] = []
			for sl in DB.GEAR_SLOTS: G.state.player.gear.append("%s_%d" % [sl, gr]); G.equip("%s_%d" % [sl, gr])
			G.recalc(); p.hp = G.max_hp(); p.position = w._free_near(spot + Vector2(0, float(pg.get("ry", 136.0)) * 0.75)); w._limits(); w._update_chunks(true); w.cam.reset_smoothing(); await wait(0.4)
			for cc in w.creatures: if is_instance_valid(cc): cc.queue_free()
			w.creatures.clear(); w.boss = null
			var bo = w.spawn_boss(String(DB.ISLE_BOSS[z]) if int(pg.rank) == 3 else String(pg.get("sp", G.zone_foe(z, "f2"))), G.level_of(z) + (2 if int(pg.rank) == 3 else 1), spot, BossBook.tag_of(id)); var bot := BossBot.new(); bot.w = w; bot.p = p; bot.c = bo; bot.was_hp = p.hp; p.set_physics_process(false); p.iframes = 0.0
			var n := 0; var next_shot := 0.0; var guard := 0
			while is_instance_valid(bo) and bo.state != bo.S_DEAD and bot.t < 260.0 and guard < 26000:
				if guard % 900 == 0: print("BOSS .. %s t %.0f guard %d hp %d of %d on %s phase %d state %d at %s you %s window %s ms %d" % [id, bot.t, guard, bo.hp, bo.max_hp, bo.fight.on, bo.fight.phase, bo.state, bo.position - spot, p.position - spot, w.hud.window_open(), Time.get_ticks_msec()])
				guard += 1; await get_tree().physics_frame; var dt := get_physics_process_delta_time()
				if w.freeze > 0.0: continue
				p.iframes = maxf(0.0, p.iframes - dt); p.chill_t = maxf(0.0, p.chill_t - dt); p.snare_t = maxf(0.0, p.snare_t - dt); p.dead = false; bot.tick(dt)
				if p.knock.length() > 5.0: p.position = w.slide(p.position, p.knock * dt, 4.0); p.knock = p.knock.lerp(Vector2.ZERO, minf(1.0, dt * 10.0))
				if shots and bot.t >= next_shot and n < 60: p._animate(0.03, bot.walk); await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("%s/%s_%02d.png" % [F, id, n]); n += 1; next_shot += 0.9
			print("BOSS ", id, "  ", String(pg.name), " level ", G.level_of(z), " hp ", int(bo.max_hp) if is_instance_valid(bo) else 0, ": ", bot.words()); p.set_physics_process(true)
		get_tree().quit(); return
	if only_has("econ260"): _econ260(); get_tree().quit(); return       # 1.14.0: what a shop day brings in, zone by zone, against the price of the next travel tool
	if only_has("hall240"):                                             # 1.14.0: the Grand Card Hall in town at every stage and at night, its page, the travel shop and its page. --stages=0,3,12
		var st := range(13); w.spawn_t = 99999.0; w.cam.position_smoothing_enabled = false; w.leave(); await wait(0.6); G.state.time = DB.DAY_LEN * 5.45; w.weather = "clear"; G.state["grand_hall"] = 0
		for a in OS.get_cmdline_user_args(): if a.begins_with("--stages="): st = Array(a.split("=")[1].split(",")).map(func(q): return int(q))
		var g: Sprite2D = w.town.grand
		for k in st:
			G.state["grand_hall"] = int(k); G.state["hall_fund"] = {} if int(k) % 2 else {"wood": 9999, "stone": 9999}; hud.visible = false; p.position = g.position + Vector2(-20, 48); w.town.grand_sync(); w.cam.reset_smoothing(); await wait(2.0); await shot("hall_%02d" % int(k))
		G.state.time = DB.DAY_LEN * 5.93; await wait(1.2); await shot("hall_night"); G.state.time = DB.DAY_LEN * 5.45
		for k in [3, 12]:
			G.state["grand_hall"] = k; hud.visible = true
			while G.state.cards.size() < 14: var cd := G.make_inst(String(DB.by_biome[["meadow", "forest", "autumn", "coast", "volcanic"][G.state.cards.size() % 5]][G.state.cards.size() % 4]), 3, 1.0); cd.v = G.state.cards.size() % 5; cd["finish"] = "holo" if cd.v == 2 else ""; G.state.cards.append(cd)
			w.enter_house("hall", g.position + Vector2(0, 18)); w.cam.reset_smoothing(); await wait(0.8); await shot("inside_%d" % k); p.position += Vector2(-90, -110); w.cam.reset_smoothing(); await wait(0.6); await shot("inside_%db" % k); w.leave(); await wait(0.5)
		var pt: Vector2 = w.town.things.filter(func(t): return String(t.get("text", "")).begins_with(Travel.shop()))[0].pos; p.position = pt + Vector2(8, 22); w.cam.reset_smoothing(); hud.visible = true; await wait(0.9); await shot("post")
		G.state["grand_hall"] = 3; G.state["hall_fund"] = {"stone": 70, "gold": 2100}; G.state.gold = 43210; G.state.items["stone"] = 80; G.state.items["ingot"] = 9; hud.open(GrandWindow.new(hud)); await wait(0.5); await shot("grand"); hud.close_window(false)
		G.state["travel"] = {"forest": 1, "autumn": 2, "coast": 3}; G.state.player["travel"] = ["forest", "autumn"]; G.state.gold = 2800
		for q in ["", "swamp", "barrens", "tundra", "forest"]: var tw := TravelWindow.new(hud); tw.pick = q; hud.open(tw); if q != "": tw.rebuild(); await wait(0.4); await shot("travel_%s" % (q if q != "" else "claim")); hud.close_window(false); await wait(0.1)
		G.state["grand_hall"] = 11; G.state.gold = 9000000; for id in DB.ITEM_ORDER: G.state.items[id] = 300
		GrandHall.give("gold", 1 << 30); GrandHall.give_all(); G.state["grand_hall"] = 8; G.state["hall_fund"] = {}; GrandHall.give("gold", 1 << 30); GrandHall.give_all(); hud.open(GrandWindow.new(hud)); await wait(0.3); hud.window._build(); await wait(0.7); await shot("grand_built"); hud.close_window(false)
		print("HARV done"); get_tree().quit(); return
	if only_has("rank260"): await _rank260(); print("HARV done"); get_tree().quit(); return      # 1.16.0: what each rank of the shop opens, and what the bosses leave instead
	if only_has("load250"): await _load250(); print("HARV done"); get_tree().quit(); return      # 1.15.0: loading machines: the window, the stations' pages, the signs in the shop
	if only_has("bord240"):                                             # 1.14.0: what stands along each border: seen without the tool, then from inside with it. --zones=forest,autumn
		w.leave(); await wait(0.6)
		var zs := ["forest", "autumn", "swamp", "fungal", "desert", "barrens", "crystal", "tundra"]; w.spawn_t = 99999.0; w.cam.position_smoothing_enabled = false; G.state.time = DB.DAY_LEN * 5.45
		for a in OS.get_cmdline_user_args(): if a.begins_with("--zones="): zs = Array(a.split("=")[1].split(","))
		for z in zs:
			var k: int = w.order.find(z) - 1; var px: float = float(w.PASS_X[k]) * 16.0 + 90.0; G.state.player["travel"] = []; G.state["travel"] = {}; w.weather = "clear"
			p.position = Vector2(px, BorderLand.edge(w, k, px) + 60.0); w.cam.reset_smoothing(); await wait(1.2)
			Input.action_press("move_up"); await wait(1.3); Input.action_release("move_up"); await wait(0.2); await shot("b_%s_shut" % z); print("HARV %s stopped %.1f px from the edge" % [z, p.position.y - BorderLand.edge(w, k, p.position.x)])
			G.state["travel"] = {z: 1}; G.state.player["travel"] = [z]; Input.action_press("move_up"); await wait(0.75); Input.action_release("move_up"); await shot("b_%s_open" % z)
			Input.action_press("move_up"); await wait(1.6); Input.action_release("move_up"); print("HARV %s got through: %s" % [z, p.position.y < BorderLand.edge(w, k, p.position.x) - 90.0])
		print("HARV done"); get_tree().quit(); return
	if only_has("run232"):                                              # 1.13.2: running, plain and at full speed, each way and round a corner: --who=plain,full [--zone=meadow] [--cave]
		var F := OS.get_environment("PEEK_DIR"); var z := "meadow"; var who := ["plain", "full"]; hud.visible = false; w.spawn_t = 99999.0; w.cam.position_smoothing_enabled = false
		for a in OS.get_cmdline_user_args():
			if a.begins_with("--zone="): z = a.split("=")[1]
			if a.begins_with("--who="): who = Array(a.split("=")[1].split(","))
		w.leave(); w.arrive(z); G.state.time = DB.DAY_LEN * 0.45; var spot := Vector2.INF
		for q in w.pois: if String(q.get("biome", "")) == z and String(q.kind) == "arena": spot = Vector2(int(q.tx) * 16 + 8, int(q.ty) * 16 + 8)
		if spot == Vector2.INF: spot = (Vector2(w.centers[z]) + Vector2(0.5, 6.0)) * 16.0
		if OS.get_cmdline_user_args().has("--cave"): w.enter(w.mouth_of(z)); await wait(0.5); spot = (Vector2(w.zone.lair) + Vector2(0.5, 0.5)) * 16.0
		G.state.player["soles"] = 4; p.iframes = 99999.0
		for k in who:
			for way in [["r", ["move_right"]], ["d", ["move_down"]], ["u", ["move_up"]], ["c", ["move_right", "move_down", "move_left"]]]:
				for cc in w.creatures: if is_instance_valid(cc): cc.queue_free()
				w.creatures.clear(); G.knacks = {"Gathering Speed": 2} if k == "full" else {}; p.kn.run_t = 0.0; p.position = spot + {"r": Vector2(-120, 0), "d": Vector2(0, -80), "u": Vector2(0, 90), "c": Vector2(-90, -40)}[way[0]]; w._limits(); w._update_chunks(true); w.cam.reset_smoothing(); await wait(0.5); p.run_wait = 0.0; p.iframes = 99999.0
				var sheet := Image.create(8 * 240, 200, false, Image.FORMAT_RGBA8); var on := ""; Input.action_press("dash")
				for i in 8:
					var act := String(way[1][mini(way[1].size() - 1, i / 3)])
					if act != on:
						if on != "": Input.action_release(on)
						Input.action_press(act); on = act
					if k == "full" and i == 0: p.kn.run_t = 2.0
					for j in 6: await get_tree().physics_frame
					await RenderingServer.frame_post_draw; var im: Image = get_viewport().get_texture().get_image(); var zz := im.get_width() / 640.0; var at: Vector2 = (Vector2(320, 180) + (p.position - w.cam.get_screen_center_position())) * zz
					sheet.blit_rect(im, Rect2i(Vector2i(at - Vector2(120, 124)), Vector2i(240, 200)), Vector2i(i * 240, 0))
				Input.action_release(on); Input.action_release("dash"); sheet.save_png("%s/run_%s_%s.png" % [F, k, way[0]]); await wait(0.4)
		get_tree().quit(); return
	if only_has("sleep232"):                                            # 1.13.2: the night, from going to bed to morning (--looks=n for a few heroes)
		var F := OS.get_environment("PEEK_DIR"); w.position.y += 0.0
		for n in 3:
			if n > 0: G.state.player["look"] = Looks.random()
			var sl := Sleep.new(); sl.hud = hud; sl.t = 0.75; hud.root.add_child(sl); await wait(0.5); await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("%s/sleep_%d_night.png" % [F, n])
			if n == 0: await wait(3.3); await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("%s/sleep_%d_day.png" % [F, n])
			sl.queue_free(); get_tree().paused = false; w.sleeping = false; await wait(0.2)
		get_tree().quit(); return
	if only_has("move232"):                                             # 1.13.2: one move of a boss, frame by frame: --boss=meadow_3 --move=sky --phase=3 [--arg=3] [--from=0.4] [--every=0.05] [--n=60] [--stand=70,30]
		var o := {"boss": "meadow_3", "move": "sky", "phase": "3", "arg": "", "from": "0", "every": "0.05", "n": "60", "stand": "70,30"}; var F := OS.get_environment("PEEK_DIR")
		for a in OS.get_cmdline_user_args(): if a.begins_with("--") and a.contains("="): o[a.split("=")[0].substr(2)] = a.split("=")[1]
		var id := String(o.boss); var pg := BossBook.page(id); var z := String(pg.zone); w.spawn_t = 99999.0; w.cam.position_smoothing_enabled = false; G.state.poi.clear(); w.leave(); w.arrive(z); w.spawn_t = 99999.0; G.state.time = DB.DAY_LEN * 0.45
		var spot := (Vector2(w.centers[z]) + Vector2(0.5, 6.0)) * 16.0
		for q in w.pois: if String(q.get("biome", "")) == z and ((int(pg.rank) == 3 and String(q.kind) == "arena") or (int(pg.rank) == 2 and String(q.kind) == "rare" and String(q.get("lair", "")) == String(pg.at))): spot = Vector2(int(q.tx) * 16 + 8, int(q.ty) * 16 + 8)
		G.recalc(); p.hp = G.max_hp(); var off := Vector2(float(String(o.stand).split(",")[0]), float(String(o.stand).split(",")[1])); p.position = w._free_near(spot + off); w._limits(); w._update_chunks(true); w.cam.reset_smoothing(); hud.visible = false; await wait(0.6)
		for cc in w.creatures: if is_instance_valid(cc): cc.queue_free()
		w.creatures.clear(); w.boss = null
		var bo = w.spawn_boss(String(DB.ISLE_BOSS[z]) if int(pg.rank) == 3 else String(pg.get("sp", G.zone_foe(z, "f2"))), G.level_of(z) + 1, spot, BossBook.tag_of(id)); p.iframes = 99999.0; bo.aggro = true
		var g0 := 0
		while not (bo.fight != null and bo.fight.on and bo.fight.intro <= 0.0) and g0 < 1500: await get_tree().physics_frame; g0 += 1; p.iframes = 99999.0; bo.aggro = true
		var fi: BossFight = bo.fight; fi.drop_move(); fi.phase = int(o.phase); bo.phase = fi.phase; fi.tempo = 1.0 + 0.12 * (fi.phase - 1); fi.cuts = fi.cuts.slice(0, 0); bo.position = spot; bo.state = bo.S_CHASE; fi.rest_t = 99.0; w.look_at_boss(bo, 0.0); await wait(0.3)
		var c0 := fi.clock; if String(o.arg) == "": fi.call(String(o.move))
		else: fi.call(String(o.move), int(o.arg))
		var k := 0; var next := float(o.from); var top := 0.0
		while k < int(o.n) and top < 30.0:
			await get_tree().physics_frame; p.iframes = 99999.0; p.dead = false; p.hp = G.max_hp(); top += get_physics_process_delta_time(); if fi.busy == false: fi.rest_t = 99.0
			if fi.clock - c0 < next: continue
			next += float(o.every); await RenderingServer.frame_post_draw; var im := get_viewport().get_texture().get_image(); im.resize(640, 360, Image.INTERPOLATE_NEAREST); im.save_png("%s/m_%03d.png" % [F, k]); k += 1
			print("BOSS move %03d t %.2f %s lift %d away %.1f state %d at %s" % [k - 1, fi.clock - c0, fi.last, bo.spr.position.y, bo.away_t, bo.state, (bo.position - spot).round()])
		get_tree().quit(); return
	if only_has("levels171"):                                          # 1.7.0: the levels of whatever really turns up in each zone, walking about in it
		p.iframes = 99999.0
		for z in w.order:
			w.leave(); w.arrive(z); var seen := {}; w.cam.position_smoothing_enabled = false
			for k in 14:
				var q := Vector2(w.centers[z]) + Vector2(cos(k * 2.4), sin(k * 2.4)) * (12.0 + k * 5.0); p.position = w._free_near(q * 16.0); p.iframes = 99999.0; w._update_chunks(true)
				for s2 in 10: w._spawn_tick()
				await wait(0.25)
				for c in w.creatures: if is_instance_valid(c) and c.is_foe: var kk := "%s zone says %d, map zone %s" % [str(int(c.inst.lvl)), w.level_at(c.position), w.biome_at(c.position)]; seen[kk] = int(seen.get(kk, 0)) + 1
			print("LEVELS ", z, " level ", G.level_of(z), " ", seen)
		get_tree().quit(); return
	if only_has("folk171"):                                            # 1.7.0: every zone's own enemies standing on their own ground, the zone's five side by side: at rest and striking (--zones=forest,coast for some)
		var F := OS.get_environment("PEEK_DIR"); var zs: Array = w.order.duplicate()
		for a in OS.get_cmdline_user_args(): if a.begins_with("--zones="): zs = Array(a.split("=")[1].split(","))
		hud.visible = false; w.spawn_t = 99999.0; w.cam.position_smoothing_enabled = false
		for z in zs:
			w.leave(); w.arrive(z); G.state.time = DB.DAY_LEN * 0.45; p.iframes = 99999.0; var ids: Array = DB.foes_by_biome[z].duplicate()
			for e in DB.species: if bool(DB.species[e].get("enemy", false)) and String(DB.species[e].biome) == z and not ids.has(e): ids.append(e)
			p.position = w._free_near((Vector2(w.centers[z]) + Vector2(14, 14)) * 16.0); w._limits(); w._update_chunks(true); w.cam.reset_smoothing(); await wait(0.9)
			for cc in w.creatures: if is_instance_valid(cc): cc.queue_free()
			w.creatures.clear(); var cs := []
			for i in ids.size(): var c = w.spawn_creature(G.make_inst(ids[i], 3, 1.0), p.position + Vector2(-150 + i * 62, -34)); c.set_physics_process(false); c.set_process(false); cs.append(c)
			for k in 2:
				for c in cs: c._frame([0, 7][k])
				await wait(0.15); await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("%s/k_%s_%d.png" % [F, z, k])
			for c in cs: c.queue_free()
			w.creatures.clear()
		print("FOLK done")
	if only_has("build171"):                                           # 1.7.0: the Stations page of the build screen: early in the game, later on, and with a few of its cards
		hud.close_window(false); var w171 = hud.world; hud.visible = true
		if not w171.in_shop(): w171.enter_shop(false); await wait(0.6)
		w171.player.position = Vector2(w171.shop_rect().get_center()) * 16.0; w171._limits(); await wait(0.6); DecorScreen.tab = "stations"
		for lv in [1, 3]:
			G.state.hall_level = lv; hud.open_decor(); await wait(0.7); get_viewport().warp_mouse(Vector2(500, 200)); await wait(0.2); await shot("b171_%d" % lv)
			for id171 in ["card_press", "pack_sealer", "grading_desk"]: hud.decor.stations.explain(id171); await wait(0.25); await shot("b171_%d_%s" % [lv, id171])
			hud.decor.close(); await wait(0.3)
		get_tree().quit(); return
	if only_has("plans171"):                                           # 1.7.0: everything that shows a boss's plans: the map, the goals page, the plans picked up, the build menu, a station's window and the bench
		hud.close_window(false); hud.visible = true; w.spawn_t = 99999.0; p.iframes = 99999.0; G.state["unlocks"] = []; G.state["kits"] = {}; G.state["plans17"] = true; G.state.hall_level = 5; G.state.player.level = 12; G.state["charts"] = [0, 1, 2, 3]; G.state.gold = 500000
		for zz in w.order: G.town(String(zz))["found"] = true
		for m in DB.ITEM_ORDER: G.state.items[m] = 60
		w.leave(); w.arrive("meadow"); await wait(0.6); Plans.take("meadow_2", hud); await wait(0.7); await shot("pl_got"); await wait(2.5); await shot("pl_got2"); await wait(6.0)
		hud.open_menu("Map"); await wait(0.6); hud.window.map_region = 0; hud.window.map_boss = ""; hud.window.rebuild(); await wait(0.5); await shot("pl_map")
		for id in ["meadow_1", "meadow_2", "forest_3"]: hud.window.map_boss = id; hud.window.rebuild(); await wait(0.5); await shot("pl_map_" + id)
		hud.window.map_boss = ""; hud.open_menu("Goals"); await wait(0.6); await shot("pl_goals"); hud.close_window(); await wait(0.2)
		w.arrive("home"); w.enter_shop(false); await wait(0.6)
		for b in G.state.buildings: if b.has("lvl"): b.lvl = 1
		hud.open_shop("smith") if hud.has_method("open_shop") else null; await wait(0.6); await shot("pl_smith"); hud.close_window(); await wait(0.2)
		var mill = null
		for b in G.state.buildings: if String(b.type) == "paper_mill": mill = b
		if mill != null: hud.open_building(mill); await wait(0.7); await shot("pl_mill"); hud.close_window(); await wait(0.2)
		for id in BossBook.ALL: if not id.begins_with("tundra") and not id.begins_with("crystal"): Plans.learn(id)
		DecorScreen.tab = "stations"; p.position = Vector2(w.shop_rect().get_center()) * 16.0; w._limits(); hud.open_decor(); await wait(0.8); await shot("pl_build")
		var ups: Array = Plans.upgrades(); print("UPGRADES ", ups)
		if not ups.is_empty():
			var u: Array = ups[0]; hud.decor.stations.explain_up(u[0], u[1]); await wait(0.4); await shot("pl_build_up"); hud.decor.pick_up(u[0], u[1]); await wait(0.5); await shot("pl_build_fit")
		get_tree().quit(); return
	if only_has("open280"): await _open280(main.world); get_tree().quit(); return      # 1.18.0: what is free in the open country, for art283_strew.py
	if only_has("scenes280"):                                          # 1.18.0: the small places of the open country (data/scenes): what of each could not be laid, and a picture of each: --zones=meadow,forest [--ids=a,b] [--night] [--wide] [--nolook]
		var F := OS.get_environment("PEEK_DIR"); var zs: Array = []; var ids: Array = []; var A_ := OS.get_cmdline_user_args()
		for a in A_:
			if a.begins_with("--zones="): zs = Array(a.split("=")[1].split(","))
			if a.begins_with("--ids="): ids = Array(a.split("=")[1].split(","))
		w.leave(); hud.visible = false; w.spawn_t = 99999.0; w.cam.position_smoothing_enabled = false; G.state.time = DB.DAY_LEN * (0.92 if A_.has("--night") else 0.45)
		for z in (zs if not zs.is_empty() else w.order):
			var L: Array = Scenes.of(z); print("SCENES ", z, ": ", L.size()); var y0: int = w.zone_y0(w.order.find(z))
			for s in L:
				if not ids.is_empty() and not ids.has(String(s.id)): continue
				var bad: Array = IslePlan.misses.filter(func(m): return String(m[0]) == "scene " + String(s.id)); print("  ", s.id, " '", s.name, "' at ", s.x, ",", s.y, ": ", (s.get("props", []) as Array).size(), " pieces, not laid: ", bad.map(func(m): return [m[1], int(m[2].x) - int(s.x), int(m[2].y) - y0 - int(s.y), m[3]]))
				if A_.has("--nolook"): continue
				p.position = w._free_near(Vector2(int(s.x) + 0.5, y0 + int(s.y) + 3.0) * 16.0); p.iframes = 99999.0; w._limits(); w._update_chunks(true); w.cam.reset_smoothing(); await wait(0.5); Scenes.tick(w); await wait(1.4)
				for cc in w.creatures: if is_instance_valid(cc): cc.queue_free()
				w.creatures.clear(); await wait(0.15); await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("%s/%s%s.png" % [F, String(s.id), "_night" if A_.has("--night") else ""])
				if A_.has("--wide"): var z0: Vector2 = w.cam.zoom; w.cam.zoom = z0 * 0.5; await wait(0.8); await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("%s/%s_wide.png" % [F, String(s.id)]); w.cam.zoom = z0
		print("SCENES done"); get_tree().quit(); return
	if only_has("walk170"):                                            # 1.7.0: a zone looked at from a list of places: --at=x:y,x:y in tiles of the zone (--zone=meadow)
		var F := OS.get_environment("PEEK_DIR"); var zn := "meadow"; var ats := ""      # also @village
		for a in OS.get_cmdline_user_args():
			if a.begins_with("--zone="): zn = a.split("=")[1]
			if a.begins_with("--at="): ats = a.split("=")[1]
		w.leave(); w.arrive(zn); hud.visible = false; G.state.time = DB.DAY_LEN * 0.45; w.spawn_t = 99999.0; w.cam.position_smoothing_enabled = false; var n170 := 0
		for q in ats.split(","):
			var xy := q.split(":"); var pst := Vector2.ZERO
			if q.begins_with("@"):                                         # "@meadow_lookout": a village, or "@chapel": the first place whose kind or key it is
				for o in w.pois: if (String(o.get("key", "")) == q.substr(1) or (String(o.kind) == q.substr(1) and String(o.get("biome", "")) == zn)) and pst == Vector2.ZERO: pst = Vector2(int(o.tx), int(o.ty) + 2)
				if xy.size() > 2: pst += Vector2(float(xy[1]), float(xy[2]))
			p.position = w._free_near((pst if pst != Vector2.ZERO else Vector2(float(xy[0]), float(xy[1] if xy.size() > 1 else "0") + w.zone_y0(w.order.find(zn)))) * 16.0); p.iframes = 99999.0; w._limits(); w._update_chunks(true); w.cam.reset_smoothing(); await wait(0.9)
			for cc in w.creatures: if is_instance_valid(cc): cc.queue_free()
			w.creatures.clear(); await wait(0.2); await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("%s/w%d.png" % [F, n170]); n170 += 1
		print("WALK done ", n170)
	if only_has("fx170"):                                              # 1.7.0: the drawn effects in the world: every element's ground strike at two sizes, every kind of blow, hits, deaths, a level gained
		var F := OS.get_environment("PEEK_DIR"); w.leave(); w.arrive("meadow"); var home: Vector2 = (Vector2(w.centers["meadow"]) + Vector2(0.5, 6.0)) * DB.TILE
		p.position = home; w._limits(); hud.visible = false; G.state.time = DB.DAY_LEN * 0.45; w.spawn_t = 99999.0; await wait(0.6)
		for cc in w.creatures: if is_instance_valid(cc): cc.queue_free()
		w.creatures.clear(); w.cam.reset_smoothing(); await wait(0.3)
		var shoot := func(nm: String, n: int, gap: float) -> void:
			for k in n:
				await wait(gap); await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("%s/%s_%d.png" % [F, nm, k])
		var E := ["fire", "frost", "nature", "storm", "water", "earth", "crystal", "shadow"]
		for i in 8: FxSheet.blast(w, home + Vector2(-240 + (i % 4) * 160, -70 + (i / 4) * 130), 26.0 if i % 2 else 50.0, E[i])
		await shoot.call("blast", 5, 0.09); await wait(1.0)
		for i in 8: FxSheet.blast(w, home + Vector2(-240 + (i % 4) * 160, -70 + (i / 4) * 130), 50.0 if i % 2 else 26.0, E[i])
		await shoot.call("blastb", 5, 0.09); await wait(1.0)
		var B := ["bite", "claw", "stab", "slash", "fist", "splat"]
		for i in 6:
			FxSheet.blow(w, B[i], home + Vector2(-250 + i * 100, -110), Vector2.RIGHT, ""); FxSheet.blow(w, B[i], home + Vector2(-250 + i * 100, -30), Vector2(-1, 1).normalized(), "fire"); FxSheet.blow(w, B[i], home + Vector2(-250 + i * 100, 60), Vector2.DOWN, "nature", true)
		await shoot.call("blow", 5, 0.045); await wait(0.6)
		var kinds := ["dew_slime", "thistle_boar", "foe_goblin", "clover_stag"]; var cs := []
		for i in 4: cs.append(w.spawn_creature(G.make_inst(kinds[i], 3, 1.0), home + Vector2(-150 + i * 100, -60)))
		await wait(0.2)
		for c in cs: if is_instance_valid(c): c.set_physics_process(false)
		for i in cs.size(): w.slashmark(cs[i].position + Vector2(0, -8), Vector2.RIGHT, 14.0 + 8.0 * (i % 2)); if i > 1: FxSheet.play(w.fx_root, "crit", cs[i].position + Vector2(0, -8), "magic_gold")
		await shoot.call("hit", 4, 0.04); await wait(0.4)
		for c in cs: if is_instance_valid(c): c._die()
		p._on_level(4)
		await shoot.call("die", 7, 0.1)
		await wait(1.0); FxSheet.play(w.fx_root, "coins", p.position + Vector2(40, 0), "gold")
		var hits := {}
		for i in w.prop_at.keys():
			var q: Dictionary = w.prop_at[i]; var hv := str(DB.props[q.id].get("harvest", ""))
			if q.alive and q.node and is_instance_valid(q.node) and hv not in ["", "<null>"] and absf(q.tx * 16 - p.position.x) < 300.0 and absf(q.ty * 16 - p.position.y) < 160.0: hits[hv] = int(hits.get(hv, 0)) + 1; q.hp = 1 if int(hits[hv]) % 3 != 2 else 99; w._damage_prop(i, q)
		print("FX170 props ", hits); await shoot.call("prop", 8, 0.09)
		print("FX170 done")
	if want("skillfilm"):                                              # every ability, frame by frame: eight moments of each, for looking at closely
		w.leave(); w.arrive("meadow"); p.position = (Vector2(w.centers["meadow"]) + Vector2(0.5, 3.0)) * DB.TILE; w._limits(); p.iframes = 9999.0; hud.visible = false; await wait(0.6)
		G.state.player.level = 20; G.state.player["skills"] = {}
		for id in DB.SKILLS: G.state.player.skills[id] = 3
		G.recalc(); G.state.time = DB.DAY_LEN * 3.45; w.spawn_t = 9999.0
		var film_ids: Array = ["rush", "slam", "cry", "hook", "firebolt", "nova", "spark", "starfall", "step", "knives", "smoke", "mark", "wolf", "vines", "totem", "stampede", "mend", "ward", "blink", "thorns"]
		for a_s in OS.get_cmdline_user_args():
			if a_s.begins_with("--skill="): film_ids = Array(a_s.split("=")[1].split(","))
		var home_f: Vector2 = (Vector2(w.centers["meadow"]) + Vector2(0.5, 3.0)) * DB.TILE
		for id in film_ids:
			for cc in w.creatures:
				if is_instance_valid(cc): cc.queue_free()
			w.creatures.clear(); await wait(0.2); p.position = home_f; w.cam.reset_smoothing()
			for k in 5:
				var a := TAU * k / 5.0 + 0.3; var near: bool = id in ["slam", "nova", "cry", "smoke", "thorns", "knives", "vines", "totem"]
				var fo = w.spawn_creature({"sp": DB.foes_by_biome["meadow"][k % 3], "v": 0, "mods": [], "lvl": 30}, home_f + (Vector2(cos(a), sin(a) * 0.6) * 44.0 if near else Vector2(70.0 + 14.0 * (k % 2), (k - 2) * 16.0)))
				fo.aggro = true; fo.max_hp = 1e7; fo.hp = 1e7; fo.set_physics_process(id in ["mark", "wolf", "stampede", "vines", "smoke", "nova"])
			G.state.player.bar = [id, "", "", "", "", ""]; p.mana = 999.0; p.skill_cd = {}; p.auto_aim = Vector2.RIGHT; p.aim = Vector2.RIGHT; p.state = Player.MOVE; p.hp = G.max_hp() * 0.4; await wait(0.35)
			p.try_skill(0); var t_prev := 0.0; var fi := 0
			for t_f in [0.03, 0.09, 0.16, 0.26, 0.42, 0.65, 1.0, 1.6]:
				await wait(t_f - t_prev); t_prev = t_f; await shot("film_%s_%d" % [id, fi]); fi += 1
			await wait(1.8)
		p.auto_aim = Vector2.ZERO; hud.visible = true
	if want("skillfilm2") or want("skillmeasure"):                     # 0.54.0: every ability at every frame. Run with --fixed-fps N so each frame is exactly 1/N s.
		# skillfilm2 saves a picture of every frame (/tmp/film3/<id>/<frame>.png, 560x340 screen pixels round the tamer) and a line of facts per frame.
		# skillmeasure (headless) stands a grid of dummies round the tamer and writes which were hurt, when, and by how much: the true area of each ability.
		var film = want("skillfilm2"); var fps_m = Engine.get_frames_per_second() if false else 60
		for a_s in OS.get_cmdline_user_args():
			if a_s.begins_with("--fps="): fps_m = int(a_s.split("=")[1])
		w.leave(); w.arrive("meadow"); var home_m: Vector2 = (Vector2(w.centers["meadow"]) + Vector2(0.5, 3.0)) * DB.TILE
		p.position = home_m; w._limits(); p.iframes = 99999.0; hud.visible = false; await wait(0.6)
		G.state.player.level = 20; G.state.player["skills"] = {}
		for id in DB.SKILLS: G.state.player.skills[id] = 3
		G.recalc(); G.state.time = DB.DAY_LEN * 3.45; w.spawn_t = 99999.0
		var ids_m: Array = ["rush", "slam", "cry", "hook", "firebolt", "nova", "spark", "starfall", "step", "knives", "smoke", "mark", "wolf", "vines", "totem", "stampede", "mend", "ward", "blink", "thorns"]
		for a_s in OS.get_cmdline_user_args():
			if a_s.begins_with("--skill="): ids_m = Array(a_s.split("=")[1].split(","))
		DirAccess.make_dir_recursive_absolute("/tmp/film3")
		var sfx_m := ""                                                    # --tag=x films into <id>x, beside an earlier take
		for a_s in OS.get_cmdline_user_args():
			if a_s.begins_with("--tag="): sfx_m = a_s.split("=")[1]
		for id in ids_m:
			for cc in w.creatures:
				if is_instance_valid(cc): cc.queue_free()
			w.creatures.clear(); await wait(0.3); p.position = home_m; w.cam.reset_smoothing()
			var foes: Array = []; var cell: Array = []
			if film:
				for k in 5:
					var a := TAU * k / 5.0 + 0.3; var near: bool = id in ["slam", "nova", "cry", "smoke", "thorns", "knives", "totem", "brawl"]
					var fo = w.spawn_creature({"sp": DB.foes_by_biome["meadow"][k % 3], "v": 0, "mods": [], "lvl": 30}, home_m + (Vector2(cos(a), sin(a) * 0.6) * 44.0 if near else Vector2(70.0 + 14.0 * (k % 2), (k - 2) * 16.0)))
					fo.aggro = true; fo.max_hp = 1e7; fo.hp = 1e7; foes.append(fo); cell.append(Vector2i(k, 0))      # they are left to act as they do in play: pulled, thrown back, rooted, and fighting back
			else:
				for gy in range(-5, 6):
					for gx in range(-5, 13):
						var at := Vector2(gx, gy) * 16.0
						if at.length() < 20.0: continue
						var fo = w.spawn_creature({"sp": DB.foes_by_biome["meadow"][0], "v": 0, "mods": [], "lvl": 30}, home_m + at)
						fo.aggro = true; fo.max_hp = 1e7; fo.hp = 1e7; fo.set_physics_process(false); foes.append(fo); cell.append(Vector2i(gx, gy))
			G.state.player.bar = [id, "", "", "", "", ""]; p.mana = 999.0; p.skill_cd = {}; p.auto_aim = Vector2.RIGHT; p.aim = Vector2.RIGHT; p.state = Player.MOVE; p.hp = G.max_hp() * 0.4; await wait(0.4)
			var hp0: Array = foes.map(func(f): return f.hp); var hits: Array = foes.map(func(_f): return 0); var dmg: Array = foes.map(func(_f): return 0.0); var first_f := -1; var last_f := -1
			var pos0: Vector2 = p.position; var hp_p: float = p.hp; var lines: PackedStringArray = []; var quiet := 0; var fr := 0
			if film: DirAccess.make_dir_recursive_absolute("/tmp/film3/" + id + sfx_m)
			get_viewport().warp_mouse(Vector2(6, 6))
			var used: bool = p.try_skill(0); var cap: int = 540 if film else fps_m * 9
			for a_s in OS.get_cmdline_user_args():
				if a_s.begins_with("--cap="): cap = int(a_s.split("=")[1])
			while fr < cap:
				if film:
					await RenderingServer.frame_post_draw
					var img: Image = get_viewport().get_texture().get_image(); var c := Vector2i(Vector2(img.get_size()) * 0.5) + Vector2i((home_m - w.cam.get_screen_center_position()) * 2.0)
					img.get_region(Rect2i(c.x - 200, c.y - 190, 560, 340)).save_png("/tmp/film3/%s%s/%03d.png" % [id, sfx_m, fr])
				else: await get_tree().process_frame
				var n_fx := 0; var hurt := 0
				for n in w.fx_root.get_children():
					if n is SkillFx: n_fx += 1
				for i in foes.size():
					if not is_instance_valid(foes[i]): continue
					if foes[i].hp < hp0[i] - 0.01:
						hits[i] += 1; dmg[i] += hp0[i] - foes[i].hp; hp0[i] = foes[i].hp; hurt += 1; last_f = fr
						if first_f < 0: first_f = fr
				lines.append("%03d state %d fx %d hurt %d moved %.0f,%.0f hp %.0f" % [fr, p.state, n_fx, hurt, p.position.x - pos0.x, p.position.y - pos0.y, p.hp - hp_p])
				quiet = quiet + 1 if (n_fx == 0 and hurt == 0 and p.state == Player.MOVE) else 0
				fr += 1
				if id != "brawl" and fr > fps_m / 3 and quiet > fps_m / 2: break
			var out := FileAccess.open("/tmp/film3/%s_%s%d.txt" % [id, "film" if film else "measure", fps_m], FileAccess.WRITE)
			var tot := 0.0; var n_hit := 0
			for i in foes.size():
				tot += dmg[i]
				if hits[i] > 0: n_hit += 1
			out.store_line("%s used %s frames %d fps %d first hit frame %d (%.2f s) last %d (%.2f s) foes hurt %d total damage %.0f tamer moved %.0f,%.0f healed %.0f" % [id, str(used), fr, fps_m, first_f, first_f / float(fps_m), last_f, last_f / float(fps_m), n_hit, tot, p.position.x - pos0.x, p.position.y - pos0.y, p.hp - hp_p])
			if not film:
				for gy in range(-5, 6):
					var row := ""
					for gx in range(-5, 13):
						var k := cell.find(Vector2i(gx, gy)); row += ("@" if gx == 0 and gy == 0 else " ") if k < 0 else ("." if hits[k] == 0 else str(mini(hits[k], 9)))
					out.store_line(row)
			for l in lines: out.store_line(l)
			out.close(); print("FILM2 ", id, " ", fr)
			var wait_m := 0
			while wait_m < fps_m * 3: await get_tree().process_frame; wait_m += 1
		p.auto_aim = Vector2.ZERO; hud.visible = true
	if only_has("m103"):                                               # 1.0.3: the Imbuing Altar in the back room and its window; the press that only prints and reprints
		var al = null; var pb = null
		for bb in G.state.buildings:
			if String(bb.type) == "imbue_altar": al = bb
			if String(bb.type) == "card_press": pb = bb
		print("M103 altar ", al)
		for bb in G.state.buildings:
			if al != null and absi(int(bb.tx) - int(al.tx)) <= 3 and absi(int(bb.ty) - int(al.ty)) <= 3: print("M103 near ", bb.type, " ", bb.tx, ",", bb.ty, " ", DB.fix(String(bb.type), int(bb.get("rot", 0))).get("tw"), "x", DB.fix(String(bb.type), int(bb.get("rot", 0))).get("th"))
		G.state.items["paper"] = 30
		for k in ["ink_c", "ink_m", "ink_y", "ink_k"]: G.state.items[k] = 400
		G.state.packs.clear()
		var zs := ["meadow", "forest", "coast", "autumn", "swamp", "desert", "steppe"]
		for i in 40: G.state.packs.append({"b": zs[i % zs.size()], "g": 1 + (i * 7 % 5) if i % 3 != 0 else 1})
		Kit.cards("meadow", 1, 3); Kit.cards("forest", 1, 2); Kit.cards("coast", 2, 1)
		if al != null:
			hud.open(BuildingWindow.new(hud, al)); await wait(0.6); await shot("m103_altar"); _size("altar", hud.window)
			hud.window.imbue_sel = "3"; hud.window.rebuild(); await wait(0.5); await shot("m103_altar_forest"); hud.close_window(false)
			var keep_p: Array = G.state.packs.duplicate(); G.state.packs.clear()
			hud.open(BuildingWindow.new(hud, al)); await wait(0.5); await shot("m103_altar_empty"); _size("altar empty", hud.window); hud.close_window(false); G.state.packs = keep_p
			w.enter_shop(); await wait(0.8)
			p.position = Vector2((int(al.tx) + 6) * 16, (int(al.ty) + 6) * 16); w.cam.reset_smoothing(); hud.visible = false; await wait(0.6); await shot("m103_room"); await wait(0.25); await shot("m103_room_b"); hud.visible = true
		if pb == null: pb = {"uid": G.uid(), "type": "card_press", "lvl": 2, "fit": [], "tx": 0, "ty": 0, "rot": 0}; G.state.buildings.append(pb)
		hud.open(BuildingWindow.new(hud, pb)); await wait(0.5); await shot("m103_press"); _size("press", hud.window)
		hud.window.press_tab = "Staff and equipment"; hud.window.rebuild(); await wait(0.4); await shot("m103_press_staff"); _size("press staff", hud.window)
		hud.window.press_tab = "Reprint"; hud.window.rebuild(); await wait(0.4); await shot("m103_press_reprint"); hud.close_window(false)
	if only_has("things180"):                                         # 1.8.0: what moves, bursts, falls and is switched underground; and the tall rock out of doors
		hud.toasts.visible = false; hud.close_window()
		var go8 := func(at: Vector2) -> void: p.position = w._free_near(at); p.iframes = 99999.0; w._limits(); w._update_chunks(true); w.cam.reset_smoothing(); await wait(0.5); w._poi_tick()
		for zz in (["autumn"] if OS.get_cmdline_user_args().has("--short") else ["autumn", "fungal", "barrens", "tundra"]):
			var mm: Dictionary = w.mouth_of(zz); w.arrive(zz); await wait(0.3); p.position = Vector2(int(mm.tx) * 16 + 8, (int(mm.ty) + 1) * 16 + 8); w._limits(); await wait(0.3); w.enter(mm); p.iframes = 99999.0; await wait(0.4)
			var want: String = {"autumn": "roller", "fungal": "puff", "barrens": "switch", "tundra": "icicle"}[zz]
			var some: Array = (w.zone.pois as Array).filter(func(q): return String(q.kind) == want); var q8: Dictionary = some[2 if want != "roller" else 0]; var at8 := Vector2(int(q8.tx) * 16 + 8, int(q8.ty) * 16 + 12)
			print("S92 THINGS ", zz, " ", w.task_here(), " goal ", w.delve_goal())
			match want:
				"roller":
					await go8.call(at8 + Vector2(40, 30))
					for n in w.live[q8.id]:
						if n is UnderThing:
							n.stage = 1; n.spr.visible = true; n.gone = n.whole * 0.7
							for k in 3: Net.beat = -n.off + n.rest + n._roll_time() * (0.5 + 0.12 * k); n._process(0.02); await shot("things_%s_%d" % [zz, k])
				"puff":
					await go8.call(at8 + Vector2(20, 10))
					for k in 5: await wait(0.3); await shot("things_%s_%d" % [zz, k])
				"icicle":
					await go8.call(at8 + Vector2(20, 20))
					for n in w.live[q8.id]:
						if n is UnderThing: n.off = -Net.beat
					for n in w.live[q8.id]:
						if n is UnderThing:
							for k in 14:
								Net.beat += 0.1; n._process(0.1)
								if k in [1, 7, 11, 12]: await shot("things_%s_%d" % [zz, k])
				"switch":
					await go8.call(at8 + Vector2(-10, 30)); await shot("things_%s_0" % zz); w._poi_use(q8); await wait(0.3); await shot("things_%s_1" % zz)
			if OS.get_cmdline_user_args().has("--short"): print("S92 done"); get_tree().quit(); return
			var gt8: Dictionary = (w.zone.pois as Array).filter(func(q): return q.kind == "dgate")[0]
			await go8.call(Vector2(int(gt8.tx) * 16 + 8, int(gt8.ty) * 16 + 52)); await shot("things_%s_gate" % zz); w.leave(); await wait(0.2)
		var n8 := 0
		for q in w.pois:
			if q.kind == "pass" and n8 < 2: n8 += 1; await go8.call(Vector2(int(q.tx) * 16 + 8, int(q.ty) * 16 + 70)); await shot("things_ridge_%d" % n8)
		var seen8 := 0
		for ty8 in range(200, World.OH - 200, 37):                       # wherever rock stands out of doors with open ground south of it
			for tx8 in range(200, World.N - 200, 41):
				if seen8 >= 3 or not w.rock_ids.has(w.ground[ty8 * World.N + tx8]) or w.solid[(ty8 + 6) * World.N + tx8] != 0: continue
				seen8 += 1; await go8.call(Vector2(tx8 * 16 + 8, ty8 * 16 + 104)); await shot("things_ridge_%d" % seen8)
		print("S92 THINGS done"); get_tree().quit(); return
	if only_has("ess180"):                                            # 1.8.0: essence by rarity: the altar's page, the bag's page
		hud.toasts.visible = false
		for b in ["forest", "autumn", "coast"]: G.town(b).found = true
		G.state["packs"] = []; G.bag().packs.clear(); G.state.items["paper"] = 30
		for q in [[1, 22], [2, 6], [3, 2]]:
			for k in int(q[1]): G.state.packs.append({"b": G.ESS, "g": int(q[0])}); G.bag().packs.append({"b": G.ESS, "g": int(q[0])})
		Kit.cards(G.ESS, 1, 8); G.state.packs.append_array([{"b": G.ESS, "g": 1}, {"b": G.ESS, "g": 1}])
		var al8 = null
		for bb in G.state.buildings:
			if String(bb.type) == "imbue_altar": al8 = bb
		hud.open_building(al8); await wait(0.6); await shot("ess_altar"); hud.close_window(false)
		hud.open(MenuWindow.new(hud, "Essence")); await wait(0.6); await shot("ess_bag"); print("S92 done"); get_tree().quit(); return
	if only_has("net190"):                                           # 1.9.0: playing together: the screens
		G.settings["net_games"] = [{"code": "7KQ2-M4XR", "n": "Birchwood", "by": "Mia"}, {"code": "9TRB-0ACD", "n": "Foxglove Cards", "by": "Theo"}]; G.save_game()
		main.show_title(); await wait(0.8); main.title._together(); Net.meet.near["192.168.1.7"] = {"n": "Larkspur", "by": "Sam", "topic": "x", "v": "", "p": 1, "k": 1, "at": Time.get_ticks_msec() + 600000}; await wait(1.4); await shot("net_title")
		main.title.back_in("7KQ2-M4XR"); await wait(0.6); await shot("net_back"); Net.stop_looking(); DirAccess.copy_absolute(G.save_path(0), G.backup_path(0)); main.title._load_panel(); await wait(0.4); await shot("net_load"); return
	if only_has("land190"):                                          # 1.9.0: every blimp landing, and gathering patches: --zones=a,b --what=st|gd|sm [--night]
		var hl = main.hud; var wl = hl.world; var pl0 = wl.player; hl.close_window(false); if wl.in_shop(): wl.leave()
		for m9 in Landing.misses: print("LEFT OUT of a landing's yard: ", m9)      # 1.18.0: what would have stood on a road or in water (none, when the land and the yards agree)
		G.state.time = DB.DAY_LEN * (1.0 + 23.0 / 24.0 if OS.get_cmdline_user_args().has("--night") else 1.5); hl.root.visible = false; var zs9: Array = DB.ZONE_ORDER; var wh := "st"
		for a9 in OS.get_cmdline_user_args():
			if a9.begins_with("--zones="): zs9 = Array(a9.substr(8).split(","))
			if a9.begins_with("--what="): wh = a9.substr(7)
		for z9 in zs9:
			var at9: Array = []
			if wh == "st": at9 = wl.zone_stations(z9).map(func(si): return wl.dock_pos(z9, si) + Vector2(0, 10))
			else:
				var src9: Array = (wl.gardens.map(func(g): return g.tiles) if wh == "gd" else wl.placed.keys().filter(func(i9): return String(wl.placed[i9]).ends_with("_big")).map(func(i9): return [i9])).filter(func(ts): return not ts.is_empty() and wl.biome_at(Vector2(ts[0] % World.N * 16, ts[0] / World.N * 16)) == z9)
				for q9 in src9.slice(0, 4): at9.append(q9.reduce(func(m9, i9): return m9 + Vector2(i9 % World.N * 16 + 8, i9 / World.N * 16 + 8) / q9.size(), Vector2.ZERO))
			for k9 in at9.size():
				wl.arrive(z9); pl0.position = at9[k9]; pl0.iframes = 99999.0; pl0.visible = wh == "st"; wl._limits(); wl._update_chunks(true); wl.cam.reset_smoothing(); await wait(0.5)
				for c9 in wl.creatures: if is_instance_valid(c9): c9.queue_free()
				await shot("%s_%s_%d" % [wh, z9, k9])
		return
	if only_has("ext"):                                              # 1.17.0: a look written on the spot: --file=/tmp/x.gd, a script whose run(pk) is awaited (pk is this node: shot, wait, main)
		var fx := ""
		for ax in OS.get_cmdline_user_args(): if ax.begins_with("--file="): fx = ax.split("=")[1]
		var gx := GDScript.new(); gx.source_code = FileAccess.get_file_as_string(fx)
		if gx.reload() == OK: await gx.new().run(self)
		print("HARV done"); get_tree().quit(); return
	if only_has("harvest200"): await _harvest200(); get_tree().quit(); return
	if only_has("gate200"): await _gate200(); get_tree().quit(); return
	if only_has("dock200"): G.state.time = DB.DAY_LEN * (1.0 + 23.0 / 24.0); main.hud.open_blimp(); await wait(0.5); await shot("dock_night"); return
	if only_has("sky200"): await _sky200(); get_tree().quit(); return
	if only_has("run200"): await _run200(); get_tree().quit(); return
	if only_has("size200"): await _shopsize200(); get_tree().quit(); return
	if only_has("float200"): await _float200(); get_tree().quit(); return
	if only_has("calm200"): await _calm200(); get_tree().quit(); return
	if only_has("town200"): await _town200(); get_tree().quit(); return
	if only_has("wild200"): await _wild200(); get_tree().quit(); return
	if only_has("tags211"): await _tags211(); get_tree().quit(); return
	if only_has("shine212"): await _shine212(); get_tree().quit(); return
	if only_has("heavy300"): await _heavy300(); get_tree().quit(); return
	if only_has("arms220"): await _arms220(); get_tree().quit(); return
	if only_has("spirit230"): await _spirit230(); get_tree().quit(); return
	if only_has("show220"): await _show220(); get_tree().quit(); return
	if only_has("gear220"): await _gear220(); get_tree().quit(); return
	if only_has("gold230"): _gold230(); get_tree().quit(); return
	if only_has("bench220"): await _bench220(); get_tree().quit(); return
	if only_has("door211"): await _door211(); get_tree().quit(); return
	if only_has("ore211"): await _ore211(); get_tree().quit(); return
	if only_has("faces211"): await _faces211(); get_tree().quit(); return
	if only_has("hud211"): await _hud211(); get_tree().quit(); return
	if only_has("beat211"): await _beat211(); get_tree().quit(); return
	if only_has("prize211"): await _prize211(); get_tree().quit(); return
	if only_has("bar211"): await _bar211(); get_tree().quit(); return
	if only_has("dec211"): await _dec211(); get_tree().quit(); return
	if only_has("dress211"): await _dress211(); get_tree().quit(); return
	if only_has("face210"): await _face210(); get_tree().quit(); return
	if only_has("size190"): await _size190(); get_tree().quit(); return                 # 1.9.0: the interface larger than normal
	if only_has("names190"):                                         # 1.9.0: names on the town's map and in the stock
		var hud_n = main.hud; var wn = hud_n.world; hud_n.close_window(false); var kn := 0
		for id in DB.ITEM_ORDER: kn += 1; if kn % 3 == 0: G.bag_add(id, 3 + kn % 11)
		for id in DB.ITEM_ORDER: G.add(id, 5 + (kn * 7) % 60)
		if wn.in_shop(): wn.leave()
		wn.arrive("city") if wn.isle_at(wn.player.position) != "city" else null; await wait(0.4); hud_n.open_menu("Map"); await wait(0.5); await shot("n_map"); hud_n.window.go("Bag"); await wait(0.2); hud_n.window.bag_view = "stock"; hud_n.window.rebuild(); await wait(0.3); await shot("n_stock"); print("S92 CUTS ", UIKit.cuts(hud_n.window))
		hud_n.close_window(false); hud_n.open(ShelfWindow.new(hud_n)); await wait(0.4); await shot("n_shelf"); hud_n.close_window(false); return
	if only_has("gear190"): await _gear190(); get_tree().quit(); return                 # 1.9.0: the powers of gear: how they look, and how they read
	if only_has("habits180"):                                         # 1.8.0: what each habit looks like
		hud.toasts.visible = false; hud.close_window(); w.arrive("meadow"); await wait(0.3); p.iframes = 99999.0; var hb0: Vector2 = w._free_near(p.position + Vector2(0, 40)); p.position = hb0; w._limits(); w.cam.reset_smoothing()
		for c in w.creatures.duplicate():
			if is_instance_valid(c): c.queue_free()
		w.creatures.clear(); await wait(0.2); var row8 := [["foe_snapper", -120, -40], ["foe_troll", -60, -44], ["foe_cinder", 0, -50], ["foe_prismeye", 60, -56], ["foe_ghoul", 110, -30], ["foe_bonepicker", -90, 44], ["foe_rotter", -20, 54], ["foe_magmahound", 50, 48]]; var made8 := {}
		for q in row8:
			var c: Creature = w.spawn_creature(G.make_inst(String(q[0]), 8, 1.0), hb0 + Vector2(float(q[1]), float(q[2]))); c.set_physics_process(false); c.aggro = true; c.state = Creature.S_CHASE; c.cd = 99.0; made8[String(q[0])] = c
		made8.foe_snapper.habit.guard = Vector2(1, 0.4).normalized(); made8.foe_cinder.habit.on = 1.4; made8.foe_prismeye.habit.cd = 0.0; made8.foe_prismeye.habit.tick(0.1, p, Vector2(60, 0), 60.0)
		made8.foe_bonepicker.take_hit(1e5, Vector2(-60, 0), false); made8.foe_bonepicker.habit.on = 1.2; made8.foe_rotter.take_hit(1e5, Vector2.ZERO, false); made8.foe_magmahound.hp = 1.0; made8.foe_magmahound.habit.used = true
		for k in 3: var fl := UnderThing.new(); fl.world = w; fl.kind = "flame"; fl.dmg = 1.0; fl.position = made8.foe_magmahound.position + Vector2(20 + k * 16, 6); w.ents.add_child(fl)
		for c in made8.values():
			if is_instance_valid(c): c.show_bar = 5.0; c.queue_redraw()
		await wait(0.35); await shot("habits"); print("S92 done"); get_tree().quit(); return
	if only_has("under180"):                                            # 1.8.0: underground: a zone's dungeon and its two caves, each chamber in turn (--zones=autumn,meadow; --bright without the dark; --what=delve or cave; --max=n pictures each)
		var zu: Array = ["autumn"]; var what_u := ""; var max_u := 99; var bright := OS.get_cmdline_user_args().has("--bright"); hud.toasts.visible = false; hud.close_window()
		for a2 in OS.get_cmdline_user_args():
			if a2.begins_with("--zones="): zu = Array(a2.split("=")[1].split(","))
			if a2.begins_with("--what="): what_u = a2.split("=")[1]
			if a2.begins_with("--max="): max_u = int(a2.split("=")[1])
		for z in zu:
			var ways := []
			if G.has_dungeon(z) and what_u != "cave": ways.append(w.mouth_of(z))
			for q in w.pois: if q.kind == "cave" and String(q.get("biome", "")) == z and what_u != "delve": ways.append(q)
			for q in ways:
				if not w.zone.is_empty(): w.leave()
				w.arrive(z); w.spawn_t = 99999.0; await wait(0.2); w.enter(q); p.iframes = 99999.0; w.cam.position_smoothing_enabled = false
				var name_u := "%s_%s" % [z, "delve" if q.kind == "mouth" else "cave%d" % int(q.slot)]; var spots: Array = [["in", Vector2i(w.zone.entry)]]
				for r in w.zone.get("rooms", []): spots.append([String(r.get("name", r.get("theme", "room"))), Vector2i(r.c)])
				if w.zone.has("lair"): spots.append(["lair", Vector2i(w.zone.lair)])
				for k in mini(spots.size(), max_u):
					p.position = w._free_near(Vector2(spots[k][1]) * 16.0 + Vector2(8, 24)); p.iframes = 99999.0; w._limits(); w._update_chunks(true); w.cam.reset_smoothing(); await wait(0.7)
					if bright: w.lighting.visible = false; w.modulate_node.color = Color.WHITE
					w.hud.visible = false; await shot("%s_%02d_%s" % [name_u, k, String(spots[k][0])]); w.hud.visible = true
				print("S92 UNDER ", name_u, " ", String(w.zone.get("name", "")), " rooms ", spots.size())
		get_tree().quit(); return
	if only_has("d110"):                                               # 1.1.0: every zone's dungeon and every cave, checked for its gates and ways and drawn as a chart; then the look of one of each
		var zl: Array = DB.ZONE_ORDER.duplicate(); var look_z := "meadow"
		for a2 in OS.get_cmdline_user_args():
			if a2.begins_with("--zone="): zl = Array(a2.split("=")[1].split(","))
			if a2.begins_with("--look="): look_z = a2.split("=")[1]
		if not G.has_dungeon(look_z): look_z = "autumn"
		var reach := func(info: Dictionary, shut: Array) -> Dictionary:      # every tile that can be walked to from the way in, with these gates shut
			var r: Rect2i = info.rect; var pl: PackedByteArray = info.plan; var seen := {}; var block := {}
			for q in info.pois:
				if q.kind == "dgate" and (String(q.get("need", "boss")) in shut):
					for tt in q.tiles: block[Vector2i(tt)] = true
			var todo: Array = [Vector2i(info.entry)]; seen[Vector2i(info.entry)] = true
			while not todo.is_empty():
				var c: Vector2i = todo.pop_back()
				for d in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
					var n2: Vector2i = c + d; var lx := n2.x - r.position.x; var ly := n2.y - r.position.y
					if lx < 0 or ly < 0 or lx >= r.size.x or ly >= r.size.y or seen.has(n2) or block.has(n2) or not (pl[ly * r.size.x + lx] in [1, 2]): continue
					seen[n2] = true; todo.append(n2)
			return seen
		var chart := func(info: Dictionary, name: String) -> void:
			var r: Rect2i = info.rect; var pl: PackedByteArray = info.plan; var im := Image.create(r.size.x * 3, r.size.y * 3, false, Image.FORMAT_RGB8); im.fill(Color("17131c"))
			for y in r.size.y:
				for x in r.size.x:
					var v := pl[y * r.size.x + x]
					if v > 0: im.fill_rect(Rect2i(x * 3, y * 3, 3, 3), Color("6d6478") if v == 1 else (Color("8c8496") if v == 2 else Color("3d7fae")))
			for q in info.pois:
				var col: Color = {"room": Color("e04848"), "trap": Color("ffd24a"), "chest": Color("7dff8a"), "dgate": Color("ff8ad8"), "stairs": Color("ffffff"), "spring": Color("6ae0d0"), "dboss": Color("ff5a00")}.get(String(q.kind), Color("999999"))
				if q.get("warden", false): col = Color("ff00ff")
				var sz := 7 if q.kind in ["room", "chest", "dgate", "dboss", "stairs"] else 3
				im.fill_rect(Rect2i((int(q.tx) - r.position.x) * 3 + 1 - sz / 2, (int(q.ty) - r.position.y) * 3 + 1 - sz / 2, sz, sz), col)
			im.save_png(PEEK + "/chart_%s.png" % name)
		var bad := 0
		for zb in zl:
			if not G.has_dungeon(zb): continue
			var mo: Dictionary = w.mouth_of(zb); var info: Dictionary = w._gen_delve(mo); w.blocks[int(mo.slot)] = info; var b0 := String(zb)
			var k1 := "ward1_" + b0; var k2 := "ward2_" + b0
			var r0: Dictionary = reach.call(info, [k1, k2, "boss"]); var r1: Dictionary = reach.call(info, [k2, "boss"]); var r2: Dictionary = reach.call(info, ["boss"]); var r3: Dictionary = reach.call(info, [])
			var low_ok: bool = r0.has(Vector2i(info.low[0])) and r0.has(Vector2i(info.low[1])); var mid_shut: bool = not r0.has(Vector2i(info.mid)); var mid_ok: bool = r1.has(Vector2i(info.mid)); var hall_shut: bool = not r1.has(Vector2i(info.hall))
			var hall_ok: bool = r2.has(Vector2i(info.hall)); var lair_shut: bool = not r2.has(Vector2i(info.lair)); var lair_ok: bool = r3.has(Vector2i(info.lair))
			var bands := 0; var traps := 0; var chests := 0; var lost := 0; var gates := 0
			for q in info.pois:
				if q.kind == "room": bands += 1
				if q.kind == "trap": traps += 1
				if q.kind == "chest": chests += 1
				if q.kind == "dgate": gates += 1
				if q.kind in ["room", "chest", "trap", "spring"] and not r3.has(Vector2i(int(q.tx), int(q.ty))) and not r3.has(Vector2i(int(q.tx), int(q.ty) + 1)): lost += 1
			var okay: bool = low_ok and mid_shut and mid_ok and hall_shut and hall_ok and lair_shut and lair_ok and lost == 0 and chests == 3 and gates == 5
			if not okay: bad += 1
			print("D110 delve %-9s %s  bands %d foes %d traps %d chests %d gates %d  low %s mid_shut %s mid %s hall_shut %s hall %s lair_shut %s lair %s lost %d" % [zb, "ok " if okay else "BAD", bands, int(info.foes), traps, chests, gates, low_ok, mid_shut, mid_ok, hall_shut, hall_ok, lair_shut, lair_ok, lost])
			chart.call(info, "delve_" + b0)
		for q in w.pois:
			if q.kind != "cave" or not (String(q.get("biome", "")) in zl): continue
			var info: Dictionary = w._gen_grotto(q); w.blocks[int(q.slot)] = info; var r3: Dictionary = reach.call(info, [])
			var bands := 0; var traps := 0; var chests := 0; var lost := 0
			for qq in info.pois:
				if qq.kind == "room": bands += 1
				if qq.kind == "trap": traps += 1
				if qq.kind == "chest": chests += 1
				if qq.kind in ["room", "chest", "trap"] and not r3.has(Vector2i(int(qq.tx), int(qq.ty))) and not r3.has(Vector2i(int(qq.tx), int(qq.ty) + 1)): lost += 1
			var okay: bool = lost == 0 and chests == 2 and bands == 4 and r3.has(Vector2i(info.hoard)) and r3.size() > 900
			if not okay: bad += 1
			print("D110 cave  %-9s slot %d shape %d %s  floor %d bands %d foes %d traps %d chests %d lost %d" % [String(q.biome), int(q.slot), int(q.get("shape", 0)), "ok " if okay else "BAD", r3.size(), bands, int(info.foes), traps, chests, lost])
			chart.call(info, "cave_%d" % int(q.slot))
		print("D110 DONE bad ", bad)
		if OS.get_cmdline_user_args().has("--nolook"): get_tree().quit(); return
		hud.toasts.visible = false; hud.close_window(); if not w.zone.is_empty(): w.leave()
		var mo2: Dictionary = w.mouth_of(look_z); w.arrive(look_z); await wait(0.4)
		p.position = Vector2(int(mo2.tx) * 16 + 8, (int(mo2.ty) + 1) * 16 + 8); w._limits(); await wait(0.5); w.enter(mo2); p.iframes = 99999.0
		var go := func(tile: Vector2i, name: String, secs := 1.4) -> void:
			p.position = w._free_near(Vector2(tile.x * 16 + 8, tile.y * 16 + 8)); p.iframes = 99999.0; w._limits(); w._update_chunks(true); w.cam.reset_smoothing(); await wait(secs); await shot(name)
		var first := {}
		for q in w.zone.pois:
			var kk := String(q.kind) + ("_warden" if q.get("warden", false) else "") + ("_" + String(q.get("plan", "")) if q.has("plan") else "") + ("_bait" if q.get("ambush", false) else "")
			if not first.has(kk): first[kk] = q
		for kk in ["trap", "dgate", "room_warden", "room_lookout", "room_lurk", "room_patrol", "chest", "chest_bait"]:
			if first.has(kk): await go.call(Vector2i(int(first[kk].tx), int(first[kk].ty) + (3 if kk in ["dgate", "chest", "chest_bait"] else 5)), "d110_%s_%s" % [look_z, kk], 2.3 if kk.begins_with("room") else 1.4)
		w.leave(); await wait(0.5)
		for q in w.pois:
			if q.kind == "cave" and String(q.get("biome", "")) == look_z:
				p.position = Vector2(int(q.tx) * 16 + 8, (int(q.ty) + 1) * 16 + 8); w._limits(); await wait(0.5); w.enter(q); p.iframes = 99999.0; w.cam.reset_smoothing(); await wait(1.2); await shot("d110_cave_in")
				var n3 := 0
				for qq in w.zone.pois:
					if qq.kind in ["room", "chest"]: n3 += 1; await go.call(Vector2i(int(qq.tx), int(qq.ty) + 4), "d110_cave_%d_%s" % [n3, String(qq.get("plan", qq.kind))], 2.0)
				break
		get_tree().quit(); return
	if only_has("h110"):                                               # 1.1.0: choosing a class; the Hero page with crafted and zone gear, points to spend
		hud.open(ClassWindow.new(hud)); await wait(0.6); await shot("h110_class"); _size("class", hud.window)
		hud.window.pick = "rogue"; hud.window._fill(); await wait(0.4); await shot("h110_class_rogue"); hud.window.choose(); await wait(0.4)
		G.state.player.level = 9; G.state.player["gear"] = ["head_2", "body_2", "hands_1", "feet_2", "charm_1"]; G.equip("head_2"); G.equip("body_2"); G.equip("feet_2")
		for zb in ["meadow", "forest", "autumn"]:
			for gid in DB.zone_armor_ids(zb) + DB.zone_weapon_ids(zb): G.gain_gear(String(gid))
		G.add_weapon("greatsword", 2); G.recalc()
		hud.open_menu("Gear"); await wait(0.6); await shot("h110_hero"); _size("hero", hud.window)
		hud.window.hero_item = "autumn:2"; hud.window.rebuild(); await wait(0.4); await shot("h110_hero_zw"); _size("hero zw", hud.window)
		G.take_zw("autumn:2"); for sl in ["head", "body", "hands", "feet"]: G.equip(DB.zone_armor_id("autumn", 1, sl))
		G.stat_add("finesse", 3); hud.window.gear_sel = "body"; hud.window.hero_item = "body_104"; hud.window.rebuild(); await wait(0.5); await shot("h110_hero_set"); _size("hero set", hud.window)
		print("H110 class ", G.hero_class(), " pts ", G.stat_points(), " set ", G.zone_set(), " dmg ", G.weapon_damage(), " hp ", G.max_hp(), " hand ", G.zw_hand())
		hud.close_window(false); w.arrive("autumn"); await wait(0.5); p.refresh_weapon(); p._wear(); hud.visible = false; w.spawn_t = 99999.0; await wait(0.8); await shot("h110_world")
		hud.visible = true
	if only_has("a111"):                                               # 1.1.1: every zone set on the hero, close up; the bag with gear in it; the class's own skills
		if G.hero_class() == "": G.pick_class("knight")
		G.state.player.level = 40; w.spawn_t = 99999.0; p.iframes = 99999.0; hud.visible = false; w.cam.zoom = Vector2(3, 3); G.state.time = DB.DAY_LEN * 0.45
		if not G.state.player.has("equip"): G.state.player["equip"] = {}
		for zi in DB.ZONE_ORDER.size():
			for si in 2:
				for sl in ["head", "body", "hands", "feet"]: G.state.player.equip[sl] = DB.zone_armor_id(String(DB.ZONE_ORDER[zi]), si, sl)
				var zid := "%s:%d" % [DB.ZONE_ORDER[zi], si * 2]; G.state.player["zhand"] = zid; G.state.player.weapon = String(DB.zone_weapon(zid).type); G.recalc(); p.refresh_weapon(); p._wear(); await wait(0.35); await shot("a111_set_%02d" % (zi * 2 + si))
		w.cam.zoom = Vector2.ONE; hud.visible = true; G.state.player.equip.clear(); G.state.player["gear"] = []; G.state.player.erase("zhand"); G.state.player.weapon = "sword"
		for zb in ["meadow", "swamp", "volcanic"]:
			for gid in DB.zone_armor_ids(zb) + DB.zone_weapon_ids(zb): G.gain_gear(String(gid))
		G.recalc(); hud.open_menu("Bag"); await wait(0.6); await shot("a111_bag"); _size("bag", hud.window)
		var tile: Node = hud.window.find_child("Gear_swamp-0", true, false)
		if tile != null: tile.pressed.emit(); await wait(0.4); await shot("a111_bag_gear"); _size("bag gear", hud.window)
		for gn in ["head_118", "body_118", "head_102", "feet_100", "hands_108"]:      # 1.3.0: armor shown large in the panel
			hud.window.bag_sel = gn; hud.window.rebuild(); await wait(0.4); await shot("a111_big_" + gn); _size("bag " + gn, hud.window)
		hud.open_menu("Skills"); await wait(0.6); await shot("a111_skills"); _size("skills", hud.window)
		hud.open_menu("Gear"); await wait(0.6); await shot("a111_hero"); _size("hero", hud.window)
		hud.close_window(false); hud.open(ClassWindow.new(hud)); await wait(0.6); await shot("a111_class"); _size("class", hud.window)
		get_tree().quit(); return
	if only_has("play111"):                                            # 1.1.1: a played run. Nothing is called for the hero: he is steered with the move keys, aimed with the mouse, and fights with the attack button, an ability key and the potion key
		if G.hero_class() == "": G.pick_class("knight")
		G.state.player.level = 8; G.state.player["gear"] = ["head_2", "body_2", "hands_1", "feet_2"]; for g8 in ["head_2", "body_2", "hands_1", "feet_2"]: G.equip(g8)
		G.learn("bash"); G.bind_skill("bash", 0); G.recalc(); G.state.time = DB.DAY_LEN * 0.4; w.arrive("meadow"); await wait(0.8); p.hp = G.max_hp()
		var seen_c := {}
		var run := {"kills": 0, "swings": 0, "casts": 0, "potions": 0, "hurt": 0.0}
		var went := {}                                                  # places already walked to
		var goal_all: Callable = func() -> Array:
			var out := []
			for q in w.zone.get("pois", []):
				if String(q.kind) in ["room", "dboss", "dcaptain", "captain", "chest", "vault"] and not bool(q.get("done", false)) and not bool(q.get("open", false)) and not went.has(Vector2i(int(q.tx), int(q.ty))): out.append(Vector2(int(q.tx) * 16 + 8, int(q.ty) * 16 + 8))
			return out
		var step_to := func(cands: Array) -> Vector2:                   # the way there on foot: the first stretch of the shortest walk to the nearest of these places (INF: none can be walked to)
			var s0 := Vector2i(floori(p.position.x / 16.0), floori(p.position.y / 16.0)); var want_t := {}
			for cv in cands: want_t[Vector2i(floori(cv.x / 16.0), floori(cv.y / 16.0))] = true
			var from := {s0: s0}; var q := [s0]; var qi := 0; var hit := Vector2i(-99999, 0)
			while qi < q.size() and qi < 9000:
				var c0: Vector2i = q[qi]; qi += 1
				if want_t.has(c0): hit = c0; break
				for d0 in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
					var n0: Vector2i = c0 + d0
					if from.has(n0) or (w.blocked(Vector2(n0.x * 16 + 8, n0.y * 16 + 8)) and not want_t.has(n0)): continue
					from[n0] = c0; q.append(n0)
			if hit.x == -99999: return Vector2.INF
			var chain := [hit]
			while chain[-1] != s0: chain.append(from[chain[-1]])
			var nx: Vector2i = chain[maxi(0, chain.size() - 3)]; return Vector2(nx.x * 16 + 8, nx.y * 16 + 8)
		var drive := func(secs: float, goal: Callable, want: Callable) -> void:
			var t_end := Time.get_ticks_msec() + int(secs * 1000.0); var last: Vector2 = p.position; var last_t := Time.get_ticks_msec(); var side := 0.0; var tg = null; var hp0: float = p.hp; var cast_t := 0; var way := Vector2.INF; var way_t := 0; var near_dbg := []
			while Time.get_ticks_msec() < t_end and not p.dead and not want.call():
				if tg != null and (not is_instance_valid(tg) or tg.state == Creature.S_DEAD): tg = null
				for c in w.creatures:
					if not is_instance_valid(c) or c.inst.has("ward"): continue
					var cid: int = c.get_instance_id()
					if c.state != Creature.S_DEAD: seen_c[cid] = 1
					elif int(seen_c.get(cid, 0)) == 1: seen_c[cid] = 2; run.kills += 1
				if tg == null:
					var best: float = 260.0 if w.zone.is_empty() else 190.0
					for c in w.creatures:
						if is_instance_valid(c) and c.state != Creature.S_DEAD and not c.inst.has("ward") and c.position.distance_to(p.position) < best: best = c.position.distance_to(p.position); tg = c
				for q in w.zone.get("pois", []):
					if Vector2(int(q.tx) * 16 + 8, int(q.ty) * 16 + 8).distance_to(p.position) < 28.0 or bool(q.get("done", false)): went[Vector2i(int(q.tx), int(q.ty))] = true
				var to: Vector2 = (tg.position if tg != null else goal.call()) - p.position; var dirv := to.normalized()
				if not w.zone.is_empty() and to.length() > 30.0:                # indoors, by the corridors and not through the walls
					if Time.get_ticks_msec() - way_t > 300:
						way_t = Time.get_ticks_msec(); way = step_to.call([tg.position] if tg != null else goal_all.call())
						if way == Vector2.INF and tg != null: tg = null; way = step_to.call(goal_all.call())
					if way != Vector2.INF: dirv = (way - p.position).normalized()
				if Time.get_ticks_msec() - last_t > 1200:
					if p.position.distance_to(last) < 6.0 and to.length() > 40.0: side = 0.7 * (1.0 if randf() < 0.5 else -1.0)
					else: side = 0.0
					last = p.position; last_t = Time.get_ticks_msec()
				if side != 0.0: dirv = dirv.rotated(PI * 0.5 * signf(side))
				var near: bool = tg != null and to.length() < 26.0 + tg.radius; near_dbg = [near, int(to.length())]
				for ax in [["move_left", dirv.x < -0.3], ["move_right", dirv.x > 0.3], ["move_up", dirv.y < -0.3], ["move_down", dirv.y > 0.3]]:
					if bool(ax[1]) and not near: Input.action_press(String(ax[0]))
					else: Input.action_release(String(ax[0]))
				var sp1: Vector2 = w.get_viewport().get_canvas_transform() * (p.position + to.limit_length(60.0))
				get_viewport().warp_mouse(sp1); var mm1 := InputEventMouseMotion.new(); mm1.position = sp1; mm1.global_position = sp1; Input.parse_input_event(mm1)
				if near:
					if Time.get_ticks_msec() - cast_t > 1500 and float(p.skill_cd.get("bash", 0.0)) <= 0.0 and p.mana >= 10.0: Input.action_press("skill1"); cast_t = Time.get_ticks_msec(); run.casts += 1
					else: Input.action_press("attack"); run.swings += 1
				if p.hp < G.max_hp() * 0.4 and G.carried("potion") > 0 and p.hp > 0.0: Input.action_press("potion"); run.potions += 1
				if p.hp < hp0: run.hurt += hp0 - p.hp
				hp0 = p.hp
				await get_tree().process_frame; await get_tree().process_frame
				for ac in ["attack", "skill1", "potion"]: Input.action_release(ac)
				await get_tree().process_frame
			for ac in ["move_left", "move_right", "move_up", "move_down", "attack", "skill1", "potion"]: Input.action_release(ac)
		var xp0 := int(G.state.player.get("xp", 0)); var start: Vector2 = p.position
		await drive.call(75.0, func(): return start + Vector2(0, -600), func(): return int(run.kills) >= 6)
		await shot("play111_field"); print("PLAY field ", run, " hp ", int(p.hp), "/", int(G.max_hp()), " dead ", p.dead, " level ", G.state.player.level, " xp gained ", int(G.state.player.get("xp", 0)) - xp0)
		# a piece of zone gear on the ground, as an enemy leaves it: walk onto it, find it in the Bag, click it, click Equip
		if not p.dead:
			var at: Vector2 = w._free_near(p.position + Vector2(46, 0)); w.drop_item("gear", at, {"id": "meadow:1"}); await wait(0.3)
			await drive.call(8.0, func(): return at, func(): return G.zw_owned().has("meadow:1"))
			print("PLAY pickup ", G.zw_owned().has("meadow:1"), " carried ", G.gear_carried())
			print("PLAY in hand before the Bag ", G.zw_hand()); hud.open_menu("Bag"); await wait(0.6); var tile1: Control = hud.window.find_child("Gear_meadow-1", true, false)
			for nm1 in ["Gear_meadow-1", "Equip"]:
				var nd: Control = hud.window.find_child(nm1, true, false)
				if nd == null: print("PLAY missing ", nm1); continue
				var cp: Vector2 = (nd.global_position + nd.size * 0.5) * 2.0
				for down in [true, false]:
					var ev1 := InputEventMouseButton.new(); ev1.button_index = MOUSE_BUTTON_LEFT; ev1.pressed = down; ev1.position = cp; ev1.global_position = cp; Input.parse_input_event(ev1); await wait(0.15)
				await wait(0.4)
				if nm1 == "Gear_meadow-1": await shot("play111_bag")
			print("PLAY equipped ", G.zw_hand(), " weapon ", G.state.player.weapon, " tile ", tile1 != null); hud.close_window(false); await wait(0.3)
		# and a dungeon: in through its mouth, then room by room toward the goal
		var dz := "meadow" if G.has_dungeon("meadow") else "autumn"
		if dz != "meadow": w.arrive(dz); await wait(0.5)
		var mo3: Dictionary = w.mouth_of(dz); p.position = Vector2(int(mo3.tx) * 16 + 8, (int(mo3.ty) + 1) * 16 + 8); w._limits(); await wait(0.5); w.enter(mo3); await wait(0.8); p.hp = G.max_hp()
		var k0 := int(run.kills); var in0: Vector2 = p.position
		var next_room := func() -> Vector2:
			var bq: Vector2 = p.position + Vector2(0, -200); var bd := 99999.0
			for q in w.zone.get("pois", []):
				if String(q.kind) in ["room", "dboss"] and not bool(q.get("done", false)):
					var qp := Vector2(int(q.tx) * 16 + 8, int(q.ty) * 16 + 8)
					if qp.distance_to(p.position) < bd: bd = qp.distance_to(p.position); bq = qp
			return bq
		await drive.call(40.0, next_room, func(): return int(run.kills) >= k0 + 3)
		await shot("play111_dungeon_a")
		await drive.call(50.0, next_room, func(): return int(run.kills) >= k0 + 8)
		await shot("play111_dungeon_b")
		var done_r := 0
		for q in w.zone.get("pois", []):
			if String(q.kind) == "room" and bool(q.get("done", false)): done_r += 1
		var kinds := {}
		for q in w.zone.get("pois", []): kinds[String(q.kind)] = int(kinds.get(String(q.kind), 0)) + 1
		print("PLAY pois ", kinds, " visited ", went.size())
		print("PLAY dungeon ", dz, " kills ", int(run.kills) - k0, " rooms cleared ", done_r, " walked ", int(p.position.distance_to(in0)), " hp ", int(p.hp), "/", int(G.max_hp()), " dead ", p.dead, " run ", run)
		get_tree().quit(); return
	if only_has("s112"):                                               # 1.1.2: the shop's surroundings from inside; the hero's two builds in every outfit; the dash's afterimage in armor
		if not w.zone.is_empty(): w.leave()
		G.state.time = DB.DAY_LEN * 0.45; w.enter_shop(); await wait(1.2); hud.visible = false; await shot("s112_shop")
		w.cam.zoom = Vector2(0.5, 0.5); await wait(1.0); await shot("s112_shop_wide"); w.cam.zoom = Vector2.ONE; w.leave(); await wait(0.8)
		w.cam.zoom = Vector2(3, 3); var k2 := 0
		for bd in ["a", "b"]:
			for of in Looks.d().outfits:
				var lk2: Dictionary = Looks.fix({"build": bd, "outfit": of, "hair": "sidepart" if bd == "a" else "long", "beard": "short" if (bd == "a" and k2 % 2 == 1) else "none"}); G.state.player["look"] = lk2; p.set_look(lk2); await wait(0.3); await shot("s112_look_%02d" % k2); k2 += 1
		if not G.state.player.has("gear"): G.state.player["gear"] = []
		for g2 in ["head_3", "body_3", "hands_3", "feet_3"]:
			if not G.has_gear(g2): G.state.player.gear.append(g2)
		G.state.player.level = 30; if not G.state.player.has("equip"): G.state.player["equip"] = {}
		for sl2 in ["head", "body", "hands", "feet"]: G.state.player.equip[sl2] = sl2 + "_3"
		G.recalc(); p._wear(); await wait(0.3); var at0: Vector2 = p.position
		Engine.time_scale = 0.02
		for i2 in 4: p.position = at0 + Vector2(i2 * 14, 0); p._ghost()
		p.position = at0 + Vector2(64, 0); w.cam.reset_smoothing(); await get_tree().process_frame; await get_tree().process_frame; await shot("s112_ghost"); Engine.time_scale = 1.0
		hud.visible = true; get_tree().quit(); return
	if only_has("z113"):                                               # 1.1.3: each zone from three places, close and from above (--zone=a,b; --night for night)
		var zl3: Array = DB.ZONE_ORDER.duplicate()
		for a3 in OS.get_cmdline_user_args():
			if a3.begins_with("--zone="): zl3 = Array(a3.split("=")[1].split(","))
		hud.visible = false; p.iframes = 99999.0; w.spawn_t = 99999.0
		for zb3 in zl3:
			if not w.zone.is_empty(): w.leave()
			w.arrive(String(zb3)); await wait(0.6); G.state.time = DB.DAY_LEN * (0.85 if OS.get_cmdline_user_args().has("--night") else 0.42); w.weather = "clear"
			var spots := [p.position]; var here: Vector2 = p.position
			for dv in [Vector2(520, -420), Vector2(-560, -760), Vector2(300, -1200)]: spots.append(w._free_near(here + dv))
			for si3 in spots.size():
				p.position = spots[si3]; w._limits(); w.cam.reset_smoothing(); await wait(1.3); await shot("z113_%s_%d" % [zb3, si3])
				if si3 in [1, 3]: w.cam.zoom = Vector2(0.5, 0.5); await wait(1.0); await shot("z113_%s_%d_wide" % [zb3, si3]); w.cam.zoom = Vector2.ONE
		hud.visible = true; get_tree().quit(); return
	if only_has("t120"):                                               # 1.2.0: the Champions' Hall outside and in, the desk before entering, and a bracket from the first round to the cup
		if not w.zone.is_empty(): w.leave()
		var cc: Vector2i = w.centers["city"]; G.state.time = DB.DAY_LEN * (2.0 + 13.0 / 24.0); G.state.day = 3
		p.position = Vector2((cc.x + 40.5) * 16, (cc.y + 2.6) * 16); w._limits(); w.cam.reset_smoothing(); hud.visible = false; await wait(1.5); await shot("t120_outside")
		w.enter_house("arena", p.position); await wait(1.2); await shot("t120_inside"); w.cam.zoom = Vector2(0.75, 0.75); await wait(0.8); await shot("t120_inside_wide"); w.cam.zoom = Vector2.ONE
		for sp5 in Ring.SPELL_ORDER:                                    # a full deck to enter with
			for k5 in 3:
				if G.ring_deck().size() < Ring.DECK: G.grant_spell(String(sp5)); G.deck_spell(String(sp5), true)
		hud.visible = true; print("T120 deck ", G.ring_deck().size(), " in ", G.tour_in(), " open ", G.tour_open())
		hud.open_tournament(); await wait(0.6); await shot("t120_desk_early"); _size("tournament, before 5", hud.window)
		G.state.time = DB.DAY_LEN * (2.0 + 17.5 / 24.0); G.state.gold = 900000; hud.window.rebuild(); await wait(0.5); await shot("t120_desk_open"); _size("tournament, open", hud.window)
		for i5 in DB.TOURNEYS.size(): print("T120 why ", i5, " '", G.tour_why(i5), "'")
		var ok5 := G.tour_enter(0); hud.window.rebuild(); await wait(0.5); await shot("t120_bracket_0"); _size("bracket", hud.window); print("T120 entered ", ok5, " rival ", G.tour_rival(), " cfg ", G.tour_match().name, " skill ", G.tour_match().skill)
		print("T120 ", G.tour_result(true)); hud.window.rebuild(); await wait(0.4); await shot("t120_bracket_1")
		print("T120 ", G.tour_result(false)); hud.window.rebuild(); await wait(0.4); await shot("t120_bracket_third"); _size("bracket, third", hud.window)
		print("T120 ", G.tour_result(true), " place ", G.tour().place, " best ", G.tour_best(0)); hud.window.rebuild(); await wait(0.4); await shot("t120_bracket_done")
		G.state.erase("tour"); G.tour_enter(0); G.tour_result(true); G.tour_result(true); print("T120 final vs ", G.tour().names[G.tour_rival()], " skill ", G.tour_match().skill); print("T120 ", G.tour_result(true), " place ", G.tour().place)
		hud.window.rebuild(); await wait(0.4); await shot("t120_bracket_champion"); _size("bracket, champion", hud.window)
		get_tree().quit(); return
	if only_has("t110"):                                               # 1.1.0: the town from a walk round it, by day, nothing on screen but the town
		if not w.zone.is_empty(): w.leave()
		await wait(0.4); G.state.time = DB.DAY_LEN * 0.45; hud.visible = false; p.iframes = 99999.0; var cc: Vector2 = w.shop_door() - Vector2(0, 0)
		var k9 := 0
		for off in [Vector2(0, 80), Vector2(-330, 60), Vector2(330, 60), Vector2(-540, -40), Vector2(540, -40), Vector2(-540, 160), Vector2(540, 160), Vector2(0, -200), Vector2(-300, -200), Vector2(300, -200), Vector2(0, 380), Vector2(-320, 420), Vector2(320, 420), Vector2(-560, 380), Vector2(560, 380)]:
			p.position = w._free_near(cc + off); w._limits(); w.cam.reset_smoothing(); await wait(0.9); await shot("t110_%02d" % k9); k9 += 1
		hud.visible = true; get_tree().quit(); return
	if only_has("promo"):                                              # pictures to show the game to people: the town, the zones, a fight, a boss, a dungeon, the hero and the cards
		if not w.zone.is_empty(): w.leave()
		await wait(0.4); hud.toasts.visible = false; w.weather = "clear"; w.weather_t = 99999.0; p.iframes = 99999.0; get_viewport().warp_mouse(Vector2(1270, 710))
		for cn in G.tip_shown.get_connections(): G.tip_shown.disconnect(cn.callable)
		var zonly := OS.get_cmdline_user_args().has("--zones")
		G.pick_class("knight"); G.state.player.level = 14; G.state.gold = 12480; G.state.player["purse"] = 860
		for zb in ["forest", "autumn", "coast", "swamp"]:
			for gid in DB.zone_armor_ids(zb) + DB.zone_weapon_ids(zb): G.gain_gear(String(gid))
		for sl in ["head", "body", "hands", "feet"]: G.equip(DB.zone_armor_id("coast", 0, sl))
		G.take_zw("coast:0"); G.stat_add("might", 8); G.stat_add("vigor", 10); G.recalc(); p.hp = G.max_hp(); p.refresh_weapon(); p._wear()
		for i in 40:
			var ci := G.make_inst(G.roll_species(DB.BIOMES[i % 12]), 1 + i % 6, 3.0); ci.v = [0, 0, 1, 0, 2, 1, 0, 3, 0, 1][i % 10]; G.make_card(ci)
		var day := func(h: float) -> void: G.state.time = floor(G.state.time / DB.DAY_LEN) * DB.DAY_LEN + DB.DAY_LEN * (h / 24.0)
		var door: Vector2 = w.shop_door()
		if zonly: pass
		else:
			day.call(11.0); p.position = w._free_near(door + Vector2(0, 80)); w._limits(); w.cam.reset_smoothing(); await wait(1.5); await shot("promo_01_town")
			p.position = w._free_near(door + Vector2(330, 60)); w._limits(); w.cam.reset_smoothing(); await wait(1.2); await shot("promo_02_town_street")
			day.call(21.3); p.position = w._free_near(door + Vector2(0, 80)); w.cam.reset_smoothing(); await wait(1.5); await shot("promo_03_town_night"); day.call(11.0)
			hud.open_menu("Gear"); await wait(0.7); await shot("promo_04_hero"); hud.close_window(false)
			hud.open_menu("Cards"); await wait(0.7); await shot("promo_05_cards"); hud.close_window(false)
			hud.open_menu("Map"); await wait(0.9); await shot("promo_06_map"); hud.close_window(false)
		var foes := func(zb: String, at: Vector2, n: int, slot := "f1") -> Array:
			var out := []
			for i in n:
				var gi := G.make_inst(G.zone_foe(zb, slot if i > 0 else "f2"), G.level_of(zb), 1.0); gi.v = 0; gi.mods = []; gi["party"] = 9911
				var fp: Vector2 = w._free_near(at + Vector2(i * 16 - 16, (i % 2) * 14 - 6)); var c = w.spawn_creature(gi, fp); c.aggro = true; out.append(c)
			return out
		for zb in ["meadow", "autumn", "coast", "swamp", "fungal", "desert", "volcanic", "crystal", "tundra"]:
			w.arrive(zb); w.weather = "clear"; w.weather_t = 99999.0; day.call(13.0); p.iframes = 99999.0; w.spawn_t = 99999.0; await wait(0.5)
			var spot: Vector2 = p.position
			for q in w.pois:
				if zb in ["meadow", "tundra"] and q.get("find", false) and String(q.biome) == zb and String(q.kind) == "wreck": spot = Vector2(q.tx * 16 + 8 - 60, q.ty * 16 + 40)
			p.position = w._free_near(spot); w._limits(); w._update_chunks(true); w.cam.reset_smoothing(); await wait(0.8)
			for cc in w.creatures:
				if is_instance_valid(cc) and cc.position.distance_to(p.position) < 400.0: cc.queue_free()
			await wait(0.2); p.face_to(Vector2.RIGHT) if p.has_method("face_to") else null
			foes.call(zb, p.position + Vector2(-70 if zb in ["meadow", "tundra"] else 110, 46 if zb in ["meadow", "tundra"] else 6), 3); await wait(0.7); await shot("promo_zone_%s" % zb)
			for cc in w.creatures:
				if is_instance_valid(cc): cc.queue_free()
			await wait(0.2)
		if zonly: get_tree().quit(); return
		for bz in ["meadow", "volcanic"]:
			w.arrive(bz); w.spawn_t = 99999.0; p.iframes = 99999.0; var hb: Vector2 = (Vector2(w.centers[bz]) + Vector2(0.5, 3.0)) * DB.TILE; p.position = w._free_near(hb); w._limits(); w._update_chunks(true); w.cam.reset_smoothing(); await wait(0.6)
			for cc in w.creatures:
				if is_instance_valid(cc): cc.queue_free()
			w.creatures.clear(); w.boss = null; await wait(0.2); p.hp = G.max_hp()
			w.spawn_boss(String(DB.ISLE_BOSS[bz]), G.level_of(bz) + 2, p.position + Vector2(96, -6), "isle_" + bz); await wait(2.2); await shot("promo_boss_%s" % bz)
			for cc in w.creatures:
				if is_instance_valid(cc): cc.queue_free()
			w.creatures.clear(); w.boss = null; await wait(0.2)
		var mo2: Dictionary = w.mouth_of("autumn"); w.arrive("autumn"); await wait(0.4)
		p.position = Vector2(int(mo2.tx) * 16 + 8, (int(mo2.ty) + 1) * 16 + 8); w._limits(); await wait(0.5); w.enter(mo2); p.iframes = 99999.0
		for q in w.zone.pois:
			if q.get("warden", false) or String(q.get("plan", "")) == "lookout" or q.kind == "dgate":
				p.position = w._free_near(Vector2(int(q.tx) * 16 + 8, (int(q.ty) + (3 if q.kind == "dgate" else 5)) * 16 + 8)); p.iframes = 99999.0; w._limits(); w._update_chunks(true); w.cam.reset_smoothing(); await wait(2.2)
				await shot("promo_dungeon_%s" % ("gate" if q.kind == "dgate" else ("warden" if q.get("warden", false) else "lookout")))
		get_tree().quit(); return
	if only_has("x110"):                                               # 1.1.0: card treasures, and the three new kinds of enemy party
		hud.visible = false; p.iframes = 99999.0; w.spawn_t = 99999.0
		for zb in ["meadow", "swamp", "tundra"]:
			w.arrive(zb); await wait(0.5)
			for q in w.pois:
				if q.get("find", false) and String(q.biome) == zb:
					p.position = Vector2(q.tx * 16 + 8 + 34, q.ty * 16 + 30); w.cam.reset_smoothing(); await wait(1.2); await shot("x110_%s_%s" % [zb, q.kind])
					print("X110 find %s %s at %d,%d text=%s" % [zb, q.kind, q.tx, q.ty, w._poi_text(q)])
					if zb == "swamp":
						w.find_open(q); await wait(0.5); await shot("x110_%s_%s_open" % [zb, q.kind])
		for gk in ["patrol", "lookout", "ambush"]:
			var zb2 := "forest"; var q0 = null; w.arrive(zb2); await wait(0.4)
			for q in w.pois:
				if q.get("find", false) and String(q.biome) == zb2: q0 = q; break
			p.position = Vector2(q0.tx * 16 + 8, q0.ty * 16 + 60); w.cam.reset_smoothing(); await wait(0.6)
			for c in w.creatures:
				if is_instance_valid(c): c.queue_free()
			await wait(0.2); p.iframes = 99999.0; w.spawn_t = 99999.0; w.group_force = gk; var made := []; var gp: Vector2 = p.position + Vector2(120 if gk != "ambush" else 84, -10)
			for i in 3:
				var gi := G.make_inst(G.zone_foe(zb2, "f1"), G.level_of(zb2), 1.0); gi.v = 0; gi.mods = []; gi["party"] = 777; made.append(w.spawn_creature(gi, gp + Vector2(i * 14 - 14, (i % 2) * 10)))
			print("X110 group ", gk, " -> ", w.group_plan(made, gp, zb2, p)); w.group_force = ""
			if gk == "patrol":
				for c in made: c.temper = "calm"
				await wait(3.0); await shot("x110_patrol_a"); await wait(3.0); await shot("x110_patrol_b"); print("X110 route ", made[0].route.size(), " lead at ", made[0].position, " followers ", made[1].position, made[2].position)
			elif gk == "lookout":
				await wait(0.5); await shot("x110_lookout_a"); await wait(0.9); await shot("x110_lookout_horn"); await wait(1.6); await shot("x110_lookout_alarm"); print("X110 alarms ", G.state.stats.get("alarms", 0))
			else:
				await wait(0.5); await shot("x110_ambush_hidden"); p.position = gp + Vector2(40, 8); await wait(0.45); await shot("x110_ambush_shake"); await wait(0.5); await shot("x110_ambush_sprung")
		hud.visible = true
		print("M103 plan10 ", G.assorted_plan(10)); print("M103 staff pick ", G.staff_reprint())
	if only_has("m102"):                                               # 1.0.2: discovered cards, the imbue grid and its reveal, reprints and the market, proofs, packs, letters
		var pb = null; var box = null
		for bb in G.state.buildings:
			if String(bb.type) == "card_press": pb = bb
			if String(bb.type) == "mailbox": box = bb
		if pb == null:
			pb = {"uid": G.uid(), "type": "card_press", "lvl": 2, "fit": [], "tx": 0, "ty": 0, "rot": 0}; G.state.buildings.append(pb)
		G.state.items["paper"] = 40
		for k in ["ink_c", "ink_m", "ink_y", "ink_k"]: G.state.items[k] = 400
		G.state.packs.clear()
		var zs := ["meadow", "forest", "coast", "autumn", "swamp", "desert"]
		for i in 34: G.state.packs.append({"b": zs[i % zs.size()], "g": 1 + (i * 7 % 5) if i % 3 != 0 else 1})
		G.imbue_only = "creature"
		hud.open(BuildingWindow.new(hud, pb)); await wait(0.5); await shot("m102_press_imbue"); _size("press imbue", hud.window)
		hud.window.imbue_sel = "3"; hud.window.rebuild(); await wait(0.4); await shot("m102_press_imbue_coast"); hud.close_window(false)
		G.imbue_only = ""
		var got: Array = Kit.cards("meadow", 1, 5)
		hud.open(PackReveal.new(hud, got, "meadow", 1, pb)); await wait(0.4); await shot("m102_reveal_ready"); hud.window._advance()
		var took := false
		for i in 200:
			await wait(0.03)
			if not hud.window is PackReveal: break
			if not took and not hud.window.pops.is_empty() and float(hud.window.pops[0][1]) > 0.25: await shot("m102_reveal_found"); took = true
			if hud.window.stage == "done": await wait(0.3); await shot("m102_reveal_done"); break
		print("M102 found in reveal: ", took)
		hud.close_window(false)
		G.state.items["paper"] = 9
		var all_c: Array = Kit.all()
		hud.open(PackReveal.new(hud, all_c, String(all_c[0].ess[0]), int(all_c[0].ess[1]), pb)); await wait(0.4); await shot("m102_all_ready"); hud.window._advance()
		var mid := false
		for i in 400:
			await wait(0.03)
			if not mid and hud.window.made >= 3: await shot("m102_all_mid"); mid = true
			if hud.window.stage == "done": await wait(0.4); await shot("m102_all_done"); break
		hud.close_window(false)
		# the market: a week of selling, one card sold over and over
		G.state.items["paper"] = 30
		for i in 12: G.state.packs.append({"b": "meadow", "g": 1 + i % 3})
		var keys: Array = G.reprint_forms().filter(func(k): return not String(k).begins_with("s:"))
		keys.sort_custom(func(a, b2): return G.card_value(G.key_card(String(a))) > G.card_value(G.key_card(String(b2))))
		var flood: String = String(keys[0])
		for d in 6:
			for j in (3 if d >= 2 else 0): G.market_sold(G.key_card(flood))
			if keys.size() > 2: G.market_sold(G.key_card(String(keys[2])))
			G.state.day = int(G.state.day) + 1; G.market_day()
		for j in 4: G.market_sold(G.key_card(flood))
		print("M102 flooded ", flood, " demand ", G.demand(flood), " hist ", G.price_history(flood))
		hud.open(BuildingWindow.new(hud, pb)); hud.window.press_tab = "Reprint"; hud.window.rebuild(); await wait(0.5); await shot("m102_reprint"); _size("reprint", hud.window)
		hud.window.rp_sel = flood; hud.window.rebuild(); await wait(0.4); await shot("m102_reprint_flooded")
		hud.window.rp_sort = "demand"; hud.window.rebuild(); await wait(0.4); await shot("m102_reprint_demand")
		print("M102 assorted plan ", G.assorted_plan(10))
		hud.window.press_tab = "Proofs"; hud.window.rebuild(); await wait(0.5); await shot("m102_proofs"); _size("proofs", hud.window)
		hud.window.press_tab = "Make cards"; hud.window.rebuild(); await wait(0.5); await shot("m102_press_after"); hud.close_window(false)
		hud.open(MenuWindow.new(hud, "Cards")); await wait(0.4); hud.window.cards_view = "Spells and utility"; hud.window.rebuild(); await wait(0.4); await shot("m102_cards_spells"); _size("cards spells", hud.window)
		hud.window.cards_view = "Proofs"; hud.window.rebuild(); await wait(0.4); await shot("m102_cards_proofs"); _size("cards proofs", hud.window); hud.close_window(false)
		hud.open(MenuWindow.new(hud, "Codex")); await wait(0.5); await shot("m102_codex"); _size("codex", hud.window); hud.close_window(false)
		# the Letter Box: market price and a tip
		G.state["rep"] = 4000; G.state.erase("order_day")
		var ords: Array = G.orders()
		for o in ords.slice(0, 2): var ic: Dictionary = G.make_inst(String(o.sp), 3, 1.0); ic["v"] = int(o.v); G.make_card(ic, "essence")
		if box != null: hud.open(BuildingWindow.new(hud, box)); await wait(0.5); await shot("m102_letters"); _size("letters", hud.window); hud.close_window(false)
		# the Pack Sealer: five Commons and a Rare
		for i in 6:
			var ip: Dictionary = G.make_inst(G.roll_species("meadow"), 3, 1.0); ip["v"] = 0 if i < 5 else 2; ip["mods"] = []; G.make_card(ip, "essence")
		var ps := {"uid": G.uid(), "type": "pack_sealer", "lvl": 1, "fit": [], "tx": 0, "ty": 0, "rot": 0}; G.state.buildings.append(ps)
		hud.open(BuildingWindow.new(hud, ps)); await wait(0.5); await shot("m102_sealer"); _size("sealer", hud.window); hud.close_window(false)
		var md := {"uid": G.uid(), "type": "mail_desk", "lvl": 1, "fit": [], "tx": 0, "ty": 0, "rot": 0}; G.state.buildings.append(md)
		hud.open(BuildingWindow.new(hud, md)); await wait(0.5); await shot("m102_mail"); _size("mail", hud.window); hud.close_window(false)
	if want("spellline"):                                              # 0.58.0: spell cards on the line: the press with the switch, the reveal, a run by hand, the Cards page
		var pb = null
		for bb in G.state.buildings:
			if String(bb.type) == "card_press": pb = bb; break
		G.state.items["paper"] = 12
		for k in ["ink_c", "ink_m", "ink_y", "ink_k"]: G.state.items[k] = 60
		G.state.packs.clear()
		for i in 6: G.state.packs.append({"b": "meadow", "g": 1 + i % 3})
		if pb != null:
			hud.open(BuildingWindow.new(hud, pb)); await wait(0.5); await shot("spell_press_creature")
			G.imbue_only = "creature"
			hud.close_window(false); var got_s := Kit.cards("", 1, 2, "spell"); got_s.append_array(Kit.cards("", 3, 1, "spell")); Kit.cards("meadow", 2, 1)
			hud.open(PackReveal.new(hud, got_s, "meadow", 1, pb)); await wait(0.6); hud.window._finish() if false else null; var ev_s := InputEventMouseButton.new(); ev_s.button_index = MOUSE_BUTTON_LEFT; ev_s.pressed = true; ev_s.position = Vector2(640, 360); Input.parse_input_event(ev_s); await wait(4.0); await shot("spell_reveal_2")
			hud.close_window(false); hud.open(BuildingWindow.new(hud, pb)); await wait(0.5); await shot("spell_press_proofs")
			hud.close_window(false); Jobs.open(hud, pb, Jobs.print_run(pb)); await wait(0.8); await shot("spell_print_job"); hud.close_window(false)
		G.line_flush(); hud.open(MenuWindow.new(hud, "Cards")); await wait(0.4); hud.window.cards_view = "Spells and utility"; hud.window.rebuild(); await wait(0.4); await shot("spell_cards_page"); hud.close_window(false)
	if want("cardbin"):                                                # 0.61.1: the Finished Cards bin on the back room's wall, and its window
		if not w.zone.is_empty(): w.leave()
		await wait(0.4); w.enter_shop(); await wait(1.0)
		for i in 4: G._finish({"c": G.make_inst(G.roll_species("meadow"), 1, 2.0).merged({"uid": G.uid(), "grade": "essence", "gen": 0, "stall": false, "show": false, "bond": 0, "bonus": 1.0, "mint": false, "art": i}), "st": 1, "qs": [3.0, 3.0, 3.0, 3.0]})
		G._finish({"c": G.spell_item("hush"), "st": 1, "qs": [3.0, 3.0, 3.0, 3.0]})
		p.position = w.bin_spot() + Vector2(0, 14); hud.visible = true; await wait(1.2); await shot("cardbin_room")
		p.position = w.stock_spot() + Vector2(-30, 24); await wait(1.2); await shot("signs_front")
		hud.open(TrayWindow.new(hud)); await wait(0.5); await shot("cardbin_window"); hud.close_window(false)
	if want("spellcase"):                                              # 0.60.0: spell cards in a Display Case, and the press with no switch
		if not w.zone.is_empty(): w.leave()
		await wait(0.4); w.enter_shop(); await wait(1.0)
		for i in 5: G.make_card(G.make_inst(G.roll_species("meadow"), 1, 2.0))
		for id in ["spark", "spark", "hush", "thorn_mail", "inferno", "full_moon"]: G.grant_spell(id)
		G.deck_spell("spark", true); G.state.packs.clear()
		for i in 4: G.state.packs.append({"b": "meadow", "g": 2})
		G.state.items["paper"] = 9
		for bb in G.state.buildings:
			if bb.type == "market_stall":
				hud.open_building(bb); await wait(0.5); await shot("spellcase_0"); G.case_fill(bb, "best"); hud.window.rebuild(); await wait(0.5); await shot("spellcase_1"); hud.close_window(false); break
		for bb in G.state.buildings:
			if bb.type == "card_press":
				G.state.packs.append({"b": "crystal", "g": 2}); G.state.packs.append({"b": "crystal", "g": 2})
				hud.open_building(bb); await wait(0.5); print("PRESSWIN ", hud.window.get_global_rect()); await shot("spellcase_press"); hud.close_window(false); break
	if want("winglitch"):                                              # 0.59.2: a window that is laid out again while it is open (a sale at the counter, a toast) must stay inside its frame
		if not w.zone.is_empty(): w.leave()
		await wait(0.4); w.enter_shop(); await wait(1.0); G.state.gold = 2280; for k_i in ["wood", "stone", "paper", "fiber", "ore"]: G.state.items[k_i] = 999
		var put_g := false
		for ty_g in range(2, 10):
			for tx_g in range(1, 10):
				if not put_g and w.town.place_at("library", w.back_rect().position + Vector2i(tx_g, ty_g)): put_g = true
		print("GLITCH placed ", put_g, " why ", w.town.can_place("library", w.back_rect().position + Vector2i(1, 7))); await wait(0.3)
		for bb in G.state.buildings:
			if bb.type == "library":
				hud.open_building(bb); await wait(0.5); await shot("glitch_0_open")
				for rr in 4:
					hud.window.rebuild(); print("GLITCH direct rebuild ", rr, " same frame: body ", hud.window.body.size, " pad ", hud.window.body.get_parent().size, " row min ", hud.window.body.get_child(0).get_combined_minimum_size() if hud.window.body.get_child_count() > 0 else Vector2.ZERO)
					for fr in 12: await get_tree().process_frame
					print("GLITCH direct rebuild ", rr, " after 12 frames: body ", hud.window.body.size, " pad ", hud.window.body.get_parent().size, " body min ", hud.window.body.get_combined_minimum_size(), " kids ", hud.window.body.get_child_count())
				print("GLITCH before: body ", hud.window.body.size, " win ", hud.window.size, " root ", hud.window.get_child(0).size)
				G.changed.emit()
				for fr in 6: await get_tree().process_frame; print("GLITCH one change, frame ", fr, ": body ", hud.window.body.size, " win ", hud.window.size, " root ", hud.window.get_child(0).size, " winmin ", hud.window.get_combined_minimum_size())
				G.changed.emit(); await get_tree().process_frame; G.changed.emit(); await get_tree().process_frame
				hud.window.rebuild(); hud.window.rebuild(); await get_tree().process_frame; hud.window.rebuild(); await get_tree().process_frame
				for fr in 6: await get_tree().process_frame; print("GLITCH two changes, frame ", fr, ": body ", hud.window.body.size, " win ", hud.window.size, " root ", hud.window.get_child(0).size)
				var worst := 0.0
				for fr in 240:
					if fr % 7 < 3: G.changed.emit()
					if fr == 60: get_viewport().warp_mouse(Vector2(900, 500))
					await get_tree().process_frame
					for sc in hud.window.find_children("*", "Control", true, false):
						if sc.is_visible_in_tree() and not (sc.get_parent() is ScrollContainer) and not _in_scroll(sc): worst = maxf(worst, sc.get_global_rect().end.y - hud.window.get_global_rect().end.y)
				for sc2 in hud.window.find_children("*", "ScrollContainer", true, false): print("GLITCH scroll size ", sc2.size, " min ", sc2.get_combined_minimum_size(), " mode ", sc2.vertical_scroll_mode, " parent ", sc2.get_parent().get_class(), " psize ", sc2.get_parent().size, " queued ", sc2.is_queued_for_deletion(), " child ", sc2.get_child_count())
				print("GLITCH body ", hud.window.body.size, " children ", hud.window.body.get_child_count(), " foot visible ", hud.window._foot_bar.visible, " foot kids ", hud.window.foot.get_child_count(), " root min ", hud.window.get_child(0).get_combined_minimum_size())
				for ch in hud.window.body.get_children(): print("GLITCH   body child ", ch.get_class(), " size ", ch.size, " min ", ch.get_combined_minimum_size(), " queued ", ch.is_queued_for_deletion())
				print("GLITCH worst spill below the frame ", worst, " window ", hud.window.get_global_rect(), " min ", hud.window.get_combined_minimum_size()); await shot("glitch_9_end"); hud.close_window(false); break
	if want("staffprobe"):                                             # 0.59.1: where staff stand still on their way: every stop of 3 s or more that is not at their goal, and every stop in the doorway (headless)
		if not w.zone.is_empty(): w.leave()
		await wait(0.4); G.add_hands(maxi(0, 5 - G.state.crew.size())); await wait(0.3)
		var posts_s: Array = ["counter"]
		for bb in G.state.buildings:
			if w.town.staff_spot(str(int(bb.uid))) != Vector2.ZERO: posts_s.append(str(int(bb.uid)))
		for i in w.town.folk.size(): w.town.folk[i].h.post = String(posts_s[i]) if i < mini(posts_s.size(), 3) else ""
		var sd_s: Vector2i = w.staff_door(); var top_s := float(sd_s.y) * 16.0; var bot_s := float(sd_s.y + World.WALL_ROWS) * 16.0; p.position = Vector2((sd_s.x + 1) * 16.0, top_s - 26.0)
		print("STAFF door x ", sd_s.x * 16, "..", (sd_s.x + 2) * 16, " y ", top_s, "..", bot_s, " posts ", posts_s.slice(0, 3), " folk ", w.town.folk.size())
		w.town._spawn_folk(); print("STAFF folk now ", w.town.folk.size()); w.town.set_process(false); w.town.set_physics_process(false)
		for i in w.town.folk.size(): w.town.folk[i].h.post = String(posts_s[i]) if i < mini(posts_s.size(), 3) else ""
		var still_s := {}; var last_s := {}; var said_s := {}; var total := 0.0; var n_stop := 0; var n_door := 0; var tick_n := 0; var turns_s := 0
		while total < 1800.0:
			var dt_s := 0.05; total += dt_s; w.town._folk_tick(dt_s); tick_n += 1
			for i_r in w.town.folk.size():
				var fr_r: Dictionary = w.town.folk[i_r]; var key_r := "%d/%s" % [int(fr_r.get("row", -1)), str(fr_r.n.flip_h)]
				if String(fr_r.get("_seen", key_r)) != key_r: turns_s += 1
				fr_r["_seen"] = key_r
			if tick_n % 400 == 0: await get_tree().process_frame
			if int(total) % 60 == 0 and int(total - dt_s) % 60 != 0:      # every minute someone is moved to another post, as a player would
				var k_s: int = randi() % w.town.folk.size(); w.town.folk[k_s].h.post = String(posts_s[randi() % posts_s.size()]) if randf() < 0.7 else ""
			for i in w.town.folk.size():
				var f_s: Dictionary = w.town.folk[i]; var at_s: Vector2 = f_s.n.position
				var in_door: bool = at_s.y > top_s - 4.0 and at_s.y < bot_s + 4.0; var away: bool = at_s.distance_to(f_s.goal) >= 3.0
				if at_s.distance_to(last_s.get(i, Vector2.INF)) < 0.05 and (away or in_door): still_s[i] = float(still_s.get(i, 0.0)) + dt_s      # standing still while it has somewhere to go, or in the doorway
				else: still_s[i] = 0.0; said_s[i] = false
				last_s[i] = at_s
				if float(still_s[i]) > (1.5 if in_door else 3.0) and (away or in_door) and not said_s.get(i, false):
					said_s[i] = true; n_stop += 1; n_door += 1 if in_door else 0
					if n_stop <= 14: print("STAFF stop #%d folk %d post '%s' at %s goal %s away %s in_door %s path %s wait %.1f free %s" % [n_stop, i, String(f_s.h.post), str(at_s.round()), str((f_s.goal as Vector2).round()), str(away), str(in_door), str((f_s.get("path", []) as Array).slice(0, 3)), float(f_s.wait), str(w.free_at(at_s, 3.5))])
		print("STAFF turned to face another way ", turns_s, " times in all: ", snappedf(turns_s / total / maxf(1.0, w.town.folk.size()) * 60.0, 0.1), " a minute each"); print("STAFF DONE stops ", n_stop, " of them in the doorway ", n_door, " over ", int(total), " s")
	if only_has("bossmap"):                                             # 0.71.0: the Map page here, the region map, and a boss picked on each
		hud.toasts.visible = false; w.arrive("meadow"); p.iframes = 99999.0; w.spawn_t = 9999.0; await wait(0.4)
		for q in w.pois:
			if q.kind == "sight" and String(q.get("biome", "")) == "meadow": G.state.poi["f%d" % int(q.id)] = 1
		hud.open_menu("Map"); await wait(0.5); await shot("map_here")
		hud.window.map_boss = "meadow"; hud.window.rebuild(); await wait(0.4); await shot("map_here_boss")
		hud.window.map_region = 0; hud.window.map_boss = ""; hud.window.rebuild(); await wait(1.0); await shot("map_region")
		hud.window.map_boss = "autumn"; hud.window.rebuild(); await wait(0.4); await shot("map_region_boss")
		hud.close_window(); get_tree().quit(); return
	if only_has("kitfilm"):                                             # 0.70.0: each boss's kit: 12 stills 0.45 s apart. --boss=a,b
		w.leave(); w.arrive("meadow"); var home_k: Vector2 = (Vector2(w.centers["meadow"]) + Vector2(0.5, 3.0)) * DB.TILE
		p.position = home_k; w._limits(); hud.visible = false; G.state.player.level = 20; G.recalc(); G.state.time = DB.DAY_LEN * 3.45; w.spawn_t = 99999.0; await wait(0.6)
		for a_s in OS.get_cmdline_user_args():
			if not a_s.begins_with("--boss="): continue
			for bid in a_s.split("=")[1].split(","):
				for cc in w.creatures:
					if is_instance_valid(cc): cc.queue_free()
				w.creatures.clear(); w.boss = null; await wait(0.3); p.position = home_k; p.hp = 1e6; p.iframes = 9999.0; w.cam.reset_smoothing()
				var bo = w.spawn_boss(String(bid), 5, home_k + Vector2(90, 0), "film"); bo.atk = 1.0; bo.aggro = true; bo.state = Creature.S_CHASE; bo.away_cd = 0.4; bo.abil_cd = 99.0; await wait(0.5)
				if String(DB.BOSS_KIT[String(bid)].mech) == "split": bo._next_phase(2); bo.roar = 0.0
				var dir_k := "/tmp/film3/kit_" + String(bid); DirAccess.make_dir_recursive_absolute(dir_k)
				for fr in 12:
					await RenderingServer.frame_post_draw
					get_viewport().get_texture().get_image().save_png("%s/%02d.png" % [dir_k, fr]); await wait(0.45)
				print("KITFILM ", bid, " away ", bo.away_t, " wards ", bo.wards.size(), " kids ", bo.kids.size())
		get_tree().quit(); return
	if only_has("boss100"):                                             # 1.0: each boss standing beside the hero, held in its idle, wind-up, strike and hurt frames. --boss=a,b
		w.leave(); w.arrive("meadow"); var home_b: Vector2 = (Vector2(w.centers["meadow"]) + Vector2(0.5, 3.0)) * DB.TILE
		p.position = home_b; w._limits(); hud.visible = false; G.state.player.level = 20; G.recalc(); G.state.time = DB.DAY_LEN * 3.45; w.spawn_t = 99999.0; await wait(0.6)
		var tag_b := ""
		for a_s in OS.get_cmdline_user_args():
			if a_s.begins_with("--tag="): tag_b = a_s.split("=")[1]
		for a_s in OS.get_cmdline_user_args():
			if not a_s.begins_with("--boss="): continue
			for bid in a_s.split("=")[1].split(","):
				for cc in w.creatures:
					if is_instance_valid(cc): cc.queue_free()
				w.creatures.clear(); w.boss = null; await wait(0.3); p.position = home_b; p.hp = 1e6; p.iframes = 9999.0; w.cam.reset_smoothing()
				var bo = w.spawn_boss(String(bid), 5, home_b + Vector2(84, -4), "isle_meadow"); await wait(1.5); bo.set_physics_process(false); bo.position = home_b + Vector2(84, -4)
				var dir_b := "/tmp/boss100" + ("" if tag_b == "_old" else "n"); DirAccess.make_dir_recursive_absolute(dir_b)
				var frs_b := [0, 2, 9, 7, 8, 11]
				for a_f in OS.get_cmdline_user_args():
					if a_f.begins_with("--frames="):
						frs_b = []
						for f_s in a_f.split("=")[1].split(","): frs_b.append(int(f_s))
				for fr in frs_b:
					bo._frame(fr); bo.spr.flip_h = fr < 11; bo.spr.modulate = Color.WHITE; await wait(0.15)
					await RenderingServer.frame_post_draw
					get_viewport().get_texture().get_image().save_png("%s/%s%s_%02d.png" % [dir_b, String(bid), tag_b, fr])
				print("BOSS100 ", bid)
		get_tree().quit(); return
	if only_has("chief101"):                                            # 1.0: the village chiefs, six at a time in a row before the hero, standing and striking. --keys=a,b,...
		w.leave(); w.arrive("meadow"); var home_c: Vector2 = (Vector2(w.centers["meadow"]) + Vector2(0.5, 3.0)) * DB.TILE
		p.position = home_c; w._limits(); hud.visible = false; G.state.player.level = 20; G.recalc(); G.state.time = DB.DAY_LEN * 3.45; w.spawn_t = 99999.0; await wait(0.6)
		var keys_c: Array = []
		for a_s in OS.get_cmdline_user_args():
			if a_s.begins_with("--keys="): keys_c = Array(a_s.split("=")[1].split(","))
		var dir_c := "/tmp/chief101" + ("_old" if OS.get_cmdline_user_args().has("--old") else ""); DirAccess.make_dir_recursive_absolute(dir_c)
		var grp := 0
		while grp * 6 < keys_c.size():
			for cc in w.creatures:
				if is_instance_valid(cc): cc.queue_free()
			w.creatures.clear(); w.boss = null; await wait(0.3); p.position = home_c; p.hp = 1e6; p.iframes = 9999.0; w.cam.reset_smoothing()
			var made := []
			for i in range(grp * 6, mini(keys_c.size(), grp * 6 + 6)):
				var key := String(keys_c[i]); var b := key.split("_")[0]
				var inst := {"sp": G.zone_foe(b, "f2") if key != "steppe_warcamp" else G.zone_foe(b, "f3"), "v": 2, "mods": ["giant", "elder"], "lvl": 10, "boss": true, "tag": "chief_" + key, "title": key, "art": "chiefs/" + key}
				if OS.get_cmdline_user_args().has("--old"): inst.erase("art")
				var cr = w.spawn_creature(inst, home_c + Vector2(-150 + (i - grp * 6) * 60, -50)); made.append(cr)
			await wait(1.2)
			for fr in [0, 7]:
				for cr in made:
					if is_instance_valid(cr): cr.set_physics_process(false); cr.set_process(false); cr._frame(fr); cr.spr.flip_h = false; cr.spr.modulate = Color.WHITE
				await wait(0.15); await RenderingServer.frame_post_draw
				get_viewport().get_texture().get_image().save_png("%s/g%d_%02d.png" % [dir_c, grp, fr])
			grp += 1
		print("CHIEF101 ", keys_c.size())
		get_tree().quit(); return
	if only_has("sigfilm"):                                             # 0.68.0: each boss's own move, 16 stills 0.2 s apart, against a hero who stands still. --boss=a,b
		w.leave(); w.arrive("meadow"); var home_s: Vector2 = (Vector2(w.centers["meadow"]) + Vector2(0.5, 3.0)) * DB.TILE
		p.position = home_s; w._limits(); hud.visible = false; G.state.player.level = 20; G.recalc(); G.state.time = DB.DAY_LEN * 3.45; w.spawn_t = 99999.0; await wait(0.6)
		for a_s in OS.get_cmdline_user_args():
			if not a_s.begins_with("--boss="): continue
			for bid in a_s.split("=")[1].split(","):
				for cc in w.creatures:
					if is_instance_valid(cc): cc.queue_free()
				w.creatures.clear(); w.boss = null; await wait(0.3); p.position = home_s; p.hp = 1e6; p.snare_t = 0.0; p.knock = Vector2.ZERO; w.cam.reset_smoothing()
				var bo = w.spawn_boss(String(bid), 5, home_s + Vector2(96, 0), "film"); bo.atk = 1.0; bo.max_hp *= 50.0; bo.hp = bo.max_hp; bo.force_kind = String(DB.BOSS_SIG[String(bid)][0]); bo.cd = 0.0; bo.abil_cd = 0.0; bo.aggro = true; bo.state = Creature.S_CHASE
				var waited := 0
				while waited < 300 and not (bo.state == Creature.S_WINDUP and bo.atk_kind in DB.SIG_KINDS): await get_tree().process_frame; waited += 1
				var dir_s := "/tmp/film3/sig_" + String(bid); DirAccess.make_dir_recursive_absolute(dir_s)
				for fr in 16:
					await RenderingServer.frame_post_draw
					var img: Image = get_viewport().get_texture().get_image(); img.save_png("%s/%02d.png" % [dir_s, fr]); bo.cd = 9.0; await wait(0.2)
				print("SIGFILM ", bid, " waited ", waited)
		get_tree().quit(); return
	if want("foefilm"):                                                # 0.57.0: an enemy's own ability, every frame, against a hero who stands still. --foe=a,b  (xvfb, --fixed-fps 60)
		w.leave(); w.arrive("meadow"); var home_f: Vector2 = (Vector2(w.centers["meadow"]) + Vector2(0.5, 3.0)) * DB.TILE
		p.position = home_f; w._limits(); hud.visible = false; G.state.player.level = 20; G.recalc(); G.state.time = DB.DAY_LEN * 3.45; w.spawn_t = 99999.0; await wait(0.6)
		var ids_f: Array = []
		for a_s in OS.get_cmdline_user_args():
			if a_s.begins_with("--foe="): ids_f = Array(a_s.split("=")[1].split(","))
		for sp_f in ids_f:
			for cc in w.creatures:
				if is_instance_valid(cc): cc.queue_free()
			w.creatures.clear(); await wait(0.3); p.position = home_f; p.hp = 1e6; p.snare_t = 0.0; p.chill_t = 0.0; p.knock = Vector2.ZERO; w.cam.reset_smoothing()
			var fo = w.spawn_creature(G.make_inst(sp_f, 3, 1.0), home_f + Vector2(84, 6)); fo.aggro = true; fo.max_hp *= 30.0; fo.hp = fo.max_hp * 0.6; fo.abil_cd = 0.0; fo.atk = 1.0
			var pal = w.spawn_creature(G.make_inst(sp_f, 3, 1.0), home_f + Vector2(118, -26)); pal.aggro = true; pal.max_hp *= 30.0; pal.hp = pal.max_hp * 0.5; pal.abil_cd = 999.0; pal.atk = 1.0
			var kind_f: String = fo.ability()[0]; var dir_f: String = "/tmp/film3/foe_" + sp_f; DirAccess.make_dir_recursive_absolute(dir_f)
			var fr := 0; var after := 0; var began := false; var waited := 0; var lines: PackedStringArray = []
			while fr < 420 and waited < 900:
				await RenderingServer.frame_post_draw
				if not is_instance_valid(fo): break
				var busy: bool = (fo.state in [Creature.S_WINDUP, Creature.S_ATTACK] and fo.atk_kind == kind_f) or not fo.extra.is_empty()
				if not began:
					waited += 1
					if not (fo.state == Creature.S_WINDUP and fo.atk_kind == kind_f): continue
					began = true
				after = 0 if busy else after + 1
				if after > 40: break
				var img: Image = get_viewport().get_texture().get_image(); var c := Vector2i(Vector2(img.get_size()) * 0.5) + Vector2i((home_f - w.cam.get_screen_center_position()) * 2.0)
				img.get_region(Rect2i(c.x - 200, c.y - 190, 560, 340)).save_png("%s/%03d.png" % [dir_f, fr])
				lines.append("%03d state %d kind %s tele %s extra %d hero moved %.0f,%.0f hurt %.0f snare %.1f chill %.1f foe hp %.0f pal hp %.0f hasten %.1f" % [fr, fo.state, fo.atk_kind, str(fo.tele.get("kind", "-")), fo.extra.size(), p.position.x - home_f.x, p.position.y - home_f.y, 1e6 - p.hp, p.snare_t, p.chill_t, fo.hp, pal.hp if is_instance_valid(pal) else -1.0, pal.hasten_t if is_instance_valid(pal) else -1.0])
				fr += 1
			var out_f := FileAccess.open("/tmp/film3/foe_%s.txt" % sp_f, FileAccess.WRITE)
			for l in lines: out_f.store_line(l)
			out_f.close(); print("FOEFILM ", sp_f, " ", kind_f, " frames ", fr, " began ", began)
		hud.visible = true
	if only_has("balance88"):                                          # 0.88.0: how hard each zone is for a typical hero at its recommended level: blows, the share a hit takes, and bot fights (headless)
		var B8 = preload("res://tests/balance88.gd"); var reps := 2; var keep_ch: int = int(G.settings.challenge)
		for a_s in OS.get_cmdline_user_args():
			if a_s.begins_with("--reps="): reps = int(a_s.split("=")[1])
			if a_s.begins_with("--challenge="): G.settings.challenge = int(a_s.split("=")[1])
		Engine.time_scale = 4.0; Engine.physics_ticks_per_second = 240; Engine.max_physics_steps_per_frame = 16; hud.close_window(false)
		var zones8: Array = DB.ZONE_ORDER
		for a_s in OS.get_cmdline_user_args():
			if a_s.begins_with("--zones="): zones8 = Array(a_s.split("=")[1].split(","))
		for b8 in zones8:
			w.leave() if not w.zone.is_empty() else null; w.arrive(b8); w.spawn_t = 1e9; p.iframes = 0.0; await wait(0.2)
			B8.kit(b8, {"bare": true}); var bare8: Dictionary = B8.table(w, b8, p.position)
			var parts8 := []
			for src8 in ["set", "food", "deck", "studies", "relics", "boons", "skills"]:
				B8.kit(b8, {"no": [src8]}); parts8.append("%s %d/%d%%" % [src8, int(G.max_hp()), int(G.bonus.atk)])
			B8.kit(b8); var t8: Dictionary = B8.table(w, b8, p.position)
			print("B88 %-8s without each: %s   (full kit: %d health, +%d%% attack; gear %s)" % [b8, ", ".join(parts8), int(G.max_hp()), int(G.bonus.atk), str(DB.gear("hands_%d" % G.wgrade()).stats)])
			print("B88 %-8s lv %2d (foes %d) grade %d hone %d | dmg %.1f (bare %.1f) hp %d (bare %d) def %d%% crit %d%% atk+%d%% swing x%.2f | bonus %s" % [b8, B8.rec(b8), G.level_of(b8), G.wgrade(), int(G.state.player.wlv.sword) - 1, float(t8.wd), float(bare8.wd), int(t8.hp), int(bare8.hp), int(G.bonus.def), int(5 + G.bonus.crit), int(G.bonus.atk), float(t8.avg), str(G.bonus)])
			var roster8 := []
			for r8 in ["mA", "mB", "f1", "f2", "f3"]:
				var rc8 = w.spawn_creature({"sp": G.zone_foe(b8, r8), "v": 0, "mods": [], "lvl": G.level_of(b8), "crowd": 1}, p.position + Vector2(400, 400)); roster8.append("%s %s %.1f" % [r8, G.zone_foe(b8, r8).substr(4), float(rc8.max_hp) / float(t8.wd)]); w.creatures.erase(rc8); rc8.queue_free()
			print("B88   roster blows (open country, zone level): %s" % ", ".join(roster8))
			for k8 in ["normal", "folk", "lead", "champion", "named", "boss"]:
				if not t8.has(k8): continue
				var r8: Dictionary = t8[k8]
				print("B88   %-8s %-22s hp %6d atk %5.1f | blows %5.1f (bare kit %5.1f) swings %5.1f | hit %4.1f%% of health (bare %4.1f%%) -> %4.1f hits to KO | %4.1f blocks a bar" % [k8, String(r8.sp), int(r8.hp), float(r8.atk), float(r8.blows), float(bare8[k8].blows), float(r8.swings), 100.0 * float(r8.share), 100.0 * float(bare8[k8].share), 1.0 / maxf(0.001, float(r8.share)), float(r8.guard)])
			for kind8 in ([] if "--nofight" in OS.get_cmdline_user_args() else ["party", "band"]):
				for bot8 in ["brawl", "guard"]:
					var ts := []; var ls := []; var hs := []; var downs := 0; var bl := 0; var ws := [0, 0, 0, 0]
					for rep in reps:
						var f8: Dictionary = await B8.fight(get_tree(), w, b8, kind8, bot8)
						ts.append(snappedf(float(f8.t), 0.1)); ls.append(int(round(100.0 * float(f8.lost)))); hs.append(int(f8.hits)); bl += int(f8.blocks); ws[0] += int(f8.winds); ws[1] += int(f8.strikes); ws[2] += int(f8.broken); ws[3] += int(f8.far)
						if f8.down: downs += 1
					print("B88   fight %-5s %-5s (%d foes): time %s s, health lost %s %%, hits taken %s, blocks %d, knocked out %d of %d | wind-ups %d, struck %d, broken off %d, struck out of reach %d" % [kind8, bot8, B8.party(b8, kind8).size(), str(ts), str(ls), str(hs), bl, downs, reps, ws[0], ws[1], ws[2], ws[3]])
		Engine.time_scale = 1.0; Engine.physics_ticks_per_second = 60; G.settings.challenge = keep_ch
		get_tree().quit(); return
	if want("foeprobe"):                                               # one enemy of a kind against a tamer who stands still: what it does, twice a second (headless)
		w.leave(); w.arrive("meadow"); var home_q: Vector2 = (Vector2(w.centers["meadow"]) + Vector2(0.5, 3.0)) * DB.TILE; p.position = home_q; w._limits(); p.iframes = 99999.0; w.spawn_t = 99999.0; await wait(0.5)
		var kinds_q: Array = ["foe_hornet"]
		for a_s in OS.get_cmdline_user_args():
			if a_s.begins_with("--foe="): kinds_q = Array(a_s.split("=")[1].split(","))
		for sp_q in kinds_q:
			for cc in w.creatures:
				if is_instance_valid(cc): cc.queue_free()
			w.creatures.clear(); await wait(0.2)
			var in_q: Dictionary = G.make_inst(sp_q, 3, 1.0)
			if "--asboss" in OS.get_cmdline_user_args(): in_q["boss"] = true
			var f_q = w.spawn_creature(in_q, home_q + Vector2(110, 0)); f_q.aggro = true; var log_q := ""; var hits_q: int = p.hits_taken; f_q.max_hp *= 20.0; f_q.hp = f_q.max_hp * 0.6; f_q.abil_cd = 1.5
			var pal_q = w.spawn_creature(G.make_inst(sp_q, 3, 1.0), home_q + Vector2(130, 30)); pal_q.aggro = true; pal_q.max_hp *= 20.0; pal_q.hp = pal_q.max_hp * 0.5; pal_q.abil_cd = 999.0; var used_q := {}
			for i in (120 if "--asboss" in OS.get_cmdline_user_args() else 44):
				await wait(0.25)
				if not is_instance_valid(f_q): break
				if f_q.state in [Creature.S_WINDUP, Creature.S_ATTACK]: used_q[f_q.atk_kind] = int(used_q.get(f_q.atk_kind, 0)) + 1
				if i == 20 and not "--asboss" in OS.get_cmdline_user_args(): f_q.abil_cd = 0.0
				if i % 2 == 1: continue
				log_q += "%d:%s%s " % [int(f_q.position.distance_to(p.position)), str(f_q.state), ("/" + f_q.atk_kind + ("!" if f_q.loud() else "")) if f_q.state in [Creature.S_WINDUP, Creature.S_ATTACK] else ""]
			print("PROBE ", sp_q, " ability ", f_q.ability() if is_instance_valid(f_q) else [], " used ", used_q, " others now ", w.creatures.size(), (" | " + log_q) if "--verbose-probe" in OS.get_cmdline_user_args() else "")
	if only_has("holo151"):                                            # 1.5.1: the holo film: cards of every rarity and a spell side by side, small ones under them, at a few moments and tilts
		hud.visible = false
		var cl := CanvasLayer.new(); cl.layer = 60; add_child(cl); var dk := ColorRect.new(); dk.color = Color("2a2430"); dk.set_anchors_preset(Control.PRESET_FULL_RECT); cl.add_child(dk)
		var sps: Array = []
		for sid in DB.species:
			if CardPic.has(String(sid)) and not String(sid).begins_with("boss"): sps.append(String(sid))
			if sps.size() >= 5: break
		var cs := []
		for i in 4: cs.append({"uid": 900 + i, "art": 5, "sp": sps[i], "v": [1, 2, 3, 4][i], "mods": [], "lvl": 3, "grade": "essence", "gen": 0, "stall": false, "show": false, "bond": 0, "bonus": 1.0, "mint": false, "finish": "holo"})
		var spid: String = Ring.SPELLS.keys()[3]; cs.append({"uid": 950, "spell": spid, "v": 1, "mods": [], "grade": "essence", "finish": "holo"})
		for i in cs.size():
			var cv := CardView.new(); cv.position = Vector2(14 + i * 124, 14); cv.scale = Vector2(0.88, 0.88); cl.add_child(cv); cv.show_card(cs[i])
		var plain: Dictionary = cs[1].duplicate(); plain.erase("finish"); plain.uid = 960
		for i in 6:
			var th := CardThumb.new(); th.position = Vector2(14 + i * 48, 222); cl.add_child(th); th.setup(cs[i % 4] if i < 5 else plain, "card")
		for k in 4:
			await wait(0.9 + k * 0.6); await shot("holo151_%d" % k)
		print("H151 done")

	if only_has("host160"):                                            # 1.6.0: a tournament at your own Play Tables: people sitting at every seat, each way the tables turn, and the windows
		var F6 := "/tmp/h160"; DirAccess.make_dir_recursive_absolute(F6)
		var w6 = hud.world; hud.close_window(false)
		if not w6.zone.is_empty(): w6.leave()
		w6.arrive("home"); w6.enter_shop(false); await wait(0.5); G.state.time = DB.DAY_LEN * (int(G.state.day) - 1 + 11.0 / 24.0); rich_bag(); G.state.gold = 900000; G.add_rep(3000)
		var grab6 := func(nm: String, at: Vector2, half: Vector2) -> void:
			await RenderingServer.frame_post_draw
			var im: Image = get_viewport().get_texture().get_image(); var c := Vector2i(Vector2(im.get_size()) * 0.5 + (at - w6.cam.get_screen_center_position()) * 2.0)
			im.get_region(Rect2i(c.x - int(half.x) * 2, c.y - int(half.y) * 2, int(half.x) * 4, int(half.y) * 4)).save_png("%s/%s.png" % [F6, nm])
		var rr6: Rect2i = w6.shop_rect(); var placed6 := []
		for rot6 in [0, 1, 2, 3]:
			for b6 in placed6: w6.town._remove_node(b6); G.state.buildings.erase(b6)
			placed6.clear()
			for b6 in G.state.buildings.filter(func(x): return x.type == "tavern"): w6.town._remove_node(b6); G.state.buildings.erase(b6)
			w6.town.place_rot = rot6; var done6 := false
			for yy in range(rr6.position.y + 2, rr6.end.y - 2):
				for xx in range(rr6.position.x + 2, rr6.end.x - 2):
					if not done6 and w6.town.can_place("tavern", Vector2i(xx, yy), rot6, true) == "" and w6.town.place_at("tavern", Vector2i(xx, yy)): placed6.append(G.state.buildings[-1]); done6 = true
			w6.town.place_rot = 0
			if not done6: print("H160 no room for rot ", rot6); continue
			var ppl := []
			for k6 in DB.HOST_SEATS: ppl.append({"name": "P%d" % k6, "rate": 0.4, "look": k6 * 3, "hue": k6 * 0.13, "arrive": 8.0, "st": "seated", "seat": k6, "paid": 0, "place": 0})
			G.state["host"] = {"day": int(G.state.day), "tier": 0, "seed": 5, "phase": "reg", "you": -1, "people": ppl, "fees": 0, "sales": 0, "prizes": 0, "size": 0, "draws": [], "wins": [], "matches": [], "semis": [], "log": []}
			w6.town._clear_sitters(); await wait(0.5)
			var mid6: Vector2 = w6.town.mid_of(placed6[0]); w6.player.position = mid6 + Vector2(0, 40); w6.cam.reset_smoothing(); await wait(0.5)
			w6.player.position = mid6 + Vector2(-60, 30); await wait(0.6)
			await grab6.call("seats_rot%d" % rot6, mid6 + Vector2(0, -6), Vector2(52, 48))
			print("H160 rot ", rot6, " sitters ", w6.town.sitters.size())
		await shot("h160_room")
		for rot6 in [1, 0]:                                             # two more sets of tables, for a bigger tournament
			w6.town.place_rot = rot6; var done7 := false
			for yy in range(rr6.position.y + 2, rr6.end.y - 2):
				for xx in range(rr6.position.x + 2, rr6.end.x - 2):
					if not done7 and w6.town.can_place("tavern", Vector2i(xx, yy), rot6, true) == "" and w6.town.place_at("tavern", Vector2i(xx, yy)): done7 = true
			w6.town.place_rot = 0
		print("H160 tables ", G.count_of("tavern"))
		# a tournament for real: announced, players at the counter, the bracket
		G.state.erase("host"); G.state.erase("host_next"); w6.town._clear_sitters(); G.state["shop_open"] = true
		var tier6 := 0
		for i6 in 3:
			if G.host_tier_why(i6) == "": tier6 = i6
		G.host_announce(tier6); var hh6: Dictionary = G.host(); print("H160 announced ", tier6, " players ", (hh6.people as Array).size())
		for p6 in hh6.people: p6["arrive"] = G.hour() - 0.01
		hud.open(HostWindow.new(hud)); await wait(0.5); await shot("h160_register"); _size("host register", hud.window); hud.close_window(false)
		await wait(5.0); w6.player.position = w6.town.till() + Vector2(-50, 30); await wait(3.0); await shot("h160_counter")
		for k6 in (hh6.people as Array).size(): G.host_register(k6)
		await wait(2.0); await shot("h160_seated")
		G.state.time = DB.DAY_LEN * (int(G.state.day) - 1 + 17.05 / 24.0); G.host_tick(); await wait(3.0); await shot("h160_play")
		hud.open(HostWindow.new(hud)); await wait(0.5); await shot("h160_bracket"); _size("host bracket", hud.window); hud.close_window(false)
		G.state.erase("host"); G.state.erase("host_next"); hud.open(HostWindow.new(hud)); await wait(0.5); await shot("h160_lobby"); _size("host lobby", hud.window); hud.close_window(false)
		G.state["tour_best"] = {"0": 1, "1": 2}; G.state.erase("tour"); hud.open_tournament(); await wait(0.5); await shot("h160_hall"); _size("hall lobby", hud.window); hud.close_window(false)
		G._tour_draw(3); hud.open_tournament(); await wait(0.5); await shot("h160_hall_bracket"); _size("hall bracket", hud.window); hud.close_window(false); G.state.erase("tour")
		print("H160 done")

	if only_has("grip152"):                                            # 1.5.0: how each weapon is held and swung, on all four sides: at ease, walking, guarding, and every step of its combo at set moments
		var F := "/tmp/g152"; DirAccess.make_dir_recursive_absolute(F)
		w.leave(); w.arrive("meadow"); var home: Vector2 = (Vector2(w.centers["meadow"]) + Vector2(0.5, 6.0)) * DB.TILE
		p.position = home; w._limits(); hud.visible = false; G.state.player.level = 20; G.recalc(); G.state.time = DB.DAY_LEN * 0.45; w.spawn_t = 99999.0; await wait(0.6)
		for cc in w.creatures: if is_instance_valid(cc): cc.queue_free()
		w.creatures.clear(); w.cam.reset_smoothing(); await wait(0.3)
		var grab := func(nm: String, at: Vector2, half: Vector2) -> void:
			await RenderingServer.frame_post_draw
			var im: Image = get_viewport().get_texture().get_image(); var c := Vector2i(Vector2(im.get_size()) * 0.5 + (at - w.cam.get_screen_center_position()) * 2.0)
			im.get_region(Rect2i(c.x - int(half.x) * 2, c.y - int(half.y) * 2, int(half.x) * 4, int(half.y) * 4)).save_png("%s/%s.png" % [F, nm])
		p.set_physics_process(false)
		var only_w := ""
		for a in OS.get_cmdline_user_args():
			if a.begins_with("--weapon="): only_w = a.split("=")[1]
		for wn in ["sword", "greatsword", "dagger", "crossbow"]:
			if only_w != "" and only_w != wn: continue
			if not G.state.player.owned.has(wn): G.state.player.owned.append(wn)
			G.state.player.wlv[wn] = 3; G.state.player.weapon = wn; p.refresh_weapon()
			for ad in [["r", Vector2.RIGHT], ["l", Vector2.LEFT], ["d", Vector2.DOWN], ["u", Vector2.UP]]:
				p.auto_aim = ad[1]; p.aim = ad[1]; p.state = Player.MOVE; p.calm_t = 0.0; p.buffered = 0.0; p.hurt_t = 0.0
				p._animate(0.0, Vector2.ZERO); await grab.call("%s_%s_0ease" % [wn, ad[0]], p.position + Vector2(0, -10), Vector2(54, 46))
				for k in 3: p._animate(0.03, ad[1]); await grab.call("%s_%s_1walk%d" % [wn, ad[0], k], p.position + Vector2(0, -10), Vector2(54, 46))
				p.state = Player.GUARD; p._animate(0.0, Vector2.ZERO); await grab.call("%s_%s_2guard" % [wn, ad[0]], p.position + Vector2(0, -10), Vector2(54, 46))
				p.state = Player.MOVE; p.combo = 0; p.since_dash = 9.0
				for st in (3 if wn != "dagger" else 4):
					p.state = Player.MOVE; p.aim = ad[1]; p.reload = 0.0; p.ammo = 9; var c0: int = p.combo; p._begin_attack(); p.knock = Vector2.ZERO
					var wind: float = p.atk_wind; var a1: float = float(p.atk[1]); var a2: float = float(p.atk[2])
					var ts := [-wind, -wind * 0.4, 0.0, a1 * 0.3, a1 * 0.6, a1, a1 + a2 * 0.5, a1 + a2]
					for ti in ts.size():
						p.atk_t = float(ts[ti]); p.state = Player.ATTACK; p._animate(0.0, Vector2.ZERO)
						await grab.call("%s_%s_3c%d_%d" % [wn, ad[0], c0, ti], p.position + Vector2(0, -10), Vector2(54, 46))
					p.state = Player.MOVE
					if wn == "crossbow": break
		p.set_physics_process(true)
		print("G152 done")

	if only_has("fight94"):                                            # 0.94.0: every frame of: a plain bite's warning, the axe and the pick on all four sides, each weapon's combo, the crossbow (--fixed-fps 60)
		var F := "/tmp/f94"; DirAccess.make_dir_recursive_absolute(F)
		w.leave(); w.arrive("meadow"); var home: Vector2 = (Vector2(w.centers["meadow"]) + Vector2(0.5, 3.0)) * DB.TILE
		p.position = home; w._limits(); hud.visible = false; G.state.player.level = 20; G.recalc(); G.state.time = DB.DAY_LEN * 3.45; w.spawn_t = 99999.0; await wait(0.6)
		for cc in w.creatures: if is_instance_valid(cc): cc.queue_free()
		w.creatures.clear()
		var grab := func(nm: String, at: Vector2, half: Vector2) -> void:
			await RenderingServer.frame_post_draw
			var im: Image = get_viewport().get_texture().get_image(); var c := Vector2i(Vector2(im.get_size()) * 0.5 + (at - w.cam.get_screen_center_position()) * 2.0)
			im.get_region(Rect2i(c.x - int(half.x) * 2, c.y - int(half.y) * 2, int(half.x) * 4, int(half.y) * 4)).save_png("%s/%s.png" % [F, nm])
		# -- the tools, from each side of a tree and of a rock
		for kind in ["wood", "stone"]:
			var best := -1; var bd := 1e9
			for i in w.prop_at:
				var pp: Dictionary = w.prop_at[i]
				if not pp.alive or String(DB.props[pp.id].get("harvest", "")) != kind: continue
				var at := Vector2(pp.tx * 16 + 8, pp.ty * 16 + 8); var dd := at.distance_to(home)
				if dd < bd and dd > 40.0: bd = dd; best = i
			if best < 0: print("F94 no ", kind); continue
			var pr: Dictionary = w.prop_at[best]; var base := Vector2(pr.tx * 16 + 8, pr.ty * 16 + 8); pr.hp = 999
			for side in [["r", Vector2(-15, 1), Vector2.RIGHT], ["l", Vector2(15, 1), Vector2.LEFT], ["d", Vector2(0, -13), Vector2.DOWN], ["u", Vector2(0, 15), Vector2.UP]]:
				p.position = base + Vector2(side[1]); w.cam.reset_smoothing(); p.state = Player.MOVE; p.auto_aim = side[2]; p.aim = side[2]; await wait(0.3)
				p._begin_attack(); print("F94 ", kind, " ", side[0], " tool ", p.tool)
				for f in 26:
					await get_tree().physics_frame
					if f % 2 == 0: await grab.call("tool_%s_%s_%02d" % [kind, side[0], f], p.position + Vector2(0, -8), Vector2(34, 26))
				await wait(0.5)
		# -- each weapon's combo, aimed right, then down
		p.position = home + Vector2(0, 40); w.cam.reset_smoothing(); p._put_tool_away()
		for wn in ["sword", "greatsword", "dagger"]:
			if not G.state.player.owned.has(wn): G.state.player.owned.append(wn)
			G.state.player.wlv[wn] = 1; G.state.player.weapon = wn; p.refresh_weapon()
			for ad in [["r", Vector2.RIGHT], ["d", Vector2.DOWN]]:
				p.auto_aim = ad[1]; p.aim = ad[1]; p.state = Player.MOVE; p.combo = 0; await wait(0.4); var fr := 0
				for sw in (3 if wn != "dagger" else 5):
					p.state = Player.MOVE; p.aim = ad[1]; p._begin_attack()
					while p.state == Player.ATTACK and fr < 200:
						await get_tree().physics_frame
						if fr % 2 == 0: await grab.call("w_%s_%s_%03d" % [wn, ad[0], fr], p.position + Vector2(0, -8), Vector2(34, 26))
						fr += 1
		# -- a plain bite: its warning on the ground, frame by frame
		p.position = home + Vector2(0, 40); w.cam.reset_smoothing(); p.hp = 1e6; G.state.player.weapon = "sword"; p.refresh_weapon(); p.auto_aim = Vector2.RIGHT
		var foe = w.spawn_creature(G.make_inst("thistle_boar", 3, 1.0), p.position + Vector2(40, 0)); foe.aggro = true; foe.max_hp *= 30.0; foe.hp = foe.max_hp; foe.abil_cd = 99.0
		var fb := 0; var seen := 0
		while fb < 400 and seen < 2:
			await get_tree().physics_frame; fb += 1
			if not is_instance_valid(foe): break
			if foe.state == Creature.S_WINDUP:
				var i0 := 0
				while foe.state == Creature.S_WINDUP or i0 < 3:
					await grab.call("tele_%d_%02d" % [seen, i0], (p.position + foe.position) * 0.5 + Vector2(0, -4), Vector2(48, 28)); print("F94 tele ", seen, " ", i0, " t ", snappedf(float(foe.tele.get("t", -1)), 0.01), " now ", w.tele.is_now(foe.tele) if not foe.tele.is_empty() else "-")
					await get_tree().physics_frame; i0 += 1
					if i0 > 60: break
				seen += 1
		if is_instance_valid(foe): foe.queue_free()
		w.creatures.clear()
		# -- the crossbow: one bolt to a pull, from a dash too; a bolt breaks a plant
		if not G.state.player.owned.has("crossbow"): G.state.player.owned.append("crossbow")
		G.state.player.wlv["crossbow"] = 1; G.state.player.weapon = "crossbow"; p.refresh_weapon(); p.reload = 0.0; p.ammo = 3
		var plant := -1; var pd := 1e9
		for i in w.prop_at:
			var pp2: Dictionary = w.prop_at[i]
			if not pp2.alive: continue
			var hv := String(DB.props[pp2.id].get("harvest", ""))
			if hv in ["wood", "stone", "loot", ""] or Player.TOOL_FOR.has(hv): continue
			var at2 := Vector2(pp2.tx * 16 + 8, pp2.ty * 16 + 8); var d2 := at2.distance_to(home)
			if d2 < pd: pd = d2; plant = i
		if plant >= 0:
			var pl2: Dictionary = w.prop_at[plant]; var at3 := Vector2(pl2.tx * 16 + 8, pl2.ty * 16 + 8); var hp0 := int(pl2.hp)
			p.position = at3 + Vector2(-50, -2); w.cam.reset_smoothing(); p.auto_aim = (at3 + Vector2(0, -9) - (p.position + Vector2(0, -9))).normalized(); p.state = Player.MOVE; await wait(0.3)
			for k in 4:
				p.state = Player.MOVE; p.reload = 0.0; p._begin_attack()
				for f in 20:
					await get_tree().physics_frame
					if k == 0 and f % 2 == 0: await grab.call("xbow_plant_%02d" % f, (p.position + at3) * 0.5, Vector2(44, 26))
				if not pl2.alive: break
			print("F94 plant ", pl2.id, " hp ", hp0, " -> ", pl2.hp, " alive ", pl2.alive)
		p.position = home + Vector2(0, 40); w.cam.reset_smoothing(); await wait(0.3)
		p.ammo = 3; p.reload = 0.0; p.state = Player.MOVE; p.auto_aim = Vector2.RIGHT; p.since_dash = 0.0; p._begin_attack(); await get_tree().physics_frame
		var nb := 0
		for n in w.ents.get_children(): if n is Projectile and n.friendly: nb += 1
		print("F94 dash bolts ", nb)
		p.auto_aim = Vector2.ZERO; hud.visible = true
	if only_has("show94"):                                             # 0.94.0: pictures for the change list: the bite's warning before and at the block moment, the axe swing from the front, a crossbow bolt into a plant
		var F := "/tmp/show94"; DirAccess.make_dir_recursive_absolute(F); get_viewport().warp_mouse(Vector2(1270, 10))
		w.leave(); w.arrive("meadow"); var home: Vector2 = (Vector2(w.centers["meadow"]) + Vector2(0.5, 3.0)) * DB.TILE
		p.position = home; w._limits(); hud.visible = false; G.state.player.level = 20; G.recalc(); G.state.time = DB.DAY_LEN * 3.45; w.spawn_t = 99999.0; await wait(0.6)
		for cc in w.creatures: if is_instance_valid(cc): cc.queue_free()
		w.creatures.clear()
		var grab := func(nm: String, at: Vector2, half: Vector2) -> void:
			await RenderingServer.frame_post_draw
			var im: Image = get_viewport().get_texture().get_image(); var c := Vector2i(Vector2(im.get_size()) * 0.5 + (at - w.cam.get_screen_center_position()) * 2.0)
			im.get_region(Rect2i(c.x - int(half.x) * 2, c.y - int(half.y) * 2, int(half.x) * 4, int(half.y) * 4)).save_png("%s/%s.png" % [F, nm])
		# the bite: once while it winds up, once at the block moment
		p.position = home + Vector2(0, 40); w.cam.reset_smoothing(); p.hp = 1e6; G.state.player.weapon = "sword"; p.refresh_weapon(); p.auto_aim = Vector2.RIGHT; p.aim = Vector2.RIGHT
		var foe = w.spawn_creature(G.make_inst("thistle_boar", 3, 1.0), p.position + Vector2(40, 0)); foe.aggro = true; foe.max_hp *= 30.0; foe.hp = foe.max_hp; foe.abil_cd = 99.0
		var got_early := false; var got_now := false; var fb := 0
		while fb < 600 and not got_now:
			await get_tree().physics_frame; fb += 1
			if not is_instance_valid(foe): break
			if foe.state == Creature.S_WINDUP and not foe.tele.is_empty():
				var mid: Vector2 = (p.position + foe.position) * 0.5 + Vector2(0, -6)
				if not got_early and float(foe.tele.get("t", 0.0)) > 0.3 and not w.tele.is_now(foe.tele): await grab.call("bite_1_winding_up", mid, Vector2(64, 36)); got_early = true
				elif got_early and w.tele.is_now(foe.tele): await grab.call("bite_2_block_now", mid, Vector2(64, 36)); got_now = true
		if is_instance_valid(foe): foe.queue_free()
		w.creatures.clear()
		# the axe at a tree, facing the tree from above it (we see the hero's front): start, middle, end of the swing
		var best := -1; var bd := 1e9
		for i in w.prop_at:
			var pp: Dictionary = w.prop_at[i]
			if not pp.alive or String(DB.props[pp.id].get("harvest", "")) != "wood": continue
			var at := Vector2(pp.tx * 16 + 8, pp.ty * 16 + 8); var dd := at.distance_to(home)
			if dd < bd and dd > 40.0: bd = dd; best = i
		if best >= 0:
			var pr: Dictionary = w.prop_at[best]; var base := Vector2(pr.tx * 16 + 8, pr.ty * 16 + 8); pr.hp = 999
			for side in [["front", Vector2(0, -13), Vector2.DOWN], ["back", Vector2(0, 15), Vector2.UP]]:
				p.position = base + Vector2(side[1]); w.cam.reset_smoothing(); p.state = Player.MOVE; p.auto_aim = side[2]; p.aim = side[2]; await wait(0.4)
				p._begin_attack()
				for f in 26:
					await get_tree().physics_frame
					if f in [1, 8, 14]: await grab.call("axe_%s_%02d" % [side[0], f], p.position + Vector2(0, -6), Vector2(30, 26))
				await wait(0.5)
		# the crossbow: a bolt in flight to a plant, and the plant struck
		if not G.state.player.owned.has("crossbow"): G.state.player.owned.append("crossbow")
		G.state.player.wlv["crossbow"] = 1; G.state.player.weapon = "crossbow"; p.refresh_weapon(); p.reload = 0.0; p.ammo = 3
		var plant := -1; var pd := 1e9
		for i in w.prop_at:
			var pp2: Dictionary = w.prop_at[i]
			if not pp2.alive: continue
			var hv := String(DB.props[pp2.id].get("harvest", ""))
			if hv in ["wood", "stone", "loot", ""] or Player.TOOL_FOR.has(hv): continue
			var at2 := Vector2(pp2.tx * 16 + 8, pp2.ty * 16 + 8); var d2 := at2.distance_to(home)
			if d2 < pd: pd = d2; plant = i
		if plant >= 0:
			var pl2: Dictionary = w.prop_at[plant]; var at3 := Vector2(pl2.tx * 16 + 8, pl2.ty * 16 + 8)
			p.position = at3 + Vector2(-60, -2); w.cam.reset_smoothing(); p.auto_aim = (at3 + Vector2(0, -9) - (p.position + Vector2(0, -9))).normalized(); p.state = Player.MOVE; await wait(0.4)
			p.state = Player.MOVE; p.reload = 0.0; p._begin_attack()
			for f in 24:
				await get_tree().physics_frame
				if f in [5, 14]: await grab.call("xbow_%02d" % f, (p.position + at3) * 0.5 + Vector2(0, -6), Vector2(56, 30))
			print("SHOW94 plant ", pl2.id, " hp ", pl2.hp, " alive ", pl2.alive)
		p.auto_aim = Vector2.ZERO; hud.visible = true
	if want("swingup"):                                                # a sword swing with your back to us, six moments of it (0.55.0: the arm used to cross the body)
		if not w.zone.is_empty(): w.leave()
		await wait(0.5); hud.visible = false; G.state.time = DB.DAY_LEN * 3.45; p.position = (Vector2(w.centers["city"]) + Vector2(0.5, 7.5)) * DB.TILE; w.cam.reset_smoothing(); p.auto_aim = Vector2.UP; await wait(0.4)
		for k in 6:
			p.state = Player.MOVE; Input.action_press("attack"); await wait(0.03); Input.action_release("attack"); await wait(0.04 + 0.05 * k); await shot("swingup_%d" % k); await wait(0.6)
		p.auto_aim = Vector2.ZERO; hud.visible = true
	if want("ring3"):                                                  # 0.59.0: the bigger card list, the day's shelf at the tavern, and a table with traps, gear and a field on it
		G.state.gold = 50000; G.recalc()
		for i in 16:
			var inst_r := G.make_inst(G.roll_species(DB.BIOMES[i % 12]), 1, 3.0); G.make_card(inst_r)
			if i < 12: G.state.player.deck[i] = int(G.state.cards[-1].uid)
		G.recalc(); await wait(0.3)
		for id in Ring.SPELL_ORDER:
			if Ring.SPELL_ORDER.find(id) % 3 != 1: G.grant_spell(id, 1)
		G.state.player.spell_deck = ["spark", "mend", "firebolt", "snap_trap", "thorn_mail", "full_moon", "hush", "inferno"]
		hud.open_menu("Cards"); await wait(0.5); hud.window.cards_view = "Spells and utility"; hud.window.sel_spell = "hush"; hud.window.rebuild(); await wait(0.5); await shot("ring3_cards_trap")
		hud.window.sel_spell = "inferno"; hud.window.rebuild(); await wait(0.4); await shot("ring3_cards_mythic"); hud.window.sel_spell = "lifeline"; hud.window.rebuild(); await wait(0.4); await shot("ring3_cards_gear"); hud.close_window(false)
		hud.open_shop("tavern"); await wait(0.4); hud.window.tav_tab = "Cards for sale"; hud.window.rebuild(); await wait(0.5); await shot("ring3_shop"); hud.close_window(false)
		var rw3 := RingWindow.new(hud, G.regular_match(0)); hud.open(rw3); await wait(2.5)
		for sd in 2:
			var placed := 0
			for c3 in G.state.cards:
				if placed < 2 and rw3.s.units[sd][placed] == null: rw3.s.units[sd][placed] = Ring._unit(rw3.s, c3); placed += 1
		rw3.s.units[0][0].gear = "thorn_mail"; rw3.s.units[1][1].gear = "twin_fang"; rw3.s.trap[0] = ["snap_trap", "hush"]; rw3.s.trap[1] = ["pitfall"]; rw3.s.field = "full_moon"; rw3.s.aura[0] = ["war_drum"]; rw3.s.aura[1] = ["bone_altar", "toll_gate"]
		rw3.s.hand[0] = [Ring.spell_card("pitfall"), Ring.spell_card("lifeline"), Ring.spell_card("fog"), Ring.spell_card("inferno"), Ring.spell_card("zap"), Ring.spell_card("soul_pact"), Ring.spell_card("second_wind")]
		rw3.s.spirit[0] = 8; rw3.sel_card = -1; rw3._sync(); await wait(0.5); await shot("ring3_table")
		rw3.hover_card = 1; await wait(0.3); await shot("ring3_table_hover"); Ring._say(rw3.s, 1, "Pitfall goes off."); await wait(0.4); await shot("ring3_table_note"); hud.close_window(false)
	if only_has("ring94"):                                              # 0.94.0: the creature examine, the recap of played cards, the deck builder
		G.state.gold = 50000; G.recalc()
		for i in 16:
			var inst_q := G.make_inst(G.roll_species(DB.BIOMES[i % 12]), 1, 3.0); G.make_card(inst_q)
			if i < 12: G.state.player.deck[i] = int(G.state.cards[-1].uid)
		G.recalc(); await wait(0.3)
		var rq := RingWindow.new(hud, G.regular_match(0)); hud.open(rq); var gq := 0
		while rq.phase != "you" and gq < 60: await wait(0.1); gq += 1
		var mine_q: Array = G.state.cards.filter(func(c): return not c.has("spell") and String(DB.species[c.sp].element) != "shadow")
		var theirs_q: Array = rq.s.deck[1].filter(func(c): return not Ring.is_spell(c) and String(DB.species[c.sp].element) != "shadow")
		rq.s.units[0][0] = Ring._unit(rq.s, mine_q[0]); rq.s.units[0][2] = Ring._unit(rq.s, mine_q[1])
		for l in 3: rq.s.units[1][l] = Ring._unit(rq.s, theirs_q[l])
		rq.s.units[1][1].gear = "thorn_mail"; rq.s.units[1][1].poison = 1; rq.s.units[1][1].shield = true; rq.s.units[1][1].chill = 1
		rq.s.aura[1] = ["toll_gate"]; rq.s.trap[1] = ["pitfall"]
		rq.s.hand[0] = [mine_q[2], Ring.spell_card("fireball"), Ring.spell_card("mend"), mine_q[3]]; rq.s.spirit[0] = 6; rq.snap = Ring.clone(rq.s); rq._sync(); rq._forecast(); await wait(0.4)
		var mvq := func(pos: Vector2) -> void:
			var e := InputEventMouseMotion.new(); e.position = pos; rq._table_input(e)
		mvq.call(Vector2(300, 250)); await wait(0.2); await shot("ring94_turn")
		mvq.call(rq._unit_mid(1, 1)); await wait(0.3); await shot("ring94_tip_rival")
		mvq.call(rq._unit_mid(0, 0)); await wait(0.3); await shot("ring94_tip_mine")
		mvq.call(rq.hand_rect(0).get_center()); await wait(0.3); await shot("ring94_tip_hand")
		mvq.call(Vector2(300, 250))
		rq.s.hand[1] = [Ring.spell_card("fireball"), Ring.spell_card("hush"), theirs_q[3]]; rq.s.spirit[1] = 9; rq.cfg["deep"] = 1; rq.phase = "busy"; rq._rival_moves(); rq.cfg["deep"] = 0
		Engine.time_scale = 0.0
		for k in 60:
			rq._process(0.03)
			if not rq.reveal.is_empty() and float(rq.reveal.t) > 0.5: break
		await wait(0.05); await shot("ring94_reveal"); Engine.time_scale = 1.0
		while not rq.queue.is_empty() or not rq.cur.is_empty(): await wait(0.1)
		rq.phase = "you"; await wait(0.3); await shot("ring94_after_rival")
		for i in mini(3, rq.recap_rects.size()):
			mvq.call(rq.recap_rect(i).get_center()); await wait(0.3); await shot("ring94_recap_tip_%d" % i)
		print("PEEK ring94 spill ", rq.spill); hud.close_window(false)
	if only_has("stock94"):                                             # 0.94.0: the stock window, with a mid-game's worth of goods
		var k94 := 0
		for id in DB.ITEM_ORDER:
			k94 += 1
			if k94 % 3 == 0: G.bag_add(id, 3 + k94 % 11)
			if k94 % 2 == 0: G.add(id, 5 + (k94 * 7) % 60)
		G.add_essence("meadow", 1); G.add_essence("meadow", 2); G.state.player["purse"] = 370
		hud.open(ShelfWindow.new(hud)); await wait(0.6); await shot("stock94_window"); print("PEEK stock94 ", hud.window.size, " spills ", UIKit.spills(hud.window))
		var w94s = hud.window
		if w94s.get("stock_tab") != null:
			for t94 in w94s.TABS:
				w94s.stock_tab = String(t94[0]); w94s.rebuild(); await wait(0.3); await shot("stock94_tab_" + String(t94[0]))
		hud.close_window(false)
	if only_has("cards94"):                                             # 0.94.0: the Cards page: filters, a bigger grid, a deck card examined before it is taken out
		for i in 40:
			var inst_c := G.make_inst(G.roll_species(DB.BIOMES[i % 12]), 1, 3.0); G.make_card(inst_c)
			if i < 8: G.state.player.deck[i] = int(G.state.cards[-1].uid)
		G.recalc(); hud.open_menu("Cards"); await wait(0.5); await shot("cards94_page")
		var w94 = hud.window
		if w94.get("card_filter") != null:
			w94.card_filter = "nature"; w94.rebuild(); await wait(0.3); await shot("cards94_filter")
			w94.card_filter = ""; w94.rebuild(); await wait(0.2)
		w94.sel_card = int(G.state.player.deck[0]); w94.rebuild(); await wait(0.3); await shot("cards94_deck_pick")
		w94.cards_view = "Spells and utility"; w94.rebuild(); await wait(0.3); await shot("cards94_spells"); hud.close_window(false)
	if want("ring88"):                                                 # 0.88.0: the table laid out again: your turn, dragging a card, spell effects as they happen, the result
		G.state.gold = 50000; G.recalc()
		for i in 16:
			var inst_r := G.make_inst(G.roll_species(DB.BIOMES[i % 12]), 1, 3.0); G.make_card(inst_r)
			if i < 12: G.state.player.deck[i] = int(G.state.cards[-1].uid)
		G.recalc(); await wait(0.3)
		var rw := RingWindow.new(hud, G.regular_match(0)); hud.open(rw); var g0 := 0
		while rw.phase != "you" and g0 < 60: await wait(0.1); g0 += 1
		var mine_c: Array = G.state.cards.filter(func(c): return not c.has("spell") and String(DB.species[c.sp].element) != "shadow")
		var theirs_c: Array = rw.s.deck[1].filter(func(c): return not Ring.is_spell(c) and String(DB.species[c.sp].element) != "shadow")
		rw.s.units[0][0] = Ring._unit(rw.s, mine_c[0]); rw.s.units[0][2] = Ring._unit(rw.s, mine_c[1]); rw.s.units[0][2].hp = int(rw.s.units[0][2].max) - 2
		for l in 3: rw.s.units[1][l] = Ring._unit(rw.s, theirs_c[l])
		rw.s.aura[1] = ["toll_gate"]; rw.s.trap[1] = ["pitfall"]
		var keep_units: Array = [rw.s.units[0].map(func(u): return u.duplicate() if u != null else null), rw.s.units[1].map(func(u): return u.duplicate() if u != null else null)]
		var fresh := func() -> Array: return [keep_units[0].map(func(u): return u.duplicate() if u != null else null), keep_units[1].map(func(u): return u.duplicate() if u != null else null)]
		var hand0 := [mine_c[2], Ring.spell_card("fireball"), Ring.spell_card("mend"), mine_c[3], Ring.spell_card("ward")]
		rw.s.hand[0] = hand0.duplicate(); rw.s.spirit[0] = 6; rw.snap = Ring.clone(rw.s); rw._sync(); rw._forecast(); await wait(0.4)
		var at_c := func(i: int) -> Vector2: return rw.hand_rect(i).get_center()
		var mv := func(pos: Vector2, held: bool) -> void:
			var e := InputEventMouseMotion.new(); e.position = pos; e.button_mask = MOUSE_BUTTON_MASK_LEFT if held else 0; rw._table_input(e)
		var btn := func(pos: Vector2, down: bool) -> void:
			var e := InputEventMouseButton.new(); e.position = pos; e.button_index = MOUSE_BUTTON_LEFT; e.pressed = down; rw._table_input(e)
		mv.call(at_c.call(1), false); await wait(0.3); await shot("ring88_turn_hover")
		mv.call(Vector2(300, 250), false); await wait(0.2); await shot("ring88_turn")
		var hand7 := mine_c.slice(0, 5) + [Ring.spell_card("fireball"), Ring.spell_card("mend")]      # 0.92.10: a full hand of seven, on the narrower cards
		rw.s.hand[0] = hand7; rw._sync(); rw._forecast(); await wait(0.4); await shot("ring88_hand7")
		rw.s.hand[0] = hand0.duplicate(); rw._sync(); rw._forecast(); await wait(0.2)
		btn.call(at_c.call(1), true); mv.call(at_c.call(1) + Vector2(0, -20), true); mv.call(Vector2(330, 150), true); await wait(0.3); await shot("ring88_drag_spell_free")
		mv.call(rw._unit_mid(1, 1) + Vector2(0, -6), true); await wait(0.3); await shot("ring88_drag_spell")
		mv.call(Vector2(RingWindow.MID, 100), true); await wait(0.1); btn.call(Vector2(RingWindow.MID, 100), false); await wait(0.2)
		btn.call(at_c.call(0), true); mv.call(at_c.call(0) + Vector2(0, -20), true); mv.call(Vector2(200, 120), true); await wait(0.3); await shot("ring88_drag_creature")
		btn.call(Vector2(200, 120), false); await wait(0.6); await shot("ring88_summoned")
		rw.hover_unit = int(rw.s.units[1][1].id); await wait(0.2); await shot("ring88_unit_tip"); rw.hover_unit = 0
		rw.fight_hover = true; await wait(0.2); await shot("ring88_order"); rw.fight_hover = false
		var cases := [["fireball", [1, 1], 0.42], ["mend", [0, 2], 0.3], ["ward", [0, 0], 0.25], ["war_drum", [-1, -1], 0.3], ["insight", [-1, -1], 0.35], ["venom", [1, 0], 0.45], ["snap_trap", [-1, -1], 0.45], ["thorn_mail", [0, 0], 0.35],
			["full_moon", [-1, -1], 0.35], ["frost_nova", [-1, -1], 0.3], ["meteor", [-1, -1], 0.5], ["banish", [1, 2], 0.4], ["chain", [1, 0], 0.25], ["inferno", [-1, -1], 0.4], ["smite", [1, 1], 0.36], ["siphon", [1, 0], 0.3], ["kindle", [-1, -1], 0.35], ["snare", [1, 2], 0.3], ["gust", [1, 1], 0.35], ["fury", [0, 0], 0.3], ["plague", [-1, -1], 0.4], ["bulwark", [-1, -1], 0.35], ["toll_gate", [-1, -1], 0.3], ["dispel", [-1, -1], 0.3]]
		for cs in cases:
			rw.s.units = fresh.call(); rw.s.field = ""; rw.s.aura = [[], ["war_drum"] if String(cs[0]) == "dispel" else []]; rw.s.trap = [[], ["pitfall"]]
			rw.fx.clear(); rw.pops.clear(); rw.disp.clear(); rw._sync(); rw.s.hand[0] = [Ring.spell_card(String(cs[0]))]; rw.s.spirit[0] = 20; await wait(0.15)
			var why: String = Ring.can_cast(rw.s, 0, 0, cs[1])
			if why != "": print("PEEK ring88 cannot cast ", cs[0], ": ", why); continue
			Engine.time_scale = 0.0; rw._commit(0, cs[1])                  # time stands still: the effect is stepped to the moment wanted, so the picture is the same however slow the machine
			for k in int(float(cs[2]) / 0.04): rw._process(0.04)
			await wait(0.05); await shot("ring88_fx_" + String(cs[0])); Engine.time_scale = 1.0; await wait(1.0)
		rw.s.units = fresh.call(); rw.fx.clear(); rw.disp.clear(); rw._sync(); rw.s.hand[0] = hand0.duplicate(); rw.s.spirit[0] = 6; rw.s.trap = [["snap_trap"], ["pitfall", "hush"]]; rw.s.aura = [["war_drum"], ["toll_gate"]]; rw.s.field = "fog"; rw._forecast(); await wait(0.4)
		var trap_r = null
		for ir in rw.icon_rects:
			if int(ir.side) == 1 and String(ir.kind) == "trap": trap_r = ir
		if trap_r != null: mv.call((trap_r.rect as Rect2).get_center(), false); await wait(0.2); await shot("ring88_trap_tip")
		rw.help = true; await wait(0.2); await shot("ring88_help"); rw.help = false
		btn.call(at_c.call(2), true); btn.call(at_c.call(2), false); mv.call(rw._unit_mid(0, 2) + Vector2(0, -4), false); await wait(0.3); await shot("ring88_click_selected")
		var rb := func(pos: Vector2) -> void:
			var e := InputEventMouseButton.new(); e.position = pos; e.button_index = MOUSE_BUTTON_RIGHT; e.pressed = true; rw._table_input(e)
		rb.call(Vector2(300, 120)); mv.call(Vector2(300, 260), false)
		rw.s.field = ""; rw.s.trap[1] = []; rw.s.hand[1] = [Ring.spell_card("fireball"), Ring.spell_card("hush")]; rw.s.spirit[1] = 9; rw.cfg["deep"] = 1; rw.phase = "busy"; rw._rival_moves(); rw.cfg["deep"] = 0
		Engine.time_scale = 0.0
		for k in 40:
			rw._process(0.03)
			if not rw.cur.is_empty() and String(rw.cur.t) == "cast" and String(rw.cur.card.spell) == "fireball" and rw.cur_t > 0.4: break
		await wait(0.05); await shot("ring88_rival_cast")
		for k in 60:
			rw._process(0.03)
			if not rw.cur.is_empty() and String(rw.cur.t) == "cast" and String(rw.cur.card.spell) == "hush" and rw.cur_t > 0.45: break
		await wait(0.05); await shot("ring88_rival_trap"); Engine.time_scale = 1.0
		while not rw.queue.is_empty() or not rw.cur.is_empty(): await wait(0.1)
		rw.phase = "you"
		rw._fight(); await wait(0.5); await shot("ring88_fight_a"); await wait(0.6); await shot("ring88_fight_b")
		Engine.time_scale = 4.0; var g1 := 0
		while rw.phase != "over" and g1 < 400:
			if rw.phase == "you" and rw.queue.is_empty() and rw.cur.is_empty(): Ring.ai_turn(rw.s, 0, 1.0, rw.rng); rw._sync(); rw._forecast(); rw._fight()
			await wait(0.1); g1 += 1
		Engine.time_scale = 1.0; await wait(0.5); await shot("ring88_over"); print("PEEK ring88 spill ", rw.spill); hud.close_window(false)
	if only_has("tcg91"):                                              # 0.91.0: card faces with keywords and abilities, the table with them in play, a trample, the new spells
		var cl9 := CanvasLayer.new(); cl9.layer = 60; add_child(cl9); var dark9 := ColorRect.new(); dark9.color = Color("2a2430"); dark9.set_anchors_preset(Control.PRESET_FULL_RECT); cl9.add_child(dark9)
		var faces := [["thistle_boar", 0, []], ["bramble_hen", 1, ["hardy"]], ["cinder_imp", 2, []], ["bog_toad", 1, ["swift", "keen", "hardy"]], ["frost_lynx", 3, []], ["boss_iron_warden", 4, []], ["rust_knight", 2, ["keen"]], ["archive_serpent", 1, []]]
		for page in 3:
			var made9 := []
			for i in 4:
				var c9 := {}
				if page < 2:
					var e9: Array = faces[page * 4 + i]; var mods9: Array = (e9[2] as Array).filter(func(m): return DB.MODS.has(m))
					if (e9[2] as Array).size() > mods9.size(): mods9 = DB.MODS.keys().slice(0, (e9[2] as Array).size())
					c9 = {"uid": 9100 + page * 4 + i, "art": page * 31 + i * 7 + 3, "sp": e9[0], "v": e9[1], "mods": mods9, "lvl": 3, "grade": "essence", "gen": 0, "stall": false, "show": false, "bond": 0, "bonus": 1.0, "mint": false}
				else: c9 = G.spell_item(["blood_price", "summoning_circle", "tidal_wave", "doppelganger"][i])
				var cv9 := CardView.new(); cv9.position = Vector2(22 + i * 152, 60); cl9.add_child(cv9); cv9.show_card(c9); made9.append(cv9)
			await wait(0.5); await shot("tcg91_cards_%d" % page)
			for cv9 in made9: cv9.queue_free()
		cl9.queue_free()
		G.state.gold = 50000
		for i in 14:
			var inst9 := G.make_inst(G.roll_species(DB.BIOMES[i % 12]), 1, 3.0); G.make_card(inst9)
			if i < 12: G.state.player.deck[i] = int(G.state.cards[-1].uid)
		G.recalc(); await wait(0.3)
		var rw9 := RingWindow.new(hud, G.regular_match(0)); hud.open(rw9); var g9 := 0
		while rw9.phase != "you" and g9 < 60: await wait(0.1); g9 += 1
		var cd9 := func(sp: String, v := 1) -> Dictionary: return {"uid": -9200, "sp": sp, "v": v, "mods": [], "lvl": 1, "grade": "living", "gen": 0}
		var lay := func() -> void:
			rw9.s.units = [[null, null, null], [null, null, null]]
			var mine9 := ["elder_bear", "storm_hawk", "thistle_boar"]; var theirs9 := ["meadow_hopper", "prickle_walker", "rust_knight"]
			for l in 3:
				var u0 := Ring._unit(rw9.s, cd9.call(mine9[l])); u0.fresh = false; rw9.s.units[0][l] = u0
				var u1 := Ring._unit(rw9.s, cd9.call(theirs9[l])); u1.fresh = false; rw9.s.units[1][l] = u1
			rw9.s.units[0][2].buff = 4; rw9.s.units[1][2].hp = 3; rw9.s.trap = [[], []]; rw9.s.aura = [[], []]; rw9.s.field = ""; rw9.s.mark = [[0, 0, 0], [0, 0, 0]]
			rw9.s.grave[0] = [cd9.call("fen_croc")]
			rw9.fx.clear(); rw9.pops.clear(); rw9.disp.clear(); rw9._sync(); rw9._forecast()
		lay.call()
		rw9.s.hand[0] = [cd9.call("cinder_imp"), Ring.spell_card("blood_price"), cd9.call("rust_knight", 2), Ring.spell_card("summoning_circle"), Ring.spell_card("tidal_wave")]; rw9.s.spirit[0] = 5; rw9.s.spirit[1] = 4; rw9.snap = Ring.clone(rw9.s); rw9._sync(); rw9._forecast(); await wait(0.4)
		await shot("tcg91_table")
		var mv9 := func(pos: Vector2) -> void:
			var e := InputEventMouseMotion.new(); e.position = pos; rw9._table_input(e)
		mv9.call(rw9.hand_rect(0).get_center() + Vector2(0, 20)); await wait(0.3); await shot("tcg91_hand_tip")
		mv9.call(rw9._unit_mid(0, 0)); await wait(0.3); await shot("tcg91_unit_tip")
		mv9.call(rw9._unit_mid(1, 2)); await wait(0.3); await shot("tcg91_unit_tip_rival")
		mv9.call(Vector2(300, 250)); rw9.fight_hover = true; await wait(0.3); await shot("tcg91_order"); rw9.fight_hover = false
		var cases9 := [["blood_price", [0, 0], 0.45], ["summoning_circle", [-1, -1], 0.35], ["tidal_wave", [-1, -1], 0.5], ["mirror_image", [0, 0], 0.45], ["hallow", [0, 1], 0.4], ["stampede", [-1, -1], 0.3], ["earthquake", [-1, -1], 0.35], ["silence", [1, 2], 0.35],
			["sidestep", [0, 0], 0.3], ["devour", [0, 1], 0.5], ["wild_growth", [0, 1], 0.35], ["steal_strength", [1, 1], 0.35], ["exhume", [-1, -1], 0.45], ["shove", [1, 0], 0.3], ["thunderstorm", [-1, -1], 0.5], ["tower_shield", [0, 1], 0.4]]
		for cs in cases9:
			lay.call()
			if String(cs[0]) == "mirror_image" or String(cs[0]) == "exhume": rw9.s.units[0][1] = null; rw9._sync()
			rw9.s.hand[0] = [Ring.spell_card(String(cs[0]))]; rw9.s.spirit[0] = 20; await wait(0.15)
			var why9: String = Ring.can_cast(rw9.s, 0, 0, cs[1])
			if why9 != "": print("PEEK tcg91 cannot cast ", cs[0], ": ", why9); continue
			Engine.time_scale = 0.0; rw9._commit(0, cs[1])
			for k in int(float(cs[2]) / 0.04): rw9._process(0.04)
			await wait(0.05); await shot("tcg91_fx_" + String(cs[0])); Engine.time_scale = 1.0; await wait(0.9)
		# a fight: the boar tramples through the hopper facing it, the bear stands guard, the hawk flies
		lay.call(); rw9.s.units[1][0] = null; var hop9 := Ring._unit(rw9.s, cd9.call("meadow_hopper")); hop9.fresh = false; hop9.hp = 2; rw9.s.units[1][2] = hop9; rw9.s.hand[1] = []; rw9._sync(); rw9.s.hand[0] = []; rw9.phase = "you"; rw9.s.first = 0; rw9.queue.clear(); rw9.cur = {}
		var probe9 := Ring.clone(rw9.s); print("PEEK tcg91 fight events ", Ring.resolve(probe9).map(func(e): return "%s%s" % [e.t, "+T" if e.get("trample", false) else ""]))
		Engine.time_scale = 0.0; rw9._fight(); var shot_t := false
		for k in 400:
			rw9._process(0.03)
			if not shot_t and not rw9.cur.is_empty() and String(rw9.cur.t) == "face" and rw9.cur.get("trample", false) and rw9.cur_t > 0.2: shot_t = true; break
		await wait(0.05); await shot("tcg91_trample"); Engine.time_scale = 1.0
		for k in 200:
			if rw9.phase == "you": break
			await wait(0.05)
		await shot("tcg91_after_fight"); print("PEEK tcg91 spill ", rw9.spill, " trample shown ", shot_t)
		rw9.help = true; await wait(0.2); await shot("tcg91_help"); rw9.help = false
		hud.close_window(false)
	if want("ring2"):                                                  # 0.56.0: the new Ring: the deck builder (both views), the tavern's cards for sale, and a match with a full hand
		G.state.gold = 50000; G.recalc()
		for i in 16:
			var inst_r := G.make_inst(G.roll_species(DB.BIOMES[i % 12]), 1, 3.0); G.make_card(inst_r)
			if i < 12: G.state.player.deck[i] = int(G.state.cards[-1].uid)
		G.recalc(); await wait(0.3)
		for id in ["fireball", "war_drum", "insight", "banish", "spikes", "kindle"]: G.grant_spell(id, 2)
		G.state.player.spell_deck = ["spark", "mend", "firebolt", "fireball", "war_drum", "insight", "spikes", "banish"]
		hud.open_menu("Cards"); await wait(0.5); await shot("ring2_deck_creatures")
		hud.window.cards_view = "Spells and utility"; hud.window.sel_spell = "fireball"; hud.window.rebuild(); await wait(0.5); await shot("ring2_deck_spells"); hud.close_window(false)
		hud.open_shop("tavern"); await wait(0.4); hud.window.tav_tab = "Cards for sale"; hud.window.rebuild(); await wait(0.5); await shot("ring2_shop"); hud.close_window(false)
		var rw := RingWindow.new(hud, G.regular_match(0)); hud.open(rw); await wait(2.5)
		for k in 3: rw.s.hand[0].append(Ring.spell_card(["fireball", "war_drum", "insight"][k]))
		rw.s.spirit[0] = 8; rw.sel_card = -1; await wait(0.3); await shot("ring2_match_hand")
		var lane_free := 0
		for hi in rw.s.hand[0].size():
			if not Ring.is_spell(rw.s.hand[0][hi]) and lane_free < 2 and Ring.summon(rw.s, 0, hi, lane_free): lane_free += 1; break
		rw.s.units[1][0] = Ring._unit(rw.s, rw.s.deck[1].filter(func(x): return not Ring.is_spell(x))[0]); rw._sync(); rw._forecast()
		for hi in rw.s.hand[0].size():
			if Ring.is_spell(rw.s.hand[0][hi]) and String(rw.s.hand[0][hi].spell) == "fireball": rw.sel_card = hi; rw.hover_card = hi
		await wait(0.4); await shot("ring2_match_target")
		for hi in rw.s.hand[0].size():
			if Ring.is_spell(rw.s.hand[0][hi]) and String(rw.s.hand[0][hi].spell) == "war_drum": Ring.cast(rw.s, 0, hi, [-1, -1]); break
		rw.sel_card = -1; rw.hover_card = -1; rw._sync(); await wait(0.4); await shot("ring2_match_aura"); hud.close_window(false)
	if want("mounts"):                                                 # every mount, ridden: standing side on, toward us, away, and at a run both ways; then the stall and its page
		if not w.zone.is_empty(): w.leave()
		await wait(0.5); G.state.time = DB.DAY_LEN * 3.45; hud.visible = false; G.state.player["mounts"] = []
		var spot: Vector2 = (Vector2(w.centers["city"]) + Vector2(0.5, 4.5)) * DB.TILE      # open meadow: no townsfolk in the picture
		p.position = spot; await wait(1.5)
		for m in []:
			G.state.player.mounts.append(String(m.id)); G.state.player["mount"] = String(m.id); p.position = spot; p.state = Player.MOVE; w.cam.reset_smoothing(); await wait(0.2)
			await wait(0.5)
			for view in [["r", Vector2.RIGHT, ""], ["d", Vector2.DOWN, ""], ["u", Vector2.UP, ""], ["run_r", Vector2.RIGHT, "move_right"], ["run_l", Vector2.LEFT, "move_left"], ["run_d", Vector2.DOWN, "move_down"]]:
				p.position = spot; p.auto_aim = view[1]
				if String(view[2]) != "": Input.action_press(String(view[2]))
				await wait(0.45); await shot("mount_%s_%s" % [String(m.id), String(view[0])])
				if String(view[2]) != "": Input.action_release(String(view[2]))
				await wait(0.1)
			await wait(0.3)
		p.auto_aim = Vector2.ZERO; hud.visible = true
		var site: Array = CityPlan.SITES["stable"]; p.position = (Vector2(w.centers["city"]) + Vector2(float(site[1]) + 1.5, float(site[2]) + 3.2)) * DB.TILE; w.cam.reset_smoothing(); await wait(0.6); await shot("mount_stall")
		G.state.gold = 100000; G.state.player["mounts"] = ["woolly_yak", "elder_bear"]; G.state.player["mount"] = "elder_bear"; hud.open_shop("stable"); await wait(0.5); await shot("mount_shop"); hud.close_window(false)
	if want("inside86"):                                               # 0.86.0: every shop in the city, inside, by day; one by night; and a property
		for th in w.town.things:
			if str(th.get("poi", "")) == "shop:exit": th.cb.call(); break
		hud.visible = true; await wait(0.8); G.state.time = DB.DAY_LEN * 3.45
		for hid in w.houses():
			w.leave(); await wait(0.3); w.enter_house(hid, w.player.position); await wait(1.2); hud.close_window(false)
			var rr: Rect2i = w.house_rect(hid); w.player.position = Vector2((rr.position.x + rr.size.x / 2.0) * 16.0, (rr.position.y + rr.size.y - 2.5) * 16.0); w.cam.reset_smoothing(); await wait(1.0); await shot("in86_" + hid)
		G.state.time = DB.DAY_LEN * 3.95; w.leave(); await wait(0.3); w.enter_house("tavern", w.player.position); await wait(1.5); await shot("in86_tavern_night")
		G.state.time = DB.DAY_LEN * 3.45; G.state.hall_level = 5; G.state.gold = 900000; G.buy_lot("tannery"); G.set_works("tannery", "gather"); w.leave(); await wait(0.3)
		w.enter_house("lot_tannery", w.player.position); await wait(1.5); await shot("in86_lot_gather")
		w.leave(); await wait(0.3)
	if only_has("tavern88"):                                           # 0.88.0: the Gilded Hand's tables: players seated and labeled, standing at a table, the buy-in, a win and a loss
		for th in w.town.things:
			if str(th.get("poi", "")) == "shop:exit": th.cb.call(); break
		hud.visible = true; await wait(0.8); G.state.time = DB.DAY_LEN * 3.45; G.state.gold = 5000
		var cr_t: Array = G.state.cards.filter(func(c): return not c.has("spell"))
		for i in mini(4, cr_t.size()): G.state.player.deck[i] = int(cr_t[i].uid)
		w.leave(); await wait(0.3); w.enter_house("tavern", w.player.position); await wait(1.2); hud.close_window(false)
		var rr_t: Rect2i = w.house_rect("tavern"); p.position = Vector2((rr_t.position.x + rr_t.size.x / 2.0) * 16.0, (rr_t.position.y + rr_t.size.y - 2.5) * 16.0); w.cam.reset_smoothing(); await wait(1.4)
		for tt in hud.toasts.get_children(): tt.queue_free()
		await wait(0.3); await shot("tav88_room")
		var tbs_t: Array = w.town.things.filter(func(th): return th.has("table")); var tb_t: Dictionary = tbs_t[0]
		for th in tbs_t:
			if int(G.tavern_player(String(th.table)).tier) == 1: tb_t = th
		p.position = tb_t.pos + Vector2(0, 18); w.cam.reset_smoothing(); await wait(0.8); await shot("tav88_prompt")
		tb_t.cb.call(); await wait(0.6); await shot("tav88_buyin")
		hud.close_window(false); G.state.gold = 0; G.state.player["purse"] = 0; tb_t.cb.call(); await wait(0.6); await shot("tav88_broke")
		hud.close_window(false); G.state.gold = 5000; hud.open(TableWindow.new(hud, G.tavern_player("The Gilded Hand"))); await wait(0.6); await shot("tav88_master")
		hud.close_window(false); tb_t.cb.call(); await wait(0.4); hud.window.play(); await wait(2.5); await shot("tav88_match"); print("TAV88 gold before the win ", Coin.s(G.funds()))
		var rw_t = hud.window
		for i in 40:
			if rw_t.phase == "you" and rw_t.queue.is_empty(): break
			await wait(0.2)
		rw_t.s.hp = [9, 0]; rw_t._finish(); await wait(1.6); await shot("tav88_win"); print("TAV88 gold after the win ", Coin.s(G.funds()), " shown ", rw_t._gold.text if rw_t.get("_gold") != null else "")
		hud.close_window(false); hud.open(RingWindow.new(hud, G.tavern_sit(G.tavern_player(String(tb_t.table))))); await wait(0.5); rw_t = hud.window
		for i in 40:
			if rw_t.phase == "you" and rw_t.queue.is_empty(): break
			await wait(0.2)
		rw_t.s.hp = [0, 6]; rw_t._finish(); await wait(1.6); await shot("tav88_loss")
		hud.close_window(false); hud.open_shop("tavern"); await wait(0.6); await shot("tav88_bar"); hud.close_window(false)
		G.state.time = DB.DAY_LEN * 3.95; w.leave(); await wait(0.3); w.enter_house("tavern", w.player.position); await wait(1.2); hud.close_window(false)
		p.position = Vector2((rr_t.position.x + rr_t.size.x / 2.0) * 16.0, (rr_t.position.y + rr_t.size.y - 2.5) * 16.0); w.cam.reset_smoothing(); await wait(1.4); await shot("tav88_night")
		G.state.time = DB.DAY_LEN * 3.45; w.leave(); await wait(0.3)
	if want("city85"):                                                 # 0.85.0: the whole city core, zoomed out, without the HUD
		for th in w.town.things:
			if str(th.get("poi", "")) == "shop:exit": th.cb.call(); break
		hud.visible = false; await wait(0.8); var cc5: Vector2 = Vector2(w.centers["city"]) * 16.0; var z0: Vector2 = w.cam.zoom
		for spot in [["c85_core", Vector2(0, 60), 1.0], ["c85_west", Vector2(-330, 40), 2.0], ["c85_east", Vector2(330, 40), 2.0], ["c85_north", Vector2(-120, -120), 2.0], ["c85_south", Vector2(-120, 260), 2.0], ["c85_wide", Vector2(0, 0), 0.6]]:
			w.cam.zoom = z0 * float(spot[2]) / 2.0 if float(spot[2]) != 2.0 else z0; p.position = cc5 + spot[1]; w._limits(); w.cam.reset_smoothing(); G.state.time = DB.DAY_LEN * 3.45; await wait(2.0); await shot(spot[0])
		w.cam.zoom = z0; hud.visible = true
	if want("sides88"):                                                # 0.88.0: the houses end-on to West Lane and East Lane, up close, and the backs on Mill Row
		for th in w.town.things:
			if str(th.get("poi", "")) == "shop:exit": th.cb.call(); break
		hud.visible = false; await wait(0.8); var cc8: Vector2 = Vector2(w.centers["city"]) * 16.0; var z8: Vector2 = w.cam.zoom
		for spot in [["s88_west_n", Vector2(-33, -6), 1.0], ["s88_west_s", Vector2(-33, 12), 1.0], ["s88_east_n", Vector2(33, -6), 1.0], ["s88_east_s", Vector2(33, 12), 1.0],
				["s88_west_close", Vector2(-33, -8), 2.0], ["s88_east_close", Vector2(34, 8), 2.0], ["s88_backs", Vector2(-20, 27), 1.0], ["s88_fronts", Vector2(-20, -17), 1.0], ["s88_far", Vector2(-62, 10), 0.6]]:
			w.cam.zoom = z8 * float(spot[2]); p.position = cc8 + Vector2(spot[1]) * 16.0; w._limits(); w._update_chunks(true); w.cam.reset_smoothing(); p.visible = float(spot[2]) < 1.5; G.state.time = DB.DAY_LEN * 3.45; await wait(2.0); await shot(spot[0])
		p.visible = true; w.cam.zoom = z8; p.position = cc8 + Vector2(-33, -6) * 16.0; w.cam.reset_smoothing(); G.state.time = DB.DAY_LEN * 3.95; await wait(6.0); await shot("s88_night")
		G.state.time = DB.DAY_LEN * 3.45; hud.visible = true
	if want("town"):                                                   # the city square by day and by night, and at each shop door
		for th in w.town.things:
			if str(th.get("poi", "")) == "shop:exit": th.cb.call(); break
		hud.visible = true; await wait(0.8); var cc: Vector2 = Vector2(w.centers["city"]) * 16.0
		for spot in [["square", Vector2(0, 40)], ["west", Vector2(-380, 30)], ["east", Vector2(380, 30)], ["south", Vector2(0, 330)], ["north", Vector2(-220, -230)], ["nw", Vector2(-600, -300)], ["ne", Vector2(380, -200)], ["sw", Vector2(-560, 420)], ["se", Vector2(560, 420)]]:
			p.position = cc + spot[1]; w._limits(); w.cam.reset_smoothing(); G.state.time = DB.DAY_LEN * 3.45; await wait(3.0); await shot("town_" + spot[0])
		p.position = cc + Vector2(0, 30); G.state.time = DB.DAY_LEN * 3.95; await wait(9.0); await shot("town_night")
		G.state.time = DB.DAY_LEN * 3.45; hud.open_menu("Map"); await wait(0.5); await shot("town_map"); hud.close_window(false)
	if want("ui"):                                                     # every window there is, one after another, for looking over the layout
		G.state.gold = 60000; G.state.hall_level = 4; w.town.refresh_facade()
		for k in DB.ITEM_ORDER: G.state.items[k] = 900
		var bk3: Rect2i = w.back_rect(); var fr3: Rect2i = w.shop_rect()
		for type in ["card_press", "appraisal_desk", "restoration_table", "mail_desk", "auction_block", "pack_sealer", "sleeve_cutter", "goods_rack", "paper_mill", "cottage", "lumber_camp", "kitchen", "library", "storehouse", "tavern", "museum", "training_yard", "grading_desk"]:
			var rr: Rect2i = fr3 if DB.side_of(type) == "front" else bk3; var put := false
			for yy in range(rr.position.y + 1, rr.end.y - 1):
				for xx in range(rr.position.x + 1, rr.end.x - 1):
					if not put and w.town.can_place(type, Vector2i(xx, yy)) == "": put = w.town.place_at(type, Vector2i(xx, yy))
		for i in 3: G.hire()
		for i in 5: G.state.packs.append({"b": "meadow", "g": 1 + i % 3})
		G.state["boosters"] = [40, 55, 90].map(func(v): return {"uid": G.uid(), "v": v}); G.state.items["playmat"] = 0
		G.state["auction_last"] = [["Rare Antler Stag", 412, 1.6, false]]
		for i in 6: G.state.cards.append({"uid": G.uid(), "sp": DB.by_biome["meadow"][0], "v": 0, "mods": [], "lvl": 1, "grade": "essence", "gen": 0, "stall": false, "show": false, "bond": 0, "bonus": 1.0, "mint": false, "art": i})
		for c in G.state.cards.slice(6): c.stall = true
		G.state.buildings.append({"uid": 99992, "type": "master_press", "tx": 0, "ty": 0, "lvl": 1, "rot": 0}); G.mark_printed(String(DB.by_biome["meadow"][1]), 2); G.mark_printed(String(DB.by_biome["forest"][0]), 0); G.mark_printed(String(DB.by_biome["forest"][2]), 3)
		var n_s := 0
		for t_s in ["bargain_bin", "singles_binder", "snack_bar", "deck_table", "trade_counter", "preorder_desk", "vending_machine"]: G.state.buildings.append({"uid": 99970 + n_s, "type": t_s, "tx": 0, "ty": 0, "lvl": 1, "rot": 0}); n_s += 1
		G.state["feature"] = "fire"; G.state["vend_last"] = [3, 240]; G.state.items["food"] = 34; G.today()["snacks"] = 7; G.bin_fill()
		var seen := {}
		for b in G.state.buildings:
			if seen.has(b.type): continue
			seen[b.type] = true; hud.open_building(b); await wait(0.45); await shot("ui_b_" + b.type); _size("b_" + b.type, hud.window); hud.close_window(false)
			if DB.LINE.has(b.type) or b.type in ["pack_sealer", "kitchen"]:      # the same window with its longest status lines: staff hungry, and a worker posted
				var was_h: bool = G.hungry; var had: bool = G.staffed.has(int(b.uid)); G.hungry = true; G.staffed[int(b.uid)] = true
				hud.open_building(b); await wait(0.3); await shot("ui_bh_" + b.type); _size("bh_" + b.type, hud.window); hud.close_window(false); G.hungry = was_h
				if not had: G.staffed.erase(int(b.uid))
		for b in G.state.buildings:
			if b.type == "singles_binder": b.lvl = 3; G.case_fill(b, "cheap"); hud.open_building(b); await wait(0.45); await shot("ui_b_singles_binder_3"); _size("b_singles_binder_3", hud.window); hud.close_window(false)
		for tab in MenuWindow.TABS + ["Gear"]: hud.open_menu(tab); await wait(0.45); await shot("ui_menu_" + tab.to_lower()); _size("menu_" + tab, hud.window); hud.close_window(false)
		G.state["rep"] = 300; G.state.stats.sold = 64; G.orders(); G.note("sold", 2); G.note("gold", 120); G.today()["sold"] = 7; G.today()["gold"] = 640
		for sp in DB.by_biome["meadow"].slice(0, 5): G.mark_seen(sp, 0)
		hud.open_menu("Goals")
		for gt in ["Today", "Milestones", "Sets"]: hud.window.goal_tab = gt; hud.window.rebuild(); await wait(0.4); await shot("ui_goals_" + gt.to_lower())
		hud.close_window(false); hud.open_building(G.state.buildings[0])
		for ht in ["Overview", "Marketing", "Expand"]: hud.window.hall_tab = ht; hud.window.rebuild(); await wait(0.4); await shot("ui_counter_" + ht.to_lower().replace(" ", "_")); _size("ui_counter_" + ht.to_lower(), hud.window)
		G.state["sign"] = 3                                                # 0.90.0: the shop front comes with the sign
		G.market()["fliers"] = 4; G.post_flier("bakery"); G.post_flier("smith"); hud.window.hall_tab = "Marketing"; hud.window.rebuild(); await wait(0.4); await shot("ui_counter_marketing_full"); _size("ui_counter_marketing_full", hud.window)
		hud.close_window(false); w.leave(); await wait(0.8); w.town.dress_front(); p.position = w.shop_door() + Vector2(0, 30); await wait(1.2); hud.visible = false; await wait(0.3); await shot("ui_storefront"); hud.visible = true
		for bid9 in w.town.boards: p.position = w.town.boards[bid9].position + Vector2(8, 6); break
		await wait(0.8); await shot("ui_notice_board"); w.enter_shop(false); await wait(0.5)
		hud.close_window(false)
		hud._unhandled_input(_key("build")); await wait(0.45); await shot("ui_build"); if hud.decor != null: hud.decor.close(); await wait(0.3)
		hud.open(StaffWindow.new(hud)); await wait(0.45); await shot("ui_staff"); _size("ui_staff", hud.window); hud.close_window(false)
		hud.open_trade(String(G.state.start_biome), 0.0); await wait(0.45); await shot("ui_trade"); _size("ui_trade", hud.window); hud.close_window(false)
		hud.open_blimp(); await wait(0.45); await shot("ui_blimp"); _size("ui_blimp", hud.window); hud.close_window(false)
		hud.open_tournament(); await wait(0.45); await shot("ui_tournament"); _size("ui_tournament", hud.window); hud.close_window(false)
		G.state["rep"] = int(DB.REP_RANKS[8][0]); G.state.gold = 400000; G.state.hall_level = 5
		OpsWindow.tab = "Properties"; hud.open(OpsWindow.new(hud)); await wait(0.4); await shot("ui_ops_buy"); _size("ui_ops_buy", hud.window)
		G.buy_lot("tannery"); hud.window.rebuild(); await wait(0.3); await shot("ui_ops_empty"); _size("ui_ops_empty", hud.window)
		G.set_works("tannery", "paper"); G.upgrade_lot("tannery"); G.buy_lot("shed"); G.set_works("shed", "print"); G.buy_lot("barn"); G.set_works("barn", "ink"); G.mark_printed(String(DB.by_biome["meadow"][1]), 1); G.lot("shed")["design"] = [String(DB.by_biome["meadow"][1]), 1]
		hud.window.rebuild(); await wait(0.3); await shot("ui_ops_mill"); _size("ui_ops_mill", hud.window); hud.window.lot_pick = "shed"; hud.window.rebuild(); await wait(0.3); await shot("ui_ops_print"); _size("ui_ops_print", hud.window)
		G.ops_tick(); OpsWindow.tab = "Deliveries"; hud.window.rebuild(); await wait(0.3); await shot("ui_ops_deliveries"); _size("ui_ops_deliveries", hud.window)
		OpsWindow.tab = "Contracts"; hud.window.rebuild(); await wait(0.3); await shot("ui_ops_contracts"); _size("ui_ops_contracts", hud.window); OpsWindow.tab = "Properties"; hud.close_window(false)
		hud.open(MentorWindow.new(hud)); await wait(0.45); await shot("ui_mentor"); _size("ui_mentor", hud.window); hud.close_window(false)
		for sid in DB.SHOP_ORDER: hud.open_shop(sid); await wait(0.45); await shot("ui_shop_" + sid); _size("shop_" + sid, hud.window); hud.close_window(false)
		hud.open_pause(); await wait(0.45); await shot("ui_pause"); _size("ui_pause", hud.window); hud.close_window(false)
		await wait(0.3); await shot("ui_hud")
	if want("staff"):                                                  # the staff screen, empty and then with people on posts, and those people on the floor
		G.state.gold = 9000; hud.open(StaffWindow.new(hud)); await wait(0.5); await shot("staff_none")
		var bk2: Rect2i = w.back_rect()
		for it in [["cottage", 10, 1], ["card_press", 1, 1], ["lumber_camp", 13, 1], ["quarry", 1, 4], ["kitchen", 6, 4]]: w.town.place_at(it[0], bk2.position + Vector2i(it[1], it[2]))
		for i in 4: G.hire()
		hud.open(StaffWindow.new(hud)); await wait(0.5); await shot("staff_some")
		hud.window.pick = G.state.crew[2]; G.set_post(G.state.crew[2], ""); hud.window.rebuild(); await wait(0.4); await shot("staff_pick")
		G.fill_posts(); hud.close_window(); p.position = Vector2((bk2.position.x + 7) * 16, (bk2.position.y + 4) * 16); w.cam.reset_smoothing(); await wait(6.0); await shot("staff_floor")
		hud.open(BuildingWindow.new(hud, G.state.buildings[-1])); await wait(0.5); await shot("staff_station"); hud.close_window()
	if want("turn"):
		G.state.hall_level = 4; w.rebuild_shop(); w.town.refresh_facade(); await wait(0.4)
		for it in [["card_press", 1], ["storehouse", 3], ["library", 2], ["cottage", 1], ["farm", 3], ["kitchen", 2], ["alchemist", 1], ["paper_mill", 0], ["workshop", 3], ["market_stall", 1], ["market_stall", 3], ["bench", 1], ["fountain", 3], ["hero_statue", 2], ["tavern", 1], ["museum", 0], ["well", 1], ["stone_marker", 3]]:
			var done := false; G.state.gold = 50000
			for k in DB.ITEM_ORDER: G.state.items[k] = 400
			for room in [w.back_rect(), w.shop_rect()]:
				for y in range(room.position.y + 2, room.end.y - 1, 2):
					for x in range(room.position.x + 1, room.end.x - 1, 2):
						if not done and w.town.can_place(it[0], Vector2i(x, y), it[1], true) == "": w.town.place_rot = it[1]; done = w.town.place_at(it[0], Vector2i(x, y))
			if not done:
				var whys := {}
				for room in [w.back_rect(), w.shop_rect()]:
					for y in range(room.position.y, room.end.y):
						for x in range(room.position.x, room.end.x): var wy: String = w.town.can_place(it[0], Vector2i(x, y), it[1], true); whys[wy] = int(whys.get(wy, 0)) + 1
				print("TURN no room for ", it, " ", whys, " rooms ", w.back_rect(), w.shop_rect())
		w.town.place_rot = 0
		var hb: Dictionary = w.town.counter(); G.add_hands(3); G.fill_posts(); G.state.shop_open = true
		for c in G.state.cards.slice(4): c.stall = true
		p.position = Vector2(w.shop_rect().get_center()) * 16.0; hud.visible = false; await wait(6.0); await shot("turn_front")
		p.position = Vector2(w.back_rect().get_center()) * 16.0; await wait(1.0); await shot("turn_back")
		print("TURN counter ", w.town.turn(hb), " rot ", hb.get("rot", 0)); p.position = Vector2(w.shop_rect().get_center()) * 16.0; await wait(8.0); await shot("turn_counter_side"); hud.visible = true
		w.town.start_placing("card_press", 1); get_viewport().warp_mouse(Vector2(640, 420)); await wait(0.4); await shot("turn_ghost"); w.town.stop_placing()
		hud.open_building(hb); await wait(0.4); await shot("turn_window"); hud.close_window()
	if want("prem"):
		G.state.hall_level = 4; G.state.gold = 90000
		for k in DB.ITEM_ORDER: G.state.items[k] = 900
		G.state["sign"] = 2; G.state["loft"] = true; w.rebuild_shop(); w.town.refresh_facade(); await wait(0.4); hud.visible = false
		var lf: Rect2i = w.loft_rect()
		for it in [["mat_loom", 8, 2], ["binder_bench", 13, 2], ["restoration_table", 18, 2], ["mail_desk", 23, 3], ["cellar_hatch", 2, 5]]: w.town.place_rot = 0; w.town.place_at(it[0], lf.position + Vector2i(it[1], it[2]))
		var fr: Rect2i = w.shop_rect()
		for it in [["window_display", 3, 8], ["appraisal_desk", 20, 4], ["auction_block", 26, 6], ["goods_rack", 9, 4]]: w.town.place_at(it[0], fr.position + Vector2i(it[1], it[2]))
		p.position = Vector2(lf.get_center()) * 16.0 + Vector2(0, 40); await wait(1.0); await shot("prem_loft")
		p.position = Vector2(fr.get_center()) * 16.0; await wait(1.0); await shot("prem_floor")
		hud.visible = true
		for b in G.state.buildings:
			if b.type in ["window_display", "cellar_hatch", "appraisal_desk", "auction_block", "mail_desk", "restoration_table"]:
				hud.open_building(b); await wait(0.4); await shot("prem_w_" + b.type); hud.close_window()
		hud.open_building(w.town.counter()); await wait(0.2); hud.window.hall_tab = "Expand"; hud.window.rebuild(); await wait(0.3); await shot("prem_w_expand"); hud.close_window()
		hud.visible = false; w.leave(); await wait(1.2); await shot("prem_street")
	if only_has("case"):                                               # the display case: part full, full, and upgraded
		if not w.in_shop(): w.enter_shop(false); await wait(0.3)
		G.state.gold = 9000
		for k in DB.ITEM_ORDER: G.state.items[k] = 900
		var kinds: Array = DB.by_biome["meadow"] + DB.by_biome["forest"] + DB.by_biome["coast"]
		for i in 34: G.state.cards.append({"uid": G.uid(), "sp": kinds[(i * 7) % kinds.size()], "v": [0, 0, 0, 1, 0, 1, 2, 0, 3][i % 9], "mods": [], "lvl": 1, "grade": "essence", "gen": 0, "stall": false, "show": false, "bond": 0, "bonus": 1.0, "mint": false, "art": i % 3})
		var cs: Dictionary = w.town.shop_cases()[0]; G.case_fill(cs, "dupes")
		hud.open_building(cs); await wait(0.5); await shot("case_part"); hud.window.case_filter = "Spare copies"; hud.window.rebuild(); await wait(0.3); await shot("case_filter")
		cs.lvl = 3; G.case_fill(cs, "best"); hud.window.case_filter = "All"; hud.window.case_sort = "By island"; hud.window.rebuild(); await wait(0.3); await shot("case_full_l3"); hud.close_window()
	if only_has("gear"):                                               # the gear page, the smith and the outfitter
		G.state.gold = 90000; G.state.player.level = 24
		for k in DB.ITEM_ORDER: G.state.items[k] = 900
		for wk in ["greatsword", "crossbow"]: G.state.player.owned.append(wk); G.state.player.wlv[wk] = 1
		for i in 3: G.forge_weapon("sword")
		G.forge_weapon("greatsword"); G.state.player.wlv["sword"] = 3
		for gid in ["head_1", "head_2", "body_1", "body_2", "body_3", "hands_2", "feet_2", "charm_1", "charm_4"]: G.craft_gear(gid)
		hud.open_menu("Gear"); await wait(0.5); await shot("gear_weapons"); hud.window.gear_sel = "body"; hud.window.rebuild(); await wait(0.3); await shot("gear_body"); hud.close_window()
		hud.open_shop("smith"); await wait(0.5); await shot("gear_smith"); hud.close_window()
		hud.open_shop("outfit"); await wait(0.5); await shot("gear_outfit"); hud.close_window()
	if only_has("chop"):                                               # the axe and the pick, mid-blow
		var pl = w.player
		for kind in ["wood", "stone"]:
			w.leave(); w.arrive("forest"); pl.position = (Vector2(w.centers["forest"]) + Vector2(0.5, 12.0)) * DB.TILE; w._limits(); w._update_chunks(true); pl.iframes = 999.0; await wait(0.4)
			var best := -1; var bd := 1e9
			for i in w.prop_at:
				var pr: Dictionary = w.prop_at[i]
				if pr.alive and String(DB.props[pr.id].get("harvest", "")) == kind:
					var dd: float = Vector2(pr.tx * 16 + 8, pr.ty * 16 + 8).distance_to(pl.position)
					if dd < bd: bd = dd; best = i
			if best < 0: continue
			var pr: Dictionary = w.prop_at[best]; var at := Vector2(pr.tx * 16 + 8, pr.ty * 16 + 8)
			for c in w.creatures.duplicate():
				if is_instance_valid(c): w.creatures.erase(c); c.queue_free()
			pl.position = at + Vector2(-17, 6); pl.state = pl.MOVE; await wait(0.3)
			for sd in [1.0, -1.0]:                                     # 0.92.11: from both sides: the axe's edge leads either way
				for k in 3:
					pl.position = at + Vector2(-17 * sd, 6); pl.aim = Vector2(sd, 0); pl._begin_attack(); pl.atk_dir = Vector2(sd, 0); await wait(0.10 + k * 0.07); await shot("chop_%s_%s%d" % [kind, "" if sd > 0.0 else "l", k]); await wait(0.5)
	if only_has("pose96"):                                             # 0.92.11: the hero with sword and shield, in each facing: at the ready, walking, guarding, and with it all on the back
		var pl3 = w.player; if not w.zone.is_empty(): w.leave()
		G.state.player.weapon = "sword"
		w.enter_shop(false); await wait(0.6); pl3.iframes = 0.0
		G.state.time = floor(G.state.time / DB.DAY_LEN) * DB.DAY_LEN + DB.DAY_LEN * 0.5      # noon
		var r3: Rect2i = w.shop_rect(); pl3.position = Vector2((r3.position.x + r3.size.x / 2) * 16 + 8, (r3.position.y + r3.size.y / 2) * 16 + 8)
		w.cam.reset_smoothing(); await wait(0.8); pl3.set_physics_process(false); Input.warp_mouse(Vector2(40, 700))      # the pointer out of the picture
		var dirs := {"r": Vector2(1, 0), "l": Vector2(-1, 0), "d": Vector2(0.05, 1), "u": Vector2(0.05, -1)}
		for mode in ["ready", "walk", "guard", "back"]:
			for dname in ["r", "l", "d", "u"]:
				pl3.aim = dirs[dname]; pl3.state = pl3.GUARD if mode == "guard" else pl3.MOVE; pl3.buffered = 0.0; pl3.hurt_t = 0.0
				pl3.calm_t = 5.0 if mode == "back" else 0.0; pl3.anim_t = 0.2
				var inp: Vector2 = dirs[dname] if mode == "walk" else Vector2.ZERO
				if mode == "ready": pl3.buffered = 0.0; pl3.calm_t = 0.0
				pl3._animate(0.0 if mode != "back" else 0.016, inp); await get_tree().process_frame; await get_tree().process_frame
				await shot("pose96_%s_%s" % [mode, dname])
		pl3.set_physics_process(true)
	if only_has("chop2"):                                              # 0.92.11: the axe's blow on its own, from each side and facing us and away, frame by frame
		var pl2 = w.player; w.leave(); w.arrive("forest"); w._limits(); w._update_chunks(true); pl2.iframes = 999.0; await wait(0.4)
		for c in w.creatures.duplicate():
			if is_instance_valid(c): w.creatures.erase(c); c.queue_free()
		for dname in ["r", "l", "d", "u"]:
			var ad: Vector2 = {"r": Vector2(1, 0), "l": Vector2(-1, 0), "d": Vector2(0.05, 1), "u": Vector2(0.05, -1)}[dname]
			for k in 6:
				pl2.state = pl2.MOVE; pl2.aim = ad; pl2._begin_tool_swing("axe"); pl2.set_physics_process(false)
				pl2.atk_t = -0.12 + k * 0.06; pl2._animate(0.0, Vector2.ZERO); await get_tree().process_frame
				await shot("chop2_%s%d" % [dname, k]); pl2.set_physics_process(true)
	if only_has("proj"):                                               # grand projects at the counter, and a station with its fittings
		if not w.in_shop(): w.enter_shop(false); await wait(0.3)
		G.state.gold = 14000; G.state["projects"] = ["skylight"]
		for k in DB.ITEM_ORDER: G.state.items[k] = 900
		hud.open_building(w.town.counter()); await wait(0.3); hud.window.hall_tab = "Projects"; hud.window.rebuild(); await wait(0.4); await shot("proj_counter"); hud.close_window()
		G.state.hall_level = 3; w.rebuild_shop(); await wait(0.3)
		for b in G.state.buildings:
			if b.type == "paper_mill": G.buy_fit(b, "double"); hud.open_building(b); await wait(0.4); await shot("proj_fittings"); hud.close_window(); break
	if only_has("logo"):                                               # the shop's mark: drawn at the start, redrawn at the press, shown on every back
		if not w.in_shop(): w.enter_shop(false); await wait(0.3)
		var cl := CanvasLayer.new(); cl.layer = 50; add_child(cl); var tt = load("res://src/title.gd").new(); cl.add_child(tt); await wait(0.3)
		tt._mark_step("Ink & Antler", "meadow", 77, 2); await wait(0.4); await shot("logo_title")
		var ed = null
		for ch in tt.panel_holder.get_child(0).get_child(0).get_children():
			if ch is LogoEditor: ed = ch
		if ed != null:
			ed.logo.px = Logo.stamp("Flame"); ed.logo.back = 3; ed._changed(); await wait(0.3); await shot("logo_title_flame")
		cl.queue_free(); await wait(0.2)
		var mine := Logo.stamp("Shield"); G.set_logo({"px": mine, "back": 1})
		hud.open(LogoWindow.new(hud)); await wait(0.4); var e2 = hud.window.editor; e2.colour = 3; e2.tool = "draw"; e2.mirror = true
		for q in [Vector2i(3, 1), Vector2i(4, 0), Vector2i(5, 1), Vector2i(7, 0)]: e2.paint(q)
		await wait(0.3); await shot("logo_window"); G.set_logo(e2.logo); hud.close_window()
		hud.open_menu("Cards"); await wait(0.4); await shot("logo_cards"); hud.close_window()
	if only_has("line"):                                               # the production line: the back room as a new shop has it, each station's window, the line at the counter, pigments on an island
		if not w.in_shop(): w.enter_shop(false); await wait(0.3)
		var by := {}
		for x in G.state.buildings: by[x.type] = x
		var bk: Rect2i = w.back_rect(); w.player.position = Vector2((bk.position.x + bk.size.x / 2.0) * 16.0, (bk.position.y + 4.2) * 16.0); await wait(0.6); await shot("line_backroom")
		for k in DB.ITEM_ORDER: G.state.items[k] = 12
		G.state.items["ink_y"] = 0; G.state.items["lapis"] = 0; G.state.items["azurite"] = 0; G.state.items["woad"] = 0
		for i in 4: G.add_essence(String(G.state.start_biome), 1); G.deposit_essence()
		G.add_essence("volcanic", 3); G.deposit_essence(); Kit.cards(String(G.state.start_biome), 1, 3)
		hud.open_building(by["card_press"]); await wait(0.4); await shot("line_press")
		G.state.items["ink_y"] = 9; G.print_next(by["card_press"]); G.print_next(by["card_press"]); hud.close_window()
		hud.open_building(by["card_cutter"]); await wait(0.4); await shot("line_cutter"); hud.close_window()
		hud.open_building(by["ink_vat"]); await wait(0.4); await shot("line_mill"); hud.close_window()
		hud.open_building(by["paper_mill"]); await wait(0.4); await shot("line_vat"); hud.close_window()
		G.cut_next(by["card_cutter"]); by["paper_mill"].lvl = 3; G.state.hall_level = 4
		hud.open_building(by["town_hall"]); await wait(0.3); hud.window.hall_tab = "Production line"; hud.window.rebuild(); await wait(0.4); await shot("line_counter"); hud.close_window()
		hud.open_menu("Cards"); await wait(0.4); await shot("line_cards"); hud.close_window()
		w.leave(); w.arrive(String(G.state.start_biome)); await wait(0.6)
		var best = null
		for pr in w.props_near(w.player.position, 2400.0) if w.has_method("props_near") else []:
			if String(pr.id).begins_with("pig_"): best = pr; break
		if best == null:
			for i in w.prop_at:
				var pp: Dictionary = w.prop_at[i]
				if String(pp.id).begins_with("pig_") and (best == null or Vector2(pp.tx * 16, pp.ty * 16).distance_to(w.player.position) < Vector2(best.tx * 16, best.ty * 16).distance_to(w.player.position)): best = pp
		if best != null: w.player.position = Vector2(best.tx * 16 + 8, best.ty * 16 + 40); w._limits(); w._update_chunks(true); await wait(0.8); await shot("line_pigments")
		else: print("NO PIGMENT PROPS")
	if only_has("numbers"):                                            # the sums behind a fight
		print("NUM player: weapon ", G.state.player.weapon, " damage per hit ", snappedf(G.weapon_damage(), 0.1), " health ", G.max_hp(), " level ", G.state.player.level)
		for fid in DB.foes_by_biome["meadow"]:
			var fi := G.make_inst(String(fid), 1, 1.0); print("NUM foe ", fid, " lvl 1: health ", snappedf(G.c_hp(fi), 0.1), " attack ", snappedf(G.c_atk(fi), 0.1))
		for bio in ["meadow", "forest", "autumn", "tundra"]:
			var bl: int = G.level_of(bio) + 2; var bi := {"sp": String(DB.ISLE_BOSS[bio]), "v": 2, "mods": ["elder"], "lvl": bl, "boss": true}
			print("NUM boss ", DB.ISLE_BOSS_NAME[bio], " (", bio, ") lvl ", bl, ": health ", snappedf(G.c_hp(bi) * 0.7, 1.0), " attack ", snappedf(G.c_atk(bi), 0.1), "  island for level ", G.level_of(bio))
		G.state.player.level = 5; print("NUM player at level 5: damage per hit ", snappedf(G.weapon_damage(), 0.1), " health ", G.max_hp())
		print("NUM weapon grades: ", DB.WEAPON_POWER, "  first forge cost: ", DB.WEAPONS[G.state.player.weapon])
		G.state.player.level = 1
	if only_has("arms"):                                               # the player standing at ease in the shop, looking each way
		if not w.in_shop(): w.enter_shop(false); await wait(0.3)
		var ai := 0
		for av in [Vector2(60, 80), Vector2(-60, 80), Vector2(8, 90), Vector2(-8, 90), Vector2(90, 5), Vector2(-90, 5), Vector2(40, -80), Vector2(-40, -80)]:
			var sp0: Vector2 = get_viewport().get_canvas_transform() * w.player.position if false else w.get_viewport().get_canvas_transform() * w.player.position
			get_viewport().warp_mouse(sp0 + av * 2.0); var mm := InputEventMouseMotion.new(); mm.position = sp0 + av * 2.0; mm.global_position = mm.position; Input.parse_input_event(mm)
			if ai == 0: hud.got("fiber", 3); hud.got("wood", 1); hud.got("essence", 1, "Faint essence", DB.ESSENCE_COL[1]); hud.got("gold", 12)
			await wait(1.2); await shot("arms_%d" % ai); print("ARMS ", ai, " aim ", w.player.aim, " row ", w.player.row if "row" in w.player else -1, " calm ", w.player.calm_t); ai += 1
	if only_has("gate"):                                               # the blimp's list in a new game: one island open, the rest shut
		hud.open_blimp(); await wait(0.4); var og: Array = G.isle_order(); hud.window.sel = String(og[1]); hud.window.rebuild(); await wait(0.3); await shot("gate_locked"); hud.close_window()
	if only_has("stall"):                                              # the display case with a few cards to stock
		if not w.in_shop(): w.enter_shop(false); await wait(0.3)
		for si in 4:
			var scd := {"uid": G.uid(), "sp": ["meadow_hopper", "bramble_hen", "dew_slime", "clover_stag"][si], "v": 0, "mods": [], "lvl": 1, "grade": "essence", "gen": 0, "stall": false, "show": false, "bond": 0, "bonus": 1.0, "mint": false, "art": 1, "qs": [2.0, 2.0, 2.0, 2.0], "q": 2}
			G.state.cards.append(scd)
		for xs in G.state.buildings:
			if xs.type == "market_stall": hud.open_building(xs)
		await wait(0.5); await shot("stall_window")
		for n2 in _all(hud.window):
			if n2 is CardThumb: print("THUMB kind ", n2.kind, " disabled ", n2.disabled, " marked '", n2.marked, "' visible ", n2.is_visible_in_tree(), " rect ", n2.get_global_rect())
		hud.close_window()
	if only_has("quality"):                                            # what the work that went into a card looks like on it
		var qroot := Control.new(); qroot.set_anchors_preset(Control.PRESET_FULL_RECT); qroot.z_index = 100; hud.add_child(qroot)
		var qbg := ColorRect.new(); qbg.color = Color("3a2f38"); qbg.size = Vector2(640, 360); qroot.add_child(qbg)
		var sets := {"quality_grades": [["Rough", [1, 1, 1, 1]], ["Plain", [2, 2, 2, 2]], ["Good", [3, 3, 3, 3]], ["Pristine", [5, 5, 5, 5]]],
			"quality_steps": [["Poor paper", [1, 3, 3, 3]], ["Poor ink", [3, 1, 3, 3]], ["Poor printing", [3, 3, 1, 3]], ["Poor cutting", [3, 3, 3, 1]]],
			"quality_rarer": [["Rough", [1, 1, 1, 1]], ["Plain", [2, 2, 2, 2]], ["Fine", [4, 4, 4, 4]], ["Pristine", [5, 5, 5, 5]]]}
		for sname in sets:
			var made_q := []
			for qi in 4:
				var qc := {"uid": 9000 + qi, "sp": {"quality_grades": "sea_serpent", "quality_steps": "meadow_hopper", "quality_rarer": "ember_drake"}[sname], "v": 0 if sname != "quality_rarer" else qi + 1, "mods": [], "lvl": 1, "grade": "essence", "gen": 0, "stall": false, "show": false, "bond": 0, "bonus": 1.0, "mint": false, "art": 1}
				qc["qs"] = sets[sname][qi][1]; qc["q"] = G.card_quality(qc.qs); made_q.append(qc)
				var cvq := CardView.new(); cvq.position = Vector2(20 + qi * 152, 30); qroot.add_child(cvq); cvq.show_card(qc); cvq.set_meta("tmp", true)
				var lq := Label.new(); lq.text = String(sets[sname][qi][0]) + "   " + str(G.card_value(qc)) + " gold"; lq.position = Vector2(20 + qi * 152, 8); lq.add_theme_font_override("font", DB.fonts["Jersey10-Regular"]); lq.add_theme_font_size_override("font_size", 16); qroot.add_child(lq); lq.set_meta("tmp", true)
				var thq := CardThumb.new().setup(qc, "card"); thq.position = Vector2(20 + qi * 152 + 48, 280); thq.scale = Vector2(1, 1); qroot.add_child(thq); thq.set_meta("tmp", true)
			await wait(0.4); await shot(sname)
			for chq in qroot.get_children():
				if chq.has_meta("tmp"): chq.queue_free()
			await wait(0.1)
		qroot.queue_free(); await wait(0.1)
	if only_has("anim"):                                               # the machines at work: a run of frames for a moving picture
		if not w.in_shop(): w.enter_shop(false); await wait(0.3)
		var bka: Rect2i = w.back_rect(); w.player.position = Vector2((bka.position.x + bka.size.x / 2.0) * 16.0, (bka.position.y + 6.2) * 16.0)
		for ta in [1, 3, 5]:
			for xa in G.state.buildings: xa.lvl = ta if DB.MODELS.has(xa.type) else mini(ta, 3)
			G.changed.emit(); await wait(0.4)
			for fa in 16:
				for xa in G.state.buildings: xa["prog"] = 0.01 + 0.001 * fa + 0.0001 * float(Time.get_ticks_msec() % 97); w.town.running[int(xa.uid)] = true
				w.town._anim_t = 1.0; w.town._animate(0.0); await wait(0.03); await shot("anim_%d_%02d" % [ta, fa])
	if only_has("models"):                                             # every equipment model: the machine in the back room, and its bench
		if not w.in_shop(): w.enter_shop(false); await wait(0.3)
		for km in DB.ITEM_ORDER: G.state.items[km] = 40
		var bkm: Rect2i = w.back_rect(); w.player.position = Vector2((bkm.position.x + bkm.size.x / 2.0) * 16.0, (bkm.position.y + 4.2) * 16.0)
		var demo_m := []
		for dsp in ["ember_drake", "meadow_hopper", "sea_serpent"]: demo_m.append({"sp": dsp, "v": 0})
		for tm in range(1, 6):
			for xb in G.state.buildings: xb.lvl = tm if DB.MODELS.has(xb.type) else mini(tm, 3)
			G.changed.emit(); await wait(0.5); await shot("models_room_%d" % tm)
			if tm == 5:
				for xw in G.state.buildings:
					if xw.type == "card_press": hud.open_building(xw); await wait(0.4); await shot("models_window_press"); hud.close_window(); await wait(0.1)
			var jobs_m := [["paper_mill", "sheet", {}], ["ink_vat", "stir", {}], ["card_press", "press", {"cards": demo_m}], ["card_cutter", "cut", {"stuff": "cards", "cards": demo_m}]]
			if tm <= 3: jobs_m.append(["alchemist", "pour", {"pours": 3, "colours": [Color("6ac06a"), Color("8a5ad0"), Color("d05a6a")]}]); jobs_m.append(["pack_sealer", "crimp", {}])
			for jm in jobs_m:
				var fb := {"uid": -9, "type": jm[0], "fit": [], "lvl": tm}
				hud.open(WorkWindow.new(hud, fb, {"title": G.model_name(fb), "game": jm[1], "uses": {}, "makes": {}, "opts": jm[2], "can": func() -> bool: return true, "make": func(_g: int) -> String: return "it"})); await wait(0.25)
				var gm = hud.window.game
				if jm[1] == "sheet": gm.at(Vector2(170, 120))
				if jm[1] == "crimp": gm.down(Vector2(gm.PACK.get_center().x, gm.PACK.get_center().y)); gm.up()
				await wait(0.1); await shot("models_%s_%d" % [jm[1], tm]); hud.close_window(); await wait(0.05)
	if only_has("flow95"):                                             # 0.95.0: a station worked piece after piece: what each grade gives, the grade lit as you go, what rises off the bench, the tally, and the stop
		if not w.in_shop(): w.enter_shop(false); await wait(0.3)
		for k in DB.ITEM_ORDER: G.state.items[k] = 0
		G.state.items["ore"] = 8; G.state.items["wood"] = 8; G.state.gold = 9000
		G.state.items["stone"] = 60; G.state.items["ore"] = 20; G.state.items["wood"] = 30
		var bk9: Rect2i = w.back_rect(); var nb9: int = G.state.buildings.size(); w.town.place_at("smelter", bk9.position + Vector2i(8, 6))
		G.state.items["stone"] = 0; G.state.items["ore"] = 8; G.state.items["wood"] = 8
		var sm9: Dictionary = G.state.buildings[-1] if G.state.buildings.size() > nb9 else {"uid": 9901, "type": "smelter", "lvl": 1, "recipe": 0, "x": 0, "y": 0, "rot": 0, "fit": []}
		print("FLOW95 smelter placed ", G.state.buildings.size() > nb9, " ", w.town.can_place("smelter", bk9.position + Vector2i(8, 6), -1, false, w.town.place_info()), " / ", Jobs.why_not(Jobs.for_station(sm9)))
		hud.open(BuildingWindow.new(hud, sm9)); await wait(0.5); await shot("flow_0_station"); hud.close_window(false); await wait(0.1)
		Jobs.open(hud, sm9, Jobs.for_station(sm9)); await wait(0.5); var ww9 = hud.window
		await shot("flow_1_start")
		ww9.game.scores = [["Heat", 0.93]]; ww9.game.step = 1; ww9.game.stepped.emit(); await wait(0.2); await shot("flow_2_on_track")
		ww9.game.settle(0.95); await wait(0.38); await shot("flow_3_banked")
		await wait(0.6); await shot("flow_3b_next_hot")
		ww9.game.settle(0.8); await wait(0.5); ww9.game.settle(0.55); await wait(0.9); await shot("flow_4_so_far")
		ww9.game.settle(0.93); await wait(1.7); await shot("flow_5_out")
		for t9 in [["paper_mill", "fiber"], ["ink_vat", "berries"]]:
			hud.close_window(false); G.state.items[t9[1]] = 30; var st9 := {"uid": 9902, "type": t9[0], "lvl": 1, "recipe": 0, "x": 0, "y": 0, "rot": 0, "fit": []}
			Jobs.open(hud, st9, Jobs.for_station(st9)); await wait(0.5); hud.window.game.settle(0.92); await wait(0.4); await shot("flow_6_%s" % t9[0])
		hud.close_window(false)
	if only_has("work95"):                                             # 0.95.0: every model of the press and the cutter, with the real cards on them
		if not w.in_shop(): w.enter_shop(false); await wait(0.3)
		for k in DB.ITEM_ORDER: G.state.items[k] = 40
		var demo95 := []
		for dsp in ["ember_drake", "meadow_hopper", "sea_serpent", "ember_drake", "meadow_hopper", "sea_serpent"]: demo95.append({"sp": dsp, "v": demo95.size() % 3})
		for t95 in range(2, 6):
			var st95 := {"uid": -5, "type": "card_press", "lvl": t95, "fit": []}
			hud.open(WorkWindow.new(hud, st95, {"title": "Press", "game": "press", "uses": {}, "makes": {}, "opts": {"cards": demo95.slice(0, 3), "inks": ["ink_m", "ink_y", "ink_k"]}})); await wait(0.3); var gp = hud.window.game
			if "out_t" in gp: gp.phase = 4; gp.out_t = 2.5
			if "done" in gp and "card_on" in gp: gp.done = 2; gp.card_on = 2; gp.printed = true
			if "out" in gp and "cards" in gp: gp.out = 2
			await wait(0.3); await shot("press_%d" % t95); hud.close_window(); await wait(0.1)
		for t95 in range(2, 6):
			var sc95 := {"uid": -6, "type": "card_cutter", "lvl": t95, "fit": []}
			hud.open(WorkWindow.new(hud, sc95, {"title": "Cutter", "game": "cut", "uses": {}, "makes": {}, "opts": {"stuff": "cards", "cards": demo95}, "can": func() -> bool: return true, "make": func(_g: int) -> String: return "cards"})); await wait(0.6)
			await shot("cut_%d" % t95); hud.close_window(); await wait(0.1)
	if only_has("work"):                                               # the six benches, each part-way through, and a result
		if not w.in_shop(): w.enter_shop(false); await wait(0.3)
		for k in DB.ITEM_ORDER: G.state.items[k] = 40
		var fake := {"uid": -5, "type": "paper_mill", "fit": []}
		hud.open(WorkWindow.new(hud, fake, {"title": "Paper Vat", "game": "sheet", "uses": {"fiber": 3}, "makes": {"paper": 1}})); await wait(0.3); var g1 = hud.window.game
		await wait(0.05); await shot("work_sheet_0"); g1.at(Vector2(170, 180))
		for i in 60: g1.tick(0.016)
		await wait(0.05); await shot("work_sheet_1"); g1.at(Vector2(170, 60))
		for i in 900:
			if g1.thick < g1.want - 0.01: g1.at(Vector2(170, 180))
			else: g1.at(Vector2(170, 60))
			g1.tick(0.016)
			if g1.phase == 1: break
		for i in 50: g1.at(Vector2(170 + (20 if (i / 6) % 2 == 0 else -20), 60)); g1.tick(0.016)
		await wait(0.05); await shot("work_sheet_2")
		for i in 400:
			g1.at(Vector2(170 + (14 if (i / 6) % 2 == 0 else -14), 60)); g1.tick(0.016)
			if g1.phase == 2: break
		await wait(4.0); await shot("work_sheet_result"); hud.close_window()
		hud.open(WorkWindow.new(hud, fake, {"title": "Ink Vat", "game": "stir", "uses": {"berries": 2}, "makes": {"ink": 1}, "opts": {"kind": "berries"}})); await wait(0.3); var g2 = hud.window.game
		g2.down(g2.bits[0].home); g2.at(g2.POT + Vector2(-20, 10)); g2.up(); g2.down(g2.bits[1].home); g2.at(Vector2(230, 100)); await wait(0.05); await shot("work_stir_0"); g2.at(g2.POT + Vector2(20, -10)); g2.up()
		for i in [2, 3]: g2.down(g2.bits[i].home); g2.at(g2.POT + Vector2(10 * i - 15, 24)); g2.up()
		g2.down(g2.POT + Vector2(30, 0)); var ang := 0.0
		for i in 2000:
			var aim: Vector2 = g2.POT + Vector2.RIGHT.rotated(ang) * 40.0
			if g2.crushed() < 0.75:
				for bt in g2.bits:
					if int(bt.hp) > 0: aim = bt.p; break
			else: ang += 0.08
			g2.at(aim); g2.tick(0.016)
			if g2.shade >= g2.want - 0.2: break
		await wait(0.05); await shot("work_stir_1"); hud.close_window()
		var demo := []
		for dsp in ["ember_drake", "meadow_hopper", "sea_serpent"]: demo.append({"sp": dsp, "v": 0})
		hud.open(WorkWindow.new(hud, fake, {"title": "Tabletop Press", "game": "press", "uses": {"ink_m": 3, "ink_y": 3, "ink_k": 2}, "makes": {}, "opts": {"cards": demo, "inks": ["ink_m", "ink_y", "ink_k"]}, "note": "One run prints up to 3 proofs. Good work prints them half a grade finer than this press does alone; fine work, a whole grade."})); await wait(0.3); var g3 = hud.window.game
		g3.at(g3.SLAB.get_center() + Vector2(40, -20)); g3.tick(0.016); await wait(0.05); await shot("work_press_0")
		var lane3 := func(yy: float, upto: int):
			for cx in upto: g3.at(g3.PLATE.position + Vector2(-12 + cx * 14, yy)); g3.tick(0.016)
		g3.at(g3.SLAB.get_center()); g3.tick(0.016); lane3.call(23.0, 13); g3.at(g3.PLATE.position + Vector2(-20, 130)); g3.tick(0.016); lane3.call(61.0, 7)
		await wait(0.05); await shot("work_press_1")                      # half way through the second stroke of the first plate
		for cx in range(7, 13): g3.at(g3.PLATE.position + Vector2(-12 + cx * 14, 61.0)); g3.tick(0.016)
		for i in 60: g3.tick(0.016)
		g3.at(g3.SLAB.get_center()); g3.tick(0.016); lane3.call(23.0, 13); lane3.call(30.0, 13); lane3.call(26.0, 9)      # the second plate rolled badly: three times over the top half
		await wait(0.05); await shot("work_press_2")
		g3.at(g3.SLAB.get_center()); g3.tick(0.016); lane3.call(61.0, 13)
		for i in 60: g3.tick(0.016)
		g3.at(g3.SLAB.get_center()); g3.tick(0.016); lane3.call(23.0, 13); g3.at(g3.PLATE.position + Vector2(-20, 130)); g3.tick(0.016); lane3.call(61.0, 13)
		for i in 60: g3.tick(0.016)
		print("PRESS after inking: step ", g3.step, " scores ", g3.scores, " plates ", g3.plate_scores)
		g3.down(g3.STACK.get_center()); g3.at(g3.PLATE.get_center() + Vector2(30, 40))
		for i in 30: g3.tick(0.016)
		await wait(0.05); await shot("work_press_3"); g3.at(g3.PLATE.get_center())
		for i in 200: g3.tick(0.016)
		g3.up()
		for pi3 in 3:
			g3.down(Vector2(g3.LEVER_X, g3._knob_y()))
			for i in 600:
				g3.at(Vector2(g3.LEVER_X, g3.REST + 0.74 * (g3.FULL - g3.REST) + g3.creep)); g3.tick(0.016)
				if pi3 == 1 and i == 30: await wait(0.05); await shot("work_press_4")
				if g3.pulls_done > pi3 or g3.ending >= 0.0: break
			g3.up()
			for i in 80: g3.tick(0.016)
			if pi3 == 0: await wait(0.05); await shot("work_press_5")
		print("PRESS done: scores ", g3.scores, " pulls ", g3.pull_scores)
		await wait(1.0); await shot("work_press_6"); hud.close_window()
		hud.open(WorkWindow.new(hud, fake, {"title": "Knife and Rule", "game": "cut", "uses": {}, "makes": {}, "opts": {"stuff": "cards", "cards": demo}, "can": func() -> bool: return true, "make": func(_g: int) -> String: return "3 cards"})); await wait(0.3); var g4c = hud.window.game
		var cp: PackedVector2Array = g4c.paths[0]; g4c.down(cp[0])
		for j in range(1, cp.size()): g4c.at(cp[j] + Vector2(sin(j * 0.3) * 1.2, 0))
		g4c.up(); cp = g4c.paths[1]; g4c.down(cp[0])
		for j in range(1, 55): g4c.at(cp[j] + Vector2(sin(j * 0.2) * 1.5, 0))
		await wait(0.05); await shot("work_cut_cards"); hud.close_window()
		for stuff in ["film", "leather"]:
			hud.open(WorkWindow.new(hud, fake, {"title": "Sleeve Cutter" if stuff == "film" else "Binder Bench", "game": "cut", "uses": {"hide": 1}, "makes": {"sleeves": 1}, "opts": {"stuff": stuff}})); await wait(0.3); var g4 = hud.window.game
			var pts: PackedVector2Array = g4.paths[0]; g4.down(pts[0])
			for j in range(1, pts.size()): g4.at(pts[j] + Vector2(sin(j * 0.3) * 1.5, 0))
			g4.up(); pts = g4.paths[1]; g4.down(pts[0])
			for j in range(1, 60): g4.at(pts[j] + Vector2(sin(j * 0.2) * 2.0, 0))
			await wait(0.05); await shot("work_cut_%s" % stuff); hud.close_window()
		hud.open(WorkWindow.new(hud, fake, {"title": "Alchemy Bench", "game": "pour", "uses": {"gel": 2}, "makes": {"potion": 1}, "opts": {"pours": 3, "colours": [Color("6ac06a"), Color("8a5ad0"), Color("d05a6a")]}})); await wait(0.3); var g5 = hud.window.game
		await wait(0.05); await shot("work_pour_0")
		for k in 2:
			for i in 100:
				if g5.swap <= 0.0: break
				g5.tick(0.016)
			var m5: float = g5.marks[k] if k == 0 else g5.marks[k] - 0.1; var gp: Vector2 = g5.PIVOT + Vector2(-30, -30); g5.down(gp)
			for i in 3000:
				var lip: float = 0.28 + 0.4 * (1.0 - g5.left); g5.at(gp + Vector2(0, 80.0 * (lip + 0.3))); g5.tick(0.016)
				if g5.level + g5.flow * 0.2 >= m5: break
			if k == 1: await wait(0.05); await shot("work_pour_1")
			g5.up()
			for i in 200:
				g5.tick(0.016)
				if g5.scores.size() > k: break
		hud.close_window()
		hud.open(WorkWindow.new(hud, fake, {"title": "Pack Sealer", "game": "crimp", "uses": {}, "makes": {}, "note": "A tight seam sells. Good work adds a tenth to what the pack fetches, fine work a fifth.", "can": func() -> bool: return true, "make": func(_g: int) -> String: return "a booster pack that will sell for 144 gold"})); await wait(0.3); var g6 = hud.window.game
		g6.down(g6.CARDS); g6.at(Vector2(110, 120)); await wait(0.05); await shot("work_crimp_0"); g6.at(g6.PACK.get_center()); g6.up()
		var s6: Vector2 = g6._start(); g6.down(s6); var x6: float = s6.x
		for i in 70: x6 += (64.0 if i < 40 else 20.0) * 0.016; g6.at(Vector2(x6, s6.y)); g6.tick(0.016)
		for i in 20: x6 += 130.0 * 0.016; g6.at(Vector2(x6, s6.y)); g6.tick(0.016)
		await wait(0.05); await shot("work_crimp_1"); hud.close_window()
	if only_has("shore"):                                              # the new coastlines: the island chart, and the ground at a bay and at a far point
		for isl in ["meadow", "tundra", "coast"]:
			w.leave(); w.arrive(isl); p.iframes = 99999.0; await wait(0.5)
			for q in w.pois:
				if q.biome == isl: G.state.poi["f%d" % q.id] = 1
			hud.open_menu("Map"); await wait(0.5); await shot("shore_%s_map" % isl); hud.close_window()
			var mid: Vector2i = w.isle_middle(isl); var best := Vector2i.ZERO; var bd := 0.0
			for a in 64:                                                 # the farthest shore from the middle, and stand a little inland of it
				var dir := Vector2.RIGHT.rotated(a * TAU / 64.0); var last := 0.0
				for r in range(10, 316, 2):
					if w._land(mid + Vector2i((dir * r).round())): last = r
				if last > bd: bd = last; best = mid + Vector2i((dir * (last - 9.0)).round())
			p.position = w._free_near(Vector2(best) * 16.0); w._limits(); w._update_chunks(true); await wait(1.2); await shot("shore_%s_far" % isl)
	if only_has("route"):                                              # the travel list, and an island boss in its lair
		G.state.gold = 900; G.state.player.level = 9; G.town("meadow").found = true; G.town("forest").found = true; G.state.poi["lead_meadow"] = 1; G.state["routes"] = ["meadow"]; G.state.poi["lead_forest"] = 1
		hud.open_blimp(); await wait(0.4); await shot("route_blimp_here"); hud.window.sel = "forest"; hud.window.rebuild(); await wait(0.4); await shot("route_blimp_forest")
		hud.window.sel = "volcanic"; hud.window.rebuild(); await wait(0.3); await shot("route_blimp_far"); hud.close_window()
		for isl in ["desert", "swamp", "volcanic", "coast", "autumn", "fungal", "steppe", "barrens", "tundra", "crystal"]:
			w.leave(); w.arrive(isl); var pl = w.player; pl.iframes = 99999.0; G.state.poi["lead_" + isl] = 1; G.state.poi.erase("isle_" + isl); w.boss = null
			w.enter(w.mouth_of(isl)); await wait(0.6); var lp := Vector2.ZERO
			for q in w.zone.pois:
				if q.kind == "dboss": lp = Vector2(q.tx * 16 + 8, q.ty * 16 + 12)
			pl.position = lp + Vector2(0, 54); w._limits(); w._update_chunks(true); await wait(1.2); await shot("route_lair_%s" % isl)
			var bs = w.boss
			if bs == null or not is_instance_valid(bs): print("NO BOSS at ", isl); continue
			for mv in DB.BOSS_MOVES[bs.inst.sp]:
				if mv in ["quake", "cross", "nova", "pools", "cage"]:
					bs.state = bs.S_CHASE; bs.cd = 0.0; bs.atk_kind = mv; bs.tele = {}; bs.extra.clear(); bs._attack(); await wait(0.45); await shot("route_%s_%s" % [isl, mv]); await wait(1.4)
			bs.take_hit(9999999.0, Vector2.ZERO, false); await wait(0.5)
	if want("rival"):
		G.state.hall_level = 4; G.state.gold = 9000; w.rebuild_shop()
		for k in DB.ITEM_ORDER: G.state.items[k] = 900
		G.state.day = 10; G.state.time = DB.DAY_LEN * 9.6; var rv: Dictionary = G.rival(); rv.target = 2400; rv.wins = 2; rv.losses = 1; G.state.stats.earned = int(rv.from) + 1130
		hud.open_shop("rival"); await wait(0.5); await shot("rival_window"); hud.close_window()
		for b in G.state.buildings:
			if b.type == "town_hall": hud.open_building(b); await wait(0.4); await shot("rival_counter"); hud.close_window()
		w.town.place_rot = 0; w.town.place_at("type_desk", w.back_rect().position + Vector2i(3, 2))
		for i in 9: G.state.cards.append({"uid": G.uid(), "sp": DB.by_biome["meadow"][i % DB.by_biome["meadow"].size()], "v": i % 4, "mods": [], "lvl": 2, "grade": "essence", "gen": 0, "stall": false, "show": false, "bond": 0, "bonus": 1.0, "mint": false, "art": i})
		for b in G.state.buildings:
			if b.type == "type_desk":
				hud.open_building(b); await wait(0.3); hud.window.set_name = "First Light"; hud.window.set_pick = G.set_species().slice(0, 6).map(func(c): return c.sp); hud.window.rebuild(); await wait(0.4); await shot("rival_sets"); hud.close_window()
		hud.visible = false; w.leave(); await wait(0.6); p.position = (Vector2(w.centers["city"]) + Vector2(20.5, 3.0)) * 16.0; await wait(1.2); await shot("rival_street")
	if want("shop"):
		await shot("shop_start")
		for c in G.state.cards.slice(8): c.stall = true
		var bk: Rect2i = w.back_rect(); var fr: Rect2i = w.shop_rect()
		for it in [["card_press", 1, 1], ["paper_mill", 5, 1], ["cottage", 10, 1], ["lumber_camp", 13, 1], ["quarry", 1, 4]]: w.town.place_at(it[0], bk.position + Vector2i(it[1], it[2]))
		for it in [["well", 14, 3], ["market_stall", 9, 4]]: w.town.place_at(it[0], fr.position + Vector2i(it[1], it[2]))
		await wait(7.0); await shot("shop_customers"); await wait(6.0); await shot("shop_customers2")
		hud._unhandled_input(_key("build")); await wait(0.4); await shot("shop_build"); hud.close_window()
		for b in G.state.buildings:
			if b.type == "town_hall": hud.open_building(b); await wait(0.4); await shot("shop_counter"); hud.close_window()
			if b.type == "market_stall": hud.open_building(b); await wait(0.4); await shot("shop_case"); hud.close_window()
		p.position = Vector2((bk.position.x + 8) * 16.0, (bk.position.y + 4) * 16.0); await wait(0.5); await shot("shop_back")
		w.town.start_placing("market_stall"); get_viewport().warp_mouse(Vector2(600, 240)); await wait(0.4); await shot("shop_wrong_room"); w.town.stop_placing()
		for b in G.state.buildings:
			if b.type in ["lumber_camp", "quarry"]: hud.open_building(b); await wait(1.3); await shot("station_" + b.type); hud.close_window()
		G.state.hall_level = 3; w.town.refresh_facade()
		for it in [["farm", 16, 5], ["townhouse", 20, 5]]: w.town.place_at(it[0], w.back_rect().position + Vector2i(it[1], it[2]))
		for it in [["library", 1, 7], ["ink_vat", 7, 7]]: w.town.place_at(it[0], w.back_rect().position + Vector2i(it[1], it[2]))
		w.town.place_at("tavern", w.shop_rect().position + Vector2i(18, 5)); p.position = Vector2((w.back_rect().position.x + 13) * 16.0, (w.back_rect().position.y + 8) * 16.0); w._limits(); await wait(0.6); await shot("shop_level3_back")
		for b in G.state.buildings:
			if b.type in ["farm", "paper_mill", "card_press", "cottage", "tavern", "well", "library"]: hud.open_building(b); await wait(0.5); await shot("station_" + b.type); hud.close_window()
		for tab in ["Bag", "Cards", "Essence", "Codex", "Journal", "Map"]: hud.open_menu(tab); await wait(0.4); await shot("menu_" + tab.to_lower()); hud.close_window()
		p.position = Vector2((w.shop_rect().position.x + 13) * 16.0, (w.shop_rect().position.y + 6) * 16.0); await wait(0.6); await shot("shop_level3_front")
		G.state.hall_level = 4; w.town.refresh_facade(); await wait(0.5); await shot("shop_warehouse")
		for th in w.town.things:
			if str(th.get("poi", "")) == "shop:exit": th.cb.call(); break
		await wait(0.8); await shot("city_door"); p.position += Vector2(0, 90); await wait(0.8); await shot("city_square")
		G.state.time = DB.DAY_LEN * 0.9; await wait(0.8); await shot("city_night"); G.state.time = DB.DAY_LEN * 0.4
		hud.open_menu("Map"); await wait(0.4); await shot("city_map"); hud.close_window()
		hud.open_blimp(); await wait(0.4); await shot("city_blimp"); hud.close_window()
		w.enter_shop(); await wait(0.5)
	if want("roster"):                                                  # every island's five, stood in a row where they live
		for b in DB.BIOMES:
			w.leave(); w.arrive(b); p.position = (Vector2(w.centers[b]) + Vector2(0.5, 12.0)) * DB.TILE; w._limits(); p.iframes = 999.0; await wait(0.6)
			for cc in w.creatures:
				if is_instance_valid(cc): cc.queue_free()
			w.creatures.clear(); var k := 0
			for id in DB.foes_by_biome[b]:
				var fo = w.spawn_creature({"sp": id, "v": 0, "mods": [], "lvl": 3}, p.position + Vector2(-100 + k * 50, 44 + (k % 2) * 14)); fo.set_physics_process(false); k += 1
			hud.toasts.visible = false; await wait(0.4); await shot("roster_" + b); hud.toasts.visible = true
		G.state["foes"] = {"foe_poacher": 3, "foe_mauler": 1}; hud.open_menu("Codex"); await wait(0.4); await shot("roster_codex"); hud.close_window()
		w.leave(); w.enter_shop(); await wait(0.5)
	if want("isles"):                                                   # each island's chart, then a walk round what was laid on it
		var pick := ""
		for a2 in OS.get_cmdline_user_args():
			if a2.begins_with("--isle="): pick = a2.split("=")[1]
		for b in DB.BIOMES:
			var im: Image = w.isle_map(b).get_image(); im.save_png(PEEK + "/chart_%s.png" % b)
			print("CHART ", b, " rect ", w.isle_rect(b))
			if pick != "" and not (b in pick.split(",")): continue
			w.leave(); w.arrive(b); p.iframes = 9999.0; hud.toasts.visible = false; var k := 0
			for q in w.pois:
				if q.biome != b or not (q.kind in ["sight", "hold"]) or (q.kind == "hold" and not q.get("big", false)) or str(q.name).ends_with(" lode"): continue
				p.position = Vector2(q.tx * 16 + 8, q.ty * 16 + 56); hud.visible = false; w._limits(); w._update_chunks(true); w.cam.reset_smoothing(); await wait(0.5)
				for cc in w.creatures:
					if is_instance_valid(cc): cc.queue_free()
				w.creatures.clear(); await wait(0.15); await shot("isle_%s_%d" % [b, k]); k += 1
		hud.toasts.visible = true; hud.visible = true
		if pick != "":
			for q in w.pois:
				if q.kind in ["sight", "hold"]: G.state.poi["f%d" % q.id] = 1
			hud.open_menu("Map"); await wait(0.5); await shot("isle_map"); hud.close_window()
		w.leave(); w.enter_shop(); await wait(0.5)
	if want("finish"):                                                  # the finishing room: stations, their windows, and what the cards look like after
		G.state.hall_level = 5; w.rebuild_shop(); w.town.refresh_facade(); G.state.gold = 99999
		for k in DB.ITEM_ORDER: G.state.items[k] = 3000
		for i in 14:
			var sp0: String = DB.by_biome[DB.BIOMES[i % 12]][i % 3]
			G.state.cards.append({"uid": G.uid(), "sp": sp0, "v": i % 5, "mods": [], "lvl": 2 + i, "grade": "essence", "gen": 0, "stall": i % 2 == 0, "show": false, "bond": 0, "bonus": 1.0, "mint": i == 3})
		var bk: Rect2i = w.back_rect(); var made := {}
		for type in ["grading_desk", "master_press"]:
			for y in range(bk.position.y + 1, bk.end.y - 2):
				for x in range(bk.position.x + 1, bk.end.x - 4):
					if not made.has(type) and w.town.can_place(type, Vector2i(x, y)) == "": w.town.place_at(type, Vector2i(x, y)); made[type] = true
		G.state.items["prism_glass"] = 4; G.state.items["gilt_leaf"] = 7; G.state.items["moonsilver"] = 3; G.state.items["starglass"] = 0
		await wait(0.4)
		for b in G.state.buildings:
			if b.type == "grading_desk": p.position = Vector2((int(b.tx) + 5) * 16.0, (int(b.ty) + 4) * 16.0)
		w._limits(); w.cam.reset_smoothing(); await wait(0.6); await shot("finish_room")
		for b in G.state.buildings:
			if b.type in ["grading_desk", "master_press"]: hud.open_building(b); await wait(0.5); await shot("finish_" + b.type); hud.close_window()
		var cs: Array = G.state.cards.duplicate(); cs.sort_custom(func(x, y): return G.card_value(x) > G.card_value(y))
		cs[0]["finish"] = "holo"; G.grade_card(cs[0]); cs[1]["finish"] = "holo"; cs[2]["finish"] = "holo"; cs[4]["finish"] = "holo"; G.grade_card(cs[5])
		hud.open(MenuWindow.new(hud, "Cards")); await wait(0.3); hud.window.sel_card = int(cs[0].uid); hud.window.rebuild(); await wait(0.9); await shot("finish_cards_holo")
		hud.window.sel_card = int(cs[1].uid); hud.window.rebuild(); await wait(0.7); await shot("finish_cards_holo2"); hud.close_window()
		for b in G.state.buildings:
			if b.type == "town_hall": G.state.items["moonsilver"] = 2; hud.open_building(b); await wait(0.5); await shot("finish_hall"); hud.close_window()
	if want("light"):                                                   # the same places at noon, at sunset and at night
		await shot("light_shop"); hud.visible = false; hud.toasts.visible = false
		for pair in [["meadow", "The Old Mill"], ["forest", "The Hollow King"], ["volcanic", "The Ember Altar"], ["crystal", "The Heartshard"], ["swamp", "Reedmoor Stilts"], ["autumn", "The Roofless Chapel"]]:
			w.leave(); w.arrive(pair[0]); p.iframes = 9999.0
			for q in w.pois:
				if q.biome == pair[0] and q.kind == "sight" and q.name == pair[1]: p.position = Vector2(q.tx * 16 + 8, q.ty * 16 + 50)
			w._limits(); w._update_chunks(true); w.cam.reset_smoothing(); w.weather = "clear"; w.weather_t = 9999.0
			for hr in [12.0, 18.7, 23.0]:
				G.state.time = DB.DAY_LEN * (3.0 + hr / 24.0); await wait(0.3)
				for cc in w.creatures:
					if is_instance_valid(cc): cc.queue_free()
				w.creatures.clear(); await wait(2.2); await shot("light_%s_%02d" % [pair[0], int(hr)])
		G.state.time = DB.DAY_LEN * 3.5; w.leave(); w.arrive("home"); p.position += Vector2(0, 60); w._limits(); w.cam.reset_smoothing(); await wait(2.4); await shot("light_city_12"); G.state.time = DB.DAY_LEN * 3.95; await wait(2.6); await shot("light_city_23")
		hud.visible = true; hud.toasts.visible = true; G.state.time = DB.DAY_LEN * 3.4; w.leave(); w.enter_shop(); await wait(0.5)
	if only_has("menusize"):                                            # every menu page at every reputation rank: the rank's name sits in the side bar and must not push the window taller
		for rk_m in DB.REP_RANKS.size():
			G.state["rep"] = int(DB.REP_RANKS[rk_m][0])
			for tab_m in MenuWindow.TABS + ["Gear"]:
				hud.open_menu(tab_m); await wait(0.15); var r_m: Rect2 = hud.window.get_global_rect()
				if r_m.size.y > 352.5 or r_m.size.x > 632.5 or not UIKit.spills(hud.window).is_empty(): print("MENUSIZE rank %d %s %s %s" % [rk_m + 1, tab_m, str(r_m.size), str(UIKit.spills(hud.window))])
				if rk_m == 1 and tab_m == "Skills": await shot("menusize_skills")
				hud.close_window(false)
		print("MENUSIZE done"); get_tree().quit(); return
	if only_has("press"):                                               # the Card Press window: empty, with essence and paper, with a queue, short of ink, and its second page
		w.enter_shop(); await wait(0.4); var bk_p: Rect2i = w.back_rect()
		var pb := {"uid": G.uid(), "type": "card_press", "lvl": 1, "fit": [], "x": bk_p.position.x + 3, "y": bk_p.position.y + 2, "tx": bk_p.position.x + 3, "ty": bk_p.position.y + 2, "rot": 0}; G.state.buildings.append(pb)
		for k_p in DB.Q_ITEMS: G.state.items[k_p] = 0
		G.state.packs = []; hud.open_building(pb); await wait(0.4); await shot("press_0_empty"); _size("press empty", hud.window); hud.close_window(false)
		G.add_made("paper", 28); G.add_made("ink_c", 12); G.add_made("ink_m", 12); G.add_made("ink_y", 12); G.add_made("ink_k", 9)
		G.state.packs = [{"b": "meadow", "g": 5}, {"b": "meadow", "g": 5}, {"b": "meadow", "g": 2}, {"b": "meadow", "g": 1}, {"b": "meadow", "g": 1}, {"b": "meadow", "g": 1}, {"b": "meadow", "g": 1}, {"b": "meadow", "g": 1}, {"b": "meadow", "g": 1}, {"b": "meadow", "g": 1}, {"b": "forest", "g": 1}, {"b": "forest", "g": 3}]
		hud.open_building(pb); await wait(0.4); await shot("press_1_essence"); _size("press essence", hud.window); hud.close_window(false)
		Kit.cards("meadow", 1, 5); Kit.cards("meadow", 1, 2); hud.open_building(pb); await wait(0.4); await shot("press_2_queue"); _size("press queue", hud.window)
		G.proof_first(G.proofs()[5]); hud.window.rebuild(); await wait(0.3); await shot("press_3_moved_up"); _size("press moved up", hud.window); hud.close_window(false)
		for k_p in DB.INKS: G.state.items[k_p] = 0
		hud.open_building(pb); await wait(0.4); await shot("press_4_no_ink"); _size("press no ink", hud.window)
		hud.window.press_tab = "Staff and equipment"; hud.window.rebuild(); await wait(0.3); await shot("press_5_station"); _size("press station", hud.window); hud.window.press_tab = "Make cards"; hud.close_window(false)
		get_tree().quit(); return
	if only_has("night"):                                               # the day's end: the shop at 9:50 pm and after 10, the stairs marked HOME, the blimp dock at night, going to bed
		w.enter_shop(); await wait(0.4); G.state["shop_open"] = true
		G.state.time = DB.DAY_LEN * (21.9 / 24.0); p.position = w.bed_spot() + Vector2(30, 30); await wait(0.6); await shot("night_0_shop_open")
		G.state.time = DB.DAY_LEN * (21.995 / 24.0); await wait(1.2); p.position = w.bed_spot() + Vector2(4, 6); await wait(0.8); await shot("night_1_closed_at_stairs"); print("NIGHT open after 10: ", G.state.shop_open, " reopen ", G.state.get("reopen", false), " prompt: ", hud.prompt.text)
		hud.open_shop_menu(); await wait(0.4); await shot("night_2_shop_menu"); _size("shop menu at night", hud.window); hud.close_window(false)
		w.leave(); await wait(0.3); hud.open_blimp(); await wait(0.4); await shot("night_3_blimp_home"); _size("blimp at night, home", hud.window); hud.close_window(false)
		G.state.time = DB.DAY_LEN * (9.0 / 24.0); hud.fly_to(G.state.start_biome); await wait(3.8); G.state.time = DB.DAY_LEN * (24.3 / 24.0) + DB.DAY_LEN; G.state.gold = 500; await wait(0.3)
		hud.open_blimp(); await wait(0.3); hud.window.sel = "home"; hud.window.rebuild(); await wait(0.3); await shot("night_4_blimp_island_after_midnight"); _size("blimp after midnight", hud.window); hud.close_window(false)
		var d0: int = G.state.day; G.state.time = DB.DAY_LEN * (1.98 / 24.0) + DB.DAY_LEN * 2.0; await wait(1.9); await shot("night_5_pass_out"); await wait(1.4); await shot("night_6_morning_card"); await wait(1.6); await shot("night_7_woke_at_home")
		print("NIGHT after pass out: day ", d0, " -> ", G.state.day, " time ", G.clock_text(), " gold ", G.state.gold, " in shop ", w.in_shop(), " open ", G.state.shop_open)
		get_tree().quit(); return
	if only_has("sale"):                                                # the counter: a stranger, a regular to greet by name, the haggle part-way through, and the Professions page
		w.enter_shop(); await wait(0.4); G.state.gold = 5000; G.sure_sale = true; G.state.time = DB.DAY_LEN * (10.0 / 24.0)
		for i in 10: G.state.cards.append({"uid": G.uid(), "sp": DB.by_biome["meadow"][i % 4], "v": i % 3, "mods": [], "lvl": 1, "grade": "essence", "gen": 0, "stall": false, "show": false, "bond": 0, "bonus": 1.0, "mint": false, "art": i})
		var put_s := false
		for b_s in G.state.buildings:
			if b_s.type == "market_stall": put_s = true
		if not put_s:
			var r_s: Rect2i = w.shop_rect()
			for y_s in range(r_s.position.y + 3, r_s.end.y - 3):
				for x_s in range(r_s.position.x + 2, r_s.end.x - 3):
					if not put_s and w.town.can_place("market_stall", Vector2i(x_s, y_s)) == "": put_s = w.town.place_at("market_stall", Vector2i(x_s, y_s))
		for b_s in G.state.buildings:
			if b_s.type == "market_stall": G.case_fill(b_s, "cheap")
		G.state["shop_open"] = true; G.gap_scale = 0.01; w.town.cust_t = 0.0; Engine.time_scale = 4.0
		var got_s := false
		for tries in 3:
			for i in 200:
				await wait(0.1)
				if not w.town.queue.is_empty() and w.town.queue[0].get("ready", false): got_s = true; break
			if got_s: break
		Engine.time_scale = 1.0; G.gap_scale = 1.0
		if got_s:
			var c_s: Dictionary = w.town.queue[0]; p.position = w.town.till() - w.town.till_dir() * 14.0; await wait(0.3); await shot("sale_0_floor")
			hud.open(SaleWindow.new(hud, w.town, c_s)); await wait(0.4); await shot("sale_1_stranger"); _size("sale stranger", hud.window)
			var ab_s = null
			for bt_s in hud.window.find_children("*", "Button", true, false):
				if String(bt_s.text) == "Ask their name": ab_s = bt_s
			if ab_s != null: ab_s.pressed.emit(); await wait(0.3)
			await shot("sale_2_named"); _size("sale named", hud.window)
			hud.window._do("ask", int(c_s.limit) + 3); await wait(0.3); await shot("sale_3_countered"); _size("sale countered", hud.window)
			hud.window._do("ask", int(c_s.limit)); await wait(0.3); await shot("sale_4_deal"); _size("sale deal", hud.window); print("SALE open ", c_s.open, " limit ", c_s.limit, " lot ", c_s.lot, " pat ", c_s.pat, "/", c_s.pat0)
			c_s.erase("greeted"); c_s.erase("names"); c_s.erase("limit"); c_s.erase("settled"); c_s.erase("deal"); c_s.who["loyal"] = 64; c_s.who["talked"] = 1; c_s["price"] = int(c_s.open); c_s.erase("said"); hud.window.rebuild(); await wait(0.3); await shot("sale_5_regular"); _size("sale regular", hud.window)
			hud.close_window(false)
		else: print("SALE no customer came")
		G.prof_gain("print", 400); G.prof_gain("charisma", 150); G.prof_gain("paper", 60); G.pick_perk("long_roller")
		hud.open(ProfWindow.new(hud, "print")); await wait(0.4); await shot("sale_6_professions"); _size("professions", hud.window)
		hud.window.prof_sel = "charisma"; hud.window.rebuild(); await wait(0.3); await shot("sale_7_charisma"); _size("professions charisma", hud.window); hud.close_window(false)
		get_tree().quit(); return
	if only_has("mach"):                                                # one station model's machine, played through by the bot: --mach=paper_mill:3 (add :bad for careless play), a picture every so often
		var spec := "paper_mill:3"
		for a_m in OS.get_cmdline_user_args():
			if String(a_m).begins_with("--mach="): spec = String(a_m).substr(7)
		var demo_m: Array = []
		for sp_m in ["dew_slime", "meadow_hopper", "bramble_hen", "moss_toad", "dew_slime", "bramble_hen", "meadow_hopper", "moss_toad", "dew_slime"]:
			if DB.species.has(sp_m): demo_m.append(G.make_inst(sp_m, 1, 1.0))
		for one_m in spec.split(","):
			var bits_m := String(one_m).split(":"); var ty_m := String(bits_m[0]); var lv_m := int(bits_m[1]); var good_m: bool = not (bits_m.size() > 2 and bits_m[2] == "bad")
			var st_m := {"uid": -5, "type": ty_m, "lvl": lv_m}; var n_m: int = DB.RUN * G.batch(st_m)
			var jobs_m := {
				"paper_mill": {"game": "sheet", "uses": {"fiber": 3 * G.batch(st_m)}, "makes": {"paper": G.batch(st_m)}, "note": "Good work makes two sheets from the same pulp. Great work makes two, one grade better.", "make": func(_g: int) -> String: return "%d fine paper" % (2 * G.batch(st_m))},
				"ink_vat": {"game": "stir", "uses": {"berries": 1}, "makes": {"ink_m": 2}, "opts": {"kind": "berries", "dark": DB.INK_COL["ink_m"], "bit": (DB.INK_COL["ink_m"] as Color).lightened(0.3)}, "note": "Good work makes twice the ink. Great work makes twice the ink, one grade better.", "make": func(_g: int) -> String: return "%d magenta ink" % (4 * G.batch(st_m))},
				"card_press": {"game": "press", "uses": {"ink_m": 3, "ink_y": 3, "ink_k": 2}, "makes": {}, "opts": {"cards": demo_m.slice(0, n_m), "inks": ["ink_m", "ink_y", "ink_k"]}, "note": "One run prints up to %d proofs. Good work prints them half a grade better than this press does on its own. Great work prints them a full grade better." % n_m, "can": func() -> bool: return true, "make": func(_g: int) -> String: return "%d printed sheets, ready to cut" % n_m},
				"card_cutter": {"game": "cut", "uses": {}, "makes": {}, "opts": {"stuff": "cards", "cards": demo_m.slice(0, n_m)}, "note": "One run cuts up to %d cards. Good work cuts them half a grade better than this table does on its own. Great work cuts them a full grade better." % n_m, "can": func() -> bool: return true, "make": func(_g: int) -> String: return "%d cards" % n_m},
				"alchemist": {"game": "pour", "uses": {"gel": 2}, "makes": {"potion": 1}, "opts": {"pours": 3, "colours": [Color("6ac06a"), Color("8a5ad0"), Color("d05a6a")]}},
				"pack_sealer": {"game": "crimp", "uses": {}, "makes": {}, "can": func() -> bool: return true, "make": func(_g: int) -> String: return "a booster pack"},
				"sleeve_cutter": {"game": "cut", "uses": {"gel": 2}, "makes": {"sleeves": 1}, "opts": {"stuff": "film"}}}
			var job_m: Dictionary = (jobs_m[ty_m] as Dictionary).duplicate(); job_m["title"] = Jobs.title(st_m)
			hud.open(WorkWindow.new(hud, st_m, job_m)); await wait(0.3); var g_m: WorkGame = hud.window.game; g_m.set_process(false); var tag_m := "mach_%s_%d%s" % [ty_m, lv_m, "" if good_m else "_bad"]
			await shot(tag_m + "_00"); var gap_m := 45
			for a_m in OS.get_cmdline_user_args():
				if String(a_m).begins_with("--gap="): gap_m = int(String(a_m).substr(6))
			var q_m: float = await BenchBot.run(g_m, good_m, 4000, func(i: int):
				if i % gap_m == gap_m - 1: await wait(0.02); await shot("%s_%02d" % [tag_m, 1 + i / gap_m]))
			await wait(0.5); await shot(tag_m + "_zz"); var tk_m: Rect2 = hud.window.ticket.get_global_rect()
			print("MACH ", ty_m, " ", lv_m, " ", g_m.get_script().get_global_name(), " good ", good_m, " q ", snappedf(q_m, 0.01), " scores ", g_m.scores, " steps ", g_m.steps, " age ", snappedf(g_m.age, 0.1), " ticket bottom ", tk_m.end.y)
			hud.close_window(false); await wait(0.05)
		get_tree().quit(); return
	if OS.get_cmdline_user_args().has("--only=upgrades"):               # every bench, at every model of its station, by hand and with better tools fitted
		if not w.in_shop(): w.enter_shop(false); await wait(0.3)
		for k in DB.ITEM_ORDER: G.state.items[k] = 40
		hud.toasts.visible = false; var demo_u := []
		for dsp in ["ember_drake", "meadow_hopper", "sea_serpent"]: demo_u.append({"sp": dsp, "v": 0})
		var jobs_u := {
			"paper_mill": {"game": "sheet", "uses": {"fiber": 3}, "makes": {"paper": 1}},
			"ink_vat": {"game": "stir", "uses": {"berries": 2}, "makes": {"ink_m": 1}, "opts": {"kind": "berries"}},
			"card_press": {"game": "press", "uses": {"ink_m": 3, "ink_y": 3, "ink_k": 2}, "makes": {}, "opts": {"cards": demo_u, "inks": ["ink_m", "ink_y", "ink_k"]}},
			"card_cutter": {"game": "cut", "uses": {}, "makes": {}, "opts": {"stuff": "cards", "cards": demo_u}, "can": func() -> bool: return true, "make": func(_g: int) -> String: return "3 cards"},
			"alchemist": {"game": "pour", "uses": {"gel": 2}, "makes": {"potion": 1}, "opts": {"pours": 3, "colours": [Color("6ac06a"), Color("8a5ad0"), Color("d05a6a")]}},
			"pack_sealer": {"game": "crimp", "uses": {}, "makes": {}, "can": func() -> bool: return true, "make": func(_g: int) -> String: return "a booster pack"}}
		for ty in jobs_u:
			for lv in range(1, (5 if DB.MODELS.has(ty) else 3) + 1):
				for tl in [false]:
					var st_u := {"uid": -5, "type": ty, "lvl": lv}; var job_u: Dictionary = (jobs_u[ty] as Dictionary).duplicate(); job_u["title"] = Jobs.title(st_u)
					hud.open(WorkWindow.new(hud, st_u, job_u)); await wait(0.3); var g = hud.window.game
					# a little of the work done, so the picture shows the thing in use
					if g is WorkSheet: g.at(Vector2(170, 176)); g.down(Vector2(170, 176))
					elif g is WorkSheetRig: g.down(g.knob()); g.at(g.knob() + Vector2(0, 60))
					elif g is WorkStir:
						g.down(g.bits[0].home); g.at(g.POT + Vector2(-20, 10)); g.up(); g.down(g.bits[1].home); g.at(g.POT + Vector2(16, -8)); g.up()
					elif g is WorkStirMill:
						g.down(g.HUB + Vector2(g.ARM, 0).rotated(g.ang))
						for i in 70: g.at(g.HUB + Vector2(g.ARM, 0).rotated(g.ang + 0.12)); g.tick(0.016)
					elif g is WorkPress: g.at(g.SLAB.get_center() + Vector2(40, -20))
					elif g is WorkCut:
						var cp_u: PackedVector2Array = g.paths[0]; g.down(cp_u[0])
						for j in range(1, cp_u.size() / 2): g.at(cp_u[j])
					elif g is WorkCrimpBelt:
						for i in 150: g.tick(0.016)
					for i in 24: g.tick(0.016)
					await wait(0.08); await shot("up_%s_%d_%s" % [ty, lv, "tools" if tl else "hand"]); print("UP ", ty, " ", lv, " ", "tools" if tl else "hand", ": ", job_u.title, " / ", g.get_script().get_global_name(), " steps ", g.steps, " note '", g.tool_note, "' ease ", g.ease)
					hud.close_window(false); await wait(0.05)
		get_tree().quit(); return
	if only_has("fog"):                                                 # fog, standing and after walking a little: no edge should show in either
		hud.toasts.visible = false; w.arrive("autumn"); p.iframes = 99999.0; w.spawn_t = 9999.0; G.state.time = DB.DAY_LEN * 0.6; await wait(0.4)
		w.weather = "fog"; w.weather_t = 9999.0; await wait(1.0); await shot("fog_a"); p.position += Vector2(37, 23); await wait(0.6); await shot("fog_b")
		get_tree().quit(); return
	if only_has("aura"):                                                # the five forms of a wild creature side by side, by day and by night; and enchanted nodes if there are any
		hud.toasts.visible = false; hud.visible = false; w.weather = "clear"; w.weather_t = 9999.0; w.arrive("meadow"); p.iframes = 99999.0; w.spawn_t = 9999.0; await wait(0.3)
		p.position = Vector2(PlanScale.x(620.0, true) * 16.0, (w.zone_y0(0) + PlanScale.y(190.0, true)) * 16.0); w._limits(); w._update_chunks(true); await wait(0.5)
		for cc in w.creatures:
			if is_instance_valid(cc): cc.queue_free()
		await wait(0.1); var kinds: Array = DB.by_biome["meadow"]; p.visible = false
		for v in 5:
			for row in 2:
				var c0 = w.spawn_creature({"sp": String(kinds[(v + row * 3) % kinds.size()]), "v": v, "mods": [], "lvl": 1}, p.position + Vector2(-120 + v * 60, -50 + row * 60)); c0.spd = 0.0; c0.temper = "passive"
		for tm in [0.45, 0.95]:
			G.state.time = DB.DAY_LEN * tm; await wait(1.0); await shot("aura_%s" % ("day" if tm < 0.5 else "night"))
		get_tree().quit(); return
	if only_has("magic"):                                               # enchanted nodes in two zones by day and night, then the bag, the press and a card on magic paper
		hud.toasts.visible = false; hud.visible = false; w.weather = "clear"; w.weather_t = 9999.0; w.magic_show = true
		for zb in ["meadow", "desert"]:
			if not w.zone.is_empty(): w.leave()
			w.arrive(zb); p.iframes = 99999.0; w.spawn_t = 9999.0; p.visible = false; await wait(0.3)
			p.position = Vector2(PlanScale.x(420.0, true) * 16.0, (w.zone_y0(w.order.find(zb)) + PlanScale.y(430.0, true)) * 16.0); w._limits(); w._update_chunks(true); await wait(0.4)
			for cc in w.creatures:
				if is_instance_valid(cc): cc.queue_free()
			for tm in [0.45, 0.95]:
				G.state.time = DB.DAY_LEN * tm; await wait(1.0); await shot("magic_%s_%s" % [zb, "day" if tm < 0.5 else "night"])
		w.magic_show = false; p.visible = true; hud.visible = true; G.state.time = DB.DAY_LEN * 0.45
		w.arrive("home"); w.enter_shop(false); await wait(0.3)
		hud.open_menu("Bag"); await wait(0.3); hud.window.bag_view = "stock"; hud.window.rebuild(); await wait(0.3); await shot("magic_bag"); hud.close_window()
		G.state.packs.append({"b": "meadow", "g": 1}); G.state.packs.append({"b": "meadow", "g": 3}); G.state.items["paper"] = 6
		var press = null; var vat = null
		for b in G.state.buildings:
			if String(b.type) == "card_press": press = b
			if String(b.type) == "paper_mill": vat = b
		if press == null: press = {"uid": G.uid(), "type": "card_press", "tx": 5, "ty": 5, "tier": 1}; G.state.buildings.append(press)
		hud.open_building(press); await wait(0.4); await shot("magic_press"); hud.close_window()
		if vat != null: hud.open_building(vat); await wait(0.4); await shot("magic_vat"); hud.close_window()
		G.imbue_only = "creature"; var got: Array = Kit.cards("meadow", 3, 1); G.line_flush(); print("MAGIC card ", got[0].get("magic", 0), " worth ", G.card_value(got[0]))
		hud.open_menu("Cards"); await wait(0.3); hud.window.sel_card = int(got[0].uid); hud.window.rebuild(); await wait(0.3); await shot("magic_card"); hud.close_window()
		get_tree().quit(); return
	if only_has("spot"):                                                # a place in a zone as it stands, named by where its plan was drawn: --spots=barrens:500:520,desert:800:560
		hud.toasts.visible = false; hud.visible = false; G.state.time = DB.DAY_LEN * 0.45; w.weather = "clear"; w.weather_t = 9999.0
		for a in OS.get_cmdline_user_args():
			if not a.begins_with("--spots="): continue
			for sp0 in a.split("=")[1].split(","):
				var sq := sp0.split(":"); var zb := String(sq[0])
				if w.zone.is_empty() == false: w.leave()
				w.arrive(zb); p.iframes = 99999.0; w.spawn_t = 9999.0; p.visible = false
				for cc in w.creatures:
					if is_instance_valid(cc): cc.queue_free()
				if String(sq[1]) == "arena":
					for ap in w.pois:
						if ap.kind == "arena" and String(ap.biome) == zb: p.position = Vector2(int(ap.tx) * 16 + 8, int(ap.ty) * 16 + 8)
					sq = PackedStringArray([zb, "arena", "0"]); G.state.poi["isle_" + zb] = int(G.state.day)
				else: p.position = Vector2(PlanScale.x(float(sq[1]), true) * 16.0 + 8.0, (w.zone_y0(w.order.find(zb)) + PlanScale.y(float(sq[2]), true)) * 16.0 + 8.0)
				w._limits(); w._update_chunks(true); await wait(1.2)
				for cc in w.creatures:
					if is_instance_valid(cc): cc.visible = false
				await shot("spot_%s_%s_%s" % [zb, sq[1], sq[2]])
		get_tree().quit(); return
	if only_has("zone"):                                                # every zone: its camp at the dungeon's mouth, the way in, a chamber, the leader's hall, the gate, the boss's chamber
		hud.toasts.visible = false; G.state.time = DB.DAY_LEN * 0.45; w.weather = "clear"; w.weather_t = 9999.0; var zs: Array = DB.BIOMES.duplicate()
		for a in OS.get_cmdline_user_args():
			if a.begins_with("--zone="): zs = Array(a.split("=")[1].split(","))
		for zb in zs:
			w.leave() if not w.zone.is_empty() else null
			w.arrive(zb); p.iframes = 99999.0; w.spawn_t = 9999.0; G.state.poi.erase("lead_" + zb); G.state.poi.erase("isle_" + zb); await wait(0.4)
			var hold = null; var mouth: Dictionary = w.mouth_of(zb)
			for q in w.pois:
				if q.kind == "hold" and q.biome == zb: hold = q
			if hold == null or mouth.is_empty(): print("ZONE ", zb, ": no camp or no mouth"); continue
			hud.visible = false; p.position = Vector2(hold.tx * 16 + 8, hold.ty * 16 - 20); w._limits(); w._update_chunks(true); await wait(1.6); await shot("zone_%s_camp" % zb)
			var foes := 0
			for c in w.creatures:
				if is_instance_valid(c) and c.is_foe: foes += 1
			print("ZONE ", zb, ": camp garrison ", foes, ", road goal '", w.route_goal(zb).get("text", ""), "', mouth free ", w.free_at(Vector2(mouth.tx * 16 + 8, mouth.ty * 16 + 12), 6.0))
			hud.visible = true; p.position = Vector2(mouth.tx * 16 + 8, mouth.ty * 16 + 20); await wait(0.5); await shot("zone_%s_mouth" % zb); print("ZONE ", zb, ": prompt '", hud.prompt.text, "'")
			if zs.size() == 1:
				G.state.poi["f%d" % int(hold.id)] = 1; G.state.poi["f%d" % int(mouth.id)] = 1; hud.open_menu("Map"); await wait(0.6); await shot("zone_%s_map" % zb); print("ZONE map ", hud.window.size, " spills ", UIKit.spills(hud.window)); hud.close_window(); await wait(0.2)
			var t_dig := Time.get_ticks_msec(); w.enter(mouth); p.iframes = 99999.0; print("ZONE ", zb, ": dug in ", Time.get_ticks_msec() - t_dig, " ms, ", int(w.zone.foes), " enemies in ", w.zone.pois.filter(func(q): return q.kind == "room").size(), " bands"); await wait(1.0); await shot("zone_%s_in" % zb)
			var zr: Rect2i = w.zone.rect; var plan: PackedByteArray = w.zone.plan; var pim := Image.create(zr.size.x, zr.size.y, false, Image.FORMAT_RGB8); pim.fill(Color("14101a")); var open_n := 0
			for yy in zr.size.y:
				for xx in zr.size.x:
					var pv := plan[yy * zr.size.x + xx]
					if pv > 0: pim.set_pixel(xx, yy, Color("46689a") if pv == 3 else (Color("b8a8c0") if pv == 2 else Color("8a7a92"))); open_n += 1
			for q in w.zone.pois:
				var qc := Color("ff5a4a") if q.kind == "room" else (Color("ffd75e") if q.kind == "chest" else (Color("6ae0d0") if q.kind == "spring" else (Color("ffffff") if q.kind == "stairs" else Color("ff8ae0"))))
				pim.fill_rect(Rect2i(int(q.tx) - zr.position.x - 1, int(q.ty) - zr.position.y - 1, 3, 3), qc)
			pim.resize(zr.size.x * 3, zr.size.y * 3, Image.INTERPOLATE_NEAREST); pim.save_png(PEEK + "/zone_%s_plan.png" % zb); print("ZONE ", zb, ": open floor ", open_n, " tiles")
			var ri := 0
			for rm in w.zone.rooms:
				var rc: Vector2i = rm.c; p.position = w._free_near(Vector2(rc.x * 16 + 8, rc.y * 16 + 12)); w._limits(); w._update_chunks(true); hud.visible = ri == 2; await wait(1.4); await shot("zone_%s_c%d_%s" % [zb, ri, String(rm.theme)]); ri += 1
			hud.visible = false
			for q in w.zone.pois:
				if q.kind in ["chest", "spring"]:
					p.position = w._free_near(Vector2(q.tx * 16 + 40, q.ty * 16 + 44)); w._limits(); w._update_chunks(true); await wait(1.3); await shot("zone_%s_%s" % [zb, String(q.kind)])
				if q.kind == "dgate":
					p.position = Vector2(q.tx * 16 + 8, q.ty * 16 + 34); w._limits(); w._update_chunks(true); hud.visible = true; await wait(1.0); await shot("zone_%s_gate" % zb); print("ZONE ", zb, ": gate prompt '", hud.prompt.text, "' shut ", q.shut, " blocked ", w.blocked(Vector2(q.tx * 16 + 8, q.ty * 16 + 8))); hud.visible = false
			G.state.poi["lead_" + zb] = 1; await wait(0.5)
			for q in w.zone.pois:
				if q.kind == "dboss": p.position = Vector2(q.tx * 16 + 8, q.ty * 16 + 60); w._limits(); w._update_chunks(true); await wait(2.2); await shot("zone_%s_boss" % zb); print("ZONE ", zb, ": boss ", w.boss != null and is_instance_valid(w.boss))
			for c in w.creatures:
				if is_instance_valid(c): c.queue_free()
			w.creatures.clear(); w.boss = null
		get_tree().quit(); return
	if only_has("walk"):                                                # the walk seen from the front and the back, frame by frame, and the figure behind a tree
		hud.visible = false; hud.toasts.visible = false
		hud.fly_to(G.state.start_biome); await wait(3.8); p.iframes = 0.0; G.state.time = DB.DAY_LEN * 0.45; w.weather = "clear"; w.weather_t = 9999.0; w.spawn_t = 9999.0
		for cc in w.creatures:
			if is_instance_valid(cc): cc.queue_free()
		w.creatures.clear(); await wait(0.5)
		var strip := func(name: String, n_f: int, gap: float):
			var sheet := Image.create(120 * n_f, 120, false, Image.FORMAT_RGBA8)
			for i_f in n_f:
				await wait(gap); await RenderingServer.frame_post_draw
				var img: Image = get_viewport().get_texture().get_image(); var c: Vector2 = p.get_global_transform_with_canvas().origin; var k := int(round(float(img.get_width()) / 640.0))
				var part := img.get_region(Rect2i((int(c.x) - 30) * k, (int(c.y) - 48) * k, 60 * k, 60 * k)); part.convert(Image.FORMAT_RGBA8); part.resize(120, 120, Image.INTERPOLATE_NEAREST); sheet.blit_rect(part, Rect2i(0, 0, 120, 120), Vector2i(120 * i_f, 0))
			sheet.save_png(PEEK + "/walk_%s.png" % name)
		for wp in ["sword", "greatsword", "dagger", "crossbow"]:
			G.state.player.weapon = wp; p.refresh_weapon()
			p.auto_aim = Vector2.DOWN; await wait(0.4); await strip.call(wp + "_front_idle", 2, 0.3)
			Input.action_press("move_down"); await strip.call(wp + "_front_walk", 10, 0.05); Input.action_release("move_down")
			p.auto_aim = Vector2.UP; Input.action_press("move_up"); await strip.call(wp + "_back_walk", 10, 0.05); Input.action_release("move_up"); await wait(0.2)
		G.state.player.weapon = "sword"; p.refresh_weapon(); p.auto_aim = Vector2.DOWN
		var tr = null
		for e in w.ents.get_children():
			if e is Sprite2D and e.texture != null and e.texture.get_height() >= 40 and e.position.distance_to(p.position) < 900.0 and (tr == null or e.position.distance_to(p.position) < tr.position.distance_to(p.position)): tr = e
		if tr != null:
			print("WALK tree at ", tr.position, " tex ", tr.texture.get_size(), " z ", tr.z_index)
			for off in [Vector2(-6, -6), Vector2(6, -4), Vector2(0, -10)]:
				p.position = tr.position + off; p.auto_aim = Vector2.DOWN; await wait(0.4)
				await RenderingServer.frame_post_draw
				var img2: Image = get_viewport().get_texture().get_image(); var c2: Vector2 = p.get_global_transform_with_canvas().origin; var k2 := int(round(float(img2.get_width()) / 640.0))
				img2.get_region(Rect2i((int(c2.x) - 50) * k2, (int(c2.y) - 80) * k2, 100 * k2, 100 * k2)).save_png(PEEK + "/walk_tree_%d_%d.png" % [int(off.x), int(off.y)])
		get_tree().quit(); return
	if want("hero"):                                                    # the player close up: every weapon, at rest, walking, mid-swing, guarding
		hud.visible = false; hud.toasts.visible = false
		var grab := func(name: String):
			await RenderingServer.frame_post_draw
			var img: Image = get_viewport().get_texture().get_image(); var c: Vector2 = p.get_global_transform_with_canvas().origin
			var k := int(round(float(img.get_width()) / 640.0)); img.get_region(Rect2i((int(c.x) - 30) * 1, (int(c.y) - 48) * 1, 60, 60) if k == 1 else Rect2i((int(c.x) - 30) * k, (int(c.y) - 48) * k, 60 * k, 60 * k)).save_png(PEEK + "/hero_%s.png" % name)
		G.state.player.weapon = "sword"; p.refresh_weapon(); p.auto_aim = Vector2.RIGHT; await wait(1.6); await grab.call("shop_idle")
		Input.action_press("move_right"); await wait(0.35); await grab.call("shop_walk"); Input.action_release("move_right"); p.auto_aim = Vector2.DOWN; await wait(1.5); await grab.call("shop_front")
		hud.fly_to(G.state.start_biome); await wait(3.8); p.position += Vector2(0, 120); p.iframes = 0.0; G.state.time = DB.DAY_LEN * 3.45; w.weather = "clear"; w.weather_t = 9999.0; await wait(1.0)
		for wp in ["sword", "greatsword", "dagger", "crossbow"]:
			G.state.player.weapon = wp; p.refresh_weapon(); p.mana = 50.0
			var gt: int = {"sword": 0, "greatsword": 2, "dagger": 4, "crossbow": 6}[wp]; G.state.player["gear"] = []; G.state.player["equip"] = {}
			if gt > 0:
				for sl in ["head", "body", "hands", "feet"]: G.state.player.gear.append("%s_%d" % [sl, gt]); G.equip("%s_%d" % [sl, gt])
			w.spawn_t = 9999.0
			for cc in w.creatures:
				if is_instance_valid(cc): cc.queue_free()
			w.creatures.clear()
			for pair in [["r", Vector2.RIGHT], ["d", Vector2(0.2, 1).normalized()], ["u", Vector2(0.2, -1).normalized()], ["l", Vector2.LEFT]]:
				p.auto_aim = pair[1]; await wait(0.3); await grab.call("%s_idle_%s" % [wp, pair[0]])
			p.auto_aim = Vector2.RIGHT; Input.action_press("move_right"); await wait(0.33); await grab.call("%s_walk" % wp); Input.action_release("move_right"); await wait(0.2)
			Engine.time_scale = 0.12
			Input.action_press("attack"); await wait(0.1); Input.action_release("attack")
			for k in 4: await wait([0.25, 0.55, 0.8, 1.2][k]); await grab.call("%s_atk%d" % [wp, k])
			Engine.time_scale = 1.0; await wait(0.9)
			Input.action_press("special"); await wait(0.45); await grab.call("%s_special" % wp); Input.action_release("special"); await wait(0.6)
		p.auto_aim = Vector2.ZERO; hud.visible = true; hud.toasts.visible = true; w.leave(); w.enter_shop(); await wait(0.5)
		G.state.hall_level = 3; w.rebuild_shop(); G.state.gold = 99999; G.state.player.level = 11
		for k in DB.ITEM_ORDER: G.state.items[k] = 3000
		G.state.items["moonsilver"] = 0; G.state.items["starglass"] = 0; var bk2: Rect2i = w.back_rect(); var put := false
		for y in range(bk2.position.y + 1, bk2.end.y - 3):
			for x in range(bk2.position.x + 1, bk2.end.x - 3):
				if not put and w.town.can_place("armour_stand", Vector2i(x, y)) == "": w.town.place_at("armour_stand", Vector2i(x, y)); put = true
		G.state.player["gear"] = ["body_1", "body_2", "head_2"]; G.state.player["equip"] = {"body": "body_2", "head": "head_2"}; G.recalc()
		for b in G.state.buildings:
			if b.type == "armour_stand": hud.open_building(b); await wait(0.5); await shot("gear_window"); hud.window.gear_slot = "charm"; hud.window.rebuild(); await wait(0.3); await shot("gear_charm"); hud.close_window()
	if only_has("shopfront90"):                                         # 0.90.0: the shop floor at three sizes, by day and by night, with customers in; then the street front
		hud.toasts.visible = false; G.state.gold = 999999
		for k in DB.ITEM_ORDER: G.state.items[k] = 5000
		for i in 24: G.make_card(G.make_inst(["meadow_hopper", "thistle_boar", "burrow_fox"][i % 3], 1 + i % 5, 1.0)); G.state.cards[-1].stall = true
		G.state["shop_open"] = true; G.gap_scale = 0.03
		for lv in [1, 3, 6]:
			G.state.hall_level = lv; w.town.refresh_facade(); w.enter_shop(true)
			var fr: Rect2i = w.shop_rect()
			for it in [["market_stall", 2, 4], ["market_stall", fr.size.x - 6, 4], ["bargain_bin", 3, fr.size.y - 4], ["market_stall", fr.size.x - 7, fr.size.y - 5]]: w.town.place_at(it[0], fr.position + Vector2i(it[1], it[2]))
			p.position = Vector2((fr.position.x + fr.size.x / 2.0 + 3.0) * 16.0, (fr.position.y + fr.size.y - 4) * 16.0); w._limits()
			G.state.time = floorf(float(G.state.time) / DB.DAY_LEN) * DB.DAY_LEN + DB.DAY_LEN * 0.45; w.town.cust_t = 0.0
			for i in 16:
				if i % 3 == 0: w.town.cust_t = 0.0
				await wait(0.5)
			await shot("shopfront90_lv%d_day" % lv)
			G.state.time = floorf(float(G.state.time) / DB.DAY_LEN) * DB.DAY_LEN + DB.DAY_LEN * 21.2 / 24.0; await wait(1.5); await shot("shopfront90_lv%d_night" % lv)
			hud.visible = false; await wait(0.2); await shot("shopfront90_lv%d_night_clean" % lv); hud.visible = true
			G.state.time = floorf(float(G.state.time) / DB.DAY_LEN) * DB.DAY_LEN + DB.DAY_LEN * 0.45; await wait(0.3)
			hud.visible = false; await wait(1.2); await shot("shopfront90_lv%d_day_clean" % lv); hud.visible = true
		G.state.hall_level = 3; w.town.refresh_facade(); await wait(0.4); var fr3: Rect2i = w.shop_rect()
		p.position = Vector2((w.back_rect().position.x + 10) * 16.0, (w.back_rect().position.y + 5) * 16.0); w._limits(); await wait(0.8); await shot("shopfront90_back")
		p.position = Vector2((fr3.position.x + fr3.size.x / 2.0) * 16.0, (fr3.end.y - 0.3) * 16.0); w._limits(); await wait(0.8); await shot("shopfront90_door")
		w.town.start_placing("market_stall"); get_viewport().warp_mouse(Vector2(900, 300)); await wait(0.5); await shot("shopfront90_build"); w.town.stop_placing()
		G.state.time = floorf(float(G.state.time) / DB.DAY_LEN) * DB.DAY_LEN + DB.DAY_LEN * 18.3 / 24.0; await wait(1.5); hud.visible = false; await wait(0.2); await shot("shopfront90_dusk"); hud.visible = true
		G.state.time = floorf(float(G.state.time) / DB.DAY_LEN) * DB.DAY_LEN + DB.DAY_LEN * 7.2 / 24.0; await wait(1.5); hud.visible = false; await wait(0.2); await shot("shopfront90_morning"); hud.visible = true
		w.use_stairs(); await wait(0.8); await shot("shopfront90_upstairs"); w.use_stairs(); await wait(0.5)
		for th in w.town.things:
			if str(th.get("poi", "")) == "shop:exit": th.cb.call(); break
		await wait(0.8); p.position = w.shop_door() + Vector2(0, 40); await wait(0.8); await shot("shopfront90_street")
		G.state.time = floorf(float(G.state.time) / DB.DAY_LEN) * DB.DAY_LEN + DB.DAY_LEN * 21.2 / 24.0; await wait(1.5); await shot("shopfront90_street_night")
		G.state.hall_level = 6; w.town.refresh_facade(); G.state.time = floorf(float(G.state.time) / DB.DAY_LEN) * DB.DAY_LEN + DB.DAY_LEN * 0.45; await wait(1.5); await shot("shopfront90_street_lv6")
		get_tree().quit(); return
	if only_has("signs98"):                                             # 0.98.0: the shop's signs: the doors and the hatch, the Finished Cards bin, and OPEN and CLOSED in the window
		hud.toasts.visible = false; G.state.gold = 999999
		for i in 4: G.make_card(G.make_inst(["meadow_hopper", "thistle_boar", "burrow_fox"][i % 3], 1 + i, 1.0)); G.state.cards[-1]["fresh"] = true
		G.state.time = floorf(float(G.state.time) / DB.DAY_LEN) * DB.DAY_LEN + DB.DAY_LEN * 0.45
		for lv in [1, 3, 6]:
			G.state.hall_level = lv; w.town.refresh_facade(); w.enter_shop(true); await wait(0.3)
			var fr: Rect2i = w.shop_rect(); var bk: Rect2i = w.back_rect()
			p.position = Vector2((fr.position.x + fr.size.x / 2.0) * 16.0, (fr.position.y + 3) * 16.0); w._limits(); await wait(0.8); hud.visible = false; await wait(0.2); await shot("signs98_lv%d_wall" % lv); hud.visible = true
			var cb: Vector2i = w.card_bin(); p.position = Vector2((cb.x - 3) * 16.0, (bk.position.y + 4) * 16.0); w._limits(); await wait(0.8); hud.visible = false; await wait(0.2); await shot("signs98_lv%d_bin" % lv); hud.visible = true
			if w.has_loft(): var ld: Vector2i = w.loft_door(); p.position = Vector2(ld.x * 16.0, (bk.position.y + 4) * 16.0); w._limits(); await wait(0.8); hud.visible = false; await wait(0.2); await shot("signs98_lv%d_loft" % lv); hud.visible = true
		G.state.hall_level = 3; w.town.refresh_facade(); await wait(0.4); var fr3: Rect2i = w.shop_rect()
		for open in [false, true]:
			G.state["shop_open"] = open; p.position = Vector2((fr3.position.x + fr3.size.x / 2.0 - 3.0) * 16.0, (fr3.end.y - 3) * 16.0); w._limits(); await wait(0.8)
			hud.visible = false; await wait(0.2); await shot("signs98_window_%s" % ("open" if open else "closed")); hud.visible = true
		G.state["loft"] = true; G.state.hall_level = 6; w.town.refresh_facade(); w.enter_shop(true); await wait(0.4)
		var ld6: Vector2i = w.loft_door(); p.position = Vector2(ld6.x * 16.0, (w.back_rect().position.y + 4) * 16.0); w._limits(); await wait(0.8); hud.visible = false; await wait(0.2); await shot("signs98_loft"); hud.visible = true
		var cb6: Vector2i = w.card_bin(); p.position = Vector2((cb6.x - 3) * 16.0, (w.back_rect().position.y + 4) * 16.0); w._limits(); await wait(0.8); hud.visible = false; await wait(0.2); await shot("signs98_loft_bin"); hud.visible = true
		w.use_stairs(); await wait(0.8); var us: Vector2i = w.up_stair(); p.position = Vector2(us.x * 16.0, (us.y + 3) * 16.0); w._limits(); await wait(0.8); hud.visible = false; await wait(0.2); await shot("signs98_upstairs"); hud.visible = true; w.use_stairs(); await wait(0.5)
		for th in w.town.things:
			if str(th.get("poi", "")) == "shop:exit": th.cb.call(); break
		await wait(0.8)
		for hid in w.houses().slice(0, 3):
			w.leave(); await wait(0.3); w.enter_house(hid, w.player.position); await wait(1.2); hud.close_window(false)
			var rr: Rect2i = w.house_rect(hid); w.player.position = Vector2((rr.position.x + rr.size.x / 2.0) * 16.0, (rr.position.y + rr.size.y - 2.5) * 16.0); w.cam.reset_smoothing(); await wait(1.0); hud.visible = false; await wait(0.2); await shot("signs98_house_" + hid); hud.visible = true
		get_tree().quit(); return
	if only_has("serve"):                                               # the counter: the sign, a customer waiting with a card, and the sale
		for i in 3: G.make_card(G.make_inst(["meadow_hopper", "thistle_boar", "burrow_fox"][i], 1 + i, 1.0)); G.state.cards[-1].stall = true
		if not G.state.get("shop_open", false): w.town.flip_sign()
		w.town.cust_t = 0.1; p.position = w.town.till() + Vector2(-30, -20)
		for i in 80:
			if not w.town.queue.is_empty() and w.town.queue[0].get("ready", false): break
			if i % 12 == 0: w.town.cust_t = 0.1
			await wait(0.5)
		p.position = w.town.till() + Vector2(0, -20); p.auto_aim = Vector2.DOWN; await wait(0.6); await shot("serve_wait")
		hud.open(SaleWindow.new(hud, w.town, w.town.queue[0])); await wait(0.5); await shot("serve_sale")
		w.town.serve(w.town.queue[0], int(w.town.queue[0].price), true); await wait(0.35); await shot("serve_sold"); hud.close_window()
		G.state.gold = 5000; G.hire(); await wait(1.0); hud.open_building(G.state.buildings.filter(func(b): return b.type == "town_hall")[0]); await wait(0.5); await shot("serve_hall"); hud.close_window()
	if only_has("audit"):                                               # every creature in every staging, picture only: one sheet per staging, and a list of any that frame badly
		var kinds: Array = CardArt.KINDS; var ids := []
		for sid in DB.species:
			if not DB.species[sid].get("enemy", false): ids.append(sid)
		var vp := SubViewport.new(); vp.size = Vector2i(12 * 128, 10 * 104); vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS; vp.transparent_bg = false; add_child(vp)
		var sheet := AuditSheet.new(); sheet.size = Vector2(vp.size); vp.add_child(sheet); var bad := 0
		for ki in kinds.size():
			sheet.cards = []
			for i in ids.size(): sheet.cards.append({"uid": 5000 + i, "art": i * 37 + ki * 101 + 3, "sp": ids[i], "v": (i + ki) % 5, "shot": kinds[ki], "mods": [], "lvl": 1})
			sheet.queue_redraw(); await RenderingServer.frame_post_draw; await RenderingServer.frame_post_draw
			vp.get_texture().get_image().save_png(PEEK + "/audit_%s.png" % kinds[ki])
		for sid in ids:
			for kind in kinds:
				for v in 5:
					for art in 2:
						var why := CardArt.fault({"uid": 1, "art": art * 3 + 1, "sp": sid, "v": v, "shot": kind}, Rect2(6, 24, 124, 100))
						if why != "": bad += 1; print("AUDIT ", sid, " ", kind, " v", v, " flip", art, ": ", why)
		print("AUDIT DONE, ", ids.size(), " creatures x ", kinds.size(), " stagings, badly framed: ", bad); vp.queue_free()
	if want("cards"):                                                   # full-size cards, four to a sheet: every rarity, many stagings
		var cl := CanvasLayer.new(); cl.layer = 60; add_child(cl); var dark := ColorRect.new(); dark.color = Color("2a2430"); dark.set_anchors_preset(Control.PRESET_FULL_RECT); cl.add_child(dark)
		var list := [["meadow_hopper", 0], ["thistle_boar", 0], ["clover_stag", 1], ["burrow_fox", 1], ["pasture_ram", 2], ["meadow_hopper", 2], ["clover_stag", 3], ["thistle_boar", 4]]
		for bi in ["forest", "volcanic", "crystal", "tundra", "coast", "fungal", "desert", "barrens"]:
			var ids: Array = DB.by_biome[bi]; list.append([ids[0], list.size() % 5]); list.append([ids[ids.size() - 1], (list.size() + 2) % 5])
		for page in 6:
			var made := []
			for i in 4:
				var e: Array = list[(page * 4 + i) % list.size()]
				var c := {"uid": 1000 + page * 4 + i, "art": page * 37 + i * 11 + 5, "sp": e[0], "v": e[1], "mods": [] if i % 2 == 0 else [DB.MODS.keys()[(page + i) % DB.MODS.size()]], "lvl": 3 + page, "grade": "essence", "gen": 0, "stall": false, "show": false, "bond": 0, "bonus": 1.0, "mint": i == 1}
				if page == 4 and i == 1: c["finish"] = "holo"; c["slab"] = 9
				if page == 4 and i == 2: c["finish"] = "holo"
				var cv := CardView.new(); cv.position = Vector2(22 + i * 152, 60); cl.add_child(cv); cv.show_card(c); made.append(cv)
				if page == 5 and i == 3: cv.face_down = true
			await wait(0.5); await shot("cards_%d" % page)
			for cv in made: cv.queue_free()
		cl.queue_free()
	if want("world"):
		hud.fly_to(G.state.start_biome); await wait(3.8)
		await shot("world_start")
		p.position += Vector2(0, 150); await wait(0.5)
		p.iframes = 999.0
		var b0: String = G.state.start_biome; var f1 = w.spawn_creature({"sp": DB.foes_by_biome[b0][0], "v": 0, "mods": [], "lvl": 1}, p.position + Vector2(70, -6)); var f2 = w.spawn_creature({"sp": DB.foes_by_biome[b0][1], "v": 0, "mods": [], "lvl": 2}, p.position + Vector2(-80, 24))
		var f3 = w.spawn_creature({"sp": DB.foes_by_biome[b0][0], "v": 0, "mods": [], "lvl": 1}, p.position + Vector2(150, 60)); var prey = w.spawn_creature({"sp": "meadow_hopper", "v": 1, "mods": [], "lvl": 1}, p.position + Vector2(180, 70)); f3.fed = 1
		await wait(1.2); await shot("world_foes")
		f1.position = p.position + Vector2(26, 0); f1.take_hit(9999.0, Vector2.ZERO, false); await wait(0.25); await shot("world_essence_drop"); await wait(1.5)
		for x in [f2, f3, prey]:
			if is_instance_valid(x): x.queue_free()
	if want("pack"):
		G.state.packs.clear(); G.state.items["blank_card"] = 20
		for i in 5: G.add_essence(G.state.start_biome, 2); G.deposit_essence()
		G.add_essence("crystal", 4); G.deposit_essence(); G.add_essence("tundra", 1); G.deposit_essence(); G.add_essence("tundra", 1); G.deposit_essence()
		w.enter_shop(); w.town.place_at("card_press", w.back_rect().position + Vector2i(1, 1)); await wait(0.3)
		for b in G.state.buildings:
			if b.type == "card_press": hud.open_building(b); await wait(0.5); await shot("pack_press"); hud.close_window()
		hud.open_menu("Essence"); await wait(0.4); await shot("pack_menu"); hud.close_window()
		var got := Kit.cards(G.state.start_biome, 2, 5); got[4].v = 3
		hud.open(PackReveal.new(hud, got, G.state.start_biome, 2)); await wait(0.6); await shot("pack_sealed")
		hud.window._advance(); await wait(0.33); await shot("pack_tear"); await wait(0.16); await shot("pack_take"); await wait(1.2); await shot("pack_dealt")
		hud.window._advance(); await wait(0.35); hud.window._advance(); await wait(0.35); await shot("pack_two")
		for i in 4: hud.window._advance(); await wait(0.3)
		await wait(0.2); await shot("pack_last"); await wait(1.0); await shot("pack_done"); hud.close_window()
	if want("blimp"):
		hud.open_blimp(); await wait(0.4); await shot("blimp"); hud.window.sel = "volcanic"; hud.window.rebuild(); await wait(0.3); await shot("blimp_sel"); hud.close_window()
		hud.fly_to("arena"); await wait(1.0); await shot("flight"); await wait(2.6); await shot("arena_isle")
		hud.open_tournament(); await wait(0.3); await shot("tournament"); hud.close_window()
		hud.open_menu("Map"); await wait(0.4); await shot("map_arena"); hud.close_window()
		hud.fly_to("forest"); await wait(3.6); await shot("forest_isle"); hud.open_menu("Map"); await wait(0.4); await shot("map_forest"); hud.close_window()
		hud.fly_to("home"); await wait(3.6)
	if want("continent") and OS.get_cmdline_user_args().has("--only=continent"):      # the open world: its chart, and what stands at its joints
		var wc = hud.world; hud.close_window(); if not wc.zone.is_empty(): wc.leave()
		wc.map_tex.get_image().save_png(PEEK + "/continent_chart.png")
		var zl := "meadow"
		for a2 in OS.get_cmdline_user_args():
			if a2.begins_with("--zone="): zl = a2.split("=")[1]
		for zn in zl.split(","): wc.isle_map(zn).get_image().save_png(PEEK + "/chart_%s.png" % zn)
		var go := func(t: Vector2, nm: String):
			wc.player.position = wc._free_near(t * 16.0); wc.player.iframes = 99999.0; wc._limits(); wc._update_chunks(true); wc.cam.reset_smoothing(); await wait(0.9)
			for c in wc.creatures:
				if is_instance_valid(c): c.queue_free()
			wc.creatures.clear(); await wait(0.3); await shot(nm)
		var gt: Vector2i = wc.gate_tile()
		await go.call(Vector2(gt) + Vector2(0, 8), "cont_gate_inside"); await go.call(Vector2(gt) + Vector2(0, -6), "cont_gate_outside"); await go.call(Vector2(gt) + Vector2(0, 16), "cont_gate_street")
		await go.call(Vector2(wc.centers[wc.order[0]]), "cont_heart0")
		var p0: Vector2i = wc.pass_tile(0); await go.call(Vector2(p0) + Vector2(0, 7), "cont_pass0_south"); await go.call(Vector2(p0) + Vector2(40, 12), "cont_ridge0")
		wc.pass_open(0); await go.call(Vector2(p0) + Vector2(0, 5), "cont_pass0_open"); await go.call(Vector2(p0) + Vector2(0, -8), "cont_pass0_north")
		await go.call(Vector2(wc.stations[wc.order[1]]) + Vector2(2, 5), "cont_station1")
		await go.call(Vector2(60, wc.zone_y0(0) + 400), "cont_coast_w")
		hud.open_menu("Map"); await wait(0.5); await shot("cont_map_zone"); hud.close_window()
		get_tree().quit(); return
	if want("tour") and OS.get_cmdline_user_args().has("--only=tour"):      # stand at places in a zone, by its own coordinates: --zone=meadow --at=x:y,x:y,...
		var wt = hud.world; var zt := "meadow"; var spots := []
		for a2 in OS.get_cmdline_user_args():
			if a2.begins_with("--zone="): zt = a2.split("=")[1]
			if a2.begins_with("--at="):
				for q in a2.split("=")[1].split(","): spots.append(Vector2(float(q.split(":")[0]), float(q.split(":")[1])))
		hud.close_window(); if not wt.zone.is_empty(): wt.leave()
		var oy: int = wt.zone_y0(wt.order.find(zt)); hud.toasts.visible = false
		for sp in spots:
			wt.player.position = wt._free_near((sp + Vector2(0, oy)) * 16.0); wt.player.iframes = 99999.0; wt._limits(); wt._update_chunks(true); wt.cam.reset_smoothing(); await wait(1.0)
			await shot("tour_%s_%d_%d" % [zt, int(sp.x), int(sp.y)])
		get_tree().quit(); return
	if want("grotto") and OS.get_cmdline_user_args().has("--only=grotto"):      # the secret caves of some zones: each mouth from outside, then the ladder, the band's ground and the hoard: --zone=a,b
		var wg = hud.world; var zg := "meadow"
		for a2 in OS.get_cmdline_user_args():
			if a2.begins_with("--zone="): zg = a2.split("=")[1]
		hud.close_window(); if not wg.zone.is_empty(): wg.leave()
		hud.toasts.visible = false
		for q in wg.pois:
			if String(q.kind) != "cave" or not zg.split(",").has(String(q.biome)): continue
			var tag := "%s_%d" % [String(q.biome), int(q.slot)]
			wg.player.position = Vector2(int(q.tx) * 16 + 8, (int(q.ty) + 2) * 16 + 8); wg.player.iframes = 99999.0; wg._limits(); wg._update_chunks(true); wg.cam.reset_smoothing(); await wait(1.0); await shot("grotto_%s_mouth" % tag)
			wg.enter(q); wg.player.iframes = 99999.0; wg.cam.reset_smoothing(); await wait(1.0); await shot("grotto_%s_in" % tag)
			for x in wg.zone.pois:
				if String(x.kind) == "room" or (String(x.kind) == "chest" and int(x.cache) == 3):
					wg.player.position = wg._free_near(Vector2(int(x.tx) * 16 + 8, int(x.ty) * 16 + 12)); wg._limits(); wg._update_chunks(true); wg.cam.reset_smoothing(); await wait(1.2); await shot("grotto_%s_%s" % [tag, String(x.kind)])
			wg.leave(); await wait(0.3)
		get_tree().quit(); return
	if want("delve") and OS.get_cmdline_user_args().has("--only=delve"):      # inside a zone's dungeon: at the ladder, in the forecourt and in the first chamber: --zone=meadow
		var wd2 = hud.world; var zd := "meadow"
		for a2 in OS.get_cmdline_user_args():
			if a2.begins_with("--zone="): zd = a2.split("=")[1]
		hud.close_window(); if not wd2.zone.is_empty(): wd2.leave()
		hud.toasts.visible = false; var mo: Dictionary = wd2.mouth_of(zd)
		wd2.player.position = Vector2(int(mo.tx) * 16 + 8, (int(mo.ty) + 1) * 16 + 8); wd2._limits(); await wait(0.5); wd2.enter(mo); wd2.player.iframes = 99999.0; wd2.cam.reset_smoothing(); await wait(1.2); await shot("delve_%s_in" % zd)
		var stops: Array = [wd2.zone.rooms[0].c, wd2.zone.rooms[2].c, wd2.zone.rooms[4].c]
		for i in stops.size():
			wd2.player.position = wd2._free_near(Vector2(stops[i].x * 16 + 8, stops[i].y * 16 + 8)); wd2._limits(); wd2._update_chunks(true); wd2.cam.reset_smoothing(); await wait(1.5); await shot("delve_%s_%d" % [zd, i])
		get_tree().quit(); return
	if want("zonechart") and OS.get_cmdline_user_args().has("--only=zonechart"):      # a zone as its builder needs to see it: the chart three times life size, everything set down on it marked, and a grid to read places off
		var wz = hud.world; var zl2 := "meadow"
		for a2 in OS.get_cmdline_user_args():
			if a2.begins_with("--zone="): zl2 = a2.split("=")[1]
		for zn in zl2.split(","):
			var r: Rect2i = wz.isle_rect(zn); var K := 3; var im: Image = wz.isle_map(zn).get_image(); im.convert(Image.FORMAT_RGB8); im.resize(im.get_width() * K, im.get_height() * K, Image.INTERPOLATE_NEAREST)
			var px := func(tx: int, ty: int) -> Vector2i: return Vector2i((tx - r.position.x) * K / 4, (ty - r.position.y) * K / 4)
			var dot := func(tx: int, ty: int, c: Color, sz: int):
				var q: Vector2i = px.call(tx, ty)
				for dy in range(-sz / 2, sz - sz / 2):
					for dx in range(-sz / 2, sz - sz / 2):
						if q.x + dx >= 0 and q.y + dy >= 0 and q.x + dx < im.get_width() and q.y + dy < im.get_height(): im.set_pixel(q.x + dx, q.y + dy, c)
			var counts := {}
			for i in wz.placed:
				var tx := int(i) % World.N; var ty := int(i) / World.N
				if not r.has_point(Vector2i(tx, ty)): continue
				var id := String(wz.placed[i]); counts[id] = int(counts.get(id, 0)) + 1
				if id.begins_with("lm_"): dot.call(tx, ty, Color("ff3030"), 5)
				elif id.begins_with("tree_"): dot.call(tx, ty, Color("143c1c"), 2)
				elif id.begins_with("rock_") or id in ["cairn", "menhir0", "menhir1", "standing_stone"]: dot.call(tx, ty, Color("808088"), 2)
				elif id.begins_with("pig_") or id == "bush_berry": dot.call(tx, ty, Color("ff40ff"), 2)
				elif id.begins_with("tent_") or id == "spikes": dot.call(tx, ty, Color("7a4a20"), 2)
				elif id in ["hay_bale", "pumpkin", "scarecrow_post"]: dot.call(tx, ty, Color("ffe060"), 2)
				else: dot.call(tx, ty, Color("f0f0f0"), 1)
			var marks := {"mouth": Color("000000"), "chest": Color("ffd020"), "spring": Color("40f0f0"), "statue": Color("ffffff"), "den": Color("ff8020"), "pass": Color("ff0000"), "station": Color("ff9040"), "rare": Color("b040ff"), "cache": Color("fff080"), "grotto": Color("503020"), "sight": Color("a0a0ff"), "hold": Color("a02020")}
			var names := []
			for q in wz.pois:
				if not r.has_point(Vector2i(int(q.tx), int(q.ty))): continue
				dot.call(int(q.tx), int(q.ty), Color("201018"), 7); dot.call(int(q.tx), int(q.ty), marks.get(String(q.kind), Color("ff00ff")), 5)
				if q.has("name"): names.append("%s %s (%d,%d)" % [q.kind, q.name, int(q.tx) - r.position.x, int(q.ty) - r.position.y - 20])
			for g in range(0, r.size.x, 100):                              # a line every hundred tiles, counted from the zone's own corner
				for yy in im.get_height():
					if yy % 4 < 2: im.set_pixel(g * K / 4, yy, Color(1, 1, 1, 1).lerp(im.get_pixel(g * K / 4, yy), 0.55))
			for g in range(0, r.size.y, 100):
				var gy := (g + 20) * K / 4
				if gy >= im.get_height(): continue
				for xx in im.get_width():
					if xx % 4 < 2: im.set_pixel(xx, gy, Color(1, 1, 1, 1).lerp(im.get_pixel(xx, gy), 0.55))
			im.save_png(PEEK + "/zonechart_%s.png" % zn); print("ZONECHART ", zn, " ", im.get_size(), " props ", counts); print("ZONECHART places: ", "; ".join(names))
		get_tree().quit(); return
	if want("mapleg"):                                                  # the Map page on an island, everything on it found
		var wm = hud.world; hud.close_window(); if not wm.zone.is_empty(): wm.leave()
		wm.arrive("meadow"); wm.player.position = (Vector2(wm.centers["meadow"]) + Vector2(0.5, 14.0)) * DB.TILE; wm._limits(); await wait(0.6)
		for q in wm.pois: G.state.poi["f%d" % q.id] = 1
		hud.open_menu("Map"); await wait(0.5); await shot("map_meadow_legend"); hud.close_window()
	if want("cards"):
		hud.open_menu("Cards"); await wait(0.3); hud.window.sel_card = int(G.state.cards[2].uid); hud.window.rebuild(); await wait(0.3); await shot("cards"); hud.window.sel_card = int(G.state.cards[5].uid); hud.window.rebuild(); await wait(0.3); await shot("cards2"); hud.close_window()
	if only_has("v150"):                                                # 1.5.0: one land, crossings, three stations a zone, sending staff, chance finishes, paper by yield
		var w5 = hud.world; hud.close_window(false)
		if not w5.zone.is_empty(): w5.leave()
		G.state.player.level = 30; G.state.time = DB.DAY_LEN * 0.45
		for kb in G.CROSSINGS:                                            # each barrier where the road meets it, with what it says
			var pt: Vector2i = w5.pass_tile(kb); var by: float = w5.ridge_y(kb, float(pt.x)) + w5.barrier_half(kb, float(pt.x)) + 2.0
			w5.player.position = Vector2(pt.x * 16 + 8, by * 16 + 8); w5._limits(); w5._update_chunks(true); w5.cam.reset_smoothing(); await wait(0.8); w5._poi_tick(); await wait(0.4)
			await shot("v150_barrier_%d" % kb)
		G.state["routes"] = DB.ZONE_ORDER.duplicate(); rich_bag()
		for kb in G.CROSSINGS: G.craft_crossing(kb)
		for kb in G.CROSSINGS:
			var pt2: Vector2i = w5.pass_tile(kb); var by2: float = w5.ridge_y(kb, float(pt2.x)) + w5.barrier_half(kb, float(pt2.x)) + 2.0
			w5.player.position = Vector2(pt2.x * 16 + 8, by2 * 16 + 8); w5._limits(); w5._update_chunks(true); w5.cam.reset_smoothing(); await wait(0.6); w5._poi_tick(); await wait(0.3); await shot("v150_barrier_%d_kit" % kb)
			w5._use_barrier(kb, pt2.x); await wait(0.8); w5.player.position += Vector2(0, -8 * 16); await wait(0.6); await shot("v150_barrier_%d_built" % kb)
		for b5 in DB.ZONE_ORDER: G.find_station(String(b5), 0); G.find_station(String(b5), 1)
		w5.arrive("forest", 1); await wait(0.8); await shot("v150_station_west")
		hud.open_blimp(); await wait(0.4); hud.window.sel = "coast"; hud.window.sel_si = -1; hud.window.rebuild(); await wait(0.4); await shot("v150_blimp"); _size("blimp", hud.window); hud.close_window(false)
		hud.open_menu("Map"); await wait(0.6); await shot("v150_map"); hud.close_window(false)
		w5.arrive("home"); w5.enter_shop(false); await wait(0.4)
		var ct = null; var vat = null; var cut = null
		for b5 in G.state.buildings:
			if String(b5.type) == "craft_table": ct = b5
			if String(b5.type) == "paper_mill": vat = b5
			if String(b5.type) == "card_cutter": cut = b5
		if ct != null: BuildingWindow.craft_tab = "tools"; hud.open_building(ct); await wait(0.5); await shot("v150_craft_tools"); _size("craft tools", hud.window); hud.close_window(false)
		if G.state.crew.size() < 3: G.add_hands(3 - G.state.crew.size())
		G.state.crew[0]["post"] = "counter"; G.state.crew[1]["post"] = "line"; G.assign_workers()
		var desk = null
		for b5 in G.state.buildings:
			if G.needs_hand(b5): desk = b5; break
		if desk == null: desk = cut
		if desk != null:
			hud.open_building(desk); await wait(0.5); await shot("v150_station_worker"); hud.close_window(false)
			hud.open(AssignWindow.new(hud, desk)); await wait(0.4); await shot("v150_assign"); _size("assign", hud.window); hud.close_window(false)
			G.send_to(G.state.crew[0], str(int(desk.uid))); hud.open_building(desk); await wait(0.4); await shot("v150_station_sent"); hud.close_window(false)
		if vat != null: hud.open(WorkWindow.new(hud, vat, Jobs.for_station(vat))); await wait(0.6); await shot("v150_paper_ticket"); hud.close_window(false)
		if cut != null: hud.open_building(cut); await wait(0.5); await shot("v150_cutter"); hud.close_window(false)
		G.finish_force = "holo"; G.state.packs = [{"b": "meadow", "g": 3}, {"b": "meadow", "g": 3}]; var rv: Array = Kit.cards("meadow", 3, 2)
		G.finish_force = "holo"; G.state.packs = [{"b": "meadow", "g": 3}, {"b": "meadow", "g": 3}]; rv += Kit.cards("meadow", 3, 2); G.finish_force = ""
		G.state.packs = [{"b": "meadow", "g": 3}]; rv += Kit.cards("meadow", 3, 1)
		hud.open(PackReveal.new(hud, rv, "meadow", 3, null)); await wait(1.0); hud.window._advance()
		for bt5 in hud.window.find_children("*", "Button", true, false):
			if String(bt5.text) == "Reveal all": bt5.pressed.emit()
		await wait(8.0); await shot("v150_reveal"); hud.close_window(false)
		if ct != null: BuildingWindow.craft_tab = "cross"; hud.open_building(ct); await wait(0.5); await shot("v150_craft_cross"); _size("craft crossings", hud.window); hud.close_window(false)
	if want("b140"):                                                 # 1.4.0: cards changed by the balance pass, read full size in the hand
		var rb := RingWindow.new(hud, TradeWindow.town_match("meadow")); hud.open(rb); await wait(1.8)
		for _w in 40:
			if rb.phase == "you": break
			await wait(0.2)
		var sets := [["take_wing", "vampiric", "provoke", "disarm"], ["kindle", "feast", "earthquake", "scavenge"], ["whet", "fury", "thorn_mail", "lifeline"]]
		for si in sets.size():
			rb.s.hand[0] = (sets[si] as Array).map(func(id): return Ring.spell_card(String(id))); rb._sync()
			for hi in 4: rb.hover_card = hi; await wait(0.35); await shot("b140_%d_%d" % [si, hi])
		hud.close_window(false); await wait(0.2)
	if want("ringfx"):                                               # 1.2.1: cards being played and striking, caught mid-air
		var rf := RingWindow.new(hud, TradeWindow.town_match("meadow")); hud.open(rf); await wait(1.8)
		for _w in 40:
			if rf.phase == "you": break
			await wait(0.2)
		for l in [1, 0, 2]:
			for i in rf.s.hand[0].size():
				if not Ring.is_spell(rf.s.hand[0][i]) and Ring.can_summon(rf.s, 0, i, l) == "":
					rf._commit(i, [0, l]); await wait(0.16); await shot("ringfx_fly%d" % l); await wait(0.2); await shot("ringfx_land%d" % l); await wait(0.8); break
		await shot("ringfx_board"); rf.fight_hover = true; await wait(0.2); await shot("ringfx_order"); rf.fight_hover = false
		rf._fight()
		for k in 12: await wait(0.17); await shot("ringfx_fight%d" % k)
		for _w in 60:
			if rf.phase == "you": break
			await wait(0.2)

		for sk in Ring.SPELLS:
			if String(Ring.SPELLS[sk].on) == "foe" and String(Ring.SPELLS[sk].kind) == "spell": rf.s.hand[0].append({"spell": String(sk)}); break
		rf._sync(); await wait(0.5)
		for i in rf.s.hand[0].size():
			if Ring.is_spell(rf.s.hand[0][i]) and rf.phase == "you":
				var tg: Array = Ring.targets(rf.s, 0, rf.s.hand[0][i])
				if tg.is_empty(): continue
				rf.s.spirit[0] = 10; rf._commit(i, tg[0]); await wait(0.3); await shot("ringfx_spell_a"); await wait(0.25); await shot("ringfx_spell_b"); await wait(0.2); await shot("ringfx_spell_c"); break
		rf.hover_card = 0; await wait(0.3); await shot("ringfx_hover")
		hud.close_window(false); await wait(0.2)
	if want("ring"):
		var rw := RingWindow.new(hud, TradeWindow.town_match("meadow")); hud.open(rw); await wait(1.6); await shot("ring_start")
		if OS.get_cmdline_user_args().has("--long"):                 # the longest names there are, four in the hand and then five
			var longest := []
			for id in DB.species: longest.append([-DB.fonts["Jersey10-Regular"].get_string_size(String(DB.species[id].name), HORIZONTAL_ALIGNMENT_LEFT, -1, 12).x, id])
			longest.sort(); var keep_hand: Array = rw.s.hand[0].duplicate(true)
			for n in [4, 5]:
				var hh := []
				for i in n: hh.append(G.make_inst(String(longest[i + (0 if n == 4 else 3)][1]), 1, 1.0))
				rw.s.hand[0] = hh; rw._sync(); await wait(0.4); await shot("ring_long%d" % n)
			rw.s.hand[0] = keep_hand; rw._sync()
		rw.sel_card = 0; await wait(0.3); await shot("ring_pick")
		for l in 3:
			for i in rw.s.hand[0].size():
				if Ring.can_summon(rw.s, 0, i, l) == "" and rw.s.units[0][l] == null: Ring.summon(rw.s, 0, i, l); break
		rw.sel_card = -1; rw._sync(); rw._forecast(); await wait(0.5); await shot("ring_placed")
		rw._fight(); await wait(1.3); await shot("ring_fight1"); await wait(0.5); await shot("ring_fight2"); await wait(3.0)
		for r in 3:
			if rw.phase != "you": await wait(1.5)
			for l in 3:
				for i in rw.s.hand[0].size():
					if Ring.can_summon(rw.s, 0, i, l) == "" and rw.s.units[0][l] == null: Ring.summon(rw.s, 0, i, l); break
			rw._sync(); rw._forecast(); rw._fight(); await wait(4.5)
		await shot("ring_later"); rw.help = true; await wait(0.2); await shot("ring_help"); rw.help = false
		var guard := 0
		while rw.phase != "over" and guard < 30:
			if rw.phase == "you": Ring.ai_turn(rw.s, 0, 1.0, rw.rng); rw._sync(); rw._fight()
			await wait(1.5); guard += 1
		await wait(1.0); await shot("ring_over"); hud.close_window()
	if want("stations"):
		for t in ["lumber_camp", "card_press", "forge"]:
			var bd := {"uid": G.uid(), "type": t, "tx": int(G.state.hall[0]) - 8 - n * 5, "ty": int(G.state.hall[1]) + 6, "lvl": 1}; n += 1; G.state.buildings.append(bd); w.town._add_node(bd)
			hud.open_building(bd); await wait(0.5)
			if t == "lumber_camp":
				G.state.items["wood"] = 20; await wait(0.2); await shot("st_lumber"); await wait(1.3); await shot("st_lumber_hit")
			elif t == "card_press":
				await shot("st_press")
			else: await shot("st_forge")
			hud.close_window()
	if want("combat"):
		DirAccess.make_dir_recursive_absolute(PEEK + "/c")
		for k in w.creatures.duplicate(): if is_instance_valid(k): k.queue_free()
		w.creatures.clear(); p.position += Vector2(0, 60); await wait(0.3)
		var foe = w.spawn_creature({"sp": "thistle_boar", "v": 0, "mods": [], "lvl": 3}, p.position + Vector2(34, 0)); foe.max_hp = 900.0; foe.hp = 900.0; foe.temper = "docile"
		p.auto_aim = Vector2.RIGHT; p.aim = Vector2.RIGHT; var fi := 0
		for swing in 3:
			p.aim = Vector2.RIGHT; p._begin_attack()
			for i in 12:
				await get_tree().physics_frame
				await RenderingServer.frame_post_draw
				var im: Image = get_viewport().get_texture().get_image(); var c0 := Vector2i(im.get_width() / 2 - 50, im.get_height() / 2 - 48)
				im.get_region(Rect2i(c0.x, c0.y, 130, 76)).save_png(PEEK + "/c/%02d.png" % fi); fi += 1
			if is_instance_valid(foe): foe.position = p.position + Vector2(34, 0)
	if want("restore88"):                                              # 0.88.0: restoring a worn card by hand, each step on two different cards, and the reveal
		if not w.in_shop(): w.enter_shop(false); await wait(0.4)
		G.state.items["gel"] = 20; G.state.items["paper"] = 20
		var tb_r := {"type": "restoration_table", "lvl": 1, "uid": -1}
		var picks_r := [[String(DB.by_biome["volcanic"][0]), 2, 5150], [String(DB.by_biome["coast"][1]), 0, 31337]]
		for k_r in picks_r.size():
			var pk: Array = picks_r[k_r]
			var c_r := {"uid": G.uid(), "sp": pk[0], "v": pk[1], "mods": [], "lvl": 1, "grade": "essence", "gen": 0, "stall": false, "show": false, "bond": 0, "bonus": 1.0, "mint": false, "art": pk[2], "worn": true}
			G.state.cards.append(c_r); var tag := "r88_%d" % k_r
			hud.open(WorkWindow.new(hud, tb_r, Jobs.restore(tb_r, c_r))); await wait(0.6); var g: WorkRestore = hud.window.game
			g.at(Vector2(300, 120)); await wait(0.05); await shot(tag + "_1_dusty")
			var a_r := g.to_bench(Vector2(-4, 60)); var b_r := g.to_bench(Vector2(g.CW + 4, 60)); g.down(a_r)
			for i in 20: g.at(a_r.lerp(b_r, float(i + 1) / 20.0))
			g.up(); var a2 := g.to_bench(Vector2(g.CW + 4, 80)); var b2 := g.to_bench(Vector2(40, 80)); g.down(a2)
			for i in 14: g.at(a2.lerp(b2, float(i + 1) / 14.0))
			g.pops.clear(); await wait(0.1); await shot(tag + "_1_wiping"); g.up(); g.auto(true); await wait(0.8)
			var r0: Dictionary = g.ridges[0]; var rp := g.to_bench(Vector2(70, float(r0.y))); g.at(rp + Vector2(0, -2)); g.pops.clear(); await wait(0.05); await shot(tag + "_2_bent")
			g.down(rp); g.at(rp + Vector2(0, g.PRESS_SPAN * float(r0.need) * 0.6)); await wait(0.05); await shot(tag + "_2_pressing")
			g.at(rp + Vector2(0, g.PRESS_SPAN * float(r0.need) * (1.0 if k_r == 0 else 1.5))); g.up(); await wait(0.15); await shot(tag + "_2_pressed")
			g.auto(true); g.pops.clear(); await wait(0.4)
			var t0: Dictionary = g.tears[0]; var pts: PackedVector2Array = t0.pts; g.at(g.CP + pts[0]); await wait(0.05); await shot(tag + "_3_tears"); g.down(g.CP + pts[0])
			for i in range(1, pts.size() / 2): g.at(g.CP + pts[i])
			await wait(0.05); await shot(tag + "_3_mending")
			for i in range(pts.size() / 2, pts.size()): g.at(g.CP + pts[i])
			g.up(); g.auto(true); g.pops.clear(); await wait(0.5)
			var s0: Dictionary = g._spot_now(); g.at(g.CP + (s0.p as Vector2) + Vector2(3, 2)); await wait(0.05); await shot(tag + "_4_inks")
			g.down(g.WELLS[int(s0.right) if k_r == 0 else (int(s0.right) + 1) % 4]); g.up(); g.at(g.CP + (s0.p as Vector2) + Vector2(1, 1)); await wait(0.05); await shot(tag + "_4_aim")
			g.down(g.CP + (s0.p as Vector2)); g.up(); await wait(0.3); await shot(tag + "_4_dabbed")
			g.auto(k_r == 0); g.at(Vector2(330, 300)); g.pops.clear(); var t_r := g.age
			while g.age - t_r < 0.55: await get_tree().process_frame
			await shot(tag + "_5_reveal")
			while not g.over: await get_tree().process_frame
			await wait(0.3); await shot(tag + "_6_result")
			hud.close_window(false); G.state.cards.erase(c_r); await wait(0.2)
	if want("night"):
		G.state.time = DB.DAY_LEN * (float(G.state.day - 1) + 0.96); await wait(1.2); await shot("night_town")
		p.position += Vector2(260, 120); await wait(1.0); await shot("night_wild")
		p.aim = Vector2(0, 1); p.auto_aim = Vector2(0, 1); await wait(0.3); await shot("night_front"); p.aim = Vector2(0, -1); p.auto_aim = Vector2(0, -1); await wait(0.3); await shot("night_back")
		G.state.time = DB.DAY_LEN * (float(G.state.day) + 0.4); p.auto_aim = Vector2.RIGHT; await wait(0.8)
	if want("xbow"):
		p.position += Vector2(-80, 40); await wait(0.3)
		for k in w.creatures.duplicate(): if is_instance_valid(k): k.queue_free()
		w.creatures.clear()
		var dm = w.spawn_creature({"sp": "elder_bear", "v": 0, "mods": [], "lvl": 3}, p.position + Vector2(34, 0)); await wait(0.1)
		G.state.player.owned.append("crossbow"); G.state.player.wlv["crossbow"] = 1; G.state.player.weapon = "crossbow"; p.refresh_weapon()
		for i in 8:
			dm.position = p.position + Vector2(30, 0); dm.state = Creature.S_STUN; dm.t = 3.0; dm.hp = dm.max_hp; p.iframes = 9.0
			p.auto_aim = Vector2.RIGHT; p.state = Player.MOVE; p.buffered = 0.2; var h0: float = dm.hp
			for f in 30:
				await get_tree().physics_frame
				var bolts := []
				for n in w.ents.get_children(): if n is Projectile: bolts.append(Vector2i(n.position - p.position))
				if f in [1, 3, 6] : print("XB try ", i, " f", f, " state ", p.state, " ammo ", p.ammo, " reload ", snappedf(p.reload, 0.01), " bolts ", bolts, " dummy ", Vector2i(dm.position - p.position), " hp lost ", h0 - dm.hp, " freeze ", snappedf(w.freeze, 0.01), " buffered ", snappedf(p.buffered, 0.01), " aim ", p.aim)
			print("XB try ", i, " RESULT hp lost ", h0 - dm.hp)
	if want("build"):
		hud.open(BuildWindow.new(hud)); await wait(0.4); await shot("build"); hud.close_window()
	if want("cook88"):                                                 # 0.88.0: cooking at the Staff Kitchen, each step caught half way, for three dishes on the three models
		var sm8 = load("res://tests/smoke.gd").new(); sm8.main = main
		for k8 in ["meat", "wheat", "coconut", "berries", "salt", "lotus", "pear"]: G.state.items[k8] = 40
		for rc8 in [[4, 1, "plate"], [7, 2, "curry"], [3, 3, "salted"], [11, 1, "pear"]]:
			var st8 := {"uid": -88, "type": "kitchen", "lvl": int(rc8[1]), "recipe": int(rc8[0])}
			hud.open(WorkWindow.new(hud, st8, Jobs.hand(st8, Jobs.makes(st8)))); await wait(0.4); var g8 = hud.window.game
			await shot("ck_%s_0" % rc8[2])
			for si in g8.steps.size():
				sm8.cook_step(g8, true, 0.5)
				match String(g8.now()):
					"knead": g8.fold_t = 0.0; g8.down(g8.DOUGH); g8.at(Vector2(g8.DOUGH.x, g8.DOUGH.y - g8.knead_want * 0.85))
					"cut":
						for gi in g8.guides.size():
							if not g8.guides[gi].done: g8.at(Vector2(g8.guide_screen_x(gi), g8._origin().y - 4.0)); break
					"mash":
						for bb in g8.berries:
							if not bb.burst: g8.at(bb.p + Vector2(6, 4)); break
					"sear":
						for pc in g8.pieces:
							if int(pc.side) < 2: g8.at(pc.p); break
				g8.pops.clear(); await wait(0.12); await shot("ck_%s_%d_%s" % [rc8[2], si + 1, String(g8.now())])
				if g8.kneading: g8.kneading = false; g8.held = false
				sm8.cook_step(g8, true, 1.0)
			await wait(0.5); g8.pops.clear(); await shot("ck_%s_served" % rc8[2]); g8.ending = minf(g8.ending, 0.02); await wait(1.0); await shot("ck_%s_result" % rc8[2]); hud.close_window(false)
		for k8 in ["mushroom", "pumpkin", "lotus", "glowcap", "chili", "yam", "starfruit", "frostberry"]:      # every ingredient on the board, then in the pan or the pot
			var jb8 := {"title": "Staff Kitchen", "game": "cook", "uses": {}, "makes": {}, "opts": {"in": {k8: 2}, "out": {"dish4": 2}}, "can": func() -> bool: return true, "make": func(_g: int) -> String: return "it"}
			hud.open(WorkWindow.new(hud, {"uid": -88, "type": "kitchen", "lvl": 1}, jb8)); await wait(0.3); var g9 = hud.window.game
			sm8.cook_step(g9, true, 0.5); g9.pops.clear(); await wait(0.1); await shot("ck_kind_%s_a" % k8)
			for i9 in 6:
				if g9.now() == "sear" or g9.now() == "simmer": break
				sm8.cook_step(g9, true, 1.0)
			sm8.cook_step(g9, true, 0.5); g9.pops.clear(); await wait(0.1); await shot("ck_kind_%s_b" % k8); hud.close_window(false)
	if only_has("dropoff90"):                                          # 0.90.0: a repair dropped off at the counter, the orders list, and the owner back to pay
		if not w.in_shop(): w.enter_shop(false); await wait(0.4)
		G.state.hall_level = 4; w.rebuild_shop(); w.town.refresh_facade(); G.state.gold = 50000; await wait(0.4)
		for k in DB.ITEM_ORDER: G.state.items[k] = 500
		w.town.place_rot = 0
		var put_d := func(type: String) -> Dictionary:
			var rr: Rect2i = w.shop_rect() if DB.side_of(type) == "front" else w.back_rect()
			for yy in range(rr.position.y + 1, rr.end.y - 1):
				for xx in range(rr.position.x + 1, rr.end.x - 1):
					if w.town.can_place(type, Vector2i(xx, yy), 0, true) == "" and w.town.place_at(type, Vector2i(xx, yy)): return G.state.buildings[-1]
			return {}
		var tb_d: Dictionary = put_d.call("restoration_table"); var ad_d: Dictionary = put_d.call("appraisal_desk")
		if not G.state.get("shop_open", false): w.town.flip_sign()
		w.town.cust_t = 999.0; G.state["repairs"] = []
		var c1: Dictionary = w.town._repair_customer({}, G.drop_offer())
		for i in 40:
			if w.town.queue.has(c1) and c1.get("ready", false): break
			await wait(0.25)
		p.position = w.town.till() + Vector2(44, 6); p.auto_aim = Vector2.LEFT; G.settings.zoom = 3.0; w._view(); await wait(0.6); await shot("do90_1_counter")
		G.settings.zoom = 2.0; w._view()
		hud.open(SaleWindow.new(hud, w.town, c1)); await wait(0.5); await shot("do90_2_dropoff"); _size("dropoff", hud.window)
		w.town.serve(c1, 0, true); hud.close_window(false); await wait(0.4); await shot("do90_3_taken")
		var names_d := ["Ada", "Bram", "Cole"]                               # three more, at each stage
		for i in 3:
			var o := G.take_repair({"id": 0, "name": names_d[i], "look": i}, "browser", G.drop_offer())
			if i == 0: o["stage"] = "done"; o["grade"] = 2; o.card.erase("worn"); o.card["mint"] = true
			if i == 1: o["stage"] = "sent"; o["sent"] = int(G.state.day); o["back"] = int(G.state.day) + 1
			if i == 2: o["due"] = int(G.state.day) - 1
		hud.open_building(tb_d); await wait(0.5); await shot("do90_4_table"); _size("table", hud.window); hud.close_window(false)
		var own_d := {"uid": G.uid(), "sp": String(DB.by_biome["meadow"][1]), "v": 1, "mods": [], "lvl": 1, "grade": "essence", "gen": 0, "stall": false, "show": false, "bond": 0, "bonus": 1.0, "mint": false, "art": 77, "worn": true}
		G.state.cards.append(own_d); hud.open_building(tb_d); await wait(0.5); await shot("do90_4b_table_own"); _size("table own", hud.window); hud.close_window(false); G.state.cards.erase(own_d)
		hud.open_building(ad_d); await wait(0.5); await shot("do90_5_desk"); _size("desk", hud.window); hud.close_window(false)
		hud.open_building(w.town.counter()); await wait(0.3); await shot("do90_6_today"); _size("today", hud.window); hud.close_window(false)
		var o2: Dictionary = G.repairs().filter(func(o): return String(o.stage) == "in")[0]
		hud.open(WorkWindow.new(hud, tb_d, Jobs.restore(tb_d, o2.card))); await wait(0.6); var g_d: WorkRestore = hud.window.game
		for i in 4: g_d.auto(true); await wait(0.3)
		while not g_d.over: await get_tree().process_frame
		await wait(0.4); await shot("do90_7_bench"); hud.close_window(false)
		var sent_d: Dictionary = G.repairs().filter(func(o): return String(o.stage) == "sent")[0]; sent_d["back"] = int(G.state.day); sent_d["due"] = int(G.state.day) - 2; sent_d["sent"] = int(G.state.day)
		w.town._repair_visit(0); var c3: Dictionary = w.town.customers[-1]
		for i in 40:
			if w.town.queue.has(c3) and c3.get("ready", false): break
			await wait(0.25)
		G.settings.zoom = 3.0; w._view(); await wait(0.5); await shot("do90_8_pickup_wait"); G.settings.zoom = 2.0; w._view()
		hud.open(SaleWindow.new(hud, w.town, c3)); await wait(0.5); await shot("do90_9_pickup"); _size("pickup", hud.window)
		w.town.serve(c3, 0, true); hud.close_window(false); await wait(0.3); await shot("do90_10_paid")
	if only_has("foes88"):                                             # 0.88.0: every kind of enemy shot, drawn large on a sheet, then fired at you in lineups
		await _foes88(w, p)
	if only_has("anims88"):                                               # 0.88.0: every worked station, each of its models, with a hand at each: three frames as they run, then standing idle
		G.state.hall_level = 5; w.rebuild_shop(); w.town.refresh_facade(); G.state.gold = 900000; G.settings.zoom = 2.0; w._view(); p.visible = false; await wait(0.5)
		var keep_on := func(made: Array) -> void:                       # the stations are short of stock here, so the peek keeps them going itself, and keeps each hand at their bench
			for b in made: b.prog = fmod(float(b.prog) + 0.004, 0.9); w.town._seen[int(b.uid)] = Time.get_ticks_msec() / 1000.0
			for f in w.town.folk:
				var sp: Vector2 = w.town.staff_spot(String(f.h.post))
				if sp != Vector2.ZERO and (f.n as Sprite2D).position.distance_to(sp) < 24.0: f.goal = sp; f.job = true; f.wait = 3.0
		for b in G.state.buildings.duplicate():
			if b.type != "town_hall" and w.town.nodes.has(int(b.uid)): w.town._remove_node(b); G.state.buildings.erase(b)
		var br: Rect2i = w.back_rect(); hud.visible = false; var only_t: Array = []
		for a in OS.get_cmdline_user_args(): if a.begins_with("--types="): only_t = a.split("=")[1].split(",")
		for t in ["card_cutter", "card_press", "paper_mill", "ink_vat", "pack_sealer", "smelter", "tannery", "loom", "kitchen", "alchemist", "sleeve_cutter", "binder_bench", "mat_loom", "restoration_table", "mail_desk"]:
			if not only_t.is_empty() and not t in only_t: continue
			for b in G.state.buildings.duplicate():
				if b.has("peek88"): w.town._remove_node(b); G.state.buildings.erase(b)
			G.state.crew.clear(); var made := []; var x := br.position.x + 2; var ty := br.position.y + 6; G.settings.zoom = 1.4 if DB.MODELS.has(t) else 2.0; w._view()
			for lv in range(1, (5 if DB.MODELS.has(t) else 3) + 1):
				var bd := {"uid": G.uid(), "type": t, "tx": x, "ty": ty, "lvl": lv, "rot": 0, "peek88": true, "prog": 0.0}
				G.state.buildings.append(bd); w.town._add_node(bd); made.append(bd); x += int(DB.fix(t, 0, lv).tw) + 2
			G.add_hands(made.size())
			for i in made.size(): G.state.crew[i]["post"] = str(int(made[i].uid))
			p.position = Vector2((br.position.x + 2 + x) / 2.0 * 16.0, (ty + 2) * 16.0)
			for k in 300:                                                     # ten seconds of work: the hands walk over and the machines run
				keep_on.call(made); await get_tree().physics_frame
			for j in 3:
				await shot("an88_%s_%d" % [t, j])
				for k in 5: keep_on.call(made); await get_tree().physics_frame
			var fr := []
			for b in made: fr.append(int(w.town.nodes[int(b.uid)].get_meta("fr", 0)))
			print("ANIMS88 %s running=%s frames=%s" % [t, str(made.map(func(b): return w.town.running.get(int(b.uid), false))), str(fr)])
		G.state.crew.clear()
		for k in 90: await get_tree().physics_frame                               # nobody works them now: they finish the stroke and stand still
		var still := []
		for b in G.state.buildings:
			if b.has("peek88"): still.append(int(w.town.nodes[int(b.uid)].get_meta("fr", 0)))
		print("ANIMS88 idle frames ", still); await shot("an88_idle")
	if only_has("text"):                                               # 0.90.0: the boss's stun ring filling as the blows land (no count in words), then the shortened intro and tips
		w.leave(); w.arrive("meadow"); var home_x: Vector2 = (Vector2(w.centers["meadow"]) + Vector2(0.5, 3.0)) * DB.TILE
		p.position = home_x; w._limits(); G.state.time = DB.DAY_LEN * 3.45; w.spawn_t = 99999.0; await wait(0.6)
		for cc in w.creatures:
			if is_instance_valid(cc): cc.queue_free()
		w.creatures.clear(); p.hp = 1e6; p.iframes = 9999.0; w.cam.reset_smoothing()
		var bo = w.spawn_boss("boss_king_slime", 3, home_x + Vector2(64, -6), "isle_meadow"); await wait(0.4); bo.set_physics_process(false)
		for k in [0.25, 0.6, 0.95]:
			bo.hit_run = int(bo.stun_need() * k); bo.hit_gap = 0.3; bo.queue_redraw(); await wait(0.15); await shot("text90_stun_%d" % int(k * 100))
		bo.hit_gap = 3.4; bo.queue_redraw(); await wait(0.15); await shot("text90_stun_fading")
		bo.hit_run = 0; bo.hit_gap = 0.0; bo.winded = 2.0; bo.queue_redraw(); await wait(0.15); await shot("text90_stunned")
		bo.queue_free(); w.boss = null; w.creatures.clear(); await wait(0.3)
		G.toast.emit("Level 4. Spend your skill point: %s." % G.key_name("skills"), "star"); G.tip_shown.emit("Your goal is under your health bar. %s shows them all." % G.key_name("journal")); await wait(0.6); await shot("text90_toast")
		hud.slides(DB.INTRO, func(): pass, G.state.town_name); await wait(1.2); await shot("text90_intro0")
	if want("ui90"): await _ui90(w, hud, p)                             # 0.90.0: every redesigned window, and the HUD in the shop, the city, a fight, a dungeon and at night
	if only_has("decor90"): await _decor90(w, hud, p)
	if only_has("decor93"): await _decor93(w, hud, p)                  # 0.93.0: clear walls, wall rows, freestanding walls, ceiling, windows, the pavement, finishes                  # 0.90.0: a bare shop, then dressed in different sets; the build menu's Decor shelf; appeal
	if want("nodes91"):                                                # 0.91.0: the ore nodes up close on each region's ground, where they lie in the zones, and blimp stations on the map
		var wn = hud.world; hud.close_window(false)
		if not wn.zone.is_empty(): wn.leave()
		hud.visible = false; hud.toasts.visible = false; G.state.time = floor(G.state.time / DB.DAY_LEN) * DB.DAY_LEN + DB.DAY_LEN * 11.0 / 24.0
		var go := func(at: Vector2) -> void:
			p.position = wn._free_near(at); wn._limits(); wn._update_chunks(true); wn.cam.reset_smoothing(); wn.weather = "clear"; wn.weather_t = 99999.0; p.iframes = 99999.0
		var ids9 := ["rock_stone", "ore_iron", "ore_coal", "ore_mithril", "ore_adamant", "ore_salt", "vein_moon"]
		for zb in ["meadow", "coast", "desert", "volcanic", "tundra"]:      # a row of them, at the game's own scale, on this zone's ground: plain rock first, a rare vein last
			wn.arrive(zb); await wait(0.4); go.call(Vector2(wn.centers[zb]) * 16.0 + Vector2(220, 300)); await wait(0.8)
			for c9 in wn.creatures:
				if is_instance_valid(c9): c9.queue_free()
			var row := []
			for k in ids9.size():
				var m9: Dictionary = DB.props[ids9[k]]; var s9 := Sprite2D.new(); s9.texture = DB.prop_tex(ids9[k]); s9.centered = false; s9.offset = Vector2(-int(m9.w) / 2, -int(m9.h) + 2)
				s9.position = p.position + Vector2(-102 + k * 34, -34); s9.add_child(Atmosphere.shadow(s9.texture, s9.offset)); wn.ents.add_child(s9); row.append(s9)
			await wait(0.2); await shot("n9_close_" + zb)
			for s9 in row: s9.queue_free()
		for zb in ["meadow", "forest", "coast", "fungal", "steppe", "barrens", "volcanic", "crystal", "meadow:ore_salt", "coast:ore_salt", "tundra:ore_coal"]:      # where a zone's ore lies: one of its beds, by the rock
			var bed := {}; var want9: String = zb.split(":")[1] if zb.contains(":") else String(DB.ORE_NODE[G.region_of(zb)]); zb = zb.split(":")[0]
			for bd in wn.ore_beds:
				if String(bd.biome) == zb and String(bd.id) == want9: bed = bd; break
			if bed.is_empty(): continue
			wn.arrive(zb); await wait(0.4); go.call(Vector2(int(bed.tx), int(bed.ty) + 5) * 16.0); await wait(0.8)
			for c9 in wn.creatures:
				if is_instance_valid(c9): c9.queue_free()
			await wait(0.1); await shot("n9_bed_%s_%s" % [zb, want9])
		hud.visible = true; hud.toasts.visible = true
		for zb in DB.ZONE_ORDER: G.town(zb)["found"] = false; G.town(zb)["station"] = false
		for zb in ["meadow", "forest", "coast"]: G.town(zb)["found"] = true
		G.town("coast")["station"] = true; G.state["charts"] = [1, 2, 3]
		wn.arrive("meadow"); await wait(0.4); hud.open_menu("Map"); await wait(0.3)
		for r9 in [0, 1, 2]:
			hud.window.map_region = r9; hud.window.rebuild(); await wait(0.4); await shot("n9_map_region%d" % r9)
		hud.window.map_region = -2; hud.window.rebuild(); hud.close_window(false)
		wn.arrive("forest"); await wait(0.4); go.call(Vector2(wn.dock_tile("forest") + Vector2i(2, 14)) * 16.0); await wait(0.8); hud.open_menu("Map"); await wait(0.4); await shot("n9_map_forest_here"); hud.close_window(false); await wait(0.3); await shot("n9_minimap_forest")
	if only_has("artdir"): await _artdir(w, hud, p)                    # 0.92.0: the art direction pilot: fixed camera spots before and after (see _artdir)
	if only_has("uiart"): await _uiart(w, hud, p)                      # 0.92.0: the UI art pass: every window, the HUD, the map and the title, before and after (see _uiart)
	if only_has("people"): await _people92(w, hud, p)                  # 0.92.0: the people redrawn: lineups, the hero in action, the shop and the square (see _people92)
	if only_has("cityout"): await _cityout(w, hud, p)                  # 0.92.0: Inkhaven out of doors: fixed spots at noon, golden hour and night (see _cityout)
	if only_has("world2"): await _world2(w, hud, p)                    # 0.92.0: the Tidelands' art: fixed spots, camps, landmarks, boss grounds, grottos, the dungeon (see _world2)
	if only_has("shaky172"): await _shaky172(w, hud)                   # 1.7.2: every bench played by an unsteady, late hand: what it is marked, over five goes
	if only_has("film172"): await _film172(w, hud)                     # 1.7.1: each bench in motion: a frame every few ticks of a steady hand's work, over the end of one piece and into the next (--s92= picks some)
	if only_has("stations92"): await _stations92(w, hud, p)            # 0.92.0: every station's hand work at every model, at its start, half way and finished (see _stations92)
	if only_has("cr3"): await _cr3(w, hud, p)                          # 0.92.0: the Drylands' creatures, enemies and bosses at fixed spots, before and after (see _cr3)
	if only_has("world4"): await _world4(w, hud, p)                    # 0.92.0: the High Reaches redrawn: fixed spots in each zone at noon, golden hour and night, underground, ore (see _world4)
	if only_has("cityin"): await _cityin(w, hud, p)                    # 0.92.0: the art overhaul indoors: every room at fixed spots, by day and at night (see _cityin)
	if only_has("world1"): await _world1(w, hud, p)                    # 0.92.0: the Greenlands art (region 1): fixed spots before and after (see _world1)
	if only_has("cr1"): await _cr1(w, hud, p)                          # 0.92.0 (cr1): the Greenlands' creatures, folk and bosses at fixed spots, before and after (see _cr1)
	if only_has("cr2"): await _cr2(w, hud, p)                          # 0.92.0 (cr2): the Tidelands' creatures, folk and bosses at fixed spots, before and after (see _cr2)
	if only_has("cr4"): await _cr4(w, hud, p)                          # 0.92.0 (cr4): the High Reaches' creatures, enemies and bosses at fixed spots, before and after (see _cr4)
	if only_has("world3"): await _world3(w, hud, p)                    # 0.92.0: the Drylands art (world-3): fixed spots before and after (see _world3)
	if only_has("fxart"): await _fxart(w, hud, p)                      # 0.92.0: the effects pass: abilities every frame, shots, warnings, weather, fights, a boss, drops, auras (see _fxart)
	if only_has("ambient"): await _ambient92(w, hud, p)                # 0.92.0 (ambient): life in the scene: fixed spots, stills and frame-by-frame films (see _ambient92)
	if only_has("allcards"): await _allcards(hud)
	if only_has("walls"): await _walls(w, hud, p)                       # 0.92.8: the city round the North Gate with every blocked tile marked (walls_N)                      # 0.92.6: every card in the game as real card faces, four to a shot (allc_NNN)
	if only_has("cardsframe"): await _cardsframe(w, hud, p)            # 0.92.0: the cards: any species' card faces, small views, field model and table (--ids=a,b; see _cardsframe)
	if only_has("cards1"): await _cards1(w, hud, p)                    # 0.92.0 (cards1): the Greenlands' card pictures and field models, before | after (see _cards1)
	if only_has("cards2"): await _cards2(w, hud, p)                    # 0.92.0 (cards2): the Tidelands' and the caves' card pictures and field models, before | after (see _cards2)
	if only_has("leftover"): await _leftover(w, hud, p)                # 0.92.0: the art overhaul's leftovers: places in a zone, the Sealed Vault, the ladder out, the build menu (see _leftover)
	if only_has("look92"): await _tour92(w, hud, p)      # 0.92.0: the lead's final look round
	get_tree().quit()

func _foes88(w, p) -> void:
	var looks: Array = ShotLook.LOOKS.keys(); var Z := 5; var C := 24
	for pg in ceili(looks.size() / 10.0):                               # sheets of ten looks: a row each, at eight angles or frames, on grass and on stone
		var rows: Array = looks.slice(pg * 10, pg * 10 + 10); var img := Image.create(C * Z * 10, C * Z * rows.size(), false, Image.FORMAT_RGBA8)
		for ri in rows.size():
			var lk := String(rows[ri]); var nf := ShotLook.frames(lk)
			for ci in 10:
				var bg := Color("5e8c3e") if ci < 8 else Color("4a4650"); img.fill_rect(Rect2i(ci * C * Z, ri * C * Z, C * Z, C * Z), bg)
				var ang: float = [0.0, 0.0, 0.0, 0.0, PI * 0.25, PI * 0.5, PI, PI * 1.3, 0.0, PI][ci]; var fr: int = ci if ci < 4 else 0
				if nf == 1 and ci < 4: ang = ci * 0.42
				var tx: Image = ShotLook.body(lk, ang, fr, 0, true).get_image(); tx.resize(tx.get_width() * Z, tx.get_height() * Z, Image.INTERPOLATE_NEAREST)
				img.blend_rect(tx, Rect2i(Vector2i.ZERO, tx.get_size()), Vector2i(ci * C * Z + (C * Z - tx.get_width()) / 2, ri * C * Z + (C * Z - tx.get_height()) / 2))
			print("FOES88 sheet %d row %d: %s" % [pg, ri, lk])
		img.save_png(PEEK + "/foes88_sheet%d.png" % pg)
	var t0 := Time.get_ticks_usec()                                     # what it costs to draw a shot the first time it is seen at a new angle
	for lk in looks: ShotLook.body(String(lk), 0.37, 0, 7, true)
	print("FOES88 first draw: %.2f ms a picture" % ((Time.get_ticks_usec() - t0) / 1000.0 / looks.size()))
	if OS.get_cmdline_user_args().has("--sheet"): return                # only the sheets
	if not w.zone.is_empty(): w.leave()
	w.arrive("meadow"); await wait(0.5); w.spawn_t = 9999.0; p.iframes = 9999.0
	var spot: Vector2 = p.position                                              # an open patch of ground, so nothing gets in the way of the shots
	for tries in 1500:
		var cand: Vector2 = p.position + Vector2(randf_range(-1600, 1600), randf_range(-1600, 1600)); var open := true
		for gy in range(-9, 10):
			for gx in range(-10, 11):
				if w.blocked(cand + Vector2(gx, gy) * 16.0, false): open = false; break
			if not open: break
		if open: spot = cand; break
	p.position = spot; w._update_chunks(true); await wait(0.6)
	var who := {"slime": "dew_slime", "spirit": "clover_stag", "leaf": "maple_stag", "iron": "rust_knight"}      # the looks only a boss fires: a creature stands in for it here
	for lk in ShotLook.SPECIES:
		if not who.has(String(ShotLook.SPECIES[lk])) and not String(lk).begins_with("boss_"): who[String(ShotLook.SPECIES[lk])] = String(lk)
	var order: Array = looks.duplicate(); var g := 0
	while not order.is_empty():
		var grp: Array = order.slice(0, 7); order = order.slice(7)
		for k in w.creatures.duplicate(): if is_instance_valid(k): k.queue_free()
		w.creatures.clear(); await wait(0.1); var cs := []
		for i in grp.size():
			var at: Vector2 = p.position + Vector2.RIGHT.rotated(-PI * 0.5 + i * TAU / grp.size()) * 115.0
			var c = w.spawn_creature(G.make_inst(String(who[grp[i]]), 3, 1.0), at); c.set_physics_process(false); cs.append(c)
		await wait(0.3)
		print("FOES88 group %d: %s" % [g, ", ".join(grp)])
		for i in cs.size():
			var c = cs[i]; var d: Vector2 = (p.position - c.position).normalized()
			var pr := Projectile.new(); pr.world = w; pr.vel = d * 150.0; pr.dmg = 0.0; pr.col = Creature.ELEM_COL[c.sp.element]; pr.source = c; pr.position = c.position + d * (c.radius + 2.0); pr.look = String(grp[i]); w.ents.add_child(pr)
		for k in 8:                                                     # in flight, closing in, and breaking on you: close up, three times life size
			await wait([0.25, 0.15, 0.08, 0.06, 0.06, 0.06, 0.08, 0.12][k]); await RenderingServer.frame_post_draw
			var im: Image = get_viewport().get_texture().get_image(); var sc: float = im.get_width() / 640.0
			var at: Vector2 = (get_viewport().get_canvas_transform() * p.position) * sc
			var cut := im.get_region(Rect2i(int(at.x - 150 * sc), int(at.y - 130 * sc), int(300 * sc), int(250 * sc))); cut.resize(cut.get_width() * 3 / 2, cut.get_height() * 3 / 2, Image.INTERPOLATE_NEAREST)
			cut.save_png(PEEK + "/foes88_g%d_%d.png" % [g, k])
		await wait(0.5); g += 1
	for k in w.creatures.duplicate(): if is_instance_valid(k): k.queue_free()
	w.creatures.clear(); await wait(0.2)
	var rows_i := []                                                    # each look on its own: in flight, then breaking on you, four times life size
	for lk in looks:
		var pr := Projectile.new(); pr.world = w; pr.vel = Vector2(150, 0); pr.dmg = 0.0; pr.position = p.position + Vector2(-62, 0); pr.look = String(lk); w.ents.add_child(pr)
		var row := Image.create(256 * 5, 192, false, Image.FORMAT_RGBA8)
		for k in 5:
			await wait([0.22, 0.13, 0.07, 0.08, 0.14][k]); await RenderingServer.frame_post_draw
			var im: Image = get_viewport().get_texture().get_image(); var sc: float = im.get_width() / 640.0
			var at: Vector2 = (get_viewport().get_canvas_transform() * (p.position + Vector2(-10, -10))) * sc
			var cut := im.get_region(Rect2i(int(at.x - 32 * sc), int(at.y - 24 * sc), int(64 * sc), int(48 * sc))); cut.resize(256, 192, Image.INTERPOLATE_NEAREST)
			row.blit_rect(cut, Rect2i(0, 0, 256, 192), Vector2i(k * 256, 0))
		rows_i.append(row); await wait(0.4)
	for pg in ceili(rows_i.size() / 8.0):
		var part: Array = rows_i.slice(pg * 8, pg * 8 + 8); var big := Image.create(256 * 5, 192 * part.size(), false, Image.FORMAT_RGBA8)
		for i in part.size(): big.blit_rect(part[i], Rect2i(0, 0, 256 * 5, 192), Vector2i(0, i * 192))
		big.save_png(PEEK + "/foes88_hits%d.png" % pg)

func _in_scroll(n: Node) -> bool:
	var q := n.get_parent()
	while q != null:
		if q is ScrollContainer: return true
		q = q.get_parent()
	return false

func _ui90(w, hud, p) -> void:
	## 0.90.0: the new look, page by page: the hero's book, the shop's book, the other windows, then the HUD where it matters.
	G.state.gold = 60000; G.state.hall_level = 4; w.town.refresh_facade(); G.state.player.level = 7; G.state.player.xp = int(G.xp_need(7) * 0.6)
	for k in DB.ITEM_ORDER: G.state.items[k] = 120
	G.bag_add("wood", 14); G.bag_add("woad", 6); G.bag_add("ore", 9); G.state.player.bag.items["potion"] = 3
	for i in 3: G.hire()
	G.state["rep"] = 300; G.today()["sold"] = 7; G.today()["gold"] = 640
	for i in 10: G.state.cards.append({"uid": G.uid(), "sp": DB.by_biome["meadow"][i % 5], "v": i % 3, "mods": [], "lvl": 1, "grade": "essence", "gen": 0, "stall": i > 5, "show": false, "bond": 0, "bonus": 1.0, "mint": false, "art": i})
	G.add_essence("meadow", 1); G.add_essence("meadow", 2); G.add_essence("meadow", 1)
	G.state.player["skills"] = {"rush": 2, "slam": 1, "edge": 1}; G.bind_skill("rush", 0); G.bind_skill("slam", 1)
	if not w.in_shop(): w.enter_shop(false)
	for c in w.creatures.duplicate(): if is_instance_valid(c) and c.spar: c.queue_free()
	await wait(1.6); await shot("u90_hud_shop")
	for t in MenuWindow.TABS + ["Gear"]:
		hud.open_menu(t); await wait(0.9); await shot("u90_book_" + String(t).to_lower()); _size("book_" + String(t), hud.window)
	hud.close_window(false); hud.open_profs(); await wait(0.45); await shot("u90_book_profs"); _size("book_profs", hud.window); hud.close_window(false)
	BuildingWindow.hall_tab = "Today"; hud.open_shop_menu(); await wait(0.4)
	for t in ShopNav.TABS:
		ShopNav.go(hud, t); await wait(0.45); await shot("u90_shop_" + String(t).to_lower()); _size("shop_" + String(t), hud.window)
	hud.close_window(false)
	hud._unhandled_input(_key("build")); await wait(0.45); await shot("u90_build"); _size("build", hud.window); hud.close_window(false)
	hud.open(ShelfWindow.new(hud)); await wait(0.4); await shot("u90_stock"); _size("stock", hud.window); hud.close_window(false)
	hud.open(TrayWindow.new(hud)); await wait(0.4); await shot("u90_bin"); _size("bin", hud.window); hud.close_window(false)
	for t in ["card_press", "paper_mill", "market_stall", "kitchen"]:
		for b in G.state.buildings:
			if String(b.type) == t: hud.open_building(b); await wait(0.45); await shot("u90_station_" + t); _size("station_" + t, hud.window); hud.close_window(false); break
	for sid in ["smith", "tavern", "market"]: hud.open_shop(sid); await wait(0.45); await shot("u90_city_" + sid); _size("city_" + sid, hud.window); hud.close_window(false)
	hud.open_blimp(); await wait(0.45); await shot("u90_blimp"); _size("blimp", hud.window); hud.close_window(false)
	hud.open_pause(); await wait(0.45); await shot("u90_pause"); _size("pause", hud.window)
	for bt in hud.window.find_children("*", "Button", true, false):
		if bt.text == "Settings": bt.pressed.emit(); break
	await wait(0.4); await shot("u90_pause_settings"); _size("pause_settings", hud.window); hud.close_window(false)
	# ---- the HUD
	w.leave(); await wait(1.2); G.toast.emit("Rent is due tomorrow.", "gold"); hud.got("wood", 3); hud.got("woad", 2); await wait(0.6); await shot("u90_hud_city")
	hud.tip_t = -100.0; G.tip("u90", "Press M for the map of the city."); await wait(1.2); await shot("u90_hud_city_tip"); hud.dismiss()
	w.leave(); w.arrive("meadow"); p.iframes = 99999.0; await wait(0.8)
	for c in w.creatures.duplicate(): if is_instance_valid(c): c.queue_free()
	w.creatures.clear(); w.spawn_t = 9999.0
	var foe = w.spawn_creature(G.make_inst("foe_goblin", 3, 1.0), p.position + Vector2(60, 10)); foe.aggro = true
	p.hp = G.max_hp() * 0.55; p.mana = G.max_mana() * 0.4; p.skill_cd["rush"] = 2.5; p.burn_t = 3.0; await wait(0.4); await shot("u90_hud_fight")
	var bo = w.spawn_boss(String(DB.ISLE_BOSS["meadow"]), 5, p.position + Vector2(120, 0), "isle_meadow"); bo.hp = bo.max_hp * 0.7; await wait(0.6); await shot("u90_hud_boss")
	bo.queue_free(); w.boss = null; foe.queue_free(); w.creatures.clear(); await wait(0.3)
	var zd := "meadow"
	for zb in DB.BIOMES:
		if G.has_dungeon(String(zb)) and not w.mouth_of(String(zb)).is_empty(): zd = String(zb); break
	if zd != "meadow": w.leave(); w.arrive(zd); await wait(0.6)
	var mo: Dictionary = w.mouth_of(zd); p.position = Vector2(int(mo.tx) * 16 + 8, (int(mo.ty) + 1) * 16 + 8); w._limits(); await wait(0.5); w.enter(mo); w.cam.reset_smoothing(); await wait(1.4); await shot("u90_hud_dungeon")
	w.leave(); await wait(0.6); G.state.time = DB.DAY_LEN * (float(G.state.day - 1) + 0.93); p.hp = G.max_hp(); await wait(1.4); await shot("u90_hud_night")
	var keep_ui: float = float(G.settings.ui); G.pixel_test = 4.0; G.settings.ui = 0.5; G.save_settings(); await wait(0.5); await shot("u90_hud_small"); G.settings.ui = 0.75; G.save_settings(); await wait(0.5); await shot("u90_hud_075")
	G.settings.ui = keep_ui; G.pixel_test = 0.0; G.save_settings(); await wait(0.3)
	main.show_title(); await wait(0.8); await shot("u90_title"); main.title._settings(); await wait(0.5); await shot("u90_title_settings")

# ------------------------------------------------------------------ 0.90.0: decorating the shop
func _d90_clear(w) -> void:
	for b in G.state.buildings.duplicate():
		if Decor.is_decor(String(b.type)): w.town._remove_node(b); G.state.buildings.erase(b)
func _d93_put(w, type: String, t: Vector2i, info := {}) -> void:
	## Place a piece as the player would (its rules checked), with its row, freestanding wall or pane.
	var why: String = w.town.can_place(type, t, 0, true, info)
	if why != "": print("DECOR93 cannot place %s at %s %s: %s" % [type, str(t), str(info), why]); return
	w.town._put93(type, t, info)
func _decor93(w, hud, p) -> void:
	G.state.hall_level = 4; G.state.gold = 900000; G.state["rep"] = 9000; G.state["charts"] = [1, 2, 3]
	for k in DB.ITEM_ORDER: G.state.items[k] = 900
	w.rebuild_shop(); w.town.refresh_facade(); await wait(0.3)
	var fr: Rect2i = w.shop_rect(); var tw = w.town; print("DECOR93 front ", fr, " back ", w.back_rect(), " street ", tw.street_rect(), " panes ", tw.panes())
	G.state.time = DB.DAY_LEN * 0.45; hud.visible = false
	G.state["decor93"] = false; G.state["day"] = 5; tw.migrate93(); print("DECOR93 store ", G.state.decor_store)
	for b in G.state.buildings: print("DECOR93 has ", b.type, " ", b.tx - fr.position.x, ",", b.ty - fr.position.y, " ", b.get("row", ""), b.get("pane", ""))
	p.position = Vector2(fr.get_center()) * 16.0 + Vector2(0, -20); w._limits(); await wait(0.8); await shot("d93_bare_back")
	p.position = Vector2(fr.get_center().x, fr.end.y) * 16.0; w._limits(); await wait(0.6); await shot("d93_bare_front")
	# finishes, two rows on the back wall, a freestanding wall with pieces on it, the ceiling, the windows, the pavement
	G.state["finish"] = {"front": {"wall": "damask", "floor": "parquet"}, "back": {"wall": "stone", "floor": "flag"}}
	tw.net_look()
	var y0 := fr.position.y
	for it in [["d_tapestry", 1, 0], ["d_framed_card", 4, 1], ["d_poster", 6, 1], ["d_wall_clock", 4, 0], ["d_plaque", 6, 0], ["d_royal_banner", 9, 0], ["d_garland", 11, 1], ["d_porthole", 30, 0], ["d_realm_map", 32, 1], ["d_shields", 32, 0]]:
		_d93_put(w, String(it[0]), Vector2i(fr.position.x + int(it[1]), y0), {"row": int(it[2]), "hang": 0})
	_d93_put(w, "d_display_wall", fr.position + Vector2i(5, 5))
	var pw: Dictionary = {}
	for b in G.state.buildings: if b.type == "d_display_wall": pw = b
	if not pw.is_empty():
		_d93_put(w, "d_framed_card", Vector2i(int(pw.tx), int(pw.ty) + 1), {"row": 0, "hang": int(pw.uid)})
		_d93_put(w, "d_poster", Vector2i(int(pw.tx) + 2, int(pw.ty) + 1), {"row": 1, "hang": int(pw.uid)})
	_d93_put(w, "d_pillar", fr.position + Vector2i(26, 6))
	_d93_put(w, "d_half_wall", fr.position + Vector2i(14, 7))
	for it in [["d_string_lights", 12, 6], ["d_chandelier", 20, 7], ["d_paper_lanterns", 28, 8], ["d_bunting", 6, 9]]: _d93_put(w, String(it[0]), fr.position + Vector2i(int(it[1]), int(it[2])))
	var ps: Array = tw.panes()
	var wins := ["d_win_cards", "d_win_curtains", "d_win_holly", "d_win_lights", "d_win_paint", "d_win_cards"]
	for i in ps.size(): _d93_put(w, wins[i % wins.size()], Vector2i(fr.position.x + 1, fr.end.y), {"pane": i})
	var sr: Rect2i = tw.street_rect()
	for it in [["d_planter_box", 0, 1], ["d_topiary", 3, 1], ["d_card_spinner", sr.size.x - 4, 1], ["d_flower_barrel", sr.size.x - 1, 1]]: _d93_put(w, String(it[0]), sr.position + Vector2i(int(it[1]), int(it[2])))
	G.appeal(true); print("DECOR93 appeal %d traffic x%.2f" % [int(G.appeal(true)), G.traffic()])
	p.position = Vector2(fr.get_center()) * 16.0 + Vector2(0, -20); w._limits(); await wait(1.0); await shot("d93_dressed_back")
	p.position = Vector2(fr.get_center().x, fr.end.y) * 16.0; w._limits(); await wait(0.6); await shot("d93_dressed_front")
	G.state.time = DB.DAY_LEN * 0.95; await wait(1.6); await shot("d93_night_front")
	p.position = Vector2(fr.get_center()) * 16.0 + Vector2(0, -20); w._limits(); await wait(0.8); await shot("d93_night_back")
	G.state.time = DB.DAY_LEN * 0.45; hud.visible = true; await wait(0.6)
	tw.start_placing("d_framed_card"); var vp: Vector2 = get_viewport().get_canvas_transform() * (Vector2(fr.position.x + 16, fr.position.y - 1.6) * 16.0)
	get_viewport().warp_mouse(vp); await wait(0.4); await shot("d93_place_high"); tw.stop_placing()
	tw.start_placing("d_win_flowers"); vp = get_viewport().get_canvas_transform() * (Vector2(fr.position.x + 6, fr.end.y + 1) * 16.0)
	p.position = Vector2(fr.get_center().x, fr.end.y) * 16.0; w._limits(); await wait(0.3)
	vp = get_viewport().get_canvas_transform() * (Vector2(fr.position.x + 6, fr.end.y + 1) * 16.0); get_viewport().warp_mouse(vp); await wait(0.4); await shot("d93_place_window"); tw.stop_placing()
	# the Decorate screen: each tab, a piece picked out with its tools, the paint row, a tile under the mouse
	p.position = Vector2(fr.get_center()) * 16.0; w._limits(); await wait(0.4)
	DecorScreen.tab = "decor"; hud.open_decor(); await wait(0.6); var ds = hud.decor
	get_viewport().warp_mouse(Vector2(320, 120)); await wait(0.3); await shot("d93_screen_decor")
	var tl = ds.shelf_box.get_child(2) if ds.shelf_box.get_child_count() > 2 else null
	if tl != null: get_viewport().warp_mouse(tl.get_global_rect().get_center()); await wait(0.4); await shot("d93_screen_hover")
	var pick := {}
	for b in G.state.buildings: if b.type == "d_half_wall": pick = b
	if not pick.is_empty(): ds.select(pick); get_viewport().warp_mouse(Vector2(320, 200)); await wait(0.4); await shot("d93_screen_selected")
	if not pick.is_empty(): ds.sel_swatches.visible = true; ds.sel_bar.reset_size(); ds._place_sel(); await wait(0.2); await shot("d93_screen_paint")
	ds.deselect(); ds.step_zoom(-1); await wait(0.5); await shot("d93_screen_zoomout")
	for t in ["stations", "outside", "rooms"]:
		ds.set_tab(t); await wait(0.6); await shot("d93_screen_" + t)
	DecorScreen.out_part = "front"; ds.set_tab("outside"); await wait(0.5); await shot("d93_screen_front")
	DecorScreen.out_part = "street"; ds.set_tab("decor"); ds.pick("d_fern"); get_viewport().warp_mouse(Vector2(300, 190)); await wait(0.5); await shot("d93_screen_placing")
	ds.close(); await wait(0.4); await shot("d93_screen_closed")

func _d90_put(w, type: String, t: Vector2i, rot := 0) -> void:
	w.town.place_rot = rot; var why: String = w.town.can_place(type, t, rot, true)
	if why != "": print("HARV DECOR90 cannot place %s at %s: %s" % [type, str(t), why]); return
	w.town.place_at(type, t)
func _decor90(w, hud, p) -> void:
	G.state.hall_level = 4; G.state.gold = 900000; G.state["rep"] = 9000; G.state["charts"] = [1, 2, 3]
	for k in DB.ITEM_ORDER: G.state.items[k] = 900
	w.rebuild_shop(); w.town.refresh_facade(); await wait(0.3)
	var fr: Rect2i = w.shop_rect(); print("DECOR90 front ", fr, " back ", w.back_rect())
	for b in G.state.buildings: print("DECOR90 has ", b.type, " ", b.tx - fr.position.x, ",", b.ty - fr.position.y, " rot ", b.get("rot", 0))
	G.state.time = DB.DAY_LEN * 0.4; hud.visible = false
	p.position = Vector2(fr.get_center()) * 16.0 + Vector2(0, 30); w._limits(); await wait(0.8); await shot("d90_bare")
	var layouts := {
		"tavern": [["d_hearth", 0, 0], ["d_lantern_hook", 3, 0], ["d_antlers", 4, 0], ["d_shields", 6, 0], ["d_drying_herbs", 9, 0], ["d_rag_rug", 0, 2], ["d_barrel_table", 1, 2], ["d_settle", 3, 2, 1], ["d_kegs", 5, 1],
			["d_window_box", 14, 0], ["d_ivy_trellis", 20, 0], ["d_hanging_basket", 29, 0], ["d_wreath", 31, 0], ["d_window_box", 33, 0], ["d_grove_tree", 33, 1], ["d_bonsai", 31, 1], ["d_fern", 29, 1],
			["d_moss_rug", 28, 4], ["d_toadstool", 28, 5], ["d_stump_table", 29, 4], ["d_fern", 35, 4], ["d_flower_cart", 32, 8], ["blossom", 35, 8], ["oak", 27, 9], ["d_kegs", 0, 10], ["crates", 2, 11], ["d_candle_cluster", 3, 10],
			["d_runner", 17, 5], ["d_runner", 17, 8], ["d_birdhouse", 13, 10], ["oak", 21, 11], ["blossom", 14, 11], ["d_fern", 0, 7], ["bench", 5, 7]],
		"royal": [["d_tapestry", 1, 0], ["d_royal_banner", 0, 0], ["d_royal_banner", 4, 0], ["d_gilt_mirror", 7, 0], ["d_throne", 2, 2], ["d_armor", 0, 2], ["d_armor", 5, 2], ["d_red_runner", 2, 3], ["d_gilt_candelabrum", 1, 4], ["d_gilt_candelabrum", 4, 4],
			["d_urn", 0, 6], ["d_crown_case", 6, 6], ["well", 14, 1], ["d_royal_banner", 15, 0], ["d_royal_banner", 20, 0], ["d_red_runner", 17, 5], ["d_red_runner", 17, 8],
			["d_neon_sign", 29, 0], ["d_framed_card", 32, 0], ["d_poster", 33, 0], ["d_plaque", 34, 0], ["d_trophy_case", 30, 1], ["d_jukebox", 35, 1], ["d_mascot", 28, 1], ["d_champion_rug", 29, 5],
			["d_card_pedestal", 28, 9], ["d_card_pedestal", 33, 9], ["d_big_plush", 34, 4], ["d_creature_statue", 1, 10], ["d_urn", 21, 11], ["d_urn", 14, 11], ["hero_statue", 30, 9]],
		"seaside": [["d_fish_net", 0, 0], ["d_ship_wheel", 3, 0], ["d_porthole", 6, 0], ["d_porthole", 8, 0], ["d_sea_chart", 14, 0], ["d_rope_rug", 1, 4], ["d_deck_chair", 1, 4], ["d_deck_chair", 2, 4], ["d_anchor", 0, 1], ["d_lighthouse", 5, 1],
			["d_aquarium", 0, 9], ["d_coral_jar", 3, 10], ["d_shell_lamp", 4, 9], ["d_coral_jar", 6, 6], ["d_bookcase", 29, 1], ["d_scroll_rack", 29, 0], ["d_potion_shelf", 31, 0], ["d_realm_map", 33, 0], ["d_star_rug", 30, 5],
			["d_globe", 31, 1], ["d_crystal_ball", 34, 2], ["d_armchair", 30, 5], ["d_armchair", 32, 5], ["d_orrery", 34, 9], ["d_candelabra", 28, 4], ["d_gear_clock", 20, 0], ["d_automaton", 21, 1], ["d_airship_model", 28, 9], ["d_bookcase", 32, 1]],
		"festive": [["d_garland", 0, 0], ["d_wreath", 4, 0], ["d_garland", 14, 0], ["d_corn_sheaf", 29, 0], ["d_wall_clock", 9, 0], ["d_wall_shelf", 30, 0], ["d_corn_sheaf", 32, 0], ["d_realm_map", 34, 0], ["d_fir_tree", 0, 1], ["d_gift_pile", 1, 2], ["d_gift_pile", 0, 3], ["d_snow_globe", 3, 1],
			["d_candle_cluster", 2, 1], ["d_woven_rug", 1, 6], ["d_sofa", 1, 6], ["d_side_table", 3, 6], ["d_umbrella_stand", 14, 11], ["d_runner", 17, 6], ["d_fir_tree", 21, 11],
			["d_pumpkins", 33, 9], ["d_hay_bale", 30, 10], ["d_fruit_barrel", 35, 10], ["d_scarecrow", 35, 2], ["d_pumpkins", 29, 2], ["d_hay_bale", 31, 2], ["d_fruit_barrel", 28, 1], ["d_candle_cluster", 34, 6], ["d_rag_rug", 31, 5]]}
	for nm in layouts:
		_d90_clear(w)
		for it in layouts[nm]: _d90_put(w, String(it[0]), fr.position + Vector2i(int(it[1]), int(it[2])), int(it[3]) if it.size() > 3 else 0)
		G.appeal(true); print("DECOR90 %s appeal %d (%s), traffic x%.2f" % [nm, int(G.appeal(true)), Decor.level_name(G.appeal()), G.traffic()])
		G.state.time = DB.DAY_LEN * 0.4; await wait(1.4); await shot("d90_%s" % nm)
	hud.visible = true; await wait(0.3)
	BuildWindow.shelf = BuildWindow.DECOR_SHELF; BuildWindow.picked = "d_hearth"; BuildWindow.decor_cat = ""; BuildWindow.decor_set = ""
	hud.open(BuildWindow.new(hud)); await wait(0.4); await shot("d90_build"); _size("build", hud.window)
	BuildWindow.decor_cat = "wall"; BuildWindow.picked = "d_tapestry"; hud.window.rebuild(); await wait(0.3); await shot("d90_build_wall"); _size("build wall", hud.window)
	BuildWindow.decor_cat = ""; BuildWindow.decor_set = "seaside"; BuildWindow.picked = "d_aquarium"; G.state["charts"] = []; hud.window.rebuild(); await wait(0.3); await shot("d90_build_locked"); G.state["charts"] = [1, 2, 3]
	hud.close_window(); BuildWindow.decor_set = ""
	w.town.start_placing("d_tapestry"); var vp: Vector2 = get_viewport().get_canvas_transform() * (Vector2(fr.position.x + 16, fr.position.y) * 16.0)
	get_viewport().warp_mouse(vp); await wait(0.4); await shot("d90_place_wall"); w.town.stop_placing()
	w.town.start_placing("d_fern"); vp = get_viewport().get_canvas_transform() * (Vector2(fr.position.x + 15, fr.position.y + 6) * 16.0)
	get_viewport().warp_mouse(vp); await wait(0.4); await shot("d90_place_floor"); w.town.stop_placing()
	hud.visible = false                                                 # the Snack Bar: customers stop on the way in, and those it serves wear a small heart
	_d90_put(w, "snack_bar", fr.position + Vector2i(13, 5)); G.state.items["food"] = 40; G.state["snacks_off"] = false; G.state["snack_keep"] = 0; G.state["shop_open"] = true
	var kinds: Array = DB.by_biome["meadow"]
	for i in 8: G.state.cards.append({"uid": G.uid(), "sp": kinds[i % kinds.size()], "v": 0, "mods": [], "lvl": 1, "grade": "essence", "gen": 0, "stall": true, "show": false, "bond": 0, "bonus": 1.0, "mint": false, "art": 0})
	w.town.snack_roll = 0.0; G.gap_scale = 0.02; p.position = Vector2(fr.position.x + 14, fr.position.y + 8) * 16.0; w._limits()
	for k in 6: w.town.cust_t = 0.0; await wait(2.2)
	print("DECOR90 customers ", w.town.customers.size(), " fed ", w.town.customers.filter(func(c): return c.get("fed", false)).size())
	await shot("d90_snack"); w.town.snack_roll = -1.0; G.gap_scale = 1.0; G.state["shop_open"] = false; hud.visible = true
	for b in G.state.buildings:
		if b.type == "d_fir_tree": hud.open_building(b); await wait(0.4); await shot("d90_piece"); _size("piece", hud.window); hud.close_window(); break
	hud.open_building(w.town.counter()); await wait(0.2); hud.window.hall_tab = "Marketing"; hud.window.rebuild(); await wait(0.3); await shot("d90_marketing"); _size("marketing", hud.window); hud.close_window()

func _artdir(w, hud, p) -> void:
	## 0.92.0: the art pilot's fixed camera spots. --scan writes the meadow's ground and props to PEEK_DIR for picking spots; otherwise each
	## spot is shot at noon, golden hour and night, then a dungeon and the shop at night. The same spots are shot from the untouched build.
	if OS.get_cmdline_user_args().has("--scan"):
		var zi: int = w.order.find("meadow"); var y0: int = w.zone_y0(zi)
		for cy in range(y0 / 16, (y0 + World.ZH) / 16 + 1):
			for cx in World.N / 16:
				w._need(cx * 16, cy * 16)
		var rows := PackedByteArray(); rows.resize(World.N * World.ZH)
		for y in World.ZH:
			for x in World.N: rows[y * World.N + x] = w.ground[(y0 + y) * World.N + x]
		var fb := FileAccess.open(PEEK + "/meadow_ground.bin", FileAccess.WRITE); fb.store_buffer(rows); fb.close()
		var props := []
		for cy in range(y0 / 16, (y0 + World.ZH) / 16 + 1):
			for cx in World.N / 16:
				var k := Vector2i(cx, cy)
				if not w.chunk_props.has(k): w.chunk_props[k] = w._gen_props(k)
				for q in w.chunk_props[k]: props.append([String(q.id), int(q.tx), int(q.ty) - y0])
		var fj := FileAccess.open(PEEK + "/meadow_scan.json", FileAccess.WRITE); fj.store_string(JSON.stringify({"y0": y0, "n": World.N, "zh": World.ZH, "order": DB.ground_order, "props": props})); fj.close()
		print("ARTDIR scan done ", props.size()); return
	var spots := [Vector2i(594, 10606), Vector2i(432, 10438), Vector2i(642, 10582)]      # chosen from the scan: river, road, trees, rock, iron ore and wheat in one view
	var hours := [12.0, 18.6, 22.5]; var what := "meadow,dungeon,shop,city,kinds,lightmap"; var tag := "ad"
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--spots="):
			spots = []
			for q in a.split("=")[1].split(","): spots.append(Vector2i(int(q.split(":")[0]), int(q.split(":")[1])))
		if a.begins_with("--hours="):
			hours = []
			for q in a.split("=")[1].split(","): hours.append(float(q))
		if a.begins_with("--what="): what = a.split("=")[1]
		if a.begins_with("--tag="): tag = a.split("=")[1]
	hud.close_window(false); hud.visible = false; hud.toasts.visible = false
	var at_hour := func(hr: float) -> void: G.state.time = floor(G.state.time / DB.DAY_LEN) * DB.DAY_LEN + DB.DAY_LEN * hr / 24.0
	var settle := func() -> void:                                       # round 3: the eased light and grade brought to rest before a shot (under xvfb the game runs
		w._daylight(); w.lighting._process(10.0); w.atmos._process(10.0)    # so few frames a second that they had not caught up, and a noon after a night came out dim)
		await get_tree().process_frame; await get_tree().process_frame
	var flush := func() -> void:                                        # round 2: every piece of ground baked before a shot (under xvfb the game runs a few frames a second and bakes one piece a frame)
		w._update_chunks(true)
		while not w.bake_queue.is_empty(): w._bake(w.bake_queue.pop_front())
	var hush := func() -> void:                                         # nothing wanders in: the same picture every run
		w.spawn_t = 99999.0; w.weather = "clear"; w.weather_t = 99999.0; p.iframes = 99999.0
		for c in w.creatures:
			if is_instance_valid(c) and not c.has_meta("pinned"): c.queue_free()
		w.creatures = w.creatures.filter(func(c): return is_instance_valid(c) and c.has_meta("pinned"))
	if "meadow" in what:
		for i in spots.size():
			if not w.zone.is_empty(): w.leave()
			w.arrive("meadow"); hush.call()
			p.position = w._free_near(Vector2(spots[i].x * 16 + 8, spots[i].y * 16 + 8)); w._limits(); w._update_chunks(true); w.cam.reset_smoothing()
			for c in w.creatures:
				if is_instance_valid(c): c.queue_free()
			w.creatures.clear()
			var fi: Dictionary = G.wild_inst("burrow_fox", 1); fi.v = 0
			var fox = w.spawn_creature(fi, w._free_near(p.position + Vector2(-64, 36))); fox.set_meta("pinned", true); fox.spd = 0.0; fox.temper = "passive"
			for hr in hours:
				at_hour.call(hr); hush.call(); flush.call(); await wait(2.6); await settle.call()
				if OS.get_cmdline_user_args().has("--dbglight"): print("DBGL m%d h %.2f hour %.2f amb %s target %s dark %.2f over %s paused %s zone %s weather %s cur %s" % [i, hr, G.hour(), w.lighting.ambient, w.lighting.target, w.lighting.dark, w.lighting.over.visible, get_tree().paused, w.zone.is_empty(), w.weather, str(w.atmos.cur)])
				await shot("%s_m%d_%02d" % [tag, i, int(hr)])
			at_hour.call(22.5); hud.visible = true; await wait(1.0); await settle.call(); await shot("%s_m%d_hud" % [tag, i]); hud.visible = false; hud.toasts.visible = false
	if "dungeon" in what:
		if not w.zone.is_empty(): w.leave()
		w.arrive("autumn"); hush.call(); var mo: Dictionary = w.mouth_of("autumn")
		p.position = Vector2(int(mo.tx) * 16 + 8, (int(mo.ty) + 1) * 16 + 8); w._limits(); await wait(0.5); w.enter(mo); hush.call(); w.cam.reset_smoothing(); flush.call(); await wait(2.6); await settle.call(); await shot("%s_dungeon_in" % tag)
		for ri in [1, 3]:
			p.position = w._free_near(Vector2(w.zone.rooms[ri].c.x * 16 + 8, w.zone.rooms[ri].c.y * 16 + 8)); w._limits(); w._update_chunks(true); w.cam.reset_smoothing(); hush.call(); flush.call(); await wait(2.6); await settle.call(); await shot("%s_dungeon_%d" % [tag, ri])
		w.leave()
	if "shop" in what:
		if not w.zone.is_empty(): w.leave()
		at_hour.call(21.0); w.enter_shop(); hush.call(); w.cam.reset_smoothing(); flush.call(); await wait(2.6); await settle.call(); await shot("%s_shop_21" % tag)
		w.lighting.vp.get_texture().get_image().save_png(PEEK + "/%s_shop_21_lightmap.png" % tag)
		at_hour.call(13.0); await wait(2.6); await settle.call(); await shot("%s_shop_13" % tag)
		w.leave()
	if "kinds" in what:                                                 # every kind of light Lighting offers, in a row at night, labelled
		if not w.zone.is_empty(): w.leave()
		w.arrive("meadow"); hush.call(); p.position = w._free_near(Vector2(spots[0].x * 16 + 8, spots[0].y * 16 + 8)); w._limits(); w._update_chunks(true); w.cam.reset_smoothing()
		at_hour.call(23.0); var made := []; var ks: Array = Lighting.KINDS.keys()
		for i in ks.size():
			var at: Vector2 = p.position + Vector2(-270 + (i % 7) * 90, -80 + (i / 7) * 150)
			var l: LightSpot = Lighting.spot(w.light_root, String(ks[i]), at); made.append(l)
			var lb := Label.new(); lb.text = String(ks[i]); lb.position = at + Vector2(-30, 8); lb.size = Vector2(60, 12); lb.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; lb.add_theme_font_size_override("font_size", 8); lb.z_index = 60; w.add_child(lb); made.append(lb)
		p.visible = false; await wait(2.6); await settle.call(); await shot("%s_kinds" % tag); p.visible = true
		for n in made: n.queue_free()
	if "lightmap" in what:                                              # the light map itself, for looking at: the night meadow and a dungeon
		if not w.zone.is_empty(): w.leave()
		w.arrive("meadow"); hush.call(); p.position = w._free_near(Vector2(spots[0].x * 16 + 8, spots[0].y * 16 + 8)); w._limits(); w._update_chunks(true); w.cam.reset_smoothing()
		at_hour.call(23.0); await wait(2.6); w.lighting.vp.get_texture().get_image().save_png(PEEK + "/%s_lightmap_night.png" % tag)
	if "cityprobe" in what:                                             # what each layer adds to the city at night: everything, then one layer off at a time
		if not w.zone.is_empty(): w.leave()
		w.arrive("home"); hush.call(); p.position += Vector2(0, 60); w._limits(); w.cam.reset_smoothing(); at_hour.call(22.5); await wait(2.6); await settle.call(); await shot("%s_cp_all" % tag)
		w.lighting.vp.get_texture().get_image().save_png(PEEK + "/%s_cp_lightmap.png" % tag)
		var vr: Rect2 = w.lighting._view_rect(0.0)
		for n in get_tree().get_nodes_in_group("light_spot"):
			var l2 := n as PointLight2D
			if l2.is_visible_in_tree() and vr.grow(200.0).has_point(l2.global_position): print("CP light ", l2.get_parent().name, " ", l2.global_position - vr.position, " reach ", (l2 as LightSpot).reach() if l2 is LightSpot else 0.0, " f ", w.lighting.factor(l2), " e ", l2.energy, " groups ", l2.get_groups())
		for n in get_tree().get_nodes_in_group("light_painter"): print("CP painter ", n.name)
		w.lighting.over.visible = false; w.lighting.set_process(false); await wait(0.3); await settle.call(); await shot("%s_cp_nolightmap" % tag); w.lighting.set_process(true)
		w.atmos.grade_rect.visible = false; w.atmos.set_process(false); await wait(0.3); await settle.call(); await shot("%s_cp_nograde" % tag)
		get_tree().call_group("sun_shadow", "set_visible", false); await wait(0.3); await settle.call(); await shot("%s_cp_noshadows" % tag)
		w.atmos.air.visible = false; w.lighting.halo_layer.visible = false; await wait(0.3); await settle.call(); await shot("%s_cp_noair" % tag)
		get_tree().call_group("sun_shadow", "set_visible", true); w.atmos.air.visible = true; w.lighting.halo_layer.visible = true; w.atmos.set_process(true)
	if "raw" in what:                                                   # round 3: the art itself at noon, no grade and no light, to work the grade out from
		var keep_g: bool = bool(G.settings.get("grade", true)); G.settings.grade = false
		for i in spots.size():
			if not w.zone.is_empty(): w.leave()
			w.arrive("meadow"); hush.call(); p.position = w._free_near(Vector2(spots[i].x * 16 + 8, spots[i].y * 16 + 8)); w._limits(); w._update_chunks(true); w.cam.reset_smoothing(); flush.call()
			at_hour.call(12.0); await wait(2.0); await settle.call(); await shot("%s_raw_m%d" % [tag, i])
		G.settings.grade = keep_g
	if "low" in what:                                                   # round 3: Lighting on Low (a weak graphics card): the meadow at night and a dungeon room
		G.settings.lighting = "low"
		if not w.zone.is_empty(): w.leave()
		w.arrive("meadow"); hush.call(); p.position = w._free_near(Vector2(spots[0].x * 16 + 8, spots[0].y * 16 + 8)); w._limits(); w._update_chunks(true); w.cam.reset_smoothing(); flush.call()
		at_hour.call(22.5); await wait(2.6); await settle.call(); await shot("%s_low_m0_22" % tag)
		w.arrive("autumn"); hush.call(); var mo2: Dictionary = w.mouth_of("autumn")
		p.position = Vector2(int(mo2.tx) * 16 + 8, (int(mo2.ty) + 1) * 16 + 8); w._limits(); await wait(0.5); w.enter(mo2); hush.call()
		p.position = w._free_near(Vector2(w.zone.rooms[1].c.x * 16 + 8, w.zone.rooms[1].c.y * 16 + 8)); w._limits(); w._update_chunks(true); w.cam.reset_smoothing(); hush.call(); flush.call(); await wait(2.6); await settle.call(); await shot("%s_low_dungeon_1" % tag)
		w.leave(); G.settings.lighting = "high"
	if "city" in what:
		if not w.zone.is_empty(): w.leave()
		w.arrive("home"); hush.call(); p.position += Vector2(0, 60); w._limits(); w.cam.reset_smoothing(); flush.call()
		for hr in [12.0, 22.5]:
			at_hour.call(hr); await wait(2.6); await settle.call(); await shot("%s_city_%02d" % [tag, int(hr)])
	hud.visible = true; hud.toasts.visible = true

func _people92(w, hud, p) -> void:
	## 0.92.0: the people redrawn (art_src/art92_people*.py), shot the same way from this build and from the untouched one, for before | after:
	## a lineup on the square of the hero in looks and every armor grade, every named townsperson, the merchant, the trader and children, at
	## noon, golden hour and night; the hero walking, holding each weapon at the ready and striking, holding the axe, riding two mounts; the shop
	## with customers and staff at noon and at night; the busy square at noon and at night. --what= picks some (lineup,action,shop,square).
	var what := "lineup,action,shop,square"; var tag := "pp"
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--what="): what = a.split("=")[1]
		if a.begins_with("--tag="): tag = a.split("=")[1]
	hud.close_window(false); hud.visible = false; hud.toasts.visible = false
	var at_hour := func(hr: float) -> void: G.state.time = floor(G.state.time / DB.DAY_LEN) * DB.DAY_LEN + DB.DAY_LEN * hr / 24.0
	var hush := func() -> void:
		w.spawn_t = 99999.0; w.weather = "clear"; w.weather_t = 99999.0; p.iframes = 99999.0
		for c in w.creatures:
			if is_instance_valid(c): c.queue_free()
		w.creatures.clear()
	var kids_drawn: bool = ResourceLoader.exists("res://assets/actors/child_a.png")      # the untouched build has none: it shrinks a grown-up
	var made := []
	var stand := func(path: String, at: Vector2, fr: int, flip := false, kid := false) -> void:
		var s := Sprite2D.new(); s.texture = DB.t(path); s.hframes = 17; s.vframes = Looks.ROWS; s.offset = Vector2(0, -17); s.frame = fr; s.flip_h = flip; s.position = at.round()
		if kid and not kids_drawn: s.scale = Vector2(0.78, 0.78)
		w.ents.add_child(s); made.append(s)
	var hero := func(look: Dictionary, worn: Array, at: Vector2, fr: int) -> void:
		var f: Node2D = Looks.figure(look, worn, true); f.position = at.round(); w.ents.add_child(f); Looks.pose(f, fr); made.append(f)
	var clear := func() -> void:
		for n in made:
			if is_instance_valid(n): n.queue_free()
		made.clear()
	var LOOKS := [{}, {"build": "b", "outfit": "dress", "hair": "long", "skin": "#84502e", "hair_col": "#1e1a22", "coat": "#5a4a8a"},
		{"outfit": "coat", "hat": "cap", "hair": "short", "beard": "short", "skin": "#5e3820", "hair_col": "#8a8a92", "coat": "#3a5466"},
		{"outfit": "tunic", "hat": "straw", "hair": "curly", "skin": "#c98a5c", "hair_col": "#d8a040", "coat": "#4a6a3a"},
		{"build": "b", "hair": "bun", "skin": "#fbe0c8", "hair_col": "#c0392b", "coat": "#2f8a84", "scarf": "#e8b230"},
		{"hat": "hood", "hair": "long", "skin": "#a86c42", "beard": "full", "hair_col": "#3a2a22"},
		{"build": "b", "outfit": "tunic", "hair": "twin", "hair_col": "#e87aa8", "coat": "#3a6ab0"}]
	if "lineup" in what:
		if not w.zone.is_empty(): w.leave()
		w.arrive("meadow"); hush.call(); p.position = w._free_near(Vector2(641 * 16 + 8, 10374 * 16 + 8)); w._limits(); w._update_chunks(true); w.cam.reset_smoothing(); p.visible = false      # open grass, found from the pilot's scan
		var c: Vector2 = p.position
		for i in LOOKS.size(): hero.call(LOOKS[i], [0, 0, 0], c + Vector2(-276 + i * 34, -62), 17)
		for t in range(1, 7): hero.call({"hair": "short"} if t % 2 else {"build": "b", "hair": "long"}, [t, t, t], c + Vector2(-38 + t * 34, -62), 17)
		var folk := ["merchant", "trader"] + DB.VILLAGERS.map(func(v): return "villager_" + String(v))
		for i in folk.size(): stand.call("actors/" + String(folk[i]), c + Vector2(-276 + i * 30, 6), 17)
		for i in 4: stand.call(("actors/child_%s" % "abcdefgh"[i % 8]) if kids_drawn else "actors/villager_" + DB.TOWNSFOLK[30 + i], c + Vector2(-276 + (folk.size() + i) * 30, 6), 17, false, true)
		for i in 8: stand.call("actors/villager_m%02d" % (i * 5 + 3), c + Vector2(-276 + i * 34, 70), [0, 17, 34][i % 3], i % 2 == 1)
		for i in 8: stand.call("actors/villager_m%02d" % (i * 5 + 1), c + Vector2(10 + i * 34, 70), [2, 19, 36, 4][i % 4], i % 2 == 0)
		for hr in [12.0, 18.6, 22.5]:
			at_hour.call(hr); hush.call(); await wait(2.6); await shot("%s_line_%02d" % [tag, int(hr)])
		clear.call(); p.visible = true
	if "action" in what:
		if not w.zone.is_empty(): w.leave()
		w.arrive("meadow"); hush.call(); at_hour.call(12.0)
		p.position = w._free_near(Vector2(641 * 16 + 8, 10374 * 16 + 8)); w._limits(); w._update_chunks(true); w.cam.reset_smoothing(); await wait(1.0)
		p.iframes = 0.0                                                  # nothing is out here to hurt them: no blinking while they pose
		for ty in ["greatsword", "dagger", "crossbow"]:
			if not G.state.player.owned.has(ty): G.state.player.owned.append(ty)
		var grades := {"sword": 3, "greatsword": 5, "dagger": 4, "crossbow": 6}
		for ty in ["sword", "greatsword", "dagger", "crossbow"]:
			G.state.player["wgot"] = (G.state.player.get("wgot", []) as Array) + ["%s_%d" % [ty, grades[ty]]]
			if not G.state.player.has("wgrade"): G.state.player["wgrade"] = {}
			G.state.player.wgrade[ty] = grades[ty]; G.state.player.weapon = ty; p.refresh_weapon(); p.auto_aim = Vector2(1, 0.2).normalized()
			await wait(0.6); await shot("%s_ready_%s" % [tag, ty])
			p.buffered = 0.18; await wait(0.07 if ty != "greatsword" else 0.16); await shot("%s_strike_%s" % [tag, ty]); await wait(0.6)
		G.state.player.weapon = "sword"; p.refresh_weapon(); p.auto_aim = Vector2.ZERO
		Input.action_press("move_right"); await wait(0.45); await shot("%s_walk_right" % tag); Input.action_release("move_right")
		Input.action_press("move_down"); await wait(0.45); await shot("%s_walk_down" % tag); Input.action_release("move_down")
		Input.action_press("move_up"); await wait(0.45); await shot("%s_walk_up" % tag); Input.action_release("move_up"); await wait(0.3)
		p._take_tool("axe"); p.tool_hold = 99.0; await wait(0.4); await shot("%s_axe" % tag); p._put_tool_away()
		for gid in ["body_4", "head_4", "feet_4", "hands_4"]:
			if not (G.state.player.get("gear", []) as Array).has(gid): G.state.player["gear"] = (G.state.player.get("gear", []) as Array) + [gid]
			G.equip(gid)
		await wait(0.4); await shot("%s_mithril" % tag)
		for t in [5, 6]:                                                   # 0.92.0 (round 2): adamant (dark green) and starglass (violet), sword and shield in the same grade
			for sl in ["body", "head", "feet", "hands"]:
				var gid := "%s_%d" % [sl, t]
				if not (G.state.player.get("gear", []) as Array).has(gid): G.state.player["gear"] = (G.state.player.get("gear", []) as Array) + [gid]
				G.equip(gid)
			G.state.player["wgot"] = (G.state.player.get("wgot", []) as Array) + ["sword_%d" % t]; G.state.player.wgrade["sword"] = t; G.state.player.weapon = "sword"; p.refresh_weapon()
			p.auto_aim = Vector2(1, 0.2).normalized(); await wait(0.5); await shot("%s_%s" % [tag, "adamant" if t == 5 else "starglass"]); p.auto_aim = Vector2.ZERO
		for gid in ["body_4", "head_4", "feet_4", "hands_4"]: G.equip(gid)      # back in mithril to ride, as before
		G.state.player.wgrade["sword"] = 3; p.refresh_weapon()
		for mid in ["woolly_yak", "winter_elk"]:
			G.state.player["mounts"] = ["woolly_yak", "winter_elk"]; G.state.player["mount"] = mid; p.state = Player.MOVE
			pass
			p.auto_aim = Vector2(-1, 0); Input.action_press("move_left"); await wait(0.5); await shot("%s_ride_%s" % [tag, mid]); Input.action_release("move_left")
			p.auto_aim = Vector2(0, 1); Input.action_press("move_down"); await wait(0.4); await shot("%s_ride_%s_down" % [tag, mid]); Input.action_release("move_down"); await wait(0.2)
			p.auto_aim = Vector2.ZERO
		pass
		G.state.player["equip"] = {}; G.recalc(); G.changed.emit()
	if "shop" in what:
		if not w.zone.is_empty(): w.leave()
		at_hour.call(13.0); w.enter_shop(); hush.call(); w.cam.reset_smoothing(); await wait(1.0)
		var till: Vector2 = w.town.till(); var dirv: Vector2 = w.town.till_dir()
		for i in 5: stand.call("actors/villager_" + DB.TOWNSFOLK[(i * 11 + 4) % DB.TOWNSFOLK.size()], till + dirv * (14.0 + i * 13.0) + Vector2(0, 2), 34 if dirv.y < 0 else 17)
		for i in 6: stand.call("actors/villager_" + DB.TOWNSFOLK[(i * 7 + 20) % DB.TOWNSFOLK.size()], p.position + Vector2(-120 + i * 46, -40 + (i % 2) * 34), [34, 17, 0, 2, 19, 36][i], i % 2 == 0)
		stand.call("actors/child_b" if kids_drawn else "actors/villager_e", p.position + Vector2(60, 30), 17, false, true)
		for i in 2: stand.call("actors/villager_" + DB.VILLAGERS[i * 5], till + Vector2(-20 + i * 40, -18), 17)
		for hr in [13.0, 21.0]:
			at_hour.call(hr); hush.call(); await wait(2.6); await shot("%s_shop_%02d" % [tag, int(hr)])
		clear.call(); w.leave()
	if "square" in what:
		if not w.zone.is_empty(): w.leave()
		w.arrive("home"); hush.call(); p.position += Vector2(0, 60); w._limits(); w.cam.reset_smoothing()
		for hr in [12.0, 22.5]:
			at_hour.call(hr); hush.call(); await wait(3.0); await shot("%s_square_%02d" % [tag, int(hr)])
	hud.visible = true; hud.toasts.visible = true


# ------------------------------------------------------------------ 0.92.0: the UI art pass (uiart)
func _uiart(w, hud, p) -> void:
	## 0.92.0: every piece of UI art at fixed moments, for before | after pairs: the HUD in the shop, the city at noon, golden hour and night, a
	## fight, a boss, a dungeon and the night meadow; the hero's book page by page with a tooltip; the shop's book, a station, the build menu,
	## the stock, a sale; the title screen, its panels and the character creator; the night's sleep and a blimp flight. --what= picks parts.
	var what := "hud,book,shop,title,screens"
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--what="): what = a.split("=")[1]
	var at_hour := func(hr: float) -> void: G.state.time = floor(G.state.time / DB.DAY_LEN) * DB.DAY_LEN + DB.DAY_LEN * hr / 24.0
	var hush := func() -> void:
		w.spawn_t = 99999.0; w.weather = "clear"; w.weather_t = 99999.0; p.iframes = 99999.0
		for c in w.creatures:
			if is_instance_valid(c) and not c.has_meta("pinned"): c.queue_free()
		w.creatures = w.creatures.filter(func(c): return is_instance_valid(c) and c.has_meta("pinned"))
	G.state.gold = 60000; G.state.hall_level = 4; w.town.refresh_facade(); G.state.player.level = 7; G.state.player.xp = int(G.xp_need(7) * 0.6)
	for k in DB.ITEM_ORDER: G.state.items[k] = 120
	G.bag_add("wood", 14); G.bag_add("woad", 6); G.bag_add("ore", 9); G.bag_add("mithril", 3); G.bag_add("dish2", 2); G.state.player.bag.items["potion"] = 3
	for i in 3: G.hire()
	G.state["rep"] = 300; G.today()["sold"] = 7; G.today()["gold"] = 640
	for i in 10: G.state.cards.append({"uid": G.uid(), "sp": DB.by_biome["meadow"][i % 5], "v": i % 3, "mods": [], "lvl": 1, "grade": "essence", "gen": 0, "stall": i > 5, "show": false, "bond": 0, "bonus": 1.0, "mint": false, "art": i})
	G.add_essence("meadow", 1); G.add_essence("meadow", 2); G.add_essence("meadow", 1)
	G.state.player["skills"] = {"rush": 2, "slam": 1, "edge": 1, "firebolt": 1, "mend": 1}; G.bind_skill("rush", 0); G.bind_skill("slam", 1); G.bind_skill("firebolt", 2); G.bind_skill("mend", 3)
	hud.close_window(false)
	if "money" in what:                                                # 0.92.11: the shop's gold and your purse, on the main screen and atop a window, and a purchase showing where its gold came from
		G.state.gold = 5000; G.state.player["purse"] = 370
		if not w.zone.is_empty(): w.leave()
		at_hour.call(13.0); await wait(0.6); await shot("ua_money_hud")
		G.spend(500); await wait(0.25); await shot("ua_money_spent")
		hud.open_shop_menu(); await wait(0.5); await shot("ua_money_window"); _size("ua_money_window", hud.window); hud.close_window(false)
		hud.open_menu("Gear"); await wait(0.5); await shot("ua_money_gear"); _size("ua_money_gear", hud.window); hud.close_window(false)
		hud.open_menu("Bag"); await wait(0.5); await shot("ua_money_bag"); _size("ua_money_bag", hud.window); hud.close_window(false)
		if w.town.counter() != null: hud.open_building(w.town.counter()); await wait(0.4); hud.window.hall_tab = "Projects"; hud.window.rebuild(); await wait(0.4); await shot("ua_money_counter"); _size("ua_money_counter", hud.window); hud.close_window(false)
	if "hud" in what:
		if not w.zone.is_empty(): w.leave()
		at_hour.call(13.0)
		if not w.in_shop(): w.enter_shop(false)
		hush.call(); w.cam.reset_smoothing(); await wait(1.8); await shot("ua_hud_shop")
		w.leave(); w.arrive("home"); hush.call(); p.position += Vector2(0, 60); w._limits(); w.cam.reset_smoothing()
		for hr in [12.0, 18.6, 22.5]:
			at_hour.call(hr); hush.call(); hud.dismiss()
			if hr == 12.0: G.toast.emit("Rent is due tomorrow.", "gold"); hud.got("wood", 3); hud.got("woad", 2); hud.got("gold", 125)
			await wait(2.4); await shot("ua_hud_city_%02d" % int(hr))
		hud.dismiss(); hud.tip_t = -100.0; G.tip("ua92", "Press M for the map of the city."); await wait(1.2); await shot("ua_hud_tip"); hud.dismiss()
		w.leave(); w.arrive("meadow"); hush.call(); at_hour.call(12.0); await wait(0.8)
		for c in w.creatures.duplicate(): if is_instance_valid(c): c.queue_free()
		w.creatures.clear()
		var foe = w.spawn_creature(G.make_inst("foe_goblin", 3, 1.0), p.position + Vector2(60, 10)); foe.aggro = true
		p.hp = G.max_hp() * 0.55; p.mana = G.max_mana() * 0.4; p.skill_cd["rush"] = 2.5; p.burn_t = 3.0; await wait(0.4); await shot("ua_hud_fight")
		var bo = w.spawn_boss(String(DB.ISLE_BOSS["meadow"]), 5, p.position + Vector2(120, 0), "isle_meadow"); bo.hp = bo.max_hp * 0.7; await wait(0.6); await shot("ua_hud_boss")
		bo.queue_free(); w.boss = null; foe.queue_free(); w.creatures.clear(); await wait(0.3)
		hud.find_gear("meadow:0"); await wait(0.9); await shot("ua_find_gear"); hud.treasure.now = {}; hud.find_essence("meadow", 3); await wait(0.9); await shot("ua_find_essence"); hud.treasure.now = {}
		hud.find_card({"uid": 1, "sp": "moss_wolf", "v": 3, "mods": [], "lvl": 1, "grade": "living"}); await wait(1.0); await shot("ua_find_card"); hud.find_relic("meadow"); await wait(2.4); await shot("ua_find_relic"); await wait(2.0)
		at_hour.call(22.5); p.hp = G.max_hp(); hush.call(); await wait(2.4); await shot("ua_hud_night")
		at_hour.call(12.0); var zd := "meadow"
		for zb in DB.BIOMES:
			if G.has_dungeon(String(zb)) and not w.mouth_of(String(zb)).is_empty(): zd = String(zb); break
		if zd != "meadow": w.leave(); w.arrive(zd); hush.call(); await wait(0.6)
		var mo: Dictionary = w.mouth_of(zd)
		if not mo.is_empty():
			p.position = Vector2(int(mo.tx) * 16 + 8, (int(mo.ty) + 1) * 16 + 8); w._limits(); await wait(0.5); w.enter(mo); hush.call(); w.cam.reset_smoothing(); await wait(2.0); await shot("ua_hud_dungeon")
			w.leave(); await wait(0.5)
		w.leave(); at_hour.call(13.0); w.enter_shop(false); hush.call(); await wait(0.6)
	if "book" in what:                                                 # 1.7.0: the hero's book, every page and every way it can be turned
		if not w.in_shop(): w.enter_shop(false)
		G.state.player.level = 14; G.state.player["skills"] = {"bash": 2, "hook": 1, "vigor": 2, "mend": 1}; G.state.player["class"] = "knight"; G.bind_skill("bash", 0); G.bind_skill("hook", 1); G.bind_skill("mend", 3)
		for gi in ["head_2", "body_3", "feet_2"]: G.gain_gear(gi); G.equip(gi)
		for gi in ["body_2", "hands_2", "meadow:0", "forest:1", "charm_2"]: G.gain_gear(gi)
		for q in [["forest", 1], ["forest", 3], ["meadow", 4], ["coast", 2], ["meadow", 5], ["forest", 1]]: G.add_essence(String(q[0]), int(q[1]))
		for i in 18:
			var cz: String = ["forest", "meadow", "coast"][i % 3]; G.state.cards.append({"uid": G.uid(), "sp": DB.by_biome[cz][(i * 3) % 8], "v": [1, 0, 2, 3, 1, 0, 4][i % 7], "mods": [], "lvl": 1, "grade": "essence", "gen": 0, "q": 2 + i % 4, "stall": false, "show": false, "bond": 0, "bonus": 1.0, "mint": false, "art": i})
			G.mark_printed(String(G.state.cards[-1].sp), int(G.state.cards[-1].v))
		var di := 0
		for c in G.state.cards:
			if di < 14 and not c.has("spell") and G.deck_copies(String(c.sp)) < 2 and not G.state.player.deck.has(int(c.uid)): G.state.player.deck[di] = int(c.uid); di += 1
		for sid in ["spark", "firebolt", "mend", "snap_trap"]:
			for k in 2: G.state.cards.append({"uid": G.uid(), "spell": sid, "sp": "burrow_fox", "v": Ring.rarity_of(sid), "mods": [], "lvl": 1, "grade": "essence", "gen": 0, "stall": false, "show": false, "bond": 0, "bonus": 1.0, "mint": false})
			G.mark_spell_found(sid); G.deck_spell(sid, true)
		G.state["foes"] = {"foe_poacher": 12, "foe_snarer": 4, "foe_hornet": 7}; G.recalc()
		var turn := func(nm: String, f: Callable) -> void: f.call(hud.window); hud.window.rebuild(); await wait(0.6); await shot("ua_book_" + nm)
		hud.open_menu("Hero"); await wait(0.7); await shot("ua_book_hero"); await turn.call("hero_peg", func(m): m.gear_sel = "body"); await turn.call("hero_profs", func(m): m.gear_sel = ""; m.skills_view = "prof")
		hud.open_menu("Bag"); await wait(0.7); await shot("ua_book_bag"); await turn.call("bag_gear", func(m): m.bag_sel = "meadow:0"); await turn.call("bag_stock", func(m): m.bag_view = "stock"; m.bag_sel = "wood")
		hud.open_menu("Cards"); await wait(0.7); await shot("ua_book_cards"); await turn.call("cards_held", func(m): m.sel_card = int(G.state.cards[-10].uid)); await turn.call("cards_spells", func(m): m.cards_view = "Spells and utility"; m.sel_spell = ""); await turn.call("cards_trap", func(m): m.spell_kind = "trap"; m.sel_spell = "snap_trap")
		for t in ["Essence", "Codex", "Goals", "Map"]: hud.open_menu(t); await wait(0.7); await shot("ua_book_" + String(t).to_lower())
		await turn.call("map_region", func(m): m.map_region = 0); hud.window.map_region = -2
		hud.open_menu("Goals"); await wait(0.5)
		for t in ["Milestones", "Sets", "Story"]: await turn.call("goals_" + String(t).to_lower(), func(m): m.goal_tab = t)
		hud.close_window(false)
	if "shop" in what:
		if not w.in_shop(): w.enter_shop(false)
		BuildingWindow.hall_tab = "Today"; hud.open_shop_menu(); await wait(0.4)
		for t in ["Today", "Staff", "Production"]:
			ShopNav.go(hud, t); await wait(0.45); await shot("ua_shop_" + String(t).to_lower())
		hud.close_window(false)
		hud._unhandled_input(_key("build")); await wait(0.45); await shot("ua_build"); hud.close_window(false); hud._unhandled_input(_key("build")); await wait(0.3)
		hud.open(ShelfWindow.new(hud)); await wait(0.4); await shot("ua_stock"); hud.close_window(false)
		for t in ["card_press", "paper_mill"]:
			for b in G.state.buildings:
				if String(b.type) == t: hud.open_building(b); await wait(0.45); await shot("ua_station_" + t); hud.close_window(false); break
		hud.open_shop("smith"); await wait(0.45); await shot("ua_city_smith"); hud.close_window(false)
		hud.open_pause(); await wait(0.45); await shot("ua_pause")
		for bt in hud.window.find_children("*", "Button", true, false):
			if bt.text == "Settings": bt.pressed.emit(); break
		await wait(0.4); await shot("ua_pause_settings"); hud.close_window(false)
		var put_s := false                                               # a customer at the counter, for the sale window
		for b_s in G.state.buildings:
			if b_s.type == "market_stall": put_s = true
		if not put_s:
			var r_s: Rect2i = w.shop_rect()
			for y_s in range(r_s.position.y + 3, r_s.end.y - 3):
				for x_s in range(r_s.position.x + 2, r_s.end.x - 3):
					if not put_s and w.town.can_place("market_stall", Vector2i(x_s, y_s)) == "": put_s = w.town.place_at("market_stall", Vector2i(x_s, y_s))
		for b_s in G.state.buildings:
			if b_s.type == "market_stall": G.case_fill(b_s, "cheap")
		G.state["shop_open"] = true; G.gap_scale = 0.01; w.town.cust_t = 0.0; Engine.time_scale = 4.0
		var got_s := false
		for i in 300:
			await wait(0.1)
			if not w.town.queue.is_empty() and w.town.queue[0].get("ready", false): got_s = true; break
		Engine.time_scale = 1.0; G.gap_scale = 1.0
		if got_s: hud.open(SaleWindow.new(hud, w.town, w.town.queue[0])); await wait(0.5); await shot("ua_sale"); hud.close_window(false)
		G.state["shop_open"] = false
	if "shared" in what:                                                   # what staff and you both draw on, and for what
		var n_s := 0
		for id in DB.ITEMS:
			var outs := {}
			for tp in DB.BUILD_ORDER:
				if DB.BUILDINGS.has(tp):
					for rc in G._station_recipes(tp):
						if (rc[0] as Dictionary).has(id):
							for k in rc[1]: outs[k] = true
			if outs.is_empty(): continue
			var blds := []
			for tp in DB.BUILDINGS:
				if (DB.BUILDINGS[tp].get("cost", {}) as Dictionary).has(id): blds.append(tp)
			if outs.size() > 1 or not blds.is_empty(): n_s += 1; print("SHARED ", id, " -> ", outs.keys(), " builds:", blds.size(), " staffed: ", G.staff_uses(id))
		print("SHARED TOTAL ", n_s)
	if "town" in what:                                                     # 1.7.0: the whole of Inkhaven's quarter from above, then its corners as they are played
		hud.close_window(false); w.leave(); await wait(0.5); hud.visible = false; var cc_t: Vector2 = Vector2(w.centers["city"]) * 16.0; var z_t: Vector2 = w.cam.zoom; G.state.time = floorf(G.state.time / DB.DAY_LEN) * DB.DAY_LEN + DB.DAY_LEN * 0.45
		w.cam.zoom = z_t * 0.38; p.position = cc_t + Vector2(0, 60); w._limits(); w._update_chunks(true); w.cam.reset_smoothing(); await wait(2.5); await shot("ua_town_all"); w.cam.zoom = z_t
		for sp_t in [["square", 0, 4], ["west", -24, 4], ["harbor", 47, 25], ["old", -43, -8], ["farm", -48, 37], ["pond", -17, 32], ["orchard", 30, 43]]:
			p.position = w._free_near(cc_t + Vector2(sp_t[1], sp_t[2]) * 16.0); w._limits(); w._update_chunks(true); w.cam.reset_smoothing(); await wait(0.9); await shot("ua_town_" + String(sp_t[0]))
		hud.visible = true
	if "dump" in what:                                                     # 1.7.0: a zone's ground as the game lays it, for the drawing scripts (art_src/zone_*.py): /tmp/zone_<name>.bin and .json
		var only_z := "meadow"
		for a in OS.get_cmdline_user_args(): if a.begins_with("--zones="): only_z = a.split("=")[1]
		for zb_ in (w.order if only_z == "all" else only_z.split(",")): _dump_zone(w, w.order.find(String(zb_)))
	if "ring" in what:                                                     # 1.7.0: the card table: the start of a match, a full board, a card picked up, the rules, the end
		var rw := RingWindow.new(hud, G.regular_match(0)); hud.open(rw); await wait(3.1); await shot("ua_ring_start"); rw.s.spirit[0] = 10; rw.s.spirit[1] = 6
		for sd in 2:
			for l in 3:
				for i in rw.s.hand[sd].size():
					if rw.s.units[sd][l] == null and Ring.can_summon(rw.s, sd, i, l) == "": rw._log_play(sd, rw.s.hand[sd][i]); Ring.summon(rw.s, sd, i, l); break
		rw.s.hand[0].append(Ring.spell_card("firebolt")); rw.s.hand[0].append(Ring.spell_card("ward")); rw.s.spirit[0] = 7; rw.s.aura[0] = ["banner"] if Ring.SPELLS.has("banner") else []; rw.s.hp[0] = 14; rw.s.hp[1] = 9
		rw._sync(); rw._forecast(); var g_y := 0
		while rw.phase != "you" and g_y < 80: await wait(0.2); g_y += 1
		await wait(1.4); await shot("ua_ring_full")
		rw.phase = "busy"; rw.queue.append({"t": "show", "card": Ring.spell_card("firebolt"), "at": [0, 1], "summon": false}); await wait(1.1); await shot("ua_ring_shown"); await wait(2.0); rw.tell = ""; rw.reveal = {}; rw.phase = "you"; rw.hover_card = 0; await wait(0.3); await shot("ua_ring_hover"); rw.hover_card = -1; rw.sel_card = rw.s.hand[0].size() - 2; await wait(0.3); await shot("ua_ring_aim"); rw.sel_card = -1
		rw.help = true; await wait(0.3); await shot("ua_ring_help"); rw.help = false; rw._fight(); var gd := 0
		while rw.phase == "busy" and gd < 120:
			if gd % 4 == 0 and gd < 60: await shot("ua_ring_f%02d" % gd)
			await wait(0.2); gd += 1
		gd = 0; G.settings.ring_pace = 2
		while rw.phase != "over" and gd < 30:
			if rw.phase == "you": Ring.ai_turn(rw.s, 0, 1.0, rw.rng); rw._sync(); rw._fight()
			await wait(1.0); gd += 1
		await wait(1.0); await shot("ua_ring_over"); hud.close_window(false); await wait(0.3)
	if "screens" in what:
		hud.close_window(false); at_hour.call(14.0)
		var fl := Flight.new(); fl.hud = hud; fl.dest = "forest"; fl.t = 0.9; hud.root.add_child(fl); await wait(0.5); await shot("ua_flight"); await wait(3.0)
		at_hour.call(23.0); await wait(0.3); var fl2 := Flight.new(); fl2.hud = hud; fl2.dest = "home"; fl2.t = 0.9; hud.root.add_child(fl2); await wait(0.5); await shot("ua_flight_night"); await wait(3.0)
		var sl := Sleep.new(); sl.hud = hud; sl.t = 0.8; hud.root.add_child(sl); await wait(0.6); await shot("ua_sleep_a"); await wait(1.0); await shot("ua_sleep_c"); await wait(1.5); await shot("ua_sleep_b"); await wait(3.0)
		w.sleeping = false; get_tree().paused = false
	if "title" in what:
		main.show_title(); await wait(1.0); await shot("ua_title"); var tt = main.title
		await wait(0.9); await shot("ua_title_b")
		tt._settings(); await wait(0.5); await shot("ua_title_settings"); tt._menu(); await wait(0.1)
		tt._new_game(); await wait(0.5); await shot("ua_title_new"); tt._menu(); await wait(0.1)
		tt._look_step("Larkspur", "meadow", 1, 0); await wait(0.6); await shot("ua_title_look"); tt._menu(); await wait(0.1)
		tt._load_panel(); await wait(0.5); await shot("ua_title_load"); tt._menu(); await wait(0.2)
func _cityout(w, hud, p) -> void:
	## 0.92.0: Inkhaven out of doors, for the city art. Fixed camera spots (tiles from the middle of Fountain Square) shot at noon, golden
	## hour and night; then the shop front at each size and sign, the Grand Hall at each stage, and a walk along the streets. The same
	## mode is run on an untouched build for the "before" pictures.  --what=spots,fronts,hall,walk  --hours=12,18.6,22.5  --tag=co
	var spots := [["square", 0, -1], ["market", -17, 5], ["east", 21, 2], ["lane_n", -22, -19], ["lane_w", -33, 4], ["gate", -14, -31], ["dock", 21, -8], ["high", 4, 17], ["mill", -21, 24]]
	var hours := [12.0, 18.6, 22.5]; var what := "spots,fronts,hall,walk"; var tag := "co"
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--hours="):
			hours = []
			for q in a.split("=")[1].split(","): hours.append(float(q))
		if a.begins_with("--what="): what = a.split("=")[1]
		if a.begins_with("--tag="): tag = a.split("=")[1]
		if a.begins_with("--spots="):
			var keep := []
			for s in spots:
				if String(s[0]) in a.split("=")[1].split(","): keep.append(s)
			spots = keep
	hud.close_window(false); hud.visible = false; hud.toasts.visible = false
	var at_hour := func(hr: float) -> void: G.state.time = floor(G.state.time / DB.DAY_LEN) * DB.DAY_LEN + DB.DAY_LEN * hr / 24.0
	var hush := func() -> void: w.weather = "clear"; w.weather_t = 99999.0; p.iframes = 99999.0; w.spawn_t = 99999.0
	if not w.zone.is_empty(): w.leave()
	w.arrive("home"); hush.call()
	G.state.hall_level = 4; G.state["sign"] = 3; w.town.refresh_facade()
	var cc: Vector2 = Vector2(w.centers["city"]) * 16.0
	var go := func(tx: float, ty: float) -> void:
		p.position = cc + Vector2(tx * 16.0 + 8.0, ty * 16.0 + 8.0); w._limits(); w._update_chunks(true); w.cam.reset_smoothing()
	if "spots" in what:
		for s in spots:
			go.call(float(s[1]), float(s[2]))
			for hr in hours:
				at_hour.call(hr); hush.call(); await wait(2.6); await shot("%s_%s_%02d" % [tag, s[0], int(hr)])
	if "fronts" in what:                                               # the shop's front on the square at every size, with the sign that size is likely to have
		for lv in [1, 2, 3, 4, 5, 6]:
			G.state.hall_level = lv; G.state["sign"] = [0, 1, 2, 3, 3, 3][lv - 1]; w.town.refresh_facade(); go.call(0.0, -3.0)
			for hr in [12.0, 22.5]:
				at_hour.call(hr); hush.call(); await wait(2.6); await shot("%s_front%d_%02d" % [tag, lv, int(hr)])
		G.state.hall_level = 4; G.state["sign"] = 3; w.town.refresh_facade()
	if "hall" in what:                                                 # the Grand Card Hall, from the empty lot to the dome
		var had_hall: int = int(G.state.get("grand_hall", 0))
		for k in 5:
			G.state["grand_hall"] = [0, 1, 4, 7, 10][k]; w.town.grand.texture = DB.t("world/grand_hall_%d" % k); go.call(7.0, 14.0)      # the town keeps the picture in step with the stage
			for hr in [12.0, 22.5]:
				at_hour.call(hr); hush.call(); await wait(2.6); await shot("%s_hall%d_%02d" % [tag, k, int(hr)])
		G.state["grand_hall"] = had_hall; w.town.grand.texture = DB.t("world/grand_hall_%d" % G.hall_look())
	if "walk" in what:                                                 # every street of the quarter, end to end: anything standing in a walking lane is printed
		var legs := [[[-30, 2], [30, 2]], [[-32, -24], [-32, 34]], [[-14, -24], [-14, 34]], [[14, -24], [14, 34]], [[32, -24], [32, 34]], [[-46, -14], [46, -14]], [[-46, 22], [46, 22]], [[0, 10], [0, 21]], [[-14, -14], [-14, -35]]]
		var bad := 0
		for lg in legs:
			var a: Vector2 = cc + Vector2(float(lg[0][0]) * 16.0 + 8.0, float(lg[0][1]) * 16.0 + 8.0); var b: Vector2 = cc + Vector2(float(lg[1][0]) * 16.0 + 8.0, float(lg[1][1]) * 16.0 + 8.0)
			var n := int(a.distance_to(b) / 8.0)
			for i in n + 1:
				var q: Vector2 = a.lerp(b, float(i) / maxf(1.0, float(n)))
				if w.blocked(q, false): bad += 1; print("CITYOUT WALK blocked at ", (q - cc) / 16.0, " on ", lg)
		print("CITYOUT WALK done, blocked points: ", bad)
	hud.visible = true; hud.toasts.visible = true

func _world2(w, hud, p) -> void:
	## 0.92.0: the Tidelands (Saltwind Coast, Mirefen, Sporehollow) for the art overhaul, from fixed spots, so the same run on an untouched build gives
	## the "before" of every shot: open country at noon, golden hour and night; each landmark, camp and boss ground at noon and at night; its rock
	## standing as a cliff; a secret cave in each zone; and The Mycelium Deeps. A forest cliff and grotto too (their rock, wall_root, is drawn here).
	## --what=open,lm,camp,arena,cliff,grotto,delve,root  --zones=coast,swamp,fungal  --hours=12,18.6,22.5  --tag=w2
	var what := "open,lm,camp,arena,cliff,grotto,delve,root"; var zones := ["coast", "swamp", "fungal"]; var hours := [12.0, 18.6, 22.5]; var tag := "w2"
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--what="): what = a.split("=")[1]
		if a.begins_with("--zones="): zones = Array(a.split("=")[1].split(","))
		if a.begins_with("--tag="): tag = a.split("=")[1]
		if a.begins_with("--hours="):
			hours = []
			for q in a.split("=")[1].split(","): hours.append(float(q))
	hud.close_window(false); hud.visible = false; hud.toasts.visible = false
	var at_hour := func(hr: float) -> void: G.state.time = floor(G.state.time / DB.DAY_LEN) * DB.DAY_LEN + DB.DAY_LEN * hr / 24.0
	var flush := func() -> void:                                        # every piece of ground baked before a shot
		w._update_chunks(true)
		while not w.bake_queue.is_empty(): w._bake(w.bake_queue.pop_front())
	var hush := func() -> void:                                         # nothing wanders in: the same picture every run
		w.spawn_t = 99999.0; w.weather = "clear"; w.weather_t = 99999.0; p.iframes = 99999.0
		for c in w.creatures:
			if is_instance_valid(c): c.queue_free()
		w.creatures.clear()
	var go := func(zb: String, at: Vector2) -> void:
		if not w.zone.is_empty(): w.leave()
		if w.isle_at(p.position) != zb: w.arrive(zb); await wait(0.3)
		hush.call(); p.position = w._free_near(at); w._limits(); w._update_chunks(true); w.cam.reset_smoothing()
	var place := func(zb: String, nm: String) -> Vector2:              # a named place of the zone, in pixels; (-1, -1) if it has none by that name
		for q in w.pois:
			if String(q.get("biome", "")) == zb and String(q.get("name", "")) == nm: return Vector2(int(q.tx) * 16 + 8, int(q.ty) * 16 + 8)
		return Vector2(-1, -1)
	var snap := func(nm: String, hrs: Array) -> void:
		for hr in hrs:
			at_hour.call(hr); hush.call(); flush.call(); await wait(2.4); hush.call(); await shot("%s_%s_%02d" % [tag, nm, int(hr)])
	var slug := func(s: String) -> String: return s.to_lower().replace(" ", "_").replace("'", "")
	const OPEN := {"coast": [["The Palm Grove", 0, 3], ["The Tide Flats", -4, 2], ["Eelmere", -2, 6], ["The Teeth", 3, 1]],
		"swamp": [["The Long Mere", 8, 4], ["Witchlight Hollow", 0, 4], ["The Sinks", 0, 2], ["The Shambler's Thicket", 0, 3]],
		"fungal": [["The Capwood", 0, 3], ["The Old Circle", 0, 3], ["The Glowdeep", -6, 0], ["The Puffball Meadow", 0, 3]]}
	const CLIFF := {"coast": [150, 420], "swamp": [700, 346], "fungal": [760, 214], "forest": [1044, 202]}      # below the Teeth, the mudbank, the Glowdeep's south wall, Thornkeep's
	const LM := {"coast": ["Gullrest Light", "The Wreck of the Marigold", "Smugglers' Reach", "The Drowned Fort", "The Tide Pools", "Beacon Head"],
		"swamp": ["Reedmoor Stilts", "The Drowned King", "Stiltwalk", "The Sunk Chapel", "The Crocodile's Shallows", "Lantern Landing"],
		"fungal": ["The Grandfather Cap", "The Spore Shrine", "The Rot", "The Rotters' Farm", "The Glimmer Pools", "Sporefall Lake"]}
	for zb in zones:
		if "open" in what:
			for s in OPEN.get(zb, []):
				var at: Vector2 = place.call(zb, String(s[0]))
				if at.x < 0: print("WORLD2 no place ", s[0]); continue
				await go.call(zb, at + Vector2(int(s[1]), int(s[2])) * 16.0); await snap.call("%s_%s" % [zb, slug.call(String(s[0]))], hours)
		if "lm" in what:
			for nm in LM.get(zb, []):
				var at: Vector2 = place.call(zb, String(nm))
				if at.x < 0: print("WORLD2 no place ", nm); continue
				await go.call(zb, at + Vector2(0, 16)); await snap.call("%s_lm_%s" % [zb, slug.call(String(nm))], [12.0, 22.5])
		if "camp" in what:                                              # the camp at the mouth of the zone's dungeon (Sporehollow's), and the boss's own ground (the other two)
			for q in w.pois:
				if String(q.get("biome", "")) == zb and String(q.kind) == "hold" and q.get("big", false) and not q.get("arena", false):
					await go.call(zb, Vector2(int(q.tx) * 16 + 8, (int(q.ty) + 2) * 16 + 8)); await snap.call("%s_camp" % zb, [12.0, 18.6, 22.5]); break
		if "arena" in what:
			for q in w.pois:
				if String(q.get("biome", "")) == zb and String(q.kind) == "arena":
					await go.call(zb, Vector2(int(q.tx) * 16 + 8, (int(q.ty) + 1) * 16 + 8)); await snap.call("%s_arena" % zb, [12.0, 22.5]); break
		if "cliff" in what:                                             # the zone's own rock, standing as a cliff (a spot in the plan's own measure, PlanScale)
			var cp: Array = CLIFF.get(zb, [])
			if not cp.is_empty():
				var ct := Vector2(PlanScale.x(cp[0], true), w.zone_y0(w.order.find(zb)) + PlanScale.y(cp[1], true)) * 16.0
				await go.call(zb, ct); await snap.call("%s_cliff" % zb, [12.0, 22.5])
		if "grotto" in what:                                            # the first secret cave of the zone: its mouth, inside at the ladder, the band's ground and the hoard
			for q in w.pois:
				if String(q.kind) != "cave" or String(q.biome) != zb: continue
				await go.call(zb, Vector2(int(q.tx) * 16 + 8, (int(q.ty) + 2) * 16 + 8)); await snap.call("%s_grotto_mouth" % zb, [12.0, 22.5])
				w.enter(q); hush.call(); w.cam.reset_smoothing(); flush.call(); await wait(2.4); hush.call(); await shot("%s_%s_grotto_in" % [tag, zb])
				for x in w.zone.pois:
					if String(x.kind) == "room" or (String(x.kind) == "chest" and int(x.get("cache", 0)) == 3):
						p.position = w._free_near(Vector2(int(x.tx) * 16 + 8, int(x.ty) * 16 + 12)); w._limits(); w._update_chunks(true); w.cam.reset_smoothing(); flush.call(); await wait(2.4); hush.call()
						await shot("%s_%s_grotto_%s" % [tag, zb, String(x.kind)])
				w.leave(); await wait(0.3); break
		if "delve" in what and G.has_dungeon(zb):                     # the zone's dungeon: its mouth from outside, at the ladder, three chambers and the boss's hall
			var mo: Dictionary = w.mouth_of(zb)
			if not mo.is_empty():
				await go.call(zb, Vector2(int(mo.tx) * 16 + 8, (int(mo.ty) + 2) * 16 + 8)); await snap.call("%s_mouth" % zb, [12.0, 22.5])
				w.enter(mo); hush.call(); w.cam.reset_smoothing(); flush.call(); await wait(2.4); hush.call(); await shot("%s_%s_delve_in" % [tag, zb])
				var stops: Array = [w.zone.rooms[0].c, w.zone.rooms[2].c, w.zone.rooms[3].c, w.zone.rooms[5].c, w.zone.lair]
				for i in stops.size():
					p.position = w._free_near(Vector2(stops[i].x * 16 + 8, stops[i].y * 16 + 8)); w._limits(); w._update_chunks(true); w.cam.reset_smoothing(); flush.call(); await wait(2.4); hush.call()
					await shot("%s_%s_delve_%d" % [tag, zb, i])
				w.leave(); await wait(0.3)
	if "root" in what:                                                 # the forest's rock (wall_root): a cliff of it, and one of its secret caves
		var cf: Array = CLIFF.forest
		await go.call("forest", Vector2(PlanScale.x(cf[0], true), w.zone_y0(w.order.find("forest")) + PlanScale.y(cf[1], true)) * 16.0); await snap.call("forest_cliff", [12.0, 22.5])
		for q in w.pois:
			if String(q.kind) != "cave" or String(q.biome) != "forest": continue
			await go.call("forest", Vector2(int(q.tx) * 16 + 8, (int(q.ty) + 2) * 16 + 8)); await snap.call("forest_grotto_mouth", [12.0])
			w.enter(q); hush.call(); w.cam.reset_smoothing(); flush.call(); await wait(2.4); hush.call(); await shot("%s_forest_grotto_in" % tag)
			w.leave(); await wait(0.3); break
	hud.visible = true; hud.toasts.visible = true


# ---------------------------------------------------------------- 0.92.0: the stations' hand work, for the art overhaul
func _s92_play(g: WorkGame, tag: String, limit := 3600) -> void:
	## Works the bench a frame at a time and takes three pictures: as it opens, half way through, and just as it is finished.
	g.set_process(false); g.pops.clear(); await wait(0.05); await shot(tag + "_0start")
	var mid := maxi(1, g.steps.size() / 2); var mid_i := -1; var end_i := -1
	for i in limit:
		if g.over: break
		if g.ending < 0.0: BenchBot.act(g, true)
		g._process(1.0 / 30.0)
		if mid_i < 0 and g.step >= mid: mid_i = i
		if mid_i >= 0 and i == mid_i + 12: await shot(tag + "_1mid")
		if end_i < 0 and g.ending >= 0.0: end_i = i
		if end_i >= 0 and i == end_i + 8: await shot(tag + "_2end"); break
	print("S92 %.1fs batch %d %s %s step %d/%d ending %.2f q %.2f" % [float(end_i) / 30.0, g.batch, tag, g.get_script().get_global_name(), g.step, g.steps.size(), g.ending, g.result_q])

func _shaky172(w, hud) -> void:
	var cards: Array = []
	for sp in DB.species:
		if cards.size() < 18: cards.append(G.make_inst(sp, 1, 1.0))
	WorkGame.unsteady = 2.2
	for row in [["paper_mill", "sheet", 5], ["ink_vat", "stir", 5], ["card_press", "press", 5], ["card_cutter", "cut", 5], ["alchemist", "pour", 3], ["pack_sealer", "crimp", 3], ["sleeve_cutter", "film", 3], ["binder_bench", "bind", 3], ["mat_loom", "mat", 3], ["smelter", "smelt", 3], ["tannery", "tan", 3], ["loom", "weave", 3]]:
		if OS.get_cmdline_user_args().has("--shaky=few") and not row[0] in ["card_press", "alchemist", "pack_sealer", "binder_bench", "mat_loom", "smelter"]: continue
		for lv in range(G.first_model(row[0]), int(row[2]) + 1):
			var qs := []; var secs := 0.0; var worst := {}
			for go in 5:
				seed(go * 31 + lv); var st := {"uid": -92, "type": row[0], "lvl": lv}; var nb: int = G.batch(st); var g: WorkGame = WorkWindow.bench(row[1], st)
				g.opts = {"cards": cards.slice(0, DB.RUN * nb), "inks": ["ink_c", "ink_m", "ink_y", "ink_k"] if lv > 1 else ["ink_m", "ink_y", "ink_k"], "stuff": "cards", "pours": 3, "colours": [Color.RED, Color.GREEN, Color.BLUE], "kind": "berries", "packs": nb}
				hud.root.add_child(g); g.rng.seed = 7 + go; g.set_process(false); var q: float = await BenchBot.run(g, true, 6000); qs.append(snappedf(q, 0.01)); secs += g.age
				for sc in g.scores: var k := String(sc[0]); worst[k] = minf(float(worst.get(k, 1.0)), float(sc[1]))
				g.queue_free()
			var low := []
			for k in worst:
				if float(worst[k]) < 0.6: low.append("%s %.2f" % [k, worst[k]])
			print("S92 %s %d: %s  %.1f s  low: %s" % [row[0], lv, str(qs), secs / 5.0, ", ".join(low)]); await get_tree().process_frame
	WorkGame.unsteady = 0.0

func _film172(w, hud) -> void:
	var pick := ""; var every := 5; var many := 24
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--s92="): pick = a.split("=")[1]
		if a.begins_with("--every="): every = int(a.split("=")[1])
		if a.begins_with("--many="): many = int(a.split("=")[1])
	if not w.in_shop(): w.enter_shop(false); await wait(0.4)
	hud.toasts.visible = false; var cards: Array = []
	for sp in DB.species:
		if cards.size() < 18 and int(DB.species[sp].get("tier", 1)) <= 2: cards.append({"sp": sp, "v": cards.size() % 5, "mods": [], "lvl": 1, "art": 1000 + cards.size() * 37})
	for k in DB.ITEM_ORDER: G.state.items[k] = 5000
	for row in [["paper", "paper_mill", "sheet", 5], ["ink", "ink_vat", "stir", 5], ["press", "card_press", "press", 5], ["cut", "card_cutter", "cut", 5], ["pour", "alchemist", "pour", 3], ["crimp", "pack_sealer", "crimp", 3], ["film", "sleeve_cutter", "film", 3], ["bind", "binder_bench", "bind", 3], ["mat", "mat_loom", "mat", 3], ["smelt", "smelter", "smelt", 3], ["tan", "tannery", "tan", 3], ["weave", "loom", "weave", 3]]:
		for lv in range(G.first_model(row[1]), int(row[3]) + 1):
			if pick != "" and not (row[0] in pick.split(",") or "%s%d" % [row[0], lv] in pick.split(",")): continue
			var st := {"uid": -92, "type": row[1], "lvl": lv}; var nb: int = G.batch(st)
			var opts := {"cards": cards.slice(0, DB.RUN * nb), "inks": ["ink_c", "ink_m", "ink_y", "ink_k"] if lv > 1 else ["ink_m", "ink_y", "ink_k"], "stuff": "cards", "pours": 3, "colours": [Color("6ac06a"), Color("8a5ad0"), Color("d05a6a")], "kind": "berries", "dark": DB.INK_COL["ink_c"], "bit": (DB.INK_COL["ink_c"] as Color).lightened(0.3), "packs": nb, "foil": Color("7a4eb0")}
			hud.open(WorkWindow.new(hud, st, {"title": Jobs.title(st), "game": row[2], "uses": {"fiber": nb}, "makes": {"paper": nb}, "opts": opts})); await wait(0.2)
			var ww = hud.window; var shots := 0; var i := 0
			while shots < many and i < 1200:
				var g: WorkGame = ww.game; g.set_process(false); ww.set_process(false)
				if not g.over and g.ending < 0.0: BenchBot.act(g, true)
				g._process(1.0 / 30.0); ww._process(1.0 / 30.0); i += 1
				if i % every == 0: await get_tree().process_frame; await get_tree().process_frame; await shot("film_%s%d_%02d" % [row[0], lv, shots]); shots += 1
			hud.close_window(false); await wait(0.1)

func _stations92(w, hud, p) -> void:
	## 0.92.0: every station's hand work at every model, at its start, half way and finished. --s92=paper,ink,press,cut,stuff,pour,crimp,smelt,tan,weave,forge,cook,restore picks some.
	var pick := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--s92="): pick = a.split("=")[1]
	var want92 := func(k: String) -> bool: return pick == "" or k in pick.split(",")
	WorkGame.show_cursor = OS.get_cmdline_user_args().has("--cursor")      # 1.5.0: a red cross where the pointer is, to see that each tool's working point sits on it
	if not w.in_shop(): w.enter_shop(false); await wait(0.4)
	hud.toasts.visible = false
	var raw92 := Image.load_from_file(ProjectSettings.globalize_path("res://assets/ui/bench.png"))      # the atlas as it is on disk, whether or not it has been imported since it was last drawn
	if raw92 != null: DB.tex["ui/bench"] = ImageTexture.create_from_image(raw92)
	for k in DB.ITEM_ORDER: G.state.items[k] = 500
	var cards: Array = []
	for sp in DB.species:
		if cards.size() < 12 and int(DB.species[sp].get("tier", 1)) <= 2: cards.append({"sp": sp, "v": cards.size() % 5, "mods": [], "lvl": 1, "art": 1000 + cards.size() * 37})
	var job := func(ty: String, lv: int) -> Dictionary:
		var st := {"uid": -92, "type": ty, "lvl": lv}; var n: int = DB.RUN * G.batch(st)
		match ty:
			"paper_mill": return {"title": Jobs.title(st), "game": "sheet", "uses": {"fiber": 3}, "makes": {"paper": 1}, "can": func() -> bool: return true, "make": func(_g: int) -> String: return "paper"}
			"ink_vat":
				var ink := String(["ink_m", "ink_c", "ink_y", "ink_k", "ink_m"][lv - 1]); var col: Color = DB.INK_COL[ink]
				return {"title": Jobs.title(st), "game": "stir", "uses": {"berries": 1}, "makes": {ink: 2}, "opts": {"kind": "berries", "dark": col, "bit": col.lightened(0.3) if ink != "ink_k" else Color("5a5660")}, "can": func() -> bool: return true, "make": func(_g: int) -> String: return "ink"}
			"card_press": return {"title": Jobs.title(st), "game": "press", "uses": {}, "makes": {}, "opts": {"cards": cards.slice(0, n), "inks": ["ink_c", "ink_m", "ink_y", "ink_k"] if lv != 1 else ["ink_m", "ink_y", "ink_k"]}, "can": func() -> bool: return true, "make": func(_g: int) -> String: return "sheets"}
			"card_cutter": return {"title": Jobs.title(st), "game": "cut", "uses": {}, "makes": {}, "opts": {"stuff": "cards", "cards": cards.slice(0, n)}, "can": func() -> bool: return true, "make": func(_g: int) -> String: return "cards"}
			"alchemist": return {"title": Jobs.title(st), "game": "pour", "uses": {"gel": 2}, "makes": {"potion": 1}, "opts": {"pours": 3, "colours": [Color("6ac06a"), Color("8a5ad0"), Color("d05a6a")]}, "can": func() -> bool: return true, "make": func(_g: int) -> String: return "a potion"}
			"pack_sealer": return {"title": Jobs.title(st), "game": "crimp", "uses": {}, "makes": {}, "opts": {"foil": Color("7a4eb0")}, "can": func() -> bool: return true, "make": func(_g: int) -> String: return "a booster pack"}
		return {"title": Jobs.title(st), "game": {"sleeve_cutter": "film", "binder_bench": "bind", "mat_loom": "mat", "workshop": "cut"}[ty], "uses": {}, "makes": {}, "opts": {"stuff": "board"}, "can": func() -> bool: return true, "make": func(_g: int) -> String: return "it"}
	var line := [["paper", "paper_mill", 5], ["ink", "ink_vat", 5], ["press", "card_press", 5], ["cut", "card_cutter", 5], ["pour", "alchemist", 3], ["crimp", "pack_sealer", 3]]
	for row in line:
		if not want92.call(String(row[0])): continue
		for lv in range(1, int(row[2]) + 1):
			var st := {"uid": -92, "type": String(row[1]), "lvl": lv}
			hud.open(WorkWindow.new(hud, st, job.call(String(row[1]), lv))); await wait(0.3)
			await _s92_play(hud.window.game, "s92_%s%d" % [row[0], lv]); hud.close_window(false); await wait(0.1)
	if want92.call("stuff"):
		for ty in ["sleeve_cutter", "binder_bench", "mat_loom"]:
			for lv in [1, 2, 3]:
				var st2 := {"uid": -92, "type": ty, "lvl": lv}
				hud.open(WorkWindow.new(hud, st2, job.call(ty, lv))); await wait(0.3)
				await _s92_play(hud.window.game, "s92_%s%d" % [ty, lv]); hud.close_window(false); await wait(0.1)
	var sm = load("res://tests/smoke.gd").new(); sm.main = main
	var open := func(ty: String, game: String, opts: Dictionary, lv := 1) -> WorkGame:
		hud.open(WorkWindow.new(hud, {"type": ty, "lvl": lv, "uid": -1}, {"title": String(DB.BUILDINGS[ty].name), "game": game, "uses": {}, "makes": {}, "opts": opts, "can": func() -> bool: return true, "make": func(_g: int) -> String: return "it"}))
		await wait(0.3); var g: WorkGame = hud.window.game; g.set_process(false); g.pops.clear(); return g
	var snap := func(g: WorkGame, name: String) -> void:
		g.pops.clear(); if g.ending >= 0.0: g.ending = maxf(0.05, g.end_len - 0.42)
		g.queue_redraw(); await wait(0.05)
		await shot(name)
	if want92.call("smelt"):
		for metal in ["ingot", "mithril"]:
			var g1: WorkGame = await open.call("smelter", "smelt", {"metal": metal}); var tg: String = "s92_smelt_" + String(metal)
			await snap.call(g1, tg + "_0start")
			sm.smelt_stroke(g1); sm.smelt_stroke(g1); var gp: Vector2 = g1.grip(); g1.at(gp); g1.down(gp)
			for i in 6: g1.at(gp + Vector2(0, g1._grip_span() * float(i + 1) / 10.0)); g1.tick(0.016)
			await snap.call(g1, tg + "_1pump"); g1.up()
			sm.smelt_pump(g1, "good"); g1.at(Vector2(330, 230)); g1.tick(0.016); await snap.call(g1, tg + "_2skim")
			sm.smelt_skim(g1, 90.0, 4); await snap.call(g1, tg + "_3skimming")
			sm.smelt_skim(g1, 90.0, 500, false)
			for i in 50: g1.tick(0.016)
			await snap.call(g1, tg + "_4cast")
			for i in 160: g1.tick(0.016)
			await snap.call(g1, tg + "_5end"); hud.close_window(false); await wait(0.1)
	if want92.call("tan"):
		var g2: WorkGame = await open.call("tannery", "tan", {"leather": "scaleleather"}, 2); await snap.call(g2, "s92_tan_0start")
		var H2: Rect2 = g2.HIDE
		for iy in [0, 1, 2]:
			var y: float = H2.position.y + iy * 25.0 + 12.5; g2.at(Vector2(H2.position.x - 4.0, y)); g2.down(Vector2(H2.position.x - 4.0, y)); var x: float = H2.position.x - 4.0
			while x < H2.end.x - (60.0 if iy == 2 else -4.0): x += 3.0; g2.at(Vector2(x, y)); g2.tick(0.016)
			if iy < 2: g2.up()
		await snap.call(g2, "s92_tan_1scrape"); g2.up(); sm.play_tan(g2, true)
		g2.over = false; g2.ending = -1.0; g2.cords[3].done = false; g2.cords[3].pull = 0.0; g2.down(g2._peg(g2.cords[3])); g2.at(g2.cords[3].at + g2.cords[3].dir * 40.0)
		await snap.call(g2, "s92_tan_2lace"); g2.up(); sm.play_tan(g2, true)
		for i in 20: g2.tick(0.016)
		await snap.call(g2, "s92_tan_3end"); hud.close_window(false); await wait(0.1)
	if want92.call("weave"):
		var g3: WorkGame = await open.call("loom", "weave", {"cloth": "starweave"}); await snap.call(g3, "s92_weave_0start")
		g3.down(g3.sh); var x3: float = g3.sh.x
		for i in 45: x3 += 3.0; g3.at(Vector2(x3, g3._lane_y(x3)))
		await snap.call(g3, "s92_weave_1pass")
		for i in 80: x3 += 3.0; g3.at(Vector2(x3, g3._lane_y(x3)))
		g3.up(); g3.down(Vector2(196, g3._beat_y())); g3.at(Vector2(196, g3._beat_y() + 70.0)); await snap.call(g3, "s92_weave_2beat"); g3.up()
		sm.play_weave(g3, true); await snap.call(g3, "s92_weave_3end"); hud.close_window(false); await wait(0.1)
	if want92.call("forge"):
		for c8 in [[{"kind": "blade", "type": "sword", "grade": 3}, "sword"], [{"kind": "armor", "slot": "body", "grade": 1}, "leather"], [{"kind": "armor", "slot": "head", "grade": 2}, "plate"], [{"kind": "armor", "slot": "charm", "grade": 3}, "charm"], [{"kind": "blade", "type": "crossbow", "grade": 4}, "crossbow"], [{"kind": "tool", "grade": 2}, "tool"]]:
			var g4: WorkGame = await open.call("craft_table", "forge", c8[0]); var tg4 := "s92_forge_%s" % c8[1]
			await snap.call(g4, tg4 + "_0start")
			for i8 in 8:
				if g4.over or g4.ending >= 0.0: break
				sm.forge_step(g4, true, 0.5); await snap.call(g4, "%s_%d%s" % [tg4, i8 + 1, String(g4.sid)])
				sm.forge_step(g4, true)
			for i in 10: g4.tick(0.016)
			await snap.call(g4, tg4 + "_9end"); hud.close_window(false); await wait(0.1)
	if want92.call("cook"):
		for k8 in ["meat", "wheat", "coconut", "berries", "salt", "lotus", "pear"]: G.state.items[k8] = 40
		for rc in [[4, 1, "plate"], [7, 2, "curry"], [3, 3, "salted"]]:
			var st5 := {"uid": -88, "type": "kitchen", "lvl": int(rc[1]), "recipe": int(rc[0])}
			hud.open(WorkWindow.new(hud, st5, Jobs.hand(st5, Jobs.makes(st5)))); await wait(0.3); var g5: WorkGame = hud.window.game; g5.set_process(false)
			await snap.call(g5, "s92_cook_%s_0start" % rc[2])
			for si in g5.steps.size():
				sm.cook_step(g5, true, 0.5); await snap.call(g5, "s92_cook_%s_%d%s" % [rc[2], si + 1, String(g5.now())])
				if g5.kneading: g5.kneading = false; g5.held = false
				sm.cook_step(g5, true, 1.0)
			for i in 10: g5.tick(0.016)
			await snap.call(g5, "s92_cook_%s_9end" % rc[2]); hud.close_window(false); await wait(0.1)
	if want92.call("restore"):
		var tb := {"type": "restoration_table", "lvl": 1, "uid": -1}
		var c_r := {"uid": G.uid(), "sp": String(DB.by_biome["volcanic"][0]), "v": 2, "mods": [], "lvl": 1, "grade": "essence", "gen": 0, "stall": false, "show": false, "bond": 0, "bonus": 1.0, "mint": false, "art": 5150, "worn": true}
		G.state.cards.append(c_r); hud.open(WorkWindow.new(hud, tb, Jobs.restore(tb, c_r))); await wait(0.6); var g6: WorkGame = hud.window.game
		g6.at(Vector2(300, 120)); await snap.call(g6, "s92_restore_0start")
		for i in 4:
			g6.auto(true); await wait(0.5); await snap.call(g6, "s92_restore_%d" % (i + 1))
		while not g6.over: await get_tree().process_frame
		await wait(0.3); await shot("s92_restore_9end"); hud.close_window(false); G.state.cards.erase(c_r)
	hud.toasts.visible = true
func _cr3(w, hud, p) -> void:
	## 0.92.0 (cr3): the Drylands (steppe, desert, barrens) at fixed spots, for before | after pairs. In each zone: its eight creatures and five
	## enemies stood in three rows (noon, golden hour, night); its folk round the camp at the dungeon's mouth (noon, night); a fight in a
	## camp room of its dungeon; its boss in the lair at the bottom (standing, at the top of its wind-up, striking) and on open ground (noon,
	## night); the hero riding the two Drylands mounts (bison, strider) four ways. Everything is pinned and faces right, so the same run on an
	## untouched build gives the same picture. --zones=, --what=, --tag=. --what=sized: a runt, the common size and a giant of each, and an alpha.
	var zones := ["steppe", "desert", "barrens"]; var hours := [12.0, 18.6, 22.5]; var what := "rows,mount,open,camp,dungeon,boss"; var tag := "cr3"
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--zones="): zones = Array(a.split("=")[1].split(","))
		if a.begins_with("--what="): what = a.split("=")[1]
		if a.begins_with("--tag="): tag = a.split("=")[1]
	hud.close_window(false); hud.visible = false; hud.toasts.visible = false
	var at_hour := func(hr: float) -> void: G.state.time = floor(G.state.time / DB.DAY_LEN) * DB.DAY_LEN + DB.DAY_LEN * hr / 24.0
	var hush := func() -> void:                                         # nothing wanders in: the same picture every run
		w.spawn_t = 99999.0; w.weather = "clear"; w.weather_t = 99999.0; p.iframes = 99999.0
		for c in w.creatures:
			if is_instance_valid(c) and not c.has_meta("pinned"): c.queue_free()
		w.creatures = w.creatures.filter(func(c): return is_instance_valid(c) and c.has_meta("pinned"))
	var clear_all := func() -> void:
		for c in w.creatures:
			if is_instance_valid(c): c.queue_free()
		w.creatures.clear(); w.boss = null
	var pin := func(id: String, at: Vector2, frame: int) -> Node:      # one creature or enemy, its common form, held on one frame, facing right
		var inst := {"sp": id, "v": 0, "mods": [], "lvl": 5}
		if DB.species[id].get("boss", false): inst = {"sp": id, "v": 0, "look": 0, "mods": ["elder"], "lvl": 20, "boss": true, "tag": "peek"}
		var q: Vector2 = at if w.free_at(at, 6.0) else w._free_near(at)
		var c = w.spawn_creature(inst, q); c.set_meta("pinned", true); c.spd = 0.0; c.temper = "passive"; c.aggro = false; c.face = 1.0
		c.set_physics_process(false); c.spr.flip_h = false; c._frame(frame)
		return c
	for z in zones:
		var crs: Array = DB.by_biome[z].filter(func(id): return not DB.species[id].get("boss", false))
		var foes: Array = DB.foes_by_biome[z]
		if not w.zone.is_empty(): w.leave()
		w.arrive(z); hush.call()
		var spot: Vector2 = (Vector2(w.centers[z]) + Vector2(0.5, 12.0)) * DB.TILE
		p.position = spot; w._limits(); w._update_chunks(true); w.cam.reset_smoothing()
		if "rows" in what:                                               # the eight creatures in two rows, the five enemies in front
			clear_all.call(); p.visible = false
			for i in crs.size(): pin.call(String(crs[i]), spot + Vector2(-210 + (i % 4) * 140, -100 + (i / 4) * 92), 0)
			for i in foes.size(): pin.call(String(foes[i]), spot + Vector2(-240 + i * 120, 96), 0)
			for hr in hours:
				at_hour.call(hr); hush.call(); await wait(2.6); await shot("%s_%s_rows_%02d" % [tag, z, int(hr)])
			p.visible = true
		if "sized" in what:                                              # (not in the default list) runt, common and giant of each creature, then of each enemy; one alpha
			p.visible = false
			for grp in [[crs, "c"], [foes, "f"]]:
				clear_all.call(); var ids_s: Array = grp[0]
				for i in ids_s.size():
					for j in 3:
						var cs = w.spawn_creature({"sp": String(ids_s[i]), "v": 0, "mods": [["runt"], [], ["giant"]][j], "lvl": 5}, spot + Vector2(-240 + (i % 4) * 160 + [-46, 0, 52][j], -80 + (i / 4) * 120))
						cs.set_meta("pinned", true); cs.set_physics_process(false); cs.face = 1.0; cs.spr.flip_h = false; cs._frame(0)
				if grp[1] == "f":
					var al = w.spawn_boss(String(ids_s[0]), 5, spot + Vector2(240, 60), "k_peek"); al.set_meta("pinned", true); al.set_physics_process(false); al.spr.flip_h = false; al._frame(0)
				at_hour.call(12.0); hush.call(); await wait(2.6); await shot("%s_%s_sized_%s" % [tag, z, grp[1]])
			p.visible = true
		if "mount" in what and z in ["steppe", "desert"]:                # the hero astride the zone's mount: side on both ways, toward you, away
			var mt: String = "plains_bison" if z == "steppe" else "dune_strider"
			clear_all.call(); p.position = spot + Vector2(0, 30); w._limits(); w.cam.reset_smoothing(); at_hour.call(12.0)
			G.state.player["mounts"] = [mt]; G.state.player["mount"] = mt; p.state = Player.MOVE
			pass
			for dv in [[Vector2.RIGHT, "r"], [Vector2.LEFT, "l"], [Vector2.DOWN, "f"], [Vector2.UP, "b"]]:
				p.auto_aim = dv[0]; await wait(1.0); await shot("%s_%s_mount_%s" % [tag, z, dv[1]])
			p.auto_aim = Vector2.ZERO
			pass
			G.state.player["mounts"] = []; G.state.player["mount"] = ""
		if "open" in what:                                               # the boss on open ground, with the hero for scale
			clear_all.call(); p.position = spot + Vector2(-90, 30); w.cam.reset_smoothing()
			pin.call(String(DB.ISLE_BOSS[z]), spot + Vector2(40, 30), 0)
			for hr in [12.0, 22.5]:
				at_hour.call(hr); hush.call(); await wait(2.6); await shot("%s_%s_boss_open_%02d" % [tag, z, int(hr)])
		if "camp" in what:                                               # where its folk are: the camp at the dungeon's mouth, or (a zone with no dungeon) its first hunting ground
			var hold := {}; var hc := Vector2.ZERO
			for q in w.pois:
				if q.kind == "hold" and String(q.get("biome", "")) == z and not q.get("arena", false): hold = q; break
			if not hold.is_empty():
				hold["out"] = true; G.state.poi["h%d" % int(hold.id)] = int(G.state.day)      # the garrison is not called out: these are ours, pinned
				hc = Vector2(int(hold.tx) * 16 + 8, int(hold.ty) * 16 + 12)
			else:
				for h in w.haunts:
					if String(h.get("biome", "")) == z and not h.get("calm", false): hc = h.pos; break
			if hc != Vector2.ZERO:
				p.position = w._free_near(hc + Vector2(-120, 60)); w._limits(); w._update_chunks(true); w.cam.reset_smoothing(); clear_all.call()
				for i in foes.size(): pin.call(String(foes[i]), hc + Vector2(-90 + i * 45, 40 + (i % 2) * 22), 0)
				for hr in [12.0, 22.5]:
					at_hour.call(hr); hush.call(); await wait(2.6); await shot("%s_%s_camp_%02d" % [tag, z, int(hr)])
		if "boss" in what and w.mouth_of(z).is_empty():                  # a zone with no dungeon: its boss holds its own ground up here (the arena)
			var ar := {}
			for q in w.pois:
				if q.kind == "arena" and String(q.get("biome", "")) == z: ar = q; break
			if not ar.is_empty():
				ar["out"] = true                                         # it does not rise by itself: ours is pinned
				var ac := Vector2(int(ar.tx) * 16 + 8, int(ar.ty) * 16 + 8)
				p.position = w._free_near(ac + Vector2(-60, 70)); w._limits(); w._update_chunks(true); w.cam.reset_smoothing(); hush.call(); clear_all.call()
				var ab = pin.call(String(DB.ISLE_BOSS[z]), ac + Vector2(30, -10), 0)
				at_hour.call(12.0); await wait(2.6); await shot("%s_%s_boss_lair" % [tag, z])
				for fr in [9, 7, 11]:
					ab._frame(fr); await wait(0.3); await shot("%s_%s_boss_lair_f%d" % [tag, z, fr])
				ab._frame(0); at_hour.call(22.5); await wait(2.6); await shot("%s_%s_boss_lair_22" % [tag, z])
		if "dungeon" in what or "boss" in what:
			var mo: Dictionary = w.mouth_of(z)
			if mo.is_empty(): continue
			p.position = Vector2(int(mo.tx) * 16 + 8, (int(mo.ty) + 1) * 16 + 8); w._limits(); await wait(0.5); w.enter(mo); hush.call(); clear_all.call()
			if "dungeon" in what:                                        # a fight in the first camp room: the hero in the middle of the zone's folk
				var room: Dictionary = w.zone.rooms[0]
				for r in w.zone.rooms:
					if String(r.theme) == "camp": room = r; break
				var rc := Vector2(room.c.x * 16 + 8, room.c.y * 16 + 8)
				p.position = w._free_near(rc); w._limits(); w._update_chunks(true); w.cam.reset_smoothing(); hush.call(); clear_all.call()
				for i in foes.size(): pin.call(String(foes[i]), p.position + Vector2([-96, 96, -60, 70, 0][i], [-20, -26, 50, 46, -70][i]), [6, 7, 0, 9, 10][i])      # caught mid-blow: wind-up, strike, standing, deep wind-up, follow-through
				pin.call(String(crs[crs.size() - 1]), p.position + Vector2(150, 20), 0)
				await wait(2.6); await shot("%s_%s_dungeon" % [tag, z])
			if "boss" in what:                                           # the boss in its lair, at rest, at the top of its wind-up and striking
				var lair: Vector2 = Vector2(w.zone.lair) * 16.0 + Vector2(8, 8)
				p.position = w._free_near(lair + Vector2(-60, 70)); w._limits(); w._update_chunks(true); w.cam.reset_smoothing(); hush.call(); clear_all.call()
				var bs = pin.call(String(DB.ISLE_BOSS[z]), lair + Vector2(30, -10), 0)
				await wait(2.6); await shot("%s_%s_boss_lair" % [tag, z])
				for fr in [9, 7, 11]:
					bs._frame(fr); await wait(0.3); await shot("%s_%s_boss_lair_f%d" % [tag, z, fr])
			w.leave(); clear_all.call()
	hud.visible = true; hud.toasts.visible = true

func _world4(w, hud, p) -> void:
	## 0.92.0: the High Reaches (Emberfall, the Glimmer Highlands, Frostreach) at fixed spots, found by what stands there (the n-th of a prop set down
	## by hand in the zone, or a place of a kind), each at noon, golden hour and night; then underground (the Troll Ice Caves, a secret cave in each
	## zone), the ore beds of every kind, and a row of every ore node and the region's props on each zone's ground. The same spots are shot from the
	## untouched build for the "before" pictures.  --what=spots,under,ore,close  --hours=12,18.6,22.5  --tag=w4  --zones=volcanic,crystal,tundra
	var hours := [12.0, 18.6, 22.5]; var what := "spots,under,ore,close"; var tag := "w4"; var zones := ["volcanic", "crystal", "tundra"]; var only_spot := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--hours="):
			hours = []
			for q in a.split("=")[1].split(","): hours.append(float(q))
		if a.begins_with("--what="): what = a.split("=")[1]
		if a.begins_with("--tag="): tag = a.split("=")[1]
		if a.begins_with("--zones="): zones = Array(a.split("=")[1].split(","))
		if a.begins_with("--spot="): only_spot = a.split("=")[1]
	hud.close_window(false); hud.visible = false; hud.toasts.visible = false
	var at_hour := func(hr: float) -> void: G.state.time = floor(G.state.time / DB.DAY_LEN) * DB.DAY_LEN + DB.DAY_LEN * hr / 24.0
	var flush := func() -> void:
		w._update_chunks(true)
		while not w.bake_queue.is_empty(): w._bake(w.bake_queue.pop_front())
	var hush := func() -> void:
		w.spawn_t = 99999.0; w.weather = "clear"; w.weather_t = 99999.0; p.iframes = 99999.0
		for c in w.creatures:
			if is_instance_valid(c): c.queue_free()
		w.creatures.clear()
	var find := func(b: String, id: String, nth: int) -> Vector2i:      # the nth of a prop set down in a zone, counted from the north-west
		var r: Rect2i = w.isle_rect(b); var hits := []
		for i in w.placed:
			if String(w.placed[i]) != id: continue
			var t := Vector2i(int(i) % World.N, int(i) / World.N)
			if r.has_point(t): hits.append(t)
		hits.sort_custom(func(a, c): return a.y * 4096 + a.x < c.y * 4096 + c.x)
		return hits[mini(nth, hits.size() - 1)] if not hits.is_empty() else Vector2i(-1, -1)
	var poi := func(b: String, kind: String, nth: int) -> Dictionary:
		var hits := []
		for q in w.pois:
			if String(q.kind) == kind and String(q.get("biome", "")) == b: hits.append(q)
		return hits[mini(nth, hits.size() - 1)] if not hits.is_empty() else {}
	var stand := func(t: Vector2) -> void:
		p.position = w._free_near(t * 16.0 + Vector2(8, 8)); w._limits(); w._update_chunks(true); w.cam.reset_smoothing()
	# [tag, zone, what stands there (a prop id, or "@kind" for a place), which one, offset in tiles from it to the middle of the picture]
	var spots := [
		["lava", "volcanic", "brazier", 6, Vector2(4, 1)], ["vents", "volcanic", "vent", 4, Vector2(0, 2)], ["maze", "volcanic", "lm_obsidian_spire", 4, Vector2(0, 2)],
		["ash", "volcanic", "tree_charred0", 30, Vector2(0, 2)], ["altar", "volcanic", "lm_altar", 0, Vector2(0, 2)], ["camp", "volcanic", "tent_volcanic", 4, Vector2(4, 2)], ["arena", "volcanic", "@arena", 0, Vector2(0, 4)],
		["heart", "crystal", "lm_great_crystal", 0, Vector2(0, 3)], ["mine", "crystal", "lm_mine", 1, Vector2(0, 3)], ["warden", "crystal", "lm_great_crystal", 2, Vector2(0, 2)], ["geode", "crystal", "#The Geode Fields", 0, Vector2(-6, -2)],
		["star", "crystal", "tree_crystaltree0", 6, Vector2(0, 2)], ["camp", "crystal", "tent_crystal", 0, Vector2(4, 2)], ["arena", "crystal", "@arena", 0, Vector2(0, 4)],
		["ship", "tundra", "lm_frozen_ship", 0, Vector2(0, 3)], ["arch", "tundra", "lm_ice_arch", 0, Vector2(0, 2)], ["throne", "tundra", "lm_altar", 0, Vector2(0, 2)], ["wood", "tundra", "tree_snowpine0", 40, Vector2(0, 2)],
		["camp", "tundra", "tent_tundra", 0, Vector2(4, 2)], ["hold", "tundra", "@mouth", 0, Vector2(0, 5)], ["barrows", "tundra", "cairn", 12, Vector2(0, 2)]]
	if "spots" in what:
		for sp in spots:
			if not zones.has(String(sp[1])) or (only_spot != "" and not only_spot.split(",").has("%s_%s" % [String(sp[1]).left(1), String(sp[0])])): continue
			if not w.zone.is_empty(): w.leave()
			w.arrive(String(sp[1])); hush.call()
			var t := Vector2i(-1, -1)
			if String(sp[2]).begins_with("@"):
				var q: Dictionary = poi.call(String(sp[1]), String(sp[2]).substr(1), int(sp[3]))
				if not q.is_empty(): t = Vector2i(int(q.tx), int(q.ty))
			elif String(sp[2]).begins_with("#"):                         # a named place
				for q in w.pois:
					if String(q.kind) == "sight" and String(q.get("name", "")) == String(sp[2]).substr(1): t = Vector2i(int(q.tx), int(q.ty))
			else: t = find.call(String(sp[1]), String(sp[2]), int(sp[3]))
			if t.x < 0: print("WORLD4 no spot for ", sp); continue
			stand.call(Vector2(t) + (sp[4] as Vector2)); print("WORLD4 spot %s_%s at %s" % [String(sp[1]).left(1), String(sp[0]), str(t)])
			for hr in hours:
				at_hour.call(hr); hush.call(); flush.call(); await wait(2.6); await shot("%s_%s_%s_%02d" % [tag, String(sp[1]).left(1), String(sp[0]), int(hr)])
	if "under" in what:                                                 # the dungeon of Frostreach, and a secret cave in each zone
		at_hour.call(12.0)
		if zones.has("tundra"):
			if not w.zone.is_empty(): w.leave()
			w.arrive("tundra"); hush.call(); var mo: Dictionary = w.mouth_of("tundra")
			stand.call(Vector2(int(mo.tx), int(mo.ty) + 4)); flush.call(); await wait(2.6); await shot("%s_u_mouth_12" % tag); at_hour.call(22.5); flush.call(); await wait(2.6); await shot("%s_u_mouth_22" % tag); at_hour.call(12.0)
			p.position = Vector2(int(mo.tx) * 16 + 8, (int(mo.ty) + 1) * 16 + 8); w._limits(); await wait(0.5); w.enter(mo); hush.call(); w.cam.reset_smoothing(); flush.call(); await wait(2.6); await shot("%s_u_delve_in" % tag)
			for ri in [1, 2, 4, 6]:
				if ri >= w.zone.rooms.size(): continue
				stand.call(Vector2(w.zone.rooms[ri].c.x, w.zone.rooms[ri].c.y)); hush.call(); flush.call(); await wait(2.6); await shot("%s_u_delve_%d" % [tag, ri])
			w.leave()
		for b in zones:
			var q: Dictionary = poi.call(String(b), "cave", 0)
			if q.is_empty(): continue
			if not w.zone.is_empty(): w.leave()
			w.arrive(String(b)); hush.call(); stand.call(Vector2(int(q.tx), int(q.ty) + 2)); flush.call(); await wait(2.6); await shot("%s_u_%s_grotto_mouth" % [tag, String(b).left(1)])
			w.enter(q); hush.call(); w.cam.reset_smoothing(); flush.call(); await wait(2.6); await shot("%s_u_%s_grotto_in" % [tag, String(b).left(1)])
			for x in w.zone.pois:
				if String(x.kind) == "room" or (String(x.kind) == "chest" and int(x.get("cache", 0)) == 3):
					stand.call(Vector2(int(x.tx), int(x.ty))); hush.call(); flush.call(); await wait(2.6); await shot("%s_u_%s_grotto_%s" % [tag, String(b).left(1), String(x.kind)])
			w.leave()
	if "ore" in what:                                                   # a bed of each ore, and a lode of each rare vein, at noon and at night
		var want_beds := [["ore_coal", "swamp"], ["ore_coal", "tundra"], ["ore_mithril", "desert"], ["ore_adamant", "volcanic"], ["ore_adamant", "crystal"], ["ore_adamant", "tundra"], ["ore_salt", "tundra"], ["ore_salt", "coast"]]
		for wb in want_beds:
			var bed := {}
			for bd in w.ore_beds:
				if String(bd.id) == String(wb[0]) and String(bd.biome) == String(wb[1]): bed = bd; break
			if bed.is_empty(): print("WORLD4 no bed ", wb); continue
			if not w.zone.is_empty(): w.leave()
			w.arrive(String(wb[1])); hush.call(); stand.call(Vector2(int(bed.tx), int(bed.ty) + 4))
			for hr in [12.0, 22.5]:
				at_hour.call(hr); hush.call(); flush.call(); await wait(2.6); await shot("%s_o_%s_%s_%02d" % [tag, String(wb[0]).trim_prefix("ore_"), String(wb[1]), int(hr)])
		for vb in [["vein_gilt", "forest"], ["vein_prism", "coast"], ["vein_moon", "desert"], ["vein_star", "volcanic"], ["vein_star", "tundra"]]:
			var t: Vector2i = find.call(String(vb[1]), String(vb[0]), 0)
			if t.x < 0: print("WORLD4 no vein ", vb); continue
			if not w.zone.is_empty(): w.leave()
			w.arrive(String(vb[1])); hush.call(); stand.call(Vector2(t) + Vector2(0, 2))
			for hr in [12.0, 22.5]:
				at_hour.call(hr); hush.call(); flush.call(); await wait(2.6); await shot("%s_o_%s_%s_%02d" % [tag, String(vb[0]), String(vb[1]), int(hr)])
	if "close" in what:                                                 # every node, and the region's own things, in rows on each zone's ground, at noon and at night
		var rows := [["ore_iron", "ore_coal", "ore_mithril", "ore_adamant", "ore_salt", "vein_gilt", "vein_prism", "vein_moon", "vein_star", "rock_cave", "rock_stone"],
			["rock_obsidian", "rock_ash", "vent", "crop_yam", "tree_charred0", "tent_volcanic", "banner_volcanic"],
			["crystal_p", "crystal_c", "rock_glim", "flower_glow", "crop_starfruit", "minecart", "tree_crystaltree0", "tent_crystal", "banner_crystal"],
			["icespike", "rock_snow", "frostgrass", "bush_frost", "tree_snowpine0", "tree_snowpine1", "tent_tundra", "banner_tundra"]]
		var base_y := [-128.0, -44.0, 40.0, 150.0]
		for b in zones:
			if not w.zone.is_empty(): w.leave()
			w.arrive(String(b)); hush.call(); stand.call(Vector2(w.centers[b]) + Vector2(14, 20)); p.visible = false
			var made := []
			for ri in rows.size():
				var x := -300.0
				for id in rows[ri]:
					var m9: Dictionary = DB.props[id]; var s9 := Sprite2D.new(); s9.texture = DB.prop_tex(id); s9.centered = false; s9.offset = Vector2(-int(m9.w) / 2, -int(m9.h) + 2)
					x += float(m9.w) / 2.0 + 4.0; s9.position = (p.position + Vector2(x, float(base_y[ri]))).round(); x += float(m9.w) / 2.0 + 4.0
					if int(m9.h) >= 15: s9.add_child(Atmosphere.shadow(s9.texture, s9.offset))
					w.ents.add_child(s9); made.append(s9)
			for hr in [12.0, 22.5]:
				at_hour.call(hr); hush.call(); flush.call(); await wait(2.6); await shot("%s_c_%s_%02d" % [tag, String(b).left(1), int(hr)])
			for s9 in made: s9.queue_free()
			p.visible = true
	hud.visible = true; hud.toasts.visible = true


# ------------------------------------------------------------------ 0.92.0: the art overhaul indoors (cityin)
func _ci_put(w, type: String, t: Vector2i, rot := 0, lvl := 1) -> void:
	w.town.place_rot = rot; var why: String = w.town.can_place(type, t, rot, true)
	if why != "": print("CITYIN cannot place %s at %s: %s" % [type, str(t), why]); return
	w.town.place_at(type, t)
	if lvl > 1:
		var b: Dictionary = G.state.buildings[-1]; b["lvl"] = lvl; w.town.relook()
func _ci_layout(w, lv: int) -> void:
	## The same shop every run: what customers use on the shop floor, the stations in the back room and the loft, some decorations.
	for b in G.state.buildings.duplicate():
		if String(b.type) in ["town_hall", "mailbox"]: continue
		w.town._remove_node(b); G.state.buildings.erase(b)
	var fr: Rect2i = w.shop_rect(); var bk: Rect2i = w.back_rect(); var m: int = 1 if lv < 3 else (3 if lv < 6 else 5)
	var front := [["market_stall", 1, 3], ["market_stall", 1, 6], ["goods_rack", 5, 3], ["bargain_bin", 14, 6], ["singles_binder", 6, 6], ["d_fern", 0, 9], ["oak", 21, 9],
		["d_woven_rug", 9, 5], ["lamp", 13, 3], ["d_framed_card", 2, 0], ["d_poster", 11, 0], ["d_wall_clock", 13, 0]]
	if lv >= 3: front += [["deck_table", 19, 5], ["snack_bar", 22, 3], ["vending_machine", 28, 6], ["window_display", 23, 9], ["d_candle_cluster", 26, 3], ["d_realm_map", 8, 0], ["blossom", 29, 10], ["d_armchair", 26, 7]]
	if lv >= 6: front += [["trade_counter", 33, 3], ["preorder_desk", 37, 3], ["appraisal_desk", 33, 7], ["auction_block", 37, 7], ["tavern", 2, 10], ["museum", 32, 12], ["d_tapestry", 37, 0],
		["d_rag_rug", 42, 4], ["d_hearth", 42, 2], ["d_settle", 40, 5], ["d_barrel_table", 43, 5], ["d_kegs", 46, 2, 1], ["d_lantern_hook", 41, 0], ["d_antlers", 43, 0], ["d_shields", 46, 0],      # a tavern corner round the fireplace
		["d_star_rug", 42, 9], ["d_bookcase", 46, 8, 1], ["d_armchair", 44, 10], ["brazier", 45, 10], ["d_globe", 42, 11], ["d_candelabra", 46, 11], ["well", 40, 11]]      # and a reading nook by the bookcase
	for it in front: _ci_put(w, String(it[0]), fr.position + Vector2i(int(it[1]), int(it[2])), int(it[3]) if it.size() > 3 else 0, m if not Decor.is_decor(String(it[0])) else 1)
	var back := [["card_press", 1, 1], ["paper_mill", 5, 1], ["ink_vat", 9, 1], ["card_cutter", 12, 1], ["smelter", 1, 5], ["kitchen", 5, 5], ["craft_table", 9, 5]]
	if lv >= 3: back += [["tannery", 15, 4], ["loom", 19, 4], ["alchemist", 23, 1], ["pack_sealer", 26, 4], ["sleeve_cutter", 26, 8], ["storehouse", 1, 9], ["cottage", 5, 9]]
	if lv >= 6: back += [["mat_loom", 30, 1], ["binder_bench", 34, 1], ["restoration_table", 38, 1], ["mail_desk", 42, 1], ["grading_desk", 38, 5],
		["type_desk", 42, 5], ["cellar_hatch", 30, 9], ["library", 34, 9], ["townhouse", 39, 9], ["master_press", 1, 13], ["training_yard", 6, 13], ["crates", 8, 13]]
	for it in back: _ci_put(w, String(it[0]), bk.position + Vector2i(int(it[1]), int(it[2])), 0, m)
	if w.has_loft():
		var lf: Rect2i = w.loft_rect()
		for it in [["card_press", 7, 1, 4], ["paper_mill", 11, 1, 4], ["ink_vat", 15, 1, 4], ["card_cutter", 18, 1, 4], ["smelter", 22, 1, 2], ["kitchen", 26, 1, 3], ["alchemist", 30, 1, 3], ["loom", 34, 1, 3], ["tannery", 38, 1, 2]]:
			_ci_put(w, String(it[0]), lf.position + Vector2i(int(it[1]), int(it[2])), 0, int(it[3]))
func _cityin(w, hud, p) -> void:
	## 0.92.0 (cityin): every room inside, at fixed spots, at noon and at night: the shop at sizes 1, 3 and 6 with the same layout (shop floor,
	## back room, loft, upstairs), every shop in the city and the tavern, and a property. --tag= names the shots (before / after).
	var tag := "ci"; var lvs := [1, 3, 6]; var hids: Array = w.houses(); var lot := true; var hrs := [12.0, 18.6, 22.5]
	for a in OS.get_cmdline_user_args():                                # --lv=3 --houses=tavern,smith (or none) --nolot --hours=13: a shorter run while drawing
		if a.begins_with("--tag="): tag = a.split("=")[1]
		if a.begins_with("--lv="): lvs = Array(a.split("=")[1].split(",")).map(func(q): return int(q))
		if a.begins_with("--houses="): hids = [] if a.split("=")[1] == "none" else Array(a.split("=")[1].split(","))
		if a == "--nolot": lot = false
		if a.begins_with("--hours="): hrs = Array(a.split("=")[1].split(",")).map(func(q): return float(q))
	hud.close_window(false); hud.visible = false; hud.toasts.visible = false
	G.state.gold = 90000000; G.state["rep"] = 900000; G.state["charts"] = [1, 2, 3]
	for k in DB.ITEM_ORDER: G.state.items[k] = 99999
	var at_hour := func(hr: float) -> void: G.state.time = floor(G.state.time / DB.DAY_LEN) * DB.DAY_LEN + DB.DAY_LEN * hr / 24.0
	var look := func(at: Vector2) -> void: p.position = at; w._limits(); w.cam.reset_smoothing()
	if not w.in_shop(): w.enter_shop()
	for lv in lvs:
		G.state.hall_level = lv; G.state["loft"] = lv >= 6; w.rebuild_shop(); w.town.refresh_facade(); await wait(0.3)
		_ci_layout(w, lv); await wait(0.3)
		var fr: Rect2i = w.shop_rect(); var bk: Rect2i = w.back_rect()
		for hr in hrs:
			at_hour.call(hr)
			look.call(Vector2(fr.get_center()) * 16.0 + Vector2(0, 24)); await wait(2.2); await shot("%s_shop%d_front_%02d" % [tag, lv, int(hr)])
			look.call(Vector2(bk.get_center()) * 16.0 + Vector2(0, 8)); await wait(2.2); await shot("%s_shop%d_back_%02d" % [tag, lv, int(hr)])
			if lv == 6:
				look.call(Vector2(fr.position.x + 8, fr.position.y + 6) * 16.0); await wait(2.2); await shot("%s_shop%d_frontleft_%02d" % [tag, lv, int(hr)])
				look.call(Vector2(bk.position.x + 34, bk.position.y + 7) * 16.0); await wait(2.2); await shot("%s_shop%d_backright_%02d" % [tag, lv, int(hr)])
				var lf: Rect2i = w.loft_rect(); look.call(Vector2(lf.get_center()) * 16.0); await wait(2.2); await shot("%s_shop%d_loft_%02d" % [tag, lv, int(hr)])
			if lv == 3:
				var ur: Rect2i = w.up_rect(); look.call(Vector2(ur.get_center()) * 16.0 + Vector2(0, -40)); await wait(2.2); await shot("%s_up_%02d" % [tag, int(hr)])
				look.call(w.up_bed_spot(1) + Vector2(10, 20)); await wait(2.2); await shot("%s_bedroom_%02d" % [tag, int(hr)])
				look.call(Vector2(fr.get_center()) * 16.0 + Vector2(0, 24)); await wait(0.5)
	at_hour.call(13.0); w.leave(); await wait(0.4)
	for hid in hids:
		for hr in (hrs if hid in ["tavern", "smith", "bakery"] else [hrs[0]]):
			at_hour.call(hr); w.enter_house(hid, w.player.position); await wait(0.6); hud.close_window(false)
			var rr: Rect2i = w.house_rect(hid); look.call(Vector2((rr.position.x + rr.size.x / 2.0) * 16.0, (rr.position.y + rr.size.y - 2.5) * 16.0)); await wait(2.2)
			for tt in hud.toasts.get_children(): tt.queue_free()
			await shot("%s_house_%s_%02d" % [tag, hid, int(hr)]); w.leave(); await wait(0.3)
	if not lot: hud.visible = true; hud.toasts.visible = true; return
	at_hour.call(13.0); G.state.hall_level = 5; G.buy_lot("tannery"); G.set_works("tannery", "paper"); G.lot("tannery")["lvl"] = 5
	w.enter_house("lot_tannery", w.player.position); await wait(0.6)
	var lr: Rect2i = w.house_rect("lot_tannery"); look.call(Vector2((lr.position.x + lr.size.x / 2.0) * 16.0, (lr.position.y + lr.size.y - 3.0) * 16.0)); await wait(2.2)
	for tt in hud.toasts.get_children(): tt.queue_free()
	await shot("%s_lot_paper_13" % tag); at_hour.call(22.0); await wait(2.2); await shot("%s_lot_paper_22" % tag); w.leave(); await wait(0.3)
	hud.visible = true; hud.toasts.visible = true

func _w1_props_in(w, r: Rect2i) -> Array:
	## Every prop set down by hand in a rectangle of tiles: [id, tx, ty].
	var out := []
	for i in w.placed:
		var tx: int = int(i) % World.N; var ty: int = int(i) / World.N
		if r.has_point(Vector2i(tx, ty)): out.append([String(w.placed[i]), tx, ty])
	return out

func _world1(w, hud, p) -> void:
	## 0.92.0: region 1 (Greenmeadow, Thornwood, Emberleaf Vale) at fixed camera spots. --scan writes what stands where (zones, the Harvest Barrow,
	## the grottos) to PEEK_DIR for picking spots; otherwise each zone spot is shot at noon, golden hour and night, then the camps, every landmark,
	## the dungeon's mouth, inside it, a grotto in each zone and the two boss grounds. The same spots are shot from the untouched build.
	hud.close_window(false); hud.visible = false; hud.toasts.visible = false
	var zones := ["meadow", "forest", "autumn"]
	var at_hour := func(hr: float) -> void: G.state.time = floor(G.state.time / DB.DAY_LEN) * DB.DAY_LEN + DB.DAY_LEN * hr / 24.0
	var flush := func() -> void:
		w._update_chunks(true)
		while not w.bake_queue.is_empty(): w._bake(w.bake_queue.pop_front())
	var hush := func() -> void:
		w.spawn_t = 99999.0; w.weather = "clear"; w.weather_t = 99999.0; p.iframes = 99999.0
		for c in w.creatures:
			if is_instance_valid(c): c.queue_free()
		w.creatures.clear()
	if OS.get_cmdline_user_args().has("--scan"):
		var out := {"zones": {}, "pois": [], "grottos": [], "n": World.N, "zh": World.ZH, "order": DB.ground_order, "levels": {}}
		for zb in zones:
			var zi: int = w.order.find(zb); var y0: int = w.zone_y0(zi); out.levels[zb] = int(G.biome_level.get(zb, 1))
			for cy in range(y0 / 16, (y0 + World.ZH) / 16 + 1):
				for cx in World.N / 16: w._need(cx * 16, cy * 16)
			var rows := PackedByteArray(); rows.resize(World.N * World.ZH)
			for y in World.ZH:
				for x in World.N: rows[y * World.N + x] = w.ground[(y0 + y) * World.N + x]
			var fb := FileAccess.open(PEEK + "/w1_ground_%s.bin" % zb, FileAccess.WRITE); fb.store_buffer(rows); fb.close()
			var props := []
			for cy in range(y0 / 16, (y0 + World.ZH) / 16 + 1):
				for cx in World.N / 16:
					var k := Vector2i(cx, cy)
					if not w.chunk_props.has(k): w.chunk_props[k] = w._gen_props(k)
					for q in w.chunk_props[k]:
						if int(q.ty) >= y0 and int(q.ty) < y0 + World.ZH: props.append([String(q.id), int(q.tx), int(q.ty) - y0])
			out.zones[zb] = {"y0": y0, "props": props}
		for q in w.pois:
			if String(q.get("biome", "")) in zones: out.pois.append([String(q.kind), String(q.biome), int(q.tx), int(q.ty), String(q.get("name", "")), int(q.get("slot", -1))])
		var mo: Dictionary = w.mouth_of("autumn")
		if not mo.is_empty():
			w.enter(mo); hush.call()
			out["delve"] = {"rect": [w.zone.rect.position.x, w.zone.rect.position.y, w.zone.rect.size.x, w.zone.rect.size.y], "entry": [w.zone.entry.x, w.zone.entry.y], "hall": [w.zone.hall.x, w.zone.hall.y], "lair": [w.zone.lair.x, w.zone.lair.y],
				"rooms": w.zone.rooms.map(func(r): return [r.c.x, r.c.y, r.rx, r.ry, String(r.theme)]), "props": _w1_props_in(w, w.zone.rect)}
			w.leave()
		for q in w.pois:
			if String(q.kind) == "cave" and String(q.get("biome", "")) in zones:
				w.enter(q); hush.call()
				out.grottos.append({"biome": String(q.biome), "name": String(q.get("name", "")), "tx": int(q.tx), "ty": int(q.ty), "entry": [w.zone.entry.x, w.zone.entry.y], "rect": [w.zone.rect.position.x, w.zone.rect.position.y], "props": _w1_props_in(w, w.zone.rect)})
				w.leave()
		var fj := FileAccess.open(PEEK + "/w1_scan.json", FileAccess.WRITE); fj.store_string(JSON.stringify(out)); fj.close()
		print("WORLD1 scan done"); return
	# ---- the shots. Spots are in tiles (picked from the scan); a spot "lm:<id>" is the first of that landmark in region 1
	var spots := {"meadow": [Vector2i(0, 0)], "forest": [Vector2i(0, 0)], "autumn": [Vector2i(0, 0)]}
	var plan: Dictionary = {}
	var fp := PEEK + "/w1_spots.json"
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--spots="): fp = a.split("=")[1]
	if FileAccess.file_exists(fp): plan = JSON.parse_string(FileAccess.get_file_as_string(fp))
	var what := "zones,camps,landmarks,mouth,delve,grottos,arenas"; var tag := "w1"
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--what="): what = a.split("=")[1]
		if a.begins_with("--tag="): tag = a.split("=")[1]
	var stand := func(zb: String, t: Vector2i, free := true) -> void:
		if not w.zone.is_empty(): w.leave()
		if w.isle_at(p.position) != zb: w.arrive(zb)
		hush.call()
		var at := Vector2(t.x * 16 + 8, t.y * 16 + 8)
		p.position = w._free_near(at) if free else at; w._limits(); w._update_chunks(true); w.cam.reset_smoothing()
	var snap := func(name: String, hours: Array) -> void:
		for hr in hours:
			at_hour.call(float(hr)); hush.call(); flush.call(); await wait(2.6); await shot("%s_%s_%02d" % [tag, name, int(hr)])
	for sec in ["zones", "camps", "landmarks", "mouth", "arenas"]:
		if not sec in what or not plan.has(sec): continue
		for e in plan[sec]:
			var zb := String(e[1]); var t := Vector2i(int(e[2]), int(e[3])); var hrs: Array = e[4]; var show_hero: bool = e.size() < 6 or bool(e[5])
			await stand.call(zb, t, show_hero); p.visible = show_hero
			await snap.call(String(e[0]), hrs)
			p.visible = true
	if "delve" in what:
		var mo: Dictionary = w.mouth_of("autumn")
		if not mo.is_empty():
			if not w.zone.is_empty(): w.leave()
			if w.isle_at(p.position) != "autumn": w.arrive("autumn")
			hush.call(); p.position = Vector2(int(mo.tx) * 16 + 8, (int(mo.ty) + 1) * 16 + 8); w._limits(); await wait(0.5); w.enter(mo); hush.call(); w.cam.reset_smoothing(); flush.call()
			await wait(2.6); await shot("%s_delve_in" % tag)
			var dz: Dictionary = w.zone
			for ri in [0, 2, 5]:
				p.position = w._free_near(Vector2(dz.rooms[ri].c.x * 16 + 8, dz.rooms[ri].c.y * 16 + 8)); w._limits(); w._update_chunks(true); w.cam.reset_smoothing(); hush.call(); flush.call(); await wait(2.6); await shot("%s_delve_r%d" % [tag, ri])
			p.position = w._free_near(Vector2(int(dz.lair.x) * 16 + 8, (int(dz.lair.y) + 14) * 16 + 8)); w._limits(); w._update_chunks(true); w.cam.reset_smoothing(); hush.call(); flush.call(); await wait(2.6); await shot("%s_delve_gate" % tag)
			w.leave()
	if "grottos" in what:
		var done := {}
		for q in w.pois:
			if String(q.kind) != "cave" or not String(q.get("biome", "")) in zones or done.has(String(q.biome)): continue
			done[String(q.biome)] = true
			if not w.zone.is_empty(): w.leave()
			if w.isle_at(p.position) != String(q.biome): w.arrive(String(q.biome))
			hush.call(); w.enter(q); hush.call(); w.cam.reset_smoothing(); flush.call(); await wait(2.6); await shot("%s_grotto_%s" % [tag, String(q.biome)])
			var gz: Dictionary = w.zone; var mid := Vector2(gz.rect.position.x + 64, gz.rect.position.y + 64) * 16.0
			p.position = w._free_near(mid); w._limits(); w._update_chunks(true); w.cam.reset_smoothing(); hush.call(); flush.call(); await wait(2.6); await shot("%s_grotto_%s_mid" % [tag, String(q.biome)])
			w.leave()
	hud.visible = true; hud.toasts.visible = true

class FieldSheet extends Control:
	## 0.92.0 (cr1): every Greenlands species as the card field draws it (DB.draw_creature into a 76 x 58 slot, up to 3x): idle, wind-up,
	## strike and hurt, in its five forms' first.
	var ids := []
	func _draw() -> void:
		draw_rect(Rect2(Vector2.ZERO, size), Color("3a4a32"))
		for i in ids.size():
			var x0 := (i % 8) * 80 + 2; var y0 := (i / 8) * 88 + 2
			for k in 4:
				var fr: int = [0, 6, 7, 8][k]; var r := Rect2(x0 + (k % 2) * 39, y0 + (k / 2) * 40 + 8, 38, 30)
				draw_rect(r, Color("4c6040")); DB.draw_creature(self, ids[i], 0, fr, r, Color.WHITE, false, 3)
			draw_string(ThemeDB.fallback_font, Vector2(x0 + 1, y0 + 7), String(ids[i]).substr(0, 15), HORIZONTAL_ALIGNMENT_LEFT, -1, 7, Color(1, 1, 1, 0.9))

func _cr1(w, hud, p) -> void:
	## 0.92.0 (cr1): the Greenlands' creatures, folk and bosses (Greenmeadow, Thornwood, Emberleaf Vale) at fixed spots, the same picture every
	## run, so the untouched build can be shot the same way for before | after: each zone's eight creatures and five folk in a line-up at noon,
	## golden hour and night; the sizes (runt, common, giant, alpha); a fight (wind-up, strike, hurt); the folk's camp at each dungeon mouth;
	## a dungeon room with an elite; each boss in its lair; the two mounts ridden; the card field's view of every species.
	## --what=lineup,sizes,fight,camp,dungeon,bosses,mounts,field picks parts.
	var what := "lineup,sizes,fight,camp,dungeon,bosses,mounts,field"
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--what="): what = a.split("=")[1]
	hud.close_window(false); hud.visible = false; hud.toasts.visible = false
	var at_hour := func(hr: float) -> void: G.state.time = floor(G.state.time / DB.DAY_LEN) * DB.DAY_LEN + DB.DAY_LEN * hr / 24.0
	var hush := func() -> void:                                         # nothing wanders in: the same picture every run
		w.spawn_t = 99999.0; w.weather = "clear"; w.weather_t = 99999.0; p.iframes = 99999.0
		for c in w.creatures:
			if is_instance_valid(c) and not c.has_meta("pinned"): c.queue_free()
		w.creatures = w.creatures.filter(func(c): return is_instance_valid(c) and c.has_meta("pinned"))
	var clear := func() -> void:
		for c in w.creatures:
			if is_instance_valid(c): c.queue_free()
		w.creatures.clear()
	var pin := func(inst: Dictionary, at: Vector2):                    # stood still where it is put: it keeps the frame it is given
		var c = w.spawn_creature(inst, w._free_near(at))
		c.set_meta("pinned", true)
		c.set_physics_process(false)
		c.face = 1.0
		c._look(0.0, false)
		return c
	var stand := func(b: String, at: Vector2) -> void:
		if not w.zone.is_empty(): w.leave()
		w.arrive(b)
		hush.call()
		clear.call()
		p.position = w._free_near(at)
		w._limits()
		w._update_chunks(true)
		w.cam.reset_smoothing()
	var kin := {"meadow": ["meadow_hopper", "thistle_boar", "clover_stag", "dew_slime", "bramble_hen", "burrow_fox", "honey_beetle", "pasture_ram"],
		"forest": ["moss_wolf", "capling", "bark_stumpkin", "hollow_owl", "thorn_spider", "fern_raptor", "elder_bear", "gloom_bat"],
		"autumn": ["leaf_hare", "acorn_squirrel", "maple_stag", "harvest_boar", "gourd_golem", "ember_owl", "thorn_fox", "scarecrow"]}
	var folk := {"meadow": ["foe_poacher", "foe_snarer", "foe_poacher_captain", "foe_mauler", "foe_hornet"],
		"forest": ["foe_goblin", "foe_goblin_spear", "foe_goblin_shaman", "foe_lurker", "foe_stump"],
		"autumn": ["foe_scarecrow", "foe_crowcaller", "foe_harvest_king", "foe_gourd", "foe_murdercrow"]}
	var mid := func(b: String) -> Vector2: return (Vector2(w.centers[b]) + Vector2(0.5, 12.0)) * DB.TILE
	if "lineup" in what:                                                # each zone's creatures in a row, its folk in front of them, the hero between
		for b in kin:
			stand.call(b, mid.call(b))
			for k in 8: pin.call({"sp": kin[b][k], "v": 0, "mods": [], "lvl": 3}, p.position + Vector2(-252 + k * 72, -46))
			for k in 5: pin.call({"sp": folk[b][k], "v": 0, "mods": [], "lvl": 3}, p.position + Vector2(-200 + k * 100, 78))
			for hr in [12.0, 18.6, 22.5]:
				at_hour.call(hr); hush.call(); await wait(2.6); await shot("cr1_%s_%02d" % [b, int(hr)])
	if "sizes" in what:                                                 # runt, common, giant and alpha (a giant made a boss): drawn at each size, not scaled
		stand.call("meadow", mid.call("meadow"))
		var rows := [["burrow_fox", -122], ["thistle_boar", -52], ["elder_bear", 40], ["foe_goblin", 140]]
		for r in rows:
			var cols := [[["runt"], false], [[], false], [["giant"], false], [["giant", "elder"], true]]
			for k in 4: pin.call({"sp": r[0], "v": 0, "mods": cols[k][0], "lvl": 3, "boss": cols[k][1]}, p.position + Vector2(-230 + k * 150, float(r[1])))
		at_hour.call(12.0); hush.call(); await wait(2.6); await shot("cr1_sizes_12")
	if "fight" in what:                                                 # the hero among wind-ups, a strike and a creature struck
		stand.call("meadow", mid.call("meadow") + Vector2(0, -96))        # on the open road north of the line-up: nothing stands in front of them
		var set_up := [["moss_wolf", Vector2(-76, -6), "wind"], ["foe_goblin", Vector2(64, -6), "strike"], ["thorn_fox", Vector2(-40, 40), "hurt"], ["foe_goblin_spear", Vector2(120, 34), "wind2"], ["elder_bear", Vector2(10, -62), "follow"]]
		for q in set_up:
			var c = pin.call({"sp": q[0], "v": 0, "mods": [], "lvl": 3}, p.position + q[1])
			c.face = -1.0 if q[1].x > 0 else 1.0
			match String(q[2]):
				"wind": c.state = Creature.S_WINDUP; c.wind_total = 1.0; c.wind = 0.3
				"wind2": c.state = Creature.S_WINDUP; c.wind_total = 1.0; c.wind = 0.75
				"strike": c.strike_t = 0.25
				"hurt": c.recoil = 0.7; c.recoil_dir = -1.0
				"follow": c.strike_t = 0.1
			c._look(0.0, false)
		for hr in [12.0, 22.5]:
			at_hour.call(hr); hush.call(); await wait(2.6); await shot("cr1_fight_%02d" % int(hr))
	var poi_of := func(b: String, kinds: Array) -> Dictionary:          # a zone's place of one of these kinds (its places are known once you are in it)
		for q in w.pois:
			if String(q.get("biome", "")) == b and String(q.kind) in kinds and not (String(q.kind) == "hold" and q.get("arena", false)): return q
		return {}
	if "camp" in what:                                                  # each zone's folk at their camp (the hold; in Emberleaf Vale the camp at the dungeon's mouth)
		for b in kin:
			if not w.zone.is_empty(): w.leave()
			w.arrive(b); var cp: Dictionary = poi_of.call(b, ["mouth"] if b == "autumn" else ["hold"])
			if cp.is_empty(): print("CR1 no camp in ", b); continue
			stand.call(b, Vector2(int(cp.tx) * 16 + 8, (int(cp.ty) + 4) * 16 + 8))
			for k in 5: pin.call({"sp": folk[b][k], "v": 0, "mods": [], "lvl": 3}, p.position + Vector2(-150 + k * 75, -20 + (k % 2) * 40))
			at_hour.call(21.5); hush.call(); await wait(2.6); await shot("cr1_camp_%s" % b)
	if "dungeon" in what:                                               # inside the region's dungeon (only its last zone has one): a room with its band and an elite (a giant)
		if not w.zone.is_empty(): w.leave()
		w.arrive("autumn"); hush.call(); var mo: Dictionary = w.mouth_of("autumn")
		p.position = Vector2(int(mo.tx) * 16 + 8, (int(mo.ty) + 1) * 16 + 8); w._limits(); await wait(0.5); w.enter(mo); hush.call(); clear.call()
		p.position = w._free_near(Vector2(w.zone.rooms[1].c.x * 16 + 8, w.zone.rooms[1].c.y * 16 + 8)); w._limits(); w._update_chunks(true); w.cam.reset_smoothing()
		var band: Array = folk["autumn"] + folk["forest"]
		pin.call({"sp": "foe_harvest_king", "v": 0, "mods": ["giant"], "lvl": 3}, p.position + Vector2(0, -70))
		for k in 4: pin.call({"sp": band[k], "v": 0, "mods": [], "lvl": 3}, p.position + Vector2(-150 + k * 100, 50 - (k % 2) * 110))
		hush.call(); await wait(2.6); await shot("cr1_dungeon_autumn")
		w.leave()
	if "bosses" in what:                                                # the Slime King and the Hollow Stag on their own ground (noon, night), the Harvest Warden in its lair; then a wind-up
		for b in kin:
			if not w.zone.is_empty(): w.leave()
			w.arrive(b); hush.call(); var at_b := Vector2.ZERO
			if b == "autumn":
				var mo2: Dictionary = w.mouth_of(b)
				p.position = Vector2(int(mo2.tx) * 16 + 8, (int(mo2.ty) + 1) * 16 + 8); w._limits(); await wait(0.5); w.enter(mo2); hush.call(); clear.call()
				at_b = Vector2(w.zone.lair) * 16.0 + Vector2(8, 8)
			else:
				G.state.poi["isle_" + b] = int(G.state.day)                    # beaten today: its own ground does not raise a second one while we shoot
				var ar: Dictionary = poi_of.call(b, ["arena"])
				if ar.is_empty(): print("CR1 no arena in ", b); continue
				at_b = Vector2(int(ar.tx) * 16 + 8, int(ar.ty) * 16 + 8); clear.call()
			p.position = w._free_near(at_b + Vector2(0, 90)); w._limits(); w._update_chunks(true); w.cam.reset_smoothing()
			var bs = pin.call({"sp": String(DB.ISLE_BOSS[b]), "v": 0, "mods": ["elder"], "lvl": 5, "boss": true, "tag": "isle_" + b, "look": 0}, at_b)
			for hr in ([12.0, 22.5] if b != "autumn" else [12.0]):
				at_hour.call(hr); hush.call(); await wait(2.6); await shot("cr1_boss_%s_%02d" % [b, int(hr)])
			bs.state = Creature.S_WINDUP; bs.wind_total = 1.0; bs.wind = 0.75; bs._look(0.0, false); await wait(0.3); await shot("cr1_boss_%s_wind" % b)
			G.state.poi.erase("isle_" + b); bs.queue_free(); w.creatures.erase(bs)
			if not w.zone.is_empty(): w.leave()
	if "mounts" in what:                                                # the Elder Bear and the Maple Stag ridden: side on, toward us, away
		if not w.zone.is_empty(): w.leave()
		w.arrive("meadow"); at_hour.call(12.0); hush.call(); var spot: Vector2 = (Vector2(w.centers["city"]) + Vector2(0.5, 4.5)) * DB.TILE
		p.position = spot; await wait(1.0)
		for id in ["elder_bear", "maple_stag"]:
			G.state.player["mounts"] = [id]; G.state.player["mount"] = id; p.position = spot; p.state = Player.MOVE; w.cam.reset_smoothing(); await wait(0.2)
			await wait(0.5)
			for view in [["r", Vector2.RIGHT], ["d", Vector2.DOWN], ["u", Vector2.UP]]:
				p.position = spot; p.auto_aim = view[1]; await wait(0.45); await shot("cr1_mount_%s_%s" % [id, String(view[0])])
			await wait(0.3)
		p.auto_aim = Vector2.ZERO
	if "field" in what:                                                 # how the card field draws each of them
		var fs := FieldSheet.new(); var all_ids := []
		for b in kin: all_ids.append_array(kin[b])
		all_ids.append_array(["boss_king_slime", "boss_hollow_stag", "boss_autumn"])
		fs.ids = all_ids; fs.size = Vector2(640, 360); fs.position = Vector2.ZERO; fs.z_index = 100
		var cl := CanvasLayer.new(); cl.layer = 100; add_child(cl); cl.add_child(fs); await wait(0.3); await shot("cr1_field"); cl.queue_free()
	hud.visible = true; hud.toasts.visible = true

class Cr2FieldSheet extends Control:
	## 0.92.0 (cr2): Tidelands species as the cards show them, from their world sheets: the card field (DB.draw_creature into a 76 x 58
	## slot, up to 3x) at idle, wind-up, strike and hurt; or, with thumb set, a card's small picture (32 x 31, up to 2x) for each staging:
	## stand, stride, front, pack, charge and pounce (CardArt.frame_of). Anything cut off at the box's edge shows here.
	var ids := []
	var thumb := false
	func _draw() -> void:
		draw_rect(Rect2(Vector2.ZERO, size), Color("2e3a36"))
		var frs: Array = [0, 3, 11, 1, 7, 9] if thumb else [0, 6, 7, 8]
		var cw := 34 if thumb else 78; var chh := 40 if thumb else 60; var per := 3 if thumb else 2
		for i in ids.size():
			var x0 := (i % per) * (cw * frs.size() + 8) + 4; var y0 := (i / per) * (chh + 10) + 12
			for k in frs.size():
				var r := Rect2(x0 + k * cw, y0, cw - 2, chh - 2); draw_rect(r, Color("4a5c50"))
				var into := Rect2(r.position + Vector2(0, chh - 2 - 31), Vector2(32, 31)) if thumb else Rect2(r.position, Vector2(76, 58))
				DB.draw_creature(self, ids[i], 0, frs[k], into, Color.WHITE, false, 2 if thumb else 3)
			draw_string(ThemeDB.fallback_font, Vector2(x0 + 1, y0 - 2), String(ids[i]), HORIZONTAL_ALIGNMENT_LEFT, -1, 8, Color(1, 1, 1, 0.9))

func _cr2(w, hud, p) -> void:
	## 0.92.0 (cr2): the Tidelands' creatures, folk and bosses (Saltwind Coast, Mirefen, Sporehollow) at fixed spots, the same picture every
	## run, so the untouched build can be shot the same way for before | after: each zone's eight creatures and five enemies in a line-up at
	## noon, golden hour and night; every form; the sizes (runt, common, giant, alpha); a fight; the camp of each zone's folk by day and by
	## night; a fight in the Mycelium Deeps (region 2's dungeon); each boss where it is met (the Tide Mother and Old Snapjaw on their own
	## ground, the Elder Morel in its lair), standing and winding up; the cards' view of every species.
	## --what=lineup,forms,sizes,fight,camp,dungeon,bosses,field picks parts.
	var what := "lineup,forms,sizes,fight,camp,dungeon,bosses,field"
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--what="): what = a.split("=")[1]
	hud.close_window(false); hud.visible = false; hud.toasts.visible = false
	var at_hour := func(hr: float) -> void: G.state.time = floor(G.state.time / DB.DAY_LEN) * DB.DAY_LEN + DB.DAY_LEN * hr / 24.0
	var hush := func() -> void:                                         # nothing wanders in: the same picture every run
		w.spawn_t = 99999.0; w.weather = "clear"; w.weather_t = 99999.0; p.iframes = 99999.0
		for c in w.creatures:
			if is_instance_valid(c) and not c.has_meta("pinned"): c.queue_free()
		w.creatures = w.creatures.filter(func(c): return is_instance_valid(c) and c.has_meta("pinned"))
	var clear := func() -> void:
		for c in w.creatures:
			if is_instance_valid(c): c.queue_free()
		w.creatures.clear()
	var pin := func(inst: Dictionary, at: Vector2):                    # stood still where it is put: it keeps the frame it is given
		var c = w.spawn_creature(inst, w._free_near(at))
		c.set_meta("pinned", true); c.set_physics_process(false); c.face = 1.0; c._look(0.0, false)
		return c
	var pose := func(c, how: String) -> void:                          # a moment of a fight, held
		match how:
			"wind": c.state = Creature.S_WINDUP; c.wind_total = 1.0; c.wind = 0.3
			"wind2": c.state = Creature.S_WINDUP; c.wind_total = 1.0; c.wind = 0.75
			"strike": c.strike_t = 0.25
			"follow": c.strike_t = 0.1
			"hurt": c.recoil = 0.7; c.recoil_dir = -1.0
		c._look(0.0, false)
	var stand := func(b: String, at: Vector2) -> void:
		if not w.zone.is_empty(): w.leave()
		w.arrive(b); hush.call(); clear.call()
		p.position = w._free_near(at); w._limits(); w._update_chunks(true); w.cam.reset_smoothing()
	var poi_of := func(b: String, kind: String) -> Dictionary:         # a zone's camp ("hold", not a boss's ground) or a boss's ground ("arena")
		for q in w.pois:
			if String(q.kind) == kind and String(q.get("biome", "")) == b and not (kind == "hold" and q.get("arena", false)): return q
		return {}
	var kin := {"coast": ["tide_crab", "salt_gull", "shore_seal", "reef_jelly", "tidepool_snail", "surf_otter", "sea_serpent", "harbor_pelican"],
		"swamp": ["bog_toad", "mire_slime", "reed_heron", "marsh_snapper", "mud_eel", "lantern_jelly", "bloom_shambler", "fen_croc"],
		"fungal": ["glow_capling", "spore_slime", "mycelid", "puff_moth", "rot_toad", "stalker_spider", "shelf_tortoise", "elder_morel"]}
	var folk := {}
	for b in kin: folk[b] = [G.zone_foe(b, "f1"), G.zone_foe(b, "f2"), G.zone_foe(b, "f3"), G.zone_foe(b, "mA"), G.zone_foe(b, "mB")]
	var mid := func(b: String) -> Vector2: return (Vector2(w.centers[b]) + Vector2(0.5, 12.0)) * DB.TILE
	if "lineup" in what:                                                # each zone's creatures in a row, its enemies in front of them, the hero between
		for b in kin:
			stand.call(b, mid.call(b))
			for k in 8: pin.call({"sp": kin[b][k], "v": 0, "mods": [], "lvl": 3}, p.position + Vector2(-252 + k * 72, -46))
			for k in 5: pin.call({"sp": folk[b][k], "v": 0, "mods": [], "lvl": 3}, p.position + Vector2(-200 + k * 100, 78))
			for hr in [12.0, 18.6, 22.5]:
				at_hour.call(hr); hush.call(); await wait(2.6); await shot("cr2_%s_%02d" % [b, int(hr)])
	if "forms" in what:                                                 # every form, four species to a picture: common, Wildmark, Pale or Dusk, the element, Gilded
		for b in kin:
			for half in 2:
				stand.call(b, mid.call(b))
				for r in 4:
					for v in 5: pin.call({"sp": kin[b][half * 4 + r], "v": v, "mods": [], "lvl": 3}, p.position + Vector2(-220 + v * 110, -112 + r * 82))
				at_hour.call(12.0); hush.call(); await wait(2.6); await shot("cr2_forms_%s_%d" % [b, half])
	if "sizes" in what:                                                 # runt, common, giant and alpha (a giant made a boss)
		stand.call("coast", mid.call("coast"))
		var rows := [["tide_crab", -122], ["surf_otter", -52], ["foe_deckhand", 40], ["fen_croc", 140]]
		for r in rows:
			var cols := [[["runt"], false], [[], false], [["giant"], false], [["giant", "elder"], true]]
			for k in 4: pin.call({"sp": r[0], "v": 0, "mods": cols[k][0], "lvl": 3, "boss": cols[k][1]}, p.position + Vector2(-230 + k * 150, float(r[1])))
		at_hour.call(12.0); hush.call(); await wait(2.6); await shot("cr2_sizes_12")
	if "fight" in what:                                                 # the hero among wind-ups, a strike, a follow-through and a creature struck
		stand.call("swamp", mid.call("swamp"))
		var set_up := [["fen_croc", Vector2(-80, -10), "wind"], ["foe_lizard", Vector2(70, -10), "strike"], ["bog_toad", Vector2(-60, 60), "hurt"], ["foe_gulper", Vector2(80, 60), "wind2"], ["reed_heron", Vector2(0, -80), "follow"]]
		for q in set_up:
			var c = pin.call({"sp": q[0], "v": 0, "mods": [], "lvl": 3}, p.position + q[1])
			c.face = -1.0 if q[1].x > 0 else 1.0; pose.call(c, String(q[2]))
		for hr in [12.0, 22.5]:
			at_hour.call(hr); hush.call(); await wait(2.6); await shot("cr2_fight_%02d" % int(hr))
	if "camp" in what:                                                  # each zone's folk at their camp, by day and by night
		for b in kin:
			var hq: Dictionary = poi_of.call(b, "hold")
			if hq.is_empty(): print("CR2 no camp in ", b); continue
			stand.call(b, Vector2(int(hq.tx) * 16 + 8, (int(hq.ty) + 4) * 16 + 8))
			for k in 5: pin.call({"sp": folk[b][k], "v": 0, "mods": [], "lvl": 3}, p.position + Vector2(-150 + k * 75, -20 + (k % 2) * 40))
			for hr in [12.0, 21.5]:
				at_hour.call(hr); hush.call(); await wait(2.6); await shot("cr2_camp_%s_%02d" % [b, int(hr)])
	if "dungeon" in what:                                               # the Mycelium Deeps: a room with its band, an elite (a giant) and a fight going on
		var mo: Dictionary = w.mouth_of("fungal")
		if mo.is_empty(): print("CR2 no dungeon in fungal")
		else:
			if not w.zone.is_empty(): w.leave()
			w.arrive("fungal"); hush.call()
			p.position = Vector2(int(mo.tx) * 16 + 8, (int(mo.ty) + 1) * 16 + 8); w._limits(); await wait(0.5); w.enter(mo); hush.call(); clear.call()
			p.position = w._free_near(Vector2(w.zone.rooms[1].c.x * 16 + 8, w.zone.rooms[1].c.y * 16 + 8)); w._limits(); w._update_chunks(true); w.cam.reset_smoothing()
			var band: Array = folk["fungal"]
			var el = pin.call({"sp": band[0], "v": 0, "mods": ["giant"], "lvl": 3}, p.position + Vector2(0, -70))
			var hows := ["wind", "strike", "hurt", "wind2"]
			for k in 4:
				var c = pin.call({"sp": band[k + 1], "v": 0, "mods": [], "lvl": 3}, p.position + Vector2(-150 + k * 100, 50 - (k % 2) * 110))
				c.face = -1.0 if k >= 2 else 1.0; pose.call(c, hows[k])
			pose.call(el, "follow")
			hush.call(); await wait(2.6); await shot("cr2_dungeon_fungal")
			w.leave()
	if "bosses" in what:                                                # each boss where it is met, standing, winding up (its telegraph) and striking
		for b in kin:
			var lair := Vector2.ZERO
			if b == "fungal":
				var mo: Dictionary = w.mouth_of(b)
				if mo.is_empty(): continue
				if not w.zone.is_empty(): w.leave()
				w.arrive(b); hush.call()
				p.position = Vector2(int(mo.tx) * 16 + 8, (int(mo.ty) + 1) * 16 + 8); w._limits(); await wait(0.5); w.enter(mo); hush.call(); clear.call()
				lair = Vector2(w.zone.lair) * 16.0 + Vector2(8, 8)
				p.position = w._free_near(lair + Vector2(0, 90)); w._limits(); w._update_chunks(true); w.cam.reset_smoothing()
			else:
				var aq: Dictionary = poi_of.call(b, "arena")
				if aq.is_empty(): print("CR2 no boss ground in ", b); continue
				lair = Vector2(int(aq.tx) * 16 + 8, int(aq.ty) * 16 + 8)
				stand.call(b, lair + Vector2(0, 90))
			hush.call(); clear.call()
			var bs = pin.call({"sp": String(DB.ISLE_BOSS[b]), "v": 0, "mods": ["elder"], "lvl": 5, "boss": true, "tag": "isle_" + b, "look": 0}, lair)
			for hr in ([12.0, 22.5] if b != "fungal" else [12.0]):
				at_hour.call(hr); hush.call(); await wait(2.6); await shot("cr2_boss_%s_%02d" % [b, int(hr)])
			pose.call(bs, "wind2"); await wait(0.3); await shot("cr2_boss_%s_wind" % b)
			bs.state = Creature.S_IDLE; pose.call(bs, "strike"); await wait(0.1); await shot("cr2_boss_%s_strike" % b)
			if not w.zone.is_empty(): w.leave()
	if "field" in what:                                                 # how the cards draw each of them: the field, then the small pictures
		var all_ids := []
		for b in kin: all_ids.append_array(kin[b])
		all_ids.append_array(["boss_coast", "boss_swamp", "boss_fungal"])
		var cl := CanvasLayer.new(); cl.layer = 100; add_child(cl)
		for pg in 3:
			var fs := Cr2FieldSheet.new(); fs.ids = all_ids.slice(pg * 10, pg * 10 + 10); fs.size = Vector2(640, 360); cl.add_child(fs)
			await wait(0.3); await shot("cr2_field%d" % pg); fs.queue_free()
		for pg in 2:
			var ts := Cr2FieldSheet.new(); ts.thumb = true; ts.ids = all_ids.slice(pg * 21, pg * 21 + 21); ts.size = Vector2(640, 360); cl.add_child(ts)
			await wait(0.3); await shot("cr2_thumbs%d" % pg); ts.queue_free()
		cl.queue_free()
	hud.visible = true; hud.toasts.visible = true

class Cr4Field extends Control:
	## 0.92.0 (cr4): every High Reaches species as the card field draws it (DB.draw_creature into a slot, up to 3x): idle, wind-up, strike
	## and hurt, each in its first form.
	var ids := []
	func _draw() -> void:
		draw_rect(Rect2(Vector2.ZERO, size), Color("323a48"))
		for i in ids.size():
			var x0 := (i % 8) * 80 + 2; var y0 := (i / 8) * 72 + 2
			for k in 4:
				var fr: int = [0, 6, 7, 8][k]; var r := Rect2(x0 + (k % 2) * 39, y0 + (k / 2) * 31 + 8, 38, 30)
				draw_rect(r, Color("46506a")); DB.draw_creature(self, ids[i], 0, fr, r, Color.WHITE, false, 3)
			draw_string(ThemeDB.fallback_font, Vector2(x0 + 1, y0 + 7), String(ids[i]).substr(0, 15), HORIZONTAL_ALIGNMENT_LEFT, -1, 7, Color(1, 1, 1, 0.9))

func _cr4(w, hud, p) -> void:
	## 0.92.0 (cr4): the High Reaches' creatures, enemies and bosses (Frostreach, Emberfall, Glimmer Highlands), and the deep bosses that guard
	## no island, at fixed spots: the same picture every run, so the untouched build can be shot the same way for before | after. Each zone's
	## eight creatures and five enemies in a line-up at noon, golden hour and night; all five forms of each creature at noon; a fight (wind-up,
	## strike, hurt) at noon and night; the enemies' camp at each dungeon mouth at noon and night; a dungeon room with its band and an elite;
	## each zone's boss in its lair, then winding up; the deep bosses and the Hollow King underground; the two mounts ridden; the card field.
	## The caves' and the ruins' creatures (which live under every region) in a cave and in a dungeon room, and in their five forms.
	## --what=lineup,forms,fight,camp,dungeon,bosses,deep,under,mounts,field picks parts.
	var what := "lineup,forms,fight,camp,dungeon,bosses,deep,under,mounts,field"
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--what="): what = a.split("=")[1]
	hud.close_window(false); hud.visible = false; hud.toasts.visible = false
	var at_hour := func(hr: float) -> void: G.state.time = floor(G.state.time / DB.DAY_LEN) * DB.DAY_LEN + DB.DAY_LEN * hr / 24.0
	var hush := func() -> void:                                         # nothing wanders in: the same picture every run
		w.spawn_t = 99999.0; w.weather = "clear"; w.weather_t = 99999.0; p.iframes = 99999.0
		for c in w.creatures:
			if is_instance_valid(c) and not c.has_meta("pinned"): c.queue_free()
		w.creatures = w.creatures.filter(func(c): return is_instance_valid(c) and c.has_meta("pinned"))
	var clear := func() -> void:
		for c in w.creatures:
			if is_instance_valid(c): c.queue_free()
		w.creatures.clear()
	var pin := func(inst: Dictionary, at: Vector2):                    # stood still where it is put, facing right: it keeps the frame it is given
		var c = w.spawn_creature(inst, w._free_near(at))
		c.set_meta("pinned", true); c.set_physics_process(false); c.face = 1.0; c._look(0.0, false)
		return c
	var stand := func(b: String, at: Vector2) -> void:
		if not w.zone.is_empty(): w.leave()
		w.arrive(b); hush.call(); clear.call()
		p.position = w._free_near(at); w._limits(); w._update_chunks(true); w.cam.reset_smoothing()
	var down := func(b: String) -> bool:                                # into the zone's dungeon, at its first room; false if the zone has none
		if not w.zone.is_empty(): w.leave()
		w.arrive(b); hush.call(); var mo: Dictionary = w.mouth_of(b)
		if mo.is_empty(): return false
		p.position = Vector2(int(mo.tx) * 16 + 8, (int(mo.ty) + 1) * 16 + 8); w._limits(); await wait(0.5); w.enter(mo); hush.call(); clear.call()
		return true
	var kin := {"tundra": ["snow_hare", "frost_lynx", "tusk_seal", "ice_golem", "woolly_yak", "rime_wisp", "snowcap_penguin", "winter_elk"],
		"volcanic": ["cinder_imp", "magma_slime", "ash_hound", "ember_salamander", "lava_golem", "soot_bat", "furnace_beetle", "ember_drake"],
		"crystal": ["shard_lizard", "prism_moth", "crystal_golem", "geode_crab", "glimmer_wisp", "quartz_ram", "star_stag", "gem_serpent"]}
	var folk := {"tundra": ["foe_rimestalker", "foe_troll", "foe_troll_chief", "foe_yeti", "foe_chillwraith"],
		"volcanic": ["foe_cultist", "foe_cinder", "foe_pyre_priest", "foe_magmahound", "foe_slaggolem"],
		"crystal": ["foe_ghoul", "foe_cutter", "foe_baron", "foe_shardstalker", "foe_prismeye"]}
	var under := {"cave": ["cave_bat", "ore_crawler", "blind_newt", "stalag_crab", "gloom_slime", "tunnel_worm"],
		"ruin": ["rust_knight", "tomb_scarab", "candle_wisp", "mimic", "gargoyle", "archive_serpent"]}
	var mid := func(b: String) -> Vector2: return (Vector2(w.centers[b]) + Vector2(0.5, 12.0)) * DB.TILE
	var pose := func(c, how: String) -> void:                          # caught mid-fight: early or late in a wind-up, striking, struck, following through
		match how:
			"wind": c.state = Creature.S_WINDUP; c.wind_total = 1.0; c.wind = 0.3
			"wind2": c.state = Creature.S_WINDUP; c.wind_total = 1.0; c.wind = 0.75
			"strike": c.strike_t = 0.25
			"hurt": c.recoil = 0.7; c.recoil_dir = -1.0
			"follow": c.strike_t = 0.1
		c._look(0.0, false)
	if "lineup" in what:                                                # each zone's creatures in a row, its enemies in front of them, the hero between
		for b in kin:
			stand.call(b, mid.call(b))
			for k in 8: pin.call({"sp": kin[b][k], "v": 0, "mods": [], "lvl": 3}, p.position + Vector2(-252 + k * 72, -46))
			for k in 5: pin.call({"sp": folk[b][k], "v": 0, "mods": [], "lvl": 3}, p.position + Vector2(-200 + k * 100, 78))
			for hr in [12.0, 18.6, 22.5]:
				at_hour.call(hr); hush.call(); await wait(2.6); await shot("cr4_%s_%02d" % [b, int(hr)])
	if "forms" in what:                                                 # every creature of the zone in all five forms, a column each, at noon
		for b in kin:
			stand.call(b, mid.call(b)); p.visible = false
			for k in 8:
				for v in 5: pin.call({"sp": kin[b][k], "v": v, "mods": [], "lvl": 3}, p.position + Vector2(-266 + k * 76, -128 + v * 64))
			at_hour.call(12.0); hush.call(); await wait(2.6); await shot("cr4_forms_%s" % b); p.visible = true
		for u in under:                                                 # the caves' and ruins' creatures, on the dark ash of Emberfall
			stand.call("volcanic", mid.call("volcanic")); p.visible = false
			for k in 6:
				for v in 5: pin.call({"sp": under[u][k], "v": v, "mods": [], "lvl": 3}, p.position + Vector2(-250 + k * 100, -128 + v * 64))
			at_hour.call(12.0); hush.call(); await wait(2.6); await shot("cr4_forms_%s" % u); p.visible = true
	if "fight" in what:                                                 # the hero among wind-ups, a strike and a creature struck, in each zone
		for b in kin:
			stand.call(b, mid.call(b))
			var set_up := [[kin[b][1], Vector2(-80, -10), "wind"], [folk[b][1], Vector2(80, -10), "strike"], [kin[b][2], Vector2(-70, 62), "hurt"],
				[folk[b][0], Vector2(84, 62), "wind2"], [kin[b][7], Vector2(0, -84), "follow"]]
			for q in set_up:
				var c = pin.call({"sp": q[0], "v": 0, "mods": [], "lvl": 3}, p.position + q[1])
				c.face = -1.0 if q[1].x > 0 else 1.0; pose.call(c, String(q[2]))
			for hr in [12.0, 22.5]:
				at_hour.call(hr); hush.call(); await wait(2.6); await shot("cr4_fight_%s_%02d" % [b, int(hr)])
	if "camp" in what:                                                  # the enemies in each zone's camp (round the mouth of its dungeon, where it has one)
		for b in kin:
			var cp: Dictionary = w.mouth_of(b)
			for q in w.pois:
				if cp.is_empty() and q.kind == "hold" and String(q.get("biome", "")) == b and not q.get("arena", false): cp = q
			if cp.is_empty(): print("CR4 no camp in ", b); continue
			stand.call(b, Vector2(int(cp.tx) * 16 + 8, (int(cp.ty) + 4) * 16 + 8))
			for k in 5: pin.call({"sp": folk[b][k], "v": 0, "mods": [], "lvl": 3}, p.position + Vector2(-150 + k * 75, -20 + (k % 2) * 40))
			for hr in [12.0, 21.5]:
				at_hour.call(hr); hush.call(); await wait(2.6); await shot("cr4_camp_%s_%02d" % [b, int(hr)])
	if "dungeon" in what:                                               # inside: a room with its band and an elite (a giant), at each zone
		for b in kin:
			var went: bool = await down.call(b)
			if not went: print("CR4 no dungeon in ", b); continue
			p.position = w._free_near(Vector2(w.zone.rooms[1].c.x * 16 + 8, w.zone.rooms[1].c.y * 16 + 8)); w._limits(); w._update_chunks(true); w.cam.reset_smoothing()
			var band: Array = folk[b]
			pin.call({"sp": band[0], "v": 0, "mods": ["giant"], "lvl": 3}, p.position + Vector2(0, -70))
			for k in 4:
				var c = pin.call({"sp": band[k + 1], "v": 0, "mods": [], "lvl": 3}, p.position + Vector2(-150 + k * 100, 50 - (k % 2) * 110))
				c.face = -1.0 if k >= 2 else 1.0; pose.call(c, ["wind", "idle", "wind2", "strike"][k])
			hush.call(); await wait(2.6); await shot("cr4_dungeon_%s" % b)
			w.leave()
	if "bosses" in what:                                                # each zone's boss in its lair (or on its own ground, if the zone has no dungeon), then a wind-up
		for b in kin:
			var lair: Vector2; var went: bool = await down.call(b)
			if went: lair = Vector2(w.zone.lair) * 16.0 + Vector2(8, 8)
			else:
				var ar := {}
				for q in w.pois:
					if q.kind == "arena" and String(q.biome) == b: ar = q
				stand.call(b, Vector2(int(ar.tx) * 16 + 8, int(ar.ty) * 16 + 8) if not ar.is_empty() else mid.call(b))
				lair = p.position + Vector2(0, -90)
			p.position = w._free_near(lair + Vector2(0, 90)); w._limits(); w._update_chunks(true); w.cam.reset_smoothing()
			var bs = pin.call({"sp": String(DB.ISLE_BOSS[b]), "v": 0, "mods": ["elder"], "lvl": 5, "boss": true, "tag": "isle_" + b, "look": 0}, lair)
			at_hour.call(12.0); hush.call(); await wait(2.6); await shot("cr4_boss_%s" % b)
			pose.call(bs, "wind2"); await wait(0.3); await shot("cr4_boss_%s_wind" % b)
			bs.state = Creature.S_IDLE; pose.call(bs, "strike"); await wait(0.1); await shot("cr4_boss_%s_strike" % b)
			bs.strike_t = 0.0; bs._look(0.0, false); at_hour.call(22.5); hush.call(); await wait(2.6); await shot("cr4_boss_%s_22" % b)
			if not w.zone.is_empty(): w.leave()
	if "deep" in what:                                                  # the deep bosses, each in the lair of the region's dungeon (Frostreach has the only one), and the Hollow King in the Sealed Vault
		var deep := ["boss_broodmother", "boss_iron_warden", "boss_wyrm", "boss_lich_owl"]
		for i in deep.size():
			var went: bool = await down.call("tundra")
			if not went: continue
			var lair := Vector2(w.zone.lair) * 16.0 + Vector2(8, 8)
			p.position = w._free_near(lair + Vector2(0, 90)); w._limits(); w._update_chunks(true); w.cam.reset_smoothing()
			var bs = pin.call({"sp": deep[i], "v": 2, "mods": ["elder"], "lvl": 5, "boss": true, "tag": "d0"}, lair)
			hush.call(); await wait(2.6); await shot("cr4_deep_%s" % deep[i])
			pose.call(bs, "wind2"); await wait(0.3); await shot("cr4_deep_%s_wind" % deep[i])
			w.leave()
		var vp := {}
		for q in w.pois:
			if q.kind == "vault": vp = q
		if not vp.is_empty():
			if not w.zone.is_empty(): w.leave()
			w.arrive("meadow"); hush.call(); p.position = Vector2(int(vp.tx) * 16 + 8, (int(vp.ty) + 1) * 16 + 8); w._limits(); await wait(0.5)
			w.enter(vp); hush.call(); clear.call()
			var br := {}
			for q in w.zone.pois:
				if q.kind == "bossroom": br = q
			var at: Vector2 = Vector2(int(br.tx) * 16 + 8, int(br.ty) * 16 + 8) if not br.is_empty() else p.position + Vector2(0, -90)
			p.position = w._free_near(at + Vector2(0, 90)); w._limits(); w._update_chunks(true); w.cam.reset_smoothing()
			var kg = pin.call({"sp": "boss_final", "v": 0, "mods": ["elder"], "lvl": 12, "boss": true, "tag": "vault"}, at)
			hush.call(); await wait(2.6); await shot("cr4_deep_boss_final")
			pose.call(kg, "wind2"); await wait(0.3); await shot("cr4_deep_boss_final_wind")
			w.leave()
	if "under" in what:                                                 # the caves' creatures in a cave of the High Reaches, the ruins' in a dungeon room
		var cv := {}
		for q in w.pois:
			if q.kind == "cave" and String(q.biome) in ["tundra", "volcanic", "crystal"]: cv = q; break
		if not cv.is_empty():
			if not w.zone.is_empty(): w.leave()
			w.arrive(String(cv.biome)); hush.call(); p.position = Vector2(int(cv.tx) * 16 + 8, (int(cv.ty) + 1) * 16 + 8); w._limits(); await wait(0.5)
			w.enter(cv); hush.call(); clear.call(); w._limits(); w._update_chunks(true); w.cam.reset_smoothing()
			for k in 6: pin.call({"sp": under["cave"][k], "v": 0, "mods": [], "lvl": 3}, p.position + Vector2(-150 + (k % 3) * 150, -70 + (k / 3) * 120))
			hush.call(); await wait(2.6); await shot("cr4_under_cave")
			w.leave()
		else: print("CR4 no cave in the High Reaches")
		var went: bool = await down.call("tundra")
		if went:
			p.position = w._free_near(Vector2(w.zone.rooms[1].c.x * 16 + 8, w.zone.rooms[1].c.y * 16 + 8)); w._limits(); w._update_chunks(true); w.cam.reset_smoothing()
			for k in 6:
				var c = pin.call({"sp": under["ruin"][k], "v": 0, "mods": [], "lvl": 3}, p.position + Vector2(-150 + (k % 3) * 150, -70 + (k / 3) * 120))
				if k == 3: pose.call(c, "wind2")
			hush.call(); await wait(2.6); await shot("cr4_under_ruin")
			w.leave()
	if "mounts" in what:                                                # the Woolly Yak and the Winter Elk ridden: side on, toward us, away
		if not w.zone.is_empty(): w.leave()
		w.arrive("tundra"); at_hour.call(12.0); hush.call(); clear.call(); var spot: Vector2 = w._free_near(mid.call("tundra"))
		p.position = spot; w._limits(); w._update_chunks(true); w.cam.reset_smoothing(); await wait(1.0)
		for id in ["woolly_yak", "winter_elk"]:
			G.state.player["mounts"] = [id]; G.state.player["mount"] = id; p.position = spot; p.state = Player.MOVE; w.cam.reset_smoothing(); await wait(0.2)
			await wait(0.5)
			for view in [["r", Vector2.RIGHT], ["d", Vector2.DOWN], ["u", Vector2.UP]]:
				p.position = spot; p.auto_aim = view[1]; await wait(0.45); await shot("cr4_mount_%s_%s" % [id, String(view[0])])
			await wait(0.3)
		p.auto_aim = Vector2.ZERO
	if "field" in what:                                                 # how the card field draws each of them
		var fs := Cr4Field.new(); var all_ids := []
		for b in kin: all_ids.append_array(kin[b])
		all_ids.append_array(["boss_tundra", "boss_volcanic", "boss_crystal", "boss_broodmother", "boss_iron_warden", "boss_wyrm", "boss_lich_owl", "boss_final"])
		fs.ids = all_ids; fs.size = Vector2(640, 360); fs.position = Vector2.ZERO; fs.z_index = 100
		var cl := CanvasLayer.new(); cl.layer = 100; add_child(cl); cl.add_child(fs); await wait(0.3); await shot("cr4_field"); cl.queue_free()
		var fu := Cr4Field.new(); fu.ids = under["cave"] + under["ruin"]; fu.size = Vector2(640, 360); fu.position = Vector2.ZERO; fu.z_index = 100
		var cl2 := CanvasLayer.new(); cl2.layer = 100; add_child(cl2); cl2.add_child(fu); await wait(0.3); await shot("cr4_field_under"); cl2.queue_free()
	hud.visible = true; hud.toasts.visible = true

func _world3(w, hud, p) -> void:
	## 0.92.0: the Drylands (Stormcrag Steppe, Sunscar Dunes, the Bone Barrens) at fixed spots, for before | after pairs. Every spot is found from
	## what the zone's plans laid down (a named place, a camp, a landmark), so the same seed gives the same spots in any build. Each zone's open
	## country at noon, golden hour and night; its camps, landmarks and bosses' grounds at noon and at night; the Ossuary (the barrens' dungeon)
	## at its mouth and inside, down to the boss's chamber; a secret cave of each zone; and a row of the region's props on each zone's ground.
	## --what=fields,places,delve,caves,rows (default all) --tag=w3
	var what := "fields,places,delve,caves,rows"; var tag := "w3"
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--what="): what = a.split("=")[1]
		if a.begins_with("--tag="): tag = a.split("=")[1]
	hud.close_window(false); hud.visible = false; hud.toasts.visible = false
	var at_hour := func(hr: float) -> void: G.state.time = floor(G.state.time / DB.DAY_LEN) * DB.DAY_LEN + DB.DAY_LEN * hr / 24.0
	var flush := func() -> void:
		w._update_chunks(true)
		while not w.bake_queue.is_empty(): w._bake(w.bake_queue.pop_front())
	var hush := func() -> void:                                         # nothing wanders in: the same picture every run
		w.spawn_t = 99999.0; w.weather = "clear"; w.weather_t = 99999.0; p.iframes = 99999.0
		for c in w.creatures:
			if is_instance_valid(c): c.queue_free()
		w.creatures.clear()
	var stand := func(z: String, t: Vector2i) -> void:                 # out in zone z, the hero a little south of tile t (so what stands there is in the middle)
		if not w.zone.is_empty(): w.leave()
		if w.isle_at(p.position) != z: w.arrive(z)
		p.position = w._free_near(Vector2(t.x * 16 + 8, (t.y + 3) * 16 + 8)); w._limits(); w._update_chunks(true); w.cam.reset_smoothing(); hush.call()
	var place := func(z: String, nm: String) -> Vector2i:              # a named place of the zone (a sight, a camp, a boss's ground)
		for q in w.pois:
			if String(q.get("biome", z)) == z and String(q.get("name", "")) == nm: return Vector2i(int(q.tx), int(q.ty))
		for q in w.plan_pois:
			if String(q.get("biome", z)) == z and String(q.get("name", "")) == nm: return Vector2i(int(q.tx), int(q.ty))
		return Vector2i(-1, -1)
	var first := func(z: String, id: String) -> Vector2i:              # where a prop was first laid in zone z (scanning from the top)
		var r: Rect2i = w.isle_rect(z); var best := Vector2i(-1, -1)
		for i in w.placed:
			if String(w.placed[i]) != id: continue
			var t := Vector2i(int(i) % World.N, int(i) / World.N)
			if r.has_point(t) and (best.x < 0 or t.y < best.y or (t.y == best.y and t.x < best.x)): best = t
		return best
	var snap := func(nm: String, hours: Array) -> void:
		for hr in hours:
			at_hour.call(hr); hush.call(); flush.call(); await wait(2.6); await shot("%s_%s_%02d" % [tag, nm, int(hr)])
	var ZS := ["steppe", "desert", "barrens"]
	if "fields" in what:                                                # open country: two spots in each zone, at noon, golden hour and night
		var fields := {"steppe": ["The Viper's Gulch", "Skywater"], "desert": ["The Cactus Garden", "The Wadi"], "barrens": ["The Seeps", "Mesa Heights"]}
		for z in ZS:
			for k in 2:
				var t: Vector2i = place.call(z, fields[z][k])
				if t.x < 0: print("WORLD3 no place ", fields[z][k]); continue
				stand.call(z, t); await snap.call("%s_f%d" % [z, k], [12.0, 18.6, 22.5])
	if "places" in what:                                                # camps, landmarks and the bosses' grounds, at noon and at night
		var spots := {"steppe": ["The War Camp", "The Howling Stones", "The Vultures' Roost", "The Sentinels", "The Storm Field", "The Stone Ring", "The Burn", "The Storm Sentinel's ground"],
			"desert": ["Sunbreak", "The Salt Flat", "The Sand Leviathan", "The Sun Road", "The Wind Arch", "The Buried City", "The Boneyard", "The Caravan Rest", "The Buried Colossus's ground"],
			"barrens": ["The Ossuary Fields", "The Last Field", "The Pickers' Dig", "The Titan's Spine", "The Titan", "The Ossuary Gate", "Pickers' Camp", "The Hyena Dens"]}
		for z in ZS:
			for nm in spots[z]:
				var t: Vector2i = place.call(z, nm)
				if t.x < 0: print("WORLD3 no place ", nm); continue
				stand.call(z, t); await snap.call("%s_%s" % [z, String(nm).to_lower().replace("'", "").replace(" ", "_")], [12.0, 22.5])
		for pair in [["obelisk", "lm_obelisk"], ["obelisk_broken", "lm_obelisk_broken"], ["head", "lm_sand_head" if DB.props.has("lm_sand_head") else "lm_sunken_head"], ["ribcage", "lm_ribcage"]]:      # and some landmarks by what they are
			var t2: Vector2i = first.call("desert", String(pair[1]))
			if t2.x >= 0: stand.call("desert", t2); await snap.call("desert_lm_" + String(pair[0]), [12.0])
	if "delve" in what:                                                 # the Ossuary: its mouth from outside, then inside down to the boss's chamber
		if not w.zone.is_empty(): w.leave()
		w.arrive("barrens"); hush.call(); var mo: Dictionary = w.mouth_of("barrens")
		if not mo.is_empty():
			stand.call("barrens", Vector2i(int(mo.tx), int(mo.ty) - 1)); await snap.call("barrens_mouth", [12.0, 22.5])
			p.position = Vector2(int(mo.tx) * 16 + 8, (int(mo.ty) + 1) * 16 + 8); w._limits(); await wait(0.5); w.enter(mo); hush.call(); w.cam.reset_smoothing()
			for q in w.zone.pois:                                       # nobody rises to meet us: the same picture every run
				if String(q.kind) in ["room", "dboss"]: q["done"] = true; q["k"] = 0; q["n"] = 0
			flush.call(); await wait(2.6); await shot("%s_delve_in" % tag)
			var stops := [["fore", w.zone.rooms[0].c], ["mid", w.zone.rooms[2].c], ["hall", w.zone.hall], ["lair", w.zone.lair]]
			for ri in 6:
				if String(w.zone.rooms[ri].theme) == "den": stops.append(["den", w.zone.rooms[ri].c]); break
			for ri in 6:
				if String(w.zone.rooms[ri].theme) == "camp": stops.append(["camp", w.zone.rooms[ri].c]); break
			for st in stops:
				var c: Vector2i = st[1]
				p.position = w._free_near(Vector2(c.x * 16 + 8, c.y * 16 + 8)); w._limits(); w._update_chunks(true); w.cam.reset_smoothing(); hush.call(); flush.call(); await wait(2.6); await shot("%s_delve_%s" % [tag, String(st[0])])
			w.leave()
	if "caves" in what:                                                 # a secret cave of each zone: its mouth, and inside where its band stands
		for z in ZS:
			for q in w.pois:
				if String(q.kind) != "cave" or String(q.biome) != z: continue
				stand.call(z, Vector2i(int(q.tx), int(q.ty) - 1)); await snap.call("%s_cave_mouth" % z, [12.0])
				w.enter(q); hush.call(); w.cam.reset_smoothing()
				for x2 in w.zone.pois:
					if String(x2.kind) == "room": x2["done"] = true; x2["k"] = 0; x2["n"] = 0
				flush.call(); await wait(2.6); await shot("%s_%s_cave_in" % [tag, z])
				for x in w.zone.pois:
					if String(x.kind) == "room":
						p.position = w._free_near(Vector2(int(x.tx) * 16 + 8, int(x.ty) * 16 + 12)); w._limits(); w._update_chunks(true); w.cam.reset_smoothing(); hush.call(); flush.call(); await wait(2.6); await shot("%s_%s_cave_band" % [tag, z]); break
				w.leave(); await wait(0.3); break
	if "rows" in what:                                                  # the region's props in rows at the game's own scale, on each zone's ground, at noon and at night
		var rows := {"steppe": ["tree_acacia0", "bush_dry", "drygrass", "crop_barley", "pillar_steppe", "banner_steppe", "skull_pole", "tent_steppe", "prayer_flags", "brazier", "campfire", "bones", "skull"],
			"desert": ["cactus", "rock_sand", "tree_dead0", "urn", "pillar_desert", "banner_desert", "tent_desert", "d_tent", "d_crates", "d_campfire", "d_scaffold", "bush_dry", "drygrass", "bone_pile"],
			"barrens": ["rock_red", "crop_chili", "grave0", "grave1", "sword_grave", "pillar_barrens", "banner_barrens", "tent_barrens", "bone_pile", "skull_pole", "tree_dead0", "bones", "skull", "cactus"]}
		for z in ZS:
			var t3: Vector2i = place.call(z, {"steppe": "The Storm Sentinel's ground", "desert": "The Buried Colossus's ground", "barrens": "The Ossuary Fields"}[z])
			var own: int = int(w.gi[String(DB.BIOME[z].ground)]); var open3 := t3                  # the nearest stretch of the zone's own ground with nothing on it, 40 by 14 tiles
			for r3 in range(4, 120, 4):
				var found := false
				for d3 in [Vector2i(0, r3), Vector2i(r3, 0), Vector2i(-r3, 0), Vector2i(0, -r3), Vector2i(r3, r3), Vector2i(-r3, r3)]:
					var ok3 := true; var c3: Vector2i = t3 + d3
					for yy in range(-9, 5):
						for xx in range(-20, 21, 2):
							var q3 := c3 + Vector2i(xx, yy)
							if w.ground_at(q3) != own or w.placed.has(q3.y * World.N + q3.x): ok3 = false; break
						if not ok3: break
					if ok3: open3 = c3; found = true; break
				if found: break
			stand.call(z, open3 - Vector2i(0, 3)); var made := []; var x0 := -300.0; var y0 := -70.0
			for id in rows[z]:
				var m: Dictionary = DB.props[id]; var wpx := float(int(m.w))
				if x0 + wpx > 300.0: x0 = -300.0; y0 += 96.0
				var s := Sprite2D.new(); s.texture = DB.prop_tex(id); s.centered = false; s.offset = Vector2(-int(m.w) / 2, -int(m.h) + 2)
				s.position = (p.position + Vector2(x0 + wpx / 2.0, y0)).floor(); s.add_child(Atmosphere.shadow(s.texture, s.offset)); w.ents.add_child(s); made.append(s)
				if m.glow or m.has("light"):
					var kind: String = String(m.get("light", "")) if m.get("light") != null else ""
					if kind == "": kind = Lighting.kind_for(String(id), true)
					made.append(Lighting.spot(w.light_root, kind, s.position + Vector2(0, -int(m.h) / 2.0)))
				x0 += wpx + 10.0
			p.visible = false; await snap.call("%s_row" % z, [12.0, 22.5]); p.visible = true
			for n in made: n.queue_free()
	hud.visible = true; hud.toasts.visible = true

func _fx_open(w, near: Vector2, tw: int, th: int) -> Vector2:
	## 0.92.0 (fxart): an open stretch of ground near a spot, tw x th tiles with nothing standing on it, so a shot or a fight is not cut short.
	var rng := RandomNumberGenerator.new(); rng.seed = 9201
	for tries in 2500:
		var cand: Vector2 = near + (Vector2(rng.randf_range(-1, 1), rng.randf_range(-1, 1)) * 380.0 if tries > 0 else Vector2.ZERO); var open := true
		for gy in range(-th / 2, th / 2 + 1):
			for gx in range(-tw / 2, tw / 2 + 1):
				if w.blocked(cand + Vector2(gx, gy) * 16.0, false): open = false; break
			if not open: break
		if open: return cand
	return near

func _fx_cut(w, at: Vector2, half: Vector2) -> Image:
	## The screen round a spot of the world, in screen pixels (two to an art pixel at 1280 x 720).
	var im: Image = get_viewport().get_texture().get_image(); var sc: float = im.get_width() / 640.0
	var c: Vector2 = (get_viewport().get_canvas_transform() * at) * sc
	return im.get_region(Rect2i(int(c.x - half.x * sc), int(c.y - half.y * sc), int(half.x * 2.0 * sc), int(half.y * 2.0 * sc)))

func _fxart(w, hud, p) -> void:
	## 0.92.0 (fxart): the effects pass, shot the same way on the untouched build and on this one, for before | after pairs.
	## --what=abil,night,shots,tele,weather,zones,boss,drops,auras,hits (default: all). --skill=a,b films only those abilities.
	## The films keep every frame: run with --fixed-fps 60, so each frame is exactly 1/60 s.
	var what := "abil,night,shots,tele,weather,zones,delve,boss,drops,auras,hits"
	var sk_ids: Array = ["rush", "slam", "cry", "firebolt", "nova", "spark", "starfall", "mend", "ward", "blink", "hook", "thorns", "step", "knives", "smoke", "mark", "wolf", "vines", "totem", "stampede"]
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--what="): what = a.split("=")[1]
		if a.begins_with("--skill="): sk_ids = Array(a.split("=")[1].split(","))
	var parts: PackedStringArray = what.split(",")
	hud.close_window(false); hud.visible = false; hud.toasts.visible = false; var keep_num: bool = bool(G.settings.numbers); G.settings.numbers = false      # the films are for the effects: no damage numbers over them
	G.state.player.level = 20; G.state.player["skills"] = {}
	for id in DB.SKILLS: G.state.player.skills[id] = 3
	G.recalc()
	var at_hour := func(hr: float) -> void: G.state.time = floor(G.state.time / DB.DAY_LEN) * DB.DAY_LEN + DB.DAY_LEN * hr / 24.0
	var hush := func() -> void:
		w.spawn_t = 99999.0; w.weather = "clear"; w.weather_t = 99999.0; p.iframes = 99999.0; p.hp = G.max_hp(); p.visible = true
		for c in w.creatures:
			if is_instance_valid(c): c.queue_free()
		w.creatures.clear(); w.boss = null
	var go := func(zone: String, off: Vector2, open := Vector2i.ZERO) -> Vector2:
		if not w.zone.is_empty(): w.leave()
		w.arrive(zone); hush.call()
		var at: Vector2 = (Vector2(w.centers[zone]) + off) * DB.TILE
		if open != Vector2i.ZERO: p.position = at; w._update_chunks(true); at = _fx_open(w, at, open.x, open.y)      # the ground round the spot is loaded first, so the same spot is found every run
		at = w._free_near(at); p.position = at; w._limits(); w._update_chunks(true); w.cam.reset_smoothing(); return at
	var foe := func(sp: String, at: Vector2, still := false):
		var c = w.spawn_creature({"sp": sp, "v": 0, "mods": [], "lvl": 30}, at); c.aggro = true; c.max_hp = 1e7; c.hp = 1e7
		if still: c.set_physics_process(false)
		return c
	var cast := func(id: String, dir := Vector2.RIGHT) -> void:
		G.state.player.bar = [id, "", "", "", "", ""]; p.mana = 999.0; p.skill_cd = {}; p.auto_aim = dir; p.aim = dir; p.state = Player.MOVE; p.try_skill(0)
	var near_ids := ["slam", "nova", "cry", "smoke", "thorns", "knives", "totem"]
	# ---- the pictures the effects draw once and keep, saved for the art checks (art92_fxart_fx.py --check-dump)
	if "dump" in parts:
		DirAccess.make_dir_recursive_absolute(PEEK + "/dump")
		for a in [0, 4, 8, 12]:
			for fr in 4: FxSprites.fireball(a * TAU / 32.0, fr).get_image().save_png(PEEK + "/dump/fireball_%02d_%d.png" % [a, fr])
			FxSprites.hook(a * TAU / 32.0).get_image().save_png(PEEK + "/dump/hook_%02d.png" % a); FxSprites.knife(a * TAU / 32.0).get_image().save_png(PEEK + "/dump/knife_%02d.png" % a)
			FxSprites.turned("actors/w_bolt", a * TAU / 32.0).get_image().save_png(PEEK + "/dump/bolt_%02d.png" % a)
		for lt in 2: FxSprites.totem(lt).get_image().save_png(PEEK + "/dump/totem_%d.png" % lt)
		for lk in ShotLook.LOOKS:
			for fr in ShotLook.frames(String(lk)): ShotLook.body(String(lk), 0.4, fr, 0, true).get_image().save_png(PEEK + "/dump/shot_%s_%d.png" % [lk, fr])
		FxDraw.pool_tex(41, 19).get_image().save_png(PEEK + "/dump/pool_41x19.png")
		print("FXART dump done")
	# ---- every ability, every frame (the owner's rule), at noon in the meadow, against five foes who fight back
	if "abil" in parts:
		var home: Vector2 = go.call("meadow", Vector2(0.5, 3.0)); at_hour.call(11.0); DirAccess.make_dir_recursive_absolute(PEEK + "/film")
		for id in sk_ids:
			hush.call(); p.position = home; w.cam.reset_smoothing(); await wait(0.3); seed(92)
			for k in 5:
				var a := TAU * k / 5.0 + 0.3
				foe.call(String(DB.foes_by_biome["meadow"][k % 3]), home + (Vector2(cos(a), sin(a) * 0.6) * 44.0 if id in near_ids else Vector2(70.0 + 14.0 * (k % 2), (k - 2) * 16.0)))
			p.hp = G.max_hp() * 0.4; await wait(0.4); DirAccess.make_dir_recursive_absolute(PEEK + "/film/" + id)
			cast.call(id); var fr := 0; var quiet := 0
			while fr < 480:
				await RenderingServer.frame_post_draw
				var img: Image = get_viewport().get_texture().get_image(); var c := Vector2i(Vector2(img.get_size()) * 0.5) + Vector2i((home - w.cam.get_screen_center_position()) * 2.0)
				img.get_region(Rect2i(c.x - 200, c.y - 190, 560, 340)).save_png(PEEK + "/film/%s/%03d.png" % [id, fr])
				var n_fx := 0
				for n in w.fx_root.get_children():
					if n is SkillFx: n_fx += 1
				quiet = quiet + 1 if (n_fx == 0 and p.state == Player.MOVE) else 0
				fr += 1
				if fr > 24 and quiet > 30: break
			print("FXART film ", id, " ", fr)
	# ---- the abilities that give off light, at night: one still at the strike and one as it dies down
	if "night" in parts:
		var home2: Vector2 = go.call("meadow", Vector2(0.5, 3.0)); at_hour.call(23.0)
		for id in ["firebolt", "nova", "spark", "starfall", "slam", "mend", "ward", "vines", "totem", "wolf", "knives", "smoke"]:
			hush.call(); p.position = home2; w.cam.reset_smoothing(); await wait(1.2); seed(92)
			for k in 5:
				var a := TAU * k / 5.0 + 0.3
				foe.call(String(DB.foes_by_biome["meadow"][k % 3]), home2 + (Vector2(cos(a), sin(a) * 0.6) * 44.0 if id in near_ids else Vector2(70.0 + 14.0 * (k % 2), (k - 2) * 16.0)))
			await wait(0.4); cast.call(id)
			var ts: Array = {"firebolt": [0.2, 0.42], "nova": [0.16, 0.5], "spark": [0.05, 0.2], "starfall": [0.6, 1.2], "slam": [0.25, 0.5], "mend": [0.4, 1.4], "ward": [0.4, 1.6], "vines": [0.45, 1.5], "totem": [0.6, 1.8], "wolf": [0.5, 1.5], "knives": [0.1, 0.25], "smoke": [0.25, 1.2]}[id]
			await wait(float(ts[0])); await RenderingServer.frame_post_draw; _fx_cut(w, home2 + Vector2(40, -10), Vector2(150, 90)).save_png(PEEK + "/night_%s_a.png" % id)
			print("FXART night %s hour %.2f ambient %s dark %.2f lit %s" % [id, G.hour(), str(w.lighting.ambient), w.lighting.dark, str(w.lighting.over.visible)])
			await wait(float(ts[1]) - float(ts[0])); await RenderingServer.frame_post_draw; _fx_cut(w, home2 + Vector2(40, -10), Vector2(150, 90)).save_png(PEEK + "/night_%s_b.png" % id)
			await wait(1.6)
	# ---- every enemy shot at once, in flight and breaking, every frame; then the shooters themselves firing at the hero
	if "shots" in parts:
		var home3: Vector2 = go.call("steppe", Vector2(0.5, 3.0), Vector2i(40, 22)); at_hour.call(11.0); p.visible = false
		var looks: Array = ShotLook.LOOKS.keys(); var cols := 7; var cw := 88.0; var ch := 56.0
		var org: Vector2 = home3 - Vector2(cols * cw, ceili(looks.size() / float(cols)) * ch) * 0.5; w.cam.reset_smoothing(); await wait(0.6)      # the hero (unseen) stands between two rows: no shot passes near
		var lay := []
		for i in looks.size():
			var cell: Vector2 = org + Vector2((i % cols) * cw, (i / cols) * ch) + Vector2(14, ch * 0.62)
			lay.append([String(looks[i]), cell])
		var fj := FileAccess.open(PEEK + "/shots_layout.json", FileAccess.WRITE); var lay_s := []
		var ct: Transform2D = get_viewport().get_canvas_transform()
		for e in lay: var sp2: Vector2 = ct * (e[1] as Vector2); lay_s.append([e[0], sp2.x, sp2.y])
		fj.store_string(JSON.stringify(lay_s)); fj.close()
		seed(92); var prs := []
		for e in lay:
			var pr := Projectile.new(); pr.world = w; pr.vel = Vector2(95, 0); pr.dmg = 0.0; pr.shown = true; pr.position = e[1]; pr.look = String(e[0]); pr.life = 0.5; w.ents.add_child(pr); prs.append(pr)
		DirAccess.make_dir_recursive_absolute(PEEK + "/shots")
		for fr in 100:
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png(PEEK + "/shots/%03d.png" % fr)
			if fr == 26:
				for pr in prs:
					if is_instance_valid(pr) and pr.dying < 0.0: pr._pop()
		p.visible = true
		print("FXART shots ", looks.size())
	# ---- the warnings enemies lay on the ground: every shape, part-way and nearly full, at noon and at night; one closing in, every frame
	if "tele" in parts:
		var home4: Vector2 = go.call("meadow", Vector2(0.5, 3.0), Vector2i(30, 18)); p.position = home4 + Vector2(0, 60); w.cam.reset_smoothing()
		var mk := func(at: Vector2, t: Dictionary):
			var c = foe.call("foe_poacher", at, true); c.tele = t; return c
		var rows := []
		rows.append(mk.call(home4 + Vector2(-150, -30), {"kind": "circle", "pos": home4 + Vector2(-150, -30), "r": 36.0, "t": 0.35}))
		rows.append(mk.call(home4 + Vector2(-60, -40), {"kind": "circle", "pos": home4 + Vector2(-60, -30), "r": 40.0, "r0": 22.0, "t": 0.6}))
		rows.append(mk.call(home4 + Vector2(40, -50), {"kind": "cone", "pos": home4 + Vector2(40, -40), "dir": Vector2(0.6, 0.8).normalized(), "half": 0.6, "r": 60.0, "t": 0.5}))
		rows.append(mk.call(home4 + Vector2(110, -60), {"kind": "line", "pos": home4 + Vector2(110, -50), "dir": Vector2(0.4, 1.0).normalized(), "w": 9.0, "len": 90.0, "t": 0.7}))
		rows.append(mk.call(home4 + Vector2(-110, 60), {"kind": "circle", "pos": home4 + Vector2(-110, 60), "r": 30.0, "t": 0.5, "col": "buff"}))
		rows.append(mk.call(home4 + Vector2(-20, 70), {"kind": "circle", "pos": home4 + Vector2(-20, 70), "r": 30.0, "t": 0.5, "col": "heal"}))
		var bigc = mk.call(home4 + Vector2(120, 50), {"kind": "circle", "pos": home4 + Vector2(120, 60), "r": 34.0, "t": 0.9})
		for hr in [11.0, 23.0]:
			at_hour.call(hr); await wait(2.0); await shot("tele_%02d" % int(hr))
		at_hour.call(11.0); await wait(1.5); DirAccess.make_dir_recursive_absolute(PEEK + "/tele")
		for fr in 60:
			bigc.tele["t"] = fr / 59.0; rows[2].tele["t"] = fr / 59.0; rows[3].tele["t"] = fr / 59.0; rows[1].tele["t"] = fr / 59.0
			await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png(PEEK + "/tele/%03d.png" % fr)
	# ---- weather, in the zones that have it, at noon and at night
	if "weather" in parts:
		for e in [["rain", "meadow"], ["fog", "forest"], ["snow", "tundra"], ["ash", "volcanic"], ["dust", "desert"], ["leaves", "autumn"], ["spores", "fungal"], ["motes", "crystal"]]:
			go.call(String(e[1]), Vector2(0.5, 6.0))
			for hr in [11.0, 18.6, 23.0]:
				at_hour.call(hr); w.weather = String(e[0]); w.weather_t = 99999.0; hud.visible = true; await wait(2.4); await shot("weather_%s_%02d" % [e[0], int(hr)]); hud.visible = false      # with the HUD up: the old build drew its weather on the HUD's layer
			await wait(0.1)
	# ---- fights in several zones, noon and night: the hero's abilities and the enemies' own attacks
	if "zones" in parts:
		for zb in ["meadow", "desert", "tundra", "volcanic", "crystal", "swamp"]:
			var home5: Vector2 = go.call(zb, Vector2(0.5, 4.0), Vector2i(26, 16))
			for hr in [11.0, 23.0]:
				hush.call(); p.position = home5; w.cam.reset_smoothing(); at_hour.call(hr); await wait(1.4); seed(92 + int(hr))
				var fl: Array = DB.foes_by_biome.get(zb, DB.foes_by_biome["meadow"])
				for k in 4:
					var c = foe.call(String(fl[k % fl.size()]), home5 + Vector2(60 + 22 * (k % 2), -40 + 26 * k)); c.max_hp = 4000.0; c.hp = 4000.0
				p.hp = 1e6; await wait(1.4); await shot("zone_%s_%02d_a" % [zb, int(hr)])
				cast.call("firebolt"); await wait(0.22); await shot("zone_%s_%02d_b" % [zb, int(hr)])
				await wait(0.5); cast.call("spark"); await wait(0.06); await shot("zone_%s_%02d_c" % [zb, int(hr)])
				await wait(0.6); cast.call("nova"); await wait(0.2); await shot("zone_%s_%02d_d" % [zb, int(hr)])
				await wait(1.8); await shot("zone_%s_%02d_e" % [zb, int(hr)])
	# ---- underground: a fight in a dungeon's dark, where only the lantern, the torches and the effects themselves give light
	if "delve" in parts:
		if not w.zone.is_empty(): w.leave()
		w.arrive("autumn"); hush.call(); var mo: Dictionary = w.mouth_of("autumn")
		p.position = Vector2(int(mo.tx) * 16 + 8, (int(mo.ty) + 1) * 16 + 8); w._limits(); await wait(0.5); w.enter(mo); hush.call(); w.cam.reset_smoothing()
		var homeu: Vector2 = w._free_near(Vector2(w.zone.rooms[1].c.x * 16 + 8, w.zone.rooms[1].c.y * 16 + 8)); p.position = homeu; w._limits(); w._update_chunks(true); w.cam.reset_smoothing(); hush.call(); await wait(2.0); seed(95)
		var fu: Array = DB.foes_by_biome.get("autumn", DB.foes_by_biome["meadow"])
		for k in 4:
			var c = foe.call(String(fu[k % fu.size()]), w._free_near(homeu + Vector2(56 + 20 * (k % 2), -36 + 24 * k))); c.max_hp = 4000.0; c.hp = 4000.0
		p.hp = 1e6; await wait(1.2); await shot("delve_a")
		cast.call("firebolt"); await wait(0.22); await shot("delve_b")
		await wait(0.5); cast.call("spark"); await wait(0.06); await shot("delve_c")
		await wait(0.6); cast.call("nova"); await wait(0.2); await shot("delve_d")
		await wait(0.6); cast.call("starfall"); await wait(0.62); await shot("delve_e")
		await wait(1.6); await shot("delve_f")
		w.leave()
	# ---- a boss fight: the boss's pool, its warnings, the run of blows toward a stun, and the stun itself
	if "boss" in parts:
		var home6: Vector2 = go.call("meadow", Vector2(0.5, 4.0), Vector2i(26, 16))
		for hr in [11.0, 23.0]:
			hush.call(); p.position = home6; w.cam.reset_smoothing(); at_hour.call(hr); await wait(1.2); seed(93)
			var bo = w.spawn_boss("boss_king_slime", 5, home6 + Vector2(80, -6), "isle_meadow"); bo.atk = 1.0; bo.max_hp *= 40.0; bo.hp = bo.max_hp; p.hp = 1e6
			await wait(1.6); await shot("boss_%02d_a" % int(hr))
			bo.hit_run = int(bo.stun_need() * 0.6); bo.hit_gap = 0.0; await wait(0.1); await shot("boss_%02d_b" % int(hr))
			await wait(1.2); await shot("boss_%02d_c" % int(hr))
			bo.hit_run = bo.stun_need() - 1; bo.hit_gap = 0.0; bo.take_hit(10.0, Vector2(30, 0), false); await wait(0.3); await shot("boss_%02d_d" % int(hr))
			await wait(2.0); await shot("boss_%02d_e" % int(hr))
	# ---- drops on the ground, noon and night
	if "drops" in parts:
		var home7: Vector2 = go.call("meadow", Vector2(0.5, 4.0), Vector2i(24, 14)); p.position = home7 + Vector2(0, 70); w.cam.reset_smoothing()
		var ds := [["gold", {"n": 40}], ["card", {"sp": String(DB.by_biome["meadow"][0]), "v": 3, "mods": [], "lvl": 4}], ["essence", {"b": "meadow", "g": 3}], ["wood", {}], ["ore", {}], ["hide", {}], ["card", {"sp": String(DB.by_biome["meadow"][1]), "v": 1, "mods": [], "lvl": 2}], ["essence", {"b": "meadow", "g": 5}]]
		for i in ds.size():
			var pk := Pickup.new(); pk.world = w; pk.item = String(ds[i][0]); pk.inst = ds[i][1]; pk.position = home7 + Vector2(-84 + i * 24, -10 + (i % 2) * 14); w.ents.add_child(pk)
		await wait(1.2)
		for pk in get_tree().get_nodes_in_group("net_pick"): pk.vel = Vector2.ZERO; pk.age = 0.4
		for hr in [11.0, 23.0]:
			at_hour.call(hr); await wait(2.0); await shot("drops_%02d" % int(hr))
	# ---- the light under rarer creatures and enchanted nodes, noon and night
	if "auras" in parts:
		var home8: Vector2 = go.call("meadow", Vector2(0.5, 4.0), Vector2i(26, 14)); p.position = home8 + Vector2(0, 70); w.cam.reset_smoothing()
		for v in 5:
			var ins: Dictionary = G.wild_inst(String(DB.by_biome["meadow"][1]), 3); ins.v = v
			var c = w.spawn_creature(ins, home8 + Vector2(-100 + v * 50, -14)); c.set_physics_process(false); c.temper = "passive"
		for hr in [11.0, 23.0]:
			at_hour.call(hr); await wait(2.0); await shot("auras_%02d" % int(hr))
	# ---- the sword: three blows on a foe, every frame (sparks, the cut, the flash)
	if "hits" in parts:
		var home9: Vector2 = go.call("meadow", Vector2(0.5, 4.0), Vector2i(20, 12)); at_hour.call(11.0); await wait(1.5)      # the light settles first
		var fo2 = foe.call("thistle_boar", home9 + Vector2(30, 0)); fo2.temper = "docile"; fo2.aggro = false; fo2.max_hp = 9000.0; fo2.hp = 9000.0
		p.auto_aim = Vector2.RIGHT; p.aim = Vector2.RIGHT; var fi := 0; DirAccess.make_dir_recursive_absolute(PEEK + "/hits"); seed(94)
		for swing in 3:
			p.aim = Vector2.RIGHT; p.state = Player.MOVE; p._begin_attack()
			for i in 24:
				await RenderingServer.frame_post_draw
				_fx_cut(w, home9 + Vector2(20, -10), Vector2(60, 36)).save_png(PEEK + "/hits/%03d.png" % fi); fi += 1
			if is_instance_valid(fo2): fo2.position = home9 + Vector2(30, 0)
	hud.visible = true; hud.toasts.visible = true; G.settings.numbers = keep_num

func _ambient92(w, hud, p) -> void:
	## 0.92.0 (ambient): fixed camera spots (tiles; --scan picks them by what stands round them and prints them) shot as stills at noon, golden
	## hour and night, and filmed frame by frame (run with --fixed-fps 20, so a frame is exactly 1/20 s) for the GIFs: the meadow at noon and at
	## night, Thornwood, the coast, the city at night, Emberfall, Frostreach and the hero walking through tall grass. --what=stills,films,perf
	## --tag=am. The same mode on an untouched build gives the "before" stills (there is no Ambient there: the films are then only the old motes).
	var what := "stills,films"; var tag := "am"; var nfr := 40
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--what="): what = a.split("=")[1]
		if a.begins_with("--tag="): tag = a.split("=")[1]
		if a.begins_with("--frames="): nfr = int(a.split("=")[1])
	hud.close_window(false); hud.visible = false; hud.toasts.visible = false
	DirAccess.make_dir_recursive_absolute(PEEK + "/raw")
	var at_hour := func(hr: float) -> void: G.state.time = floor(G.state.time / DB.DAY_LEN) * DB.DAY_LEN + DB.DAY_LEN * hr / 24.0
	var flush := func() -> void:
		w._update_chunks(true)
		while not w.bake_queue.is_empty(): w._bake(w.bake_queue.pop_front())
	var settle := func() -> void:
		w._daylight(); w.lighting._process(10.0); w.atmos._process(10.0)
		await get_tree().process_frame; await get_tree().process_frame
	var hush := func() -> void:
		w.spawn_t = 99999.0; w.weather = "clear"; w.weather_t = 99999.0; p.iframes = 99999.0
		for c in w.creatures:
			if is_instance_valid(c): c.queue_free()
		w.creatures.clear()
	var spots: Dictionary = AMB_SPOTS.duplicate()
	if OS.get_cmdline_user_args().has("--scan") or spots.meadow.x < 0:      # pick each spot by what stands round it: a screen is 40 x 22 tiles
		var count := func(b: String, score: Callable) -> Vector2i:
			var r: Rect2i = w.isle_rect(b); var best := -1.0; var at := Vector2i(-1, -1)
			for cy in range(r.position.y / 16, r.end.y / 16 + 1):
				for cx in range(r.position.x / 16, r.end.x / 16 + 1):
					var k := Vector2i(cx, cy); w._need(cx * 16, cy * 16)
					if not w.chunk_props.has(k): w.chunk_props[k] = w._gen_props(k)
			for ty in range(r.position.y + 12, r.end.y - 12, 6):
				for tx in range(r.position.x + 20, r.end.x - 20, 6):
					if w.isle_at(Vector2(tx, ty) * 16.0) != b or not w.walk_ok(Vector2i(tx, ty)): continue
					var sc: float = score.call(tx, ty)
					if sc > best: best = sc; at = Vector2i(tx, ty)
			print("AMB scan %s best %.1f at %s" % [b, best, str(at)]); return at
		var props_near := func(tx: int, ty: int, ids: Array, rx: int, ry: int) -> int:
			var n := 0
			for cy in range((ty - ry) / 16, (ty + ry) / 16 + 1):
				for cx in range((tx - rx) / 16, (tx + rx) / 16 + 1):
					for q in w.chunk_props.get(Vector2i(cx, cy), []):
						if absi(int(q.tx) - tx) <= rx and absi(int(q.ty) - ty) <= ry and (String(q.id) in ids or (ids.has("tree_*") and String(q.id).begins_with("tree_"))): n += 1
			return n
		var ground_near := func(tx: int, ty: int, gs: Array, rx: int, ry: int) -> float:
			var n := 0; var all := 0
			for y in range(ty - ry, ty + ry + 1, 2):
				for x in range(tx - rx, tx + rx + 1, 2):
					all += 1
					if int(w.ground[y * World.N + x]) in gs: n += 1
			return float(n) / maxf(1.0, all)
		var gw: Array = [int(w.gi.water), int(w.gi.water2)]
		spots.meadow = count.call("meadow", func(tx, ty): var wf: float = ground_near.call(tx, ty, gw, 18, 10); var tr: float = float(props_near.call(tx, ty, ["tree_*"], 16, 9)); return float(props_near.call(tx, ty, ["flower_r", "flower_y", "flower_w", "flower_b"], 16, 9)) + (10.0 if wf > 0.06 and wf < 0.3 else 0.0) + minf(3.0, float(props_near.call(tx, ty, ["tree_blossom0"], 16, 9))) * 2.0 - maxf(0.0, tr - 5.0) * 2.0 - float(props_near.call(tx, ty, ["tree_*"], 6, 3)) * 5.0)
		spots.forest = count.call("forest", func(tx, ty): return float(props_near.call(tx, ty, ["tree_*"], 18, 9)) - float(props_near.call(tx, ty, ["tree_*"], 6, 3)) * 5.0)
		spots.autumn = count.call("autumn", func(tx, ty): return float(props_near.call(tx, ty, ["tree_*"], 18, 9)) - float(props_near.call(tx, ty, ["tree_*"], 6, 3)) * 5.0)
		spots.coast = count.call("coast", func(tx, ty): var wf: float = ground_near.call(tx, ty, gw, 18, 10); var sf: float = ground_near.call(tx, ty, [int(w.gi.sand)], 18, 10); return (10.0 - absf(wf - 0.45) * 20.0) + sf * 10.0)
		spots.volcanic = count.call("volcanic", func(tx, ty): return float(props_near.call(tx, ty, ["vent"], 16, 9)) * 2.0 + ground_near.call(tx, ty, [int(w.gi.get("lava", -1))], 18, 10) * 30.0)
		spots.tundra = count.call("tundra", func(tx, ty): return float(props_near.call(tx, ty, ["tree_snowpine0", "tree_snowpine1"], 16, 9)) - absf(float(props_near.call(tx, ty, ["tree_snowpine0", "tree_snowpine1"], 16, 9)) - 8.0) * 2.0)
		spots.swamp = count.call("swamp", func(tx, ty): var wf: float = ground_near.call(tx, ty, gw, 18, 10); return float(props_near.call(tx, ty, ["reeds", "reeds_rush"], 16, 9)) + (10.0 - absf(wf - 0.3) * 20.0))
		var rows := {}                                                  # the hero's walk: the row of open meadow with the most tufts in 12 tiles, walked along their feet
		var mr: Rect2i = w.isle_rect("meadow")
		for kk in w.chunk_props:
			if not mr.has_point(Vector2i(kk) * 16): continue
			for q in w.chunk_props[kk]:
				if String(q.id) in ["grass", "flower_r", "flower_y", "flower_w", "flower_b"]: rows[Vector2i(int(q.tx), int(q.ty))] = 2 if String(q.id) == "grass" else 1
		var tall := {}                                                  # what stands tall enough to hide the hero
		for kk in w.chunk_props:
			if not mr.has_point(Vector2i(kk) * 16): continue
			for q in w.chunk_props[kk]:
				if int(DB.props[String(q.id)].h) >= 24: tall[Vector2i(int(q.tx), int(q.ty))] = true
		var gbest := -1
		for key in rows:
			var n := 0; var clear := true
			for dx in range(-3, 10):
				n += int(rows.get(Vector2i(key.x + dx, key.y), 0))
				for dy in range(-5, 5):
					for dx2 in [-2, 0, 2]:
						if tall.has(Vector2i(key.x + dx + dx2, key.y + dy)): clear = false
			for px in range(0, 13 * 16, 4):
				if not w.free_at(Vector2((key.x - 3) * 16 + 8 + px, key.y * 16 + 13), 5.0): clear = false; break
			if clear and n > gbest: gbest = n; spots.grass = Vector2i(key.x - 3, key.y)
		print("AMB spots ", spots)
		if OS.get_cmdline_user_args().has("--scan"): return
	var stand := func(b: String, t: Vector2i, off := Vector2.ZERO) -> void:
		if not w.zone.is_empty(): w.leave()
		if b == "home": w.arrive("home")
		else: w.arrive(b)
		hush.call()
		if t.x >= 0: p.position = w._free_near(Vector2(t) * 16.0 + Vector2(8, 8)) + off
		w._limits(); w._update_chunks(true); w.cam.reset_smoothing(); flush.call()
	var city_spot := func() -> Vector2:                                 # where the most lit chimneys stand in one screen
		var best := -1; var at := Vector2.ZERO; var tw = w.town
		for i in tw.chimneys.size():
			var n := 0
			for j in tw.chimneys.size():
				var d: Vector2 = tw.chimneys[j] - tw.chimneys[i]
				if absf(d.x) < 260.0 and d.y > -40.0 and d.y < 200.0 and (j >= tw.chimney_lit.size() or tw.chimney_lit[j]): n += 1
			if n > best: best = n; at = tw.chimneys[i] + Vector2(0, 110)
		return at
	var film := func(name: String, n: int) -> void:
		if w.get("ambient") != null: print("AMB film %s census %s scan flowers %d trees %d open %d shore %d chimneys %d" % [name, str(w.ambient.census()), w.ambient.scan.flowers.size(), w.ambient.scan.trees.size(), w.ambient.scan.open.size(), w.ambient.scan.shore.size(), w.ambient.scan.chimneys.size()])
		p.iframes = 0.0                                                  # no invulnerable blinking in the films (nothing is about to hurt the hero: hush)
		for i in n: await shot("raw/%s_%s_%03d" % [tag, name, i])
	var ready_ := func(secs: float) -> void:                            # let life gather: a few seconds of game time
		await settle.call(); await wait(secs); await settle.call()
	var hours := [12.0, 18.6, 22.5]
	if "part" in what:                                                 # a tuft under the hero's feet, close up: leaning away, then upright again
		stand.call("meadow", spots.grass); at_hour.call(12.0); await ready_.call(2.0)
		var tuft: Sprite2D = null; var bd := 9999.0
		for sp in w.ambient.scan.plants:
			if is_instance_valid(sp) and String(w.ambient._id_map().get((sp as Sprite2D).texture, "")) == "grass" and (sp as Sprite2D).position.distance_to(p.position) < bd: bd = (sp as Sprite2D).position.distance_to(p.position); tuft = sp
		if tuft != null:
			for side in [-1.0, 1.0]:
				p.position = tuft.position + Vector2(-4.0 * side, 0.0); p.iframes = 0.0; w.cam.reset_smoothing(); await wait(0.25); w.cam.reset_smoothing(); await get_tree().process_frame; await shot("%s_part_%s" % [tag, "left" if side < 0 else "right"])
				print("AMB part %s tuft at %s" % [side, (w.get_viewport().get_canvas_transform() * tuft.position) * 2.0])
			p.position = tuft.position + Vector2(30, 0); w.cam.reset_smoothing(); await wait(0.6); w.cam.reset_smoothing(); await get_tree().process_frame; await shot("%s_part_after" % tag)
			print("AMB part after tuft at ", (w.get_viewport().get_canvas_transform() * tuft.position) * 2.0)
	if "stills" in what:
		for b in ["meadow", "forest", "autumn", "coast", "swamp", "volcanic", "tundra"]:
			stand.call(b, spots[b])
			for hr in hours:
				at_hour.call(hr); hush.call(); await ready_.call(5.0); await shot("%s_%s_%02d" % [tag, b, int(hr)])
				if OS.get_cmdline_user_args().has("--offpair"):          # the same moment with Scene life off, for telling what it adds (clouds, motes)
					G.settings["life"] = "off"; await wait(0.2); await shot("%s_%s_%02d_off" % [tag, b, int(hr)]); G.settings["life"] = "full"
		stand.call("home", Vector2i(-1, -1)); p.position = w._free_near(city_spot.call()); w._limits(); w.cam.reset_smoothing(); flush.call()
		for hr in hours:
			at_hour.call(hr); hush.call(); await ready_.call(5.0); await shot("%s_city_%02d" % [tag, int(hr)])
	var only_f := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--films="): only_f = a.split("=")[1]
	var fw := func(nm: String) -> bool: return "films" in what and (only_f == "" or nm in only_f.split(","))
	if fw.call("meadow"):
		stand.call("meadow", spots.meadow); at_hour.call(11.0); await ready_.call(7.0); await film.call("meadow_noon", nfr)
		at_hour.call(23.0); hush.call(); await ready_.call(6.0); await film.call("meadow_night", nfr)
	if fw.call("forest"): stand.call("forest", spots.forest); at_hour.call(13.0); await ready_.call(6.0); await film.call("forest", nfr)
	if fw.call("coast"): stand.call("coast", spots.coast); at_hour.call(11.0); await ready_.call(8.0); await film.call("coast", nfr)
	if fw.call("city"): stand.call("home", Vector2i(-1, -1)); p.position = w._free_near(city_spot.call()); w._limits(); w.cam.reset_smoothing(); flush.call(); at_hour.call(22.5); await ready_.call(6.0); await film.call("city_night", nfr)
	if fw.call("volcanic"): stand.call("volcanic", spots.volcanic); at_hour.call(21.5); await ready_.call(6.0); await film.call("volcanic", nfr)
	if fw.call("tundra"): stand.call("tundra", spots.tundra); at_hour.call(10.0); await ready_.call(6.0); await film.call("tundra", nfr)
	if fw.call("autumn"): stand.call("autumn", spots.autumn); at_hour.call(15.0); await ready_.call(6.0); await film.call("autumn", nfr)
	if fw.call("swamp"): stand.call("swamp", spots.swamp); at_hour.call(23.0); await ready_.call(6.0); await film.call("swamp_night", nfr)
	if fw.call("grass"):
		stand.call("meadow", spots.grass); p.position = Vector2(spots.grass.x * 16 + 8, spots.grass.y * 16 + 13); w._limits(); w.cam.reset_smoothing(); at_hour.call(12.0); await ready_.call(4.0)
		p.position = Vector2(spots.grass.x * 16 + 8, spots.grass.y * 16 + 13); w.cam.reset_smoothing(); await wait(0.3)
		Input.action_press("move_right"); await film.call("grass_walk", nfr + 20); Input.action_release("move_right")
	if "perf" in what: await _ambient92_perf(w, p, spots, stand, at_hour, hush)
	hud.visible = true; hud.toasts.visible = true

func _ambient92_perf(w, p, spots: Dictionary, stand: Callable, at_hour: Callable, hush: Callable) -> void:
	## Frame time with Scene life on Full, Low and Off at the same spots: the busiest places (the meadow by day and night, the city at night).
	var places := [["meadow", 11.0], ["meadow", 23.0], ["home", 22.5], ["volcanic", 21.5]]
	for pl in places:
		stand.call(String(pl[0]), spots.get(String(pl[0]), Vector2i(-1, -1))); at_hour.call(float(pl[1])); hush.call()
		for m in ["full", "low", "off", "full"]:
			G.settings["life"] = m; await wait(3.0)
			var t0 := Time.get_ticks_usec(); var n := 0; var us := 0
			var amb = w.get("ambient")
			while n < 200:
				await get_tree().process_frame; n += 1
				if amb != null: us += int(amb.stats.usec)
			var ms := float(Time.get_ticks_usec() - t0) / 1000.0 / float(n)
			var nodes := 0
			if amb != null: nodes = amb.crit_root.get_child_count() + 6
			print("AMB perf %s %.1fh life=%s  frame %.2f ms  ambient script %.3f ms  critters %d motes %d glows %d nodes %d  objects %d" % [pl[0], pl[1], m, ms, float(us) / 1000.0 / float(n), int(amb.stats.critters) if amb != null else 0, int(amb.stats.motes) if amb != null else 0, int(amb.stats.glows) if amb != null else 0, nodes, int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT))])
	G.settings["life"] = "full"
const AMB_SPOTS := {"meadow": Vector2i(620, 10565), "forest": Vector2i(860, 10196), "coast": Vector2i(428, 9332), "volcanic": Vector2i(704, 6698), "tundra": Vector2i(386, 5540), "grass": Vector2i(534, 10350), "autumn": Vector2i(500, 9527), "swamp": Vector2i(374, 8987)}      # from --scan

class CfSheet extends Control:
	## 0.92.0 (cardsframe): one species' field model, all six frames of all five forms, on the table's sand, and the small views of its cards.
	var sp := ""
	func _draw() -> void:
		var f: Font = DB.fonts["Jersey10-Regular"]; var names := ["idle", "breath", "wind-up", "strike", "hurt", "felled"]
		draw_rect(Rect2(Vector2.ZERO, size), Color("2a2430"))
		for v in 5:
			for fr in 6:
				var cell := Rect2(fr * 82, v * 66 + 12, 80, 64); draw_rect(cell, Color("c9a77a")); draw_rect(Rect2(cell.position.x, cell.position.y + 61, 80, 1), Color("8a6a48"))
				if CardPic.has_field(sp): CardPic.draw_field(self, sp, v, fr, cell.position + Vector2(40, 61))
				elif fr < 2: DB.draw_creature(self, sp, v, fr, Rect2(cell.position.x + 2, cell.position.y + 2, 76, 58), Color.WHITE, false, 3)
		for fr in 6: draw_string(f, Vector2(fr * 82, 10), names[fr] if CardPic.has_field(sp) else ("no field model yet: the old drawing" if fr == 0 else ""), HORIZONTAL_ALIGNMENT_LEFT, -1, 12, Color("e8dcf0"))

class CfViews extends Control:
	## 0.92.0 (cardsframe): the small views of one species' cards at 1:1, as the hand, the thumbnails and the stations show them.
	var sp := ""
	func _draw() -> void:
		var f: Font = DB.fonts["Jersey10-Regular"]
		draw_rect(Rect2(Vector2.ZERO, size), Color("2a2430"))
		for v in 5:
			var x := 4.0 + v * 126.0; var ink := Color("2e2226")
			for k in 3:                                                   # the hand's crops: 67 x 38 (up to five cards), 52 x 38 (six or more), 67 x 31 (a name on two lines)
				var sz: Vector2 = [Vector2(67, 38), Vector2(52, 38), Vector2(67, 31)][k]; var at := Vector2(x + [0.0, 70.0, 0.0][k], [12.0, 12.0, 54.0][k])
				draw_rect(Rect2(at - Vector2(1, 1), sz + Vector2(2, 2)), ink)
				if CardPic.has(sp): CardPic.draw_crop(self, sp, v, Rect2(at, sz))
			draw_set_transform(Vector2(x + 72, 54)); CardThumb.face(self, {"sp": sp, "v": v, "mods": [], "lvl": 1, "grade": "essence", "uid": 7 + v, "art": 5}, "card"); draw_set_transform(Vector2.ZERO)
			draw_string(f, Vector2(x, 10), String(DB.RARITY[v]), HORIZONTAL_ALIGNMENT_LEFT, -1, 12, Color("e8dcf0"))

func _cardsframe(w, hud, p) -> void:
	## 0.92.0 (cardsframe): the card helpers' preview. For each species in --ids=a,b (default: the Burrow Fox), the card faces in all five forms,
	## the small views (hand crops, thumbnails), the field model's frames, and the table mid-game with the species on both sides.
	## Shots: cf_<id>_faces (forms 0-3), cf_<id>_mythic (form 4 and the field frames), cf_<id>_views, cf_<id>_table, cf_<id>_fight.
	## --what=faces,mythic,views,table picks parts. Also the frame and spell sheets (--what=frames,spells,backs,imbue,sale,ring) when asked.
	var ids := ["burrow_fox"]; var what := "faces,mythic,views,table"
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--ids="): ids = Array(a.split("=")[1].split(","))
		if a.begins_with("--what="): what = a.split("=")[1]
	CardPic.forget(); hud.close_window(false); hud.visible = false; hud.toasts.visible = false
	var card := func(sp: String, v: int, uid: int) -> Dictionary:
		return {"uid": uid, "art": 5, "sp": sp, "v": v, "mods": [], "lvl": 3, "grade": "essence", "gen": 0, "stall": false, "show": false, "bond": 0, "bonus": 1.0, "mint": false}
	if "frames" in what:                                                # the frames: every rarity of a creature card, the back, every kind of the other cards, quality and finish
		var cl2 := CanvasLayer.new(); cl2.layer = 60; add_child(cl2); var dk2 := ColorRect.new(); dk2.color = Color("2a2430"); dk2.set_anchors_preset(Control.PRESET_FULL_RECT); cl2.add_child(dk2)
		var sp0: String = ids[0]; var pages := []
		pages.append([card.call(sp0, 0, 700), card.call(sp0, 1, 701), card.call(sp0, 2, 702), card.call(sp0, 3, 703)])
		var c4: Dictionary = card.call(sp0, 4, 704); var cb: Dictionary = card.call(sp0, 0, 705); cb["back"] = true
		var by_kind := {}
		for sid in Ring.SPELL_ORDER:
			var kk := String(Ring.SPELLS[sid].kind)
			if not by_kind.has(kk) or Ring.rarity_of(sid) > Ring.rarity_of(String(by_kind[kk])): by_kind[kk] = sid
		var sp_cards := []
		for kk in ["spell", "utility", "trap", "gear", "field"]: sp_cards.append({"uid": 760 + sp_cards.size(), "spell": String(by_kind[kk]), "sp": sp0, "v": Ring.rarity_of(String(by_kind[kk])), "mods": [], "lvl": 1, "grade": "essence", "gen": 0, "art": 0})
		pages.append([c4, cb, sp_cards[0], sp_cards[1]]); pages.append([sp_cards[2], sp_cards[3], sp_cards[4], card.call("thistle_boar", 2, 706)])
		var qa: Dictionary = card.call(sp0, 1, 710); qa["q"] = 1; qa["qs"] = [1.0, 1.0, 1.0, 1.0]
		var qb: Dictionary = card.call(sp0, 1, 711); qb["q"] = 2; qb["qs"] = [2.0, 2.0, 2.0, 2.0]
		var qc: Dictionary = card.call(sp0, 1, 712); qc["q"] = 5; qc["qs"] = [5.0, 5.0, 5.0, 5.0]; qc["finish"] = "holo"
		var qd: Dictionary = card.call(sp0, 2, 713); qd["finish"] = "holo"; qd["slab"] = 9; qd["mods"] = ["radiant", "gentle"]
		pages.append([qa, qb, qc, qd])
		for pg in pages.size():
			var made := []
			for i in pages[pg].size():
				var cc: Dictionary = pages[pg][i]; var cv := CardView.new(); cv.position = Vector2(19 + i * 155, 4); cl2.add_child(cv)
				if cc.get("back", false): cv.face_down = true; cv.card = cc
				else: cv.show_card(cc)
				cv.shine = 1.3; cv.set_process(false); made.append(cv)
			var row := HBoxContainer.new(); row.position = Vector2(19, 240); row.add_theme_constant_override("separation", 6); cl2.add_child(row); made.append(row)
			for i in pages[pg].size():
				var cc2: Dictionary = pages[pg][i]
				if not cc2.get("back", false): row.add_child(CardThumb.new().setup(cc2, "card"))
			await wait(0.3); await shot("cf_frames_%d" % pg)
			for m in made: m.queue_free()
		cl2.queue_free()
	if "imbue" in what:                                                 # the imbuing screen, five cards at their own size: the blanks, half way, all made
		var got5 := []
		for i in 5: got5.append(card.call(String(ids[i % ids.size()]), [0, 1, 0, 2, 4][i], 720 + i))
		for i in 3: got5[i]["sp"] = String(DB.by_biome["meadow"][i + 1])
		var pr := PackReveal.new(hud, got5, "meadow", 2); hud.visible = true; hud.open(pr); await wait(0.6); await shot("cf_imbue_ready")
		pr._advance(); await wait(1.3); await shot("cf_imbue_half")
		for i in 6: pr._advance(); await wait(0.4)
		await wait(1.6); await shot("cf_imbue_done"); hud.close_window(false); hud.visible = false
	if "wear" in what:                                                  # a card bought worn, as the counter shows it, beside the same card sound
		var cl3 := CanvasLayer.new(); cl3.layer = 60; add_child(cl3); var dk3 := ColorRect.new(); dk3.color = Color("f3e8cc"); dk3.set_anchors_preset(Control.PRESET_FULL_RECT); cl3.add_child(dk3)
		for i in 2:
			var wc: Dictionary = card.call(String(ids[0]), 1, 730); var cv3 := CardView.new(); cv3.position = Vector2(60 + i * 200, 40); cl3.add_child(cv3); cv3.show_card(wc); cv3.set_process(false); cv3.shine = 1.3
			if i == 1:
				var wo := Control.new(); wo.set_anchors_preset(Control.PRESET_FULL_RECT); wo.mouse_filter = Control.MOUSE_FILTER_IGNORE; cv3.add_child(wo); wo.draw.connect(SaleWindow._wear.bind(wo, wc))
		await wait(0.3); await shot("cf_wear"); cl3.queue_free()
	if "fx" in what: await _cf_fx(hud, "after"); hud.visible = false      # spell effects on the table, frame by frame
	if "binder" in what:                                                # the binder (Cards) with every kind of thumbnail
		hud.visible = true
		for sid in ["firebolt", "war_drum", "snap_trap", "banner", "fog", "mend"]: G.grant_spell(sid)
		hud.open_menu("Cards"); await wait(0.5); await shot("cf_binder"); hud.close_window(false); hud.visible = false
	for sp in ids:
		if not DB.species.has(sp): print("CARDSFRAME no species ", sp); continue
		print("CARDSFRAME %s: picture %s, field model %s" % [sp, "yes" if CardPic.has(sp) else "no (old drawing)", "yes" if CardPic.has_field(sp) else "no (old drawing)"])
		var cl := CanvasLayer.new(); cl.layer = 60; add_child(cl); var dark := ColorRect.new(); dark.color = Color("2a2430"); dark.set_anchors_preset(Control.PRESET_FULL_RECT); cl.add_child(dark)
		if "faces" in what:
			for v in 4:
				var cv := CardView.new(); cv.position = Vector2(19 + v * 155, 4); cl.add_child(cv); cv.show_card(card.call(sp, v, 900 + v)); cv.shine = 1.3; cv.set_process(false)
			await wait(0.3); await shot("cf_%s_faces" % sp)
			for ch in cl.get_children():
				if ch != dark: ch.queue_free()
		if "mythic" in what:
			var cv4 := CardView.new(); cv4.position = Vector2(4, 4); cl.add_child(cv4); cv4.show_card(card.call(sp, 4, 904)); cv4.shine = 1.3; cv4.set_process(false)
			var fs := CfSheet.new(); fs.sp = sp; fs.position = Vector2(148, 4); fs.size = Vector2(492, 344); cl.add_child(fs)
			await wait(0.3); await shot("cf_%s_mythic" % sp)
			for ch in cl.get_children():
				if ch != dark: ch.queue_free()
		if "views" in what:
			var vw := CfViews.new(); vw.sp = sp; vw.position = Vector2(2, 2); vw.size = Vector2(636, 110); cl.add_child(vw)
			await wait(0.3); await shot("cf_%s_views" % sp)
			for ch in cl.get_children():
				if ch != dark: ch.queue_free()
		cl.queue_free()
		if "table" in what:                                             # the species on both sides of the table, its five forms in the hand
			hud.visible = true
			var rw := RingWindow.new(hud, TradeWindow.town_match("meadow")); hud.open(rw); await wait(1.2)
			rw.s.spirit[0] = 30; rw.s.spirit[1] = 30
			for side in 2:
				for l in 3:
					rw.s.units[side][l] = null
				rw.s.hand[side] = []
				for v in ([0, 1, 2] if side == 0 else [3, 4, 0]): rw.s.hand[side].append(card.call(sp, v, 950 + side * 10 + v))
				for l in 3: Ring.summon(rw.s, side, 0, l)
			for v in 3: rw.s.hand[0].append(card.call(sp, v * 2, 980 + v))
			for sid in ["firebolt", "war_drum", "snap_trap"]: rw.s.hand[0].append({"uid": 990 + rw.s.hand[0].size(), "spell": sid, "sp": sp, "v": Ring.rarity_of(sid), "mods": [], "lvl": 1, "grade": "essence", "gen": 0, "art": 0})
			rw.s.spirit[0] = 6; rw.s.spirit[1] = 4; rw._sync(); rw._forecast(); await wait(0.9); await shot("cf_%s_table" % sp)
			rw._fight(); await wait(1.05); await shot("cf_%s_fight" % sp); await wait(0.25); await shot("cf_%s_fight2" % sp)
			hud.close_window(false); hud.visible = false
	hud.visible = true; hud.toasts.visible = true

class WallMarks extends Node2D:
	var w
	func _draw() -> void:
		var c: Vector2 = get_viewport().get_camera_2d().get_screen_center_position(); var t0 := ((c - Vector2(340, 200)) / 16.0).floor(); var t1 := ((c + Vector2(340, 200)) / 16.0).ceil()
		for ty in range(int(t0.y), int(t1.y)):
			for tx in range(int(t0.x), int(t1.x)):
				var s: int = w.solid[ty * w.N + tx]
				if s != 0: draw_rect(Rect2(tx * 16 + 1, ty * 16 + 1, 14, 14), Color(1, 0, 0, 0.9) if s & 1 else (Color(1, 1, 0, 0.9) if s & 2 else Color(0, 0.6, 1, 0.9)), false, 1.0)

func _walls(w, hud, p) -> void:
	## 0.92.8 (walls): the city round the North Gate, each shot once plain and once with the blocked tiles outlined (red wall or water,
	## yellow prop, blue building), to find walls that show nothing.
	hud.visible = false; hud.toasts.visible = false; w.spawn_t = 99999.0
	if not w.zone.is_empty(): w.leave(); await wait(0.6)
	var g: Vector2i = w.gate_tile(); var mk := WallMarks.new(); mk.w = w; mk.z_index = 4000; w.add_child(mk)
	var spots := [Vector2i(0, 4), Vector2i(0, -6), Vector2i(-18, 4), Vector2i(18, 4), Vector2i(0, 16), Vector2i(-18, 16), Vector2i(18, 16)]
	for i in spots.size():
		p.position = Vector2(g + spots[i]) * 16.0 + Vector2(8, 8); w._limits(); w._update_chunks(true)
		while not w.bake_queue.is_empty(): w._bake(w.bake_queue.pop_front())
		w.cam.reset_smoothing(); mk.visible = false; await wait(0.5); await shot("walls_%d" % i)
		mk.visible = true; mk.queue_redraw(); await wait(0.2); await shot("walls_%d_m" % i)
	var seen := {}
	for ty in range(g.y - 4, g.y + 24):
		for tx in range(g.x - 40, g.x + 40):
			var sv: int = w.solid[ty * w.N + tx]
			if sv == 0 or sv & 3 != 0: continue
			seen["v%d" % sv] = int(seen.get("v%d" % sv, 0)) + 1
			if sv & 4 == 0: continue
			var who := "extra" if w.solid_extra.has(ty * w.N + tx) else "?"
			for b in G.state.buildings:
				var d = DB.fix(String(b.type), 0) if DB.has_method("fix") else {}
				var bw := int(d.get("tw", 1)) if d is Dictionary else 1; var bh := int(d.get("th", 1)) if d is Dictionary else 1
				if tx >= int(b.get("tx", -99)) and tx < int(b.get("tx", -99)) + bw and ty >= int(b.get("ty", -99)) and ty < int(b.get("ty", -99)) + bh: who = String(b.type)
			seen[who] = int(seen.get(who, 0)) + 1
	print("WALLS who: ", seen, " gate ", g)
	var cm: Vector2i = World.CITY_MID; var im := Image.create(320, 260, false, Image.FORMAT_RGB8)
	for yy in 260:
		for xx in 320:
			var tx := cm.x - 160 + xx; var ty := cm.y - 130 + yy; w._need(tx, ty); var sv: int = w.solid[ty * w.N + tx]
			im.set_pixel(xx, yy, Color(0.35, 0.55, 0.3) if sv == 0 else (Color(0.1, 0.3, 0.8) if sv == 1 and false else (Color(0.9, 0.1, 0.1) if sv & 1 else (Color(0.9, 0.8, 0.1) if sv & 2 else Color(0.1, 0.6, 1)))))
	im.save_png(PEEK + "/city_solid.png")
	mk.queue_free(); hud.visible = true

func _allcards(hud) -> void:
	## 0.92.6 (allcards): every creature in all five forms, then every spell, utility, trap, gear and field card, as real card faces,
	## four to a shot (allc_000 ...). ALLC lines list what each shot holds.
	CardPic.forget(); hud.close_window(false); hud.visible = false; hud.toasts.visible = false
	var list := []
	for sp in DB.species.keys():
		for v in 5: list.append({"uid": 3000 + list.size(), "art": 5, "sp": String(sp), "v": v, "mods": [], "lvl": 3, "grade": "essence", "gen": 0, "stall": false, "show": false, "bond": 0, "bonus": 1.0, "mint": false})
	for sid in Ring.SPELL_ORDER:
		list.append({"uid": 3000 + list.size(), "spell": String(sid), "sp": "burrow_fox", "v": Ring.rarity_of(String(sid)), "mods": [], "lvl": 1, "grade": "essence", "gen": 0, "art": 0})
	var cl := CanvasLayer.new(); cl.layer = 60; add_child(cl); var dark := ColorRect.new(); dark.color = Color("2a2430"); dark.set_anchors_preset(Control.PRESET_FULL_RECT); cl.add_child(dark)
	var k := 0
	while k < list.size():
		var made := []; var names := []
		for i in 4:
			if k + i >= list.size(): break
			var cc: Dictionary = list[k + i]; var cv := CardView.new(); cv.position = Vector2(19 + i * 155, 4); cl.add_child(cv); cv.show_card(cc); cv.shine = 1.3; cv.set_process(false); made.append(cv)
			names.append(String(cc.get("spell", "")) if cc.has("spell") else "%s:%d" % [cc.sp, cc.v])
		await wait(0.12); await shot("allc_%03d" % (k / 4)); print("ALLC %03d %s" % [k / 4, ",".join(names)])
		for m in made: m.queue_free()
		k += 4
	cl.queue_free(); hud.visible = true; hud.toasts.visible = true

func _cf_fx(hud, tag: String) -> void:
	## 0.92.0 (cardsframe): spell effects on the table, frame by frame (the same in the untouched build, for before | after strips).
	var rw := RingWindow.new(hud, TradeWindow.town_match("meadow")); hud.visible = true; hud.open(rw); await wait(1.6)
	var mk := func(sp: String, v: int, uid: int) -> Dictionary: return {"uid": uid, "sp": sp, "v": v, "mods": [], "lvl": 1, "grade": "essence", "gen": 0, "art": 5}
	rw.s.spirit[0] = 30; rw.s.spirit[1] = 30
	for side in 2:
		for l in 3: rw.s.units[side][l] = null
		rw.s.hand[side] = []
		for k in 3: rw.s.hand[side].append(mk.call(["pasture_ram", "moss_wolf", "burrow_fox"][k] if side == 0 else ["thistle_boar", "meadow_hopper", "bramble_hen"][k], 0, 600 + side * 10 + k))
		for l in 3: Ring.summon(rw.s, side, 0, l)
	for u in rw.s.units[1]: u.hp = maxi(int(u.hp), 6)
	rw.s.spirit[0] = 9; rw._sync(); await wait(1.0)
	for id in ["firebolt", "fireball", "frost_nova", "ward", "mend", "snare", "chain", "banish", "mass_mend", "tidal_wave"]:
		var st3: Dictionary = Ring.clone(rw.s); st3.hand[0] = [Ring.spell_card(id)]; st3.spirit[0] = 10
		var ts: Array = Ring.targets(st3, 0, Ring.spell_card(id))
		if ts.is_empty(): continue
		var pre: Dictionary = Ring.clone(st3); Ring.cast(st3, 0, 0, ts[0]); rw.fx.clear(); rw._play_fx(0, Ring.spell_card(id), ts[0], pre, st3)
		for k in 4: await wait(0.18); await shot("cffx_%s_%s_%d" % [tag, id, k])
		await wait(0.6); rw._sync(rw.s)
	hud.close_window(false)

class Cards1Sheet extends Control:
	## 0.92.0 (cards1): one species: the old staged picture of each form (CardArt.paint) over the new picture of the same form in the
	## same 124 x 100 window (assets/card_art, cut at the Common window; the Epic and Mythic rows at the same spot of their master),
	## then the new field model's six frames for the Common and the Gilded form on the table's sand. All at 1:1.
	var sp := ""
	func _draw() -> void:
		draw_rect(Rect2(Vector2.ZERO, size), Color("221c28"))
		var tex: Texture2D = DB.t("card_art/" + sp)
		for v in 5:
			var x := v * 128.0
			CardArt.paint(self, {"uid": 1, "sp": sp, "v": v, "mods": [], "lvl": 1, "grade": "essence", "art": 0}, Rect2(x, 0, 124, 100), 0.0)
			var src: Rect2 = [Rect2(0, 0, 124, 100), Rect2(0, 100, 124, 100), Rect2(0, 200, 124, 100), Rect2(5, 302, 124, 100), Rect2(5, 428, 124, 100)][v]
			draw_texture_rect_region(tex, Rect2(x, 104, 124, 100), src)
		var ft: Texture2D = DB.t("creatures_field/" + sp)
		for r in [0, 4]:
			var y := 210.0 + (0 if r == 0 else 70)
			draw_rect(Rect2(0, y, 480, 64), Color("d8c08e"))
			draw_texture_rect_region(ft, Rect2(0, y, 480, 64), Rect2(0, r * 64, 480, 64))
		draw_string(ThemeDB.fallback_font, Vector2(488, 222), String(DB.species[sp].name), HORIZONTAL_ALIGNMENT_LEFT, -1, 10, Color(1, 1, 1, 0.9))
		draw_string(ThemeDB.fallback_font, Vector2(488, 236), "top: before", HORIZONTAL_ALIGNMENT_LEFT, -1, 8, Color(1, 1, 1, 0.7))
		draw_string(ThemeDB.fallback_font, Vector2(488, 248), "middle: after", HORIZONTAL_ALIGNMENT_LEFT, -1, 8, Color(1, 1, 1, 0.7))

func _cards1(w, hud, p) -> void:
	## 0.92.0 (cards1): the Greenlands' 27 species (--ids=a,b to pick): a sheet each, the old card picture over the new one for all five
	## forms, and the new field model's frames. Shots cards1_<id>.png. The cards-frame helper's mode "cardsframe" shows them in the real card.
	var ids := ["meadow_hopper", "thistle_boar", "clover_stag", "dew_slime", "bramble_hen", "burrow_fox", "honey_beetle", "pasture_ram", "moss_wolf",
		"capling", "bark_stumpkin", "hollow_owl", "thorn_spider", "fern_raptor", "elder_bear", "gloom_bat", "leaf_hare", "acorn_squirrel", "maple_stag",
		"harvest_boar", "gourd_golem", "ember_owl", "thorn_fox", "scarecrow", "boss_king_slime", "boss_hollow_stag", "boss_autumn"]
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--ids="): ids = Array(a.split("=")[1].split(","))
	hud.close_window(false); hud.visible = false
	var layer := CanvasLayer.new(); layer.layer = 20; add_child(layer)
	var sh := Cards1Sheet.new(); sh.size = Vector2(640, 360); layer.add_child(sh)
	for id in ids:
		sh.sp = String(id); sh.queue_redraw(); await wait(0.25); await shot("cards1_" + String(id))
	layer.queue_free(); hud.visible = true

class Cards2Sheet extends Control:
	## 0.92.0 (cards2): one species: the old staged picture of each form (CardArt.paint) over the new picture of the same form in the
	## same 124 x 100 window (assets/card_art: rows 0-2 whole, the Epic and Mythic rows at the same spot of their master), then the new
	## field model's six frames for the Common and the Gilded form on the table's sand. All at 1:1.
	var sp := ""
	func _draw() -> void:
		draw_rect(Rect2(Vector2.ZERO, size), Color("221c28"))
		var tex: Texture2D = DB.t("card_art/" + sp)
		for v in 5:
			var x := v * 128.0
			CardArt.paint(self, {"uid": 1, "sp": sp, "v": v, "mods": [], "lvl": 1, "grade": "essence", "art": 0}, Rect2(x, 0, 124, 100), 0.0)
			var src: Rect2 = [Rect2(0, 0, 124, 100), Rect2(0, 100, 124, 100), Rect2(0, 200, 124, 100), Rect2(5, 302, 124, 100), Rect2(5, 428, 124, 100)][v]
			draw_texture_rect_region(tex, Rect2(x, 104, 124, 100), src)
		var ft: Texture2D = DB.t("creatures_field/" + sp)
		for r in [0, 4]:
			var y := 210.0 + (0 if r == 0 else 70)
			draw_rect(Rect2(0, y, 480, 64), Color("d8c08e"))
			draw_texture_rect_region(ft, Rect2(0, y, 480, 64), Rect2(0, r * 64, 480, 64))
		draw_string(ThemeDB.fallback_font, Vector2(488, 222), String(DB.species[sp].name), HORIZONTAL_ALIGNMENT_LEFT, -1, 10, Color(1, 1, 1, 0.9))
		draw_string(ThemeDB.fallback_font, Vector2(488, 236), "top: before", HORIZONTAL_ALIGNMENT_LEFT, -1, 8, Color(1, 1, 1, 0.7))
		draw_string(ThemeDB.fallback_font, Vector2(488, 248), "middle: after", HORIZONTAL_ALIGNMENT_LEFT, -1, 8, Color(1, 1, 1, 0.7))

func _cards2(w, hud, p) -> void:
	## 0.92.0 (cards2): the Tidelands' 24 species, the caves' six and the four bosses (--ids=a,b to pick): a sheet each, the old card
	## picture over the new one for all five forms, and the new field model's frames. Shots cards2_<id>.png. The cards-frame helper's
	## mode "cardsframe" shows them in the real card.
	var ids := ["tide_crab", "salt_gull", "shore_seal", "reef_jelly", "tidepool_snail", "surf_otter", "sea_serpent", "harbor_pelican",
		"bog_toad", "mire_slime", "reed_heron", "marsh_snapper", "mud_eel", "lantern_jelly", "bloom_shambler", "fen_croc",
		"glow_capling", "spore_slime", "mycelid", "puff_moth", "rot_toad", "stalker_spider", "shelf_tortoise", "elder_morel",
		"cave_bat", "ore_crawler", "blind_newt", "stalag_crab", "gloom_slime", "tunnel_worm", "boss_coast", "boss_swamp", "boss_fungal", "boss_broodmother"]
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--ids="): ids = Array(a.split("=")[1].split(","))
	hud.close_window(false); hud.visible = false
	var layer := CanvasLayer.new(); layer.layer = 20; add_child(layer)
	var sh := Cards2Sheet.new(); sh.size = Vector2(640, 360); layer.add_child(sh)
	for id in ids:
		sh.sp = String(id); sh.queue_redraw(); await wait(0.25); await shot("cards2_" + String(id))
	layer.queue_free(); hud.visible = true

func _leftover(w, hud, p) -> void:
	## 0.92.0: what the art overhaul had not reached: the places you find in a zone (an old statue, a clear spring, an alpha den, a chest shut
	## and open), the Sealed Vault's door, the ladder out of a dungeon and a secret cave with its shaft of daylight, every repainted cell in a row
	## on grass and on a dungeon floor, and the build menu's tiles. Each spot at noon, golden hour and night; the same mode is run on an
	## untouched build for the "before" pictures.  --what=poi,vault,under,rows,plate,logo,build  --hours=12,18.6,22.5  --tag=lo
	var hours := [12.0, 18.6, 22.5]; var what := "poi,vault,under,rows,plate,logo,build"; var tag := "lo"
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--hours="):
			hours = []
			for q in a.split("=")[1].split(","): hours.append(float(q))
		if a.begins_with("--what="): what = a.split("=")[1]
		if a.begins_with("--tag="): tag = a.split("=")[1]
	hud.close_window(false); hud.visible = false; hud.toasts.visible = false
	var at_hour := func(hr: float) -> void: G.state.time = floor(G.state.time / DB.DAY_LEN) * DB.DAY_LEN + DB.DAY_LEN * hr / 24.0
	var flush := func() -> void:
		w._update_chunks(true)
		while not w.bake_queue.is_empty(): w._bake(w.bake_queue.pop_front())
	var hush := func() -> void:
		w.spawn_t = 99999.0; w.weather = "clear"; w.weather_t = 99999.0; p.iframes = 99999.0
		for c in w.creatures:
			if is_instance_valid(c): c.queue_free()
		w.creatures.clear()
	var stand := func(t: Vector2) -> void:
		p.position = w._free_near(t * 16.0 + Vector2(8, 8)); w._limits(); w._update_chunks(true); w.cam.reset_smoothing()
	var poi := func(kind: String, b: String, nth: int) -> Dictionary:
		var hits := []
		for q in w.pois:
			if String(q.kind) == kind and (b == "" or String(q.get("biome", "")) == b): hits.append(q)
		hits.sort_custom(func(a, c): return int(a.ty) * 4096 + int(a.tx) < int(c.ty) * 4096 + int(c.tx))
		return hits[mini(nth, hits.size() - 1)] if not hits.is_empty() else {}
	if "poi" in what:                                                   # [tag, kind, zone, which one, offset in tiles from it to the middle of the picture]
		for sp in [["statue", "statue", "meadow", 0, Vector2(3, 1)], ["spring", "spring", "meadow", 0, Vector2(3, 1)], ["den", "den", "forest", 0, Vector2(3, 1)],
				["chest", "chest", "coast", 0, Vector2(3, 1)], ["statue2", "statue", "tundra", 0, Vector2(3, 1)], ["spring2", "spring", "desert", 0, Vector2(3, 1)], ["den2", "den", "volcanic", 0, Vector2(3, 1)]]:
			var q: Dictionary = poi.call(String(sp[1]), String(sp[2]), int(sp[3]))
			if q.is_empty(): print("LEFTOVER no ", sp); continue
			if not w.zone.is_empty(): w.leave()
			w.arrive(String(sp[2])); hush.call(); stand.call(Vector2(int(q.tx), int(q.ty)) + (sp[4] as Vector2)); print("LEFTOVER spot %s at %d,%d" % [sp[0], int(q.tx), int(q.ty)])
			for hr in hours:
				at_hour.call(hr); hush.call(); flush.call(); await wait(2.6); await shot("%s_%s_%02d" % [tag, String(sp[0]), int(hr)])
	if "vault" in what:                                                 # the Sealed Vault on the Sealed Isle
		var q: Dictionary = poi.call("vault", "", 0)
		if not q.is_empty():
			if not w.zone.is_empty(): w.leave()
			w.arrive("vault"); hush.call(); stand.call(Vector2(int(q.tx), int(q.ty)) + Vector2(3, 2))
			for hr in hours:
				at_hour.call(hr); hush.call(); flush.call(); await wait(2.6); await shot("%s_vault_%02d" % [tag, int(hr)])
	if "under" in what:                                                 # the ladder out of a dungeon and out of a secret cave, where you arrive
		at_hour.call(12.0)
		var got := 0
		for b in DB.ZONE_ORDER:
			if got >= 2 or w.mouth_of(b).is_empty(): continue
			got += 1
			if not w.zone.is_empty(): w.leave()
			w.arrive(b); hush.call(); var mo: Dictionary = w.mouth_of(b)
			p.position = Vector2(int(mo.tx) * 16 + 8, (int(mo.ty) + 1) * 16 + 8); w._limits(); await wait(0.5); w.enter(mo); hush.call(); w.cam.reset_smoothing()
			p.position += Vector2(0, 26); w.cam.reset_smoothing(); flush.call(); await wait(2.6); await shot("%s_ladder_%s" % [tag, b])
			w.leave()
		for b in ["forest", "crystal"]:
			var q: Dictionary = poi.call("cave", b, 0)
			if q.is_empty(): continue
			if not w.zone.is_empty(): w.leave()
			w.arrive(b); hush.call(); stand.call(Vector2(int(q.tx), int(q.ty) + 2)); w.enter(q); hush.call(); w.cam.reset_smoothing()
			p.position += Vector2(0, 26); w.cam.reset_smoothing(); flush.call(); await wait(2.6); await shot("%s_ladder_cave_%s" % [tag, b])
			w.leave()
	if "rows" in what:                                                  # every repainted cell in a row, on the meadow's grass (noon, night) and on a dungeon floor
		var ids := ["chest", "chest_open", "statue", "hero_statue", "spring", "den", "fence", "rock_ore", "pig_coal", "stairs", "dungeon_gate", "boss_door"]
		var lay := func() -> Array:
			var made := []; var x := -276.0
			for id in ids:
				var m9: Dictionary = DB.props[id]; var s9 := Sprite2D.new(); s9.texture = DB.prop_tex(id); s9.centered = false; s9.offset = Vector2(-int(m9.w) / 2, -int(m9.h) + 2)
				x += float(m9.w) / 2.0 + 3.0; s9.position = (p.position + Vector2(x, -60.0)).round(); x += float(m9.w) / 2.0 + 3.0
				if int(m9.h) >= 15 and id != "stairs": s9.add_child(Atmosphere.shadow(s9.texture, s9.offset))
				w.ents.add_child(s9); made.append(s9)
			var ld := Sprite2D.new(); ld.texture = DB.t("world/exit_ladder"); ld.centered = false; ld.offset = Vector2(-13, -47); ld.position = (p.position + Vector2(-60.0, 70.0)).round(); w.ents.add_child(ld); made.append(ld)
			var beam := Sprite2D.new(); beam.texture = DB.t("world/exit_shaft"); beam.centered = false; beam.offset = Vector2(-20, -94); beam.material = Atmosphere.add_mat(); ld.add_child(beam)
			return made
		if not w.zone.is_empty(): w.leave()
		w.arrive("meadow"); hush.call(); stand.call(Vector2(w.centers["meadow"]) + Vector2(14, 20)); p.visible = false
		var made: Array = lay.call()
		for hr in [12.0, 22.5]:
			at_hour.call(hr); hush.call(); flush.call(); await wait(2.6); await shot("%s_rows_grass_%02d" % [tag, int(hr)])
		for s9 in made: s9.queue_free()
		at_hour.call(12.0); var mo2: Dictionary = {}
		for b in DB.ZONE_ORDER:
			if mo2.is_empty(): mo2 = w.mouth_of(b)
		p.position = Vector2(int(mo2.tx) * 16 + 8, (int(mo2.ty) + 1) * 16 + 8); w._limits(); await wait(0.5); w.enter(mo2); hush.call()
		if w.zone.rooms.size() > 1: stand.call(Vector2(w.zone.rooms[1].c.x, w.zone.rooms[1].c.y))
		made = lay.call(); flush.call(); await wait(2.6); await shot("%s_rows_dungeon" % tag)
		for s9 in made: s9.queue_free()
		w.leave(); p.visible = true
	if "plate" in what:                                                 # the marks over creatures: enemies (one a leader, one that has eaten twice) and a gem for each rarity
		if not w.zone.is_empty(): w.leave()
		w.arrive("meadow"); hush.call(); stand.call(Vector2(w.centers["meadow"]) + Vector2(-20, -30)); at_hour.call(12.0)
		var cs := []
		for k in 3:
			var c = w.spawn_creature(G.make_inst(["foe_poacher", "foe_poacher_captain", "foe_snarer"][k], 4 + k * 3, 1.0), p.position + Vector2(-70 + k * 70, -46)); c.set_physics_process(false); cs.append(c)
			if k == 2: c.fed = 2
		for k in 4:
			var inst: Dictionary = G.make_inst("burrow_fox", 3, 1.0); inst.v = k + 1
			var c = w.spawn_creature(inst, p.position + Vector2(-105 + k * 70, 40)); c.set_physics_process(false); cs.append(c)
		for hr in [12.0, 22.5]:
			at_hour.call(hr); w.spawn_t = 99999.0; w.weather = "clear"; flush.call(); await wait(1.6); await shot("%s_plate_%02d" % [tag, int(hr)])
		for c in cs:
			if is_instance_valid(c): c.queue_free()
		w.creatures.clear()
	if "logo" in what:                                                  # the shop's logo, drawn at the press
		if not w.zone.is_empty(): w.leave()
		w.arrive("home"); await wait(0.4); hud.visible = true; hud.open(LogoWindow.new(hud)); await wait(0.5); await shot("%s_logo" % tag); _size("logo", hud.window); hud.close_window(false); hud.visible = false
	if "build" in what:                                                 # the build menu's tiles: the first shelf, and the Decor shelf
		if not w.zone.is_empty(): w.leave()
		w.arrive("home"); await wait(0.4); hud.visible = true; G.state.gold = 900000
		for k in DB.ITEM_ORDER: G.state.items[k] = 900
		BuildWindow.shelf = 0; hud.open(BuildWindow.new(hud)); await wait(0.5); await shot("%s_build" % tag); _size("build", hud.window); hud.close_window()
		BuildWindow.shelf = BuildWindow.DECOR_SHELF; BuildWindow.decor_cat = ""; BuildWindow.decor_set = ""; hud.open(BuildWindow.new(hud)); await wait(0.5); await shot("%s_build_decor" % tag); hud.close_window()
		BuildWindow.shelf = 0
	hud.visible = true; hud.toasts.visible = true

func _tour92(w, hud, p) -> void:
	## 0.92.0 (lead's final look): every zone at noon and at night where you land, a cave mouth's dungeon, the city and the shop, with the HUD hidden.
	hud.close_window(false); hud.visible = false; hud.toasts.visible = false
	var at_hour := func(hr: float) -> void: G.state.time = floor(G.state.time / DB.DAY_LEN) * DB.DAY_LEN + DB.DAY_LEN * hr / 24.0
	var settle := func() -> void:
		w._daylight(); w.lighting._process(10.0); w.atmos._process(10.0)
		await get_tree().process_frame; await get_tree().process_frame
	var flush := func() -> void:
		w._update_chunks(true)
		while not w.bake_queue.is_empty(): w._bake(w.bake_queue.pop_front())
	var zones: Array = w.order.duplicate()
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--zones="): zones = Array(a.split("=")[1].split(","))
	for z in zones:
		if not w.zone.is_empty(): w.leave()
		w.arrive(String(z)); w.spawn_t = 99999.0; w.weather = "clear"; w.weather_t = 99999.0; p.iframes = 99999.0
		w.cam.reset_smoothing(); flush.call()
		for hr in [12.0, 21.5]:
			at_hour.call(hr); await wait(1.2); await settle.call(); await shot("tour_%s_%02d" % [z, int(hr)])
	if not w.zone.is_empty(): w.leave()
	at_hour.call(12.0); w.cam.reset_smoothing(); flush.call(); await wait(1.5); await settle.call(); await shot("tour_city_12")
	at_hour.call(21.5); await wait(1.5); await settle.call(); await shot("tour_city_21")
	w.enter_shop(); w.cam.reset_smoothing(); flush.call(); await wait(2.0); await settle.call(); await shot("tour_shop_21")
	at_hour.call(13.0); await wait(1.5); await settle.call(); await shot("tour_shop_13")
	w.leave()
	w.arrive("forest"); var mo: Dictionary = w.mouth_of("forest")
	p.position = Vector2(int(mo.tx) * 16 + 8, (int(mo.ty) + 1) * 16 + 8); w._limits(); await wait(0.5); w.enter(mo); w.spawn_t = 99999.0; w.cam.reset_smoothing(); flush.call(); await wait(2.0); await settle.call(); await shot("tour_dungeon")
	w.leave()

func _open280(w) -> void:
	## 1.18.0: what is free and what is taken in the open country of every zone, for art_src/art283_strew.py: /tmp/open_<zone>.bin, two bytes a tile
	## (1 dry land, 2 road, 4 kept for something, 8 solid, 16 something solid stands here, 32 a plant, 64 lies flat, 128 a small place; then the ground), and .json.
	var rocks := []; for k in w.rock_ids: rocks.append(int(k))
	for zi in w.order.size():
		var b: String = w.order[zi]; var y0: int = w.zone_y0(zi); var f := FileAccess.open("/tmp/open_%s.bin" % b, FileAccess.WRITE); var row := PackedByteArray(); row.resize(World.N * 2); var pl := []
		for y in World.ZH:
			for x in World.N:
				var t := Vector2i(x, y0 + y); w._need(x, t.y); var i := t.y * World.N + x; var c := 0
				if w._land(t) and not w.plan_wet(t): c |= 1
				if w.plan_hit(t, ["road"]): c |= 2
				if w.kept.has(i) or w.pads.has(i) or w.beside.has(i) or w.on_ring(t): c |= 4
				if w.solid_extra.has(i): c |= 8
				if w.placed.has(i): c |= 16 if int(DB.props[w.placed[i]].solid) == 1 or Fences.kind(String(w.placed[i])) != "" else 32      # (a hedge counts as solid: nothing is set down in one)
				if w.flats.has(i): c |= 64
				if Scenes.taken(b, x, y): c |= 128
				row[x * 2] = c; row[x * 2 + 1] = int(w.ground[i])
			f.store_buffer(row)
		f.close(); var pois := []
		for q in w.pois + w.plan_pois: if int(q.ty) >= y0 and int(q.ty) < y0 + World.ZH: pois.append([int(q.tx), int(q.ty) - y0, String(q.kind)])
		var names := {}; for k in w.gi: names[String(k)] = int(w.gi[k])
		FileAccess.open("/tmp/open_%s.json" % b, FileAccess.WRITE).store_string(JSON.stringify({"w": World.N, "h": World.ZH, "y0": y0, "rock": rocks, "ground": names, "pois": pois, "villages": w.village_rects.map(func(r): return [r.position.x, r.position.y - y0, r.size.x, r.size.y])})); print("HARV open ", b)

func _dump_zone(w, zi: int) -> void:
	var zb: String = w.order[zi]; var zr: Rect2i = w.zone_rect(zi); zr = Rect2i(zr.position, Vector2i(World.N, World.ZH + 120))
	var fz := FileAccess.open("/tmp/zone_%s.bin" % zb, FileAccess.WRITE); var row_z := PackedByteArray(); row_z.resize(zr.size.x); var names := {}
	for k_z in w.gi: names[int(w.gi[k_z])] = String(k_z)
	for y in range(zr.position.y, zr.end.y):
		for x in zr.size.x:
			w._need(x, y); var i_z := y * World.N + x; var g_z := int(w.ground[i_z]); var c_z := 0
			if w.rock_ids.has(g_z) or g_z == w.gi.ruin_wall: c_z = 3
			elif g_z == w.gi.water or g_z == w.gi.water2 or g_z == w.gi.lava: c_z = 2
			elif g_z == w.gi.path or g_z == w.gi.bridge: c_z = 1
			elif g_z == w.gi.sand: c_z = 4
			elif g_z in [w.gi.ice, w.gi.ruin_floor, w.gi.cave_floor, w.gi.planks, w.gi.soil, w.gi.cobble]: c_z = 5
			if w.kept.has(i_z): c_z += 16
			if w.cleared.has((y / 2) * World.N + x / 2): c_z += 32
			if w.placed.has(i_z): c_z += 64
			row_z[x] = c_z
		fz.store_buffer(row_z)
	fz.close(); var out_z := {"w": zr.size.x, "h": zr.size.y, "y0": zr.position.y, "center": [w.centers[zb].x, w.centers[zb].y - zr.position.y], "pois": [], "villages": [], "haunts": [], "stations": {}, "placed": []}
	for q in w.pois + w.plan_pois:
		if zr.has_point(Vector2i(int(q.tx), int(q.ty))): out_z.pois.append([String(q.kind), String(q.get("name", "")), int(q.tx), int(q.ty) - zr.position.y])
	for rc in w.village_rects: if Rect2(zr).intersects(rc): out_z.villages.append([rc.position.x, rc.position.y - zr.position.y, rc.size.x, rc.size.y])
	for k_z in w.stations: if String(k_z).begins_with(zb): out_z.stations[k_z] = [w.stations[k_z].x, w.stations[k_z].y - zr.position.y]
	for f in ZonePlan.ZONES[zb].plan: if String(f[0]) == "haunt": out_z.haunts.append([f[1], f[2], f[3], str(f[4])])
	for i_p in w.placed: if zr.has_point(Vector2i(int(i_p) % World.N, int(i_p) / World.N)): out_z.placed.append([String(w.placed[i_p]), int(i_p) % World.N, int(i_p) / World.N - zr.position.y])
	out_z["beds"] = w.ore_beds.filter(func(q): return String(q.biome) == zb); FileAccess.open("/tmp/zone_%s.json" % zb, FileAccess.WRITE).store_string(JSON.stringify(out_z)); print("DUMP ", zb, " ", zr)

func _gear190() -> void:
	var hud = main.hud; var w = hud.world; var p = w.player; hud.close_window(false); G.state.player.level = 25; p.iframes = 99999.0; G.state.time = DB.DAY_LEN * 1.5; w.leave(); w.arrive("meadow"); await wait(0.4)
	var dress := func(z: String, si: int, n: int, charm := 0) -> void:
		G.state.player["equip"] = {}; var i5 := 0
		for sl in ["head", "body", "hands", "feet"]: if i5 < n: G.state.player.equip[sl] = DB.zone_armor_id(z, si, sl); i5 += 1
		if charm > 0: G.state.player.equip["charm"] = "charm_%d" % charm
		G.recalc()
	var foes5 := func(n: int) -> Array:
		for c in w.creatures: if is_instance_valid(c): c.queue_free()
		await wait(0.1); var out := []
		for k in n: var c: Creature = w.spawn_creature(G.make_inst("foe_goblin", 3, 1.0), w._free_near(p.position + Vector2(-50 + k * 30, -34 + (k % 2) * 50))); c.max_hp = 4000.0; c.hp = 4000.0; c.set_physics_process(false); out.append(c)
		return out
	p.position = w._free_near(p.position + Vector2(-160, 60)); w.cam.reset_smoothing(); await wait(0.4)
	var fs: Array = await foes5.call(4)
	dress.call("barrens", 0, 4); p.kn.n["bones"] = 4; dress.call("barrens", 0, 4); await wait(0.2); await shot("g_bones")
	dress.call("crystal", 0, 4); p.unhurt = 30.0; await wait(0.2); await shot("g_shell"); p.iframes = 0.0; p.take_hit(5.0, p.position + Vector2(9, 0)); await wait(0.12); await shot("g_shell_break")
	dress.call("swamp", 0, 4); p.unhurt = 0.0; await wait(0.3); await shot("g_mire")
	dress.call("autumn", 1, 4); p.auto_aim = Vector2.RIGHT; p._try_dash(Vector2.RIGHT); await wait(0.5); await shot("g_decoy")
	dress.call("volcanic", 1, 4); p.dash_charges = 2; p._try_dash(Vector2.LEFT); await wait(0.45); await shot("g_fire")
	dress.call("desert", 0, 4); G.state.player.weapon = "sword"; p.atk_dir = Vector2.UP; p.kn.finisher(); await wait(0.25); await shot("g_scorch")
	dress.call("coast", 1, 4); p.kn.after_dash = 1.0; p.kn.hit(fs[0], Vector2.UP, true, true, false, fs[0].position); await wait(0.16); await shot("g_riptide")
	dress.call("fungal", 1, 4); p.kn.cast("nova"); await wait(0.5); await shot("g_buds")
	dress.call("desert", 1, 4); p.kn.calm_t = 9.0; p.auto_aim = Vector2.ZERO; await wait(0.6); await shot("g_unseen")
	G.state.player["wlv"] = {"greatsword": 1}; G.state.player["wgr"] = {}; G.knacks["Ground Breaker"] = 1; G.state.player.weapon = "greatsword"; p.atk_dir = Vector2.UP; p.kn.finisher(); await wait(0.34); await shot("g_crack")
	G.state.player.weapon = "sword"; dress.call("forest", 0, 2, 4); G.state.player.equip["hands"] = DB.zone_armor_id("tundra", 1, "hands"); G.state.player.equip["feet"] = DB.zone_armor_id("tundra", 1, "feet"); G.recalc()
	for id in ["body_115", "head_103", "charm_5"]: G.gain_gear(id)
	hud.open_menu("Hero"); await wait(0.5); await shot("g_hero"); hud.window.gear_sel = "powers"; hud.window.rebuild(); await wait(0.3); await shot("g_hero_powers"); hud.window.gear_sel = "body"; hud.window.rebuild(); await wait(0.3); await shot("g_hero_peg")
	hud.window.go("Bag"); await wait(0.3); hud.window.bag_sel = "body_115"; hud.window.rebuild(); await wait(0.3); await shot("g_bag"); hud.close_window(false); return


func _size190() -> void:
	## The heads-up display and windows at 150%, the pointer at one corner and the other.
	var hud = main.hud; var w = hud.world; hud.close_window(false); if w.in_shop(): w.leave()
	w.arrive("meadow"); G.state.time = DB.DAY_LEN * 1.45; await wait(0.6)
	for k in [1.0, 1.5]:
		G.settings.ui = k; G.save_settings(); await wait(0.4); G.toast.emit("A notice about something that has happened", "star"); hud.place("Wrensong Farm", "Greenmeadow"); await wait(0.9); await shot("s_hud_%d" % int(k * 100))
	for m in [Vector2(20, 20), Vector2(320, 180), Vector2(620, 340)]:
		Input.warp_mouse(m); hud.open_menu("Bag"); await wait(0.8); await shot("s_bag_%d" % int(m.x)); hud.close_window(false)
	hud.open_pause(); await wait(0.5); await shot("s_pause"); hud.close_window(false)
	var sp := SettingsPanel.new(); hud.close_window(false); sp.queue_free()
	hud.open(BuildWindow.new(hud)); await wait(0.6); await shot("s_build"); hud.close_window(false)
	G.settings.ui_fit = true; hud.open_menu("Map"); await wait(0.5); await shot("s_fit"); hud.close_window(false); G.settings.ui_fit = false
	G.settings.ui = 1.0; G.save_settings()


func _gate200() -> void:
	## The country just outside the North Gate, and what there is to gather near it.
	var hud = main.hud; var w = hud.world; hud.close_window(false); if w.in_shop(): w.leave()
	await wait(0.5); var p: Player = w.player; p.iframes = 99999.0; var g: Vector2i = w.gate_tile(); G.state.time = DB.DAY_LEN * 1.5; hud.root.visible = false
	for r in [15, 30, 45]:
		var c := {}
		for y in range(g.y - r, g.y + 1):
			for x in range(g.x - r, g.x + r + 1):
				var i: int = y * World.N + x
				if w.placed.has(i) and DB.props[w.placed[i]].harvest != null and not w.scenery.has(i) and not w.in_city(x, y): var h := String(DB.props[w.placed[i]].harvest); c[h] = int(c.get(h, 0)) + 1
		print("HARV within ", r, " tiles of the gate: ", c)
	for k in 3:
		p.position = Vector2(g.x * 16 + 8 + [0, -300, 300][k], g.y * 16 - [170, 260, 260][k]); w._limits(); w._update_chunks(true); w.cam.zoom = Vector2(0.67, 0.67); w.cam.reset_smoothing(); await wait(0.9); await shot("gate_%d" % k)
	w.cam.zoom = Vector2.ONE; hud.root.visible = true
	for id in ["tree_oak0", "rock_stone", "grass", "bush_green"]:
		for i in w.prop_at.keys():
			if w.prop_at[i].id == id and w.prop_at[i].node != null:
				p.position = Vector2(i % World.N * 16 + 8, i / World.N * 16 + 26); p.auto_aim = Vector2(0, -1); p.aim = Vector2(0, -1); w._limits(); w._update_chunks(true); w.cam.reset_smoothing()
				for c in w.creatures: if is_instance_valid(c): c.queue_free()
				await wait(0.6); await shot("mark_" + id); break

func _harvest200() -> void:
	## Real presses of the attack key beside each kind of thing the land has, in a new game, and what came of them.
	var hud = main.hud; var w = hud.world; hud.close_window(false); if w.in_shop(): w.leave()
	w.arrive("meadow"); await wait(0.5); var p: Player = w.player; p.iframes = 99999.0
	var kinds := {}; var tot := 0; var scen := {}
	for i in w.placed:
		if (i / World.N) < World.OH and w.biome_at(Vector2(i % World.N * 16 + 8, i / World.N * 16 + 8)) == "meadow":
			var m: Dictionary = DB.props[w.placed[i]]
			if m.harvest == null: continue
			tot += 1
			if w.scenery.has(i): scen[w.placed[i]] = int(scen.get(w.placed[i], 0)) + 1
			else:
				if not kinds.has(w.placed[i]): kinds[w.placed[i]] = []
				kinds[w.placed[i]].append(i)
	print("HARV harvestable by kind in meadow: ", kinds.keys().map(func(k): return "%s %d" % [k, kinds[k].size()])); print("HARV scenery look-alikes: ", scen)
	for k in kinds:
		var i: int = kinds[k][0]
		var at := Vector2(i % World.N * 16 + 8, i / World.N * 16 + 8); p.position = at + Vector2(0, 17); w._limits(); w._update_chunks(true); w.cam.reset_smoothing(); await wait(0.3)
		for c in w.creatures: if is_instance_valid(c): c.queue_free()
		w.creatures.clear(); var here: bool = w.prop_at.has(i); var bag0: int = G.bag_count() if G.has_method("bag_count") else 0; var hp0: int = int(w.prop_at[i].hp) if here else -1
		var n := 0
		for t in 14:
			if not w.prop_at.has(i): break
			p.auto_aim = Vector2(0, -1); p.aim = Vector2(0, -1); p.buffered = 0.18; Input.action_press("attack"); await wait(0.06); Input.action_release("attack"); await wait(0.5); n += 1
		var gone: bool = not w.prop_at.has(i); await wait(0.9)
		print("HARV %s present %s hp %d swings %d gone %s bag %s" % [k, here, hp0, n, gone, str(G.bag().items if G.bag().has("items") else G.bag())])


func _sky200() -> void:
	## The notable item popup, the blimp's chart, the flight, and the title screen.
	var hud = main.hud; var w = hud.world; hud.close_window(false); if w.in_shop(): w.leave()
	w.arrive("meadow"); await wait(0.5); G.state.time = DB.DAY_LEN * 1.45; w.player.iframes = 99999.0
	for a in OS.get_cmdline_user_args(): if a.begins_with("--what="): _sky_what = a.substr(7)
	for z in ["meadow", "forest", "autumn", "coast"]: G.town(z)["found"] = true; G.town(z)["station"] = true
	G.state.towns.meadow["land"] = [true, true, false]; G.state.gold = 5000
	if _sky_what in ["", "find"]:
		await wait(2.0); hud.find_gear("meadow:0"); await wait(0.9); await shot("k_find_gear"); hud.treasure.now = {}; hud.find_essence("meadow", 3); await wait(0.9); await shot("k_find_essence"); hud.treasure.now = {}
		hud.find_card({"uid": 1, "sp": "moss_wolf", "v": 3, "mods": [], "lvl": 1, "grade": "living"}); await wait(1.0); await shot("k_find_card"); hud.treasure.now = {}
	if _sky_what in ["", "blimp"]:
		hud.open_blimp(); await wait(0.6); await shot("k_blimp"); hud.window.sel = "forest"; hud.window.rebuild(); await wait(0.4); await shot("k_blimp2"); hud.window.sel = "desert"; hud.window.rebuild(); await wait(0.4); await shot("k_blimp3"); hud.window.sel = "home"; hud.window.rebuild(); await wait(0.4); await shot("k_blimp4"); hud.close_window(false)
	if _sky_what in ["", "flight"]:
		for z in ["forest", "home", "coast"]:
			if z == "coast": G.state.time = DB.DAY_LEN * 1.95
			hud.fly_to(z, 0)
			var fl_s = hud.root.get_child(hud.root.get_child_count() - 1)
			for k in 9:
				while is_instance_valid(fl_s) and fl_s.t < fl_s.LEN * (0.06 + k * 0.105): await get_tree().process_frame
				await shot("k_fly_%s_%d" % [z, k])
			while is_instance_valid(fl_s): await get_tree().process_frame
	if _sky_what in ["", "title"]: main.show_title(); await wait(1.6); await shot("k_title"); await wait(1.0); Input.warp_mouse(Vector2(1100, 600)); await wait(0.8); await shot("k_title_up")
var _sky_what := ""


func _run200() -> void:
	## Running, on all four sides; and the stall that sells the soles.
	var hud = main.hud; var w = hud.world; hud.close_window(false); if w.in_shop(): w.leave()
	w.arrive("meadow"); await wait(0.5); G.state.time = DB.DAY_LEN * 1.45; var p: Player = w.player; p.iframes = 99999.0; G.state.gold = 5000
	var g: Vector2i = w.gate_tile(); var spot := Vector2(g.x * 16 + 100, g.y * 16 - 480)
	for d in ["right", "left", "down", "up"]:
		p.position = spot; w._limits(); w._update_chunks(true); w.cam.reset_smoothing(); p.dash_charges = 0; p.auto_aim = {"right": Vector2.RIGHT, "left": Vector2.LEFT, "down": Vector2.DOWN, "up": Vector2.UP}[d]
		Input.action_press("dash"); Input.action_press("move_" + d); await wait(0.75)
		for k in 3: await shot("run_%s_%d" % [d, k]); await wait(0.03)
		Input.action_release("dash"); Input.action_release("move_" + d); await wait(0.2)
	p.auto_aim = Vector2.ZERO; hud.open_shop("stable"); await wait(0.5); await shot("run_shop"); hud.close_window(false)
	w.leave(); w.arrive("city"); var site: Array = CityPlan.SITES["stable"]; p.position = (Vector2(w.centers["city"]) + Vector2(float(site[1]) + 1.5, float(site[2]) + 3.2)) * DB.TILE; w._limits(); w._update_chunks(true); w.cam.reset_smoothing(); await wait(0.6); await shot("run_stall")


func _shopsize200() -> void:
	## Your shop from the street and from inside, at its sizes: --levels=1,3,6
	var hud = main.hud; var w = hud.world; hud.close_window(false); var p: Player = w.player; p.iframes = 99999.0; G.state.time = DB.DAY_LEN * 1.45; var lvs := ["1", "2", "3", "4", "5", "6"]
	for a in OS.get_cmdline_user_args(): if a.begins_with("--levels="): lvs = Array(a.substr(9).split(","))
	for lv in lvs:
		G.state.hall_level = int(lv); if w.in_shop(): w.leave(); await wait(0.8)
		if w.isle_at(p.position) != "city": w.arrive("city"); await wait(0.6)
		w.town.refresh_facade(); p.position = w.shop_door() + Vector2(0, 6); w._limits(); w._update_chunks(true); w.cam.reset_smoothing(); await wait(1.0); hud.root.visible = false; await shot("ss_street_%s" % lv); hud.root.visible = true
		w.enter_shop(); await wait(2.0); var r: Rect2i = w.shop_rect(); p.position = Vector2((r.position.x + r.size.x / 2) * 16.0, (r.end.y - 2) * 16.0); w._limits(); w.cam.reset_smoothing(); await wait(0.6); await shot("ss_in_%s" % lv)
		p.position = Vector2((r.position.x + 2) * 16.0, (r.end.y - 4) * 16.0); w.cam.zoom = Vector2(0.67, 0.67); w._limits(); w.cam.reset_smoothing(); await wait(0.6); await shot("ss_wide_%s" % lv); w.cam.zoom = Vector2.ONE; w._limits()

func _float200() -> void:
	## Every prop stood on bare grass with its shadow, page by page, to see that nothing floats: --hour=10
	var hud = main.hud; var w = hud.world; hud.close_window(false); var hr := 10.0
	for a in OS.get_cmdline_user_args(): if a.begins_with("--hour="): hr = float(a.substr(7))
	G.state.time = DB.DAY_LEN * (1.0 + hr / 24.0); await wait(1.0); hud.root.visible = false
	var ids: Array = DB.props.keys().filter(func(k): return int(DB.props[k].h) >= 13 and int(DB.props[k].w) <= 80); ids.sort(); var pg := 0; var root: Node2D
	var tl: Vector2 = w.cam.get_screen_center_position() - Vector2(320, 180); var x := 0.0; var y := 0.0; var rowh := 0.0; var idx := []
	for id in ids + [""]:
		var m: Dictionary = DB.props.get(id, {"w": 9999, "h": 0})
		if root == null or x + float(m.w) + 10.0 > 636.0:
			x = 6.0; y += rowh + 9.0; rowh = 0.0
			if root == null or y + 60.0 > 356.0 or id == "":
				if root != null: await wait(0.3); await shot("fl_%02d" % pg); pg += 1; root.queue_free(); idx = []
				if id == "": break
				root = Node2D.new(); root.z_index = 500; root.position = tl; w.add_child(root); var bg := ColorRect.new(); bg.color = Color("6a9a3c"); bg.size = Vector2(640, 360); root.add_child(bg); y = 4.0
		var s := Sprite2D.new(); s.texture = DB.prop_tex(id, 0); s.centered = false; s.offset = Vector2(-int(m.w) / 2, -int(m.h) + 2); s.position = Vector2(x + int(m.w) / 2.0 + 3.0, y + 74.0); root.add_child(s)
		if not (id in ["stairs", "vent", "prayer_flags", "rowboat", "driftwood"]): s.add_child(Atmosphere.shadow(s.texture, s.offset))
		x += float(m.w) + 12.0; rowh = 74.0

func _calm200() -> void:
	## A crowd attacking: what its warnings look like (1.10.0).
	var hud = main.hud; var w = hud.world; hud.close_window(false); var p: Player = w.player; p.iframes = 99999.0; G.state.time = DB.DAY_LEN * 1.45
	w.arrive("meadow"); await wait(1.0); var at: Vector2 = (Vector2(w.centers["meadow"]) + Vector2(0.5, 3.0)) * 16.0; w.spawn_t = 99999.0; p.position = at; w._limits(); w._update_chunks(true); w.cam.reset_smoothing(); await wait(0.5)
	for c in w.creatures.duplicate(): if is_instance_valid(c) and c.position.distance_to(at) < 500.0: w.creatures.erase(c); c.queue_free()
	var mine := []; var ids: Array = ["foe_poacher", "foe_poacher", "foe_brute", "foe_poacher", "foe_archer", "foe_shaman"]; print("HARV all ", DB.species.keys().filter(func(k): return String(k).begins_with("foe_")).slice(0, 12))
	for a in OS.get_cmdline_user_args(): if a.begins_with("--foes="): ids = Array(a.substr(7).split(","))
	for i in ids.size():
		if not DB.species.has(ids[i]): ids[i] = DB.species.keys().filter(func(k): return String(k).begins_with("foe_"))[i % 6]
		var c = w.spawn_creature(G.make_inst(ids[i], 4, 1), at + Vector2.RIGHT.rotated(TAU * i / ids.size()) * 52.0); c.is_foe = true; c.aggro = true; mine.append(c)
	print("HARV foes ", ids); var n := 0; var best := []
	for f in 500:
		await get_tree().physics_frame
		if f == 60: for c in mine.slice(1): if is_instance_valid(c): c.set_physics_process(false)
		if f > 60 and mine[0].state == Creature.S_WINDUP and n < 14 and f % 5 == 0: await shot("wind_%02d" % n); n += 1
		p.hp = G.max_hp(); G.state.hp = p.hp
		for c in mine: if is_instance_valid(c): c.hp = c.max_hp
		var lit := 0; var loud := 0
		for c in mine: if is_instance_valid(c) and c.state == Creature.S_WINDUP: lit += 1; loud += 1 if c.loud() else 0
		if (lit >= 2 or loud >= 1) and f % 9 == 0 and n < 10: await shot("calm_%02d" % n); n += 1
	# the joined mark, whatever the rules allow: three moves at once
	for c in mine: c.queue_free()
	await wait(0.3); p.position = at; w._limits(); w.cam.reset_smoothing(); var c2 = w.spawn_creature(G.make_inst(ids[0], 4, 1), at + Vector2(60, 0)); c2.is_foe = true; c2.set_physics_process(false)
	for q in [["circle", Vector2(-20, 0), 40.0], ["circle", Vector2(25, 18), 34.0], ["circle", Vector2(10, -34), 28.0]]: c2.extra.append({"kind": "circle", "pos": at + q[1], "r": q[2], "t": 0.45, "dur": 1.0})
	c2.extra.append({"kind": "line", "pos": at + Vector2(60, 0), "dir": Vector2(-1, 0.15).normalized(), "len": 130.0, "w": 9.0, "t": 0.7, "dur": 1.0}); await wait(0.1); await shot("calm_join")
	c2.extra[1].t = 0.95; await wait(0.1); await shot("calm_join_now")

func _town200() -> void:
	## A day in the town, run fast: does anyone push against a wall or stand at a door? And pictures of what they get up to.
	var hud = main.hud; var w = hud.world; hud.close_window(false); var p: Player = w.player; p.iframes = 99999.0; G.state.time = DB.DAY_LEN * (1.0 + 9.0 / 24.0)
	if w.in_shop(): w.leave(); await wait(0.8)
	if w.isle_at(p.position) != "city": w.arrive("city"); await wait(0.6)
	var c: Vector2 = Vector2(w.centers["city"]) * 16.0; p.position = c + Vector2(20, 96); w._limits(); w.cam.reset_smoothing(); hud.root.visible = false; await wait(0.5)
	var where := {}; var push := {}; var worst := 0.0; var worst_at := ""; var did := {}; var going := 0.0; var still := 0.0; var gave := 0; var last := {}; var sec := 0.0; var cost := 0
	for f in 7200:
		var dt := 0.05; var t0 := Time.get_ticks_usec(); w.town.life.tick(dt); cost += Time.get_ticks_usec() - t0; sec += dt; G.state.time += dt
		for i in w.town.walkers.size():
			var k: Dictionary = w.town.walkers[i]; var key := String(k.mode) + (":" + String(k.spot.kind) if k.has("spot") else ""); did[key] = int(did.get(key, 0)) + 1
			if int(k.get("jams", 0)) >= 3: gave += 1; k["jams"] = 0
			if String(k.mode) == "go":
				going += dt
				if last.has(i) and k.n.position.distance_to(last[i]) < 0.15: still += dt; push[i] = float(push.get(i, 0.0)) + dt
				else: push[i] = 0.0
				if float(push.get(i, 0.0)) > 0.3 and float(push[i]) < 0.36: var kk := "%s %s -> %s" % [String(k.spot.kind), str(((k.n.position - c) / 16.0).snapped(Vector2(0.1, 0.1))), str(((k.path[0] - c) / 16.0).snapped(Vector2(0.1, 0.1))) if k.path.size() > 0 else "-"]; where[kk] = int(where.get(kk, 0)) + 1
				if float(push.get(i, 0.0)) > worst: worst = push[i]; worst_at = "%s to %s at %s" % [k.name, String(k.spot.kind), str(((k.n.position - c) / 16.0).round())]
			else: push[i] = 0.0
			last[i] = k.n.position
		if f % 720 == 719: await shot("town_%02d" % (f / 720))
		if f % 900 == 450: for b in w.town.walkers: if b.get("sat", false): p.position = b.n.position + Vector2(40, 30); w._limits(); w.cam.reset_smoothing(); await wait(0.2); await shot("sat_%02d" % (f / 900)); p.position = c + Vector2(20, 96); w._limits(); w.cam.reset_smoothing(); break
		if f % 20 == 0: await get_tree().process_frame
	print("HARV town: walked %.0f s, held up %.1f s, longest %.2f s (%s), gave up %d times, %.0f us a frame; " % [going, still, worst, worst_at, gave, float(cost) / 7200.0], did)
	var wk := where.keys(); wk.sort_custom(func(a, b): return where[a] > where[b]); for q in wk.slice(0, 24): print("HARV jam ", where[q], " ", q)

func _wild200() -> void:
	## The wild creatures as they stand in the world, page by page.
	var hud = main.hud; var w = hud.world; hud.close_window(false); var p: Player = w.player; p.iframes = 99999.0; G.state.time = DB.DAY_LEN * 1.45; w.arrive("meadow"); await wait(1.0)
	var at: Vector2 = (Vector2(w.centers["meadow"]) + Vector2(0.5, 3.0)) * 16.0; w.spawn_t = 99999.0; p.position = at; w._limits(); w.cam.reset_smoothing(); hud.root.visible = false; p.visible = false
	for c in w.creatures.duplicate(): c.queue_free()
	w.creatures.clear(); await wait(0.2)
	var ids: Array = DB.species.keys().filter(func(k): return not DB.species[k].get("enemy", false) and not DB.species[k].get("boss", false)); var x := -290.0; var y := -110.0; var made := []; var pg := 0
	for id in ids:
		var c = w.spawn_creature(G.make_inst(id, 5, 1), at + Vector2(x, y)); c.set_physics_process(false); made.append(c); x += 58.0
		if x > 300.0: x = -290.0; y += 62.0
		if y > 160.0 or id == ids[-1]:
			for f in 4: await get_tree().process_frame
			for k in made.size(): made[k]._look(0.1, k % 2 == 0)
			await shot("wild_%d" % pg); pg += 1; x = -290.0; y = -110.0
			for m in made: m.queue_free()
			made = []; w.creatures.clear(); await wait(0.1)

func _face210() -> void:
	## The hero's portrait in several looks and hats, beside the sprite it is cut from.
	await wait(0.5); var im := Image.create(32 * 8, 40, false, Image.FORMAT_RGBA8); var n := 0
	for w in [[0, 0, 0], [1, 1, 1], [3, 3, 3], [5, 5, 5], [6, 6, 6]]:
		var b: Image = Looks.baked(G.state.player.get("look", {}), w).get_image(); b.convert(Image.FORMAT_RGBA8); im.blit_rect(b, Rect2i(0, 40, 32, 40), Vector2i(n * 32, 0)); n += 1
	DirAccess.make_dir_recursive_absolute("/tmp/face"); im.save_png("/tmp/face/src.png")
func _heavy300() -> void:
	## 1.11.0: the charged attack of each weapon, on all four sides: drawn back, ready, and as it lands on a dummy. --weapon=sword, --sides=r,l for some of them.
	var hud = main.hud; var w: World = main.world; var p = w.player; w.leave(); w.arrive("meadow"); var home: Vector2 = (Vector2(w.centers["meadow"]) + Vector2(0.5, 6.0)) * 16.0
	p.position = home; w._limits(); hud.visible = false; G.state.player.level = 20; G.recalc(); G.state.time = DB.DAY_LEN * 0.45; w.spawn_t = 99999.0; await wait(0.8)
	var only_w := ""; var sides := "r,l,d,u"
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--weapon="): only_w = a.split("=")[1]
		if a.begins_with("--sides="): sides = a.split("=")[1]
	for wn in ["sword", "greatsword", "dagger", "crossbow"]:
		if only_w != "" and only_w != wn: continue
		if not G.state.player.owned.has(wn): G.state.player.owned.append(wn)
		G.state.player.wlv[wn] = 3; G.state.player.weapon = wn; p.refresh_weapon()
		for ad in [["r", Vector2.RIGHT], ["l", Vector2.LEFT], ["d", Vector2.DOWN], ["u", Vector2.UP]]:
			if not sides.split(",").has(String(ad[0])): continue
			for cc in w.creatures: if is_instance_valid(cc): cc.queue_free()
			w.creatures.clear(); p.position = home; p.vel = Vector2.ZERO; p.knock = Vector2.ZERO; p.auto_aim = ad[1]; p.aim = ad[1]; p.state = Player.MOVE; p.tool = ""; p.combo = 0; p.reload = 0.0; p.ammo = 3; p.iframes = 0.0; p.since_dash = 9.0; w.cam.reset_smoothing()
			var c = w.spawn_creature({"sp": "moss_wolf", "v": 0, "mods": [], "lvl": 60}, home + (ad[1] as Vector2) * (46.0 if wn != "crossbow" else 90.0)); await wait(0.3); c.set_physics_process(false); var hp0: float = c.hp
			p.state = Player.CHARGE; p.charge_by = "hold"; p.charge_t = 0.3; Input.action_press("attack"); p.held_on = true; await _burst300("%s_%s_a" % [wn, ad[0]], 1); p.charge_t = 0.97; await wait(0.12); await _burst300("%s_%s_b" % [wn, ad[0]], 1)
			c.set_physics_process(true); Input.action_release("attack"); await get_tree().physics_frame; await _burst300("%s_%s_c" % [wn, ad[0]], 6); await wait(0.5); print("HARV ", wn, " ", ad[0], " hurt ", int(hp0 - c.hp) if is_instance_valid(c) else -1, " of ", int(G.weapon_damage()), " a blow, thrown ", int(c.position.distance_to(home + ad[1] * 46.0)) if is_instance_valid(c) else 0, " state ", c.state if is_instance_valid(c) else -1)
func _burst300(nm: String, n: int) -> void:
	for k in n:
		await RenderingServer.frame_post_draw; var im: Image = get_viewport().get_texture().get_image(); var z: float = float(im.get_width()) / 640.0
		var c := Vector2i((Vector2(320, 180) + (main.world.player.position + Vector2(0, -8) - main.world.cam.get_screen_center_position())) * z); im.get_region(Rect2i(c.x - int(80 * z), c.y - int(56 * z), int(160 * z), int(112 * z))).save_png("%s/%s%d.png" % [OS.get_environment("PEEK_DIR"), nm, k])
func _arms220() -> void:
	## 1.12.0: how a weapon is held and used, a sheet each: a row for each side, a column every few hundredths of a second, in slow motion.
	## --ids=bow,meadow:3 (a kind, its third grade, or a zone weapon), --what=rest,tap,charge,special, --sides=r,l,d,u, --every=0.045, --n=8, --grade=3
	var hud = main.hud; var w: World = main.world; var p = w.player; w.leave(); w.arrive("meadow"); var home: Vector2 = (Vector2(w.centers["meadow"]) + Vector2(0.5, 6.0)) * 16.0
	p.position = home; w._limits(); hud.visible = false; G.state.player.level = 20; G.state.time = DB.DAY_LEN * 0.45; w.spawn_t = 99999.0; var ids: Array = ["bow"]; var what: Array = ["tap"]; var sides: Array = ["r", "l", "d", "u"]; var gap := 0.0; var vw := 110; var vh := 84; var every := 0.045; var n := 8; var gr := 3
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--ids="): ids = Array(a.split("=")[1].split(","))
		if a.begins_with("--what="): what = Array(a.split("=")[1].split(","))
		if a.begins_with("--sides="): sides = Array(a.split("=")[1].split(","))
		if a.begins_with("--every="): every = float(a.split("=")[1])
		if a.begins_with("--n="): n = int(a.split("=")[1])
		if a.begins_with("--grade="): gr = int(a.split("=")[1])
		if a.begins_with("--view="): vw = int(a.split("=")[1].split("x")[0]); vh = int(a.split("x")[1])
		if a.begins_with("--gap="): gap = float(a.split("=")[1])
	G.state.player["class"] = ""; await wait(0.8); var DIR := {"r": Vector2.RIGHT, "l": Vector2.LEFT, "d": Vector2.DOWN, "u": Vector2.UP, "x": Vector2(0.8, 0.6), "y": Vector2(-0.8, -0.6)}
	for id in ids:
		give220(String(id), gr); p.refresh_weapon(); var ranged: bool = p.arms.shoots()
		for wh in what:
			var sheet := Image.create(n * vw * 2, sides.size() * vh * 2, false, Image.FORMAT_RGBA8); var ri := 0
			for sd in sides:
				for cc in w.creatures: if is_instance_valid(cc): cc.queue_free()
				w.creatures.clear(); for q in w.ents.get_children(): if q is HeroShot or q is Projectile or q is HeroPatch: q.queue_free()
				var d: Vector2 = DIR[sd]; p.position = home; p.vel = Vector2.ZERO; p.knock = Vector2.ZERO; p.auto_aim = d; p.aim = d; p.state = Player.MOVE; p.tool = ""; p.combo = 0; p.reload = 0.0; p.arms.reset(); p.ammo = p.arms.full_ammo(); p.iframes = 0.0; p.since_dash = 9.0; p.mana = 200.0; p.arms.fought = 9.0; w.freeze = 0.0; w.cam.reset_smoothing()
				var c = w.spawn_creature({"sp": "moss_wolf", "v": 0, "mods": [], "lvl": 90}, home + d * (gap if gap > 0.0 else (75.0 if ranged else 36.0))); c.max_hp = 1e7; c.hp = 1e7; await wait(0.25); c.set_physics_process(false); p.kn.t.clear()
				match String(wh):
					"tap": p.buffered = 0.2
					"charge": p.state = Player.CHARGE; p.charge_by = "hold"; p.charge_t = 0.0; Input.action_press("attack"); p.held_on = true
					"special": Input.action_press("special")
					"walk": Input.action_press({"r": "move_right", "l": "move_left", "d": "move_down", "u": "move_up"}.get(sd, "move_right"))
				p.sp_cds.clear(); p.mana = G.max_mana(); Engine.time_scale = 0.12; var t0: float = p.anim_t; var ci := 0; var let_go := false; var guard := 0
				var span: float = every * n; if String(wh) == "charge": span = float(p.wdef().charge.time) + every * n
				while ci < n and guard < 4000:
					guard += 1; await RenderingServer.frame_post_draw; var t: float = p.anim_t - t0
					if String(wh) == "charge" and not let_go and p.charge_t >= 1.0 and ci >= 2: Input.action_release("attack"); let_go = true; t0 = p.anim_t - every * 2.0; t = every * 2.0
					if String(wh) == "special" and ci >= (n / 2 if String(p.wdef().special) == "motes" else 1): Input.action_release("special")
					if String(wh) == "tap" and p.state == Player.MOVE and p.reload <= 0.0: p.buffered = 0.2
					var due: float = every * ci if String(wh) != "charge" or let_go else [0.45, 0.95][mini(ci, 1)] * float(p.wdef().charge.time)
					if String(wh) == "charge" and not let_go and ci >= 2: continue
					if t < due: continue
					var im: Image = get_viewport().get_texture().get_image(); var z: float = float(im.get_width()) / 640.0
					var at := Vector2i((Vector2(320, 180) + (home + Vector2(0, -12) - w.cam.get_screen_center_position())) * z); var cut := im.get_region(Rect2i(at.x - int(vw * 0.5 * z), at.y - int(vh * 0.5 * z), int(vw * z), int(vh * z))); cut.convert(Image.FORMAT_RGBA8); if cut.get_width() != vw * 2: cut.resize(vw * 2, vh * 2, Image.INTERPOLATE_NEAREST)
					sheet.blit_rect(cut, Rect2i(0, 0, vw * 2, vh * 2), Vector2i(ci * vw * 2, ri * vh * 2)); ci += 1
				Engine.time_scale = 1.0; for ac in ["attack", "special", "move_right", "move_left", "move_down", "move_up"]: Input.action_release(ac)
				await wait(0.5); print("HARV ", id, " ", wh, " ", sd, " dealt ", snappedf((1e7 - c.hp) / G.weapon_damage(), 0.01) if is_instance_valid(c) else -1.0, " blows, state ", p.state); ri += 1
			sheet.save_png("%s/%s_%s.png" % [OS.get_environment("PEEK_DIR"), String(id).replace(":", "_"), wh])
const ECON := {"hall": [1, 1, 2, 2, 3, 3, 3, 4, 4, 4, 5, 5], "rank": [1, 2, 3, 4, 5, 6, 6, 7, 8, 9, 10, 11], "look": [10, 25, 40, 60, 90, 120, 150, 180, 220, 260, 320, 380], "made": [2, 2, 2, 3, 3, 3, 3, 4, 4, 4, 5, 5], "shelf": [8, 16, 20, 28, 36, 40, 44, 56, 60, 64, 80, 88],
	"aim": [90, 210, 400, 840, 1400, 1960, 2520, 4200, 5600, 7700, 10000, 13300],      # 2.1.0: on an open day, of which there are five in a week (they were for seven)
	 "wages": [0, 10, 20, 50, 85, 130, 180, 260, 420, 580, 740, 900]}
func _econ260() -> void:
	## 1.26.0: what the counter takes in a day while each zone is being played: the size, name and looks a shop usually has by then, the cards it usually
	## knows by then (another draw of them each time, "sets" of them), printed each morning by the press's own mix (Buyers.plan), put out as places come free,
	## a few days on end. "none": customers who found nothing they could pay for. The first columns are without a Goods Rack, "with packs" is the same with one
	## and a few packs sealed each morning. "aim" is what it ought to be, for the cards alone. The player serves everybody here: a clerk alone gets a little
	## less. --peek --only=econ260 [--days=4] [--sets=4] [--zones=0,5]
	var days := 4; var sets := 4; var zones: Array = range(12)
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--days="): days = int(a.substr(7))
		if a.begins_with("--sets="): sets = int(a.substr(7))
		if a.begins_with("--zones="): zones = Array(a.substr(8).split(",")).map(func(x): return int(x))
	G.imbue_only = ""; randomize(); print("ECON zone       knows C  U  R  E  M | people none buys  sold  each |  gold a day   aim | from C   U   R   E   M (% of the gold) | with packs: packs  gold  all | wages")
	for n in zones:
		var line := ""
		for packs in [false, true]:
			var r := {"sold": 0, "gold": 0.0, "by": [0.0, 0.0, 0.0, 0.0, 0.0], "sealed": 0, "pg": 0.0, "crowd": 0, "none": 0, "buys": 0, "have": []}
			for k in sets: _know260(n, r); _shop260(n, packs); _days260(n, k, days, packs, r)
			var dd := float(days * sets)
			if not packs: line = "ECON %-10s %3d %3d %3d %2d %2d | %5.0f %3.0f%% %3.0f%% %5.0f %5.0f | %10.0f %6d | %4.0f %3.0f %3.0f %3.0f %3.0f" % ([DB.ZONE_ORDER[n]] + r.have + [r.crowd / dd, 100.0 * r.none / r.crowd, 100.0 * r.buys / r.crowd, r.sold / dd, r.gold / maxf(1.0, r.sold), r.gold / dd, ECON.aim[n]] + r.by.map(func(x): return 100.0 * x / maxf(1.0, r.gold)))
			else: line += " | %5.1f %6.0f %6.0f | %d" % [r.sealed / dd, r.pg / dd, (r.gold + r.pg) / dd, ECON.wages[n]]
		print(line); G.gap_scale = 1.0
func _know260(n: int, r: Dictionary) -> void:
	## The cards a shop knows by the time a zone has been played: four or five dozen essences a zone, and what its leaders and bosses carry.
	var k := float(n + 1); var knows := [int(3 + 8 * k), int(2.5 * k), int(3 * k), int(0.4 * k) + maxi(0, n - 6), int(0.1 * k) + maxi(0, n - 9)]; G.state["printed"] = {}; G.state["found_spells"] = {}; r.have = [0, 0, 0, 0, 0]
	for i in 12: G.town(String(DB.ZONE_ORDER[i])).found = i <= n
	for v in 5:
		var pool := []
		for i in n + 1: for sp in DB.by_biome[String(DB.ZONE_ORDER[i])]: pool.append([String(sp), false])
		for id in Ring.shown_order(): if G.spell_rarity(String(id)) == v: pool.append([String(id), true])
		pool.shuffle()
		for q in pool.slice(0, knows[v]):
			r.have[v] += 1
			if q[1]: G.mark_spell_found(String(q[0]))
			else: G.mark_printed(String(q[0]), v)
func _shop260(n: int, packs: bool) -> void:
	G.state.hall_level = ECON.hall[n]; G.state["rep"] = int(DB.REP_RANKS[ECON.rank[n] - 1][0]); G.state["rank_top"] = ECON.rank[n]; G.state["sign"] = clampi(ECON.hall[n] - 1, 0, DB.SIGNS.size() - 1); G.appeal_info(true); G.state.cards = []; G.state["boosters"] = []; G.state["card_market"] = {}; G.state.crew.clear()
	G.state.buildings = G.state.buildings.filter(func(b): return String(b.type) != "goods_rack"); if packs: G.state.buildings.append({"uid": G.uid(), "type": "goods_rack", "tx": 0, "ty": 0, "lvl": 1 + int(n > 6)})
	for g in ["sleeves", "binder", "playmat"]: G.state.items[g] = 0
	var t: float = 1.0 + float(DB.TRAFFIC.rank) * ECON.rank[n] + Decor.traffic_mix(float(ECON.look[n]) * 0.7, float(ECON.look[n]) * 0.3) + float(DB.SIGNS[G.sign_tier()].traffic); t *= G.rank_traffic()
	G.gap_scale = 1.0; G.gap_scale = maxf(float(DB.PACE.customer_floor), float(DB.PACE.customer_base) / t) * G.traffic() / float(DB.PACE.customer_base)
func _shelve260(room: int) -> void:
	var out := 0
	for c in G.state.cards: if c.stall: out += 1
	for c in G.state.cards:
		if out >= room: break
		if not c.stall: c.stall = true; out += 1
func _days260(n: int, set_i: int, days: int, packs: bool, r: Dictionary) -> void:
	var people := int(round(G.customers_per_day())); var rep0: int = G.state.rep; var kinds: Array = G.state.printed.keys(); var room: int = ECON.shelf[n]
	for d in days + 2:
		G.state.day = 100 * (n + 1) + 20 * set_i + d; G.state["today"] = {}; G.market_day(); var on: bool = d >= 2
		for key in Buyers.plan(maxi(0, int(room * 2.1) - G.state.cards.size())): var c := G.key_card(String(key)); c.merge({"uid": G.uid(), "stall": false, "show": false, "mint": false, "q": ECON.made[n], "day0": int(G.state.day)}, true); G.state.cards.append(c)
		_shelve260(room)
		if packs and Packs.ready():
			while G.boosters().size() < 3 + n / 2:
				var pc: Array = kinds.filter(func(sp): return bool(G.state.printed[sp][0])); var pr: Array = kinds.filter(func(sp): return bool(G.state.printed[sp][2])); pc.shuffle(); pr.shuffle()
				var cs: Array = pc.slice(0, 5).map(func(sp): return G.key_card("%s:0" % sp)) + [G.key_card("%s:2" % pr[0])]; G.boosters().append({"uid": G.uid(), "q": 1.0, "c": cs.map(func(c): c["q"] = ECON.made[n]; return [G.mkey(c), G.card_value(c)])})
		var pk0 := G.boosters().size()
		for i in people:
			var who := G.roll_patron(); var kind := String(who.kind); var came := Buyers.came(kind); var purse := Buyers.roll(kind, came); var spent := 0      # (2.1.0: and what they came in for)
			if on: r.crowd += 1
			if packs and not G.goods_stock().is_empty() and randf() < 0.25:
				var got: int = G.sell_goods(G.pick_goods(kind, true, -1, purse)) if randf() < float(DB.BUY_GOODS) else 0
				if on: r.pg += got / 10.0
				continue
			var pick := G.customer_pick("", kind, String(who.isle), purse, came)
			if pick.is_empty():
				if on: r.none += 1
				continue
			if randf() > G.buy_chance(kind, bool(pick.exact)): pick.card.erase("held"); continue
			if on: r.buys += 1
			for q in [pick] + G.customer_also(pick.card, kind, String(who.isle), 1.0, purse - int(pick.price), came):
				if on: r.sold += 1; r.gold += float(q.price) / 10.0; r.by[int(q.card.v)] += float(q.price) / 10.0
				if on and r.has("wait"): r.wait[int(q.card.v)] += float(int(G.state.day) - int(q.card.get("day0", G.state.day))) + float(i) / maxf(1.0, people); r.n[int(q.card.v)] += 1      # how long it lay in the shop, in working days
				spent += int(q.price); G.ring_up(q.card, int(q.price), kind, false); G.state.rep = rep0
			var m := G.basket_goods(kind, 1) if packs else 0
			if m > 0:
				var got2 := G.sell_goods(G.pick_goods(kind, false, m, maxi(0, purse - spent)))
				if on: r.pg += got2 / 10.0
			_shelve260(room)
		if on: r.sealed += pk0 - G.boosters().size()
func _gold230() -> void:
	## 1.13.0: what a zone pays in gold against what its cards sell for, in whole gold: godot --headless --path . -- --peek --only=gold230
	## (enemies leave no coins at all; an hour out is taken as a hundred enemies, twelve leaders, two bosses, five chests and two hunts)
	print("HARV zone        lvl | chest  relic  found gear   hunt | common card  uncommon  rare | an hour out: chests, gear sold, hunts")
	for z in DB.ZONE_ORDER:
		var lv: int = G.level_of(z); var chest := World.chest_gold(lv, false) / 10.0; var relic := World.chest_gold(lv, true) / 10.0; var gear := 0.0; var ids: Array = DB.zone_weapon_ids(z)
		for i in ids: gear += G.gear_scrap(i) / 10.0 / ids.size()
		var b := G.hunt_pay(2, 6, lv) / 10.0; var by := [[], [], []]
		for s in DB.species: if String(DB.species[s].get("biome", "")) == z and not bool(DB.species[s].get("foe", false)): var t: int = clampi(int(DB.species[s].tier) - 1, 0, 2); var mk := G.make_inst(s, lv, 1.0); mk.v = 0; mk.mods = []; mk["grade"] = "living"; by[t].append(G.market_price(mk) / 10.0)
		var av := by.map(func(l): return (l.reduce(func(a, x): return a + x, 0.0) / l.size()) if not l.is_empty() else 0.0)
		var hour := [5.0 * chest, (100.0 / 33.0 + 12.0 * float(G.GEAR_DROP.lead) + 5.0 * float(G.GEAR_DROP.chest) + 2.0 * float(G.GEAR_DROP.boss)) * gear, 2.0 * b]
		print("HARV %-10s %4d | %4.1f %6.1f %8.0f %8.0f | %8.1f %9.1f %8.1f | %6.0f %6.0f %6.0f = %.0f gold" % [z, lv, chest, relic, gear, b, av[0], av[1], av[2], hour[0], hour[1], hour[2], hour[0] + hour[1] + hour[2]])
const BENCH_IDS := ["sword", "greatsword", "dagger", "crossbow", "bow", "axes", "cannon", "staff", "wand", "meadow:0", "meadow:1", "meadow:2", "meadow:3", "meadow:4", "meadow:5", "forest:0", "forest:1", "forest:2", "forest:3", "forest:4", "forest:5", "autumn:0", "autumn:1", "autumn:2", "autumn:3", "autumn:4", "autumn:5"]
func _bench220() -> void:
	## 1.12.0: every weapon against the same practice targets, as if all were of one grade: damage a second. godot --headless --fixed-fps 60 --path . -- --peek --only=bench220
	## [--ids=a,b] [--secs=10]. one: a single target, up close. held: the same, charging every attack. five: a group of five. heldfive. far: a single target 95 pixels
	## off (melee has none). --sc=right,rightfive,rota,rotafive (1.13.1): what one use of the right button does in all, on one target and on five; and a fight of
	## plain attacks with the right button whenever it is ready and there is mana for it, from a full bar. right: one use of the right button's move on the group, against its mana.
	var hud = main.hud; var w: World = main.world; var p = w.player; w.leave(); w.arrive("meadow"); var home: Vector2 = (Vector2(w.centers["meadow"]) + Vector2(0.5, 6.0)) * 16.0
	hud.visible = false; G.state.player.level = 17; w.spawn_t = 99999.0; G.state.player["class"] = ""; var ids: Array = BENCH_IDS;      # (level 17 hits as hard as level 20 did before 1.28.1, so the figures to aim for are the same)
	var secs := 10.0; var what: Array = ["one", "held", "five", "heldfive", "far"]; await wait(0.3)
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--ids="): ids = Array(a.split("=")[1].split(","))
		if a.begins_with("--secs="): secs = float(a.split("=")[1])
		if a.begins_with("--sc="): what = Array(a.split("=")[1].split(","))
	hud.process_mode = Node.PROCESS_MODE_DISABLED; w.town.process_mode = Node.PROCESS_MODE_DISABLED; var t0 := Time.get_ticks_msec()
	for id in ids:
		var out := []
		for sc in what:
			if sc == "far" and not Arsenal.SHOOTS.has(DB.zone_weapon(id).type if ":" in id else id): out.append("%8s" % "-"); continue
			out.append("%8.1f" % await bench220(String(id), String(sc), secs, home))
		print("HARV %-10s" % id, " ".join(out), "   ", DB.zone_weapon(id).name if ":" in id else id, "  ", (Time.get_ticks_msec() - t0) / 1000, "s")
func bench220(id: String, sc: String, secs: float, home: Vector2) -> float:
	var w: World = main.world; var p = w.player; give220(id, 2); p.refresh_weapon(); var at := [Vector2(95, 0)] if sc == "far" else ([Vector2(27, 0)] if not sc.ends_with("five") else [Vector2(27, 0), Vector2(36, -20), Vector2(36, 20), Vector2(50, -4), Vector2(16, -26)])
	for q in w.ents.get_children(): if q is HeroShot or q is Projectile or q is UnderThing: q.queue_free()
	for cc in w.creatures: if is_instance_valid(cc): cc.queue_free()
	w.creatures.clear(); await get_tree().physics_frame; var made := []
	for o in at: var c = w.spawn_creature({"sp": "moss_wolf", "v": 0, "mods": [], "lvl": 60}, home + o); c.max_hp = 1e9; c.hp = 1e9; c.set_physics_process(false); made.append(c)
	p.position = home; p.auto_aim = Vector2.RIGHT; p.aim = Vector2.RIGHT; p.state = Player.MOVE; p.combo = 0; p.reload = 0.0; p.arms.reset(); p.ammo = p.arms.full_ammo(); p.iframes = 999.0; w.freeze = 0.0; Input.action_release("attack"); p.charge_by = ""; var t := 0.0; var down := false; var up_t := 0.0; var n := 0
	var rota: bool = sc.begins_with("rota"); var once: bool = sc.begins_with("right"); var sp := String(p.wdef().special); var pressing := false; var used := 0; p.sp_cds.clear(); p.mana = G.max_mana(); if once: secs = 7.0
	while t < secs:
		await get_tree().physics_frame; t += 1.0 / 60.0; p.position = home; p.knock = Vector2.ZERO; w.spawn_t = 99999.0
		if not rota: p.mana = 200.0
		for k in made.size(): if is_instance_valid(made[k]): made[k].position = home + at[k]
		if (rota or once) and not (sp in ["guard", "parry"]):
			if pressing:
				if not (sp in ["whirl", "motes"]) or (sp == "whirl" and p.charge_t >= 1.0) or (sp == "motes" and p.arms.motes.size() >= 5) or p.mana < 3.0: Input.action_release("special"); pressing = false; used += 1
			elif p.sp_ready(sp, false) and (p.mana >= 14.0 or sp != "motes") and p.state == Player.MOVE and p.arms.away() == 0 and not (once and used > 0): p.buffered = 0.0; Input.action_press("special"); pressing = true
			if pressing: continue
		if once: continue
		for k in made.size(): if is_instance_valid(made[k]): made[k].position = home + at[k]
		if rota and not (sp in ["guard", "parry"]) and p.sp_left(sp) <= 0.0 and p.mana >= p.sp_need() and (p.mana >= 14.0 or sp != "motes"): continue      # (it lets the swing end, and uses the move)
		if not sc.begins_with("held"): p.buffered = 0.18
		elif not down:
			up_t -= 1.0 / 60.0
			if up_t <= 0.0 and p.state == Player.MOVE and p.reload <= 0.0 and p.arms.away() < 2: Input.action_press("attack"); p.buffered = 0.18; down = true; n += 1
		elif p.state == Player.CHARGE and p.charge_t >= 1.0: Input.action_release("attack"); down = false; up_t = 0.05
	Input.action_release("attack"); Input.action_release("special"); var hurt := 0.0
	for c in made: if is_instance_valid(c): hurt += 1e9 - c.hp; c.queue_free()
	w.creatures.clear(); return hurt / (secs if not once else 1.0) / (G.weapon_damage(true) / float(DB.WEAPONS[String(G.state.player.weapon)].dmg))
func _spirit230() -> void:
	## 1.13.0: the Spirit Wolf and the Stampede, a sheet of frames each (sp_wolf.png, sp_run_<side>.png), and what the wolf did.
	var hud = main.hud; var w: World = main.world; var p = w.player; w.leave(); w.arrive("meadow"); var home: Vector2 = (Vector2(w.centers["meadow"]) + Vector2(0.5, 6.0)) * 16.0
	p.position = home; w._limits(); hud.visible = false; G.state.player.level = 20; G.state.time = DB.DAY_LEN * 0.45; w.spawn_t = 99999.0; G.state.player["class"] = ""; await wait(0.8); G.state.player["skills"] = {"wolf": 3, "stampede": 3}; G.state.player["bar"] = ["wolf", "stampede", "", "", "", ""]; G.recalc()
	for cc in w.creatures: if is_instance_valid(cc): cc.queue_free()
	w.creatures.clear(); p.iframes = 999.0; var grab := func(r: Rect2) -> Image:
		var im: Image = get_viewport().get_texture().get_image(); var z: float = float(im.get_width()) / 640.0; var at := (Vector2(320, 180) + (r.position - w.cam.get_screen_center_position())) * z; var cut := im.get_region(Rect2i(Vector2i(at), Vector2i(r.size * z))); cut.convert(Image.FORMAT_RGBA8); return cut
	# at heel first, with a deer near by that is nobody's enemy; then two goblins come
	var deer = w.spawn_creature(G.make_inst("winter_elk", 5, 1.0), home + Vector2(-60, 40)); deer.set_physics_process(false); p.auto_aim = Vector2.RIGHT; p.try_skill(0); await wait(1.2); print("HARV before the fight: the deer lost ", deer.max_hp - deer.hp)
	var foes := []
	for o in [Vector2(80, -20), Vector2(70, 30)]: var g = w.spawn_creature(G.make_inst("foe_goblin", 6, 1.0), home + o); g.max_hp = 900.0; g.hp = 900.0; foes.append(g)
	var sheet := Image.create(8 * 280, 4 * 180, false, Image.FORMAT_RGBA8); foes[0].aggro = true
	for i in 32: await wait(0.07); await RenderingServer.frame_post_draw; var c: Image = grab.call(Rect2(home + Vector2(-50, -55), Vector2(140, 90))); sheet.blit_rect(c, Rect2i(0, 0, 280, 180), Vector2i((i % 8) * 280, (i / 8) * 180))
	sheet.save_png("%s/sp_wolf.png" % OS.get_environment("PEEK_DIR")); await wait(2.5); print("HARV after: the goblins lost ", foes.map(func(f): return roundi(900.0 - f.hp) if is_instance_valid(f) else 900), ", the deer ", deer.max_hp - deer.hp)
	for f in w.creatures: if is_instance_valid(f): f.queue_free()
	w.creatures.clear(); await wait(9.0)
	for sd in [["r", Vector2.RIGHT, Rect2(-20, -60, 220, 100)], ["l", Vector2.LEFT, Rect2(-200, -60, 220, 100)], ["d", Vector2.DOWN, Rect2(-110, -30, 220, 150)], ["u", Vector2.UP, Rect2(-110, -150, 220, 170)]]:
		p.position = home; p.auto_aim = sd[1]; p.aim = sd[1]; p.mana = 99.0; p.skill_cd.clear(); await wait(0.5); var R: Rect2 = sd[2]; var s2 := Image.create(4 * int(R.size.x) * 2, 2 * int(R.size.y) * 2, false, Image.FORMAT_RGBA8); p.try_skill(1); Engine.time_scale = 0.2
		for i in 8: await wait(0.095); await RenderingServer.frame_post_draw; var c2: Image = grab.call(Rect2(home + R.position, R.size)); s2.blit_rect(c2, Rect2i(Vector2i.ZERO, c2.get_size()), Vector2i((i % 4) * int(R.size.x) * 2, (i / 4) * int(R.size.y) * 2))
		Engine.time_scale = 1.0; s2.save_png("%s/sp_run_%s.png" % [OS.get_environment("PEEK_DIR"), sd[0]]); await wait(0.8)
func _show220() -> void:
	## 1.12.0: the new weapons in a fight, as a player sees them (--ids=bow:charge:0.10, ... : a weapon, what is done with it, and how long after the picture is taken); and each on your back in the shop.
	var hud = main.hud; var w: World = main.world; var p = w.player; G.state.player.level = 20; G.state.time = DB.DAY_LEN * 0.4; w.spawn_t = 99999.0; hud.toasts.visible = false; G.state.player["class"] = ""; G.state.tips = []
	for t in ["bow", "axes", "cannon", "staff", "wand", "crossbow"]:
		give220(t, 4); p.refresh_weapon(); p.auto_aim = Vector2(0.9, 0.3).normalized(); await wait(1.6); var im: Image = get_viewport().get_texture().get_image(); var c := Vector2i((Vector2(320, 180) + (p.position + Vector2(0, -12) - w.cam.get_screen_center_position())) * 2.0); im.get_region(Rect2i(c.x - 60, c.y - 50, 120, 100)).save_png("%s/back_%s.png" % [OS.get_environment("PEEK_DIR"), t])
	w.leave(); w.arrive("meadow"); var home: Vector2 = (Vector2(w.centers["meadow"]) + Vector2(-26.5, 14.0)) * 16.0; home = w._free_near(home); p.position = home; w._limits(); await wait(0.8); var ids: Array = ["bow:charge:0.12", "axes:special:0.22", "cannon:tap:0.05", "staff:charge:0.30", "wand:special:0.9", "meadow_1:charge:0.20", "forest_4:charge:0.40", "autumn_4:charge:0.80", "autumn_1:charge:0.42", "meadow_4:charge:0.6", "forest_5:charge:0.6", "meadow_0:charge:0.2"]
	for a in OS.get_cmdline_user_args(): if a.begins_with("--ids="): ids = Array(a.split("=")[1].split(","))
	for q in ids:
		var pt := String(q).split(":"); var id := String(pt[0]).replace("_", ":"); give220(id, 4); p.refresh_weapon()
		for cc in w.creatures: if is_instance_valid(cc): cc.queue_free()
		w.creatures.clear(); p.position = home; p.state = Player.MOVE; p.arms.reset(); p.reload = 0.0; p.ammo = p.arms.full_ammo(); p.mana = G.max_mana(); p.hp = G.max_hp(); p.iframes = 99.0; var near: bool = not p.arms.shoots(); var k := 0.55 if near else 1.0
		for o in [["foe_goblin", 70, -10], ["foe_goblin", 96, 22], ["foe_goblin", 84, -36], ["foe_goblin", 60, 40]]: var c = w.spawn_creature(G.make_inst(o[0], 20, 1.0), home + Vector2(o[1], o[2]) * k); c.set_physics_process(false); c.max_hp = 1e5; c.hp = 1e5; c.face = -1.0
		p.auto_aim = Vector2(1, 0.05).normalized(); w.cam.reset_smoothing(); await wait(0.5); p.iframes = 0.0
		if "--winding" in OS.get_cmdline_user_args(): for cw in w.creatures: cw.state = Creature.S_WINDUP; cw.wind_total = 0.6; cw.wind = 0.5; cw._rim_tick(1.0)      # (as if each were about to strike)
		if String(pt[1]) == "tap": p.buffered = 0.2
		elif String(pt[1]) == "special": Input.action_press("special")
		else: p.arms.fought = 0.0; p._heavy()
		var t0: float = p.anim_t; Engine.time_scale = 0.2
		while p.anim_t - t0 < float(pt[2]): await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("%s/show_%s.png" % [OS.get_environment("PEEK_DIR"), String(pt[0])]); Engine.time_scale = 1.0; Input.action_release("special"); await wait(0.9)
func _gear220() -> void:
	## 1.12.0: gear with modifiers and levels: the Bag, the Hero page, what pops up when one is found; the forge with nine kinds; the steps of the new ones; the classes.
	var hud = main.hud; var w: World = main.world; seed(7); G.state.player.level = 22; G.state.player["class"] = "ranger"; rich_bag(); G.add_weapon("bow", 3); G.take_up("bow", 3)
	var got := ["forest:3~2~burn.eager", "autumn:5~0~sharp", "meadow:3~5~keen.cruel.quick", "forest:4~1~arcane", "autumn:1", "head_103~3~hearty.moss", "body_103~1~moss", "hands_105~0~mighty.keen", "feet_101~4~fleet.fresh.sturdy", "head_100"]
	for id in got: G.gain_gear(id)
	G.take_zw("meadow:3~5~keen.cruel.quick"); G.equip("head_103~3~hearty.moss"); G.equip("body_103~1~moss"); w.player.refresh_weapon(); w.player._wear(); G.recalc(); await wait(0.4)
	hud.open_menu("Bag"); await wait(0.4); var win = hud.window; win.bag_sel = "forest:3~2~burn.eager"; win.rebuild(); await wait(0.4); await shot("g_bag"); win.bag_sel = "feet_101~4~fleet.fresh.sturdy"; win.rebuild(); await wait(0.3); await shot("g_bag2")
	win.go("Hero"); await wait(0.4); await shot("g_hero"); win.gear_sel = "weapon"; win.rebuild(); await wait(0.3); await shot("g_hero2"); win.gear_sel = "head"; win.rebuild(); await wait(0.3); await shot("g_hero3"); hud.close_window(false); await wait(0.2)
	hud.find_gear("forest:2~4~poison.quick.cruel"); await wait(0.9); await shot("g_find"); await wait(2.0)
	for t in ["bow", "axes", "cannon", "staff"]:
		var g := WorkForge.new(); g.opts = {"kind": "blade", "type": t, "grade": 3}; var hold := Control.new(); hold.set_anchors_preset(Control.PRESET_FULL_RECT); hud.root.add_child(hold); g.position = Vector2(120, 60); g.size = Vector2(400, 240); hold.add_child(g); await wait(0.4); await shot("g_f_%s_0" % t)
		g.step = 1; if t == "axes": g._new_piece("axe")
		g._start()
		await wait(0.4); await shot("g_f_%s_1" % t); hold.queue_free(); await wait(0.1)
	hud.open(BuildingWindow.new(hud, {"shop": "smith", "uid": -1, "lvl": 1, "type": ""})); await wait(0.5); await shot("g_smith"); hud.close_window(false); await wait(0.2)
	hud.open(BuildingWindow.new(hud, {"type": "craft_table", "uid": 999, "lvl": 1, "tx": 0, "ty": 0})); await wait(0.5); await shot("g_table"); hud.close_window(false); await wait(0.2)
	hud.open(ClassWindow.new(hud)); await wait(0.5); await shot("g_class")
func give220(id: String, gr := 3) -> void:
	## Puts a weapon in the hero's hand: a kind (its grade gr), or a zone weapon.
	G.state.player["zhand"] = ""
	if ":" in id:
		if not G.state.player.has("zw"): G.state.player["zw"] = []
		if not G.state.player.zw.has(id): G.state.player.zw.append(id)
		G.state.player.level = maxi(int(G.state.player.level), int(DB.zone_weapon(id).level)); G.state.player.erase("stored"); G.take_zw(id)
	else: G.add_weapon(id, gr); G.take_up(id, gr)
	G.recalc()
func _shine212() -> void:
	## 1.10.2: cards that are not holographic hold still; the word at the foot says what it means; the caves on the maps.
	var hud = main.hud; var hold := Control.new(); hold.set_anchors_preset(Control.PRESET_FULL_RECT); hud.root.add_child(hold); var bg := ColorRect.new(); bg.color = Color("5a4a63"); bg.size = Vector2(640, 360); hold.add_child(bg)
	var x := 14.0; var first: CardView = null
	for q in [["elder_bear", 2, 5, ""], ["elder_bear", 3, 4, ""], ["elder_morel", 4, 5, ""], ["elder_bear", 2, 3, "holo"]]:
		var c := {"uid": 5, "sp": q[0], "v": q[1], "mods": [], "lvl": 1, "grade": "essence", "q": q[2], "qs": [3, 3, q[2], q[2]]}
		if q[3] != "": c["finish"] = q[3]
		var v := CardView.new(); v.show_card(c); v.position = Vector2(x, 60); hold.add_child(v); x += 154.0
		first = v
	for i in 3: await wait(0.5); await shot("shine_%d" % i)
	var tag: CardTag = first.get_children().filter(func(k): return k is CardTag)[-1]; var at: Vector2 = tag.get_global_transform_with_canvas() * (tag.size / 2.0)
	var mm := InputEventMouseMotion.new(); mm.position = get_viewport().get_final_transform() * at; mm.global_position = mm.position; Input.parse_input_event(mm); await wait(1.4); await shot("shine_tip"); hold.queue_free()
	var w = main.world; w.leave(); w.arrive("meadow"); await wait(0.8); G.town("meadow")["found"] = true; G.town("forest")["found"] = true
	var cave: Dictionary = w.pois.filter(func(q): return q.kind == "cave" and q.biome == "meadow")[0]; w.player.position = Vector2(cave.tx + 6, cave.ty + 6) * 16.0; await wait(1.2); await shot("cave_mini")
	hud.open_menu("Map"); await wait(0.6); var win = hud.window; await shot("cave_zone")
	var mv: MapView = win.find_children("*", "", true, false).filter(func(k): return k is MapView)[0]; var mo := InputEventMouseMotion.new(); mo.position = mv._pt(Vector2(cave.tx, cave.ty)); mv._gui_input(mo); await wait(0.2); await shot("cave_name")
	win.map_region = 0; win.rebuild(); await wait(0.6); await shot("cave_region")
func _tags211() -> void:
	var hud = main.hud
	## 1.10.1: the tags on cards: creatures with one, two and three keywords, with traits, a full-art card, gear that gives a keyword; and one pointed at.
	var hold := Control.new(); hold.set_anchors_preset(Control.PRESET_FULL_RECT); hud.add_child(hold); var bg := ColorRect.new(); bg.color = Color("5a4a63"); bg.size = Vector2(640, 360); hold.add_child(bg)
	var many: Array = DB.species_list.duplicate(); many.sort_custom(func(a, b): return Ring.stats({"sp": a, "v": 0, "mods": []}).kw.size() > Ring.stats({"sp": b, "v": 0, "mods": []}).kw.size())
	var sets := [[many[0], 0, []], [many[1], 1, ["elder"]], ["elder_bear", 2, ["swift", "stout", "radiant"]], ["elder_morel", 4, ["elder", "keen"]]]; var x := 14.0; var first: CardView = null
	for q in sets:
		var v := CardView.new(); v.show_card({"uid": 5, "sp": q[0], "v": q[1], "mods": q[2], "lvl": 1, "grade": "essence", "q": 4}); v.position = Vector2(x, 60); hold.add_child(v); x += 144.0
		if q[0] == "elder_bear": first = v
	await wait(0.4); await shot("tags_1")
	var tag: CardTag = first.get_children().filter(func(k): return k is CardTag)[1]; var at: Vector2 = tag.get_global_transform_with_canvas() * (tag.size / 2.0)
	var mm := InputEventMouseMotion.new(); mm.position = get_viewport().get_final_transform() * at; mm.global_position = mm.position; Input.parse_input_event(mm); await wait(1.4); await shot("tags_2")
	for k in hold.get_children(): if k is CardView: k.queue_free()
	x = 14.0; var gears := Ring.SPELL_ORDER.filter(func(s): return Ring.KW.values().any(func(k): return String(Ring.SPELLS[s].text).contains(" " + String(k[0])))).slice(0, 4)
	for s in gears: var f := SpellFace.new(); f.show_spell(s); f.position = Vector2(x, 60); hold.add_child(f); x += 144.0
	await wait(0.3); await shot("tags_3"); hold.queue_free()
func _door211() -> void:
	## 1.10.1: going through the shop's inner doorways, step by step.
	var hud = main.hud; var w = hud.world; hud.close_window(false); G.state.hall_level = 5; if not w.in_shop(): w.enter_shop(); await wait(0.8)
	var p: Player = w.player; p.iframes = 99999.0
	for q in [["staff", w.staff_door(), float(w.shop_rect().position.y * 16)], ["bed", w.up_door(1), float(w.up_rect().position.y * 16)]]:
		var n := 0; if q[0] == "bed": w.use_stairs(); await wait(0.6)
		for dy in [8.0, -8.0, -20.0, -34.0, -46.0, -56.0]:
			p.position = Vector2(q[1].x * 16 + 16, q[2] + dy); p.vel = Vector2.ZERO; await wait(0.6); await shot("door_%s_%d" % [q[0], n]); var o: Vector2 = get_viewport().get_final_transform() * p.get_global_transform_with_canvas().origin; print("HARV door_%s_%d %d %d" % [q[0], n, o.x, o.y]); n += 1
func _ore211() -> void:
	## 1.10.1: a big rock of each ore, struck until it is gone.
	var hud = main.hud; var w = hud.world; hud.close_window(false); if w.in_shop(): w.leave(); await wait(0.5)
	var p: Player = w.player; p.iframes = 99999.0; G.state.time = DB.DAY_LEN * 1.45
	for z in [["meadow", "iron"], ["coast", "coal"], ["coast", "salt"], ["desert", "mithril"], ["crystal", "adamant"]]:
		w.arrive(z[0]); await wait(0.4); var at := -1; var n := 0
		for i in w.placed:
			if String(w.placed[i]) == "ore_%s_big" % z[1] and w.biome_at(Vector2(i % World.N * 16, i / World.N * 16)) == z[0]: n += 1; if at < 0: at = i
		print("HARV %s %s: %d" % [z[0], z[1], n])
		if at < 0: continue
		p.position = Vector2(at % World.N * 16 - 26, at / World.N * 16 + 22); w._limits(); w._update_chunks(true); w.cam.reset_smoothing(); await wait(0.6)
		for c in w.creatures: if is_instance_valid(c): c.queue_free()
		w.creatures.clear(); var q: Dictionary = w.prop_at.get(at, {}); var st := 0
		if q.is_empty(): print("HARV no rock at ", at); continue
		await shot("ore_%s_%d" % [z[1], 0])
		while q.alive and st < 4:
			w._damage_prop(at, q)
			if World.chip_stage(q) != st and q.alive: st = World.chip_stage(q); await wait(0.25 if st % 2 == 1 else 0.7); await shot("ore_%s_%d" % [z[1], st])
func _faces211() -> void:
	## Every boss as the Map page frames it.
	var hold := Control.new(); main.hud.add_child(hold); var bg := ColorRect.new(); bg.color = Color("f0e2bd"); bg.size = Vector2(640, 360); hold.add_child(bg); var n := 0; var pg := 0
	for bid in BossBook.ALL:
		var f := BossBook.framed(bid, Vector2(166, 86)); f.position = Vector2(16 + (n % 3) * 205, 1 + (n / 3) * 88); hold.add_child(f); f.size = Vector2(166, 86)
		var l := UIKit.label(String(BossBook.ALL[bid].name)); l.visible = false; hold.add_child(l); n += 1
		if n == 12:
			await wait(0.3); await shot("faces_%d" % pg); pg += 1; n = 0
			for k in hold.get_children(): if k != bg: k.queue_free()
	hold.queue_free()
func _hud211() -> void:
	## The corner of the screen: the hero's face, and the plus while points are unspent.
	var hud = main.hud; var w = hud.world; hud.close_window(false); if not w.in_shop(): w.enter_shop(); await wait(0.6)
	G.state.player.level = 6; G.recalc(); G.changed.emit(); await wait(1.2); await shot("hud_spend"); hud.open_menu("Hero"); await wait(0.5); await shot("hud_hero"); hud.close_window(false)
func _beat211() -> void:
	## The panel beside the mat through a round of the card game.
	var hud = main.hud; hud.close_window(false); var rw := RingWindow.new(hud, TradeWindow.town_match("meadow")); hud.open(rw); await wait(2.0); var n := 0; var seen := ""
	for rnd in 4:
		var guard := 0
		while rw.phase != "you" and guard < 400: await wait(0.05); guard += 1
		rw.s.spirit[0] = 10; var tries := 0
		while tries < 8:
			tries += 1; var did := false
			for hi in rw.s.hand[0].size():
				var tg: Array = Ring.targets(rw.s, 0, rw.s.hand[0][hi]) if Ring.is_spell(rw.s.hand[0][hi]) else [0, 1, 2, 3, 4].filter(func(l): return l < rw.s.units[0].size() and rw.s.units[0][l] == null).map(func(l): return [0, l])
				if not tg.is_empty() and rw._why(hi, tg[0]) == "": rw._commit(hi, tg[0]); did = true; await wait(0.3); break
			if not did: break
		await wait(0.6); rw._fight(); guard = 0
		while rw.phase == "busy" and guard < 260 and n < 16:
			await wait(0.12); guard += 1
			if rw.tell != seen and rw.tell != "" and rw.beat_t > 0.25: seen = rw.tell; await shot("beat_%02d" % n); print("HARV ", seen); n += 1
		if n >= 16: break
	hud.close_window(false)
func _prize211() -> void:
	## A match won: the card it brings, turned over and read.
	var hud = main.hud; hud.close_window(false); var rw := RingWindow.new(hud, TradeWindow.town_match("meadow")); hud.open(rw); await wait(1.6); rw.queue.clear(); rw.s.hp[1] = 0; rw.s.hp[0] = 9; rw._finish(); await wait(0.45); await shot("prize_0"); await wait(1.2); await shot("prize_1")
	for k in rw.get_children(): if k is PrizeCard: k.b.pressed.emit()
	await wait(0.5); await shot("prize_2"); hud.close_window(false)
func _bar211() -> void:
	## The Gilded Hand: the cards over the bar, and who sits where.
	var hud = main.hud; var w = hud.world; hud.close_window(false); G.state.gold = 5000; G.state.time = DB.DAY_LEN * 1.62; hud.open_shop("tavern"); await wait(0.6); await shot("bar_0")
	if "card_sel" in hud.window: hud.window.card_sel = G.tavern_spells()[3]; hud.window.rebuild(); await wait(0.4); await shot("bar_1")
	hud.close_window(false); await wait(0.3); if w.in_shop(): w.leave(); await wait(0.5)
	w.enter_house("tavern", w.player.position); await wait(1.2); w.player.position += Vector2(0, -60); await wait(0.6); await shot("bar_room"); hud.visible = false; await wait(0.2); await shot("bar_room2")
	for id in ["arena", "bakery", "guild"]: w.leave(); await wait(0.3); w.enter_house(id, w.player.position); await wait(1.0); await shot("room_" + id)
	hud.visible = true
func _dress211() -> void:
	## 1.10.1: a dressed shop in four of the sets, with the pieces of the third sheet. --peek --only=dress211
	var w = main.world; var hud = main.hud; var p = w.player; G.state.hall_level = 2; G.state.gold = 900000; G.state["rep"] = 9000; G.state["charts"] = [1, 2, 3]; G.state["tips"] = {}
	for k in DB.ITEM_ORDER: G.state.items[k] = 900
	if not w.in_shop(): w.enter_shop(false)
	w.rebuild_shop(); await wait(0.4); var fr: Rect2i = w.shop_rect(); print("HARV front ", fr); hud.visible = false; p.position = Vector2(fr.position.x + fr.size.x * 0.5, fr.position.y + 6.0) * 16.0; w._limits(); w.cam.zoom = Vector2(1.45, 1.45)
	for b in G.state.buildings.duplicate():
		if not Decor.is_decor(String(b.type)): print("HARV has ", b.type, " ", b.tx - fr.position.x, ",", b.ty - fr.position.y)
	var stall_b: Array = G.state.buildings.filter(func(b): return b.type == "market_stall")
	for b in stall_b: w.town._remove_node(b); G.state.buildings.erase(b)
	var sets := {
		"museum": ["navy", "", [["d_dragon_skull", 10, 0], ["d_fossil", 14, 0], ["d_boar_head", 19, 0], ["d_plush_shelf", 22, 0], ["d_skeleton", 1, 4], ["d_dragon_egg", 6, 3], ["d_geode", 8, 3], ["d_slime_lamp", 0, 3], ["d_slime_lamp", 25, 3], ["d_beast_rug", 16, 5], ["d_paper_dragon", 20, 5], ["d_chess_table", 20, 7], ["d_stone_guardian", 4, 13], ["d_stone_guardian", 20, 13], ["d_big_plush", 23, 4], ["d_beast_rug", 3, 8]]],
		"tavern": ["", "", [["d_boar_head", 19, 0], ["d_shields", 14, 0], ["d_antlers", 22, 0], ["d_wine_rack", 24, 1], ["d_hearth", 0, 2], ["d_tavern_table", 5, 3], ["d_tavern_table", 5, 7], ["d_rag_rug", 0, 5], ["d_settle", 0, 5], ["d_gramophone", 19, 2], ["d_chess_table", 17, 5], ["d_beanbag", 24, 5], ["d_cactus", 25, 4], ["d_harvest_table", 20, 7], ["d_lantern_hook", 10, 0]]],
		"print": ["green", "", [["d_type_case", 14, 0], ["d_ink_shelf", 10, 0], ["d_paint_tide", 19, 0], ["d_paint_dry", 22, 0], ["d_antique_press", 1, 4], ["d_card_tower", 5, 4], ["d_drying_line", 3, 7], ["d_big_rug", 18, 6], ["d_giant_card", 19, 3], ["d_prize_machine", 23, 3], ["d_palm", 25, 7], ["d_palm", 0, 8], ["d_armchair", 18, 6], ["d_armchair", 20, 6]]],
		"grand": ["", "parquet", [["d_stained_glass", 13, 0], ["d_grand_piano", 1, 4], ["d_marble_bust", 5, 3], ["d_marble_bust", 8, 3], ["d_koi_pond", 21, 6], ["d_mushroom_lamp", 25, 6], ["d_flower_arch", 21, 2], ["d_model_railway", 5, 7], ["d_floating_books", 16, 5], ["d_rune_circle", 15, 6], ["d_telescope", 19, 4], ["d_treasure_chest", 1, 8]]]}
	for nm in sets:
		_d90_clear(w); G.state["finish"] = {}; var fin: Array = sets[nm]
		if fin[0] != "" and Decor.WALL_FINISHES.has(fin[0]): w.town.set_finish("front", "wall", fin[0])
		if fin[1] != "": w.town.set_finish("front", "floor", fin[1])
		for it in fin[2]: _d90_put(w, String(it[0]), fr.position + Vector2i(int(it[1]), int(it[2])))
		w.town.net_look(); print("HARV ", nm, " appeal ", int(G.appeal(true))); G.state.time = DB.DAY_LEN * 0.4; await wait(1.2); await shot("dress_" + nm)

func _dec211() -> void:
	## The Decorate screen, tab by tab.
	var hud = main.hud; var w = hud.world; hud.close_window(false); G.state.hall_level = 4; G.state.gold = 90000; G.state["rep"] = 9000; G.state["charts"] = [1, 2, 3]
	for k in DB.ITEM_ORDER: G.state.items[k] = 300
	w.rebuild_shop(); w.town.refresh_facade(); G.state.time = DB.DAY_LEN * 1.45; if not w.in_shop(): w.enter_shop()
	await wait(0.6); hud.open_decor(); await wait(0.6); var ds = hud.decor
	for t in ["stations", "decor", "outside", "rooms"]: ds.set_tab(t); await wait(0.8); await shot("dec_" + t)
	ds.set_tab("decor"); await wait(0.3); ds.pick("d_koi_pond"); await wait(0.6); await shot("dec_pick")
	ds.set_tab("rooms"); await wait(0.4)
	if ds.has_method("try_on"): ds.try_on("wall", "leafy"); await wait(0.6); await shot("dec_finish"); ds.drop_try()
	DecorScreen.theme_set = "wild"; ds.set_tab("decor"); await wait(0.6); await shot("dec_set"); DecorScreen.theme_set = ""
	DecorScreen.out_part = "front"; ds.set_tab("outside"); ds.try_on("paint", "plum"); await wait(0.7); await shot("dec_front"); ds.drop_try()

func _load250() -> void:
	## 1.15.0: machines are loaded from the stock: the Load window for one material, for two, and for pigments; the stations' pages; an empty machine on the floor.
	var w = main.world; var hud = main.hud; w.spawn_t = 99999.0; w.enter_shop(false)
	G.state.hall_level = 4; w.rebuild_shop(); await wait(0.4); G.state.gold = 900000; G.state.time = DB.DAY_LEN * 5.45; G.state.shop_open = false
	for id in DB.ITEM_ORDER: G.state.items[id] = 0
	for e in [["fiber", 412], ["ore", 96], ["coal", 64], ["wood", 90], ["woad", 38], ["berries", 52], ["marigold", 17], ["soot", 24], ["gel", 9], ["paper", 22], ["ink_k", 40], ["ink_c", 12], ["ink_m", 60], ["ink_y", 31], ["hide", 40]]: if DB.ITEMS.has(e[0]): G.state.items[e[0]] = e[1]
	var had := {}; var rr: Rect2i = w.back_rect()
	for t in ["paper_mill", "ink_vat", "smelter", "restoration_table", "card_press"]:
		var got = null
		for b in G.state.buildings: if b.type == t: got = b
		if got == null:
			var keep: Dictionary = G.state.items.duplicate()
			for id in DB.ITEM_ORDER: G.state.items[id] = 2000
			for yy in range(rr.position.y + 1, rr.end.y - 1, 2):
				for xx in range(rr.position.x + 1, rr.end.x - 1, 2):
					if got == null and w.town.can_place(t, Vector2i(xx, yy), 0, true) == "" and w.town.place_at(t, Vector2i(xx, yy)): got = G.state.buildings[-1]
			G.state.items = keep
		had[t] = got; print("HARV ", t, " ", got != null)
	G.add_hands(5); G.fill_posts(); G.state.gold = 43210; G.state.items[String(DB.MEAL_ORDER[0])] = 20
	var vat: Dictionary = had.paper_mill; var mill: Dictionary = had.ink_vat; var sm_b: Dictionary = had.smelter; var tb: Dictionary = had.restoration_table
	hud.open_building(vat); await wait(0.4); await shot("vat_empty"); print("HARV spills vat ", UIKit.spills(hud.window)); hud.close_window(false); await wait(0.1)
	for pr in [["vat", vat], ["mill", mill], ["smelter", sm_b], ["table", tb]]:
		var lw := LoadWindow.new(hud, pr[1])
		if pr[0] == "mill": lw.want = {"woad": 25, "berries": 30, "marigold": 17, "soot": 10}; lw.refill = {"marigold": true}
		hud.open(lw); await wait(0.4); await shot("load_%s" % pr[0]); print("HARV spills ", pr[0], " ", UIKit.spills(hud.window), " size ", hud.window.size); hud.close_window(false); await wait(0.1)
	Loads.put(vat, "", 60); Loads.put(mill, "woad", 30); Loads.put(mill, "berries", 20); Loads.put(mill, "marigold", 17); Loads.put(sm_b, "", 12); Loads.keep_full(sm_b, "", 12)
	for i in 6: G.sim_buildings(5.0, 0)
	for pr in [["vat", vat], ["mill", mill], ["smelter", sm_b], ["table", tb]]:
		hud.open_building(pr[1]); await wait(0.4); await shot("page_%s" % pr[0]); print("HARV spills page ", pr[0], " ", UIKit.spills(hud.window)); hud.close_window(false); await wait(0.1)
	Loads.put_back(vat); hud.open_shop_menu(); await wait(0.4); await shot("overview"); hud.close_window(false); await wait(0.1)
	hud.open(StaffWindow.new(hud)); await wait(0.4); await shot("staff"); hud.close_window(false); await wait(0.1)
	Loads.put_back(sm_b); sm_b.erase("topup"); hud.visible = true; w.player.position = w.town.front_pos(vat, 2.5); w.cam.reset_smoothing()
	for i in 4: G.sim_buildings(1.0, 0)
	await wait(1.5); await shot("floor")

func _rank260() -> void:
	## 1.16.0: the shop's ranks: the Grow page, the list of ranks, the build list, a station waiting on its next model, the word that comes with a rank; and
	## what bosses leave now: the chart's page of a boss, the trophy a Hall stage needs, the trophies on their plinths.
	var w = main.world; var hud = main.hud; w.spawn_t = 99999.0; w.enter_shop(false); await wait(0.4)
	G.state.time = DB.DAY_LEN * 5.45; G.state.gold = 52300; G.state["rep"] = 62; G.state["rank_top"] = 2; for id in DB.ITEM_ORDER: G.state.items[id] = 30
	for pg in ["Today", "Grow"]: hud.open_shop_menu(); await wait(0.2); ShopNav.go(hud, pg); await wait(0.4); await shot("shop_" + pg.to_lower()); print("HARV spills ", pg, " ", UIKit.spills(hud.window)); hud.close_window(false); await wait(0.1)
	hud.open(RankWindow.new(hud, "Grow")); await wait(0.5); await shot("ranks"); print("HARV spills ranks ", UIKit.spills(hud.window)); hud.close_window(false); await wait(0.1)
	G.state["rep"] = 1000; G.state["rank_top"] = 7; hud.open(RankWindow.new(hud, "Grow")); await wait(0.5); await shot("ranks_7"); hud.close_window(false); await wait(0.1); G.state["rep"] = 62; G.state["rank_top"] = 2
	for b in G.state.buildings: if String(b.type) == "ink_vat": hud.open_building(b); await wait(0.4); await shot("station"); hud.close_window(false); await wait(0.1); break
	w.player.position = Vector2(w.back_rect().get_center()) * 16.0; w.cam.reset_smoothing(); hud.open_decor(); await wait(0.5); hud.decor.set_tab("stations"); await wait(0.4); await shot("build"); hud.decor.close(); await wait(0.3)
	Ranks.found(hud, 3); await wait(0.9); await shot("rank_up"); await wait(3.0)
	w.leave(); await wait(0.5); w.drop_item("plans", w.player.position + Vector2(26, 0), {"boss": "meadow_3"}); w.drop_item("plans", w.player.position + Vector2(-30, 10), {"boss": "forest_1"}); w.drop_item("plans", w.player.position + Vector2(0, 34), {"boss": "meadow_2"}); await wait(0.25); await shot("drops")
	Plans.take("meadow_3", hud); await wait(0.9); await shot("got_trophy"); await wait(2.6); Plans.take("autumn_1", hud); await wait(0.9); await shot("got_essence"); await wait(2.6)
	for bid in ["meadow_3", "forest_1", "meadow_2"]: hud.open_menu("Map"); hud.window.map_region = 0; hud.window.map_boss = bid; hud.window.rebuild(); await wait(0.5); await shot("boss_" + bid); hud.close_window(false); await wait(0.1)
	G.state["hall_fund"] = {"stone": 20, "gold": 210}; hud.open(GrandWindow.new(hud)); await wait(0.4); await shot("hall_have"); hud.close_window(false); await wait(0.1); G.state["grand_hall"] = 1; hud.open(GrandWindow.new(hud)); await wait(0.4); await shot("hall_need"); print("HARV spills hall ", UIKit.spills(hud.window)); hud.close_window(false); await wait(0.1)
	G.state["grand_hall"] = 12; w.enter_house("hall", w.town.grand.position + Vector2(0, 18)); w.cam.position_smoothing_enabled = false; await wait(0.4); w.player.position += Vector2(-60, -8); w.cam.reset_smoothing(); await wait(0.8); await shot("trophies")
