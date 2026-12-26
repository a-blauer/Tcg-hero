class_name DeskTill
## 1.18.0: your own counter, from behind it. Whoever you are serving stands across from you with their name on the plank, whoever waits stands by the door,
## what they brought lies on the mat, and the deal is done on a slip of paper between you. Everything stays where it is while you talk and haggle.
const SIZE := Vector2(457, 245)
const SLIP := Rect2(156, 122, 295, 92)
const TILL := Vector2(156, 218)          # the button that takes the money

static func _page(win, kind: String, who: Dictionary, said: String, behind: int) -> Control:
	var st := Desk.page(win, "till"); st.custom_minimum_size = SIZE; var c: Dictionary = win.c
	Desk.person(st, int(who.get("look", absi(hash(kind)))), float(who.get("hue", 0.0)), Vector2(164, 10), true, kind)
	Desk.paint(st, Vector2(230, 12), Vector2(160, 48), func(ci): ci.draw_style_box(UIKit.paper_box(UIKit.PAPER_HI, UIKit.LINE, 0, 0, Color(0, 0, 0, 0)), Rect2(7, 0, 153, 48)); ci.draw_colored_polygon(PackedVector2Array([Vector2(8, 17), Vector2(0, 24), Vector2(8, 28)]), UIKit.PAPER_HI); ci.draw_polyline(PackedVector2Array([Vector2(7, 17), Vector2(0, 24), Vector2(7, 28)]), UIKit.LINE, 1.0))
	var lines := Desk.text(st, said, Vector2(244, 14), 140, "", 14, 3); lines.position.y = 12.0 + floorf((48.0 - minf(45.0, Desk.tall(said, 140, "", lines.get_theme_font_size("font_size")))) / 2.0)      # in the middle of the bubble
	# ---- whoever waits, by the door: the next in line in front
	if behind > 0:
		var line: Array = [] if c.get("remote", false) else (win.town.queue as Array).slice(1); var n := mini(3, behind)
		for k in range(n - 1, -1, -1):
			var w: Dictionary = (line[k] as Dictionary).get("who", {}) if k < line.size() else {}; Desk.person(st, int(w.get("look", k * 7 + int(G.state.day))), float(w.get("hue", fmod(0.31 * k, 1.0))), Vector2(390 + k * 14, 42), false, String((line[k] as Dictionary).get("kind", "")) if k < line.size() else "").modulate = Color(0.8, 0.76, 0.8)
		Desk.paint(st, Vector2(392, 11), Vector2(56, 15), func(ci): ci.draw_style_box(UIKit.sunk_box(Color("1f150e"), UIKit.NIGHT, 0, 0), Rect2(0, 0, 56, 15)); Desk.draw_words(ci, "%d waiting" % behind, Vector2(2, 0), 52, 12, UIKit.CREAM, HORIZONTAL_ALIGNMENT_CENTER), "%d waiting behind them." % behind)
	# ---- the plank: their name, how often they have been in, and what they think of the shop
	var name := G.who_name(who, kind); var v := int(who.get("visits", 1)); var x := 165.0 + minf(112.0, ceilf(Desk.wide(name, "LightStrong", 15))) + 7.0
	Desk.words(st, name, Vector2(165, 76), 112, "LightStrong", 15); Desk.words(st, ("%s, " % String(DB.PATRONS[kind].name).to_lower() if who.get("known", false) else "") + ("first visit" if v <= 1 else "visit %d" % v), Vector2(x, 78), 376.0 - x, "Dim", 13)
	var hs := UIKit.hbox(-3); hs.tooltip_text = "Loyalty: %d of 5 hearts. Learn their name, talk to them and treat them fairly." % G.hearts(who) + "\nA loyal customer comes more often and pays more."; hs.mouse_filter = Control.MOUSE_FILTER_STOP; Desk.put(st, hs, Vector2(381, 77), Vector2(68, 16))
	for i in 5: var h := UIKit.icon_rect("heart"); h.modulate = Color.WHITE if i < G.hearts(who) else Color(0.66, 0.54, 0.56, 0.6); hs.add_child(h)
	return st
static func _talk(win, st: Control, who: Dictionary) -> void:
	## One thing to say before the money: ask a stranger's name, name a regular, or pass the time of day.
	if who.is_empty(): return
	var c: Dictionary = win.c; var y := 101.0
	if not c.get("greeted", false):
		if not who.get("known", false): Desk.key(st, "Ask their name", func(): win._do("name"), Vector2(156, y), Vector2(96, 18), "Small", "", "Next time they come in, you can greet them by name."); return
		Desk.words(st, "Greet them:", Vector2(158, y + 1), 66, "Light", 14); var x := 226.0
		for nm in c.get("names", []):
			var w := maxf(52.0, Desk.key_wide(String(nm), "Small")); Desk.key(st, String(nm), func(): win._do("greet", 0, String(nm)), Vector2(x, y), Vector2(w, 18), "Small", "That's not me." if String(nm) == String(c.get("crossed", "")) else "", "Greet them as %s." % String(nm)); x += w + 4.0
		return
	var at := 158.0
	if not c.get("chatted", false): Desk.key(st, "Chat", func(): win._do("chat"), Vector2(156, y), Vector2(52, 18), "Small", "", "Make small talk. They will like the shop more, and tell you what they are looking for."); at = 216.0
	if int(who.get("talked", 0)) > 0 and DB.BIOME.has(String(who.get("likes", ""))): Desk.words(st, "Likes cards from %s" % String(DB.BIOME[who.likes].name), Vector2(at, y + 1), 450.0 - at, "Light", 14)
static func _off(win, st: Control, says: String, bye: String) -> void:
	Desk.key(st, says, func(): win.town.walk_out(win.c, bye); win.hud.close_window(), Vector2(-6, 220), Vector2(84, 20), "Small")

static func sale(win) -> void:
	## A card they brought up from the cases: what they offer against what it is worth, and three sizes of ask while their patience lasts.
	var c: Dictionary = win.c; var far: bool = c.get("remote", false); var kind := String(c.get("kind", "browser")); var who: Dictionary = c.get("who", {}); var behind: int = int(c.get("behind", 0)) if far else (win.town.queue as Array).size() - 1; var goods: Array = c.get("goods", [])
	var said := String(c.get("said", "")); var st := _page(win, kind, who, said if said != "" else (DB.ASK_HAPPY if c.get("exact", false) else "I'll take the %s, please." % (G.inst_name(c.card) if c.card.has("spell") else String(DB.species[c.card.sp].name))), behind)
	var cv := CardView.new(); cv.show_card(c.card); Desk.put(st, cv, Vector2(10, 9), Vector2(CardView.W, CardView.H))
	if not c.has("limit"): Desk.words(Desk.sheet(st, "note", SLIP.position, SLIP.size), "One moment...", Vector2(12, 34), 271, "Soft", 16, HORIZONTAL_ALIGNMENT_CENTER); return      # a joiner is sent all this by the host's game
	_talk(win, st, who)
	var worth: int = G.card_value(c.card); var price := int(c.price); var extra: int = G.goods_total(goods) + int(c.get("also_gold", 0)); var done: bool = c.get("settled", false); var s := Desk.sheet(st, "note", SLIP.position, SLIP.size)
	Desk.icon(s, "gold", Vector2(10, 6)); Desk.words(s, ("Agreed: %s gold" if c.get("deal", false) else ("Final offer: %s gold" if done else "Offers %s gold")) % Coin.s(price), Vector2(29, 4), 150, "Title", 18)
	var mood := G.haggle_mood(c); var mc := UIKit.hbox(0); mc.alignment = BoxContainer.ALIGNMENT_END; var ch := UIKit.chip("They look %s" % mood, {"keen": "Good", "interested": "", "lukewarm": "Warn"}[mood]); ch.tooltip_text = "How much more they might pay. Keen: a lot. Interested: a bit. Lukewarm: very little."; ch.mouse_filter = Control.MOUSE_FILTER_STOP; mc.add_child(ch); Desk.put(s, mc, Vector2(183, 6), Vector2(100, 17))
	var info := "The card is worth %s." % Coin.s(worth); var span: Array = []
	if (G.perk("read_room") > 0.0 or (far and (c.get("perks", [false]) as Array)[0])) and not done: span = G.haggle_range(c); info += " They would probably pay %s to %s." % [Coin.s(int(span[0])), Coin.s(int(span[1]))]
	elif c.get("exact", false): info += " It is exactly what they wanted."
	Desk.words(s, info, Vector2(12, 25), 271, "Soft", 13)
	# ---- what they offer against what it is worth, on a line that keeps its scale while you haggle
	var asks: Array = []
	for i in 3: asks.append(maxi(price + 10 * (1 + i), Coin.q(float(price) * (1.0 + [0.08, 0.16, 0.30][i]))))      # whole gold: each ask is at least one piece above the last
	var first := float(c.get("open", price)); var lo := minf(float(worth), first) * 0.6; var hi := maxf(maxf(float(worth), first) * 1.5, float(asks[2]) * 1.04); var px := func(v: float) -> float: return roundf(clampf((v - lo) / maxf(1.0, hi - lo), 0.0, 1.0) * 271.0)
	Desk.paint(s, Vector2(12, 41), Vector2(271, 9), func(ci):
		ci.draw_rect(Rect2(0, 1, 271, 7), UIKit.LINE); ci.draw_rect(Rect2(1, 2, 269, 5), UIKit.PAPER_LO); var a: float = px.call(float(price)); var w: float = px.call(float(worth))
		if not span.is_empty(): ci.draw_rect(Rect2(px.call(float(span[0])), 2, maxf(2.0, float(px.call(float(span[1]))) - float(px.call(float(span[0])))), 5), Color("a9c79a"))
		ci.draw_rect(Rect2(1, 2, maxf(1.0, minf(a, w) - 1.0), 5), UIKit.BRASS)
		if a > w: ci.draw_rect(Rect2(w, 2, a - w, 5), Color("4f9b57"))
		if not done: for v in asks: ci.draw_rect(Rect2(px.call(float(v)), 1, 1, 7), UIKit.INK_SOFT)
		ci.draw_rect(Rect2(w, 0, 2, 9), UIKit.INK), "The black mark is what the card is worth. The bar is their offer." + ("" if done else " The thin marks are what you could ask for."))
	var also: Array = []
	if int(c.get("also_gold", 0)) > 0: also.append("Also buying: %s, %s gold." % [String(c.get("also_words", "")), Coin.s(int(c.also_gold))])
	if not goods.is_empty(): also.append("Also from the rack: %s, %s gold." % [G.goods_words(goods), Coin.s(G.goods_total(goods))])
	for k in also.size(): Desk.words(s, String(also[k]), Vector2(12, (52 if also.size() == 1 else 49) + k * 11), 271, "Green", 12)
	# ---- three sizes of ask, and how much patience they have left for it
	Desk.words(s, "Ask for", Vector2(12, 69), 44, "Soft", 14)
	for i in 3: Desk.key(s, Coin.s(asks[i]), func(): win._do("ask", asks[i]), Vector2(56 + i * 48, 68), Vector2(45, 19), "Small", "The price is settled." if done else "", ["A small increase. Safe.", "A fair increase.", "A big increase. If it is much more than they would pay, they lose patience fast."][i] + " Ask %s gold for the card." % Coin.s(asks[i]))
	var pips := UIKit.pips(maxi(0, int(c.pat)), int(c.pat0), "How many more times you can raise the price before they make a final offer."); pips.size_flags_vertical = Control.SIZE_SHRINK_CENTER; var pr := UIKit.hbox(4); pr.alignment = BoxContainer.ALIGNMENT_END; var pl := UIKit.label("patience", "Soft"); pl.add_theme_font_size_override("font_size", 14); pr.add_child(pl); pr.add_child(pips); Desk.put(s, pr, Vector2(203, 68), Vector2(80, 19))
	Desk.key(st, "Sell for %s gold" % Coin.s(price + extra), func(): win.town.serve(c, int(c.price), true); win.hud.close_window(false), TILL, Vector2(180, 24), "GoldButton"); _off(win, st, "Not for sale", "Maybe next time.")

static func goods(win) -> void:
	## Only things from the rack: they have a ticket price, and nobody haggles over them. They lie on the mat, and the slip is the bill.
	var c: Dictionary = win.c; var far: bool = c.get("remote", false); var kind := String(c.get("kind", "browser")); var who: Dictionary = c.get("who", {}); var list: Array = c.get("goods", []); var behind: int = int(c.get("behind", 0)) if far else (win.town.queue as Array).size() - 1
	var said := String(c.get("said", "")); var st := _page(win, kind, who, said if said != "" else "Just these, please.", behind); _talk(win, st, who); var n := list.size(); var cols := 1 if n <= 3 else 2; var rows := ceili(float(n) / cols)
	for k in n:
		var g: Array = list[k]; var id := String(g[0]); var cell := Vector2(136.0 / cols, 226.0 / maxi(rows, 1)); var at := Vector2(10, 9) + Vector2(cell.x * (k % cols), cell.y * (k / cols)) + cell / 2.0
		if id == "spellcard": Desk.thumb(st, G.key_card("s:" + String(Ring.SPELL_ORDER[int(g[2])])), "", Callable()).position = (at - Vector2(20, 32)).round()
		else:
			var t: Texture2D = Desk.tex(DeskFront.pack_art(int(g[2])) if id == "booster" else "g_" + id)
			if n <= 2: t = UIKit.smooth(t, 2)                               # one or two things lie larger
			Desk.pic(st, t, at - Vector2(floorf(t.get_width() / 2.0), 6.0 + floorf(t.get_height() / 2.0)))
		Desk.paint(st, at + Vector2(-24, 24 if n > 2 or id == "spellcard" else 46), Vector2(48, 13), func(ci): ci.draw_rect(Rect2(0, 0, 48, 13), UIKit.NIGHT); ci.draw_rect(Rect2(1, 1, 46, 11), UIKit.PAPER_HI); Desk.draw_words(ci, "%s gold" % Coin.s(int(g[1])), Vector2(1, -1), 46, 12, UIKit.INK, HORIZONTAL_ALIGNMENT_CENTER))
	var s := Desk.sheet(st, "note", SLIP.position, SLIP.size); var y := 6.0
	for k in mini(n, 4):
		if n > 4 and k == 3: Desk.words(s, "and %d more" % (n - 3), Vector2(12, y), 180, "Soft", 13); break
		Desk.words(s, G.goods_words([list[k]]), Vector2(12, y), 190, "", 14); Desk.words(s, "%s gold" % Coin.s(int(list[k][1])), Vector2(203, y), 80, "", 14, HORIZONTAL_ALIGNMENT_RIGHT); y += 14.0
	Desk.rule(s, Vector2(12, 65), 271); Desk.words(s, "Total", Vector2(12, 67), 100, "Strong", 16); Desk.words(s, "%s gold" % Coin.s(win.town.bill(c)), Vector2(123, 67), 160, "Title", 17, HORIZONTAL_ALIGNMENT_RIGHT)
	Desk.key(st, "Sell for %s gold" % Coin.s(win.town.bill(c)), func(): win.town.serve(c, 0, true); win.hud.close_window(false), TILL, Vector2(180, 24), "GoldButton"); _off(win, st, "Not for sale", "Maybe next time.")

static func repair(win) -> void:
	## A card left for repair, or the fee for one. No haggling: the fee was agreed when the card was left.
	var c: Dictionary = win.c; var o: Dictionary = G.repair_by(int(c.pickup)) if c.has("pickup") else {}
	if c.has("pickup") and o.is_empty(): return
	var far: bool = c.get("remote", false); var kind := String(c.get("kind", "browser")); var who: Dictionary = c.get("who", {}); var behind: int = int(c.get("behind", 0)) if far else (win.town.queue as Array).size() - 1; var card: Dictionary = c.drop.card if c.has("drop") else o.card; var late := G.repair_late(o) if c.has("pickup") else 0; var g := clampi(int(o.get("grade", 1)), 0, 2)
	var st := _page(win, kind, who, "Could you restore this for me?" if c.has("drop") else (["It's fixed. Thanks.", "Looks great. Thanks!", "Like new! Thank you!"][g] if late == 0 else "It's fixed, but it took a while."), behind); var cv := CardView.new(); cv.show_card(card); Desk.put(st, cv, Vector2(10, 9), Vector2(CardView.W, CardView.H))
	if card.get("worn", false): var wo := Control.new(); wo.set_anchors_preset(Control.PRESET_FULL_RECT); wo.mouse_filter = Control.MOUSE_FILTER_IGNORE; cv.add_child(wo); wo.draw.connect(SaleWindow._wear.bind(wo, card))      # dull, creased and dog-eared, so it reads as worn at a glance
	var s := Desk.sheet(st, "note", SLIP.position, SLIP.size); var y := 9.0; var rows: Array = []
	if c.has("drop"): rows = [["Fee", "%s gold on pickup" % Coin.s(int(c.drop.fee)), "Strong"], ["Due", "day %d" % int(c.drop.due), ""], ["Takes", "1 gel and 1 paper", ""], ["Repairs here", "%d of %d" % [G.repairs().size(), G.repair_cap()], ""]]
	else:
		rows = [["Fee agreed", "%s gold" % Coin.s(int(o.fee)), ""], ["Work", ["Rough  -20%", "Good", "Mint  +25%"][g], "Warn" if g == 0 else ("Green" if g == 2 else "")]]
		if late > 0: rows.append(["Late", "%d day%s  -%d%%" % [late, "" if late == 1 else "s", int(round(100.0 * minf(1.0 - G.REPAIR_FLOOR, G.REPAIR_LATE * late)))], "Warn"])
	for r in rows: Desk.words(s, String(r[0]), Vector2(12, y), 100, "Soft", 15); Desk.words(s, String(r[1]), Vector2(113, y), 170, String(r[2]), 15, HORIZONTAL_ALIGNMENT_RIGHT); y += 19.0
	if c.has("pickup"): Desk.rule(s, Vector2(12, 66), 271); Desk.words(s, "They pay", Vector2(12, 67), 100, "Strong", 16); Desk.words(s, "%s gold" % Coin.s(G.repair_fee(o)), Vector2(123, 67), 160, "Title", 17, HORIZONTAL_ALIGNMENT_RIGHT)
	if c.has("drop"): Desk.key(st, "Accept it", func(): win.town.serve(c, 0, true); win.hud.close_window(false), TILL, Vector2(180, 24), "GoldButton"); _off(win, st, "Not now", "Maybe another time, then.")
	else: Desk.key(st, "Take %s gold" % Coin.s(G.repair_fee(o)), func(): win.town.serve(c, 0, true); win.hud.close_window(false), TILL, Vector2(180, 24), "GoldButton")
