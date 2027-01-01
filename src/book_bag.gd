class_name BookBag
## 1.7.0: the Bag page: your pack open on its blanket, a pocket for each thing you carry, and a tag tied to the one you picked that says
## what it is and what it is for. Weapons and armor are in here with everything else, and are equipped from here. Turned to the shop's stock
## it is the big crate in the back room.

const GROUPS := [["From under the shop", ["old_card", "dig_keg", "dig_digger", "dig_drill", "dig_helper", "seed_fiber", "seed_woad", "seed_berries", "seed_marigold", "seed_wood", "seed_wheat", "seed_madder", "seed_silkweed", "seed_saffron", "seed_pumpkin", "seed_glowcap", "seed_barley", "seed_coconut", "seed_lotus", "seed_pear", "seed_chili", "seed_yam", "seed_starfruit", "seed_frostberry"]], ["Materials", ["wood", "stone", "fiber", "resin", "flint", "salt", "crystal", "meat", "feather", "shell", "gel", "dust", "scale"]], ["Ore, hide and thread", ["ore", "coal", "mithril_ore", "adamant_ore", "hide", "scalehide", "drakehide", "frostpelt", "silkweed", "sunthread", "starthread"]], ["Pigments", ["woad", "azurite", "lapis", "berries", "madder", "carmine", "marigold", "sulphur", "saffron", "soot", "jet"]], ["Bars, leather and cloth", ["ingot", "steel", "mithril", "adamant", "leather", "scaleleather", "drakeleather", "frostleather", "cloth", "silk", "sunweave", "starweave"]], ["Crops", ["wheat", "mushroom", "pumpkin", "coconut", "lotus", "glowcap", "barley", "pear", "chili", "yam", "starfruit", "frostberry"]], ["Meals", ["food", "dish1", "dish2", "dish3", "dish4"]], ["Crafted items", ["paper", "ink_c", "ink_m", "ink_y", "ink_k", "potion"]], ["Shop goods", ["sleeves", "binder", "playmat"]], ["Rare finds", ["gilt_leaf", "prism_glass", "moonsilver", "starglass"]]]

static func build(win) -> void:
	var stock_v: bool = win.bag_view == "stock"; var in_shop: bool = win.hud.world != null and win.hud.world.in_shop(); var st: Control = win.stage("crate" if stock_v else "pack"); var x := 128.0 if not stock_v else 30.0
	for vw in [["bag", "Carrying"], ["stock", "Shop stock"]]:
		var vb := UIKit.button(String(vw[1]), func(): win.bag_view = String(vw[0]); win.rebuild(), "Pill"); vb.toggle_mode = true; vb.set_pressed_no_signal(win.bag_view == String(vw[0])); win.put(vb, Vector2(x, 32 if not stock_v else 27), Vector2(82, 18)); x += 86.0
	var gear_c: Array = G.gear_carried(); var gear_s: Array = G.gear_stored()
	var list: VBoxContainer = win.column(Vector2(24, 82), Vector2(376, 214), 4) if not stock_v else win.column(Vector2(28, 54), Vector2(368, 266), 4)
	if not stock_v: _carried(win, list, gear_c)
	else: _stock(win, list, gear_s)
	if GearUI.is_gear(win.bag_sel) and ((not stock_v and gear_c.has(win.bag_sel)) or (stock_v and gear_s.has(win.bag_sel))): GearUI.detail(win, win.column(Vector2(434, 62), Vector2(188, 282), 3), win.bag_sel); return
	_tag(win, stock_v, in_shop)

static func _head(words: String, right := "") -> HBoxContainer:
	var h := UIKit.hbox(5); var l := UIKit.label(words, "LightStrong"); h.add_child(l); var r := ColorRect.new(); r.color = Color("7c5438"); r.custom_minimum_size = Vector2(8, 1); r.size_flags_horizontal = Control.SIZE_EXPAND_FILL; r.size_flags_vertical = Control.SIZE_SHRINK_CENTER; r.mouse_filter = Control.MOUSE_FILTER_IGNORE; h.add_child(r)
	if right != "": h.add_child(UIKit.label(right, "Dim"))
	return h

static func _grid(cols := 8) -> GridContainer:
	var g := GridContainer.new(); g.columns = cols; g.add_theme_constant_override("h_separation", 4); g.add_theme_constant_override("v_separation", 4); return g

static func item(win, id: String, n: int, tip: String) -> Button:
	## One pocket with a thing in it.
	var b := Button.new(); b.theme_type_variation = "Pocket"; b.custom_minimum_size = Vector2(42, 40); b.focus_mode = Control.FOCUS_NONE; b.toggle_mode = true; b.set_pressed_no_signal(id == win.bag_sel); b.tooltip_text = tip
	b.pressed.connect(func(): win.bag_sel = id; Sfx.play("ui_click", 0.7); win.rebuild()); UIKit.juice(b)
	var ic := TextureRect.new(); ic.texture = MenuWindow.slot_icon(id); ic.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST; ic.stretch_mode = TextureRect.STRETCH_KEEP_CENTERED; ic.size = Vector2(24, 24); ic.position = Vector2(8, 5); ic.mouse_filter = Control.MOUSE_FILTER_IGNORE; b.add_child(ic)
	if n == 0: ic.modulate = Color(1, 1, 1, 0.25)
	var cl := UIKit.label(str(n), "LightStrong" if n > 0 else "Dim"); cl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT; cl.add_theme_constant_override("outline_size", 4); cl.add_theme_color_override("font_outline_color", UIKit.NIGHT); cl.mouse_filter = Control.MOUSE_FILTER_IGNORE; b.add_child(cl); cl.position = Vector2(2, 21); cl.size = Vector2(36, 16)
	return b

static func named(win, id: String, n: int, tip: String) -> Button:
	## 1.9.0: one kind of goods in the crate, with its name.
	var b := item(win, id, n, tip); b.custom_minimum_size = Vector2(119, 30); b.get_child(0).position = Vector2(4, 2)
	var c: Label = b.get_child(1); c.position = Vector2(76, 14); c.size = Vector2(38, 15); c.add_theme_font_size_override("font_size", 13)
	var l := UIKit.label(String(DB.ITEMS[id][0]), "LightStrong" if n > 0 else "Dim"); l.mouse_filter = Control.MOUSE_FILTER_IGNORE; l.clip_text = true; b.add_child(l); l.position = Vector2(32, 0); l.size = Vector2(83, 16)
	l.add_theme_font_size_override("font_size", CardView.fit(l.get_theme_font("font"), l.text, 82.0, [14, 13, 12, 11, 10, 9])); return b

static func _gear(win, gid: String) -> Button:
	var gt := GearUI.tile(GearUI.info(gid), gid == win.bag_sel, func(): win.bag_sel = gid; Sfx.play("ui_click", 0.7); win.rebuild(), 40, "Pocket"); gt.custom_minimum_size = Vector2(42, 40); gt.name = "Gear_" + gid.replace(":", "-"); return gt

static func _carried(win, list: VBoxContainer, gear: Array) -> void:
	var stacks: Array = G.bag_list(); var free: int = maxi(0, G.bag_slots() - G.slots_used())
	list.add_child(_head("Weapons and armor", "Click one to equip it" if not gear.is_empty() else "")); var gg := _grid(); list.add_child(gg)
	for gid in gear: gg.add_child(_gear(win, String(gid)))
	if gear.is_empty(): var no := UIKit.label("You have no spare gear. What you are wearing is on the Hero page.", "Dim"); list.add_child(no); gg.queue_free()
	list.add_child(_head("Everything else", "%d of %d slots used" % [G.slots_used(), G.bag_slots()])); var sg := _grid(); list.add_child(sg)
	for s in stacks: sg.add_child(item(win, String(s.id), int(s.n), "%s x%d" % [String(DB.ITEMS[s.id][0]), int(s.n)]))
	for k in [3, 2, 1]: if Foil.held(k) > 0: sg.add_child(item(win, Foil.item(k), Foil.held(k), "%s x%d" % [Foil.name_of(k), Foil.held(k)]))      # booster packs you have not opened: they take no room
	for i in free: var e := Button.new(); e.theme_type_variation = "Pocket"; e.disabled = true; e.focus_mode = Control.FOCUS_NONE; e.custom_minimum_size = Vector2(42, 40); e.tooltip_text = "Empty slot"; e.modulate = Color(1, 1, 1, 0.5); sg.add_child(e)
	if not gear.has(win.bag_sel) and not stacks.any(func(q): return String(q.id) == win.bag_sel) and not (String(win.bag_sel).begins_with("pack_") and Foil.held(int(String(win.bag_sel).right(1))) > 0): win.bag_sel = String(stacks[0].id) if not stacks.is_empty() else (String(gear[0]) if not gear.is_empty() else win.bag_sel)
	var purse := UIKit.icon_label("gold", "You are carrying %s gold" % Coin.s(G.purse()), "LightStrong"); purse.tooltip_text = "Gold you are carrying"; purse.mouse_filter = Control.MOUSE_FILTER_STOP; win.put(purse, Vector2(26, 321), Vector2(172, 18))
	var pn: int = G.bag().packs.size(); var es := UIKit.icon_label("essence", "%d of %d essence" % [pn, G.essence_cap()], "LightStrong"); es.tooltip_text = "Essence goes in its own pouch. See the Essence page."; es.mouse_filter = Control.MOUSE_FILTER_STOP; win.put(es, Vector2(224, 321), Vector2(172, 18))

static func _stock(win, list: VBoxContainer, gear: Array) -> void:
	if not gear.is_empty():
		list.add_child(_head("Weapons and armor", "%d stored" % gear.size())); var gg := _grid(); list.add_child(gg)
		for gid in gear: gg.add_child(_gear(win, String(gid)))
	for grp in GROUPS:
		list.add_child(_head(String(grp[0]))); var g := _grid(3); list.add_child(g)
		for id in grp[1]:
			if DB.ITEMS.has(id):
				var pk := named(win, String(id), G.count(id), String(DB.ITEMS[id][0]) + ("" if G.kept(id) <= 0 else "\nStaff: %s" % G.kept_words(id).to_lower())); g.add_child(pk)
				if G.kept(id) > 0: var lk := TextureRect.new(); lk.texture = DB.icon("lock"); lk.position = Vector2(1, 1); lk.size = Vector2(16, 16); lk.mouse_filter = Control.MOUSE_FILTER_IGNORE; pk.add_child(lk)

static func _tag(win, stock_v: bool, in_shop: bool) -> void:
	## The tag: the thing you picked.
	var id: String = win.bag_sel if DB.ITEMS.has(win.bag_sel) else "wood"; var have: int = G.count(id) if stock_v else G.carried(id); var cap: int = G.item_cap() if stock_v else have + G.bag_room(id)
	var plate := PanelContainer.new(); plate.theme_type_variation = "Inset"; win.put(plate, Vector2(434, 58), Vector2(40, 40)); var big := UIKit.big_icon(id, 24); big.size_flags_horizontal = Control.SIZE_SHRINK_CENTER; plate.add_child(big)
	var nm := UIKit.label(String(DB.ITEMS[id][0]), "Title", true); nm.add_theme_constant_override("line_spacing", -4); nm.vertical_alignment = VERTICAL_ALIGNMENT_CENTER; win.put(nm, Vector2(481, 57), Vector2(144, 42))
	var r: VBoxContainer = win.column(Vector2(434, 103), Vector2(188, 240), 4); r.add_child(UIKit.note(String(DB.ITEMS[id][1]), ""))
	if id == "dig_digger" and DigMachines.packed_words() != "": r.add_child(UIKit.note("It has: %s." % DigMachines.packed_words(), "Green"))      # 2.2.0: its upgrades went with it
	if id.begins_with("pack_"):
		var pk := int(id.right(1)); r.add_child(UIKit.kv("You have", str(Foil.held(pk)), "Strong")); r.add_child(UIKit.kv("Sold at Vellum & Vane for", "%s gold" % Coin.s(Foil.price(pk)), "Strong"))
		var ob := UIKit.button("Open it", func(): PackOpen.over(win, pk).closed.connect(func(): win.rebuild()), "GoldButton"); ob.disabled = Foil.held(pk) <= 0; ob.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN; r.add_child(ob); return
	r.add_child(UIKit.kv("In stock" if stock_v else "In your bag", "%d of %d" % [have, cap], "Strong" if have < cap else "Warn")); r.add_child(UIKit.kv("In your bag" if stock_v else "In the shop's stock", str(G.carried(id) if stock_v else G.count(id)), "Strong"))
	if Loads.total(id) > 0: r.add_child(UIKit.kv("Loaded in machines", str(Loads.total(id)), "Strong"))      # 1.15.0
	if DB.SELL_PRICE.has(id):                                        # 0.79.0: by the lot, as the stall buys: ten wood for 1 gold is not "1 gold each"
		var p := int(max(1.0, DB.SELL_PRICE[id])); var a := 10; var b := p
		while b != 0: var t := b; b = a % b; a = t
		var lot: int = 1 if p >= 10 else 10 / a; r.add_child(UIKit.kv("Hesper pays", "%s gold each" % Coin.s(p) if lot == 1 else "%s gold for %d" % [Coin.s(p * lot), lot], "Strong"))
	if DB.MEALS.has(id):                                              # 0.82.0: any meal or dish: what it fills, and its bonus
		var md: Dictionary = DB.MEALS[id]; r.add_child(UIKit.kv("Fills food bar", "%d%%" % int(md.fill), "Strong"))
		if not (md.buff as Dictionary).is_empty(): r.add_child(UIKit.label(DB.stat_short(md.buff), "Green", true))
	var made_at: Array = G.made_at(id); var goes: Array = G.goes_into(id)
	if not made_at.is_empty():
		r.add_child(_sub("Made at"))
		for m in made_at.slice(0, 2): r.add_child(UIKit.label(String(DB.BUILDINGS[m[0]].name) + (", from " + G.cost_words(m[1]) if not (m[1] as Dictionary).is_empty() else ""), "", true))
		if made_at.size() > 2: r.add_child(UIKit.label("and %d other way%s (see the station)" % [made_at.size() - 2, "" if made_at.size() == 3 else "s"], "Soft", true))
	if not goes.is_empty():
		r.add_child(_sub("Used for")); var ur := HFlowContainer.new(); ur.add_theme_constant_override("h_separation", 3); ur.add_theme_constant_override("v_separation", 3); r.add_child(ur)
		for o in goes:
			var cb := Button.new(); cb.theme_type_variation = "Slot"; cb.focus_mode = Control.FOCUS_NONE; cb.custom_minimum_size = Vector2(32, 32); cb.tooltip_text = String(DB.ITEMS[o][0]); cb.icon = MenuWindow.slot_icon(String(o)); cb.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER; cb.pressed.connect(func(): win.bag_sel = String(o); Sfx.play("ui_click", 0.7); win.rebuild()); UIKit.juice(cb); ur.add_child(cb)
	var packed: bool = id in ["dig_digger", "dig_drill", "dig_helper"]      # (a packed machine: nobody buys it, and it is not thrown away by mistake)
	if made_at.is_empty() and goes.is_empty() and id != "old_card" and not packed: r.add_child(UIKit.note("Press B down in your basement, then choose where to plant it." if id.begins_with("seed_") else "Used for building. You can also sell it on the square."))
	if G.staff_uses(id):                                              # 1.7.0: how much of it staff leave for you
		r.add_child(_sub("Staff")); var kr := UIKit.hbox(3); kr.name = "Keep"; r.add_child(kr); var kn: int = G.kept(id)
		var kd := UIKit.button("-", func(): G.step_kept(id, -1); Sfx.play("ui_click", 0.6); win.rebuild(), "Small"); kd.name = "Less"; kd.disabled = kn <= 0; kd.custom_minimum_size.x = 20; kd.tooltip_text = "Let staff use more"; kr.add_child(kd)
		var kl := UIKit.label(G.kept_words(id), "Strong"); kl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; kl.size_flags_horizontal = Control.SIZE_EXPAND_FILL; kl.mouse_filter = Control.MOUSE_FILTER_STOP; kl.tooltip_text = "Staff always leave this many in stock. You can still use all of it yourself."; kr.add_child(kl)
		var ku := UIKit.button("+", func(): G.step_kept(id, 1); Sfx.play("ui_click", 0.6); win.rebuild(), "Small"); ku.name = "More"; ku.disabled = kn >= G.KEEP_ALL; ku.custom_minimum_size.x = 20; ku.tooltip_text = "Save more for yourself"; kr.add_child(ku)
	r.add_child(UIKit.spacer(1, 2)); var acts := UIKit.hbox(4); r.add_child(acts)
	if DB.MEALS.has(id): var eb := UIKit.button("Eat", func(): Sfx.play("pickup" if G.eat(in_shop, id) else "error", 0.7); win.rebuild(), "GoldButton"); eb.disabled = G.eat_why(in_shop, id) != ""; eb.tooltip_text = G.eat_why(in_shop, id); acts.add_child(eb)
	var mb := UIKit.button("Take 10" if stock_v else "Store all", func():
		var moved: int = G.withdraw(id, 10) if win.bag_view == "stock" else G.deposit(id)
		Sfx.play("pickup" if moved > 0 else "error", 0.6); win.rebuild(), "" if DB.MEALS.has(id) else "GoldButton")
	mb.disabled = not in_shop or have <= 0; mb.tooltip_text = ("Take 10 into your bag" if stock_v else "Put it all in the shop's stock") if in_shop else "Only in your shop"; acts.add_child(mb)
	if not stock_v and have > 0 and not packed:                        # 0.87.0: throw away a slot's worth, to make room for something better. Asked twice, never by a popup
		var k_d: int = have % int(DB.STACK) if have % int(DB.STACK) != 0 else mini(have, int(DB.STACK)); var db := UIKit.button("Discard", func(): pass, "Small"); db.tooltip_text = "Permanently throw away %d %s" % [k_d, String(DB.ITEMS[id][0]).to_lower()]; acts.add_child(db)
		db.pressed.connect(func():
			if not db.has_meta("sure"):
				db.set_meta("sure", true); db.text = "Sure?"; Sfx.play("ui_click", 0.5)
				win.get_tree().create_timer(3.0).timeout.connect(func(): if is_instance_valid(db) and db.has_meta("sure"): db.remove_meta("sure"); db.text = "Discard")
				return
			var gone := G.discard(id); Sfx.play("fumble" if gone > 0 else "error", 0.5); win.rebuild())

static func _sub(words: String) -> HBoxContainer: var s := UIKit.section(words); s.get_child(1).uppercase = false; return s
