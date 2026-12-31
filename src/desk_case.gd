class_name DeskCase
## 1.18.0: the Display Case and the Singles Binder. The case is a case: velvet shelves behind a wooden front, a tag before every card, and closed places where a
## better one would hold more. The binder lies open on its rings. Beside either is the page they are filled from; a click moves a card across.
const BOX := Rect2(390, 48, 212, 200)      # the cards you can choose from

static func page(win) -> void:
	G.cases_tidy(); var b: Dictionary = win.b; var book: bool = String(b.type) == "singles_binder"; var st := Desk.page(win, "singles" if book else "case"); var inside: Array = G.case_cards(b); var cap := G.case_cap(b); var room := cap - inside.size(); var worth := 0
	for c in inside: worth += G.ticket(c)
	Desk.words(st, "In this binder" if book else "In this case", Vector2(14, 5), 120, "LightStrong", 15); Desk.words(st, "%d of %d slots  ·  total price %s gold" % [inside.size(), cap, Coin.s(worth)], Vector2(140, 6), 220, "Dim" if room > 0 else "LightWarn", 13, HORIZONTAL_ALIGNMENT_RIGHT)
	if book: _pockets(win, st, inside, cap)
	else: _shelves(win, st, inside, cap)
	_orders(win, st, inside, room, book); _choose(win, st, room, book)

static func priced(into: Control, c: Dictionary, at: Vector2, mark: String, cb: Callable, tip: String) -> void:
	## One card with its price on a tag under it.
	var th := CardThumb.new().setup(c, "card", mark); var p := Coin.s(G.ticket(c)); th.tooltip_text += "\nTicket: %s gold\n%s" % [p, tip]; th.pressed.connect(cb); Desk.put(into, th, at, Vector2(40, 52)); var w := clampf(Desk.wide(p, "Strong", 13) + 8.0, 22.0, 40.0)
	Desk.paint(into, at + Vector2(roundf((40.0 - w) / 2.0), 53), Vector2(w, 11), func(ci): ci.draw_rect(Rect2(0, 0, w, 11), UIKit.NIGHT); ci.draw_rect(Rect2(1, 1, w - 2, 9), Color("fbf1df") if int(c.v) < 2 else Color("fcd98a")); Desk.draw_words(ci, p, Vector2(2, -2), w - 4.0, 13, UIKit.INK, HORIZONTAL_ALIGNMENT_CENTER, true))
static func _inside(win, into: Control, inside: Array, cap: int, most: int, spot: Callable, shut: String) -> void:
	## Every place of the case or the binder: the cards, the empty ones, and those a better one would open.
	for i in most:
		var at: Vector2 = spot.call(i)
		if i < inside.size():
			var c: Dictionary = inside[i]; priced(into, c, at, "", func(): G.case_take(c); Sfx.play("ui_click", 0.6); G.changed.emit(), "Click to take it back into the binder." if not c.get("held", false) else "A customer is holding this one.")
		elif i < cap: var e := CardThumb.new().setup({}, "empty"); e.disabled = true; e.tooltip_text = "An empty slot. Click a card on the right to put it here."; Desk.put(into, e, at, Vector2(40, 52))
		else: Desk.pic(into, Desk.tex("shut_page" if shut == "page" else "shut"), at).tooltip_text = ""; Desk.paint(into, at, Vector2(40, 52), func(_ci): pass, "Upgrade it to open %d more slots." % (G.case_cap_at(win.b, int(win.b.lvl) + 1) - cap))
static func _shelves(win, st: Control, inside: Array, cap: int) -> void:
	if win.b.get("lights", false): Desk.paint(st, Vector2(10, 24), Vector2(354, 150), func(ci):
		for r in 2: for k in 40: ci.draw_rect(Rect2(0, r * 76 + k, 354, 1), Color(1.0, 0.86, 0.55, 0.30 * (1.0 - k / 40.0)))
		for r in 2: for x in range(20, 354, 44): ci.draw_rect(Rect2(x + 1, r * 76, 12, 2), Color("fff6d0")))
	_inside(win, st, inside, cap, 16, func(i): return Vector2(13 + (i % 8) * 44, 28 + (i / 8) * 76), "case")
static func _pockets(win, st: Control, inside: Array, cap: int) -> void:
	var rows := maxi(3, ceili(cap / 8.0)); var c := Control.new(); c.mouse_filter = Control.MOUSE_FILTER_PASS; c.custom_minimum_size = Vector2(350, rows * 65.0 + 1.0)
	_inside(win, c, inside, cap, rows * 8, func(i): return Vector2(4 + (i % 8) * 41 + (20 if i % 8 > 3 else 0), 2 + (i / 8) * 65), "page")
	if rows > 3: Desk.scroll(st, c, Vector2(10, 24), Vector2(359, 197))
	else: Desk.put(st, c, Vector2(10, 24), Vector2(350, 197))
static func _orders(win, st: Control, inside: Array, room: int, book: bool) -> void:
	## What to fill it with, what happens when a card sells, and the lights.
	var b: Dictionary = win.b; var y := 229.0 if book else 200.0; var how := String(b.get("refill", "off")); var empty := func():
		for c in G.case_cards(b): G.case_take(c)
		b["refill"] = "off"; G.changed.emit()
	Desk.words(st, "Fill with", Vector2(10, y + 1), 92, "Light", 14); var fill := UIKit.hbox(4); Desk.put(st, fill, Vector2(66 if book else 95, y), Vector2(240, 19))
	for o in [["mix", "Good mix", "Cards for every budget, cheap and expensive."], ["dupes", "Spares", "Only cards you have more than one of, cheapest first. You keep one of each."], ["cheap", "Cheapest", "The cheapest cards in the binder."], ["best", "Best", "The most valuable cards in the binder."]]:
		var qb := UIKit.button(String(o[1]), func():
			if G.case_fill(b, String(o[0])) == 0: G.toast.emit("Nothing to add. The binder has no cards of that kind.", "house")
			G.changed.emit(), "Small"); qb.disabled = room <= 0; qb.tooltip_text = String(o[2]); fill.add_child(qb)
	Desk.words(st, "When a card sells", Vector2(10, y + 24), 82, "Light", 14); var rr := UIKit.hbox(3); Desk.put(st, rr, Vector2(95, y + 23), Vector2(260, 19))
	for o in BuildingWindow.CASE_REFILL: var rb := UIKit.button(String(o[1]), func(): b["refill"] = String(o[0]); G.case_refill(); G.changed.emit(), "Pill"); rb.toggle_mode = true; rb.set_pressed_no_signal(how == String(o[0])); rb.tooltip_text = String(o[2]); rr.add_child(rb)
	var none := "Nothing is in it." if inside.is_empty() else ""; var etip := "Takes every card back into the binder, and stops refilling."
	if book: Desk.key(st, "Empty it", empty, Vector2(308, y), Vector2(58, 19), "Small", none, etip); return
	Desk.key(st, "Empty the case", empty, Vector2(6, y + 47), Vector2(84, 19), "Small", none, etip); var lit: bool = b.get("lights", false)
	if lit: Desk.icon(st, "check", Vector2(98, y + 48)); Desk.words(st, "Lit. Cards in this case sell for 8% more.", Vector2(117, y + 48), 248, "Light", 14); return
	Desk.key(st, "Add lighting", func(): if G.buy_case_lights(b): Sfx.play("build", 0.7), Vector2(97, y + 47), Vector2(74, 19), "Small", "" if G.can_pay(DB.CASE_LIGHTS) else "Costs " + G.cost_words(DB.CASE_LIGHTS) + ".", "Costs " + G.cost_words(DB.CASE_LIGHTS) + "."); Desk.words(st, "Adds 8% to prices", Vector2(177, y + 48), 90, "Dim", 13); var cr := UIKit.hbox(4); Desk.put(st, cr, Vector2(268, y + 47), Vector2(98, 18))
	for k in DB.CASE_LIGHTS: var n: int = int(DB.CASE_LIGHTS[k]); var have: int = int(G.state.gold) if String(k) == "gold" else G.count(String(k)); var il := UIKit.icon_label(String(k), Coin.s(n) if String(k) == "gold" else str(n), "Light" if have >= n else "LightBad"); il.tooltip_text = "Lighting takes " + G.cost_words(DB.CASE_LIGHTS) + "."; il.mouse_filter = Control.MOUSE_FILTER_STOP; cr.add_child(il)

static func _choose(win, st: Control, room: int, book: bool) -> void:
	## The page the case is filled from.
	var b: Dictionary = win.b; var spare: Array = G.binder()
	if book: spare = spare.filter(func(c): return G.case_takes(b, c))
	var n_all := spare.size()
	match String(win.case_filter):
		"Spare copies": spare = spare.filter(func(c): return G.is_spare_copy(c))
		"Rare and up": spare = spare.filter(func(c): return int(c.v) >= 2)
	match String(win.case_sort):
		"Most valuable": spare.sort_custom(func(x, y): return G.card_value(x) > G.card_value(y))
		"Cheapest": spare.sort_custom(func(x, y): return G.card_value(x) < G.card_value(y))
		"By layer": spare.sort_custom(func(x, y): return String(DB.species[x.sp].biome) < String(DB.species[y.sp].biome) if DB.species[x.sp].biome != DB.species[y.sp].biome else G.card_value(x) > G.card_value(y))
	Desk.words(st, "Commons and Uncommons" if book else "Your binder", Vector2(393, 7), 140, "Strong", 15); Desk.words(st, ("%d free" if book else "%d free to sell") % n_all, Vector2(500, 8), 100, "Soft", 13, HORIZONTAL_ALIGNMENT_RIGHT); var fr := UIKit.hbox(3); Desk.put(st, fr, Vector2(391, 25), Vector2(210, 19))
	for f in BuildingWindow.CASE_FILTERS:
		if book and f == "Rare and up": continue
		var fb := UIKit.button(f, func(): win.case_filter = f; win.rebuild(), "Pill"); fb.toggle_mode = true; fb.set_pressed_no_signal(win.case_filter == f); fr.add_child(fb)
	var rows := maxi(3, ceili(spare.size() / 5.0)); var c := Control.new(); c.mouse_filter = Control.MOUSE_FILTER_PASS; c.custom_minimum_size = Vector2(204, rows * 66.0)
	for i in rows * 5:
		var at := Vector2((i % 5) * 41, (i / 5) * 66)
		if i >= spare.size(): var e := CardThumb.new().setup({}, "empty"); e.disabled = true; Desk.put(c, e, at, Vector2(40, 52)); continue
		var q: Dictionary = spare[i]; priced(c, q, at, "2+" if G.is_spare_copy(q) else "", func():
			if G.case_put(b, q): Sfx.play("ui_click", 0.6); G.changed.emit()
			else: G.toast.emit("This case is full. Upgrade it or build another.", "house"), "Click to put it in the %s." % ("binder" if book else "case") if room > 0 else "The %s is full." % ("binder" if book else "case"))
	win.keep_scroll(Desk.scroll(st, c, BOX.position, BOX.size), 0.0)
	if spare.is_empty(): var s := Desk.sheet(st, "note", Vector2(402, 104), Vector2(178, 74), "red"); Desk.text(s, "No matches." if n_all > 0 else ("No spare Common or Uncommon cards. Rarer cards go in a Display Case." if book else "No cards. Send cut cards to storage from the Finished Cards bin."), Vector2(12, 12), 156, "", 14, 4, HORIZONTAL_ALIGNMENT_CENTER)
	Desk.key(st, "Sorted: %s" % String(win.case_sort).to_lower(), func(): win.case_sort = BuildingWindow.CASE_SORTS[(BuildingWindow.CASE_SORTS.find(win.case_sort) + 1) % BuildingWindow.CASE_SORTS.size()]; win.rebuild(), Vector2(391, 252), Vector2(116, 18), "Small", "", "Click to change the order: most valuable, cheapest, or by layer.")
	var busy := G.busy_cards()
	if busy > 0: var bl := Desk.words(st, "%d in use" % busy, Vector2(520, 254), 80, "Soft", 13, HORIZONTAL_ALIGNMENT_RIGHT); bl.tooltip_text = "Cards in the bin, a deck, the gallery, the window, the cellar or an auction stay there."; bl.mouse_filter = Control.MOUSE_FILTER_STOP

static func foot(win, f: HBoxContainer) -> void:
	## The better case, in the bar along the bottom: how many more it holds, and what it costs.
	var b: Dictionary = win.b
	if int(b.lvl) >= 3: return
	var uc := G.upgrade_cost(b); var more: int = G.case_cap_at(b, int(b.lvl) + 1) - G.case_cap(b); var row := UIKit.hbox(5); row.name = "Model"; row.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(UIKit.spacer(6, 1))
	var ub := UIKit.button(("Upgrade (+%d slots)" if String(b.type) == "singles_binder" else "Upgrade case (+%d slots)") % more, func(): if G.pay(uc): b.lvl = int(b.lvl) + 1; Sfx.play("build"); win.hud.world.town.restyle(b); G.changed.emit(), "Small"); ub.disabled = not G.can_pay(uc); ub.tooltip_text = "Costs " + G.cost_words(uc) + "."; row.add_child(ub); row.add_child(UIKit.cost_row(uc)); f.add_child(row)
