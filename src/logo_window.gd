class_name LogoWindow
extends GameWindow
## Changing the shop's mark, at the press it is printed on. Cards already made keep the back they were printed with... on paper; here every back is redrawn.

var editor: LogoEditor
var b: Dictionary

func cover() -> String: return "navy"
func _init(h, building := {}) -> void:
	hud = h; b = building; frame("Your logo", 470, 268); sub_label.text = "printed on the back of every card"; rebuild()
func _mark() -> void: _purse()

func refresh() -> void:
	editor = LogoEditor.new(Logo.of(G.state)); body.add_child(editor)
	var row := UIKit.hbox(6); body.add_child(row); row.add_child(UIKit.note("Click or drag to draw. Right-click to pick a color from the drawing. A bigger logo with more colors uses more ink on every card."))
	row.get_child(0).size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(UIKit.button("Save", func(): G.set_logo(editor.logo); Sfx.play("confirm", 0.6); _back(), "GoldButton")); row.add_child(UIKit.button("Cancel", func(): _back(), "Small"))

func _back() -> void:
	var hh = hud; var bb := b; hh.close_window(false)
	if not bb.is_empty() and G.state.buildings.has(bb): hh.open_building(bb)
