class_name MentorWindow
extends GameWindow
## Wren, who ran the press for your grandmother. Ask her anything; her first answer always follows your journal.

var topic := "What should I do next?"

func cover() -> String: return "teal"
func _init(h) -> void:
	hud = h; frame("Wren", 604, 332); rebuild()

func refresh() -> void: sub_label.text = "worked for your grandmother"; DeskWren.page(self)      # 1.18.0: her answer with pictures under it
