class_name DeskGear
## 1.29.0: the outfitter and the smith. The player found that the outfitter's tabs did nothing (what they changed lay below the end of the page) and could not tell what the
## page was about. So: five rows, one for each part of the body: what you wear there, what is for sale for it today, how much better or worse it is, and the price.
## Point at a row and your hero tries it on in the mirror. Nothing scrolls. The smith's three kinds of business are three pages, on tabs at the head of the sheet.

const GOOD := Color("2f6b2c")
const BAD := Color("9c1f2b")
const ROW := 41.0

static func outfitter(win, st: Control) -> void:
	var s := Desk.sheet(st, "note", Vector2(200, 5), Vector2(401, 290)); var m := Desk.sheet(st, "note", Vector2(8, 207), Vector2(178, 89)); var mirror := _mirror(m)
	Desk.words(s, "You wear", Vector2(40, 5), 92, "Soft", 13); Desk.words(s, "For sale today", Vector2(156, 5), 150, "Soft", 13); var y := 21.0; var ws: Array = G.wares("outfit")
	for sl in DB.GEAR_SLOTS:
		Desk.rule(s, Vector2(10, y), 381); var on := G.worn(sl); var at := -1
		for i in ws.size(): if String(ws[i].id).begins_with(String(sl) + "_"): at = i; break
		var back := ColorRect.new(); back.color = Color(1.0, 0.86, 0.45, 0.0); back.mouse_filter = Control.MOUSE_FILTER_PASS; Desk.put(s, back, Vector2(10, y + 1), Vector2(381, ROW - 1)); back.name = "row_" + String(sl)
		Desk.pic(s, GearUI.icon_tex(on if on != "" else "%s_1" % sl), Vector2(12, y + 9), Color.WHITE if on != "" else Color(0.35, 0.28, 0.24, 0.28))
		var on_a := Abil.of(on); Desk.words(s, String(DB.GEAR_SLOT_NAME[sl]), Vector2(40, y + 2), 92, "Strong", 14); Desk.words(s, String(DB.gear(on).name) if on != "" else "Nothing", Vector2(40, y + 15), 92, "Soft", 13)
		if on_a != "": Desk.words(s, String(DB.SKILLS[on_a].name), Vector2(40, y + 27), 92, "Brass", 12)
		if at < 0: Desk.words(s, "Nothing better for you today.", Vector2(156, y + 13), 230, "Soft", 13); y += ROW; continue
		var it: Dictionary = ws[at]; var g := DB.gear(String(it.id)); var why := G.ware_why("outfit", at); var mine: bool = bool(it.sold) or G.has_gear(String(it.id))
		Desk.paint(s, Vector2(135, y + 16), Vector2(14, 10), func(ci): for k in 5: ci.draw_rect(Rect2(8 + k - 4, k, 1, 9 - k * 2), Color(UIKit.INK, 0.5)); ci.draw_rect(Rect2(0, 3, 5, 3), Color(UIKit.INK, 0.5)))
		Desk.pic(s, GearUI.icon_tex(String(it.id)), Vector2(156, y + 9), Color.WHITE if not mine else Color(1, 1, 1, 0.45)); Desk.words(s, String(g.name), Vector2(186, y + 2), 138, "Strong", 14).add_theme_color_override("font_color", (DB.GEAR_COL[int(g.tier)] as Color).darkened(0.5))
		var ga := Abil.of(String(it.id)); var nd := Abil.need_words(String(it.id)); var lacks := G.equip_why(String(it.id))
		if ga != "": Desk.words(s, String(DB.SKILLS[ga].name), Vector2(186, y + 15), 138, "Brass", 13); if lacks != "": Desk.words(s, "needs %s" % nd, Vector2(186 + Desk.wide(String(DB.SKILLS[ga].name), "Brass", 13) + 6, y + 15), 100, "Warn", 12)
		_change(s, Vector2(186, y + 27), 138.0, g.stats, DB.gear(on).stats if on != "" else {})
		var b := Desk.key(s, "Yours" if mine else "%s gold" % Coin.s(int(it.price)), func():
			if G.buy_ware("outfit", at): Sfx.play("coin"); Sfx.play("equip", 0.5); G.toast.emit("Bought: %s." % String(g.name), "hammer")
			else: Sfx.play("error"), Vector2(-12, y + 11), Vector2(62, 20), "GoldButton", why, "You put it on right away if you can use it." if lacks == "" else lacks)
		b.name = "buy_" + String(sl); var tip := "%s\n%s%s" % [String(g.name), ("%s, level %d: %s\n" % [String(DB.SKILLS[ga].name), int(g.level), Abil.words(ga, int(g.level))]) if ga != "" else "", DB.stat_line(g.stats)] + ("\nNeeds %s." % nd if nd != "" else "")
		for q in Knacks.about(String(g.id)): tip += "\n" + ("Four of a grade, %s: %s" if sl != "charm" else "%s: %s") % [String(q[0]), String(q[1])]
		back.tooltip_text = tip
		for c in [back, b]:
			(c as Control).mouse_entered.connect(func(): back.color.a = 0.32; mirror.call({sl: int(g.tier)}, String(g.name)))
			(c as Control).mouse_exited.connect(func(): back.color.a = 0.0; mirror.call({}, ""))
		y += ROW
	Desk.rule(s, Vector2(10, y), 381); var x := 12.0
	for q in [["leather", 5, 50], ["cloth", 5, 30]]: _stuff(s, String(q[0]), int(q[1]), int(q[2]), Vector2(x, y + 5)); x += 192.0
	Desk.words(s, "Each piece brings an ability. Four of the same grade bring a power, too.", Vector2(12, y + 32), 377, "Soft", 13)

static func _change(s: Control, at: Vector2, w: float, now: Dictionary, was: Dictionary) -> void:
	## What changes if you put it on: each thing by itself, green if it is more than you have and red if it is less.
	var parts := []; var keys: Array = now.keys(); for k in was: if not keys.has(k): keys.append(k)
	for k in keys:
		var d := int(round(float(now.get(k, 0.0)))) - int(round(float(was.get(k, 0.0))))
		if d != 0: parts.append([_said(String(k), d), GOOD if d > 0 else BAD])
	if parts.is_empty(): parts.append(["The same as yours", Color(UIKit.INK, 0.6)])
	var fs := 13; while fs > 10 and parts.reduce(func(t, p): return t + Desk.wide(String(p[0]), "", fs) + 8.0, -8.0) > w: fs -= 1
	while parts.size() > 1 and parts.reduce(func(t, p): return t + Desk.wide(String(p[0]), "", fs) + 8.0, -8.0) > w: parts.pop_back()      # (the rest is in what you read when you point at the row)
	var x := at.x
	for p in parts: Desk.words(s, String(p[0]), Vector2(x, at.y), 130, "", fs).add_theme_color_override("font_color", p[1]); x += Desk.wide(String(p[0]), "", fs) + 8.0
static func _said(k: String, d: int) -> String:
	var a := ("+%d" % d) if d > 0 else str(d)
	return {"hp": a + " health", "def": a + "% armor", "atk": a + "% attack", "crit": a + "% critical", "speed": a + "% speed", "mana": a + " mana", "regen": a + " mana regen", "mend": a + " healing", "luck": a + "% luck", "essence": a + "% essence", "steal": a + "% life steal", "spell": a + "% abilities"}.get(k, a + " " + k)

static func _stuff(s: Control, id: String, n: int, each: int, at: Vector2) -> void:
	## Something you could make yourself, for gold.
	var cost := {"gold": n * each}; var full: bool = G.count(id) + n > G.item_cap(); Desk.icon(s, id, at + Vector2(0, 2)); Desk.words(s, "%d %s" % [n, Jobs.plural(String(DB.ITEMS[id][0]).to_lower(), n)], at + Vector2(20, 2), 88, "", 14)
	Desk.key(s, "%s gold" % Coin.s(n * each), func():
		if not full and G.pay(cost): G.add(id, n); Sfx.play("coin")
		else: Sfx.play("error"), at + Vector2(112, 1), Vector2(62, 20), "", "Your storage is full of it." if full else ("" if G.can_pay(cost) else "You need %s gold." % Coin.s(n * each)), "You can make your own for less.")

static func _mirror(m: Control) -> Callable:
	## The hero in the mirror, dressed as now, or in the piece you point at. Gives back how to change it: call({slot: grade}, its name).
	Desk.paint(m, Vector2(8, 5), Vector2(66, 79), func(ci):
		ci.draw_style_box(UIKit.sunk_box(Color("2b3350"), UIKit.NIGHT, 2, 2), Rect2(0, 0, 66, 79)); for k in 3: ci.draw_line(Vector2(6 + k * 16, 77), Vector2(30 + k * 16, 2), Color(1, 1, 1, 0.05), 5.0)
		ci.draw_rect(Rect2(2, 66, 62, 11), Color("5a3a2a")); ci.draw_rect(Rect2(2, 66, 62, 1), Color("8a5f42")))
	var held := Control.new(); held.clip_contents = true; held.mouse_filter = Control.MOUSE_FILTER_IGNORE; Desk.put(m, held, Vector2(10, 7), Vector2(62, 75)); var doll := GearUI.Doll.new(); doll.plain = true; Desk.put(held, doll, Vector2(-5, -9), Vector2(72, 92)); doll.dress()
	var head := Desk.words(m, "", Vector2(82, 6), 90, "Strong", 14); var lines := Desk.text(m, "", Vector2(82, 23), 90, "Soft", 13)
	var show := func(over: Dictionary, what: String) -> void:
		doll.dress(over); head.text = "In the mirror" if what == "" else "Trying it on"; lines.text = _worn_words() if what == "" else what
	show.call({}, ""); return show
static func _worn_words() -> String:
	## What everything you wear adds up to.
	var sum := {}
	for sl in DB.GEAR_SLOTS: var id := G.worn(sl); if id != "": for k in DB.gear(id).stats: sum[k] = float(sum.get(k, 0.0)) + float(DB.gear(id).stats[k])
	if sum.is_empty(): return "Point at a piece to try it on."
	var out := []
	for k in ["hp", "def", "atk", "crit", "speed", "mana"]: if sum.has(k) and int(round(float(sum[k]))) != 0: out.append(_said(k, int(round(float(sum[k])))))
	return "\n".join(out.slice(0, 4))

# ------------------------------------------------------------------ the smith
static var smith_tab := 0
const SMITH := ["Weapons", "Upgrades", "Axe and pick"]
static func smith_tabs(win, into: Control) -> void:
	var h := UIKit.hbox(2); into.add_child(h)
	for i in SMITH.size():
		var b := UIKit.button(String(SMITH[i]), func(): smith_tab = i; win.rebuild(), "Pill"); b.toggle_mode = true; b.set_pressed_no_signal(i == smith_tab); b.name = "smith_%d" % i; h.add_child(b)
static func tools(win, r: VBoxContainer) -> void:
	## The axe and pick, every grade of them in a row: which you carry, and what the next one costs.
	var tg := G.tool_grade()
	for g in DB.TOOLS.size():
		var t: Dictionary = DB.TOOLS[g]; var row := UIKit.hbox(8); r.add_child(row); var ic := TextureRect.new(); ic.texture = Desk.tex("tool%d" % g); ic.stretch_mode = TextureRect.STRETCH_KEEP_CENTERED; ic.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST; ic.mouse_filter = Control.MOUSE_FILTER_IGNORE; ic.modulate = Color.WHITE if g <= tg + 1 else Color(1, 1, 1, 0.45); row.add_child(ic)
		var col := UIKit.vbox(0); col.size_flags_horizontal = Control.SIZE_EXPAND_FILL; col.alignment = BoxContainer.ALIGNMENT_CENTER; row.add_child(col); col.add_child(UIKit.label(String(t.name), "Strong")); var says := String(G.tool_words(g)); col.add_child(UIKit.note(says.left(1).to_upper() + says.substr(1) + "." + (" Your digging machines speed up, too." if g == tg + 1 and int(G.state.stats.get("machines", 0)) > 0 else "")))
		if g <= tg: var l := UIKit.label("You carry these" if g == tg else "You have better", "Green" if g == tg else "Soft"); l.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(l); continue
		col.add_child(UIKit.cost_row(t.cost, true))
		if Plans.lock("tools:%d" % g) != "": row.add_child(win._no_plans("tools:%d" % g)); continue
		if g > tg + 1: var l2 := UIKit.label("After %s" % String(DB.TOOLS[g - 1].name).to_lower(), "Soft"); l2.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(l2); continue
		var b := UIKit.button("Buy", func():
			if G.buy_tools(): Sfx.play("anvil"); G.toast.emit("Bought: %s." % String(t.name), "hammer")
			else: Sfx.play("error"), "GoldButton")
		b.disabled = not G.can_pay(t.cost, true); b.tooltip_text = (G.rare_hint(t.cost) if G.rare_hint(t.cost) != "" else "You do not have everything it needs.") if b.disabled else "You carry them right away."; b.size_flags_vertical = Control.SIZE_SHRINK_CENTER; b.name = "buy_tools"; row.add_child(b)
