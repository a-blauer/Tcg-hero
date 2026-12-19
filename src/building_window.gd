class_name BuildingWindow
extends GameWindow
## What you see when you use one of your own fixtures. The same page for every one of them: on the left what it is, who works it
## and how good it is; on the right what it is doing and what you can do with it; along the bottom, the tools for arranging it.

var b := {}
var d := {}
var result: CardView
var result_t := 0.0
var rumour := ""
var temper_w := ""

var shop := ""            # set when this is one of the city's shops, not a fixture of your own

func _init(h, building: Dictionary) -> void:
	watch_sales = true                                              # 0.88.0: the bin, the counter and the shop pages show what sells
	hud = h; b = building
	if b.has("shop"): shop = String(b.shop); d = DB.SHOPS[shop]; frame(d.name, 604, 332); rebuild(); return
	d = DB.BUILDINGS[b.type]
	frame(d.name, 604, 0 if d.kind in ["home", "store", "decor", "train", "road"] else 332); rebuild()      # a fixture with nothing to work is only as tall as what there is to say about it

func _exit_tree() -> void:
	if hud and hud.world and hud.world.town: hud.world.town.boost_uid = 0

func _process(dt: float) -> void:
	super._process(dt)
	if result != null and is_instance_valid(result):
		result_t -= dt
		if result_t <= 0.0: result.queue_free(); result = null

func worked() -> bool: return d.kind in ["prod", "press", "recipe", "seal", "restore", "mail", "paper", "ink", "cut"]      # a station someone has to be posted to

func makes() -> Array:
	## What this station uses and what it makes, as [uses, makes].
	match String(d.kind):
		"prod":
			var uses := {}
			if d.has("in"): uses = d["in"]
			elif d.has("in_any"):
				uses = d.in_any[0]
				for o in d.in_any:
					if G.can_pay(o): uses = o; break
			return [uses, d.out]
		"recipe":
			var rc: Dictionary = d.recipes[clampi(int(b.get("recipe", 0)), 0, d.recipes.size() - 1)]; return [rc["in"], rc.out]
		"paper": return [G.paper_use(b), {"paper": 1}]
		"ink":
			var pg := G.mill_pick(b)
			if pg != "": return [{pg: 1}, {String(DB.PIGMENT[pg][0]): G.ink_yield(pg, b)}]
	return [{}, {}]

func blocked() -> String:
	## Why nothing is coming out, in plain words, or "" if all is well.
	var r := makes(); var cap := G.item_cap()
	if d.kind == "restore":
		if G.to_restore().is_empty(): return "Nothing to restore. Customers leave worn cards at the counter."      # 0.90.0
		return "" if G.can_pay(G.restore_cost()) else "Needs 1 gel and 1 paper for each card."
	if d.kind == "mail":
		if not G.repairs_ready().is_empty(): return ""                    # 0.90.0: restored repairs to mail back
		for o in G.mail_orders():
			if G.mail_match(o, true).size() >= int(o.n): return ""
		return "No order can be filled with spare duplicates. Fill the others yourself below."
	if d.kind == "seal":
		return G.pack_need_words(true)
	if d.kind == "press":
		if G.line_at(0).is_empty(): return "No proofs waiting. Imbue paper with essence below."
		return "" if not G.next_proof(b).is_empty() else "The next proof needs more %s ink. Grind some at the Ink Mill." % " and ".join(G.short_ink(b))
	if d.kind == "cut": return "" if not G.line_at(1).is_empty() else "No printed sheets waiting to be cut."
	if d.kind == "ink" and G.mill_pick(b) == "": return "No pigment to grind. Get it from blue and orange flowers, berries and burnt stumps in the zones."
	for k in r[1]:
		if G.count(k) >= cap: return "Storage full (%d of %d %s). Build Stock Shelves." % [G.count(k), cap, String(DB.ITEMS[k][0]).to_lower()]
	for k in r[0]:
		if G.count(k) < int(r[0][k]): return "Needs %d %s. You have %d." % [r[0][k], String(DB.ITEMS[k][0]).to_lower(), G.count(k)]
	return ""

func refresh() -> void:
	if shop != "": _shop_page(); return
	if not G.state.buildings.has(b): hud.close_window(); return
	var lvl_able: bool = worked() or d.kind in ["stall", "rack", "appraise", "auction", "cellar", "bin", "snacks", "decks", "tradein", "preorder", "vending"]
	title_label.text = d.name; sub_label.text = (G.model_name(b) + "  ·  " if lvl_able and (DB.MODELS.has(b.type) or int(b.lvl) > 1) else "") + ("Shop floor" if DB.side_of(b.type) == "front" else ("Back room" if DB.side_of(b.type) == "back" else "Decor"))
	if b.type == "town_hall": title_label.text = "Shop"; sub_label.text = ""; ShopNav.sync(title_label.get_parent(), _hall_name()); _hall(body); return      # 0.77.0: the shop's own pages, the full width of the window, under the tabs every shop screen shares
	if false: sub_label.text = ""      # (the counter itself is only a checkout: this was where the shop is run from, on a key of its own
	if d.kind == "stall": _case(); _arrange(); return
	if worked(): _station_page(); _arrange(); return
	var cols := columns([196, 0]); var left: VBoxContainer = cols[0]; var right: VBoxContainer = cols[1]
	# ---------------------------------------------------------------- what it is: its picture and a line about it, on a dark plate down the side
	var plate := _side(left)
	plate.add_child(UIKit.well(DB.fixture_tex(b.type, int(b.get("rot", 0)), int(b.get("lvl", 1))), Vector2(178, 58 if b.type == "town_hall" else 70), DB.TINTS[int(b.get("tint", 0)) % DB.TINTS.size()][1]))
	plate.add_child(UIKit.note("The shop." if b.type == "town_hall" else d.desc, "Dim"))
	if d.has("appeal") and int(d.appeal) > 0 and not Decor.is_decor(String(b.type)):      # 0.90.0: a decoration says what it adds where it stands, on the right
		var ap := UIKit.hbox(4); ap.add_child(UIKit.label("Shop appeal", "CaptionLight")); ap.add_child(UIKit.spacer()); ap.add_child(UIKit.chip("+%d" % int(d.appeal), "Good")); ap.tooltip_text = "Appeal brings in more customers, raises what they pay, and lets you hire more staff."; ap.mouse_filter = Control.MOUSE_FILTER_STOP; plate.add_child(ap)
	if b.type == "town_hall": _hall_side(plate)
	if lvl_able: _equipment(left)
	# ---------------------------------------------------------------- what it is doing
	match d.kind:
		"hall": _hall(right)
		"orders": _hall_orders(right)
		"press": _press(right)
		"ink": _ink(right)
		"cut": _cut(right)
		"paper": _paper(right)
		"stall": _stall(right)
		"seal": _seal(right)
		"sets": _sets(right)
		"window": _pick(right, "win", "F", G.window_cap(), "In the window: %d of %d", "Cards here add %d appeal. Rarer cards add more. They are not for sale while shown. Cards marked F are in the window." % int(G.window_pull()))
		"cellar": _pick(right, "cellar", "C", G.cellar_cap(), "Stored: %d of %d", "Each night adds 2% to a stored card's value, up to 50%. The card keeps the gain when you take it out. Cards marked C are in the cellar.")
		"appraise": _appraise(right)
		"restore": _restore(right)
		"mail": _mail(right)
		"auction": _auction(right)
		"rack": _rack(right)
		"bin": _bin(right)
		"snacks": _snacks(right)
		"decks": _decks(right)
		"tradein": _tradein(right)
		"preorder": _hall_orders(right); right.add_child(UIKit.note("Orders pay %d%% more and wait two days longer." % int(round((float(DB.PREORDER_PAY) - 1.0) * 100.0))))
		"vending": _vending(right)
		"forge": _forge(right)
		"craft": _craft(right)
		"study": _study(right)
		"bounty": _bounty(right)
		"museum": _museum(right)
		"gear": _gear(right)
		"finish": _finish(right, String(d.finish))
		"grade": _grade(right)
		"master": _master(right)
		"tavern": _tavern(right)
		"recipe": _recipe(right)
		"home": right.add_child(UIKit.note("Room for %d staff in all." % G.pop_cap(), ""))
		"store": right.add_child(UIKit.note("Holds up to %d of each material." % G.item_cap(), ""))
		"train":
			right.add_child(UIKit.note("Practice dashing, parrying or a new weapon. It cannot be beaten.", ""))
			right.add_child(UIKit.button("Start sparring", func(): hud.close_window(); hud.world.spawn_spar(hud.world.town.nodes[int(b.uid)].position + Vector2(0, 26)), "GoldButton"))
			right.add_child(UIKit.button("Stop sparring", func():
				for c in hud.world.creatures:
					if is_instance_valid(c) and c.spar: hud.world.creatures.erase(c); c.queue_free()
				hud.close_window()))
		"decor": _decor_page(right)
	for ch in right.get_children():                                    # a button on its own line is as wide as its words, not as wide as the page
		if ch is Button: ch.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	_arrange()

func _decor_page(r: VBoxContainer) -> void:
	## 0.90.0: a decoration: what it adds to the shop's appeal where it stands, the set it belongs to, and the shop's appeal.
	var info := G.appeal_info(); var pts: float = float(info.pieces.get(int(b.uid), 0.0)); var cd: Dictionary = Decor.CATALOG.get(String(b.type), {})
	r.add_child(BuildWindow.appeal_meter(false))
	var where := Decor.room_of(String(b.type), int(b.tx), int(b.ty), int(DB.fix(String(b.type), int(b.get("rot", 0))).tw), int(DB.fix(String(b.type), int(b.get("rot", 0))).th))
	r.add_child(UIKit.section("This piece", UIKit.chip("+%s appeal" % (str(int(round(pts))) if pts >= 1.0 or pts == 0.0 else "%.1f" % pts), "Good" if pts > 0.0 else "")))
	var why: String = {"street": "Near the shop front: counts a quarter more.", "front": "On the shop floor.", "back": "Out of customers' sight: counts for less."}[where]
	if G.count_of(String(b.type)) > 1: why += " Copies count for less each."
	r.add_child(UIKit.note(why))
	var th := String(cd.get("theme", ""))
	if th != "":
		var n: int = int(info.sets.get(th, 0)); var nx := Decor.next_tier(n, th)
		r.add_child(UIKit.section(String(Decor.THEMES[th][0]), UIKit.label("%d of %d on the floor" % [n, Decor.set_size(th)], "Soft")))
		r.add_child(UIKit.note(("Set bonus +%d. " % int(Decor.set_bonus(n, th)) if Decor.set_bonus(n, th) > 0.0 else "") + ("%d different pieces: +%d." % [int(nx[0]), int(nx[1])] if not nx.is_empty() else "Full set bonus.")))

func _side(left: VBoxContainer) -> VBoxContainer:
	## The dark plate down the left of a page: what this thing is. Returns the box to fill.
	var pc := PanelContainer.new(); pc.theme_type_variation = "Hero"; left.add_child(pc); var v := UIKit.vbox(4); pc.add_child(v); return v

func _arrange() -> void:
	# ---------------------------------------------------------------- arranging it: the same tools, in the same place, in every window
	var f := footer()
	var hall: bool = b.type == "town_hall"                             # in the shop menu these two say what they move: the counter is the only fixture with no window of its own
	var mb := UIKit.button("Move the counter" if hall else "Move", func(): hud.close_window(); hud.world.town.start_move(b), "Small"); mb.disabled = hall and not hud.world.in_shop(); f.add_child(mb)
	if hud.world.town.can_turn(b.type):
		var tb := UIKit.button("Turn the counter" if hall else "Turn", func():
			if not hud.world.town.turn(b): G.toast.emit("Not enough room to turn it here.", "house")
			, "Small")
		tb.tooltip_text = "Rotates it 90 degrees in place. %s now." % DB.FACE_NAME[posmod(int(b.get("rot", 0)), 4)]; tb.disabled = hall and not hud.world.in_shop(); f.add_child(tb)
	if worked(): f.add_child(UIKit.button("Switch off" if b.get("on", true) else "Switch on", func(): b.on = not b.get("on", true); G.changed.emit(), "Small"))
	if not b.type in ["town_hall", "mailbox"]:
		var rm := UIKit.button("Remove", func(): hud.world.town.demolish(b); hud.close_window(), "Small"); rm.tooltip_text = "Removes it and refunds half its cost"; f.add_child(rm)
	f.add_child(UIKit.spacer())
	# 0.90.0: the paint is one swatch that turns to the next colour each time it is pressed, not six in a row
	var ti0: int = int(b.get("tint", 0)) % DB.TINTS.size(); var tc0: Color = DB.TINTS[ti0][1]
	var sw := UIKit.swatch(Color("d8c49c") * tc0 if ti0 > 0 else Color("d8c49c"), false, func(): b.tint = (int(b.get("tint", 0)) + 1) % DB.TINTS.size(); hud.world.town.restyle(b); Sfx.play("ui_click"); G.changed.emit())
	sw.tooltip_text = "Paint: %s. Click for the next." % DB.TINTS[ti0][0]; sw.size_flags_vertical = Control.SIZE_SHRINK_CENTER; sw.custom_minimum_size = Vector2(16, 16)
	var pl := UIKit.label("Paint", "Soft"); pl.size_flags_vertical = Control.SIZE_SHRINK_CENTER; f.add_child(pl); f.add_child(sw)

# ------------------------------------------------------------------ the shops of the city
static func keeper_face(sh: Dictionary, _px := 4) -> TextureRect:
	## The shopkeeper's portrait: head and shoulders, at its own size.
	var t := TextureRect.new(); t.texture = DB.portrait(String(sh.actor)); t.custom_minimum_size = Vector2(64, 64); t.stretch_mode = TextureRect.STRETCH_KEEP_CENTERED
	t.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST; Looks.vary(t, String(sh.actor), float(sh.hue) if float(sh.hue) > 0.0 else -1.0); t.mouse_filter = Control.MOUSE_FILTER_IGNORE; t.size_flags_horizontal = Control.SIZE_SHRINK_CENTER; return t

func _shop_page() -> void:
	## A shop on the square: on the left whose it is and what they say, on the right what they do for you.
	title_label.text = d.name; sub_label.text = String(d.what).to_lower()
	var cols := columns([150, 0]); var left: VBoxContainer = cols[0]; var right: VBoxContainer = cols[1]
	var side := _side(left); var plate := PanelContainer.new(); plate.theme_type_variation = "Well"; plate.add_child(keeper_face(d)); side.add_child(plate)
	side.add_child(UIKit.label(String(d.keeper), "LightStrong")); side.add_child(UIKit.note("\"%s\"" % String(d.hello), "Dim"))
	match shop:
		"smith": _forge(right)
		"outfit": _gear(right)
		"guild": right.add_child(UIKit.section("Notices")); _bounty(right)
		"tavern": _regulars(right, left)
		"rival": _rival(right)
		"stable": _stable(right)
		"apoth", "bakery": _counter(right)
	left.add_child(UIKit.spacer(0, 2))

func _counter(r: VBoxContainer) -> void:
	## A plain shop counter: a few things, a price each, so many a day.
	r.add_child(UIKit.section("For sale today"))
	for g in DB.COUNTER_GOODS[shop]:
		var id := String(g[0]); var price := int(g[1]); var left_n := G.counter_left(shop, id); var room: int = G.bag_room(id)      # what you buy over a counter goes in your bag
		var cd := UIKit.card(0); var row := UIKit.hbox(6); cd[1].add_child(row); row.add_child(UIKit.icon_rect(id))
		var v := UIKit.vbox(0); v.size_flags_horizontal = Control.SIZE_EXPAND_FILL; row.add_child(v)
		v.add_child(UIKit.label("%s, %s gold each" % [String(DB.ITEMS[id][0]), Coin.s(price)])); v.add_child(UIKit.label("%d left today.  You carry %d." % [left_n, G.carried(id)], "Soft"))
		for n in [1, 5]:
			var bt := UIKit.button("Buy %d" % n, func(): Sfx.play("coin", 0.6) if G.counter_buy(shop, id, n) else Sfx.play("error"), "GoldButton" if n == 1 else "")
			bt.disabled = left_n < n or G.funds() < Coin.q(price) * n or room < n; bt.size_flags_vertical = Control.SIZE_SHRINK_CENTER
			bt.tooltip_text = "Sold out until tomorrow." if left_n < n else ("Your bag is full of these." if room < n else "%s gold. It goes in your bag." % Coin.s((price * n))); row.add_child(bt)
		r.add_child(cd[0])
	r.add_child(UIKit.note("Restocked every morning. %s" % ("You can brew your own at an Alchemy Bench in your back room." if shop == "apoth" else "You can cook your own at a Staff Kitchen in your back room.")))

var tav_tab := "Cards for sale"      # 0.88.0: the bar sells cards only; the regulars are at the tables
func _spell_shop(r: VBoxContainer) -> void:
	## Spell and utility cards, cheapest first: what each does, how many you own, and what one more costs.
	r.add_child(UIKit.note("Ten cards today. New ones each morning."))
	var list := UIKit.vbox(2)
	for id in G.tavern_spells():
		var sd: Dictionary = Ring.SPELLS[id]; var row := UIKit.hbox(4); var price: int = G.spell_price(id)
		var ic := TextureRect.new(); ic.texture = DB.icon(String(Ring.SPELL_ICON[id])); ic.custom_minimum_size = Vector2(16, 16); ic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED; row.add_child(ic)
		var col := UIKit.vbox(0); col.size_flags_horizontal = Control.SIZE_EXPAND_FILL; row.add_child(col)
		var hd := UIKit.hbox(6); col.add_child(hd); var nm := UIKit.label("%s  (%d spirit)" % [String(sd.name), int(sd.cost)]); nm.add_theme_color_override("font_color", SpellFace.col_of(id).darkened(0.25)); hd.add_child(nm)
		hd.add_child(UIKit.label("%s %s" % [String(DB.RARITY[Ring.rarity_of(id)]), SpellFace.kind_words(id).to_lower()], "Caption"))
		hd.add_child(UIKit.label("you own %d" % G.spell_count(id), "Caption"))
		col.add_child(UIKit.note(String(sd.text)))
		row.add_child(UIKit.cost_row({"gold": price}, true))
		var bb := UIKit.button("Buy", func():
			if G.buy_spell(id): Sfx.play("reward", 0.5)
			else: Sfx.play("error"), "GoldButton")
		bb.disabled = not G.can_pay({"gold": price}); bb.custom_minimum_size.x = 46; bb.size_flags_vertical = Control.SIZE_SHRINK_CENTER; bb.tooltip_text = ("You need %s gold." % Coin.s(price)) if bb.disabled else "Buy one %s." % String(sd.name); row.add_child(bb)
		list.add_child(row)
	r.add_child(UIKit.fill(UIKit.scroll(list, Vector2(300, 190))))

func _regulars(r: VBoxContainer, left: VBoxContainer) -> void:
	## The bar: cards for the Ring over the counter, and a round of drinks for anyone who knows where things are hidden. 0.88.0: the games
	## themselves are at the tables: walk up to whoever is sitting there.
	r.add_child(UIKit.section("Cards for sale")); _spell_shop(r)
	var cost := 30 + 10 * int(G.state.hall_level)
	left.add_child(UIKit.section("Gossip"))
	var bb := UIKit.button("Buy a round: %s" % Coin.s(cost), func(): if G.pay({"gold": cost}): rumour = G.rumour(hud.world); Sfx.play("coin"); rebuild(), "Small"); bb.disabled = G.funds() < Coin.q(cost); bb.tooltip_text = "Travelers will tell you where caves, ruins and dens are."; left.add_child(bb)
	if rumour != "": left.add_child(UIKit.note(rumour, "Green"))

func _station_page() -> void:
	## A station someone works: at the head, the machine, what it turns into what, how it stands and the one thing to do here;
	## under that, on the left who works it and what it is fitted with, and on the right whatever is particular to this station.
	if String(d.kind) == "press": _press_page(); return             # the Card Press is laid out around its own two jobs
	_hero()
	var cols := columns([188, 0]); var left: VBoxContainer = cols[0]; var right: VBoxContainer = cols[1]
	_crew(left); _equipment(left)
	match String(d.kind):
		"press": _press(right)
		"ink": _ink(right)
		"cut": _cut(right)
		"paper": _paper(right)
		"seal": _seal(right)
		"restore": _restore(right)
		"mail": _mail(right)
		"recipe": _recipe(right)
		_: _prod(right)
	for ch in right.get_children():
		if ch is Button: ch.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN

func _state() -> Array:
	## How the station stands, as [words, kind]: at work, held up, or off.
	var secs := float(d.get("rate", 30.0)) * float(DB.PACE.station) / maxf(0.01, G.lvl_speed(b) * G.knack_speed(b) * G.mood())
	if not b.get("on", true): return ["Switched off.", "off"]
	if G.on_line(b):                                                    # 0.88.0: worked by whoever on Card Production has work for it
		var wk = G.worker_of(b)
		if G.line_hands().is_empty(): return ["Nobody is on Card Production. Work it by hand.", "warn"]
		if wk == null: return [blocked(), "warn"] if blocked() != "" else ["Card Production staff come when there is work here.", "off"]
		if not G.fed(wk): return ["%s has not eaten today: half speed. Put a meal in stock." % String(wk.name), "warn"]
		return ["%s is %s." % [String(wk.name), G.line_doing(wk)], "good"]
	if not G.staffed.has(int(b.uid)): return ["No worker assigned. Nothing is being made.", "warn"]
	if blocked() != "": return [blocked(), "warn"]
	if not G.fed_at(b): return ["%s has not eaten today: half speed. Put a meal in stock." % String(G.hand_at(str(int(b.uid))).name), "warn"]
	return ["Working. One batch about every %d seconds." % int(round(secs)), "good"]

func _flow() -> Array:
	## What goes in and what comes out, as [ins, outs], each a list of [icon, figure, caption, short of it?, tooltip].
	var mk := makes(); var ins := []; var outs := []
	match String(d.kind):
		"press":
			ins = [["blank_card", "%d" % G.line_at(0).size(), "proofs waiting", false, "Imbued sheets waiting to be printed."]]
			outs = [["paper", "%d" % G.line_at(1).size(), "printed", false, "Printed sheets waiting at the Cutting Table."]]
		"cut":
			ins = [["paper", "%d" % G.line_at(1).size(), "printed sheets", false, "Printed sheets waiting to be cut."]]
			outs = [["deck", "%d" % int(G.state.stats.get("made", 0)), "cards made", false, "Cards finished so far."]]
		"seal":
			var ph := G.pack_have(true)
			ins = [["deck", "%d + %d" % [G.PACK_COMMONS, G.PACK_RARES], "Commons + Rare", int(ph[0]) < G.PACK_COMMONS or int(ph[1]) < G.PACK_RARES, "A pack is %d spare Commons and %d spare Rare. You have %d Commons and %d Rares to spare." % [G.PACK_COMMONS, G.PACK_RARES, int(ph[0]), int(ph[1])]]]; outs = [["booster", "1", "booster pack", false, "%d waiting to sell." % G.boosters().size()]]
		"restore":
			var rc := G.restore_cost()
			for k in rc: ins.append([k, Coin.s(rc[k]) if k == "gold" else "%d" % int(rc[k]), String(DB.ITEMS[k][0]).to_lower(), G.count(k) < int(rc[k]), "You have %d." % G.count(k)])
			ins.append(["blank_card", "1", "worn card", G.to_restore().is_empty(), "%d waiting." % G.to_restore().size()]); outs = [["deck", "1", "card, as new", false, "%d restored so far." % int(G.state.stats.get("restored", 0))]]
		"mail":
			ins = [["deck", "%d" % G.mail_orders().size(), "orders open", false, "Orders that arrived by blimp."]]; outs = [["gold", "%d" % int(G.state.stats.get("mail", 0)), "sent so far", false, "Orders pay 40% more than the cards are worth."]]
		_:
			for k in mk[0]: ins.append([k, "%d" % int(mk[0][k]), String(DB.ITEMS[k][0]).to_lower(), G.count(k) < int(mk[0][k]), "You have %d." % G.count(k)])
			for k in mk[1]: outs.append([k, "%d" % int(mk[1][k]), String(DB.ITEMS[k][0]).to_lower(), false, "What staff make a batch. By hand, good and great work make more.\nYou have %d of %d." % [G.count(k), G.item_cap()]])
			if String(d.kind) == "ink" and ins.is_empty(): ins = [["woad", "0", "pigment", true, "No pigment to grind. Get it from flowers, berries and burnt stumps in the zones."]]; outs = [["ink", "", "ink", false, "Each pigment makes one color of ink."]]
	return [ins, outs]

func _action() -> Array:
	## The one thing you do here yourself, as [label, what it does, can it be done, tooltip, small print], or [] if there is nothing.
	var mk := makes()
	match String(d.kind):
		"press": return ["Print a run by hand", func(): _open_job(print_job()), not G.next_proof(b).is_empty(), "Run the press yourself. Ink the plate, lay the sheet and pull the lever. Prints up to %d proofs at better quality than staff do." % DB.RUN, "up to %d proofs, one grade better" % DB.RUN]
		"cut": return ["Cut a run by hand", func(): _open_job(cut_job()), not G.line_at(1).is_empty(), "Cut the sheets yourself. Cuts up to %d sheets at better quality than staff do." % DB.RUN, "up to %d sheets, one grade better" % DB.RUN]
		"ink":
			var pg := G.mill_pick(b)
			return ["Grind by hand", func(): _open_job(ink_job(pg)), pg != "", "Grind it yourself to get more ink from the same pigment, at better quality. Grinds %s.%s" % [String(DB.ITEMS[pg][0]).to_lower() if pg != "" else "any pigment you have", ("\nBy hand: " + Jobs.by_hand(ink_job(pg)) + ", by how well you work.") if pg != "" else ""], Jobs.by_hand(ink_job(pg)) if pg != "" else "more ink, better quality"]
		"seal": return ["Seal a pack by hand", func(): _seal_by_hand(), G.spare_for_packs().size() >= DB.PACK_SIZE, "Seal the pack yourself. A good seal adds up to 20% to its price.", "a good seal sells for more"]
		"prod", "recipe", "paper":
			if (mk[0] as Dictionary).is_empty(): return []
			var hj := Jobs.hand(b, mk); var bh := Jobs.by_hand(hj)
			return ["Work by hand", func(): _by_hand(mk), G.can_pay(mk[0]), "Work it yourself, piece after piece, until you stop. Each piece uses %s from the shop's stock.%s" % [G.cost_words(hj.uses), ("\nWhat a piece makes depends on how well you work: " + bh + ". Staff make " + Jobs.words(mk[1]) + " a batch.") if bh != "" else " The better you do, the more you make."], ("By hand: " + bh) if bh != "" else "good work makes more"]
	return []

func _hero() -> void:
	var hp := UIKit.hero(10); body.add_child(hp[0]); var row: HBoxContainer = hp[1]
	var pic := UIKit.well(DB.fixture_tex(b.type, int(b.get("rot", 0)), int(b.get("lvl", 1))), Vector2(88, 70), DB.TINTS[int(b.get("tint", 0)) % DB.TINTS.size()][1]); pic.tooltip_text = String(d.desc); pic.mouse_filter = Control.MOUSE_FILTER_STOP; row.add_child(pic)
	var rightv := UIKit.vbox(3); rightv.size_flags_horizontal = Control.SIZE_EXPAND_FILL; rightv.alignment = BoxContainer.ALIGNMENT_CENTER; row.add_child(rightv)
	hp[0].tooltip_text = String(d.desc)      # 0.90.0: what the station is for is its tooltip; the plate shows what goes in, what comes out and how it stands
	row = UIKit.hbox(10); rightv.add_child(row)
	var mid := UIKit.vbox(4); mid.size_flags_horizontal = Control.SIZE_EXPAND_FILL; mid.alignment = BoxContainer.ALIGNMENT_CENTER; row.add_child(mid)
	var fl := _flow(); var line := UIKit.hbox(8); mid.add_child(line); var lean: bool = (fl[0] as Array).size() + (fl[1] as Array).size() > 3      # a long recipe drops the small print to fit
	for t in fl[0]: line.add_child(UIKit.tile(String(t[0]), String(t[1]), "" if lean else String(t[2]), bool(t[3]), (String(t[2]).capitalize() + ". " if lean else "") + String(t[4])))
	if not (fl[0] as Array).is_empty() and not (fl[1] as Array).is_empty(): line.add_child(UIKit.arrow())
	for t in fl[1]: line.add_child(UIKit.tile(String(t[0]), String(t[1]), "" if lean else String(t[2]), bool(t[3]), (String(t[2]).capitalize() + ". " if lean else "") + String(t[4])))
	line.add_child(UIKit.spacer())                                       # and, at the end of the line, how far along the next batch is
	var pv := UIKit.vbox(0); pv.alignment = BoxContainer.ALIGNMENT_CENTER; pv.tooltip_text = "Progress of the next batch while a worker is assigned."; pv.mouse_filter = Control.MOUSE_FILTER_STOP; line.add_child(pv)
	var pl := UIKit.label("", "CaptionLight"); pl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT; pv.add_child(pl)
	var bar := UIKit.meter(84, 8); pv.add_child(bar)
	live.append(func(): var pr := clampf(float(b.get("prog", 0.0)), 0.0, 1.0); bar.value = pr; pl.text = "Next batch %d%%" % int(pr * 100.0))
	var st := _state(); mid.add_child(UIKit.status(String(st[0]), String(st[1])))
	var act := _action()
	if act.is_empty(): return
	var side := UIKit.vbox(3); side.alignment = BoxContainer.ALIGNMENT_CENTER; side.custom_minimum_size.x = 128; row.add_child(side)
	var go := UIKit.button(String(act[0]), act[1], "Primary"); go.disabled = not bool(act[2]); go.tooltip_text = String(act[3]); side.add_child(go)
	var small := UIKit.label(String(act[4]), "CaptionLight"); small.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; side.add_child(small)

func _crew(left: VBoxContainer) -> void:
	## Who is posted here.
	if G.on_line(b): _line_crew(left); return
	var cd := UIKit.card(2); left.add_child(cd[0]); var who: Variant = G.hand_at(str(int(b.uid)))
	var head := UIKit.hbox(4); cd[1].add_child(head); head.add_child(UIKit.label("Worker", "Section")); head.add_child(UIKit.spacer())
	var fast := int(round((G.knack_speed(b) - 1.0) * 100.0))
	if who != null and fast > 0: var fc := UIKit.chip("+%d%%" % fast, "Good"); fc.tooltip_text = "%s: %s" % [String(DB.KNACKS[who.knack].name), String(DB.KNACKS[who.knack].desc)]; fc.mouse_filter = Control.MOUSE_FILTER_STOP; head.add_child(fc)
	var wrow := UIKit.hbox(5); cd[1].add_child(wrow)
	if who != null: wrow.add_child(StaffWindow.face(who, 1))
	var wl := UIKit.label("Nobody" if who == null else String(who.name), "Warn" if who == null else "Strong"); wl.size_flags_horizontal = Control.SIZE_EXPAND_FILL; wl.clip_text = true; wrow.add_child(wl)
	var pb := UIKit.button("Change", func(): hud.open(StaffWindow.new(hud)), "Small"); pb.tooltip_text = "Choose who works this station on the Staff screen."; wrow.add_child(pb)

func _line_crew(left: VBoxContainer) -> void:
	## 0.88.0: a machine of the line has no worker of its own. It is worked by Card Production staff: who is at it now, if anyone.
	var cd := UIKit.card(2); left.add_child(cd[0]); var who: Variant = G.worker_of(b); var n: int = G.line_hands().size()
	cd[1].add_child(UIKit.label("Worked by Card Production staff", "Caption"))
	var wrow := UIKit.hbox(5); cd[1].add_child(wrow)
	if who != null: wrow.add_child(StaffWindow.face(who, 1))
	var wl := UIKit.label(("%s is here" % String(who.name)) if who != null else ("%d staff on it" % n if n > 0 else "Nobody on it"), "Strong" if n > 0 else "Warn"); wl.size_flags_horizontal = Control.SIZE_EXPAND_FILL; wl.clip_text = true; wrow.add_child(wl)
	var pb := UIKit.button("Change", func(): hud.open(StaffWindow.new(hud)), "Small"); pb.tooltip_text = "Choose who is on Card Production on the Staff screen."; wrow.add_child(pb)

func _prod(r: VBoxContainer) -> void:
	## A plain workshop: what is in store of what it makes and what it uses.
	var mk := makes(); var cap := G.item_cap()
	r.add_child(UIKit.section("In store"))
	for k in mk[1]: r.add_child(UIKit.kv(String(DB.ITEMS[k][0]), "%d of %d" % [G.count(k), cap], "Warn" if G.count(k) >= cap else "Strong"))
	for k in mk[0]: r.add_child(UIKit.kv(String(DB.ITEMS[k][0]), "%d" % G.count(k), "Red" if G.count(k) < int(mk[0][k]) else ""))
	var bh := Jobs.by_hand(Jobs.hand(b, mk)) if not (mk[0] as Dictionary).is_empty() else ""
	r.add_child(UIKit.note(("Staff make %s a batch. By hand, each piece makes %s, by how well you work." % [Jobs.words(mk[1]), bh]) if bh != "" else "Staff keep it running. By hand, good work makes more."))

func _by_hand(mk: Array) -> void:
	## A batch, made by you at the bench: the work itself, not a button.
	Jobs.open(hud, b, Jobs.hand(b, mk))
func hand_job(mk: Array) -> Dictionary: return Jobs.hand(b, mk)
func ink_job(pig: String) -> Dictionary: return Jobs.ink(b, pig)
func print_job() -> Dictionary: return Jobs.print_run(b)
func cut_job() -> Dictionary: return Jobs.cut_run(b)
func _open_job(job: Dictionary) -> void: Jobs.open(hud, b, job)

func _equipment(left: VBoxContainer) -> void:
	## The machine that stands here, and the better one that could. Nothing is levelled up: the old model goes out and the new one comes in.
	var on_line: bool = DB.MODELS.has(b.type); var nx := G.next_model(b)
	if nx == "" and not on_line and not G.can_fit(b): return
	var cd := UIKit.card(2); left.add_child(cd[0]); var v: VBoxContainer = cd[1]; var t := G.tier(b)
	var head := UIKit.hbox(4); v.add_child(head); head.add_child(UIKit.label("Equipment", "Section")); head.add_child(UIKit.spacer())
	if on_line: head.add_child(UIKit.label("model %d of 5" % t, "Caption")); head.add_child(UIKit.pips(t, 5, "%s is model %d of 5. It makes %s quality." % [G.model_name(b), t, String(DB.QUALITY[t]).to_lower()]))
	if nx == "":
		if on_line: v.add_child(UIKit.label("This is the best model.", "Caption"))
	else:
		var uc := G.model_cost(b); var why := G.model_why(b)
		var gain: String = {"rack": "More add-on sales.", "appraise": "One more repair a day.", "auction": "One more auction lot a night.", "mail": "Faster, and one more order.", "cellar": "Holds four more cards.", "bin": "Holds more cards.", "snacks": "Snacks sell for 1 gold more.", "decks": "5% more on featured cards.", "tradein": "One more offer a day.", "preorder": "One more order at a time.", "vending": "Three more packs a night."}.get(String(d.kind), "50% faster.")
		if on_line: gain = "Makes %s quality instead of %s. Staff work it at x%s the speed of the first model. Uses %d%% more materials per item." % [String(DB.QUALITY[t + 1]).to_lower(), String(DB.QUALITY[t]).to_lower(), str(DB.TIER_SPEED[t + 1]), int(round((float(DB.TIER_USE[t + 1]) / float(DB.TIER_USE[t]) - 1.0) * 100.0))]
		var how: String = String((DB.MODEL_WORK.get(b.type, []) as Array)[int(b.lvl)]) if DB.MODEL_WORK.has(b.type) and int(b.lvl) < (DB.MODEL_WORK[b.type] as Array).size() else ""
		if how != "": gain = "By hand: %s\n%s" % [how, gain]
		var crow := UIKit.cost_row(uc)
		if uc.size() > 2:                                                   # 0.73.0: a model is built from several things: they sit close, and wrap rather than push the panel wider
			var flow := HFlowContainer.new(); flow.add_theme_constant_override("h_separation", 2); flow.add_theme_constant_override("v_separation", 0); flow.custom_minimum_size.x = 150
			for ch in crow.get_children(): crow.remove_child(ch); flow.add_child(ch)
			crow.queue_free(); v.add_child(flow)
		else: v.add_child(crow)
		var ub := UIKit.button(("Build the %s" % nx) if nx.length() <= 13 or DB.MODELS.has(b.type) else ("Build the %s model" % String(DB.MODEL_WORDS[clampi(int(b.lvl) + 1, 1, 3)])), func(): if G.fit_model(b): Sfx.play("build"); G.toast.emit("Built the %s." % G.model_name(b), "hammer"), "Small"); ub.disabled = why != ""; ub.clip_text = true
		ub.tooltip_text = gain + ("\n" + why if why != "" else "\nReplaces the current model.")
		v.add_child(ub)
	if G.can_fit(b):                                                      # the fittings bought once for this one station
		var frow := UIKit.hbox(3); v.add_child(frow); var fl := UIKit.label("Fit", "Caption"); fl.tooltip_text = "Fittings are bought once for each station."; fl.mouse_filter = Control.MOUSE_FILTER_STOP; frow.add_child(fl)
		for fid in DB.FIT_ORDER:
			var fd: Array = DB.FITTINGS[fid]; var got := G.has_fit(b, fid); var short := String(fd[0]).split(" ")[-1].capitalize()
			if got:
				var ch2 := UIKit.chip(short, "Good"); ch2.tooltip_text = "%s (installed)\n%s" % [String(fd[0]), String(fd[1])]; ch2.mouse_filter = Control.MOUSE_FILTER_STOP; frow.add_child(ch2)
			else:
				var fb := UIKit.button(short, func(): if G.buy_fit(b, fid): Sfx.play("build", 0.7); G.toast.emit("Installed %s." % String(fd[0]), "hammer"), "Small")
				fb.disabled = not G.can_pay(fd[2]); fb.tooltip_text = "%s\n%s\nCosts %s." % [String(fd[0]), String(fd[1]), G.cost_words(fd[2])]; frow.add_child(fb)

func seal_job() -> Dictionary: return Jobs.seal(b)
func _seal_by_hand() -> void: Jobs.open(hud, b, Jobs.seal(b))

func _show_result(card: Dictionary) -> void:
	if result != null and is_instance_valid(result): result.queue_free()
	result = CardView.new(); result.show_card(card); result.z_index = 10; result.top_level = true
	result.global_position = global_position + Vector2(size.x / 2 - 68, size.y / 2 - 104); add_child(result); result_t = 1.8
	result.scale = Vector2(0.2, 0.2); result.pivot_offset = Vector2(68, 103)
	var tw := result.create_tween(); tw.tween_property(result, "scale", Vector2.ONE, 0.25).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)

static var hall_tab := "Today"
static var grow_tab := "Shop size"
func _header(head: HBoxContainer) -> void:
	if shop == "" and String(b.get("type", "")) == "town_hall": ShopNav.add(head, hud, _hall_name())
func _hall_name() -> String:
	## Which of the shop's pages is up. The names these pages had before 0.77.0 still find them.
	if hall_tab == "Expand": hall_tab = "Grow"; grow_tab = "Shop size"
	if hall_tab == "Projects": hall_tab = "Grow"; grow_tab = "Projects"
	hall_tab = String({"Overview": "Today", "The line": "Production"}.get(hall_tab, hall_tab))
	return hall_tab if hall_tab in ["Today", "Marketing", "Production", "Grow"] else "Today"
func _hall(r: VBoxContainer) -> void:
	## The shop's own pages. (Special orders come to the Letter Box.)
	match _hall_name():
		"Production": _hall_line(r)
		"Marketing": _hall_marketing(r)
		"Grow":
			var pills := UIKit.hbox(3); r.add_child(pills)
			for t in ["Shop size", "Projects"]:
				var bt := UIKit.button(t, func(): grow_tab = t; rebuild(), "Pill"); bt.toggle_mode = true; bt.set_pressed_no_signal(t == grow_tab); pills.add_child(bt)
			if grow_tab == "Projects": _hall_projects(r)
			else: _hall_expand(r)
		_: _hall_today(r); _arrange()

func _hall_today(r: VBoxContainer) -> void:
	## Today: the door, what needs you, and the day's figures.
	var town = hud.world.town; var open: bool = G.state.get("shop_open", false); var night: bool = not G.shop_hours(); var rk := G.rep_rank(); var span := G.rep_span()
	var hp := UIKit.hero(8); r.add_child(hp[0])
	var stt := UIKit.status(("Closed until %s" % G.clock_text(DB.DAY_START)) if night else ("Open until %s" % G.clock_text(DB.SHOP_CLOSE) if open else "Closed"), "warn" if night else ("good" if open else "off")); stt.custom_minimum_size.x = 132; stt.size_flags_vertical = Control.SIZE_SHRINK_CENTER; hp[1].add_child(stt)
	var sb := UIKit.button("Go to bed" if night else ("Close the shop" if open else "Open the shop"), func():
		if night: var ww = hud.world; hud.close_window(false); ww.go_to_bed(false)
		else: town.flip_sign(), "Ghost" if (open and not night) else "Primary"); sb.tooltip_text = "Sleep until %s. A new day begins." % G.clock_text(DB.DAY_START) if night else "The sign on the door. %s" % ("Closed. No new customers come in." if open else "Open. Customers come in while cards are on display."); sb.size_flags_vertical = Control.SIZE_SHRINK_CENTER; hp[1].add_child(sb)
	hp[1].add_child(UIKit.spacer())
	var rv := UIKit.vbox(0); rv.custom_minimum_size.x = 200; rv.size_flags_vertical = Control.SIZE_SHRINK_CENTER; hp[1].add_child(rv)      # reputation: the rank, and how far to the next
	var rt := UIKit.hbox(4); rv.add_child(rt); rt.add_child(UIKit.icon_rect("star")); rt.add_child(UIKit.label(String(DB.REP_RANKS[rk - 1][1]), "LightStrong")); rt.add_child(UIKit.spacer()); rt.add_child(UIKit.label("rank %d of %d" % [rk, DB.REP_RANKS.size()], "CaptionLight"))
	var bar := UIKit.bar("bar_xp", 100, 6); bar.value = float(span[0]) / float(max(1, span[1])); rv.add_child(bar)
	rv.tooltip_text = ("%d of %d reputation. Next, %s: %s" % [span[0], span[1], String(DB.REP_RANKS[rk][1]).to_lower(), String(DB.REP_RANKS[rk][2])]) if rk < DB.REP_RANKS.size() else "The highest rank."; rv.mouse_filter = Control.MOUSE_FILTER_STOP
	var cols := columns([292, 0]); var left: VBoxContainer = cols[0]; var right: VBoxContainer = cols[1]
	# ---- what needs you: each with the one button that deals with it
	var todo: Array = G.attention(); left.add_child(UIKit.section("Needs you", UIKit.label("%d thing%s" % [todo.size(), "" if todo.size() == 1 else "s"] if not todo.is_empty() else "all in hand", "Soft")))
	if todo.is_empty(): left.add_child(UIKit.note("Nothing needs you."))
	var tlist := UIKit.vbox(3); left.add_child(UIKit.fill(tlist, 60))      # 0.79.0: all of them, in a list that scrolls if it must; a long line takes two rows instead of being cut
	for it in todo:
		var row := UIKit.hbox(5); tlist.add_child(row); var ic := UIKit.icon_rect(String(it.icon)); ic.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(ic)
		var tl := UIKit.label(String(it.text), "", true); tl.size_flags_horizontal = Control.SIZE_EXPAND_FILL; tl.custom_minimum_size.x = 150; row.add_child(tl)
		if String(it.btn) != "":
			var act := String(it.act)
			var ab := UIKit.button(String(it.btn), func():
				if act == "open": town.flip_sign()
				elif act == "fill": G.fill_posts(); Sfx.play("confirm", 0.6)
				elif act == "mail":                                          # 0.90.0: every restored repair goes back in the post
					for o in G.repairs_ready().duplicate(): G.mail_repair(o)
					Sfx.play("paper", 0.6)
				elif act.begins_with("tab:"): ShopNav.go(hud, act.substr(4)), "Small"); ab.custom_minimum_size.x = 74; row.add_child(ab)
	# ---- the day's figures
	var t := G.today(); var idle: int = G.state.crew.filter(func(h): return String(h.post) == "").size()
	right.add_child(UIKit.section("Today", UIKit.label("Your branch across the square" if G.rival().owned else "This week: you %s, rival %s" % [Coin.s(G.rival_mine()), Coin.s(G.rival_theirs())], "Soft" if (G.rival().owned or G.rival_mine() >= G.rival_theirs()) else "Warn")))
	var figs := [[str(int(t.sold)), "sold today", "Big"], [Coin.s(int(t.gold)), "gold earned", "Big"], [str(G.state.cards.filter(func(c): return c.get("stall", false)).size()), "on show", "Big"], [str(int(t.lost)), "lost", "Big" if int(t.lost) == 0 else "BigWarn"],
		["%d/%d" % [G.hands(), G.pop_cap()], "staff" if idle == 0 else "staff, %d idle" % idle, "Big" if idle == 0 else "BigWarn"], [str(G.count("food")), "meals" if not G.any_unfed() else "meals: staff unfed", "BigWarn" if G.any_unfed() else "Big"]]
	var tiles := UIKit.card(0); right.add_child(tiles[0]); var grid := GridContainer.new(); grid.columns = 3; grid.add_theme_constant_override("h_separation", 0); grid.add_theme_constant_override("v_separation", 2); tiles[1].add_child(grid)
	for fg in figs:
		var st := UIKit.stat(String(fg[0]), String(fg[1]), String(fg[2])); st.size_flags_horizontal = Control.SIZE_EXPAND_FILL; grid.add_child(st)
	right.add_child(UIKit.section("Prices"))
	if rk >= 3:
		var prow := UIKit.hbox(3); right.add_child(prow)
		for i in DB.PRICE_TIERS.size():
			var bt := UIKit.button(String(DB.PRICE_TIERS[i][0]), func(): G.state["price_tier"] = i; Sfx.play("ui_click"); G.changed.emit(), "Pill"); bt.toggle_mode = true; bt.set_pressed_no_signal(G.price_tier() == i); bt.tooltip_text = String(DB.PRICE_TIERS[i][3]); prow.add_child(bt)
	else: right.add_child(UIKit.note("Normal prices. Your own from rank 3."))
	var nrow := UIKit.hbox(4); right.add_child(nrow); nrow.add_child(UIKit.label("Name", "Soft"))
	var le := LineEdit.new(); le.text = G.state.town_name; le.max_length = 18; le.size_flags_horizontal = Control.SIZE_EXPAND_FILL; nrow.add_child(le)
	nrow.add_child(UIKit.button("Rename", func():
		var nm := le.text.strip_edges()
		if nm.length() >= 2: G.state.town_name = nm; G.toast.emit("The shop is now called %s." % nm, "house"); Sfx.play("ui_click"), "Small"))

var master_pick := []
func _master(r: VBoxContainer) -> void:
	## 0.61.1: the Master Press no longer reprints, and has no work of its own.
	r.add_child(UIKit.section("Master Press"))
	r.add_child(UIKit.note("Retired: cards are made from essence now. Remove it for half its cost."))

func _hall_marketing(r: VBoxContainer) -> void:
	## How many customers come in, what brings them, and what you can do to bring in more. 0.90.0: appeal (decorating) first; the shop front,
	## the town crier and word of mouth are gone (the sign brings its own banners and lights now).
	var per: float = G.customers_per_day(); var hp := UIKit.hero(10); r.add_child(hp[0])
	hp[1].add_child(UIKit.stat("%.0f" % per if per >= 10.0 else "%.1f" % per, "customers a day", "BigLight", "CaptionLight")); hp[1].add_child(UIKit.stat("x%.1f" % G.traffic(), "vs a new shop", "BigLight", "CaptionLight"))
	var am := BuildWindow.appeal_meter(true); am.size_flags_horizontal = Control.SIZE_EXPAND_FILL; hp[1].add_child(am)
	var cols := UIKit.hbox(8); cols.size_flags_vertical = Control.SIZE_EXPAND_FILL; r.add_child(cols)
	var left := UIKit.vbox(2); left.custom_minimum_size.x = 150; cols.add_child(left)
	left.add_child(UIKit.label("What brings them in", "Section"))
	var list := UIKit.vbox(0)
	for src in G.traffic_sources():
		var amount: String = ("+%d%%" % int(round(float(src[2]) * 100.0))) if String(src[1]) == "add" else ("x%.2f" % float(src[2]))
		var row := UIKit.hbox(4); var nm := UIKit.label(String(src[0]), "Soft"); nm.size_flags_horizontal = Control.SIZE_EXPAND_FILL; nm.size = Vector2(180, 0); nm.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; nm.custom_minimum_size.x = 60; row.add_child(nm)
		row.add_child(UIKit.label(amount, "Green" if (String(src[1]) == "add" or float(src[2]) >= 1.0) else "Red")); row.tooltip_text = "%s%s" % [String(src[0]), "" if String(src[3]) == "" else ": " + String(src[3])]; row.mouse_filter = Control.MOUSE_FILTER_STOP; list.add_child(row)
	left.add_child(UIKit.fill(list, 60))
	var right := UIKit.vbox(2); right.size_flags_horizontal = Control.SIZE_EXPAND_FILL; cols.add_child(right)
	# ---- appeal: what it is made of, and the way to raise it
	var info := G.appeal_info()
	right.add_child(UIKit.section("Appeal", UIKit.label("+%d%% customers" % int(round(G.appeal_traffic() * 100.0)), "Soft")))
	var ag := GridContainer.new(); ag.columns = 2; ag.add_theme_constant_override("h_separation", 10); ag.add_theme_constant_override("v_separation", 0)
	for row in info.rows:
		var al := UIKit.label(String(row[0]), "Soft"); al.size_flags_horizontal = Control.SIZE_EXPAND_FILL; al.tooltip_text = String(row[2]); al.mouse_filter = Control.MOUSE_FILTER_STOP; ag.add_child(al)
		ag.add_child(UIKit.label("+%d" % int(round(float(row[1]))), "Green"))
	right.add_child(UIKit.fill(ag, 40))
	var drow := UIKit.hbox(4); right.add_child(drow); drow.add_child(UIKit.spacer())
	var db := UIKit.button("Decorate", func():
		var hh = hud; hh.close_window(false)
		if hh.world.in_shop(): DecorScreen.tab = "decor"; hh.open_decor()
		else: G.toast.emit("Decorate inside your shop: press %s there." % G.key_name("build"), "house"), "Small")
	db.tooltip_text = "Opens the Decorate screen (%s)." % G.key_name("build"); drow.add_child(db)
	# ---- fliers: printed here, posted by hand on the boards round the square
	right.add_child(UIKit.section("Fliers", UIKit.label("%d of %d boards  ·  %d in hand" % [G.boards_up(), DB.BOARDS.size(), G.fliers()], "Soft")))
	var prow := UIKit.hbox(4); right.add_child(prow); prow.add_child(UIKit.cost_row(DB.FLIER_COST)); prow.add_child(UIKit.spacer())
	var pb := UIKit.button("Print %d" % int(DB.TRAFFIC.flier_batch), func(): if G.print_fliers(): Sfx.play("paper", 0.6), "Small"); pb.disabled = not G.can_pay(DB.FLIER_COST); pb.tooltip_text = "Post them on the notice boards around town. Each board: +%d%% customers for %d days." % [int(float(DB.TRAFFIC.board) * 100.0), int(DB.TRAFFIC.flier_days)]; prow.add_child(pb)

func _hall_line(r: VBoxContainer) -> void:
	## The whole of how a card is made, step by step: what stands at each step, what is waiting there, and what is holding it up.
	r.add_child(UIKit.section("How cards are made", UIKit.label("%d made so far" % int(G.state.stats.get("made", 0)), "Soft")))
	var list := UIKit.vbox(2)
	var wait := {"paper_mill": "%d sheets of %s paper" % [G.count("paper"), String(DB.QUALITY[clampi(int(round(G.q_of("paper"))), 1, 5)]).to_lower()],
		"ink_vat": "ink: %d cyan, %d magenta, %d yellow, %d black" % [G.count("ink_c"), G.count("ink_m"), G.count("ink_y"), G.count("ink_k")],
		"card_press": "%d proofs waiting to be printed" % G.line_at(0).size(), "card_cutter": "%d printed, waiting to be cut" % G.line_at(1).size()}
	var n := 0
	for type in DB.LINE:
		n += 1; var bb = null
		for x in G.state.buildings:
			if x.type == type and (bb == null or G.tier(x) > G.tier(bb)): bb = x
		var cd := UIKit.card(0); var row := UIKit.hbox(6); cd[1].add_child(row)
		row.add_child(UIKit.label("%d" % n, "Title")); var v := UIKit.vbox(0); v.size_flags_horizontal = Control.SIZE_EXPAND_FILL; row.add_child(v)
		if bb == null:
			v.add_child(UIKit.label("%s: no %s" % [String(DB.LINE_STEP[type]), String(DB.BUILDINGS[type].name)], "Red")); v.add_child(UIKit.label("You need one of these to continue. Press B in the back room and build one.", "Warn", true))
		else:
			var staffed: bool = not G.line_hands().is_empty(); var wk = G.worker_of(bb)      # 0.88.0: worked by Card Production
			v.add_child(UIKit.label("%s: %s" % [String(DB.LINE_STEP[type]), G.model_name(bb)])); v.add_child(UIKit.label("%s work, x%s speed.  %s.  %s" % [String(DB.QUALITY[G.tier(bb)]), str(DB.TIER_SPEED[G.tier(bb)]), String(wait[type]).left(1).to_upper() + String(wait[type]).substr(1), ("%s is %s." % [String(wk.name), G.line_doing(wk)]) if wk != null else ("Card Production staff." if staffed else "Nobody on Card Production. By hand only.")], "Soft" if staffed else "Warn", true))
			var ob := UIKit.button("Open", func(): var hh = hud; hh.close_window(false); hh.open_building(bb), "Small"); ob.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(ob)
		list.add_child(cd[0])
	r.add_child(UIKit.fill(list))
	var later := []
	for pair in [["foil_stamp", "foil"], ["holo_printer", "holographic finish"], ["grading_desk", "grading"], ["pack_sealer", "sealing packs"]]:
		later.append("%s (%s)" % [pair[1], "yours" if G.has_building(pair[0]) else ("ready to build" if G.build_lock(pair[0]) == "" else G.build_lock(pair[0]).to_lower())])
	r.add_child(UIKit.note("Later, from boss plans: %s." % ", ".join(later)))

func _hall_projects(r: VBoxContainer) -> void:
	## The big things a shop saves up for: one at a time, in order, each dearer than the last.
	var nx := G.next_project(); var done: int = (G.state.get("projects", []) as Array).size()
	r.add_child(UIKit.section("Grand projects", UIKit.label("%d of %d built" % [done, DB.PROJECTS.size()], "Soft")))
	if not nx.is_empty():
		var pr := UIKit.hbox(6); r.add_child(pr); var bar := UIKit.bar("bar_xp", 120, 8); bar.size_flags_horizontal = Control.SIZE_EXPAND_FILL; bar.size_flags_vertical = Control.SIZE_SHRINK_CENTER; pr.add_child(bar); bar.value = clampf(float(G.funds()) / float(nx[2]), 0.0, 1.0)
		pr.add_child(UIKit.label("%s of %s gold for the %s" % [Coin.s(min(int(G.funds()), int(nx[2]))), Coin.s(int(nx[2])), String(nx[1])], "Soft"))
	var list := UIKit.vbox(3); var seen_next := false
	for p in DB.PROJECTS:
		var built := G.project(String(p[0])); var is_next: bool = not built and not seen_next
		if is_next: seen_next = true
		var row := UIKit.hbox(6); row.add_child(UIKit.icon_rect("check" if built else ("star" if is_next else "lock")))
		var col := UIKit.vbox(0); col.size_flags_horizontal = Control.SIZE_EXPAND_FILL; row.add_child(col)
		col.add_child(UIKit.label(String(p[1]), "" if (built or is_next) else "Soft")); col.add_child(UIKit.label(String(p[3]), "Soft", true))
		if built: var dl := UIKit.label("Built", "Green"); dl.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(dl)
		elif is_next:
			var bb := UIKit.button("%s gold" % Coin.s(int(p[2])), func():
				if G.buy_project(): Sfx.play("build"); Sfx.play("reward", 0.6); G.toast.emit("Built the %s." % String(p[1]), "house")
				else: Sfx.play("error"), "GoldButton")
			bb.disabled = int(G.funds()) < int(p[2]); bb.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(bb)
		else: var cl := UIKit.label("%s gold" % Coin.s(int(p[2])), "Soft"); cl.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(cl)
		list.add_child(row)
	r.add_child(UIKit.fill(UIKit.scroll(list, Vector2(340, 178))))

func _hall_overview(r: VBoxContainer) -> void:
	var rk := G.rep_rank(); var span := G.rep_span(); var open: bool = G.state.get("shop_open", false); var idle: int = G.state.crew.filter(func(h): return String(h.post) == "").size()
	r.add_child(UIKit.section("Reputation", UIKit.label("rank %d of %d" % [rk, DB.REP_RANKS.size()], "Soft")))
	var cd := UIKit.card(2); r.add_child(cd[0])
	var top := UIKit.hbox(6); cd[1].add_child(top); top.add_child(UIKit.icon_rect("star")); top.add_child(UIKit.label(String(DB.REP_RANKS[rk - 1][1]))); top.add_child(UIKit.spacer())
	top.add_child(UIKit.label("%d of %d" % [span[0], span[1]] if rk < DB.REP_RANKS.size() else "maximum rank", "Soft"))
	var bar := UIKit.bar("bar_xp", 100, 7); bar.value = float(span[0]) / float(max(1, span[1])); cd[1].add_child(bar)
	if rk < DB.REP_RANKS.size(): cd[1].add_child(UIKit.note("Next, %s: %s" % [String(DB.REP_RANKS[rk][1]).to_lower(), String(DB.REP_RANKS[rk][2])]))
	r.add_child(UIKit.section("Prices"))
	if rk >= 3:
		var prow := UIKit.hbox(3); r.add_child(prow)
		for i in DB.PRICE_TIERS.size():
			var bt := UIKit.button(String(DB.PRICE_TIERS[i][0]), func(): G.state["price_tier"] = i; Sfx.play("ui_click"); G.changed.emit(), "Pill"); bt.toggle_mode = true; bt.set_pressed_no_signal(G.price_tier() == i); bt.tooltip_text = String(DB.PRICE_TIERS[i][3]); prow.add_child(bt)
		r.add_child(UIKit.note(String(DB.PRICE_TIERS[G.price_tier()][3])))
	else: r.add_child(UIKit.note("Normal prices. Your own from rank 3."))
	r.add_child(UIKit.section("Today", UIKit.label("Your branch across the square" if G.rival().owned else "This week: you %s gold, rival %s gold" % [Coin.s(G.rival_mine()), Coin.s(G.rival_theirs())], "Soft" if (G.rival().owned or G.rival_mine() >= G.rival_theirs()) else "Warn")))
	var t := G.today(); var tiles := UIKit.card(0); r.add_child(tiles[0]); var trow := UIKit.hbox(0); tiles[1].add_child(trow)      # the day's figures, large enough to read at a glance
	var figs := [[str(int(t.sold)), "sold today", "Big"], [Coin.s(int(t.gold)), "gold earned", "Big"], [str(G.state.cards.filter(func(c): return c.get("stall", false)).size()), "on show", "Big"], [str(int(t.lost)), "lost", "Big" if int(t.lost) == 0 else "BigWarn"],
		["%d/%d" % [G.hands(), G.pop_cap()], "staff" if idle == 0 else "staff, %d idle" % idle, "Big" if idle == 0 else "BigWarn"], [str(G.count("food")), "meals" if not G.any_unfed() else "meals: staff unfed", "BigWarn" if G.any_unfed() else "Big"]]
	for i in figs.size():
		if i > 0: var sep := ColorRect.new(); sep.color = UIKit.LINE; sep.custom_minimum_size = Vector2(1, 22); sep.size_flags_vertical = Control.SIZE_SHRINK_CENTER; trow.add_child(sep)
		var st := UIKit.stat(String(figs[i][0]), String(figs[i][1]), String(figs[i][2])); st.size_flags_horizontal = Control.SIZE_EXPAND_FILL; trow.add_child(st)

func _hall_orders(r: VBoxContainer) -> void:
	## Named customers who want one particular card. You hand it over from your own stock; they pay its market price and a tip, and tell their friends.
	r.add_child(UIKit.section("Open orders", UIKit.label("%d of %d" % [G.orders().size(), G.order_slots()], "Soft")))
	if G.order_slots() == 0: r.add_child(UIKit.note("Special orders start at rank 2.")); return
	var list := UIKit.vbox(3); r.add_child(UIKit.fill(list))
	if G.orders().is_empty(): list.add_child(UIKit.note("All filled. More tomorrow."))
	for o in G.orders():
		var s: Dictionary = DB.species[o.sp]; var have = G.order_card(o); var cd := UIKit.card(0); var row := UIKit.hbox(6); cd[1].add_child(row)
		if have != null: cd[0].theme_type_variation = "CardOn"
		var tr := TextureRect.new(); tr.texture = DB.creature_frame(String(o.sp), int(o.v), 0); tr.custom_minimum_size = Vector2(26, 26); tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED; tr.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST; row.add_child(tr)
		var v := UIKit.vbox(0); v.size_flags_horizontal = Control.SIZE_EXPAND_FILL; row.add_child(v)
		v.add_child(UIKit.note("%s wants a %s%s" % [String(o.who), String(s.name), (", %s or better" % String(DB.RARITY[int(o.v)]).to_lower()) if int(o.v) > 0 else ""], ""))
		var left_d: int = int(o.due) - int(G.state.day)
		var op := G.order_pay(o, have)
		var pl := UIKit.note("%s gold + %s tip, +%d reputation  ·  %s" % [Coin.s(int(op[0])), Coin.s(int(op[1])), int(o.rep), "Last day." if left_d <= 0 else "%d days left." % (left_d + 1)]); v.add_child(pl)
		pl.tooltip_text = "Pays the card's market price today (%s gold%s), and a tip of %d%% on top.\nThe market price falls if you have sold many copies of this card lately." % [Coin.s(int(op[0])), "" if have != null else ", for a plain one", int(round(G.tip_share(o) * 100.0))]; pl.mouse_filter = Control.MOUSE_FILTER_STOP
		var bt := UIKit.button("Fill the order", func(): Sfx.play("coin") if G.fill_order(o) else Sfx.play("error"), "GoldButton"); bt.disabled = have == null; bt.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		bt.tooltip_text = "You have no spare copy. Cards in your deck or gallery are not used." if have == null else "Uses your cheapest matching %s." % String(s.name); row.add_child(bt)
		list.add_child(cd[0])

func _hall_expand(r0: VBoxContainer) -> void:
	var lv: int = G.state.hall_level; var r := UIKit.vbox(4); r0.add_child(UIKit.fill(r))
	r.add_child(UIKit.section("%s, a %s" % [G.state.town_name, G.tier_name().to_lower()]))
	if lv + 1 < DB.HALL_UPGRADES.size():
		var up: Dictionary = DB.HALL_UPGRADES[lv + 1]
		r.add_child(UIKit.label("Next: expand to a %s" % DB.TIERS[lv + 1].to_lower()))
		r.add_child(UIKit.note(up.note)); r.add_child(UIKit.cost_row(up.cost))
		if G.rare_hint(up.cost) != "": r.add_child(UIKit.note(G.rare_hint(up.cost)))
		var ub := UIKit.button("Expand the shop", func():
			if G.pay(up.cost):
				var old_loft: Rect2i = hud.world.loft_rect(); G.state.hall_level += 1; hud.world.keep_loft(old_loft)      # 0.90.0: what stands in the loft moves back with it
				Sfx.play("level_up"); G.flag("hall2"); hud.world.town.refresh_facade(); G.toast.emit("%s is now a %s." % [G.state.town_name, G.tier_name().to_lower()], "house"), "GoldButton")
		ub.disabled = not G.can_pay(up.cost); ub.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN; r.add_child(ub)
	else: r.add_child(UIKit.note("Largest size reached."))
	# the sign over the door
	var st := G.sign_tier(); r.add_child(UIKit.section("Shop sign", UIKit.label("%s  ·  customers +%d%%" % [String(DB.SIGNS[st].name), int(float(DB.SIGNS[st].traffic) * 100.0)], "Soft")))
	if st + 1 < DB.SIGNS.size():
		var ns: Dictionary = DB.SIGNS[st + 1]; var srow := UIKit.hbox(8); r.add_child(srow); srow.add_child(UIKit.cost_row(ns.cost)); srow.add_child(UIKit.spacer())
		var sb := UIKit.button("Hang a %s" % String(ns.name).to_lower(), func(): if G.buy_sign(): Sfx.play("build"); hud.world.town.hang_sign(); hud.world.town.dress_front(), "Small"); sb.disabled = not G.can_pay(ns.cost); sb.tooltip_text = "+%d%% customers, and %s out front." % [int(float(ns.traffic) * 100.0), ["banners", "an awning", "string lights"][st]]      # 0.90.0: the shop front comes with the sign; srow.add_child(sb)
	else: r.add_child(UIKit.note("The best sign on the square."))
	# the loft
	r.add_child(UIKit.section("The loft", UIKit.label("Built" if G.has_loft() else "A second workroom behind the back room", "Soft")))
	if not G.has_loft():
		var lrow := UIKit.hbox(8); r.add_child(lrow); lrow.add_child(UIKit.cost_row(DB.LOFT_COST)); lrow.add_child(UIKit.spacer())
		var lb := UIKit.button("Build the loft", func(): if G.buy_loft(): Sfx.play("level_up"); hud.world.rebuild_shop(); G.toast.emit("The loft is built. Its stairs are in the back room.", "house"), "Small")
		lb.disabled = int(G.state.hall_level) < 4 or not G.can_pay(DB.LOFT_COST); lb.tooltip_text = "Needs shop level 4." if int(G.state.hall_level) < 4 else "More room for stations."; lrow.add_child(lb)
	if G.state.ended or int(G.state.renown) > 0 or int(G.state.hall_level) >= 5:
		var rc := G.renown_cost(); r.add_child(UIKit.section("Renown %d" % int(G.state.renown)))
		var rb := UIKit.button("Advertise  (%s gold)" % Coin.s(rc), func(): if G.pay({"gold": rc}): G.state.renown = int(G.state.renown) + 1; Sfx.play("reward", 0.6), "Small"); rb.disabled = G.funds() < Coin.q(rc); rb.tooltip_text = "Each level makes every card you sell worth 1% more."; rb.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN; r.add_child(rb)

func _hall_side(l: VBoxContainer) -> void:
	## On the counter's plate: the sign on the door, which is the one thing to do here, then the staff and the name over the door.
	var town = hud.world.town; var open: bool = G.state.get("shop_open", false)
	var night: bool = not G.shop_hours()
	l.add_child(UIKit.status(("Closed for the night. Opens at %s" % G.clock_text(DB.DAY_START)) if night else ("Open until %s" % G.clock_text(DB.SHOP_CLOSE) if open else "Closed. The sign is turned"), "warn" if night else ("good" if open else "off")))
	var srow := UIKit.hbox(4); l.add_child(srow)
	var sb := UIKit.button("Go to bed" if night else ("Close the shop" if open else "Open the shop"), func():
		if night: var ww = hud.world; hud.close_window(false); ww.go_to_bed(false)
		else: town.flip_sign(), "Ghost" if (open and not night) else "Primary"); sb.tooltip_text = "Sleep until %s. A new day begins." % G.clock_text(DB.DAY_START) if night else "The sign on the door. %s" % ("Closed. No new customers come in." if open else "Open. Customers come in while cards are on display."); sb.size_flags_horizontal = Control.SIZE_EXPAND_FILL; srow.add_child(sb)
	var hb := UIKit.button("Staff", func(): hud.open(StaffWindow.new(hud)), "Ghost"); hb.tooltip_text = "Hire people and choose where each of them works."; hb.size_flags_vertical = Control.SIZE_SHRINK_CENTER; srow.add_child(hb)
	var ob := UIKit.button("Operations" if G.crates().is_empty() else "Operations (%d crates)" % G.crates().size(), func(): hud.open(OpsWindow.new(hud)), "Ghost"); ob.tooltip_text = "Buy buildings in the city and set them up as workshops, unload what they send, and fill bulk orders for distributors."; l.add_child(ob)
	l.add_child(UIKit.label("Shop name", "CaptionLight"))
	var nrow := UIKit.hbox(4); l.add_child(nrow)
	var le := LineEdit.new(); le.text = G.state.town_name; le.max_length = 18; le.size_flags_horizontal = Control.SIZE_EXPAND_FILL; nrow.add_child(le)
	nrow.add_child(UIKit.button("Rename", func():
		var nm := le.text.strip_edges()
		if nm.length() >= 2: G.state.town_name = nm; G.toast.emit("The shop is now called %s." % nm, "house"); Sfx.play("ui_click"), "Ghost"))

func _stock_row() -> HBoxContainer:
	## Paper and the four inks: how much of each, and how fine.
	var row := UIKit.hbox(8); var n := G.count("paper")
	var pl := UIKit.icon_label("paper", "%d" % n, "" if n > 0 else "Red"); pl.tooltip_text = "Paper: %d sheets. Using %s next." % [n, String(DB.QUALITY[clampi(int(round(G.q_of("paper"))), 1, 5)]).to_lower()]; pl.mouse_filter = Control.MOUSE_FILTER_STOP; row.add_child(pl)
	for k in DB.INKS:
		var c := G.count(k); var il := UIKit.icon_label(k, "%d" % c, "" if c > 0 else "Red")
		il.tooltip_text = "%s: %d. Using %s next." % [String(DB.ITEMS[k][0]), c, String(DB.QUALITY[clampi(int(round(G.q_of(k))), 1, 5)]).to_lower()]; il.mouse_filter = Control.MOUSE_FILTER_STOP; row.add_child(il)
	var sb := UIKit.button("Choose which to use", func(): var hh = hud; var bb := b; hh.close_window(false); hh.open(StockWindow.new(hh, bb)), "Small")
	sb.tooltip_text = "Paper and ink are stored by quality. Choose which quality of each to use next."; row.add_child(UIKit.spacer()); row.add_child(sb)
	return row

func _queue(r: VBoxContainer, st: int, empty: String) -> void:
	## The cards at one stage of the line, oldest first.
	var es: Array = G.proofs() if st == 0 else G.line_at(st); var row := UIKit.hbox(3)
	if es.is_empty(): r.add_child(UIKit.note(empty)); return
	for k in mini(es.size(), 9):
		var e: Dictionary = es[k]; var th := CardThumb.new().setup(e.c, "card", ""); th.disabled = false
		var need := G.ink_cost(e.c, b) if st == 0 and d.kind == "press" else {}
		th.tooltip_text = "%s %s%s" % [SpellFace.kind_words(String(e.c.spell)) if G.is_spell(e.c) else String(DB.RARITY[int(e.c.v)]), G.inst_name(e.c) if G.is_spell(e.c) else String(DB.species[e.c.sp].name), ("\nTo print: " + G.cost_words(need)) if not need.is_empty() else ""]
		if st == 0 and not need.is_empty() and not G.can_pay(need): th.modulate = Color(1, 1, 1, 0.5)
		if st == 0:                                                     # click a proof to have it printed before the others; click again to let it wait its turn
			var first: bool = e.get("first", false)
			th.tooltip_text += "\nClick to print this one first." if not first else "\nPrints first. Click to put it back in the queue."
			th.pressed.connect(func(): G.proof_first(e); Sfx.play("ui_click"); dirty = true)
			if first:
				var tag := UIKit.label("1st", "Gold"); tag.position = Vector2(1, -2); tag.mouse_filter = Control.MOUSE_FILTER_IGNORE; th.add_child(tag)
		row.add_child(th)
	if es.size() > 9: row.add_child(UIKit.label("+%d" % (es.size() - 9), "Soft"))
	if st == 0 and es.size() >= 2 and es.size() <= 5:                 # while there is room beside them, say that the order is yours to set
		row.add_child(UIKit.spacer()); var hl := UIKit.label("Click a proof to print it first.", "Soft"); hl.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(hl)
	r.add_child(row)

var press_tab := "Make cards"
var imbue_sel := ""               # 1.0.2: the essence picked in the grid, "zone:strength"
var rp_sel := ""                  # the card picked on the Reprint page (a market key)
var rp_zone := ""                 # its filter: "" every card, a zone, or "spells"
var rp_sort := "price"            # "price", "demand" or "ready"
var proof_sel := 0                # the proof picked on the Proofs page (its uid)
const PRESS_TABS := [["Make cards", "Imbue"], ["Reprint", "Reprint"], ["Proofs", "Proofs"], ["Staff and equipment", "Staff"]]
func _press_page() -> void:
	## The Card Press, laid out the way the work goes, left to right: 1. imbue paper with essence, 2. print the proofs. 1.0.2: the essence is a
	## grid of zones by rarity, so it stays one size however many kinds you carry; reprints of the cards you have discovered, the market for each,
	## and every proof waiting to be printed each have a page of their own. Who works the press is on the last.
	var pills := UIKit.hbox(3); body.add_child(pills)
	for tp in PRESS_TABS:
		var tk: String = tp[0]; var nm: String = tp[1]
		if tk == "Proofs": nm = "Proofs %d" % G.line_at(0).size()
		var bt := UIKit.button(nm, func(): press_tab = tk; rebuild(), "Pill"); bt.toggle_mode = true; bt.set_pressed_no_signal(tk == press_tab); pills.add_child(bt)
		bt.tooltip_text = {"Make cards": "Imbue paper with essence, and print the proofs.", "Reprint": "Reprint cards you have discovered, with the essence each one takes. See what each sells for.", "Proofs": "Every imbued card waiting to be printed.", "Staff and equipment": "Who works the press, and what it is fitted with."}[tk]
	var who: Variant = G.worker_of(b); var crew_n: int = G.line_hands().size()      # 0.88.0: whoever on Card Production is at the press now
	pills.add_child(UIKit.spacer())
	var sb := UIKit.button("Paper and ink", func(): var hh = hud; var bb := b; hh.close_window(false); hh.open(StockWindow.new(hh, bb)), "Small"); sb.tooltip_text = "Paper and ink are stored by quality. Choose which quality of each to use next."; pills.add_child(sb)
	var lb := UIKit.button("Logo", func(): var hh = hud; var bb := b; hh.close_window(false); hh.open(LogoWindow.new(hh, bb)), "Small"); lb.tooltip_text = "Change the logo printed on the back of every card."; pills.add_child(lb)
	var st := _state(); var short: String = "Switched off" if not b.get("on", true) else ("No staff" if crew_n == 0 else ("Staff elsewhere" if who == null else ("%s is hungry" % String(who.name) if not G.fed(who) else "%s is %s" % [String(who.name), "imbuing" if String(who.get("job", "")) == "imbue" else "printing"])))
	var wc := UIKit.chip(short, {"good": "Good", "warn": "Warn", "bad": "Bad", "off": ""}.get(String(st[1]), ""))      # how the press stands, in two or three words; the whole of it when you point at it
	wc.tooltip_text = String(st[0]) + ("\nProofs are only printed when you print them by hand. Put someone on Card Production on the Staff screen." if crew_n == 0 else ""); wc.mouse_filter = Control.MOUSE_FILTER_STOP; pills.add_child(wc)
	if press_tab == "Staff and equipment":
		_hero()
		var c2 := columns([188, 0]); _crew(c2[0]); _equipment(c2[0])
		(c2[1] as VBoxContainer).add_child(UIKit.section("Paper and ink")); (c2[1] as VBoxContainer).add_child(_stock_row())
		if G.line_cap() > 0: _line_essence(c2[1])                    # 0.88.0: Card Production's essence, in place of the longer note on quality (the Equipment card says the grade)
		else: (c2[1] as VBoxContainer).add_child(UIKit.note("The %s prints %s work. By hand, up to a grade better." % [G.model_name(b), String(DB.QUALITY[G.tier(b)]).to_lower()]))
		return
	if press_tab == "Reprint": _reprint_page(); return
	if press_tab == "Proofs": _proofs_page(); return
	var paper: int = G.paper_ready(); var waiting: Array = G.proofs(); var stacks := G.essence_stacks(); var n_ess: int = G.state.get("packs", []).size()
	# ---- the line at a glance, on a dark plate: what goes in, what is waiting, what has come out, and how the press stands
	var hp := UIKit.hero(8); hp[0].theme_type_variation = "HeroSlim"; body.add_child(hp[0]); var strip: HBoxContainer = hp[1]
	strip.add_child(UIKit.tile("essence", str(n_ess), "essence", n_ess == 0, "Sealed essence in the shop's stock."))
	strip.add_child(UIKit.tile("paper", str(paper), "sheets", paper == 0, "Sheets of paper. Each imbue uses one."))
	strip.add_child(UIKit.arrow()); strip.add_child(UIKit.tile("blank_card", str(waiting.size()), "proofs", false, "Imbued sheets waiting to be printed. See them all on the Proofs page."))
	strip.add_child(UIKit.arrow()); strip.add_child(UIKit.tile("deck", str(G.line_at(1).size()), "printed", false, "Printed sheets waiting at the Cutting Table."))
	strip.add_child(UIKit.spacer()); var pv := UIKit.vbox(0); pv.alignment = BoxContainer.ALIGNMENT_CENTER; pv.tooltip_text = "How far along the next proof is, while a worker is assigned."; pv.mouse_filter = Control.MOUSE_FILTER_STOP; strip.add_child(pv)
	var pl := UIKit.label("", "CaptionLight"); pl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT; pv.add_child(pl); var bar := UIKit.meter(120, 8); pv.add_child(bar)
	live.append(func(): var pr := clampf(float(b.get("prog", 0.0)), 0.0, 1.0); bar.value = pr; var wk = G.worker_of(b); pl.text = ("Staff: %s %d%%" % ["imbuing" if String(wk.get("job", "")) == "imbue" else "printing", int(pr * 100.0)]) if wk != null else ("No staff: print by hand" if G.line_hands().is_empty() else "Staff at another machine"))
	var cols := columns([0, 236]); var left: VBoxContainer = cols[0]; var right: VBoxContainer = cols[1]
	_imbue_panel(left, paper, stacks)

	# ---- 2. print
	var job = Jobs.print_run(b); var run: Array = (job.opts.cards as Array) if not waiting.is_empty() else []; var can_run: bool = not G.next_proof(b).is_empty()
	right.add_child(UIKit.section("2. Print", UIKit.label("%d waiting" % waiting.size(), "Soft")))
	var slots := UIKit.hbox(6); right.add_child(slots)
	for k in DB.RUN:
		var sv := UIKit.vbox(0); slots.add_child(sv)
		if k < run.size():
			var e: Dictionary = {}
			for w in waiting:
				if is_same(w.c, run[k]): e = w
			var th := CardThumb.new().setup(run[k], "card", ""); th.disabled = false; var need := G.ink_cost(run[k], b)
			th.tooltip_text = "%s %s\nTo print: %s%s" % [String(DB.RARITY[int(run[k].v)]), String(DB.species[run[k].sp].name), G.cost_words(need), "\nYou moved this one up. Click to put it back in its place." if (not e.is_empty() and e.get("first", false)) else "\nClick to print it first."]
			if not G.can_pay(need): th.modulate = Color(1, 1, 1, 0.5)
			if not e.is_empty(): th.pressed.connect(func(): G.proof_first(e); Sfx.play("ui_click"); dirty = true)
			sv.add_child(th)
		else: sv.add_child(CardThumb.new().setup({}, "empty", ""))
		var nl := UIKit.label("%d" % (k + 1), "Soft" if k >= run.size() else "Strong"); nl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; sv.add_child(nl)
	var side := UIKit.vbox(1); side.size_flags_horizontal = Control.SIZE_EXPAND_FILL; side.alignment = BoxContainer.ALIGNMENT_CENTER; slots.add_child(side)
	side.add_child(UIKit.label("Next sheet", "Strong")); var holds := UIKit.label("holds up to %d proofs" % DB.RUN, "Soft"); side.add_child(holds)
	side.tooltip_text = "One sheet holds %d proofs, so a run by hand prints up to %d at once. Staff print one proof at a time, in the same order." % [DB.RUN, DB.RUN]; side.mouse_filter = Control.MOUSE_FILTER_STOP
	if run.is_empty(): side.add_child(UIKit.label("Nothing to print yet", "Soft"))
	if not run.is_empty():
		var uses: Dictionary = job.uses; var ur := HFlowContainer.new(); ur.add_theme_constant_override("h_separation", 5); ur.add_theme_constant_override("v_separation", 0); side.add_child(ur)
		if uses.is_empty():                                           # nothing in the run can be paid for: show what the first one wants
			uses = G.ink_cost(run[0], b)
		for k in uses:
			var il := UIKit.icon_label(k, "%d" % int(uses[k]), "" if G.count(k) >= int(uses[k]) else "Red"); il.tooltip_text = "%d %s. You have %d." % [int(uses[k]), String(DB.ITEMS[k][0]).to_lower(), G.count(k)]; il.mouse_filter = Control.MOUSE_FILTER_STOP; ur.add_child(il)
	var go := UIKit.button("Print this sheet by hand", func(): _open_job(print_job()), "Primary"); go.disabled = not can_run
	go.tooltip_text = "Run the press yourself: ink each plate, lay the sheet and pull the lever once for each color. Prints up to %d proofs, up to one grade better than staff do." % DB.RUN if can_run else (G.short_words(b) if not waiting.is_empty() else "Imbue a sheet of paper with essence first."); right.add_child(go)
	if not can_run and not waiting.is_empty(): right.add_child(UIKit.note("Needs more %s ink." % G.and_list(G.short_ink(b)), "Red"))
	var rest := waiting.filter(func(w): return not run.any(func(rc): return is_same(rc, w.c)))
	if not rest.is_empty():
		var see := UIKit.button("See all", func(): press_tab = "Proofs"; rebuild(), "Small"); see.tooltip_text = "Every proof waiting to be printed, whole."
		right.add_child(UIKit.section("Waiting after that: %d" % rest.size(), see))
		var rr := HFlowContainer.new(); rr.add_theme_constant_override("h_separation", 3); rr.add_theme_constant_override("v_separation", 2); right.add_child(rr)      # by name, small: click one to put it on the next sheet
		var shown := 0; var room := 228.0; var f_r: Font = DB.fonts["Jersey10-Regular"]
		for e2 in rest:
			var nm2 := G.inst_name(e2.c) if G.is_spell(e2.c) else String(DB.species[e2.c.sp].name); var wd := f_r.get_string_size(nm2, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x + 16.0
			if wd > room - (30.0 if rest.size() > shown + 1 else 0.0): break
			room -= wd + 3.0; shown += 1
			var pb2 := UIKit.button(nm2, func(): G.proof_first(e2); Sfx.play("ui_click"); dirty = true, "Pill"); pb2.add_theme_color_override("font_color", (DB.RARITY_COL[int(e2.c.v)] as Color).darkened(0.45))
			pb2.tooltip_text = "%s %s\nClick to put it on the next sheet." % [String(DB.RARITY[int(e2.c.v)]), nm2]; rr.add_child(pb2)
		if rest.size() > shown: var more := UIKit.label("+%d" % (rest.size() - shown), "Soft"); rr.add_child(more)

func _imbue_panel(left: VBoxContainer, paper: int, stacks: Array) -> void:
	## 1.0.2: step 1, imbuing. The essence in stock is a grid, a row for each zone and a column for each rarity, so it is one size however many
	## kinds there are. Pick one, and what it is and the buttons that use it are in the panel below. Imbue all uses every one, weakest first.
	var ms: int = G.magic_sheets(); var hd := UIKit.hbox(4)
	if ms > 0:                                                         # 0.65.0: magic paper in stock: one switch says whether the press reaches for it first
		var mb := UIKit.button("Magic paper %s" % ["on" if G.magic_on() else "off"], func(): G.state["magic_paper"] = not G.magic_on(); Sfx.play("ui_click", 0.7); G.changed.emit(); rebuild(), "Pill"); mb.toggle_mode = true; mb.set_pressed_no_signal(G.magic_on()); mb.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		mb.tooltip_text = "%d sheets of magic paper. On: each imbue uses your best magic paper before plain paper. A card printed on magic paper is worth 10%% to 50%% more. Turn it off to save magic paper." % ms; hd.add_child(mb)
	if not stacks.is_empty(): hd.add_child(_imbue_all_btn(paper))
	left.add_child(UIKit.section("1. Imbue paper", hd))
	if stacks.is_empty(): left.add_child(UIKit.note(G.no_essence_words(), "Red" if not G.bag().packs.is_empty() else "Soft")); left.add_child(UIKit.note("Each essence and a sheet of paper make one card. You find out which card when you imbue.", "Soft")); return
	if paper < 1: left.add_child(UIKit.note("There is no paper in stock. " + ("You are carrying %d: store it at the Stock hatch." % G.carried("paper") if G.carried("paper") > 0 else "Make some at the Paper Vat, then come back."), "Red"))
	var by := {}; var zones := []                                      # count by zone and strength
	for s in stacks:
		var zb := String(s.b)
		if not by.has(zb): by[zb] = {}; zones.append(zb)
		by[zb][int(s.g)] = int(s.n)
	zones.sort_custom(func(x, y): return _zone_rank(x) < _zone_rank(y))
	if imbue_sel == "" or not stacks.any(func(s): return "%s:%d" % [s.b, int(s.g)] == imbue_sel): imbue_sel = "%s:%d" % [stacks[0].b, int(stacks[0].g)]
	var gw := PanelContainer.new(); gw.theme_type_variation = "Well"; var gr := GridContainer.new(); gr.columns = 6; gr.add_theme_constant_override("h_separation", 2); gr.add_theme_constant_override("v_separation", 2); gw.add_child(gr)
	var corner := UIKit.label("Zone", "CaptionLight"); corner.custom_minimum_size.x = 82; gr.add_child(corner)
	for g in range(1, 6):                                              # the rarities along the top
		var hcell := UIKit.hbox(1); hcell.alignment = BoxContainer.ALIGNMENT_CENTER; hcell.custom_minimum_size.x = 48
		var ic := UIKit.icon_rect("essence"); ic.modulate = DB.ESSENCE_COL[g]; hcell.add_child(ic); hcell.add_child(UIKit.label(String(DB.ESSENCE[g]).left(3) + ".", "CaptionLight"))
		hcell.tooltip_text = "%s essence: makes a %s card or better." % [String(DB.ESSENCE[g]), String(DB.ESSENCE[g])]; hcell.mouse_filter = Control.MOUSE_FILTER_STOP; gr.add_child(hcell)
	for zb in zones:
		var zn := UIKit.label(_zone_name(zb), "CaptionLight"); zn.clip_text = true; zn.custom_minimum_size.x = 82; zn.size_flags_vertical = Control.SIZE_SHRINK_CENTER; gr.add_child(zn)
		for g in range(1, 6):
			var n := int(by[zb].get(g, 0)); var key := "%s:%d" % [zb, g]
			if n <= 0: var dot := UIKit.label("·", "Soft"); dot.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; dot.custom_minimum_size = Vector2(48, 20); dot.add_theme_color_override("font_color", Color(1, 1, 1, 0.25)); gr.add_child(dot); continue
			var cb := UIKit.button("%d" % n, func(): imbue_sel = key; Sfx.play("ui_click", 0.5); rebuild(), "Pill"); cb.toggle_mode = true; cb.set_pressed_no_signal(key == imbue_sel); cb.custom_minimum_size = Vector2(48, 20)
			cb.icon = DB.icon("essence"); for cn in ["icon_normal_color", "icon_hover_color", "icon_pressed_color", "icon_hover_pressed_color", "icon_focus_color"]: cb.add_theme_color_override(cn, DB.ESSENCE_COL[g])
			cb.tooltip_text = "%d %s %s essence. Click to pick it." % [n, _zone_name(zb), String(DB.ESSENCE[g])]; gr.add_child(cb)
	left.add_child(UIKit.fill(gw, 60))
	# the essence picked: what it makes, and the buttons
	var pk := imbue_sel.split(":"); var pb := String(pk[0]); var pg := int(pk[1]); var have := int(by.get(pb, {}).get(pg, 0))
	var cd := UIKit.card(2); cd[0].theme_type_variation = "CardOn"; left.add_child(cd[0]); var row := UIKit.hbox(6); cd[1].add_child(row)
	var slot := PanelContainer.new(); slot.theme_type_variation = "Well"; slot.custom_minimum_size = Vector2(30, 30); slot.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var bi := UIKit.icon_rect("essence"); bi.modulate = DB.ESSENCE_COL[pg]; bi.size_flags_horizontal = Control.SIZE_SHRINK_CENTER; bi.size_flags_vertical = Control.SIZE_SHRINK_CENTER; slot.add_child(bi); row.add_child(slot)
	var v := UIKit.vbox(-2); v.size_flags_horizontal = Control.SIZE_EXPAND_FILL; v.alignment = BoxContainer.ALIGNMENT_CENTER; row.add_child(v)
	v.add_child(UIKit.label("%s, %s  x%d" % [_zone_name(pb), String(DB.ESSENCE[pg]), have], "Strong"))
	var fc := _zone_found(pb)
	var mk := UIKit.label("%s or better  ·  %d of %d found" % [String(DB.ESSENCE[pg]), int(fc[0]), int(fc[1])], "Soft"); mk.clip_text = true; v.add_child(mk)
	mk.tooltip_text = "Any creature of %s, or one time in four a spell or utility card. %d of its %d cards are discovered; the rest are hidden in your Cards pages until you imbue one." % [_zone_name(pb), int(fc[0]), int(fc[1])]; mk.mouse_filter = Control.MOUSE_FILTER_STOP
	var br := UIKit.hbox(4); cd[1].add_child(br)
	var most: int = mini(have, maxi(paper, 0))
	for nn in [1, 5, most]:
		if nn < 1 or (nn == 5 and most <= 5) or (nn == most and nn <= 1 and br.get_child_count() > 0): continue
		var take: int = nn
		var ib := UIKit.button("Imbue" if take == 1 else ("Imbue all %d" % take if take == most and take > 5 else "Imbue %d" % take), func(): _imbue(pb, pg, take), "GoldButton" if take == 1 else ""); ib.disabled = paper < take or have < 1
		ib.tooltip_text = "Each one needs a sheet of paper. Make paper at the Paper Vat." if paper < 1 else ("One sheet, one essence." if take == 1 else "%d sheets, one essence each." % take); ib.size_flags_horizontal = Control.SIZE_EXPAND_FILL; br.add_child(ib)

func _zone_name(zb: String) -> String: return String(DB.biome_info(zb).name).replace("The ", "") if DB.BIOMES.has(zb) else ("Ruins" if zb == "ruin" else "Underground")
func _zone_rank(zb: String) -> int: var o: Array = G.isle_order(); return o.find(zb) if o.has(zb) else 99 + (1 if zb == "ruin" else 0)
func _zone_found(zb: String) -> Array:
	var n := 0; var of := 0
	for sp in DB.by_biome.get(zb if DB.by_biome.has(zb) else "cave", []):
		for v in 5:
			of += 1
			if G.printed(String(sp), v): n += 1
	return [n, of]
func _imbue(zb: String, g: int, n: int) -> void:
	var got := G.imbue_cards(zb, g, n)
	if got.is_empty(): Sfx.play("error"); return
	hud.open(PackReveal.new(hud, got, zb, g, b))

func _imbue_all_btn(paper: int) -> Button:
	## 0.89.0: every essence in stock at once, a sheet each, for as long as the paper lasts. 1.0.2: they are revealed like any other imbue.
	var n_all := mini(paper, (G.state.get("packs", []) as Array).size())
	var bt := UIKit.button("Imbue all %d" % n_all if n_all > 1 else "Imbue all", func():
		var got := G.imbue_all_cards()
		if got.is_empty(): Sfx.play("error"); return
		hud.open(PackReveal.new(hud, got, String(got[0].ess[0]), int(got[0].ess[1]), b)), "GoldButton")
	bt.disabled = paper < 1; bt.tooltip_text = "Needs paper." if paper < 1 else "1 essence + 1 sheet each, for every essence in stock, weakest first, until the paper runs out. Then watch them all take."; bt.size_flags_vertical = Control.SIZE_SHRINK_CENTER; return bt

# ---- 1.0.2: reprints and the market
class Spark extends Control:
	## A card's price over the last seven days, as a line, today at the right.
	var pts := []
	func _draw() -> void:
		if pts.size() < 2: return
		var lo := float(pts.min()); var hi := float(pts.max()); if hi - lo < 1.0: hi = lo + 1.0
		var w := size.x; var h := size.y; var line := PackedVector2Array()
		draw_rect(Rect2(0, 0, w, h), Color("2b2232")); draw_rect(Rect2(0, 0, w, h), Color("4a3a40"), false, 1.0)
		for k in [0.33, 0.66]: draw_line(Vector2(1, roundf(h * k)), Vector2(w - 1, roundf(h * k)), Color(1, 1, 1, 0.06))
		for i in pts.size(): line.append(Vector2(roundf(2.0 + (w - 4.0) * i / float(pts.size() - 1)), roundf(h - 3.0 - (h - 6.0) * (float(pts[i]) - lo) / (hi - lo))))
		var up: bool = float(pts[-1]) >= float(pts[0]); var col := Color("8ae0a0") if up else Color("ff8a7a")
		draw_polyline(line, col, 1.0)
		for q in line: draw_rect(Rect2(q - Vector2(1, 1), Vector2(2, 2)), col)
		draw_rect(Rect2(line[-1] - Vector2(2, 2), Vector2(4, 4)), Color("fff6d0"))

func _rp_icon(key: String, sz := 20) -> TextureRect:
	var tr := TextureRect.new(); tr.custom_minimum_size = Vector2(sz, sz); tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED; tr.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	if key.begins_with("s:"): tr.texture = DB.icon(String(Ring.SPELL_ICON[key.substr(2)]))
	else: var p := key.split(":"); tr.texture = DB.creature_frame(String(p[0]), int(p[1]), 0)
	tr.mouse_filter = Control.MOUSE_FILTER_IGNORE; return tr

func _reprint_page() -> void:
	## Every card you have discovered, with what it fetches on today's market. Pick one to see its price over the week, how many you have sold
	## lately and the essence a reprint takes; or let the press choose an assorted run of whatever is dearest and most wanted right now.
	var keys: Array = G.reprint_forms(); var paper: int = G.paper_ready()
	var cols := columns([0, 214]); var left: VBoxContainer = cols[0]; var right: VBoxContainer = cols[1]
	var fr := UIKit.hbox(2); left.add_child(fr)
	var zones := ["", "spells"]
	for k in keys:
		if not String(k).begins_with("s:"):
			var zb := String(DB.species[String(k).split(":")[0]].biome)
			if not zones.has(zb): zones.append(zb)
	if not zones.has(rp_zone): rp_zone = ""
	var zo := OptionButton.new(); zo.focus_mode = Control.FOCUS_NONE; zo.custom_minimum_size.x = 112; fr.add_child(zo)
	for i in zones.size():
		zo.add_item("All cards" if zones[i] == "" else ("Spells" if zones[i] == "spells" else _zone_name(String(zones[i])))); if zones[i] == rp_zone: zo.select(i)
	zo.item_selected.connect(func(i): rp_zone = String(zones[i]); Sfx.play("ui_click", 0.5); rebuild())
	fr.add_child(UIKit.spacer())
	for so in [["price", "Price"], ["demand", "Demand"], ["ready", "Can print"]]:
		var sk: String = so[0]
		var sbt := UIKit.button(String(so[1]), func(): rp_sort = sk; Sfx.play("ui_click", 0.5); rebuild(), "Pill"); sbt.toggle_mode = true; sbt.set_pressed_no_signal(rp_sort == sk); fr.add_child(sbt)
		sbt.tooltip_text = {"price": "Most valuable on today's market first.", "demand": "Most wanted first, against what each is worth.", "ready": "The ones you have the essence for first."}[sk]
	var shown: Array = keys.filter(func(k): return rp_zone == "" or (rp_zone == "spells" and String(k).begins_with("s:")) or (not String(k).begins_with("s:") and String(DB.species[String(k).split(":")[0]].biome) == rp_zone))
	var mp := {}
	for k in shown: mp[k] = G.market_price(G.key_card(String(k)))
	match rp_sort:
		"demand": shown.sort_custom(func(x, y): return G.demand(String(x)) > G.demand(String(y)))
		"ready": shown.sort_custom(func(x, y): return [G.reprint_stock(String(x)) > 0, int(mp[x])] > [G.reprint_stock(String(y)) > 0, int(mp[y])])
		_: shown.sort_custom(func(x, y): return int(mp[x]) > int(mp[y]))
	var list := UIKit.vbox(1)
	if keys.is_empty(): list.add_child(UIKit.note("You have not discovered any cards yet. Imbue essence on the Imbue page: every card you make is discovered, and can be reprinted here.", "Soft"))
	if rp_sel == "" or not keys.has(rp_sel): rp_sel = String(shown[0]) if not shown.is_empty() else ""
	for k in shown:
		var key := String(k); var kc := G.key_card(key); var bt := Button.new(); bt.theme_type_variation = "Slot"; bt.focus_mode = Control.FOCUS_NONE; bt.toggle_mode = true; bt.set_pressed_no_signal(key == rp_sel); bt.custom_minimum_size = Vector2(0, 22)
		bt.pressed.connect(func(): rp_sel = key; Sfx.play("ui_click", 0.5); rebuild())
		var hb := UIKit.hbox(4); hb.mouse_filter = Control.MOUSE_FILTER_IGNORE; hb.set_anchors_preset(Control.PRESET_FULL_RECT); hb.offset_left = 3; hb.offset_right = -4; bt.add_child(hb)
		hb.add_child(_rp_icon(key))
		var nl := UIKit.label(G.card_name_of(key).replace(String(DB.RARITY[int(kc.v)]) + " ", "")); nl.size_flags_horizontal = Control.SIZE_EXPAND_FILL; nl.clip_text = true; nl.mouse_filter = Control.MOUSE_FILTER_IGNORE; nl.add_theme_color_override("font_color", (DB.RARITY_COL[int(kc.v)] as Color).darkened(0.45)); nl.size_flags_vertical = Control.SIZE_SHRINK_CENTER; hb.add_child(nl)
		var dw: Array = G.demand_word(key); var ch := UIKit.chip(String(dw[0]), String(dw[1])); ch.mouse_filter = Control.MOUSE_FILTER_IGNORE; hb.add_child(ch)
		var pl := UIKit.label(Coin.s(int(mp[k])), "Strong"); pl.custom_minimum_size.x = 44; pl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT; pl.mouse_filter = Control.MOUSE_FILTER_IGNORE; pl.size_flags_vertical = Control.SIZE_SHRINK_CENTER; hb.add_child(pl)
		var es := G.reprint_stock(key); var el := UIKit.icon_label("essence", "%d" % es, "" if es > 0 else "Soft"); el.custom_minimum_size.x = 30; el.modulate = Color(1, 1, 1, 1.0 if es > 0 else 0.45); el.mouse_filter = Control.MOUSE_FILTER_IGNORE; hb.add_child(el)
		(el.get_child(0) as Control).self_modulate = DB.ESSENCE_COL[int(G.reprint_essence(key).g)]
		bt.tooltip_text = "%s\nMarket today: %s gold (%s)\nTakes 1 paper and 1 %s. You have %d." % [G.card_name_of(key), Coin.s(int(mp[k])), String(dw[0]).to_lower(), G.reprint_essence_words(key), es]
		list.add_child(bt)
	left.add_child(UIKit.fill(list, 80))
	# the assorted run: the press picks what is dearest and most wanted, spread over several cards
	var plan := G.assorted_plan(10); var ar := UIKit.card(2); left.add_child(ar[0]); var arow := UIKit.hbox(4); ar[1].add_child(arow)
	var av := UIKit.vbox(-2); av.size_flags_horizontal = Control.SIZE_EXPAND_FILL; arow.add_child(av)
	av.add_child(UIKit.label("Assorted, high demand", "Strong")); av.add_child(UIKit.label("The press picks what sells best right now." if not plan.is_empty() else "No essence or paper for any card you have found.", "Soft"))
	var tipw := PackedStringArray()
	for k in plan.slice(0, 10): tipw.append("%s  %s gold" % [G.card_name_of(String(k)), Coin.s(G.market_price(G.key_card(String(k))))])
	for an in [5, 10]:
		var cnt: int = an; var n_ok := mini(cnt, plan.size())
		var ab := UIKit.button("Print %d" % cnt, func():
			var got := G.reprint_assorted(cnt)
			if got.is_empty(): Sfx.play("error"); return
			hud.open(PackReveal.new(hud, got, String(got[0].ess[0]), int(got[0].ess[1]), b)), "GoldButton" if cnt == 5 else "")
		ab.disabled = plan.is_empty(); ab.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		ab.tooltip_text = ("Reprints %d, spread so that no one card floods the market:\n" % n_ok + "\n".join(tipw.slice(0, n_ok))) if not plan.is_empty() else "Needs paper, and essence of the kind a card you have discovered takes."; arow.add_child(ab)
	# the card picked
	if rp_sel == "": right.add_child(UIKit.note("Pick a card to see its market.", "Soft")); return
	var key := rp_sel; var kc := G.key_card(key); var mpv := G.market_price(kc); var worth := G.card_value(kc); var dw2: Array = G.demand_word(key)
	var top := UIKit.hbox(6); right.add_child(top)
	var th := CardThumb.new().setup(kc, "card", ""); th.disabled = true; top.add_child(th)
	var tv := UIKit.vbox(-1); tv.size_flags_horizontal = Control.SIZE_EXPAND_FILL; top.add_child(tv)
	var nm := UIKit.label(G.card_name_of(key).replace(String(DB.RARITY[int(kc.v)]) + " ", ""), "Strong"); nm.clip_text = true; tv.add_child(nm)
	var rr2 := UIKit.hbox(4); tv.add_child(rr2); var rl := UIKit.label(String(DB.RARITY[int(kc.v)]), "Soft"); rl.size_flags_vertical = Control.SIZE_SHRINK_CENTER; rr2.add_child(rl); var ch2 := UIKit.chip(String(dw2[0]), String(dw2[1])); rr2.add_child(ch2)
	tv.add_child(UIKit.label("%s gold" % Coin.s(mpv), "Big"))
	var spark := Spark.new(); spark.pts = G.price_history(key); spark.custom_minimum_size = Vector2(0, 34); right.add_child(spark)
	var hist: Array = spark.pts; var lab := UIKit.hbox(0); right.add_child(lab)
	lab.add_child(UIKit.label("7 days ago %s" % Coin.s(int(hist[0])), "Caption")); lab.add_child(UIKit.spacer()); lab.add_child(UIKit.label("today %s" % Coin.s(int(hist[-1])), "Caption"))
	spark.tooltip_text = "What a plain copy fetched each day this week: " + ", ".join(hist.map(func(x): return Coin.s(int(x)))) + " gold."
	var dm := int(round(G.demand(key) * 100.0)); var sw := G.sold_week(key)
	var facts := UIKit.vbox(0); right.add_child(facts)
	facts.add_child(UIKit.kv("Worth", "%s gold" % Coin.s(worth))); facts.add_child(UIKit.kv("Demand", "%d%% of worth" % dm)); facts.add_child(UIKit.kv("Sold this week", "%d" % sw))
	var why := "Collectors are after it this week." if G.hot(key) else ("You have sold a lot of it lately: customers pass it over, and it fetches less until the market recovers." if G.glut_of(key) > 0.6 else ("Selling copies lowers its price for a few days." if G.glut_of(key) > 0.05 else "Nobody has seen many of it lately."))
	var wl := UIKit.label(why, "Caption", true); wl.custom_minimum_size.x = 206; right.add_child(wl)
	right.add_child(UIKit.spacer(0, 0)); var fill := Control.new(); fill.size_flags_vertical = Control.SIZE_EXPAND_FILL; right.add_child(fill)
	var es2 := G.reprint_stock(key)
	var need := UIKit.hbox(4); right.add_child(need); var eic := UIKit.icon_rect("essence"); eic.modulate = DB.ESSENCE_COL[int(G.reprint_essence(key).g)]; need.add_child(eic)
	var nl2 := UIKit.label("%s: %d" % [G.reprint_essence_words(key), es2], "" if es2 > 0 else "Red"); nl2.clip_text = true; nl2.size_flags_horizontal = Control.SIZE_EXPAND_FILL; need.add_child(nl2); nl2.tooltip_text = "A reprint takes 1 sheet of paper and 1 %s.\nIt is the card itself, with no traits: no essence luck." % G.reprint_essence_words(key); nl2.mouse_filter = Control.MOUSE_FILTER_STOP
	var rb := UIKit.hbox(4); right.add_child(rb)
	for rn in [1, 5]:
		var cnt2: int = rn
		var rbt := UIKit.button("Reprint" if cnt2 == 1 else "Reprint %d" % cnt2, func():
			var got := G.reprint(key, cnt2)
			if got.is_empty(): Sfx.play("error"); return
			hud.open(PackReveal.new(hud, got, String(got[0].ess[0]), int(got[0].ess[1]), b)), "GoldButton" if cnt2 == 1 else "")
		var why2 := G.reprint_why(key); rbt.disabled = why2 != "" or (cnt2 > 1 and mini(es2, paper) < 2); rbt.tooltip_text = why2 if why2 != "" else ("One proof, from 1 paper and 1 essence." if cnt2 == 1 else "Up to %d proofs, as far as the essence and paper go." % cnt2); rbt.size_flags_horizontal = Control.SIZE_EXPAND_FILL; rb.add_child(rbt)

# ---- 1.0.2: every proof waiting to be printed
func _proofs_page() -> void:
	ProofView.build(self, body, b)

func _line_essence(r: VBoxContainer) -> void:
	## 0.88.0: how rare an essence Card Production may imbue. They take the weakest first; whatever is rarer than this is left for you.
	r.add_child(UIKit.section("Staff imbue essence up to"))
	var row := HFlowContainer.new(); row.add_theme_constant_override("h_separation", 3); row.add_theme_constant_override("v_separation", 3); r.add_child(row)
	for g in 6:
		var nm: String = "None" if g == 0 else String(DB.ESSENCE[g])
		var pb := UIKit.button(nm, func(): G.state["line_top"] = g; Sfx.play("ui_click", 0.6); G.changed.emit(), "Pill"); pb.toggle_mode = true; pb.set_pressed_no_signal(g == G.line_top())
		pb.tooltip_text = "Staff imbue no essence. You imbue it all yourself." if g == 0 else ("Staff imbue Common essence only." if g == 1 else "Staff imbue essence up to %s, weakest first." % nm); row.add_child(pb)
	r.add_child(UIKit.note("Staff use the weakest essence first. By hand, up to a grade better." if G.line_top() > 0 else "Staff print and cut what you imbue. By hand, up to a grade better."))

func _press(r: VBoxContainer) -> void:
	## Two jobs at the press: imbuing a sheet with essence, which decides the creature; and printing the proofs that come of it.
	var paper: int = G.paper_ready(); var proofs := G.line_at(0).size()
	r.add_child(_stock_row())
	var nx: Dictionary = {}; var needs: HBoxContainer = null
	for e in G.proofs(): nx = e; break
	if not nx.is_empty():                                             # what the first in the queue takes, ink by ink: red where there is not enough
		needs = UIKit.hbox(5); needs.add_child(UIKit.label("next needs", "Soft")); var nc := G.ink_cost(nx.c, b)
		for k in nc: var nl := UIKit.icon_label(k, "%d" % int(nc[k]), "" if G.count(k) >= int(nc[k]) else "Red"); nl.tooltip_text = "%d %s. You have %d." % [int(nc[k]), String(DB.ITEMS[k][0]).to_lower(), G.count(k)]; nl.mouse_filter = Control.MOUSE_FILTER_STOP; needs.add_child(nl)
	r.add_child(UIKit.section("Proofs to print: %d" % proofs, needs))
	_queue(r, 0, "None. Imbue paper with essence below to make a proof.")
	_imbue_panel(r, paper, G.essence_stacks())

func _cut(r: VBoxContainer) -> void:
	## The last step: printed sheets, cut down into cards.
	var n := G.line_at(1).size()
	r.add_child(UIKit.section("Printed and waiting to be cut: %d" % n))
	_queue(r, 1, "None. Proofs printed at the Card Press come here next.")
	r.add_child(UIKit.note("Rough cards sell for 60% of normal, pristine for 145%."))

func _paper(r: VBoxContainer) -> void:
	var n := G.count("paper")
	r.add_child(UIKit.section("In stock"))
	r.add_child(UIKit.kv("Paper", "%d sheets, %s" % [n, String(DB.QUALITY[clampi(int(round(G.q_of("paper"))), 1, 5)]).to_lower()] if n > 0 else "none"))
	if G.magic_logs() + G.magic_sheets() > 0:                         # 0.65.0
		var mk := UIKit.kv("Magic logs, magic paper", "%d waiting, %d sheets" % [G.magic_logs(), G.magic_sheets()]); mk.tooltip_text = "A magic log is pulped before fiber: one log makes one sheet of magic paper of the same rarity."; mk.mouse_filter = Control.MOUSE_FILTER_STOP; r.add_child(mk)
	r.add_child(UIKit.kv("Fiber", "%d" % G.count("fiber")))
	r.add_child(UIKit.note("The %s makes %s paper. Choose paper at the Card Press." % [G.model_name(b), String(DB.QUALITY[G.tier(b)]).to_lower()]))

func _ink(r: VBoxContainer) -> void:
	## The four inks, what each is ground from, and which the staff should grind.
	var pick := int(b.get("recipe", 0)); var prow := UIKit.hbox(3); prow.add_child(UIKit.label("Staff grind", "Soft"))
	for i in 5:
		var nm: String = "Lowest ink" if i == 0 else String(DB.INK_WORD[DB.INKS[i - 1]]).capitalize()
		var pb := UIKit.button(nm, func(): b["recipe"] = i; b["prog"] = 0.0; G.changed.emit(), "Pill"); pb.toggle_mode = true; pb.set_pressed_no_signal(i == pick); prow.add_child(pb)
	r.add_child(prow)
	var grid := GridContainer.new(); grid.columns = 2; grid.add_theme_constant_override("h_separation", 4); grid.add_theme_constant_override("v_separation", 4)      # all four in sight at once: nothing to scroll for
	for k in DB.INKS:
		var cd := UIKit.card(0); cd[0].size_flags_horizontal = Control.SIZE_EXPAND_FILL; var row := UIKit.hbox(4); cd[1].add_child(row); var sw := ColorRect.new(); sw.color = DB.INK_COL[k]; sw.custom_minimum_size = Vector2(5, 30); row.add_child(sw)
		var v := UIKit.vbox(0); v.size_flags_horizontal = Control.SIZE_EXPAND_FILL; row.add_child(v); var c := G.count(k); var top := UIKit.hbox(4); v.add_child(top)
		var nl := UIKit.icon_label(k, "%s: %d" % [String(DB.INK_WORD[k]).capitalize(), c], "" if c > 0 else "Red"); nl.size_flags_horizontal = Control.SIZE_EXPAND_FILL; nl.tooltip_text = "%s: %d%s." % [String(DB.ITEMS[k][0]), c, (", " + String(DB.QUALITY[clampi(int(round(G.q_of(k))), 1, 5)]).to_lower()) if c > 0 else ""]; nl.mouse_filter = Control.MOUSE_FILTER_STOP; top.add_child(nl)
		var ps := G.pigments_for(k); var srow := UIKit.hbox(4); var all := []
		for p in DB.PIGMENT:
			if String(DB.PIGMENT[p][0]) == k: all.append(String(DB.ITEMS[p][0]).to_lower())
		if ps.is_empty():
			var none := UIKit.label("No %s" % String(all[0]), "Soft"); none.tooltip_text = "Made from %s. There is none in stock. It grows in patches in the zones; store what you gather at the Stock hatch." % ", ".join(all); none.mouse_filter = Control.MOUSE_FILTER_STOP; srow.add_child(none)
		else:
			for p in ps: var gl := UIKit.icon_label(p, "%d" % G.count(p)); gl.tooltip_text = "%s. Each makes %d %s ink at this mill." % [String(DB.ITEMS[p][0]), G.ink_yield(p, b), String(DB.INK_WORD[k])]; gl.mouse_filter = Control.MOUSE_FILTER_STOP; srow.add_child(gl)
		v.add_child(srow)
		var hb := UIKit.button("Grind", func(): _open_job(ink_job(String(G.pigments_for(k)[0]))), "Small"); hb.disabled = ps.is_empty(); hb.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		hb.tooltip_text = "Grind by hand to get more ink from the same pigment, at better quality." if not ps.is_empty() else "Nothing to grind. There is no %s in stock." % " or ".join(all); top.add_child(hb)
		grid.add_child(cd[0])
	r.add_child(grid)

func _appraise(r: VBoxContainer) -> void:
	## 0.90.0: the Appraisal Desk no longer buys worn cards. It takes them in for repair: the orders open now.
	_repairs(r, true)

func _repairs(r: VBoxContainer, all := false) -> void:
	## 0.90.0: the repair orders, soonest due first: whose card, the fee, when it is due, and the one thing to do next.
	var os: Array = G.repairs().duplicate(); os.sort_custom(func(x, y): return ["done", "in", "sent"].find(String(x.stage)) * 1000 + int(x.due) < ["done", "in", "sent"].find(String(y.stage)) * 1000 + int(y.due))
	r.add_child(UIKit.section("Repairs", UIKit.label("%d of %d" % [os.size(), G.repair_cap()], "Soft")))
	var list := UIKit.vbox(2)
	if os.is_empty(): list.add_child(UIKit.note("None yet. Customers leave worn cards at the counter." if G.best_level("restoration_table") > 0 else "Build a Restoration Table to take in repairs."))
	for o in os:
		var stage := String(o.stage); var cd := UIKit.card(0); var row := UIKit.hbox(6); cd[1].add_child(row)
		var tr := TextureRect.new(); tr.texture = DB.creature_frame(String(o.card.sp), int(o.card.v), 0); tr.custom_minimum_size = Vector2(26, 26); tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED; tr.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST; row.add_child(tr)
		var v := UIKit.vbox(0); v.size_flags_horizontal = Control.SIZE_EXPAND_FILL; row.add_child(v)
		v.add_child(UIKit.label("%s  ·  %s" % [String(DB.species[o.card.sp].name), String(o.name)]))
		var left: int = int(o.due) - int(G.state.day); var late: bool = stage != "sent" and left < 0
		var when := "%d day%s late" % [-left, "" if left == -1 else "s"] if late else ("Due today" if left == 0 else "Due in %d day%s" % [left, "" if left == 1 else "s"])
		if stage == "done": when = "%s work" % ["Rough", "Good", "Mint"][clampi(int(o.get("grade", 1)), 0, 2)] + (", late" if late else "")
		if stage == "sent": when = "Mailed. Pays when they come in" if int(G.state.day) >= int(o.get("back", 0)) else "Mailed. Pays tomorrow"
		v.add_child(UIKit.label("%s  ·  %s gold" % [when, Coin.s(G.repair_fee(o))], "Warn" if late else "Soft"))
		if stage == "in":
			var c: Dictionary = o.card
			var rb := UIKit.button("Restore", func(): Jobs.open(hud, _table(), Jobs.restore(_table(), c)), "Small"); rb.disabled = not G.can_pay(G.restore_cost()) or _table().is_empty()
			rb.tooltip_text = "Restore it at the bench. 1 gel and 1 paper." if not rb.disabled else ("Needs 1 gel and 1 paper." if not _table().is_empty() else "Needs a Restoration Table."); rb.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(rb)
		elif stage == "done":
			var mb := UIKit.button("Mail back", func(): G.mail_repair(o); Sfx.play("paper", 0.6), "GoldButton"); mb.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(mb)
		else: row.add_child(UIKit.chip("Mailed"))
		list.add_child(cd[0])
	r.add_child(UIKit.fill(list, 40 if all or G.worn_cards().is_empty() else 76))      # takes the room there is, and scrolls past it

func _table() -> Dictionary:
	## The Restoration Table to work a repair at: this one, or the first in the shop.
	if String(b.get("type", "")) == "restoration_table": return b
	for t in G.state.buildings:
		if String(t.type) == "restoration_table": return t
	return {}

func _restore(r: VBoxContainer) -> void:
	_repairs(r)                                                       # 0.90.0: customers' cards first
	var wc := G.worn_cards()
	if wc.is_empty(): return
	r.add_child(UIKit.section("Your worn cards: %d" % wc.size()))
	var g := grid(9)
	for c in wc:
		var th := CardThumb.new().setup(c, "card", "W"); th.disabled = not G.can_pay(G.restore_cost())      # 0.90.0: the cards you bought worn, before
		th.pressed.connect(func(): Jobs.open(hud, b, Jobs.restore(b, c))); g.add_child(th)      # 0.88.0: the card goes on the bench, to be restored by hand
	r.add_child(UIKit.scroll(g, Vector2(0, 54)))

func _mail(r: VBoxContainer) -> void:
	var os := G.mail_orders()
	r.add_child(UIKit.section("Orders by blimp", UIKit.label("%d sent so far" % int(G.state.stats.get("mail", 0)), "Soft")))
	var list := UIKit.vbox(3)
	for o in os:
		var m := G.mail_match(o); var can: bool = m.size() >= int(o.n); var left: int = int(o.due) - int(G.state.day)
		var cd := UIKit.card(0); var row := UIKit.hbox(6); cd[1].add_child(row)
		var v := UIKit.vbox(0); v.size_flags_horizontal = Control.SIZE_EXPAND_FILL; row.add_child(v)
		v.add_child(UIKit.label("%s wants %s" % [String(o.who), G.mail_words(o)], "", true))
		var ms := G.mail_split(o, m)
		v.add_child(UIKit.label(("Pays %s: market %s + tip %s.  " % [Coin.s(int(ms[0]) + int(ms[1])), Coin.s(int(ms[0])), Coin.s(int(ms[1]))] if can else "You can spare %d of %d.  " % [m.size(), int(o.n)]) + ("Last day." if left <= 0 else "%d more day%s." % [left, "" if left == 1 else "s"]), "Soft" if can else "Warn", true))
		var sb := UIKit.button("Send", func(): Sfx.play("coin") if G.send_mail(o) > 0 else Sfx.play("error"), "GoldButton"); sb.disabled = not can; sb.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(sb)
		list.add_child(cd[0])
	r.add_child(UIKit.fill(list, 60))                                         # 0.70.0: the orders scroll: with several in, they pushed the note below out of the window
	r.add_child(UIKit.note("Sends spare cards only. Pays the market price, plus a tip."))

func _auction(r: VBoxContainer) -> void:
	var cap := G.lot_cap(); var up: Array = G.lots(); var last: Array = G.state.get("auction_last", [])
	r.add_child(UIKit.section("Tonight's lots: %d of %d" % [up.size(), cap], UIKit.label("%d sold so far" % int(G.state.stats.get("auctions", 0)), "Soft")))
	if not last.is_empty(): r.add_child(UIKit.note("Last night: " + ", ".join(last.map(func(x): return "%s for %s gold" % [String(x[0]), Coin.s(int(x[1]))])) + ".", "Green"))
	r.add_child(UIKit.note("Click a card to list it or take it down (L: listed). Bidding ends overnight."))
	var g := grid(9); var cards: Array = G.state.cards.filter(func(c): return c.get("lot", false) or (G.card_free(c) and not c.get("worn", false))); cards.sort_custom(func(x, y): return G.card_value(x) > G.card_value(y))
	if cards.is_empty(): g.add_child(UIKit.label("You have no spare cards to auction.", "Soft"))
	for c in cards:
		var th := CardThumb.new().setup(c, "card", "L" if c.get("lot", false) else ""); th.disabled = not c.get("lot", false) and up.size() >= cap
		th.pressed.connect(func(): c["lot"] = not c.get("lot", false); G.changed.emit()); g.add_child(th)
	r.add_child(UIKit.fill(g))

func _pick(r: VBoxContainer, flag: String, mark: String, cap: int, head: String, about: String) -> void:
	## A fixture that holds some of your cards (the window, the cellar): click a card to put it in or take it out.
	var inside: Array = G.state.cards.filter(func(c): return c.get(flag, false))
	r.add_child(UIKit.section(head % [inside.size(), cap])); r.add_child(UIKit.note(about))
	var g := grid(9); var cards: Array = G.state.cards.filter(func(c): return c.get(flag, false) or (G.card_free(c) and not c.get("worn", false))); cards.sort_custom(func(x, y): return G.card_value(x) > G.card_value(y))
	if cards.is_empty(): g.add_child(UIKit.label("You have no spare cards.", "Soft"))
	for c in cards:
		var th := CardThumb.new().setup(c, "card", mark if c.get(flag, false) else ""); th.disabled = not c.get(flag, false) and inside.size() >= cap
		th.pressed.connect(func(): c[flag] = not c.get(flag, false); G.changed.emit()); g.add_child(th)
	r.add_child(UIKit.fill(g))

func _rival(r: VBoxContainer) -> void:
	## The other card shop on the square: the week's race, what is on their shelves, and, one day, the deeds.
	var rv := G.rival(); var mine := G.rival_mine(); var theirs := G.rival_theirs(); var top: float = maxf(1.0, maxf(float(rv.target), float(mine)))
	if rv.owned:
		r.add_child(UIKit.section("Your second branch")); r.add_child(UIKit.note("Corvin runs it: %s gold each morning." % Coin.s(G.branch_income()), "Green"))
	else:
		var dl := G.rival_days_left(); r.add_child(UIKit.section("This week's sales", UIKit.label("%d day%s left" % [dl, "" if dl == 1 else "s"], "Soft")))
		for row in [["You", mine, "bar_xp"], ["Vellum & Vane", theirs, "bar_hp"]]:
			var hb := UIKit.hbox(6); r.add_child(hb); var nl := UIKit.label(String(row[0])); nl.custom_minimum_size.x = 96; hb.add_child(nl)
			var bar := UIKit.bar(String(row[2]), 100, 9); bar.size_flags_horizontal = Control.SIZE_EXPAND_FILL; bar.size_flags_vertical = Control.SIZE_SHRINK_CENTER; bar.value = float(row[1]) / top; hb.add_child(bar)
			var vl := UIKit.label("%s gold" % Coin.s(int(row[1])), "Soft"); vl.custom_minimum_size.x = 76; vl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT; hb.add_child(vl)
		r.add_child(UIKit.note("Their target this week: %s gold. Beat it for reputation.  Won %d, lost %d." % [Coin.s(int(rv.target)), int(rv.wins), int(rv.losses)]))
	r.add_child(UIKit.section("For sale today"))
	var list := UIKit.vbox(3)
	if G.rival_stock().is_empty(): list.add_child(UIKit.note("Sold out. More tomorrow."))
	for o in G.rival_stock():
		var cd := UIKit.card(0); var row2 := UIKit.hbox(6); cd[1].add_child(row2)
		var th := CardThumb.new().setup(o.card, "card", ""); th.mouse_filter = Control.MOUSE_FILTER_IGNORE; row2.add_child(th)
		var v := UIKit.vbox(0); v.size_flags_horizontal = Control.SIZE_EXPAND_FILL; v.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row2.add_child(v)
		v.add_child(UIKit.label("%s %s" % [String(DB.RARITY[int(o.card.v)]), String(DB.species[o.card.sp].name)])); v.add_child(UIKit.label("Worth %s in your shop" % Coin.s(G.card_value(o.card)), "Soft"))
		var bb := UIKit.button("Buy for %s" % Coin.s(int(o.price)), func(): Sfx.play("coin") if G.buy_rival_card(o) else Sfx.play("error"), "Small"); bb.disabled = G.funds() < Coin.q(int(o.price)); bb.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row2.add_child(bb)
		list.add_child(cd[0])
	r.add_child(UIKit.fill(list))
	if not rv.owned:
		var why := G.can_buy_rival(); var brow := UIKit.hbox(8); r.add_child(brow)
		var ob := UIKit.button("Buy them out: %s gold" % Coin.s(DB.RIVAL_PRICE), func(): if G.buy_rival(): Sfx.play("win"), "GoldButton"); ob.disabled = why != ""; brow.add_child(ob)
		if why != "": var wl := UIKit.label(why, "Soft", true); wl.size_flags_horizontal = Control.SIZE_EXPAND_FILL; brow.add_child(wl)

var set_name := ""
var set_pick := []
func _sets(r: VBoxContainer) -> void:
	## A set of your own: a name, six creatures, a print run. Two days later the packs arrive and the town comes for launch day.
	var run := G.set_run(); var done: Array = G.my_sets()
	if not run.is_empty():
		var dl: int = int(run.due) - int(G.state.day)
		r.add_child(UIKit.section("At the printer")); r.add_child(UIKit.label("%s: %d packs, worth about %s gold each." % [String(run.name), int(run.packs), Coin.s(G.good_price("booster", int(run.worth)))], "", true))
		r.add_child(UIKit.note("They arrive %s. Launch day is twice as busy: have a Goods Rack ready." % ("tomorrow morning" if dl <= 1 else "in %d days" % dl), "Green"))
	else:
		set_pick = set_pick.filter(func(sp): return G.set_species().any(func(c): return c.sp == sp))
		r.add_child(UIKit.section("Design a set", UIKit.label("%d of %d creatures chosen" % [set_pick.size(), DB.SET_SIZE], "Soft")))
		var le := LineEdit.new(); le.text = set_name; le.placeholder_text = "Name the set"; le.max_length = 22; le.text_changed.connect(func(t): set_name = t); r.add_child(le)
		var g := grid(9)
		for c in G.set_species():
			var on: bool = set_pick.has(c.sp); var th := CardThumb.new().setup(c, "card", "P" if on else ""); th.disabled = not on and set_pick.size() >= DB.SET_SIZE
			th.pressed.connect(func():
				if on: set_pick.erase(c.sp)
				else: set_pick.append(c.sp)
				rebuild()); g.add_child(th)
		r.add_child(UIKit.fill(g))
		if set_pick.size() == DB.SET_SIZE:
			var crow := UIKit.hbox(8); r.add_child(crow); crow.add_child(UIKit.cost_row(G.set_cost(set_pick))); crow.add_child(UIKit.spacer())
			crow.add_child(UIKit.label("%d packs at about %s gold" % [G.set_packs(), Coin.s(G.good_price("booster", G.set_worth(set_pick)))], "Soft"))
		var why := G.set_why(set_name, set_pick); var prow := UIKit.hbox(8); r.add_child(prow)
		var pb := UIKit.button("Send it to the printer", func():
			if G.commission_set(set_name, set_pick): Sfx.play("reward"); set_pick = []; set_name = ""
			else: Sfx.play("error"); rebuild(), "GoldButton"); pb.disabled = why != "" and why != "Give the set a name."; prow.add_child(pb)
		var wl2 := UIKit.label(why if why != "" else "The packs arrive in two days. Creatures marked P are in the set.", "Soft", true); wl2.size_flags_horizontal = Control.SIZE_EXPAND_FILL; prow.add_child(wl2)
	if not done.is_empty(): r.add_child(UIKit.note("Released: " + ", ".join(done.map(func(x): return "%s (day %d)" % [String(x.name), int(x.day)])) + "."))

func _seal(r0: VBoxContainer) -> void:
	## Five Commons and a Rare you printed, sealed together into a booster pack. (0.88.0: the zone boosters sealed from essence are gone.)
	_seal_spare(r0)

func _seal_spare(r0: VBoxContainer) -> void:
	## Sealing by hand: five Commons and a Rare, shown before they go in. 1.0.2: a pack needs its Rare, and is worth a good deal more for it.
	var spare := G.spare_for_packs(); var n: int = G.packs_possible()
	r0.add_child(UIKit.section("Seal a pack by hand", UIKit.label("%d waiting to sell" % G.boosters().size(), "Soft")))
	var r := UIKit.vbox(4); r0.add_child(UIKit.fill(r))
	r.add_child(UIKit.note("A pack is %d Common cards and %d Rare card, printed and in stock." % [G.PACK_COMMONS, G.PACK_RARES]))
	if n < 1: r.add_child(UIKit.note(G.pack_need_words(), "Warn")); return
	var g := grid(6); var worth := 0
	for c in spare:
		var th := CardThumb.new().setup(c, "card", ""); th.disabled = true; g.add_child(th); worth += G.card_value(c)
	r.add_child(g)
	r.add_child(UIKit.label("Sold one by one: about %s gold. As a pack: %s gold in one sale." % [Coin.s(worth), Coin.s(G.good_price("booster", G.pack_worth(spare)))], "", true))
	var row := UIKit.hbox(6); r.add_child(row)
	var hand := UIKit.button("Seal it by hand", func(): _seal_by_hand(), "GoldButton"); hand.tooltip_text = "Seal the pack yourself. A good seal adds up to 20% to its price."; row.add_child(hand)
	row.add_child(UIKit.button("Seal this pack", func(): if G.seal_pack() > 0: Sfx.play("seal", 1.0), "Small"))
	if n > 1: row.add_child(UIKit.button("Seal all %d packs" % n, func():
		while G.seal_pack() > 0: pass
		Sfx.play("seal", 1.0), "Small"))
	if G.rack_level() < 1: r.add_child(UIKit.note("Packs sell from a Goods Rack. Build one.", "Warn"))

func _rack(r: VBoxContainer) -> void:
	## What is on the rack, what each thing sells for, and a switch to keep a kind back.
	var made_at := {"sleeves": "Sleeve Cutter", "binder": "Binder Bench", "playmat": "Mat Loom", "booster": "Pack Sealer", "spellcard": "Card Press"}
	r.add_child(UIKit.section("On the rack", UIKit.label("Sold today: %d" % int(G.today().get("goods", 0)), "Soft")))
	var list := UIKit.vbox(3)
	for k in DB.GOODS_ORDER:
		var n := G.goods_count(k); var held := G.goods_held(k)
		var cd := UIKit.card(0); var row := UIKit.hbox(6); cd[1].add_child(row); row.add_child(UIKit.icon_rect(k if k != "spellcard" else "deck"))
		var v := UIKit.vbox(0); v.size_flags_horizontal = Control.SIZE_EXPAND_FILL; row.add_child(v)
		v.add_child(UIKit.label("%s  x%d" % [String(DB.GOODS_NAME[k]), n], "" if n > 0 else "Soft"))
		var words := "%s gold each" % Coin.s(G.good_price(k))
		if k == "booster":
			var ps: Array = G.boosters(); words = "Priced by what is inside" if ps.is_empty() else ("%s to %s gold, by what is inside" % [Coin.s(G.good_price(k, ps.min())), Coin.s(G.good_price(k, ps.max()))])
		if k == "spellcard": words = "Your spares. 4 to 25 gold each"
		v.add_child(UIKit.label(words if n > 0 else ("No spares. Print copies in Cards (C)." if k == "spellcard" else "None. Made at a %s." % String(made_at[k])), "Soft"))
		var hb := UIKit.button("Sell" if held else "Stop selling", func(): G.hold_goods(k, not held), "Small"); hb.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		hb.tooltip_text = "Not for sale. Customers cannot buy these." ; row.add_child(hb); list.add_child(cd[0])
	r.add_child(UIKit.fill(list))
	r.add_child(UIKit.note("Customers add an item to a card, or come in for goods alone."))

func _bin(r: VBoxContainer) -> void:
	## The Bargain Bin: what is in it, and two buttons to fill and empty it.
	G.bin_tidy(); var inside := G.bin_cards(); var cap := G.bin_cap(); var worth := 0
	for c in inside: worth += G.bin_price(c)
	r.add_child(UIKit.section("In the bin: %d of %d" % [inside.size(), cap], UIKit.label("Sold from it today: %d" % int(G.today().get("bin", 0)), "Soft")))
	r.add_child(UIKit.note("Cards here sell at half price, %s gold for all of them. A customer who finds nothing in the cases, or finds it too expensive, takes one. Collectors and patrons never do. Cards marked B are in the bin." % Coin.s(worth)))
	var tools := UIKit.hbox(4); r.add_child(tools)
	var fb := UIKit.button("Fill with spare copies", func():
		if G.bin_fill() == 0: G.toast.emit("Nothing to add. You have no spare Common or Uncommon copies.", "house"), "Small"); fb.disabled = inside.size() >= cap; fb.tooltip_text = "Adds spare Commons and Uncommons, cheapest first. You keep one of each."; tools.add_child(fb)
	var eb := UIKit.button("Empty the bin", func(): G.bin_empty(), "Small"); eb.disabled = inside.is_empty(); tools.add_child(eb)
	var g := grid(9); var cards: Array = G.state.cards.filter(func(c): return c.get("bin", false) or (G.card_free(c) and not c.get("worn", false))); cards.sort_custom(func(x, y): return G.card_value(x) < G.card_value(y) if x.get("bin", false) == y.get("bin", false) else x.get("bin", false))
	if cards.is_empty(): g.add_child(UIKit.label("You have no spare cards.", "Soft"))
	for c in cards:
		var th := CardThumb.new().setup(c, "card", "B" if c.get("bin", false) else ""); th.disabled = not c.get("bin", false) and inside.size() >= cap
		th.pressed.connect(func(): c["bin"] = not c.get("bin", false); G.changed.emit()); g.add_child(th)
	r.add_child(UIKit.fill(g))

func _snacks(r: VBoxContainer) -> void:
	## The Snack Bar: what it has sold, what it sells from, and how much food to keep back for the staff.
	var t := G.today(); var on := G.snacks_on(); var spare: int = max(0, G.count("food") - G.snack_keep())
	r.add_child(UIKit.section("Snacks", UIKit.chip("Selling" if on and spare > 0 else ("No meals to spare" if on else "Closed"), "Good" if on and spare > 0 else "Warn")))
	var figs := UIKit.hbox(14); r.add_child(figs)
	for f in [[str(int(t.get("snacks", 0))), "sold today"], [Coin.s(int(t.get("snacks", 0)) * G.snack_price()), "gold today"], [Coin.s(G.snack_price()), "gold each"], [str(spare), "meals to sell"]]: figs.add_child(UIKit.stat(String(f[0]), String(f[1])))
	var cd := UIKit.card(2); r.add_child(cd[0]); var row := UIKit.hbox(6); cd[1].add_child(row)
	var v := UIKit.vbox(-2); v.size_flags_horizontal = Control.SIZE_EXPAND_FILL; row.add_child(v); v.add_child(UIKit.label("Keep for the staff")); v.add_child(UIKit.label("Meals below this are never sold. You have %d." % G.count("food"), "Caption"))
	var less := UIKit.button("-", func(): G.state["snack_keep"] = max(0, G.snack_keep() - 5); G.changed.emit(), "Small"); less.disabled = G.snack_keep() <= 0; less.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(less)
	var kl := UIKit.label(str(G.snack_keep()), "Strong"); kl.custom_minimum_size.x = 22; kl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; row.add_child(kl)
	var more := UIKit.button("+", func(): G.state["snack_keep"] = min(60, G.snack_keep() + 5); G.changed.emit(), "Small"); more.disabled = G.snack_keep() >= 60; more.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(more)
	r.add_child(UIKit.button("Stop selling snacks" if on else "Start selling snacks", func(): G.state["snacks_off"] = on; G.changed.emit(), "Small"))
	r.add_child(UIKit.note("Customers often stop for a snack on the way in: 1 meal each. Fed, they are %d%% likelier to buy and wait %d%% longer." % [int(round((float(DB.SNACK_BUY) - 1.0) * 100.0)), int(round((float(DB.SNACK_WAIT) - 1.0) * 100.0))]))      # 0.90.0

func _decks(r: VBoxContainer) -> void:
	## The Deck Table: one element is featured, and its cards sell for more.
	var now := G.feature(); var why := G.feature_why(); var gain := int(round(G.feature_gain() * 100.0))
	r.add_child(UIKit.section("Featured element", UIKit.label(("%s: +%d%%" % [String(DB.ELEMENT[now][0]), gain]) if now != "" else "None chosen", "Soft" if now != "" else "Warn")))
	r.add_child(UIKit.note("Featured cards sell for %d%% more. Change once a day." % gain))
	var g := GridContainer.new(); g.columns = 4; g.add_theme_constant_override("h_separation", 4); g.add_theme_constant_override("v_separation", 4); r.add_child(g)
	for e in DB.ELEMENT:
		var n := G.feature_count(String(e))
		var bt := UIKit.button("%s (%d)" % [String(DB.ELEMENT[e][0]), n], func(): Sfx.play("ui_click") if G.set_feature(String(e)) else Sfx.play("error"), "Pill"); bt.toggle_mode = true; bt.set_pressed_no_signal(String(e) == now)
		bt.disabled = why != "" and String(e) != now; bt.custom_minimum_size.x = 84; bt.tooltip_text = "%d %s cards are on sale now." % [n, String(DB.ELEMENT[e][0])] + ("" if why == "" else "\n" + why); g.add_child(bt)
	r.add_child(UIKit.note("" if why == "" else why))

func _tradein(r: VBoxContainer) -> void:
	## Today's trade-ins: cards in good condition, bought for less than they are worth.
	var os := G.trade_ins()
	r.add_child(UIKit.section("Offered today", UIKit.label("%d left" % os.size(), "Soft")))
	var list := UIKit.vbox(3)
	if os.is_empty(): list.add_child(UIKit.note("No more today. More tomorrow."))
	for o in os:
		var cd := UIKit.card(0); var row := UIKit.hbox(6); cd[1].add_child(row)
		var th := CardThumb.new().setup(o.card, "card"); th.mouse_filter = Control.MOUSE_FILTER_IGNORE; row.add_child(th)
		var v := UIKit.vbox(0); v.size_flags_horizontal = Control.SIZE_EXPAND_FILL; v.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(v)
		v.add_child(UIKit.label("%s %s" % [String(DB.RARITY[int(o.card.v)]), String(DB.species[o.card.sp].name)]))
		var far: bool = not G.town(String(o.isle)).found
		var from := UIKit.hbox(4); v.add_child(from); from.add_child(UIKit.label("Worth %s  ·  %s" % [Coin.s(G.card_value(o.card)), String(DB.biome_info(String(o.isle)).name)], "Soft"))
		if far: var nc := UIKit.chip("Not reached yet", "Warn"); nc.tooltip_text = "This card comes from a zone you have not been to."; from.add_child(nc)
		var bb := UIKit.button("Buy for %s" % Coin.s(int(o.ask)), func(): Sfx.play("coin") if G.buy_trade_in(o) else Sfx.play("error"), "GoldButton"); bb.disabled = G.funds() < Coin.q(int(o.ask)); bb.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(bb)
		list.add_child(cd[0])
	r.add_child(UIKit.fill(list))
	r.add_child(UIKit.note("Trade-ins cost %d to %d%% of a card's worth and go straight into a case." % [int(float(DB.TRADE_IN[0]) * 100.0), int(float(DB.TRADE_IN[1]) * 100.0)]))

func _vending(r: VBoxContainer) -> void:
	## The Vending Machine: packs in stock, what it sells in a night, and what it sold last night.
	var packs: Array = G.boosters(); var last: Array = G.state.get("vend_last", [0, 0]); var off: bool = b.get("off", false)
	r.add_child(UIKit.section("Sealed packs", UIKit.chip("Switched off" if off else ("Stocked" if not packs.is_empty() else "Empty"), "Warn" if off or packs.is_empty() else "Good")))
	var figs := UIKit.hbox(14); r.add_child(figs)
	for f in [[str(packs.size()), "packs in stock"], [str(int(DB.VEND_NIGHT) * int(b.get("lvl", 1))), "sold a night at most"], [str(int(last[0])), "sold last night"], [Coin.s(int(last[1])), "gold last night"]]: figs.add_child(UIKit.stat(String(f[0]), String(f[1])))
	r.add_child(UIKit.button("Switch on" if off else "Switch off", func(): b["off"] = not off; G.changed.emit(), "Small"))
	r.add_child(UIKit.note("Sells packs overnight, no staff needed. Packs come from the Pack Sealer."))

func _stall(_r: VBoxContainer) -> void: pass      # the case has its own page: _case()

var case_filter := "All"
var case_sort := "Most valuable"
const CASE_FILTERS := ["All", "Spare copies", "Rare and up"]
const CASE_SORTS := ["Most valuable", "Cheapest", "By zone"]
const CASE_REFILL := [["off", "Leave empty", "A sold card leaves an empty slot until you fill it."], ["dupes", "Refill: spares", "Refills from your spare copies, cheapest first. You always keep one of each card."], ["best", "Refill: most valuable", "Refills with the most valuable card in your binder."]]

func _priced(c: Dictionary, mark: String, act: Callable, tip: String) -> Control:
	## One card with its ticket under it.
	var v := UIKit.vbox(0); var th := CardThumb.new().setup(c, "card", mark); th.tooltip_text += "\nTicket: %s gold\n%s" % [Coin.s(G.ticket(c)), tip]
	th.pressed.connect(act); v.add_child(th)
	var pl := UIKit.label(Coin.s(G.ticket(c)), "Gold" if int(c.v) >= 2 else "Soft"); pl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; pl.custom_minimum_size = Vector2(40, 10); v.add_child(pl)
	return v

func _case() -> void:
	## The display case, as two things side by side: what is in it, and the binder it is filled from. A click moves a card across.
	G.cases_tidy()
	var inside: Array = G.case_cards(b); var cap := G.case_cap(b); var room := cap - inside.size()
	var cols := columns([352, 0]); var left: VBoxContainer = cols[0]; var right: VBoxContainer = cols[1]
	# ---------------------------------------------------------------- in the case
	var worth := 0
	for c in inside: worth += G.ticket(c)
	var book: bool = b.type == "singles_binder"                         # the same page serves the Singles Binder: more slots, Commons and Uncommons only
	left.add_child(UIKit.section("In this binder" if book else "In this case", UIKit.label("%d of %d slots  ·  total price %s gold" % [inside.size(), cap, Coin.s(worth)], "Soft" if room > 0 else "Warn")))
	var g := grid(8)
	for i in cap:
		if i < inside.size():
			var c: Dictionary = inside[i]
			g.add_child(_priced(c, "", func(): G.case_take(c); Sfx.play("ui_click", 0.6); G.changed.emit(), "Click to take it back into the binder." if not c.get("held", false) else "A customer has this one in hand."))
		else:
			var hole := UIKit.vbox(0); var e := CardThumb.new().setup({}, "empty"); e.disabled = true; e.tooltip_text = "An empty slot. Click a card in the binder to put it here."; hole.add_child(e)
			var gap := Control.new(); gap.custom_minimum_size = Vector2(40, 10); hole.add_child(gap); g.add_child(hole)
	if cap > 16: left.add_child(UIKit.scroll(g, Vector2(346, 106)))      # more than two rows: they scroll
	else: left.add_child(g)
	var fill := UIKit.hbox(4); left.add_child(fill); fill.add_child(UIKit.label("Fill with", "Soft"))
	for o in [["dupes", "Spare copies", "Only cards you have more than one of, cheapest first. You keep one of each."], ["cheap", "Cheapest", "The cheapest cards in the binder."], ["best", "Most valuable", "The most valuable cards in the binder."]]:
		var qb := UIKit.button(String(o[1]), func():
			if G.case_fill(b, String(o[0])) == 0: G.toast.emit("Nothing to add. The binder has no cards of that kind.", "house")
			G.changed.emit(), "Small"); qb.disabled = room <= 0; qb.tooltip_text = String(o[2]); fill.add_child(qb)
	left.add_child(UIKit.section("When a card sells"))
	var rr := UIKit.hbox(3); left.add_child(rr); var how := String(b.get("refill", "off"))
	for o in CASE_REFILL:
		var rb := UIKit.button(String(o[1]), func(): b["refill"] = String(o[0]); G.case_refill(); G.changed.emit(), "Pill"); rb.toggle_mode = true; rb.set_pressed_no_signal(how == String(o[0])); rb.tooltip_text = String(o[2]); rr.add_child(rb)
	var tools := UIKit.hbox(4); left.add_child(tools)
	var eb := UIKit.button("Empty it" if book else "Empty the case", func():
		for c in G.case_cards(b): G.case_take(c)
		b["refill"] = "off"; G.changed.emit(), "Small"); eb.disabled = inside.is_empty(); eb.tooltip_text = "Takes every card back into the binder, and stops refilling."; tools.add_child(eb)
	var lb := UIKit.button("Lit" if b.get("lights", false) else "Add lighting", func(): if G.buy_case_lights(b): Sfx.play("build", 0.7), "Small")
	lb.icon = DB.icon("check") if b.get("lights", false) else null; lb.disabled = b.get("lights", false) or not G.can_pay(DB.CASE_LIGHTS); lb.tooltip_text = "Cards in a lit case sell for 8% more." + ("" if b.get("lights", false) else "\nCosts " + G.cost_words(DB.CASE_LIGHTS) + ".")
	if not book: tools.add_child(lb)
	if int(b.lvl) < 3:
		var uc := G.upgrade_cost(b); var more: int = G.case_cap_at(b, int(b.lvl) + 1) - cap
		var ub := UIKit.button(("Upgrade (+%d slots)" if book else "Upgrade case (+%d slots)") % more, func(): if G.pay(uc): b.lvl = int(b.lvl) + 1; Sfx.play("build"); hud.world.town.restyle(b); G.changed.emit(), "Small")
		ub.disabled = not G.can_pay(uc); ub.tooltip_text = "Costs " + G.cost_words(uc) + "."; tools.add_child(ub)
	# ---------------------------------------------------------------- the binder
	var spare: Array = G.binder()
	if book: spare = spare.filter(func(c): return G.case_takes(b, c))
	var n_all := spare.size()
	match case_filter:
		"Spare copies": spare = spare.filter(func(c): return G.is_spare_copy(c))
		"Rare and up": spare = spare.filter(func(c): return int(c.v) >= 2)
	match case_sort:
		"Most valuable": spare.sort_custom(func(x, y): return G.card_value(x) > G.card_value(y))
		"Cheapest": spare.sort_custom(func(x, y): return G.card_value(x) < G.card_value(y))
		"By zone": spare.sort_custom(func(x, y): return String(DB.species[x.sp].biome) < String(DB.species[y.sp].biome) if DB.species[x.sp].biome != DB.species[y.sp].biome else G.card_value(x) > G.card_value(y))
	right.add_child(UIKit.section("Commons and Uncommons" if book else "Your binder", UIKit.label("%d free to sell" % n_all, "Soft")))
	var fr := UIKit.hbox(3); right.add_child(fr)
	for f in CASE_FILTERS:
		var fb := UIKit.button(f, func(): case_filter = f; rebuild(), "Pill"); fb.toggle_mode = true; fb.set_pressed_no_signal(case_filter == f); fr.add_child(fb)
	var bg := grid(5)
	for c in spare:
		var mark: String = "2+" if G.is_spare_copy(c) else ""
		bg.add_child(_priced(c, mark, func():
			if G.case_put(b, c): Sfx.play("ui_click", 0.6); G.changed.emit()
			else: G.toast.emit("This case is full. Upgrade it or build another.", "house"), "Click to put it in the case." if room > 0 else "The case is full."))
	if n_all == 0: right.add_child(UIKit.note("No spare Common or Uncommon cards. Rarer cards go in a Display Case." if book else "No cards. Send cut cards to storage from the Finished Cards bin."))
	elif spare.is_empty(): right.add_child(UIKit.note("None match."))
	else: right.add_child(UIKit.scroll(bg, Vector2(222, 168)))
	var sr := UIKit.hbox(3); right.add_child(sr)
	var sb := UIKit.button("Sorted: %s" % case_sort.to_lower(), func(): case_sort = CASE_SORTS[(CASE_SORTS.find(case_sort) + 1) % CASE_SORTS.size()]; rebuild(), "Small"); sb.tooltip_text = "Click to change the order: most valuable, cheapest, or by zone."; sr.add_child(sb)
	var busy := G.busy_cards()
	if busy > 0: var bl := UIKit.label("%d busy elsewhere" % busy, "Soft"); bl.tooltip_text = "Cards in the Finished Cards bin, a deck, the gallery, the window, the cellar or at auction cannot go in a case."; bl.mouse_filter = Control.MOUSE_FILTER_STOP; sr.add_child(UIKit.spacer()); sr.add_child(bl)

var forge_kind := ""
func _stable(right: VBoxContainer) -> void:
	## Bridle & Barley: the mounts, cheapest first. The dearer, the faster. What you own you can ride; one of them is the one you ride now.
	right.add_child(UIKit.note("Ride outdoors with %s." % G.key_name("mount")))
	var r := UIKit.vbox(3); var mine: Array = G.mounts_owned()
	for m in DB.MOUNTS:
		var id := String(m.id); var own: bool = mine.has(id); var row := UIKit.hbox(6)
		var pic := TextureRect.new(); var at := AtlasTexture.new(); var sz := int(DB.species[id].size); at.atlas = DB.t("creatures/" + id); at.region = Rect2(0, 0, sz, sz); pic.texture = at
		pic.custom_minimum_size = Vector2(34, 30); pic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; pic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED; pic.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST; row.add_child(pic)
		var col := UIKit.vbox(0); col.size_flags_horizontal = Control.SIZE_EXPAND_FILL; row.add_child(col)
		var head := UIKit.hbox(6); col.add_child(head); head.add_child(UIKit.label(String(m.name))); head.add_child(UIKit.label("%d%% faster than on foot" % int(round(float(m.speed) * 100.0)), "Green"))
		col.add_child(UIKit.note(String(m.say)))
		if own:
			var riding_it: bool = G.mount() == id
			var cb := UIKit.button("Yours" if riding_it else "Ride this one", func(): G.choose_mount(id); Sfx.play("ui_click"), "Small"); cb.disabled = riding_it; cb.tooltip_text = "This is the mount you ride." if riding_it else "Make this the mount you ride."; cb.custom_minimum_size.x = 84; cb.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(cb)
		else:
			var cost := {"gold": int(m.price)}; row.add_child(UIKit.cost_row(cost, true))
			var bb := UIKit.button("Buy", func():
				if G.buy_mount(id): Sfx.play("reward", 0.6); G.toast.emit("%s is yours. Press %s out of doors to ride." % [String(m.name), G.key_name("mount")], "house")
				else: Sfx.play("error"), "GoldButton")
			bb.disabled = not G.can_pay(cost); bb.tooltip_text = "You need %s gold." % Coin.s(int(m.price)) if bb.disabled else "Buy the %s." % String(m.name); bb.custom_minimum_size.x = 50; bb.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(bb)
		r.add_child(row)
	right.add_child(UIKit.fill(r))

func _forge(outer: VBoxContainer) -> void:
	## Four kinds of weapon. Pick one: its six grades are listed, each forged from its own materials (0.87.0: not from the one before); below them, honing and the tricks of that kind.
	if forge_kind == "" or not DB.WEAPONS.has(forge_kind): forge_kind = String(G.state.player.weapon)
	var tabs := UIKit.hbox(2)
	if _at_table(): outer.add_child(tabs)
	for w in DB.WEAPON_ORDER:
		var tb := UIKit.button(String({"Sword and Shield": "Sword", "Twin Daggers": "Daggers"}.get(String(DB.WEAPONS[w].name), String(DB.WEAPONS[w].name))), func(): forge_kind = w; rebuild(), "Pill"); tb.toggle_mode = true; tb.set_pressed_no_signal(w == forge_kind)
		tb.icon = DB.icon(String(DB.weapon(w, max(1, G.wbest(w))).icon)); tb.tooltip_text = String(DB.WEAPONS[w].desc) + ("" if G.wbest(w) > 0 else "\nYou do not own one."); tabs.add_child(tb)
	var w := forge_kind; var wd: Dictionary = DB.WEAPONS[w]; var best := G.wbest(w); var lvl := int(G.state.player.level)
	var r := UIKit.vbox(3); var table := _at_table()
	# the axe and pick: the smith makes those too. One row at the head of the list: what you carry, and the next grade
	var tg := G.tool_grade(); var trow := UIKit.hbox(5); trow.add_child(UIKit.big_icon("hammer", 24, false)); var tcol := UIKit.vbox(0); tcol.size_flags_horizontal = Control.SIZE_EXPAND_FILL; trow.add_child(tcol)
	tcol.add_child(UIKit.label("Axe and pick: %s" % String(DB.TOOLS[tg].name).to_lower()))
	if tg < DB.TOOLS.size() - 1:
		var nt: Dictionary = DB.TOOLS[tg + 1]
		tcol.add_child(UIKit.note("%s: %s." % [String(nt.name), G.tool_words(tg + 1)])); tcol.add_child(UIKit.cost_row(nt.cost, true))
		var tbn := UIKit.button("Buy", func():
			if G.buy_tools(): Sfx.play("anvil"); G.toast.emit("Bought: %s." % String(nt.name), "hammer")
			else: Sfx.play("error"), "GoldButton")
		tbn.disabled = not G.can_pay(nt.cost, true); tbn.tooltip_text = (G.rare_hint(nt.cost) if G.rare_hint(nt.cost) != "" else "You are short of something it takes.") if tbn.disabled else "Every tree and rock falls in fewer blows."; tbn.size_flags_vertical = Control.SIZE_SHRINK_CENTER; trow.add_child(tbn)
	else: tcol.add_child(UIKit.note("The best there is: %s." % G.tool_words(tg)))
	if not table: _wares(r, "smith"); _buy_row(r, "ingot", 5, 60); r.add_child(trow); r.add_child(UIKit.section("Hone a weapon")); r.add_child(tabs)
	for g in (range(1, 7) if table else []):
		var it := DB.weapon(w, g); var row := UIKit.hbox(5); row.add_child(UIKit.big_icon(String(it.icon), 24, g > best + 1))
		var col := UIKit.vbox(0); col.size_flags_horizontal = Control.SIZE_EXPAND_FILL; row.add_child(col)
		var nm := UIKit.label(String(it.name)); nm.add_theme_color_override("font_color", DB.GEAR_COL[g].darkened(0.45)); col.add_child(nm)
		col.add_child(UIKit.note("Damage %d" % int(round(float(it.dmg))) + ((",  " + DB.stat_line(it.stats)) if not (it.stats as Dictionary).is_empty() else "")))
		if G.owns_w(w, g):
			if G.state.player.weapon == w and G.wgrade(w) == g: var il := UIKit.label("In hand", "Green"); il.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(il)
			else: var ub := UIKit.button("Equip", func(): G.take_up(w, g); hud.world.player.refresh_weapon(); Sfx.play("ui_open", 0.6), "Small"); ub.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(ub)
		elif g == 1:                                                    # the plain first grade is sold on the square; the rest are forged, each from its own materials
			var sl := UIKit.label("Sold at Hammer & Tongs" if table else "Below", "Soft"); sl.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(sl)
		else:
			col.add_child(UIKit.cost_row(it.cost, true))
			var why := G.forge_why(w, g)
			if lvl < int(it.level): var ll := UIKit.label("Level %d" % int(it.level), "Soft"); ll.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(ll)
			if _at_table():
				var fb := UIKit.button("Forge", func(): _make_weapon(w, g), "GoldButton")
				fb.disabled = why != ""; fb.tooltip_text = why if why != "" else "You forge it yourself at your table."; fb.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(fb)
			else: var tl := UIKit.label("Forge it at your Crafting Table", "Soft"); tl.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(tl)
		r.add_child(row)
	if not G.owns_w(w, 1) and not table:                               # 0.79.0: the first of a kind is always for sale here, for what it has always cost
		var it1 := DB.weapon(w, 1); var brow := UIKit.hbox(5); brow.add_child(UIKit.big_icon(String(it1.icon), 24, false)); var bcol := UIKit.vbox(0); bcol.size_flags_horizontal = Control.SIZE_EXPAND_FILL; brow.add_child(bcol)
		bcol.add_child(UIKit.label(String(it1.name))); bcol.add_child(UIKit.note("Damage %d. %s" % [int(round(float(it1.dmg))), String(wd.desc)])); bcol.add_child(UIKit.cost_row(it1.cost, true))
		var bb1 := UIKit.button("Buy", func(): if G.pay(it1.cost, true): G.add_weapon(w, 1); G.recalc(); Sfx.play("anvil"); G.toast.emit("Bought: %s. Press R to swap weapons." % String(it1.name), "sword"); G.changed.emit(), "GoldButton")
		bb1.disabled = not G.can_pay(it1.cost, true); bb1.size_flags_vertical = Control.SIZE_SHRINK_CENTER; brow.add_child(bb1); r.add_child(brow)
	if best > 0 and not table:
		var hrow := UIKit.hbox(6); var hc := UIKit.vbox(0); hc.size_flags_horizontal = Control.SIZE_EXPAND_FILL; hrow.add_child(hc)
		var l: int = int(G.state.player.wlv[w]); hc.add_child(UIKit.label("Honing: +%d of 5" % (l - 1))); hc.add_child(UIKit.note("+18% damage per honing."))
		if l < 6:
			var cost := {"ore": 6 * l * l, "flint": 3 * l, "gold": 150 * l * l}
			if l >= 3: cost["crystal"] = 4 * (l - 2)
			hc.add_child(UIKit.cost_row(cost, true))
			var hb := UIKit.button("Hone", func(): if G.pay(cost, true): temper_w = w; Sfx.play("anvil", 0.6, 0.08); _tempered()); hb.disabled = not G.can_pay(cost, true); hb.size_flags_vertical = Control.SIZE_SHRINK_CENTER; hrow.add_child(hb)
		else: hrow.add_child(UIKit.label("Fully honed", "Green"))
		r.add_child(hrow)
		for pk in DB.PERKS.get(w, []):
			var prow := UIKit.hbox(6); var has: bool = G.has_perk(pk[0]); var need: bool = int(G.state.player.wlv[w]) < int(pk[3])
			prow.add_child(UIKit.icon_rect("check" if has else ("lock" if need else "star")))
			var pl := UIKit.label("%s: %s" % [pk[1], pk[2]] if not need else "%s: needs honing +%d" % [pk[1], int(pk[3]) - 1], "Soft", true); pl.size_flags_horizontal = Control.SIZE_EXPAND_FILL; pl.custom_minimum_size.x = 200; prow.add_child(pl)
			if not has and not need:
				var pb := UIKit.button("%s gold" % Coin.s(pk[4]), func(): if G.pay({"gold": pk[4]}): G.state.player.perks.append(pk[0]); Sfx.play("anvil"); G.toast.emit("Learned: %s" % pk[1], "sword")); pb.disabled = G.funds() < Coin.q(int(pk[4])); prow.add_child(pb)
			r.add_child(prow)
	outer.add_child(UIKit.fill(UIKit.scroll(r, Vector2(360, 232))))

func _tempered() -> void:
	G.state.player.wlv[temper_w] = int(G.state.player.wlv[temper_w]) + 1
	Sfx.play("reward", 0.6); G.toast.emit("%s honed: +18%% damage." % String(DB.WEAPONS[temper_w].name), "sword"); G.changed.emit()

func _study(r: VBoxContainer) -> void:
	r.add_child(UIKit.label("Studies are permanent. %d of %d funded." % [G.state.studies.size(), DB.STUDIES.size()], "Soft"))
	var list := UIKit.vbox(2)
	for st in DB.STUDIES:
		var row := UIKit.hbox(6); var done: bool = G.state.studies.has(st[0]); var locked: bool = int(st[4]) > int(G.state.hall_level)
		row.add_child(UIKit.icon_rect("check" if done else ("lock" if locked else "book")))
		var col := UIKit.vbox(0); col.size_flags_horizontal = Control.SIZE_EXPAND_FILL; row.add_child(col)
		col.add_child(UIKit.label(st[1], "Soft" if locked else "")); col.add_child(UIKit.label(("Needs shop level %d" % st[4]) if locked else st[2], "Soft", true))
		if not done and not locked:
			var bb := UIKit.button("%s gold" % Coin.s(st[3]), func(): if G.pay({"gold": st[3]}): G.state.studies.append(st[0]); G.recalc(); Sfx.play("reward", 0.7); G.flag("study"); G.toast.emit("Study complete: %s" % st[1], "book"), "GoldButton")
			bb.disabled = G.funds() < Coin.q(int(st[3])); row.add_child(bb)
		list.add_child(row); list.add_child(HSeparator.new())
	r.add_child(UIKit.fill(list))

func _bounty(r: VBoxContainer) -> void:
	r.add_child(UIKit.label("Jobs change every morning. %d completed so far." % G.state.stats.bounties, "Soft"))
	for bo in G.bounties():
		var row := UIKit.hbox(6); var s = DB.species[bo.sp]
		var p := PanelContainer.new(); p.theme_type_variation = "Inset"; p.size_flags_horizontal = Control.SIZE_EXPAND_FILL; row.add_child(p)
		var col := UIKit.vbox(0); p.add_child(col)
		if bo.kind == "deliver": col.add_child(UIKit.label("Wanted: a %s%s card" % [("%s or better " % DB.RARITY[bo.v]) if int(bo.v) > 0 else "", s.name], "", true))
		else: col.add_child(UIKit.label("Hunt: %d %s  (%d so far)" % [bo.n, s.name, bo.prog], "", true))
		col.add_child(UIKit.icon_label("gold", "%s   %s" % [Coin.s(bo.reward), DB.biome_info(s.biome).name], "Soft"))
		var can: bool = not bo.done and ((bo.kind == "deliver" and G.bounty_card(bo) != null) or (bo.kind == "hunt" and int(bo.prog) >= int(bo.n)))
		var bb := UIKit.button("Paid" if bo.done else "Claim", func(): if G.claim_bounty(bo): Sfx.play("coin"), "GoldButton"); bb.disabled = not can; row.add_child(bb)
		r.add_child(row)

# ------------------------------------------------------------------ 0.73.0: the Crafting Table: your own weapons and armor, made by hand
static var craft_tab := "weapons"
func _at_table() -> bool: return shop == "" and String(b.get("type", "")) == "craft_table"
func _craft(r: VBoxContainer) -> void:
	var tabs := UIKit.hbox(2); r.add_child(tabs)
	for t in [["weapons", "Weapons"], ["armor", "Armor"], ["tools", "Tools"]]:
		var tb := UIKit.button(String(t[1]), func(): craft_tab = String(t[0]); rebuild(), "Pill"); tb.toggle_mode = true; tb.set_pressed_no_signal(craft_tab == String(t[0])); tabs.add_child(tb)
	tabs.add_child(UIKit.spacer()); var nl := UIKit.label("Good work saves materials", "Soft"); nl.tooltip_text = "Good work gives back %d%% of the materials. Great work gives back %d%%." % [int(DB.CRAFT_BACK[1] * 100), int(DB.CRAFT_BACK[2] * 100)]; nl.mouse_filter = Control.MOUSE_FILTER_STOP; tabs.add_child(nl)
	if craft_tab == "weapons": _forge(r)
	elif craft_tab == "tools": _tools(r)
	else: _gear(r)
func _tools(r: VBoxContainer) -> void:
	## The axe and pick: what you carry, and the next grade, made here from metal and wood.
	var tg := G.tool_grade(); var row := UIKit.hbox(5); row.add_child(UIKit.big_icon("hammer", 24, false)); var col := UIKit.vbox(0); col.size_flags_horizontal = Control.SIZE_EXPAND_FILL; row.add_child(col)
	col.add_child(UIKit.label("Axe and pick: %s" % String(DB.TOOLS[tg].name).to_lower())); col.add_child(UIKit.note("Now: %s." % G.tool_words(tg)))
	r.add_child(row)
	if tg >= DB.TOOLS.size() - 1: r.add_child(UIKit.note("The best there is.")); return
	var nt: Dictionary = DB.TOOLS[tg + 1]; var cost := DB.tool_craft(tg + 1)
	var row2 := UIKit.hbox(5); row2.add_child(UIKit.big_icon("hammer", 24, false)); var col2 := UIKit.vbox(0); col2.size_flags_horizontal = Control.SIZE_EXPAND_FILL; row2.add_child(col2)
	col2.add_child(UIKit.label(String(nt.name))); col2.add_child(UIKit.note("%s." % G.tool_words(tg + 1))); col2.add_child(UIKit.cost_row(cost, true))
	var mb := UIKit.button("Make", func(): _craft_job(String(nt.name), cost, "tool", func() -> bool: return G.tool_grade() == tg and G.can_pay(cost, true), func() -> bool: return G.craft_tools(), {"grade": tg + 1}), "GoldButton")      # 0.88.0: tools have their own work
	mb.disabled = not G.can_pay(cost, true); mb.tooltip_text = (G.rare_hint(cost) if G.rare_hint(cost) != "" else "You are short of something it takes.") if mb.disabled else "Every tree and rock falls in fewer blows."; mb.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row2.add_child(mb)
	r.add_child(row2); r.add_child(UIKit.note("Hammer & Tongs sells them too."))
func _wares(r: VBoxContainer, shop_id: String) -> void:
	## What this shop has in today: five pieces for gold, new every morning.
	r.add_child(UIKit.section("In today", UIKit.label("New pieces every morning", "Soft")))
	var ws: Array = G.wares(shop_id)
	if ws.is_empty(): r.add_child(UIKit.note("You own all of these."))
	for i in ws.size():
		var it: Dictionary = ws[i]; var smith := shop_id == "smith"; var parts := String(it.id).rsplit("_", true, 1); var g := int(parts[1])
		var d2: Dictionary = DB.weapon(String(parts[0]), g) if smith else DB.gear(String(it.id))
		var row := UIKit.hbox(5); row.add_child(UIKit.big_icon(String(d2.icon) if smith else "g_%s_%d" % [String(parts[0]), g], 24, bool(it.sold))); var col := UIKit.vbox(0); col.size_flags_horizontal = Control.SIZE_EXPAND_FILL; row.add_child(col)
		var nm := UIKit.label(String(d2.name)); nm.add_theme_color_override("font_color", DB.GEAR_COL[g].darkened(0.45)); col.add_child(nm)
		col.add_child(UIKit.note(("Damage %d" % int(round(float(d2.dmg))) + ((",  " + DB.stat_line(d2.stats)) if not (d2.stats as Dictionary).is_empty() else "")) if smith else DB.stat_line(d2.stats)))
		var why := G.ware_why(shop_id, i)
		var bb := UIKit.button("Sold" if it.sold else "%s gold" % Coin.s(int(it.price)), func():
			if G.buy_ware(shop_id, i):
				Sfx.play("coin"); Sfx.play("equip", 0.5); G.toast.emit("Bought: %s." % String(d2.name), "sword" if smith else "hammer")
				if smith and is_instance_valid(hud.world) and is_instance_valid(hud.world.player): hud.world.player.refresh_weapon()
			else: Sfx.play("error"), "GoldButton")
		bb.disabled = why != ""; bb.tooltip_text = why if why != "" else ("It goes in your hand." if smith else "It is put on if it is better."); bb.size_flags_vertical = Control.SIZE_SHRINK_CENTER; bb.custom_minimum_size.x = 64; row.add_child(bb); r.add_child(row)
	r.add_child(HSeparator.new())
func _craft_job(title: String, cost: Dictionary, kind: String, ok: Callable, make: Callable, extra := {}) -> void:
	## One piece of gear at the bench. The gold is paid with the rest; what good work saves comes back in materials.
	## `extra` says what exactly is being made (the weapon type, the gear slot, the grade), so the bench can set out the right work for it.
	var stuff := cost.duplicate(); stuff.erase("gold"); var st := {"done": false}; var gold := int(cost.get("gold", 0))
	Jobs.open(hud, b, {"title": title, "game": "forge", "uses": stuff, "makes": {}, "opts": extra.merged({"kind": kind}), "own": true,
		"note": ("Also costs %s gold. " % Coin.s(gold) if gold > 0 else "") + "Good work gives back %d%% of the materials. Great work gives back %d%%." % [int(DB.CRAFT_BACK[1] * 100), int(DB.CRAFT_BACK[2] * 100)],
		"tiers": [{"s": "No materials back"}, {"s": "%d%% of materials back" % int(DB.CRAFT_BACK[1] * 100)}, {"s": "%d%% of materials back" % int(DB.CRAFT_BACK[2] * 100)}], "extra": ("Also costs %s gold." % Coin.s(gold)) if gold > 0 else "",
		"can": func() -> bool: return not st.done and bool(ok.call()),
		"make": func(grade: int) -> String:
			if not bool(make.call()): return ""
			st.done = true; var back := {}
			for k in stuff:
				var share := float(stuff[k]) * float(DB.CRAFT_BACK[grade]); var n := int(floor(share)) + (1 if randf() < share - floor(share) else 0)      # 0.79.0: the odd part of a share is the chance of one more, so a small piece saves something too
				if n > 0: back[k] = n; G.add(String(k), n)
			return title + ("" if back.is_empty() else ", and saved %s" % G.cost_words(back))})
func _make_weapon(w: String, g := 0) -> void:
	if g == 0: g = G.wbest(w) + 1
	var nx := DB.weapon(w, g); var world = hud.world
	var forge := func() -> bool:
		if not G.forge_weapon(w, g): return false
		if is_instance_valid(world) and is_instance_valid(world.player): world.player.refresh_weapon()
		return true
	_craft_job(String(nx.name), nx.cost, "blade", func() -> bool: return G.forge_why(w, g) == "", forge, {"type": w, "grade": g})      # 0.88.0: the bench is told which weapon, so it sets out the right work
func _make_gear(id: String) -> void:
	var g := DB.gear(id)
	_craft_job(String(g.name), g.cost, "armor", func() -> bool: return not G.has_gear(id) and int(G.state.player.level) >= int(g.level) and G.can_pay(g.cost, true), func() -> bool: return G.craft_gear(id), {"slot": String(g.slot), "grade": int(g.tier)})
func _buy_row(r: VBoxContainer, id: String, n: int, each: int) -> void:
	## A shop on the square sells what you could have made yourself, at a price.
	var row := UIKit.hbox(5); row.add_child(UIKit.big_icon(id, 24, false)); var col := UIKit.vbox(0); col.size_flags_horizontal = Control.SIZE_EXPAND_FILL; row.add_child(col)
	col.add_child(UIKit.label("%d %s" % [n, String(DB.ITEMS[id][0]).to_lower()])); col.add_child(UIKit.note("Cheaper to make your own."))
	var cost := {"gold": n * each}
	var bb := UIKit.button("%s gold" % Coin.s(n * each), func():
		if G.count(id) + n <= G.item_cap() and G.pay(cost): G.add(id, n); Sfx.play("coin")
		else: Sfx.play("error"), "Small")
	bb.disabled = not G.can_pay(cost) or G.count(id) + n > G.item_cap(); bb.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(bb); r.add_child(row)

var gear_slot := "body"
func _gear(r: VBoxContainer) -> void:
	## Five places to wear something. Pick one, and every grade of it is listed: make it, then wear it.
	var tabs := UIKit.hbox(2); r.add_child(tabs)
	for sl in DB.GEAR_SLOTS:
		var cur := G.worn(sl); var tb := UIKit.button(DB.GEAR_SLOT_NAME[sl], func(): gear_slot = sl; rebuild(), "Pill"); tb.toggle_mode = true; tb.set_pressed_no_signal(sl == gear_slot)
		tb.tooltip_text = "Wearing: %s" % (DB.gear(cur).name if cur != "" else "nothing"); tabs.add_child(tb)
	var list := UIKit.vbox(3); var lvl := int(G.state.player.level)
	if not _at_table(): _wares(list, "outfit"); _buy_row(list, "leather", 5, 50); _buy_row(list, "cloth", 5, 30); list.add_child(HSeparator.new())
	for t in range(1, 7):
		var g := DB.gear("%s_%d" % [gear_slot, t]); var owned := G.has_gear(g.id); var on = G.worn(gear_slot) == g.id
		var row := UIKit.hbox(5); row.add_child(UIKit.big_icon("g_%s_%d" % [gear_slot, t], 24, not owned and lvl < int(g.level))); var col := UIKit.vbox(0); col.size_flags_horizontal = Control.SIZE_EXPAND_FILL; row.add_child(col)
		var nm := UIKit.label(g.name); nm.add_theme_color_override("font_color", DB.GEAR_COL[t].darkened(0.45)); col.add_child(nm)
		col.add_child(UIKit.note(DB.stat_line(g.stats)))
		if on:
			var ob := UIKit.button("Unequip", func(): G.unequip(gear_slot); Sfx.play("ui_click"), "Small"); ob.size_flags_vertical = Control.SIZE_SHRINK_CENTER; var wl := UIKit.label("Worn", "Green"); wl.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(wl); row.add_child(ob)
		elif owned:
			var wb := UIKit.button("Wear", func(): G.equip(g.id); Sfx.play("equip", 0.5)); wb.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(wb)
		else:
			col.add_child(UIKit.cost_row(g.cost, true))
			var cb := UIKit.button("Make", func(): _make_gear(String(g.id)), "GoldButton")
			cb.disabled = lvl < int(g.level) or not G.can_pay(g.cost, true) or not _at_table()
			cb.tooltip_text = "Make it at your Crafting Table." if not _at_table() else ("Needs hero level %d" % int(g.level)) if lvl < int(g.level) else (G.rare_hint(g.cost) if G.rare_hint(g.cost) != "" else "You make it yourself. It is put on if it is better.")
			cb.size_flags_vertical = Control.SIZE_SHRINK_CENTER
			if lvl < int(g.level): var ll := UIKit.label("Level %d" % int(g.level), "Soft"); ll.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(ll)
			row.add_child(cb)
		list.add_child(row)
	r.add_child(UIKit.fill(list))
	var st := G.set_tier()
	r.add_child(UIKit.label(("%s set: +%d health and +%d%% attack on top." % [DB.GEAR_TIER[st], int(G.SET_HP) * st, int(G.SET_ATK) * st]) if st > 0 else "Wear a helm, body, gloves and boots of the same grade or better for a set bonus.", "Soft", true))

func _finish(r: VBoxContainer, fin: String) -> void:
	## Foil and holographic: pick a card, it takes one piece of the material, and it is worth more for good.
	var info: Array = DB.FINISH[fin]; var mat: String = info[2]; var have: int = G.count(mat)
	var top := UIKit.hbox(6); r.add_child(top); top.add_child(UIKit.icon_label(mat, "%d %s" % [have, DB.ITEMS[mat][0]]))
	top.add_child(UIKit.label("One for each card. Pick a card.", "Soft"))
	if have < 1: r.add_child(UIKit.label("%s The map marks a vein once you have found it." % G.rare_hint({mat: 1}), "Soft", true))
	var cards: Array = G.state.cards.filter(func(c): return G.can_finish(c, fin)); cards.sort_custom(func(x, y): return G.card_value(x) > G.card_value(y))
	var g := grid(8)
	if cards.is_empty(): g.add_child(UIKit.label("No cards left to finish."))
	for c in cards:
		var th := CardThumb.new().setup(c, "card", "D" if G.state.player.deck.has(int(c.uid)) else ("S" if c.get("stall", false) else "")); th.disabled = have < 1
		var before := G.card_value(c); var now_mult: float = float(DB.FINISH[c.finish][1]) if String(c.get("finish", "")) != "" else 1.0
		th.tooltip_text += "\n%s: worth %s gold after" % [info[0], Coin.s(int(round(before / now_mult * float(info[1]))))]
		th.pressed.connect(func():
			if G.apply_finish(c, fin): Sfx.play("paper", 0.6); Sfx.play("coin", 0.4); _show_result(c)
			else: Sfx.play("error"))
		g.add_child(th)
	r.add_child(UIKit.fill(g))

func _grade(r: VBoxContainer) -> void:
	var have: int = G.count("moonsilver")
	var top := UIKit.hbox(6); r.add_child(top); top.add_child(UIKit.icon_label("moonsilver", "%d Moonsilver" % have)); top.add_child(UIKit.label("One is used for each card.", "Soft"))
	r.add_child(UIKit.label("Most cards get a 7, 8 or 9. A 10 is worth 2.5 times as much, a 9 is worth 50% more, and a 6 is worth a little less. Mint cards never grade below 8. A grade is permanent." if have > 0 \
		else G.rare_hint({"moonsilver": 1}), "Soft", true))
	var cards: Array = G.state.cards.filter(func(c): return int(c.get("slab", 0)) == 0); cards.sort_custom(func(x, y): return G.card_value(x) > G.card_value(y))
	var g := grid(8)
	if cards.is_empty(): g.add_child(UIKit.label("Every card you own is already graded."))
	for c in cards:
		var th := CardThumb.new().setup(c, "card", "D" if G.state.player.deck.has(int(c.uid)) else ("S" if c.get("stall", false) else "")); th.disabled = have < 1
		th.pressed.connect(func():
			var gr := G.grade_card(c)
			if gr == 0: Sfx.play("error"); return
			Sfx.play("reward" if gr >= 9 else "confirm", 0.6); G.toast.emit("Graded %d.  %s" % [gr, ["A low grade.", "A fair grade.", "A good grade.", "A great grade. Collectors will pay more for it.", "A perfect 10!"][gr - 6]], "star"); _show_result(c))
		g.add_child(th)
	r.add_child(UIKit.fill(g))

func _museum(r: VBoxContainer) -> void:
	var cap := 4 + 2 * int(G.state.hall_level); var shown: Array = G.state.cards.filter(func(c): return c.get("show", false))
	var income := 0.0
	for c in shown: income += G.card_value(c) * 0.03
	r.add_child(UIKit.label("On display: %d of %d.  Visitors pay about %s gold a day. Displayed cards add appeal and you keep them." % [shown.size(), cap, Coin.s(income * (1.0 + G.prosperity() / 200.0))], "Soft", true))
	var g := grid(8); var cards: Array = G.state.cards.duplicate(); cards.sort_custom(func(x, y): return G.card_value(x) > G.card_value(y))
	if cards.is_empty(): g.add_child(UIKit.label("You have no cards to display."))
	for c in cards:
		var th := CardThumb.new().setup(c, "card", "D" if G.state.player.deck.has(int(c.uid)) else ""); th.disabled = not c.get("show", false) and shown.size() >= cap
		th.pressed.connect(func(): c.show = not c.get("show", false); c.stall = false; G.changed.emit()); g.add_child(th)
	r.add_child(UIKit.fill(g))

func _tavern(r: VBoxContainer) -> void:
	r.add_child(UIKit.section("The tables"))
	r.add_child(UIKit.note("The room is %s today." % ["nearly empty", "half full", "busy", "packed"][clampi(int(G.prosperity() / 40.0), 0, 3)], ""))
	r.add_child(UIKit.note("Play at a table in the Gilded Hand: winner takes the buy-ins."))
	r.add_child(UIKit.section("Tournament night", UIKit.label("%d hosted" % int(G.state.stats.get("nights", 0)), "Soft")))
	r.add_child(UIKit.note("Costs %s gold in prizes and %d meals. The shop is twice as busy for the day." % [Coin.s(int(G.host_cost().gold)), int(G.host_cost().food)]))
	var why := G.host_why(); var hb := UIKit.button("Host one today", func(): if G.host_night() > 0: Sfx.play("reward"), "GoldButton"); hb.disabled = why != ""; r.add_child(hb)
	if why != "": r.add_child(UIKit.note(why, "Warn" if not G.event_on() else "Green"))

func _recipe(r: VBoxContainer) -> void:
	if String(b.type) == "kitchen":                                    # 0.76.0: you eat here too: the button sits on the heading's line
		var eb := UIKit.button("Eat the best meal", func(): Sfx.play("pickup" if G.eat() else "error", 0.7), "Small"); eb.disabled = G.eat_why() != ""
		eb.tooltip_text = (G.eat_why() + "\n" if G.eat_why() != "" else "") + "Eats the best meal you have. Your food bar is %d%% full; a better dish fills more and gives a small bonus while you are fed. Staff eat the plainest meal in stock, once a day: %d of %d have eaten today." % [int(G.full()), G.staff_fed(), G.state.crew.filter(func(h): return String(h.get("post", "")) != "").size()]
		r.add_child(UIKit.section("What should be cooked?", eb))
	else: r.add_child(UIKit.section("What should be made here?"))
	var rlist := UIKit.vbox(4); r.add_child(UIKit.fill(rlist, 60))      # 0.80.0: a list that scrolls: the Tannery and the Loom make five things now
	for i in d.recipes.size():
		var rc: Dictionary = d.recipes[i]; var on: bool = int(b.get("recipe", 0)) == i
		var cd := UIKit.card(0); var row := UIKit.hbox(6); cd[1].add_child(row)
		if on: cd[0].theme_type_variation = "CardOn"
		row.add_child(UIKit.goods(rc["in"], true)); row.add_child(UIKit.label("into", "Soft")); row.add_child(UIKit.goods(rc.out)); row.add_child(UIKit.spacer())
		var bt := UIKit.button("Making this" if on else "Make this", func(): b.recipe = i; b.prog = 0.0; G.changed.emit(), "Small"); bt.disabled = on; row.add_child(bt)
		rlist.add_child(cd[0])
		if on: (rlist.get_parent() as ScrollContainer).call_deferred("ensure_control_visible", cd[0])      # the one being made is in view



