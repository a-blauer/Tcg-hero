class_name SpellThumb
extends Button
## A spell or utility card as a small clickable card (40 x 52), with how many you own in the corner.
var id := ""
var owned := 0
var marked := ""
var selected := false
func _init() -> void:
	custom_minimum_size = Vector2(40, 52); flat = true; focus_mode = Control.FOCUS_NONE
	for st in ["normal", "hover", "pressed", "focus", "disabled"]: add_theme_stylebox_override(st, StyleBoxEmpty.new())
	mouse_entered.connect(queue_redraw); mouse_exited.connect(queue_redraw)
func setup(spell_id: String, n: int, mark := "") -> SpellThumb:
	id = spell_id; owned = n; marked = mark; var d: Dictionary = Ring.SPELLS[id]
	tooltip_text = "%s\n%s, costs %d spirit\n%s\n%s" % [String(d.name), SpellFace.kind_words(id), int(d.cost), String(d.text), ("You own %d." % n) if n > 0 else "You do not own this card yet."]
	queue_redraw(); return self
func _draw() -> void:
	var f: Font = DB.fonts["Jersey10-Regular"]; var ink := Color("2e2226")
	SpellFace.thumb(self, id)
	if owned <= 0: draw_rect(Rect2(1, 1, 38, 50), Color(0.1, 0.07, 0.1, 0.62))
	elif owned > 1: draw_rect(Rect2(24, 26, 14, 12), ink); draw_string(f, Vector2(24, 36), "x%d" % owned, HORIZONTAL_ALIGNMENT_CENTER, 14, 13, Color("fff6e0"))
	if marked != "": draw_rect(Rect2(26, 2, 12, 12), ink); draw_string(f, Vector2(29, 12), marked, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, UIKit.GOLD)
	if selected or is_hovered(): draw_rect(Rect2(0, 0, 40, 52), Color(1, 1, 0.8, 0.95), false, 1.0); draw_rect(Rect2(1, 1, 38, 50), Color(1, 1, 0.8, 0.5), false, 1.0)
