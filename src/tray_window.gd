class_name TrayWindow
extends GameWindow
## 0.61.1: the Finished Cards bin in the back room. Every card that comes off the Card Cutter waits here: nothing takes it for a case,
## a pack or the bargain bin until you have said where it goes. From here a card goes into the shop's storage, or into your deck.
## 0.88.0: or, with Restock on, whoever is at the counter puts the cards that match a filter on sale as they come in.
var pick := 0
var tab := "Cards"

func cover() -> String: return "brown"
func _init(h) -> void:
	hud = h; frame("Finished cards", 604, 332); sub_label.text = "new cards from the Card Cutter"; rebuild()

func refresh() -> void:
	var cards: Array = G.fresh_cards(); var rs: Dictionary = G.restock()
	if tab == "Restock": _restock(rs, cards); return
	var cols := columns([0, 190]); var left: VBoxContainer = cols[0]; var right: VBoxContainer = cols[1]
	_pills(left, rs)
	left.add_child(UIKit.section("In the bin: %d" % cards.size()))
	if cards.is_empty():
		left.add_child(UIKit.note("Empty. Finished cards show up here.", "Soft"))
		return
	left.add_child(UIKit.note("Restock puts matching cards on sale." if rs.on else "Send each card to storage or your deck.", "Soft"))
	var g := grid(8); var sel = null
	for c in cards:
		if int(c.uid) == pick: sel = c
	if sel == null: sel = cards[0]; pick = int(sel.uid)
	for c in cards:
		var th := CardThumb.new().setup(c, "card", "R" if (rs.on and G.restock_fits(c)) else ""); th.selected = int(c.uid) == pick
		if rs.on and G.restock_fits(c): th.tooltip_text += "\nMatches Restock: goes on sale when there is room."
		th.pressed.connect(func(): pick = int(c.uid); Sfx.play("ui_click", 0.5); rebuild()); g.add_child(th)
	left.add_child(UIKit.fill(g))
	var cv := CardView.new(); cv.size_flags_horizontal = Control.SIZE_SHRINK_CENTER; right.add_child(cv); cv.show_card(sel)
	var row := UIKit.hbox(4); right.add_child(row)
	var sb := UIKit.button("To storage", func(): G.tray_store(sel); Sfx.play("place", 0.6); rebuild(), "Small"); sb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sb.tooltip_text = "Moves it to the shop's storage. From there it can go in a case, a binder or a pack."; row.add_child(sb)
	var why: String = G.tray_deck_why(sel)
	var db := UIKit.button("To my deck", func():
		if G.tray_deck(sel): Sfx.play("reward", 0.5)
		else: Sfx.play("error", 0.5)
		rebuild(), "GoldButton")
	db.size_flags_horizontal = Control.SIZE_EXPAND_FILL; db.disabled = why != ""; db.tooltip_text = why if why != "" else "Adds it to your deck for the Ring. It will not be sold while it is there."; row.add_child(db)
	var f := footer(); f.add_child(UIKit.spacer())
	var all := UIKit.button("Send all %d to storage" % cards.size(), func(): G.tray_store_all(); Sfx.play("place", 0.6); rebuild(), "GoldButton"); f.add_child(all)

func _pills(left: VBoxContainer, rs: Dictionary) -> void:
	## 0.88.0: the cards in the bin, and the standing order to put them out. At the head of the left column, so the card on the right keeps its room.
	var pills := UIKit.hbox(3); left.add_child(pills)
	for t in ["Cards", "Restock"]:
		var bt := UIKit.button(t, func(): tab = t; Sfx.play("ui_click", 0.5); rebuild(), "Pill"); bt.toggle_mode = true; bt.set_pressed_no_signal(t == tab); pills.add_child(bt)
	pills.add_child(UIKit.spacer())
	var rc := UIKit.chip("Restock on" if rs.on else "Restock off", ("Good" if G.clerk() else "Warn") if rs.on else ""); rc.tooltip_text = _restock_words(rs); rc.mouse_filter = Control.MOUSE_FILTER_STOP; pills.add_child(rc)

func _restock_words(rs: Dictionary) -> String:
	if not rs.on: return "Off. Cards stay in the bin until you move them."
	if not G.clerk(): return "On, but nobody is at the counter to do it."
	return "On. Whoever is at the counter puts matching cards on sale."

func _restock(rs: Dictionary, cards: Array) -> void:
	## 0.88.0: the standing order. On or off, which rarities, and what price range, by the card's ticket.
	var cols := columns([252, 0]); var left: VBoxContainer = cols[0]; var right: VBoxContainer = cols[1]
	_pills(left, rs)
	left.add_child(UIKit.label(_restock_words(rs), ("Green" if G.clerk() else "Warn") if rs.on else "Soft", true))
	var ob := UIKit.button("Turn restock off" if rs.on else "Turn restock on", func(): G.set_restock("on", not rs.on); Sfx.play("confirm", 0.6); rebuild(), "Small" if rs.on else "Primary"); ob.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN; left.add_child(ob)
	left.add_child(UIKit.note("Matching cards go into a Display Case or Singles Binder that has room, or into the Bargain Bin if they are spare copies. The rest stay here."))
	var fits: int = cards.filter(func(c): return G.restock_fits(c)).size()
	left.add_child(UIKit.kv("In the bin now", "%d match, %d stay" % [fits, cards.size() - fits]))
	# ---- which rarities
	right.add_child(UIKit.section("Rarity"))
	var rrow := HFlowContainer.new(); rrow.add_theme_constant_override("h_separation", 3); rrow.add_theme_constant_override("v_separation", 3); right.add_child(rrow)
	for i in DB.RARITY.size():
		var on: bool = bool((rs.r as Array)[i])
		var pb := UIKit.button(String(DB.RARITY[i]), func():
			var r2: Array = (G.restock().r as Array).duplicate(); r2[i] = not bool(r2[i]); G.set_restock("r", r2); Sfx.play("ui_click", 0.6); rebuild(), "Pill")
		pb.toggle_mode = true; pb.set_pressed_no_signal(on); pb.add_theme_color_override("font_color", (DB.RARITY_COL[i] as Color).darkened(0.45)); pb.tooltip_text = "%s cards %s." % [String(DB.RARITY[i]), "go on sale" if on else "stay in the bin"]; rrow.add_child(pb)
	# ---- the price range, on the card's ticket
	right.add_child(UIKit.section("Price"))
	for k in [["lo", "At least"], ["hi", "At most"]]:
		var key := String(k[0]); var val: int = int(rs[key]); var at: int = maxi(0, G.RESTOCK_PRICES.find(val))
		var row := UIKit.hbox(6); right.add_child(row)
		var nl := UIKit.label(String(k[1])); nl.custom_minimum_size.x = 64; nl.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(nl)
		var less := UIKit.button("-", func(): G.set_restock(key, int(G.RESTOCK_PRICES[maxi(0, at - 1)])); Sfx.play("ui_click", 0.5); rebuild(), "Small"); less.disabled = at <= 0; less.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(less)
		var vl := UIKit.label("Any" if val <= 0 else "%d gold" % val, "Strong"); vl.custom_minimum_size.x = 64; vl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; vl.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(vl)
		var more := UIKit.button("+", func(): G.set_restock(key, int(G.RESTOCK_PRICES[mini(G.RESTOCK_PRICES.size() - 1, at + 1)])); Sfx.play("ui_click", 0.5); rebuild(), "Small"); more.disabled = at >= G.RESTOCK_PRICES.size() - 1; more.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(more)
	right.add_child(UIKit.note("Based on the price on the card's ticket. Any means no limit."))
