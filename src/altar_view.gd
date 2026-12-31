class_name AltarView
## The Essence Altar's page. 1.26.0: this is where you learn cards (Learn): 4 Common essence, 2 Uncommon or 1 of anything better teach you a new card of that rarity,
## and from then on you print it for paper and ink. On the left, the essence in the shop's stock as a tray of glowing orbs, one row for each rarity, with
## how much of it a card takes. On the right, the basin: the essence picked, hanging over the altar's bowl, what it teaches, how much you know already, and the
## buttons that do it. Along the bottom, the cards learned most recently, and Learn all.

const TRAY_W := 316
const ROW_H := 29
const FOOT_H := 60

static func build(win, body: VBoxContainer, altar: Dictionary) -> void:
	var stacks: Array = G.essence_stacks(); var by := {}; var best := Learn.ready()
	for st in stacks: by[int(st.g)] = int(st.n)
	if stacks.is_empty(): win.imbue_sel = ""
	elif not by.has(int(win.imbue_sel)): win.imbue_sel = "%d" % (best + 1 if best >= 0 else int(stacks[0].g))      # the rarest there is enough of
	var top := UIKit.hbox(6); top.size_flags_vertical = Control.SIZE_EXPAND_FILL; body.add_child(top)
	# ---- the tray
	var tray_panel := Tray.new(); tray_panel.custom_minimum_size = Vector2(TRAY_W + 14, 0); tray_panel.size_flags_vertical = Control.SIZE_EXPAND_FILL; top.add_child(tray_panel)
	var tv := VBoxContainer.new(); tv.add_theme_constant_override("separation", 2); tv.set_anchors_preset(Control.PRESET_FULL_RECT); tv.offset_left = 6; tv.offset_top = 5; tv.offset_right = -10; tv.offset_bottom = -5; tray_panel.add_child(tv)
	var th := HBoxContainer.new(); tv.add_child(th)
	var tl := _lbl("ESSENCE IN STOCK", "Jersey15-Regular", 13, Color(1, 0.93, 0.8, 0.85)); th.add_child(tl); var sp := Control.new(); sp.size_flags_horizontal = Control.SIZE_EXPAND_FILL; th.add_child(sp)
	var cnt := _lbl("%d of %d" % [(G.state.get("packs", []) as Array).size(), int(DB.ESSENCE_STOCK)], "Jersey10-Regular", 14, Color(1, 1, 1, 0.55)); th.add_child(cnt)
	cnt.tooltip_text = "The essence in your shop's stock. Store more at the Stock hatch."; cnt.mouse_filter = Control.MOUSE_FILTER_STOP
	var grid := EssenceGrid.new(); grid.win = win; grid.altar = altar; grid.by = by; grid.custom_minimum_size = Vector2(TRAY_W, 5 * ROW_H + 2)      # 1.18.0: the five kinds stand here from the first day, dark until you have some
	var sc := ScrollContainer.new(); sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED; sc.size_flags_vertical = Control.SIZE_EXPAND_FILL; sc.custom_minimum_size = Vector2(TRAY_W, 60); sc.add_child(grid); tv.add_child(sc)
	tv.add_child(_lbl("Once you know a card, print it for just paper and ink.", "Jersey10-Regular", 13, Color(1, 1, 1, 0.42)))
	# ---- the basin
	var basin := Basin.new(); basin.size_flags_horizontal = Control.SIZE_EXPAND_FILL; basin.size_flags_vertical = Control.SIZE_EXPAND_FILL; basin.clip_contents = true; top.add_child(basin)
	var pg := int(win.imbue_sel); var v := pg - 1; var have := int(by.get(pg, 0)); basin.g = pg
	var bv := VBoxContainer.new(); bv.add_theme_constant_override("separation", 3); bv.set_anchors_preset(Control.PRESET_FULL_RECT); bv.offset_left = 10; bv.offset_right = -10; bv.offset_top = Basin.ORB_Y + 34; bv.offset_bottom = -8; basin.add_child(bv)
	if pg <= 0:
		var nl := _lbl("No essence in stock", "Jersey15-Regular", 17, Color(1, 0.93, 0.8, 0.8)); nl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; bv.add_child(nl)
		var nl2 := _lbl(G.no_essence_words().trim_prefix("No essence in stock. "), "Jersey10-Regular", 14, Color(1, 1, 1, 0.62)); nl2.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; nl2.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; nl2.custom_minimum_size.x = 60; bv.add_child(nl2)
		var fb0 := FoundBars.new(); fb0.custom_minimum_size = Vector2(0, 34); bv.add_child(fb0); var ib0 := UIKit.button("Learn a card", func(): pass, "GoldButton"); ib0.disabled = true; ib0.tooltip_text = "You need essence. Enemies drop it."; bv.add_child(ib0)
	else:
		var need := Learn.need(v); var can := Learn.can(v); var why := Learn.why(v)
		var name_row := HBoxContainer.new(); name_row.alignment = BoxContainer.ALIGNMENT_CENTER; name_row.add_theme_constant_override("separation", 6); bv.add_child(name_row)
		name_row.add_child(_lbl("%s essence" % String(DB.ESSENCE[pg]), "Jersey15-Regular", 17, (DB.ESSENCE_COL[pg] as Color).lightened(0.15)))
		name_row.add_child(_lbl("%d of %d" % [have, need] if have < need else "x%d" % have, "Jersey15-Regular", 17, Color(1, 1, 1, 0.6) if have >= need else Color("ff8a7a")))
		var mk := _lbl("%d teach%s you a new %s card" % [need, "es" if need == 1 else "", String(DB.ESSENCE[pg])], "Jersey10-Regular", 14, Color(1, 1, 1, 0.62)); mk.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; bv.add_child(mk)
		var from: Array = G.essence_zones(); mk.tooltip_text = "Always a card you don't know yet, from %s.\nAbout one in four is a spell or utility card." % ", ".join(from.map(func(b): return zone_name(String(b)))); mk.mouse_filter = Control.MOUSE_FILTER_STOP
		var fb := FoundBars.new(); fb.g = pg; fb.custom_minimum_size = Vector2(0, 34); bv.add_child(fb)
		fb.tooltip_text = "%d %s card%s left to learn from the layers you have been to.\nGo farther down to add more." % [Learn.left(v), String(DB.RARITY[v]), "" if Learn.left(v) == 1 else "s"]
		var br := HBoxContainer.new(); br.add_theme_constant_override("separation", 4); bv.add_child(br)
		for nn in [1, 5, can]:
			if nn < 1 or (nn == 5 and can <= 5) or (nn == can and nn <= 1 and br.get_child_count() > 0): continue
			var take: int = nn; var ib := UIKit.button("Learn a card" if take == 1 else "Learn %d" % take, func(): learn(win, altar, v, take), "GoldButton" if take == 1 else ""); ib.disabled = why != ""; ib.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			ib.tooltip_text = why if why != "" else ("Uses %d %s essence." % [need * take, String(DB.ESSENCE[pg])]); br.add_child(ib)
		if br.get_child_count() == 0: var ib1 := UIKit.button("Learn a card", func(): pass, "GoldButton"); ib1.disabled = true; ib1.tooltip_text = why; ib1.size_flags_horizontal = Control.SIZE_EXPAND_FILL; br.add_child(ib1)
	# ---- along the bottom: what was learned last, and Learn all
	var foot := FootStrip.new(); foot.custom_minimum_size = Vector2(0, FOOT_H); body.add_child(foot)
	var fh := HBoxContainer.new(); fh.add_theme_constant_override("separation", 4); fh.set_anchors_preset(Control.PRESET_FULL_RECT); fh.offset_left = 8; fh.offset_right = -8; fh.offset_top = 3; fh.offset_bottom = -3; foot.add_child(fh)
	var fv := VBoxContainer.new(); fv.add_theme_constant_override("separation", -2); fv.alignment = BoxContainer.ALIGNMENT_CENTER; fv.custom_minimum_size.x = 92; fh.add_child(fv)
	var tot := G.found_count()
	fv.add_child(_lbl("CARDS YOU KNOW", "Jersey15-Regular", 13, Color(1, 0.93, 0.8, 0.85)))
	var dn := _lbl(DB.n(int(tot[0]), "creature"), "Jersey10-Regular", 14, Color(1, 1, 1, 0.75)); fv.add_child(dn); var ds := _lbl(DB.n(int(tot[2]), "spell"), "Jersey10-Regular", 14, Color(1, 1, 1, 0.75)); fv.add_child(ds)
	fv.tooltip_text = "%d of %d creature cards and %d of %d spell and utility cards." % [int(tot[0]), int(tot[1]), int(tot[2]), int(tot[3])]; fv.mouse_filter = Control.MOUSE_FILTER_STOP
	var log_l: Array = G.state.get("found_log", []); var shown := 0
	for i in range(log_l.size() - 1, -1, -1):
		if shown >= 7: break
		var k := String(log_l[i].get("k", ""))
		if not G.key_found(k): continue
		var t: Control
		if k.begins_with("s:"): t = SpellThumb.new().setup(k.substr(2), G.spell_count(k.substr(2)))
		else: t = CardThumb.new().setup(G.key_card(k), "card", "")
		t.tooltip_text = "Learned on day %d.\n%s" % [int(log_l[i].get("d", 0)), t.tooltip_text]; t.size_flags_vertical = Control.SIZE_SHRINK_CENTER; fh.add_child(t); shown += 1
	for i in range(shown, 7): var e := CardThumb.new().setup({}, "empty"); e.disabled = true; e.tooltip_text = "The last seven cards you learned."; e.size_flags_vertical = Control.SIZE_SHRINK_CENTER; fh.add_child(e)      # 1.18.0: places, in place of a sentence
	var sp2 := Control.new(); sp2.size_flags_horizontal = Control.SIZE_EXPAND_FILL; fh.add_child(sp2)
	var n_all := 0
	for r in 5: n_all += Learn.can(r)
	var ia := UIKit.button("Learn all %d" % n_all if n_all > 1 else "Learn all", func():
		var got := Learn.all()
		if got.is_empty(): Sfx.play("error"); return
		win.hud.open(PackReveal.new(win.hud, got, G.ESS, int(got[0].ess[1]), altar)), "GoldButton")
	ia.disabled = n_all < 1; ia.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	ia.tooltip_text = "Not enough essence for a new card." if n_all < 1 else "Uses all the essence there is enough of."
	fh.add_child(ia)

static func learn(win, altar: Dictionary, v: int, n: int) -> void:
	var got := Learn.many(v, n)
	if got.is_empty(): Sfx.play("error"); return
	win.hud.open(PackReveal.new(win.hud, got, G.ESS, v + 1, altar))

static func zone_name(zb: String) -> String: return String(DB.biome_info(zb).name).replace("The ", "") if DB.BIOMES.has(zb) else ("the old halls" if zb == "ruin" else "the caves")
static func zone_found(zb: String, v := -1) -> Array:
	## [found, of] over a zone's creature forms, or over one rarity of them.
	var n := 0; var of := 0
	for sp in DB.by_biome.get(zb if DB.by_biome.has(zb) else "cave", []):
		for r in 5:
			if v >= 0 and r != v: continue
			of += 1
			if G.printed(String(sp), r): n += 1
	return [n, of]
static func all_found(v := -1) -> Array:
	## [known, of] over every card essence can teach where you have been, spells too, or over one rarity of them.
	var n := 0; var of := 0
	for r in ([v] if v >= 0 else range(5)): var t := Learn.total(int(r)); of += t; n += t - Learn.left(int(r))
	return [n, of]
static func _lbl(text: String, font: String, size: int, col: Color) -> Label:
	var l := Label.new(); l.text = text; l.add_theme_font_override("font", DB.fonts[font]); l.add_theme_font_size_override("font_size", size); l.add_theme_color_override("font_color", col)
	l.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.45)); l.add_theme_constant_override("shadow_offset_y", 1); l.add_theme_constant_override("shadow_offset_x", 0); return l

static func orb(ci: CanvasItem, c: Vector2, r: float, col: Color, t: float, lit := 1.0) -> void:
	## An essence orb: a soft halo, a dark rim, the colour, a lighter core and a glint. lit 0..1 brightens the halo.
	var pulse := 0.5 + 0.5 * sin(t * 2.6 + c.x * 0.05)
	ci.draw_circle(c, r * (1.9 + 0.15 * pulse), Color(col.r, col.g, col.b, 0.07 + 0.08 * lit))
	ci.draw_circle(c, r * 1.4, Color(col.r, col.g, col.b, 0.10 + 0.12 * lit * pulse))
	ci.draw_circle(c, r + 1.0, Color("120a16")); ci.draw_circle(c, r, col.darkened(0.35)); ci.draw_circle(c + Vector2(-r * 0.12, -r * 0.12), r * 0.78, col)
	ci.draw_circle(c + Vector2(-r * 0.2, -r * 0.2), r * 0.42, col.lightened(0.45))
	ci.draw_rect(Rect2((c + Vector2(-r * 0.5, -r * 0.55)).round(), Vector2(maxf(1.0, roundf(r * 0.25)), maxf(1.0, roundf(r * 0.25)))), Color(1, 1, 1, 0.85))

static func now() -> float: return float(Time.get_ticks_msec()) / 1000.0
static func pip(ci: CanvasItem, c: Vector2, col: Color, on: bool) -> void:
	## One of the essences the next card takes: there, or still to come.
	ci.draw_rect(Rect2((c - Vector2(3, 3)).round(), Vector2(7, 7)), Color("120a16")); ci.draw_rect(Rect2((c - Vector2(2, 2)).round(), Vector2(5, 5)), col if on else Color(col.r, col.g, col.b, 0.14))
	if on: ci.draw_rect(Rect2((c - Vector2(2, 2)).round(), Vector2(2, 2)), Color(1, 1, 1, 0.75))


class Tray extends Control:
	## The dark well the essence sits in.
	func _ready() -> void: mouse_filter = Control.MOUSE_FILTER_PASS; set_process(false)
	func _draw() -> void:
		var r := Rect2(Vector2.ZERO, size)
		draw_rect(r, Color("1a1120")); draw_rect(r.grow(-1), Color("21162a")); draw_rect(r, Color("0d0810"), false, 1.0)
		draw_rect(Rect2(1, 1, size.x - 2, 1), Color(1, 1, 1, 0.06)); draw_rect(r.grow(-3), Color(0.79, 0.59, 0.23, 0.35), false, 1.0)


class EssenceGrid extends Control:
	## The essence in stock: a row for each rarity, its orb, how much of it a card takes and how much there is.
	var win
	var altar: Dictionary
	var by := {}
	var hover := 0
	func _ready() -> void: mouse_filter = Control.MOUSE_FILTER_STOP; mouse_exited.connect(func(): hover = 0; queue_redraw())
	func _process(_dt: float) -> void: queue_redraw()
	func _row(g: int) -> Rect2: return Rect2(2, (5 - g) * AltarView.ROW_H, size.x - 4, AltarView.ROW_H - 2)      # the rarest at the top
	func _at(p: Vector2) -> int:
		for g in range(1, 6):
			if _row(g).has_point(p) and int(by.get(g, 0)) > 0: return g
		return 0
	func _get_tooltip(p: Vector2) -> String:
		for g in range(1, 6):
			if _row(g).has_point(p): return ("%d %s essence.\nClick to select it. Double-click to learn a card." % [int(by[g]), String(DB.ESSENCE[g])]) if by.has(g) else ("%s essence makes up %s%% of what enemies drop.\nYou have none in stock." % [String(DB.ESSENCE[g]), str(DB.ESSENCE_ODDS[g - 1]).trim_suffix(".0")])
		return ""
	func _gui_input(e: InputEvent) -> void:
		if e is InputEventMouseMotion:
			var h := _at(e.position)
			if h != hover:
				hover = h
				if h != 0: Sfx.play("ui_hover", 0.3)
		if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
			var g := _at(e.position)
			if g == 0: return
			accept_event()
			if e.double_click: AltarView.learn(win, altar, g - 1, 1); return
			if "%d" % g != win.imbue_sel: win.imbue_sel = "%d" % g; Sfx.play("ui_click", 0.5); win.rebuild()
	func _draw() -> void:
		var f: Font = DB.fonts["Jersey10-Regular"]; var fb: Font = DB.fonts["Jersey15-Regular"]; var t := AltarView.now()
		for g in range(1, 6):
			var r := _row(g); var n := int(by.get(g, 0)); var col: Color = DB.ESSENCE_COL[g]; var sel: bool = "%d" % g == win.imbue_sel; var hov: bool = g == hover; var cy := r.position.y + r.size.y / 2.0
			draw_rect(r, Color(col.r, col.g, col.b, 0.10 if sel else (0.06 if hov else 0.025)))
			draw_rect(Rect2(r.position, Vector2(3, r.size.y)), Color(col.r, col.g, col.b, 0.9 if n > 0 else 0.25))
			if sel: draw_rect(r, Color("e6b832"), false, 1.0)
			elif hov: draw_rect(r, Color(1, 1, 1, 0.25), false, 1.0)
			var c := Vector2(r.position.x + 24, cy)
			if n > 0:
				AltarView.orb(self, c + Vector2(0, roundf(sin(t * 2.0 + g) * (1.5 if sel else 0.5))), 9.0 if sel else 8.0, col, t, 1.0 if (sel or hov) else 0.4)
			else: draw_arc(c, 7.0, 0.0, TAU, 20, Color(col.r, col.g, col.b, 0.35), 1.0)
			draw_string(fb, Vector2(r.position.x + 46, cy - 1), String(DB.ESSENCE[g]), HORIZONTAL_ALIGNMENT_LEFT, -1, 16, col.lightened(0.15) if n > 0 else Color(1, 1, 1, 0.35))
			var need := Learn.need(g - 1); var enough: bool = n >= need; draw_string(f, Vector2(r.position.x + 46, cy + 12), "%d for a new %s card" % [need, String(DB.ESSENCE[g])], HORIZONTAL_ALIGNMENT_LEFT, -1, 13, Color(1, 1, 1, 0.5 if n > 0 else 0.25))
			for q in need: AltarView.pip(self, Vector2(r.end.x - 84 - (need - 1 - q) * 11, cy), col, q < n)      # how much of the next card there is
			draw_string(fb, Vector2(r.end.x - 70, cy + 7), "x%d" % n, HORIZONTAL_ALIGNMENT_RIGHT, 60, 19, (Color("fff6d0") if enough else Color(1, 1, 1, 0.6)) if n > 0 else Color(1, 1, 1, 0.2))


class Basin extends Control:
	## The altar's bowl, with the essence picked hanging over it in its own light.
	const ORB_Y := 44
	var g := 0
	var motes := []
	func _ready() -> void:
		mouse_filter = Control.MOUSE_FILTER_PASS
		for i in 14: motes.append([randf(), randf(), randf_range(0.4, 1.0)])
	func _process(_dt: float) -> void: queue_redraw()
	func _draw() -> void:
		var r := Rect2(Vector2.ZERO, size); var t := AltarView.now(); var col: Color = DB.ESSENCE_COL[g] if g > 0 else Color("6a6478"); var c := Vector2(size.x / 2.0, ORB_Y)
		draw_rect(r, Color("150e1b")); draw_rect(r.grow(-1), Color("1b1222"))
		for i in 12:                                                     # slow rays turning behind the orb
			var a := t * 0.18 + i * TAU / 12.0
			draw_colored_polygon(PackedVector2Array([c, c + Vector2.RIGHT.rotated(a) * 320.0, c + Vector2.RIGHT.rotated(a + 0.12) * 320.0]), Color(col.r, col.g, col.b, 0.045))
		for k in 5: draw_circle(c, 70.0 - k * 12.0, Color(col.r, col.g, col.b, 0.025 + k * 0.012))
		var bowl := Vector2(c.x, ORB_Y + 30)                             # the bowl's brass rim under the orb, and its light
		draw_circle(bowl + Vector2(0, 2), 30, Color(0, 0, 0, 0.25))
		_ellipse(bowl, Vector2(34, 7), Color("825106")); _ellipse(bowl + Vector2(0, -1), Vector2(31, 5.5), Color("c9973a")); _ellipse(bowl + Vector2(0, -1), Vector2(27, 4), col.darkened(0.2)); _ellipse(bowl + Vector2(0, -1.5), Vector2(17, 2.2), col.lightened(0.35))
		for m in motes:                                                  # motes of essence climbing out of the bowl
			var k := fmod(float(m[1]) + t * 0.22 * float(m[2]), 1.0); var x := bowl.x + (float(m[0]) - 0.5) * 50.0 + sin(t * 1.7 + float(m[0]) * 9.0) * 3.0; var y := bowl.y - 2.0 - k * 70.0
			draw_rect(Rect2(Vector2(x, y).round(), Vector2(2, 2)), Color(col.r, col.g, col.b, (1.0 - k) * 0.9).lightened(0.3))
		var bob := sin(t * 1.6) * 3.0
		if g > 0:
			for k in 3:                                                  # rings turning round the orb
				var rr := 25.0 + k * 6.0; var a0 := t * (0.9 - k * 0.35) * (1 if k % 2 == 0 else -1)
				for s in 4: draw_arc(c + Vector2(0, bob), rr, a0 + s * TAU / 4.0, a0 + s * TAU / 4.0 + 0.9, 10, Color(col.r, col.g, col.b, 0.35 - k * 0.08), 1.0)
			AltarView.orb(self, c + Vector2(0, bob), 17.0, col, t, 1.0)
			for s in 3:                                                  # glints circling it
				var a := t * 1.3 + s * TAU / 3.0; draw_rect(Rect2((c + Vector2(bob * 0, bob) + Vector2(cos(a) * 30.0, sin(a) * 9.0)).round(), Vector2(2, 2)), Color(1, 1, 1, 0.8))
		else:
			draw_arc(c + Vector2(0, 6), 14.0, 0.0, TAU, 24, Color(1, 1, 1, 0.12), 1.0)
		draw_rect(r, Color("0d0810"), false, 1.0); draw_rect(r.grow(-3), Color(0.79, 0.59, 0.23, 0.35), false, 1.0)
	func _ellipse(c: Vector2, rad: Vector2, col: Color) -> void:
		var pts := PackedVector2Array()
		for i in 24: pts.append(c + Vector2(cos(i * TAU / 24.0) * rad.x, sin(i * TAU / 24.0) * rad.y))
		draw_colored_polygon(pts, col)


class FoundBars extends Control:
	## How many of the cards there are you know, rarity by rarity: five bars, the one this essence teaches lit up.
	var g := 0
	func _ready() -> void: mouse_filter = Control.MOUSE_FILTER_STOP
	func _draw() -> void:
		var f: Font = DB.fonts["Jersey10-Regular"]; var fc := AltarView.all_found(); var n := 5; var gap := 4.0; var w := (size.x - gap * (n - 1)) / float(n)
		draw_string(f, Vector2(0, 11), "Cards you know: %d of %d" % [int(fc[0]), int(fc[1])], HORIZONTAL_ALIGNMENT_CENTER, size.x, 13, Color(1, 1, 1, 0.55))
		for v in n:
			var fv := AltarView.all_found(v); var x := roundf(v * (w + gap)); var k := float(fv[0]) / maxf(1.0, float(fv[1]))
			var col: Color = DB.RARITY_COL[v]; var lit: bool = v == g - 1 or g == 0
			draw_rect(Rect2(x, 17, roundf(w), 6), Color(0, 0, 0, 0.35)); draw_rect(Rect2(x, 17, roundf(w * k), 6), col if lit else col.darkened(0.5))
			draw_rect(Rect2(x, 17, roundf(w), 6), Color(col.r, col.g, col.b, 0.6 if lit else 0.2), false, 1.0)
			draw_string(f, Vector2(x, 31), "%d/%d" % [int(fv[0]), int(fv[1])], HORIZONTAL_ALIGNMENT_CENTER, roundf(w), 12, Color(1, 1, 1, 0.55 if lit else 0.3))


class FootStrip extends Control:
	func _ready() -> void: mouse_filter = Control.MOUSE_FILTER_PASS
	func _draw() -> void:
		var r := Rect2(Vector2.ZERO, size)
		draw_rect(r, Color("1a1120")); draw_rect(r, Color("0d0810"), false, 1.0); draw_rect(r.grow(-3), Color(0.79, 0.59, 0.23, 0.35), false, 1.0)
