class_name BookCodex
## 1.7.0: the Codex: a sticker album. The index cards down its side open it at a zone; on the left page is every creature of that zone, a
## sticker for each of its five rarities; on the right, the enemies you have met there. What you have not found is an empty place.
static func build(win) -> void:
	var st: Control = win.stage("album"); var b: String = win.codex_biome; var y := 31.0
	for z in DB.BIOMES + ["cave", "ruin", "boss"]:
		var zz := String(z); var c := _count(zz); var on: bool = zz == b; var bt := Button.new(); bt.focus_mode = Control.FOCUS_NONE
		for s in ["normal", "hover", "pressed", "focus"]:
			var sb := UIKit.piece("index_" + ("on" if on or s == "hover" else "off"), 6, 5, 4, 5, 0, 0, 0, 0); bt.add_theme_stylebox_override(s, sb)
		bt.pressed.connect(func(): win.codex_biome = zz; Sfx.play("card", 0.4); win.rebuild()); win.put(bt, Vector2(6 if not on else 2, y), Vector2(104 if not on else 110, 20)); y += 21.0
		var dot := ColorRect.new(); dot.color = DB.ZONE_COL.get(zz, Color("6b6777")); bt.add_child(dot); dot.position = Vector2(4, 4); dot.size = Vector2(3, 12); dot.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var nm := String(DB.biome_info(zz).name).replace("The ", ""); var nl := UIKit.label(nm, "Strong" if on else ""); nl.add_theme_font_size_override("font_size", 12 if nm.length() < 14 else 11); bt.add_child(nl); nl.position = Vector2(10, 2); nl.size = Vector2(70, 15); nl.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var cl := UIKit.label(str(c[0]), "Green" if c[0] == c[1] else "Soft"); cl.add_theme_font_size_override("font_size", 11); cl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT; bt.add_child(cl); cl.position = Vector2(76, 3); cl.size = Vector2(22 if not on else 28, 14); cl.mouse_filter = Control.MOUSE_FILTER_IGNORE; bt.tooltip_text = "%s: %d of %d found" % [nm, c[0], c[1]]
	# ---- the left page
	var n := _count(b); win.put(UIKit.label(String(DB.biome_info(b).name), "Title"), Vector2(120, 35), Vector2(170, 20)); var pl := UIKit.label("%d of %d found" % [n[0], n[1]], "Soft"); pl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT; win.put(pl, Vector2(250, 39), Vector2(108, 15))
	var list: VBoxContainer = win.column(Vector2(118, 57), Vector2(246, 292), 0); var ids: Array = DB.by_biome[b]
	for i in ids.size():
		var sp := String(ids[i]); var c := Control.new(); c.custom_minimum_size = Vector2(238, 53); list.add_child(c); var any := false
		for v in 5: any = any or G.printed(sp, v)
		var l := UIKit.label(String(DB.species[sp].name) if any else "Not found yet", "Strong" if any else "Soft", true); l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER; l.add_theme_constant_override("line_spacing", -4); c.add_child(l); l.position = Vector2(0, 0); l.size = Vector2(76, 36)
		for v in 5: var s := Sticker.new(); s.sp = sp; s.v = v; s.on = G.printed(sp, v); c.add_child(s); s.position = Vector2(80 + v * 32, 0); s.size = Vector2(30, 36); s.tooltip_text = ("%s\n%s" % [String(DB.species[sp].name), String(DB.species[sp].blurb)] if s.on else ("Not found yet.\n" + ("Beat this boss for its card." if String(DB.species[sp].biome) == "boss" else "Imbue essence from this zone to find it."))) + "\n" + String(DB.RARITY[v])
	for c in list.get_children(): c.custom_minimum_size.y = 36.0 if ids.size() <= 8 else 38.0
	# ---- the right page
	if DB.foes_by_biome.has(b):
		var killed: Dictionary = G.state.get("foes", {}); var lv := UIKit.label("Level %d" % G.rec_level(int(G.biome_level[b])) if G.biome_level.has(b) else "", "Soft"); lv.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT; win.put(UIKit.label("Enemies here", "Title"), Vector2(386, 35), Vector2(150, 20)); win.put(lv, Vector2(510, 39), Vector2(108, 15))
		var fl: VBoxContainer = win.column(Vector2(384, 58), Vector2(240, 290), 4)
		for id in DB.foes_by_biome[b]:
			var s = DB.species[id]; var k := int(killed.get(id, 0)); var z := int(s.size); var row := UIKit.hbox(8); row.custom_minimum_size.y = 50; fl.add_child(row)
			var pc := PanelContainer.new(); pc.theme_type_variation = "Inset"; pc.custom_minimum_size = Vector2(56, 50); row.add_child(pc); var tr := TextureRect.new(); tr.texture = _bust(id); tr.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST; tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; tr.stretch_mode = TextureRect.STRETCH_KEEP_CENTERED; tr.clip_contents = true; pc.add_child(tr)
			if k <= 0: tr.modulate = Color(0.16, 0.09, 0.07, 0.75)
			var tv := UIKit.vbox(-3); tv.size_flags_horizontal = Control.SIZE_EXPAND_FILL; tv.alignment = BoxContainer.ALIGNMENT_CENTER; row.add_child(tv); var top := UIKit.hbox(4); tv.add_child(top); var nl := UIKit.label(String(s.name) if k > 0 else "Not seen yet", "Strong" if k > 0 else "Soft"); nl.size_flags_horizontal = Control.SIZE_EXPAND_FILL; top.add_child(nl)
			if k > 0:                                                  # 1.18.0: the count stands beside the name, so what it does fits on a line of its own
				top.add_child(UIKit.label("Defeated: %d" % k, "Caption")); tv.add_child(UIKit.label(String(s.blurb), "Soft", true)); var how := "Leader" if int(s.tier) >= 3 and String(s.plan) == "humanoid" else (String(FoeHabit.HINT[FoeHabit.OF[id]]) if FoeHabit.OF.has(id) else "")
				if how != "": tv.add_child(UIKit.label(how, "Caption"))
			else: tv.add_child(_lines())
	else:
		win.put(UIKit.label("Your album", "Title"), Vector2(386, 35), Vector2(230, 20)); var r: VBoxContainer = win.column(Vector2(386, 62), Vector2(234, 280), 5); var f: Array = G.found_count()
		r.add_child(UIKit.kv("Creature cards found", "%d of %d" % [int(f[0]), int(f[1])], "Strong")); r.add_child(UIKit.kv("Spells and others found", "%d of %d" % [int(f[2]), int(f[3])], "Strong")); r.add_child(UIKit.kv("Zone sets completed", "%d of 12" % G.state.get("sets", []).size(), "Strong")); r.add_child(UIKit.note(String({"cave": "Creatures found in caves. Their essence comes from enemies underground.", "ruin": "Creatures found in old ruins. Their essence comes from enemies underground.", "boss": "Each boss gives its own card when you beat it."}.get(b, ""))))

static var _busts := {}
static func _bust(id: String) -> AtlasTexture:
	## 1.18.0: an enemy's picture for its frame, at its own size: all of it if it fits, or else its head and shoulders. It used to be the middle of its sheet's square, with half of it under the frame's edge.
	if _busts.has(id): return _busts[id]
	var s: Dictionary = DB.species[id]; var z := int(s.size); var b: Array = s.box; var sz := Vector2i(50, 44); var pic := "creatures/" + id
	if int(b[2]) > sz.x and int(b[2]) * 0.78 <= sz.x - 2 and String(s.plan) != "humanoid" and ResourceLoader.exists("res://assets/creatures/sized/%s_runt.png" % id):      # 1.18.1: a little too long for the frame: the smaller picture of its kind, all of it
		pic = "creatures/sized/%s_runt" % id; z = DB.t(pic).get_height(); b = b.map(func(q): return roundi(float(q) * z / float(s.size)))
	var at := Vector2i(int(b[0]) + (int(b[2]) - sz.x) / 2, int(b[1]) + int(b[3]) + 2 - sz.y)
	if int(b[2]) > sz.x: at.x = int(b[0]) + int(b[2]) - sz.x + 2     # a long one: its front
	if int(b[3]) > sz.y - 3:                                        # a tall one: from the top of its head down, and over its head if it goes on two legs
		at.y = int(b[1]) - 3
		if String(s.plan) == "humanoid":
			var im: Image = DB.t("creatures/" + id).get_image(); var n := 0; var sum := 0
			for y in range(int(b[1]), int(b[1]) + 22): for x in range(int(b[0]), int(b[0]) + int(b[2])): if im.get_pixel(x, y).a > 0.5: n += 1; sum += x
			if n > 0: at.x = sum / n - sz.x / 2
	at = Vector2i(clampi(at.x, 0, z - sz.x), clampi(at.y, 0, z - sz.y)); _busts[id] = DB.atlas(pic, Rect2(at, sz)); return _busts[id]
static func _lines() -> Control:
	## 1.18.0: two lines left open, for what you will write about an enemy once you have met it.
	var c := Control.new(); c.custom_minimum_size = Vector2(120, 26); c.size_flags_horizontal = Control.SIZE_EXPAND_FILL; c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.draw.connect(func(): for k in 2: for x in range(0, int(c.size.x) - 10 - k * 56, 6): c.draw_rect(Rect2(x, 11 + k * 11, 3, 1), Color(UIKit.INK_SOFT, 0.45)))
	return c
static func _count(b: String) -> Array:
	var have := 0; var of := 0
	for sp in DB.by_biome[b]:
		for v in 5:
			of += 1
			if G.printed(String(sp), v): have += 1
	return [have, of]

class Sticker extends Control:
	## One rarity of one creature: a piece of its card's own picture on a white-edged sticker, or the empty place for it.
	var sp := ""
	var v := 0
	var on := false
	func _draw() -> void:
		draw_texture(UIKit.kit("stick_on" if on else "stick_off"), Vector2.ZERO)
		var rc: Color = DB.RARITY_COL[v]
		if on:
			if CardPic.has(sp): CardPic.draw_crop(self, sp, v, Rect2(2, 2, 25, 26))
			else: DB.draw_creature(self, sp, v, 0, Rect2(2, 2, 25, 26))
			draw_rect(Rect2(2, 29, 25, 3), rc)
		else: draw_string(DB.fonts["Jersey15-Regular"], Vector2(0, 21), "?", HORIZONTAL_ALIGNMENT_CENTER, 29, 15, rc.darkened(0.25)); draw_rect(Rect2(6, 28, 17, 2), Color(rc, 0.45))
