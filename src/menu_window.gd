class_name MenuWindow
extends GameWindow
## The main menu: bag and crafting, cards and deck, creatures, codex, journal and map.

const TABS := ["Bag", "Cards", "Skills", "Essence", "Codex", "Goals", "Map"]
static func slot_icon(id: String) -> Texture2D:
	## 0.92.0: what a slot of the Bag or the stock shows: the item drawn at 24 px, 1:1; the 16 px icon only if it has no 24 px drawing.
	var t: Texture2D = DB.icon24(id); return t if t != null else DB.icon(id)
var tab := "Bag"
var sel_card := 0
var cards_view := "Creatures"
var sel_spell := ""
var proof_sel := 0               # 1.0.2: the proof looked at on the Cards page's Proofs view
var sel_creature := 0
var codex_biome := "meadow"
var sel_town := ""

## The sections, down the left: [name, icon, the action whose key opens it].
const NAV := [["Bag", "bag", "bag"], ["Gear", "shield", ""], ["Cards", "deck", "cards"], ["Skills", "sword", "skills"], ["Essence", "essence", ""], ["Codex", "book", ""], ["Goals", "star", "journal"], ["Map", "map", "map"]]
var fresh := true           # just opened, or just turned to a new page: the page slides in and its figures count up
var bag_sel := "wood"
var bag_view := "bag"            # which numbers the Bag page shows: "bag" for what you carry, "stock" for what is in the shop's stock

var skills_view := "combat"       # 0.90.0: the Skills page shows your combat schools, or your professions (what used to be a window of its own)
var prof_sel := "charisma"

func _init(h, start: String) -> void:
	hud = h; tab = "Goals" if start == "Journal" else start; codex_biome = G.state.start_biome
	frame("", 620, 344)
	title_label.visible = false; sub_label.visible = false                 # 0.90.0: the lit tab is the page's name: nothing is said twice
	for n in NAV:
		var tb := add_tab(String(n[0]), go.bind(String(n[0])), String(n[1]), G.key_name(String(n[2])) if String(n[2]) != "" else "")
		if String(n[0]) == "Gear": tb.text = "Hero"; tb.tooltip_text = "Hero: class, stats and what you wear"      # 1.1.0: the page is the hero's own now (its name in the code stays as it was)
	tab_keys(); rebuild()

func go(t: String) -> void:
	if t == tab: _sync_tabs(); return
	tab = t; fresh = true; Sfx.play("ui_click", 0.7); rebuild()

func _sync_tabs() -> void:
	## Which tab is lit, and the small brass count on any page that is waiting for you.
	for bt in tabs_here():
		var t := String(bt.get_meta("tab")); bt.set_pressed_no_signal(t == tab)
		var badge := 0
		if t == "Skills": badge = max(0, G.skill_points()) + G.perks_ready()
		elif t == "Gear": badge = G.stat_points()
		elif t == "Goals": badge = G.milestones().filter(func(m): return m.ready).size()
		GameWindow.badge(bt, badge)

func refresh() -> void:
	watch_sales = tab == "Cards"                                       # 0.88.0: only the Cards page shows what a sale takes away
	## 0.90.0: the pages are tabs in the band (Q and E turn them). Each page has the whole width; the two or three figures that matter
	## stand quietly at the right of its first line, and nothing repeats the page's name.
	_sync_tabs()
	var page := UIKit.vbox(6); page.size_flags_horizontal = Control.SIZE_EXPAND_FILL; page.size_flags_vertical = Control.SIZE_EXPAND_FILL; body.add_child(page)
	var cards_worth: int = G.state.cards.reduce(func(acc, c): return acc + G.card_value(c), 0)
	var figs: Array = {
		"Bag": [],
		"Gear": [],
		"Cards": [[G.state.cards.size(), "cards"], [Coin.s(cards_worth), "gold worth"]],
		"Skills": [[max(0, G.skill_points()), "points to spend" if skills_view == "combat" else "skill points"], [int(G.state.player.level), "level"]],
		"Essence": [],
		"Codex": [[int(G.found_count()[0]), "of %d forms discovered" % int(G.found_count()[1])], [G.state.get("sets", []).size(), "sets"]],
		"Goals": [[G.rep_rank(), "rank"], [G.rep(), "reputation"]],
		"Map": []}[tab]
	top_bar = UIKit.hbox(4); top_bar.custom_minimum_size.y = 18; page.add_child(top_bar); top_bar.add_child(UIKit.spacer()); top_bar.add_child(UIKit.figures(figs))      # pages put their own pills at the left of it
	var holder := body; body = page                                    # the page fills itself in as it always has, into its own box
	match tab:
		"Bag": _bag()
		"Gear": GearUI.page(self)
		"Cards": _cards()
		"Essence": _essence()
		"Codex": _codex()
		"Goals": _goals()
		"Skills": _skills()
		"Map": _map()
	body = holder
	if top_bar.get_child_count() <= 2 and figs.is_empty(): top_bar.visible = false
	if fresh:                                                          # turning a page: it fades up
		fresh = false; page.modulate.a = 0.0; page.create_tween().tween_property(page, "modulate:a", 1.0, 0.18).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)

var top_bar: HBoxContainer
func pills_here(p: Control) -> void:
	## A page's own pills (its views, its filters) go at the left of the first line, beside its figures.
	top_bar.add_child(p); top_bar.move_child(p, 0)

func set_bar(b: ProgressBar, v: float) -> void:
	## A bar fills to its mark when the page is turned to, and simply stands at it afterwards.
	if fresh: b.value = 0.0; b.create_tween().tween_property(b, "value", v, 0.45).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT).set_delay(0.08)
	else: b.value = v

# ------------------------------------------------------------------ bag
func _bag() -> void:
	## Everything you carry, as tiles you can pick up and look at. On the right: the one you picked, what it is for, and anything you can make of it by hand.
	var cols := columns([268, 0]); var left: VBoxContainer = cols[0]; var right := UIKit.vbox(4); (cols[1] as VBoxContainer).add_child(UIKit.fill(right))      # 0.80.0: the pane scrolls: coal is used for four things
	var stock_v: bool = bag_view == "stock"; var in_shop: bool = hud.world != null and hud.world.in_shop()
	var views := UIKit.hbox(3); pills_here(views)
	for vw in [["bag", "Carrying"], ["stock", "Shop stock"]]:
		var vb := UIKit.button(String(vw[1]), func(): bag_view = String(vw[0]); Sfx.play("ui_click", 0.7); rebuild(), "Pill"); vb.toggle_mode = true; vb.set_pressed_no_signal(bag_view == String(vw[0])); vb.custom_minimum_size.x = 76; views.add_child(vb)
	var gear_c: Array = G.gear_carried(); var gear_s: Array = G.gear_stored()      # 1.1.1: weapons and armor are in the bag with everything else, a slot each
	var list := UIKit.vbox(4); left.add_child(UIKit.fill(list))
	if not stock_v:                                                  # 0.75.0: the bag itself: its slots, each holding one stack, and the empty ones
		var packs_n: int = G.bag().packs.size(); var head := UIKit.hbox(6); list.add_child(head)
		var pg := UIKit.icon_label("gold", Coin.s(G.purse()), ""); pg.tooltip_text = "Gold you are carrying"; pg.mouse_filter = Control.MOUSE_FILTER_STOP; head.add_child(pg)
		var pe := UIKit.icon_label("essence", str(packs_n), "" if packs_n > 0 else "Soft"); pe.tooltip_text = "Sealed essence (its own pouch)"; pe.mouse_filter = Control.MOUSE_FILTER_STOP; head.add_child(pe); head.add_child(UIKit.spacer())
		head.add_child(UIKit.label("%d of %d slots" % [G.slots_used(), G.bag_slots()], "Warn" if G.slots_used() >= G.bag_slots() else "Soft"))
		var sg := GridContainer.new(); sg.columns = 6; sg.add_theme_constant_override("h_separation", 3); sg.add_theme_constant_override("v_separation", 3); list.add_child(sg)
		var stacks: Array = G.bag_list()
		for k in maxi(G.bag_slots(), stacks.size() + gear_c.size()):
			if k >= stacks.size() and k < stacks.size() + gear_c.size():      # a weapon or a piece of armor
				var gid: String = gear_c[k - stacks.size()]
				var gt := GearUI.tile(GearUI.info(gid), gid == bag_sel, func(): bag_sel = gid; Sfx.play("ui_click", 0.7); rebuild(), 40); gt.custom_minimum_size = Vector2(41, 40); gt.name = "Gear_" + gid.replace(":", "-"); sg.add_child(gt); continue
			var b := Button.new(); b.theme_type_variation = "Slot"; b.custom_minimum_size = Vector2(41, 40); b.focus_mode = Control.FOCUS_NONE; sg.add_child(b)
			if k >= stacks.size(): b.disabled = true; b.modulate = Color(1, 1, 1, 0.55); b.tooltip_text = "Empty slot"; continue
			var sid: String = stacks[k].id; var sn: int = stacks[k].n; b.toggle_mode = true; b.set_pressed_no_signal(sid == bag_sel); b.tooltip_text = "%s x%d" % [String(DB.ITEMS[sid][0]), sn]
			b.pressed.connect(func(): bag_sel = sid; Sfx.play("ui_click", 0.7); rebuild()); UIKit.juice(b)
			var ic := TextureRect.new(); ic.texture = MenuWindow.slot_icon(sid); ic.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST; ic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; ic.stretch_mode = TextureRect.STRETCH_KEEP_CENTERED; ic.custom_minimum_size = Vector2(24, 24); ic.size = Vector2(24, 24); ic.position = Vector2(8, 3); ic.mouse_filter = Control.MOUSE_FILTER_IGNORE; b.add_child(ic)
			var cl := UIKit.label(str(sn)); cl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT; cl.mouse_filter = Control.MOUSE_FILTER_IGNORE; b.add_child(cl)
			var asc: float = DB.theme.get_font("font", "Label").get_ascent(DB.theme.get_font_size("font_size", "Label")); cl.size = Vector2(36, 14); cl.position = Vector2(2, 36.0 - asc)
		if not gear_c.has(bag_sel) and not stacks.any(func(st): return String(st.id) == bag_sel): bag_sel = String(stacks[0].id) if not stacks.is_empty() else (String(gear_c[0]) if not gear_c.is_empty() else bag_sel)
	elif not gear_s.is_empty():                                      # the shop's stock of weapons and armor
		list.add_child(UIKit.section("Weapons and armor", UIKit.label("%d put away" % gear_s.size(), "Soft")))
		var gg := GridContainer.new(); gg.columns = 6; gg.add_theme_constant_override("h_separation", 3); gg.add_theme_constant_override("v_separation", 3); list.add_child(gg)
		for gid0 in gear_s:
			var gid: String = gid0
			var gt := GearUI.tile(GearUI.info(gid), gid == bag_sel, func(): bag_sel = gid; Sfx.play("ui_click", 0.7); rebuild(), 40); gt.custom_minimum_size = Vector2(41, 40); gg.add_child(gt)
	for grp in ([] if not stock_v else [["Materials", ["wood", "stone", "fiber", "resin", "flint", "salt", "crystal", "meat", "feather", "shell", "gel", "dust", "scale"]], ["Ore, hide and thread", ["ore", "coal", "mithril_ore", "adamant_ore", "hide", "scalehide", "drakehide", "frostpelt", "silkweed", "sunthread", "starthread"]], ["Pigments", ["woad", "azurite", "lapis", "berries", "madder", "carmine", "marigold", "sulphur", "saffron", "soot", "jet"]], ["Bars, leather and cloth", ["ingot", "steel", "mithril", "adamant", "leather", "scaleleather", "drakeleather", "frostleather", "cloth", "silk", "sunweave", "starweave"]], ["Crops", ["wheat", "mushroom", "pumpkin", "coconut", "lotus", "glowcap", "barley", "pear", "chili", "yam", "starfruit", "frostberry"]], ["Meals", ["food", "dish1", "dish2", "dish3", "dish4"]], ["Crafted items", ["paper", "ink_c", "ink_m", "ink_y", "ink_k", "potion"]], ["Shop goods", ["sleeves", "binder", "playmat"]], ["Rare finds", ["gilt_leaf", "prism_glass", "moonsilver", "starglass"]], ["Enchanted", ["mlog1", "mlog2", "mlog3", "mlog4", "mpaper1", "mpaper2", "mpaper3", "mpaper4"]]]):
		list.add_child(UIKit.section(String(grp[0])))
		var g := GridContainer.new(); g.columns = 6; g.add_theme_constant_override("h_separation", 3); g.add_theme_constant_override("v_separation", 3); list.add_child(g)
		for id in grp[1]:
			if not DB.ITEMS.has(id): continue
			var n: int = G.count(id) if stock_v else G.carried(id); var b := Button.new(); b.theme_type_variation = "Slot"; b.custom_minimum_size = Vector2(41, 40); b.focus_mode = Control.FOCUS_NONE; b.toggle_mode = true; b.set_pressed_no_signal(id == bag_sel)
			b.tooltip_text = String(DB.ITEMS[id][0]); b.pressed.connect(func(): bag_sel = id; Sfx.play("ui_click", 0.7); rebuild()); UIKit.juice(b)
			var ic := TextureRect.new(); ic.texture = MenuWindow.slot_icon(id); ic.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST; ic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; ic.stretch_mode = TextureRect.STRETCH_KEEP_CENTERED; ic.custom_minimum_size = Vector2(24, 24); ic.size = Vector2(24, 24); ic.position = Vector2(8, 3); ic.mouse_filter = Control.MOUSE_FILTER_IGNORE
			if n == 0: ic.modulate = Color(1, 1, 1, 0.28)
			b.add_child(ic)
			var cl := UIKit.label(str(n), "" if n > 0 else "Soft"); cl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT; cl.mouse_filter = Control.MOUSE_FILTER_IGNORE; b.add_child(cl)
			var asc: float = DB.theme.get_font("font", "Label").get_ascent(DB.theme.get_font_size("font_size", "Label")); cl.size = Vector2(36, 14); cl.position = Vector2(2, 36.0 - asc)      # the figures stand three pixels above the bottom edge of the tile, clear of its border
			g.add_child(b)
	# ---- the one you picked
	if GearUI.is_gear(bag_sel) and ((not stock_v and gear_c.has(bag_sel)) or (stock_v and gear_s.has(bag_sel))): GearUI.detail(self, right, bag_sel); return
	var id := bag_sel if DB.ITEMS.has(bag_sel) else "wood"; var have: int = G.count(id) if stock_v else G.carried(id); var cap: int = G.item_cap() if stock_v else have + G.bag_room(id)
	var top := UIKit.hbox(8); right.add_child(top)
	var plate := PanelContainer.new(); plate.theme_type_variation = "Inset"; plate.custom_minimum_size = Vector2(36, 36); plate.size_flags_vertical = Control.SIZE_SHRINK_BEGIN; top.add_child(plate)      # 0.92.0: the 24 px drawing, 1:1 (it was the 16 px icon blown up three times)
	var big := TextureRect.new(); big.texture = MenuWindow.slot_icon(id); big.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST; big.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; big.stretch_mode = TextureRect.STRETCH_KEEP_CENTERED; big.custom_minimum_size = Vector2(24, 24); plate.add_child(big)
	var tv := UIKit.vbox(1); tv.size_flags_horizontal = Control.SIZE_EXPAND_FILL; top.add_child(tv)
	tv.add_child(UIKit.label(String(DB.ITEMS[id][0]), "Title")); tv.add_child(UIKit.note(String(DB.ITEMS[id][1])))
	var hb := UIKit.hbox(6); right.add_child(hb); var bar := UIKit.bar("bar_xp", 80, 7); bar.size_flags_horizontal = Control.SIZE_EXPAND_FILL; bar.size_flags_vertical = Control.SIZE_SHRINK_CENTER; hb.add_child(bar); set_bar(bar, float(have) / float(max(1, cap)))
	hb.add_child(UIKit.label("%d of %d" % [have, cap], "" if have < cap else "Warn"))
	right.add_child(UIKit.kv("In your bag" if stock_v else "In the shop's stock", str(G.carried(id) if stock_v else G.count(id))))      # the other place it can be; the button beside the bar moves it there (only while you stand in your shop)
	var mv := hb
	var mb := UIKit.button("Take 10" if stock_v else "Store all", func():
		var moved: int = G.withdraw(id, 10) if bag_view == "stock" else G.deposit(id)
		Sfx.play("pickup" if moved > 0 else "error", 0.6); rebuild(), "Small")
	mb.disabled = not in_shop or have <= 0; mb.tooltip_text = ("Take 10 into your bag" if stock_v else "Put it all in the shop's stock") if in_shop else "Only in your shop"; mv.add_child(mb)
	if not stock_v and have > 0:                                       # 0.87.0: throw away a slot's worth, to make room for something better. Asked twice, never by a popup
		var k_d: int = have % int(DB.STACK) if have % int(DB.STACK) != 0 else mini(have, int(DB.STACK))
		var dr := UIKit.hbox(6); right.add_child(dr); var dl := UIKit.label("Discard %d" % k_d, "Soft"); dl.size_flags_horizontal = Control.SIZE_EXPAND_FILL; dl.clip_text = true; dl.custom_minimum_size.x = 40; dr.add_child(dl)
		var db := UIKit.button("Discard", func(): pass, "Small"); db.custom_minimum_size.x = 64; db.tooltip_text = "Throw away %d %s for good" % [k_d, String(DB.ITEMS[id][0]).to_lower()]; dr.add_child(db)
		db.pressed.connect(func():
			if not db.has_meta("sure"):
				db.set_meta("sure", true); db.text = "Sure?"; dl.text = "Click again"; Sfx.play("ui_click", 0.5)
				get_tree().create_timer(3.0).timeout.connect(func(): if is_instance_valid(db) and db.has_meta("sure"): db.remove_meta("sure"); db.text = "Discard"; dl.text = "Discard %d" % k_d)
				return
			var gone := G.discard(id); Sfx.play("fumble" if gone > 0 else "error", 0.5); rebuild())
	if DB.MEALS.has(id):                                              # 0.82.0: any meal or dish: what it fills, and its bonus
		var md: Dictionary = DB.MEALS[id]; var er := UIKit.hbox(6); right.add_child(er)
		var el := UIKit.label("Fills %d%%%s" % [int(md.fill), (", " + DB.stat_short(md.buff)) if not (md.buff as Dictionary).is_empty() else ""], "Soft"); el.size_flags_horizontal = Control.SIZE_EXPAND_FILL; er.add_child(el)
		var eb := UIKit.button("Eat", func(): Sfx.play("pickup" if G.eat(in_shop, id) else "error", 0.7); rebuild(), "GoldButton"); eb.disabled = G.eat_why(in_shop, id) != ""; eb.tooltip_text = G.eat_why(in_shop, id); er.add_child(eb)
	if DB.SELL_PRICE.has(id):                                        # 0.79.0: by the lot, as the stall buys: ten wood for 1 gold is not "1 gold each"
		var hp_price := int(max(1.0, DB.SELL_PRICE[id])); var a_g := 10; var b_g := hp_price
		while b_g != 0: var t_g := b_g; b_g = a_g % b_g; a_g = t_g
		var hp_lot: int = 1 if hp_price >= 10 else 10 / a_g
		right.add_child(UIKit.kv("Hesper pays", "%s gold each" % Coin.s(hp_price) if hp_lot == 1 else "%s gold for %d" % [Coin.s(hp_price * hp_lot), hp_lot]))
	var made_at: Array = G.made_at(id); var goes: Array = G.goes_into(id)
	if not made_at.is_empty():
		right.add_child(UIKit.section("Made at"))
		for st in made_at.slice(0, 1 if made_at.size() > 2 else 2): right.add_child(UIKit.kv(String(DB.BUILDINGS[st[0]].name), "from " + G.cost_words(st[1]) if not (st[1] as Dictionary).is_empty() else "no materials needed"))
		if made_at.size() > 2: right.add_child(UIKit.kv("and %d more ways" % (made_at.size() - 1), "see the station"))      # 0.76.0: a meal is cooked four ways: the first here, the rest at the kitchen
	if not goes.is_empty():
		right.add_child(UIKit.section("Used for"))
		var ur := HFlowContainer.new(); ur.add_theme_constant_override("h_separation", 4); ur.add_theme_constant_override("v_separation", 3); right.add_child(ur)      # 0.75.0: as many as there are, wrapping: wood goes into a good many things
		for out_id in goes:
			var chip_b := UIKit.button(String(DB.ITEMS[out_id][0]), func(): bag_sel = out_id; rebuild(), "Pill"); chip_b.icon = DB.icon(String(out_id)); ur.add_child(chip_b)
	if made_at.is_empty() and goes.is_empty(): right.add_child(UIKit.note("Used for building, and sold on the square."))

# ------------------------------------------------------------------ gear
var gear_sel := "all"
var hero_item := ""
func _gear_page() -> void:
	## On the left, what you have on: the weapon and five places for armour. Click a place: on the right, everything you own that goes there.
	var cols := columns([226, 0]); var left: VBoxContainer = cols[0]; var right: VBoxContainer = cols[1]
	var st := G.set_tier(); var set_l := UIKit.label("%s set" % String(DB.GEAR_TIER[st]) if st > 0 else "No set", "Green" if st > 0 else "Soft")
	set_l.tooltip_text = ("Set bonus: +%d health and +%d%% attack. " % [int(G.SET_HP) * st, int(G.SET_ATK) * st] if st > 0 else "") + "Wear a helm, body, gloves and boots of the same grade or better for a set bonus."; set_l.mouse_filter = Control.MOUSE_FILTER_STOP
	left.add_child(UIKit.section("Wearing", set_l))
	var places: Array = [["weapon", "Weapon"]]
	for sl in DB.GEAR_SLOTS: places.append([sl, String(DB.GEAR_SLOT_NAME[sl])])
	for pl in places:
		var sl: String = pl[0]; var icon := ""; var nm := "Nothing"; var sub := "Empty"; var short := ""
		if sl == "weapon": var wn := G.weapon_now(); icon = String(wn.icon); nm = G.weapon_label(String(wn.type)); sub = String(wn.kind)
		elif G.worn(sl) != "": var gd := DB.gear(G.worn(sl)); icon = "g_%s_%d" % [sl, int(gd.tier)]; nm = String(gd.name); sub = DB.stat_line(gd.stats); short = DB.stat_short(gd.stats)
		var bt := Button.new(); bt.theme_type_variation = "Slot"; bt.focus_mode = Control.FOCUS_NONE; bt.custom_minimum_size = Vector2(222, 34); bt.toggle_mode = true; bt.set_pressed_no_signal(gear_sel == sl)
		bt.pressed.connect(func(): gear_sel = sl; Sfx.play("ui_click", 0.7); rebuild()); UIKit.juice(bt); bt.tooltip_text = "%s: %s\n%s" % [pl[1], nm, sub]
		var hb := UIKit.hbox(6); hb.mouse_filter = Control.MOUSE_FILTER_IGNORE; hb.position = Vector2(6, 2); hb.size = Vector2(210, 29); bt.add_child(hb)
		hb.minimum_size_changed.connect(func(): bt.custom_minimum_size.y = maxf(34.0, hb.get_combined_minimum_size().y + 5.0); hb.size = Vector2(210, bt.custom_minimum_size.y - 5.0))      # the slot is as tall as its two lines, whatever the font makes of them
		hb.add_child(UIKit.big_icon(icon if icon != "" else ("g_%s_1" % sl), 24, icon == ""))
		var tv := UIKit.vbox(-4); tv.mouse_filter = Control.MOUSE_FILTER_IGNORE; tv.size_flags_horizontal = Control.SIZE_EXPAND_FILL; tv.alignment = BoxContainer.ALIGNMENT_CENTER; hb.add_child(tv)
		var l1 := UIKit.label(nm, "" if icon != "" else "Soft"); l1.clip_text = true; l1.mouse_filter = Control.MOUSE_FILTER_IGNORE; tv.add_child(l1)
		var l2 := UIKit.label(short if short != "" else "%s  ·  %s" % [pl[1], sub], "Soft"); l2.mouse_filter = Control.MOUSE_FILTER_IGNORE; tv.add_child(l2)      # 0.73.0: a worn piece shows what it gives, on as many lines as that takes: nothing is cut short
		left.add_child(bt)
	# ---------------------------------------------------------------- what you own for that place
	var list := UIKit.vbox(3)
	if gear_sel == "weapon":
		var swap_k := GameWindow.keycap(G.key_name("swap"), false); swap_k.tooltip_text = "Swap weapons  (%s)" % G.key_name("swap")
		var sec_w := UIKit.section("Your weapons", swap_k); sec_w.tooltip_text = "New kinds at Hammer & Tongs. Better grades at your Crafting Table."; right.add_child(sec_w)
		for w in DB.WEAPON_ORDER:
			for g in range(G.wbest(w), 0, -1):
				if not G.owns_w(w, g): continue                           # 0.87.0: only the grades you own
				var it := DB.weapon(w, g); var row := UIKit.hbox(6); row.add_child(UIKit.big_icon(String(it.icon), 24))
				var col := UIKit.vbox(0); col.size_flags_horizontal = Control.SIZE_EXPAND_FILL; row.add_child(col)
				var hone := int(G.state.player.wlv.get(w, 1)) - 1
				var nl := UIKit.label(String(it.name) + (" +%d" % hone if hone > 0 else "")); nl.add_theme_color_override("font_color", DB.GEAR_COL[g].darkened(0.45)); nl.tooltip_text = String(it.desc); nl.mouse_filter = Control.MOUSE_FILTER_STOP; col.add_child(nl)
				col.add_child(UIKit.note("%s  ·  damage %d" % [String(it.kind), int(round(float(it.dmg) * (1.0 + 0.18 * hone)))] + ((",  " + DB.stat_line(it.stats)) if not (it.stats as Dictionary).is_empty() else "")))
				if G.state.player.weapon == w and G.wgrade(w) == g: row.add_child(UIKit.chip("In hand", "Good"))
				else: var tb := UIKit.button("Equip", func(): G.take_up(w, g); hud.world.player.refresh_weapon(); Sfx.play("ui_open", 0.6), "Small"); tb.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(tb)
				list.add_child(row)
		right.add_child(UIKit.fill(UIKit.scroll(list, Vector2(280, 150))))
	else:
		var owned: Array = range(6, 0, -1).filter(func(t): return G.has_gear("%s_%d" % [gear_sel, t]))
		right.add_child(UIKit.section("Your %s armor" % String(DB.GEAR_SLOT_NAME[gear_sel]).to_lower() if gear_sel != "charm" else "Your charms", UIKit.label("%d owned" % owned.size(), "Soft")))
		for t in owned:
			var gd := DB.gear("%s_%d" % [gear_sel, t]); var row := UIKit.hbox(6); row.add_child(UIKit.big_icon("g_%s_%d" % [gear_sel, t], 24))
			var col := UIKit.vbox(0); col.size_flags_horizontal = Control.SIZE_EXPAND_FILL; row.add_child(col)
			var nl := UIKit.label(String(gd.name)); nl.add_theme_color_override("font_color", DB.GEAR_COL[t].darkened(0.45)); col.add_child(nl); col.add_child(UIKit.note(DB.stat_line(gd.stats)))
			if G.worn(gear_sel) == String(gd.id): var ob := UIKit.button("Unequip", func(): G.unequip(gear_sel); Sfx.play("ui_click"), "Small"); ob.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(UIKit.chip("Worn", "Good")); row.add_child(ob)
			else: var wb := UIKit.button("Wear", func(): G.equip(String(gd.id)); Sfx.play("equip", 0.5), "Small"); wb.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(wb)
			list.add_child(row)
		if owned.is_empty(): right.add_child(UIKit.note("Nothing yet. Needle & Rivet on the square makes armor and charms."))
		else: right.add_child(UIKit.fill(UIKit.scroll(list, Vector2(280, 150))))

# ------------------------------------------------------------------ cards
const ELEMENTS := ["fire", "water", "nature", "earth", "storm", "frost", "shadow", "crystal"]
const SORTS := [["best", "Best first"], ["cost", "Cheapest"], ["atk", "Most attack"], ["hp", "Most health"], ["new", "Newest"]]
const SPELL_KINDS := [["", "All"], ["spell", "Spells"], ["utility", "Utility"], ["trap", "Traps"], ["gear", "Gear"], ["field", "Fields"]]
var card_filter := ""             # 0.94.0: the Cards page shows only this element ("" all of them)
var card_sort := "best"
var hide_deck := false            # leave out the cards already in your deck
var spell_kind := ""              # the spell view: only this kind of card
var owned_only := false

func _cards() -> void:
	## 0.94.0: the Cards page. On the left, what you own as a big grid, with filters above it; on the right, your Ring deck as a list. Click
	## any card, in the grid or in the deck, to look at it there, with the button that adds it to the deck or takes it out.
	var tabs := UIKit.hbox(3); pills_here(tabs)
	for nm in ["Creatures", "Spells and utility", "Proofs"]:
		var tb := UIKit.button(nm if nm != "Proofs" else "Proofs %d" % G.line_at(0).size(), func(): cards_view = nm; Sfx.play("ui_click", 0.5); rebuild(), "Pill"); tb.toggle_mode = true; tb.set_pressed_no_signal(cards_view == nm); tabs.add_child(tb)
		if nm == "Proofs": tb.tooltip_text = "Cards you have imbued that are waiting to be printed at the Card Press."
	var tot := UIKit.figures([["%d/%d" % [G.deck_total(), G.deck_size()], "in deck"]]); top_bar.add_child(tot)
	if cards_view == "Proofs": ProofView.build(self, body, null); return
	var h := UIKit.hbox(8); h.size_flags_vertical = Control.SIZE_EXPAND_FILL; body.add_child(h)
	var left := UIKit.vbox(4); left.custom_minimum_size.x = 404; h.add_child(left)
	var right := UIKit.vbox(4); right.custom_minimum_size.x = DeckRow.W; right.size_flags_horizontal = Control.SIZE_EXPAND_FILL; h.add_child(right)
	if cards_view != "Creatures": _spell_cards(left, right); return
	# the filters: an element, cards not in the deck yet, and the order
	var fr := UIKit.hbox(2); left.add_child(fr)
	for el in ELEMENTS:
		var eb := Button.new(); eb.theme_type_variation = "Pill"; eb.icon = DB.icon("el_" + el); eb.toggle_mode = true; eb.focus_mode = Control.FOCUS_NONE
		eb.set_pressed_no_signal(card_filter == el); eb.tooltip_text = "Only %s cards. Click again to show every element." % el.capitalize()
		eb.pressed.connect(func(): card_filter = "" if card_filter == el else el; Sfx.play("ui_click", 0.5); rebuild()); fr.add_child(eb)
	fr.add_child(UIKit.spacer(4))
	var hb := UIKit.button("Not in deck", func(): hide_deck = not hide_deck; Sfx.play("ui_click", 0.5); rebuild(), "Pill"); hb.toggle_mode = true; hb.set_pressed_no_signal(hide_deck); hb.tooltip_text = "Leave out the cards already in your deck."; fr.add_child(hb)
	var si := SORTS.map(func(o): return o[0]).find(card_sort); if si < 0: si = 0
	var sb := UIKit.button(String(SORTS[si][1]), func(): card_sort = String(SORTS[(si + 1) % SORTS.size()][0]); Sfx.play("ui_click", 0.5); rebuild(), "Small"); sb.tooltip_text = "The order the cards are shown in. Click to change it."; fr.add_child(sb)
	var all: Array = G.state.cards.filter(func(c): return not c.has("spell"))
	var cards: Array = all.filter(func(c): return (card_filter == "" or String(DB.species[c.sp].element) == card_filter) and not (hide_deck and G.state.player.deck.has(int(c.uid))))
	match card_sort:
		"cost": cards.sort_custom(func(a, b): return [int(Ring.stats(a).cost), -G.card_value(a)] < [int(Ring.stats(b).cost), -G.card_value(b)])
		"atk": cards.sort_custom(func(a, b): return int(Ring.stats(a).atk) > int(Ring.stats(b).atk) or (int(Ring.stats(a).atk) == int(Ring.stats(b).atk) and int(Ring.stats(a).hp) > int(Ring.stats(b).hp)))
		"hp": cards.sort_custom(func(a, b): return int(Ring.stats(a).hp) > int(Ring.stats(b).hp) or (int(Ring.stats(a).hp) == int(Ring.stats(b).hp) and int(Ring.stats(a).atk) > int(Ring.stats(b).atk)))
		"new": cards.sort_custom(func(a, b): return int(a.uid) > int(b.uid))
		_: cards.sort_custom(func(a, b): return G.card_value(a) > G.card_value(b))
	var g := grid(9)
	if all.is_empty(): g.add_child(UIKit.label("No cards yet. Make them at your Card Press.", "Soft"))
	elif cards.is_empty(): g.add_child(UIKit.label("No cards match.", "Soft"))
	for c in cards:
		var mark := "D" if G.state.player.deck.has(int(c.uid)) else ("S" if c.get("stall", false) else ("B" if c.get("fresh", false) else ""))      # B: still in the Finished Cards bin
		var th := CardThumb.new().setup(c, "card", mark); th.selected = int(c.uid) == sel_card
		th.pressed.connect(func(): sel_card = int(c.uid); Sfx.play("ui_click", 0.5); rebuild()); g.add_child(th)
	var sc := UIKit.fill(g, 120); left.add_child(sc)
	var foot := UIKit.label("Showing %d of %d.  D: in your deck.  S: on sale in the shop." % [cards.size(), all.size()], "Caption"); left.add_child(foot)
	var c = G.find(G.state.cards, sel_card)
	if c == null or c.has("spell"): sel_card = 0; _deck_list(right); return
	_examine_card(right, c)

func _examine_card(right: VBoxContainer, c: Dictionary) -> void:
	## One creature card looked at: the card, and the one button that changes the deck.
	var cv := CardView.new(); cv.size_flags_horizontal = Control.SIZE_SHRINK_CENTER; right.add_child(cv); cv.show_card(c)
	var row := UIKit.hbox(4); right.add_child(row)
	var in_deck: bool = G.state.player.deck.has(int(c.uid))
	if in_deck:
		var ob := UIKit.button("Take out of deck", func(): G.state.player.deck[G.state.player.deck.find(int(c.uid))] = 0; Sfx.play("ui_close", 0.4); G.recalc(); G.changed.emit(), "Small"); ob.size_flags_horizontal = Control.SIZE_EXPAND_FILL; row.add_child(ob)
	else:
		var b := UIKit.button("Add to deck", func():
			var slot: int = G.state.player.deck.find(0)
			if G.deck_cards().any(func(o): return o.sp == c.sp and int(o.v) == int(c.v)): G.toast.emit("That card is in your deck already. One of any card.", "deck"); Sfx.play("error", 0.5); return
			if slot >= 0 and slot < G.deck_size() and G.deck_total() < G.deck_size(): G.state.player.deck[slot] = int(c.uid); c.stall = false; c.erase("fresh"); Sfx.play("ui_click", 0.5); G.recalc(); G.flag("deck"); G.changed.emit(), "GoldButton")
		b.disabled = G.deck_total() >= G.deck_size(); b.size_flags_horizontal = Control.SIZE_EXPAND_FILL; row.add_child(b)
		if b.disabled: b.tooltip_text = "Your deck is full. Take a card out first."
	var back := UIKit.button("Deck", func(): sel_card = 0; sel_spell = ""; Sfx.play("ui_click", 0.4); rebuild(), "Small"); back.tooltip_text = "Back to your deck list."; row.add_child(back)

func _deck_list(right: VBoxContainer) -> void:
	## 0.94.0: your Ring deck as a list, creatures then spells, with its strength and what its creatures lend you. Click a line to look at that card.
	right.add_child(UIKit.section("Your deck", UIKit.label("%d/%d" % [G.deck_total(), G.deck_size()], "Strong")))
	var info := UIKit.label("%d creatures, %d spells  ·  strength %d" % [G.deck_count(), G.spell_deck().size(), Ring.deck_power(G.ring_deck())], "Caption"); right.add_child(info)
	var bl := UIKit.label(_bonus_text(), "Caption"); bl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; bl.custom_minimum_size.x = DeckRow.W; bl.tooltip_text = "The first eight creatures in the deck lend you these. Three from one zone give Kinship."; bl.mouse_filter = Control.MOUSE_FILTER_STOP; right.add_child(bl)
	var lst := UIKit.vbox(0); var n := 0
	var deck_c: Array = []
	for i in G.deck_size():
		var id := int(G.state.player.deck[i]); var c = G.find(G.state.cards, id) if id != 0 else null
		if c != null: deck_c.append(c)
	deck_c.sort_custom(func(a, b): return [int(Ring.stats(a).cost), String(DB.species[a.sp].name)] < [int(Ring.stats(b).cost), String(DB.species[b.sp].name)])
	for c in deck_c:
		var dr := DeckRow.new().setup(c); dr.pressed.connect(func(): sel_card = int(c.uid); cards_view = "Creatures"; Sfx.play("ui_click", 0.5); rebuild()); lst.add_child(dr); n += 1
	var sp: Array = G.spell_deck().duplicate(); sp.sort_custom(func(a, b): return [int(Ring.SPELLS[a].cost), String(Ring.SPELLS[a].name)] < [int(Ring.SPELLS[b].cost), String(Ring.SPELLS[b].name)])
	for sid in sp:
		var dr2 := DeckRow.new().setup({"spell": String(sid)}); dr2.pressed.connect(func(): sel_spell = String(sid); cards_view = "Spells and utility"; Sfx.play("ui_click", 0.5); rebuild()); lst.add_child(dr2); n += 1
	if n == 0: lst.add_child(UIKit.label("Your deck is empty. Click a card on the left, then Add to deck.", "Soft", true))
	elif n < G.deck_size(): lst.add_child(UIKit.label("%d places open. Click a card on the left to add it." % (G.deck_size() - n), "Caption", true))
	right.add_child(UIKit.fill(lst, 60))

func _spell_cards(left: VBoxContainer, right: VBoxContainer) -> void:
	## Every spell and utility card there is, as cards, cheapest first. The ones you do not own yet are shown dark. Click one to look at it.
	## 1.0.2: one never imbued is hidden: a card back, until the first is made.
	var fr := UIKit.hbox(2); left.add_child(fr)
	for k in SPELL_KINDS:
		var kb := UIKit.button(String(k[1]), func(): spell_kind = String(k[0]); Sfx.play("ui_click", 0.5); rebuild(), "Pill"); kb.toggle_mode = true; kb.set_pressed_no_signal(spell_kind == String(k[0])); fr.add_child(kb)
	fr.add_child(UIKit.spacer(4))
	var ob := UIKit.button("Owned", func(): owned_only = not owned_only; Sfx.play("ui_click", 0.5); rebuild(), "Pill"); ob.toggle_mode = true; ob.set_pressed_no_signal(owned_only); ob.tooltip_text = "Only the cards you own."; fr.add_child(ob)
	var ids: Array = Ring.shown_order().filter(func(id): return (spell_kind == "" or String(Ring.SPELLS[id].kind) == spell_kind) and (not owned_only or G.spell_count(id) > 0))
	var g := grid(9)
	if ids.is_empty(): g.add_child(UIKit.label("No cards match.", "Soft"))
	for id in ids:
		var th := SpellThumb.new().setup(id, G.spell_count(id), "D" if G.spell_in_deck(id) > 0 else "", not G.spell_found(id)); th.selected = id == sel_spell
		th.pressed.connect(func(): sel_spell = id; Sfx.play("ui_click", 0.5); rebuild()); g.add_child(th)
	left.add_child(UIKit.fill(g, 120))
	var owned_n: int = Ring.shown_order().filter(func(id): return G.spell_count(id) > 0).size()
	var fc := G.found_count()
	left.add_child(UIKit.label("Discovered %d of %d.  You own %d.  Dark: not owned.  Face down: not discovered." % [int(fc[2]), int(fc[3]), owned_n], "Caption"))
	if sel_spell == "" or not Ring.SPELLS.has(sel_spell): sel_spell = ""; _deck_list(right); return
	if not G.spell_found(sel_spell):
		right.add_child(UIKit.section("Not discovered yet"))
		right.add_child(UIKit.note("Nobody has seen this card. Imbue essence at the Imbuing Altar: about one sheet in four becomes a spell or utility card, and the first of each is a discovery. Rarer essence finds the rarer cards.", "Soft"))
		var bk := UIKit.button("Deck", func(): sel_spell = ""; Sfx.play("ui_click", 0.4); rebuild(), "Small"); right.add_child(bk); return
	var id := sel_spell; var face := SpellFace.new(); face.size_flags_horizontal = Control.SIZE_SHRINK_CENTER; right.add_child(face); face.show_spell(id)
	var own: int = G.spell_count(id); var inn: bool = G.spell_in_deck(id) > 0
	var row := UIKit.hbox(4); right.add_child(row)
	if own <= 0: var nl := UIKit.label("You do not own this card.", "Soft"); nl.size_flags_horizontal = Control.SIZE_EXPAND_FILL; row.add_child(nl)
	elif inn:
		var tb := UIKit.button("Take out of deck", func(): G.deck_spell(id, false); Sfx.play("ui_close", 0.4), "Small"); tb.size_flags_horizontal = Control.SIZE_EXPAND_FILL; row.add_child(tb)
	else:
		var b := UIKit.button("Add to deck", func():
			var why: String = G.deck_spell(id, true)
			if why != "": G.toast.emit(why, "deck"); Sfx.play("error", 0.5)
			else: Sfx.play("ui_click", 0.5); G.flag("deck"), "GoldButton")
		b.disabled = G.deck_total() >= G.deck_size(); b.size_flags_horizontal = Control.SIZE_EXPAND_FILL; row.add_child(b)
		if b.disabled: b.tooltip_text = "Your deck is full. Take a card out first."
	var back := UIKit.button("Deck", func(): sel_spell = ""; Sfx.play("ui_click", 0.4); rebuild(), "Small"); back.tooltip_text = "Back to your deck list."; row.add_child(back)
	if own > 0:
		var mk := UIKit.label("%d spare. Sell spares from a Display Case or Singles Binder." % G.spell_spares(id), "Caption"); mk.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; mk.custom_minimum_size.x = DeckRow.W; right.add_child(mk)

func _bonus_text() -> String:
	var b: Dictionary = G.bonus; var a := []
	if b.hp > 0: a.append("+%d health" % b.hp)
	if b.atk > 0: a.append("+%d%% attack" % b.atk)
	if b.def > 0: a.append("-%d%% damage" % b.def)
	if b.mana > 0: a.append("+%d mana" % b.mana)
	if b.regen > 0: a.append("+%.1f mana/s" % b.regen)
	if b.speed > 0: a.append("+%d%% speed" % b.speed)
	if b.crit > 0: a.append("+%d%% crit" % b.crit)
	if b.steal > 0: a.append("+%.1f%% lifesteal" % minf(b.steal, DB.STEAL_CAP))
	if b.kin != "": a.append("Kinship: " + DB.biome_info(b.kin).name)
	return ", ".join(a) if not a.is_empty() else "No deck bonuses yet."

# ------------------------------------------------------------------ creatures
func _essence() -> void:
	## What is in the satchel, and what each grade of it is good for. Nothing here can be used in the field: cards are made at the press in the shop.
	var packs: Array = G.bag().packs; var cols := columns([0, 176]); var left: VBoxContainer = cols[0]; var right: VBoxContainer = cols[1]
	left.add_child(UIKit.section("Carrying", UIKit.label("%d of %d" % [packs.size(), G.essence_cap()], "Warn" if packs.size() >= G.essence_cap() else "Soft")))
	if packs.is_empty(): left.add_child(UIKit.note("None. Enemies drop it when beaten."))
	var list := UIKit.vbox(3)
	for s in G.bag_stacks():
		var cd := UIKit.card(0); var row := UIKit.hbox(6); cd[1].add_child(row); var ic := UIKit.icon_rect("essence"); ic.modulate = DB.ESSENCE_COL[int(s.g)]; row.add_child(ic)
		var v := UIKit.vbox(-3); v.size_flags_horizontal = Control.SIZE_EXPAND_FILL; row.add_child(v)
		v.add_child(UIKit.label(G.essence_name(String(s.b), int(s.g)), "Strong"))
		row.add_child(UIKit.label("x%d" % int(s.n), "Big")); list.add_child(cd[0])
	if not packs.is_empty(): left.add_child(UIKit.fill(UIKit.scroll(list, Vector2(230, 84))))
	var ins := UIKit.kv("In the shop's stock", "%d of %d" % [(G.state.get("packs", []) as Array).size(), int(DB.ESSENCE_STOCK)]); ins.tooltip_text = "Store it at the Stock hatch, then imbue it at the Imbuing Altar."; ins.mouse_filter = Control.MOUSE_FILTER_STOP; left.add_child(ins)
	right.add_child(UIKit.section("The five rarities"))
	var gc := UIKit.card(1); right.add_child(gc[0])
	for gr in range(1, 6):
		var row2 := UIKit.hbox(6); var ic2 := UIKit.icon_rect("essence"); ic2.modulate = DB.ESSENCE_COL[gr]; row2.add_child(ic2); var nl := UIKit.label(String(DB.ESSENCE[gr]), "Strong"); nl.size_flags_horizontal = Control.SIZE_EXPAND_FILL; row2.add_child(nl)
		row2.add_child(UIKit.label("%s%%" % str(DB.ESSENCE_ODDS[gr - 1]).trim_suffix(".0"), "Caption")); gc[1].add_child(row2)
		row2.tooltip_text = "Makes a %s card or better." % String(DB.ESSENCE[gr]); row2.mouse_filter = Control.MOUSE_FILTER_STOP
	gc[0].tooltip_text = "Each makes a card of its rarity or better, of a creature from its zone. Leaders drop one step better."

func _codex() -> void:
	var cols := columns([138, 0]); var side: VBoxContainer = cols[0]; var main: VBoxContainer = cols[1]; var total: int = DB.species_list.size() * 5
	var blist := UIKit.vbox(1)
	for b in DB.BIOMES + ["cave", "ruin", "boss"]:
		var have := 0; var of := 0
		for sp in DB.by_biome[b]:                                   # 1.0.2: the forms discovered, imbued at least once
			for v in 5:
				of += 1
				if G.printed(String(sp), v): have += 1
		var bt := Button.new(); bt.theme_type_variation = "Slot"; bt.focus_mode = Control.FOCUS_NONE; bt.toggle_mode = true; bt.set_pressed_no_signal(b == codex_biome); bt.custom_minimum_size = Vector2(144, 19)
		bt.pressed.connect(func(): codex_biome = b; Sfx.play("ui_click", 0.6); rebuild())
		var hb := UIKit.hbox(4); hb.mouse_filter = Control.MOUSE_FILTER_IGNORE; hb.set_anchors_preset(Control.PRESET_FULL_RECT); hb.offset_left = 5; hb.offset_right = -5; bt.add_child(hb)
		var nl := UIKit.label(DB.biome_info(b).name.replace("The ", ""), "Strong" if b == codex_biome else ""); nl.size_flags_horizontal = Control.SIZE_EXPAND_FILL; nl.clip_text = true; nl.mouse_filter = Control.MOUSE_FILTER_IGNORE; hb.add_child(nl)
		var cl := UIKit.label("%d/%d" % [have, of], "Gold" if have == of and of > 0 else "Caption"); cl.mouse_filter = Control.MOUSE_FILTER_IGNORE; hb.add_child(cl); blist.add_child(bt)
	side.add_child(UIKit.fill(UIKit.scroll(blist, Vector2(134, 200))))
	var holder2 := body; body = main
	var cb_l := UIKit.label(("Danger level %d" % int(G.biome_level[codex_biome])) if G.biome_level.has(codex_biome) else "Underground", "Caption"); cb_l.tooltip_text = String(DB.biome_info(codex_biome).blurb); cb_l.mouse_filter = Control.MOUSE_FILTER_STOP; body.add_child(UIKit.section(DB.biome_info(codex_biome).name, cb_l))
	var cx_list := UIKit.vbox(4); body.add_child(UIKit.fill(cx_list)); var cx_real := body; body = cx_list
	var g := grid(2); g.add_theme_constant_override("h_separation", 22)
	for sp in DB.by_biome[codex_biome]:
		var s = DB.species[sp]; var seen := []
		for v in 5: seen.append(G.printed(String(sp), v))
		var cell := UIKit.vbox(1); var any := seen.has(true)
		cell.add_child(UIKit.label(s.name if any else "Undiscovered", "" if any else "Soft"))
		var hr := UIKit.hbox(1)
		for v in 5:
			if not seen[v]:                                             # 1.0.2: hidden until it is imbued: a plain tile, with only its rarity's colour
				var hid := PanelContainer.new(); hid.theme_type_variation = "Well"; hid.custom_minimum_size = Vector2(24, 24); var q := UIKit.label("?", "Soft"); q.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; q.add_theme_color_override("font_color", (DB.RARITY_COL[v] as Color).darkened(0.2)); hid.add_child(q)
				hid.tooltip_text = "Not discovered yet (%s).\nImbue its zone's essence to find it." % DB.RARITY[v] if String(s.biome) != "boss" else "Not discovered yet (%s).\nBeat this boss for its card." % DB.RARITY[v]; hr.add_child(hid); continue
			var tr := TextureRect.new(); tr.texture = DB.creature_frame(sp, v, 0); tr.custom_minimum_size = Vector2(24, 24); tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
			tr.tooltip_text = DB.form_name(sp, v) + "\n" + DB.RARITY[v]
			hr.add_child(tr)
		cell.add_child(hr); g.add_child(cell)
	body.add_child(g)
	if DB.foes_by_biome.has(codex_biome):                              # what hunts here: each is filled in once you have put one down
		body.add_child(UIKit.section("Enemies here")); var killed: Dictionary = G.state.get("foes", {})
		var fg := grid(3); fg.add_theme_constant_override("h_separation", 8)
		for id in DB.foes_by_biome[codex_biome]:
			var s = DB.species[id]; var z := int(s.size); var n := int(killed.get(id, 0)); var cell := UIKit.hbox(3)
			var tr := TextureRect.new(); tr.texture = DB.atlas("creatures/" + id, Rect2(0, 0, z, z)); tr.custom_minimum_size = Vector2(28, 28); tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
			tr.modulate = Color.WHITE if n > 0 else Color(0, 0, 0, 0.35); tr.tooltip_text = s.blurb if n > 0 else "Not seen yet"; cell.add_child(tr)
			var tx := UIKit.vbox(0); tx.add_child(UIKit.label(s.name if n > 0 else "Unknown", "" if n > 0 else "Soft"))
			if n > 0: tx.add_child(UIKit.label(("Leader.  " if int(s.tier) >= 3 else "") + "Beaten %d" % n, "Soft"))
			cell.add_child(tx); fg.add_child(cell)
		body.add_child(fg)
	body = cx_real; body = holder2

# ------------------------------------------------------------------ journal
var skill_sel := "rush"
func _skills() -> void:
	## 1.1.1: one screen for combat: your class's abilities, its passives, and the Survival skills every class shares. Click one to read it;
	## the bar along the bottom spends the point and sets its key. Professions are the other view.
	var views := UIKit.hbox(3); pills_here(views)                      # 0.90.0: combat and professions are two views of one page
	for vw in [["combat", "Combat"], ["prof", "Professions"]]:
		var vb := UIKit.button(String(vw[1]) + ("  %d" % G.perks_ready() if vw[0] == "prof" and G.perks_ready() > 0 else ""), func(): skills_view = String(vw[0]); Sfx.play("ui_click", 0.6); rebuild(), "Pill"); vb.toggle_mode = true; vb.set_pressed_no_signal(skills_view == String(vw[0])); views.add_child(vb)
		if vw[0] == "prof": vb.tooltip_text = "Paper, ink, printing, cutting and charisma  (%s)" % G.key_name("profs")
	if skills_view == "prof": _profs(); return
	var pts := G.skill_points()
	if not G.class_school(String(DB.SKILLS[skill_sel].school)) and G.skill_rank(skill_sel) == 0: skill_sel = String(DB.SKILL_ORDER[DB.CLASSES[G.hero_class()].school][0])      # 1.1.1: the page opens on your class's own school
	# 1.1.1: no schools to page through. Everything you can learn is on the one screen: your class's abilities, its passives, and the
	# Survival skills every class shares. (Anything learned in another school before you had a class is listed under those.)
	var mine: String = String(DB.CLASSES[G.hero_class()].school) if DB.CLASSES.has(G.hero_class()) else String(DB.SKILLS[skill_sel].school)
	var rc := G.respec_cost()
	views.add_child(UIKit.spacer())
	var rb := UIKit.button("Unlearn all: %s gold" % Coin.s(rc), func(): Sfx.play("ui_open") if G.respec() else Sfx.play("error"), "Small"); rb.disabled = G.state.player.get("skills", {}).is_empty() or G.funds() < Coin.q(rc); rb.tooltip_text = "Refunds every point."; views.add_child(rb)
	var row_of := func(list: VBoxContainer, id: String) -> void:
		var d: Dictionary = DB.SKILLS[id]; var r := G.skill_rank(id)
		var bt := Button.new(); bt.name = "Skill_" + id; bt.focus_mode = Control.FOCUS_NONE; bt.toggle_mode = true; bt.button_pressed = id == skill_sel; bt.theme_type_variation = "Slot"; bt.custom_minimum_size = Vector2(0, 23)
		bt.pressed.connect(func(): Sfx.play("ui_click", 0.7); skill_sel = id; rebuild())
		var row := UIKit.hbox(4); row.set_anchors_preset(Control.PRESET_FULL_RECT); row.offset_left = 3; row.offset_right = -4; row.mouse_filter = Control.MOUSE_FILTER_IGNORE; bt.add_child(row)
		var ic := SkillIcon.new().setup(id, 18); ic.dim = r == 0; ic.size_flags_vertical = Control.SIZE_SHRINK_CENTER; ic.mouse_filter = Control.MOUSE_FILTER_IGNORE; row.add_child(ic)
		var nm := UIKit.label(String(d.name), "" if r > 0 else "Soft"); nm.size_flags_horizontal = Control.SIZE_EXPAND_FILL; nm.clip_text = true; nm.mouse_filter = Control.MOUSE_FILTER_IGNORE; row.add_child(nm)
		var key_i: int = G.skill_bar().find(id)
		if key_i >= 0 and r > 0: var kc := UIKit.chip(str(key_i + 1)); kc.mouse_filter = Control.MOUSE_FILTER_IGNORE; row.add_child(kc)
		if r == 0 and int(G.state.player.level) < int(d.lvl): var lk := UIKit.label("Lv %d" % int(d.lvl), "Soft"); lk.mouse_filter = Control.MOUSE_FILTER_IGNORE; row.add_child(lk)
		var pips := Control.new(); pips.custom_minimum_size = Vector2(26, 8); pips.size_flags_vertical = Control.SIZE_SHRINK_CENTER; pips.mouse_filter = Control.MOUSE_FILTER_IGNORE; row.add_child(pips)
		pips.draw.connect(func():
			for i in 3: pips.draw_rect(Rect2(i * 9, 0, 8, 8), UIKit.NIGHT); pips.draw_rect(Rect2(i * 9 + 1, 1, 6, 6), UIKit.GOLD if i < r else Color("d1c5ad")); pips.draw_rect(Rect2(i * 9 + 1, 1, 6, 1), UIKit.BRASS_HI if i < r else UIKit.PAPER_HI))      # 0.92.0: palette steps, lit along the top
		if r < 3 and G.can_learn(id) == "": nm.add_theme_color_override("font_color", Color("7a4e10"))
		list.add_child(bt)
	var cols := columns([0, 0, 0])
	for si in 3:
		var col: VBoxContainer = cols[si]
		col.add_child(UIKit.section(["Abilities", "Passives", "Survival"][si]))
		var list := UIKit.vbox(2); col.add_child(list)
		for id in DB.SKILL_ORDER[mine if si < 2 else DB.SHARED_SCHOOL]:
			if si == 2 or bool(DB.SKILLS[id].active) == (si == 0): row_of.call(list, String(id))
		var old := []                                                    # from before you had a class
		for sc in DB.SCHOOL_ORDER:
			if sc == mine or sc == DB.SHARED_SCHOOL: continue
			for id in DB.SKILL_ORDER[sc]:
				if si == 2 and G.skill_rank(id) > 0: old.append(String(id))
		if not old.is_empty():
			col.add_child(UIKit.section("From before")); var l2 := UIKit.vbox(2); col.add_child(l2)
			for id in old: row_of.call(l2, id)
	# ---- the one you are looking at
	var sd: Dictionary = DB.SKILLS[skill_sel]; var sr := G.skill_rank(skill_sel); var f := footer()
	var ic2 := SkillIcon.new().setup(skill_sel, 26); ic2.size_flags_vertical = Control.SIZE_SHRINK_CENTER; f.add_child(ic2)
	var v := UIKit.vbox(0); v.size_flags_horizontal = Control.SIZE_EXPAND_FILL; f.add_child(v)
	var head := "%s   rank %d of 3" % [String(sd.name), sr]
	if sd.active: head += "   %d mana, %s s cooldown" % [int(sd.mana), str(sd.cd)]
	v.add_child(UIKit.label(head))
	var now_v := str(sd.v[max(0, sr - 1)]); var nxt_v := str(sd.v[min(2, sr)])
	var dl := UIKit.note(String(sd.desc) % (now_v if sr > 0 else nxt_v) + ("" if sr == 0 or sr >= 3 else "  Next rank: %s." % nxt_v)); dl.custom_minimum_size.x = 200; v.add_child(dl)
	if sd.active and sr > 0:
		for i in G.BAR:
			var kb := UIKit.button(str(i + 1), func(): G.bind_skill(skill_sel, i); Sfx.play("ui_click"), "Pill"); kb.toggle_mode = true; kb.set_pressed_no_signal(String(G.skill_bar()[i]) == skill_sel); kb.tooltip_text = "Assign to key %d." % (i + 1); kb.size_flags_vertical = Control.SIZE_SHRINK_CENTER; f.add_child(kb)
	var why := G.can_learn(skill_sel)
	var lb := UIKit.button("Learn" if sr == 0 else ("Rank up" if sr < 3 else "Mastered"), func(): Sfx.play("reward", 0.6) if G.learn(skill_sel) else Sfx.play("error"), "GoldButton"); lb.disabled = why != ""; lb.tooltip_text = why if why != "" else "Costs one skill point."; lb.size_flags_vertical = Control.SIZE_SHRINK_CENTER; f.add_child(lb)

# ------------------------------------------------------------------ professions
func _profs() -> void:
	## 0.90.0: the professions, as the second view of the Skills page (P opens it). The five down the left, each with its level; on the right,
	## the one you picked and its three forks: at levels 3, 6 and 10 you choose one perk of two.
	var cols := columns([190, 0]); var left: VBoxContainer = cols[0]; var right: VBoxContainer = cols[1]
	for id in DB.PROF_ORDER:
		var pd: Array = DB.PROFS[id]; var lv := G.prof_level(id); var span := G.prof_span(id)
		var bt := Button.new(); bt.theme_type_variation = "Slot"; bt.focus_mode = Control.FOCUS_NONE; bt.toggle_mode = true; bt.set_pressed_no_signal(id == prof_sel); bt.custom_minimum_size = Vector2(184, 36)
		bt.pressed.connect(func(): prof_sel = id; Sfx.play("ui_click", 0.6); rebuild())
		var hb := UIKit.hbox(6); hb.mouse_filter = Control.MOUSE_FILTER_IGNORE; hb.set_anchors_preset(Control.PRESET_FULL_RECT); hb.offset_left = 6; hb.offset_right = -6; bt.add_child(hb)
		var ic := UIKit.icon_rect(String(pd[1])); ic.size_flags_vertical = Control.SIZE_SHRINK_CENTER; hb.add_child(ic)
		var v := UIKit.vbox(0); v.size_flags_horizontal = Control.SIZE_EXPAND_FILL; v.alignment = BoxContainer.ALIGNMENT_CENTER; v.mouse_filter = Control.MOUSE_FILTER_IGNORE; hb.add_child(v)
		var top := UIKit.hbox(4); top.mouse_filter = Control.MOUSE_FILTER_IGNORE; v.add_child(top); var nl := UIKit.label(String(pd[0]), "Strong"); nl.mouse_filter = Control.MOUSE_FILTER_IGNORE; top.add_child(nl); top.add_child(UIKit.spacer())
		var ll := UIKit.label("Lv %d" % lv, "Soft"); ll.mouse_filter = Control.MOUSE_FILTER_IGNORE; top.add_child(ll)
		var bar := UIKit.bar("bar_xp", 100, 5); bar.mouse_filter = Control.MOUSE_FILTER_IGNORE; bar.value = 1.0 if lv >= DB.PROF_MAX else float(span[0]) / float(maxi(1, int(span[1]))); v.add_child(bar)
		var waiting := false
		for ti in DB.PROF_TIERS.size():
			if lv >= int(DB.PROF_TIERS[ti]) and not G.perks_of(id, ti).any(func(k): return G.has_prof_perk(k)): waiting = true
		if waiting: var dot := UIKit.chip("!", "Warn"); dot.mouse_filter = Control.MOUSE_FILTER_IGNORE; dot.size_flags_vertical = Control.SIZE_SHRINK_CENTER; hb.add_child(dot)
		left.add_child(bt)
	var id := prof_sel; var pd: Array = DB.PROFS[id]; var lv := G.prof_level(id); var span := G.prof_span(id)
	var lvl_l := UIKit.label("level %d of %d" % [lv, DB.PROF_MAX] if lv < DB.PROF_MAX else "mastered", "Soft"); lvl_l.tooltip_text = "%s\n%s" % [String(pd[2]), String(DB.PROF_EACH[id])]; lvl_l.mouse_filter = Control.MOUSE_FILTER_STOP
	var ph := UIKit.section(String(pd[0]), lvl_l); ph.tooltip_text = lvl_l.tooltip_text; right.add_child(ph)      # 0.90.0: what it is and what each level gives are in the tooltip; the page shows how far along you are
	if lv < DB.PROF_MAX:
		var xr := UIKit.hbox(6); right.add_child(xr); var xb := UIKit.bar("bar_xp", 120, 6); xb.size_flags_horizontal = Control.SIZE_EXPAND_FILL; xb.size_flags_vertical = Control.SIZE_SHRINK_CENTER; xb.value = float(span[0]) / float(maxi(1, int(span[1]))); xr.add_child(xb)
		xr.add_child(UIKit.label("%d / %d to level %d" % [int(span[0]), int(span[1]), lv + 1], "Caption"))
	var plist := UIKit.vbox(3); right.add_child(UIKit.fill(plist)); right = plist      # three forks do not fit on one page: they scroll
	for ti in DB.PROF_TIERS.size():
		var need: int = int(DB.PROF_TIERS[ti]); var open: bool = lv >= need; var picked: bool = G.perks_of(id, ti).any(func(k): return G.has_prof_perk(k))
		right.add_child(UIKit.section("Level %d: choose one" % need, UIKit.label("chosen" if picked else ("ready" if open else "locked"), "Green" if picked else ("Warn" if open else "Soft"))))
		for k in G.perks_of(id, ti):                                      # one row each: what it is called, what it does, and the choice
			var pk: Array = DB.PROF_PERKS[k]; var mine := G.has_prof_perk(k); var why := G.perk_why(k)
			var cd := UIKit.card(0); var row := UIKit.hbox(8); cd[1].add_child(row)
			if mine: cd[0].theme_type_variation = "CardOn"
			var v := UIKit.vbox(-3); v.size_flags_horizontal = Control.SIZE_EXPAND_FILL; v.custom_minimum_size.x = 200; row.add_child(v)
			v.add_child(UIKit.label(String(pk[2]), "Strong" if (mine or why == "") else "Soft")); var ds := UIKit.note(String(pk[3])); ds.custom_minimum_size.x = 200; v.add_child(ds)
			if mine: var yl := UIKit.icon_label("check", "Yours", "Green"); yl.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(yl)
			elif why == "":
				var cb := UIKit.button("Choose", func(): if G.pick_perk(k): Sfx.play("confirm"); G.toast.emit("%s: %s" % [String(pd[0]), String(pk[2])], "star"), "GoldButton"); cb.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(cb)
			right.add_child(cd[0])

var goal_tab := "Today"
func _goals() -> void:
	## Everything there is to aim at: the day's three goals, the long milestones, the island sets, and the story so far.
	var ready: int = G.milestones().filter(func(m): return m.ready).size()
	var pills := UIKit.hbox(3); pills_here(pills)
	for t in ["Today", "Milestones", "Sets", "Story"]:
		var bt := UIKit.button(t + ("  %d" % ready if t == "Milestones" and ready > 0 else ""), func(): goal_tab = t; rebuild(), "Pill"); bt.toggle_mode = true; bt.set_pressed_no_signal(t == goal_tab); pills.add_child(bt)

	match goal_tab:
		"Today": _goals_today()
		"Milestones": _goals_miles()
		"Sets": _goals_sets()
		"Story": _journal()

func _goals_today() -> void:
	var cols := columns([300, 0]); var lc: VBoxContainer = cols[0]; var r: VBoxContainer = cols[1]; var t := G.today()
	var l := UIKit.vbox(3); lc.add_child(UIKit.fill(l))
	l.add_child(UIKit.section("Today's goals", UIKit.label("reset every morning", "Soft")))
	for g in t.goals:
		var cd := UIKit.card(1); l.add_child(cd[0]); var row := UIKit.hbox(6); cd[1].add_child(row)
		row.add_child(UIKit.icon_rect("check" if g.done else "star")); var tl := UIKit.label(String(g.text), "Soft" if g.done else ""); tl.size_flags_horizontal = Control.SIZE_EXPAND_FILL; row.add_child(tl)
		row.add_child(UIKit.label("done" if g.done else (("%s of %s" % [Coin.s(min(int(g.prog), int(g.n))), Coin.s(int(g.n))]) if String(g.id) == "gold" else "%d of %d" % [min(int(g.prog), int(g.n)), int(g.n)]), "Green" if g.done else "Soft"))
		var bar := UIKit.bar("bar_xp", 100, 5); bar.value = clampf(float(g.prog) / float(g.n), 0.0, 1.0); cd[1].add_child(bar)
		cd[1].add_child(UIKit.label("Reward: %s gold, +%d reputation" % [Coin.s(int(g.gold)), int(g.rep)], "Soft"))
	l.add_child(UIKit.section("What to do next"))
	if G.state.journal < DB.JOURNAL.size(): l.add_child(UIKit.icon_label("star", DB.JOURNAL[G.state.journal][1])); l.add_child(UIKit.note(DB.JOURNAL[G.state.journal][2])); l.add_child(UIKit.label("Reward: " + G.reward_words(G.goal_reward(int(G.state.journal))), "Warn", true))
	else: l.add_child(UIKit.note("You have finished the journal. Keep exploring."))
	r.add_child(UIKit.section("Today's sales"))
	r.add_child(UIKit.kv("Cards sold", str(int(t.sold)))); r.add_child(UIKit.kv("Gold earned", Coin.s(int(t.gold)))); r.add_child(UIKit.kv("Best single sale", Coin.s(int(t.best)))); r.add_child(UIKit.kv("Customers lost", str(int(t.lost)), "" if int(t.lost) == 0 else "Warn")); r.add_child(UIKit.kv("Reputation", "%+d" % int(t.rep)))
	var y: Dictionary = G.state.get("yesterday", {})
	if not y.is_empty():
		r.add_child(UIKit.section("Yesterday")); r.add_child(UIKit.kv("Cards sold", str(int(y.get("sold", 0))))); r.add_child(UIKit.kv("Gold earned", Coin.s(int(y.get("gold", 0))))); r.add_child(UIKit.kv("Customers lost", str(int(y.get("lost", 0))))); r.add_child(UIKit.kv("Reputation", "%+d" % int(y.get("rep", 0))))
	r.add_child(UIKit.section("Special orders")); var no: int = G.orders().size()
	r.add_child(UIKit.note("From rank 2." if G.order_slots() == 0 else ("%d open at your Letter Box." % no)))

func _goals_miles() -> void:
	var list := GridContainer.new(); list.columns = 2; list.add_theme_constant_override("h_separation", 6); list.add_theme_constant_override("v_separation", 4); body.add_child(UIKit.fill(list))
	var ms := G.milestones(); ms.sort_custom(func(a, c): return int(a.ready) > int(c.ready))
	var n_ready: int = ms.filter(func(m): return m.ready).size()
	var all_row := UIKit.hbox(6); body.add_child(all_row); body.move_child(all_row, list.get_parent().get_index())      # above the list: the shop's milestones, claimed for the shop in one go
	var al := UIKit.label("Rewards go to the shop." if n_ready == 0 else "%d ready. Rewards go to the shop." % n_ready, "Soft"); al.size_flags_horizontal = Control.SIZE_EXPAND_FILL; al.clip_text = true; all_row.add_child(al)
	var ab := UIKit.button("Claim all for the shop", func(): Sfx.play("reward", 0.6) if int(G.claim_all_milestones().n) > 0 else Sfx.play("error"), "GoldButton" if n_ready > 0 else "Small"); ab.disabled = n_ready == 0; all_row.add_child(ab)
	for m in ms:
		var cd := UIKit.card(1); cd[0].size_flags_horizontal = Control.SIZE_EXPAND_FILL; list.add_child(cd[0])
		if m.ready: cd[0].theme_type_variation = "CardOn"
		var top := UIKit.hbox(5); cd[1].add_child(top); top.add_child(UIKit.label(String(m.name))); top.add_child(UIKit.label("%d of %d" % [min(int(m.step) + 1, int(m.steps)), int(m.steps)], "Soft")); top.add_child(UIKit.spacer())
		if int(m.next) < 0: top.add_child(UIKit.label("Complete", "Green")); cd[1].add_child(UIKit.note("%s %s" % [Coin.s(m.value) if String(m.id) == "earned" else str(int(m.value)), String(m.what)])); continue
		var bt := UIKit.button("Claim", func(): Sfx.play("reward", 0.6) if G.claim_milestone(String(m.id)) else Sfx.play("error"), "GoldButton" if m.ready else "Small"); bt.disabled = not m.ready; top.add_child(bt)
		var bar := UIKit.bar("bar_xp", 100, 5); bar.value = clampf(float(m.value) / float(m.next), 0.0, 1.0); cd[1].add_child(bar)
		cd[1].add_child(UIKit.note(("%s of %s %s" % [Coin.s(min(int(m.value), int(m.next))), Coin.s(int(m.next)), String(m.what)]) if String(m.id) == "earned" else "%d of %d %s" % [min(int(m.value), int(m.next)), int(m.next), String(m.what)]))
		cd[1].add_child(UIKit.note("Reward: %s gold, +%d reputation" % [Coin.s(int(m.gold)), int(m.rep)]))

func _goals_sets() -> void:
	var sn := UIKit.note("Print two of each kind of creature in a zone. A set gives 60 reputation, gold, and +5% on that zone's cards."); body.add_child(sn)
	var list := GridContainer.new(); list.columns = 3; list.add_theme_constant_override("h_separation", 6); list.add_theme_constant_override("v_separation", 4); body.add_child(UIKit.fill(list))
	for b in DB.BIOMES:
		var pr := G.set_progress(b); var done: bool = G.state.get("sets", []).has(b); var seen: bool = G.town(b).found
		var cd := UIKit.card(1); cd[0].size_flags_horizontal = Control.SIZE_EXPAND_FILL; list.add_child(cd[0])
		if done: cd[0].theme_type_variation = "CardOn"
		var top := UIKit.hbox(4); cd[1].add_child(top); var nl := UIKit.label(String(DB.BIOME[b].name) if seen else "Not yet visited"); nl.clip_text = true; nl.size_flags_horizontal = Control.SIZE_EXPAND_FILL; top.add_child(nl); top.add_child(UIKit.label("Complete" if done else "%d of %d" % [pr[0], pr[1]], "Green" if done else "Soft"))
		var bar := UIKit.bar("bar_xp", 100, 5); bar.value = float(pr[0]) / float(max(1, pr[1])); cd[1].add_child(bar)

func _journal() -> void:
	var cols := columns([280, 0]); var lcol: VBoxContainer = cols[0]; var rcol: VBoxContainer = cols[1]
	lcol.add_child(UIKit.section("What to do next"))
	if G.state.journal < DB.JOURNAL.size():
		var now: Array = DB.JOURNAL[G.state.journal]; var cd := UIKit.card(1); cd[0].theme_type_variation = "CardOn"; lcol.add_child(cd[0])
		cd[1].add_child(UIKit.icon_label("star", now[1])); cd[1].add_child(UIKit.note(now[2])); cd[1].add_child(UIKit.label("Reward: " + G.reward_words(G.goal_reward(int(G.state.journal))), "Warn", true))
	else: lcol.add_child(UIKit.note("You have finished the journal. Keep exploring."))
	lcol.add_child(UIKit.section("Done", UIKit.label("%d of %d" % [min(int(G.state.journal), DB.JOURNAL.size()), DB.JOURNAL.size()], "Soft")))
	var list := UIKit.vbox(1); lcol.add_child(UIKit.fill(list))
	for i in range(min(int(G.state.journal), DB.JOURNAL.size()) - 1, -1, -1): list.add_child(UIKit.icon_label("check", DB.JOURNAL[i][1], "Soft"))
	if int(G.state.journal) == 0: list.add_child(UIKit.label("None yet.", "Soft"))
	var right := UIKit.vbox(2); rcol.add_child(UIKit.section("%s, a %s" % [G.state.town_name, G.tier_name().to_lower()])); rcol.add_child(UIKit.fill(right))
	var st: Dictionary = G.state.stats
	for row in [["Day", G.state.day], ["Shop appeal", int(G.prosperity())], ["Bosses beaten", st.bosses], ["Chests opened", st.chests], ["Enemies and creatures killed", st.kills], ["Essence collected", int(st.get("essence", 0))], ["Cards imbued", int(st.get("opened", 0))], ["Cards printed", st.pressed], ["Cards sold", st.sold], ["Gold earned", st.earned], ["Zones visited", G.discovered_count()]]:
		var r := UIKit.hbox(); r.add_child(UIKit.label(row[0], "Soft")); r.add_child(UIKit.spacer()); r.add_child(UIKit.label(str(row[1]))); right.add_child(r)
	right.add_child(HSeparator.new())
	right.add_child(UIKit.label("Relics  (%d of 12)" % G.state.relics.size(), "Soft"))
	for rb in G.state.relics: right.add_child(UIKit.label("%s: %s" % [DB.RELICS[rb][0], DB.RELICS[rb][1]], "", true))
	right.add_child(UIKit.section("Keys"))
	right.add_child(UIKit.label("WASD move · left mouse attack · right mouse block · Space dash · E use · Q potion · R swap · F work · B build · H shop · Tab bag · C cards · K skills · P professions · J goals · M map", "Soft", true))
	var log: Array = G.state.get("tip_log", [])
	if not log.is_empty():
		right.add_child(HSeparator.new()); right.add_child(UIKit.label("Tips so far", "Soft"))
		for tp in log: right.add_child(UIKit.label("-  " + String(tp), "", true))

# ------------------------------------------------------------------ map
class MapLegend extends Control:
	## What the marks on the map mean: each mark as the map draws it, and a word or two. Two columns.
	## 0.92.0: the same pixel-art marks the map uses (UIKit.sprite "map_marks"), each set on whole pixels.
	var rows := []
	var cols := 2
	const SPR := {"road": "road", "track": "track", "sight": "ring", "goal": "flag", "camp": "camp", "mouth": "mouth", "boss": "boss", "dock": "blimp", "dock_far": "blimp_far",
		"shop": "house_shop", "lot": "house_lot", "home": "house_home", "ink0": "ink0", "ink1": "ink1", "ink2": "ink2", "ink3": "ink3", "you": "you_0"}
	func _draw() -> void:
		var f: Font = DB.fonts["Jersey10-Regular"]; var half := floorf(size.x / 2.0)
		for i in rows.size():
			var q := Vector2(7 + (i % 2) * half, 7 + (i / 2) * 15) if cols == 2 else Vector2(9, 7 + i * 13); var k := String(rows[i][0])
			if k == "inks":
				for n2 in 4:
					var t2: AtlasTexture = UIKit.sprite("map_marks", "ink%d" % n2)
					if t2 != null: draw_texture(t2, (q + Vector2(-7 + n2 * 4, -2)).round())
			else:
				var t: AtlasTexture = UIKit.sprite("map_marks", String(SPR.get(k, "house_home")))
				if t != null:
					var sz := t.get_size(); if k == "goal": draw_texture(t, (q - Vector2(1, 9)).round())
					else: draw_texture(t, (q - (sz / 2.0 if sz.x <= 15.0 else Vector2(7, sz.y / 2.0))).round())
			draw_string(f, q + Vector2(10 if cols == 2 else 13, 5), String(rows[i][1]), HORIZONTAL_ALIGNMENT_LEFT, -1, 14, Color("59483c"))

var map_region := -2                # which map the Map page shows: -2 the place you are in, 0 to 3 a whole region
var map_boss := ""                  # the zone whose boss you clicked
var map_inks := false               # whether the zone map shows where ink plants grow
func _boss_panel(right: VBoxContainer, b: String) -> void:
	## 0.71.0: what a boss is, how its fight goes, and what beating it gives. Shown when its mark on the map is clicked.
	var id := String(DB.ISLE_BOSS[b]); var beaten: bool = (G.state.get("routes", []) as Array).has(b); var lv := G.level_of(b) + 2
	right.add_child(UIKit.label(String(DB.ISLE_BOSS_NAME[b]), "Title"))
	right.add_child(UIKit.label("%s of %s  ·  level %d  ·  %s" % ["Region boss" if G.is_gate(b) else "Boss", String(DB.BIOME[b].name), lv, "beaten" if beaten else "not beaten"], "Gold" if beaten else "Caption", true))
	right.add_child(UIKit.label(String(DB.BOSS_KIT[id].text), "Soft", true))
	right.add_child(UIKit.label("%s: %s" % [String(DB.BOSS_SIG[id][1]), String(DB.BOSS_SIG[id][2])], "Soft", true))
	var names := []
	for uid in DB.BOSS_UNLOCK.get(b, []): names.append(String(DB.BUILDINGS[uid].name))
	var gives := "Plans: %s." % " and ".join(names)
	if G.is_gate(b) and G.region_of(b) < 3: gives += " A map of %s." % String(DB.REGION[G.region_of(b) + 1])
	right.add_child(UIKit.label(gives, "Green" if beaten else "Gold", true))
	right.add_child(UIKit.label("In its dungeon, past the camp." if G.has_dungeon(b) else "On its own ground, above ground.", "Caption", true))
func _map() -> void:
	var w = hud.world; var isle: String = w.isle_at(w.player.position if w.zone.is_empty() else w.return_pos)
	var h := UIKit.hbox(8); h.size_flags_vertical = Control.SIZE_EXPAND_FILL; body.add_child(h)
	var mv := MapView.new(); mv.world = w; mv.isle = isle; mv.region = maxi(-1, map_region); mv.boss_sel = map_boss; mv.show_inks = map_inks; mv.box = Vector2(306, 262); mv.custom_minimum_size = mv.box; mv.size_flags_vertical = Control.SIZE_SHRINK_CENTER; h.add_child(mv)
	mv.mouse_filter = Control.MOUSE_FILTER_STOP; mv.boss_picked.connect(func(zb: String): map_boss = zb; Sfx.play("ui_click", 0.6); rebuild())
	var right := UIKit.vbox(3); h.add_child(UIKit.fill(right))
	var tabs := GridContainer.new(); tabs.columns = 3; tabs.add_theme_constant_override("h_separation", 2); tabs.add_theme_constant_override("v_separation", 2); right.add_child(tabs)      # here, and each region you can reach (a region you have no map of is not shown at all); 0.90.0: in rows of three, so all five fit
	var tb := UIKit.button("Here", func(): map_region = -2; map_boss = ""; rebuild(), "Pill"); tb.disabled = map_region < 0; tabs.add_child(tb)
	for r in 4:
		if not G.region_open(r): continue
		var rb := UIKit.button(String(DB.REGION[r]).trim_prefix("The "), func(): map_region = r; map_boss = ""; rebuild(), "Pill"); rb.disabled = map_region == r; rb.tooltip_text = String(DB.REGION[r]); tabs.add_child(rb)
	if map_boss != "" and mv.zones().has(map_boss): _boss_panel(right, map_boss); right.add_child(UIKit.spacer())
	elif map_region >= 0:
		right.add_child(UIKit.label(String(DB.REGION[map_region]), "Title"))
		var zn := []
		for zb in mv.zones(): zn.append(String(DB.BIOME[zb].name))
		right.add_child(UIKit.label(", ".join(zn), "Soft", true)); right.add_child(UIKit.spacer())
	else:
		right.add_child(UIKit.label(w.isle_title(isle), "Title"))
		right.add_child(UIKit.label("Zones %d of 12  ·  relics %d of 12" % [G.discovered_count(), G.state.relics.size()], "Caption", true))
		if DB.BIOMES.has(isle):
			var lv := G.level_of(isle)
			right.add_child(UIKit.label(DB.BIOME[isle].blurb, "Soft", true))
			right.add_child(UIKit.label("Danger %d · for level %d and up · boss %d" % [lv, G.rec_level(lv), lv + 2], "Green" if G.state.player.level >= G.rec_level(lv) else "Red", true))
		elif isle == "city": right.add_child(UIKit.label("Home.", "Soft", true))
		elif isle == "arena": right.add_child(UIKit.label("The tournament ground.", "Soft", true))
		else: right.add_child(UIKit.label("Vault door: %d of 4 region relics." % G.gate_relics(), "Soft", true))
		right.add_child(UIKit.spacer(0, 4))
		right.add_child(UIKit.spacer())
	var lg := MapLegend.new(); lg.rows = [["you", "You"]]
	if isle == "city" and map_region < 0: lg.rows += [["home", "Your shop"], ["shop", "Shops"], ["lot", "Your properties and the North Gate"], ["dock", "Blimp dock"]]
	elif map_region >= 0 or DB.BIOMES.has(isle):
		lg.rows += [["boss", "Boss: click it"], ["dock", "Blimp station"], ["road", "Main road"]]
		if mv.unfound_stations() > 0: lg.rows.insert(lg.rows.size() - 1, ["dock_far", "Station not found yet"])      # 0.91.0
		if map_region < 0: lg.rows += [["goal", "Your task"], ["sight", "Places: %d of %d found" % [hud.world.places_found(isle), hud.world.places_in(isle)]]]      # 0.78.0: point at one for its name
		if map_region < 0: lg.rows.append(["camp", "Outposts: %d of %d found" % [hud.world.posts_found(isle), hud.world.posts_in(isle)]])      # 0.97.0
		if map_inks and map_region < 0: lg.rows.append(["inks", "Ink plants"])
	else: lg.rows.append(["dock", "Blimp dock"])
	lg.cols = 1; lg.custom_minimum_size = Vector2(0, 13 * lg.rows.size() + 2)
	if map_boss == "" or not mv.zones().has(map_boss):
		if DB.BIOMES.has(isle) and map_region < 0:
			right.add_child(UIKit.button("Ink plants: %s" % ("shown" if map_inks else "hidden"), func(): map_inks = not map_inks; Sfx.play("ui_click", 0.6); rebuild(), "Pill"))
		right.add_child(lg)
