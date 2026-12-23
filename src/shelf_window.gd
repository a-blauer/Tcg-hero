class_name ShelfWindow
extends GameWindow
## The shop's stock, and what you carry. 0.94.0: both are grids of small tiles, so a whole stock is seen at once, with filters by kind of
## goods. Pick a tile and the bar along the bottom says how many there are on each side and has the buttons that move them; a double click
## moves it at once (all of it into stock, or ten out). Store everything empties your bag into the stock in one go.
## Stations, staff and building work only from the stock.

const GROUPS := [["", "All"], ["mat", "Materials"], ["food", "Food"], ["ink", "Ink and paper"], ["made", "Crafted"]]
const FOOD := ["berries", "meat", "food", "dish1", "dish2", "dish3", "dish4", "wheat", "mushroom", "pumpkin", "coconut", "lotus", "glowcap", "barley", "pear", "chili", "yam", "starfruit", "frostberry"]
const INK := ["woad", "azurite", "lapis", "madder", "carmine", "marigold", "sulphur", "saffron", "soot", "jet", "paper", "ink_c", "ink_m", "ink_y", "ink_k", "gilt_leaf", "prism_glass", "moonsilver", "starglass"]
const MADE := ["sleeves", "binder", "playmat", "potion", "ingot", "steel", "mithril", "adamant", "leather", "scaleleather", "drakeleather", "frostleather", "cloth", "silk", "sunweave", "starweave", "sunthread", "starthread"]
var group := ""
var sel := ""                 # the item picked: an item id, "gold" or "essence"

class Tile extends Button:
	## One kind of goods as a small tile: its mark, its name and how many.
	var id := ""
	var n := ""
	var tint := Color.WHITE
	var picked := false
	var full := false
	func _init() -> void:
		custom_minimum_size = Vector2(112, 24); flat = true; focus_mode = Control.FOCUS_NONE
		for st in ["normal", "hover", "pressed", "focus", "disabled"]: add_theme_stylebox_override(st, StyleBoxEmpty.new())
		mouse_entered.connect(queue_redraw); mouse_exited.connect(queue_redraw)
	func _draw() -> void:
		var f: Font = DB.fonts["Jersey10-Regular"]; var r := Rect2(Vector2.ZERO, size)
		draw_rect(r, Color("fee0b8") if picked else (Color("f8ecd4") if is_hovered() else UIKit.PAPER_LO))
		draw_rect(r, UIKit.BRASS if picked else UIKit.LINE, false, 1.0)
		draw_texture(DB.icon(id), Vector2(3, 4), tint)
		var tw := f.get_string_size(n, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x
		var nm: String = "Gold" if id == "gold" else ("Essence" if id == "essence" else String(DB.ITEMS[id][0])); var room := size.x - tw - 28.0; var fs: int = CardView.fit(f, nm, room, [16, 15, 14, 13, 12, 11, 10])      # 1.9.0: and its name
		draw_string(f, Vector2(21, 16), nm, HORIZONTAL_ALIGNMENT_LEFT, room, fs, UIKit.INK)
		draw_string(f, Vector2(size.x - tw - 4, 17), n, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, Color("8a5a1a") if full else UIKit.INK)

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

func _name_of(id: String) -> String:
	if id == "gold": return "Gold"
	if id == "essence": return "Sealed essence"
	return String(DB.ITEMS[id][0])

func _tile(into: GridContainer, id: String, n: String, stock_side: bool, tint := Color.WHITE, full := false) -> void:
	var t := Tile.new(); t.id = id; t.n = n; t.tint = tint; t.full = full; t.picked = id == sel; into.add_child(t)
	t.tooltip_text = _name_of(id) + (" (the stock is full)" if full else "") + "\nDouble-click: " + ("take 10 into your bag." if stock_side else "store all of it.")
	t.pressed.connect(func(): sel = id; Sfx.play("ui_click", 0.4); rebuild())
	t.gui_input.connect(func(e: InputEvent):
		if e is InputEventMouseButton and e.double_click and e.button_index == MOUSE_BUTTON_LEFT: sel = id; (_take(id, 10) if stock_side else _store(id, -1)))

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
	var pills := UIKit.hbox(3); body.add_child(pills)
	for gp in GROUPS:
		var gb := UIKit.button(String(gp[1]), func(): group = String(gp[0]); Sfx.play("ui_click", 0.5); rebuild(), "Pill"); gb.toggle_mode = true; gb.set_pressed_no_signal(group == String(gp[0])); pills.add_child(gb)
	pills.add_child(UIKit.spacer())
	var any_bag: bool = G.purse() > 0 or not G.bag().packs.is_empty() or DB.ITEM_ORDER.any(func(i): return G.carried(i) > 0)
	var all_b := UIKit.button("Store everything", func():
		var res := G.put_away(); var gold := G.deposit_gold(); var n: int = int(res.essence) + gold
		for k in res.items: n += int(res.items[k])
		_do(n, "Your bag is empty."), "GoldButton")
	all_b.disabled = not any_bag; all_b.tooltip_text = "Put everything you are carrying, including your gold, into the shop's stock."; pills.add_child(all_b)
	var cols := columns([236, 0]); var left: VBoxContainer = cols[0]; var right: VBoxContainer = cols[1]
	# ---- your bag
	left.add_child(UIKit.section("Your bag", UIKit.label("%d of %d slots" % [G.slots_used(), G.bag_slots()], "Soft")))
	var mine := grid(2); var packs: Array = G.bag().packs
	if group == "" and G.purse() > 0: _tile(mine, "gold", Coin.s(G.purse()), false)
	if group == "" and not packs.is_empty(): _tile(mine, "essence", str(packs.size()), false, DB.ESSENCE_COL[int(G.bag_stacks()[0].g)])
	for id in DB.ITEM_ORDER:
		if G.carried(id) > 0 and (group == "" or group_of(id) == group): _tile(mine, id, str(G.carried(id)), false)
	if mine.get_child_count() == 0: left.add_child(UIKit.note("Your bag is empty." if not any_bag else "You have nothing of this kind.", "Soft"))
	left.add_child(UIKit.fill(mine, 60))
	# ---- the stock
	var n_ess: int = (G.state.get("packs", []) as Array).size()
	right.add_child(UIKit.section("In stock", UIKit.label("holds %d of each" % G.item_cap(), "Soft")))
	var theirs := grid(3)
	if group == "": _tile(theirs, "gold", Coin.s(int(G.state.gold)), true)
	if group == "" and n_ess > 0: _tile(theirs, "essence", str(n_ess), true, DB.ESSENCE_COL[int(G.essence_stacks()[0].g)], n_ess >= int(DB.ESSENCE_STOCK))
	var shown := 0
	for id in DB.ITEM_ORDER:
		if G.count(id) > 0 and (group == "" or group_of(id) == group): _tile(theirs, id, str(G.count(id)), true, Color.WHITE, G.count(id) >= G.item_cap()); shown += 1
	if shown == 0 and group != "": right.add_child(UIKit.note("There is nothing of this kind in stock.", "Soft"))
	right.add_child(UIKit.fill(theirs, 60))
	_action_bar()

func _action_bar() -> void:
	## The bar along the bottom: the item picked, how many on each side, and the buttons that move it.
	var f := footer()
	if sel == "" or (sel != "gold" and sel != "essence" and not DB.ITEMS.has(sel)):
		f.add_child(UIKit.label("Pick an item to store it or take it. Double-click to move it right away.", "Soft"))
		f.add_child(UIKit.spacer()); f.add_child(UIKit.button("Done", func(): hud.close_window(), "Primary")); return
	var ic := UIKit.icon_rect(sel); f.add_child(ic)
	if sel == "essence": ic.modulate = DB.ESSENCE_COL[int(G.bag_stacks()[0].g)] if not G.bag().packs.is_empty() else (DB.ESSENCE_COL[int(G.essence_stacks()[0].g)] if not (G.state.get("packs", []) as Array).is_empty() else Color.WHITE)
	var have := 0; var stock := 0
	match sel:
		"gold": have = G.purse(); stock = int(G.state.gold)
		"essence": have = G.bag().packs.size(); stock = (G.state.get("packs", []) as Array).size()
		_: have = G.carried(sel); stock = G.count(sel)
	var info := UIKit.vbox(0); f.add_child(info)
	info.add_child(UIKit.label(_name_of(sel), "Strong"))
	var cap_w := "" if sel == "gold" else (" of %d" % (int(DB.ESSENCE_STOCK) if sel == "essence" else G.item_cap()))
	info.add_child(UIKit.label("Bag %s  ·  stock %s%s" % [Coin.s(have) if sel == "gold" else str(have), Coin.s(stock) if sel == "gold" else str(stock), cap_w], "Caption"))
	f.add_child(UIKit.spacer())
	var steps: Array = [10, 100, -1] if sel == "gold" else ([-1] if sel == "essence" else [1, 10, -1])
	for k in steps:
		var sb := UIKit.button("Store all" if k < 0 else "Store %d" % k, func(): _store(sel, k), "Small")
		sb.disabled = have <= 0 or (k > 0 and (have < k * 10 if sel == "gold" else have < k)); sb.tooltip_text = "Gold in the shop is safe. You can lose the gold you are carrying if you are knocked out." if sel == "gold" else "Into the shop's stock."; f.add_child(sb)
	if sel != "essence":
		f.add_child(UIKit.spacer(6))
		for k in ([10, 100] if sel == "gold" else [1, 10]):
			var tb := UIKit.button("Take %d" % k, func(): _take(sel, k), "Small"); tb.disabled = stock <= 0 or (sel == "gold" and stock < k * 10); tb.tooltip_text = "Into your bag."; f.add_child(tb)
	f.add_child(UIKit.spacer(6)); f.add_child(UIKit.button("Done", func(): hud.close_window(), "Primary"))
