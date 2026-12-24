class_name CardLook
extends GameWindow
## 1.14.0: one card, close up: from a frame on the wall of the Grand Card Hall.
var card := {}
func _init(h, c: Dictionary) -> void: hud = h; card = c; frame("On the wall", 330, 0); rebuild()
func cover() -> String: return "navy"
func refresh() -> void:
	var row := UIKit.hbox(10); body.add_child(row); var hold := Control.new(); hold.custom_minimum_size = Vector2(CardView.W, CardView.H); row.add_child(hold); var v := CardView.new(); hold.add_child(v); v.show_card(card)
	var t := UIKit.vbox(4); t.size_flags_horizontal = Control.SIZE_EXPAND_FILL; t.alignment = BoxContainer.ALIGNMENT_CENTER; row.add_child(t)
	t.add_child(UIKit.label(G.inst_name(card), "Title", true)); t.add_child(UIKit.icon_label("gold", "Worth %s gold" % Coin.s(G.card_value(card)))); t.add_child(UIKit.note("The Hall shows your ten most valuable cards. They stay yours, wherever you keep them."))
