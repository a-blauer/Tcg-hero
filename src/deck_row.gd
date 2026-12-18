class_name DeckRow
extends Button
## 0.94.0: one card of your Ring deck as a line of the deck list on the Cards page: what it costs, its name, and its attack and health (or
## what kind of card it is). Click it to look at the card; it is only taken out of the deck from there.

const W := 178.0
const H := 14.0
var card := {}            # a creature card, or {"spell": id}
var selected := false

func _init() -> void:
	custom_minimum_size = Vector2(W, H); flat = true; focus_mode = Control.FOCUS_NONE
	for st in ["normal", "hover", "pressed", "focus", "disabled"]: add_theme_stylebox_override(st, StyleBoxEmpty.new())
	mouse_entered.connect(queue_redraw); mouse_exited.connect(queue_redraw)

func setup(c: Dictionary) -> DeckRow:
	card = c; tooltip_text = "Click to look at this card."
	queue_redraw(); return self

func _draw() -> void:
	var f: Font = DB.fonts["Jersey10-Regular"]; var ink := UIKit.INK; var w := size.x
	var spell: bool = card.has("spell"); var band: Color; var cost := 0; var nm := ""; var right := ""
	if spell:
		var d: Dictionary = Ring.SPELLS[card.spell]; band = SpellFace.col_of(String(card.spell)); cost = int(d.cost); nm = String(d.name); right = SpellFace.kind_words(String(card.spell))
	else:
		var st := Ring.stats(card); band = DB.RARITY_COL[clampi(int(card.v), 0, 4)]; cost = int(st.cost); nm = String(DB.species[card.sp].name); right = "%d / %d" % [int(st.atk), int(st.hp)]
	var bg := Color("fee0b8") if selected else (Color("f8ecd4") if is_hovered() else UIKit.PAPER_LO)
	draw_rect(Rect2(0, 0, w, H - 1), bg); draw_rect(Rect2(0, H - 1, w, 1), UIKit.LINE)
	draw_rect(Rect2(0, 0, 3, H - 1), band)
	draw_circle(Vector2(11, 6.5), 5.5, Color("141019")); draw_circle(Vector2(11, 6.5), 4.5, Color("3b73c4"))      # its spirit cost
	draw_string(f, Vector2(5, 11), str(cost), HORIZONTAL_ALIGNMENT_CENTER, 12, 13, Color.WHITE)
	if not spell: draw_texture(DB.icon("el_" + String(DB.species[card.sp].element)), Vector2(19, -2))
	var nx := 36.0 if not spell else 19.0; var rw := f.get_string_size(right, HORIZONTAL_ALIGNMENT_LEFT, -1, 13).x
	draw_string(f, Vector2(nx, 11), nm, HORIZONTAL_ALIGNMENT_LEFT, w - nx - rw - 8.0, 16, ink)
	draw_string(f, Vector2(w - rw - 4, 11), right, HORIZONTAL_ALIGNMENT_LEFT, -1, 13, Color("81634c"))
	if selected: draw_rect(Rect2(0, 0, w, H - 1), UIKit.BRASS_LO, false, 1.0)
