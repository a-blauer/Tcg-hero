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
	Desk.text(c, "These ten people know good cards. Once your shop has a name, they write to ask for the ones they want.", Vector2(12, 34), 240, "", 14); Desk.bar(c, float(span[0]) / maxf(1.0, float(span[1])), Vector2(12, 92), 240, 8); Desk.words(c, "%d of %d reputation" % [int(span[0]), int(span[1])], Vector2(12, 103), 240, "Soft", 13); Desk.words(c, "Every card you sell earns some.", Vector2(12, 118), 240, "Caption", 12)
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
		for r in [["Filled so far", "%d" % int(G.state.stats.get("orders", 0))], ["Open at once", "%d of %d" % [G.orders().size(), G.order_slots()]]]: Desk.words(c, String(r[0]), Vector2(12, y), 112, "Soft", 13); Desk.words(c, String(r[1]), Vector2(112, y), w - 100, "Strong", 13, HORIZONTAL_ALIGNMENT_RIGHT); y += 15.0
	var nx := G.order_rank_next()
	if nx > 0: Desk.words(c, ("Rank %d makes room for one more" if G.order_slots() > 0 else "Rank %d makes room for one") % nx, Vector2(12, y), w, "Caption", 12)

# ================================================================== the Auction Block
const CHALK := Color("f3e8cc")
static func pick_of(cards: Array, uid_: int) -> Dictionary:
	## The card picked from a tray, or the first in it.
	for c in cards: if int(c.uid) == uid_: return c
	return cards[0] if not cards.is_empty() else {}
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
		Desk.words(s, "Nothing to sell yet", Vector2(8, 5), 240, "LightStrong", 16); Desk.text(s, "Put a spare card up here in the morning. Collectors bid on it all day, and it goes to the highest bidder overnight.", Vector2(8, 26), 240, "Light", 14); Desk.text(s, "It can sell for far more than the market price.", Vector2(8, 74), 240, "LightWarn", 14); return
	var lot: bool = c.get("lot", false); var rg: Array = G.lot_range(c); var price := G.market_price(c)
	Desk.words(s, G.inst_name(c), Vector2(6, 3), 150, "LightStrong", 15)
	Desk.key(s, "Take it down" if lot else "Put it up", func(): put_up.call(c), Vector2(-3, 3), Vector2(76, 19), "Ghost" if lot else "GoldButton", "" if lot or not full else "Every place is taken tonight. Take a lot down first.", "Take it out of tonight's auction." if lot else "Auction it tonight. The highest bidder gets it.")
	var ch := Desk.paint(s, Vector2(4, 25), Vector2(248, 66), func(ci): _chart(ci, c, rg, price), "Bids climb through the day toward the least it can sell for. The highest bidder wins it overnight.\nAbout 1 lot in %d ends in a bidding war, and sells for up to %s gold." % [int(round(1.0 / float(G.LOT_WAR[0]))), Coin.s(rg[2])]); win.live.append(func(): ch.queue_redraw())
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
