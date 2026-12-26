class_name TravelWindow
extends GameWindow
## 1.14.0: Stride & Sole, the travel shop by the North Gate. Its first page is the way north: eleven tools, one for each zone past the first, bought one after
## another with the shop's gold, and what each gets you past. Whatever the shop has paid for, everyone who plays there may pick up. The other page is running soles.
static var tab := "Zone tools"
var pick := ""; var placed := false
func _init(h) -> void:
	hud = h; frame(Travel.shop(), 632, 352)
	for t in ["Zone tools", "Running soles"]: add_tab(t, func(): tab = t; rebuild(), "", "", Travel.waiting().size() if t == "Zone tools" else 0)
	rebuild()
func cover() -> String: return "navy"
func refresh() -> void:
	for b in tab_row.get_children(): if b is Button: b.set_pressed_no_signal(String(b.get_meta("tab", "")) == tab)
	sub_label.text = ""
	if tab == "Running soles": DeskTown.soles(self); return
	var wait := Travel.waiting()
	if pick == "": pick = String(wait[0]) if not wait.is_empty() else (Travel.next() if Travel.next() != "" else String(DB.ZONE_ORDER[-1]))
	var cols := columns([212, 0]); _route(cols[0]); _about(cols[1], pick)
func _route(c: VBoxContainer) -> void:
	## The way north, nearest first.
	var got := Travel.bought().size(); c.add_child(UIKit.section("The way north", UIKit.label("%d of %d" % [got, Travel.TOOLS.size()], "Soft"))); var list := UIKit.vbox(1); var nx := Travel.next()
	for z in DB.ZONE_ORDER:
		if not Travel.TOOLS.has(z): continue
		var mine := Travel.mine(z); var paid := Travel.paid(z); var b := Button.new(); b.theme_type_variation = "Slot"; b.toggle_mode = true; b.button_pressed = z == pick; b.focus_mode = Control.FOCUS_NONE; b.custom_minimum_size = Vector2(0, 28); b.set_meta("zone", z)
		b.pressed.connect(func(): pick = z; Sfx.play("ui_click"); rebuild()); var row := UIKit.hbox(5); row.set_anchors_preset(Control.PRESET_FULL_RECT); row.offset_left = 5; row.offset_right = -6; row.mouse_filter = Control.MOUSE_FILTER_IGNORE; b.add_child(row)
		var ic := TextureRect.new(); ic.texture = Travel.icon(z, 24); ic.stretch_mode = TextureRect.STRETCH_KEEP_CENTERED; ic.custom_minimum_size = Vector2(24, 24); ic.size_flags_vertical = Control.SIZE_SHRINK_CENTER; ic.mouse_filter = Control.MOUSE_FILTER_IGNORE; row.add_child(ic)
		var v := UIKit.vbox(-5); v.alignment = BoxContainer.ALIGNMENT_CENTER; v.size_flags_horizontal = Control.SIZE_EXPAND_FILL; v.mouse_filter = Control.MOUSE_FILTER_IGNORE; row.add_child(v); v.add_child(UIKit.label(Travel.name_of(z))); v.add_child(UIKit.label(String(DB.BIOME[z].name), "Caption"))
		if mine: row.add_child(UIKit.icon_rect("check"))
		elif paid: row.add_child(UIKit.label("Pick up", "Green"))
		else: var pl := UIKit.label(Coin.s(Travel.price(z)), "" if z == nx else "Soft"); row.add_child(pl); row.add_child(UIKit.icon_rect("gold"))
		if not paid and z != nx: ic.modulate = Color(1, 1, 1, 0.45)
		for ch in row.get_children(): ch.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		list.add_child(b)
	var sc := UIKit.fill(list, 60); c.add_child(sc)
	if not placed: placed = true; _show_pick.call_deferred(sc, list)
func _show_pick(sc: ScrollContainer, list: VBoxContainer) -> void:
	## The list opens at the tool being looked at.
	await get_tree().process_frame
	if not is_instance_valid(sc): return
	for b in list.get_children(): if String(b.get_meta("zone", "")) == pick: sc.ensure_control_visible(b)
func _about(c: VBoxContainer, z: String) -> void:
	var t: Dictionary = Travel.TOOLS[z]; var here := UIKit.vbox(5); c.add_child(here)
	var view := PanelContainer.new(); view.theme_type_variation = "Inset"; here.add_child(view); var pic := TextureRect.new(); var at := AtlasTexture.new(); at.atlas = DB.t("ui/travel_scenes"); at.region = Rect2(0, Travel.TOOLS.keys().find(z) * 92, 372, 92); pic.texture = at; pic.custom_minimum_size = Vector2(0, 92); pic.stretch_mode = TextureRect.STRETCH_KEEP_CENTERED; pic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; pic.clip_contents = true; view.add_child(pic)
	var says := "%s, on the way into %s" % [String(t.what).left(1).to_upper() + String(t.what).substr(1), String(DB.BIOME[z].name)]; var cw := Desk.wide(says, "Light", 13) + 12.0; Desk.box(pic, UIKit.sunk_box(Color("1f150e"), UIKit.NIGHT, 2, 2), Vector2(3, 73), Vector2(cw, 16)); Desk.words(pic, says, Vector2(9, 73), cw, "Light", 13)
	var row := UIKit.hbox(9); here.add_child(row); row.add_child(UIKit.picture(Travel.icon(z, 48), Vector2(62, 62))); var v := UIKit.vbox(1); v.size_flags_horizontal = Control.SIZE_EXPAND_FILL; row.add_child(v)
	v.add_child(UIKit.label(Travel.name_of(z), "Title")); v.add_child(UIKit.label(String(t.say), "", true)); v.add_child(UIKit.note("For level %d and up." % G.rec_level(G.level_of(z))))
	c.add_child(UIKit.spacer(0, 1)); _worth(c, z); var f := footer()
	if Travel.mine(z): _there(c, z)
	if Travel.mine(z): f.add_child(UIKit.icon_label("check", "You have this.", "Green")); f.add_child(UIKit.spacer()); return
	if Travel.paid(z):
		f.add_child(UIKit.label("Your team already paid for this.", "Soft")); f.add_child(UIKit.spacer())
		var cb := UIKit.button("Pick up yours", func(): if Travel.claim(z): _got(z), "GoldButton"); cb.name = "Claim"; f.add_child(cb)
		if Travel.waiting().size() > 1: var ab := UIKit.button("Pick up all %d" % Travel.waiting().size(), func(): var n := Travel.claim_all(); if n > 0: Sfx.play("reward"); G.toast.emit("You picked up %d travel tools." % n, "map"); pick = ""; rebuild(), "Small"); ab.name = "ClaimAll"; f.add_child(ab)
		return
	var pr := UIKit.vbox(2); here.add_child(pr); var have := mini(G.funds(), Travel.price(z)); var hd := UIKit.hbox(4); pr.add_child(hd); hd.add_child(UIKit.icon_label("gold", "%s of %s gold" % [Coin.s(have), Coin.s(Travel.price(z))])); hd.add_child(UIKit.spacer())
	hd.add_child(UIKit.label("Enough!" if Travel.share(z) >= 1.0 else "%s more" % Coin.s(Travel.price(z) - have), "Green" if Travel.share(z) >= 1.0 else "Soft")); var br := UIKit.bar("bar_xp", 0, 9); br.size_flags_horizontal = Control.SIZE_EXPAND_FILL; br.value = Travel.share(z); pr.add_child(br)
	if Net.on: pr.add_child(UIKit.note("Bought once for the whole shop. Everyone who plays here can pick one up."))
	var why := Travel.why(z); f.add_child(UIKit.label(why, "Soft")); f.add_child(UIKit.spacer())
	var bb := UIKit.button("Buy it for %s gold" % Coin.s(Travel.price(z)), func():
		if Travel.buy(z): _got(z)
		else: Sfx.play("error"), "GoldButton"); bb.name = "Buy"; bb.disabled = why != ""; bb.tooltip_text = why; f.add_child(bb)
func _worth(c: VBoxContainer, z: String) -> void:
	## 1.18.0: why you would go: what a Common card from there is worth, against one from the best zone before it that you can walk to.
	var now := "meadow"
	for k in DB.ZONE_ORDER:
		if k == z: break
		if (not Travel.TOOLS.has(k) or Travel.mine(k)) and G.common_worth(k) > G.common_worth(now): now = k
	var a := G.common_worth(z); var b := G.common_worth(now); c.add_child(UIKit.section("A Common card is worth")); var box := Control.new(); box.custom_minimum_size = Vector2(364, 30); c.add_child(box); var y := 0.0
	for q in [[z, a, "bar_xp"], [now, b, ""]]:
		Desk.words(box, "From %s" % String(DB.BIOME[q[0]].name), Vector2(2, y), 130, "Strong" if q[0] == z else "Soft", 14); Desk.bar(box, float(q[1]) / maxf(1.0, maxf(a, b)), Vector2(138, y + 5), 150, 7, String(q[2])); Desk.words(box, "%s gold" % Coin.s(int(q[1])), Vector2(294, y), 70, "Strong" if q[0] == z else "Soft", 14, HORIZONTAL_ALIGNMENT_RIGHT); y += 15.0
func _there(c: VBoxContainer, z: String) -> void:
	## 1.18.0: once the way is open: the creatures whose cards come from there, and which of them you have found so far.
	var ids: Array = DB.by_biome[z]; var known: Array = ids.filter(func(sp): return range(5).any(func(v): return G.discovered(String(sp), v)))
	var box := Control.new(); box.custom_minimum_size = Vector2(364, 26); c.add_child(box); Desk.words(box, "Creatures there", Vector2(2, -2), 92, "Strong", 14); Desk.words(box, "%d of %d found" % [known.size(), ids.size()], Vector2(2, 12), 92, "Soft", 13)
	for k in ids.size():
		var sp := String(ids[k]); var yes := known.has(sp)
		Desk.paint(box, Vector2(102 + k * 33, 0), Vector2(26, 26), func(ci):
			if yes: Desk.stamp(ci, Vector2.ZERO, sp, 0); return
			ci.draw_rect(Rect2(0, 0, 26, 26), UIKit.LINE); ci.draw_rect(Rect2(1, 1, 24, 24), UIKit.PAPER_LO); Desk.draw_words(ci, "?", Vector2(0, 2), 26, 17, UIKit.INK_SOFT, HORIZONTAL_ALIGNMENT_CENTER), String(DB.species[sp].name) if yes else "You have not found this one yet.")
func _got(z: String) -> void:
	Sfx.play("reward"); Sfx.play("coin", 0.8)
	G.news.emit("%s: you can get into %s now." % [Travel.name_of(z), String(DB.BIOME[z].name)], "map"); pick = z; rebuild()
