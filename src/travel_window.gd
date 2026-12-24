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
	if tab == "Running soles": _soles(); return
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
	var cap := UIKit.label("%s, on the way into %s" % [String(t.what).left(1).to_upper() + String(t.what).substr(1), String(DB.BIOME[z].name)], "Caption"); here.add_child(cap)
	var row := UIKit.hbox(9); here.add_child(row); row.add_child(UIKit.picture(Travel.icon(z, 48), Vector2(62, 62))); var v := UIKit.vbox(1); v.size_flags_horizontal = Control.SIZE_EXPAND_FILL; row.add_child(v)
	v.add_child(UIKit.label(Travel.name_of(z), "Title")); v.add_child(UIKit.label(String(t.say), "", true)); v.add_child(UIKit.note("For level %d and up. Cards made there sell for more." % G.rec_level(G.level_of(z))))
	c.add_child(UIKit.spacer(0, 1)); var f := footer()
	if Travel.mine(z): f.add_child(UIKit.icon_label("check", "You have this.", "Green")); f.add_child(UIKit.spacer()); return
	if Travel.paid(z):
		f.add_child(UIKit.label("Your team already paid for this.", "Soft")); f.add_child(UIKit.spacer())
		var cb := UIKit.button("Pick up yours", func(): if Travel.claim(z): _got(z), "GoldButton"); cb.name = "Claim"; f.add_child(cb)
		if Travel.waiting().size() > 1: var ab := UIKit.button("Pick up all %d" % Travel.waiting().size(), func(): var n := Travel.claim_all(); if n > 0: Sfx.play("reward"); G.toast.emit("You picked up %d travel tools." % n, "map"); pick = ""; rebuild(), "Small"); ab.name = "ClaimAll"; f.add_child(ab)
		return
	var pr := UIKit.vbox(2); here.add_child(pr); var have := mini(G.funds(), Travel.price(z)); var hd := UIKit.hbox(4); pr.add_child(hd); hd.add_child(UIKit.icon_label("gold", "%s of %s gold" % [Coin.s(have), Coin.s(Travel.price(z))])); hd.add_child(UIKit.spacer())
	hd.add_child(UIKit.label("Enough!" if Travel.share(z) >= 1.0 else "%s more" % Coin.s(Travel.price(z) - have), "Green" if Travel.share(z) >= 1.0 else "Soft")); var br := UIKit.bar("bar_xp", 0, 9); br.size_flags_horizontal = Control.SIZE_EXPAND_FILL; br.value = Travel.share(z); pr.add_child(br)
	pr.add_child(UIKit.note("Bought once for the whole shop. Everyone who plays here can pick one up." if Net.on else "Gold comes from selling cards. If friends join your shop, they get one too."))
	var why := Travel.why(z); f.add_child(UIKit.label(why, "Soft")); f.add_child(UIKit.spacer())
	var bb := UIKit.button("Buy it for %s gold" % Coin.s(Travel.price(z)), func():
		if Travel.buy(z): _got(z)
		else: Sfx.play("error"), "GoldButton"); bb.name = "Buy"; bb.disabled = why != ""; bb.tooltip_text = why; f.add_child(bb)
func _got(z: String) -> void:
	Sfx.play("reward"); Sfx.play("coin", 0.8)
	G.news.emit("%s: you can get into %s now." % [Travel.name_of(z), String(DB.BIOME[z].name)], "map"); pick = z; rebuild()
func _soles() -> void:
	## Six pairs of running soles, each quicker than the last. You wear the best you have bought.
	body.add_child(UIKit.note("Hold %s to run. You run %d%% faster than you walk." % [G.key_name("dash"), int(round((G.run_pace() - 1.0) * 100.0))])); var r := UIKit.vbox(4)
	for k in DB.SOLES.size():
		var m: Dictionary = DB.SOLES[k]; var row := UIKit.hbox(8); row.add_child(UIKit.well(DB.icon(String(m.icon)), Vector2(26, 26)))
		var col := UIKit.vbox(0); col.size_flags_horizontal = Control.SIZE_EXPAND_FILL; row.add_child(col); var hd := UIKit.hbox(6); col.add_child(hd); hd.add_child(UIKit.label(String(m.name))); hd.add_child(UIKit.label("+%d%%" % int(round(float(m.speed) * 100.0)), "Green")); col.add_child(UIKit.note(String(m.say)))
		if k + 1 <= G.soles(): row.add_child(UIKit.label("Wearing now" if k + 1 == G.soles() else "You have better ones", "Green" if k + 1 == G.soles() else "Soft"))
		else:
			var cost := {"gold": int(m.price)}; row.add_child(UIKit.cost_row(cost, true))
			var bb := UIKit.button("Buy", func():
				if G.buy_soles(k + 1): Sfx.play("reward", 0.6); G.toast.emit("%s equipped. Hold %s to run." % [String(m.name), G.key_name("dash")], "house")
				else: Sfx.play("error"), "GoldButton")
			bb.disabled = not G.can_pay(cost); bb.tooltip_text = "You need %s gold." % Coin.s(int(m.price)) if bb.disabled else "Buy the %s." % String(m.name); bb.custom_minimum_size.x = 50; bb.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(bb)
		r.add_child(row)
	body.add_child(UIKit.fill(r))
