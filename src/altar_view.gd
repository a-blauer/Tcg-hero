class_name AltarView
## 1.0.3: the Imbuing Altar's page. Only the player imbues, and only here: each essence and a sheet of paper become a proof, which goes to the
## Card Press to be printed; the first of any card is a discovery. On the left, the essence in the shop's stock as a tray of glowing orbs, a row
## for each zone and a column for each rarity. On the right, the basin: the essence picked, hanging over the altar's bowl, what it can make, how
## much of its zone you have found, and the buttons that imbue it. Along the bottom, the cards discovered most recently, and Imbue all.

const TRAY_W := 316
const ROW_H := 28
const HEAD_H := 20
const ZONE_W := 86
const CELL_W := 46
const FOOT_H := 60

static func build(win, body: VBoxContainer, altar: Dictionary) -> void:
	var stacks: Array = G.essence_stacks(); var paper: int = G.paper_ready()
	var by := {}; var zones := []
	for s in stacks:
		var zb := String(s.b)
		if not by.has(zb): by[zb] = {}; zones.append(zb)
		by[zb][int(s.g)] = int(s.n)
	zones.sort_custom(func(x, y): return zone_rank(x) < zone_rank(y))
	if stacks.is_empty(): win.imbue_sel = ""
	elif win.imbue_sel == "" or not stacks.any(func(s): return "%s:%d" % [s.b, int(s.g)] == win.imbue_sel): win.imbue_sel = "%s:%d" % [stacks[0].b, int(stacks[0].g)]      # the strongest first
	var top := UIKit.hbox(6); top.size_flags_vertical = Control.SIZE_EXPAND_FILL; body.add_child(top)
	# ---- the tray
	var tray_panel := Tray.new(); tray_panel.custom_minimum_size = Vector2(TRAY_W + 14, 0); tray_panel.size_flags_vertical = Control.SIZE_EXPAND_FILL; top.add_child(tray_panel)
	var tv := VBoxContainer.new(); tv.add_theme_constant_override("separation", 2); tv.set_anchors_preset(Control.PRESET_FULL_RECT); tv.offset_left = 6; tv.offset_top = 5; tv.offset_right = -4; tv.offset_bottom = -5; tray_panel.add_child(tv)
	var th := HBoxContainer.new(); tv.add_child(th)
	var tl := _lbl("ESSENCE IN STOCK", "Jersey15-Regular", 13, Color(1, 0.93, 0.8, 0.85)); th.add_child(tl); var sp := Control.new(); sp.size_flags_horizontal = Control.SIZE_EXPAND_FILL; th.add_child(sp)
	var cnt := _lbl("%d of %d" % [(G.state.get("packs", []) as Array).size(), int(DB.ESSENCE_STOCK)], "Jersey10-Regular", 14, Color(1, 1, 1, 0.55)); th.add_child(cnt)
	cnt.tooltip_text = "Sealed essence in the shop's stock, and how much it holds. Store more at the Stock hatch."; cnt.mouse_filter = Control.MOUSE_FILTER_STOP
	if stacks.is_empty():
		var em := _lbl(G.no_essence_words() + "\n\nEach essence and a sheet of paper make a new card here.", "Jersey10-Regular", 15, Color(1, 0.93, 0.8, 0.7))
		em.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; em.custom_minimum_size = Vector2(TRAY_W - 10, 0); em.size_flags_vertical = Control.SIZE_EXPAND_FILL; em.vertical_alignment = VERTICAL_ALIGNMENT_CENTER; em.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; tv.add_child(em)
	else:
		var grid := EssenceGrid.new(); grid.win = win; grid.altar = altar; grid.zones = zones; grid.by = by
		grid.custom_minimum_size = Vector2(TRAY_W, HEAD_H + zones.size() * ROW_H + 2)
		var sc := ScrollContainer.new(); sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED; sc.size_flags_vertical = Control.SIZE_EXPAND_FILL; sc.custom_minimum_size = Vector2(TRAY_W, 60); sc.add_child(grid); tv.add_child(sc)
		var hint := _lbl("Click an orb to pick it. Double-click to imbue one.", "Jersey10-Regular", 13, Color(1, 1, 1, 0.42)); tv.add_child(hint)
	# ---- the basin
	var basin := Basin.new(); basin.size_flags_horizontal = Control.SIZE_EXPAND_FILL; basin.size_flags_vertical = Control.SIZE_EXPAND_FILL; basin.clip_contents = true; top.add_child(basin)
	var pk: PackedStringArray = win.imbue_sel.split(":") if win.imbue_sel != "" else PackedStringArray()
	var pb := String(pk[0]) if pk.size() == 2 else ""; var pg := int(pk[1]) if pk.size() == 2 else 0; var have := int(by.get(pb, {}).get(pg, 0))
	basin.g = pg; basin.zone = pb
	var bv := VBoxContainer.new(); bv.add_theme_constant_override("separation", 3); bv.set_anchors_preset(Control.PRESET_FULL_RECT); bv.offset_left = 10; bv.offset_right = -10; bv.offset_top = Basin.ORB_Y + 34; bv.offset_bottom = -8; basin.add_child(bv)
	if pg <= 0:
		var nl := _lbl("The bowl is empty.", "Jersey15-Regular", 17, Color(1, 0.93, 0.8, 0.8)); nl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; bv.add_child(nl)
		var nl2 := _lbl("Bring essence home from the wilds.", "Jersey10-Regular", 15, Color(1, 1, 1, 0.5)); nl2.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; bv.add_child(nl2)
	else:
		var name_row := HBoxContainer.new(); name_row.alignment = BoxContainer.ALIGNMENT_CENTER; name_row.add_theme_constant_override("separation", 6); bv.add_child(name_row)
		var zl := _lbl(zone_name(pb), "Jersey15-Regular", 17, Color("fbf1df")); name_row.add_child(zl)
		name_row.add_child(_lbl(String(DB.ESSENCE[pg]), "Jersey15-Regular", 17, (DB.ESSENCE_COL[pg] as Color).lightened(0.15)))
		name_row.add_child(_lbl("x%d" % have, "Jersey15-Regular", 17, Color(1, 1, 1, 0.6)))
		var mk := _lbl("A %s card or better" % String(DB.ESSENCE[pg]), "Jersey10-Regular", 14, Color(1, 1, 1, 0.62)); mk.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; bv.add_child(mk)
		mk.tooltip_text = "A creature of the zone, %s or rarer. One sheet in four is a spell or utility card." % String(DB.ESSENCE[pg]).to_lower(); mk.mouse_filter = Control.MOUSE_FILTER_STOP
		var fb := FoundBars.new(); fb.zone = pb; fb.g = pg; fb.custom_minimum_size = Vector2(0, 34); bv.add_child(fb)
		var fc := zone_found(pb)
		fb.tooltip_text = "%s: %d of %d cards found.\nEach bar is one rarity of its creatures." % [zone_name(pb), int(fc[0]), int(fc[1])]
		var br := HBoxContainer.new(); br.add_theme_constant_override("separation", 4); bv.add_child(br)
		var most: int = mini(have, paper)
		for nn in [1, 5, most]:
			if nn < 1 or (nn == 5 and most <= 5) or (nn == most and nn <= 1 and br.get_child_count() > 0): continue
			var take: int = nn
			var ib := UIKit.button("Imbue" if take == 1 else ("Imbue all %d" % take if take == most and take > 5 else "Imbue %d" % take), func(): imbue(win, altar, pb, pg, take), "GoldButton" if take == 1 else "")
			ib.disabled = paper < take or have < 1; ib.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			ib.tooltip_text = "Needs a sheet of paper for each. Make paper at the Paper Vat." if paper < take else ("One sheet, one essence." if take == 1 else "%d sheets, one essence each. You watch each one take." % take); br.add_child(ib)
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
		var nf := _lbl("Nothing discovered yet. The first of every card you imbue is a discovery.", "Jersey10-Regular", 14, Color(1, 1, 1, 0.5)); nf.size_flags_vertical = Control.SIZE_SHRINK_CENTER; fh.add_child(nf)
	var sp2 := Control.new(); sp2.size_flags_horizontal = Control.SIZE_EXPAND_FILL; fh.add_child(sp2)
	var pr := VBoxContainer.new(); pr.add_theme_constant_override("separation", 1); pr.alignment = BoxContainer.ALIGNMENT_CENTER; fh.add_child(pr); var prr := HBoxContainer.new(); prr.add_theme_constant_override("separation", 4); pr.add_child(prr)
	var pt := TextureRect.new(); pt.texture = DB.icon("paper"); pt.custom_minimum_size = Vector2(16, 16); pt.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; pt.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED; pt.size_flags_vertical = Control.SIZE_SHRINK_CENTER; prr.add_child(pt)
	var pl := _lbl(("%d paper" % paper) if paper > 0 else "No paper", "Jersey10-Regular", 14, Color(1, 1, 1, 0.62) if paper > 0 else Color("ff8a7a")); pl.size_flags_vertical = Control.SIZE_SHRINK_CENTER; prr.add_child(pl)
	pl.tooltip_text = "Each imbue takes one sheet of paper. Make it at the Paper Vat." + (("\nYou are carrying %d: store it at the Stock hatch." % G.carried("paper")) if G.carried("paper") > 0 else ""); pl.mouse_filter = Control.MOUSE_FILTER_STOP
	var ms: int = G.magic_sheets()
	if ms > 0:
		var mb := UIKit.button("Magic %s" % ["on" if G.magic_on() else "off"], func(): G.state["magic_paper"] = not G.magic_on(); Sfx.play("ui_click", 0.7); G.changed.emit(); win.rebuild(), "Pill"); mb.toggle_mode = true; mb.set_pressed_no_signal(G.magic_on()); mb.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		mb.tooltip_text = "%d magic paper. When on, imbues use it first: those cards are worth 10%% to 50%% more." % ms; pr.add_child(mb)
	var n_all := mini(paper, (G.state.get("packs", []) as Array).size())
	var ia := UIKit.button("Imbue all %d" % n_all if n_all > 1 else "Imbue all", func():
		var got := G.imbue_all_cards()
		if got.is_empty(): Sfx.play("error"); return
		win.hud.open(PackReveal.new(win.hud, got, String(got[0].ess[0]), int(got[0].ess[1]), altar)), "GoldButton")
	ia.disabled = n_all < 1; ia.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	ia.tooltip_text = ("Needs paper." if paper < 1 else "No essence in stock.") if n_all < 1 else "Every essence in stock, weakest first, a sheet each, until the paper runs out."
	fh.add_child(ia)

static func imbue(win, altar: Dictionary, zb: String, g: int, n: int) -> void:
	var got := G.imbue_cards(zb, g, n)
	if got.is_empty(): Sfx.play("error"); return
	win.hud.open(PackReveal.new(win.hud, got, zb, g, altar))

static func zone_name(zb: String) -> String: return String(DB.biome_info(zb).name).replace("The ", "") if DB.BIOMES.has(zb) else ("Ruins" if zb == "ruin" else "Underground")
static func zone_rank(zb: String) -> int: var o: Array = G.isle_order(); return o.find(zb) if o.has(zb) else 99 + (1 if zb == "ruin" else 0)
static func zone_found(zb: String, v := -1) -> Array:
	## [found, of] over a zone's creature forms, or over one rarity of them.
	var n := 0; var of := 0
	for sp in DB.by_biome.get(zb if DB.by_biome.has(zb) else "cave", []):
		for r in 5:
			if v >= 0 and r != v: continue
			of += 1
			if G.printed(String(sp), r): n += 1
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
	## The essence in stock: a row for each zone, a column for each rarity, each kind an orb with how many there are.
	var win
	var altar: Dictionary
	var zones := []
	var by := {}
	var hover := ""
	func _ready() -> void: mouse_filter = Control.MOUSE_FILTER_STOP; mouse_exited.connect(func(): hover = ""; queue_redraw())
	func _process(_dt: float) -> void: queue_redraw()
	func _cell(row: int, g: int) -> Rect2: return Rect2(AltarView.ZONE_W + (g - 1) * AltarView.CELL_W, AltarView.HEAD_H + row * AltarView.ROW_H, AltarView.CELL_W, AltarView.ROW_H)
	func _at(p: Vector2) -> String:
		for i in zones.size():
			for g in range(1, 6):
				if _cell(i, g).has_point(p) and int(by[zones[i]].get(g, 0)) > 0: return "%s:%d" % [zones[i], g]
		return ""
	func _get_tooltip(p: Vector2) -> String:
		var k := _at(p)
		if k == "":
			for i in zones.size():
				if Rect2(0, AltarView.HEAD_H + i * AltarView.ROW_H, AltarView.ZONE_W, AltarView.ROW_H).has_point(p):
					var fc := AltarView.zone_found(String(zones[i])); return "%s\n%d of its %d cards discovered." % [AltarView.zone_name(String(zones[i])), int(fc[0]), int(fc[1])]
			for g in range(1, 6):
				if Rect2(AltarView.ZONE_W + (g - 1) * AltarView.CELL_W, 0, AltarView.CELL_W, AltarView.HEAD_H).has_point(p): return "%s essence: makes a %s card or better." % [String(DB.ESSENCE[g]), String(DB.ESSENCE[g])]
			return ""
		var p2 := k.split(":"); return "%d %s %s essence.\nClick to pick it. Double-click to imbue one." % [int(by[p2[0]].get(int(p2[1]), 0)), AltarView.zone_name(p2[0]), String(DB.ESSENCE[int(p2[1])])]
	func _gui_input(e: InputEvent) -> void:
		if e is InputEventMouseMotion:
			var h := _at(e.position)
			if h != hover:
				hover = h
				if h != "": Sfx.play("ui_hover", 0.3)
		if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
			var k := _at(e.position)
			if k == "": return
			accept_event()
			if e.double_click:
				var p2 := k.split(":"); AltarView.imbue(win, altar, p2[0], int(p2[1]), 1); return
			if k != win.imbue_sel: win.imbue_sel = k; Sfx.play("ui_click", 0.5); win.rebuild()
	func _draw() -> void:
		var f: Font = DB.fonts["Jersey10-Regular"]; var fb: Font = DB.fonts["Jersey15-Regular"]; var t := AltarView.now()
		for g in range(1, 6):                                            # the rarities along the top, each in its own colour
			var hx := AltarView.ZONE_W + (g - 1) * AltarView.CELL_W
			draw_string(fb, Vector2(hx, 14), String(DB.ESSENCE[g]).left(3) + ".", HORIZONTAL_ALIGNMENT_CENTER, AltarView.CELL_W, 13, (DB.ESSENCE_COL[g] as Color).lightened(0.1))
		draw_string(fb, Vector2(4, 14), "Zone", HORIZONTAL_ALIGNMENT_LEFT, -1, 13, Color(1, 1, 1, 0.45))
		draw_rect(Rect2(2, AltarView.HEAD_H - 3, size.x - 4, 1), Color(0.79, 0.59, 0.23, 0.35))
		for i in zones.size():
			var zb := String(zones[i]); var y := AltarView.HEAD_H + i * AltarView.ROW_H
			if i % 2 == 1: draw_rect(Rect2(2, y, size.x - 4, AltarView.ROW_H), Color(1, 1, 1, 0.025))
			draw_string(f, Vector2(5, y + 15), AltarView.zone_name(zb), HORIZONTAL_ALIGNMENT_LEFT, AltarView.ZONE_W - 8, 14, Color("fbf1df"))
			var fc := AltarView.zone_found(zb); var w := AltarView.ZONE_W - 12; var k := float(fc[0]) / maxf(1.0, float(fc[1]))      # how much of the zone is discovered
			draw_rect(Rect2(5, y + 20, w, 3), Color(1, 1, 1, 0.1)); draw_rect(Rect2(5, y + 20, roundf(w * k), 3), Color("e6b832"))
			for g in range(1, 6):
				var n := int(by[zb].get(g, 0)); var r := _cell(i, g); var c := r.position + Vector2(15, r.size.y / 2.0); var key := "%s:%d" % [zb, g]
				if n <= 0: draw_circle(c, 1.5, Color(1, 1, 1, 0.12)); continue
				var sel: bool = key == win.imbue_sel; var hov: bool = key == hover
				if sel:
					var rr := r.grow_individual(-2, -2, -2, -2)
					draw_rect(rr, Color(0.9, 0.72, 0.2, 0.16)); draw_rect(rr, Color("e6b832"), false, 1.0)
				elif hov: draw_rect(r.grow(-2), Color(1, 1, 1, 0.07)); draw_rect(r.grow(-2), Color(1, 1, 1, 0.25), false, 1.0)
				AltarView.orb(self, c + Vector2(0, roundf(sin(t * 2.0 + i + g) * (1.0 if sel else 0.0))), 6.5 if sel else 5.5, DB.ESSENCE_COL[g], t, 1.0 if (sel or hov) else 0.4)
				draw_string(fb, Vector2(r.position.x + 24, r.position.y + 19), "%d" % n, HORIZONTAL_ALIGNMENT_LEFT, -1, 15, Color("fff6d0") if sel else Color(1, 1, 1, 0.8))


class Basin extends Control:
	## The altar's bowl, with the essence picked hanging over it in its own light.
	const ORB_Y := 44
	var g := 0
	var zone := ""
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
	## How much of the zone is discovered, rarity by rarity: five bars, the one this essence makes from lit up.
	var zone := ""
	var g := 0
	func _ready() -> void: mouse_filter = Control.MOUSE_FILTER_STOP
	func _draw() -> void:
		var f: Font = DB.fonts["Jersey10-Regular"]; var fc := AltarView.zone_found(zone); var n := 5; var gap := 4.0; var w := (size.x - gap * (n - 1)) / float(n)
		draw_string(f, Vector2(0, 11), "Found in %s: %d of %d" % [AltarView.zone_name(zone), int(fc[0]), int(fc[1])], HORIZONTAL_ALIGNMENT_CENTER, size.x, 13, Color(1, 1, 1, 0.55))
		for v in n:
			var fv := AltarView.zone_found(zone, v); var x := roundf(v * (w + gap)); var k := float(fv[0]) / maxf(1.0, float(fv[1]))
			var col: Color = DB.RARITY_COL[v]; var lit: bool = v >= g - 1
			draw_rect(Rect2(x, 17, roundf(w), 6), Color(0, 0, 0, 0.35)); draw_rect(Rect2(x, 17, roundf(w * k), 6), col if lit else col.darkened(0.5))
			draw_rect(Rect2(x, 17, roundf(w), 6), Color(col.r, col.g, col.b, 0.6 if lit else 0.2), false, 1.0)
			draw_string(f, Vector2(x, 31), "%d/%d" % [int(fv[0]), int(fv[1])], HORIZONTAL_ALIGNMENT_CENTER, roundf(w), 12, Color(1, 1, 1, 0.55 if lit else 0.3))


class FootStrip extends Control:
	func _ready() -> void: mouse_filter = Control.MOUSE_FILTER_PASS
	func _draw() -> void:
		var r := Rect2(Vector2.ZERO, size)
		draw_rect(r, Color("1a1120")); draw_rect(r, Color("0d0810"), false, 1.0); draw_rect(r.grow(-3), Color(0.79, 0.59, 0.23, 0.35), false, 1.0)
