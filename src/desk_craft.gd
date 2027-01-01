class_name DeskCraft
## 1.18.0: the Crafting Table. The kinds hang on the board at the left, the six grades of the one you pick along the rail, and the grade you pick lies on the bench:
## what it does beside what you have, how it fights, what it takes, and the one button there is for it.
const RAIL := Vector2(133, 29)     # the first place on the rail
const SHORT := {"Sword and Shield": "Sword", "Twin Daggers": "Daggers", "Throwing Axes": "Axes", "Hand Cannon": "Cannon", "Wand and Tome": "Wand"}
static var picked := {}            # the grade looked at, by kind ("sword", "body", "tools"); without one, the next there is to make
static var abil_on := {}           # 2.2.0: the ability picked for each piece of armor ("head": "cry"); without one, the first that goes with your stats
static func kinds() -> Array:
	## The nine kinds of weapon, those of the stat you have most of first.
	var l: Array = DB.WEAPON_ORDER.duplicate(); var n := func(k) -> int: return G.stat_total(String(DB.WEAPON_STAT[k])) * 100 - DB.WEAPON_ORDER.find(k)
	l.sort_custom(func(a, b): return int(n.call(a)) > int(n.call(b))); return l

static func page(win) -> void:
	var st := Desk.page(win, "craft"); var tabs := UIKit.hbox(3); Desk.put(st, tabs, Vector2(8, 3), Vector2(593, 20)); var tab := String(BuildingWindow.craft_tab)
	for t in [["weapons", "Weapons"], ["armor", "Armor"], ["tools", "Tools"]]:
		var tb := UIKit.button(String(t[1]), func(): BuildingWindow.craft_tab = String(t[0]); win.rebuild(), "Pill"); tb.toggle_mode = true; tb.set_pressed_no_signal(tab == String(t[0])); tabs.add_child(tb)
	tabs.add_child(UIKit.spacer()); var nl := UIKit.label("Good work saves materials", "Dim"); nl.tooltip_text = "Good work returns %d%% of the materials. Great work returns %d%%." % [int(DB.CRAFT_BACK[1] * 100), int(DB.CRAFT_BACK[2] * 100)]; nl.mouse_filter = Control.MOUSE_FILTER_STOP; tabs.add_child(nl)
	match tab:
		"armor": _armor(win, st)
		"tools": _tools(win, st)
		_: _weapons(win, st)

static func _kind(win, st: Control, i: int, pic: Texture2D, name: String, note: String, on: bool, dim: bool, cb: Callable, tip: String) -> void:
	## One kind on the board at the left.
	Desk.hot(st, Vector2(9, 32 + i * 26), Vector2(111, 25), func(b):
		if on or b.is_hovered(): b.draw_style_box(UIKit.paper_box(Color("fddcb0") if on else UIKit.PAPER_HI, UIKit.LINE, 0, 0, UIKit.BRASS if on else Color(0, 0, 0, 0)), Rect2(0, 0, 111, 24))
		var ink: Color = UIKit.INK if on or b.is_hovered() else UIKit.CREAM
		if pic != null: b.draw_texture(pic, Vector2(4, 0), Color(1, 1, 1, 0.5 if dim else 1.0))
		Desk.draw_words(b, name, Vector2(32, 4 if note == "" else -1), 78.0, 15, Color(ink.r, ink.g, ink.b, 0.6 if dim and not on else 1.0), HORIZONTAL_ALIGNMENT_LEFT, on)
		if note != "": Desk.draw_words(b, note, Vector2(32, 11), 78.0, 12, Color(ink.r, ink.g, ink.b, 0.65)), cb, tip)
static func _rail(win, st: Control, key: String, n: int, sel: int, each: Callable) -> void:
	## The grades side by side. each(g) gives {pic, word, have, on, shut, tip}: its picture, its metal, whether you have it, whether it is in use, and whether something keeps you from it.
	var w := roundf(468.0 / n)
	for g in range(1, n + 1):
		var q: Dictionary = each.call(g)
		Desk.hot(st, RAIL + Vector2((g - 1) * w, 0), Vector2(w - 3, 71), func(b):
			var on: bool = g == sel; var c := roundf((w - 3.0) / 2.0)
			if on or b.is_hovered(): b.draw_style_box(UIKit.paper_box(Color("fddcb0") if on else Color("f3e8cc"), UIKit.LINE, 0, 0, UIKit.BRASS if on else Color(0, 0, 0, 0)), Rect2(0, 0, w - 3, 71))
			b.draw_texture_rect(q.pic, Rect2(c - 24, 3, 48, 48), false, Color(1, 1, 1, 1.0) if q.have or not q.shut else (Color(0.35, 0.3, 0.32, 0.75) if on or b.is_hovered() else Color(0.06, 0.04, 0.06, 0.62)))
			if q.have: b.draw_texture(DB.icon("check"), Vector2(w - 21, 2))
			elif q.shut: b.draw_texture(DB.icon("lock"), Vector2(w - 21, 2))
			Desk.draw_words(b, "In use" if q.on else String(q.word), Vector2(2, 53), w - 7.0, 14, UIKit.INK if on or b.is_hovered() else (Color("93ea9b") if q.on else UIKit.CREAM), HORIZONTAL_ALIGNMENT_CENTER, on or q.on), func(): picked[key] = g; win.rebuild(), String(q.tip))
static func _card(st: Control, name: String, g: int) -> Control:
	var s := Desk.sheet(st, "note", Vector2(130, 110), Vector2(471, 163)); var l := Desk.words(s, name, Vector2(14, 7), 216, "Title", 19); l.add_theme_color_override("font_color", (DB.GEAR_COL[clampi(g, 1, 6)] as Color).darkened(0.55)); Desk.rule(s, Vector2(14, 131), 443); var v := ColorRect.new(); v.color = UIKit.LINE; v.mouse_filter = Control.MOUSE_FILTER_IGNORE; Desk.put(s, v, Vector2(238, 12), Vector2(1, 112)); return s
static func _more(s: Control, lines: Array) -> void:
	## The right half of the card: [[words, look], ...], each wrapped, one under another.
	var y := 9.0
	for q in lines: Desk.text(s, String(q[0]), Vector2(250, y), 208, String(q[1]), 14 if String(q[1]) != "Strong" else 15); y += Desk.tall(String(q[0]), 208, String(q[1]), 14 if String(q[1]) != "Strong" else 15) + 2.0
static func _steps(s: Control, y: float, what: String, vals: Array, sel: int, own: int) -> void:
	## The same figure for every grade side by side, to see what is worth saving for: the one picked in brass, the best you have in green.
	if y > 72.0: return                                                 # no room under a long list of what it does
	var most := 1.0; var n := vals.size(); var w := floorf(216.0 / n)
	for v in vals: most = maxf(most, float(v))
	Desk.words(s, "%s, grade by grade" % what, Vector2(14, 70), 216, "Caption", 12)
	Desk.paint(s, Vector2(14, 83), Vector2(216, 45), func(ci):
		ci.draw_rect(Rect2(0, 44, 216, 1), UIKit.LINE)
		for k in n:
			var h := maxf(2.0, roundf(29.0 * float(vals[k]) / most)); var x := k * w + 3.0; var c: Color = UIKit.BRASS if k + 1 == sel else (Color("4f9b57") if k + 1 == own else Color("d3bd8d"))
			ci.draw_rect(Rect2(x, 44 - h, w - 6, h), c); ci.draw_rect(Rect2(x, 44 - h, w - 6, 1), c.lightened(0.3)); ci.draw_rect(Rect2(x + w - 7, 44 - h, 1, h), c.darkened(0.2))
			Desk.draw_words(ci, str(int(round(float(vals[k])))), Vector2(k * w, 44 - h - 15), w, 13, UIKit.INK if k + 1 == sel or k + 1 == own else UIKit.INK_SOFT, HORIZONTAL_ALIGNMENT_CENTER, k + 1 == sel))
static func _foot(s: Control, cost: Dictionary, own: bool, words := "") -> void:
	## Under the line: what it takes, or a word in place of it.
	if words != "": Desk.words(s, words, Vector2(14, 138), 330, "Soft", 14); return
	var r := UIKit.cost_row(cost, own); Desk.put(s, r, Vector2(14, 137))
static func _plans(s: Control, p: String) -> void:
	## Whose plans it waits for, in place of the button.
	var who := String(BossBook.ALL[Plans.from(p)].name); var c := Control.new(); c.mouse_filter = Control.MOUSE_FILTER_STOP; c.tooltip_text = Plans.lock(p); Desk.put(s, c, Vector2(262, 134), Vector2(196, 22)); var w := minf(172.0, Desk.wide("Needs plans from %s" % who, "", 14)); Desk.icon(c, "lock", Vector2(196 - w - 20, 3)); Desk.words(c, "Needs plans from %s" % who, Vector2(196 - w, 4), 172, "Soft", 14)

# ------------------------------------------------------------------ weapons
static func _weapons(win, st: Control) -> void:
	if win.forge_kind == "" or not DB.WEAPONS.has(win.forge_kind): win.forge_kind = String(G.state.player.weapon)
	var w := String(win.forge_kind); var wd: Dictionary = DB.WEAPONS[w]; var best := G.wbest(w); var kinds: Array = kinds()
	for i in kinds.size():
		var k := String(kinds[i]); var kd: Dictionary = DB.WEAPONS[k]; var b := G.wbest(k)
		_kind(win, st, i, GearUI.icon_tex("%s_%d" % [k, maxi(1, b)]), String(SHORT.get(String(kd.name), String(kd.name))), "", k == w, b == 0, func(): win.forge_kind = k; win.rebuild(), "%s\n%s\n%s" % [String(kd.desc), String(Arsenal.style("", k).right), String(kd.heavy)] + ("" if b > 0 else "\nYou do not own one.") + "\nIts stat is %s." % String(DB.STAT_NAME[DB.WEAPON_STAT[k]]))
	var g: int = picked.get(w, clampi(best + 1, 1, 6)); var hand: bool = String(G.state.player.weapon) == w
	_rail(win, st, w, 6, g, func(q): return {"pic": GearUI.icon_tex("%s_%d" % [w, q]), "word": "Militia" if q == 1 else String(DB.GEAR_TIER[q]), "have": G.owns_w(w, q), "on": hand and G.wgrade(w) == q and G.zw_hand() == "", "shut": not G.owns_w(w, q) and Plans.lock("gear:%d" % q) != "", "tip": String(DB.weapon(w, q).name) + ("\nNeeds %s" % Abil.need_words("%s_%d" % [w, q]) if Abil.need_words("%s_%d" % [w, q]) != "" else "")})
	var it := DB.weapon(w, g); var s := _card(st, String(it.name), g); var own := G.owns_w(w, g); var dmg := int(round(float(it.dmg))); Desk.words(s, "Damage %d" % dmg, Vector2(14, 31), 90, "Strong", 16); var y := 52.0
	if best > 0 and not own: var d := dmg - int(round(float(DB.weapon(w, best).dmg))); Desk.words(s, "%d %s than yours" % [absi(d), "more" if d >= 0 else "less"], Vector2(104, 33), 126, "Green" if d > 0 else "Soft", 14)
	if not (it.stats as Dictionary).is_empty(): var sl := DB.stat_line(it.stats); Desk.text(s, sl, Vector2(14, y), 216, "", 14, 2); y += Desk.tall(sl, 216, "", 14) + 2.0
	for mv in Knacks.MOVES.get(w, []): if int(mv[0]) == g: var t := "New move, %s: %s" % [String(mv[1]), String(mv[2])]; Desk.text(s, t, Vector2(14, y), 216, "Green", 14, 4); y += Desk.tall(t, 216, "Green", 14) + 2.0
	var sty := Arsenal.style("", w); _more(s, [["How it fights", "Strong"], [String(wd.desc), ""], ["%s (%s)" % [String(sty.right), String(sty.right_cost)], ""], [String(wd.heavy), ""]]); var why := G.forge_why(w, g); var nd := Abil.need_words("%s_%d" % [w, g]); var lacks := G.equip_why("%s_%d" % [w, g])
	_steps(s, y, "Damage", range(1, 7).map(func(q): return DB.weapon(w, q).dmg), g, best)
	if own:
		if hand and G.wgrade(w) == g and G.zw_hand() == "": _foot(s, {}, true, "This is the one in your hand."); Desk.words(s, "Equipped", Vector2(368, 137), 90, "Green", 15, HORIZONTAL_ALIGNMENT_RIGHT)
		else: _foot(s, {}, true, "You own this one."); Desk.key(s, "Equip", func(): G.take_up(w, g); win.hud.world.player.refresh_weapon(); Sfx.play("ui_open", 0.6), Vector2(-13, 135), Vector2(84, 21), "GoldButton", lacks)
		if lacks != "": Desk.words(s, "Needs %s" % nd, Vector2(200, 138), 160, "Warn", 14, HORIZONTAL_ALIGNMENT_RIGHT)
		return
	if g == 1: _foot(s, {}, true, "Sold at Hammer & Tongs, on the square."); return      # the plain first grade is sold; the rest are forged, each from its own materials
	_foot(s, it.cost, true)
	if Plans.lock("gear:%d" % g) != "": _plans(s, "gear:%d" % g); return
	if nd != "": Desk.words(s, "Needs %s" % nd, Vector2(212, 137), 150, "Warn" if lacks != "" else "Soft", 14, HORIZONTAL_ALIGNMENT_RIGHT)
	Desk.key(s, "Forge", func(): win._make_weapon(w, g), Vector2(-13, 135), Vector2(84, 21), "GoldButton", why, "You forge it yourself at your table.")

# ------------------------------------------------------------------ armor
static func _mine(slot: String, g: int) -> Array:
	## The pieces of this place and grade you have, whatever is on them.
	return (G.state.player.get("gear", []) as Array).filter(func(id): return DB.bare(String(id)) == "%s_%d" % [slot, g])
static func _ability(slot: String, t: int) -> String:
	## The ability looked at: the one picked, else the one you wear there, else the first of the stat you have most of.
	var l: Array = Abil.SLOTS[slot]; var a := String(abil_on.get(slot, ""))
	if l.has(a): return a
	a = Abil.of(G.worn(slot)); if a != "": return a
	var best := String(l[0]); var most := -1                            # (Vitality is everybody's: it says nothing of how you fight)
	for q in l: var n := G.stat_total(String(DB.SKILLS[q].stat)) if String(DB.SKILLS[q].stat) != "vigor" else 0; if n > most: most = n; best = String(q)
	return best
static func _armor(win, st: Control) -> void:
	## 2.2.0: the place, the grade along the rail, and on the card the ability to put on it ("Crafting a piece of armor will let you decide what spell or ability goes onto it"). The ability decides the
	## rest: what the piece is good at, and the stat it asks for.
	var slot := String(win.gear_slot)
	for i in DB.GEAR_SLOTS.size():
		var sl := String(DB.GEAR_SLOTS[i]); var on0 := G.worn(sl); var a0 := Abil.of(on0)
		_kind(win, st, i, GearUI.icon_tex(on0 if on0 != "" else "%s_1" % sl), String(DB.GEAR_SLOT_NAME[sl]), "", sl == slot, on0 == "", func(): win.gear_slot = sl; win.rebuild(), "Wearing: %s" % ((String(DB.gear(on0).name) + (", %s" % String(DB.SKILLS[a0].name) if a0 != "" else "")) if on0 != "" else "nothing"))
	var best := 0; var cur := G.worn(slot)
	for q in range(1, 7): if not _mine(slot, q).is_empty(): best = q
	var t: int = picked.get(slot, clampi(best + 1, 1, 6)); var doll := GearUI.Doll.new(); Desk.put(st, doll, Vector2(28, 172), Vector2(72, 92)); doll.dress({slot: t})      # you, with the piece on
	var a := _ability(slot, t); var id := Abil.put("%s_%d" % [slot, t], a); var g := DB.gear(id)
	_rail(win, st, slot, 6, t, func(q): return {"pic": GearUI.icon_tex("%s_%d" % [slot, q]), "word": String(DB.GEAR_TIER[q]), "have": not _mine(slot, q).is_empty(), "on": cur != "" and DB.gear_no(cur) == q, "shut": _mine(slot, q).is_empty() and Plans.lock("gear:%d" % q) != "", "tip": "%s, level %d" % [String(DB.gear("%s_%d" % [slot, q]).name), int(DB.GEAR_LEVEL[q])]})
	var s := _card(st, String(g.name), t); var owned := G.has_gear(id); var on: bool = cur == id; var sl2 := DB.stat_line(g.stats); Desk.text(s, sl2, Vector2(14, 31), 216, "Strong", 15, 2); var y := 33.0 + Desk.tall(sl2, 216, "Strong", 15)
	if cur != "" and not on: Desk.words(s, "Yours: %s" % DB.stat_line(DB.gear(cur).stats), Vector2(14, y), 216, "Soft", 13); y += 15.0
	for q in Knacks.about(String(g.id)):                               # what four of a grade do, or this charm
		var n := ["head", "body", "hands", "feet"].filter(func(k): return G.worn(String(k)) != "" and G.gear_grade(G.worn(String(k))) >= t).size(); Desk.words(s, ("Four %s pieces: %s (you wear %d)" % [String(DB.GEAR_TIER[t]), String(q[0]), n]) if slot != "charm" else String(q[0]), Vector2(14, y + 3), 216, "Strong", 13)
		Desk.text(s, String(q[1]) + (" +%d health and +%d%% attack." % [int(G.SET_HP) * t, int(G.SET_ATK) * t] if slot != "charm" else ""), Vector2(14, y + 18), 216, "Green" if q[2] else "", 13, 3)
	# the abilities this piece can have, and the one picked
	var l: Array = Abil.SLOTS[slot]; var x := 250.0; Desk.words(s, "Pick its ability", Vector2(250, 6), 140, "Soft", 13)
	for q in l:
		var k := String(q); var sk := SkillIcon.new().setup(k, 30); sk.chosen = k == a; sk.mouse_filter = Control.MOUSE_FILTER_IGNORE; sk.dim = G.equip_why(Abil.put("%s_%d" % [slot, t], k)) != "" and k != a; Desk.put(s, sk, Vector2(x, 21), Vector2(30, 30))
		var b := Desk.hot(s, Vector2(x, 21), Vector2(30, 30), func(ci): if ci.is_hovered() and k != a: ci.draw_rect(Rect2(0, 0, 30, 30), Color(1, 0.9, 0.6, 0.22)), func(): abil_on[slot] = k; Sfx.play("ui_click", 0.6); win.rebuild(), "%s: %s" % [String(DB.SKILLS[k].name), Abil.words(k, int(g.level))]); b.name = "Abil_" + k
		if G.has_gear(Abil.put("%s_%d" % [slot, t], k)): Desk.icon(s, "check", Vector2(x + 18, 15), "You have one with %s." % String(DB.SKILLS[k].name))
		x += 35.0
	var nm := Desk.words(s, String(DB.SKILLS[a].name), Vector2(250, 54), 130, "Strong", 15); var nw := Desk.wide(nm.text, "Strong", 15); Desk.words(s, "Level %d" % int(g.level), Vector2(250 + nw + 7, 56), 60, "Brass", 13); Desk.words(s, Abil.cost_words(a), Vector2(358, 56), 100, "Soft", 13, HORIZONTAL_ALIGNMENT_RIGHT)
	Desk.text(s, Abil.words(a, int(g.level)), Vector2(250, 71), 208, "", 13, 3); var nd := Abil.need_words(id); var lacks := G.equip_why(id)
	Desk.words(s, "Needs no stat." if nd == "" else ("Needs %s." % nd if lacks == "" else lacks), Vector2(250, 114), 208, "Soft" if lacks == "" else "Warn", 13)
	if on: _foot(s, {}, true, "You are wearing this one."); Desk.key(s, "Unequip", func(): G.unequip(slot); Sfx.play("ui_click"), Vector2(-13, 135), Vector2(84, 21), "Small"); return
	if owned: _foot(s, {}, true, "You own this one."); Desk.key(s, "Wear", func(): G.equip(id); Sfx.play("equip", 0.5), Vector2(-13, 135), Vector2(84, 21), "GoldButton", lacks); return
	_foot(s, g.cost, true)
	if Plans.lock("gear:%d" % t) != "": _plans(s, "gear:%d" % t); return
	Desk.key(s, "Make", func(): win._make_gear(id), Vector2(-13, 135), Vector2(84, 21), "GoldButton", "" if G.can_pay(g.cost, true) else (G.rare_hint(g.cost) if G.rare_hint(g.cost) != "" else "You do not have everything it needs."), "You make it yourself, and put it on if you can use it.")

# ------------------------------------------------------------------ the axe and pick
static func _tools(win, st: Control) -> void:
	## The axe and pick: what you carry, and the next grade, made here from metal and wood.
	var tg := G.tool_grade(); var n: int = DB.TOOLS.size(); var lamp: bool = int(picked.get("lamp", 0)) == 1
	_kind(win, st, 0, Desk.tex("tool%d" % tg), "Axe and pick", "", not lamp, false, func(): picked["lamp"] = 0; win.rebuild(), "You carry %s." % String(DB.TOOLS[tg].name).to_lower())
	_kind(win, st, 1, Desk.tex("lantern%d" % G.lantern()), "Lantern", "", lamp, false, func(): picked["lamp"] = 1; win.rebuild(), "You carry %s." % DB.an(String(DB.LANTERNS[G.lantern()].name).to_lower()))
	if lamp: _lantern(win, st); return
	var doll := GearUI.Doll.new(); Desk.put(st, doll, Vector2(28, 176), Vector2(72, 92)); doll.dress(); var y := 92.0
	Desk.words(st, "Digging speed", Vector2(12, y), 104, "Dim", 13); Desk.words(st, "%d%%" % int(DB.DIG_SPEED[tg]), Vector2(12, y + 14), 104, "LightStrong", 16); Desk.words(st, "Stone breaks in", Vector2(12, y + 36), 104, "Dim", 13); Desk.words(st, DB.n([5, 3, 2, 2, 1][tg], "blow"), Vector2(12, y + 50), 104, "LightStrong", 15)
	var g: int = clampi(int(picked.get("tools", mini(tg + 2, n))) - 1, 0, n - 1)
	_rail(win, st, "tools", n, g + 1, func(q): return {"pic": Desk.tex("tool%d" % (q - 1)), "word": String(DB.TOOLS[q - 1].name).get_slice(" ", 0), "have": q - 1 <= tg, "on": q - 1 == tg, "shut": q - 1 > tg and Plans.lock("tools:%d" % (q - 1)) != "", "tip": String(DB.TOOLS[q - 1].name)})
	var s := _card(st, String(DB.TOOLS[g].name), g + 2); Desk.words(s, "%d%% speed" % int(DB.DIG_SPEED[g]), Vector2(14, 32), 90, "Strong", 16)
	if g > tg: Desk.words(s, "%.1f times as fast as now" % (float(DB.DIG_SPEED[g]) / float(DB.DIG_SPEED[tg])), Vector2(96, 34), 134, "Green", 14)
	Desk.text(s, ["The ones your grandmother left you.", "They break the slate of the first three layers.", "They break reef rock, coal shale and night rock.", "They break the hard rock of layers 7 to 9.", "They break everything but bedrock and old walls."][g], Vector2(14, 54), 216, "", 14, 1); _steps(s, 72.0, "Digging speed", DB.DIG_SPEED, g + 1, tg + 1); _more(s, [["What they are for", "Strong"], ["For digging, cutting roots and breaking ore. Better tools dig faster.", ""], ["The farther down, the harder the rock.", ""], ["Hammer & Tongs sells them too.", "Soft"]])
	if g <= tg: _foot(s, {}, true, "You carry these." if g == tg else "You have better ones."); return
	var cost := DB.tool_craft(g); _foot(s, cost, true)
	if Plans.lock("tools:%d" % g) != "": _plans(s, "tools:%d" % g); return
	if g > tg + 1: Desk.words(s, "Make the grade before it first", Vector2(250, 137), 208, "Soft", 14, HORIZONTAL_ALIGNMENT_RIGHT); return
	Desk.key(s, "Make", func(): win._craft_job(String(DB.TOOLS[g].name), cost, "tool", func() -> bool: return G.tool_grade() == tg and G.can_pay(cost, true), func() -> bool: return G.craft_tools(), {"grade": g}), Vector2(-13, 135), Vector2(84, 21), "GoldButton", "" if G.can_pay(cost, true) else (G.rare_hint(cost) if G.rare_hint(cost) != "" else "You do not have everything it needs."), "You dig faster, and everything takes fewer hits.")
static func _lantern(win, st: Control) -> void:
	## The lantern: how far it lights the dark under the shop, and the next one, made here with something that glows in the rock.
	var have := G.lantern(); var n: int = DB.LANTERNS.size(); var g: int = clampi(int(picked.get("lantern", mini(have + 2, n))) - 1, 0, n - 1); var far := DB.LANTERNS.map(func(q): return int(round(float(q.reach) * 100.0)))
	var doll := GearUI.Doll.new(); Desk.put(st, doll, Vector2(28, 176), Vector2(72, 92)); doll.dress(); Desk.words(st, "Light", Vector2(12, 92), 104, "Dim", 13); Desk.words(st, "%d%%" % far[have], Vector2(12, 106), 104, "LightStrong", 16)
	_rail(win, st, "lantern", n, g + 1, func(q): return {"pic": Desk.tex("lantern%d" % (q - 1)), "word": String(DB.LANTERNS[q - 1].name).get_slice(" ", 0), "have": q - 1 <= have, "on": q - 1 == have, "shut": false, "tip": String(DB.LANTERNS[q - 1].name)})
	var s := _card(st, String(DB.LANTERNS[g].name), g + 2); Desk.words(s, "%d%% light" % far[g], Vector2(14, 32), 90, "Strong", 16)
	if g > have: Desk.words(s, "%d%% farther than now" % int(round(100.0 * far[g] / far[have] - 100.0)), Vector2(96, 34), 134, "Green", 14)
	Desk.text(s, ["The one your grandmother left you.", "Gilt leaf inside throws the light back out.", "Prism glass spreads the light to all sides.", "Moonsilver glows by itself.", "Starglass. There is a small star in it."][g], Vector2(14, 54), 216, "", 14, 1); _steps(s, 72.0, "Light", far, g + 1, have + 1)
	_more(s, [["What it is for", "Strong"], ["You see more of a cavern before you walk into it, and what lives there.", ""], ["Nothing to refill. It is always lit.", "Soft"]])
	if g <= have: _foot(s, {}, true, "You carry this one." if g == have else "You have a better one."); return
	var cost: Dictionary = DB.LANTERNS[g].cost; _foot(s, cost, true)
	if g > have + 1: Desk.words(s, "Make the one before it first", Vector2(250, 137), 208, "Soft", 14, HORIZONTAL_ALIGNMENT_RIGHT); return
	Desk.key(s, "Make", func(): if G.craft_lantern(): picked.erase("lantern"); Sfx.play("reward", 0.8); G.toast.emit("You made a %s." % String(DB.LANTERNS[G.lantern()].name).to_lower(), "lantern_%d" % G.lantern()); win.rebuild(), Vector2(-13, 135), Vector2(84, 21), "GoldButton", "" if G.can_pay(cost, true) else (G.rare_hint(cost) if G.rare_hint(cost) != "" else "You do not have everything it needs."), "You see farther underground.")
