class_name BookMap
## 1.7.0: the Map page: the chart spread over the table, as large as the table takes, with the paper that explains it pinned beside it.
static func _boss_panel(right: VBoxContainer, bid: String) -> void:
	## 1.7.0: a boss: where it is, how its fight goes, and the plans it carries. Shown when its mark on the map is clicked; its two neighbours are a click away.
	var pg := BossBook.page(bid); var b := String(pg.zone); var done := Plans.beaten(bid); var known: bool = G.town(b).get("found", false)
	var pic := BossBook.framed(bid, Vector2(166, 88)); pic.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN; right.add_child(pic)
	if not known: pic.get_child(0).get_node("face").modulate = Color(0.1, 0.06, 0.08)
	right.add_child(UIKit.label(String(pg.name), "Title", true)); right.add_child(UIKit.label(String(pg.title), "Soft", true))
	var at_: String = {1: "in the village", 2: "in its lair", 3: "in its dungeon" if G.has_dungeon(b) else "in its arena"}[int(pg.rank)]
	right.add_child(UIKit.label("Level %d  ·  %s%s" % [BossBook.level(bid), at_, "  ·  beaten" if done else ""], "Green" if done else "Caption", true))
	right.add_child(UIKit.label(String(pg.how), "", true))
	right.add_child(UIKit.label("What it leaves the first time" if not done else "What it left you", "Section"))
	for p in pg.gives:
		var row := UIKit.hbox(4); right.add_child(row); var ic := TextureRect.new(); ic.texture = Plans.icon_of(String(p)); ic.custom_minimum_size = Vector2(20, 20); ic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; ic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED; row.add_child(ic)
		var l := UIKit.label(Plans.name_of(String(p)), "Green" if done else "Strong", true); l.size_flags_horizontal = Control.SIZE_EXPAND_FILL; l.tooltip_text = Plans.says(String(p)); l.mouse_filter = Control.MOUSE_FILTER_STOP; row.add_child(l)
static func _boss_list(win, mv) -> void:
	## 1.7.0: every boss of the region beside its map, zone by zone, weakest first: what each one looks like and what it carries.
	var pn := Control.new(); win.put(pn, Vector2(12, 36), Vector2(196, 312)); BookGoals._sheet(pn, "note", Vector2(196, 308), ""); var y := 6.0
	for zb in mv.zones():
		var known: bool = G.town(String(zb)).get("found", false); BookGoals.words(pn, String(DB.BIOME[zb].name), Vector2(10, y), Vector2(170, 15), "Section", 13); y += 16.0
		for id in BossBook.of_zone(String(zb)):
			var b := Button.new(); b.focus_mode = Control.FOCUS_NONE; var on: bool = win.map_boss == id
			for s in ["normal", "hover", "pressed", "focus", "disabled"]:
				var sb := StyleBoxFlat.new(); sb.bg_color = Color("e9d6a4") if on else (Color("f0e2bd") if s == "hover" else Color(0, 0, 0, 0)); b.add_theme_stylebox_override(s, sb)
			b.pressed.connect(func(): win.map_boss = "" if on else String(id); Sfx.play("ui_click", 0.6); win.rebuild()); pn.add_child(b); b.position = Vector2(6, y); b.size = Vector2(184, 28)
			var fc := BossBook.framed(String(id), Vector2(32, 26), 0.5); b.add_child(fc); fc.position = Vector2(1, 1); var done := Plans.beaten(String(id))
			if not known: fc.get_child(0).get_node("face").modulate = Color(0.1, 0.06, 0.08)
			var gv := []
			for g in BossBook.ALL[id].gives: gv.append(Plans.name_of(String(g)))
			var nm := BookGoals.words(b, String(BossBook.ALL[id].name), Vector2(37, 0), Vector2(120, 14), "Soft" if done else "Strong", 13); nm.clip_text = true
			BookGoals.words(b, "Lv %d" % BossBook.level(String(id)), Vector2(148, 0), Vector2(34, 14), "Caption", 12, false, HORIZONTAL_ALIGNMENT_RIGHT)
			var gl := BookGoals.words(b, "Beaten" if done else ", ".join(gv), Vector2(37, 13), Vector2(145, 13), "Green" if done else "Caption", 11); gl.clip_text = true; gl.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS; gl.set_deferred("size", Vector2(145, 13)); y += 28.0
		y += 1.0
static func build(win) -> void:
	var st: Control = win.stage("desk"); var w = win.hud.world; var isle: String = w.isle_at(w.player.position if w.zone.is_empty() else w.return_pos)
	var mv := MapView.new(); mv.world = w; mv.isle = isle; mv.region = maxi(-1, win.map_region); mv.boss_sel = win.map_boss; mv.show_inks = win.map_inks; mv.box = Vector2(412, 306) if mv.region < 0 else Vector2(218, 306); win.put(mv, Vector2(14 if mv.region < 0 else 216, 38), mv.box)
	if mv.region >= 0: _boss_list(win, mv)
	mv.mouse_filter = Control.MOUSE_FILTER_STOP; mv.boss_picked.connect(func(zb: String): win.map_boss = zb; Sfx.play("ui_click", 0.6); win.rebuild())
	var right: VBoxContainer = win.column(Vector2(450, 44), Vector2(174, 298), 4)
	var tabs := HFlowContainer.new(); tabs.add_theme_constant_override("h_separation", 2); tabs.add_theme_constant_override("v_separation", 2); right.add_child(tabs)
	var tb := UIKit.button("Here", func(): win.map_region = -2; win.map_boss = ""; win.rebuild(), "Pill"); tb.disabled = win.map_region < 0; tabs.add_child(tb)
	for r in 4:
		if not G.region_open(r): continue
		var rb := UIKit.button(String(DB.REGION[r]).trim_prefix("The "), func(): win.map_region = r; win.map_boss = ""; win.rebuild(), "Pill"); rb.disabled = win.map_region == r; rb.tooltip_text = String(DB.REGION[r]); tabs.add_child(rb)
	if win.map_boss != "" and mv.zones().has(String(win.map_boss).get_slice("_", 0)): _boss_panel(right, win.map_boss); return
	if win.map_region >= 0:
		right.add_child(UIKit.label(String(DB.REGION[win.map_region]), "Title", true)); var zn := []
		for zb in mv.zones(): zn.append(String(DB.BIOME[zb].name))
		right.add_child(UIKit.label(", ".join(zn), "Soft", true))
	elif isle == "city":                                                 # 1.18.0: at home, the list of who sells what takes the room
		var pr := Control.new(); pr.custom_minimum_size = Vector2(172, 15); right.add_child(pr); Desk.words(pr, "Zones visited: %d of 12" % G.discovered_count(), Vector2(1, 0), 112, "", 13); Desk.words(pr, "Relics: %d" % G.state.relics.size(), Vector2(112, 0), 60, "", 13, HORIZONTAL_ALIGNMENT_RIGHT)
	else:
		right.add_child(UIKit.label(w.isle_title(isle), "Title", true))
		if DB.BIOMES.has(isle):
			var lv := G.level_of(isle); right.add_child(UIKit.label(DB.BIOME[isle].blurb, "", true))
			right.add_child(UIKit.kv("Danger", str(lv), "Strong")); right.add_child(UIKit.kv("Recommended level", "%d or higher" % G.rec_level(lv), "Green" if G.state.player.level >= G.rec_level(lv) else "Red")); right.add_child(UIKit.kv("Boss level", str(lv + 2), "Strong"))
		elif isle == "arena": right.add_child(UIKit.label("The tournament grounds.", "", true))
		else: right.add_child(UIKit.label("Vault door: %d of 4 region relics." % G.gate_relics(), "", true))
		right.add_child(UIKit.kv("Zones visited", "%d of 12" % G.discovered_count())); right.add_child(UIKit.kv("Relics", "%d of 12" % G.state.relics.size()))
	var home: bool = isle == "city" and win.map_region < 0
	if not home: right.add_child(HSeparator.new())
	var lg := MenuWindow.MapLegend.new(); lg.rows = [["you", "You"]]
	if home: lg.rows += [["dock", "Blimp dock"], ["home", "Your shop"], ["shop", "Shops"], ["lot", "Your properties, North Gate"]]
	elif win.map_region >= 0 or DB.BIOMES.has(isle):
		lg.rows += [["boss", "Boss: click for info"] if win.map_region < 0 else ["boss", "Boss"], ["dock", "Blimp station"], ["road", "Main road"]]
		if mv.unfound_stations() > 0: lg.rows.insert(lg.rows.size() - 1, ["dock_far", "Station not found yet"])      # 0.91.0
		if win.map_region < 0: lg.rows += [["goal", "Current goal"], ["sight", "Places: %d of %d found" % [w.places_found(isle), w.places_in(isle)]]]      # 0.78.0: point at one for its name
		if win.map_region < 0: lg.rows.append(["camp", "Outposts: %d of %d found" % [w.posts_found(isle), w.posts_in(isle)]])      # 0.97.0
		if win.map_inks and win.map_region < 0: lg.rows.append(["inks", "Gathering"])
	else: lg.rows.append(["dock", "Blimp dock"])
	lg.cols = 2 if home else 1; lg.custom_minimum_size = Vector2(0, 15 * (3 if home else lg.rows.size()) + 2); right.add_child(lg)
	if DB.BIOMES.has(isle) and win.map_region < 0: right.add_child(UIKit.button("Gathering: %s" % ("shown" if win.map_inks else "hidden"), func(): win.map_inks = not win.map_inks; Sfx.play("ui_click", 0.6); win.rebuild(), "Pill"))
	if home:
		right.add_child(UIKit.section("Shops in town")); var tl := Control.new(); tl.custom_minimum_size = Vector2(172, DB.SHOP_ORDER.size() * 12.0 + 3); right.add_child(tl); var ty := 0.0
		for id in DB.SHOP_ORDER: var sh: Dictionary = DB.SHOPS[id]; Desk.words(tl, String(sh.name), Vector2(1, ty), 98, "Strong", 13); Desk.words(tl, String(sh.what).get_slice(" and ", 0), Vector2(96, ty), 76, "Soft", 12, HORIZONTAL_ALIGNMENT_RIGHT); ty += 12.0
