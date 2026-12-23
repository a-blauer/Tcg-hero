class_name MentorWindow
extends GameWindow
## Wren, who ran the press for your grandmother. Ask her anything; her first answer always follows your journal.

var topic := "What should I do next?"

func cover() -> String: return "teal"
func _init(h) -> void:
	hud = h; frame("Wren", 604, 332); rebuild()

func refresh() -> void:
	var text: String = DB.MENTOR[topic]
	if text == "":
		if int(G.state.journal) < DB.JOURNAL.size(): text = "Your next goal is: %s. %s Come back when you have done it, and I'll tell you what to do next." % [DB.JOURNAL[G.state.journal][1], DB.JOURNAL[G.state.journal][2]]
		else: text = "You have done everything in your grandmother's journal. The rest is up to you: the Vault, the rarest forms and a bigger shop."
	sub_label.text = "worked for your grandmother"
	var cols := columns([226, 0]); var left: VBoxContainer = cols[0]; var right: VBoxContainer = cols[1]
	var hp := UIKit.hero(8); left.add_child(hp[0]); var plate := PanelContainer.new(); plate.theme_type_variation = "Well"                    # who you are talking to
	var pt := TextureRect.new(); pt.texture = DB.portrait("actors/trader"); pt.custom_minimum_size = Vector2(64, 64); pt.stretch_mode = TextureRect.STRETCH_KEEP_CENTERED; pt.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST; Looks.vary(pt, "trader", 0.77); plate.add_child(pt); hp[1].add_child(plate)
	var who := UIKit.vbox(0); who.alignment = BoxContainer.ALIGNMENT_CENTER; who.add_child(UIKit.label("Wren", "LightTitle")); who.add_child(UIKit.note("Wren ran the press for your grandmother. Ask her anything.", "CaptionLight")); who.size_flags_horizontal = Control.SIZE_EXPAND_FILL; hp[1].add_child(who)
	left.add_child(UIKit.section("Ask her"))
	var list := UIKit.vbox(2); left.add_child(UIKit.fill(list))
	for q in DB.MENTOR:
		var b := UIKit.button(q, func(): topic = q; Sfx.play("ui_click"); rebuild(), "Slot"); b.toggle_mode = true; b.set_pressed_no_signal(q == topic); b.alignment = HORIZONTAL_ALIGNMENT_LEFT; b.size = Vector2(180, 0); b.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; list.add_child(b)
	right.add_child(UIKit.section(topic))
	var said := UIKit.note("\"%s\"" % text, ""); right.add_child(said)
