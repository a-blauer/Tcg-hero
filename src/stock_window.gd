class_name StockWindow
extends GameWindow
## Which paper and which ink to use. Each is kept by how well it was made; here you say which grade the press takes next.
var b: Dictionary

func _init(h, building := {}) -> void:
	hud = h; b = building; frame("Paper and ink to use", 430, 0); sub_label.text = "stored by quality"; rebuild()

func refresh() -> void:
	body.add_child(UIKit.label("Choose the paper and ink to use next. The best is used by default.", "Soft", true))
	for id in ["paper"] + DB.INKS:
		var l: Array = G.grades(id); var using := G.lot_pick(id); var chosen := int(G.state.get("use", {}).get(id, 0))
		var row := UIKit.hbox(4); body.add_child(row)
		var nm := UIKit.icon_label(id, String(DB.ITEMS[id][0]) if id == "paper" else String(DB.INK_WORD[id]).capitalize()); nm.custom_minimum_size.x = 78; row.add_child(nm)
		if G.count(id) == 0: row.add_child(UIKit.label("none in stock", "Red")); continue
		for g in range(1, 6):
			if int(l[g]) <= 0: continue
			var pb := UIKit.button("%s  x%d" % [String(DB.QUALITY[g]), int(l[g])], func(): G.set_lot(id, g); Sfx.play("ui_click"); dirty = true, "Pill"); pb.toggle_mode = true; pb.set_pressed_no_signal(g == using)
			pb.tooltip_text = "Use the %s %s next." % [String(DB.QUALITY[g]).to_lower(), String(DB.ITEMS[id][0]).to_lower()]; row.add_child(pb)
		if chosen != 0 and chosen != using: row.add_child(UIKit.label("(none left of the quality you chose)", "Soft"))
	var foot := UIKit.hbox(6); body.add_child(foot); foot.add_child(UIKit.note("Paper is used when you imbue. Ink is used when you print.")); foot.get_child(0).size_flags_horizontal = Control.SIZE_EXPAND_FILL
	foot.add_child(UIKit.button("Done", func(): _back(), "GoldButton"))

func _back() -> void:
	var hh = hud; var bb := b; hh.close_window(false)
	if not bb.is_empty() and G.state.buildings.has(bb): hh.open_building(bb)
