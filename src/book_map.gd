class_name BookMap
## 1.7.0: the Map page: the chart spread over the table, as large as the table takes, with the paper that explains it pinned beside it.
static func _boss_panel(right: VBoxContainer, b: String) -> void:
	## 0.71.0: what a boss is, how its fight goes, and what beating it gives. Shown when its mark on the map is clicked.
	var id := String(DB.ISLE_BOSS[b]); var beaten: bool = (G.state.get("routes", []) as Array).has(b); var lv := G.level_of(b) + 2
	right.add_child(UIKit.label(String(DB.ISLE_BOSS_NAME[b]), "Title"))
	right.add_child(UIKit.label("%s of %s  ·  level %d  ·  %s" % ["Region boss" if G.is_gate(b) else "Boss", String(DB.BIOME[b].name), lv, "beaten" if beaten else "not beaten"], "Gold" if beaten else "Caption", true))
	right.add_child(UIKit.label(String(DB.BOSS_KIT[id].text), "Soft", true))
	right.add_child(UIKit.label("%s: %s" % [String(DB.BOSS_SIG[id][1]), String(DB.BOSS_SIG[id][2])], "Soft", true))
	var names := []
	for uid in DB.BOSS_UNLOCK.get(b, []): names.append(String(DB.BUILDINGS[uid].name))
	var gives := "Plans: %s." % " and ".join(names)
	if G.crossing_of_boss(b) >= 0: gives += " And the plans for a %s, to cross %s." % [String(G.CROSSINGS[G.crossing_of_boss(b)].name), String(G.CROSSINGS[G.crossing_of_boss(b)].barrier)]
	right.add_child(UIKit.label(gives, "Green" if beaten else "Gold", true))
	right.add_child(UIKit.label("In its dungeon, past the camp." if G.has_dungeon(b) else "On its own ground, above ground.", "Caption", true))
static func build(win) -> void:
	var st: Control = win.stage("desk"); var w = win.hud.world; var isle: String = w.isle_at(w.player.position if w.zone.is_empty() else w.return_pos)
	var mv := MapView.new(); mv.world = w; mv.isle = isle; mv.region = maxi(-1, win.map_region); mv.boss_sel = win.map_boss; mv.show_inks = win.map_inks; mv.box = Vector2(412, 306); win.put(mv, Vector2(14, 38), mv.box)
	mv.mouse_filter = Control.MOUSE_FILTER_STOP; mv.boss_picked.connect(func(zb: String): win.map_boss = zb; Sfx.play("ui_click", 0.6); win.rebuild())
	var right: VBoxContainer = win.column(Vector2(450, 44), Vector2(174, 298), 4)
	var tabs := HFlowContainer.new(); tabs.add_theme_constant_override("h_separation", 2); tabs.add_theme_constant_override("v_separation", 2); right.add_child(tabs)
	var tb := UIKit.button("Here", func(): win.map_region = -2; win.map_boss = ""; win.rebuild(), "Pill"); tb.disabled = win.map_region < 0; tabs.add_child(tb)
	for r in 4:
		if not G.region_open(r): continue
		var rb := UIKit.button(String(DB.REGION[r]).trim_prefix("The "), func(): win.map_region = r; win.map_boss = ""; win.rebuild(), "Pill"); rb.disabled = win.map_region == r; rb.tooltip_text = String(DB.REGION[r]); tabs.add_child(rb)
	if win.map_boss != "" and mv.zones().has(win.map_boss): _boss_panel(right, win.map_boss); return
	if win.map_region >= 0:
		right.add_child(UIKit.label(String(DB.REGION[win.map_region]), "Title", true)); var zn := []
		for zb in mv.zones(): zn.append(String(DB.BIOME[zb].name))
		right.add_child(UIKit.label(", ".join(zn), "Soft", true))
	else:
		right.add_child(UIKit.label(w.isle_title(isle), "Title", true))
		if DB.BIOMES.has(isle):
			var lv := G.level_of(isle); right.add_child(UIKit.label(DB.BIOME[isle].blurb, "", true))
			right.add_child(UIKit.kv("Danger", str(lv), "Strong")); right.add_child(UIKit.kv("Best at level", "%d or more" % G.rec_level(lv), "Green" if G.state.player.level >= G.rec_level(lv) else "Red")); right.add_child(UIKit.kv("Boss level", str(lv + 2), "Strong"))
		elif isle == "city": right.add_child(UIKit.label("Home.", "", true))
		elif isle == "arena": right.add_child(UIKit.label("The tournament ground.", "", true))
		else: right.add_child(UIKit.label("Vault door: %d of 4 region relics." % G.gate_relics(), "", true))
		right.add_child(UIKit.kv("Zones visited", "%d of 12" % G.discovered_count())); right.add_child(UIKit.kv("Relics", "%d of 12" % G.state.relics.size()))
	right.add_child(HSeparator.new())
	var lg := MenuWindow.MapLegend.new(); lg.rows = [["you", "You"]]
	if isle == "city" and win.map_region < 0: lg.rows += [["home", "Your shop"], ["shop", "Shops"], ["lot", "Your properties, North Gate"], ["dock", "Blimp dock"]]
	elif win.map_region >= 0 or DB.BIOMES.has(isle):
		lg.rows += [["boss", "Boss: click it"], ["dock", "Blimp station"], ["road", "Main road"]]
		if mv.unfound_stations() > 0: lg.rows.insert(lg.rows.size() - 1, ["dock_far", "Station not found yet"])      # 0.91.0
		if win.map_region < 0: lg.rows += [["goal", "Your task"], ["sight", "Places: %d of %d found" % [w.places_found(isle), w.places_in(isle)]]]      # 0.78.0: point at one for its name
		if win.map_region < 0: lg.rows.append(["camp", "Outposts: %d of %d found" % [w.posts_found(isle), w.posts_in(isle)]])      # 0.97.0
		if win.map_inks and win.map_region < 0: lg.rows.append(["inks", "Ink plants"])
	else: lg.rows.append(["dock", "Blimp dock"])
	lg.cols = 1; lg.custom_minimum_size = Vector2(0, 15 * lg.rows.size() + 2); right.add_child(lg)
	if DB.BIOMES.has(isle) and win.map_region < 0: right.add_child(UIKit.button("Ink plants: %s" % ("shown" if win.map_inks else "hidden"), func(): win.map_inks = not win.map_inks; Sfx.play("ui_click", 0.6); win.rebuild(), "Pill"))
