class_name AltarView
## 1.0.3: the Imbuing Altar's page. Only the player imbues, and only here: each essence and a sheet of paper become a proof, which goes to the
## Card Press to be printed; the first of any card is a discovery. On the left, the essence in the shop's stock as a tray of glowing orbs, one
## row for each rarity (1.8.0: an essence has no zone any more). On the right, the basin: the essence picked, hanging over the altar's bowl, what
## it can make, how much you have found, and the buttons that imbue it. Along the bottom, the cards discovered most recently, and Imbue all.

const TRAY_W := 316
const ROW_H := 29
const FOOT_H := 60

static func build(win, body: VBoxContainer, altar: Dictionary) -> void:
	var stacks: Array = G.essence_stacks(); var paper: int = G.paper_ready()
	var by := {}
	for st in stacks: by[int(st.g)] = int(st.n)
	if stacks.is_empty(): win.imbue_sel = ""
	elif not by.has(int(win.imbue_sel)): win.imbue_sel = "%d" % int(stacks[0].g)      # the strongest first
	var top := UIKit.hbox(6); top.size_flags_vertical = Control.SIZE_EXPAND_FILL; body.add_child(top)
	# ---- the tray
	var tray_panel := Tray.new(); tray_panel.custom_minimum_size = Vector2(TRAY_W + 14, 0); tray_panel.size_flags_vertical = Control.SIZE_EXPAND_FILL; top.add_child(tray_panel)
	var tv := VBoxContainer.new(); tv.add_theme_constant_override("separation", 2); tv.set_anchors_preset(Control.PRESET_FULL_RECT); tv.offset_left = 6; tv.offset_top = 5; tv.offset_right = -10; tv.offset_bottom = -5; tray_panel.add_child(tv)
	var th := HBoxContainer.new(); tv.add_child(th)
	var tl := _lbl("ESSENCE IN STOCK", "Jersey15-Regular", 13, Color(1, 0.93, 0.8, 0.85)); th.add_child(tl); var sp := Control.new(); sp.size_flags_horizontal = Control.SIZE_EXPAND_FILL; th.add_child(sp)
	var cnt := _lbl("%d of %d" % [(G.state.get("packs", []) as Array).size(), int(DB.ESSENCE_STOCK)], "Jersey10-Regular", 14, Color(1, 1, 1, 0.55)); th.add_child(cnt)
	cnt.tooltip_text = "The essence in your shop's stock. Store more at the Stock hatch."; cnt.mouse_filter = Control.MOUSE_FILTER_STOP
	if stacks.is_empty():
		var em := _lbl(G.no_essence_words() + "\n\nCombine one essence and one sheet of paper to make a new card.", "Jersey10-Regular", 15, Color(1, 0.93, 0.8, 0.7))
		em.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; em.custom_minimum_size = Vector2(TRAY_W - 10, 0); em.size_flags_vertical = Control.SIZE_EXPAND_FILL; em.vertical_alignment = VERTICAL_ALIGNMENT_CENTER; em.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; tv.add_child(em)
	else:
		var grid := EssenceGrid.new(); grid.win = win; grid.altar = altar; grid.by = by
		grid.custom_minimum_size = Vector2(TRAY_W, 5 * ROW_H + 2)
		var sc := ScrollContainer.new(); sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED; sc.size_flags_vertical = Control.SIZE_EXPAND_FILL; sc.custom_minimum_size = Vector2(TRAY_W, 60); sc.add_child(grid); tv.add_child(sc)
		var hint := _lbl("Click an orb to select it. Double-click to imbue one.", "Jersey10-Regular", 13, Color(1, 1, 1, 0.42)); tv.add_child(hint)
	# ---- the basin
	var basin := Basin.new(); basin.size_flags_horizontal = Control.SIZE_EXPAND_FILL; basin.size_flags_vertical = Control.SIZE_EXPAND_FILL; basin.clip_contents = true; top.add_child(basin)
	var pg := int(win.imbue_sel); var pb: String = G.ESS; var have := int(by.get(pg, 0)); basin.g = pg
	var bv := VBoxContainer.new(); bv.add_theme_constant_override("separation", 3); bv.set_anchors_preset(Control.PRESET_FULL_RECT); bv.offset_left = 10; bv.offset_right = -10; bv.offset_top = Basin.ORB_Y + 34; bv.offset_bottom = -8; basin.add_child(bv)
	if pg <= 0:
		var nl := _lbl("You have no essence.", "Jersey15-Regular", 17, Color(1, 0.93, 0.8, 0.8)); nl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; bv.add_child(nl)
		var nl2 := _lbl("Beat enemies in the wild to collect some.", "Jersey10-Regular", 15, Color(1, 1, 1, 0.5)); nl2.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; bv.add_child(nl2)
	else:
		var name_row := HBoxContainer.new(); name_row.alignment = BoxContainer.ALIGNMENT_CENTER; name_row.add_theme_constant_override("separation", 6); bv.add_child(name_row)
		name_row.add_child(_lbl("%s essence" % String(DB.ESSENCE[pg]), "Jersey15-Regular", 17, (DB.ESSENCE_COL[pg] as Color).lightened(0.15)))
		name_row.add_child(_lbl("x%d" % have, "Jersey15-Regular", 17, Color(1, 1, 1, 0.6)))
		var mk := _lbl("A %s card or better" % String(DB.ESSENCE[pg]), "Jersey10-Regular", 14, Color(1, 1, 1, 0.62)); mk.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; bv.add_child(mk)
		var from: Array = G.essence_zones(); mk.tooltip_text = "From %s.\nAbout one card in four is a spell or utility card." % ", ".join(from.map(func(b): return zone_name(String(b)))); mk.mouse_filter = Control.MOUSE_FILTER_STOP
		var fb := FoundBars.new(); fb.g = pg; fb.custom_minimum_size = Vector2(0, 34); bv.add_child(fb)
		var fc := all_found()
		fb.tooltip_text = "%d of the %d cards that essence can make now.\nVisit more zones to add more." % [int(fc[0]), int(fc[1])]
		var br := HBoxContainer.new(); br.add_theme_constant_override("separation", 4); bv.add_child(br)
		var most: int = mini(have, paper)
		for nn in [1, 5, most]:
			if nn < 1 or (nn == 5 and most <= 5) or (nn == most and nn <= 1 and br.get_child_count() > 0): continue
			var take: int = nn
			var ib := UIKit.button("Imbue" if take == 1 else ("Imbue all %d" % take if take == most and take > 5 else "Imbue %d" % take), func(): imbue(win, altar, pb, pg, take), "GoldButton" if take == 1 else "")
			ib.disabled = paper < take or have < 1; ib.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			ib.tooltip_text = "You need one sheet of paper for each card. Make paper at the Paper Vat." if paper < take else ("Uses one sheet of paper and one essence." if take == 1 else "Makes %d cards. Each one uses a sheet of paper and an essence." % take); br.add_child(ib)
	# ---- along the bottom: what was found last, and Imbue all
	var foot := FootStrip.new(); foot.custom_minimum_size = Vector2(0, FOOT_H); body.add_child(foot)
	var fh := HBoxContainer.new(); fh.add_theme_constant_override("separation", 4); fh.set_anchors_preset(Control.PRESET_FULL_RECT); fh.offset_left = 8; fh.offset_right = -8; fh.offset_top = 3; fh.offset_bottom = -3; foot.add_child(fh)
	var fv := VBoxContainer.new(); fv.add_theme_constant_override("separation", -2); fv.alignment = BoxContainer.ALIGNMENT_CENTER; fv.custom_minimum_size.x = 92; fh.add_child(fv)
	var tot := G.found_count()
	fv.add_child(_lbl("DISCOVERED", "Jersey15-Regular", 13, Color(1, 0.93, 0.8, 0.85)))
	var dn := _lbl("%d forms" % int(tot[0]), "Jersey10-Regular", 14, Color(1, 1, 1, 0.75)); fv.add_child(dn); var ds := _lbl("%d spells" % int(tot[2]), "Jersey10-Regular", 14, Color(1, 1, 1, 0.75)); fv.add_child(ds)
	fv.tooltip_text = "%d of %d creature forms and %d of %d spell and utility cards discovered." % [int(tot[0]), int(tot[1]), int(tot[2]), int(tot[3])]; fv.mouse_filter = Control.MOUSE_FILTER_STOP
	var log_l: Array = G.state.get("found_log", [])
	var shown := 0
	for i in range(log_l.size() - 1, -1, -1):
		if shown >= 6: break
		var k := String(log_l[i].get("k", ""))
		if not G.key_found(k): continue
		var t: Control
		if k.begins_with("s:"): t = SpellThumb.new().setup(k.substr(2), G.spell_count(k.substr(2)))
		else: t = CardThumb.new().setup(G.key_card(k), "card", "")
		t.tooltip_text = "Discovered on day %d.\n%s" % [int(log_l[i].get("d", 0)), t.tooltip_text]; t.size_flags_vertical = Control.SIZE_SHRINK_CENTER; fh.add_child(t); shown += 1
	if shown == 0:
		var nf := _lbl("Nothing discovered yet. The first copy of each card you imbue counts as a discovery.", "Jersey10-Regular", 14, Color(1, 1, 1, 0.5)); nf.size_flags_vertical = Control.SIZE_SHRINK_CENTER; fh.add_child(nf)
		nf.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; nf.custom_minimum_size.x = 60; nf.size_flags_horizontal = Control.SIZE_EXPAND_FILL; nf.size_flags_stretch_ratio = 60.0      # 1.17.0: on one line it pushed the paper count and the button out of the window
	var sp2 := Control.new(); sp2.size_flags_horizontal = Control.SIZE_EXPAND_FILL; fh.add_child(sp2)
	var pr := VBoxContainer.new(); pr.add_theme_constant_override("separation", 1); pr.alignment = BoxContainer.ALIGNMENT_CENTER; fh.add_child(pr); var prr := HBoxContainer.new(); prr.add_theme_constant_override("separation", 4); pr.add_child(prr)
	var pt := TextureRect.new(); pt.texture = DB.icon("paper"); pt.custom_minimum_size = Vector2(16, 16); pt.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; pt.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED; pt.size_flags_vertical = Control.SIZE_SHRINK_CENTER; prr.add_child(pt)
	var pl := _lbl(("%d paper" % paper) if paper > 0 else "No paper", "Jersey10-Regular", 14, Color(1, 1, 1, 0.62) if paper > 0 else Color("ff8a7a")); pl.size_flags_vertical = Control.SIZE_SHRINK_CENTER; prr.add_child(pl)
	pl.tooltip_text = "Each card needs one sheet of paper. Make it at the Paper Vat." + (("\nYou are carrying %d. Store it at the Stock hatch." % G.carried("paper")) if G.carried("paper") > 0 else ""); pl.mouse_filter = Control.MOUSE_FILTER_STOP
	var n_all := mini(paper, (G.state.get("packs", []) as Array).size())
	var ia := UIKit.button("Imbue all %d" % n_all if n_all > 1 else "Imbue all", func():
		var got := G.imbue_all_cards()
		if got.is_empty(): Sfx.play("error"); return
		win.hud.open(PackReveal.new(win.hud, got, String(got[0].ess[0]), int(got[0].ess[1]), altar)), "GoldButton")
	ia.disabled = n_all < 1; ia.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	ia.tooltip_text = ("You need paper." if paper < 1 else "No essence in stock.") if n_all < 1 else "Uses all the essence in stock, weakest first, until the paper runs out."
	fh.add_child(ia)

static func imbue(win, altar: Dictionary, zb: String, g: int, n: int) -> void:
	var got := G.imbue_cards(zb, g, n)
	if got.is_empty(): Sfx.play("error"); return
	win.hud.open(PackReveal.new(win.hud, got, zb, g, altar))

static func zone_name(zb: String) -> String: return String(DB.biome_info(zb).name).replace("The ", "") if DB.BIOMES.has(zb) else ("the ruins" if zb == "ruin" else "the caves")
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
	## [found, of] over everything an essence can become, or over one rarity of it.
	var n := 0; var of := 0
	for b in G.essence_zones(): var f := zone_found(String(b), v); n += int(f[0]); of += int(f[1])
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


class Tray extends Control:
	## The dark well the essence sits in.
	func _ready() -> void: mouse_filter = Control.MOUSE_FILTER_PASS; set_process(false)
	func _draw() -> void:
		var r := Rect2(Vector2.ZERO, size)
		draw_rect(r, Color("1a1120")); draw_rect(r.grow(-1), Color("21162a")); draw_rect(r, Color("0d0810"), false, 1.0)
		draw_rect(Rect2(1, 1, size.x - 2, 1), Color(1, 1, 1, 0.06)); draw_rect(r.grow(-3), Color(0.79, 0.59, 0.23, 0.35), false, 1.0)


class EssenceGrid extends Control:
	## The essence in stock: a row for each rarity, its orb, what it makes and how many there are.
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
			if _row(g).has_point(p): return ("%d %s essence.\nClick to select it. Double-click to imbue one." % [int(by[g]), String(DB.ESSENCE[g])]) if by.has(g) else ("%s essence makes up %s%% of what enemies drop.\nYou have none in stock." % [String(DB.ESSENCE[g]), str(DB.ESSENCE_ODDS[g - 1]).trim_suffix(".0")])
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
			if e.double_click: AltarView.imbue(win, altar, G.ESS, g, 1); return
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
			draw_string(f, Vector2(r.position.x + 46, cy + 12), "Makes a Mythic card" if g == 5 else "Makes a card that is %s or better" % String(DB.ESSENCE[g]), HORIZONTAL_ALIGNMENT_LEFT, -1, 13, Color(1, 1, 1, 0.5 if n > 0 else 0.25))
			draw_string(fb, Vector2(r.end.x - 70, cy + 7), "x%d" % n, HORIZONTAL_ALIGNMENT_RIGHT, 60, 19, (Color("fff6d0") if sel else Color(1, 1, 1, 0.85)) if n > 0 else Color(1, 1, 1, 0.2))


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
	## How much of what an essence can become is discovered, rarity by rarity: five bars, those this essence makes lit up.
	var g := 0
	func _ready() -> void: mouse_filter = Control.MOUSE_FILTER_STOP
	func _draw() -> void:
		var f: Font = DB.fonts["Jersey10-Regular"]; var fc := AltarView.all_found(); var n := 5; var gap := 4.0; var w := (size.x - gap * (n - 1)) / float(n)
		draw_string(f, Vector2(0, 11), "Creature cards found: %d of %d" % [int(fc[0]), int(fc[1])], HORIZONTAL_ALIGNMENT_CENTER, size.x, 13, Color(1, 1, 1, 0.55))
		for v in n:
			var fv := AltarView.all_found(v); var x := roundf(v * (w + gap)); var k := float(fv[0]) / maxf(1.0, float(fv[1]))
			var col: Color = DB.RARITY_COL[v]; var lit: bool = v >= g - 1
			draw_rect(Rect2(x, 17, roundf(w), 6), Color(0, 0, 0, 0.35)); draw_rect(Rect2(x, 17, roundf(w * k), 6), col if lit else col.darkened(0.5))
			draw_rect(Rect2(x, 17, roundf(w), 6), Color(col.r, col.g, col.b, 0.6 if lit else 0.2), false, 1.0)
			draw_string(f, Vector2(x, 31), "%d/%d" % [int(fv[0]), int(fv[1])], HORIZONTAL_ALIGNMENT_CENTER, roundf(w), 12, Color(1, 1, 1, 0.55 if lit else 0.3))


class FootStrip extends Control:
	func _ready() -> void: mouse_filter = Control.MOUSE_FILTER_PASS
	func _draw() -> void:
		var r := Rect2(Vector2.ZERO, size)
		draw_rect(r, Color("1a1120")); draw_rect(r, Color("0d0810"), false, 1.0); draw_rect(r.grow(-3), Color(0.79, 0.59, 0.23, 0.35), false, 1.0)
