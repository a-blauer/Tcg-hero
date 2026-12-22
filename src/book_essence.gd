class_name BookEssence
## 1.7.0: the Essence page: a cabinet with a jar for every kind of essence you carry, and the card that says how rare each is.
static func build(win) -> void:
	var st: Control = win.stage("shelf"); var packs: Array = G.bag().packs; var stacks: Array = G.bag_stacks()
	stacks.sort_custom(func(a, b): return [-int(a.g), String(a.b)] < [-int(b.g), String(b.b)])
	var v: VBoxContainer = win.column(Vector2(24, 56), Vector2(402, 284), 0); var rows: int = maxi(3, ceili(stacks.size() / 5.0))
	for r in rows:
		var row := Shelf.new(); row.custom_minimum_size = Vector2(392, 94); v.add_child(row)
		for k in 5:
			var i := r * 5 + k
			if i >= stacks.size(): break
			var s: Dictionary = stacks[i]; var c := Control.new(); row.add_child(c); c.position = Vector2(4 + k * 78, 0); c.size = Vector2(74, 94); c.tooltip_text = G.essence_name(String(s.b), int(s.g))
			var j := TextureRect.new(); j.texture = UIKit.kit("jar_%d" % int(s.g)); j.position = Vector2(22, 15); j.mouse_filter = Control.MOUSE_FILTER_IGNORE; c.add_child(j)
			var n := UIKit.label("x%d" % int(s.n), "LightStrong"); n.add_theme_constant_override("outline_size", 4); n.add_theme_color_override("font_outline_color", UIKit.NIGHT); n.position = Vector2(48, 36); n.mouse_filter = Control.MOUSE_FILTER_IGNORE; c.add_child(n)
			for q in [[String(DB.ESSENCE[int(s.g)]), 60.0, "Strong"], [String(DB.biome_info(String(s.b)).name).replace("The ", ""), 72.0, "Soft"]]:
				var l := UIKit.label(String(q[0]), String(q[2])); l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; l.add_theme_font_size_override("font_size", 12 if String(q[0]).length() < 14 else 11); c.add_child(l); l.position = Vector2(0, float(q[1])); l.size = Vector2(74, 14); l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if packs.is_empty(): var no := UIKit.label("The shelves are empty.\nEnemies drop essence when you beat them.", "Light"); no.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; win.put(no, Vector2(40, 172), Vector2(370, 40))
	var y := 54.0; var h := UIKit.label("How rare it is", "Title"); win.put(h, Vector2(462, y), Vector2(160, 20)); y += 24.0
	for g in range(1, 6):
		var row := UIKit.hbox(8); row.tooltip_text = "Makes a card that is %s or better, of a creature from its zone." % String(DB.ESSENCE[g]); row.mouse_filter = Control.MOUSE_FILTER_STOP; win.put(row, Vector2(462, y), Vector2(158, 30)); y += 32.0
		var j := TextureRect.new(); var at := AtlasTexture.new(); at.atlas = DB.t("ui/kit2"); var q := UIKit.kit_rect("jar_%d" % g); at.region = Rect2(q.position + Vector2(0, 9), Vector2(30, 28)); j.texture = at; j.mouse_filter = Control.MOUSE_FILTER_IGNORE; row.add_child(j)
		var nl := UIKit.label(String(DB.ESSENCE[g]), "Strong"); nl.size_flags_horizontal = Control.SIZE_EXPAND_FILL; nl.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(nl)
		var o := UIKit.label("%s%%" % str(DB.ESSENCE_ODDS[g - 1]).trim_suffix(".0")); o.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(o)
	win.put(UIKit.kv("You carry", "%d of %d" % [packs.size(), G.essence_cap()], "Warn" if packs.size() >= G.essence_cap() else "Strong"), Vector2(462, 288), Vector2(158, 16))
	var ins := UIKit.kv("In the shop", "%d of %d" % [(G.state.get("packs", []) as Array).size(), int(DB.ESSENCE_STOCK)], "Strong"); ins.tooltip_text = "Store it at the Stock hatch, then imbue it at the Imbuing Altar."; ins.mouse_filter = Control.MOUSE_FILTER_STOP; win.put(ins, Vector2(462, 308), Vector2(158, 16))

class Shelf extends Control:
	## One board of the cabinet, with a paper strip along its edge for the labels.
	func _draw() -> void:
		var w := size.x; draw_rect(Rect2(0, 53, w, 40), Color("141019")); draw_rect(Rect2(0, 52, w, 4), Color("a87a4c")); draw_rect(Rect2(0, 52, w, 1), Color("cfb490")); draw_rect(Rect2(0, 56, w, 32), Color("693e1f")); draw_rect(Rect2(0, 87, w, 2), Color("4e250c"))
		for i in 5: draw_rect(Rect2(4 + i * 78, 59, 74, 28), Color("4e250c")); draw_rect(Rect2(4 + i * 78, 58, 74, 28), Color("f3e8cc")); draw_rect(Rect2(4 + i * 78, 58, 74, 1), Color("fbf1df"))
		draw_rect(Rect2(0, 89, w, 6), Color(0, 0, 0, 0.35))
