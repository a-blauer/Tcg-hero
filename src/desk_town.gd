class_name DeskTown
## 1.18.0: the shops of the town. At the left, the keeper behind their own counter, what they say, and a card about you: what you hold, wear, have won. At the
## right, their goods as they would lie there: jobs pinned to a board, the rival's three cards in the window, the market's stall, the dealer's velvet tray.

static func shop(win) -> void:
	## A shop on the square (BuildingWindow with win.shop set): smith, outfitter, guild, tavern or the rival.
	var kind := String(win.shop)
	if DB.COUNTER_GOODS.has(kind): counter(win); return
	var st := Desk.page(win, "shop_" + kind); _keeper(st, win.d)
	match kind:
		"guild": _jobs(win, st)
		"rival": _rival(win, st)
		"tavern": _bar(win, st)
		_:
			if kind == "outfit": DeskGear.outfitter(win, st); return
			var s := Desk.sheet(st, "note", Vector2(200, 5), Vector2(401, 290)); var v := UIKit.vbox(4); Desk.put(s, v, Vector2(10, 8), Vector2(383, 274)); var i := _note(st)
			match kind:
				"smith": _held(i); win._forge(v)
static func _note(st: Control) -> Control:
	## The card about you, under the keeper: 178 x 89.
	return Desk.sheet(st, "note", Vector2(8, 207), Vector2(178, 89))
static func _keeper(st: Control, sh: Dictionary, says := "") -> void:
	## Whose shop it is, and what they say.
	## 1.25.0: at their own size, in their own room, behind the edge of their counter (art280_desks.py `keeper_panel`).
	Desk.put(st, Bust.new().setup(String(sh.actor), float(sh.hue)), Vector2(8, 9), Vector2(178, 140)); Desk.words(st, String(sh.keeper), Vector2(33, 150), 128, "Strong", 15, HORIZONTAL_ALIGNMENT_CENTER); Desk.text(st, "\"%s\"" % (says if says != "" else String(sh.hello)), Vector2(12, 172), 170, "Dim", 13, 2, HORIZONTAL_ALIGNMENT_CENTER)
static func counter(win) -> void:
	## 1.25.0: a shop with one thing to sell: the keeper at the left, what they sell on its stand at the right, and under it how to buy it.
	var kind := String(win.shop); var st := Desk.page(win, "shop_" + kind); st.custom_minimum_size = Vector2(457, 211); _keeper(st, win.d); var g: Array = DB.COUNTER_GOODS[kind][0]; var id := String(g[0]); var price := int(g[1]); var left_n := G.counter_left(kind, id); var room: int = G.bag_room(id)      # what you buy over a counter goes in your bag
	Desk.words(st, "For sale today", Vector2(205, 9), 120, "LightStrong", 15); Desk.words(st, "Restocked every morning", Vector2(315, 10), 129, "Dim", 13, HORIZONTAL_ALIGNMENT_RIGHT)
	var big: Texture2D = DB.icon24(id); Desk.pic(st, UIKit.smooth(big if big != null else DB.icon(id), 2 if big != null else 3), Vector2(219, 44), Color.WHITE if left_n > 0 else Color(0.5, 0.45, 0.5, 0.6))
	var p := Desk.sheet(st, "note", Vector2(292, 34), Vector2(150, 73)); Desk.words(p, String(DB.ITEMS[id][0]), Vector2(11, 5), 128, "Title", 18); Desk.icon(p, "gold", Vector2(9, 27)); Desk.words(p, "%s gold each" % Coin.s(price), Vector2(28, 26), 110, "Strong", 15); Desk.words(p, "%d left today" % left_n if left_n > 0 else "Sold out until tomorrow", Vector2(11, 42), 128, "Soft" if left_n > 0 else "Warn", 13); Desk.words(p, "You carry %d" % G.carried(id), Vector2(11, 55), 128, "Soft", 13)
	for k in 2:
		var n: int = [1, 5][k]; var why := "Sold out until tomorrow." if left_n < n else ("Your bag is full of these." if room < n else ("" if G.funds() >= Coin.q(price) * n else "You need %s gold." % Coin.s(price * n)))
		Desk.key(st, "Buy %d for %s gold" % [n, Coin.s(price * n)], func(): Sfx.play("coin", 0.6) if G.counter_buy(kind, id, n) else Sfx.play("error"), Vector2(198 + k * 127, 129), Vector2(124, 26), "GoldButton" if k == 0 else "", why, "It goes in your bag.").name = "Buy%d" % n
	Desk.text(st, "You can brew your own at an Alchemy Bench in your back room." if kind == "apoth" else "You can cook your own at a Staff Kitchen in your back room.", Vector2(200, 166), 248, "Light", 13, 2, HORIZONTAL_ALIGNMENT_CENTER)
static func _held(s: Control) -> void:
	## The weapon in your hand, and how far the smith has taken it.
	var zw := G.zw_hand(); var ty := String(G.state.player.weapon); var id := zw if zw != "" else "%s_%d" % [ty, maxi(1, G.wgrade())]; var it := GearUI.info(id); Desk.words(s, "In your hand", Vector2(12, 4), 150, "Strong", 15); Desk.rule(s, Vector2(12, 21), 154)
	Desk.paint(s, Vector2(12, 27), Vector2(52, 52), func(ci): ci.draw_style_box(UIKit.sunk_box(Color("1f150e"), UIKit.NIGHT, 2, 2), Rect2(0, 0, 52, 52)); ci.draw_texture(UIKit.smooth(GearUI.icon_tex(id), 2), Vector2(2, 2)))
	Desk.text(s, String(it.name), Vector2(71, 25), 98, "Strong", 14, 2); Desk.words(s, "Damage %d" % int(round(float(it.dmg))), Vector2(71, 52), 98, "", 14); Desk.words(s, "Upgrades: +%d of 5" % int(it.get("hone", 0)), Vector2(71, 67), 98, "Soft", 13)
static func _bar(win, st: Control) -> void:
	## Old Thrum's counter: today's ten cards for the Ring on a tray, each with its price, and the one you are looking at whole beside them.
	_gossip(win, _note(st)); var ids: Array = G.tavern_spells()
	if not ids.has(win.card_sel): win.card_sel = String(ids[0])
	Desk.words(st, "Cards for sale", Vector2(208, 9), 120, "LightStrong", 15); Desk.words(st, "Ten new cards every morning", Vector2(300, 10), 142, "Dim", 13, HORIZONTAL_ALIGNMENT_RIGHT)
	for k in 12:
		var at := Vector2(207 + (k % 4) * 59, 31 + (k / 4) * 87)
		if k >= ids.size(): Desk.paint(st, at + Vector2(9, 5), Vector2(40, 52), func(ci): ci.draw_rect(Rect2(0, 0, 40, 52), Color(0, 0, 0, 0.18)); ci.draw_rect(Rect2(0, 0, 40, 52), Color(1, 0.94, 0.8, 0.13), false, 1.0)); continue
		var sid := String(ids[k]); var on: bool = sid == String(win.card_sel); var p := G.spell_price(sid); var tag := "%s gold" % Coin.s(p); var tw := Desk.wide(tag, "Strong", 12) + 8.0
		if on: Desk.paint(st, at + Vector2(1, 0), Vector2(56, 86), func(ci): ci.draw_rect(Rect2(0, 0, 56, 86), Color(1, 0.9, 0.6, 0.10)); ci.draw_rect(Rect2(0, 0, 56, 86), UIKit.BRASS, false, 1.0))
		var th := CardThumb.new().setup(G.key_card("s:" + sid), "card"); th.selected = on; th.name = "Sale_" + sid; th.pressed.connect(func(): win.card_sel = sid; Sfx.play("ui_click", 0.5); win.rebuild()); Desk.put(st, th, at + Vector2(9, 5), Vector2(40, 52)); Desk.words(st, String(Ring.SPELLS[sid].name), at + Vector2(-1, 57), 60, "Light" if on else "Dim", 12, HORIZONTAL_ALIGNMENT_CENTER)
		Desk.paint(st, at + Vector2(roundf(29 - tw / 2.0), 71), Vector2(tw, 12), func(ci): ci.draw_rect(Rect2(0, 0, tw, 12), UIKit.NIGHT); ci.draw_rect(Rect2(1, 1, tw - 2, 10), Color("fbf1df")); Desk.draw_words(ci, tag, Vector2(2, -2), tw - 4.0, 12, UIKit.INK if G.can_pay({"gold": p}) else Color("9a3b2e"), HORIZONTAL_ALIGNMENT_CENTER, true))
	var pick := String(win.card_sel); var face := SpellFace.new(); face.show_spell(pick); Desk.put(st, face, Vector2(461, 12)); var own: int = G.spell_count(pick); var cost: int = G.spell_price(pick); var short: int = cost - int(G.funds())
	Desk.words(st, "You do not own this card yet" if own == 0 else "You own %d" % own, Vector2(457, 241), 144, "LightGood" if own == 0 else "Dim", 13, HORIZONTAL_ALIGNMENT_CENTER)
	var bb := Desk.key(st, "Buy for %s gold" % Coin.s(cost) if short <= 0 else "You need %s more gold" % Coin.s(short), func(): Sfx.play("reward" if G.buy_spell(pick) else "error", 0.5), Vector2(457, 262), Vector2(144, 27), "Primary", "" if short <= 0 else "Costs %s gold. You have %s." % [Coin.s(cost), Coin.s(int(G.funds()))], "Buy one %s." % String(Ring.SPELLS[pick].name)); bb.name = "BuyCard"
static func _gossip(win, s: Control) -> void:
	## A round of drinks for anyone who knows where things are hidden.
	var cost := 30 + 10 * int(G.state.hall_level); Desk.words(s, "Gossip", Vector2(12, 3), 150, "Strong", 15); Desk.text(s, win.rumour if win.rumour != "" else "Old diggers know where things lie in the ground. Buy them a drink.", Vector2(12, 19), 154, "Green" if win.rumour != "" else "Soft", 13, 4)
	Desk.key(s, "Buy a round: %s" % Coin.s(cost), func(): if G.pay({"gold": cost}): win.rumour = G.rumour(win.hud.world); Sfx.play("coin"); win.rebuild(), Vector2(12, 65), Vector2(154, 19), "Small", "" if G.funds() >= Coin.q(cost) else "You need %s gold." % Coin.s(cost), "Somebody will mark a chest on your map of the dig.")

# ------------------------------------------------------------------ the guild
static func _jobs(win, st: Control) -> void:
	## The board of jobs: a poster for each, with what it wants, what it pays and how far along you are.
	var done := int(G.state.stats.bounties); var i := _note(st); Desk.words(i, "%d job%s done" % [done, "" if done == 1 else "s"], Vector2(12, 7), 154, "Title", 17); Desk.text(i, "New jobs every morning. Bring the card or beat the enemies, then claim your pay.", Vector2(12, 28), 154, "Soft", 13, 5)
	var k := 0
	for bo in G.bounties():
		var s = DB.species[bo.sp]; var hunt: bool = String(bo.kind) == "hunt"; var v := int(bo.get("v", 0)); var p := Desk.sheet(st, "note_kraft" if hunt else "note", Vector2(206 + (k % 2) * 199, 11 + (k / 2) * 144), Vector2(189, 134), ["red", "blue", "gold", "red"][k % 4]); k += 1
		var card = null if hunt or bo.done else G.bounty_card(bo); var can: bool = not bo.done and ((hunt and int(bo.prog) >= int(bo.n)) or card != null)
		Desk.words(p, "HUNT" if hunt else "WANTED", Vector2(12, 7), 165, "Title", 20, HORIZONTAL_ALIGNMENT_CENTER)
		Desk.paint(p, Vector2(13, 31), Vector2(58, 72), func(ci):
			if not hunt: Desk.crop(ci, {"sp": bo.sp, "v": v}, Rect2(0, 0, 58, 72)); return
			var zc: Color = DB.ZONE_COL.get(String(s.biome), Color("6b6777")); ci.draw_rect(Rect2(0, 0, 58, 72), UIKit.NIGHT); ci.draw_rect(Rect2(1, 1, 56, 70), zc.lerp(Color("f3e8cc"), 0.45)); ci.draw_rect(Rect2(1, 54, 56, 17), zc.darkened(0.35)); ci.draw_rect(Rect2(1, 54, 56, 1), zc.darkened(0.15)); ci.draw_rect(Rect2(15, 65, 28, 2), Color(0.06, 0.03, 0.08, 0.3)); Desk.creature(ci, String(bo.sp), Rect2(4, 5, 50, 62)))
		Desk.text(p, "%d %s" % [int(bo.n), Jobs.many(String(s.name), int(bo.n))] if hunt else String(s.name), Vector2(79, 30), 100, "Strong", 15, 2); var y := 32.0 + Desk.tall("%d %s" % [int(bo.n), Jobs.many(String(s.name), int(bo.n))] if hunt else String(s.name), 100, "Strong", 15)
		Desk.words(p, "%s or better" % String(DB.RARITY[v]) if not hunt and v > 0 else ("Any card of it" if not hunt else DigThemes.name_of(int(bo.get("l", 0)))), Vector2(79, y), 100, "" if not hunt else "Soft", 13)
		if not hunt: Desk.words(p, String(DB.biome_info(s.biome).name).replace("The ", ""), Vector2(79, y + 15), 100, "Soft", 13)
		if hunt: Desk.bar(p, float(bo.prog) / maxf(1.0, float(bo.n)), Vector2(79, 82), 100, 6, "bar_prog"); Desk.words(p, "%d of %d so far" % [mini(int(bo.prog), int(bo.n)), int(bo.n)], Vector2(79, 88), 100, "Green" if can else "Soft", 13)
		else: Desk.words(p, "You have one" if card != null else ("" if bo.done else "You have none to spare"), Vector2(79, 86), 100, "Green" if card != null else "Soft", 13)
		Desk.icon(p, "gold", Vector2(13, 107)); Desk.words(p, "%s gold" % Coin.s(int(bo.reward)), Vector2(31, 106), 70, "Strong", 15); Desk.key(p, "Paid" if bo.done else "Claim", func(): if G.claim_bounty(bo): Sfx.play("coin"), Vector2(-12, 104), Vector2(64, 21), "GoldButton", "" if can else ("Paid." if bo.done else ("Not done yet." if hunt else "You have no spare card of this kind.")), "Hands over the card and pays you." if not hunt else "The guild pays you.")

# ------------------------------------------------------------------ the rival
static func _rival(win, st: Control) -> void:
	## The other card shop on the square: the week's race, the three cards in its window, and, one day, the deeds.
	var rv := G.rival(); var mine := G.rival_mine(); var theirs := G.rival_theirs(); var i := _note(st); var s := Desk.sheet(st, "note", Vector2(200, 5), Vector2(401, 70))
	if rv.owned: Desk.words(s, "Your second branch", Vector2(12, 7), 300, "Title", 18); Desk.words(s, "Corvin runs it: %s gold each morning." % Coin.s(G.branch_income()), Vector2(12, 32), 370, "Green", 15); Desk.text(i, "You bought Vellum & Vane. What it sells still goes in its window.", Vector2(12, 10), 154, "", 14, 5)
	else:
		var dl := G.rival_days_left(); var top: float = maxf(1.0, maxf(float(rv.target), float(mine))); Desk.words(s, "This week's sales" if not G.weekend() else "Next week's sales", Vector2(12, 5), 200, "Title", 17); Desk.words(s, "%d day%s left" % [dl, "" if dl == 1 else "s"] if not G.weekend() else "starts Monday", Vector2(270, 8), 119, "Soft", 13, HORIZONTAL_ALIGNMENT_RIGHT); var y := 28.0
		for row in [["You", mine, "bar_xp"], ["Vellum & Vane", theirs, "bar_hp"]]: Desk.words(s, String(row[0]), Vector2(12, y), 90, "Strong", 14); Desk.bar(s, float(row[1]) / top, Vector2(106, y + 5), 196, 8, String(row[2])); Desk.words(s, "%s gold" % Coin.s(int(row[1])), Vector2(306, y), 83, "", 14, HORIZONTAL_ALIGNMENT_RIGHT); y += 18.0
		var won := int(rv.wins); Desk.words(i, "Won %d, lost %d" % [won, int(rv.losses)], Vector2(12, 7), 154, "Title", 17)
		for k in 5: Desk.icon(i, "star", Vector2(12 + k * 20, 29), "A week you outsold them.", Color.WHITE if k < won else Color(0.35, 0.28, 0.26, 0.4))
		Desk.text(i, "Their target %s week: %s gold. Beat it for reputation." % ["this" if not G.weekend() else "next", Coin.s(int(rv.target))], Vector2(12, 50), 154, "Soft", 13, 3)
	# ---- booster packs: three kinds, each with what is left of it today; and at the right the three single cards in the window
	Desk.words(st, "Booster packs", Vector2(210, 80), 200, "LightStrong", 15)
	for k: int in [1, 2, 3]:
		var x := 210.0 + (k - 1) * 86.0; var left := Foil.left_today(k); var why := Foil.why(k); var od := Foil.odds(k); var sp := Foil.poster(k)
		var tip := "%s: 5 cards, from Common to Mythic.\n%s\n%d left today." % [Foil.name_of(k), ("Rare or better: 1 pack in %d. " % int(roundf(float(od[0]))) if float(od[0]) > 1.4 else "Always a Rare or better. ") + "Mythic: 1 in %d." % int(roundf(float(od[2]))), left]
		Desk.paint(st, Vector2(x, 95), Vector2(78, 127), func(ci):
			var m := Color.WHITE if left > 0 else Color(0.42, 0.38, 0.42); ci.draw_rect(Rect2(4, 125, 70, 3), Color(0, 0, 0, 0.4)); ci.draw_rect(Rect2(9, 36, 60, 49), UIKit.NIGHT); ci.draw_texture_rect_region(CardPic.tex(sp), Rect2(9, 36, 60, 49), CardPic.crop(sp, k, PackOpen.WIN.size), m)
			ci.draw_texture_rect_region(DB.t("dig/packs"), Rect2(0, 0, 78, 125), Rect2((k - 1) * PackOpen.PW, PackOpen.PH * 2.0, PackOpen.PW, PackOpen.PH), m); Desk.draw_words(ci, Foil.name_of(k).get_slice(" ", 0), Vector2(8, 90), 62.0, 14, Color("fff4da") * m, HORIZONTAL_ALIGNMENT_CENTER, true), tip)
		Desk.key(st, "Buy for %s" % Coin.s(Foil.price(k)) if left > 0 else "Sold out", func():
			if Foil.buy(k): Sfx.play("coin"); PackOpen.over(win, k).closed.connect(func(): win.rebuild())
			else: Sfx.play("error"), Vector2(x - 2, 224), Vector2(82, 20), "GoldButton", why, tip)
	Desk.text(st, "Most packs are worth less than they cost. Now and then one is worth many times more.", Vector2(210, 244), 252, "Dim", 13, 2)
	var stock: Array = G.rival_stock(); Desk.words(st, "Single cards" if not stock.is_empty() else "No single cards left", Vector2(480, 80), 122, "LightStrong" if not stock.is_empty() else "Dim", 15)
	for k in 3:
		var y := 95.0 + k * 58.0
		if k >= stock.size(): var e := CardThumb.new().setup({}, "empty"); e.disabled = true; Desk.put(st, e, Vector2(480, y), Vector2(40, 52)); Desk.words(st, "Sold", Vector2(528, y + 16), 74, "Dim", 14); continue
		var o: Dictionary = stock[k]; Desk.put(st, CardThumb.new().setup(o.card, "card"), Vector2(480, y), Vector2(40, 52)); var why := "" if G.funds() >= Coin.q(int(o.price)) else "You need %s gold." % Coin.s(int(o.price)); Desk.words(st, "Worth %s" % Coin.s(G.card_value(o.card)), Vector2(526, y + 4), 76, "Light", 13)
		Desk.key(st, "Buy  %s" % Coin.s(int(o.price)), func(): Sfx.play("coin") if G.buy_rival_card(o) else Sfx.play("error"), Vector2(525, y + 24), Vector2(76, 20), "GoldButton", why, "Worth %s gold in your shop." % Coin.s(G.card_value(o.card)))
	if Foil.all_held() > 0: Desk.key(st, "Open your packs (%d)" % Foil.all_held(), func(): var k := 3 if Foil.held(3) > 0 else (2 if Foil.held(2) > 0 else 1); PackOpen.over(win, k).closed.connect(func(): win.rebuild()), Vector2(480, 278), Vector2(122, 21), "Primary", "", "Packs you have not opened yet.")
	if not rv.owned: var why := G.can_buy_rival(); Desk.key(st, "Buy everything: %s gold" % Coin.s(DB.RIVAL_PRICE), func(): if G.buy_rival(): Sfx.play("win"), Vector2(204, 278), Vector2(170, 21), "GoldButton", why, "The shop, its stock and Corvin. It pays you every morning."); Desk.words(st, why, Vector2(382, 281), 96 if Foil.all_held() > 0 else 216, "Light", 14)

# ------------------------------------------------------------------ the dealer and the market
static func exchange(win, t: Dictionary, sh: Dictionary) -> void:
	## Six cards on velvet, each with its price, and the one you are looking at whole.
	var st := Desk.page(win, "shop_exchange"); _keeper(st, sh); var rep := int(t.rep); var lv := clampi(rep / 1500, 0, 3); var i := _note(st); Desk.words(i, "Standing: %s" % ["New", "Known", "Trusted", "Favored"][lv], Vector2(12, 3), 154, "Strong", 15)
	Desk.bar(i, 1.0 if lv >= 3 else float(rep % 1500) / 1500.0, Vector2(12, 21), 154, 7); Desk.text(i, "Six new cards every morning. What you buy goes into your storage.", Vector2(12, 32), 154, "Soft", 13, 3); Desk.words(i, "You have %s gold" % Coin.s(int(G.funds())), Vector2(12, 68), 154, "", 14)
	if G.find(t.stock, win.sel) == null and not (t.stock as Array).is_empty(): win.sel = int(t.stock[0].uid)
	Desk.words(st, "For sale today", Vector2(208, 9), 120, "LightStrong", 15); Desk.words(st, "%d card%s" % [t.stock.size(), "" if t.stock.size() == 1 else "s"], Vector2(340, 10), 102, "Dim", 13, HORIZONTAL_ALIGNMENT_RIGHT); var n := 6
	var c := Control.new(); c.mouse_filter = Control.MOUSE_FILTER_PASS; var rows := maxi(2, ceili(t.stock.size() / 3.0)); c.custom_minimum_size = Vector2(236, rows * 128.0)
	for k in rows * 3:
		var at := Vector2(2 + (k % 3) * 79, 4 + (k / 3) * 128)
		if k >= t.stock.size(): var e := CardThumb.new().setup({}, "empty"); e.disabled = true; Desk.put(c, e, at + Vector2(17, 8), Vector2(40, 52)); Desk.words(c, "Sold", at + Vector2(0, 66), 74, "Dim", 13, HORIZONTAL_ALIGNMENT_CENTER); continue
		var q: Dictionary = t.stock[k]; var on: bool = int(q.uid) == int(win.sel); var p := G.buy_price(q, win.biome, win.fee); var th := CardThumb.new().setup(q, "card"); th.selected = on; th.tooltip_text += "\nCosts %s gold" % Coin.s(p); th.pressed.connect(func(): win.sel = int(q.uid); Sfx.play("ui_click", 0.5); win.rebuild())
		if on: Desk.paint(c, at + Vector2(0, -2), Vector2(74, 122), func(ci): ci.draw_rect(Rect2(0, 0, 74, 122), Color(1, 0.9, 0.6, 0.10)); ci.draw_rect(Rect2(0, 0, 74, 122), UIKit.BRASS, false, 1.0))
		Desk.put(c, th, at + Vector2(17, 8), Vector2(40, 52)); Desk.text(c, String(DB.species[q.sp].name) if not q.has("spell") else G.inst_name(q), at + Vector2(2, 62), 70, "Light", 13, 2, HORIZONTAL_ALIGNMENT_CENTER); Desk.words(c, String(DB.RARITY[int(q.v)]), at + Vector2(2, 88), 70, "Dim", 12, HORIZONTAL_ALIGNMENT_CENTER)
		var tw := Desk.wide("%s gold" % Coin.s(p), "Strong", 13) + 10.0; Desk.paint(c, at + Vector2(roundf(37 - tw / 2.0), 104), Vector2(tw, 13), func(ci): ci.draw_rect(Rect2(0, 0, tw, 13), UIKit.NIGHT); ci.draw_rect(Rect2(1, 1, tw - 2, 11), Color("fbf1df")); Desk.draw_words(ci, "%s gold" % Coin.s(p), Vector2(3, -1), tw - 6.0, 13, UIKit.INK if G.funds() >= Coin.q(p) else Color("9a3b2e"), HORIZONTAL_ALIGNMENT_CENTER, true))
	if rows > 2: Desk.scroll(st, c, Vector2(207, 32), Vector2(244, 260))
	else: Desk.put(st, c, Vector2(207, 32), Vector2(236, 260))
	var cur = G.find(t.stock, win.sel); var cv := CardView.new(); Desk.put(st, cv, Vector2(461, 12))
	if cur == null: cv.face_down = true; Desk.words(st, "Sold out for today", Vector2(457, 246), 144, "Light", 15, HORIZONTAL_ALIGNMENT_CENTER); return
	cv.show_card(cur); var p := G.buy_price(cur, win.biome, win.fee); var short: int = p - int(G.funds())
	Desk.words(st, "Worth %s gold in your shop" % Coin.s(G.card_value(cur)), Vector2(457, 241), 144, "Dim", 13, HORIZONTAL_ALIGNMENT_CENTER); Desk.key(st, "Buy for %s gold" % Coin.s(p) if short <= 0 else "You need %s more gold" % Coin.s(short), func(): if G.buy_card(cur, win.biome, win.fee): win.sel = 0; Sfx.play("coin"), Vector2(457, 262), Vector2(144, 27), "Primary", "" if short <= 0 else "Costs %s gold. You have %s." % [Coin.s(p), Coin.s(int(G.funds()))], "Costs %s gold. You have %s." % [Coin.s(p), Coin.s(int(G.funds()))])

static func market(win, t: Dictionary, sh: Dictionary) -> void:
	## The stall: what is for sale today on the table, a slate with what Hesper pays, and your open bag beside it.
	var st := Desk.page(win, "shop_market"); _keeper(st, sh); var i := _note(st); Desk.words(i, "You have %s gold" % Coin.s(int(G.funds())), Vector2(12, 7), 154, "Strong", 15); Desk.text(i, "New stock every morning. Materials sell for little, cooked dishes for full price.", Vector2(12, 27), 154, "Soft", 13, 4)
	Desk.words(st, "For sale today", Vector2(208, 30), 180, "LightStrong", 15); var ids: Array = t.goods.keys(); var y := 51.0
	for q in ids.slice(0, 2):
		var id := String(q); var price := int(G.goods_price(id) * (1.0 + win.fee)); var left := int(t.goods[id]); var r := Desk.box(st, UIKit.paper_box(UIKit.PAPER_HI, UIKit.LINE, 0, 0), Vector2(207, y), Vector2(186, 45)); y += 49.0; var big: Texture2D = DB.icon24(id)
		Desk.paint(r, Vector2(6, 5), Vector2(35, 35), func(ci): ci.draw_style_box(UIKit.sunk_box(Color("1f150e"), UIKit.NIGHT, 2, 2), Rect2(0, 0, 35, 35)); ci.draw_texture(big if big != null else DB.icon(id), Vector2(5, 5) if big != null else Vector2(9, 9), Color.WHITE if left > 0 else Color(1, 1, 1, 0.35)))
		Desk.words(r, String(DB.ITEMS[id][0]), Vector2(49, 7), 66, "Strong", 15); Desk.words(r, "%d left" % left if left > 0 else "Sold out", Vector2(49, 24), 66, "Soft" if left > 0 else "Warn", 13)
		var b := Desk.key(r, "Buy  %s" % Coin.s(price), func():
			if G.funds() >= Coin.q(price) and int(t.goods[id]) > 0 and G.bag_room(id) > 0: G.spend(price); t.goods[id] = int(t.goods[id]) - 1; G.bag_add(id, 1); Sfx.play("coin", 0.6), Vector2(-8, 12), Vector2(66, 21), "Small", "Your bag is full." if G.bag_room(id) <= 0 else ("Sold out until tomorrow." if left <= 0 else ("" if G.funds() >= Coin.q(price) else "You need %s gold." % Coin.s(price))), "%s gold each. It goes in your bag." % Coin.s(price)); b.icon = DB.icon("gold")
	# ---- the slate: what is worth bringing, the best paid first
	Desk.words(st, "What she pays", Vector2(214, 156), 120, "LightTitle", 15); Desk.words(st, "in gold", Vector2(300, 158), 86, "Dim", 12, HORIZONTAL_ALIGNMENT_RIGHT); Desk.rule(st, Vector2(213, 175), 174, Color(1, 1, 1, 0.22)); var own: Array = []; var rest: Array = []; var k := 0
	for id in DB.ITEM_ORDER:
		if DB.SELL_PRICE.has(id): (own if G.count(id) + G.carried(id) > 0 else rest).append(String(id))
	own.sort_custom(func(a, b): return float(_pays(win, a)[1]) / _pays(win, a)[0] > float(_pays(win, b)[1]) / _pays(win, b)[0])
	for id in (own + rest).slice(0, 12):
		var pay := _pays(win, id); var at := Vector2(213 + (k % 2) * 88, 179 + (k / 2) * 18); var here: bool = k < own.size(); k += 1; Desk.icon(st, id, at, "%s. You have %d in stock and %d in your bag." % [String(DB.ITEMS[id][0]), G.count(id), G.carried(id)], Color.WHITE if here else Color(1, 1, 1, 0.5)); Desk.words(st, "%d for %s" % [pay[0], Coin.s(pay[1])], at + Vector2(20, 1), 62, "Light" if here else "Dim", 13)
	# ---- your bag
	Desk.words(st, "Sell from your bag", Vector2(415, 9), 180, "LightStrong", 15); var list := Control.new(); list.mouse_filter = Control.MOUSE_FILTER_PASS; y = 0.0; var rows := 0; var w1 := Desk.key_wide("Sell 10", "Small"); var bx := 178.0 - 4.0 - Desk.key_wide("Sell all", "Small") - 3.0 - w1
	for id in DB.ITEM_ORDER:
		if G.carried(id) <= 0 or not DB.SELL_PRICE.has(id): continue
		var pay := _pays(win, id); var lot: int = pay[0]; var lot_gold: int = pay[1]; var price: int = pay[2]; var have: int = G.carried(id); var n: int = (have / lot) * lot
		var r := Desk.box(list, UIKit.paper_box(UIKit.PAPER_HI, UIKit.LINE, 0, 0), Vector2(0, y), Vector2(178, 40)); y += 43.0; rows += 1; Desk.icon(r, String(id), Vector2(4, 11)); Desk.words(r, String(DB.ITEMS[id][0]), Vector2(24, 1), 100, "Strong", 14); Desk.words(r, "x%d" % have, Vector2(124, 2), 48, "Soft", 13, HORIZONTAL_ALIGNMENT_RIGHT); Desk.words(r, "%d for %s" % [lot, Coin.s(lot_gold)], Vector2(24, 18), bx - 26, "Soft", 13)
		Desk.key(r, "Sell %d" % lot, func(): G.bag_add(id, -lot); G.gain(lot_gold); Sfx.play("coin", 0.5), Vector2(bx, 18), Vector2(w1, 19), "Small", "" if have >= lot else "You need %d to sell." % lot, "You have %d. Sell %d for %s gold." % [have, lot, Coin.s(lot_gold)])
		Desk.key(r, "Sell all", func(): G.bag_add(id, -n); G.gain(price * n); Sfx.play("coin", 0.5), Vector2(-4, 18), Vector2(42, 19), "Small", "" if n >= lot * 2 else ("You need %d to sell." % lot if n < lot else "That is all you have."), "You have %d. Sell %d for %s gold." % [have, n, Coin.s(price * n)])
	for q in range(rows, 6): Desk.paint(list, Vector2(0, y), Vector2(178, 40), func(ci): ci.draw_rect(Rect2(0, 0, 178, 40), Color(0, 0, 0, 0.24)); ci.draw_rect(Rect2(0, 0, 178, 40), Color(1, 0.9, 0.7, 0.09), false, 1.0)); y += 43.0
	list.custom_minimum_size = Vector2(178, y); Desk.scroll(st, list, Vector2(414, 30), Vector2(187, 260))
	if rows == 0: var s := Desk.sheet(st, "note", Vector2(420, 112), Vector2(166, 66), "red"); Desk.text(s, "You have nothing to sell. You can only sell what you are carrying.", Vector2(10, 9), 146, "", 14, 3, HORIZONTAL_ALIGNMENT_CENTER)
static func _pays(win, id: String) -> Array:
	## What the stall gives for a thing: [how many at a time, the gold for so many, the price of one in tenths]. Materials are worth less than a gold piece each,
	## so they go by the lot: the fewest that come to whole gold (ten wood for 1, five ore for 2).
	var price := int(max(1.0, DB.SELL_PRICE[id] * (1.0 - win.fee) * (0.6 if not id.begins_with("dish") else 1.0)))      # 1.13.0: what is gathered is for making things with: it sells for little
	if price >= 10: return [1, Coin.q(price), Coin.q(price)]                # worth a gold piece or more: sold one at a time, at the nearest whole gold
	var a := 10; var b := price
	while b != 0: var c := b; b = a % b; a = c
	return [10 / a, price * (10 / a), price]

# ------------------------------------------------------------------ running soles, at Stride & Sole
static func soles(win) -> void:
	## Tobin behind his counter (1.25.0) and six pairs on six shelves, each quicker than the last, with how quick shown as a run along a track. You wear the best you have bought.
	var st := Desk.page(win, "shop_stable"); _keeper(st, DB.SHOPS["stable"], "Each pair is faster than the one above it."); var on := G.soles(); var i := _note(st); var wear: Dictionary = DB.SOLES[on - 1] if on > 0 else {}
	Desk.words(i, String(wear.name) if on > 0 else "Your own boots", Vector2(12, 4), 154, "Strong", 15)
	Desk.paint(i, Vector2(12, 26), Vector2(40, 40), func(ci): ci.draw_style_box(UIKit.sunk_box(Color("1f150e"), UIKit.NIGHT, 2, 2), Rect2(0, 0, 40, 40)); ci.draw_texture(UIKit.smooth(DB.icon(String(wear.icon) if on > 0 else "boot"), 2), Vector2(4, 4)))
	Desk.text(i, "Hold %s to run. You run %d%% faster than you walk." % [G.key_name("dash"), int(round((G.run_pace() - 1.0) * 100.0))], Vector2(60, 23), 108, "", 13, 5)
	for k in DB.SOLES.size():
		var m: Dictionary = DB.SOLES[k]; var mine: bool = k + 1 <= on; var now: bool = k + 1 == on; var r := Desk.box(st, UIKit.paper_box(Color("fddcb0") if now else UIKit.PAPER_HI, UIKit.LINE, 0, 0, UIKit.BRASS if now else Color(0, 0, 0, 0)), Vector2(200, 6 + k * 48), Vector2(401, 45)); var sp := float(m.speed)
		Desk.paint(r, Vector2(6, 4), Vector2(36, 36), func(ci): ci.draw_style_box(UIKit.sunk_box(Color("1f150e"), UIKit.NIGHT, 2, 2), Rect2(0, 0, 36, 36)); ci.draw_texture(UIKit.smooth(DB.icon(String(m.icon)), 2), Vector2(2, 2))); Desk.words(r, String(m.name), Vector2(50, 5), 126, "Strong", 15); Desk.words(r, String(m.say), Vector2(50, 23), 268, "Soft", 13)
		Desk.paint(r, Vector2(176, 7), Vector2(100, 14), func(ci): ci.draw_rect(Rect2(0, 5, 100, 4), UIKit.PAPER_LO); ci.draw_rect(Rect2(0, 5, roundf(100.0 * sp), 4), Color("4f9b57") if mine else UIKit.BRASS); for q in 5: ci.draw_rect(Rect2(q * 25 - (1 if q == 4 else 0), 3, 1, 8), UIKit.LINE); ci.draw_texture(DB.icon("boot"), Vector2(roundf(100.0 * sp) - 8.0, -1)))
		Desk.words(r, "+%d%%" % int(round(sp * 100.0)), Vector2(283, 5), 40, "Green", 15)
		if mine: Desk.words(r, "Wearing now" if now else "Yours", Vector2(322, 15), 70, "Green" if now else "Soft", 13, HORIZONTAL_ALIGNMENT_CENTER); continue
		var ok := G.can_pay({"gold": int(m.price)})
		Desk.key(r, "%s gold" % Coin.s(int(m.price)), func():
			if G.buy_soles(k + 1): Sfx.play("reward", 0.6); G.toast.emit("%s equipped. Hold %s to run." % [String(m.name), G.key_name("dash")], "house")
			else: Sfx.play("error"), Vector2(322, 11), Vector2(70, 23), "GoldButton", "" if ok else "You need %s gold." % Coin.s(int(m.price)), "Buy the %s." % String(m.name))

# ------------------------------------------------------------------ the Champions' Hall
static func arena(win) -> void:
	## Before you enter the Championship: the days until the next one with the steward, the three masters and the prizes in the hall, what it takes to play, and how
	## you have done in the cups that are the way in.
	var st := Desk.page(win, "shop_arena"); _keeper(st, DB.SHOPS["arena"], "Eight players, three matches, one champion."); var c: Dictionary = DB.TOURNEYS[3]; var days := G.tour_in(); var day := int(G.state.day); var next := day + days
	var i := _note(st); Desk.words(i, String(c.name), Vector2(12, 6), 154, "Strong", 15)
	Desk.paint(i, Vector2(12, 28), Vector2(154, 18), func(ci):                # the days up to it, one box each
		for k in DB.TOUR_EVERY:
			var d: int = next - DB.TOUR_EVERY + 1 + k; var r := Rect2(k * 15 + 2, 0, 14, 17); var it: bool = k == DB.TOUR_EVERY - 1
			ci.draw_rect(r, UIKit.INK if d == day or it else UIKit.LINE); ci.draw_rect(r.grow(-1), Color("5b3a8c") if it else (Color("fddcb0") if d == day else (UIKit.PAPER_LO if d < day else UIKit.PAPER_HI)))
			if it: ci.draw_texture(DB.icon("star"), r.position + Vector2(-1, 0))
			else: Desk.draw_words(ci, str(d), r.position + Vector2(1, 0), 12.0, 11, UIKit.INK if d >= day else UIKit.INK_SOFT, HORIZONTAL_ALIGNMENT_CENTER, d == day))
	Desk.words(i, "Tonight" if days == 0 else ("Tomorrow" if days == 1 else "In %d days" % days), Vector2(12, 50), 154, "Title", 18); Desk.words(i, ("The doors are open." if G.tour_open() else "Doors open at 5 pm. It is %s now." % G.clock_text()) if days == 0 else "Day %d. Doors open at 5 pm." % next, Vector2(12, 72), 154, "Soft", 13)
	# ---- the three to beat, and what there is to win
	for k in 3:
		var who := String(DB.TOUR_MASTERS[k]); var m: Dictionary = DB.RING_MASTERS[who]; var x := 216.0 + k * 81.0; var f := Desk.pic(st, DB.portrait(G.tour_face(who)), Vector2(x + 4, 21)); f.tooltip_text = "%s, a master of the Ring. Plays %s from %s." % [who, String(Ring.STYLE[m.style].words), G.and_list((m.from as Array).map(func(z): return String(DB.biome_info(String(z)).name)))]; f.mouse_filter = Control.MOUSE_FILTER_STOP
		Desk.words(st, String(m.short), Vector2(x + 3, 91), 66, "Strong", 13, HORIZONTAL_ALIGNMENT_CENTER); var says := String(Ring.STYLE[m.style].words); Desk.text(st, says.left(1).to_upper() + says.substr(1), Vector2(x - 1, 108), 75, "Light", 12, 3, HORIZONTAL_ALIGNMENT_CENTER)
	Desk.pic(st, Desk.tex("prize"), Vector2(515, 39)).tooltip_text = "The champion's card: a holo Mythic, marked with the day. There is only one."; (st.get_child(-1) as Control).mouse_filter = Control.MOUSE_FILTER_STOP
	for q in [[1, 472, 91], [0, 510, 77], [2, 549, 100]]:
		var k := int(q[0]); var at := Vector2(float(q[1]), float(q[2])); Desk.words(st, str(k + 1), at + Vector2(12, 7), 15, "Strong", 13, HORIZONTAL_ALIGNMENT_CENTER); Desk.words(st, Coin.s(int(c.prize[k])), at + Vector2(2, 23), 35, "Strong", 14, HORIZONTAL_ALIGNMENT_CENTER)
	# ---- what it takes
	var s := Desk.sheet(st, "note", Vector2(200, 160), Vector2(204, 137)); s.name = "Tour3"; var why := G.tour_why(3); var n: int = G.ring_deck().size(); var best := G.tour_best(3); var y := 27.0; Desk.words(s, "What you need", Vector2(12, 6), 120, "Title", 17)
	if best > 0: var ch := UIKit.chip(["", "Champion", "Finalist", "Third place"][best], "Good"); ch.tooltip_text = "Your best so far."; Desk.put(s, ch, Vector2(130, 8))
	for r in [["Top two in a Town or Masters Cup", G.tour_unlocked(3)], ["A full deck: %d of %d cards" % [n, Ring.DECK], n >= Ring.DECK], ["The buy-in: %s gold" % Coin.s(int(c.fee)), G.funds() >= Coin.q(int(c.fee))]]:
		if bool(r[1]): Desk.icon(s, "check", Vector2(11, y))
		else: Desk.paint(s, Vector2(14, y + 4), Vector2(9, 9), func(ci): ci.draw_rect(Rect2(0, 0, 9, 9), UIKit.LINE, false, 1.0))
		Desk.words(s, String(r[0]), Vector2(31, y), 164, "" if bool(r[1]) else "Soft", 14); y += 19.0
	var l := Desk.text(s, why if n >= Ring.DECK and G.tour_unlocked(3) else "", Vector2(12, 107), 112, "Warn", 12, 2); l.name = "Why"
	var b := Desk.key(s, "Enter", func(): win._enter(3), Vector2(-12, 106), Vector2(66, 24), "Primary", why, "Pays the buy-in and draws tonight's bracket: eight players, three matches."); b.name = "Enter"
	# ---- the way in
	var p := Desk.sheet(st, "note", Vector2(410, 160), Vector2(191, 137)); p.name = "Shops"; Desk.words(p, "Your cups", Vector2(12, 6), 160, "Title", 17); y = 27.0
	for k in 3:
		var bk := G.tour_best(k); Desk.pic(p, Desk.tex("cup_" + ["none", "gold", "silver", "bronze"][bk]), Vector2(12, y)); Desk.words(p, String(DB.TOURNEYS[k].name), Vector2(34, y + 1), 78, "Strong" if bk > 0 else "", 14); Desk.words(p, ["Didn't place", "Won", "Second", "Third"][bk], Vector2(112, y + 1), 67, "Green" if bk > 0 else "Soft", 13, HORIZONTAL_ALIGNMENT_RIGHT); y += 20.0
	Desk.rule(p, Vector2(12, 90), 167); Desk.text(p, "Cups are held at card shops, yours too. Put up Play Tables and announce one.", Vector2(12, 93), 168, "Soft", 13, 3)
