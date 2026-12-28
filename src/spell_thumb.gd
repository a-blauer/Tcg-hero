class_name SpellThumb
extends Button
## A spell or utility card as a small clickable card (40 x 52), with how many you own in the corner.
var id := ""
var owned := 0
var marked := ""
var selected := false
var face_down_ := false        # 1.0.2: not discovered yet: shown face down
func _init() -> void:
	custom_minimum_size = Vector2(40, 52); flat = true; focus_mode = Control.FOCUS_NONE
	for st in ["normal", "hover", "pressed", "focus", "disabled"]: add_theme_stylebox_override(st, StyleBoxEmpty.new())
	mouse_entered.connect(queue_redraw); mouse_exited.connect(queue_redraw)
func setup(spell_id: String, n: int, mark := "", face_down := false) -> SpellThumb:
	id = spell_id; owned = n; marked = mark; face_down_ = face_down; var d: Dictionary = Ring.SPELLS[id]
	if face_down_: tooltip_text = "You don't know this card yet.\nLearn it at the Essence Altar."; queue_redraw(); return self
	tooltip_text = "%s\n%s, costs %d spirit\n%s\n%s" % [String(d.name), SpellFace.kind_words(id), int(d.cost), String(d.text), ("You own %d." % n) if n > 0 else "You do not own this card yet."]
	queue_redraw(); return self
func _draw() -> void:
	var f: Font = DB.fonts["Jersey10-Regular"]; var ink := Color("2e2226")
	if face_down_: CardThumb.back(self); _hl(); return
	SpellFace.thumb(self, id)
	if owned <= 0: draw_rect(Rect2(1, 1, 38, 50), Color(0.1, 0.07, 0.1, 0.62))
	elif owned > 1: draw_rect(Rect2(24, 26, 14, 12), ink); draw_string(f, Vector2(24, 36), "x%d" % owned, HORIZONTAL_ALIGNMENT_CENTER, 14, 13, Color("fff6e0"))
	if marked != "": draw_rect(Rect2(26, 2, 12, 12), ink); draw_string(f, Vector2(29, 12), marked, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, UIKit.GOLD)
	if selected or is_hovered(): draw_rect(Rect2(0, 0, 40, 52), Color(1, 1, 0.8, 0.95), false, 1.0); draw_rect(Rect2(1, 1, 38, 50), Color(1, 1, 0.8, 0.5), false, 1.0)
func _hl() -> void:
	if selected or is_hovered(): draw_rect(Rect2(0, 0, 40, 52), Color(1, 1, 0.8, 0.95), false, 1.0); draw_rect(Rect2(1, 1, 38, 50), Color(1, 1, 0.8, 0.5), false, 1.0)
