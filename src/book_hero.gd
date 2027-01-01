class_name BookHero
## 1.7.0: the Hero page: who you are and what you can do, on one screen. On the left you stand on your stand with a peg for each thing you
## have on, and your four stats and what they come to on the slate under it. On the right the manual, in three parts (2.2.0): the abilities of what you wear, the passives (one to
## pick at every second level), and your professions. Nothing is stored here: things are equipped from your Bag, and what you take off goes back into it.
const PEGS := [["head", Vector2(16, 32)], ["body", Vector2(16, 89)], ["hands", Vector2(16, 146)], ["weapon", Vector2(250, 32)], ["feet", Vector2(250, 89)], ["charm", Vector2(250, 146)]]

static func build(win) -> void:
	var st: Control = win.stage("hero"); _you(win, st); _slate(win, st)
	var x := 332.0
	for vw in [["combat", "Abilities", 0], ["passive", "Passives", maxi(0, G.skill_points())], ["prof", "Professions", G.perks_ready()]]:
		var vb := UIKit.button(String(vw[1]) + ("  %d" % int(vw[2]) if int(vw[2]) > 0 else ""), func(): win.skills_view = String(vw[0]); win.rebuild(), "Pill"); vb.toggle_mode = true; vb.set_pressed_no_signal(win.skills_view == String(vw[0])); vb.name = "View_" + String(vw[0])
		vb.tooltip_text = {"combat": "What you can do: each piece of armor brings one ability  (%s)" % G.key_name("skills"), "passive": "Always on. You pick one every other level", "prof": "Paper, ink, printing, cutting and charisma  (%s)" % G.key_name("profs")}[vw[0]]; win.put(vb, Vector2(x, 38), Vector2(92, 18)); x += 96.0
	if win.skills_view == "prof": _profs(win, st)
	elif win.skills_view == "passive": _passives(win, st)
	else: _abilities(win, st)

# ------------------------------------------------------------------ you
static func _you(win, st: Control) -> void:
	var doll := GearUI.Doll.new(); win.put(doll, Vector2(156 - 36, 93), Vector2(72, 92)); doll.dress(); doll.plain = true
	var nm := UIKit.label("Level %d" % int(G.state.player.level), "LightTitle")
	nm.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; nm.add_theme_font_size_override("font_size", 15); nm.add_theme_constant_override("outline_size", 4); nm.add_theme_color_override("font_outline_color", UIKit.NIGHT); win.put(nm, Vector2(80, 46), Vector2(152, 18))
	for pg in PEGS:
		var sl := String(pg[0]); var cur := GearUI.in_place(sl); var at: Vector2 = pg[1]
		var b := Button.new(); b.theme_type_variation = "Pocket"; b.focus_mode = Control.FOCUS_NONE; b.toggle_mode = true; b.set_pressed_no_signal(win.gear_sel == sl); b.name = "Peg_" + sl; UIKit.juice(b)
		b.pressed.connect(func(): win.gear_sel = "" if win.gear_sel == sl else sl; Sfx.play("ui_click", 0.7); win.rebuild()); win.put(b, at + Vector2(3, 3), Vector2(40, 40))
		var ic := TextureRect.new(); ic.texture = GearUI.icon_tex(String(cur.id)) if not cur.is_empty() else DB.icon24("g_%s_1" % sl); ic.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST; ic.stretch_mode = TextureRect.STRETCH_KEEP_CENTERED; ic.mouse_filter = Control.MOUSE_FILTER_IGNORE; b.add_child(ic); ic.position = Vector2(8, 8); ic.size = Vector2(24, 24)
		if cur.is_empty(): ic.modulate = Color(0.55, 0.42, 0.36, 0.45); b.tooltip_text = "%s: empty.\nEquip gear from your Bag." % String(GearUI.SLOT_NAME[sl])
		else:
			b.tooltip_text = "%s\n%s" % [String(cur.name), GearUI.lines(cur)]
			if String(cur.zone) != "": var bar := ColorRect.new(); bar.color = DB.ZONE_COL[String(cur.zone)]; b.add_child(bar); bar.position = Vector2(6, 33); bar.size = Vector2(28, 2); bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var l := UIKit.label(String(GearUI.SLOT_NAME[sl]), "CaptionLight"); l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; l.add_theme_constant_override("outline_size", 3); l.add_theme_color_override("font_outline_color", UIKit.NIGHT); win.put(l, at + Vector2(-8, 44), Vector2(62, 13))

static func _slate(win, st: Control) -> void:
	## Under the stand: your stats, or the thing on the peg you clicked.
	if win.gear_sel == "powers": _powers(win, st); return
	if win.gear_sel != "": _worn(win, st, String(win.gear_sel)); return
	var pts := G.stat_points(); var y := 213.0
	var h := UIKit.label("Stats", "Strong"); win.put(h, Vector2(26, y), Vector2(80, 16))
	var tr := G.set_tier(); var sw := ("%s set" % String(DB.GEAR_TIER[tr])) if tr > 0 else ""
	var pw := UIKit.button("Powers  %d" % G.knacks.size(), func(): win.gear_sel = "powers"; Sfx.play("ui_click", 0.7); win.rebuild(), "Small"); pw.name = "Powers"; pw.tooltip_text = "Special effects from your gear."; win.put(pw, Vector2(62, y - 1), Vector2(66, 18))
	if DB.STATS.any(func(k): return G.stat_total(k) > 0):               # 2.2.0: what you can wear hangs on your stats, so they can be set anew
		var rc := G.stat_reset_cost(); var sure: bool = win.get_meta("stat_sure", false); var rb := UIKit.button(("Free: sure?" if rc == 0 else "%s gold?" % Coin.s(rc)) if sure else "Reset", func():
			if not win.get_meta("stat_sure", false): win.set_meta("stat_sure", true); Sfx.play("ui_click", 0.7)
			else: win.set_meta("stat_sure", false); Sfx.play("ui_open" if G.stat_reset() else "error")
			win.rebuild(), "Small"); rb.name = "ResetStats"; rb.disabled = G.funds() < Coin.q(rc); rb.tooltip_text = "Takes every point back%s. What you wear stops working until you have the stats for it." % ("" if rc == 0 else " for %s gold" % Coin.s(rc)); win.put(rb, Vector2(131, y - 1), Vector2(56, 18))
	var pl := UIKit.label("%s left" % DB.n(pts, "point") if pts > 0 else sw, "Warn" if pts > 0 else "Green"); pl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT; pl.mouse_filter = Control.MOUSE_FILTER_STOP; win.put(pl, Vector2(190, y), Vector2(94, 16))
	pl.tooltip_text = "You get %d points each level." % int(DB.STAT_POINTS) if pts > 0 else "Wearing four pieces of the same grade or better gives +%d health and +%d%% attack per grade." % [int(G.SET_HP), int(G.SET_ATK)]
	y += 18.0
	for s in DB.STATS:
		var row := UIKit.hbox(5); row.tooltip_text = "%s.\n%s" % [String(DB.STAT_FOR[s]), String(DB.STAT_WORDS[s])]; row.mouse_filter = Control.MOUSE_FILTER_STOP; win.put(row, Vector2(24, y), Vector2(264, 19)); y += 19.0
		row.add_child(UIKit.icon_rect(String(DB.STAT_ICON[s])))
		var nl := UIKit.label(String(DB.STAT_NAME[s])); nl.custom_minimum_size.x = 66; nl.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(nl)
		var vl := UIKit.label(str(G.stat_total(s)), "Strong"); vl.add_theme_font_size_override("font_size", 16); vl.custom_minimum_size.x = 24; vl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT; row.add_child(vl)
		var gives: Array = ["+%d%% damage" % int(round(G.stat_hit(String(s))))] if s != "vigor" else []
		for k in DB.STAT_GIVE[s]: gives.append(String(DB.STAT_SHORT[k]) % int(round(float(DB.STAT_GIVE[s][k]) * G.stat_total(s))))
		var gl := UIKit.label(", ".join(gives), "Soft"); gl.add_theme_font_size_override("font_size", 13); gl.size_flags_horizontal = Control.SIZE_EXPAND_FILL; gl.clip_text = true; row.add_child(gl)
		var plus := UIKit.button("+", func(): Sfx.play("confirm" if G.stat_add(String(s), 5 if Input.is_key_pressed(KEY_SHIFT) else 1) else "error", 0.6), "GoldButton" if pts > 0 else "Small"); plus.custom_minimum_size = Vector2(22, 18); plus.size_flags_vertical = Control.SIZE_SHRINK_CENTER; plus.disabled = pts <= 0; plus.name = "Plus_" + String(s); plus.visible = true
		plus.tooltip_text = "Puts a point into %s. Hold Shift for 5." % String(DB.STAT_NAME[s]) if pts > 0 else "No points to spend. You get %d each level." % int(DB.STAT_POINTS); row.add_child(plus)
	y += 4.0; var i := 0
	for kvp in [["Damage", str(int(round(G.weapon_damage()))), "How much damage one hit does before criticals."], ["Health", str(ceili(G.max_hp())), "How much damage you can take."], ["Mana", str(int(G.max_mana())), "Used for abilities."], ["Critical", "%d%%" % int(round(float(G.bonus.crit))), "The chance that a hit does extra damage."], ["Speed", "+%d%%" % int(round(float(G.bonus.speed))), "How much faster you move."], ["Guard", "%d%%" % int(round(float(G.bonus.def))), "How much less damage you take."]]:
		var k2 := UIKit.kv(String(kvp[0]), String(kvp[1]), "Strong"); k2.tooltip_text = String(kvp[2]); k2.mouse_filter = Control.MOUSE_FILTER_STOP; win.put(k2, Vector2(26 + (i % 3) * 90, y + (i / 3) * 16), Vector2(78, 15)); i += 1

static func _powers(win, st: Control) -> void:
	## 1.9.0: every power your gear has awake, and what would wake more.
	win.put(UIKit.label("Powers from your gear", "Title"), Vector2(26, 213), Vector2(210, 20))
	var close := UIKit.button("Stats", func(): win.gear_sel = ""; win.rebuild(), "Small"); close.tooltip_text = "Back to your stats."; win.put(close, Vector2(242, 214), Vector2(44, 18))
	var v := UIKit.vbox(2); v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	for q in Knacks.list_now(): var l := UIKit.label("%s: %s" % [String(q[0]), String(q[1])], "Green" if q[2] else "Soft", true); l.add_theme_constant_override("line_spacing", -3); l.custom_minimum_size.x = 244; v.add_child(l)
	win.put(UIKit.scroll(v, Vector2(260, 86)), Vector2(26, 234), Vector2(260, 86))
	var gb := UIKit.button("Open your Bag", func(): win.bag_view = "bag"; win.go("Bag"), ""); gb.name = "ToBag"; gb.tooltip_text = "Weapons and armor are equipped from your Bag."; win.put(gb, Vector2(24, 324), Vector2(104, 20))

static func _worn(win, st: Control, sl: String) -> void:
	## The thing on one peg: what it does, and taking it off.
	var it := GearUI.in_place(sl)
	var close := UIKit.button("Stats", func(): win.gear_sel = ""; win.rebuild(), "Small"); close.tooltip_text = "Back to your stats."; win.put(close, Vector2(242, 214), Vector2(44, 18))
	if it.is_empty():
		win.put(UIKit.label("%s: empty" % String(GearUI.SLOT_NAME[sl]), "Title"), Vector2(26, 214), Vector2(210, 20))
		win.put(UIKit.label("Craft armor at your Crafting Table, or find it on enemies. Then equip it from your Bag.", "Soft", true), Vector2(26, 238), Vector2(258, 40))
	else:
		var n := UIKit.label(String(it.name), "Title"); n.clip_text = true; win.put(n, Vector2(26, 213), Vector2(212, 20)); win.put(UIKit.label("%s%s" % [String(it.sub), ("  ·  %s" % DB.place(String(it.zone))) if String(it.zone) != "" else ""], "Soft"), Vector2(26, 231), Vector2(258, 15))
		var y := 248.0; var i := 0; var rows: Array = []
		if float(it.dmg) > 0.0: rows.append(["Damage", str(int(round(float(it.dmg))))])
		for k in it.stats: rows.append([String(GearUI.STAT_LABEL.get(k, k)), str(int(round(float(it.stats[k]))))])
		for r in rows: win.put(UIKit.kv(String(r[0]), String(r[1]), "Strong"), Vector2(26 + (i % 2) * 134, y + (i / 2) * 16), Vector2(122, 15)); i += 1
		y += ceilf(rows.size() / 2.0) * 16.0 + 2.0
		var pv := UIKit.vbox(0); var off := G.equip_why(String(it.id))      # (a piece of a stat you no longer have)
		if off != "": var wl := UIKit.label("%s It does %s until then." % [off, "half its damage" if sl == "weapon" else "nothing"], "Warn", true); wl.add_theme_font_size_override("font_size", 13); wl.custom_minimum_size.x = 244; pv.add_child(wl)
		GearUI.mod_rows(pv, it, 12); GearUI.powers(pv, String(it.id), 12); win.put(UIKit.scroll(pv, Vector2(260, maxf(20.0, 320.0 - y))), Vector2(26, y), Vector2(260, maxf(20.0, 320.0 - y)))
	var gb := UIKit.button("Open your Bag", func(): win.bag_view = "bag"; win.go("Bag"), "GoldButton" if it.is_empty() else ""); gb.name = "ToBag"; gb.tooltip_text = "Weapons and armor are equipped from your Bag."; win.put(gb, Vector2(24, 324), Vector2(104, 20))
	if not it.is_empty() and sl != "weapon":
		var ob := UIKit.button("Take off", func(): G.unequip(sl); Sfx.play("ui_click"), ""); ob.name = "TakeOff"; ob.disabled = G.gear_free() <= 0; ob.tooltip_text = "Your bag is full" if ob.disabled else "Moves it to your bag"; win.put(ob, Vector2(132, 324), Vector2(72, 20))

# ------------------------------------------------------------------ skills
static func _abilities(win, st: Control) -> void:
	## 2.2.0: five rows, one for each piece of armor that can have an ability, in the order of their keys: what it does, how strong it is, and which piece it comes with.
	for i in Abil.PLACES.size():
		var sl := String(Abil.PLACES[i]); var id := G.worn(sl); var a := Abil.of(id); var on: bool = a != "" and G.abil_lv.has(a); var y := 61.0 + i * 57.0
		var pc := PanelContainer.new(); pc.theme_type_variation = "Card"; win.put(pc, Vector2(328, y), Vector2(294, 55)); pc.name = "Row_" + sl
		var ic := SkillIcon.new().setup(a, 32); ic.key = str(i + 1); ic.place = sl; ic.dim = a != "" and not on; win.put(ic, Vector2(335, y + 5), Vector2(32, 32))
		if a == "":
			win.put(UIKit.label("%s: no ability" % String(GearUI.SLOT_NAME[sl]), "Strong"), Vector2(375, y + 2), Vector2(240, 16))
			var can := UIKit.label(", ".join((Abil.SLOTS[sl] as Array).map(func(q): return String(DB.SKILLS[q].name))) + ".", "Soft", true); can.add_theme_font_size_override("font_size", 13); can.add_theme_constant_override("line_spacing", -3); win.put(can, Vector2(375, y + 19), Vector2(240, 32)); pc.tooltip_text = "The abilities %s can have. Make some at your Crafting Table, or find it." % ARE[sl]; continue
		var lv := Abil.level(id); var n := UIKit.label(String(DB.SKILLS[a].name), "Strong"); win.put(n, Vector2(375, y + 2), Vector2(130, 16)); var nw := n.get_theme_font("font").get_string_size(n.text, HORIZONTAL_ALIGNMENT_LEFT, -1, n.get_theme_font_size("font_size")).x
		var lvl := UIKit.label("Level %d" % lv, "Brass"); lvl.add_theme_font_size_override("font_size", 13); win.put(lvl, Vector2(375 + nw + 7, y + 4), Vector2(60, 14))
		var cs := UIKit.label(Abil.cost_words(a), "Soft"); cs.add_theme_font_size_override("font_size", 13); cs.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT; win.put(cs, Vector2(515, y + 4), Vector2(100, 14)); cs.tooltip_text = "What it costs in mana, and how many seconds until you can use it again."; cs.mouse_filter = Control.MOUSE_FILTER_STOP
		var ds := UIKit.label(Abil.words(a, lv) if on else G.equip_why(id), "" if on else "Warn", true); ds.add_theme_font_size_override("font_size", 13); ds.add_theme_constant_override("line_spacing", -3); win.put(ds, Vector2(375, y + 19), Vector2(240, 32))
		var nd := Abil.need_words(id); pc.tooltip_text = "From your %s.%s\nA piece of a higher level has a stronger ability." % [G.gear_name(id), "\nNeeds %s." % nd if nd != "" else ""]
const ARE := {"head": "a helm", "body": "chest armor", "hands": "gloves", "feet": "boots", "charm": "a charm"}

static func _passives(win, st: Control) -> void:
	## Everything you can pick at every second level, in the order it opens. Any hero can learn all of it. Click one to read it below.
	if bool(DB.SKILLS[win.skill_sel].active): win.skill_sel = String(DB.PASSIVES[0])
	var pts := maxi(0, G.skill_points()); win.put(UIKit.label("%s to pick" % DB.n(pts, "passive") if pts > 0 else "You pick one every other level.", "Warn" if pts > 0 else "Soft"), Vector2(332, 60), Vector2(170, 16))
	var rc := G.respec_cost(); var rb := UIKit.button("Reset: %s gold" % Coin.s(rc), func(): Sfx.play("ui_open") if G.respec() else Sfx.play("error"), "Small"); rb.disabled = G.state.player.get("skills", {}).is_empty() or G.funds() < Coin.q(rc); rb.tooltip_text = "Gives back every point."; win.put(rb, Vector2(512, 59), Vector2(108, 18)); rb.name = "ResetPassives"
	for i in DB.PASSIVES.size():
		var id := String(DB.PASSIVES[i]); var d: Dictionary = DB.SKILLS[id]; var r := G.skill_rank(id); var on: bool = id == win.skill_sel; var why := G.can_learn(id); var at := Vector2(329 + (i % 2) * 147, 79 + (i / 2) * 17)
		var b := Desk.hot(st, at, Vector2(145, 17), func(ci):
			if on or ci.is_hovered(): ci.draw_style_box(UIKit.paper_box(Color("fddcb0") if on else UIKit.PAPER_HI, UIKit.LINE, 0, 0, UIKit.BRASS if on else Color(0, 0, 0, 0)), Rect2(0, 0, 145, 17))
			ci.draw_texture(DB.icon("sk_" + id), Vector2(2, 0), Color(1, 1, 1, 1.0 if r > 0 else 0.55)); Desk.draw_words(ci, String(d.name), Vector2(21, 1), 88, 14, UIKit.INK if r > 0 or why == "" else UIKit.INK_SOFT, HORIZONTAL_ALIGNMENT_LEFT, r > 0)
			if r > 0 or int(G.state.player.level) >= int(d.lvl):
				for k in 3: ci.draw_rect(Rect2(114 + k * 9, 5, 8, 7), UIKit.NIGHT); ci.draw_rect(Rect2(115 + k * 9, 6, 6, 5), UIKit.GOLD if k < r else (Color("fff2c8") if k == r and why == "" else Color("d1c5ad")))
			else: Desk.draw_words(ci, "Level %d" % int(d.lvl), Vector2(95, 2), 47, 12, UIKit.INK_SOFT, HORIZONTAL_ALIGNMENT_RIGHT), func(): Sfx.play("ui_click", 0.7); win.skill_sel = id; win.rebuild(), "")
		b.name = "Skill_" + id
	_reading(win, String(win.skill_sel))

static func _fit(l: Label, w: float) -> void:
	## A name in the largest letters that fit its place.
	l.clip_text = true; l.add_theme_font_size_override("font_size", CardView.fit(l.get_theme_font("font"), l.text, w, [13, 12, 11, 10, 9]))
static func _reading(win, id: String) -> void:
	## The passive you clicked: what it does, and the point that ranks it up.
	var sd: Dictionary = DB.SKILLS[id]; var sr := G.skill_rank(id)
	var pc := PanelContainer.new(); pc.theme_type_variation = "Card"; win.put(pc, Vector2(328, 268), Vector2(294, 77))
	var ic := SkillIcon.new().setup(id, 28); ic.dim = sr == 0; win.put(ic, Vector2(335, 274), Vector2(28, 28))
	var n := UIKit.label(String(sd.name), "Strong"); n.add_theme_font_size_override("font_size", 15); win.put(n, Vector2(370, 270), Vector2(130, 17))
	var fl := UIKit.label("Rank %d of 3" % sr, "Soft"); fl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT; win.put(fl, Vector2(506, 271), Vector2(110, 15))
	var now_v := str(sd.v[max(0, sr - 1)]); var nxt_v := str(sd.v[min(2, sr)])
	var dl := UIKit.label(String(sd.desc) % (now_v if sr > 0 else nxt_v) + ("" if sr == 0 or sr >= 3 else " Next rank: %s." % nxt_v), "", true); dl.add_theme_constant_override("line_spacing", -3); win.put(dl, Vector2(370, 287), Vector2(247, 32))
	var why := G.can_learn(id); if why != "" and sr < 3: var wl := UIKit.label(why, "Soft"); wl.add_theme_font_size_override("font_size", 13); win.put(wl, Vector2(335, 326), Vector2(205, 15))
	var lb := UIKit.button("Learn" if sr == 0 else ("Rank up" if sr < 3 else "Maxed out"), func(): Sfx.play("reward", 0.6) if G.learn(id) else Sfx.play("error"), "GoldButton"); lb.name = "Learn"; lb.disabled = why != ""; lb.tooltip_text = why if why != "" else "You pick one every other level."; win.put(lb, Vector2(546, 324), Vector2(72, 19))

# ------------------------------------------------------------------ professions
static func _profs(win, st: Control) -> void:
	## The five things you get better at by doing them, and the three choices each one offers at levels 3, 6 and 10.
	for i in DB.PROF_ORDER.size():
		var id: String = DB.PROF_ORDER[i]; var pd: Array = DB.PROFS[id]; var lv := G.prof_level(id); var span := G.prof_span(id); var on: bool = id == win.prof_sel
		var bt := Button.new(); bt.theme_type_variation = "Slot"; bt.focus_mode = Control.FOCUS_NONE; bt.toggle_mode = true; bt.set_pressed_no_signal(on); bt.tooltip_text = "%s\n%s" % [String(pd[2]), String(DB.PROF_EACH[id])]; bt.pressed.connect(func(): win.prof_sel = id; Sfx.play("ui_click", 0.6); win.rebuild()); UIKit.juice(bt); win.put(bt, Vector2(330 + i * 58.5, 62), Vector2(56, 48))
		var ic := UIKit.big_icon(String(pd[1]), 24); bt.add_child(ic); ic.position = Vector2(4, 3); ic.size = Vector2(24, 24)
		var ll := UIKit.label(str(lv), "Strong"); ll.add_theme_font_size_override("font_size", 16); ll.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; ll.mouse_filter = Control.MOUSE_FILTER_IGNORE; bt.add_child(ll); ll.position = Vector2(28, 5); ll.size = Vector2(24, 18)
		var nl := UIKit.label(String(pd[0]), "" if on else "Soft"); nl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; nl.mouse_filter = Control.MOUSE_FILTER_IGNORE; bt.add_child(nl); _fit(nl, 52.0); nl.position = Vector2(0, 26); nl.size = Vector2(56, 13)
		var bar := UIKit.bar("bar_xp", 48, 5); bar.mouse_filter = Control.MOUSE_FILTER_IGNORE; bt.add_child(bar); bar.position = Vector2(4, 40); bar.size = Vector2(48, 5); bar.value = 1.0 if lv >= DB.PROF_MAX else float(span[0]) / float(maxi(1, int(span[1])))
		var waiting := false
		for ti in DB.PROF_TIERS.size():
			if lv >= int(DB.PROF_TIERS[ti]) and not G.perks_of(id, ti).any(func(k): return G.has_prof_perk(k)): waiting = true
		if waiting: var dt := TextureRect.new(); dt.texture = UIKit.kit("dot"); bt.add_child(dt); dt.position = Vector2(-3, -3); dt.size = Vector2(13, 13); dt.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var id := String(win.prof_sel); var pd: Array = DB.PROFS[id]; var lv := G.prof_level(id); var span := G.prof_span(id)
	var hd := UIKit.label(String(pd[0]), "Title"); win.put(hd, Vector2(330, 113), Vector2(130, 20))
	var far := UIKit.label("Maxed out" if lv >= DB.PROF_MAX else "%d of %d to level %d" % [int(span[0]), int(span[1]), lv + 1], "Soft"); far.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT; win.put(far, Vector2(450, 116), Vector2(170, 15))
	var y := 134.0
	for ti in DB.PROF_TIERS.size():
		var need: int = int(DB.PROF_TIERS[ti]); var open: bool = lv >= need; var picked: bool = G.perks_of(id, ti).any(func(k): return G.has_prof_perk(k))
		var sec := UIKit.section("Level %d: choose one" % need, UIKit.label("Chosen" if picked else ("Ready" if open else "Locked"), "Green" if picked else ("Warn" if open else "Soft"))); sec.get_child(1).uppercase = false; win.put(sec, Vector2(330, y), Vector2(290, 14)); y += 15.0; var i := 0
		for k in G.perks_of(id, ti):
			var pk: Array = DB.PROF_PERKS[k]; var mine := G.has_prof_perk(k); var why := G.perk_why(k); var x := 330.0 + i * 146.0; i += 1
			var pc := PanelContainer.new(); pc.theme_type_variation = "CardOn" if mine else "Card"; win.put(pc, Vector2(x, y), Vector2(143, 53)); var dim: bool = not mine and why != ""
			win.put(UIKit.label(String(pk[2]), "Soft" if dim else "Strong"), Vector2(x + 7, y + 1), Vector2(132, 15)); var ds := UIKit.label(String(pk[3]), "Soft", true); ds.add_theme_font_size_override("font_size", 12); ds.add_theme_constant_override("line_spacing", -3); win.put(ds, Vector2(x + 7, y + 15), Vector2(132 if why != "" or mine else 132, 26))
			if mine: win.put(UIKit.icon_rect("check"), Vector2(x + 124, y + 2), Vector2(16, 16))
			elif why == "": var cb := UIKit.button("Choose", func(): if G.pick_perk(k): Sfx.play("confirm"); G.toast.emit("%s: %s" % [String(pd[0]), String(pk[2])], "star"), "GoldButton"); win.put(cb, Vector2(x + 88, y + 34), Vector2(52, 17))
		y += 56.0
