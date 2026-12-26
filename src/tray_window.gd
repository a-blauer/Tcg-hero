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
	var st := Desk.page(self, "bin_cards"); _pills(st, rs); var sel = null
	for c in cards:
		if int(c.uid) == pick: sel = c
	if sel == null and not cards.is_empty(): sel = cards[0]; pick = int(sel.uid)
	Desk.words(st, "In the bin: %d" % cards.size(), Vector2(14, 29), 120, "LightStrong", 15); Desk.words(st, "Restock puts matching cards on sale." if rs.on else "Send each card to storage or your deck.", Vector2(134, 30), 302, "Dim", 13, HORIZONTAL_ALIGNMENT_RIGHT)
	var g := Desk.thumbs(9, 6)
	for c in cards:
		var th := CardThumb.new().setup(c, "card", "R" if (rs.on and G.restock_fits(c)) else ""); th.selected = int(c.uid) == pick
		if rs.on and G.restock_fits(c): th.tooltip_text += "\nMatches Restock: goes on sale when there is room."
		th.pressed.connect(func(): pick = int(c.uid); Sfx.play("ui_click", 0.5); rebuild()); g.add_child(th)
	for k in range(cards.size(), 36): Desk.hole(g)
	keep_scroll(Desk.scroll(st, g, Vector2(14, 51), Vector2(424, 217)), floorf(cards.find(sel) / 9.0) * 55.0 - 60.0)
	if sel == null:
		var s := Desk.sheet(st, "note", Vector2(104, 116), Vector2(240, 66), "red"); Desk.words(s, "The bin is empty", Vector2(12, 7), 216, "Title", 17, HORIZONTAL_ALIGNMENT_CENTER); Desk.text(s, "Cards from the Card Cutter wait here until you send them on.", Vector2(12, 29), 216, "", 13, 2, HORIZONTAL_ALIGNMENT_CENTER)
		Desk.text(st, "Pick a card to look at it here.", Vector2(478, 116), 102, "Dim", 14, 3, HORIZONTAL_ALIGNMENT_CENTER)
	else: var cv := CardView.new(); Desk.put(st, cv, Vector2(461, 28)); cv.show_card(sel)
	var why: String = G.tray_deck_why(sel) if sel != null else "The bin is empty."
	Desk.key(st, "To storage", func(): G.tray_store(sel); Sfx.play("place", 0.6); rebuild(), Vector2(457, 255), Vector2(68, 20), "Small", "" if sel != null else "The bin is empty.", "Moves it to the shop's storage. From there it can go in a case, a binder or a pack.")
	Desk.key(st, "To my deck", func():
		if G.tray_deck(sel): Sfx.play("reward", 0.5)
		else: Sfx.play("error", 0.5)
		rebuild(), Vector2(529, 255), Vector2(72, 20), "GoldButton", why, "Adds it to your deck for the Ring. It will not be sold while it is there.")
	var f := footer(); f.add_child(UIKit.label("From storage, a card can go in a case, a binder or a pack.", "Soft")); f.add_child(UIKit.spacer())
	var all := UIKit.button("Send all %d to storage" % cards.size() if not cards.is_empty() else "Send all to storage", func(): G.tray_store_all(); Sfx.play("place", 0.6); rebuild(), "GoldButton"); all.disabled = cards.is_empty(); f.add_child(all)
func keep_scroll(sc: ScrollContainer, at: float) -> void:
	## The list opens with the card picked in view.
	sc.ready.connect(func(): _to.call_deferred(sc, at))
func _to(sc, at: float) -> void: if is_instance_valid(sc): sc.scroll_vertical = int(maxf(0.0, at))

func _pills(st: Control, rs: Dictionary) -> void:
	## 0.88.0: the cards in the bin, and the standing order to put them out.
	var pills := UIKit.hbox(3); Desk.put(st, pills, Vector2(8, 3), Vector2(593, 20))
	for t in ["Cards", "Restock"]:
		var bt := UIKit.button(t, func(): tab = t; Sfx.play("ui_click", 0.5); rebuild(), "Pill"); bt.toggle_mode = true; bt.set_pressed_no_signal(t == tab); pills.add_child(bt)
	pills.add_child(UIKit.spacer())
	var rc := UIKit.chip("Restock on" if rs.on else "Restock off", ("Good" if G.clerk() else "Warn") if rs.on else ""); rc.tooltip_text = _restock_words(rs); rc.mouse_filter = Control.MOUSE_FILTER_STOP; pills.add_child(rc)

func _restock_words(rs: Dictionary) -> String:
	if not rs.on: return "Cards stay in the bin until you move them."
	if not G.clerk(): return "On, but nobody is at the counter to do it."
	return "Whoever is at the counter puts matching cards on sale."

func _restock(rs: Dictionary, cards: Array) -> void:
	## 0.88.0: the standing order. On or off, which rarities, and what price range, by the card's ticket. 1.18.0: with the room there is on the shop
	## floor, and the cards in the bin now, those that match lit up.
	var st := Desk.bare(self); DeskBack.worktop(st, "top_walnut"); _pills(st, rs); var s := Desk.sheet(st, "note", Vector2(8, 29), Vector2(240, 136), "red")
	Desk.words(s, "Restock is on" if rs.on else "Restock is off", Vector2(14, 9), 212, "Title", 19); Desk.text(s, _restock_words(rs), Vector2(14, 32), 212, ("Green" if G.clerk() else "Warn") if rs.on else "Soft", 14, 2); Desk.key(s, "Turn restock off" if rs.on else "Turn restock on", func(): G.set_restock("on", not rs.on); Sfx.play("confirm", 0.6); rebuild(), Vector2(14, 62), Vector2(118, 24), "" if rs.on else "Primary")
	Desk.text(s, "Spare copies can go in the Bargain Bin. Cards with nowhere to go stay here.", Vector2(14, 94), 212, "", 14, 2); var f := footer(); f.add_child(UIKit.label("Matching cards go into a Display Case or a Singles Binder that has room.", "Soft")); f.add_child(UIKit.spacer())
	# ---- where they go, and the room there is
	var k := Desk.sheet(st, "note_kraft", Vector2(8, 172), Vector2(240, 101)); Desk.words(k, "Room on the shop floor", Vector2(14, 7), 212, "Strong", 15); var y := 26.0
	for q in [["market_stall", "Display Case"], ["singles_binder", "Singles Binder"], ["bargain_bin", "Bargain Bin"]]:
		var bs: Array = G.state.buildings.filter(func(b): return String(b.type) == String(q[0])); var room := 0; var cap := 0
		if String(q[0]) == "bargain_bin": cap = G.bin_cap(); room = maxi(0, cap - G.bin_cards().size())
		else: for b in bs: cap += G.case_cap(b); room += G.case_room(b)
		Desk.words(k, String(q[1]) + (" x%d" % bs.size() if bs.size() > 1 else ""), Vector2(14, y), 100, "", 14)
		if bs.is_empty(): Desk.words(k, "None built", Vector2(126, y), 100, "Soft", 13, HORIZONTAL_ALIGNMENT_RIGHT)
		else: Desk.bar(k, 1.0 - float(room) / maxf(1.0, cap), Vector2(108, y + 6), 56, 6); Desk.words(k, "full" if room <= 0 else "%d of %d free" % [room, cap], Vector2(168, y), 58, "Warn" if room <= 0 else "Green", 13, HORIZONTAL_ALIGNMENT_RIGHT)
		y += 22.0
	# ---- which cards: their rarity, and the price on the card's ticket
	var r := Desk.sheet(st, "note", Vector2(256, 29), Vector2(345, 136)); Desk.words(r, "Cards to put on sale", Vector2(14, 7), 200, "Title", 17); var x := 14.0
	for i in DB.RARITY.size():
		var on: bool = bool((rs.r as Array)[i]); var w: float = [58.0, 74.0, 56.0, 56.0, 60.0][i]; var pic := Desk.paint(r, Vector2(x + roundf(w / 2.0) - 12, 29), Vector2(24, 31), func(ci): var col: Color = DB.RARITY_COL[i]; ci.draw_rect(Rect2(0, 0, 24, 31), UIKit.NIGHT); ci.draw_rect(Rect2(1, 1, 22, 29), col if on else Color("bcac97")); ci.draw_rect(Rect2(4, 4, 16, 14), Color("fbf1df")); ci.draw_rect(Rect2(4, 20, 16, 7), Color("fbf1df")); ci.draw_colored_polygon(PackedVector2Array([Vector2(12, 6), Vector2(16, 11), Vector2(12, 16), Vector2(8, 11)]), col if on else Color("bcac97")))
		pic.modulate = Color(1, 1, 1, 1.0 if on else 0.6); var pb := UIKit.button(String(DB.RARITY[i]), func():
			var r2: Array = (G.restock().r as Array).duplicate(); r2[i] = not bool(r2[i]); G.set_restock("r", r2); Sfx.play("ui_click", 0.6); rebuild(), "Pill")
		pb.toggle_mode = true; pb.set_pressed_no_signal(on); pb.tooltip_text = "%s cards %s. Click to change it." % [String(DB.RARITY[i]), "go on sale" if on else "stay in the bin"]; Desk.put(r, pb, Vector2(x, 63), Vector2(w, 19)); x += w + 4.0
	Desk.rule(r, Vector2(14, 88), 317); x = 14.0
	for q in [["lo", "At least"], ["hi", "At most"]]:
		var key := String(q[0]); var val: int = int(rs[key]); var at: int = maxi(0, G.RESTOCK_PRICES.find(val)); Desk.words(r, String(q[1]), Vector2(x, 94), 46, "", 14)
		Desk.key(r, "-", func(): G.set_restock(key, int(G.RESTOCK_PRICES[maxi(0, at - 1)])); Sfx.play("ui_click", 0.5); rebuild(), Vector2(x + 46, 93), Vector2(19, 19), "Small", "There is no lower price." if at <= 0 else ""); Desk.words(r, "Any" if val <= 0 else "%d gold" % val, Vector2(x + 66, 94), 62, "Strong", 14, HORIZONTAL_ALIGNMENT_CENTER)
		Desk.key(r, "+", func(): G.set_restock(key, int(G.RESTOCK_PRICES[mini(G.RESTOCK_PRICES.size() - 1, at + 1)])); Sfx.play("ui_click", 0.5); rebuild(), Vector2(x + 129, 93), Vector2(19, 19), "Small", "There is no higher price." if at >= G.RESTOCK_PRICES.size() - 1 else ""); x += 166.0
	Desk.words(r, "The price on the card's ticket. Any means no limit.", Vector2(14, 114), 317, "Soft", 13)
	# ---- the cards in the bin now
	var fits: int = cards.filter(func(c): return G.restock_fits(c)).size(); Desk.box(st, UIKit.leather_box(UIKit.HEAD, 0, 0), Vector2(256, 171), Vector2(345, 102)); Desk.words(st, "In the bin now", Vector2(268, 177), 120, "LightStrong", 15)
	Desk.words(st, "%d match, %d stay" % [fits, cards.size() - fits] if not cards.is_empty() else "New cards come here from the Card Cutter", Vector2(376, 178), 213, "Dim", 13, HORIZONTAL_ALIGNMENT_RIGHT); var most := 24
	for i in most:
		var at := Vector2(269 + (i % 12) * 27, 197 + (i / 12) * 36)
		if i == most - 1 and cards.size() > most: Desk.words(st, "+%d" % (cards.size() - most + 1), at + Vector2(-2, 8), 28, "LightStrong", 14, HORIZONTAL_ALIGNMENT_CENTER); continue
		Desk.paint(st, at, Vector2(25, 33), func(ci): Desk.crop(ci, cards[i] if i < cards.size() else {}, Rect2(0, 0, 25, 33), i < cards.size() and not G.restock_fits(cards[i])), (("Goes on sale when there is room." if G.restock_fits(cards[i]) else "Stays in the bin.") if i < cards.size() else ""))
