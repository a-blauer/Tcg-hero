class_name TradeWindow
extends GameWindow
## Buying and selling with one of the eight towns.

var biome := ""
var fee := 0.0
var tab := "Buy cards"
var sel := 0
var tabs_box: HBoxContainer

var mode := "all"         # "cards": the Collectors' Exchange; "goods": the market stall; "all": both, as the old island traders were

func cover() -> String: return "red"
func _init(h, b: String, f: float, m := "all") -> void:
	hud = h; biome = b; fee = f; mode = m
	if mode == "goods": tab = "Goods"
	frame({"cards": "Collectors' Exchange", "goods": "Hesper's Stall"}.get(mode, "Market"), 604, 332); rebuild()

func refresh() -> void:
	var t := G.town(biome)
	sub_label.text = "card dealer" if mode != "goods" else "seeds and materials"
	if mode == "cards": DeskTown.exchange(self, t, DB.SHOPS["exchange"]); return      # 1.18.0: the two on the square are laid out as what they are
	if mode == "goods": DeskSeeds.page(self, t, DB.SHOPS["market"]); return      # test 2: her seeds first, and what she buys on the other page
	var tabs: Array = {"cards": [], "goods": []}.get(mode, ["Buy cards", "Goods"])
	if not tabs.is_empty():
		var tb := UIKit.hbox(3); body.add_child(tb)
		for n in tabs:
			var bt := UIKit.button(n, func(): tab = n; sel = 0; rebuild(), "Pill"); bt.toggle_mode = true; bt.set_pressed_no_signal(n == tab); tb.add_child(bt)
	match tab:
		"Buy cards": _buy(t)
		"Goods": _goods(t)

func _keeper(left: VBoxContainer, t: Dictionary, lines: Array) -> void:
	## Whose shop this is, on the dark plate down the left, as in every other shop on the square.
	var sh: Dictionary = DB.SHOPS["exchange" if tab != "Goods" else "market"]
	var pc := PanelContainer.new(); pc.theme_type_variation = "Hero"; pc.size_flags_vertical = Control.SIZE_EXPAND_FILL; left.add_child(pc); var v := UIKit.vbox(4); pc.add_child(v)
	var plate := PanelContainer.new(); plate.theme_type_variation = "Well"; plate.add_child(BuildingWindow.keeper_face(sh, 3)); v.add_child(plate)
	v.add_child(UIKit.label(String(sh.keeper), "LightStrong")); v.add_child(UIKit.note("\"%s\"" % String(sh.hello), "Dim"))
	v.add_child(UIKit.spacer(0, 2))
	if tab != "Goods": v.add_child(UIKit.status("Standing: %s" % ["New", "Known", "Trusted", "Favored"][clampi(int(t.rep) / 1500, 0, 3)], "good" if int(t.rep) >= 1500 else "off"))
	if mode != "all":
		for ln in lines: v.add_child(UIKit.note(String(ln), "CaptionLight"))

static func town_match(b: String) -> Dictionary:
	## A friendly match against an island's trader. Win the first of the day and they hand over a card.
	var lv := G.level_of(b); var deck := Ring.npc_deck(b, hash([G.state.seed, G.state.day, b])); var who: String = DB.TRADERS[b][0]
	return {"name": who, "deck": deck, "skill": clampf(0.1 + 0.09 * lv, 0.2, 1.0), "actor": "actors/merchant", "on_end": func(w: int) -> Array:
		var tn := G.town(b)
		if w != 0: return ["%s shuffles the deck. \"Same time tomorrow?\"" % who]
		var lines := ["%s pays %s gold." % [who, Coin.s(15 * lv)]]; G.gain(15 * lv); tn.rep = int(tn.rep) + 120
		if int(G.state.duel_day.get(b, -1)) != int(G.state.day):
			G.state.duel_day[b] = int(G.state.day); var c: Dictionary = deck[randi() % deck.size()]
			if c.has("spell"): G.grant_spell(String(c.spell)); lines.append("Your first win of the day here. You win %s." % String(Ring.SPELLS[String(c.spell)].name))      # a spell card from their deck has no creature on it
			else:
				var card := G.make_card({"sp": c.sp, "v": c.v, "mods": [], "lvl": 1}); lines.append("Your first win of the day here. You win %s." % G.inst_name(card))
		return lines}

func _buy(t: Dictionary) -> void:
	## Three columns: whose shop it is, what is for sale today, and the card you are looking at with its price and the button that buys it.
	var cols := columns([128, 0, 140]); _keeper(cols[0], t, ["Restocked every morning."])
	var mid: VBoxContainer = cols[1]
	mid.add_child(UIKit.section("For sale today", UIKit.label("%d card%s" % [t.stock.size(), "" if t.stock.size() == 1 else "s"], "Soft")))
	var g := grid(6)
	for c in t.stock:
		var th := CardThumb.new().setup(c, "card"); th.selected = int(c.uid) == sel
		th.tooltip_text = "%s\nCosts %s gold" % [G.inst_name(c), Coin.s(G.buy_price(c, biome, fee))]
		th.pressed.connect(func(): sel = int(c.uid); rebuild()); g.add_child(th)
	if t.stock.is_empty(): mid.add_child(UIKit.note("Sold out for today."))
	else: mid.add_child(UIKit.scroll(g, Vector2(276, 220 if mode != "all" else 194)))
	var right: VBoxContainer = cols[2]
	var c = G.find(t.stock, sel); var cv := CardView.new(); cv.size_flags_horizontal = Control.SIZE_SHRINK_CENTER; right.add_child(cv)
	if c == null:
		cv.face_down = true; var pick := UIKit.label("Pick a card to see it.", "Soft"); pick.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; right.add_child(pick); return
	cv.show_card(c)
	var p := G.buy_price(c, biome, fee); var short: int = p - int(G.funds())
	var b := UIKit.button("Buy for %s gold" % Coin.s(p) if short <= 0 else "You need %s more gold" % Coin.s(short), func(): if G.buy_card(c, biome, fee): sel = 0; Sfx.play("coin"), "Primary"); b.disabled = short > 0; b.tooltip_text = "Costs %s gold. You have %s." % [Coin.s(p), Coin.s(int(G.funds()))]; right.add_child(b)

func _goods(t: Dictionary) -> void:
	## Whose stall it is, what they sell today, and what they will take off your hands.
	var cols := columns([128, 0, 0]); _keeper(cols[0], t, ["Restocked every morning."])
	var left: VBoxContainer = cols[1]; left.add_child(UIKit.section("For sale today"))
	var buy := UIKit.vbox(2)
	for id in t.goods:
		var row := UIKit.hbox(); var price := int(G.goods_price(id) * (1.0 + fee)); var n_left := int(t.goods[id])
		var il := UIKit.icon_label(id, String(DB.ITEMS[id][0])); il.size_flags_horizontal = Control.SIZE_EXPAND_FILL; row.add_child(il); row.add_child(UIKit.label("%d left" % n_left, "Caption"))
		var b := UIKit.button("Buy  %s" % Coin.s(price), func():
			if G.funds() >= Coin.q(price) and int(t.goods[id]) > 0 and G.bag_room(id) > 0: G.spend(price); t.goods[id] = int(t.goods[id]) - 1; G.bag_add(id, 1); Sfx.play("coin", 0.6), "Small")      # what you buy goes in your bag
		b.disabled = G.funds() < Coin.q(price) or n_left <= 0 or G.bag_room(id) <= 0; b.tooltip_text = "Your bag is full." if G.bag_room(id) <= 0 else "It goes in your bag."; b.icon = DB.icon("gold"); b.custom_minimum_size.x = 70; row.add_child(b); buy.add_child(row)
	left.add_child(UIKit.fill(buy))
	var right: VBoxContainer = cols[2]; right.add_child(UIKit.section("Sell from your bag"))
	var list := UIKit.vbox(2)
	for id in DB.ITEM_ORDER:
		if G.carried(id) <= 0 or not DB.SELL_PRICE.has(id): continue
		var row := UIKit.hbox(); var price := int(max(1.0, DB.SELL_PRICE[id] * (1.0 - fee) * (0.6 if not String(id).begins_with("dish") else 1.0)))      # 1.13.0: what is gathered is for making things with: it sells for little
		# Materials are worth less than a gold piece each, so the stall buys them by the lot: the fewest that come to whole gold (ten wood for 1, five ore for 2).
		var lot := 10; var a_g := 10; var b_g := price
		while b_g != 0: var t_g := b_g; b_g = a_g % b_g; a_g = t_g
		lot = 10 / a_g; var lot_gold := price * lot; var have_n: int = G.carried(id)
		if price >= 10: lot = 1; lot_gold = Coin.q(price); price = lot_gold      # worth a gold piece or more: sold one at a time, at the nearest whole gold
		var il := UIKit.icon_label(id, String(DB.ITEMS[id][0])); il.size_flags_horizontal = Control.SIZE_EXPAND_FILL; row.add_child(il); row.add_child(UIKit.label("x%d  ·  %d for %s" % [have_n, lot, Coin.s(lot_gold)], "Caption"))
		var one := UIKit.button("Sell %d" % lot, func(): G.bag_add(id, -lot); G.gain(lot_gold); Sfx.play("coin", 0.5), "Small"); one.tooltip_text = "Sell %d for %s gold." % [lot, Coin.s(lot_gold)]; one.disabled = have_n < lot; row.add_child(one)
		var n: int = (have_n / lot) * lot
		var ten := UIKit.button("Sell all", func(): G.bag_add(id, -n); G.gain(price * n); Sfx.play("coin", 0.5), "Small"); ten.tooltip_text = "Sell %d for %s gold." % [n, Coin.s(price * n)] if n > 0 else "You need %d to sell." % lot; ten.custom_minimum_size.x = 44; ten.disabled = n < lot * 2; row.add_child(ten)
		list.add_child(row)
	if list.get_child_count() == 0: right.add_child(UIKit.note("You have nothing to sell. You can only sell what you are carrying.", "Soft"))
	right.add_child(UIKit.fill(list))
