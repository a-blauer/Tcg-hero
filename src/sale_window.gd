class_name SaleWindow
extends GameWindow
## At the counter. A customer has brought a card up from the cases and you ring it through. This is where Charisma is used:
## you greet them (ask a new face their name; pick a regular's name from three), talk to them, and haggle. Haggling is a back and forth:
## you name a price, they take it or come part of the way up, and when their patience is gone they name a last offer that stands.
## Nobody walks out because you asked once. People you treat well grow loyal: they buy more often and pay more.

var town
var c: Dictionary
var seen := ""                  # playing together: the last state of the counter this window drew

func cover() -> String: return "red"
func _init(h, t, cust: Dictionary) -> void:
	hud = h; town = t; c = cust
	frame("At the counter", 480, 292); refresh()
	if not cust.get("remote", false): G.tip("counter", "Ask for the customer's name and chat before you name a price.")

var hold_t := 0.0
func _process(dt: float) -> void:
	if not town.selling(c): hud.close_window(false); return
	if c.get("remote", false):                                         # tell the host's game they are being served, so their patience does not run out meanwhile
		hold_t -= dt
		if hold_t <= 0.0: hold_t = 0.4; Net.sale_.rpc_id(1, "hold", int(c.cid), 0, "")
		if int(Net.till.get("cid", 0)) == int(c.cid):                  # and take in whatever has changed there: what they said, the price, their patience, their name
			var now := var_to_str(Net.till)
			if now != seen: seen = now; c.merge(Net.till.duplicate(true), true); c["remote"] = true; dirty = true
	if dirty: dirty = false; rebuild()

func _who_row(col: VBoxContainer, who: Dictionary, kind: String) -> void:
	## Who this is: their name once you know it, what kind of customer, how often they have been in, and what they think of the shop.
	var hb := UIKit.hbox(5); col.add_child(hb)
	hb.add_child(UIKit.label(G.who_name(who, kind), "Strong"))
	var n: int = int(who.get("visits", 1)); var sub := String(DB.PATRONS[kind].name).to_lower() if who.get("known", false) else ""
	hb.add_child(UIKit.label(("%s  ·  " % sub if sub != "" else "") + ("first visit" if n <= 1 else "visit %d" % n), "Soft")); hb.add_child(UIKit.spacer())
	var hs := UIKit.hbox(0); hs.tooltip_text = "Loyalty: %d of 5 hearts. Learn their name, talk to them and treat them fairly. A loyal customer comes more often and pays more." % G.hearts(who); hs.mouse_filter = Control.MOUSE_FILTER_STOP
	for i in 5: var ic := UIKit.icon_rect("heart"); ic.modulate = Color(1, 1, 1, 1.0) if i < G.hearts(who) else Color(0.35, 0.3, 0.3, 0.35); hs.add_child(ic)
	hb.add_child(hs)

func _do(what: String, n := 0, text := "") -> void:
	## Say or ask one thing. Alone, it happens here. Playing together as a joiner, it is sent to the host's game, where the customer is, and the answer comes back with the next look at the counter.
	Sfx.play("ui_click")
	if c.get("remote", false): Net.sale_.rpc_id(1, what, int(c.cid), n, text)
	else: town.counter_do(c, what, n, text); rebuild()

func _talk_row(col: VBoxContainer, who: Dictionary, kind: String) -> void:
	## One thing to say before the money: ask a stranger's name, name a regular, or pass the time of day.
	if who.is_empty(): return
	var hb := UIKit.hbox(4); col.add_child(hb)
	if not c.get("greeted", false):
		if not who.get("known", false):
			var ab := UIKit.button("Ask their name", func(): _do("name"), "Small"); ab.tooltip_text = "Next time they come in, you can greet them by name."; hb.add_child(ab); return
		hb.add_child(UIKit.label("Greet them:", "Soft"))
		for nm in c.get("names", []):
			var nb := UIKit.button(String(nm), func(): _do("greet", 0, String(nm)), "Small")
			nb.disabled = String(nm) == String(c.get("crossed", "")); nb.tooltip_text = "That's not me." if nb.disabled else "Greet them as %s." % String(nm); hb.add_child(nb)
		return
	if not c.get("chatted", false):
		var cb := UIKit.button("Chat", func(): _do("chat"), "Small"); cb.tooltip_text = "Make small talk. They will like the shop more, and tell you what they are looking for."; hb.add_child(cb)
	if int(who.get("talked", 0)) > 0 and DB.BIOME.has(String(who.get("likes", ""))):
		var ll := UIKit.label("Likes cards from %s" % String(DB.BIOME[who.likes].name), "Soft"); ll.size_flags_vertical = Control.SIZE_SHRINK_CENTER; hb.add_child(ll)

func refresh() -> void:
	if not town.selling(c): return
	var far: bool = c.get("remote", false); var said := String(c.get("said", ""))
	var behind: int = int(c.get("behind", 0)) if far else town.queue.size() - 1
	var row := UIKit.hbox(10); body.add_child(row); var goods: Array = c.get("goods", []); var kind := String(c.get("kind", "browser")); var pd: Dictionary = DB.PATRONS[kind]; var who: Dictionary = c.get("who", {})
	var col := UIKit.vbox(4); col.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	if c.has("drop") or c.has("pickup"): _repair(row, col, who, kind, behind); return      # 0.90.0
	if not c.has("card"):                                             # goods only: sleeves, binders, mats and packs have a ticket price, and nobody haggles over them
		sub_label.text = "%s wants items from the rack" % String(pd.name).to_lower()
		if not far: town.counter_ready(c)
		row.add_child(col); _who_row(col, who, kind); col.add_child(UIKit.label(said if said != "" else "Just these, please.", "", true)); _talk_row(col, who, kind)
		for g in goods: col.add_child(UIKit.kv(String(DB.GOODS_NAME[g[0]]), "%s gold" % Coin.s(int(g[1]))))
		col.add_child(UIKit.icon_label("gold", "%s gold total" % Coin.s(town.bill(c)), "Gold")); col.add_child(UIKit.spacer(0, 4))
		col.add_child(UIKit.button("Sell for %s gold" % Coin.s(town.bill(c)), func(): town.serve(c, 0, true); hud.close_window(false), "GoldButton"))
		col.add_child(UIKit.button("Not for sale", func(): town.walk_out(c, "Maybe next time."); hud.close_window()))
		col.add_child(UIKit.label("%d waiting behind them." % behind if behind > 0 else "Nobody else is waiting.", "Soft")); return
	if not far: town.counter_ready(c)                                 # a joiner is sent all this by the host's game
	elif not c.has("limit"): row.add_child(UIKit.label("One moment...", "Soft")); return
	var cv := CardView.new(); cv.show_card(c.card); row.add_child(cv); row.add_child(col)
	var sp = DB.species[c.card.sp]; var worth: int = G.card_value(c.card); var price := int(c.price); var extra: int = G.goods_total(goods) + int(c.get("also_gold", 0))
	sub_label.text = "%s wants %s" % [String(pd.name).to_lower(), String(pd.wants)]
	_who_row(col, who, kind)
	col.add_child(UIKit.label(said if said != "" else (DB.ASK_HAPPY if c.get("exact", false) else "I'll take the %s, please." % (G.inst_name(c.card) if c.card.has("spell") else String(sp.name))), "", true))
	_talk_row(col, who, kind)
	var orow := UIKit.hbox(6); col.add_child(orow); orow.add_child(UIKit.icon_label("gold", ("Agreed: %s gold" if c.get("deal", false) else ("Final offer: %s gold" if c.get("settled", false) else "Offers %s gold")) % Coin.s(price), "Gold")); orow.add_child(UIKit.spacer())
	var mood := G.haggle_mood(c); var mc := UIKit.chip("They look %s" % mood, {"keen": "Good", "interested": "", "lukewarm": "Warn"}[mood]); mc.tooltip_text = "How much more they might pay. Keen: a lot more. Interested: a bit more. Lukewarm: very little."; mc.mouse_filter = Control.MOUSE_FILTER_STOP; orow.add_child(mc)
	var info := "The card is worth %s." % Coin.s(worth)
	if (G.perk("read_room") > 0.0 or (far and (c.get("perks", [false]) as Array)[0])) and not c.get("settled", false): var rg := G.haggle_range(c); info += " They would probably pay %s to %s." % [Coin.s(int(rg[0])), Coin.s(int(rg[1]))]
	elif c.get("exact", false): info += " It is exactly what they wanted."
	col.add_child(UIKit.label(info, "Soft", true))
	if int(c.get("also_gold", 0)) > 0: col.add_child(UIKit.label("Also buying: %s, %s gold." % [String(c.get("also_words", "")), Coin.s(int(c.also_gold))], "Green", true))
	if not goods.is_empty(): col.add_child(UIKit.label("Also from the rack: %s, %s gold." % [G.goods_words(goods), Coin.s(G.goods_total(goods))], "Green", true))
	col.add_child(UIKit.button("Sell for %s gold" % Coin.s((price + extra)), func(): town.serve(c, int(c.price), true); hud.close_window(false), "GoldButton"))
	# ---- haggling: three sizes of ask, and how much patience they have left for it
	var hrow := UIKit.hbox(4); col.add_child(hrow); var done: bool = c.get("settled", false)
	var pl := UIKit.label("Ask for", "Soft"); pl.size_flags_vertical = Control.SIZE_SHRINK_CENTER; hrow.add_child(pl)
	for step in [[0.08, "A small increase. Safe."], [0.16, "A fair increase."], [0.30, "A big increase. If it is much more than they would pay, they lose patience fast."]]:
		var ask: int = maxi(price + 10 * (1 + [0.08, 0.16, 0.30].find(step[0])), Coin.q(float(price) * (1.0 + float(step[0]))))      # whole gold: each ask is at least one piece above the last
		var hb := UIKit.button(Coin.s(ask), func(): _do("ask", ask)); hb.disabled = done; hb.tooltip_text = String(step[1]) + " Ask %s gold for the card." % Coin.s(ask); hb.custom_minimum_size.x = 44; hrow.add_child(hb)
	hrow.add_child(UIKit.spacer()); var pips := UIKit.pips(maxi(0, int(c.pat)), int(c.pat0), "Their patience: how many more times you can raise the price before they make a final offer."); pips.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var pt := UIKit.label("patience", "Soft"); pt.size_flags_vertical = Control.SIZE_SHRINK_CENTER; hrow.add_child(pt); hrow.add_child(pips)
	var last := UIKit.hbox(6); col.add_child(last)
	last.add_child(UIKit.button("Not for sale", func(): town.walk_out(c, "Maybe next time."); hud.close_window(), "Small")); last.add_child(UIKit.spacer())
	var wl := UIKit.label("%d waiting behind them." % behind if behind > 0 else "Nobody else is waiting.", "Soft"); wl.size_flags_vertical = Control.SIZE_SHRINK_CENTER; last.add_child(wl)

func _repair(row: HBoxContainer, col: VBoxContainer, who: Dictionary, kind: String, behind: int) -> void:
	## 0.90.0: a card left for repair, or the fee for one. No haggling: the fee was agreed when the card was left.
	var o: Dictionary = G.repair_by(int(c.pickup)) if c.has("pickup") else {}
	if c.has("pickup") and o.is_empty(): return
	var card: Dictionary = c.drop.card if c.has("drop") else o.card
	var cv := CardView.new(); cv.show_card(card); row.add_child(cv); row.add_child(col)
	if card.get("worn", false):                                       # worn: dull, creased and dog-eared, so it reads as worn at a glance
		var wo := Control.new(); wo.set_anchors_preset(Control.PRESET_FULL_RECT); wo.mouse_filter = Control.MOUSE_FILTER_IGNORE; cv.add_child(wo); wo.draw.connect(_wear.bind(wo, card))
	_who_row(col, who, kind)
	if c.has("drop"):
		sub_label.text = "repair drop-off"
		col.add_child(UIKit.label("Could you restore this for me?", "", true))
		col.add_child(UIKit.kv("Fee", "%s gold on pickup" % Coin.s(int(c.drop.fee))))
		col.add_child(UIKit.kv("Due", "day %d" % int(c.drop.due)))
		col.add_child(UIKit.spacer(0, 4))
		col.add_child(UIKit.button("Accept it", func(): town.serve(c, 0, true); hud.close_window(false), "GoldButton"))
		col.add_child(UIKit.button("Not now", func(): town.walk_out(c, "Maybe another time, then."); hud.close_window(), "Small"))
	else:
		var g := clampi(int(o.get("grade", 1)), 0, 2); var late := G.repair_late(o)
		sub_label.text = "repair pickup"
		col.add_child(UIKit.label(["It's fixed. Thanks.", "Looks great. Thanks!", "Like new! Thank you!"][g] if late == 0 else "It's fixed, but it took a while.", "", true))
		col.add_child(UIKit.kv("Fee agreed", "%s gold" % Coin.s(int(o.fee))))
		col.add_child(UIKit.kv("Work", ["Rough  -20%", "Good", "Mint  +25%"][g], "Warn" if g == 0 else ("Green" if g == 2 else "")))
		if late > 0: col.add_child(UIKit.kv("Late", "%d day%s  -%d%%" % [late, "" if late == 1 else "s", int(round(100.0 * minf(1.0 - G.REPAIR_FLOOR, G.REPAIR_LATE * late)))], "Warn"))
		col.add_child(UIKit.spacer(0, 4))
		col.add_child(UIKit.button("Take %s gold" % Coin.s(G.repair_fee(o)), func(): town.serve(c, 0, true); hud.close_window(false), "GoldButton"))
	col.add_child(UIKit.spacer())
	col.add_child(UIKit.label("%d waiting behind them." % behind if behind > 0 else "Nobody else is waiting.", "Soft"))

static func _wear(ci: CanvasItem, card: Dictionary) -> void: CardMake.wear(ci, card, float(CardView.W), float(CardView.H))      # 0.92.0: drawn with the other marks of a card's making
