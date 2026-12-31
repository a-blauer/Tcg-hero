class_name DeckRow
extends Button
## 0.94.0: one card of your Ring deck. 1.7.0: the card itself, filed in the deck box with the others: you see the top of it, its cost and its
## name on the card's own plate, and the rest is behind the next one. The last card in the box shows as much of itself as there is room for.
## Click it to look at the card; it is only taken out of the deck from there.
## 2.1.0: a deck holds 25 cards. When there are too many in the box for each to show its name plate (SLIM), each is a slim line instead: what it costs, its name, its rarity's color.

const K := 0.76
const W := 104.0
const H := 13.0
const SLIM := 12.0
var card := {}            # a creature card, or {"spell": id}
var selected := false
var face: Control
var tall := H             # how much of it shows

func _init() -> void:
	flat = true; focus_mode = Control.FOCUS_NONE; clip_contents = true
	for st in ["normal", "hover", "pressed", "focus", "disabled"]: add_theme_stylebox_override(st, StyleBoxEmpty.new())
	mouse_entered.connect(func(): if face != null: face.modulate = Color(1.12, 1.12, 1.1); queue_redraw()); mouse_exited.connect(func(): if face != null: face.modulate = Color.WHITE)

func setup(c: Dictionary, shown := H) -> DeckRow:
	card = c; tall = shown; tooltip_text = "Click to look at this card."; custom_minimum_size = Vector2(W, shown)
	if shown < SLIM: return self
	if c.has("spell"): var s := SpellFace.new(); s.show_spell(String(c.spell)); face = s
	else: var v := CardView.new(); v.show_card(c); face = v
	face.scale = Vector2(K, K); face.position = Vector2(0, -2.6); face.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR; face.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_child(face)
	var line := ColorRect.new(); line.color = Color("141019"); line.size = Vector2(W, 1); line.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_child(line)
	return self

func _draw() -> void:
	if card.is_empty() or tall >= SLIM: return
	var spell: bool = card.has("spell"); var v: int = Ring.rarity_of(String(card.spell)) if spell else clampi(int(card.v), 0, 4); var h := tall - 1.0; var f: Font = DB.fonts["Jersey10-Regular"]; var sz := 11 if tall >= 10.0 else 10
	var bg: Color = SpellFace.col_of(String(card.spell)).darkened(0.25) if spell else (Color("6b4d1c") if v == 4 else Color("f3e8cc")); var ink := Color("f8ecd4") if spell or v == 4 else Color("2b2536")
	draw_rect(Rect2(0, 0, W, tall), Color("141019")); draw_rect(Rect2(1, 0, W - 2, h), bg.lightened(0.12) if is_hovered() else bg)
	for x in [1.0, W - 4.0]: draw_rect(Rect2(x, 0, 3, h), DB.RARITY_COL[v])
	draw_rect(Rect2(6, 0, 10, h), Color("2a4f8c")); draw_string(f, Vector2(6, h - 1.5), str(int(Ring.SPELLS[card.spell].cost) if spell else int(Ring.stats(card).cost)), HORIZONTAL_ALIGNMENT_CENTER, 10, sz, Color.WHITE)
	var nm := Ring.name_of(card); draw_string(f, Vector2(19, h - 1.5), nm, HORIZONTAL_ALIGNMENT_LEFT, -1, CardView.fit(f, nm, W - 25.0, [sz, 10, 9, 8]), ink)
