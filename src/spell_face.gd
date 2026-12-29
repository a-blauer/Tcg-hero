class_name SpellFace
extends Control
## 0.56.0: the face of a spell or utility card, the same size as a creature card (136 x 226), and its thumbnail (40 x 52).
## 0.92.0: drawn on the card frames (assets/ui/cards.png, a row per kind, a column per rarity) with the card's own picture
## (assets/cards/spells.png, data/spell_art.json: 124 x 100, or 134 x 100 for a field), shown at its own size. Each kind has its colour,
## its window's shape and its word: spells violet with an arched window, utility teal with a double rule, traps rust with a row of teeth,
## gear slate blue with a shield point, fields olive gold and the full width of the card.
const W := 136
const H := 226
var id := ""
var card := {}             # 0.92.0: the card itself when it is one (how it was made shows on its face), or empty for the card in general

func _init() -> void:
	custom_minimum_size = Vector2(W, H); mouse_filter = Control.MOUSE_FILTER_IGNORE; clip_contents = true
func show_spell(spell_id: String, c: Dictionary = {}) -> void: id = spell_id; card = c; queue_redraw(); _lay_tags()
var hints := true:             # 1.10.1: whether the keywords in its words say what they mean when pointed at
	set(v): hints = v; _lay_tags()
func _lay_tags() -> void:
	var out := []
	if hints and Ring.SPELLS.has(id):
		var f: Font = DB.fonts["Jersey10-Regular"]; var tx := words_of(id); var y: float = tx.y; var off := Vector2(CardMake.miscut(card)) if not card.is_empty() else Vector2.ZERO
		for ln in tx.lines:
			for q in CardTag.in_text(f, ln, Vector2(10, y), tx.size): out.append({"r": Rect2(q.r.position + off, q.r.size), "title": q.word, "says": String(Ring.KW[q.kw][1])})
			y += float(tx.step)
	CardTag.lay(self, out)
static func words_of(spell_id: String) -> Dictionary:
	## What it does, broken to the text box: {lines, size, step, y: the first line}.
	var f: Font = DB.fonts["Jersey10-Regular"]; var text := String(Ring.SPELLS[spell_id].text); var lines := CardView.wrap_at(f, text, 116.0, 16)
	if lines.size() > 5: return {"lines": CardView.wrap_at(f, text, 116.0, 13), "size": 13, "step": 9.0, "y": 152.0}
	return {"lines": lines, "size": 16, "step": 11.0, "y": 154.0 if lines.size() <= 4 else 152.0}

const KIND_COL := {"spell": Color("7c54c9"), "utility": Color("20a59d"), "trap": Color("b4643a"), "gear": Color("535a85"), "field": Color("8d7f43")}      # 0.59.0: each kind of card has its own color (0.92.0: palette)
const KIND_WORD := {"spell": "Spell", "utility": "Utility", "trap": "Trap", "gear": "Gear", "field": "Field"}
const KIND_ROW := {"spell": 1, "utility": 2, "trap": 3, "gear": 4, "field": 5}
const KIND_DARK := {"spell": Color("513299"), "utility": Color("0f7674"), "trap": Color("863c23"), "gear": Color("323e6c"), "field": Color("685620")}
static func col_of(spell_id: String) -> Color: return KIND_COL.get(String(Ring.SPELLS[spell_id].kind), KIND_COL["spell"])
static func kind_words(spell_id: String) -> String: return String(KIND_WORD.get(String(Ring.SPELLS[spell_id].kind), "Spell"))
static func stay_words(spell_id: String) -> String:
	## How long the card lasts, in two or three words.
	var d: Dictionary = Ring.SPELLS[spell_id]
	if String(d.op) == "aura": return "stays in play"
	return String({"trap": "face down", "gear": "worn", "field": "both players"}.get(String(d.kind), "used once"))
static func gem(ci: CanvasItem, at: Vector2, spell_id: String, r := 4.0) -> void:
	## The rarity of the card: a small cut stone in its rarity's color.
	var col: Color = DB.RARITY_COL[Ring.rarity_of(spell_id)]; var ink := Color("141019")
	at = at.round()
	ci.draw_colored_polygon(PackedVector2Array([at + Vector2(0, -r - 1), at + Vector2(r + 1, 0), at + Vector2(0, r + 1), at + Vector2(-r - 1, 0)]), ink)
	ci.draw_colored_polygon(PackedVector2Array([at + Vector2(0, -r), at + Vector2(r, 0), at + Vector2(0, r), at + Vector2(-r, 0)]), col)
	ci.draw_colored_polygon(PackedVector2Array([at + Vector2(0, -r), at + Vector2(r, 0), at + Vector2(0, 0)]), col.lightened(0.35))

# ------------------------------------------------------------------ the pictures
static var _art = null
static func art_info(spell_id: String) -> Dictionary:
	## Where a card's picture is in assets/cards/spells.png: {"r": [x, y, w, h], "focus": [x, y]}, or empty until it is drawn.
	if _art == null:
		_art = {}
		if FileAccess.file_exists("res://data/spell_art.json") and ResourceLoader.exists("res://assets/cards/spells.png"):
			var d = JSON.parse_string(FileAccess.get_file_as_string("res://data/spell_art.json"))
			if d is Dictionary: _art = d
	return _art.get(spell_id, {})
static func window(spell_id: String) -> Rect2:
	## The picture window on the full face.
	return Rect2(1, 24, 134, 100) if String(Ring.SPELLS[spell_id].kind) == "field" else Rect2(6, 24, 124, 100)
static func picture(ci: CanvasItem, spell_id: String, at: Vector2, mod := Color.WHITE) -> bool:
	## The card's whole picture, its top-left corner at `at`. False if it has none yet.
	var a := art_info(spell_id)
	if a.is_empty(): return false
	var r := Rect2(float(a.r[0]), float(a.r[1]), float(a.r[2]), float(a.r[3])); ci.draw_texture_rect_region(DB.t("cards/spells"), Rect2(at.round(), r.size), r, mod); return true
static func picture_crop(ci: CanvasItem, spell_id: String, into: Rect2, mod := Color.WHITE) -> bool:
	## 0.92.8: the card's whole picture, shrunk to fill `into`.
	var a := art_info(spell_id)
	if a.is_empty(): return false
	var r := Rect2(float(a.r[0]), float(a.r[1]), float(a.r[2]), float(a.r[3]))
	var t := CardPic.fitted(DB.t("cards/spells"), "s:" + spell_id, r, into.size); ci.draw_texture(t, (into.position + (into.size - t.get_size()) / 2.0).round(), mod); return true
static func icon_picture(ci: CanvasItem, spell_id: String, r: Rect2) -> void:
	## Until a card has its picture: its mark on a calm ground in the kind's colours (the mark at its own 16 pixels).
	var k := String(Ring.SPELLS[spell_id].kind); var dk: Color = KIND_DARK.get(k, KIND_DARK["spell"]); var col := col_of(spell_id)
	ci.draw_rect(r, dk.darkened(0.35)); ci.draw_rect(Rect2(r.position.x, r.position.y + r.size.y * 0.6, r.size.x, r.size.y * 0.4), dk.darkened(0.2))
	var c := r.get_center().round(); ci.draw_circle(c, 13.0, dk); ci.draw_arc(c, 13.0, 0, TAU, 32, col, 1.0)
	ci.draw_texture_rect(DB.icon(String(Ring.SPELL_ICON[spell_id])), Rect2(c - Vector2(8, 8), Vector2(16, 16)), false)

static func thumb(ci: CanvasItem, spell_id: String, c: Dictionary = {}) -> void:
	## 40 x 52, drawn at the origin of whatever is drawing: the small frame of its kind and rarity, a part of its picture, its kind, its cost.
	var f: Font = DB.fonts["Jersey10-Regular"]; var d: Dictionary = Ring.SPELLS[spell_id]; var k := String(d.kind); var v := Ring.rarity_of(spell_id)
	if not picture_crop(ci, spell_id, CardThumb.WIN): icon_picture(ci, spell_id, CardThumb.WIN)
	if not c.is_empty(): CardMake.picture(ci, c, CardThumb.WIN)
	ci.draw_texture_rect_region(DB.t("ui/card_thumbs"), Rect2(0, 0, 40, 52), Rect2(clampi(v, 0, 4) * 40, int(KIND_ROW.get(k, 1)) * 52, 40, 52))
	ci.draw_string(f, Vector2(3, 38), kind_words(spell_id), HORIZONTAL_ALIGNMENT_CENTER, 34, 10, Color("f8ecd4")); gem(ci, Vector2(33, 31), spell_id, 3.0)
	CardThumb.words(ci, [], String(d.text), false)
	CardView.num(ci, Vector2(3, 12), 10, str(int(d.cost)), 13)

func _draw() -> void:
	if id == "" or not Ring.SPELLS.has(id): return
	var f: Font = DB.fonts["Jersey10-Regular"]; var f15: Font = DB.fonts["Jersey15-Regular"]
	var d: Dictionary = Ring.SPELLS[id]; var k := String(d.kind); var v := Ring.rarity_of(id); var ink := Color("2b2536"); var light := Color("f8ecd4")
	var off := CardMake.miscut(card) if not card.is_empty() else Vector2i.ZERO; draw_set_transform(Vector2(off))
	var win := window(id)
	draw_rect(Rect2(1, 1, W - 2, H - 2), Color("f3e8cc"))
	if picture(self, id, win.position):
		if not card.is_empty(): CardMake.slipped(self, card, win)
	else: icon_picture(self, id, win)
	if not card.is_empty(): CardMake.picture(self, card, win); CardView.finish(self, card, win, 1.2)
	draw_texture_rect_region(DB.t("ui/cards"), Rect2(0, 0, W, H), CardView.frame_src(int(KIND_ROW.get(k, 1)), v))
	# the name, and what it costs
	CardView.num(self, Vector2(6, 21), 20, str(int(d.cost)))
	var nm := String(d.name); var room := 87.0 if v == 3 else 97.0
	if f15.get_string_size(nm, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x <= room: draw_string(f15, Vector2(29, 18), nm, HORIZONTAL_ALIGNMENT_LEFT, room + 2, 16, light)
	else: draw_string(f, Vector2(29, 18), nm, HORIZONTAL_ALIGNMENT_LEFT, room + 2, CardView.fit(f, nm, room, [16, 15, 14, 13, 12, 11]), light)
	# the ribbon: what kind of card it is, how long it lasts, and its rarity's stone
	var rib := kind_words(id) + "  ·  " + stay_words(id)
	draw_string(f, Vector2(10, 135), rib, HORIZONTAL_ALIGNMENT_CENTER, W - 32, CardView.fit(f, rib, W - 34.0, [13, 12, 11]), light)
	gem(self, Vector2(W - 15, 131), id, 4.0)
	# what it does
	var tx := words_of(id); var y: float = tx.y
	for ln in tx.lines:
		draw_string(f, Vector2(10, y), String(ln), HORIZONTAL_ALIGNMENT_LEFT, 118, tx.size, ink); CardTag.light_words(self, f, ln, Vector2(10, y), tx.size); y += float(tx.step)
	# the foot: its rarity, what it is worth
	draw_string(f, Vector2(10, 217), String(DB.RARITY[v]), HORIZONTAL_ALIGNMENT_LEFT, 70, 16, Color(DB.RARITY_COL[v]).darkened(0.35))
	draw_string(f, Vector2(9, 217), Coin.s(G.spell_value(id)), HORIZONTAL_ALIGNMENT_RIGHT, 104, 16, Color("9d6c0b")); draw_texture(DB.icon("gold"), Vector2(114, 205))
	if not card.is_empty():
		CardMake.stock(self, card, Rect2(1, 1, W - 2, H - 2), [Rect2(4, 4, W - 8, 18), Rect2(1, 205, W - 2, 20), Rect2(6, 141, 124, 64)])
	draw_set_transform(Vector2.ZERO)
	if not card.is_empty(): CardView.cut(self, off, col_of(id)); CardMake.edge(self, card, W, H)

static func text_lines(spell_id: String, width := W - 26) -> int:
	## How many lines the card's words take at that width: the face has room for four.
	var f: Font = DB.fonts["Jersey10-Regular"]; return int(round(f.get_multiline_string_size(String(Ring.SPELLS[spell_id].text), HORIZONTAL_ALIGNMENT_LEFT, width, 16, -1, TextServer.BREAK_WORD_BOUND).y / f.get_height(16)))
