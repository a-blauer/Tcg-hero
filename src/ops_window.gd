class_name OpsWindow
extends GameWindow
## Operations: the buildings you own around the city and what each makes for the shop, the crates that arrive from them, and
## the standing orders of the distributors who buy in bulk.

static var tab := "Properties"
var lot_pick := ""

func _init(h) -> void:
	hud = h; frame("Shop", 604, 332); rebuild()
func _header(head: HBoxContainer) -> void: ShopNav.add(head, hud, "Operations")      # 0.77.0: the same tabs as the rest of the shop

func refresh() -> void:
	sub_label.text = ""; ShopNav.sync(title_label.get_parent(), "Operations")
	var pills := UIKit.hbox(3); body.add_child(pills)
	for t in ["Properties", "Deliveries", "Contracts", "Grand Hall"]:
		var n := G.crates().size() if t == "Deliveries" else 0
		var bt := UIKit.button(t if n == 0 else "%s (%d)" % [t, n], func(): tab = t; rebuild(), "Pill"); bt.toggle_mode = true; bt.set_pressed_no_signal(t == tab); pills.add_child(bt)
	pills.add_child(UIKit.spacer()); pills.add_child(UIKit.label("Running costs: %s gold a day" % Coin.s(G.ops_running()), "Soft"))
	match tab:
		"Properties": _properties()
		"Deliveries": _deliveries()
		"Contracts": _contracts()
		"Grand Hall": _grand()

# ---------------------------------------------------------------- properties
func _properties() -> void:
	var cols := columns([190, 0]); var left: VBoxContainer = cols[0]; var right: VBoxContainer = cols[1]
	if lot_pick == "": lot_pick = String(DB.LOTS[0].id)
	left.add_child(UIKit.section("Buildings in the city"))
	for lot in DB.LOTS:
		var id := String(lot.id); var own: bool = G.lot_owned(id); var st: Dictionary = G.lot(id)
		var b := Button.new(); b.theme_type_variation = "Slot"; b.toggle_mode = true; b.button_pressed = id == lot_pick; b.focus_mode = Control.FOCUS_NONE; b.custom_minimum_size = Vector2(0, 34); b.pressed.connect(func(): lot_pick = id; rebuild())
		var v := UIKit.vbox(-3); v.set_anchors_preset(Control.PRESET_FULL_RECT); v.offset_left = 8; v.offset_top = 2; v.mouse_filter = Control.MOUSE_FILTER_IGNORE; v.alignment = BoxContainer.ALIGNMENT_CENTER; b.add_child(v)
		v.add_child(UIKit.label(String(lot.name), "Strong"))
		var line := "For sale: %s gold" % Coin.s(int(lot.price))
		if own: line = "Empty" if String(st.get("kind", "")) == "" else "%s, level %d%s" % [String(DB.WORKS[st.kind].name), int(st.lvl), "" if st.get("on", true) else " (paused)"]
		v.add_child(UIKit.label(line, "Caption")); left.add_child(b)
	var lot: Dictionary = G.lot_def(lot_pick); var st: Dictionary = G.lot(lot_pick)
	var hp := UIKit.hero(8); right.add_child(hp[0]); var tv := UIKit.vbox(-2); tv.size_flags_horizontal = Control.SIZE_EXPAND_FILL; hp[1].add_child(tv)
	tv.add_child(UIKit.label(String(lot.name), "LightTitle"))
	if not G.lot_owned(lot_pick):
		tv.add_child(UIKit.note("On Mill Row. A workshop that makes one thing a day.", "CaptionLight"))
		var why := G.lot_why(lot_pick); right.add_child(UIKit.cost_row({"gold": int(lot.price)}))
		if why != "": right.add_child(UIKit.label(why, "Red", true))
		var bb := UIKit.button("Buy this building", func(): if G.buy_lot(lot_pick): Sfx.play("reward", 0.7), "Primary"); bb.disabled = why != ""; bb.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN; right.add_child(bb); return
	var kind := String(st.get("kind", ""))
	if kind == "":
		tv.add_child(UIKit.note("Yours. Choose what it makes.", "CaptionLight"))
		for k in DB.WORKS_ORDER:
			var w: Dictionary = DB.WORKS[k]; var row := UIKit.hbox(6); right.add_child(row)
			var info := UIKit.vbox(-3); info.size_flags_horizontal = Control.SIZE_EXPAND_FILL; row.add_child(info); info.add_child(UIKit.label(String(w.name), "Strong")); var ds := UIKit.label(String(w.desc), "Caption"); ds.size = Vector2(180, 0); ds.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; ds.custom_minimum_size.x = 60; info.add_child(ds)
			var gated: bool = int(G.state.hall_level) < int(w.get("hall", 1)); var sb := UIKit.button(("Shop level %d" % int(w.hall)) if gated else ("Set up  %s" % Coin.s(int(w.setup))), func(): if G.set_works(lot_pick, k): Sfx.play("build"), "Small"); sb.icon = null if gated else DB.icon("gold"); sb.disabled = G.works_why(k) != ""; sb.tooltip_text = G.works_why(k); row.add_child(sb)
		return
	var w: Dictionary = DB.WORKS[kind]; var lvl := int(st.lvl)
	tv.add_child(UIKit.note("%s, level %d of 5. %s" % [String(w.name), lvl, String(w.desc)], "CaptionLight"))
	hp[1].add_child(UIKit.stat(str(int(w.per[lvl - 1])), G.works_unit(kind), "BigLight", "CaptionLight")); hp[1].add_child(UIKit.stat(Coin.s(int(w.run[lvl - 1])), "gold a day", "BigLight", "CaptionLight"))
	if kind == "gather":                                               # 0.81.0: which region the crew works
		var rg := UIKit.hbox(3); right.add_child(UIKit.section("Where the crew goes")); right.add_child(rg)
		for i in 4:
			var nm := String(DB.REGION[i]).replace("The ", ""); var rb := UIKit.button(nm, func(): G.lot(lot_pick)["region"] = i; Sfx.play("ui_click", 0.7); G.changed.emit(), "Pill")
			rb.toggle_mode = true; rb.set_pressed_no_signal(G.gather_region(lot_pick) == i); rb.disabled = not G.region_open(i); rb.tooltip_text = "" if G.region_open(i) else "Not open yet: give its map to a blimp pilot."; rg.add_child(rb)
		var gl := HFlowContainer.new(); gl.add_theme_constant_override("h_separation", 8); right.add_child(gl)
		for g in DB.GATHER_REGION[G.gather_region(lot_pick)]: var ib := UIKit.icon_label(String(g[0]), String(DB.ITEMS[String(g[0])][0])); ib.tooltip_text = String(DB.ITEMS[String(g[0])][1]); gl.add_child(ib)
	elif kind == "print": right.add_child(UIKit.kv("Rarity", "rolled like any drop"))
	else: right.add_child(UIKit.kv("Quality", String(DB.QUALITY[lvl]) if kind != "pack" else "as the cards sealed"))
	if kind == "print": right.add_child(UIKit.kv("Zones it can work", str(DB.BIOMES.filter(func(zb): return G.has_relic(zb)).size())))
	right.add_child(UIKit.label(G.works_note(lot_pick), "Caption", true))
	var gap := UIKit.spacer(); gap.size_flags_vertical = Control.SIZE_EXPAND_FILL; right.add_child(gap)
	var brow := UIKit.hbox(6); right.add_child(brow)
	if lvl < 5:
		var uc := G.lot_up_cost(lot_pick); brow.add_child(UIKit.cost_row({"gold": uc}))
		var ub := UIKit.button("Upgrade to level %d" % (lvl + 1), func(): if G.upgrade_lot(lot_pick): Sfx.play("build"), "GoldButton"); ub.disabled = G.funds() < Coin.q(uc); ub.tooltip_text = ("Brings %d essence a day." % int(w.per[lvl])) if kind == "print" else ("Brings in %d things a day." % int(w.per[lvl])) if kind == "gather" else ("Makes %d %s at %s quality." % [int(w.per[lvl]), G.works_unit(kind), String(DB.QUALITY[lvl + 1]).to_lower()]); brow.add_child(ub)
	else: brow.add_child(UIKit.label("Fully upgraded", "Soft"))
	brow.add_child(UIKit.spacer())
	brow.add_child(UIKit.button("Resume" if not st.get("on", true) else "Pause", func(): G.lot(lot_pick)["on"] = not G.lot(lot_pick).get("on", true); G.changed.emit(), "Small"))
	var cb := UIKit.button("Change use", func(): G.lot(lot_pick)["kind"] = ""; G.changed.emit(), "Small"); cb.tooltip_text = "Clears the workshop out. Setting it up again costs the setup fee; its level is kept."; brow.add_child(cb)

# ---------------------------------------------------------------- deliveries
func _deliveries() -> void:
	var cr: Array = G.crates()
	var hp := UIKit.hero(10); body.add_child(hp[0])
	hp[1].add_child(UIKit.stat(str(cr.size()), "crates waiting", "BigLight", "CaptionLight")); hp[1].add_child(UIKit.stat(str(G.item_cap()), "room for each material", "BigLight", "CaptionLight"))
	var dh = G.dock_hand()
	var about := UIKit.note("Crates arrive each morning outside your door. %s" % (("%s is on Deliveries and carries them in." % String(dh.name)) if dh != null else "Pick one up at the stack and take it to the door, or assign someone to Deliveries on the Staff screen."), "CaptionLight"); about.size_flags_horizontal = Control.SIZE_EXPAND_FILL; hp[1].add_child(about)
	if cr.is_empty(): body.add_child(UIKit.note("No crates waiting. %s" % ("Buy a building on the Properties page." if G.lots_owned() == 0 else "The next delivery comes tomorrow morning."))); return
	var list := UIKit.vbox(2)
	for c in cr:
		var row := UIKit.hbox(6); var what := String(c.what)
		if what == "cards": row.add_child(UIKit.icon_label("paper", "%d printed cards" % (c.cards as Array).size()))
		elif DB.Q_ITEMS.has(what): row.add_child(UIKit.icon_label(what, "%d %s, %s" % [int(c.n), String(DB.ITEMS[what][0]).to_lower(), String(DB.QUALITY[clampi(int(c.q), 1, 5)]).to_lower()]))
		else: row.add_child(UIKit.icon_label(what, "%d %s" % [int(c.n), String(DB.ITEMS[what][0]).to_lower()]))      # raw materials have no quality
		row.add_child(UIKit.spacer()); row.add_child(UIKit.label("from %s" % String(c.from), "Caption")); list.add_child(row)
	body.add_child(UIKit.fill(list))

# ---------------------------------------------------------------- contracts
func _contracts() -> void:
	var left_days: int = 7 - ((int(G.state.day) - 1) % 7)
	body.add_child(UIKit.label("Bulk orders at a lower price. %d day%s left this week." % [left_days, "" if left_days == 1 else "s"], "Soft", true))
	var row := UIKit.hbox(6); row.size_flags_vertical = Control.SIZE_EXPAND_FILL; body.add_child(row)
	for d in DB.DISTRIBUTORS:
		var id := String(d.id); var o: Dictionary = G.order(id); var open := G.dist_why(id) == ""
		var pc := PanelContainer.new(); pc.theme_type_variation = "CardOn" if (open and int(o.sent) < int(o.n)) else "Card"; pc.size_flags_horizontal = Control.SIZE_EXPAND_FILL; row.add_child(pc)
		var col := UIKit.vbox(2); pc.add_child(col)
		col.add_child(UIKit.label(String(d.name), "Title")); col.add_child(UIKit.label("Buys %s at %d%% of shop price" % [G.dist_wants(id), int(float(d.pay) * 100.0)], "Caption", true))
		if not open: col.add_child(UIKit.label(G.dist_why(id), "Red", true)); continue
		col.add_child(UIKit.pips(int(G.ops().standing.get(id, 0)), 5, "Standing: each filled order raises it, and with it the size of the next order."))
		var m := UIKit.bar("bar_prog", 150, 8); m.max_value = float(o.n); m.value = float(o.sent); col.add_child(m)
		col.add_child(UIKit.label("%d of %d sent  ·  %s gold so far" % [int(o.sent), int(o.n), Coin.s(int(o.paid))], "Soft"))
		var gap := UIKit.spacer(); gap.size_flags_vertical = Control.SIZE_EXPAND_FILL; col.add_child(gap)
		var can: int = G.can_ship(id)
		if int(o.sent) >= int(o.n): col.add_child(UIKit.label("Filled. A bigger one next week.", "Green", true))
		else:
			col.add_child(UIKit.label("You can send %d now" % can if can > 0 else "Nothing to send: needs spare %s" % G.dist_wants(id), "Caption", true))
			var sb := UIKit.button("Ship %d" % can, func():
				var got := G.ship(id)
				if got > 0: Sfx.play("coin"); G.toast.emit("Shipped to %s for %s gold." % [String(d.name), Coin.s(got)], "house"), "Primary" if can > 0 else "Small"); sb.disabled = can <= 0; col.add_child(sb)

# ---------------------------------------------------------------- the Grand Card Hall
func _grand() -> void:
	## The end game: one landmark, ten stages, each a fortune and each giving the shop something for good.
	var stage := G.hall_stage(); var cols := columns([150, 0]); var left: VBoxContainer = cols[0]; var right: VBoxContainer = cols[1]
	var hp := PanelContainer.new(); hp.theme_type_variation = "Hero"; left.add_child(hp); var pic := TextureRect.new(); pic.texture = DB.t("world/grand_hall_%d" % G.hall_look()); pic.stretch_mode = TextureRect.STRETCH_KEEP_CENTERED; pic.custom_minimum_size = Vector2(132, 144); pic.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST; hp.add_child(pic)
	left.add_child(UIKit.kv("Stage", "%d of %d" % [stage, DB.GRAND_HALL.size()], "Strong")); left.add_child(UIKit.kv("Spent so far", "%s gold" % _money(G.hall_spent())))
	left.add_child(UIKit.label("High Street, south of the square.", "Caption", true))
	if stage < DB.GRAND_HALL.size():
		var nx: Dictionary = G.hall_next(); var why := G.hall_why()
		right.add_child(UIKit.section("Next: %s" % String(nx.name), UIKit.label("stage %d" % (stage + 1), "Soft")))
		right.add_child(UIKit.label(String(nx.gives), "", true))
		var crow := UIKit.hbox(6); right.add_child(crow); crow.add_child(UIKit.cost_row(nx.cost)); crow.add_child(UIKit.spacer())
		var bb := UIKit.button("Build it", func(): if G.build_hall(): Sfx.play("level_up"); G.toast.emit("The Grand Card Hall: %s is built." % String(nx.name), "star"), "Primary"); bb.disabled = why != ""; crow.add_child(bb)
		if why != "" and not why.begins_with("Not enough"): right.add_child(UIKit.label(why, "Red", true))
	else:
		right.add_child(UIKit.section("The Grand Card Hall is finished")); right.add_child(UIKit.label("%s stands over its door. Everything it gives is yours for good." % String(G.state.town_name), "", true))
	right.add_child(UIKit.section("The ten stages"))
	var list := UIKit.vbox(1)
	for i in DB.GRAND_HALL.size():
		var st: Dictionary = DB.GRAND_HALL[i]; var row := UIKit.hbox(4); var ic := UIKit.icon_rect("check" if i < stage else "star"); ic.modulate.a = 1.0 if i <= stage else 0.3; ic.size_flags_vertical = Control.SIZE_SHRINK_BEGIN; row.add_child(ic)
		var tv := UIKit.vbox(-3); tv.size_flags_horizontal = Control.SIZE_EXPAND_FILL; row.add_child(tv)
		tv.add_child(UIKit.label("%d. %s%s" % [i + 1, String(st.name), "" if i < stage else "  ·  %s gold" % _money(int(st.cost.gold))], "Strong" if i <= stage else "Soft")); var gl := UIKit.label(String(st.gives), "Caption", true); tv.add_child(gl); list.add_child(row)
	right.add_child(UIKit.fill(list, 60))

static func _money(n: int) -> String:
	var t := str(Coin.q(n) / 10); var out := ""      # whole gold (Coin)
	while t.length() > 3: out = "," + t.substr(t.length() - 3) + out; t = t.substr(0, t.length() - 3)
	return t + out

