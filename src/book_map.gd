class_name BookMap
## 1.7.0: the Map page: the chart spread over the table, as large as the table takes, with the paper that explains it pinned beside it.
static func _boss_panel(right: VBoxContainer, bid: String) -> void:
	## 1.7.0: a boss: where it is, how its fight goes, and the plans it carries. Shown when its mark on the map is clicked; its two neighbours are a click away.
	var pg := BossBook.page(bid); var b := String(pg.zone); var done := Plans.beaten(bid); var known: bool = G.town(b).get("found", false) or (DB.ZONE_ORDER as Array).find(b) == Dig.lv
	var pic := BossBook.framed(bid, Vector2(166, 88)); pic.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN; right.add_child(pic)
	if not known: pic.get_child(0).get_node("face").modulate = Color(0.1, 0.06, 0.08)
	right.add_child(UIKit.label(String(pg.name), "Title", true)); right.add_child(UIKit.label(String(pg.title), "Soft", true))
	var at_: String = {1: "in the great camp", 2: "in its lair", 3: "behind a locked gate"}[int(pg.rank)]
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
			Desk.words(b, String(BossBook.ALL[id].name), Vector2(37, 0), 115, "Soft" if done else "Strong", 13)      # 1.18.0: a long name is set smaller, not run into its level
			BookGoals.words(b, "Lv %d" % BossBook.level(String(id)), Vector2(148, 0), Vector2(34, 14), "Caption", 12, false, HORIZONTAL_ALIGNMENT_RIGHT)
			var gt := ", ".join(gv)
			while gv.size() > 1 and Desk.wide(gt, "Caption", 11) > 145.0: gv.pop_back(); gt = ", ".join(gv) + " and more"
			Desk.words(b, "Beaten" if done else gt, Vector2(37, 13), 145, "Green" if done else "Caption", 11); y += 28.0
		y += 1.0
static func _dig(win, w) -> void:
	## The dig under the shop: the map of the layer you are in (or were in last), what is dangerous about it, whom it belongs to, and what is left to find.
	win.stage("desk"); var v: DigMap.View = DigMap.View.new().setup(w.dig.chart(), Vector2(412, 306)); win.put(v, Vector2(14, 38), Vector2(412, 306)); var right: VBoxContainer = win.column(Vector2(450, 44), Vector2(174, 298), 3)
	v.picked.connect(func(id: String): win.map_boss = id; win.rebuild())
	if w.dig.on():                                                        # straight back, without walking it all again
		var hb := UIKit.button("Back to the lift", func(): var hh = win.hud; hh.close_window(false); hh.world.dig.go_home(), "Small"); var why: String = w.dig.home_why(); hb.disabled = why != ""; hb.tooltip_text = why if why != "" else "You go back the way you came."; hb.name = "GoHome"; win.put(hb, Vector2(320, 318), Vector2(100, 20))
	var l := Dig.lv; var last := l >= DigThemes.LAST
	var tabs := HFlowContainer.new(); tabs.add_theme_constant_override("h_separation", 2); right.add_child(tabs)
	for q in [["Under the shop", true], ["Outside", false]]: var tb := UIKit.button(String(q[0]), func(): win.map_dig = q[1]; Sfx.play("ui_click", 0.6); win.rebuild(), "Pill"); tb.disabled = bool(q[1]); tabs.add_child(tb)
	if win.map_boss != "" and BossBook.of_zone(w.dig.gen.z).has(win.map_boss) and not last:
		var bk := UIKit.button("Back to the layer", func(): win.map_boss = ""; Sfx.play("ui_click", 0.6); win.rebuild(), "Pill"); tabs.add_child(bk); _boss_panel(right, win.map_boss); return
	right.add_child(UIKit.label(DigThemes.name_of(l), "Title", true)); right.add_child(UIKit.label("Layer %d, for level %d and up" % [l + 1, G.rec_level(DigThemes.level(l))] if not last else "The end of the shaft", "Soft", true))
	var caves: Array = w.dig.gen.caves.filter(func(c): return not String(c.kind) in ["tunnel", "cellar", "landing", "gone", "site", "road"]); var chests: Array = w.dig.zone.pois.filter(func(p): return String(p.kind) == "chest")
	right.add_child(UIKit.kv("Caverns found", "%d of %d" % [caves.filter(func(c): return c.known).size(), caves.size()], "Strong"))
	if not chests.is_empty(): right.add_child(UIKit.kv("Chests opened", "%d of %d" % [chests.filter(func(p): return G.state.poi.has("c%s" % str(p.id))).size(), chests.size()], "Strong"))
	if not w.dig.sites.is_empty(): right.add_child(UIKit.kv("Hostile places cleared", "%d of %d" % [w.dig.sites.filter(func(s): return DigSites.won(int(s.k)) or (int(s.camp) > 0 and G.state.poi.has(Dig.pid("camp", str(int(s.camp)))))).size(), w.dig.sites.size()], "Strong"))      # 2.4.0
	var danger := DigThemes.danger_word(l); if danger != "": right.add_child(UIKit.kv("Watch out for", danger, "Red"))
	if not last:
		right.add_child(UIKit.section("Bosses")); var bx := Control.new(); bx.custom_minimum_size = Vector2(172, 78); right.add_child(bx); var y := 0.0
		for id in BossBook.of_zone(w.dig.gen.z): _row(win, bx, String(id), Vector2(0, y), 172.0, true); y += 26.0
	else: right.add_child(HSeparator.new())
	var lg := MenuWindow.MapLegend.new(); var on_it := {}; for m in w.dig.chart().marks(): on_it[String(m[1])] = true      # 2.4.0: only the marks that are on it now
	lg.rows = [["you", "You"], ["home", "The lift"]] + [["camp", "Camp"], ["town", "Town"], ["fort", "Fort"], ["works", "Works"], ["boss", "Boss"], ["ink0", "Water, plants"], ["cave", "Old place"], ["chest", "Chest"], ["goal", "Your flag"], ["hole", "New cavern"], ["hard", "Hard rock"], ["machine", "Your machine"], ["alert", "Needs you"]].filter(func(q): return on_it.has(String(MenuWindow.MapLegend.SPR[q[0]])) or (q[0] == "alert" and w.dig.chart().marks().any(func(m): return m.size() > 4 and m[4]))); lg.cols = 2
	var deep := ceili(lg.rows.size() / 2.0); lg.step = 15 if deep < 6 else 13; lg.custom_minimum_size = Vector2(0, 2 + lg.step * deep); right.add_child(lg)
static func _row(win, pn: Control, id: String, at: Vector2, wide: float, known: bool) -> void:
	## A boss in a list: its face, its name, how strong it is or that it is beaten. A click opens its page.
	var b := Button.new(); b.focus_mode = Control.FOCUS_NONE; var on: bool = win.map_boss == id
	for s in ["normal", "hover", "pressed", "focus", "disabled"]:
		var sb := StyleBoxFlat.new(); sb.bg_color = Color("e9d6a4") if on else (Color("f0e2bd") if s == "hover" else Color(0, 0, 0, 0)); b.add_theme_stylebox_override(s, sb)
	b.pressed.connect(func(): win.map_boss = "" if on else id; Sfx.play("ui_click", 0.6); win.rebuild()); pn.add_child(b); b.position = at; b.size = Vector2(wide, 25); b.tooltip_text = String(BossBook.ALL[id].title)
	var fc := BossBook.framed(id, Vector2(30, 24), 0.5); b.add_child(fc); fc.position = Vector2(0, 0); var done := Plans.beaten(id)
	if not known: fc.get_child(0).get_node("face").modulate = Color(0.1, 0.06, 0.08)
	Desk.words(b, String(BossBook.ALL[id].name), Vector2(35, -1), wide - 37.0, "Soft" if done else "Strong", 13); Desk.words(b, "Beaten" if done else "Level %d" % BossBook.level(id), Vector2(35, 11), wide - 37.0, "Green" if done else "Caption", 12)
static func build(win) -> void:
	if win.map_dig == null: win.map_dig = win.hud.world.dig != null and win.hud.world.dig.on()
	if win.map_dig: _dig(win, win.hud.world); return
	var st: Control = win.stage("desk"); var w = win.hud.world; var isle: String = w.isle_at(w.player.position if w.zone.is_empty() else w.return_pos)
	var mv := MapView.new(); mv.world = w; mv.isle = isle; mv.region = maxi(-1, win.map_region); mv.boss_sel = win.map_boss; mv.show_inks = win.map_inks; mv.box = Vector2(412, 306) if mv.region < 0 else Vector2(218, 306); win.put(mv, Vector2(14 if mv.region < 0 else 216, 38), mv.box)
	if mv.region >= 0: _boss_list(win, mv)
	mv.mouse_filter = Control.MOUSE_FILTER_STOP; mv.boss_picked.connect(func(zb: String): win.map_boss = zb; Sfx.play("ui_click", 0.6); win.rebuild())
	var right: VBoxContainer = win.column(Vector2(450, 44), Vector2(174, 298), 4)
	var tabs := HFlowContainer.new(); tabs.add_theme_constant_override("h_separation", 2); tabs.add_theme_constant_override("v_separation", 2); right.add_child(tabs)
	var tb := UIKit.button("Here", func(): win.map_region = -2; win.map_boss = ""; win.rebuild(), "Pill"); tb.disabled = win.map_region < 0; tabs.add_child(tb)
	var ub := UIKit.button("Under the shop", func(): win.map_dig = true; Sfx.play("ui_click", 0.6); win.rebuild(), "Pill"); tabs.add_child(ub)
	for r in 0:                                                          # (the land outside of town is not part of this game: everything is under the shop)
		var rb := UIKit.button(String(DB.REGION[r]).trim_prefix("The "), func(): win.map_region = r; win.map_boss = ""; win.rebuild(), "Pill"); rb.disabled = win.map_region == r; rb.tooltip_text = String(DB.REGION[r]); tabs.add_child(rb)
	if win.map_boss != "" and mv.zones().has(String(win.map_boss).get_slice("_", 0)): _boss_panel(right, win.map_boss); return
	if win.map_region >= 0:
		right.add_child(UIKit.label(String(DB.REGION[win.map_region]), "Title", true)); var zn := []
		for zb in mv.zones(): zn.append(String(DB.BIOME[zb].name))
		right.add_child(UIKit.label(", ".join(zn), "Soft", true))
	elif isle == "city":                                                 # 1.18.0: at home, the list of who sells what takes the room
		var pr := Control.new(); pr.custom_minimum_size = Vector2(172, 15); right.add_child(pr); Desk.words(pr, "Layers reached: %d of 12" % [DB.ZONE_ORDER.filter(func(z): return DigLift.been(DB.ZONE_ORDER.find(z))).size()], Vector2(1, 0), 112, "", 13); Desk.words(pr, "Relics: %d" % G.state.relics.size(), Vector2(112, 0), 60, "", 13, HORIZONTAL_ALIGNMENT_RIGHT)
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
	if home: lg.rows += [["dock", "Mail blimp"], ["home", "Your shop"], ["shop", "Shops"], ["lot", "Your properties"]]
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
