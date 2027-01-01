class_name DeskTill
## 1.18.0: your own counter, from behind it. Whoever you are serving stands across from you with their name on the plank, whoever waits stands by the door,
## what they brought lies on the mat, and the deal is done on a slip of paper between you. Everything stays where it is while you talk and haggle.
## 1.25.0: a full page (it was a small window): they stand there at their own size (Bust), what they say comes in a bubble, and what you can say back is beside them.
## 1.27.0: everything they buy lies on the mat, each card whole, and there is one price for all of it (G.lot_price): somebody bought two cards and the player thought
## it was one, because only the first lay there. So the page has three forms (FORMS): one card; two side by side at their full size (or one card, and what comes off the
## rack beside it); three or four in a row at two thirds, with the slip under them.
const FORMS := {
	"one": {"scene": "till", "bust": Vector2(168, 8), "says": Vector2(334, 14), "wide": 194.0, "most": 3, "tail": "left", "say": 346.0, "name": Vector2(169, 168), "slip": Rect2(156, 191, 447, 86), "till": Rect2(156, 280, 250, 23), "wait": Vector2(438, 93), "waits": 3, "sign": Vector2(536, 12)},
	"two": {"scene": "till_two", "bust": Vector2(304, 8), "says": Vector2(444, 13), "wide": 157.0, "most": 5, "tail": "left", "say": 456.0, "name": Vector2(315, 168), "slip": Rect2(302, 191, 301, 86), "till": Rect2(302, 280, 199, 23), "wait": Vector2(541, 93), "waits": 1, "sign": Vector2(308, 11)},
	"row": {"scene": "till_row", "bust": Vector2(418, 8), "says": Vector2(401, 190), "wide": 204.0, "most": 3, "tail": "up", "say": 404.0, "name": Vector2(412, 168), "slip": Rect2(4, 173, 392, 104), "till": Rect2(4, 280, 250, 23), "wait": Vector2.ZERO, "waits": 0, "sign": Vector2(406, 11)}}
const RIGHT := 598.0                     # where the plank ends
const MAT := {"one": Rect2(10, 9, 136, 226), "two": Rect2(10, 9, 282, 226), "row": Rect2(10, 10, 380, 152)}      # what is inside the gold line of each mat

class Laid extends Control:
	## A whole card on the mat, smaller than its own size. Pointed at, it shows itself full size with what it cannot say beside it, as every small card does.
	var card := {}
	func setup(c: Dictionary, k: float) -> Laid:
		card = c; name = "Laid"; mouse_filter = Control.MOUSE_FILTER_STOP; tooltip_text = " "; var v := CardView.new(); v.hints = false; v.scale = Vector2(k, k); v.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR; add_child(v); v.show_card(c)
		custom_minimum_size = Vector2(CardView.W, CardView.H) * k; size = custom_minimum_size; return self
	func _make_custom_tooltip(_text: String) -> Object: return CardTip.of(card, "card", "")

static func faces(c: Dictionary) -> Array:
	## Every card they are buying, spell cards off the rack among them.
	return G.lot_cards(c) + (c.get("goods", []) as Array).filter(func(g): return String(g[0]) == "spellcard").map(func(g): return G.key_card("s:" + String(Ring.SPELL_ORDER[int(g[2])])))
static func things(c: Dictionary) -> Array: return (c.get("goods", []) as Array).filter(func(g): return String(g[0]) != "spellcard")
static func form(c: Dictionary) -> String:
	if c.has("drop") or c.has("pickup"): return "one"
	var n := faces(c).size(); var g := things(c).size()
	return "one" if n == 0 or (n == 1 and g == 0) else ("two" if (n == 2 and g == 0) or n == 1 else "row")

static func _lay(st: Control, c: Dictionary, f: String) -> void:
	## Everything they brought up, on the mat.
	var cs := faces(c); var gs := things(c); var m: Rect2 = MAT[f]; var n := cs.size()
	if f != "row":
		for i in n: var cv := CardView.new(); cv.show_card(cs[i]); Desk.put(st, cv, m.position + Vector2(i * (CardView.W + 10.0), 0), Vector2(CardView.W, CardView.H))
		if not gs.is_empty(): _goods(st, gs, Rect2(m.position + Vector2(n * (CardView.W + 10.0), 0), Vector2(136, 226)))
		return
	var side := 90.0 if not gs.is_empty() else 0.0; var k := 2.0 / 3.0; var gap := 4.0
	if n * CardView.W * k + (n - 1) * gap > m.size.x - side: k = 0.5; gap = 6.0
	var w := CardView.W * k; var all := n * w + (n - 1) * gap + side; gap += clampf((m.size.x - all) / (n + 1.0), 0.0, 14.0); all = n * w + (n - 1) * gap + side; var x := m.position.x + (m.size.x - all) / 2.0; var y := m.position.y + (m.size.y - CardView.H * k) / 2.0
	for i in n: Desk.put(st, Laid.new().setup(cs[i], k), Vector2(x + i * (w + gap), y))
	if not gs.is_empty(): _goods(st, gs, Rect2(m.end.x - 86.0, m.position.y, 84, m.size.y))

static func _goods(st: Control, list: Array, area: Rect2) -> void:
	## Sleeves, binders, mats and packs, each with its ticket.
	var n := list.size(); var cols := 1 if n <= 3 else 2; var rows := ceili(float(n) / cols); var cell := Vector2(area.size.x / cols, area.size.y / maxi(rows, 1)); var low := cell.y < 74.0
	for k in n:
		var g: Array = list[k]; var id := String(g[0]); var at := area.position + Vector2(cell.x * (k % cols), cell.y * (k / cols)) + cell / 2.0; var t: Texture2D = Desk.tex(DeskFront.pack_art(int(g[1])) if id == "booster" else "g_" + id); var big: bool = n <= 2 and cell.y >= 112.0
		if big: t = UIKit.smooth(t, 2)                                  # one or two things lie larger
		var tag := at + (Vector2(-3, -6) if low else Vector2(-24, 46 if big else 22)); Desk.pic(st, t, at - (Vector2(floorf(t.get_width() / 2.0) + (18.0 if low else 0.0), floorf(t.get_height() / 2.0)) if low else Vector2(floorf(t.get_width() / 2.0), 6.0 + floorf(t.get_height() / 2.0))))
		Desk.paint(st, tag, Vector2(48, 13), func(ci): ci.draw_rect(Rect2(0, 0, 48, 13), UIKit.NIGHT); ci.draw_rect(Rect2(1, 1, 46, 11), UIKit.PAPER_HI); Desk.draw_words(ci, "%s gold" % Coin.s(int(g[1])), Vector2(1, -1), 46, 12, UIKit.INK, HORIZONTAL_ALIGNMENT_CENTER), "%s: %s gold" % [G.goods_words([g]), Coin.s(int(g[1]))])

static func _page(win, kind: String, who: Dictionary, said: String, behind: int, f := "one") -> Control:
	var L: Dictionary = FORMS[f]; var st := Desk.page(win, String(L.scene)); var c: Dictionary = win.c; var look := int(who.get("look", absi(hash(kind)))); var sheet := Looks.visitor(kind, look)
	Desk.put(st, Bust.new().setup(sheet, float(who.get("hue", 0.0))), L.bust, Vector2(168, 149))
	# ---- whoever waits, by the door and further off: the next in line in front
	if behind > 0:
		var line: Array = [] if c.get("remote", false) else (win.town.queue as Array).slice(1); var n := mini(int(L.waits), behind); var at: Vector2 = L.wait
		for k in range(n - 1, -1, -1):
			var w: Dictionary = (line[k] as Dictionary).get("who", {}) if k < line.size() else {}; var b := Control.new(); b.clip_contents = true; b.mouse_filter = Control.MOUSE_FILTER_IGNORE; Desk.put(st, b, at + Vector2(k * 36, 0), Vector2(64, 64))
			Desk.person(b, int(w.get("look", k * 7 + int(G.state.day))), float(w.get("hue", fmod(0.31 * k, 1.0))), Vector2.ZERO, true, String((line[k] as Dictionary).get("kind", "")) if k < line.size() else "").modulate = Color(0.76, 0.72, 0.78)
		Desk.paint(st, L.sign, Vector2(60, 15), func(ci): ci.draw_style_box(UIKit.sunk_box(Color("1f150e"), UIKit.NIGHT, 0, 0), Rect2(0, 0, 60, 15)); Desk.draw_words(ci, "%d waiting" % behind, Vector2(2, 0), 56, 12, UIKit.CREAM, HORIZONTAL_ALIGNMENT_CENTER), "%d waiting behind them." % behind)
	var says := Bust.Says.new().setup(said, float(L.wide), int(L.most), String(L.tail)); Desk.put(st, says, L.says)
	st.set_meta("form", f); st.set_meta("say", Vector2(float(L.say), maxf(74.0, float(L.says.y) + says.size.y + 1.0) if f != "row" else 256.0))      # what you can say back stands under what they said
	# ---- the plank: their name, how often they have been in, and what they think of the shop
	var name := G.who_name(who, kind); var v := int(who.get("visits", 1)); var at0: Vector2 = L.name; var hw := 68.0; var room := RIGHT - at0.x - hw - 2.0
	var nw := minf(150.0 if f == "one" else room * 0.62, ceilf(Desk.wide(name, "LightStrong", 16))); Desk.words(st, name, at0, nw, "LightStrong", 16)
	Desk.words(st, ("%s, " % String(DB.PATRONS[kind].name).to_lower() if who.get("known", false) and f != "row" else "") + ("first visit" if v <= 1 else "visit %d" % v), at0 + Vector2(nw + 8.0, 2), room - nw - 8.0, "Dim", 13)
	var hs := UIKit.hbox(-3); hs.tooltip_text = "Loyalty: %d of 5 hearts. Learn their name, talk to them and treat them fairly." % G.hearts(who) + "\nA loyal customer comes more often and pays more."; hs.mouse_filter = Control.MOUSE_FILTER_STOP; Desk.put(st, hs, Vector2(RIGHT - hw, 169), Vector2(hw, 16))
	for i in 5: var h := UIKit.icon_rect("heart"); h.modulate = Color.WHITE if i < G.hearts(who) else Color(0.66, 0.54, 0.56, 0.6); hs.add_child(h)
	return st
static func _talk(win, st: Control, who: Dictionary) -> void:
	## One thing to say before the money: ask a stranger's name, name a regular, or pass the time of day. It stands beside them, under what they said.
	if who.is_empty(): return
	var c: Dictionary = win.c; var at: Vector2 = st.get_meta("say"); var y := at.y; var row: bool = String(st.get_meta("form")) == "row"; var likes := "Likes %s" % People.taste_words(String(who.taste)) if int(who.get("talked", 0)) > 0 and who.has("taste") else ""
	if not c.get("greeted", false):
		if not who.get("known", false): Desk.key(st, "Ask their name", func(): win._do("name"), at, Vector2(88, 19), "Small", "", "Next time they come in, you can greet them by name."); return
		var names: Array = c.get("names", []); var wide := 88.0 if not row else floorf((RIGHT + 5.0 - at.x + 3.0) / maxf(1.0, names.size())) - 3.0
		if not row: y = minf(y, 80.0); Desk.words(st, "Greet them:", Vector2(at.x + 1, y - 6), 88, "LightStrong", 14); y += 12.0
		for i in names.size():
			var nm := String(names[i]); Desk.key(st, nm, func(): win._do("greet", 0, nm), Vector2(at.x + i * (wide + 3.0), y) if row else Vector2(at.x, y), Vector2(wide, 19), "Small", "That's not me." if nm == String(c.get("crossed", "")) else "", "Greet them as %s." % nm)
			if not row: y += 22.0
		return
	var x := at.x
	if not c.get("chatted", false):
		Desk.key(st, "Chat", func(): win._do("chat"), Vector2(x, y), Vector2(88 if not row else 56, 19), "Small", "", "Make small talk. They will like the shop more, and tell you what they are looking for."); if row: x += 62.0
		else: y += 24.0
	if likes != "":
		if row: Desk.words(st, likes, Vector2(x + 1, y + 1), RIGHT + 4.0 - x, "Light", 14)
		else: Desk.text(st, likes, Vector2(x + 1, y), 88, "Light", 14, 3)
static func _off(win, st: Control, says: String, bye: String) -> void:
	Desk.key(st, says, func(): win.town.walk_out(win.c, bye); win.hud.close_window(), Vector2(-6, 282), Vector2(96, 20), "Small")

static func worth_line(c: Dictionary) -> String:
	var n := G.lot_cards(c).size(); var w := Coin.s(G.lot_worth(c))
	if not (c.get("goods", []) as Array).is_empty(): return "All of it together is worth %s." % w
	return "The card is worth %s." % w if n == 1 else ("Together they are worth %s." % w if n == 2 else "All %d together are worth %s." % [n, w])
static func price_line(c: Dictionary) -> Array:
	## 2.1.3: what a card is worth is not what it goes for today ("That should be communicated somewhere visually so that's apparent to the player when haggling"):
	## [what it goes for today in tenths, why in a few words, down or up], or [] when it goes for about what it is worth.
	var why := G.price_why(c); var cards := G.lot_cards(c)
	if why == "": return []
	var n: int = cards.reduce(func(a, k): return a + (G.sold_week(G.mkey(k))), 0); var one := cards.size() == 1
	return [G.lot_today(c), String({"lots": "You've sold %d %s this week." % [n, "of them"], "few": "You've sold %d %s this week." % [n, "of them"], "slow": "Few people want %s this week." % ("it" if one else "them"), "low": "Your prices are set to Bargain.", "hot": "A lot of people want %s this week." % ("it" if one else "them")}[why]), why != "hot"]
static func _worth_row(s: Control, c: Dictionary, y: float, w: float, says: String, tip: String) -> void:
	## Under the offer: what it is worth, what it goes for today, and why, with its price over the last week drawn small.
	var p := price_line(c); var l0 := Desk.words(s, says if p.is_empty() else says.trim_suffix(".").replace("The card is worth", "Worth").replace("Together they are worth", "Worth").replace("All of it together is worth", "Worth"), Vector2(12, y), w, "Soft", 14)
	l0.tooltip_text = tip; l0.mouse_filter = Control.MOUSE_FILTER_STOP
	if p.is_empty(): return
	var x := 12.0 + ceilf(Desk.wide(l0.text, "Soft", 14)) + 6.0; var t := "%s today" % Coin.s(int(p[0])); var tw := ceilf(Desk.wide(t, "Strong", 14)); var col := Color("9a3b2e") if p[2] else Color("2f7a4a")
	Desk.paint(s, Vector2(x, y), Vector2(tw + 20.0, 15), func(ci):
		ci.draw_rect(Rect2(0, 0, tw + 20.0, 15), UIKit.NIGHT); ci.draw_rect(Rect2(1, 1, tw + 18.0, 13), col); ci.draw_rect(Rect2(1, 1, tw + 18.0, 1), col.lightened(0.25))
		for k in 4: ci.draw_rect(Rect2(5 + k, (5 + k) if p[2] else (9 - k), 8 - 2 * k, 1), UIKit.CREAM)      # which way it went
		Desk.draw_words(ci, t, Vector2(16, -1), tw + 2.0, 14, UIKit.CREAM, HORIZONTAL_ALIGNMENT_LEFT, true), tip)
	x += tw + 26.0; var cards := G.lot_cards(c); var room := 12.0 + w - x; var line := 0.0
	if cards.size() == 1 and room > 230.0: line = 58.0
	Desk.words(s, String(p[1]), Vector2(x, y), room - line - (6.0 if line > 0.0 else 0.0), "Soft", 14)
	if line <= 0.0: return
	var h: Array = G.price_history(G.mkey(cards[0])); var top := maxf(float(G.card_value(cards[0])), float(h.max())) * 1.02; var low := float(h.min()) * 0.85
	Desk.paint(s, Vector2(12.0 + w - line, y), Vector2(line, 15), func(ci):
		ci.draw_rect(Rect2(0, 0, line, 15), UIKit.PAPER_LO); ci.draw_rect(Rect2(0, 0, line, 15), UIKit.LINE, false, 1.0); var pts := PackedVector2Array()
		for k in h.size(): pts.append(Vector2(4.0 + k * (line - 8.0) / 6.0, roundf(12.0 - 9.0 * clampf((float(h[k]) - low) / maxf(1.0, top - low), 0.0, 1.0))))
		ci.draw_polyline(pts, col, 1.0); ci.draw_rect(Rect2(pts[-1] - Vector2(1, 1), Vector2(3, 3)), col), "What it went for over the last seven days")
static func sell_line(c: Dictionary) -> String:
	var n := G.lot_cards(c).size(); return "Sell %sfor %s gold" % ["everything " if not (c.get("goods", []) as Array).is_empty() else ("" if n == 1 else ("both " if n == 2 else "all %d " % n)), Coin.s(G.lot_price(c))]

static func sale(win) -> void:
	## Cards they brought up from the cases: what they offer for all of it against what it is worth, and three sizes of ask while their patience lasts.
	var c: Dictionary = win.c; var far: bool = c.get("remote", false); var kind := String(c.get("kind", "browser")); var who: Dictionary = c.get("who", {}); var behind: int = int(c.get("behind", 0)) if far else (win.town.queue as Array).size() - 1
	var f := form(c); var L: Dictionary = FORMS[f]; var slip: Rect2 = L.slip; var IN := slip.size.x - 24.0; var said := String(c.get("said", "")); var st := _page(win, kind, who, said if said != "" else String(c.get("line", "")), behind, f); _lay(st, c, f)
	if not c.has("limit"): Desk.words(Desk.sheet(st, "note", slip.position, slip.size), "One moment...", Vector2(12, 32), IN, "Soft", 16, HORIZONTAL_ALIGNMENT_CENTER); return      # a joiner is sent all this by the host's game
	_talk(win, st, who)
	var worth: int = G.lot_worth(c); var price := G.lot_price(c); var done: bool = c.get("settled", false); var what := G.lot_words(c); var s := Desk.sheet(st, "note", slip.position, slip.size); var gy := 0.0 if f != "row" else 5.0      # (the slip under a row is a little taller: its lines stand further apart)
	var mood := G.haggle_mood(c); var ch := UIKit.chip(("They look %s" if f != "two" else "Looks %s") % mood, {"keen": "Good", "interested": "", "lukewarm": "Warn"}[mood]); ch.tooltip_text = "How much more they might pay. Keen: a lot. Interested: a bit. Lukewarm: almost nothing."; ch.mouse_filter = Control.MOUSE_FILTER_STOP
	var mc := UIKit.hbox(0); mc.alignment = BoxContainer.ALIGNMENT_END; mc.add_child(ch); mc.mouse_filter = Control.MOUSE_FILTER_IGNORE; Desk.put(s, mc, Vector2(slip.size.x - 12.0 - 118.0, 6), Vector2(118, 16))
	Desk.icon(s, "gold", Vector2(10, 6)); Desk.words(s, ("Agreed: %s gold%s" if c.get("deal", false) else ("Final offer: %s gold%s" if done else "Offers %s gold%s")) % [Coin.s(price), what], Vector2(29, 4), slip.size.x - 41.0 - (118.0 if f != "two" else 98.0), "Title", 18)
	var info := worth_line(c); var span: Array = []; var tip := "Each copy of a card you sell brings its price down for a few days."; var today := price_line(c)
	if (G.perk("read_room") > 0.0 or (far and (c.get("perks", [false]) as Array)[0])) and not done: span = G.haggle_range(c); var guess := "They would probably pay %s to %s." % [Coin.s(int(span[0])), Coin.s(int(span[1]))]; tip = guess + "\n" + tip; info += "" if not today.is_empty() else " " + guess
	elif c.get("exact", false) and G.lot_cards(c).size() == 1 and today.is_empty(): info += " It is exactly what they wanted."
	_worth_row(s, c, 24 + gy, IN, info, tip)
	# ---- what they offer against what it is worth, on a line that keeps its scale while you haggle
	var asks: Array = G.haggle_asks(c)
	var first := float(c.get("open", price)); var lo := minf(float(worth), first) * 0.6; var hi := maxf(maxf(float(worth), first) * 1.5, float(asks[2]) * 1.04); var px := func(v: float) -> float: return roundf(clampf((v - lo) / maxf(1.0, hi - lo), 0.0, 1.0) * IN)
	Desk.paint(s, Vector2(12, 45 + gy * 2.0), Vector2(IN, 9), func(ci):
		ci.draw_rect(Rect2(0, 1, IN, 7), UIKit.LINE); ci.draw_rect(Rect2(1, 2, IN - 2.0, 5), UIKit.PAPER_LO); var a: float = px.call(float(price)); var w: float = px.call(float(Coin.q(worth)))      # (rounded as it is written, so the highest ask lies on it)
		if not span.is_empty(): ci.draw_rect(Rect2(px.call(float(span[0])), 2, maxf(2.0, float(px.call(float(span[1]))) - float(px.call(float(span[0])))), 5), Color("a9c79a"))
		ci.draw_rect(Rect2(1, 2, maxf(1.0, minf(a, w) - 1.0), 5), UIKit.BRASS)
		if not today.is_empty() and today[2]:                         # 2.1.3: how far its price is down today, up to what it is worth
			for x in range(int(maxf(a, px.call(float(today[0])))) + 2, int(w), 3): ci.draw_rect(Rect2(x, 2, 1, 5), Color("c0604a"))
		if a > w: ci.draw_rect(Rect2(w, 2, a - w, 5), Color("4f9b57"))
		if not done: for v in asks: ci.draw_rect(Rect2(px.call(float(v)), 1, 1, 7), UIKit.INK_SOFT)
		ci.draw_rect(Rect2(w, 0, 2, 9), UIKit.INK), "The black mark is what %s worth. The bar is their offer." % ("the card is" if G.lot_cards(c).size() == 1 and (c.get("goods", []) as Array).is_empty() else "it is all") + ("" if done else " The thin marks are what you could ask for."))
	# ---- three sizes of ask, and how much patience they have left for it
	var ky := 62.0 + gy * 3.0; var kw := 66.0 if f != "two" else 48.0; Desk.words(s, "Ask for", Vector2(12, ky + 1), 44, "Soft", 14)
	for i in 3: Desk.key(s, Coin.s(asks[i]), func(): win._do("ask", asks[i]), Vector2(58 + i * (kw + 4.0), ky), Vector2(kw, 19), "Small", "The price is settled." if done else "", ["A small increase. The safest one to ask for.", "A fair increase. Many say no.", "What it's worth. Only keen customers say yes, but nobody leaves over it." if asks[2] <= Coin.q(worth) else "A big increase. Only keen customers say yes. Ask too much and they may leave."][i] + " Ask %s gold%s." % [Coin.s(asks[i]), what if what != "" else " for the card"])
	var pips := UIKit.pips(maxi(0, int(c.pat)), int(c.pat0), "How many more times you can raise the price before they make a final offer."); pips.size_flags_vertical = Control.SIZE_SHRINK_CENTER; var pr := UIKit.hbox(4); pr.alignment = BoxContainer.ALIGNMENT_END; var pl := UIKit.label("patience", "Soft"); pl.add_theme_font_size_override("font_size", 14 if f != "two" else 12); pr.add_child(pl); pr.add_child(pips); var px0 := 58.0 + 3.0 * (kw + 4.0); Desk.put(s, pr, Vector2(px0, ky + 1), Vector2(slip.size.x - 12.0 - px0, 18))
	Desk.key(st, sell_line(c), func(): win.town.serve(c, G.lot_price(c), true); win.hud.close_window(false), L.till.position, L.till.size, "GoldButton"); _off(win, st, "Not for sale", "nosale")

static func goods(win) -> void:
	## Only things from the rack: they have a ticket price, and nobody haggles over them. They lie on the mat, and the slip is the bill.
	var c: Dictionary = win.c; var far: bool = c.get("remote", false); var kind := String(c.get("kind", "browser")); var who: Dictionary = c.get("who", {}); var list: Array = c.get("goods", []); var behind: int = int(c.get("behind", 0)) if far else (win.town.queue as Array).size() - 1
	var said := String(c.get("said", "")); var f := form(c); var L: Dictionary = FORMS[f]; var slip: Rect2 = L.slip; var IN := slip.size.x - 24.0; var st := _page(win, kind, who, said if said != "" else String(c.get("line", "")), behind, f); _talk(win, st, who); _lay(st, c, f); var n := list.size()
	var s := Desk.sheet(st, "note", slip.position, slip.size); var y := 6.0; var foot := slip.size.y - 24.0
	for k in mini(n, 4):
		if n > 4 and k == 3: Desk.words(s, "and %d more" % (n - 3), Vector2(12, y), 180, "Soft", 13); break
		Desk.words(s, G.goods_words([list[k]]), Vector2(12, y), IN - 90.0, "", 14); Desk.words(s, "%s gold" % Coin.s(int(list[k][1])), Vector2(IN - 73.0, y), 85, "", 14, HORIZONTAL_ALIGNMENT_RIGHT); y += 14.0
	Desk.rule(s, Vector2(12, foot), IN); Desk.words(s, "Total", Vector2(12, foot + 1), 100, "Strong", 16); Desk.words(s, "%s gold" % Coin.s(win.town.bill(c)), Vector2(IN - 148.0, foot), 160, "Title", 18, HORIZONTAL_ALIGNMENT_RIGHT)
	Desk.key(st, "Sell for %s gold" % Coin.s(win.town.bill(c)), func(): win.town.serve(c, 0, true); win.hud.close_window(false), L.till.position, L.till.size, "GoldButton"); _off(win, st, "Not for sale", "nosale")

static func repair(win) -> void:
	## A card left for repair, or the fee for one. No haggling: the fee was agreed when the card was left.
	var c: Dictionary = win.c; var o: Dictionary = G.repair_by(int(c.pickup)) if c.has("pickup") else {}
	if c.has("pickup") and o.is_empty(): return
	var far: bool = c.get("remote", false); var kind := String(c.get("kind", "browser")); var who: Dictionary = c.get("who", {}); var behind: int = int(c.get("behind", 0)) if far else (win.town.queue as Array).size() - 1; var card: Dictionary = c.drop.card if c.has("drop") else o.card; var late := G.repair_late(o) if c.has("pickup") else 0; var g := clampi(int(o.get("grade", 1)), 0, 2)
	var st := _page(win, kind, who, String(c.get("line", "")), behind); var cv := CardView.new(); cv.show_card(card); Desk.put(st, cv, Vector2(10, 9), Vector2(CardView.W, CardView.H))
	if card.get("worn", false): var wo := Control.new(); wo.set_anchors_preset(Control.PRESET_FULL_RECT); wo.mouse_filter = Control.MOUSE_FILTER_IGNORE; cv.add_child(wo); wo.draw.connect(SaleWindow._wear.bind(wo, card))      # dull, creased and dog-eared, so it reads as worn at a glance
	var s := Desk.sheet(st, "note", FORMS.one.slip.position, FORMS.one.slip.size); var y := 9.0; var rows: Array = []
	if c.has("drop"): rows = [["Fee", "%s gold on pickup" % Coin.s(int(c.drop.fee)), "Strong"], ["Due", "%s, day %d" % [G.day_name(int(c.drop.due)), int(c.drop.due)], ""], ["Takes", "1 gel and 1 paper", ""], ["Repairs here", "%d of %d" % [G.repairs().size(), G.repair_cap()], ""]]
	else:
		rows = [["Fee agreed", "%s gold" % Coin.s(int(o.fee)), ""], ["Work", ["Rough  -20%", "Good", "Mint  +25%"][g], "Warn" if g == 0 else ("Green" if g == 2 else "")]]
		if late > 0: rows.append(["Late", "%d day%s  -%d%%" % [late, "" if late == 1 else "s", int(round(100.0 * minf(1.0 - G.REPAIR_FLOOR, G.REPAIR_LATE * late)))], "Warn"])
	y = 6.0
	for r in rows: Desk.words(s, String(r[0]), Vector2(12, y), 120, "Soft", 15); Desk.words(s, String(r[1]), Vector2(235, y), 200, String(r[2]), 15, HORIZONTAL_ALIGNMENT_RIGHT); y += 18.0
	if c.has("pickup"): Desk.rule(s, Vector2(12, 62), 423.0); Desk.words(s, "They pay", Vector2(12, 63), 100, "Strong", 16); Desk.words(s, "%s gold" % Coin.s(G.repair_fee(o)), Vector2(275, 62), 160, "Title", 18, HORIZONTAL_ALIGNMENT_RIGHT)
	if c.has("drop"): Desk.key(st, "Accept it", func(): win.town.serve(c, 0, true); win.hud.close_window(false), FORMS.one.till.position, FORMS.one.till.size, "GoldButton"); _off(win, st, "Not now", "nosale")
	else: Desk.key(st, "Take %s gold" % Coin.s(G.repair_fee(o)), func(): win.town.serve(c, 0, true); win.hud.close_window(false), FORMS.one.till.position, FORMS.one.till.size, "GoldButton")
