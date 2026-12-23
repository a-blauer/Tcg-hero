class_name CardView
extends Control
## One full-size card (136 x 226): a picture of the creature on its home island, three numbers, one move.
## Everything on it is what the card does in the Ring. Nothing is ever cut off: every line is measured first.

const W := 136
const H := 226
const PAPER := Color("f3e8cc")
const PAPER_D := Color("e4d4ae")
const INK := Color("2e2226")
var card := {}
var face_down := false:
	set(v):
		face_down = v; queue_redraw()
		if not card.is_empty(): _holo()
		_lay_tags()
var shine := 0.0

func _init() -> void:
	custom_minimum_size = Vector2(W, H); mouse_filter = Control.MOUSE_FILTER_IGNORE; clip_contents = true

var spell_face: SpellFace = null
func show_card(c: Dictionary) -> void:
	card = c; queue_redraw()
	if c.has("spell") and spell_face == null: spell_face = SpellFace.new(); spell_face.show_behind_parent = false; add_child(spell_face)      # 0.58.0: a spell or utility proof shows its own face
	if spell_face != null: spell_face.visible = c.has("spell") and not face_down
	if c.has("spell"): spell_face.show_spell(String(c.spell), c)
	_holo(); _lay_tags()
var hints := true:             # 1.10.1: whether its tags say what they mean when pointed at (not in a picture of a card, nor where the table explains it)
	set(v): hints = v; _lay_tags()
func _lay_tags() -> void:
	var out := []
	if hints and not card.is_empty() and not card.has("spell") and not face_down and DB.species.has(card.get("sp", "")):
		var off := Vector2(CardMake.miscut(card))
		for t in text_box(card).tags + trait_tags(card): out.append({"r": Rect2(t.r.position + off, t.r.size), "title": t.word, "says": t.says})
		var ft := foot(card); var ms := made_says(card)              # 1.10.2: and the word at its foot
		if not ms.is_empty(): out.append({"r": Rect2(ft.r.position + off, ft.r.size), "title": ms[0], "says": ms[1]})
	CardTag.lay(self, out)
	if spell_face != null: spell_face.hints = hints and not face_down

func _holo() -> void:
	## 1.5.1: a holographic card wears the prism film (HoloFx) over its picture and its border.
	HoloFx.clear(self)
	if card.is_empty() or face_down or String(card.get("finish", "")) != "holo": return
	HoloFx.over(self, Vector2(W, H), holo_window(card), 3.0, 1.0, float(CardArt.seed_of(card) % 97) if not card.has("spell") else 7.0, HoloFx.kind_of(card))

static func holo_window(c: Dictionary) -> Rect2:
	## Where the foil shows: the picture window (the whole face, for a full-art card).
	if c.has("spell"): return SpellFace.window(String(c.spell))
	var v: int = clampi(int(c.get("v", 0)), 0, 4)
	return Rect2(1, 1, W - 2, 127) if v >= 4 else (Rect2(1, 22, W - 2, 104) if v >= 3 else ART)

func _process(dt: float) -> void:
	## A plain card never moves, so it is drawn once; only a mythic one (its border) and a promo (its stars) are drawn again.
	if face_down or not moves(card): return
	if is_visible_in_tree(): shine = fmod(shine + dt * 0.45, 1.6); queue_redraw()

static func moves(c: Dictionary) -> bool: return not c.is_empty() and not c.has("spell") and (int(c.get("v", 0)) >= 4 or String(c.get("promo", "")) != "")
func _gilt(t: float) -> void:
	## Two short lights going round the gold border, one on the far side from the other.
	var w := W - 3.0; var h := H - 3.0; var all := 2.0 * (w + h)
	for side in 2:
		for k in 16:
			var p := fposmod(t * all * 0.5 + side * all * 0.5 - k * 3.0, all); var at := Vector2(p, 0) if p < w else (Vector2(w, p - w) if p < w + h else (Vector2(w - (p - w - h), h) if p < 2.0 * w + h else Vector2(0, all - p)))
			draw_rect(Rect2(at.round(), Vector2(3, 3)), Color(1.0, 0.98, 0.86, 0.75 * (1.0 - k / 16.0)))

static func trait_text(m: String) -> String: return "%s: %s" % [DB.MODS[m].name, trait_says(m)]
static func trait_says(m: String) -> String:
	## What a trait does to a card: its numbers in the Ring (already in the ones printed on it) and what it adds to the price.
	var d: Dictionary = DB.MODS[m]; var parts := []
	for k in [["hp", "health"], ["atk", "attack"], ["spd", "speed"]]:
		if d.has(k[0]): parts.append("%+d%% %s" % [int(round((float(d[k[0]]) - 1.0) * 100.0)), k[1]])
	if d.has("def"): parts.append("+20% health")
	return (", ".join(parts) + ". " if not parts.is_empty() else "") + "Sells for %d%% more." % int(round((float(d.get("val", 1.0)) - 1.0) * 100.0))
static func trait_tags(c: Dictionary) -> Array:
	## The traits along the foot of the text box: [{word, r, says}]. Three long ones are drawn in smaller letters rather than one being dropped.
	var f: Font = DB.fonts["Jersey10-Regular"]; var ms: Array = (c.get("mods", []) as Array).slice(0, 3); var out := []
	for sz in [16, 13, 11]:
		out.clear(); var x := 9.0
		for m in ms:
			var w := CardTag.width(f, String(DB.MODS[m].name), false, sz); out.append({"word": String(DB.MODS[m].name), "r": Rect2(x, 190, w, CardTag.H), "says": trait_says(m), "sz": sz}); x += w + 2.0
		if x <= W - 7.0: break
	return out

static func deck_text(c: Dictionary) -> String:
	var e = DB.ELEMENT[DB.species[c.sp].element]
	var units: float = (int(c.v) + 1) * (float({"echo": 1.0, "living": 1.4, "essence": 1.4, "pedigree": 1.7}.get(String(c.get("grade", "living")), 1.4)))
	return e[1] % (units * float(e[2]))

static func fit(font: Font, text: String, width: float, sizes: Array) -> int:
	## The largest of the given sizes at which the text fits the width.
	for sz in sizes:
		if font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, sz).x <= width: return sz
	return sizes[-1]

const ART := Rect2(6, 24, 124, 100)        # the picture window

## 0.92.0: the frame is drawn art (art_src/art92_cardsframe_frames.py: assets/ui/cards.png, 6 kinds x 5 rarities of 136 x 226): the border,
## the name plate and its spirit coin, the window, the ribbon and the attack and health gems, the text box. The card's own words and numbers are
## laid on it here, in palette colours, on whole pixels. Epic creatures run their picture to the card's sides (134 x 104 at (1, 22)); Mythic
## creatures are full art (the picture is the whole face) with the face on dark translucent plates.
const INK0 := Color("141019")
const INK2 := Color("2b2536")
const LORE := Color("59483c")
const LIGHT := Color("f8ecd4")
const LIGHT_D := Color("d1c5ad")
const NUM := Color("fbf1df")
## The element's badge, in its palette ramp: [deep, mid, light].
const ELEM_RAMP := {"nature": [Color("055d35"), Color("0b7c33"), Color("98bd58")], "earth": [Color("614228"), Color("8e6e4c"), Color("b8a58b")], "fire": [Color("6a1c1c"), Color("b0351f"), Color("f6a63a")],
	"frost": [Color("566e85"), Color("7a9ab2"), Color("cfedfb")], "water": [Color("133662"), Color("285888"), Color("6ea2c9")], "storm": [Color("845f03"), Color("af8b22"), Color("f3cf76")],
	"crystal": [Color("742266"), Color("a64388"), Color("f689bd")], "shadow": [Color("2c1252"), Color("4f2d75"), Color("996aae")]}
static func frame_src(kind: int, v: int) -> Rect2: return Rect2(clampi(v, 0, 4) * W, clampi(kind, 0, 5) * H, W, H)

static func num(ci: CanvasItem, at: Vector2, w: float, text: String, size := 20, col := NUM) -> void:
	## A number on a gem or a coin: the pixel face, light, with a dark ring round it.
	var f: Font = DB.fonts["Jersey20-Regular"] if size >= 20 else DB.fonts["Jersey15-Regular"]      # the pixel face only at its own size; small numbers in the reading face
	ci.draw_string_outline(f, at, text, HORIZONTAL_ALIGNMENT_CENTER, w, size, 4 if size >= 20 else 3, INK0); ci.draw_string(f, at, text, HORIZONTAL_ALIGNMENT_CENTER, w, size, col)

static func badge(ci: CanvasItem, c: Vector2, element: String) -> void:
	## Its element, set into the corner of the picture: a disc in the element's colours, a dark ring, the element's mark.
	var e: Array = ELEM_RAMP.get(element, ELEM_RAMP["earth"])
	ci.draw_circle(c, 10.0, INK0); ci.draw_circle(c, 9.0, e[1]); ci.draw_arc(c, 8.0, PI * 1.05, PI * 1.7, 8, e[2], 1.0); ci.draw_arc(c, 8.0, PI * 0.05, PI * 0.7, 8, e[0], 1.0)
	ci.draw_texture(DB.icon("el_" + element), (c - Vector2(8, 8)).round())

static func finish(ci: CanvasItem, card: Dictionary, win: Rect2, t: float) -> void:
	## A promo's stars, laid over the picture (before the frame goes on). 1.10.2: a light moving over a card's picture means one thing, that it is
	## holographic, so a rare card and a well-made one have none. 1.5.1: a holographic card's
	## film is HoloFx, a shader laid over the finished card (it needs to see the picture under it).
	if String(card.get("promo", "")) != "":                        # 1.1.0: a promo found out in the world: stars drifting over the picture, and its stamp
		for i in 9:
			var sx := win.position.x + 5 + (i * 37 + int(t * 12.0)) % int(win.size.x - 10); var sy := win.position.y + 5 + (i * 23 + int(t * 7.0)) % int(win.size.y - 10)
			var on := (i + int(t * 4.0)) % 3 != 0
			if on: ci.draw_rect(Rect2(sx - 1, sy, 3, 1), Color("fff2c0")); ci.draw_rect(Rect2(sx, sy - 1, 1, 3), Color("fff2c0"))
		var sp := Vector2(win.position.x + 4, win.end.y - 14)
		ci.draw_rect(Rect2(sp, Vector2(31, 11)), INK0); ci.draw_rect(Rect2(sp + Vector2(1, 1), Vector2(29, 9)), Color("e6b832")); ci.draw_rect(Rect2(sp + Vector2(1, 1), Vector2(29, 1)), Color("fec665"))
		ci.draw_string(DB.fonts["Jersey10-Regular"], sp + Vector2(0, 9), "PROMO", HORIZONTAL_ALIGNMENT_CENTER, 31, 12, INK0)

static func cut(ci: CanvasItem, off: Vector2i, band: Color, w := W, h := H) -> void:
	## A bad cut: the print sits off the middle of the card, so the border is wider on one side; the card's own edge is drawn again.
	if off == Vector2i.ZERO: return
	if off.x > 0: ci.draw_rect(Rect2(0, 0, off.x + 1, h), band)
	elif off.x < 0: ci.draw_rect(Rect2(w + off.x - 1, 0, -off.x + 1, h), band)
	if off.y > 0: ci.draw_rect(Rect2(0, 0, w, off.y + 1), band)
	elif off.y < 0: ci.draw_rect(Rect2(0, h + off.y - 1, w, -off.y + 1), band)
	ci.draw_rect(Rect2(1, 0, w - 2, 1), INK0); ci.draw_rect(Rect2(1, h - 1, w - 2, 1), INK0); ci.draw_rect(Rect2(0, 1, 1, h - 2), INK0); ci.draw_rect(Rect2(w - 1, 1, 1, h - 2), INK0)

func _draw() -> void:
	var f: Font = DB.fonts["Jersey10-Regular"]; var f15: Font = DB.fonts["Jersey15-Regular"]
	if card.is_empty() or face_down:                              # the back: the shop's own mark, the same on every card
		if spell_face != null: spell_face.visible = false
		Logo.draw_back(self, Rect2(0, 0, W, H), Logo.of(G.state)); return
	if card.has("spell"):
		if spell_face != null: spell_face.visible = true
		return
	var s = DB.species[card.sp]; var v: int = clampi(int(card.v), 0, 4); var st := Ring.stats(card); var rc: Color = DB.RARITY_COL[v]
	var full := v >= 4; var wide := v >= 3                                                   # epic: the picture runs to the card's edges. Mythic: it runs under the whole face.
	var off := CardMake.miscut(card); draw_set_transform(Vector2(off))                       # a bad cut: everything printed sits off the middle
	var art := ART if not wide else (Rect2(1, 1, W - 2, H - 2) if full else Rect2(1, 22, W - 2, 104))
	# ---- the picture first; the frame and the face go over it
	draw_rect(Rect2(1, 1, W - 2, H - 2), PAPER)
	if CardPic.has(String(card.sp)):                               # 0.92.0: the creature's own composed picture, at its own size
		CardPic.draw(self, String(card.sp), v, art.position)
		CardMake.slipped(self, card, art if not full else Rect2(1, 1, W - 2, 127))      # a plate that slipped: its colour past one edge
	else:
		CardArt.slip = CardMake.misprint(card); CardArt.slip_col = CardMake.fringe(card)          # a badly printed card has one colour off its outlines
		CardArt.paint(self, card, art if not full else Rect2(1, 1, W - 2, 127), shine + float(CardArt.seed_of(card) % 7))
		CardArt.slip = Vector2.ZERO
		if full: draw_rect(Rect2(1, 128, W - 2, H - 129), Color("2b2536"))                         # an older picture covers only the top: the rest of the face is dark
	var win := art if not full else Rect2(1, 1, W - 2, 127)
	CardMake.picture(self, card, win)                                                        # thin ink and blots: how it was inked and printed
	finish(self, card, win, shine)
	draw_texture_rect_region(DB.t("ui/cards"), Rect2(0, 0, W, H), frame_src(0, v))
	if full: _gilt(shine / 1.6)                                    # mythic: a light runs round its gold border (1.10.2: along the border alone; it used to cross the picture)
	# ---- the face: the cost on its coin, the name on its plate
	num(self, Vector2(6, 21), 20, str(st.cost))
	var nm: String = s.name; var room := 87.0 if wide and not full else 97.0; var ncol := LIGHT if full else INK2
	if f15.get_string_size(nm, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x <= room: draw_string(f15, Vector2(29, 18), nm, HORIZONTAL_ALIGNMENT_LEFT, room + 2, 16, ncol)
	else: draw_string(f, Vector2(29, 18), nm, HORIZONTAL_ALIGNMENT_LEFT, room + 2, fit(f, nm, room, [16, 15, 14, 13, 12, 11]), ncol)      # a boss's long name in smaller letters, never cut
	var bp := Vector2(art.end.x - 12, art.position.y + 12) if not full else Vector2(W - 15, 35)
	badge(self, bp, String(s.element))
	if int(card.get("slab", 0)) > 0:                               # graded: the number, on the slab's label in the other corner
		var lp := (art.position + Vector2(2, 2)) if not full else Vector2(6, 25)
		draw_rect(Rect2(lp, Vector2(20, 16)), INK0); draw_rect(Rect2(lp + Vector2(1, 1), Vector2(18, 14)), Color("d0deff")); draw_string(f15, lp + Vector2(1, 13), str(int(card.slab)), HORIZONTAL_ALIGNMENT_CENTER, 18, 16, INK2)
	# ---- what kind of card: the ribbon under the picture, the attack and health gems at its ends
	var kind_text := String(DB.RARITY[v])                             # 1.7.0: the rarity in its own word; the made-up names of the forms are gone
	var rl: Color = Color(DB.RARITY_COL[v]).lightened(0.55) if v > 0 else Color("cac9cf")
	draw_string(f, Vector2(28, 132), kind_text, HORIZONTAL_ALIGNMENT_CENTER, W - 56, fit(f, kind_text, 78.0, [16, 14, 13]), rl)
	num(self, Vector2(4, 133), 22, str(st.atk)); num(self, Vector2(109, 133), 22, str(st.hp))
	# ---- the text box
	var body := LIGHT if full else INK2; var lore_c := LIGHT_D if full else LORE
	var tb := text_box(card)                                         # 1.10.1: its attack and keywords as tags, its own ability under them (see text_box)
	for t in tb.tags: CardTag.paint(self, t.r, t.word, t.family, t.mark, t.sz)
	var y: float = tb.top
	for line in tb.lines: y += float(tb.step); draw_string(f, Vector2(10, y), line, HORIZONTAL_ALIGNMENT_LEFT, 118, int(tb.size), body)
	for t in trait_tags(card): CardTag.paint(self, t.r, t.word, "trait", "", t.sz)
	# ---- foot: its speed, how well it was made (or what makes it special), what it is worth
	var footc := LIGHT if full else Color("146169")
	draw_texture(DB.icon("boot"), Vector2(6, 204)); draw_string(f, Vector2(23, 217), str(st.spd), HORIZONTAL_ALIGNMENT_LEFT, 20, 16, Color("94c5bc") if full else Color("146169"))
	if card.has("grade"):
		var worth := Coin.s(G.card_value(card))
		draw_string(f, Vector2(9, 217), worth, HORIZONTAL_ALIGNMENT_RIGHT, 106, 16, Color("fec665") if full else Color("9d6c0b")); draw_texture(DB.icon("gold"), Vector2(116, 205))
	var ft := foot(card)
	if ft.word != "": draw_string(f, Vector2(43, 217), ft.word, HORIZONTAL_ALIGNMENT_CENTER, ft.w, ft.size, footc)
	CardMake.stock(self, card, Rect2(1, 1, W - 2, H - 2), [Rect2(4, 4, W - 8, 18), Rect2(2, 113, 28, 26), Rect2(W - 30, 113, 28, 26), Rect2(1, 205, W - 2, 20)])      # what the paper is like: never over the name or the numbers
	draw_set_transform(Vector2.ZERO)
	cut(self, off, rc if not full else Color("e6b832")); CardMake.edge(self, card, W, H)

static func foot(c: Dictionary) -> Dictionary:
	## The word at the foot of a card, between its speed and its worth: {word, w: the room it has, size, r: where it falls}.
	var f: Font = DB.fonts["Jersey10-Regular"]; var word := made_word(c); var vx := 126.0
	if c.has("grade"): vx = 113.0 - f.get_string_size(Coin.s(G.card_value(c)), HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x
	var w := vx - 44.0; var sz := fit(f, word, w, [16, 15, 14, 13, 12, 11, 10, 9]); var ww := minf(w, ceilf(f.get_string_size(word, HORIZONTAL_ALIGNMENT_LEFT, -1, sz).x))
	return {"word": word, "w": w, "size": sz, "r": Rect2(roundf(43.0 + (w - ww) / 2.0) - 2.0, 205.0, ww + 4.0, 14.0)}
static func made_says(c: Dictionary) -> Array:
	## 1.10.2: what that word means, for when it is pointed at: [its title, what it says], or [] if the card has none.
	if c.has("trophy"): return ["Champion", "Won at the Regional Championship. It is the only one."]
	if String(c.get("promo", "")) != "": return ["Promo", "Found in %s. It is the only one." % String(DB.biome_info(String(c.promo)).name)]
	var out := []; var holo := String(c.get("finish", "")) == "holo"
	if c.has("q"):
		out.append("%s quality" % String(DB.QUALITY[clampi(int(c.q), 1, 5)])); out.append("How well this copy was printed and cut.\n%s\nIt makes no difference in a match." % quality_price(int(c.q)))
	elif c.get("mint", false): out = ["Mint", "A perfect copy."]
	elif holo: out = ["Holographic", ""]
	else: return []
	if c.get("mint", false): out[1] += "\nMint: it always grades 8 or better."
	if holo: out[1] += ("\nHolographic: s" if out[1] != "" else "S") + "ells for %d%% more." % int(round((float(DB.FINISH.holo[1]) - 1.0) * 100.0))
	return out
static func quality_price(q: int) -> String:
	var d := int(round((float(DB.QUALITY_VALUE[clampi(q, 1, 5)]) - 1.0) * 100.0)); return "Sells for the normal price." if d == 0 else "Sells for %d%% %s." % [absi(d), "more" if d > 0 else "less"]
static func made_word(c: Dictionary) -> String:
	## 1.7.0: the one word at the foot of a card that says something about this copy: how well it was printed, or what makes it special.
	## A card that was simply found has none (it used to say "Living", which meant nothing any more).
	if c.has("trophy"): return "Champion"
	if String(c.get("promo", "")) != "": return "Promo"
	if c.has("q"): return String(DB.QUALITY[clampi(int(c.q), 1, 5)])
	if c.get("mint", false): return "Mint"
	return "Holo" if String(c.get("finish", "")) == "holo" else ""

static func text_box(c: Dictionary) -> Dictionary:
	## 1.10.1: what the text box of a creature card says: its attack and its keywords as tags (what each means shows when it is pointed at),
	## then its own ability in full. The tags lose their marks, then get smaller letters, only when the ability would not fit under them.
	## {tags: [{word, r, says, family, mark, sz}], top: the line the words start from, lines, size, step, fits: its ability is all there}.
	var f: Font = DB.fonts["Jersey10-Regular"]; var st := Ring.stats(c); var mv: Array = Ring.MOVE[st.pat]
	var bottom := 188.0 if not (c.get("mods", []) as Array).is_empty() else 201.0; var trig := Ring.trig_text(String(st.tr), int(st.tn)); var best := {}
	for look in [[16, true, 16], [16, false, 16], [13, false, 16], [16, false, 13], [13, false, 13], [13, false, 13, 7.0]]:      # [the tags' letters, marks, the words' letters, and last of all set a little closer]
		var tags := [{"word": String(mv[0]), "says": String(mv[1]), "family": "attack", "mark": ""}]
		for k in Ring.KW_ORDER:
			if (st.kw as Array).has(k): tags.append({"word": String(Ring.KW[k][0]), "says": String(Ring.KW[k][1]), "family": String(CardTag.KIND[k]), "mark": k if look[1] else ""})
		var x0 := 9.0 if look.size() < 4 else 7.0; var gap := 2.0 if look.size() < 4 else 1.0; var x := x0; var y := 143.0
		for t in tags:
			var w := CardTag.width(f, t.word, t.mark != "", look[0])
			if x + w > W - 8.0 and x > x0: x = x0; y += CardTag.H + 2.0
			t["r"] = Rect2(x, y, w, CardTag.H); t["sz"] = look[0]; x += w + gap
		var step := 11.0 if int(look[2]) == 16 else 9.0; var top := y + CardTag.H + 1.0; var lines := wrap_at(f, trig, 116.0, look[2]) if trig != "" else []
		best = {"tags": tags, "top": top, "lines": lines, "size": look[2], "step": step, "fits": top + step * lines.size() <= bottom}
		if best.fits: break
	return best

static func wrap_at(font: Font, text: String, width: float, size: int) -> Array:
	var lines := [""]
	for w in text.split(" "):
		var trial: String = (lines[-1] + " " + w).strip_edges()
		if font.get_string_size(trial, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x > width and lines[-1] != "": lines.append(w)
		else: lines[-1] = trial
	return lines

func _wrap(font: Font, text: String, width: float, max_lines: int) -> Array:
	var lines := [""]
	for w in text.split(" "):
		var trial: String = (lines[-1] + " " + w).strip_edges()
		if font.get_string_size(trial, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x > width and lines[-1] != "": lines.append(w)
		else: lines[-1] = trial
	return lines.slice(0, max_lines)
