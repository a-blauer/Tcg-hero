class_name CardSlot
extends Button
## 1.7.0: a card in one of the binder's pockets: the whole, actual card (CardView or SpellFace), two thirds of its size, behind the shine
## of the sleeve. Ribbons at its corner say where the card is: red, in your deck; gold, on sale; blue, new. A spell not owned yet is shown
## dark, and one never found lies face down.
const K := 2.0 / 3.0
const W := 98.0
const H := 153.0
const AT := Vector2(4, 1)
var inst := {}                 # a creature card or a printed spell; empty when the pocket shows a spell in general (id)
var id := ""                   # a spell or utility card in general
var owned := 1
var marked := ""               # D in the deck, S on sale, B still in the Finished Cards bin, 1 next to be printed
var selected := false
var face_down_ := false
var face: Control
var _shine: Control

func _init() -> void:
	custom_minimum_size = Vector2(W, H); size = custom_minimum_size; flat = true; focus_mode = Control.FOCUS_NONE; clip_contents = false
	for st in ["normal", "hover", "pressed", "focus", "disabled"]: add_theme_stylebox_override(st, StyleBoxEmpty.new())
	mouse_entered.connect(func(): Sfx.play("ui_hover", 0.3); _lift(true)); mouse_exited.connect(func(): _lift(false))

func _seat(c: Control) -> void:
	face = c; c.scale = Vector2(K, K); c.position = AT; c.mouse_filter = Control.MOUSE_FILTER_IGNORE; c.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR; add_child(c)
	_shine = Control.new(); _shine.size = Vector2(W, H); _shine.mouse_filter = Control.MOUSE_FILTER_IGNORE; _shine.draw.connect(_draw_over); add_child(_shine)

func setup(c: Dictionary, mark := "") -> CardSlot:
	inst = c; marked = mark; var v := CardView.new(); _seat(v); v.show_card(c); return self

func setup_spell(spell_id: String, n: int, mark := "", down := false) -> CardSlot:
	id = spell_id; owned = n; marked = mark; face_down_ = down
	if down: var b := CardView.new(); b.face_down = true; _seat(b); tooltip_text = "You don't know this card yet.\nLearn it at the Essence Altar."
	else:
		var s := SpellFace.new(); _seat(s); s.show_spell(spell_id)
		if n <= 0: s.modulate = Color(0.42, 0.40, 0.50); tooltip_text = "You do not own this card yet."
	return self

func _lift(on: bool) -> void:
	if face == null: return
	var tw := create_tween(); tw.tween_property(face, "position", AT - Vector2(0, 3 if on else 0), 0.08); _shine.queue_redraw()

func _draw_over() -> void:
	var c := _shine; var f: Font = DB.fonts["Jersey15-Regular"]
	c.draw_colored_polygon(PackedVector2Array([Vector2(62, 1), Vector2(76, 1), Vector2(18, H - 1), Vector2(4, H - 1)]), Color(1, 1, 1, 0.05)); c.draw_colored_polygon(PackedVector2Array([Vector2(82, 1), Vector2(86, 1), Vector2(28, H - 1), Vector2(24, H - 1)]), Color(1, 1, 1, 0.07))
	var rib: String = {"D": "ribbon_deck", "S": "ribbon_sale", "B": "ribbon_new", "1": "ribbon_new"}.get(marked, "")
	if rib != "": c.draw_texture(UIKit.kit(rib), Vector2(W - 16, 0))
	if owned > 1: c.draw_rect(Rect2(W - 26, H - 17, 24, 15), Color("141019")); c.draw_rect(Rect2(W - 25, H - 16, 22, 13), UIKit.BRASS_HI); c.draw_string(f, Vector2(W - 25, H - 5), "x%d" % owned, HORIZONTAL_ALIGNMENT_CENTER, 22, 13, UIKit.INK)
	if selected or is_hovered():
		var col := UIKit.BRASS_HI if selected else Color(1, 0.97, 0.86, 0.75)
		c.draw_rect(Rect2(0.5, 0.5, W - 1, H - 1), col, false, 1.0)
		if selected: c.draw_rect(Rect2(1.5, 1.5, W - 3, H - 3), col, false, 1.0)
