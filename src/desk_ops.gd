class_name DeskOps
## 1.18.0: Operations (the Staff page is in desk_staff.gd since 1.19.0). Properties: Mill Row from the street, every
## building as it stands, and what the one you pick makes or could make. Deliveries: the crates at your door. Contracts: what the distributors want this week.

# ------------------------------------------------------------------ operations
const WORKS_ICON := {"gather": "wood", "paper": "paper", "ink": "ink_c", "print": "essence", "pack": "booster"}
static func _tabs(win, st: Control) -> void:
	var pills := UIKit.hbox(3); Desk.put(st, pills, Vector2(8, 3), Vector2(593, 20))
	for t in ["Properties", "Deliveries", "Contracts"]:
		var n := G.crates().size() if t == "Deliveries" else 0; var bt := UIKit.button(t if n == 0 else "%s (%d)" % [t, n], func(): OpsWindow.tab = t; win.rebuild(), "Pill"); bt.toggle_mode = true; bt.set_pressed_no_signal(t == OpsWindow.tab); pills.add_child(bt)
	pills.add_child(UIKit.spacer()); pills.add_child(UIKit.label("Running costs: %s gold per day" % Coin.s(G.ops_running()), "Light"))
static func properties(win) -> void:
	var st := Desk.page(win, "millrow"); _tabs(win, st); var sel := String(win.lot_pick); Desk.words(st, "Buildings in the city", Vector2(18, 27), 160, "LightStrong", 15); Desk.words(st, "Mill Row, south of the square", Vector2(136, 28), 180, "Light", 13)
	for i in DB.LOTS.size():
		var l: Dictionary = DB.LOTS[i]; var id := String(l.id); var own: bool = G.lot_owned(id); var s: Dictionary = G.lot(id); var kind := String(s.get("kind", "")); var art := "works_%s_%s" % ["sale" if not own else ("empty" if kind == "" else kind), id]; var t: Texture2D = DB.building_tex(art) if DB.batlas.has(art) else null
		var on: bool = id == sel; var word := "%s gold" % Coin.s(int(l.price)) if not own else ("Empty" if kind == "" else ("Paused" if not s.get("on", true) else "Level %d" % int(s.lvl)))
		Desk.hot(st, Vector2(12 + i * 98, 44), Vector2(96, 96), func(b):
			if t != null: b.draw_texture(t, Vector2(roundf(48 - t.get_width() / 2.0), 73 - t.get_height()), Color.WHITE if on or b.is_hovered() else Color(0.86, 0.84, 0.88))
			b.draw_rect(Rect2(3, 70, 90, 25), UIKit.NIGHT); b.draw_rect(Rect2(4, 71, 88, 23), Color("fddcb0") if on else (Color("fbf1df") if b.is_hovered() else Color("e5d4b0"))); Desk.draw_words(b, String(l.name), Vector2(6, 69), 84.0, 13, UIKit.INK, HORIZONTAL_ALIGNMENT_CENTER, on); Desk.draw_words(b, word, Vector2(6, 80), 84.0, 12, Color("6b4a30") if own or G.lot_why(id) == "" else Color("9a3b2e"), HORIZONTAL_ALIGNMENT_CENTER), func(): win.lot_pick = id; win.rebuild(), "%s\n%s" % [String(l.name), ("For sale: %s gold" % Coin.s(int(l.price))) if not own else ("Empty" if kind == "" else "%s, level %d%s" % [String(DB.WORKS[kind].name), int(s.lvl), "" if s.get("on", true) else " (paused)"])])
	var lot: Dictionary = G.lot_def(sel); var now: Dictionary = G.lot(sel); var use := String(now.get("kind", "")); var mine: bool = G.lot_owned(sel); var a := Desk.sheet(st, "note", Vector2(8, 148), Vector2(206, 149)); Desk.words(a, String(lot.name), Vector2(12, 7), 182, "Title", 18)
	if mine and use != "": _works(win, st, a, sel, now, use); return
	Desk.text(a, "On Mill Row. A workshop that makes one kind of item every day." if not mine else "You own this. Choose what it makes.", Vector2(12, 30), 182, "", 14, 3)
	if not mine:
		var why := G.lot_why(sel); Desk.put(a, UIKit.cost_row({"gold": int(lot.price)}), Vector2(12, 67)); Desk.text(a, why, Vector2(12, 86), 182, "Red", 13, 2)
		Desk.key(a, "Buy this building", func(): if G.buy_lot(sel): Sfx.play("reward", 0.7), Vector2(12, 119), Vector2(182, 23), "GoldButton", why)
	else:                                                               # what the shop is short of, to choose by
		Desk.text(a, "You can change it later, and it keeps its level.", Vector2(12, 45), 182, "Soft", 13, 2); Desk.rule(a, Vector2(12, 73), 182); Desk.words(a, "In stock now", Vector2(12, 75), 120, "Strong", 13); Desk.words(a, "room for %d" % G.item_cap(), Vector2(110, 76), 84, "Soft", 12, HORIZONTAL_ALIGNMENT_RIGHT); var q := 0
		for it in [["wood", G.count("wood")], ["stone", G.count("stone")], ["fiber", G.count("fiber")], ["paper", G.count("paper")], ["ink_c", mini(mini(G.count("ink_c"), G.count("ink_m")), mini(G.count("ink_y"), G.count("ink_k")))], ["essence", (G.state.get("packs", []) as Array).size()], ["booster", G.boosters().size()]]:
			var at := Vector2(12 + (q % 4) * 46, 92 + (q / 4) * 22); Desk.icon(a, String(it[0]), at, {"ink_c": "The ink you have least of.", "essence": "Essence put away in the shop.", "booster": "Packs waiting to sell."}.get(String(it[0]), String(DB.ITEMS[it[0]][0]) if DB.ITEMS.has(it[0]) else "")); Desk.words(a, str(int(it[1])), at + Vector2(18, 0), 27, "Strong" if int(it[1]) > 0 else "Red", 14); q += 1
	for i in DB.WORKS_ORDER.size():                                     # what it could be, with the first level's figures
		var k := String(DB.WORKS_ORDER[i]); var w: Dictionary = DB.WORKS[k]; var c := Desk.sheet(st, "note_kraft", Vector2(220 + i * 77, 148), Vector2(73, 149)); c.tooltip_text = String(w.desc); c.mouse_filter = Control.MOUSE_FILTER_STOP; Desk.paint(c, Vector2(20, 9), Vector2(34, 34), func(ci): ci.draw_style_box(UIKit.sunk_box(Color("1f150e"), UIKit.NIGHT, 2, 2), Rect2(0, 0, 34, 34)); ci.draw_texture(UIKit.smooth(DB.icon(String(WORKS_ICON[k])), 2), Vector2(1, 1)))
		Desk.text(c, String(w.name), Vector2(5, 45), 63, "Strong", 13, 2, HORIZONTAL_ALIGNMENT_CENTER); Desk.words(c, str(int(w.per[0])), Vector2(5, 71), 63, "", 16, HORIZONTAL_ALIGNMENT_CENTER); Desk.text(c, G.works_unit(k), Vector2(5, 86), 63, "Soft", 12, 2, HORIZONTAL_ALIGNMENT_CENTER); Desk.words(c, "Costs %s a day" % Coin.s(int(w.run[0])), Vector2(5, 109), 63, "Soft", 12, HORIZONTAL_ALIGNMENT_CENTER); var gated: bool = int(G.state.hall_level) < int(w.get("hall", 1))
		if mine and not gated: var why := G.works_why(k); Desk.key(c, "Set up  %s" % Coin.s(int(w.setup)), func(): if G.set_works(sel, k): Sfx.play("build"), Vector2(5, 125), Vector2(63, 18), "Small", why, "Costs %s gold to set up. %s" % [Coin.s(int(w.setup)), String(w.desc)])
		else: Desk.words(c, "Shop level %d" % int(w.hall) if gated else "Setup: %s" % Coin.s(int(w.setup)), Vector2(5, 125), 63, "Warn" if gated else "Soft", 12, HORIZONTAL_ALIGNMENT_CENTER)
static func _works(win, st: Control, a: Control, id: String, s: Dictionary, kind: String) -> void:
	## A workshop at work: what it sends each morning, what it costs, and how much more it could do.
	var w: Dictionary = DB.WORKS[kind]; var lvl := int(s.lvl); Desk.words(a, "%s, level %d of 5" % [String(w.name), lvl], Vector2(12, 29), 182, "Strong", 14); Desk.icon(a, String(WORKS_ICON[kind]), Vector2(12, 47)); Desk.words(a, "%d %s" % [int(w.per[lvl - 1]), G.works_unit(kind)], Vector2(32, 47), 162, "", 14); Desk.icon(a, "gold", Vector2(12, 64)); Desk.words(a, "%s gold per day to run" % Coin.s(int(w.run[lvl - 1])), Vector2(32, 64), 162, "", 14)
	Desk.text(a, G.works_note(id), Vector2(12, 83), 182, "Soft", 13, 3); Desk.key(a, "Resume" if not s.get("on", true) else "Pause", func(): G.lot(id)["on"] = not G.lot(id).get("on", true); G.changed.emit(), Vector2(12, 124), Vector2(66, 19), "Small")
	Desk.key(a, "Change use", func(): G.lot(id)["kind"] = ""; G.changed.emit(), Vector2(84, 124), Vector2(76, 19), "Small", "", "Empties the workshop. Setting it up again costs the setup fee, but it keeps its level.")
	var c := Desk.sheet(st, "note", Vector2(222, 148), Vector2(379, 149)); var y := 7.0
	if kind == "gather":                                               # 0.81.0: which region the crew works
		Desk.words(c, "Where the crew goes", Vector2(12, 7), 140, "Title", 16); var x := 12.0
		for i in 4:
			var nm := String(DB.REGION[i]).replace("The ", ""); var bw := maxf(60.0, Desk.key_wide(nm, "Pill")); var rb := UIKit.button(nm, func(): G.lot(id)["region"] = i; Sfx.play("ui_click", 0.7); G.changed.emit(), "Pill"); rb.toggle_mode = true; rb.set_pressed_no_signal(G.gather_region(id) == i); rb.disabled = not G.region_open(i); rb.tooltip_text = "" if G.region_open(i) else "Not available yet. Visit this zone first."; Desk.put(c, rb, Vector2(x, 26), Vector2(bw, 19)); x += bw + 4.0
		x = 12.0
		for g in DB.GATHER_REGION[G.gather_region(id)]: Desk.icon(c, String(g[0]), Vector2(x, 49), "%s: %s" % [String(DB.ITEMS[String(g[0])][0]), String(DB.ITEMS[String(g[0])][1])]); x += 22.0
		y = 68.0
	else:
		Desk.words(c, "What each level sends", Vector2(12, 7), 200, "Title", 16); Desk.words(c, "Zones it can work in: %d" % DB.BIOMES.filter(func(zb): return G.has_relic(zb)).size() if kind == "print" else ("Same quality as the cards used" if kind == "pack" else ""), Vector2(200, 9), 167, "Soft", 13, HORIZONTAL_ALIGNMENT_RIGHT); y = 30.0
	for q in 5:                                                         # the five levels side by side
		var on: bool = q + 1 == lvl; var b := Desk.box(c, UIKit.paper_box(Color("fddcb0") if on else UIKit.PAPER_HI, UIKit.LINE, 0, 0, UIKit.BRASS if on else Color(0, 0, 0, 0)), Vector2(12 + q * 72, y), Vector2(68, 50 if kind == "gather" else 78)); Desk.words(b, "Level %d" % (q + 1), Vector2(3, 2), 62, "Strong" if on else ("Soft" if q + 1 < lvl else ""), 13, HORIZONTAL_ALIGNMENT_CENTER); Desk.words(b, str(int(w.per[q])), Vector2(3, 14), 62, "Title" if q + 1 >= lvl else "Soft", 18, HORIZONTAL_ALIGNMENT_CENTER); Desk.words(b, "%s gold a day" % Coin.s(int(w.run[q])), Vector2(3, 34), 62, "Soft", 12, HORIZONTAL_ALIGNMENT_CENTER)
		if kind in ["paper", "ink"]: Desk.words(b, "%s quality" % String(DB.QUALITY[q + 1]), Vector2(3, 54), 62, "Soft", 12, HORIZONTAL_ALIGNMENT_CENTER)
		elif kind != "gather": Desk.icon(b, String(WORKS_ICON[kind]), Vector2(26, 54))
	if lvl < 5: var uc := G.lot_up_cost(id); Desk.key(c, "Upgrade to level %d" % (lvl + 1), func(): if G.upgrade_lot(id): Sfx.play("build"), Vector2(-12, 122), Vector2(130, 21), "GoldButton", "" if G.funds() >= Coin.q(uc) else "You need %s gold." % Coin.s(uc), "%d %s at level %d." % [int(w.per[lvl]), G.works_unit(kind), lvl + 1]); Desk.put(c, UIKit.cost_row({"gold": uc}), Vector2(12, 124))
	else: Desk.words(c, "Fully upgraded", Vector2(12, 125), 200, "Green", 14)

static func deliveries(win) -> void:
	## The crates at your door, what is in them, and what tomorrow brings.
	var st := Desk.page(win, "door"); _tabs(win, st); var cr: Array = G.crates(); var dh = G.dock_hand(); var i := 0
	for row in 4:                                                       # the stack: four below, then three, two and one
		for k in 4 - row:
			if i >= cr.size(): break
			var c: Dictionary = cr[i]; i += 1; var at := Vector2(119 + row * 22 + k * 44, 246 - row * 35); Desk.pic(st, Desk.tex("crate"), at); Desk.icon(st, "paper" if String(c.what) == "cards" else String(c.what), at + Vector2(14, 11), "%s, from %s" % [G.crate_words(c), String(c.from)])
	if cr.size() > 10: Desk.words(st, "+%d more" % (cr.size() - 10), Vector2(228, 150), 70, "LightStrong", 15)
	if dh != null: var a := AtlasTexture.new(); var actor := "actors/villager_" + String(DB.VILLAGERS[int(dh.look) % DB.VILLAGERS.size()]); a.atlas = DB.t(actor); a.region = Rect2(0, 0, 32, 40); var r := Desk.pic(st, a, Vector2(82, 244)); Looks.vary(r, actor, float(dh.hue))
	var s := Desk.sheet(st, "note", Vector2(320, 28), Vector2(281, 132)); Desk.words(s, "%d crate%s at the door" % [cr.size(), "" if cr.size() == 1 else "s"] if not cr.is_empty() else "No crates waiting", Vector2(12, 7), 200, "Title", 17)
	if cr.is_empty(): Desk.text(s, "Crates come to your door each morning. Carry them in, or put someone on Deliveries.", Vector2(12, 28), 256, "", 14, 2); _way(s)
	else:
		var list := Control.new(); list.mouse_filter = Control.MOUSE_FILTER_PASS; list.custom_minimum_size = Vector2(254, cr.size() * 18.0); var ly := 0.0
		for q in cr: var fits := G.crate_fits(q); Desk.icon(list, "paper" if String(q.what) == "cards" else String(q.what), Vector2(0, ly)); Desk.words(list, G.crate_words(q), Vector2(20, ly), 116, "" if fits else "Warn", 14); Desk.words(list, String(q.from) if fits else "No room in stock", Vector2(138, ly), 112, "Soft" if fits else "Warn", 13, HORIZONTAL_ALIGNMENT_RIGHT); ly += 18.0
		Desk.scroll(s, list, Vector2(12, 30), Vector2(262, 76))
	Desk.words(s, ("%s is on Deliveries and carries them in." % String(dh.name)) if dh != null else ("Carry them to the door yourself." if not cr.is_empty() else ""), Vector2(12, 110), 256, "Green" if dh != null else "Soft", 13)
	var t := Desk.sheet(st, "note_kraft", Vector2(320, 166), Vector2(281, 131)); Desk.words(t, "Tomorrow morning", Vector2(14, 8), 160, "Title", 16); Desk.words(t, "stock holds %d of each" % G.item_cap(), Vector2(150, 11), 117, "Soft", 13, HORIZONTAL_ALIGNMENT_RIGHT); var y := 30.0; var any := false
	for l in DB.LOTS:
		var id := String(l.id); if not G.lot_owned(id): continue
		var q: Dictionary = G.lot(id); var kind := String(q.get("kind", "")); any = true
		if y > 104.0: break
		if kind != "": Desk.icon(t, String(WORKS_ICON[kind]), Vector2(14, y))
		Desk.words(t, String(l.name), Vector2(34, y), 104, "", 14); Desk.words(t, "not set up yet" if kind == "" else ("paused" if not q.get("on", true) else "%d %s" % [int(DB.WORKS[kind].per[int(q.lvl) - 1]), G.works_unit(kind).trim_suffix(" per day")]), Vector2(138, y), 129, "Warn" if kind == "" or not q.get("on", true) else "Green", 13, HORIZONTAL_ALIGNMENT_RIGHT); y += 17.0
	if not any: Desk.text(t, "Nothing is on the way. What your buildings on Mill Row make comes here every morning.", Vector2(14, 32), 252, "", 14, 3); Desk.key(t, "See the buildings", func(): OpsWindow.tab = "Properties"; win.rebuild(), Vector2(14, 94), Vector2(112, 21), "Small")

static func _way(s: Control) -> void:
	## How a delivery goes, for a shop that has had none: the workshop, the crate at the door, the shelves.
	var k := 0
	for q in [[DB.building_tex("works_paper_tannery"), "A workshop makes it"], [Desk.tex("crate"), "It waits at your door"], [DB.fixture_tex("storehouse"), "It goes in the stock"]]:
		var at := Vector2(12 + k * 90, 62); var t: Texture2D = q[0]; var f := minf(1.0, minf(72.0 / t.get_width(), 42.0 / t.get_height())); var ts := (t.get_size() * f).round(); Desk.box(s, UIKit.sunk_box(Color("1f150e"), UIKit.NIGHT, 2, 2), at, Vector2(76, 46))
		var r := TextureRect.new(); r.texture = t; r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; r.stretch_mode = TextureRect.STRETCH_SCALE; r.mouse_filter = Control.MOUSE_FILTER_IGNORE; r.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST if f >= 1.0 else CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS; Desk.put(s, r, at + ((Vector2(76, 46) - ts) / 2.0).round(), ts)
		Desk.words(s, String(q[1]), at + Vector2(-4, 47), 84, "Soft", 12, HORIZONTAL_ALIGNMENT_CENTER); k += 1
		if k < 3: DeskBack.arrow(s, at + Vector2(77, 17))
static func contracts(win) -> void:
	## The three distributors: what each buys, how far this week's order is, and what you could send now.
	var st := Desk.page(win, "contracts"); _tabs(win, st); var left_days: int = 7 - ((int(G.state.day) - 1) % 7); var i := 0
	for d in DB.DISTRIBUTORS:
		var id := String(d.id); var o: Dictionary = G.order(id); var why := G.dist_why(id); var open := why == ""; var s := Desk.sheet(st, "note", Vector2(12 + i * 198, 34), Vector2(190, 258), ["red", "blue", "gold"][i]); var n := int(o.n); var sent := int(o.sent); var can: int = G.can_ship(id); i += 1
		Desk.words(s, String(d.name), Vector2(12, 10), 166, "Title", 17); Desk.text(s, "Buys %s at %d%% of shop price" % [G.dist_wants(id), int(float(d.pay) * 100.0)], Vector2(12, 31), 166, "Soft", 13, 2); Desk.rule(s, Vector2(12, 60), 166)
		Desk.words(s, "This week: %d of %d" % [sent, n] if open else "First order: %d" % n, Vector2(12, 64), 120, "Strong", 14); Desk.words(s, "%d day%s left" % [left_days, "" if left_days == 1 else "s"] if open else "", Vector2(110, 65), 68, "Soft", 13, HORIZONTAL_ALIGNMENT_RIGHT); var pool: Array = G._ship_pool(id) if open else []; var cols := 7; var most := cols * 3
		for k in mini(most, n):                                          # the order as places for cards: sent, ready to go, still wanted
			var at := Vector2(12 + (k % cols) * 24, 84 + (k / cols) * 31)
			if k == most - 1 and n > most: Desk.words(s, "+%d" % (n - most + 1), at + Vector2(-1, 6), 24, "Soft", 13, HORIZONTAL_ALIGNMENT_CENTER); continue
			Desk.paint(s, at, Vector2(22, 29), func(ci):
				if k < sent: ci.draw_rect(Rect2(0, 0, 22, 29), UIKit.NIGHT); ci.draw_rect(Rect2(1, 1, 20, 27), Color("9cc48a")); ci.draw_texture(DB.icon("check"), Vector2(3, 6)); return
				var c = pool[k - sent] if k - sent < pool.size() else null
				if c is Dictionary and (c.has("sp") or c.has("spell")): Desk.crop(ci, c, Rect2(0, 0, 22, 29)); return      # (a booster pack is one too, since 1.26.0)
				ci.draw_rect(Rect2(0, 0, 22, 29), UIKit.NIGHT if c != null else UIKit.LINE); ci.draw_rect(Rect2(1, 1, 20, 27), Color("7a4aa0") if c != null else UIKit.PAPER_LO)
				if c != null: ci.draw_texture(DB.icon("booster"), Vector2(3, 6))
				else: ci.draw_rect(Rect2(3, 3, 16, 23), UIKit.LINE, false, 1.0))
		if not open: Desk.paint(s, Vector2(8, 82), Vector2(174, 96), func(ci): ci.draw_rect(Rect2(0, 0, 174, 96), Color(0.95, 0.9, 0.8, 0.62))); Desk.icon(s, "lock", Vector2(87, 98)); Desk.text(s, why, Vector2(12, 118), 166, "Red", 14, 2, HORIZONTAL_ALIGNMENT_CENTER)
		Desk.rule(s, Vector2(12, 181), 166); Desk.words(s, "Standing", Vector2(12, 185), 56, "Soft", 13); var pp := UIKit.pips(int(G.ops().standing.get(id, 0)), 5, "Standing goes up with each order you fill, and so does the size of the next order."); Desk.put(s, pp, Vector2(70, 188))
		Desk.words(s, "%s gold so far" % Coin.s(int(o.paid)) if open else ("packs a week" if String(d.wants) == "pack" else "cards a week"), Vector2(90, 185), 88, "Soft", 13, HORIZONTAL_ALIGNMENT_RIGHT)
		if not open:                                                    # how its orders grow, standing by standing
			var here := int(G.ops().standing.get(id, 0)); var top := float(G.order_size(id, 5))
			Desk.paint(s, Vector2(12, 203), Vector2(166, 46), func(ci):
				for q in 6:
					var v := G.order_size(id, q); var h := roundf(4.0 + 26.0 * v / top); var col: Color = UIKit.BRASS if q == here else Color("d3bd8d"); ci.draw_rect(Rect2(q * 28, 46 - h, 25, h), col); ci.draw_rect(Rect2(q * 28, 46 - h, 25, 1), col.lightened(0.3)); ci.draw_rect(Rect2(q * 28 + 24, 46 - h, 1, h), col.darkened(0.2))
					Desk.draw_words(ci, str(v), Vector2(q * 28, 46 - h - 15), 25, 13, UIKit.INK if q == here else UIKit.INK_SOFT, HORIZONTAL_ALIGNMENT_CENTER, q == here), "How many it orders in a week, by your standing with it.")
			continue
		if sent >= n: Desk.text(s, "Filled. There will be a bigger order next week.", Vector2(12, 206), 166, "Green", 14, 3); continue
		Desk.text(s, "You can send %d now" % can if can > 0 else "You have no spare %s" % G.dist_wants(id), Vector2(12, 202), 166, "Green" if can > 0 else "Warn", 13, 2)
		Desk.key(s, "Ship %d" % can, func():
			var got := G.ship(id)
			if got > 0: Sfx.play("coin"); G.toast.emit("Shipped to %s for %s gold." % [String(d.name), Coin.s(got)], "house"), Vector2(12, 230), Vector2(166, 22), "GoldButton", "" if can > 0 else "You have nothing spare that they want.", "Sends your cheapest spare ones, never your last copy.")
