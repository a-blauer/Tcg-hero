class_name BookEssence
## 1.7.0: the Essence page: a cabinet with a jar for every kind of essence you carry, and the card that says how rare each is.
static func build(win) -> void:
	var st: Control = win.stage("shelf"); var packs: Array = G.bag().packs; var stacks: Array = G.bag_stacks()
	var have := {}
	for e in stacks: have[int(e.g)] = int(e.n)
	var v: VBoxContainer = win.column(Vector2(24, 56), Vector2(402, 284), 0); var board := Shelf.new(); board.custom_minimum_size = Vector2(392, 94); v.add_child(board)
	for g in range(1, 6):                                              # 1.8.0: five jars, one for each rarity
		var c := Control.new(); board.add_child(c); c.position = Vector2(4 + (g - 1) * 78, 0); c.size = Vector2(74, 94); c.tooltip_text = G.essence_name(G.ESS, g); var many := int(have.get(g, 0))
		var j := TextureRect.new(); j.texture = UIKit.kit("jar_%d" % g); j.position = Vector2(22, 15); j.mouse_filter = Control.MOUSE_FILTER_IGNORE; j.modulate = Color.WHITE if many > 0 else Color(0.45, 0.42, 0.5, 0.7); c.add_child(j)
		var n := UIKit.label("x%d" % many, "LightStrong"); n.add_theme_constant_override("outline_size", 4); n.add_theme_color_override("font_outline_color", UIKit.NIGHT); n.position = Vector2(48, 36); n.mouse_filter = Control.MOUSE_FILTER_IGNORE; n.visible = many > 0; c.add_child(n)
		var l := UIKit.label(String(DB.ESSENCE[g]), "Strong"); l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; c.add_child(l); l.position = Vector2(0, 64); l.size = Vector2(74, 16); l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	# what it can become: every zone you have set foot in, and how much of each you have found
	var what := UIKit.label("It teaches you new cards from the layers you have been to:", "LightStrong"); win.put(what, Vector2(30, 158), Vector2(390, 18))
	var known: Array = G.essence_zones(); var all: Array = G.isle_order() + ["cave"]
	for i in all.size():
		var b := String(all[i]); var on: bool = known.has(b); var x := 30.0 + (i % 2) * 198.0; var yy := 180.0 + (i / 2) * 23.0
		var nm := UIKit.label((AltarView.zone_name(b).capitalize() if b != "cave" else "Tunnels and old halls") if on else "Not visited yet", "Light"); nm.modulate.a = 1.0 if on else 0.45; win.put(nm, Vector2(x, yy), Vector2(118, 16))
		if on:
			var f := AltarView.zone_found(b); var bar := Bar.new(); bar.k = float(f[0]) / maxf(1.0, float(f[1])); bar.tooltip_text = "You know %d of its %d cards." % [int(f[0]), int(f[1])]; bar.mouse_filter = Control.MOUSE_FILTER_STOP; win.put(bar, Vector2(x + 120, yy + 5), Vector2(66, 7))
	var y := 54.0; var h := UIKit.label("Rarity", "Title"); win.put(h, Vector2(462, y), Vector2(160, 20)); y += 24.0
	for g in range(1, 6):
		var row := UIKit.hbox(8); row.tooltip_text = "%d of them teach%s you a new %s card.\nThe number is how often enemies drop it." % [Learn.need(g - 1), "es" if Learn.need(g - 1) == 1 else "", String(DB.ESSENCE[g])]; row.mouse_filter = Control.MOUSE_FILTER_STOP; win.put(row, Vector2(462, y), Vector2(158, 30)); y += 32.0
		var j := TextureRect.new(); var at := AtlasTexture.new(); at.atlas = DB.t("ui/kit2"); var q := UIKit.kit_rect("jar_%d" % g); at.region = Rect2(q.position + Vector2(0, 9), Vector2(30, 28)); j.texture = at; j.mouse_filter = Control.MOUSE_FILTER_IGNORE; row.add_child(j)
		var nl := UIKit.label(String(DB.ESSENCE[g]), "Strong"); nl.size_flags_horizontal = Control.SIZE_EXPAND_FILL; nl.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(nl)
		var o := UIKit.label("%s%%" % str(DB.ESSENCE_ODDS[g - 1]).trim_suffix(".0")); o.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(o)
	win.put(UIKit.kv("Carrying", "%d of %d" % [packs.size(), G.essence_cap()], "Warn" if packs.size() >= G.essence_cap() else "Strong"), Vector2(462, 288), Vector2(158, 16))
	var ins := UIKit.kv("In the shop", "%d of %d" % [(G.state.get("packs", []) as Array).size(), int(DB.ESSENCE_STOCK)], "Strong"); ins.tooltip_text = "Store it at the Stock hatch, then use it at the Essence Altar."; ins.mouse_filter = Control.MOUSE_FILTER_STOP; win.put(ins, Vector2(462, 308), Vector2(158, 16))

class Shelf extends Control:
	## One board of the cabinet, with a paper strip along its edge for the labels.
	func _draw() -> void:
		var w := size.x; draw_rect(Rect2(0, 53, w, 40), Color("141019")); draw_rect(Rect2(0, 52, w, 4), Color("a87a4c")); draw_rect(Rect2(0, 52, w, 1), Color("cfb490")); draw_rect(Rect2(0, 56, w, 32), Color("693e1f")); draw_rect(Rect2(0, 87, w, 2), Color("4e250c"))
		for i in 5: draw_rect(Rect2(4 + i * 78, 59, 74, 28), Color("4e250c")); draw_rect(Rect2(4 + i * 78, 58, 74, 28), Color("f3e8cc")); draw_rect(Rect2(4 + i * 78, 58, 74, 1), Color("fbf1df"))
		draw_rect(Rect2(0, 89, w, 6), Color(0, 0, 0, 0.35))

class Bar extends Control:
	var k := 0.0
	func _draw() -> void:
		draw_rect(Rect2(Vector2.ZERO, size), Color(0, 0, 0, 0.45)); draw_rect(Rect2(1, 1, roundf((size.x - 2) * k), size.y - 2), Color("e6b832")); draw_rect(Rect2(Vector2.ZERO, size), Color(0.79, 0.59, 0.23, 0.5), false, 1.0)
