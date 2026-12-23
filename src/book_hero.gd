class_name BookHero
## 1.7.0: the Hero page: who you are and what you can do, on one screen. On the left you stand on your stand with a peg for each thing you
## have on, and your four stats and what they come to on the slate under it. On the right the manual: your combat skills, or your
## professions. Nothing is stored here: things are equipped from your Bag, and what you take off goes back into it.
const PEGS := [["head", Vector2(16, 32)], ["body", Vector2(16, 89)], ["hands", Vector2(16, 146)], ["weapon", Vector2(250, 32)], ["feet", Vector2(250, 89)], ["charm", Vector2(250, 146)]]

static func build(win) -> void:
	var st: Control = win.stage("hero"); _you(win, st); _slate(win, st)
	var x := 332.0
	for vw in [["combat", "Skills", maxi(0, G.skill_points())], ["prof", "Professions", G.perks_ready()]]:
		var vb := UIKit.button(String(vw[1]) + ("  %d" % int(vw[2]) if int(vw[2]) > 0 else ""), func(): win.skills_view = String(vw[0]); win.rebuild(), "Pill"); vb.toggle_mode = true; vb.set_pressed_no_signal(win.skills_view == String(vw[0]))
		vb.tooltip_text = "Your abilities and passives  (%s)" % G.key_name("skills") if vw[0] == "combat" else "Paper, ink, printing, cutting and charisma  (%s)" % G.key_name("profs"); win.put(vb, Vector2(x, 38), Vector2(84, 18)); x += 88.0
	if win.skills_view == "prof": _profs(win, st)
	else: _skills(win, st)

# ------------------------------------------------------------------ you
static func _you(win, st: Control) -> void:
	var doll := GearUI.Doll.new(); win.put(doll, Vector2(156 - 36, 93), Vector2(72, 92)); doll.dress(); doll.plain = true
	var cl := G.hero_class(); var nm := UIKit.label("Level %d %s" % [int(G.state.player.level), String(DB.CLASSES[cl].name)] if cl != "" else "Level %d" % int(G.state.player.level), "LightTitle")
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
	var cl := G.hero_class(); var pts := G.stat_points(); var y := 213.0
	var h := UIKit.label("Stats", "Strong"); win.put(h, Vector2(26, y), Vector2(80, 16))
	var zs := G.zone_set(); var tr := G.set_tier(); var sw := ("%s set" % zs) if zs != "" else (("%s set" % String(DB.GEAR_TIER[tr])) if tr > 0 else "")
	var pw := UIKit.button("Powers  %d" % G.knacks.size(), func(): win.gear_sel = "powers"; Sfx.play("ui_click", 0.7); win.rebuild(), "Small"); pw.name = "Powers"; pw.tooltip_text = "Special effects from your gear."; win.put(pw, Vector2(66, y - 1), Vector2(70, 18))
	var pl := UIKit.label("%d points to spend" % pts if pts > 0 else sw, "Warn" if pts > 0 else "Green"); pl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT; pl.mouse_filter = Control.MOUSE_FILTER_STOP; win.put(pl, Vector2(140, y), Vector2(144, 16))
	pl.tooltip_text = "You get %d points each level." % int(DB.STAT_POINTS) if pts > 0 else "Wearing four pieces of the same grade or better gives +%d health and +%d%% attack per grade.\nWearing all four pieces of a zone set gives +10 health, +3%% attack and +2%% critical chance." % [int(G.SET_HP), int(G.SET_ATK)]
	y += 18.0
	for s in DB.STATS:
		var row := UIKit.hbox(5); row.tooltip_text = String(DB.STAT_WORDS[s]) + ("\nYour class adds one point to this every level." if cl != "" and String(DB.CLASSES[cl].grow) == s else ""); row.mouse_filter = Control.MOUSE_FILTER_STOP; win.put(row, Vector2(24, y), Vector2(264, 19)); y += 19.0
		row.add_child(UIKit.icon_rect(String(DB.STAT_ICON[s])))
		var nl := UIKit.label(String(DB.STAT_NAME[s])); nl.custom_minimum_size.x = 50; nl.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(nl)
		var vl := UIKit.label(str(G.stat_total(s)), "Strong"); vl.add_theme_font_size_override("font_size", 16); vl.custom_minimum_size.x = 24; vl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT; row.add_child(vl)
		var gives: Array = []
		for k in DB.STAT_GIVE[s]: gives.append(String(DB.STAT_SHORT[k]) % int(round(float(DB.STAT_GIVE[s][k]) * G.stat_total(s))))
		var gl := UIKit.label(", ".join(gives), "Soft"); gl.size_flags_horizontal = Control.SIZE_EXPAND_FILL; gl.clip_text = true; row.add_child(gl)
		var plus := UIKit.button("+", func(): Sfx.play("confirm" if G.stat_add(String(s)) else "error", 0.6), "GoldButton" if pts > 0 else "Small"); plus.custom_minimum_size = Vector2(22, 18); plus.size_flags_vertical = Control.SIZE_SHRINK_CENTER; plus.disabled = pts <= 0; plus.name = "Plus_" + String(s); plus.visible = true
		plus.tooltip_text = "Put a point into %s" % String(DB.STAT_NAME[s]) if pts > 0 else "No points to spend. You get %d each level." % int(DB.STAT_POINTS); row.add_child(plus)
	y += 4.0; var i := 0
	for kvp in [["Damage", str(int(round(G.weapon_damage()))), "How much damage one hit does before criticals."], ["Health", str(int(G.max_hp())), "How much damage you can take."], ["Mana", str(int(G.max_mana())), "Used for abilities."], ["Critical", "%d%%" % int(round(float(G.bonus.crit))), "The chance that a hit does extra damage."], ["Speed", "+%d%%" % int(round(float(G.bonus.speed))), "How much faster you move."], ["Guard", "%d%%" % int(round(float(G.bonus.def))), "How much less damage you take."]]:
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
		var n := UIKit.label(String(it.name), "Title"); n.clip_text = true; win.put(n, Vector2(26, 213), Vector2(212, 20)); win.put(UIKit.label("%s%s" % [String(it.sub), ("  ·  %s" % String(DB.BIOME[String(it.zone)].name)) if String(it.zone) != "" else ""], "Soft"), Vector2(26, 231), Vector2(258, 15))
		var y := 248.0; var i := 0; var rows: Array = []
		if float(it.dmg) > 0.0: rows.append(["Damage", str(int(round(float(it.dmg))))])
		for k in it.stats: rows.append([String(GearUI.STAT_LABEL.get(k, k)), str(int(round(float(it.stats[k]))))])
		for r in rows: win.put(UIKit.kv(String(r[0]), String(r[1]), "Strong"), Vector2(26 + (i % 2) * 134, y + (i / 2) * 16), Vector2(122, 15)); i += 1
		y += ceilf(rows.size() / 2.0) * 16.0 + 2.0
		if String(it.proc) != "": win.put(UIKit.label(String(it.proc).substr(0, 1).to_upper() + String(it.proc).substr(1) + ".", "Green", true), Vector2(26, y), Vector2(258, 30)); y += 15.0
		var pv := UIKit.vbox(0); GearUI.powers(pv, String(it.id), 12); win.put(UIKit.scroll(pv, Vector2(260, maxf(20.0, 320.0 - y))), Vector2(26, y), Vector2(260, maxf(20.0, 320.0 - y)))
	var gb := UIKit.button("Open your Bag", func(): win.bag_view = "bag"; win.go("Bag"), "GoldButton" if it.is_empty() else ""); gb.name = "ToBag"; gb.tooltip_text = "Weapons and armor are equipped from your Bag."; win.put(gb, Vector2(24, 324), Vector2(104, 20))
	if not it.is_empty() and sl != "weapon":
		var ob := UIKit.button("Take off", func(): G.unequip(sl); Sfx.play("ui_click"), ""); ob.name = "TakeOff"; ob.disabled = G.gear_free() <= 0; ob.tooltip_text = "Your bag is full" if ob.disabled else "Moves it to your bag"; win.put(ob, Vector2(132, 324), Vector2(72, 20))

# ------------------------------------------------------------------ skills
static func _pips(r: int, up := false) -> Control:
	var pips := Control.new(); pips.custom_minimum_size = Vector2(26, 7); pips.mouse_filter = Control.MOUSE_FILTER_IGNORE
	pips.draw.connect(func():
		for i in 3:
			var o := Vector2(0, (2 - i) * 9) if up else Vector2(i * 9, 0)
			pips.draw_rect(Rect2(o, Vector2(8, 7)), UIKit.NIGHT); pips.draw_rect(Rect2(o + Vector2(1, 1), Vector2(6, 5)), UIKit.GOLD if i < r else Color("d1c5ad")); pips.draw_rect(Rect2(o + Vector2(1, 1), Vector2(6, 1)), UIKit.BRASS_HI if i < r else UIKit.PAPER_HI))
	return pips

static func _skills(win, st: Control) -> void:
	## Everything your class can learn: its abilities, its passives, and the Survival skills every class shares. Click one to read it below.
	if not G.class_school(String(DB.SKILLS[win.skill_sel].school)) and G.skill_rank(win.skill_sel) == 0: win.skill_sel = String(DB.SKILL_ORDER[DB.CLASSES[G.hero_class()].school][0])
	var mine: String = String(DB.CLASSES[G.hero_class()].school) if DB.CLASSES.has(G.hero_class()) else String(DB.SKILLS[win.skill_sel].school)
	var rc := G.respec_cost(); var rb := UIKit.button("Reset skills: %s gold" % Coin.s(rc), func(): Sfx.play("ui_open") if G.respec() else Sfx.play("error"), "Small"); rb.disabled = G.state.player.get("skills", {}).is_empty() or G.funds() < Coin.q(rc); rb.tooltip_text = "Gives back every point."; win.put(rb, Vector2(512, 38), Vector2(108, 18))
	var y := 60.0
	for si in 3:
		var ids: Array = (DB.SKILL_ORDER[mine if si < 2 else DB.SHARED_SCHOOL] as Array).filter(func(id): return si == 2 or bool(DB.SKILLS[id].active) == (si == 0))
		var sec := UIKit.section(["Abilities", "Passives", "Survival"][si]); sec.get_child(1).uppercase = false; win.put(sec, Vector2(330, y), Vector2(290, 14)); y += 15.0
		var tw: float = minf(71.0, floorf((292.0 - 2.0 * (ids.size() - 1)) / ids.size()))
		for i in ids.size(): _tile(win, String(ids[i]), Vector2(330 + i * (tw + 2.0), y), tw)
		y += 53.0
	_reading(win, String(win.skill_sel))

static func _fit(l: Label, w: float) -> void:
	## A name in the largest letters that fit its place.
	l.clip_text = true; l.add_theme_font_size_override("font_size", CardView.fit(l.get_theme_font("font"), l.text, w, [13, 12, 11, 10, 9]))
static func _tile(win, id: String, at: Vector2, w := 71.0) -> void:
	var d: Dictionary = DB.SKILLS[id]; var r := G.skill_rank(id); var on: bool = id == win.skill_sel
	var bt := Button.new(); bt.name = "Skill_" + id; bt.focus_mode = Control.FOCUS_NONE; bt.toggle_mode = true; bt.button_pressed = on; bt.theme_type_variation = "Slot"; bt.pressed.connect(func(): Sfx.play("ui_click", 0.7); win.skill_sel = id; win.rebuild()); UIKit.juice(bt); win.put(bt, at, Vector2(w, 47)); var slim := w < 66.0
	var ic := SkillIcon.new().setup(id, 28); ic.dim = r == 0; ic.mouse_filter = Control.MOUSE_FILTER_IGNORE; bt.add_child(ic); ic.position = Vector2(3, 4); ic.size = Vector2(28, 28)
	var key_i: int = G.skill_bar().find(id)
	if key_i >= 0 and r > 0: ic.key = str(key_i + 1)
	var pp := _pips(r, slim); pp.position = Vector2(34 if slim else 37, 5 if slim else 8); bt.add_child(pp)
	if r == 0 and slim and G.can_learn(id) == "": var dt := TextureRect.new(); dt.texture = UIKit.kit("dot"); dt.mouse_filter = Control.MOUSE_FILTER_IGNORE; bt.add_child(dt); dt.position = Vector2(-3, -3)      # no room for the word: a round of wax
	elif r == 0:
		var ready: bool = G.can_learn(id) == ""; var lk := UIKit.label("Learn" if ready else ("Level %d" % int(d.lvl) if int(G.state.player.level) < int(d.lvl) else ""), "Warn" if ready else "Caption"); lk.add_theme_font_size_override("font_size", 11); lk.mouse_filter = Control.MOUSE_FILTER_IGNORE; bt.add_child(lk); lk.position = Vector2(0, 18) if slim else Vector2(37, 17); lk.size = Vector2(w, 13) if slim else Vector2(w - 38.0, 13)
		if slim: lk.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; lk.theme_type_variation = "LightStrong"; lk.add_theme_constant_override("outline_size", 4); lk.add_theme_color_override("font_outline_color", UIKit.NIGHT)
	var nm := UIKit.label(String(d.name), "Strong" if r > 0 else "Soft"); nm.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; nm.mouse_filter = Control.MOUSE_FILTER_IGNORE; bt.add_child(nm); _fit(nm, w - 5.0); nm.position = Vector2(1, 31); nm.size = Vector2(w - 2.0, 14)

static func _reading(win, id: String) -> void:
	## The skill you clicked: what it does, its key, and the point that ranks it up.
	var sd: Dictionary = DB.SKILLS[id]; var sr := G.skill_rank(id)
	var pc := PanelContainer.new(); pc.theme_type_variation = "Card"; win.put(pc, Vector2(328, 268), Vector2(294, 77))
	var n := UIKit.label(String(sd.name), "Strong"); n.add_theme_font_size_override("font_size", 15); win.put(n, Vector2(335, 270), Vector2(110, 17))
	var facts := "Rank %d of 3" % sr
	if sd.active: facts += "   %d mana, %s s" % [int(sd.mana), str(sd.cd)]
	var fl := UIKit.label(facts, "Soft"); fl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT; fl.tooltip_text = "Mana cost, and the cooldown in seconds."; win.put(fl, Vector2(446, 271), Vector2(170, 15))
	var now_v := str(sd.v[max(0, sr - 1)]); var nxt_v := str(sd.v[min(2, sr)])
	var dl := UIKit.label(String(sd.desc) % (now_v if sr > 0 else nxt_v) + ("" if sr == 0 or sr >= 3 else " Next rank: %s." % nxt_v), "", true); dl.add_theme_constant_override("line_spacing", -3); win.put(dl, Vector2(335, 287), Vector2(282, 32))
	if sd.active and sr > 0:
		var kl := UIKit.label("Key", "Soft"); win.put(kl, Vector2(335, 326), Vector2(22, 15))
		for i in G.BAR:
			var kb := UIKit.button(str(i + 1), func(): G.bind_skill(id, i); Sfx.play("ui_click"), "Pill"); kb.toggle_mode = true; kb.set_pressed_no_signal(String(G.skill_bar()[i]) == id); kb.tooltip_text = "Assign to key %d." % (i + 1); win.put(kb, Vector2(358 + i * 23, 325), Vector2(21, 17))
	var why := G.can_learn(id)
	var lb := UIKit.button("Learn" if sr == 0 else ("Rank up" if sr < 3 else "Maxed out"), func(): Sfx.play("reward", 0.6) if G.learn(id) else Sfx.play("error"), "GoldButton"); lb.disabled = why != ""; lb.tooltip_text = why if why != "" else "Costs one skill point."; win.put(lb, Vector2(546, 324), Vector2(72, 19))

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
