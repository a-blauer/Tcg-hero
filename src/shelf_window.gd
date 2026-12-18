class_name ShelfWindow
extends GameWindow
## The shop's stock, and what you carry. Left: your bag, and the buttons that put things away. Right: what is in stock, and the buttons that take things out.
## Stations, staff and building work only from the stock.

func _init(h) -> void:
	hud = h; frame("Shop stock", 604, 332); sub_label.text = "what your stations and staff work from"; rebuild()

func _row(into: VBoxContainer, id: String, name: String, n: int, tint := Color.WHITE) -> HBoxContainer:
	var row := UIKit.hbox(4); into.add_child(row)
	var ic := UIKit.icon_rect(id); ic.modulate = tint; row.add_child(ic)
	var nm := UIKit.label(name); nm.size_flags_horizontal = Control.SIZE_EXPAND_FILL; nm.clip_text = true; nm.tooltip_text = name; nm.mouse_filter = Control.MOUSE_FILTER_STOP; row.add_child(nm)
	var cl := UIKit.label("x%d" % n, "Strong"); cl.custom_minimum_size.x = 34; cl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT; row.add_child(cl)
	return row

func _do(moved: int, full_text: String) -> void:
	if moved > 0: Sfx.play("pickup", 0.6)
	else: Sfx.play("error", 0.7); G.toast.emit(full_text, "house")
	dirty = true

func refresh() -> void:
	var cols := columns([286, 0]); var left: VBoxContainer = cols[0]; var right: VBoxContainer = cols[1]
	# ---- your bag
	var packs: Array = G.bag().packs
	left.add_child(UIKit.section("Your bag", UIKit.label("%d of %d slots" % [G.slots_used(), G.bag_slots()], "Soft")))
	var mine := UIKit.vbox(2)
	if G.purse() > 0:                                                  # 0.75.0: the gold you carry goes in by hand too
		var gr := _row(mine, "gold", "Gold you carry", int(Coin.s(G.purse())))
		for k in [10, -1]:
			var gb := UIKit.button("Store all" if k < 0 else "Store %d" % k, func(): _do(G.deposit_gold(k * 10 if k > 0 else -1), "You carry no gold."), "Small"); gb.custom_minimum_size.x = 50; gb.disabled = k > 0 and G.purse() < k * 10
			gb.tooltip_text = "Gold in the shop is safe. Gold you carry is at risk when you are knocked out."; gr.add_child(gb)
	if not packs.is_empty():
		var er := _row(mine, "essence", "Sealed essence", packs.size(), DB.ESSENCE_COL[int(G.bag_stacks()[0].g)])
		var eb := UIKit.button("Store all", func(): _do(G.deposit_essence(), "The stock holds no more essence (%d). Imbue some at the Card Press." % int(DB.ESSENCE_STOCK)), "Small"); eb.custom_minimum_size.x = 50; er.add_child(eb)
	for id in DB.ITEM_ORDER:
		var n := G.carried(id)
		if n <= 0: continue
		var r := _row(mine, id, String(DB.ITEMS[id][0]), n)
		for k in [10, -1]:
			var pb := UIKit.button("Store all" if k < 0 else "Store %d" % k, func(): _do(G.deposit(id, k), "The stock holds no more %s (%d)." % [String(DB.ITEMS[id][0]).to_lower(), G.item_cap()]), "Small"); pb.custom_minimum_size.x = 50
			pb.disabled = k > 0 and n < k; r.add_child(pb)
	if mine.get_child_count() == 0: left.add_child(UIKit.note("Your bag is empty.", "Soft"))
	else: left.add_child(UIKit.fill(UIKit.scroll(mine, Vector2(270, 218))))
	# ---- the stock
	var n_ess: int = (G.state.get("packs", []) as Array).size()
	right.add_child(UIKit.section("In stock", UIKit.label("holds %d of each" % G.item_cap(), "Soft")))
	var theirs := UIKit.vbox(2)
	if n_ess > 0:
		var sr := _row(theirs, "essence", "Sealed essence", n_ess, DB.ESSENCE_COL[int(G.essence_stacks()[0].g)])
		var cap_l := UIKit.label("of %d" % int(DB.ESSENCE_STOCK), "Soft"); cap_l.custom_minimum_size.x = 92; cap_l.tooltip_text = "Used at the Card Press."; cap_l.mouse_filter = Control.MOUSE_FILTER_STOP; sr.add_child(cap_l)
	var gs := _row(theirs, "gold", "The shop's gold", int(Coin.s(int(G.state.gold))))
	for k in [10, 100]:
		var tg := UIKit.button("Take %d" % k, func(): _do(G.withdraw_gold(k * 10), "The shop has no gold to take."), "Small"); tg.custom_minimum_size.x = 44; tg.disabled = int(G.state.gold) < k * 10; gs.add_child(tg)
	for id in DB.ITEM_ORDER:
		var n := G.count(id)
		if n <= 0: continue
		var r := _row(theirs, id, String(DB.ITEMS[id][0]), n)
		for k in [1, 10]:
			var tb := UIKit.button("Take %d" % k, func(): _do(G.withdraw(id, k), "Your bag has no room for more %s." % String(DB.ITEMS[id][0]).to_lower()), "Small"); tb.custom_minimum_size.x = 44
			tb.disabled = n < k; tb.tooltip_text = "Take %d into your bag." % k; r.add_child(tb)
	right.add_child(UIKit.fill(UIKit.scroll(theirs, Vector2(280, 218))))
	var f := footer(); f.add_child(UIKit.spacer())      # 0.90.0: the line about the stock is the window's own subtitle; it is not said twice
	f.add_child(UIKit.button("Done", func(): hud.close_window(), "Primary"))
