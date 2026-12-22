class_name DeckRow
extends Button
## 0.94.0: one card of your Ring deck. 1.7.0: the card itself, filed in the deck box with the others: you see the top of it, its cost and its
## name on the card's own plate, and the rest is behind the next one. The last card in the box shows as much of itself as there is room for.
## Click it to look at the card; it is only taken out of the deck from there.

const K := 0.76
const W := 104.0
const H := 13.0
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
	if c.has("spell"): var s := SpellFace.new(); s.show_spell(String(c.spell)); face = s
	else: var v := CardView.new(); v.show_card(c); face = v
	face.scale = Vector2(K, K); face.position = Vector2(0, -2.6); face.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR; face.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_child(face)
	var line := ColorRect.new(); line.color = Color("141019"); line.size = Vector2(W, 1); line.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_child(line)
	return self
