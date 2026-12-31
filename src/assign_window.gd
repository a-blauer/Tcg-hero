class_name AssignWindow
extends GameWindow
## 1.5.0: send someone to work this station, from the station itself. Everyone on the staff is listed with what they are doing now,
## so you can tell who to take. Whoever you send works here until there is nothing left to do, then goes back to their own job.
var b: Dictionary

func cover() -> String: return "brown"
func _init(h, building: Dictionary) -> void:
	hud = h; b = building; frame("Send someone here", 430, 0)
	sub_label.text = Jobs.title(b) if not G.on_line(b) else "Card Production"; rebuild()

func _post() -> String: return "line" if G.on_line(b) else str(int(b.uid))

func refresh() -> void:
	var post := _post()
	body.add_child(UIKit.label("They work here until there is nothing left to do, then go back to their own job.", "Soft", true))
	if G.state.crew.is_empty():                                       # 1.18.0: short when there is nobody to list
		body.add_child(UIKit.label("You have no staff yet. Hire them on the Staff screen.", "Warn", true)); var no := UIKit.hbox(6); body.add_child(no); no.add_child(UIKit.button("Back", func(): _back(), "Ghost")); no.add_child(UIKit.spacer())
		no.add_child(UIKit.button("Staff screen", func(): var hh = hud; hh.close_window(false); hh.open(StaffWindow.new(hh)), "GoldButton")); return
	var list := UIKit.vbox(3)
	for h in G.state.crew:
		var here := String(h.post) == post
		var row := UIKit.hbox(6); list.add_child(row)
		var fc := StaffWindow.face(h); fc.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(fc)
		var v := UIKit.vbox(0); v.size_flags_horizontal = Control.SIZE_EXPAND_FILL; row.add_child(v)
		var nm := UIKit.label(String(h.name), "Strong"); nm.clip_text = true; v.add_child(nm)
		var doing := UIKit.label(G.task_words(h), "Caption"); doing.clip_text = true; doing.tooltip_text = G.task_words(h); doing.mouse_filter = Control.MOUSE_FILTER_STOP; v.add_child(doing)
		var why := ""
		if not Crew.paid(h): why = "%s was not paid today." % String(h.name)      # 1.19.0
		elif not Crew.here(h): why = Crew.off_words()                      # 2.0.1
		elif here: why = "Already working here."
		elif post == "line" and G.line_room() <= 0: why = "Every Card Production machine already has someone working it."
		var bt := UIKit.button("Working here now" if here and Crew.here(h) else ("Works here" if here else "Send here"), func(): _send(h), "Small"); bt.disabled = why != ""; bt.tooltip_text = why if why != "" else "Send %s to work here for now." % String(h.name)
		bt.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(bt)
	body.add_child(UIKit.fill(list, mini(160, G.state.crew.size() * 37 - 3)))
	var foot := UIKit.hbox(6); body.add_child(foot); foot.add_child(UIKit.spacer())
	foot.add_child(UIKit.button("Back", func(): _back(), "GoldButton"))

func _send(h: Dictionary) -> void:
	if G.send_to(h, _post()):
		Sfx.play("confirm", 0.6); G.toast.emit("%s is coming to work here." % String(h.name), "house"); _back()
	else: Sfx.play("error")

func _back() -> void:
	var hh = hud; var bb := b; hh.close_window(false)
	if not bb.is_empty() and G.state.buildings.has(bb): hh.open_building(bb)
