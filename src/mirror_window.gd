class_name MirrorWindow
extends GameWindow
## 0.92.11: the mirror upstairs. Change how your hero looks at any time: the same three pages as when the game began (body, hair,
## clothes). Nothing changes until you keep the new look; closing the window leaves you as you were.
var ed: LookEditor

func cover() -> String: return "purple"
func _init(h) -> void:
	hud = h; frame("Mirror", 604, 332); sub_label.text = "change how you look"; fixed = true      # laid out once: a change in the game must not throw away a look half chosen
	ed = LookEditor.new(G.state.player.get("look", {})); ed.tall = true; ed.size_flags_vertical = Control.SIZE_EXPAND_FILL; body.add_child(ed)
	var f := footer()
	var back := UIKit.button("Undo changes", func(): ed.look = Looks.fix(G.state.player.get("look", {})); ed._rebuild(), "Ghost"); back.tooltip_text = "Go back to how you look now."; back.name = "Undo"; f.add_child(back)
	f.add_child(UIKit.spacer())
	var keep := UIKit.button("Keep this look", keep_look, "GoldButton"); keep.name = "Keep"; f.add_child(keep)

func keep_look() -> void:
	G.state.player["look"] = Looks.fix(ed.look)
	if hud != null and hud.world != null and hud.world.player != null: hud.world.player.set_look(G.state.player.look)
	Sfx.play("reward", 0.5); G.toast.emit("You have a new look.", "house"); G.changed.emit(); hud.close_window()
