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
var letter_sel := 0            # 1.18.0: the letter that lies open (its uid)
var tray_sel := 0              # and the card picked from a tray
var study_sel := ""            # the book taken down from the Study Shelves

var shop := ""            # set when this is one of the city's shops, not a fixture of your own

const SHOP_CLOTH := {"smith": "navy", "outfit": "purple", "market": "red", "tavern": "red", "arena": "purple"}
func cover() -> String: return String(SHOP_CLOTH.get(shop, "teal")) if shop != "" else ("green" if ShopNav.TABS.has(hall_tab) and String(b.get("type", "")) == "town_hall" else "brown")      # the shop's own book is green, its stations leather, and every other shop has its own cloth
func _init(h, building: Dictionary) -> void:
	watch_sales = true                                              # 0.88.0: the bin, the counter and the shop pages show what sells
	hud = h; b = building
	if b.has("shop"):
		shop = String(b.shop); d = DB.SHOPS[shop]; var few: bool = DB.COUNTER_GOODS.has(shop)      # 1.17.0: a counter with one thing on it is a small window, not a full page left blank
		frame(d.name, 470 if few else 604, 0 if few else 332); rebuild(); return
	d = DB.BUILDINGS[b.type]
	frame(d.name, 604, 0 if d.kind in ["home", "store", "decor", "train", "road", "master"] else 332); rebuild()      # a fixture with nothing to work is only as tall as what there is to say about it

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
	return G.station_blocked(b)

static var DESKS := {"orders": DeskFront.letters, "preorder": DeskFront.letters, "auction": DeskFront.auction, "grade": DeskFront.grading, "appraise": DeskFront.repairs, "museum": DeskFront.gallery, "window": DeskFront.window, "cellar": DeskFront.cellar, "bin": DeskFront.bin, "tradein": DeskFront.tradein,
	"decks": DeskFront.decks, "snacks": DeskFront.snacks, "vending": DeskFront.vending, "rack": DeskFront.rack, "sets": DeskFront.sets, "study": DeskFront.library, "tavern": DeskFront.tables,
	"craft": DeskCraft.page, "home": DeskFront.small, "store": DeskFront.small, "train": DeskFront.small, "master": DeskFront.small}      # 1.18.0: by the kind of fixture
func refresh() -> void:
	if shop != "": _shop_page(); return
	if not G.state.buildings.has(b): hud.close_window(); return
	var lvl_able: bool = worked() or d.kind in ["stall", "rack", "appraise", "auction", "cellar", "bin", "snacks", "decks", "tradein", "preorder", "vending"]
	title_label.text = d.name; sub_label.text = (G.model_name(b) + "  ·  " if lvl_able and (DB.MODELS.has(b.type) or int(b.lvl) > 1) else "") + ("Shop floor" if DB.side_of(b.type) == "front" else ("Back room" if DB.side_of(b.type) == "back" else "Decor"))
	if b.type == "town_hall": title_label.text = "Shop"; sub_label.text = ""; ShopNav.sync(title_label.get_parent(), _hall_name()); _hall(body); return      # 0.77.0: the shop's own pages, the full width of the window, under the tabs every shop screen shares
	if DESKS.has(String(d.kind)): (DESKS[String(d.kind)] as Callable).call(self); _arrange(); return      # 1.18.0: pages that are the thing itself (Desk)
	if d.kind == "stall": _case(); _arrange(); return
	if worked(): _station_page(); _arrange(); return
	if d.kind == "imbue": sub_label.text = "Back room"; AltarView.build(self, body, b); _arrange(); return      # 1.0.3: the Imbuing Altar has a page of its own
	DeskFront.small(self); _arrange()                                 # decorations and floors: as tall as what there is to say

func _decor_page(r: VBoxContainer) -> void:
	## 0.90.0: a decoration: what it adds to the shop's appeal where it stands, the set it belongs to, and the shop's appeal.
	var info := G.appeal_info(); var pts: float = float(info.pieces.get(int(b.uid), 0.0)); var cd: Dictionary = Decor.CATALOG.get(String(b.type), {}); r.add_child(UIKit.note(String(d.desc), ""))
	var where := Decor.room_of(String(b.type), int(b.tx), int(b.ty), int(DB.fix(String(b.type), int(b.get("rot", 0))).tw), int(DB.fix(String(b.type), int(b.get("rot", 0))).th))
	r.add_child(UIKit.section("This piece", UIKit.chip("+%s appeal" % (str(int(round(pts))) if pts >= 1.0 or pts == 0.0 else "%.1f" % pts), "Good" if pts > 0.0 else "")))
	var why: String = {"street": "Near the front of the shop. Counts for a quarter more.", "front": "On the shop floor.", "back": "Out of customers' sight. Counts for less."}[where]
	if G.count_of(String(b.type)) > 1: why += " Extra copies count for less."
	r.add_child(UIKit.note(why))
	var th := String(cd.get("theme", ""))
	if th != "":
		var n: int = int(info.sets.get(th, 0)); var nx := Decor.next_tier(n, th)
		r.add_child(UIKit.section(String(Decor.THEMES[th][0]), UIKit.label("%d of %d on the floor" % [n, Decor.set_size(th)], "Soft")))
		r.add_child(UIKit.note(("Set bonus +%d. " % int(Decor.set_bonus(n, th)) if Decor.set_bonus(n, th) > 0.0 else "") + ("%d different pieces: +%d." % [int(nx[0]), int(nx[1])] if not nx.is_empty() else "Full set bonus.")))
	r.add_child(UIKit.section("The whole shop")); r.add_child(BuildWindow.appeal_meter(false))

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
		tb.tooltip_text = "Turns it 90 degrees. It now faces %s." % DB.FACE_NAME[posmod(int(b.get("rot", 0)), 4)]; tb.disabled = hall and not hud.world.in_shop(); f.add_child(tb)
	if worked(): f.add_child(UIKit.button("Switch off" if b.get("on", true) else "Switch on", func(): b.on = not b.get("on", true); G.changed.emit(), "Small"))
	if not b.type in ["town_hall", "mailbox", "imbue_altar"]:
		var rm := UIKit.button("Remove", func(): hud.world.town.demolish(b); hud.close_window(), "Small"); rm.tooltip_text = "Removes it and refunds half its cost"; f.add_child(rm)
	if not worked() and String(d.kind) in ["rack", "appraise", "auction", "cellar", "bin", "snacks", "decks", "tradein", "preorder", "vending"]: _model_foot(f)
	if d.kind == "stall": DeskCase.foot(self, f)
	f.add_child(UIKit.spacer())
	# 0.90.0: the paint is one swatch that turns to the next colour each time it is pressed, not six in a row
	var ti0: int = int(b.get("tint", 0)) % DB.TINTS.size(); var tc0: Color = DB.TINTS[ti0][1]
	var sw := UIKit.swatch(Color("d8c49c") * tc0 if ti0 > 0 else Color("d8c49c"), false, func(): b.tint = (int(b.get("tint", 0)) + 1) % DB.TINTS.size(); hud.world.town.restyle(b); Sfx.play("ui_click"); G.changed.emit())
	sw.tooltip_text = "Paint: %s. Click to change it." % DB.TINTS[ti0][0]; sw.size_flags_vertical = Control.SIZE_SHRINK_CENTER; sw.custom_minimum_size = Vector2(16, 16)
	var pl := UIKit.label("Paint", "Soft"); pl.size_flags_vertical = Control.SIZE_SHRINK_CENTER; f.add_child(pl); f.add_child(sw)

# ------------------------------------------------------------------ the shops of the city
static func keeper_face(sh: Dictionary, _px := 4) -> TextureRect:
	## The shopkeeper's portrait: head and shoulders, at its own size.
	var t := TextureRect.new(); t.texture = DB.portrait(String(sh.actor)); t.custom_minimum_size = Vector2(64, 64); t.stretch_mode = TextureRect.STRETCH_KEEP_CENTERED
	t.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST; Looks.vary(t, String(sh.actor), float(sh.hue) if float(sh.hue) > 0.0 else -1.0); t.mouse_filter = Control.MOUSE_FILTER_IGNORE; t.size_flags_horizontal = Control.SIZE_SHRINK_CENTER; return t

func _shop_page() -> void:
	## A shop on the square: on the left whose it is and what they say, on the right what they do for you.
	title_label.text = d.name; sub_label.text = String(d.what).to_lower()
	if not DB.COUNTER_GOODS.has(shop): DeskTown.shop(self); return      # 1.18.0: with the shop itself drawn behind its keeper
	var cols := columns([150, 0]); var left: VBoxContainer = cols[0]; var right: VBoxContainer = cols[1]
	var side := _side(left); var plate := PanelContainer.new(); plate.theme_type_variation = "Well"; plate.add_child(keeper_face(d)); side.add_child(plate)
	side.add_child(UIKit.label(String(d.keeper), "LightStrong")); side.add_child(UIKit.note("\"%s\"" % String(d.hello), "Dim")); _counter(right)
	left.add_child(UIKit.spacer(0, 2))

func _counter(r: VBoxContainer) -> void:
	## A plain shop counter: a few things, a price each, so many a day.
	r.add_child(UIKit.section("For sale today"))
	for g in DB.COUNTER_GOODS[shop]:
		var id := String(g[0]); var price := int(g[1]); var left_n := G.counter_left(shop, id); var room: int = G.bag_room(id)      # what you buy over a counter goes in your bag
		var cd := UIKit.card(0); var row := UIKit.hbox(8); cd[1].add_child(row); row.add_child(UIKit.picture(DB.icon24(id) if DB.icon24(id) != null else DB.icon(id), Vector2(54, 54)))
		var v := UIKit.vbox(0); v.size_flags_horizontal = Control.SIZE_EXPAND_FILL; v.alignment = BoxContainer.ALIGNMENT_CENTER; row.add_child(v)
		v.add_child(UIKit.label(String(DB.ITEMS[id][0]), "Strong")); v.add_child(UIKit.label("%s gold each" % Coin.s(price))); v.add_child(UIKit.label("%d left today.  You carry %d." % [left_n, G.carried(id)], "Soft"))
		for n in [1, 5]:
			var bt := UIKit.button("Buy %d" % n, func(): Sfx.play("coin", 0.6) if G.counter_buy(shop, id, n) else Sfx.play("error"), "GoldButton" if n == 1 else "")
			bt.disabled = left_n < n or G.funds() < Coin.q(price) * n or room < n; bt.size_flags_vertical = Control.SIZE_SHRINK_CENTER
			bt.tooltip_text = "Sold out until tomorrow." if left_n < n else ("Your bag is full of these." if room < n else "%s gold. It goes in your bag." % Coin.s((price * n))); row.add_child(bt)
		r.add_child(cd[0])
	r.add_child(UIKit.note("Restocked every morning. %s" % ("You can brew your own at an Alchemy Bench in your back room." if shop == "apoth" else "You can cook your own at a Staff Kitchen in your back room.")))

var tav_tab := "Cards for sale"      # 0.88.0: the bar sells cards only; the regulars are at the tables
var card_sel := ""                   # 1.10.1: the card on the bar you are looking at
func _spell_shop(r: VBoxContainer) -> void:
	## 1.10.1: today's ten cards laid out as cards, each with its price on a tag under it, and the one you point out at full size beside them.
	var ids: Array = G.tavern_spells()
	if not ids.has(card_sel): card_sel = String(ids[0])
	var h := UIKit.hbox(1); r.add_child(h); var g := GridContainer.new(); g.columns = 3; g.add_theme_constant_override("h_separation", -4); g.add_theme_constant_override("v_separation", 2)
	for id in ids:
		var sid := String(id); var price: int = G.spell_price(sid); var v := UIKit.vbox(-2); var sl := CardSlot.new().setup_spell(sid, 1); sl.selected = sid == card_sel; sl.name = "Sale_" + sid
		sl.pressed.connect(func(): card_sel = sid; Sfx.play("ui_click", 0.6); rebuild()); v.add_child(sl)
		var tag := UIKit.hbox(1); tag.alignment = BoxContainer.ALIGNMENT_CENTER; tag.add_child(UIKit.icon_rect("gold")); var pl := UIKit.label(Coin.s(price), "Strong" if G.can_pay({"gold": price}) else "Warn"); tag.add_child(pl); v.add_child(tag); g.add_child(v)
	h.add_child(UIKit.scroll(g, Vector2(290, 262)))
	var side := UIKit.vbox(3); side.custom_minimum_size.x = 136; h.add_child(side); var face := SpellFace.new(); face.show_spell(card_sel); side.add_child(face); face.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	var own: int = G.spell_count(card_sel); var ol := UIKit.label("You do not own this card yet." if own == 0 else "You own %d." % own, "Green" if own == 0 else "Soft"); ol.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; ol.add_theme_font_size_override("font_size", 13); side.add_child(ol)
	var cost: int = G.spell_price(card_sel); var short: int = cost - int(G.funds())
	var bb := UIKit.button("Buy for %s gold" % Coin.s(cost) if short <= 0 else "You need %s more gold" % Coin.s(short), func(): Sfx.play("reward" if G.buy_spell(card_sel) else "error", 0.5), "GoldButton"); bb.name = "BuyCard"
	bb.disabled = short > 0; bb.tooltip_text = "Buy one %s." % String(Ring.SPELLS[card_sel].name); side.add_child(bb)

func _regulars(r: VBoxContainer) -> void:
	## The bar: cards for the Ring over the counter (the round of drinks is DeskTown's). 0.88.0: the games themselves are at the tables: walk up to
	## whoever is sitting there.
	r.add_child(UIKit.section("Cards for sale", UIKit.label("Ten new cards every morning", "Soft"))); _spell_shop(r)

func _station_page() -> void:
	## A station someone works: at the head, the machine, what it turns into what, how it stands and the one thing to do here;
	## under that, on the left who works it and what it is fitted with, and on the right whatever is particular to this station.
	if String(d.kind) == "press": _press_page(); return             # the Card Press is laid out around its own two jobs
	if String(d.kind) != "prod": DeskBack.station(self); return      # 1.18.0: on the station's own worktop
	_hero()
	var cols := columns([188, 0]); var left: VBoxContainer = cols[0]; var right: VBoxContainer = cols[1]
	_crew(left); _equipment(left)
	_prod(right)
	for ch in right.get_children():
		if ch is Button: ch.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN

func _state() -> Array:
	## How the station stands, as [words, kind]: at work, held up, or off.
	var secs := G.batch_secs(b)
	if not b.get("on", true): return ["Switched off.", "off"]
	if G.on_line(b):                                                    # 0.88.0: worked by whoever on Card Production has work for it
		var wk = G.worker_of(b)
		if G.line_hands().is_empty(): return ["Nobody is on Card Production. Work it by hand.", "warn"]
		if wk == null: return [blocked(), "warn"] if blocked() != "" else ["Card Production staff will come when there is work here.", "off"]
		if not G.fed(wk): return ["%s has not eaten today and is working at half speed. Put a meal in stock." % String(wk.name), "warn"]
		return ["%s is %s." % [String(wk.name), G.line_doing(wk)], "good"]
	if not G.staffed.has(int(b.uid)): return ["No worker assigned. Nothing is being made.", "warn"]
	if blocked() != "": return [blocked(), "warn"]
	if not G.fed_at(b): return ["%s has not eaten today and is working at half speed. Put a meal in stock." % String(G.hand_at(str(int(b.uid))).name), "warn"]
	return ["Working. One batch takes about %d seconds." % int(round(secs)), "good"]

func _flow() -> Array:
	## What goes in and what comes out, as [ins, outs], each a list of [icon, figure, caption, short of it?, tooltip].
	var mk := makes(); var ins := []; var outs := []
	match String(d.kind):
		"press":
			ins = [["blank_card", "%d" % G.line_at(0).size(), "proofs waiting", false, "Proofs waiting to be printed: from the Imbuing Altar, and reprints."]]
			outs = [["paper", "%d" % G.line_at(1).size(), "printed", false, "Printed sheets waiting at the Card Cutter."]]
		"cut":
			ins = [["paper", "%d" % G.line_at(1).size(), "printed sheets", false, "Printed sheets waiting to be cut."]]
			outs = [["deck", "%d" % int(G.state.stats.get("made", 0)), "cards made", false, "Cards finished so far."]]
		"seal":
			var ph := G.pack_have(true)
			ins = [["deck", "%d + %d" % [G.PACK_COMMONS, G.PACK_RARES], "Commons + Rare", int(ph[0]) < G.PACK_COMMONS or int(ph[1]) < G.PACK_RARES, "A pack needs %d spare Commons and %d spare Rare. You have %d Commons and %d Rares to spare." % [G.PACK_COMMONS, G.PACK_RARES, int(ph[0]), int(ph[1])]]]; outs = [["booster", "1", "booster pack", false, "%d waiting to sell." % G.boosters().size()]]
		"restore":
			var rc := G.restore_cost()
			for k in rc: ins.append([k, Coin.s(rc[k]) if k == "gold" else "%d" % int(rc[k]), String(DB.ITEMS[k][0]).to_lower(), G.count(k) + Loads.n(b, k) < int(rc[k]), "%d loaded. %d in stock." % [Loads.n(b, k), G.count(k)]])
			ins.append(["blank_card", "1", "worn card", G.to_restore().is_empty(), "%d waiting." % G.to_restore().size()]); outs = [["deck", "1", "card, like new", false, "%d restored so far." % int(G.state.stats.get("restored", 0))]]
		"mail":
			ins = [["deck", "%d" % G.mail_orders().size(), "orders open", false, "Orders that arrived by blimp."]]; outs = [["gold", "%d" % int(G.state.stats.get("mail", 0)), "sent so far", false, "Orders pay 40% more than the cards are worth."]]
		_:
			for k in mk[0]: ins.append([k, "%d" % int(mk[0][k]), String(DB.ITEMS[k][0]).to_lower(), G.count(k) + Loads.n(b, k) < int(mk[0][k]), "%d loaded. %d in stock." % [Loads.n(b, k), G.count(k)]])
			for k in mk[1]: outs.append([k, "%d" % int(mk[1][k]), String(DB.ITEMS[k][0]).to_lower(), false, "How much staff make per batch. If you do it yourself, good and great work make more.\nYou have %d of %d." % [G.count(k), G.item_cap()]])
			if String(d.kind) == "ink" and ins.is_empty(): ins = [["woad", "0", "pigment", true, "You have no pigment to grind. Get it from flowers, berries and burnt stumps in the zones."]]; outs = [["ink", "", "ink", false, "Each pigment makes one color of ink."]]
	return [ins, outs]

func _action() -> Array:
	## The one thing you do here yourself, as [label, what it does, can it be done, tooltip, small print], or [] if there is nothing.
	var mk := makes()
	match String(d.kind):
		"press": return ["Print a run by hand", func(): _open_job(print_job()), not G.next_proof(b).is_empty(), "Run the press yourself. Ink the plate, place the sheet and pull the lever. Prints up to %d proofs at better quality than staff." % (DB.RUN * G.batch(b)), "up to %d proofs, one grade better" % (DB.RUN * G.batch(b))]
		"cut": return ["Cut a run by hand", func(): _open_job(cut_job()), not G.line_at(1).is_empty(), "Cut the sheets yourself. Cuts up to %d sheets at better quality than staff." % (DB.RUN * G.batch(b)), "up to %d sheets, one grade better" % (DB.RUN * G.batch(b))]
		"ink":
			var pg := G.mill_pick(b)
			return ["Grind by hand", func(): _open_job(ink_job(pg)), pg != "", "Grind it yourself to get more ink from the same pigment. Uses %s.%s" % [String(DB.ITEMS[pg][0]).to_lower() if pg != "" else "any pigment you have", ("\nBy hand: " + Jobs.by_hand(ink_job(pg)) + ", depending on how well you do.") if pg != "" else ""], Jobs.by_hand(ink_job(pg)) if pg != "" else "good work makes more ink"]
		"seal": return ["Seal a pack by hand" if G.batch(b) == 1 else "Seal packs by hand", func(): _seal_by_hand(), G.spare_for_packs().size() >= DB.PACK_SIZE, "Seal the pack yourself. A good seal adds up to 20% to its price." if G.batch(b) == 1 else "Seal up to %d packs in a row yourself. A good seal adds up to 20%% to the price." % G.batch(b), "a good seal sells for more"]
		"prod", "recipe", "paper":
			if (mk[0] as Dictionary).is_empty(): return []
			var hj := Jobs.hand(b, mk); var bh := Jobs.by_hand(hj)
			return ["Work by hand", func(): _by_hand(mk), Loads.can(b, mk[0]), "Work it yourself, one piece after another, for as long as you like. Each piece uses %s: what is loaded first, then the shop's stock.%s" % [G.cost_words(hj.uses), ("\nHow much each piece makes depends on how well you do: " + bh + ". Staff make " + Jobs.words(mk[1]) + " per batch.") if bh != "" else " The better you do, the more you make."], ("By hand: " + bh) if bh != "" else "good work makes more"]
	return []

func _hero(into: Control = null) -> void:
	var hp := UIKit.hero(10); (into if into != null else body).add_child(hp[0]); var row: HBoxContainer = hp[1]
	var pic := StationView.framed(b, Vector2(124, 76)); (pic.get_child(0) as StationView).worker = G.worker_of(b) if G.on_line(b) else G.hand_at(str(int(b.uid))); pic.tooltip_text = String(d.desc); pic.mouse_filter = Control.MOUSE_FILTER_STOP; row.add_child(pic)      # 1.18.0: the station in its own corner of the room, and whoever works there
	var rightv := UIKit.vbox(3); rightv.size_flags_horizontal = Control.SIZE_EXPAND_FILL; rightv.alignment = BoxContainer.ALIGNMENT_CENTER; row.add_child(rightv)
	hp[0].tooltip_text = String(d.desc)      # 0.90.0: what the station is for is its tooltip; the plate shows what goes in, what comes out and how it stands
	row = UIKit.hbox(10); rightv.add_child(row)
	var mid := UIKit.vbox(4); mid.size_flags_horizontal = Control.SIZE_EXPAND_FILL; mid.alignment = BoxContainer.ALIGNMENT_CENTER; row.add_child(mid)
	var fl := _flow(); var line := UIKit.hbox(8); mid.add_child(line); var lean: bool = (fl[0] as Array).size() + (fl[1] as Array).size() > 3      # a long recipe drops the small print to fit
	for t in fl[0]: line.add_child(UIKit.tile(String(t[0]), String(t[1]), "" if lean else String(t[2]), bool(t[3]), (String(t[2]).capitalize() + ". " if lean else "") + String(t[4])))
	if not (fl[0] as Array).is_empty() and not (fl[1] as Array).is_empty(): line.add_child(UIKit.arrow())
	for t in fl[1]: line.add_child(UIKit.tile(String(t[0]), String(t[1]), "" if lean else String(t[2]), bool(t[3]), (String(t[2]).capitalize() + ". " if lean else "") + String(t[4])))
	var pv := UIKit.hbox(5); pv.tooltip_text = "Progress of the next batch while a worker is assigned."; pv.mouse_filter = Control.MOUSE_FILTER_STOP; pv.size_flags_vertical = Control.SIZE_SHRINK_CENTER      # how far along the next batch is
	var pl := UIKit.label("", "CaptionLight"); pl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT; pv.add_child(pl)
	var bar := UIKit.meter(70, 7); bar.size_flags_vertical = Control.SIZE_SHRINK_CENTER; pv.add_child(bar)
	live.append(func(): var pr := clampf(float(b.get("prog", 0.0)), 0.0, 1.0); bar.value = pr; pl.text = "Next batch %d%%" % int(pr * 100.0))
	var st := _state(); mid.add_child(UIKit.status(String(st[0]), String(st[1])))
	var act := _action(); var ld: bool = Loads.loads(b)
	var low := _inside() if ld else UIKit.hbox(6); low.add_child(UIKit.spacer()); low.add_child(pv); mid.add_child(low)
	if act.is_empty() and not ld: return
	var side := UIKit.vbox(3); side.alignment = BoxContainer.ALIGNMENT_CENTER; side.custom_minimum_size.x = 128; row.add_child(side)
	if ld:                                                             # 1.15.0: put materials in from the stock, for whoever works here
		var lb := UIKit.button("Load", func(): _open_load(b), "GoldButton"); lb.name = "Load"; lb.tooltip_text = "Put materials in from the shop's stock. Staff use only what is loaded here."; side.add_child(lb)
	if act.is_empty(): return
	var go := UIKit.button(String(act[0]), act[1], "Primary"); go.disabled = not bool(act[2]); go.tooltip_text = String(act[3]); side.add_child(go)
	if String(d.kind) == "paper": return                               # what each kind of work makes is laid out on the page itself
	var small := UIKit.label(String(act[4]), "CaptionLight"); small.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; side.add_child(small)

func _open_load(st: Dictionary) -> void: var hh = hud; hh.close_window(false); hh.open(LoadWindow.new(hh, st))
func _inside() -> Control:
	## 1.15.0: what is loaded in it, on a line of its own: "Loaded: 60 fiber". It follows the work.
	var h := UIKit.hbox(6); h.name = "Loaded"; h.add_child(UIKit.label("Loaded", "CaptionLight")); var ids: Array = []
	for r in Loads.rows(b, false):
		for id in r.uses: if not ids.has(id): ids.append(id)
	for id in ids.slice(0, 7):
		var il := UIKit.icon_label(String(id), "", "LightStrong"); il.tooltip_text = String(DB.ITEMS[id][0]); il.mouse_filter = Control.MOUSE_FILTER_STOP; h.add_child(il); var lb: Label = il.get_child(1)
		live.append(func() -> void: lb.text = "%d" % Loads.n(b, id))
	if ids.is_empty(): h.add_child(UIKit.label("nothing", "LightWarn"))
	elif not (b.get("topup", {}) as Dictionary).is_empty(): var rc := UIKit.chip("Refills"); rc.tooltip_text = "It loads itself again from the stock when it runs out."; rc.mouse_filter = Control.MOUSE_FILTER_STOP; h.add_child(rc)
	return h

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
	if who != null and who.has("home"): wl.tooltip_text = "Working here for now, then going back to %s." % (G.post_name(String(who.home)) if String(who.home) != "" else "resting"); wl.mouse_filter = Control.MOUSE_FILTER_STOP
	var sb := _send_btn(); sb.size_flags_horizontal = Control.SIZE_EXPAND_FILL; cd[1].add_child(sb)      # under the name, the width of the card: the name keeps its room

func _line_crew(left: VBoxContainer) -> void:
	## 0.88.0: a machine of the line has no worker of its own. It is worked by Card Production staff: who is at it now, if anyone.
	var cd := UIKit.card(2); left.add_child(cd[0]); var who: Variant = G.worker_of(b); var n: int = G.line_hands().size()
	cd[1].add_child(UIKit.label("Worked by Card Production staff", "Caption"))
	var wrow := UIKit.hbox(5); cd[1].add_child(wrow)
	if who != null: wrow.add_child(StaffWindow.face(who, 1))
	var wl := UIKit.label(("%s is here" % String(who.name)) if who != null else ("%d staff on it" % n if n > 0 else "Nobody on it"), "Strong" if n > 0 else "Warn"); wl.size_flags_horizontal = Control.SIZE_EXPAND_FILL; wl.clip_text = true; wrow.add_child(wl)
	var sb := _send_btn(); sb.size_flags_horizontal = Control.SIZE_EXPAND_FILL; cd[1].add_child(sb)      # under the name, the width of the card: the name keeps its room

func _send_btn() -> Button:
	## 1.5.0: send someone to work here, from a list that says what each of your staff is doing now.
	var sb := UIKit.button("Send someone", func(): var hh = hud; var bb := b; hh.close_window(false); hh.open(AssignWindow.new(hh, bb)), "Small")
	sb.tooltip_text = "Send any of your staff to work here. They go back to their own job when there is nothing left to do." if not G.state.crew.is_empty() else "You have no staff yet. Hire them on the Staff screen."
	sb.disabled = G.state.crew.is_empty(); return sb

func _prod(r: VBoxContainer) -> void:
	## A plain workshop: what is in store of what it makes and what it uses.
	var mk := makes(); var cap := G.item_cap()
	r.add_child(UIKit.section("In stock"))
	for k in mk[1]: r.add_child(UIKit.kv(String(DB.ITEMS[k][0]), "%d of %d" % [G.count(k), cap], "Warn" if G.count(k) >= cap else "Strong"))
	for k in mk[0]: r.add_child(UIKit.kv(String(DB.ITEMS[k][0]), "%d" % G.count(k), "Red" if G.count(k) < int(mk[0][k]) else ""))
	var bh := Jobs.by_hand(Jobs.hand(b, mk)) if not (mk[0] as Dictionary).is_empty() else ""
	r.add_child(UIKit.note(("Staff make %s per batch. By hand, each piece makes %s, depending on how well you do." % [Jobs.words(mk[1]), bh]) if bh != "" else "Staff keep it running. If you work it yourself, good work makes more."))

func _by_hand(mk: Array) -> void:
	## A batch, made by you at the bench: the work itself, not a button.
	Jobs.open(hud, b, Jobs.hand(b, mk))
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
	var qual := String(b.type) in ["card_press", "card_cutter"]          # 1.5.0: only the press and the cutter make better cards on a better model; the vat and the mill just make more, faster
	if on_line: head.add_child(UIKit.label("model %d of %d" % [G.model_no(b), G.model_count(b)], "Caption")); head.add_child(UIKit.pips(G.model_no(b), G.model_count(b), "%s is model %d of %d.%s" % [G.model_name(b), G.model_no(b), G.model_count(b), (" It makes %s quality." % String(DB.QUALITY[t]).to_lower()) if qual else ""]))
	if nx == "":
		if on_line: v.add_child(UIKit.label("This is the best model.", "Caption"))
	else:
		var uc := G.model_cost(b); var why := G.model_why(b)
		var gain := Plans.gain(String(b.type), int(b.lvl) + 1); var plan := Plans.lock(Plans.model_plan(String(b.type), int(b.lvl) + 1))
		if plan != "":                                                    # 1.7.0: nobody here knows how yet: say who does
			v.add_child(UIKit.label("Next: %s" % nx)); var pr := UIKit.hbox(3); v.add_child(pr); pr.add_child(UIKit.icon_rect("lock")); var pn := UIKit.note(plan); pn.size_flags_horizontal = Control.SIZE_EXPAND_FILL; pr.add_child(pn)
		else:
			var crow := UIKit.cost_row(uc)
			if uc.size() > 2:                                                   # 0.73.0: a model is built from several things: they sit close, and wrap rather than push the panel wider
				var flow := HFlowContainer.new(); flow.add_theme_constant_override("h_separation", 2); flow.add_theme_constant_override("v_separation", 0); flow.custom_minimum_size.x = 150
				for ch in crow.get_children(): crow.remove_child(ch); flow.add_child(ch)
				crow.queue_free(); v.add_child(flow)
			else: v.add_child(crow)
			var ub := UIKit.button(("Build the %s" % nx) if nx.length() <= 13 or DB.MODELS.has(b.type) else ("Build the %s model" % String(DB.MODEL_WORDS[clampi(int(b.lvl) + 1, 1, 3)])), func(): if G.fit_model(b): Sfx.play("build"); G.toast.emit("Built the %s." % G.model_name(b), "hammer"), "Small"); ub.disabled = why != ""; ub.clip_text = true
			ub.tooltip_text = gain + ("\n" + why if why != "" else "\nIt replaces the old one.")
			v.add_child(ub)
	if G.can_fit(b):                                                      # the fittings bought once for this one station
		var frow := UIKit.hbox(3); v.add_child(frow); var fl := UIKit.label("Install", "Caption"); fl.tooltip_text = "You buy each fitting once per station."; fl.mouse_filter = Control.MOUSE_FILTER_STOP; frow.add_child(fl)
		for fid in DB.FIT_ORDER:
			var fd: Array = DB.FITTINGS[fid]; var got := G.has_fit(b, fid); var short := String(fd[0]).split(" ")[-1].capitalize()
			if got:
				var ch2 := UIKit.chip(short, "Good"); ch2.tooltip_text = "%s (installed)\n%s" % [String(fd[0]), String(fd[1])]; ch2.mouse_filter = Control.MOUSE_FILTER_STOP; frow.add_child(ch2)
			else:
				var fb := UIKit.button(short, func(): if G.buy_fit(b, fid): Sfx.play("build", 0.7); G.toast.emit("Installed %s." % String(fd[0]), "hammer"), "Small")
				fb.disabled = not G.can_pay(fd[2]); fb.tooltip_text = "%s\n%s\nCosts %s." % [String(fd[0]), String(fd[1]), G.cost_words(fd[2])]; frow.add_child(fb)

func _model_foot(f: HBoxContainer) -> void:
	## 1.18.0: the better model of a fixture on the shop floor, in the bar along the bottom: what it takes and the button that builds it, or what unlocks it.
	var nx := G.next_model(b)
	if nx == "": return
	var at := f.get_child_count(); var plan := Plans.lock(Plans.model_plan(String(b.type), int(b.lvl) + 1)); var gain := Plans.gain(String(b.type), int(b.lvl) + 1); var row := UIKit.hbox(4); row.name = "Model"; row.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(UIKit.spacer(6, 1))
	if plan != "":
		row.add_child(UIKit.icon_rect("lock")); var l := UIKit.label("%s: %s" % [nx, plan.trim_suffix(".").to_lower()], "Soft"); l.tooltip_text = gain; l.mouse_filter = Control.MOUSE_FILTER_STOP; l.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(l)
	else:
		var why := G.model_why(b); var ub := UIKit.button("Build the %s model" % String(DB.MODEL_WORDS[clampi(int(b.lvl) + 1, 1, 3)]), func(): if G.fit_model(b): Sfx.play("build"); G.toast.emit("Built the %s." % G.model_name(b), "hammer"), "Small"); ub.disabled = why != ""; ub.tooltip_text = gain + ("\n" + why if why != "" else "\nIt replaces the old one."); row.add_child(ub); row.add_child(UIKit.cost_row(G.model_cost(b)))
	f.add_child(row); f.move_child(row, at)
func _seal_by_hand() -> void: Jobs.open(hud, b, Jobs.seal(b))

func _show_result(card: Dictionary) -> void:
	if result != null and is_instance_valid(result): result.queue_free()
	result = CardView.new(); result.show_card(card); result.z_index = 10; result.top_level = true
	result.global_position = global_position + Vector2(size.x / 2 - 68, size.y / 2 - 104); add_child(result); result_t = 1.8
	result.scale = Vector2(0.2, 0.2); result.pivot_offset = Vector2(68, 103)
	var tw := result.create_tween(); tw.tween_property(result, "scale", Vector2.ONE, 0.25).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)

static var hall_tab := "Today"
static var grow_tab := "Rank and size"
func _header(head: HBoxContainer) -> void:
	if shop == "" and String(b.get("type", "")) == "town_hall": ShopNav.add(head, hud, _hall_name())
func _hall_name() -> String:
	## Which of the shop's pages is up. The names these pages had before 0.77.0 still find them.
	if hall_tab == "Expand": hall_tab = "Grow"; grow_tab = "Rank and size"
	if hall_tab == "Projects": hall_tab = "Grow"; grow_tab = "Projects"
	hall_tab = String({"Overview": "Today", "Production line": "Production"}.get(hall_tab, hall_tab))
	return hall_tab if hall_tab in ["Today", "Marketing", "Production", "Grow"] else "Today"
func _hall(_r: VBoxContainer) -> void:
	## The shop's own pages (DeskShop). (Special orders come to the Letter Box.)
	match _hall_name():
		"Production": DeskShop.production(self)
		"Marketing": DeskShop.marketing(self)
		"Grow": DeskShop.grow(self)
		_: DeskShop.today(self); _arrange()

var press_tab := "Make cards"
var imbue_sel := ""               # 1.0.2: the essence picked in the grid, "zone:strength"
var rp_sel := ""                  # the card picked on the Reprint page (a market key)
var rp_zone := ""                 # its filter: "" every card, a zone, or "spells"
var rp_sort := "price"            # "price", "demand" or "ready"
var proof_sel := 0                # the proof picked on the Proofs page (its uid)
const PRESS_TABS := [["Make cards", "Print"], ["Reprint", "Reprint"], ["Proofs", "Proofs"], ["Staff and equipment", "Staff"]]
func _press_page() -> void: DeskPress.page(self)      # 1.18.0: the four pages of the Card Press

func _table() -> Dictionary:
	## The Restoration Table to work a repair at: this one, or the first in the shop.
	if String(b.get("type", "")) == "restoration_table": return b
	for t in G.state.buildings:
		if String(t.type) == "restoration_table": return t
	return {}

var set_name := ""
var set_pick := []
var case_filter := "All"
var case_sort := "Most valuable"
const CASE_FILTERS := ["All", "Spare copies", "Rare and up"]
const CASE_SORTS := ["Most valuable", "Cheapest", "By zone"]
const CASE_REFILL := [["off", "Leave empty", "A sold card leaves an empty slot until you fill it."], ["dupes", "Refill: spares", "Refills from your spare copies, cheapest first. You always keep one of each card."], ["best", "Refill: most valuable", "Refills with the most valuable card in your binder."]]

func _case() -> void: DeskCase.page(self)      # 1.18.0: the case or the binder, and the page it is filled from

var forge_kind := ""
func _forge(outer: VBoxContainer) -> void:
	## Four kinds of weapon. Pick one: its six grades are listed, each forged from its own materials (0.87.0: not from the one before); below them, honing and the tricks of that kind.
	if forge_kind == "" or not DB.WEAPONS.has(forge_kind): forge_kind = String(G.state.player.weapon)
	var tabs := HFlowContainer.new(); tabs.add_theme_constant_override("h_separation", 2); tabs.add_theme_constant_override("v_separation", 2)      # 1.12.0: nine kinds, on two lines: the ones your class can use come first
	if _at_table(): outer.add_child(tabs)
	var kinds: Array = DB.WEAPON_ORDER.filter(func(k): return G.class_weapon(String(k))) + DB.WEAPON_ORDER.filter(func(k): return not G.class_weapon(String(k)))
	for w in kinds:
		var tb := UIKit.button(String({"Sword and Shield": "Sword", "Twin Daggers": "Daggers", "Throwing Axes": "Axes", "Hand Cannon": "Cannon", "Wand and Tome": "Wand"}.get(String(DB.WEAPONS[w].name), String(DB.WEAPONS[w].name))), func(): forge_kind = w; rebuild(), "Pill"); tb.toggle_mode = true; tb.set_pressed_no_signal(w == forge_kind)
		tb.icon = DB.icon(String(DB.weapon(w, max(1, G.wbest(w))).icon)); tb.tooltip_text = "%s\n%s\n%s" % [String(DB.WEAPONS[w].desc), String(Arsenal.style("", w).right), String(DB.WEAPONS[w].heavy)] + ("" if G.wbest(w) > 0 else "\nYou do not own one.") + ("" if G.class_weapon(String(w)) else "\n" + G.class_why("%s_1" % w)); tabs.add_child(tb)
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
		tbn.disabled = not G.can_pay(nt.cost, true); tbn.tooltip_text = (G.rare_hint(nt.cost) if G.rare_hint(nt.cost) != "" else "You do not have everything it needs.") if tbn.disabled else "Trees and rocks take fewer hits."; tbn.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		if Plans.lock("tools:%d" % (tg + 1)) != "": tbn.queue_free(); trow.add_child(_no_plans("tools:%d" % (tg + 1)))
		else: trow.add_child(tbn)
	else: tcol.add_child(UIKit.note("You already have the best: %s." % G.tool_words(tg)))
	if not table: _wares(r, "smith"); _buy_row(r, "ingot", 5, 60); r.add_child(trow); r.add_child(UIKit.section("Upgrade a weapon")); r.add_child(tabs)
	r.add_child(UIKit.note(String(wd.desc))); r.add_child(UIKit.note("%s (%s)" % [String(Arsenal.style("", w).right), String(Arsenal.style("", w).right_cost)])); r.add_child(UIKit.note(String(wd.heavy)))
	if not G.class_weapon(w): r.add_child(UIKit.label(G.class_why("%s_1" % w), "Warn", true))      # 1.11.0: how this kind fights, and its charged attack
	for g in (range(1, 7) if table else []):
		var it := DB.weapon(w, g); var row := UIKit.hbox(5); row.add_child(UIKit.big_icon(String(it.icon), 24, g > best + 1))
		var col := UIKit.vbox(0); col.size_flags_horizontal = Control.SIZE_EXPAND_FILL; row.add_child(col)
		var nm := UIKit.label(String(it.name)); nm.add_theme_color_override("font_color", DB.GEAR_COL[g].darkened(0.45)); col.add_child(nm)
		col.add_child(UIKit.note("Damage %d" % int(round(float(it.dmg))) + ((",  " + DB.stat_line(it.stats)) if not (it.stats as Dictionary).is_empty() else "")))
		for mv in Knacks.MOVES.get(w, []): if int(mv[0]) == g: col.add_child(UIKit.label("New move, %s: %s" % [String(mv[1]), String(mv[2])], "Green", true))      # 1.9.0: a better blade does more than hit harder
		if G.owns_w(w, g):
			if G.state.player.weapon == w and G.wgrade(w) == g: var il := UIKit.label("Equipped", "Green"); il.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(il)
			else: var ub := UIKit.button("Equip", func(): G.take_up(w, g); hud.world.player.refresh_weapon(); Sfx.play("ui_open", 0.6), "Small"); ub.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(ub)
		elif g == 1:                                                    # the plain first grade is sold on the square; the rest are forged, each from its own materials
			var sl := UIKit.label("Sold at Hammer & Tongs" if table else "Below", "Soft"); sl.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(sl)
		else:
			col.add_child(UIKit.cost_row(it.cost, true))
			var why := G.forge_why(w, g)
			if lvl < int(it.level): var ll := UIKit.label("Level %d" % int(it.level), "Soft"); ll.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(ll)
			if Plans.lock("gear:%d" % g) != "": row.add_child(_no_plans("gear:%d" % g))
			elif _at_table():
				var fb := UIKit.button("Forge", func(): _make_weapon(w, g), "GoldButton")
				fb.disabled = why != ""; fb.tooltip_text = why if why != "" else "You forge it yourself at your table."; fb.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(fb)
			else: var tl := UIKit.label("Forge it at your Crafting Table", "Soft"); tl.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(tl)
		r.add_child(row)
	if not G.owns_w(w, 1) and not table:                               # 0.79.0: the first of a kind is always for sale here, for what it has always cost
		var it1 := DB.weapon(w, 1); var brow := UIKit.hbox(5); brow.add_child(UIKit.big_icon(String(it1.icon), 24, false)); var bcol := UIKit.vbox(0); bcol.size_flags_horizontal = Control.SIZE_EXPAND_FILL; brow.add_child(bcol)
		bcol.add_child(UIKit.label(String(it1.name))); bcol.add_child(UIKit.note("Damage %d" % int(round(float(it1.dmg))))); bcol.add_child(UIKit.cost_row(it1.cost, true))
		var bb1 := UIKit.button("Buy", func(): if G.pay(it1.cost, true): G.add_weapon(w, 1); G.recalc(); Sfx.play("anvil"); G.toast.emit("Bought: %s. Press R to swap weapons." % String(it1.name), "sword"); G.changed.emit(), "GoldButton")
		bb1.disabled = not G.can_pay(it1.cost, true); bb1.size_flags_vertical = Control.SIZE_SHRINK_CENTER; brow.add_child(bb1); r.add_child(brow)
	if best > 0 and not table:
		var hrow := UIKit.hbox(6); var hc := UIKit.vbox(0); hc.size_flags_horizontal = Control.SIZE_EXPAND_FILL; hrow.add_child(hc)
		var l: int = int(G.state.player.wlv[w]); hc.add_child(UIKit.label("Upgrades: +%d of 5" % (l - 1))); hc.add_child(UIKit.note("+18% damage per upgrade."))
		if l < 6:
			var cost := {"ore": 6 * l * l, "flint": 3 * l, "gold": 150 * l * l}
			if l >= 3: cost["crystal"] = 4 * (l - 2)
			hc.add_child(UIKit.cost_row(cost, true))
			var hb := UIKit.button("Upgrade", func(): if G.pay(cost, true): temper_w = w; Sfx.play("anvil", 0.6, 0.08); _tempered()); hb.disabled = not G.can_pay(cost, true); hb.size_flags_vertical = Control.SIZE_SHRINK_CENTER; hrow.add_child(hb)
		else: hrow.add_child(UIKit.label("Fully upgraded", "Green"))
		r.add_child(hrow)
		for pk in DB.PERKS.get(w, []):
			var prow := UIKit.hbox(6); var has: bool = G.has_perk(pk[0]); var need: bool = int(G.state.player.wlv[w]) < int(pk[3])
			prow.add_child(UIKit.icon_rect("check" if has else ("lock" if need else "star")))
			var pl := UIKit.label("%s: %s" % [pk[1], pk[2]] if not need else "%s: unlocks at upgrade +%d" % [pk[1], int(pk[3]) - 1], "Soft", true); pl.size_flags_horizontal = Control.SIZE_EXPAND_FILL; pl.custom_minimum_size.x = 200; prow.add_child(pl)
			if not has and not need:
				var pb := UIKit.button("%s gold" % Coin.s(pk[4]), func(): if G.pay({"gold": pk[4]}): G.state.player.perks.append(pk[0]); Sfx.play("anvil"); G.toast.emit("Learned: %s" % pk[1], "sword")); pb.disabled = G.funds() < Coin.q(int(pk[4])); prow.add_child(pb)
			r.add_child(prow)
	outer.add_child(UIKit.fill(r, 200))                               # 1.17.0: one list that fills the column (one inside another stopped short of the foot and cut its last row)

func _tempered() -> void:
	G.state.player.wlv[temper_w] = int(G.state.player.wlv[temper_w]) + 1
	Sfx.play("reward", 0.6); G.toast.emit("%s upgraded: +18%% damage." % String(DB.WEAPONS[temper_w].name), "sword"); G.changed.emit()

# ------------------------------------------------------------------ 0.73.0: the Crafting Table: your own weapons and armor, made by hand
static var craft_tab := "weapons"
func _at_table() -> bool: return shop == "" and String(b.get("type", "")) == "craft_table"
func _no_plans(p: String) -> Control:
	## 1.7.0: in place of a button: whose plans this waits for.
	var v := UIKit.vbox(0); v.size_flags_vertical = Control.SIZE_SHRINK_CENTER; v.custom_minimum_size.x = 104; var h := UIKit.hbox(2); v.add_child(h); h.add_child(UIKit.icon_rect("lock")); h.add_child(UIKit.label("Needs plans", "Soft"))
	var who := UIKit.note(String(BossBook.ALL[Plans.from(p)].name)); who.tooltip_text = Plans.lock(p); who.mouse_filter = Control.MOUSE_FILTER_STOP; v.add_child(who); return v
func _wares(r: VBoxContainer, shop_id: String) -> void:
	## What this shop has in today: five pieces for gold, new every morning.
	r.add_child(UIKit.section("For sale today", UIKit.label("New pieces every morning", "Soft")))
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
		bb.disabled = why != ""; bb.tooltip_text = why if why != "" else ("You equip it right away." if smith else "You equip it right away if it is better."); bb.size_flags_vertical = Control.SIZE_SHRINK_CENTER; bb.custom_minimum_size.x = 64; row.add_child(bb); r.add_child(row)
	r.add_child(HSeparator.new())
func _craft_job(title: String, cost: Dictionary, kind: String, ok: Callable, make: Callable, extra := {}) -> void:
	## One piece of gear at the bench. The gold is paid with the rest; what good work saves comes back in materials.
	## `extra` says what exactly is being made (the weapon type, the gear slot, the grade), so the bench can set out the right work for it.
	var stuff := cost.duplicate(); stuff.erase("gold"); var st := {"done": false}; var gold := int(cost.get("gold", 0))
	Jobs.open(hud, b, {"title": title, "game": "forge", "uses": stuff, "makes": {}, "opts": extra.merged({"kind": kind}), "own": true,
		"note": ("Also costs %s gold. " % Coin.s(gold) if gold > 0 else "") + "Good work returns %d%% of the materials. Great work returns %d%%." % [int(DB.CRAFT_BACK[1] * 100), int(DB.CRAFT_BACK[2] * 100)],
		"tiers": [{"s": "No materials returned"}, {"s": "%d%% of materials returned" % int(DB.CRAFT_BACK[1] * 100)}, {"s": "%d%% of materials returned" % int(DB.CRAFT_BACK[2] * 100)}], "extra": ("Also costs %s gold." % Coin.s(gold)) if gold > 0 else "",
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
	col.add_child(UIKit.label("%d %s" % [n, Jobs.plural(String(DB.ITEMS[id][0]).to_lower(), n)])); col.add_child(UIKit.note("Making your own is cheaper."))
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
		for q in Knacks.about(String(g.id)): col.add_child(UIKit.label(("Full set, %s: %s" if gear_slot != "charm" else "%s: %s") % [String(q[0]), String(q[1])], "Green" if q[2] else "Soft", true))
		if on:
			var ob := UIKit.button("Unequip", func(): G.unequip(gear_slot); Sfx.play("ui_click"), "Small"); ob.size_flags_vertical = Control.SIZE_SHRINK_CENTER; var wl := UIKit.label("Worn", "Green"); wl.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(wl); row.add_child(ob)
		elif owned:
			var wb := UIKit.button("Wear", func(): G.equip(g.id); Sfx.play("equip", 0.5)); wb.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(wb)
		else:
			col.add_child(UIKit.cost_row(g.cost, true))
			var cb := UIKit.button("Make", func(): _make_gear(String(g.id)), "GoldButton")
			cb.disabled = lvl < int(g.level) or not G.can_pay(g.cost, true) or not _at_table()
			cb.tooltip_text = "Make it at your Crafting Table." if not _at_table() else ("Needs hero level %d" % int(g.level)) if lvl < int(g.level) else (G.rare_hint(g.cost) if G.rare_hint(g.cost) != "" else "You make it yourself. You equip it right away if it is better.")
			cb.size_flags_vertical = Control.SIZE_SHRINK_CENTER
			if Plans.lock("gear:%d" % t) != "": row.add_child(_no_plans("gear:%d" % t)); cb.queue_free(); list.add_child(row); continue
			if lvl < int(g.level): var ll := UIKit.label("Level %d" % int(g.level), "Soft"); ll.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(ll)
			row.add_child(cb)
		list.add_child(row)
	r.add_child(UIKit.fill(list))
	var st := G.set_tier()
	r.add_child(UIKit.label(("%s set: +%d extra health and +%d%% extra attack." % [DB.GEAR_TIER[st], int(G.SET_HP) * st, int(G.SET_ATK) * st]) if st > 0 else "Wearing four pieces of the same grade gives you a special power.", "Soft", true))
