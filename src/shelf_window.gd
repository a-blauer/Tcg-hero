class_name ShelfWindow
extends GameWindow
## The shop's stock, and what you carry. 0.94.0: both are grids of small tiles, so a whole stock is seen at once, with filters by kind of
## goods. Pick a tile and the bar along the bottom says how many there are on each side and has the buttons that move them; a double click
## moves it at once (all of it into stock, or ten out). Store everything empties your bag into the stock in one go.
## Stations, staff and building work only from the stock. 1.18.0: your open bag, and the storeroom's shelves (DeskStock).

const GROUPS := [["", "All"], ["mat", "Materials"], ["food", "Food"], ["ink", "Ink and paper"], ["made", "Crafted"]]
const FOOD := ["berries", "meat", "food", "dish1", "dish2", "dish3", "dish4", "wheat", "mushroom", "pumpkin", "coconut", "lotus", "glowcap", "barley", "pear", "chili", "yam", "starfruit", "frostberry"]
const INK := ["woad", "azurite", "lapis", "madder", "carmine", "marigold", "sulphur", "saffron", "soot", "jet", "paper", "ink_c", "ink_m", "ink_y", "ink_k", "gilt_leaf", "prism_glass", "moonsilver", "starglass"]
const MADE := ["sleeves", "binder", "playmat", "potion", "ingot", "steel", "mithril", "adamant", "leather", "scaleleather", "drakeleather", "frostleather", "cloth", "silk", "sunweave", "starweave", "sunthread", "starthread"]
var group := ""
var sel := ""                 # the item picked: an item id, "gold" or "essence"

func cover() -> String: return "brown"
func _init(h) -> void:
	hud = h; frame("Shop stock", 604, 332); sub_label.text = "what your stations and staff use"
	if G.purse() > 0: sel = "gold"
	else:
		for id in DB.ITEM_ORDER:                                  # something you carry to put away, else the first thing in stock
			if G.carried(id) > 0 and not DB.KEEP.has(id): sel = id; break
		if sel == "":
			for id in DB.ITEM_ORDER:
				if G.count(id) > 0: sel = id; break
	rebuild()

static func group_of(id: String) -> String:
	if FOOD.has(id): return "food"
	if INK.has(id): return "ink"
	if MADE.has(id): return "made"
	return "mat"

func _do(moved: int, full_text: String) -> void:
	if moved > 0: Sfx.play("pickup", 0.6)
	else: Sfx.play("error", 0.7); G.toast.emit(full_text, "house")
	dirty = true

func _name_of(id: String) -> String: return DeskStock.name_of(id)
func _cell(id: String, n: String, stock_side: bool, tint := Color.WHITE, full := false) -> Dictionary:
	return {"id": id, "n": n, "tint": tint, "full": full, "on": id == sel, "pick": func(): sel = id; Sfx.play("ui_click", 0.4); rebuild(), "twice": func(): sel = id; (_take(id, 10) if stock_side else _store(id, -1)),
		"tip": _name_of(id) + (" (the stock is full)" if full else "") + "\nDouble-click: " + ("take 10 into your bag." if stock_side else "store all of it.")}

func _store(id: String, k: int) -> void:
	match id:
		"gold": _do(G.deposit_gold(k * 10 if k > 0 else -1), "You are not carrying any gold.")
		"essence": _do(G.deposit_essence(), "The stock cannot hold any more essence (%d). Imbue some at the Imbuing Altar." % int(DB.ESSENCE_STOCK))
		_: _do(G.deposit(id, k), "The stock cannot hold any more %s (%d)." % [_name_of(id).to_lower(), G.item_cap()])

func _take(id: String, k: int) -> void:
	match id:
		"gold": _do(G.withdraw_gold(k * 10), "The shop has no gold to take.")
		"essence": pass
		_: _do(G.withdraw(id, k), "Your bag has no room for more %s." % _name_of(id).to_lower())

func refresh() -> void:
	var st := Desk.page(self, "stock"); var pills := UIKit.hbox(3); Desk.put(st, pills, Vector2(8, 3), Vector2(593, 20))
	for gp in GROUPS:
		var gb := UIKit.button(String(gp[1]), func(): group = String(gp[0]); Sfx.play("ui_click", 0.5); rebuild(), "Pill"); gb.toggle_mode = true; gb.set_pressed_no_signal(group == String(gp[0])); pills.add_child(gb)
	pills.add_child(UIKit.spacer())
	var any_bag: bool = G.purse() > 0 or not G.bag().packs.is_empty() or DB.ITEM_ORDER.any(func(i): return G.carried(i) > 0)
	var all_b := UIKit.button("Store everything", func():
		var res := G.put_away(); var gold := G.deposit_gold(); var n: int = int(res.essence) + gold
		for k in res.items: n += int(res.items[k])
		_do(n, "Your bag is empty."), "GoldButton")
	all_b.disabled = not any_bag; all_b.tooltip_text = "Put everything you are carrying, including your gold, into the shop's stock."; pills.add_child(all_b)
	# ---- your bag
	var mine := []; var packs: Array = G.bag().packs
	if group == "" and G.purse() > 0: mine.append(_cell("gold", Coin.s(G.purse()), false))
	if group == "" and not packs.is_empty(): mine.append(_cell("essence", str(packs.size()), false, DB.ESSENCE_COL[int(G.bag_stacks()[0].g)]))
	for id in DB.ITEM_ORDER: if G.carried(id) > 0 and (group == "" or group_of(id) == group): mine.append(_cell(id, str(G.carried(id)), false))
	DeskStock.bag(self, st, mine, "Your bag is empty." if not any_bag else "You carry nothing of this kind.")
	# ---- the stock: what there is, then what your stations want and there is none of
	Desk.words(st, "In stock", Vector2(232, 27), 90, "LightStrong", 15); Desk.words(st, "holds %d of each" % G.item_cap(), Vector2(440, 28), 154, "Dim", 13, HORIZONTAL_ALIGNMENT_RIGHT); var theirs := []; var n_ess: int = (G.state.get("packs", []) as Array).size()
	if group == "": theirs.append(_cell("gold", Coin.s(int(G.state.gold)), true))
	if group == "" and n_ess > 0: theirs.append(_cell("essence", str(n_ess), true, DB.ESSENCE_COL[int(G.essence_stacks()[0].g)], n_ess >= int(DB.ESSENCE_STOCK)))
	for id in DB.ITEM_ORDER: if G.count(id) > 0 and (group == "" or group_of(id) == group): theirs.append(_cell(id, str(G.count(id)), true, Color.WHITE, G.count(id) >= G.item_cap()))
	var want := DeskStock.needs()
	for id in DB.ITEM_ORDER:
		if want.has(id) and G.count(id) <= 0 and (group == "" or group_of(id) == group): var q := _cell(id, "0", true); q["none"] = true; q.tip = "%s: none in stock.\n%s" % [_name_of(id), "You need it to build." if String(want[id]) == "" else "Your %s uses it." % String(want[id])]; theirs.append(q)
	DeskStock.shelves(st, Rect2(230, 46, 368, 226), 3, 118.0, 25.0, theirs, 0, true)
	_action_bar()

func _action_bar() -> void:
	## The bar along the bottom: the item picked, how many on each side, and the buttons that move it.
	if sel == "" or (sel != "gold" and sel != "essence" and not DB.ITEMS.has(sel)): DeskStock.bar(self, "", "", "", []); return
	var have := 0; var stock := 0
	match sel:
		"gold": have = G.purse(); stock = int(G.state.gold)
		"essence": have = G.bag().packs.size(); stock = (G.state.get("packs", []) as Array).size()
		_: have = G.carried(sel); stock = G.count(sel)
	var gold: bool = sel == "gold"; var steps := []
	for k in ([10, 100, -1] if gold else ([-1] if sel == "essence" else [1, 10, -1])):
		steps.append(["Store all" if k < 0 else "Store %d" % k, have > 0 and (k < 0 or have >= (k * 10 if gold else k)), func(): _store(sel, k), "Gold in the shop is safe. You can lose the gold you are carrying if you are knocked out." if gold else "Into the shop's stock."])
	if sel != "essence":
		steps.append("")
		for k in ([10, 100] if gold else [1, 10]): steps.append(["Take %d" % k, stock > 0 and (not gold or stock >= k * 10), func(): _take(sel, k), "Into your bag."])
	DeskStock.bar(self, sel, "Bag %s" % (Coin.s(have) if gold else str(have)), "stock %s%s" % [Coin.s(stock) if gold else str(stock), "" if gold else " of %d" % (int(DB.ESSENCE_STOCK) if sel == "essence" else G.item_cap())], steps)
