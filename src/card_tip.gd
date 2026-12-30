class_name CardTip
extends Control
## 1.18.1: what shows when a small card is pointed at: the card itself, as large as a card is, and beside it only what it cannot say for itself: what it
## sells for and how its market stands, how well this copy was made, what the words on it mean, what it is good for in a match, and what a click does.
## CardThumb makes one from its card and from whatever the page it is on has added to its tooltip_text.

const PW := 142.0            # the panel beside the card
const GAP := 8.0
const MOST := 332.0          # the tallest it may be: the screen is 360
const FS := 13
const STEP := 11.0
const GOOD := Color("93ea9b")
const BAD := Color("fc8a7c")
const SOSO := Color("f0c187")
## Lines a page adds that name a price: [how the line begins, what that price is called on the tag].
const PRICED := [["Ticket: ", "Ticket price"], ["Tonight: ", "Tonight's auction"], ["Sells for ", "Sells for"], ["In the bin for ", "Bargain bin price"], ["It would sell from the bin for ", "Bargain bin price"], ["Costs ", "Costs"]]

var card := {}
var kind := "card"
var rows := []               # [how tall, a call that draws it with its top at y], from the top down
var said := []               # everything written on it, for the tests
var tall := 0.0
var z := 1.0                 # larger with the interface (Settings), as far as the screen has room

static func of(c: Dictionary, k: String, more: String) -> CardTip:
	var t := CardTip.new(); t.card = c; t.kind = k; t.mouse_filter = Control.MOUSE_FILTER_IGNORE; t._build(more); return t

func _build(more: String) -> void:
	var v := CardView.new(); v.hints = false; add_child(v); v.show_card(card)
	var price := ""; var what := ""; var foot := []
	for ln in more.split("\n", false):
		var s := String(ln).strip_edges()
		for p in PRICED:
			var e := s.find(" gold")
			if price == "" and s.begins_with(String(p[0])) and e > 0: price = s.substr(String(p[0]).length(), e - String(p[0]).length()); what = String(p[1]); s = s.substr(e + 5).trim_prefix(".").strip_edges(); break
		if s != "": foot.append(s)
	if kind == "card": _money(price, what)
	else: _pair("Worth as a card", Coin.s(G.value_of(card, "pedigree" if int(card.get("gen", 0)) > 0 else "living")), UIKit.CREAM); _pair("Level", str(int(card.get("lvl", 1))), UIKit.CREAM)
	if kind == "card" and card.has("q"): _gap(5.0); _made()
	var ch := _chips()
	if not ch.is_empty(): _gap(4.0); _flow(ch)
	var use := "" if card.has("spell") or kind != "card" else String(Ring.stats(card).tip)      # 1.27.0: what this creature is good for
	var ws := _meanings(); var room := MOST - foot.size() * 24.0 - 18.0 - (45.0 if use != "" else 0.0)
	for r in rows: room -= float(r[0])
	while not ws.is_empty() and ws.reduce(func(t, w): return t + _word_h(w), 0.0) > room: ws.pop_back()      # (on a card with everything there is on it, the last of them go by their names alone)
	if not ws.is_empty():
		_rule()
		for w in ws: _word(w)
	if use != "": _rule(); _use(use)
	if not foot.is_empty():
		_rule()
		for s in foot: _hint(String(s))
	var h := 0.0
	for r in rows: h += float(r[0])
	tall = maxf(CardView.H, ceilf(h)); z = clampf(G.ui_scale(), 1.0, maxf(1.0, 344.0 / tall)); v.scale = Vector2(z, z); custom_minimum_size = (Vector2(CardView.W + GAP + PW, tall) * z).ceil()

# ------------------------------------------------------------------ what it says
func _money(price: String, what: String) -> void:
	var key := G.mkey(card); var worth := G.card_value(card); var now := G.market_price(card); var dw: Array = G.demand_word(key); var pts: Array = G.price_history(key)
	var big := price if price != "" else Coin.s(now); var cap := what if what != "" else "Market price today"; said.append_array([big, cap])
	rows.append([38.0, func(y: float):
		draw_style_box(UIKit.paper_box(UIKit.PAPER_HI, UIKit.LINE, 0, 0), Rect2(_x(), y, PW, 36)); draw_rect(Rect2(_x() + PW - 9, y + 5, 3, 3), Color("2b1d14"))      # the hole for its string
		draw_texture_rect(DB.icon("gold"), Rect2(_x() + 6, y + 10, 16, 16), false); Desk.draw_words(self, big, Vector2(_x() + 27, y - 1), PW - 42.0, 24, UIKit.INK, HORIZONTAL_ALIGNMENT_LEFT, true); Desk.draw_words(self, cap, Vector2(_x() + 27, y + 19), PW - 34.0, FS, UIKit.INK_SOFT)])
	_gap(3.0); _pair("Worth", Coin.s(worth), UIKit.CREAM)
	if price != "": _pair("Market today", Coin.s(now), GOOD if now > worth else (BAD if now < worth else UIKit.CREAM), signi(now - worth))
	if not card.has("slab") and not card.get("worn", false): var bw_: Array = Buyers.word(card); _pair("Buyers in your shop", Buyers.rate(card), {"Good": GOOD, "Warn": SOSO, "Bad": BAD}.get(String(bw_[1]), UIKit.CREAM))      # 1.26.0: who can pay for it
	var col: Color = {"Good": GOOD, "Gold": UIKit.GOLD, "Warn": SOSO, "Bad": BAD}.get(String(dw[1]), UIKit.CREAM); said.append(String(dw[0]))
	rows.append([20.0, func(y: float):                                 # its price over the last seven days, and how the market stands
		var bw := 74.0; draw_rect(Rect2(_x(), y + 2, bw, 16), Color(0, 0, 0, 0.30)); var lo := float(pts.min()); var hi := maxf(float(pts.max()), lo + 1.0); var ln := PackedVector2Array()
		for i in pts.size(): ln.append(Vector2(roundf(_x() + 4.0 + (bw - 9.0) * i / float(pts.size() - 1)), roundf(y + 14.0 - 9.0 * (float(pts[i]) - lo) / (hi - lo))))
		draw_polyline(ln, col, 1.0); draw_rect(Rect2(ln[-1] - Vector2(1, 1), Vector2(3, 3)), UIKit.CREAM); Desk.draw_words(self, String(dw[0]), Vector2(_x() + bw + 2, y + 2), PW - bw - 2.0, FS, col, HORIZONTAL_ALIGNMENT_RIGHT)])

func _made() -> void:
	## How well this copy was made: a word and what it does to the price, and five steps for each of the two things that decide it.
	var q := clampi(int(card.q), 1, 5); var pc := roundi((float(DB.QUALITY_VALUE[q]) - 1.0) * 100.0); _pair("%s quality" % String(DB.QUALITY[q]), "%+d%%" % pc if pc != 0 else "", GOOD if pc > 0 else BAD)
	if not CardMake.made(card): return
	said.append_array(["Printing", "Cutting"])
	rows.append([12.0, func(y: float):
		for k in 2:
			var x := _x() + k * (PW / 2.0 + 1.0); var n := CardMake.step(card, 2 + k) + 3; Desk.draw_words(self, ["Printing", "Cutting"][k], Vector2(x, y - 1), 40.0, FS, UIKit.DIM)
			for i in 5: draw_rect(Rect2(x + 40 + i * 6, y + 2, 5, 6), Color(0, 0, 0, 0.35)); draw_rect(Rect2(x + 40 + i * 6, y + 2, 5, 6) if i < n else Rect2(), [BAD, SOSO, UIKit.DIM, GOOD, UIKit.GOLD][n - 1])])

func _chips() -> Array:
	## What is special about this copy, a word or two each: [words, color].
	var out := []; var i := card
	if String(i.get("finish", "")) == "holo": out.append(["Holographic  +%d%%" % roundi((float(DB.FINISH.holo[1]) - 1.0) * 100.0), Color("146169")])
	if i.has("trophy"): out.append(["Champion, day %d" % int(i.trophy), Color("825106")])
	if String(i.get("promo", "")) != "": out.append(["Promo: %s" % String(DB.biome_info(String(i.promo)).name), Color("825106")])
	if int(i.get("slab", 0)) > 0: out.append(["Graded %d" % int(i.slab), Color("3a5a96")])
	if i.get("mint", false): out.append(["Mint", Color("1e6334")])
	if i.get("worn", false): out.append(["Worn: restore it", Color("871d29")])
	if int(i.get("laid", 0)) > 0: out.append(["Aged %s  +%d%%" % [DB.n(int(i.laid), "night"), int(G.vintage(i) * 100.0)], Color("5e4130")])
	if int(i.get("magic", 0)) > 0: out.append(["%s magic paper  +%d%%" % [String(DB.RARITY[int(i.magic)]), int(G.magic_of(i) * 100.0)], Color("4c3a7a")])
	if i.get("reprint", false) and float(i.get("bonus", 1.0)) < 0.7: out.append(["An old copy  -40%", Color("5e4130")])      # made before 0.61.1
	return out

func _meanings() -> Array: return meanings(card)
static func meanings(card: Dictionary) -> Array:
	## The words on the card that have a meaning of their own: [word, what it means, its family, its mark].
	var out := []
	if card.has("spell"):
		var t := String(Ring.SPELLS[card.spell].text)
		for k in Ring.KW_ORDER: if _names(t, String(Ring.KW[k][0])): out.append([String(Ring.KW[k][0]), String(Ring.KW[k][1]), String(CardTag.KIND[k]), k])
		return out + _words_in(t)
	var st := Ring.stats(card); var says := String(st.text)
	for k in Ring.KW_ORDER: if (st.kw as Array).has(k) or _names(says, String(Ring.KW[k][0])): out.append([String(Ring.KW[k][0]), String(Ring.KW[k][1]), String(CardTag.KIND[k]), k])
	return out + _words_in(says)
static func _names(text: String, word: String) -> bool:
	for w in text.split(" "): if String(w).rstrip(".,;:!?") == word: return true
	return false
static func _words_in(text: String) -> Array:
	## 1.27.0: a ward, a stun, poison or a chill that the card's own words speak of.
	var out := []; var low := text.to_lower()
	for w in Ring.WORDS: if RegEx.create_from_string("\\b%s(s|ned|ed)?\\b" % String(w)).search(low) != null and not text.contains(String(Ring.WORDS[w][1]).left(12)): out.append([String(Ring.WORDS[w][0]), String(Ring.WORDS[w][1]), "plain", ""])
	return out

# ------------------------------------------------------------------ how it is laid
func _x() -> float: return CardView.W + GAP
func _gap(h: float) -> void: rows.append([h, func(_y): pass])
func _rule() -> void: rows.append([9.0, func(y: float): draw_rect(Rect2(_x(), y + 4, PW, 1), Color(1, 0.92, 0.75, 0.16))])
func _pair(a: String, b: String, col: Color, way := 0) -> void:
	## A thing and its number, one at each side; way: an arrow before the number, up or down.
	said.append_array([a, b])
	rows.append([12.0, func(y: float):
		Desk.draw_words(self, a, Vector2(_x(), y - 1), PW - 50.0, FS, UIKit.DIM if b != "" else UIKit.CREAM); Desk.draw_words(self, b, Vector2(_x() + PW - 60.0, y - 1), 60.0, FS, col, HORIZONTAL_ALIGNMENT_RIGHT, true)
		if way != 0:
			var ax := _x() + PW - Desk.wide(b, "Strong", FS) - 10.0
			for k in 4: var ww := 7 - k * 2 if way < 0 else 1 + k * 2; draw_rect(Rect2(ax + (7 - ww) / 2, y + 4 + k, ww, 1), col)])
func _flow(chips: Array) -> void:
	## Small plates with a word or two on each, side by side as long as there is room.
	var lines := [[]]; var x := 0.0
	for c in chips:
		var w := ceilf(Desk.wide(String(c[0]), "", FS)) + 8.0; said.append(String(c[0]))
		if x + w > PW and x > 0.0: lines.append([]); x = 0.0
		lines[-1].append([x, minf(w, PW), c]); x += w + 3.0
	for ln in lines:
		rows.append([15.0, func(y: float):
			for q in ln: var r := Rect2(_x() + float(q[0]), y, float(q[1]), 13); var c: Color = q[2][1]; draw_rect(Rect2(r.position + Vector2(1, 0), r.size - Vector2(2, 0)), c); draw_rect(Rect2(r.position + Vector2(0, 1), r.size - Vector2(0, 2)), c); draw_rect(Rect2(r.position + Vector2(1, 0), Vector2(r.size.x - 2, 1)), c.lightened(0.25)); Desk.draw_words(self, String(q[2][0]), r.position + Vector2(4, -1), r.size.x - 6.0, FS, UIKit.CREAM)])
static func _lines(w: Array) -> Array:
	## [how wide its tag is, then the lines of what it means: the first runs on after the tag].
	var f := Desk.font_of(""); var tw := CardTag.width(f, String(w[0]), String(w[3]) != "", FS); var out := [tw]; var cur := ""
	for t in String(w[1]).split(" "):
		var trial := (cur + " " + String(t)).strip_edges()
		if cur != "" and f.get_string_size(trial, HORIZONTAL_ALIGNMENT_LEFT, -1, FS).x > (PW - tw - 4.0 if out.size() == 1 else PW): out.append(cur); cur = String(t)
		else: cur = trial
	if cur != "": out.append(cur)
	return out
static func _word_h(w: Array) -> float: return 16.0 + STEP * maxi(0, _lines(w).size() - 2)
func _word(w: Array) -> void:
	## A word of the card on its tag, and what it means running on after it.
	var f := Desk.font_of(""); var lines := _lines(w); var tw: float = lines.pop_front(); said.append_array([String(w[0]), String(w[1])])
	rows.append([_word_h(w), func(y: float):
		CardTag.paint(self, Rect2(_x(), y, tw, CardTag.H), String(w[0]), String(w[2]), String(w[3]), FS)
		for i in lines.size(): draw_string(f, Vector2(_x() + (tw + 4.0 if i == 0 else 0.0), y + 10.0 + i * STEP + (1.0 if i > 0 else 0.0)), String(lines[i]), HORIZONTAL_ALIGNMENT_LEFT, -1, FS, UIKit.CREAM)])
func _use(s: String) -> void:
	## What it is good for, with a star before it.
	var f := Desk.font_of(""); var lines := CardView.wrap_at(f, s, PW - 13.0, FS); said.append(s)
	rows.append([STEP * lines.size() + 2.0, func(y: float):
		draw_texture_rect(DB.icon("star"), Rect2(_x(), y + 1, 10, 10), false)
		for i in lines.size(): draw_string(f, Vector2(_x() + 13, y + 10.0 + i * STEP), String(lines[i]), HORIZONTAL_ALIGNMENT_LEFT, -1, FS, SOSO)])
func _hint(s: String) -> void:
	## What a click does, or what else the page has to say about it: small, with a mouse before it if it is about a click.
	var f := Desk.font_of(""); var click := s.begins_with("Click") or s.begins_with("Double-click"); var ind := 11.0 if click else 0.0; var lines := CardView.wrap_at(f, s, PW - ind, FS); said.append(s)
	rows.append([STEP * lines.size() + 2.0, func(y: float):
		if click: TipText.mouse(self, Vector2(_x(), y + 1))
		for i in lines.size(): draw_string(f, Vector2(_x() + ind, y + 10.0 + i * STEP), String(lines[i]), HORIZONTAL_ALIGNMENT_LEFT, -1, FS, UIKit.DIM)])

func _draw() -> void:
	draw_set_transform(Vector2.ZERO, 0.0, Vector2(z, z)); draw_rect(Rect2(3, 3, CardView.W, CardView.H), Color(0, 0, 0, 0.35)); var y := 0.0
	for r in rows: (r[1] as Callable).call(y); y += float(r[0])
