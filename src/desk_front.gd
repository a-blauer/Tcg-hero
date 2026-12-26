class_name DeskFront
## 1.18.0: the pages of what stands on the shop floor, each laid out as the thing it is (see Desk).

# ================================================================== the Letter Box, and the Preorder Desk
const WRITERS := {"Mrs. Quill": ["villager_k", 0.3], "Young Tobias": ["villager_g", 0.0], "The Harbormaster": ["villager_c", 0.62], "Dame Ashby": ["villager_j", 0.0], "A blimp captain": ["trader", 0.6],
	"Brother Aldous": ["villager_h", 0.0], "The Alderman": ["villager_d", 0.5], "Widow Finch": ["villager_f", 0.7], "A traveling tutor": ["villager_e", 0.0], "The Lamplighter": ["villager_a", 0.12]}      # who writes: their portrait
static func letters(win) -> void:
	## A rack of ten pigeonholes, one for each of the people who write; a letter waiting in one shows the card it asks for as its stamp, a green seal if you
	## have that card, and how many days are left. The letter picked lies open on the desk under the rack, beside the card.
	var st := Desk.page(win, "letters"); var os: Array = G.orders(); var sel: Dictionary = {}
	for o in os: if int(o.uid) == int(win.letter_sel): sel = o
	if sel.is_empty():
		for o in os: if sel.is_empty() and G.order_card(o) != null: sel = o
		if sel.is_empty() and not os.is_empty(): sel = os[0]
	for i in DB.ORDER_NAMES.size():
		var who := String(DB.ORDER_NAMES[i]); var x := 11.0 + (i % 5) * 118.0; var y := 5.0 + (i / 5) * 54.0; var mine: Array = os.filter(func(o): return String(o.who) == who); var p: Array = WRITERS[who]
		var f := Desk.face(st, "actors/" + String(p[0]), float(p[1]), Vector2(x + 3, y + 6)); f.self_modulate = Color.WHITE if not mine.is_empty() else Color(0.5, 0.45, 0.52)
		Desk.paint(st, Vector2(x + 4, y + 40), Vector2(105, 12), func(ci): Desk.draw_words(ci, who, Vector2(4, -2), 97, 12, UIKit.INK, HORIZONTAL_ALIGNMENT_CENTER))
		var n := G.wrote(who)
		if mine.is_empty() and n > 0: Desk.paint(st, Vector2(x + 38, y + 14), Vector2(72, 16), func(ci): Desk.draw_words(ci, "%d filled" % n, Vector2(0, 0), 70, 12, Color(UIKit.DIM, 0.7), HORIZONTAL_ALIGNMENT_CENTER))
		for k in mine.size():
			var o: Dictionary = mine[k]; var on := is_same(o, sel)
			Desk.hot(st, Vector2(x + 38 + mini(k, 2) * 11, y + (1 if on else 3)), Vector2(50, 34), _envelope.bind(o, on), func(): win.letter_sel = int(o.uid); win.rebuild(), "%s wants a %s." % [who, _wants(o)])
	if sel.is_empty(): _no_letters(st)
	else: _letter(win, st, sel)
	_letter_side(win, st, sel)
static func _wants(o: Dictionary) -> String: return String(DB.species[o.sp].name) + (", %s or better" % String(DB.RARITY[int(o.v)]) if int(o.v) > 0 else "")
static func _days(o: Dictionary) -> String: var d: int = int(o.due) - int(G.state.day); return "Last day" if d <= 0 else "%d days left" % (d + 1)
static func _envelope(ci: Control, o: Dictionary, on: bool) -> void:
	var d: int = int(o.due) - int(G.state.day) + 1; ci.draw_rect(Rect2(2, 3, 50, 33), Color(0, 0, 0, 0.35)); ci.draw_texture(Desk.tex("env"), Vector2.ZERO)
	Desk.draw_words(ci, "%dd" % d, Vector2(5, 1), 16, 13, Color("a65720") if d <= 1 else UIKit.INK_SOFT, HORIZONTAL_ALIGNMENT_LEFT, true); ci.draw_texture(Desk.tex("wax_green" if G.order_card(o) != null else "wax_red"), Vector2(4, 17)); Desk.stamp(ci, Vector2(22, 3), String(o.sp), int(o.v))
	if on or (ci as Button).is_hovered(): ci.draw_rect(Rect2(0, 0, 50, 34), UIKit.BRASS_HI if on else UIKit.CREAM, false, 1.0)
static func _letter(win, st: Control, o: Dictionary) -> void:
	var have = G.order_card(o); var key := "%s:%d" % [String(o.sp), int(o.v)]; var shown: Dictionary = have if have != null else G.key_card(key)
	var cs := CardSlot.new().setup(shown); cs.mouse_filter = Control.MOUSE_FILTER_IGNORE; Desk.put(st, cs, Vector2(15, 121), Vector2(98, 153)); cs.modulate = Color.WHITE if have != null else Color(0.78, 0.74, 0.8)
	var c := Desk.sheet(st, "note", Vector2(124, 127), Vector2(262, 142)); var op := G.order_pay(o, have); var last: bool = int(o.due) <= int(G.state.day)
	Desk.words(c, String(o.who), Vector2(12, 6), 160, "Title", 18); Desk.words(c, _days(o), Vector2(176, 10), 76, "Red" if last else "Soft", 13, HORIZONTAL_ALIGNMENT_RIGHT); Desk.rule(c, Vector2(12, 28), 240)
	Desk.text(c, "\"%s\"" % (["Do you have a %s?", "I am looking for a %s.", "I would love to own a %s."][int(o.uid) % 3] % _wants(o)), Vector2(12, 32), 240, "", 14, 2)
	var y := 60.0
	for r in [["gold", "Market price today", "%s gold" % Coin.s(int(op[0]))], ["gold", "Tip of %d%%" % int(round(G.tip_share(o) * 100.0)), "%s gold" % Coin.s(int(op[1]))], ["star", "Reputation", "+%d" % int(o.rep)]]:
		Desk.icon(c, String(r[0]), Vector2(11, y)); Desk.words(c, String(r[1]), Vector2(30, y), 130, "Soft", 14); Desk.words(c, String(r[2]), Vector2(160, y), 92, "Strong", 14, HORIZONTAL_ALIGNMENT_RIGHT); y += 17.0
	if have == null: Desk.words(c, "You have no spare copy", Vector2(12, 117), 146, "Red", 13)
	Desk.key(c, "Fill the order", func(): Sfx.play("coin") if G.fill_order(o) else Sfx.play("error"), Vector2(-9, 113), Vector2(96, 22), "GoldButton", "" if have != null else "You have no spare copy. Cards in your deck or gallery do not count.", "Uses your cheapest matching %s." % String(DB.species[o.sp].name))
static func _no_letters(st: Control) -> void:
	var c := Desk.sheet(st, "note", Vector2(124, 127), Vector2(262, 142)); Desk.pic(st, Desk.tex("quill"), Vector2(38, 142)); Desk.pic(st, Desk.tex("env"), Vector2(24, 222))
	if G.order_slots() > 0: Desk.words(c, "All orders are filled", Vector2(12, 6), 240, "Title", 18); Desk.rule(c, Vector2(12, 28), 240); Desk.text(c, "New letters come every morning. Each asks for one card and stays open for a few days.", Vector2(12, 34), 240, "", 14); return
	var span := G.rep_span(); Desk.words(c, "Letters start at rank 2", Vector2(12, 6), 240, "Title", 18); Desk.rule(c, Vector2(12, 28), 240)
	Desk.text(c, "These ten know good cards. Once your shop has a name, they write for the ones they want.", Vector2(12, 34), 240, "", 14); Desk.bar(c, float(span[0]) / maxf(1.0, float(span[1])), Vector2(12, 92), 240, 8); Desk.words(c, "%d of %d reputation" % [int(span[0]), int(span[1])], Vector2(12, 103), 240, "Soft", 13); Desk.words(c, "Every card you sell earns some.", Vector2(12, 118), 240, "Caption", 12)
static func _letter_side(win, st: Control, o: Dictionary) -> void:
	## Beside the letter: your copies of the card, or where to get one; and how many letters there is room for.
	var c := Desk.sheet(st, "note_mint", Vector2(400, 127), Vector2(192, 142 if G.order_slots() > 0 else 112)); var y := 7.0; var w := 168.0; var have: Array = []
	if o.is_empty():
		Desk.words(c, "What a letter pays", Vector2(12, y), w, "Strong", 15); y = 26.0
		for r in [["gold", "The card's market price"], ["gold", "A tip of %d to %d%%" % [int(G.ORDER_TIP[0] * 100.0), int(G.ORDER_TIP[1] * 100.0)]], ["star", "Reputation"]]: Desk.icon(c, String(r[0]), Vector2(11, y)); Desk.words(c, String(r[1]), Vector2(31, y), w - 19, "", 13); y += 18.0
	else: have = G.order_cards(o)
	if not have.is_empty():
		Desk.words(c, "Your copies: %d" % have.size(), Vector2(12, y), w, "Strong", 15); var hold := UIKit.hbox(3); Desk.put(c, hold, Vector2(12, 27)); y = 84.0
		for k in mini(4, have.size()): var th := CardThumb.new().setup(have[k], "card", ""); th.selected = k == 0; hold.add_child(th); th.tooltip_text = ("This one goes with the letter.\n" if k == 0 else "") + th.tooltip_text
	elif not o.is_empty():
		var zb := String(DB.species[o.sp].biome); var key := "%s:%d" % [String(o.sp), int(o.v)]; var seen: bool = not DB.BIOMES.has(zb) or G.town(zb).found
		Desk.words(c, "Where to get one", Vector2(12, y), w, "Strong", 15); y = 26.0; Desk.words(c, "From %s%s" % [String(DB.biome_info(zb).name), "" if seen else " (not reached yet)"], Vector2(12, y), w, "", 13); y += 16.0
		if G.key_found(key):
			var n := G.reprint_stock(key); Desk.words(c, "%s: %d" % [G.reprint_essence_words(key), n], Vector2(12, y), w, "Green" if n > 0 else "Red", 13); y += 18.0; var press := {}
			for b in G.state.buildings: if String(b.type) == "card_press": press = b
			if not press.is_empty(): Desk.key(c, "Reprint it", func(): var hh = win.hud; hh.close_window(false); var bw := BuildingWindow.new(hh, press); bw.press_tab = "Reprint"; bw.rp_sel = key; hh.open(bw); bw._built_frame = -100; bw.rebuild(), Vector2(12, y), Vector2(74, 18), "Small", "", "Opens the Card Press at this card.")
		else: Desk.text(c, "Not discovered yet. Imbue essence at the Imbuing Altar to find it.", Vector2(12, y), w, "Soft", 13, 3)
		y = 84.0
	Desk.rule(c, Vector2(12, 86), w); y = 90.0
	if G.order_slots() > 0:
		for r in [["Filled so far", "%d" % int(G.state.stats.get("orders", 0))], ["Open orders", "%d of %d" % [G.orders().size(), G.order_slots()]]]: Desk.words(c, String(r[0]), Vector2(12, y), 112, "Soft", 13); Desk.words(c, String(r[1]), Vector2(112, y), w - 100, "Strong", 13, HORIZONTAL_ALIGNMENT_RIGHT); y += 15.0
	var nx := G.order_rank_next()
	if nx > 0: Desk.words(c, ("Rank %d makes room for one more" if G.order_slots() > 0 else "Rank %d makes room for one") % nx, Vector2(12, y), w, "Caption", 12)

# ================================================================== the Auction Block
const CHALK := Color("f3e8cc")
static func pick_of(cards: Array, uid_: int) -> Dictionary:
	## The card picked from a tray, or the first in it.
	for c in cards: if int(c.uid) == uid_: return c
	return cards[0] if not cards.is_empty() else {}
static func no_room(why: String) -> void: Sfx.play("error", 0.6); G.toast.emit(why, "house")
static func trend_mark(th: Control, c: Dictionary) -> void:
	## A green arrow on a card buyers want more than usual just now, a red one on a card they are tired of.
	var d := G.demand_of(c)
	if d >= 1.08 or d < 0.9: var a := Desk.pic(th, Desk.tex("up" if d >= 1.08 else "down"), Vector2(29, 40)); a.name = "Trend"
static func auction(win) -> void:
	## A stage: the card you look at stands on the easel, the slate beside it shows its bids climbing through the day and what it can fetch tonight, the last
	## few sales are pinned to the board, and whoever is bidding stands before the stage. Along the front, tonight's lots and your spare cards.
	var st := Desk.page(win, "auction"); var up: Array = G.lots(); var cap := G.lot_cap(); var free: Array = G.state.cards.filter(func(c): return G.card_free(c) and not c.get("worn", false)); var worth := {}
	for c in free + up: worth[int(c.uid)] = int(G.lot_range(c)[1])
	free.sort_custom(func(x, y): return worth[int(x.uid)] > worth[int(y.uid)]); up.sort_custom(func(x, y): return worth[int(x.uid)] > worth[int(y.uid)])
	var c := pick_of(up + free, int(win.tray_sel)); var full: bool = up.size() >= cap
	var put_up := func(k: Dictionary) -> void:
		if k.get("lot", false): k.erase("lot"); k.erase("lot_h"); Sfx.play("ui_click", 0.7)
		elif G.lots().size() < cap: k["lot"] = true; k["lot_h"] = snappedf(G.lot_hour(), 0.01); Sfx.play("place", 0.7)
		else: Sfx.play("error"); return
		win.tray_sel = int(k.uid); G.changed.emit()
	# ---- the easel and the slate
	if c.is_empty(): var b := CardView.new(); b.face_down = true; b.scale = Vector2.ONE * CardSlot.K; b.modulate = Color(0.6, 0.55, 0.6); Desk.put(st, b, Vector2(21, 9))
	else: var cs := CardSlot.new().setup(c); cs.mouse_filter = Control.MOUSE_FILTER_IGNORE; Desk.put(st, cs, Vector2(17, 8), Vector2(98, 153))
	_bids(win, st, c, put_up, full)
	# ---- who is bidding: their backs, before the stage
	var there := {}
	for l in up: for q in G.lot_bids(l): if not (q[2] as Dictionary).is_empty(): there[int(q[2].id)] = q[2]
	var i := 0
	for k in there:
		if i >= 10: break
		var who: Dictionary = there[k]; var at := AtlasTexture.new(); var sheet := "actors/villager_" + String(DB.TOWNSFOLK[int(who.look) % DB.TOWNSFOLK.size()]); at.atlas = DB.t(sheet); at.region = Rect2(0, 80, 32, 30)
		var r := Desk.pic(st, at, Vector2(150 + (i * 7 % 10) * 45 + (i % 3) * 5, 148)); Looks.vary(r, sheet, float(who.hue)); r.tooltip_text = "%s is bidding." % G.who_name(who, String(who.kind)); r.mouse_filter = Control.MOUSE_FILTER_STOP; i += 1
	if there.is_empty(): Desk.pic(st, Desk.tex("gavel"), Vector2(250, 146))
	_sold(st)
	# ---- the two trays along the front
	Desk.words(st, "Tonight's lots: %d of %d" % [up.size(), cap], Vector2(13, 187), 132, "Light", 13); var lg := GridContainer.new(); lg.columns = 3; lg.add_theme_constant_override("h_separation", 4); lg.add_theme_constant_override("v_separation", 3)
	for k in maxi(cap, up.size()):
		if k >= up.size(): var e := CardThumb.new().setup({}, "empty"); e.disabled = true; e.tooltip_text = "Room for one more card tonight."; lg.add_child(e); continue
		var lot: Dictionary = up[k]; var th := CardThumb.new().setup(lot, "card", ""); th.selected = is_same(lot, c); trend_mark(th, lot); th.pressed.connect(func(): win.tray_sel = int(lot.uid); Sfx.play("ui_click", 0.5); win.rebuild()); lg.add_child(th)
	Desk.scroll(st, lg, Vector2(12, 206), Vector2(136, 62))
	Desk.words(st, "Your spare cards: %d" % free.size(), Vector2(167, 187), 150, "Light", 13); Desk.words(st, "Highest bids first", Vector2(440, 187), 156, "CaptionLight", 12, HORIZONTAL_ALIGNMENT_RIGHT)
	if free.is_empty(): Desk.words(st, "You have no spare cards to auction.", Vector2(167, 222), 430, "Dim", 14, HORIZONTAL_ALIGNMENT_CENTER); return
	var g := GridContainer.new(); g.columns = 10; g.add_theme_constant_override("h_separation", 2); g.add_theme_constant_override("v_separation", 3)
	for f in free:
		var th := CardThumb.new().setup(f, "card", ""); th.selected = is_same(f, c); trend_mark(th, f); th.tooltip_text += "\nTonight: %s to %s gold\nDouble-click to put it up." % [Coin.s(G.lot_range(f)[0]), Coin.s(G.lot_range(f)[1])]
		th.pressed.connect(func(): win.tray_sel = int(f.uid); Sfx.play("ui_click", 0.5); win.rebuild()); th.gui_input.connect(func(e: InputEvent): if e is InputEventMouseButton and e.double_click and e.button_index == MOUSE_BUTTON_LEFT: put_up.call(f)); g.add_child(th)
	Desk.scroll(st, g, Vector2(166, 203), Vector2(430, 67))
static func _bids(win, st: Control, c: Dictionary, put_up: Callable, full: bool) -> void:
	var s := Control.new(); Desk.put(st, s, Vector2(138, 24), Vector2(256, 122))
	if c.is_empty():
		Desk.words(s, "Nothing to sell yet", Vector2(8, 5), 240, "LightStrong", 16); Desk.text(s, "Put up a spare card. Collectors bid on it all day, and the highest bid wins overnight.", Vector2(8, 26), 240, "Light", 14); Desk.text(s, "It can sell for far more than the market price.", Vector2(8, 74), 240, "LightWarn", 14); return
	var lot: bool = c.get("lot", false); var rg: Array = G.lot_range(c); var price := G.market_price(c)
	Desk.words(s, G.inst_name(c), Vector2(6, 3), 150, "LightStrong", 15)
	Desk.key(s, "Take it down" if lot else "Put it up", func(): put_up.call(c), Vector2(-3, 3), Vector2(76, 19), "Ghost" if lot else "GoldButton", "" if lot or not full else "Every place is taken tonight. Take a lot down first.", "Take it out of tonight's auction." if lot else "Auction it tonight. The highest bidder gets it.")
	var ch := Desk.paint(s, Vector2(4, 25), Vector2(248, 66), func(ci): _chart(ci, c, rg, price), "Bids climb all day toward its lowest price. About 1 in %d sells for up to %s gold." % [int(round(1.0 / float(G.LOT_WAR[0]))), Coin.s(rg[2])]); win.live.append(func(): ch.queue_redraw())
	var bids := G.lot_bids(c); var said := "Not up for auction. The market pays %s today." % Coin.s(price)
	if lot: said = "No bids yet." if bids.is_empty() else "Highest bid: %s gold%s" % [Coin.s(bids[-1][1]), ("" if (bids[-1][2] as Dictionary).is_empty() else ", from " + G.who_name(bids[-1][2], String(bids[-1][2].kind)).replace("A ", "a "))]
	Desk.words(s, said, Vector2(6, 91), 244, "Dim" if not lot else "Light", 13); Desk.words(s, "Sells tonight for %s to %s gold" % [Coin.s(rg[0]), Coin.s(rg[1])], Vector2(6, 105), 244, "LightWarn", 14)
static func _chart(ci: Control, c: Dictionary, rg: Array, price: int) -> void:
	## Six in the morning at the left, ten at night at the right, then the price it can go for, as a hatched band.
	var gold := Color("fec665"); var dim := Color(CHALK, 0.34); var hrs: float = DB.SHOP_CLOSE - DB.DAY_START; var x0 := 3.0; var x1 := 190.0; var y1 := 53.0; var top := maxf(10.0, maxf(float(rg[1]), float(price)) * 1.06); var f := Desk.font_of("")
	var X := func(t: float) -> float: return roundf(lerpf(x0, x1, clampf(t / hrs, 0.0, 1.0)))
	var low0 := minf(float(rg[0]) * 0.3, float(price) * 0.6); var Y := func(v: float) -> float: return roundf(y1 - maxf(0.0, v - low0) / (top - low0) * (y1 - 3.0))      # the scale starts a little under the first bid
	ci.draw_rect(Rect2(x0, y1, x1 - x0, 1), dim); ci.draw_rect(Rect2(x0, 2, 1, y1 - 2), dim)
	for t in [0.0, 4.0, 8.0, 12.0, 16.0]: ci.draw_rect(Rect2(X.call(t), y1, 1, 3), dim); ci.draw_string(f, Vector2(X.call(t) - (0.0 if t == 0.0 else 12.0), 65), G.clock_text(DB.DAY_START + t).replace(":00", ""), HORIZONTAL_ALIGNMENT_LEFT, -1, 11, Color(CHALK, 0.55))
	var ym: float = Y.call(float(price))
	for x in range(int(x0) + 2, int(x1), 6): ci.draw_rect(Rect2(x, ym, 3, 1), Color("8ab6e0", 0.8))
	ci.draw_string(f, Vector2(x0 + 4, ym - 2 if ym > 12.0 else ym + 10), "market %s" % Coin.s(price), HORIZONTAL_ALIGNMENT_LEFT, -1, 11, Color("8ab6e0"))
	# what it can go for tonight
	var a: float = Y.call(float(rg[1])); var b: float = Y.call(float(rg[0])); var bx := x1 + 6.0
	ci.draw_rect(Rect2(bx, a, 12, b - a), Color(gold, 0.22)); ci.draw_rect(Rect2(bx, a, 12, 1), gold); ci.draw_rect(Rect2(bx, b, 12, 1), gold)
	for k in range(0, int(b - a), 3): ci.draw_rect(Rect2(bx + 2 + (k / 3 % 3) * 3, a + k, 2, 1), Color(gold, 0.6))
	var low: float = maxf(b + 4.0, a + 14.0); ci.draw_string(f, Vector2(bx + 16, a + 5), Coin.s(rg[1]), HORIZONTAL_ALIGNMENT_LEFT, -1, 13, gold); ci.draw_string(f, Vector2(bx + 16, low), Coin.s(rg[0]), HORIZONTAL_ALIGNMENT_LEFT, -1, 13, gold)
	if not c.get("lot", false): return
	var now := G.lot_hour(); var nx: float = X.call(now)
	if now < hrs:
		for y in range(3, int(y1), 4): ci.draw_rect(Rect2(nx, y, 1, 2), Color(CHALK, 0.5))
	var px: float = X.call(float(c.get("lot_h", 0.0))); var py := y1
	for q in G.lot_bids(c):
		var qx: float = X.call(float(q[0])); var qy: float = Y.call(float(q[1])); ci.draw_rect(Rect2(px, py, qx - px, 1), gold); ci.draw_rect(Rect2(qx, qy, 1, py - qy + 1), gold); ci.draw_rect(Rect2(qx - 1, qy - 1, 3, 3), Color("fff2dc")); px = qx; py = qy
	ci.draw_rect(Rect2(px, py, maxf(0.0, nx - px), 1), gold)
static func _sold(st: Control) -> void:
	var past: Array = G.state.get("auction_log", []); var y := 24.0
	for k in mini(4, past.size()):
		var e: Dictionary = past[k]; var c := Desk.sheet(st, "note_photo", Vector2(416, y), Vector2(176, 21)); c.tooltip_text = "Day %d: %s sold for %s gold, %s times its market price%s." % [int(e.day), String(e.nm), Coin.s(e.gold), str(e.x), " after a bidding war" if e.war else ""]; c.mouse_filter = Control.MOUSE_FILTER_STOP; var war: bool = e.war
		Desk.paint(c, Vector2(2, 2), Vector2(18, 17), func(ci): if String(e.sp) != "": CardPic.draw_crop(ci, String(e.sp), int(e.v), Rect2(0, 0, 18, 17)))
		Desk.words(c, String(DB.species[e.sp].name) if DB.species.has(e.sp) else String(e.nm), Vector2(24, 2), 90, "", 13).add_theme_color_override("font_color", (DB.RARITY_COL[int(e.v)] as Color).darkened(0.45)); Desk.words(c, "x%s" % str(e.x), Vector2(112, 3), 26, "Red" if war else "Soft", 12, HORIZONTAL_ALIGNMENT_RIGHT); Desk.words(c, Coin.s(e.gold), Vector2(138, 2), 34, "Strong", 13, HORIZONTAL_ALIGNMENT_RIGHT); y += 23.0
	var n := Desk.sheet(st, "note_kraft", Vector2(416, 118 if not past.is_empty() else 98), Vector2(176, 25 if not past.is_empty() else 45), "" if not past.is_empty() else "gold"); var keen := G.lot_keen(); n.mouse_filter = Control.MOUSE_FILTER_STOP; n.tooltip_text = "Bidders pay more in a shop of a higher rank with more appeal."
	if past.is_empty(): var e2 := Desk.sheet(st, "note_photo", Vector2(438, 34), Vector2(132, 46), "red"); Desk.words(e2, "Sold lately", Vector2(8, 7), 116, "Strong", 15, HORIZONTAL_ALIGNMENT_CENTER); Desk.words(e2, "Nothing yet", Vector2(8, 24), 116, "Soft", 13, HORIZONTAL_ALIGNMENT_CENTER); Desk.words(n, "Rank and appeal raise the bids", Vector2(8, 24), 160, "Caption", 12, HORIZONTAL_ALIGNMENT_CENTER)
	Desk.words(n, "Bids here: x%.1f to x%.1f" % [float(G.LOT_PAYS[0]) + keen, float(G.LOT_PAYS[1]) + keen], Vector2(8, 5 if not past.is_empty() else 8), 160, "Strong", 13, HORIZONTAL_ALIGNMENT_CENTER)

# ================================================================== the Grading Desk
static func grading(win) -> void:
	## The card picked lies on the velvet under the glass. The sheet beside it has the five grades: how likely each is, and what this card would be worth with it.
	var st := Desk.page(win, "grading"); var have := G.count("moonsilver"); var cards: Array = G.state.cards.filter(func(c): return int(c.get("slab", 0)) == 0 and not c.has("spell"))
	cards.sort_custom(func(x, y): return G.card_value(x) > G.card_value(y)); var c := pick_of(cards, int(win.tray_sel)); var now := G.card_value(c) if not c.is_empty() else 0; var odds := G.slab_odds(c); var mean := 0.0
	if c.is_empty(): Desk.hole(st).position = Vector2(54, 62)
	else: Desk.card(st, c, Vector2(9, 13)); Desk.pic(st, Desk.tex("lens"), Vector2(106, 112))
	for k in 5:
		var g := 6 + k; var x := 162.0 + k * 87.0; var o := float(odds.get(g, 0.0)); var w := G.slab_worth(c, g) if not c.is_empty() else 0; mean += o * w; var times := float(DB.SLAB[g])
		Desk.paint(st, Vector2(x + 22, 15), Vector2(40, 23), func(ci): ci.draw_rect(Rect2(0, 0, 40, 23), UIKit.NIGHT); ci.draw_rect(Rect2(1, 1, 38, 21), Color("d0deff") if o > 0.0 else Color("b9b4b0")); ci.draw_rect(Rect2(1, 1, 38, 1), Color.WHITE); ci.draw_rect(Rect2(3, 18, 34, 2), DB.RARITY_COL[k]); Desk.draw_words(ci, str(g), Vector2(0, -1), 40, 18, UIKit.INK, HORIZONTAL_ALIGNMENT_CENTER, true))
		Desk.words(st, "%d%% chance" % int(round(o * 100.0)) if o > 0.0 else "Never", Vector2(x, 41), 83, "" if o > 0.0 else "Soft", 13, HORIZONTAL_ALIGNMENT_CENTER); Desk.bar(st, o / 0.7, Vector2(x + 10, 57), 63, 6)
		if c.is_empty(): Desk.words(st, "x%s" % str(times), Vector2(x, 72), 83, "Strong", 16, HORIZONTAL_ALIGNMENT_CENTER); continue
		Desk.words(st, "%s gold" % Coin.s(w), Vector2(x, 67), 83, "Strong", 15, HORIZONTAL_ALIGNMENT_CENTER); var up := Coin.q(w) - Coin.q(now); Desk.words(st, "Same" if up == 0 else Coin.s(up, true), Vector2(x, 85), 83, "Green" if up > 0 else ("Red" if up < 0 else "Soft"), 13, HORIZONTAL_ALIGNMENT_CENTER)
	# ---- the one thing to do
	if not c.is_empty(): Desk.words(st, "Worth %s gold now. About %s once it is graded." % [Coin.s(now), Coin.s(mean)], Vector2(158, 118), 270, "Light", 14); Desk.words(st, "Mint cards never get less than an 8." if c.get("mint", false) else "A grade is permanent.", Vector2(158, 156), 270, "CaptionLight", 12)
	else: Desk.words(st, "Every card you own is already graded.", Vector2(158, 118), 270, "Light", 14)
	var gb := Desk.key(st, "Grade it", func(): _grade(win, c), Vector2(158, 134), Vector2(78, 21), "GoldButton", "" if have > 0 and not c.is_empty() else ("Pick a card first." if c.is_empty() else G.rare_hint({"moonsilver": 1})), "Uses 1 Moonsilver."); gb.name = "Grade"
	Desk.icon(st, "moonsilver", Vector2(244, 137), "Moonsilver: each card you grade uses one."); Desk.words(st, "1 of %d" % have if have > 0 else "You have no Moonsilver", Vector2(262, 138), 150, "Light" if have > 0 else "LightBad", 14)
	# ---- the last few you had graded
	var past: Array = G.state.get("graded_log", []); Desk.pic(st, Desk.tex("lamp"), Vector2(544, 115))
	if not past.is_empty(): Desk.words(st, "Last graded", Vector2(420, 116), 120, "CaptionLight", 12)
	for i in mini(4, past.size()):
		var e: Dictionary = past[i]; Desk.paint(st, Vector2(420 + i * 30, 131), Vector2(28, 42), func(ci):
			ci.draw_rect(Rect2(0, 0, 28, 42), UIKit.NIGHT); ci.draw_rect(Rect2(1, 1, 26, 40), Color("d0deff")); ci.draw_rect(Rect2(1, 1, 26, 1), Color.WHITE)
			if DB.species.has(String(e.sp)): CardPic.draw_crop(ci, String(e.sp), int(e.v), Rect2(3, 3, 22, 22))
			Desk.draw_words(ci, str(int(e.g)), Vector2(0, 25), 28, 15, UIKit.INK, HORIZONTAL_ALIGNMENT_CENTER, true), "%s: graded %d. It was worth %s gold, and is now worth %s." % [String(DB.species[e.sp].name) if DB.species.has(String(e.sp)) else "A card", int(e.g), Coin.s(e.was), Coin.s(e.now)])
	Desk.words(st, "Cards without a grade: %d" % cards.size(), Vector2(13, 187), 250, "Light", 13); Desk.words(st, "D: in your deck.  S: on sale.", Vector2(400, 187), 194, "CaptionLight", 12, HORIZONTAL_ALIGNMENT_RIGHT); var gr := Desk.thumbs(13, 4)
	for k in cards: Desk.thumb(gr, k, "D" if G.state.player.deck.has(int(k.uid)) else ("S" if k.get("stall", false) else ""), func(): win.tray_sel = int(k.uid); Sfx.play("ui_click", 0.5); win.rebuild(), "", is_same(k, c))
	Desk.scroll(st, gr, Vector2(13, 203), Vector2(584, 67))
static func _grade(win, c: Dictionary) -> void:
	var gr := G.grade_card(c)
	if gr == 0: Sfx.play("error"); return
	Sfx.play("reward" if gr >= 9 else "confirm", 0.6); G.toast.emit("Graded %d.  %s" % [gr, ["A low grade.", "A fair grade.", "A good grade.", "A great grade. Collectors will pay more for it.", "A perfect 10!"][gr - 6]], "star"); win._show_result(c)

# ================================================================== repairs: the Appraisal Desk (the Restoration Table shows the same trays)
static func due_words(o: Dictionary) -> String:
	var left: int = int(o.due) - int(G.state.day); return "%d day%s late" % [-left, "" if left == -1 else "s"] if left < 0 else ("Due today" if left == 0 else "Due in %d day%s" % [left, "" if left == 1 else "s"])
static func fix_why(win) -> String:
	## Why a card cannot be restored right now, or "".
	var t: Dictionary = win._table(); return "You need a Restoration Table." if t.is_empty() else ("" if Loads.can(t, G.restore_cost()) else "You need 1 gel and 1 paper.")
static func repairs(win) -> void:
	## Three trays a customer's card passes through: to restore, ready to mail back, in the mail. The card picked lies on the pad, with whose it is and what they pay.
	var st := Desk.page(win, "repairs"); var os: Array = G.repairs().duplicate(); os.sort_custom(func(x, y): return int(x.due) < int(y.due)); var sel: Dictionary = {}
	for o in os: if int(o.uid) == int(win.tray_sel): sel = o
	if sel.is_empty():
		for s in ["done", "in", "sent"]: for o in os: if sel.is_empty() and String(o.stage) == s: sel = o
	for k in 3:
		var s: String = ["in", "done", "sent"][k]; var x := 134.0 + k * 158.0; var mine: Array = os.filter(func(o): return String(o.stage) == s); var tray := Desk.thumbs(3, 5)
		Desk.words(st, ["To restore", "Ready to mail", "In the mail"][k] + (": %d" % mine.size() if not mine.is_empty() else ""), Vector2(x + 24, 5), 104, "", 13, HORIZONTAL_ALIGNMENT_CENTER)
		for o in mine:
			var v := UIKit.vbox(-1); var late: bool = s != "sent" and int(o.due) < int(G.state.day); Desk.thumb(v, o.card, "", func(): win.tray_sel = int(o.uid); Sfx.play("ui_click", 0.5); win.rebuild(), "", is_same(o, sel)); var d: int = int(o.due) - int(G.state.day)
			var tl := UIKit.label(("late" if late else ("today" if d == 0 else "%d day%s" % [d, "" if d == 1 else "s"])) if s != "sent" else ("pays now" if int(G.state.day) >= int(o.get("back", 0)) else "tomorrow"), "LightBad" if late else "Dim"); tl.add_theme_font_size_override("font_size", 12); tl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; v.add_child(tl); tray.add_child(v)
		for q in range(mine.size(), 3): Desk.hole(tray)
		Desk.scroll(st, tray, Vector2(x + 9, 26), Vector2(138, 72))
	var c := Desk.sheet(st, "note", Vector2(134, 116), Vector2(468, 154))
	if sel.is_empty(): _repairs_how(win, st, c)
	else: _repair(win, st, c, sel)
	var n := Desk.sheet(st, "note_kraft", Vector2(6, 184), Vector2(122, 86)); var cap := G.repair_cap(); Desk.words(n, "Repairs", Vector2(12, 11), 56, "Strong", 16); Desk.words(n, "%d of %d" % [os.size(), cap], Vector2(66, 13), 44, "", 14, HORIZONTAL_ALIGNMENT_RIGHT)
	Desk.paint(n, Vector2(12, 32), Vector2(98, 9), func(ci):                  # a place for each card you may have here at once
		var w := mini(11, 98 / maxi(1, cap))
		for k in cap:
			var r := Rect2(k * w, 0, w - 2, 9); ci.draw_rect(r, UIKit.INK if k < os.size() else Color(0, 0, 0, 0.13))
			if k < os.size(): ci.draw_rect(r.grow(-1), Color("f3e8cc")), "Room for %d more. A better desk or Restoration Table makes room for more." % maxi(0, cap - os.size()))
	Desk.words(n, "Up to %d a day" % G.drop_quota(), Vector2(12, 46), 98, "Soft", 13); Desk.words(n, "%d paid so far" % int(G.state.stats.get("repairs", 0)), Vector2(12, 61), 98, "Soft", 13)
static func _repairs_how(win, st: Control, c: Control) -> void:
	Desk.hole(st).position = Vector2(47, 62); Desk.pic(st, Desk.tex("loupe"), Vector2(66, 86)); Desk.words(c, "How repairs work", Vector2(14, 7), 300, "Title", 18); Desk.rule(c, Vector2(14, 29), 440); var y := 36.0; var table: bool = not win._table().is_empty(); var i := 1
	for r in [["blank_card", "Customers leave worn cards with you at the counter."], ["gel", "Restore each one at a Restoration Table, with 1 gel and 1 paper."], ["paper", "Mail it back within %d days." % G.REPAIR_DAYS], ["gold", "They come in and pay %d%% of what the card is worth restored." % int(G.REPAIR_SHARE * 100.0)]]:
		Desk.words(c, "%d" % i, Vector2(14, y), 12, "Strong", 15); Desk.icon(c, String(r[0]), Vector2(28, y + 1)); Desk.words(c, String(r[1]), Vector2(50, y + 1), 404, "", 14); y += 21.0; i += 1
	Desk.words(c, "Nobody has left one yet." if table else "First, build a Restoration Table.", Vector2(14, 125), 440, "Soft" if table else "Red", 14)
static func _repair(win, st: Control, c: Control, o: Dictionary) -> void:
	Desk.card(st, o.card, Vector2(18, 13)); var who: Dictionary = G.regular_by(int(o.who)); var stage := String(o.stage); var late: bool = stage != "sent" and int(o.due) < int(G.state.day)
	var well := UIKit.sunk_box(Color("1f150e"), UIKit.NIGHT, 0, 0); Desk.box(c, well, Vector2(12, 12), Vector2(68, 68)); Desk.person(c, int(o.look), float(o.hue), Vector2(14, 14), true, String(o.get("kind", "")))
	Desk.words(c, String(o.name), Vector2(90, 9), 190, "Title", 18); Desk.words(c, String(DB.PATRONS[String(o.kind)].name) if DB.PATRONS.has(String(o.kind)) else "Customer", Vector2(90, 30), 100, "Soft", 13)
	if not who.is_empty(): Desk.hearts(c, G.hearts(who), Vector2(88, 45))
	Desk.words(c, String(DB.species[o.card.sp].name), Vector2(90, 64), 190, "Strong", 14); Desk.words(c, due_words(o) if stage != "sent" else ("They pay when they come in" if int(G.state.day) >= int(o.get("back", 0)) else "Mailed today. They pay tomorrow"), Vector2(230, 12), 224, "Red" if late else "Soft", 14, HORIZONTAL_ALIGNMENT_RIGHT)
	Desk.rule(c, Vector2(12, 86), 444); var x := 12.0
	for g in 3:                                                        # what they pay, by how well it is done
		var q := o.duplicate(); q["grade"] = g; var on: bool = stage != "in" and clampi(int(o.get("grade", 1)), 0, 2) == g; Desk.box(c, UIKit.paper_box(UIKit.PAPER_HI, UIKit.LINE, 0, 0, UIKit.BRASS if on else Color(0, 0, 0, 0)), Vector2(x, 92), Vector2(92, 38))
		Desk.words(c, ["Rough work", "Good work", "Mint work"][g], Vector2(x + 6, 94), 80, "Strong" if on else "Soft", 13, HORIZONTAL_ALIGNMENT_CENTER); Desk.words(c, "%s gold" % Coin.s(G.repair_fee(q)), Vector2(x + 6, 109), 80, "Strong" if stage == "in" or on else "Soft", 15, HORIZONTAL_ALIGNMENT_CENTER); x += 96.0
	Desk.words(c, "Each day late takes %d%% off." % int(G.REPAIR_LATE * 100.0), Vector2(12, 132), 280, "Caption", 12)
	Desk.words(c, "Worth %s gold%s" % [Coin.s(G.card_value(o.card)), ", %s once restored" % Coin.s(G.full_value(o.card)) if o.card.get("worn", false) else ""], Vector2(284, 64), 170, "Soft", 13, HORIZONTAL_ALIGNMENT_RIGHT)
	if stage == "in": var t: Dictionary = win._table(); Desk.key(c, "Restore", func(): Jobs.open(win.hud, t, Jobs.restore(t, o.card)), Vector2(-14, 98), Vector2(118, 26), "GoldButton", fix_why(win), "Restore it at the bench. Uses 1 gel and 1 paper.")
	elif stage == "done": Desk.key(c, "Mail back", func(): G.mail_repair(o); Sfx.play("paper", 0.6), Vector2(-14, 98), Vector2(118, 26), "GoldButton", "", "They come in to pay the day after.")
	else: Desk.pic(c, Desk.tex("env"), Vector2(360, 94)); Desk.pic(c, Desk.tex("wax_green"), Vector2(378, 104))

# ================================================================== the Card Gallery
static func gallery(win) -> void:
	## A damask wall of gold frames, one for each card there is room to show, and the visitors who pay to look at them.
	var st := Desk.page(win, "gallery"); var cap := G.gallery_cap(); var shown: Array = G.state.cards.filter(func(c): return c.get("show", false)); shown.sort_custom(func(x, y): return G.card_value(x) > G.card_value(y)); var rows := 1 if cap <= 8 else 2; var per := int(ceilf(cap / float(rows))); var step := floorf(597.0 / per)
	var flip := func(c: Dictionary) -> void: c.show = not c.get("show", false); c.stall = false; Sfx.play("place" if c.show else "ui_click", 0.6); G.changed.emit()
	for k in cap:
		var at := Vector2(roundf(6.0 + (k % per) * step + (step - 52.0) / 2.0), (38.0 if rows == 1 else 11.0) + (k / per) * 70.0); Desk.pic(st, Desk.tex("frame_gold" if k < shown.size() else "frame_empty"), at)
		if k < shown.size(): var c: Dictionary = shown[k]; var box := Control.new(); Desk.put(st, box, at + Vector2(6, 6), Vector2(40, 52)); Desk.thumb(box, c, "", func(): flip.call(c), "Visitors pay about %s gold a day to see it.\nClick to take it down." % _tenth(G.gallery_pay(c)))
		if rows == 1: Desk.words(st, ("%s a day" % _tenth(G.gallery_pay(shown[k]))) if k < shown.size() else "Empty", at + Vector2(-10, 68), 72, "Light" if k < shown.size() else "Dim", 13, HORIZONTAL_ALIGNMENT_CENTER)
	for k in mini(7, int(ceilf(shown.size() / 2.0))): Desk.back(st, k * 5 + int(G.state.day), fmod(k * 0.37 + int(G.state.day) * 0.13, 1.0), Vector2(30 + (k * 3 % 7) * 82 + (k % 2) * 9, 141))
	var free: Array = G.state.cards.filter(func(c): return not c.get("show", false)); free.sort_custom(func(x, y): return G.card_value(x) > G.card_value(y)); Desk.words(st, "Your cards: %d" % free.size(), Vector2(13, 188), 180, "Light", 13); Desk.words(st, "Click one to hang it", Vector2(240, 188), 196, "CaptionLight", 12, HORIZONTAL_ALIGNMENT_RIGHT); var g := Desk.thumbs(9, 5); var full: bool = shown.size() >= cap
	for c in free: Desk.thumb(g, c, "D" if G.state.player.deck.has(int(c.uid)) else ("S" if c.get("stall", false) else ""), func(): no_room("Every frame is taken. Take a card down first.") if full else flip.call(c), "Visitors would pay about %s gold a day to see it." % _tenth(G.gallery_pay(c)))
	Desk.scroll(st, g, Vector2(13, 204), Vector2(424, 66)); var n := Desk.sheet(st, "note", Vector2(452, 186), Vector2(148, 84)); Desk.words(n, "Visitors pay", Vector2(12, 7), 124, "Soft", 13); Desk.words(n, "%s gold a day" % Coin.s(G.gallery_income()), Vector2(12, 20), 124, "Title", 18); Desk.rule(n, Vector2(12, 43), 124)
	Desk.words(n, "On show: %d of %d" % [shown.size(), cap], Vector2(12, 47), 124, "", 13); Desk.words(n, "A bigger shop shows more" if int(G.state.hall_level) < DB.HALL_UPGRADES.size() - 1 else "You keep every card shown", Vector2(12, 62), 124, "Caption", 12)
static func _tenth(v: float) -> String: return ("%.1f" % (v / 10.0)) if v < 100.0 else Coin.s(v)

# ================================================================== the Window Display
static func window(win) -> void:
	## The shop's window from the street: the cards in it stand on brass easels under lamps, and people stop to look.
	var st := Desk.page(win, "window"); var cap := G.window_cap(); var inside: Array = G.window_cards(); inside.sort_custom(func(x, y): return int(x.v) * 1000000 + G.card_value(x) > int(y.v) * 1000000 + G.card_value(y))
	var flip := func(c: Dictionary) -> void: c["win"] = not c.get("win", false); Sfx.play("place" if c.win else "ui_click", 0.6); G.changed.emit()
	for k in maxi(cap, inside.size()):
		if k >= (3 if cap <= 3 else 12): break
		var c: Dictionary = inside[k] if k < inside.size() else {}
		if cap <= 3:
			var x := 46.0 + k * 123.0; var r := Rect2(x + 4, 11, 90, 151); Desk.pic(st, Desk.tex("stand"), Vector2(x + 13, 160))
			if c.is_empty(): Desk.paint(st, r.position, r.size, func(ci): ci.draw_rect(Rect2(Vector2.ZERO, r.size), Color(0, 0, 0, 0.35)); ci.draw_rect(Rect2(Vector2(0.5, 0.5), r.size - Vector2.ONE), Color(UIKit.BRASS, 0.7), false, 1.0); Desk.draw_words(ci, "Empty", Vector2(0, 66), 90, 15, Color(UIKit.CREAM, 0.55), HORIZONTAL_ALIGNMENT_CENTER)); continue
			var up := int(Decor.WINDOW_CARD * (1 + int(c.v))); Desk.card(st, c, Vector2(x, 10)); Desk.pic(st, Desk.tex("plate"), Vector2(x + 37, 163)); Desk.words(st, "+%d" % up, Vector2(x + 37, 161), 24, "Strong", 13, HORIZONTAL_ALIGNMENT_CENTER)
			Desk.hot(st, r.position, r.size, func(ci): if ci.is_hovered(): ci.draw_rect(Rect2(Vector2(0.5, 0.5), r.size - Vector2.ONE), UIKit.CREAM, false, 1.0), func(): flip.call(c), "%s: +%d appeal.\nClick to take it out of the window." % [G.inst_name(c), up])
		else:
			var at := Vector2(52 + (k % 6) * 56, 18 + (k / 6) * 68); Desk.pic(st, Desk.tex("frame_gold" if not c.is_empty() else "frame_empty"), at)
			if not c.is_empty(): var box := Control.new(); Desk.put(st, box, at + Vector2(6, 6), Vector2(40, 52)); Desk.thumb(box, c, "", func(): flip.call(c), "+%d appeal. Click to take it out of the window." % int(Decor.WINDOW_CARD * (1 + int(c.v))))
	for k in mini(3, inside.size()): Desk.back(st, k * 7 + int(G.state.day) * 3, fmod(0.21 + k * 0.43, 1.0), Vector2([452, 512, 560][k], 142 - (k % 2) * 2))
	var n := Desk.sheet(st, "note", Vector2(444, 8), Vector2(154, 124)); Desk.words(n, "+%d appeal" % int(G.window_pull()), Vector2(12, 7), 130, "Title", 19); Desk.words(n, "A nicer window brings people in", Vector2(12, 29), 130, "Caption", 12); Desk.rule(n, Vector2(12, 45), 130); var y := 48.0
	for v in 5: var l := Desk.words(n, String(DB.RARITY[v]), Vector2(12, y), 80, "", 13); l.add_theme_color_override("font_color", (DB.RARITY_COL[v] as Color).darkened(0.45)); Desk.words(n, "+%d" % int(Decor.WINDOW_CARD * (1 + v)), Vector2(92, y), 50, "Strong", 13, HORIZONTAL_ALIGNMENT_RIGHT); y += 14.0
	var free: Array = G.state.cards.filter(func(c): return G.card_free(c) and not c.get("worn", false)); free.sort_custom(func(x, y2): return int(x.v) * 1000000 + G.card_value(x) > int(y2.v) * 1000000 + G.card_value(y2)); Desk.words(st, "Your spare cards: %d" % free.size(), Vector2(13, 188), 200, "Light", 13); Desk.words(st, "%d of %d in the window. They are not for sale while shown." % [inside.size(), cap], Vector2(220, 188), 376, "CaptionLight", 12, HORIZONTAL_ALIGNMENT_RIGHT)
	if free.is_empty(): Desk.words(st, "You have no spare cards.", Vector2(13, 222), 583, "Dim", 14, HORIZONTAL_ALIGNMENT_CENTER)
	var g := Desk.thumbs(13, 4)
	for c in free: Desk.thumb(g, c, "", func(): no_room("The window is full. Take a card out first.") if inside.size() >= cap else flip.call(c), "+%d appeal in the window." % int(Decor.WINDOW_CARD * (1 + int(c.v))))
	Desk.scroll(st, g, Vector2(13, 204), Vector2(584, 66))

# ================================================================== the Cellar
static func cellar(win) -> void:
	## Shelves of boxed cards, each with what it has gained so far; the card picked lies on the cloth, and the note shows what the nights to come do for it.
	var st := Desk.page(win, "cellar"); var cap := G.cellar_cap(); var inside: Array = G.cellar_cards(); inside.sort_custom(func(x, y): return G.vintage(x) > G.vintage(y) if G.vintage(x) != G.vintage(y) else G.card_value(x) > G.card_value(y)); var free: Array = G.state.cards.filter(func(c): return G.card_free(c) and not c.get("worn", false)); free.sort_custom(func(x, y): return G.card_value(x) > G.card_value(y))
	var c := pick_of(inside + free, int(win.tray_sel)); var full: bool = inside.size() >= cap
	var flip := func(k: Dictionary) -> void:
		if not k.get("cellar", false) and G.cellar_cards().size() >= cap: Sfx.play("error"); return
		k["cellar"] = not k.get("cellar", false); win.tray_sel = int(k.uid); Sfx.play("place", 0.6); G.changed.emit()
	if c.is_empty(): Desk.hole(st).position = Vector2(54, 62)
	else: Desk.card(st, c, Vector2(24, 13))
	var g := GridContainer.new(); g.columns = 8; g.add_theme_constant_override("h_separation", 14); g.add_theme_constant_override("v_separation", 13)
	for k in maxi(cap, inside.size()):
		var v := UIKit.vbox(-1); v.custom_minimum_size.y = 67; g.add_child(v)
		if k >= inside.size(): Desk.hole(v, "An empty place."); continue
		var h: Dictionary = inside[k]; Desk.thumb(v, h, "", func(): win.tray_sel = int(h.uid); Sfx.play("ui_click", 0.5); win.rebuild(), "", is_same(h, c)); var gl := UIKit.label("+%d%%" % int(round(G.vintage(h) * 100.0)), "Gold"); gl.add_theme_font_size_override("font_size", 13); gl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; v.add_child(gl)
	Desk.scroll(st, g, Vector2(163, 12), Vector2(436, 156))
	if cap <= 8 and inside.size() <= 8: Desk.words(st, "A better model adds more shelves", Vector2(163, 116), 436, "Dim", 13, HORIZONTAL_ALIGNMENT_CENTER)
	Desk.words(st, "Your spare cards: %d" % free.size(), Vector2(13, 188), 180, "Light", 13); var gr := Desk.thumbs(8, 4); Desk.words(st, "Stored: %d of %d" % [inside.size(), cap], Vector2(240, 188), 130, "CaptionLight", 12, HORIZONTAL_ALIGNMENT_RIGHT)
	for f in free: Desk.thumb(gr, f, "", func(): win.tray_sel = int(f.uid); Sfx.play("ui_click", 0.5); win.rebuild(), "", is_same(f, c))
	if free.is_empty(): Desk.words(st, "You have no spare cards.", Vector2(13, 222), 360, "Dim", 14, HORIZONTAL_ALIGNMENT_CENTER)
	Desk.scroll(st, gr, Vector2(13, 204), Vector2(362, 66)); var n := Desk.sheet(st, "note", Vector2(384, 185), Vector2(214, 85))
	var step := int(round(G.vintage({"laid": 1}) * 100.0)); var most := G.cellar_most()
	if c.is_empty(): Desk.text(n, "Cards gain %d%% every night they spend here. They keep it when you bring them back up." % step, Vector2(12, 8), 190, "", 14); return
	var laid := int(c.get("laid", 0)); var stored: bool = c.get("cellar", false); var base := float(G.card_value(c)) / (1.0 + G.vintage(c))
	Desk.words(n, "%s gold now" % Coin.s(G.card_value(c)), Vector2(12, 6), 96, "Strong", 15); Desk.words(n, "%s at best" % Coin.s(base * (1.0 + G.vintage({"laid": most}))), Vector2(12, 23), 96, "Green", 13); Desk.words(n, "Full" if laid >= most else "in %d night%s" % [most - laid, "" if most - laid == 1 else "s"], Vector2(12, 37), 96, "Soft", 12)
	Desk.paint(n, Vector2(110, 8), Vector2(92, 46), func(ci):              # its value from the first night to the last, and where it is now
		ci.draw_rect(Rect2(0, 45, 92, 1), UIKit.INK_SOFT); ci.draw_rect(Rect2(0, 0, 1, 46), UIKit.INK_SOFT)
		for t in most: var a := Vector2(2 + 88.0 * t / most, 43 - 38.0 * (t + 1) / most).round(); ci.draw_rect(Rect2(a, Vector2(maxf(1.0, floorf(88.0 / most) - 1.0), 44 - a.y)), UIKit.BRASS if t < laid else Color("d8c08e")), "Its value, night by night: %d%% more each night, up to %d%%." % [step, step * most])
	Desk.key(n, "Bring it up" if stored else "Store it", func(): flip.call(c), Vector2(12, 57), Vector2(88, 20), "Small" if stored else "GoldButton", "" if stored or not full else "The cellar is full.", "It keeps what it has gained." if stored else "It gains %d%% every night." % step)

# ================================================================== the Bargain Bin
static func bin(win) -> void:
	## A crate of cards at half price, under its banner, and beside it the spare cards that could go in.
	var st := Desk.page(win, "bin"); G.bin_tidy(); var inside := G.bin_cards(); var cap := G.bin_cap(); var worth := 0
	for c in inside: worth += G.bin_price(c)
	inside.sort_custom(func(x, y): return G.bin_price(x) > G.bin_price(y)); Desk.words(st, "Half price: %d of %d" % [inside.size(), cap], Vector2(54, 8), 206, "LightStrong", 16, HORIZONTAL_ALIGNMENT_CENTER)
	var g := GridContainer.new(); g.columns = 6; g.add_theme_constant_override("h_separation", 5); g.add_theme_constant_override("v_separation", 3)
	for k in maxi(cap, inside.size()):
		var v := UIKit.vbox(-2); g.add_child(v)
		if k >= inside.size(): Desk.hole(v, "Room for one more card."); v.add_child(UIKit.spacer(1, 14)); continue
		var c: Dictionary = inside[k]; Desk.thumb(v, c, "", func(): c["bin"] = false; Sfx.play("ui_click", 0.6); G.changed.emit(), "In the bin for %s gold. Click to take it out." % Coin.s(G.bin_price(c))); var pl := UIKit.label(Coin.s(G.bin_price(c)), "Gold"); pl.add_theme_font_size_override("font_size", 13); pl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; v.add_child(pl)
	Desk.scroll(st, g, Vector2(20, 52), Vector2(276, 206))
	var free: Array = G.state.cards.filter(func(c): return G.card_free(c) and not c.get("worn", false) and not c.get("bin", false)); free.sort_custom(func(x, y): return G.card_value(x) < G.card_value(y)); var full: bool = inside.size() >= cap
	Desk.key(st, "Fill with spare copies", func(): if G.bin_fill() == 0: G.toast.emit("Nothing to add. You have no spare Common or Uncommon copies.", "house"), Vector2(318, 10), Vector2(140, 20), "Small", "The bin is full." if full else "", "Adds spare Commons and Uncommons, cheapest first. You keep one of each."); Desk.key(st, "Empty the bin", func(): G.bin_empty(), Vector2(464, 10), Vector2(90, 20), "Small", "The bin is empty." if inside.is_empty() else "")
	Desk.words(st, "Your spare cards: %d" % free.size(), Vector2(325, 44), 150, "Light", 13); Desk.words(st, "Sold today: %d" % int(G.today().get("bin", 0)), Vector2(480, 44), 116, "CaptionLight", 12, HORIZONTAL_ALIGNMENT_RIGHT); var gr := Desk.thumbs(6, 4)
	var drop := func(c: Dictionary) -> void: c["bin"] = true; Sfx.play("place", 0.6); G.changed.emit()
	for c in free: Desk.thumb(gr, c, "", func(): no_room("The bin is full.") if full else drop.call(c), "It would sell from the bin for %s gold." % Coin.s(G.bin_price(c)))
	if free.is_empty(): Desk.text(st, "You have no spare cards.", Vector2(330, 130), 262, "Dim", 14, 0, HORIZONTAL_ALIGNMENT_CENTER)
	Desk.scroll(st, gr, Vector2(325, 60), Vector2(272, 174)); Desk.text(st, "Customers who find nothing they like or can afford look here. Collectors never do." if inside.is_empty() else "All of it sells for %s gold. Collectors and patrons never buy from a bin." % Coin.s(worth), Vector2(326, 237), 270, "CaptionLight", 12)

# ================================================================== the Trade-in Counter
static func tradein(win) -> void:
	## Four places at the counter: at each, someone with a card to sell, and what they ask for it.
	var st := Desk.page(win, "tradein"); var os: Array = G.trade_ins(); var room := 1 + G.best_level("trade_counter")
	for k in 4:
		var x := 6.0 + k * 150.0
		if k >= os.size():
			if k < room: Desk.words(st, "Nobody here", Vector2(x + 10, 150), 126, "Dim", 15, HORIZONTAL_ALIGNMENT_CENTER); Desk.text(st, "New sellers come every morning.", Vector2(x + 14, 170), 118, "CaptionLight", 12, 0, HORIZONTAL_ALIGNMENT_CENTER); continue
			Desk.pic(st, Desk.tex("shutter"), Vector2(x + 1, 0)); Desk.words(st, "Closed", Vector2(x + 41, 25), 62, "Strong", 14, HORIZONTAL_ALIGNMENT_CENTER); var t := UIKit.smooth(DB.fixture_tex("trade_counter", 0, k), 2)      # the model that opens it
			Desk.pic(st, t, Vector2(x + 73 - floorf(t.get_width() / 2.0), 196 - t.get_height()), Color(0.52, 0.46, 0.5)); Desk.text(st, "The %s model\nopens this window" % String(DB.MODEL_WORDS[k]), Vector2(x + 10, 206), 126, "Dim", 14, 0, HORIZONTAL_ALIGNMENT_CENTER); continue
		var o: Dictionary = os[k]; var c: Dictionary = o.card; var h := absi(hash([int(o.uid), "seller"])); var worth := G.card_value(c); Desk.person(st, h % DB.TOWNSFOLK.size(), float(h % 97) / 97.0, Vector2(x + 41, 1), true); Desk.card(st, c, Vector2(x + 24, 57))
		var far: bool = not G.town(String(o.isle)).found; var new_: bool = not G.discovered(String(c.sp), int(c.v)); var tag := "New to you" if new_ else ("Not reached yet" if far else String(DB.biome_info(String(o.isle)).name)); Desk.words(st, tag, Vector2(x + 8, 212), 130, "LightWarn" if new_ or far else "Dim", 13, HORIZONTAL_ALIGNMENT_CENTER).tooltip_text = "From %s." % String(DB.biome_info(String(o.isle)).name)
		Desk.words(st, "Worth %s gold" % Coin.s(worth), Vector2(x + 8, 226), 130, "Light", 14, HORIZONTAL_ALIGNMENT_CENTER)
		Desk.key(st, "Buy for %s" % Coin.s(int(o.ask)), func(): Sfx.play("coin") if G.buy_trade_in(o) else Sfx.play("error"), Vector2(x + 22, 243), Vector2(102, 22), "GoldButton", "You do not have enough gold." if G.funds() < Coin.q(int(o.ask)) else "", "%s gold less than it is worth. It goes with your spare cards." % Coin.s(worth - int(o.ask)))

# ================================================================== the Deck Table
static func decks(win) -> void:
	## Eight dyed covers on the felt, one an element: how many cards of it are on sale, and how much more they would fetch together. Under them, what is on sale of the one featured.
	var st := Desk.page(win, "decks"); var now := G.feature(); var why := G.feature_why(); var gain := int(round(G.feature_gain() * 100.0)); var i := 0
	for e in DB.ELEMENT:
		var el := String(e); var on := el == now; var n := G.feature_count(el); var x := 15.0 + (i % 4) * 146.0; var y := 14.0 + (i / 4) * 88.0; i += 1; var shut: bool = why != "" and not on
		var b := Desk.hot(st, Vector2(x, y - (2 if on else 0)), Vector2(140, 82), func(ci):
			ci.draw_style_box(UIKit.piece("side_%s_%s" % [el, "on" if on else ("hover" if ci.is_hovered() and not shut else "off")], 9, 8, 8, 8, 0, 0, 0, 0, true), Rect2(0, 0, 140, 82)); CardView.badge(ci, Vector2(26, 21), el)
			Desk.draw_words(ci, String(DB.ELEMENT[el][0]), Vector2(42, 11), 90, 17, UIKit.CREAM, HORIZONTAL_ALIGNMENT_LEFT, true); Desk.draw_words(ci, "%d on sale" % n, Vector2(16, 38), 116, 14, Color(UIKit.CREAM, 0.95 if n > 0 else 0.6))
			Desk.draw_words(ci, "+%s gold" % Coin.s(G.feature_extra(el)) if n > 0 else "Nothing to gain", Vector2(16, 55), 116, 14, Color("fee0b8") if n > 0 else Color(UIKit.CREAM, 0.5), HORIZONTAL_ALIGNMENT_LEFT, n > 0)
			if on: ci.draw_texture(DB.icon("star"), Vector2(118, 5)),
			func(): Sfx.play("reward" if G.set_feature(el) else "error", 0.5), ("Featured now: these cards sell for %d%% more." % gain) if on else (why if shut else "Feature it: %s cards sell for %d%% more. You can change it once a day." % [String(DB.ELEMENT[el][0]), gain])); b.name = "El_" + el
			#
	Desk.box(st, UIKit.sunk_box(Color("1f150e"), UIKit.NIGHT, 0, 0), Vector2(14, 190), Vector2(581, 78)); var mine: Array = [] if now == "" else G.state.cards.filter(func(c): return c.get("stall", false) and String(DB.species[c.sp].element) == now); mine.sort_custom(func(a, b2): return G.ticket(a) > G.ticket(b2))
	if now == "": Desk.words(st, "Feature one element", Vector2(24, 200), 560, "LightStrong", 16, HORIZONTAL_ALIGNMENT_CENTER); Desk.words(st, "Its cards sell for %d%% more, from every case in the shop. You can change it once a day." % gain, Vector2(24, 222), 560, "Dim", 14, HORIZONTAL_ALIGNMENT_CENTER); return
	Desk.words(st, "%s: +%d%%" % [String(DB.ELEMENT[now][0]), gain], Vector2(24, 192), 200, "LightStrong", 14); Desk.words(st, "You can change it again tomorrow." if why != "" else "You can change it today.", Vector2(330, 193), 256, "CaptionLight", 12, HORIZONTAL_ALIGNMENT_RIGHT); var g := Desk.thumbs(13, 3)
	for c in mine: Desk.thumb(g, c, "", Callable(), "Sells for %s gold." % Coin.s(G.ticket(c)))
	if mine.is_empty(): Desk.words(st, "No %s cards are on sale. Put some in a Display Case." % String(DB.ELEMENT[now][0]), Vector2(24, 226), 560, "Dim", 14, HORIZONTAL_ALIGNMENT_CENTER)
	Desk.scroll(st, g, Vector2(20, 210), Vector2(570, 56))

# ================================================================== the Snack Bar
static func snacks(win) -> void:
	## Every meal in stock stands on the shelves; the ones kept back for the staff are under the cloth on the right. The slate has the prices and the day's takings.
	var st := Desk.page(win, "snacks"); var t := G.today(); var on := G.snacks_on(); var food := G.count("food"); var keep := G.snack_keep(); var spare := maxi(0, food - keep); var room := 42; var shown := mini(food, room); var kept := mini(keep, food); var sale := maxi(0, shown - kept)
	for k in room: Desk.pic(st, Desk.tex("dish"), Vector2(16 + (k % 14) * 26, 73 + (k / 14) * 46))
	for k in shown:
		var mine: bool = k >= sale; var at := Vector2(15 + (k % 14) * 26, 44 + (k / 14) * 46 + 13); var p := Desk.pic(st, DB.icon24("food"), at); p.modulate = Color(0.45, 0.40, 0.52) if mine else (Color.WHITE if on else Color(0.8, 0.76, 0.78)); p.tooltip_text = "Kept for the staff." if mine else ("For sale." if on else "Not for sale while the bar is closed."); p.mouse_filter = Control.MOUSE_FILTER_STOP
	var s := Control.new(); Desk.put(st, s, Vector2(408, 44), Vector2(190, 130)); Desk.words(s, "Snacks", Vector2(8, 4), 100, "LightStrong", 17); Desk.words(s, "Closed" if not on else ("Selling" if spare > 0 else "Sold out"), Vector2(100, 7), 82, "LightGood" if on and spare > 0 else "LightWarn", 14, HORIZONTAL_ALIGNMENT_RIGHT); Desk.rule(s, Vector2(8, 26), 174, Color(CHALK, 0.35)); var y := 31.0; var n := int(t.get("snacks", 0))
	for r in [["Each", "%s gold" % Coin.s(G.snack_price())], ["Sold today", str(n)], ["Earned today", "%s gold" % Coin.s(n * G.snack_price())]]: Desk.words(s, String(r[0]), Vector2(8, y), 90, "Dim", 14); Desk.words(s, String(r[1]), Vector2(92, y), 90, "LightStrong", 14, HORIZONTAL_ALIGNMENT_RIGHT); y += 17.0
	Desk.rule(s, Vector2(8, 85), 174, Color(CHALK, 0.35)); Desk.text(s, "After a snack, customers buy %d%% more often and wait %d%% longer." % [int(round((float(DB.SNACK_BUY) - 1.0) * 100.0)), int(round((float(DB.SNACK_WAIT) - 1.0) * 100.0))], Vector2(8, 89), 176, "LightWarn", 13, 3)
	# ---- along the counter
	var a := Desk.sheet(st, "note", Vector2(10, 194), Vector2(196, 74)); Desk.words(a, "Meals in stock", Vector2(12, 8), 110, "Soft", 13); Desk.words(a, str(food), Vector2(120, 4), 64, "Title", 19, HORIZONTAL_ALIGNMENT_RIGHT); Desk.rule(a, Vector2(12, 27), 172); Desk.words(a, "%d to sell, %d kept" % [spare, kept], Vector2(12, 31), 172, "", 14); Desk.words(a, ("%d more than the shelves hold" % (food - room)) if food > room else ("Each customer eats one" if food > 0 else "Cook some at a Staff Kitchen"), Vector2(12, 49), 172, "Caption", 12)
	var b := Desk.sheet(st, "note_mint", Vector2(218, 194), Vector2(212, 74)); Desk.words(b, "Keep for the staff", Vector2(12, 8), 120, "Strong", 14); Desk.text(b, "Meals up to this number are never sold.", Vector2(12, 28), 110, "Caption", 12)
	Desk.key(b, "-", func(): G.state["snack_keep"] = maxi(0, G.snack_keep() - 5); G.changed.emit(), Vector2(128, 26), Vector2(20, 20), "Small", "" if keep > 0 else "None are kept."); Desk.words(b, str(keep), Vector2(150, 25), 30, "Title", 19, HORIZONTAL_ALIGNMENT_CENTER); Desk.key(b, "+", func(): G.state["snack_keep"] = mini(60, G.snack_keep() + 5); G.changed.emit(), Vector2(182, 26), Vector2(20, 20), "Small", "" if keep < 60 else "That is the most you can keep.")
	Desk.pic(st, UIKit.kit("sign_open" if on else "sign_closed"), Vector2(480, 186)); Desk.words(st, "Open" if on else "Closed", Vector2(484, 206), 66, "LightStrong", 15, HORIZONTAL_ALIGNMENT_CENTER); Desk.key(st, "Stop selling snacks" if on else "Start selling snacks", func(): G.state["snacks_off"] = on; G.changed.emit(), Vector2(452, 244), Vector2(132, 21), "Small" if on else "GoldButton")

# ================================================================== the Vending Machine
static func pack_art(worth: int) -> String:
	## Which wrapper a pack wears: the more its cards are worth, the finer.
	for r in [[9000, "gold"], [5000, "violet"], [2500, "blue"], [1200, "green"]]: if worth >= int(r[0]): return "pack_" + String(r[1])
	return "pack_red"
static func vending(win) -> void:
	## The machine from the front: the packs in it, dearest first, with a price under each; the ones that will sell tonight are lit.
	var st := Desk.page(win, "vending"); var b: Dictionary = win.b; var packs: Array = G.boosters().duplicate(); packs.sort(); packs.reverse(); var last: Array = G.state.get("vend_last", [0, 0]); var off: bool = b.get("off", false); var most := int(DB.VEND_NIGHT) * int(b.get("lvl", 1)); var tonight := 0 if off else mini(most, packs.size()); var take := 0
	for k in tonight: take += G.good_price("booster", int(packs[k]))
	Desk.words(st, "Switched off" if off else ("No packs in stock" if packs.is_empty() else "Tonight: %d pack%s" % [tonight, "" if tonight == 1 else "s"]), Vector2(21, 16), 226, "LightStrong", 17, HORIZONTAL_ALIGNMENT_CENTER)
	for k in 12:
		var at := Vector2(17 + (k % 4) * 58, 44 + (k / 4) * 62)
		if k >= packs.size(): continue
		var lit: bool = k < tonight; var p := Desk.pic(st, Desk.tex(pack_art(int(packs[k]))), at + Vector2(9, 2), Color.WHITE if lit else Color(0.5, 0.5, 0.62)); p.tooltip_text = "Sells tonight for %s gold." % Coin.s(G.good_price("booster", int(packs[k]))) if lit else "Not tonight: the machine sells %d a night, the best ones first." % most; p.mouse_filter = Control.MOUSE_FILTER_STOP
		Desk.paint(st, at + Vector2(9, 52), Vector2(40, 10), func(ci): ci.draw_rect(Rect2(0, 0, 40, 10), UIKit.NIGHT); ci.draw_rect(Rect2(1, 1, 38, 8), UIKit.PAPER_HI if lit else Color("b9a991")); Desk.draw_words(ci, Coin.s(G.good_price("booster", int(packs[k]))), Vector2(1, -1), 38, 11, UIKit.INK, HORIZONTAL_ALIGNMENT_CENTER))
	Desk.paint(st, Vector2(262, 26), Vector2(38, 30), func(ci): ci.draw_rect(Rect2(0, 0, 38, 30), UIKit.NIGHT); ci.draw_rect(Rect2(1, 1, 36, 28), Color("0f2f1c")); Desk.draw_words(ci, "off" if off else str(packs.size()), Vector2(0, 4), 38, 18, Color("ff8a7a") if off else Color("8fe07a"), HORIZONTAL_ALIGNMENT_CENTER, true), "Packs in stock.")
	var n := Desk.sheet(st, "note", Vector2(330, 12), Vector2(258, 98), "gold"); Desk.words(n, "Tonight", Vector2(14, 9), 120, "Title", 18); Desk.words(n, "%s gold" % Coin.s(take), Vector2(130, 9), 114, "Title", 18, HORIZONTAL_ALIGNMENT_RIGHT); Desk.rule(n, Vector2(14, 32), 230)
	Desk.text(n, "It sells up to %d packs every night, the best ones first. Nobody has to be here." % most, Vector2(14, 36), 230, "", 14, 2); Desk.words(n, "%d of %d ready" % [tonight, most], Vector2(14, 74), 90, "Soft" if tonight >= most else "Warn", 13)
	Desk.key(n, "Switch on" if off else "Switch off", func(): b["off"] = not off; G.changed.emit(), Vector2(-14, 71), Vector2(84, 20), "GoldButton" if off else "Small")
	var l := Desk.sheet(st, "note_mint", Vector2(330, 122), Vector2(122, 66), "blue"); Desk.words(l, "Last night", Vector2(12, 8), 100, "Strong", 14); Desk.words(l, "%d sold" % int(last[0]), Vector2(12, 26), 98, "", 13); Desk.words(l, "%s gold" % Coin.s(int(last[1])), Vector2(12, 42), 98, "Strong", 14)
	var a := Desk.sheet(st, "note_mint", Vector2(466, 122), Vector2(122, 66), "red"); Desk.words(a, "In all", Vector2(12, 8), 100, "Strong", 14); Desk.words(a, "%d packs" % int(G.state.stats.get("vended", 0)), Vector2(12, 26), 98, "", 13); Desk.words(a, "from the machine", Vector2(12, 42), 98, "Soft", 12)
	var more := G.packs_possible(true); var seal := {}
	for x in G.state.buildings: if String(x.type) == "pack_sealer": seal = x
	var f := Desk.sheet(st, "note_kraft", Vector2(330, 200), Vector2(258, 68)); Desk.words(f, "To fill it", Vector2(14, 8), 120, "Strong", 14); var ph := G.pack_have(true); Desk.words(f, "Your spare cards make %d more pack%s." % [more, "" if more == 1 else "s"] if more > 0 else "You can spare %d of %d Commons, %d of %d Rares." % [mini(int(ph[0]), G.PACK_COMMONS), G.PACK_COMMONS, mini(int(ph[1]), G.PACK_RARES), G.PACK_RARES], Vector2(14, 25), 230, "" if more > 0 else "Soft", 13)
	if seal.is_empty(): Desk.words(f, "Packs are made at a Pack Sealer.", Vector2(14, 41), 230, "Red", 13)
	else: Desk.key(f, "Open the Pack Sealer", func(): var hh = win.hud; hh.close_window(false); hh.open_building(seal), Vector2(14, 41), Vector2(128, 18), "Small")

# ================================================================== the Goods Rack
static func rack(win) -> void:
	## Four bays, one for each thing it sells: how many stand there, what one costs, who likes them, and a switch to keep them back.
	var st := Desk.page(win, "rack"); var made_at := {"sleeves": "Sleeve Cutter", "binder": "Binder Bench", "playmat": "Mat Loom", "booster": "Pack Sealer"}; var i := 0
	for k in DB.GOODS_ORDER:
		var id := String(k); var n := G.goods_count(id); var held := G.goods_held(id); var x := 9.0 + (i % 2) * 300.0; var y := 9.0 + (i / 2) * 132.0; i += 1; var ps: Array = G.boosters().duplicate(); ps.sort(); ps.reverse(); var dim := Color(0.42, 0.38, 0.48) if held else Color.WHITE
		Desk.words(st, String(DB.GOODS_NAME[id]), Vector2(x + 10, y + 5), 150, "LightStrong", 16); var like: Dictionary = DB.GOODS[id].like; var fans: Array = like.keys(); fans.sort_custom(func(a, b): return int(like[a]) > int(like[b])); var who := G.and_list(fans.slice(0, 2).map(func(f): return String(DB.PATRONS[f].name).to_lower() + "s"))
		Desk.words(st, "For %s" % who, Vector2(x + 150, y + 7), 132, "CaptionLight", 12, HORIZONTAL_ALIGNMENT_RIGHT)
		if n == 0: Desk.pic(st, Desk.tex("pack_red" if id == "booster" else "g_" + id), Vector2(x + 126, y + (35 if id == "booster" else 41)), Color(0.22, 0.17, 0.2, 0.9)); Desk.words(st, "Make them at a %s" % String(made_at[id]), Vector2(x + 10, y + 24), 270, "Dim", 13, HORIZONTAL_ALIGNMENT_CENTER) if not G.has_building(String({"sleeves": "sleeve_cutter", "binder": "binder_bench", "playmat": "mat_loom", "booster": "pack_sealer"}[id])) else Desk.words(st, "None left. Make more at your %s" % String(made_at[id]), Vector2(x + 10, y + 24), 270, "LightWarn", 13, HORIZONTAL_ALIGNMENT_CENTER)
		var m := mini(n, 6); var w := 40.0 if id == "booster" else float(Desk.tex("g_" + id).get_width()); var gap := minf(w + 6.0, (268.0 - w) / maxf(1.0, m - 1.0)); var x0 := x + roundf((291.0 - (gap * (m - 1) + w)) / 2.0)
		for q in m: var art := Desk.tex(pack_art(int(ps[q])) if id == "booster" else "g_" + id); var p := Desk.pic(st, art, Vector2(x0 + q * gap, y + 89 - art.get_height()), dim); if id == "booster": p.tooltip_text = "%s gold" % Coin.s(G.good_price(id, int(ps[q]))); p.mouse_filter = Control.MOUSE_FILTER_STOP
		var price := "%s gold each" % Coin.s(G.good_price(id)) if id != "booster" or ps.is_empty() else ("%s to %s gold" % [Coin.s(G.good_price(id, int(ps[-1]))), Coin.s(G.good_price(id, int(ps[0])))] if ps.size() > 1 else "%s gold" % Coin.s(G.good_price(id, int(ps[0]))))
		if id == "booster" and ps.is_empty(): price = "Priced by what is inside"
		Desk.words(st, "x%d" % n, Vector2(x + 8, y + 101), 44, "LightTitle", 18); Desk.words(st, price if not held else "Not for sale", Vector2(x + 54, y + 104), 146, "Gold" if not held else "LightWarn", 14); Desk.key(st, "Sell" if held else "Stop selling", func(): G.hold_goods(id, not held), Vector2(x + 206, y + 102), Vector2(78, 19), "GoldButton" if held else "Small", "", "Customers add these to a card, or come in just for them. Sold today: %d of all kinds." % int(G.today().get("goods", 0)))

# ================================================================== the Typesetter's Desk
static func sets(win) -> void:
	## The steel forme holds the six creatures of a set of your own; beside it the wrapper with its name, what it costs and what the packs will bring in.
	var st := Desk.page(win, "sets"); var run := G.set_run(); var done: Array = G.my_sets(); win.set_pick = win.set_pick.filter(func(sp): return G.set_species().any(func(c): return c.sp == sp)); var pick: Array = win.set_pick; var all: Array = G.set_species(); var going: bool = not run.is_empty()
	for k in DB.SET_SIZE:
		var at := Vector2(24 + k * 58, 24); var box := Control.new(); Desk.put(st, box, at, Vector2(40, 52)); var sp := String(run.get("species", [])[k]) if going and k < (run.get("species", []) as Array).size() else (String(pick[k]) if not going and k < pick.size() else "")
		if sp == "": Desk.hole(box, "Pick a creature from the tray." if not going else ""); continue
		var c: Dictionary = {}
		for q in all: if String(q.sp) == sp: c = q
		if c.is_empty(): c = G.key_card(sp + ":0")
		Desk.thumb(box, c, "", (func(): win.set_pick.erase(sp); Sfx.play("ui_click", 0.6); win.rebuild()) if not going else Callable(), "Click to take it out of the set." if not going else "")
	Desk.words(st, "Six creatures make a set" if not going else "The forme for %s" % String(run.name), Vector2(24, 82), 330, "Light", 13, HORIZONTAL_ALIGNMENT_CENTER)
	# ---- the wrapper and the reckoning
	var n := Desk.sheet(st, "note", Vector2(390, 6), Vector2(210, 166)); Desk.pic(n, Desk.tex("pack_gold" if going else "pack_violet"), Vector2(158, 10))
	if going:
		var dl := maxi(0, int(run.due) - int(G.state.day)); Desk.words(n, String(run.name), Vector2(12, 8), 140, "Title", 18); Desk.words(n, "At the printer", Vector2(12, 30), 140, "Green", 14); Desk.rule(n, Vector2(12, 70), 186); var y := 75.0
		for r in [["Packs", str(int(run.packs))], ["Each", "%s gold" % Coin.s(G.good_price("booster", int(run.worth)))], ["Arrive", "tomorrow" if dl <= 1 else "in %d days" % dl]]: Desk.words(n, String(r[0]), Vector2(12, y), 80, "Soft", 14); Desk.words(n, String(r[1]), Vector2(92, y), 106, "Strong", 14, HORIZONTAL_ALIGNMENT_RIGHT); y += 17.0
		Desk.text(n, "Launch day brings twice as many customers." if G.rack_level() > 0 else "Packs sell from a Goods Rack. Build one before they arrive.", Vector2(12, 129), 186, "Soft" if G.rack_level() > 0 else "Red", 13, 2)
	else:
		var le := LineEdit.new(); le.text = win.set_name; le.placeholder_text = "Name the set"; le.max_length = 22; le.text_changed.connect(func(t): win.set_name = t); Desk.put(n, le, Vector2(12, 11), Vector2(140, 21)); var full: bool = pick.size() == DB.SET_SIZE; Desk.words(n, "%d of %d chosen" % [pick.size(), DB.SET_SIZE], Vector2(12, 36), 140, "Green" if full else "Soft", 13); Desk.words(n, "%d packs" % G.set_packs(), Vector2(12, 50), 140, "Strong", 14); Desk.rule(n, Vector2(12, 70), 186)
		if full: Desk.words(n, "Each sells for about", Vector2(12, 75), 120, "Soft", 13); Desk.words(n, "%s gold" % Coin.s(G.good_price("booster", G.set_worth(pick))), Vector2(124, 75), 74, "Strong", 13, HORIZONTAL_ALIGNMENT_RIGHT); var fl := HFlowContainer.new(); fl.add_theme_constant_override("h_separation", 5); fl.add_theme_constant_override("v_separation", 0); Desk.put(n, fl, Vector2(12, 92), Vector2(190, 34)); var cr := UIKit.cost_row(G.set_cost(pick)); for ch in cr.get_children(): cr.remove_child(ch); fl.add_child(ch)
		else: Desk.text(n, "Creatures worth more make better packs. Printed in two days; launch day brings a crowd.", Vector2(12, 75), 186, "Soft", 13, 3)
		var why := G.set_why(win.set_name, pick); Desk.key(n, "Send it to the printer", func():
			if G.commission_set(win.set_name, win.set_pick): Sfx.play("reward"); win.set_pick = []; win.set_name = ""
			else: Sfx.play("error"); win.rebuild(), Vector2(12, 134), Vector2(186, 23), "GoldButton", ("Pick %d more creature%s first." % [DB.SET_SIZE - pick.size(), "" if DB.SET_SIZE - pick.size() == 1 else "s"]) if not full else (why if why != "Give the set a name." else ""), why)
	# ---- what you have released, as wrappers along the back of the desk
	Desk.words(st, "Sets you have released" if not done.is_empty() else "Your first set will hang here", Vector2(10, 122), 360, "Dim", 13); var x := 10.0
	for k in mini(4, done.size()): var s: Dictionary = done[done.size() - 1 - k]; var sl := Desk.sheet(st, "note_photo", Vector2(x, 138), Vector2(88, 34)); Desk.words(sl, String(s.name), Vector2(6, 2), 76, "Strong", 13); Desk.words(sl, "Day %d" % int(s.day), Vector2(6, 17), 76, "Soft", 12); x += 93.0
	Desk.words(st, "Your creatures: %d" % all.size(), Vector2(13, 188), 200, "Light", 13); var g := Desk.thumbs(13, 4)
	for c in all:
		var on: bool = pick.has(c.sp); var th := Desk.thumb(g, c, "P" if on else "", func():
			if on: win.set_pick.erase(c.sp)
			else: win.set_pick.append(c.sp)
			Sfx.play("ui_click", 0.6); win.rebuild(), "In the set." if on else ""); th.disabled = going or (not on and pick.size() >= DB.SET_SIZE)
	Desk.scroll(st, g, Vector2(13, 204), Vector2(584, 66))

# ================================================================== the Study Shelves
const SPINES := ["nature", "fire", "earth", "shadow", "water", "storm", "frost", "crystal"]
static func library(win) -> void:
	## Sixteen books on two shelves, one a study: paid for once, and yours for good. The one taken down lies open below.
	var st := Desk.page(win, "library"); var lv := int(G.state.hall_level); var i := 0; var pick := String(win.study_sel); var got: Array = G.state.studies
	if pick == "":
		for s in DB.STUDIES: if pick == "" and not got.has(s[0]) and int(s[4]) <= lv: pick = String(s[0])
		if pick == "": pick = String(DB.STUDIES[0][0])
	for s in DB.STUDIES:
		var id := String(s[0]); var have: bool = got.has(id); var shut: bool = int(s[4]) > lv; var on := id == pick; var x := 11.0 + (i % 8) * 74.0; var y := 8.0 + (i / 8) * 90.0; var col: String = SPINES[i % 8]; i += 1
		var b := Desk.hot(st, Vector2(x, y - (3 if on else 0)), Vector2(68, 78), func(ci):
			ci.draw_style_box(UIKit.piece("side_%s_%s" % [col, "on" if on or ci.is_hovered() else "off"], 9, 8, 8, 8, 0, 0, 0, 0, true), Rect2(0, 0, 68, 78)); var lines: Array = CardView.wrap_at(Desk.font_of("Strong"), String(s[1]), 48.0, 13); var yy := 12.0 + (3 - mini(3, lines.size())) * 7.0
			for ln in lines: Desk.draw_words(ci, String(ln), Vector2(12, yy), 50, 13, UIKit.CREAM if have or not shut else Color(UIKit.CREAM, 0.6), HORIZONTAL_ALIGNMENT_CENTER, true); yy += 14.0
			if have: ci.draw_texture(DB.icon("check"), Vector2(30, 58))
			elif shut: ci.draw_texture(DB.icon("lock"), Vector2(30, 57))
			else: Desk.draw_words(ci, Coin.s(s[3]), Vector2(11, 59), 54, 13, Color("fee0b8"), HORIZONTAL_ALIGNMENT_CENTER, true)
			if on: ci.draw_rect(Rect2(0, 0, 68, 78), UIKit.BRASS_HI, false, 1.0),
			func(): win.study_sel = id; win.rebuild(), "%s: %s" % [String(s[1]), String(s[2])]); b.name = "Study_" + id
	var k: Array = []
	for s in DB.STUDIES: if String(s[0]) == pick: k = s
	var c := Desk.sheet(st, "note", Vector2(116, 194), Vector2(376, 74)); Desk.words(c, String(k[1]), Vector2(14, 7), 220, "Title", 18); Desk.words(c, "%d of %d paid for" % [got.size(), DB.STUDIES.size()], Vector2(240, 10), 122, "Soft", 13, HORIZONTAL_ALIGNMENT_RIGHT); Desk.rule(c, Vector2(14, 29), 348); Desk.text(c, String(k[2]), Vector2(14, 33), 226, "", 15, 2)
	if got.has(k[0]): Desk.icon(c, "check", Vector2(278, 42)); Desk.words(c, "Yours for good", Vector2(296, 43), 70, "Green", 13)
	elif int(k[4]) > lv: Desk.icon(c, "lock", Vector2(254, 42)); Desk.words(c, "Needs shop level %d" % int(k[4]), Vector2(272, 43), 94, "Warn", 13)
	else: Desk.key(c, "%s gold" % Coin.s(k[3]), func(): if G.pay({"gold": k[3]}): G.state.studies.append(k[0]); G.recalc(); Sfx.play("reward", 0.7); G.flag("study"); G.toast.emit("Study complete: %s" % k[1], "book"), Vector2(-14, 38), Vector2(100, 24), "GoldButton", "" if G.funds() >= Coin.q(int(k[3])) else "You do not have enough gold.", "Pay for this study. You keep it for good.")
	Desk.pic(st, Desk.tex("lamp"), Vector2(30, 206)); Desk.pic(st, Desk.tex("quill"), Vector2(530, 194))

# ================================================================== the Play Tables
static func tables(win) -> void:
	## The tables as they are now, with whoever is playing at them, and a board with the three tournaments you can hold: what each costs to enter and how many would come.
	var st := Desk.page(win, "tables"); var b: Dictionary = win.b; var hh := G.host(); var live: bool = G.host_live(); var v := StationView.new(b, Vector2(292, 140), 2.0); var busy := clampi(int(G.prosperity() / 40.0), 0, 3)
	var who: Array = []
	if live:
		for k in G.host_seated().slice(0, 4): var q: Dictionary = hh.people[k]; who.append([int(q.get("look", k)), float(q.get("hue", 0.0)), who.size()])
	else:
		for k in [0, 2, 3, 4][busy]: who.append([(int(G.state.day) * 3 + k * 7) % DB.TOWNSFOLK.size(), fmod(0.17 * k + 0.31 * int(G.state.day), 1.0), k])
	v.seated = who; Desk.box(st, UIKit.sunk_box(Color("1f150e"), UIKit.NIGHT, 0, 0), Vector2(8, 10), Vector2(296, 144)); Desk.put(st, v, Vector2(10, 12), Vector2(292, 140))
	var n := Desk.sheet(st, "note", Vector2(318, 12), Vector2(280, 134)); Desk.words(n, ["Nearly empty today", "Half full today", "Busy today", "Packed today"][busy], Vector2(14, 8), 180, "Title", 18); Desk.words(n, "%d seats" % G.host_seats(), Vector2(196, 11), 70, "Soft", 14, HORIZONTAL_ALIGNMENT_RIGHT); Desk.rule(n, Vector2(14, 31), 252)
	var line := "Players buy in at the counter. The top three share 60%, and the shop keeps the rest."
	if live: line = "The %s is %s. %d players are in." % [String(DB.TOURNEYS[int(hh.tier)].name), "taking players until 5 pm" if String(hh.phase) == "reg" else "being played", G.host_seated().size()]
	elif not hh.is_empty() and String(hh.phase) == "reg" and int(hh.day) > int(G.state.day): line = "The %s is tomorrow at 5 pm." % String(DB.TOURNEYS[int(hh.tier)].name)
	Desk.text(n, line, Vector2(14, 36), 252, "Green" if live else "", 14, 4); Desk.words(n, "Hosted so far: %d" % int(G.state.stats.get("nights", 0)), Vector2(14, 92), 120, "Soft", 13); Desk.words(n, "One every %d days" % DB.HOST_GAP, Vector2(14, 107), 130, "Caption", 12)
	var tb := Desk.key(n, "Tournaments", func(): win.hud.open(HostWindow.new(win.hud)), Vector2(-14, 98), Vector2(108, 24), "GoldButton"); tb.name = "Tournaments"
	for i in 3:
		var t: Dictionary = DB.TOURNEYS[i]; var shut := G.host_tier_why(i); var best := G.tour_best(i); var c := Desk.sheet(st, "note_kraft", Vector2(17 + i * 195, 168), Vector2(184, 96), ["red", "blue", "gold"][i]); Desk.icon(c, "star", Vector2(12, 12), "", [Color("d08a52"), Color("d8dde6"), Color("ffd24a")][i]); Desk.words(c, String(t.name), Vector2(32, 10), 138, "Title", 17); var y := 32.0; var ex := G.host_expect(i)
		for r in [["Buy-in", "%s gold" % Coin.s(G.host_fee(i))], ["Players", "about %d" % ex], ["Your best", ["Not played", "First", "Second", "Third"][best]]]: Desk.words(c, String(r[0]), Vector2(14, y), 70, "Soft", 13); Desk.words(c, String(r[1]), Vector2(84, y), 86, "Strong", 13, HORIZONTAL_ALIGNMENT_RIGHT); y += 14.0
		Desk.words(c, shut if shut != "" else "You can hold this one", Vector2(14, 74), 156, "Red" if shut != "" else "Green", 12)

# ================================================================== tournaments at your own tables
static func host(win) -> void:
	## Three posters, one for each tournament you can hold: how many would come, what they pay and win, what is left for the shop, and how your own deck compares.
	var st := Desk.page(win, "host"); var hh := G.host(); var seats := G.host_seats(); var pw := Ring.deck_power(G.deck_cards().slice(0, 8)); var when := "tonight" if G.host_day() == int(G.state.day) else "tomorrow"
	Desk.words(st, "Your Play Tables", Vector2(18, 9), 126, "LightTitle", 18); Desk.text(st, win._summary(hh) if not hh.is_empty() and String(hh.phase) in ["over", "off"] else "You can host one every %d days. The bracket is drawn at 5 pm, and you play for free." % DB.HOST_GAP, Vector2(152, 8), 280, "Dim", 13, 2)
	var x := 446.0
	for q in [[str(seats), "seats", "Four for every set of Play Tables, sixteen at most."], [str(int(G.appeal())), "appeal", "A finer shop draws more players."], [str(G.rep_rank()), "rank", "A better-known shop draws more players."]]:
		Desk.words(st, String(q[0]), Vector2(x, 6), 48, "LightStrong", 17, HORIZONTAL_ALIGNMENT_CENTER); Desk.words(st, String(q[1]), Vector2(x, 21), 48, "Dim", 12, HORIZONTAL_ALIGNMENT_CENTER); Desk.paint(st, Vector2(x, 7), Vector2(48, 28), func(_ci): pass, String(q[2])); x += 50.0
	for i in 3:
		var c: Dictionary = DB.TOURNEYS[i]; var why := G.host_why(i); var best := G.tour_best(i); var n := G.host_expect(i); var four: bool = n < 4; var fees := float(G.host_fee(i) * maxi(4, n)); var need := G.host_tier_why(i); var s := Desk.sheet(st, "note" if need == "" else "note_kraft", Vector2(13 + i * 198, 53), Vector2(187, 212), ["red", "blue", "gold"][i]); s.name = "Host%d" % i
		Desk.pic(s, Desk.tex("cup_" + ["bronze", "silver", "gold"][i]), Vector2(14, 10)); Desk.words(s, String(c.name), Vector2(37, 8), 84, "Title", 17); Desk.words(s, ["", "You won it", "You were 2nd", "You were 3rd"][best], Vector2(110, 12), 63, "Green", 12, HORIZONTAL_ALIGNMENT_RIGHT); Desk.rule(s, Vector2(14, 31), 159)
		for k in 16: Desk.pic(s, DB.icon("pop"), Vector2(13 + (k % 8) * 20, 35 + (k / 8) * 16), Color.WHITE if k < n else (Color(0.3, 0.2, 0.15, 0.34) if k < seats else Color(0.3, 0.2, 0.15, 0.10)))      # the seats, and who would sit in them
		Desk.words(s, "No seats yet" if seats == 0 else ("about %d players" % n if not four else "about %d, and it takes 4 to play" % n), Vector2(14, 68), 159, "Red" if four else "Green", 14).name = "Expected"; var y := 86.0; var left := fees
		for p in 3: left -= G.host_cut(fees, p + 1)
		for r in [["Buy-in", "%s gold each" % Coin.s(G.host_fee(i)), ""], ["Prizes" if not four else "Prizes for 4", "%s, %s and %s gold" % [Coin.s(G.host_cut(fees, 1)), Coin.s(G.host_cut(fees, 2)), Coin.s(G.host_cut(fees, 3))], ""], ["For the shop", "about %s gold" % Coin.s(int(left)), "Strong"], ["Deck strength", "%d. Yours is %d" % [int(c.need), pw], "Green" if pw >= int(c.need) else "Warn"]]:
			Desk.words(s, String(r[0]), Vector2(14, y), 70, "Soft", 13); Desk.words(s, String(r[1]), Vector2(78, y), 95, String(r[2]), 13, HORIZONTAL_ALIGNMENT_RIGHT); y += 15.0
		var w := Desk.text(s, need if need != "" else (why if why != "" else ("Fewer than four players would come, so it would be canceled." if four else "")), Vector2(14, 149), 159, "Red", 13, 2); w.name = "Why"
		Desk.key(s, "Announce for %s" % when, func(): win._announce(i), Vector2(14, 179), Vector2(159, 22), "GoldButton", why).name = "Announce"

# ================================================================== small windows: a picture of the thing in its corner, and what there is to say about it
static func small(win) -> void:
	var b: Dictionary = win.b; var d: Dictionary = win.d; var row := UIKit.hbox(12); win.body.add_child(row); var pt := DB.fixture_tex(String(b.type), 0, int(b.get("lvl", 1))); var z := 2.0 if pt.get_height() <= 61 else 1.0; var v := StationView.framed(b, Vector2(204, maxf(126.0, pt.get_height() * z + 14.0)), z); v.tooltip_text = String(d.desc); row.add_child(v); var r := UIKit.vbox(4); r.size_flags_horizontal = Control.SIZE_EXPAND_FILL; row.add_child(r)
	match String(d.kind):
		"home": _home(win, r)
		"store": _store(win, r)
		"train": _train(win, r)
		"decor": win._decor_page(r)
		"master": r.add_child(UIKit.section("Retired")); r.add_child(UIKit.note("Cards are printed at the Card Press now. Remove this one to get half its cost back.", ""))
static func _home(win, r: VBoxContainer) -> void:
	## Everyone on your staff on a peg of their own, and the pegs that are free.
	var cap := G.pop_cap(); var crew: Array = G.state.crew; r.add_child(UIKit.section("Room for %d staff in all" % cap, UIKit.label("%d free" % maxi(0, cap - crew.size()), "Green" if crew.size() < cap else "Warn"))); var g := GridContainer.new(); g.columns = 9; g.add_theme_constant_override("h_separation", 4); g.add_theme_constant_override("v_separation", 4)
	for k in maxi(cap, crew.size()):
		var pc := PanelContainer.new(); pc.add_theme_stylebox_override("panel", UIKit.sunk_box(Color("1f150e"), UIKit.NIGHT, 2, 2) if k < crew.size() else UIKit.sunk_box(UIKit.PAPER_LO, UIKit.LINE, 2, 2)); pc.custom_minimum_size = Vector2(36, 36); g.add_child(pc)
		if k < crew.size(): var h: Dictionary = crew[k]; pc.add_child(StaffWindow.face(h)); pc.tooltip_text = "%s: %s" % [String(h.name), G.task_words(h)]
		else: var p := UIKit.icon_rect("pop"); p.modulate = Color(0.3, 0.2, 0.15, 0.28); p.size_flags_horizontal = Control.SIZE_SHRINK_CENTER; p.size_flags_vertical = Control.SIZE_SHRINK_CENTER; pc.add_child(p); pc.tooltip_text = "Room for one more. Hire someone on the Staff page."
		pc.mouse_filter = Control.MOUSE_FILTER_STOP
	r.add_child(g); var foot := UIKit.hbox(6); r.add_child(foot); foot.add_child(UIKit.button("Staff page", func(): ShopNav.go(win.hud, "Staff"), "Small")); var l := UIKit.label("New staff start at %s gold a day." % Coin.s(G.hire_cost()) if crew.size() < cap else "Build more rooms to hire more people.", "Soft"); l.size_flags_vertical = Control.SIZE_SHRINK_CENTER; foot.add_child(l)
static func _store(win, r: VBoxContainer) -> void:
	## What you have most of, and how near it is to the most the stock can hold.
	var cap := G.item_cap(); r.add_child(UIKit.section("Holds %d of each material" % cap, UIKit.label("These shelves: +%d" % G.SHELF_ROOM, "Soft"))); var ids: Array = DB.ITEM_ORDER.filter(func(i): return G.count(i) > 0); ids.sort_custom(func(a, b): return G.count(a) > G.count(b))
	if ids.is_empty(): r.add_child(UIKit.note("Nothing in stock yet. Store what you gather at the Stock hatch.")); return
	var g := GridContainer.new(); g.columns = 2; g.add_theme_constant_override("h_separation", 16); g.add_theme_constant_override("v_separation", 5); r.add_child(g)
	for id in ids.slice(0, 8):
		var row := UIKit.hbox(4); row.custom_minimum_size.x = 170; g.add_child(row); row.add_child(UIKit.icon_rect(String(id))); var n := G.count(id); var br := UIKit.bar("bar_xp" if n >= cap else "", 84, 7); br.value = float(n) / cap; br.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(br); row.add_child(UIKit.label("Full" if n >= cap else str(n), "Warn" if n >= cap else "Strong")); row.tooltip_text = "%s: %d of %d" % [String(DB.ITEMS[id][0]), n, cap]; row.mouse_filter = Control.MOUSE_FILTER_STOP
	r.add_child(UIKit.button("Open the stock", func(): var hh = win.hud; hh.close_window(false); hh.open(ShelfWindow.new(hh)), "Small"))
static func _train(win, r: VBoxContainer) -> void:
	r.add_child(UIKit.section("Practice here")); r.add_child(UIKit.note("It hits back lightly, and it cannot be destroyed.", ""))
	for k in [["dash", "Dash past its swing"], ["special", "Block, or parry just as it lands"], ["swap", "Try another weapon"]]:
		if G.key_name(String(k[0])) == "unbound": continue
		var h := UIKit.hbox(5); h.add_child(GameWindow.keycap(G.key_name(String(k[0])), false)); h.add_child(UIKit.label(String(k[1]), "Soft")); r.add_child(h)
	var row := UIKit.hbox(5); r.add_child(row)
	row.add_child(UIKit.button("Start sparring", func(): win.hud.close_window(); win.hud.world.spawn_spar(win.hud.world.town.nodes[int(win.b.uid)].position + Vector2(0, 26)), "GoldButton"))
	row.add_child(UIKit.button("Stop sparring", func():
		for c in win.hud.world.creatures:
			if is_instance_valid(c) and c.spar: win.hud.world.creatures.erase(c); c.queue_free()
		win.hud.close_window(), "Small"))
