class_name BookCards
## 1.7.0: the Cards page of the hero's book: a binder of real cards, eight pockets to a spread, with the deck box beside it. The tabs on
## the binder's edge show one element (or one kind of spell card); the wheel and the corners turn its pages. Click a card and you are
## holding it: it stands over the deck box at full size, with the one button that puts it in the deck or takes it out. A right click does
## that at once.
const PER := 8
const POCKETS := [Vector2(25, 47), Vector2(129, 47), Vector2(25, 201), Vector2(129, 201), Vector2(262, 47), Vector2(366, 47), Vector2(262, 201), Vector2(366, 201)]
const ELEMENTS := ["fire", "water", "nature", "earth", "storm", "frost", "shadow", "crystal"]
const SPELL_KINDS := [["", "All cards", "deck", "all"], ["spell", "Spells", "essence", "shadow"], ["utility", "Utility", "book", "frost"], ["trap", "Traps", "tether", "fire"], ["gear", "Gear", "shield", "slate"], ["field", "Fields", "el_nature", "nature"]]
const SORTS := [["best", "Best first"], ["cost", "Cheapest"], ["atk", "Most attack"], ["hp", "Most health"], ["new", "Newest"]]

static func build(win) -> void:
	var st: Control = win.stage("cards")
	# ---- what the binder is open at
	var x := 24.0
	for nm in ["Creatures", "Spells and utility", "Proofs"]:
		var words: String = {"Creatures": "Creatures", "Spells and utility": "Spells", "Proofs": "Queue %d" % G.line_at(0).size()}[nm]
		var tb := UIKit.button(words, func(): win.cards_view = nm; win.card_page = 0; win.rebuild(), "Pill"); tb.toggle_mode = true; tb.set_pressed_no_signal(win.cards_view == nm)
		tb.tooltip_text = {"Creatures": "The creatures you own.", "Spells and utility": "Every spell, utility, trap, gear and field card.", "Proofs": "Cards waiting to be printed at the Card Press."}[nm]
		win.put(tb, Vector2(x, 29), Vector2(66, 17)); x += 68.0
	match String(win.cards_view):
		"Creatures": _creatures(win, st)
		"Proofs": _proofs(win, st)
		_: _spells(win, st)
	_box(win, st)

# ------------------------------------------------------------------ the binder
static func _tools(win, list: Array) -> void:
	## At the head of the right-hand page: up to two switches, laid from the right.
	var x := 464.0
	for t in list:
		var b := UIKit.button(String(t[0]), t[1], "Pill"); b.toggle_mode = bool(t[2]); b.set_pressed_no_signal(bool(t[3])); b.tooltip_text = String(t[4]); b.add_theme_font_size_override("font_size", 13); var w: float = float(t[5])
		x -= w; win.put(b, Vector2(x, 29), Vector2(w - 2.0, 17))

static func _tabs(win, list: Array) -> void:
	## The tabs down the edge of the binder: [name, icon, cloth, is it open, what it does].
	var y := 34.0
	for t in list:
		var on: bool = t[3]; var b := Button.new(); b.focus_mode = Control.FOCUS_NONE; b.icon = DB.icon(String(t[1])); b.icon_alignment = HORIZONTAL_ALIGNMENT_LEFT; b.tooltip_text = String(t[0])
		for s in [["normal", "on" if on else "off"], ["hover", "on" if on else "hover"], ["pressed", "on"], ["focus", "on" if on else "off"]]:
			var sb := StyleBoxTexture.new(); sb.texture = UIKit.kit_tex("side_all_on"); sb.region_rect = UIKit.kit_rect("side_%s_%s" % [t[2], s[1]]); sb.content_margin_left = 5 if on else 2; b.add_theme_stylebox_override(String(s[0]), sb)
		b.pressed.connect(func(): Sfx.play("ui_click", 0.6); (t[4] as Callable).call()); win.put(b, Vector2(484, y), Vector2(26, 32)); y += 34.0

static func _pages(win, st: Control, count: int, make: Callable) -> void:
	## Lay out the spread the binder is open at: make(i) builds the card for place i.
	var last: int = maxi(0, (count - 1) / PER); win.card_page = clampi(int(win.card_page), 0, last)
	for k in PER:
		var i: int = int(win.card_page) * PER + k
		if i < count: var c: Control = make.call(i); win.put(c, POCKETS[k], Vector2(CardSlot.W, CardSlot.H))
	var turn := func(d: int) -> void:
		var to := clampi(int(win.card_page) + d, 0, last)
		if to != int(win.card_page): win.card_page = to; Sfx.play("card", 0.5); win.rebuild()
	if last > 0:
		var pg := UIKit.label("%d of %d" % [int(win.card_page) + 1, last + 1], "LightStrong"); pg.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; pg.add_theme_font_size_override("font_size", 12); win.put(pg, Vector2(280, 31), Vector2(36, 14))
		for a in [[-1, "<", 264.0, "Previous page"], [1, ">", 316.0, "Next page"]]:
			var ab := UIKit.button(String(a[1]), func(): turn.call(int(a[0])), "Small"); ab.disabled = clampi(int(win.card_page) + int(a[0]), 0, last) == int(win.card_page); ab.tooltip_text = "%s  (mouse wheel)" % String(a[3]); win.put(ab, Vector2(float(a[2]), 29), Vector2(17, 17))
	win.wheel = turn

static func _empty(win, words: String) -> void:
	var l := UIKit.label(words, "Light", true); l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER; win.put(l, Vector2(34, 80), Vector2(184, 90))

static func _creatures(win, st: Control) -> void:
	var list := [["Every element", "deck", "all", win.card_filter == "", func(): win.card_filter = ""; win.card_page = 0; win.rebuild()]]
	for el in ELEMENTS: list.append(["Only %s cards" % String(el).capitalize(), "el_" + el, el, win.card_filter == el, func(): win.card_filter = el; win.card_page = 0; win.rebuild()])
	_tabs(win, list)
	var si := SORTS.map(func(o): return o[0]).find(win.card_sort); si = maxi(0, si)
	_tools(win, [[String(SORTS[si][1]), func(): win.card_sort = String(SORTS[(si + 1) % SORTS.size()][0]); win.card_page = 0; win.rebuild(), false, false, "The order the cards are in. Click to change it.", 62.0],
		["Not in deck", func(): win.hide_deck = not win.hide_deck; win.card_page = 0; win.rebuild(), true, win.hide_deck, "Hide cards that are already in your deck.", 68.0]] if G.state.cards.size() > 0 else [])
	var all: Array = G.state.cards.filter(func(c): return not c.has("spell"))
	var cards: Array = all.filter(func(c): return (win.card_filter == "" or String(DB.species[c.sp].element) == win.card_filter) and not (win.hide_deck and G.state.player.deck.has(int(c.uid))))
	match String(win.card_sort):
		"cost": cards.sort_custom(func(a, b): return [int(Ring.stats(a).cost), -G.card_value(a)] < [int(Ring.stats(b).cost), -G.card_value(b)])
		"atk": cards.sort_custom(func(a, b): return int(Ring.stats(a).atk) > int(Ring.stats(b).atk) or (int(Ring.stats(a).atk) == int(Ring.stats(b).atk) and int(Ring.stats(a).hp) > int(Ring.stats(b).hp)))
		"hp": cards.sort_custom(func(a, b): return int(Ring.stats(a).hp) > int(Ring.stats(b).hp) or (int(Ring.stats(a).hp) == int(Ring.stats(b).hp) and int(Ring.stats(a).atk) > int(Ring.stats(b).atk)))
		"new": cards.sort_custom(func(a, b): return int(a.uid) > int(b.uid))
		_: cards.sort_custom(func(a, b): return G.card_value(a) > G.card_value(b))
	if all.is_empty(): _empty(win, "No cards yet. Make them at your Card Press.")
	elif cards.is_empty(): _empty(win, "No cards match. Try another tab.")
	_pages(win, st, cards.size(), func(i: int) -> Control:
		var c: Dictionary = cards[i]; var th := CardSlot.new().setup(c, "D" if G.state.player.deck.has(int(c.uid)) else ("S" if c.get("stall", false) else ("B" if c.get("fresh", false) else ""))); th.selected = int(c.uid) == int(win.sel_card)
		th.pressed.connect(func(): win.sel_card = 0 if int(win.sel_card) == int(c.uid) else int(c.uid); Sfx.play("card", 0.4); win.rebuild())
		th.gui_input.connect(func(ev): if ev is InputEventMouseButton and ev.pressed and ev.button_index == MOUSE_BUTTON_RIGHT: move(win, c))
		return th)

static func _spells(win, st: Control) -> void:
	## Every spell and utility card there is, cheapest first. One you do not own is dark; one you do not know lies face down.
	_tabs(win, SPELL_KINDS.map(func(k): return [k[1], k[2], k[3], win.spell_kind == String(k[0]), func(): win.spell_kind = String(k[0]); win.card_page = 0; win.rebuild()]))
	_tools(win, [["Owned", func(): win.owned_only = not win.owned_only; win.card_page = 0; win.rebuild(), true, win.owned_only, "Only the cards you own.", 48.0]])
	var ids: Array = Ring.shown_order().filter(func(id): return (win.spell_kind == "" or String(Ring.SPELLS[id].kind) == win.spell_kind) and (not win.owned_only or G.spell_count(id) > 0))
	ids = ids.filter(func(q): return G.spell_found(q)) + ids.filter(func(q): return not G.spell_found(q))      # the ones you know first
	if ids.is_empty(): _empty(win, "No cards match. Try another tab.")
	_pages(win, st, ids.size(), func(i: int) -> Control:
		var id := String(ids[i]); var th := CardSlot.new().setup_spell(id, G.spell_count(id), "D" if G.spell_in_deck(id) > 0 else "", not G.spell_found(id)); th.selected = id == win.sel_spell
		th.pressed.connect(func(): win.sel_spell = "" if win.sel_spell == id else id; Sfx.play("card", 0.4); win.rebuild()); return th)

static func _proofs(win, st: Control) -> void:
	## 1.0.2: every card that has been imbued and is waiting to be printed, in the order the press will print them.
	var es: Array = G.proofs(); var worth := 0
	for e in es: worth += G.card_value(e.c)
	if es.is_empty(): _empty(win, "Nothing is waiting to be printed. Choose cards at the Card Press."); return
	var w := UIKit.label("worth about %s gold" % Coin.s(worth), "CaptionLight"); w.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT; win.put(w, Vector2(348, 31), Vector2(114, 14))
	if not es.any(func(e): return int(e.c.uid) == int(win.proof_sel)): win.proof_sel = 0
	_pages(win, st, es.size(), func(i: int) -> Control:
		var e: Dictionary = es[i]; var th := CardSlot.new().setup(e.c, "1" if e.get("first", false) else ""); th.selected = int(e.c.uid) == int(win.proof_sel); th.tooltip_text = "Number %d in line" % (i + 1)
		th.pressed.connect(func(): win.proof_sel = 0 if int(win.proof_sel) == int(e.c.uid) else int(e.c.uid); Sfx.play("card", 0.4); win.rebuild()); return th)

# ------------------------------------------------------------------ the deck
static func move(win, c: Dictionary) -> void:
	## Put a creature card in the deck, or take it out.
	if G.state.player.deck.has(int(c.uid)): G.state.player.deck[G.state.player.deck.find(int(c.uid))] = 0; Sfx.play("ui_close", 0.4); G.recalc(); G.changed.emit(); return
	var slot: int = G.state.player.deck.find(0)
	if G.deck_copies(String(c.sp)) >= Ring.COPIES: G.toast.emit("You already have two of that creature in your deck. Two is the limit, whatever the rarity.", "deck"); Sfx.play("error", 0.5); return
	if slot < 0 or slot >= G.deck_size() or G.deck_total() >= G.deck_size(): G.toast.emit("Your deck is full. Remove a card first.", "deck"); Sfx.play("error", 0.5); return
	G.state.player.deck[slot] = int(c.uid); c.stall = false; c.erase("fresh"); Sfx.play("ui_click", 0.5); G.recalc(); G.flag("deck"); G.changed.emit()

static func _box(win, st: Control) -> void:
	## The deck box: its label, the cards filed in it by cost, and a small chart of what they cost. If you are holding a card it stands in front.
	var n: int = G.deck_total(); var size: int = G.deck_size()
	var l1 := UIKit.label("Your deck", "Strong"); l1.add_theme_font_size_override("font_size", 15); win.put(l1, Vector2(526, 31), Vector2(98, 16))
	var l2 := UIKit.label("%d of %d cards" % [n, size], "Caption" if n == size else "Warn"); l2.add_theme_font_size_override("font_size", 12); win.put(l2, Vector2(526, 45), Vector2(98, 14))
	var tip := "%s, %s. A card costs %.1f spirit on average.\nYour deck is only for playing cards. It doesn't affect fights underground." % [DB.n(G.deck_count(), "creature"), DB.n(G.spell_deck().size(), "spell"), Ring.mean_cost(G.ring_deck())]
	if n < size: tip += "\nWhen you play at a table, the house fills your %d empty spots with basic cards. Tournaments require %d cards of your own." % [size - n, size]
	for l in [l1, l2]: l.tooltip_text = tip; l.mouse_filter = Control.MOUSE_FILTER_STOP
	var held = _held(win)
	if held != null: return
	var all: Array = []
	for i in size:
		var id := int(G.state.player.deck[i]); var c = G.find(G.state.cards, id) if id != 0 else null
		if c != null: all.append([int(Ring.stats(c).cost), 0, String(DB.species[c.sp].name), c])
	for s in G.spell_deck(): all.append([int(Ring.SPELLS[s].cost), 1, String(Ring.SPELLS[s].name), {"spell": String(s)}])
	all.sort_custom(func(a, b): return [a[0], a[1], a[2]] < [b[0], b[1], b[2]])
	var y := 69.0; var foot := 306.0; var pitch := minf(DeckRow.H, (foot - y - 2.0) / maxf(1.0, all.size()))      # a full deck still fits
	if pitch < DeckRow.SLIM: pitch = floorf(pitch)
	for i in all.size():
		var c: Dictionary = all[i][3]; var tall := minf(foot - y, 226.0 * DeckRow.K) if i == all.size() - 1 and pitch >= DeckRow.SLIM else pitch; var dr := DeckRow.new().setup(c, tall)
		dr.pressed.connect(func():
			if c.has("spell"): win.sel_spell = String(c.spell); win.cards_view = "Spells and utility"
			else: win.sel_card = int(c.uid); win.cards_view = "Creatures"
			Sfx.play("card", 0.4); win.rebuild())
		win.put(dr, Vector2(522, y), Vector2(DeckRow.W, tall)); y += pitch
	if all.is_empty(): var e := UIKit.label("Empty. Click a card in the binder, then add it to your deck.", "Light", true); e.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; win.put(e, Vector2(524, 130), Vector2(100, 60))
	var ch := Chart.new(); ch.tooltip_text = "How many of your cards cost 1 spirit, 2 spirit, 3 spirit and so on.\n" + tip
	for a in all: ch.n[clampi(int(a[0]) - 1, 0, 5)] += 1
	win.put(ch, Vector2(520, 314), Vector2(108, 40))

class Chart extends Control:
	## How many cards of each cost are in the deck, as brass bars on the front of the box.
	var n := [0, 0, 0, 0, 0, 0]
	func _draw() -> void:
		var f: Font = DB.fonts["Jersey15-Regular"]; var top: int = maxi(4, n.max())
		draw_rect(Rect2(0, 0, 108, 40), Color(0.12, 0.07, 0.05, 0.55)); draw_rect(Rect2(0, 0, 108, 1), Color(0, 0, 0, 0.5))
		for i in 6:
			var h := roundf(15.0 * float(n[i]) / float(top)); var x := 6.0 + i * 17.0
			if n[i] > 0: draw_rect(Rect2(x - 1, 27 - h, 13, h + 1), UIKit.NIGHT); draw_rect(Rect2(x, 28 - h, 11, h), UIKit.BRASS); draw_rect(Rect2(x, 28 - h, 11, 1), UIKit.BRASS_HI); draw_string(f, Vector2(x - 2, 26 - h), str(n[i]), HORIZONTAL_ALIGNMENT_CENTER, 15, 11, UIKit.CREAM)
			else: draw_rect(Rect2(x, 27, 11, 1), UIKit.WOOD_HI)
			draw_string(f, Vector2(x - 2, 38), str(i + 1) + ("+" if i == 5 else ""), HORIZONTAL_ALIGNMENT_CENTER, 15, 11, UIKit.DIM)

static func _held(win):
	## The card in your hand, at full size over the deck box. Returns it, or null.
	var face: Control = null; var acts: Array = []; var note := ""
	match String(win.cards_view):
		"Creatures":
			var c = G.find(G.state.cards, int(win.sel_card))
			if c == null or c.has("spell"): win.sel_card = 0; return null
			var cv := CardView.new(); cv.show_card(c); face = cv; var inn: bool = G.state.player.deck.has(int(c.uid))
			acts.append(["Remove from deck" if inn else "Add to deck", func(): move(win, c), "Button" if inn else "GoldButton", not inn and G.deck_total() >= G.deck_size(), "Your deck is full. Remove a card first." if not inn and G.deck_total() >= G.deck_size() else ""])
			note = "On sale in the shop" if c.get("stall", false) else ("In the Finished Cards bin" if c.get("fresh", false) else "")
			acts.append(["Deck", func(): win.sel_card = 0; win.rebuild(), "Small", false, "Close this card and look at your deck."])
		"Proofs":
			var e = null
			for q in G.proofs():
				if int(q.c.uid) == int(win.proof_sel): e = q
			if e == null: return null
			var cv := CardView.new(); cv.show_card(e.c); face = cv; var first: bool = e.get("first", false)
			acts.append(["Put back in line" if first else "Print it first", func(): G.proof_first(e); win.rebuild(), "Button" if first else "GoldButton", false, "Return it to its place in line." if first else "Print it on the next sheet."])
			note = "Number %d of %d in line" % [G.proofs().find(e) + 1, G.proofs().size()]; acts.append(["Deck", func(): win.proof_sel = 0; win.rebuild(), "Small", false, "Close this card and look at your deck."])
		_:
			var id := String(win.sel_spell)
			if id == "" or not Ring.SPELLS.has(id): win.sel_spell = ""; return null
			var back := ["Deck", func(): win.sel_spell = ""; win.rebuild(), "Small", false, "Close this card and look at your deck."]
			if not G.spell_found(id):
				var cb := CardView.new(); cb.face_down = true; face = cb; note = "You don't know this card yet. About one in four cards you learn at the Essence Altar is a spell or utility card."; acts.append(back)
			else:
				var sf := SpellFace.new(); sf.show_spell(id); face = sf; var own: int = G.spell_count(id); var inn: bool = G.spell_in_deck(id) > 0
				if own <= 0: note = "You do not own this card."
				elif inn: acts.append(["Remove from deck", func(): G.deck_spell(id, false); Sfx.play("ui_close", 0.4), "Button", false, ""])
				else:
					acts.append(["Add to deck", func():
						var why: String = G.deck_spell(id, true)
						if why != "": G.toast.emit(why, "deck"); Sfx.play("error", 0.5)
						else: Sfx.play("ui_click", 0.5); G.flag("deck"), "GoldButton", G.deck_total() >= G.deck_size(), "Your deck is full. Remove a card first." if G.deck_total() >= G.deck_size() else ""])
				if own > 0: note = "%d spare. Sell spares from a Display Case or Singles Binder." % G.spell_spares(id)
				acts.append(back)
	var sh := ColorRect.new(); sh.color = Color(0.05, 0.02, 0.05, 0.55); sh.mouse_filter = Control.MOUSE_FILTER_STOP; win.put(sh, Vector2(500, 61), Vector2(140, 299))
	var sh2 := ColorRect.new(); sh2.color = Color(0.05, 0.02, 0.05, 0.5); win.put(sh2, Vector2(503, 68), Vector2(136, 226)); win.put(face, Vector2(500, 64), Vector2(136, 226))
	var y := 293.0
	for a in acts:
		var b := UIKit.button(String(a[0]), a[1], String(a[2]) if String(a[2]) != "Button" else ""); b.disabled = bool(a[3]); b.tooltip_text = String(a[4]); var small: bool = String(a[2]) == "Small"
		if not small: b.add_theme_font_size_override("font_size", CardView.fit(b.get_theme_font("font"), b.text, 78.0, [16, 15, 14, 13, 12]))      # (whole, beside the other one)
		win.put(b, Vector2(594 if small else 500, y), Vector2(42 if small else 92, 21))
	if note != "": var nl := UIKit.label(note, "CaptionLight", true); nl.add_theme_constant_override("line_spacing", -3); win.put(nl, Vector2(501, 316), Vector2(136, 42))
	return face
