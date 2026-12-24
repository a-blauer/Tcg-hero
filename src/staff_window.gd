class_name StaffWindow
extends GameWindow
## Who works where. On the left, everyone on the payroll; on the right, every post in the shop. Pick a person, then pick their post.
## Whoever was already on that post swaps with them, so nobody is ever dropped by accident.

var pick: Dictionary = {}        # the hand whose post is being chosen

func _init(h) -> void:
	hud = h
	if not G.state.crew.is_empty(): pick = G.state.crew[0]
	frame("Shop", 604, 332); refresh()
func _header(head: HBoxContainer) -> void: ShopNav.add(head, hud, "Staff")      # 0.77.0: the same tabs as the rest of the shop

static func face(h: Dictionary, px := 2) -> TextureRect:
	## A worker's portrait: 64 px where there is room (px 3 and up), 32 px in a list row (px 2), and their sprite's own head as a small mark (px 1).
	var actor = "actors/villager_" + DB.VILLAGERS[int(h.look) % DB.VILLAGERS.size()]; var t := TextureRect.new(); t.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	if px >= 2: t.texture = DB.portrait(actor, px == 2); t.custom_minimum_size = Vector2(64, 64) if px >= 3 else Vector2(32, 32); t.stretch_mode = TextureRect.STRETCH_KEEP_CENTERED
	else:
		var at := AtlasTexture.new(); at.atlas = DB.t(actor); at.region = Rect2(6, 45, 20, 17); t.texture = at; t.custom_minimum_size = Vector2(20, 17); t.stretch_mode = TextureRect.STRETCH_KEEP_CENTERED
	Looks.vary(t, actor, float(h.hue)); t.mouse_filter = Control.MOUSE_FILTER_IGNORE; return t      # 0.92.0: the same clothes as their sprite wears

func refresh() -> void:
	ShopNav.sync(title_label.get_parent(), "Staff")
	if not pick.is_empty() and not G.state.crew.has(pick): pick = {}
	if pick.is_empty() and not G.state.crew.is_empty(): pick = G.state.crew[0]
	var cols := UIKit.hbox(8); cols.size_flags_vertical = Control.SIZE_EXPAND_FILL; body.add_child(cols)
	# ---------------------------------------------------------------- the payroll
	var left := UIKit.vbox(4); left.custom_minimum_size.x = 252; cols.add_child(left)
	var room := G.pop_cap(); var cost := G.hire_cost(); var n := G.hands()
	var lh := UIKit.hbox(4); left.add_child(lh); lh.add_child(UIKit.label("Your staff", "Title")); lh.add_child(UIKit.spacer()); lh.add_child(UIKit.label("%d of %d" % [n, room], "Soft"))
	if n > 0: var fl := UIKit.icon_label("food", "%d of %d fed" % [G.staff_fed(), G.state.crew.filter(func(h): return String(h.get("post", "")) != "").size()], "" if not G.any_unfed() else "Warn"); fl.tooltip_text = "Each staff member eats one meal a day from the stock. Anyone who has not eaten works at half speed. Meals in stock: %d." % G.count("food"); fl.mouse_filter = Control.MOUSE_FILTER_STOP; lh.add_child(fl)
	var list := UIKit.vbox(3); left.add_child(UIKit.fill(list, 110))      # 0.77.0: the list takes what room the window has, and never makes it taller
	if n == 0:
		list.add_child(UIKit.label("You have no staff yet. Until you hire someone, you serve every customer yourself.", "Soft", true))
	for h in G.state.crew:
		var on: bool = is_same(h, pick)
		var b := Button.new(); b.focus_mode = Control.FOCUS_NONE; b.toggle_mode = true; b.button_pressed = on; b.theme_type_variation = "Slot"; b.custom_minimum_size = Vector2(0, 40)
		b.pressed.connect(func(): Sfx.play("ui_click", 0.7); pick = h; rebuild())
		var r := UIKit.hbox(6); r.set_anchors_preset(Control.PRESET_FULL_RECT); r.offset_left = 5; r.offset_right = -5; r.mouse_filter = Control.MOUSE_FILTER_IGNORE; b.add_child(r)
		var fc := face(h); fc.size_flags_vertical = Control.SIZE_SHRINK_CENTER; r.add_child(fc)
		var v := UIKit.vbox(0); v.size_flags_horizontal = Control.SIZE_EXPAND_FILL; v.alignment = BoxContainer.ALIGNMENT_CENTER; v.mouse_filter = Control.MOUSE_FILTER_IGNORE; r.add_child(v)
		var nl := UIKit.label(String(h.name), "Strong"); nl.clip_text = true; nl.mouse_filter = Control.MOUSE_FILTER_IGNORE; v.add_child(nl)
		var kl := UIKit.label(String(DB.TRADES[h.trade].name) if h.has("trade") else String(DB.KNACKS[h.knack].name), "Gold" if G.can_specialise(h) else "Caption"); kl.clip_text = true; kl.mouse_filter = Control.MOUSE_FILTER_IGNORE; v.add_child(kl)      # what they are good at; their grade is on the right when you pick them. Both on one line never fitted
		var idle: bool = String(h.post) == ""
		var ch := UIKit.chip("No job" if idle else G.post_name(String(h.post)), "Warn" if idle else ""); ch.mouse_filter = Control.MOUSE_FILTER_IGNORE; r.add_child(ch)
		list.add_child(b)
	var hr := UIKit.hbox(4); left.add_child(hr)
	var hb := UIKit.button("Hire someone", func():
		if G.hire():
			pick = G.state.crew[-1]; Sfx.play("reward", 0.7)
			G.toast.emit("%s joins the shop%s." % [String(pick.name), "" if String(pick.post) == "" else ", and starts at the %s" % G.post_name(String(pick.post))], "house"); rebuild()
		else: Sfx.play("error"), "GoldButton")
	hb.disabled = G.funds() < Coin.q(cost) or n >= room; hr.add_child(hb); hr.add_child(UIKit.icon_label("gold", Coin.s(cost), "" if G.funds() >= cost else "Red"))
	left.add_child(UIKit.label("No room for more staff. Build Staff Lockers or a Staff Room." if n >= room else ("Each of them eats one meal a day." if n > 0 else "Your first hire works at the counter."), "Soft", true))
	# ---------------------------------------------------------------- the posts
	var right := UIKit.vbox(4); right.size_flags_horizontal = Control.SIZE_EXPAND_FILL; cols.add_child(right)
	if pick.is_empty():
		right.add_child(UIKit.label("Jobs", "Title")); right.add_child(UIKit.label("Hire someone, then choose where they work.", "Soft", true)); _posts(right); return
	var k: Dictionary = DB.KNACKS[pick.knack]
	var top := UIKit.hbox(8); right.add_child(top); top.add_child(face(pick, 3))
	var tv := UIKit.vbox(0); tv.size_flags_horizontal = Control.SIZE_EXPAND_FILL; top.add_child(tv)
	tv.add_child(UIKit.label("Where should %s work?" % String(pick.name), "Title"))
	tv.add_child(UIKit.label("%s. %s" % [String(k.name), String(k.desc)], "Soft", true))
	var lv := G.hand_level(pick); var xp := float(pick.get("xp", 0.0))
	var grow := "%s, %d%% faster than a new worker." % [G.hand_title(pick), int(round((G.hand_speed(pick) - 1.0) * 100.0))] if lv > 1 else "Apprentice: still learning."
	if lv < DB.HAND_STEPS.size(): grow += "  %s after %d more day%s of work." % [String(DB.HAND_TITLES[lv]), int(ceil((float(DB.HAND_STEPS[lv]) - xp) / G.learn_rate())), "" if int(ceil((float(DB.HAND_STEPS[lv]) - xp) / G.learn_rate())) == 1 else "s"]
	if pick.has("trade"): grow += "  %s: %s" % [String(DB.TRADES[pick.trade].name), String(DB.TRADES[pick.trade].desc)]
	tv.add_child(UIKit.label(grow, "Soft", true))
	if G.can_specialise(pick):
		var trow := HFlowContainer.new(); trow.add_theme_constant_override("h_separation", 4); trow.add_theme_constant_override("v_separation", 4); right.add_child(trow); trow.add_child(UIKit.label("Specialty:", "Gold"))      # 0.86.0: wraps, so a row of choices never widens the window
		for tk in DB.TRADES:
			var tb := UIKit.button(String(DB.TRADES[tk].name), func(): if G.specialise(pick, tk): Sfx.play("reward", 0.8); rebuild(), "Small"); tb.tooltip_text = String(DB.TRADES[tk].desc) + " This choice is permanent."; trow.add_child(tb)
	_posts(right, 116 if G.can_specialise(pick) else 142)
	var foot := UIKit.hbox(4); right.add_child(foot)
	var rb := UIKit.button("Unassign", func(): G.set_post_for_good(pick, ""); rebuild(), "Small"); rb.disabled = String(pick.post) == ""      # 0.86.0: the name is in the tooltip, so a long name never widens the window
	rb.tooltip_text = "Take %s off their job. They stay on your staff." % String(pick.name); foot.add_child(rb)
	var idle_n: int = G.state.crew.filter(func(h): return String(h.post) == "").size()
	var fb := UIKit.button("Fill empty jobs", func():
		var got := G.fill_posts(); Sfx.play("ui_open" if got > 0 else "error", 0.8); rebuild(), "Small")
	fb.disabled = idle_n == 0; fb.tooltip_text = "Assign everyone without a job to an empty station, matching skills where possible."; foot.add_child(fb)
	foot.add_child(UIKit.spacer())
	var db := UIKit.button("Fire", func(): var gone := pick; pick = {}; G.dismiss(gone); G.toast.emit("%s has left the shop." % String(gone.name), "house"); rebuild(), "Small")
	db.tooltip_text = "Remove %s from your staff permanently. The hiring fee is not refunded." % String(pick.name); foot.add_child(db)

func _posts(right: VBoxContainer, tall := 182) -> void:
	var list := UIKit.vbox(3); right.add_child(UIKit.fill(list, mini(tall, 84)))
	for p in G.posts():
		if String(p.id) == "line": _line_post(list); continue
		var id := String(p.id); var there = G.hand_at(id); var here: bool = not pick.is_empty() and String(pick.post) == id
		var cd := UIKit.card(1); var pc: PanelContainer = cd[0]; var cv: VBoxContainer = cd[1]; list.add_child(pc)
		if here: pc.theme_type_variation = "CardOn"
		var r := UIKit.hbox(6); cv.add_child(r)
		var plain: bool = p.b == null                                    # the counter and Deliveries are posts, not stations
		var ic := UIKit.icon_rect("gold" if id == "counter" else ("wood" if String(p.kind) == "gather" else ("booster" if plain else String(p.b.type)))); ic.size_flags_vertical = Control.SIZE_SHRINK_CENTER; r.add_child(ic)
		var v := UIKit.vbox(0); v.size_flags_horizontal = Control.SIZE_EXPAND_FILL; r.add_child(v)
		v.add_child(UIKit.label(String(p.name) + ("" if plain or int(p.b.lvl) < 2 else "  (level %d)" % int(p.b.lvl))))
		var off: bool = not plain and not p.b.get("on", true)
		var what := "Serves customers so that cards sell without you." if id == "counter" else "Leaves the shop to gather wood, stone, fiber, berries and meat, and sometimes ore, coal or hides." if String(p.kind) == "gather" else ("Unloads the crates your properties send, as soon as there is room in stock." if plain else _does(p.b))
		var dry: bool = there != null and not plain and not off and Loads.empty(p.b)      # 1.15.0
		var sl := UIKit.label("Switched off" if off else ("%s works here. Nothing loaded" % String(there.name)) if dry else ((String(there.name) if String(p.kind) == "gather" else "%s works here" % String(there.name)) if there != null else ("Nobody" if String(p.kind) == "gather" else "No worker")), "Soft" if (there != null or off or String(p.kind) == "gather") else "Warn"); v.add_child(sl)
		pc.tooltip_text = what
		if not pick.is_empty():
			if G.knack_fits(pick, String(p.kind)): var c := UIKit.chip("Good fit", "Good"); c.tooltip_text = "%s: %s" % [String(DB.KNACKS[pick.knack].name), String(DB.KNACKS[pick.knack].desc)]; c.mouse_filter = Control.MOUSE_FILTER_STOP; r.add_child(c)
			var bt := UIKit.button("Working here now" if here else ("Swap" if there != null else "Assign here"), func(): G.set_post_for_good(pick, id); Sfx.play("confirm", 0.6); rebuild(), "Small"); if there != null and not here: bt.tooltip_text = "Swap with %s" % String(there.name)      # 0.84.0: a long name no longer widens the window
			bt.disabled = here; bt.custom_minimum_size.x = 108; bt.size_flags_vertical = Control.SIZE_SHRINK_CENTER; r.add_child(bt)
	if G.posts().filter(func(p): return p.b != null).is_empty() and G.line_cap() == 0: list.add_child(UIKit.label("Back room stations appear here.", "Soft", true))

func _line_post(list: VBoxContainer) -> void:
	## 0.88.0: Card Production, one post for the whole line. Several can be on it, one for each machine: who is on it, what they are doing, and what it still needs.
	var on: Array = G.line_hands(); var cap: int = G.line_cap(); var here: bool = not pick.is_empty() and String(pick.post) == "line"
	var cd := UIKit.card(1); var pc: PanelContainer = cd[0]; var cv: VBoxContainer = cd[1]; list.add_child(pc)
	if here: pc.theme_type_variation = "CardOn"
	var r := UIKit.hbox(6); cv.add_child(r)
	var ic := UIKit.icon_rect("blank_card"); ic.size_flags_vertical = Control.SIZE_SHRINK_CENTER; r.add_child(ic)
	var v := UIKit.vbox(0); v.size_flags_horizontal = Control.SIZE_EXPAND_FILL; r.add_child(v)
	v.add_child(UIKit.label("Card Production"))
	var up := func(t: String) -> String: return t.left(1).to_upper() + t.substr(1)
	var needs: String = G.line_needs(); var busy: bool = on.any(func(h): return G.line_doing(h) != "")
	var words: String = up.call(needs) if cap == 0 else ("Nobody on it" if on.is_empty() else "%d of %d: %s" % [on.size(), cap, G.line_status()])
	v.add_child(UIKit.label(words, "Soft" if busy else "Warn", true))
	if cap > 0 and needs != "": v.add_child(UIKit.label(up.call(needs), "Caption", true))
	pc.tooltip_text = "Makes cards from start to finish: paper, ink, imbuing, printing and cutting. Finished cards go to the Finished Cards bin. One person can work at each machine."
	if not on.is_empty(): pc.tooltip_text += "\nWorking on it: %s." % ", ".join(on.map(func(h): return String(h.name)))
	if not pick.is_empty():
		if G.knack_fits(pick, "line"): var c := UIKit.chip("Good fit", "Good"); c.tooltip_text = "%s: %s" % [String(DB.KNACKS[pick.knack].name), String(DB.KNACKS[pick.knack].desc)]; c.mouse_filter = Control.MOUSE_FILTER_STOP; r.add_child(c)
		var bt := UIKit.button("Working here now" if here else "Assign here", func(): G.set_post_for_good(pick, "line"); Sfx.play("confirm", 0.6); rebuild(), "Small")
		bt.disabled = here or G.line_room() <= 0; bt.custom_minimum_size.x = 108; bt.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		if not here and cap == 0: bt.tooltip_text = "Build a Paper Vat, Ink Mill, Card Press or Card Cutter first."
		elif not here and G.line_room() <= 0: bt.tooltip_text = "Full: one person per machine."
		r.add_child(bt)

func _does(b: Dictionary) -> String:
	match String(DB.BUILDINGS[b.type].kind):
		"prod": return "Makes supplies while someone works it."
		"press": return "Prints cards while someone works it."
		"recipe": return "Makes what you load in it while someone works it."
		"trap": return "Brings in finds while someone works it."
	return ""
