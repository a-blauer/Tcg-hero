class_name GrandWindow
extends GameWindow
## 1.14.0: the Grand Card Hall: the building as it stands today, what its next stage needs and gives, and a way to put in what you have, as much or as little
## as you like. When the last of it is in, "Build it" puts the new part up.
var shown := -1; var burst := 0.0; var bits: Array = []; var view: Control
func _init(h) -> void: hud = h; frame("The Grand Card Hall", 632, 352); shown = GrandHall.stage(); rebuild()
func cover() -> String: return "navy"
func _process(dt: float) -> void:
	super(dt)
	if burst > 0.0: burst -= dt
	if view != null and is_instance_valid(view): view.queue_redraw()
func refresh() -> void:
	sub_label.text = "Finished" if GrandHall.finished() else "Stage %d of %d" % [GrandHall.stage() + 1, GrandHall.STAGES.size()]
	var cols := columns([268, 0]); var left: VBoxContainer = cols[0]; var right: VBoxContainer = cols[1]
	view = Control.new(); view.custom_minimum_size = Vector2(264, 0); view.size_flags_vertical = Control.SIZE_EXPAND_FILL; view.clip_contents = true; view.draw.connect(_paint.bind(view)); left.add_child(view)
	if GrandHall.finished():
		right.add_child(UIKit.section("The Grand Card Hall is finished")); right.add_child(UIKit.label("The people of %s come from miles around to see %s's Hall." % [DB.CITY, String(G.state.town_name)], "", true)); right.add_child(UIKit.kv("Gold spent", Coin.s(GrandHall.spent())))
		right.add_child(UIKit.section("What it gives your shop")); _stages(right); _inside(footer()); return
	var st := GrandHall.next(); right.add_child(UIKit.label(String(st.name), "Title")); var g := UIKit.hbox(4); var ic := UIKit.icon_rect("star"); ic.size_flags_vertical = Control.SIZE_SHRINK_BEGIN; g.add_child(ic); var gl := UIKit.label(String(st.gives), "Green", true); gl.size_flags_horizontal = Control.SIZE_EXPAND_FILL; g.add_child(gl); right.add_child(g)
	right.add_child(UIKit.section("What it needs", UIKit.label("%d%% in" % int(floorf(GrandHall.share() * 100.0)), "Soft")))
	right.add_child(_trophy(String(st.zone)))
	for id in st.cost: right.add_child(_line(String(id)))
	right.add_child(UIKit.section("The twelve stages")); _stages(right)
	var f := footer(); var rest := 0; _inside(f)
	for id in st.cost: if String(id) != "gold": rest += GrandHall.can_give(String(id))
	var ab := UIKit.button("Put in all materials", func(): if GrandHall.give_all() > 0: Sfx.play("place"); rebuild(), "Small"); ab.name = "GiveAll"; ab.disabled = rest <= 0; ab.tooltip_text = "Puts in everything the stage still needs, from your stock and your bag. Not gold."; f.add_child(ab); f.add_child(UIKit.spacer())
	var bb := UIKit.button("Build it", _build, "GoldButton"); bb.name = "Build"; bb.disabled = not GrandHall.all_in(); bb.tooltip_text = "" if GrandHall.all_in() else "It needs everything on the list first."; f.add_child(bb)
func _inside(f: HBoxContainer) -> void:
	## Once it has a front door, the way in.
	var w = hud.world
	if not GrandHall.has("exhibit") or w == null or w.in_house() == "hall" or not w.zone.is_empty() or w.town.grand == null or w.player.position.distance_to(w.town.grand.position) > 160.0: return
	var b := UIKit.button("Go inside", func(): var ww = hud.world; hud.close_window(false); DoorFade.go(ww, ww.enter_house.bind("hall", ww.town.grand.position + Vector2(0, 18))), "Small"); b.name = "Inside"; f.add_child(b)
func _trophy(z: String) -> Control:
	## 1.16.0: the trophy a stage needs: won from the lord of its zone, never put in by hand.
	var row := UIKit.hbox(5); row.name = "Trophy"; row.custom_minimum_size.y = 24; var ic := TextureRect.new(); ic.texture = Trophy.icon(z, 24); ic.custom_minimum_size = Vector2(24, 24); ic.stretch_mode = TextureRect.STRETCH_KEEP_CENTERED; ic.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(ic)
	var v := UIKit.vbox(-3); v.size_flags_horizontal = Control.SIZE_EXPAND_FILL; v.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(v); var have := Trophy.mine(z)
	v.add_child(UIKit.label(Trophy.name_of(z))); v.add_child(UIKit.label("You have it" if have else Trophy.where(z), "Green" if have else "Warn"))
	if not have: ic.modulate = Color(0.12, 0.08, 0.1, 0.75)
	else: var ck := UIKit.icon_rect("check"); ck.size_flags_vertical = Control.SIZE_SHRINK_CENTER; ck.custom_minimum_size.x = 88; ck.stretch_mode = TextureRect.STRETCH_KEEP_CENTERED; row.add_child(ck)
	return row
func _line(id: String) -> Control:
	## One thing the stage needs: how much is in, and the keys that put more in.
	var need := GrandHall.need(id); var inn := GrandHall.given(id); var row := UIKit.hbox(5); row.custom_minimum_size.y = 21; var ic := UIKit.icon_rect(id); ic.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(ic)
	var v := UIKit.vbox(0); v.size_flags_horizontal = Control.SIZE_EXPAND_FILL; v.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(v); var top := UIKit.hbox(4); v.add_child(top)
	var gold := id == "gold"; var have := GrandHall.have(id); top.add_child(UIKit.label("Gold" if gold else String(DB.ITEMS[id][0]))); top.add_child(UIKit.spacer()); top.add_child(UIKit.label("%s / %s" % [Coin.s(inn) if gold else str(inn), Coin.s(need) if gold else str(need)], "Green" if inn >= need else "Soft"))
	var b := UIKit.bar("bar_xp" if gold else "", 0, 6); b.size_flags_horizontal = Control.SIZE_EXPAND_FILL; b.value = float(inn) / maxf(1.0, need); v.add_child(b)
	row.tooltip_text = "You have %s.%s" % [Coin.s(have) if gold else str(have), "" if gold else " " + GrandHall.source(id)]; row.mouse_filter = Control.MOUSE_FILTER_STOP
	if inn >= need: var ck := UIKit.icon_rect("check"); ck.size_flags_vertical = Control.SIZE_SHRINK_CENTER; ck.custom_minimum_size.x = 88; ck.stretch_mode = TextureRect.STRETCH_KEEP_CENTERED; row.add_child(ck); return row
	var can := GrandHall.can_give(id); var keys := UIKit.hbox(2); keys.custom_minimum_size.x = 88; keys.alignment = BoxContainer.ALIGNMENT_END; keys.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(keys); var some := mini(can, maxi(10 if gold else 1, Coin.q(need / 10) if gold else need / 5))
	if can <= 0: keys.add_child(UIKit.label("None yet" if have <= 0 else "", "Soft")); return row
	if some < can: _key(keys, id, some)
	_key(keys, id, can); return row
func _key(r: HBoxContainer, id: String, n: int) -> void:
	var b := UIKit.button("+%s" % (Coin.s(n) if id == "gold" else str(n)), func():
		if GrandHall.give(id, n) > 0: Sfx.play("coin" if id == "gold" else "place"); rebuild(), "Small"); b.set_meta("give", id); b.tooltip_text = "Put in %s %s." % [Coin.s(n) if id == "gold" else str(n), "gold" if id == "gold" else String(DB.ITEMS[id][0]).to_lower()]; r.add_child(b)
func _stages(c: VBoxContainer) -> void:
	var list := UIKit.vbox(2); var at := GrandHall.stage(); var n := GrandHall.STAGES.size()
	for i in range(at, n) + range(at):                                   # what is still to come first, then what stands
		var s: Dictionary = GrandHall.STAGES[i]; var row := UIKit.hbox(4); var ic := UIKit.icon_rect("check" if i < at else "star"); ic.modulate.a = 1.0 if i <= at else 0.3; ic.size_flags_vertical = Control.SIZE_SHRINK_BEGIN; row.add_child(ic)
		var v := UIKit.vbox(-4); v.size_flags_horizontal = Control.SIZE_EXPAND_FILL; row.add_child(v); var h := UIKit.hbox(4); v.add_child(h); h.add_child(UIKit.label(String(s.name), "" if i <= at else "Soft")); h.add_child(UIKit.spacer())
		if i >= at: h.add_child(UIKit.label("%s gold" % Coin.s(int(s.cost.gold)), "Soft")); h.add_child(UIKit.spacer(5, 1))
		v.add_child(UIKit.label(String(s.gives), "Caption", true)); list.add_child(row)
	c.add_child(UIKit.fill(list, 40))
func _build() -> void:
	var st := GrandHall.next()
	if not GrandHall.build(): Sfx.play("error"); return
	burst = 2.6; bits.clear(); shown = GrandHall.stage()
	for i in 90: bits.append([Vector2(132 + randf_range(-90, 90), 250 - randf() * 130), Vector2(randf_range(-46, 46), randf_range(-120, -40)), [Color("f6d24a"), Color("e0524a"), Color("5fb0e8"), Color("f8f4e4"), Color("56b45c")][i % 5], randf() * 6.0])
	Sfx.play("build"); Sfx.play("level_up", 0.8); G.toast.emit(String(st.done), "star")
	if hud.world != null and hud.world.town != null: hud.world.town.grand_sync(true)
	if GrandHall.finished(): Net.air_on(Net.SHOP); Net.show("grand_end", Vector2.INF, []); Net.air_off(); var h = hud; hud.close_window(false); h.show_grand_ending(); return
	rebuild()
func _paint(c: Control) -> void:
	## The Hall as it stands, under today's sky, lit after dark.
	var w := c.size.x; var h := c.size.y; var hr := G.hour(); var night := hr < 6.0 or hr > 19.5; var dusk := (hr >= 17.5 and hr <= 19.5) or (hr >= 5.0 and hr < 7.0)
	var top := Color("1c2450") if night else (Color("6a5a9a") if dusk else Color("5aa2dc")); var low := Color("3a4478") if night else (Color("f0a878") if dusk else Color("bfe4f4")); var n := int(h / 4.0)
	for i in n: c.draw_rect(Rect2(0, i * 4, w, 4), top.lerp(low, floorf(float(i) / n * 9.0) / 9.0))
	if night: for i in 46: var q := absi(hash(i * 77)); c.draw_rect(Rect2(q % int(w), (q >> 9) % int(h * 0.6), 1, 1), Color(1, 1, 0.9, 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.002 + i)))
	var foot := h - 12.0; c.draw_rect(Rect2(0, foot - 26, w, h), Color("4e8a48") if not night else Color("26443c")); c.draw_rect(Rect2(0, foot - 6, w, h), Color("c9b08a") if not night else Color("59526a")); c.draw_rect(Rect2(0, foot - 6, w, 1), Color("9a8262") if not night else Color("3c3850"))
	var tex := DB.t("world/grand_hall_%d" % GrandHall.stage()); var at := Vector2(roundf((w - tex.get_width()) / 2.0), roundf(foot + 4.0 - tex.get_height()))
	if GrandHall.stage() < 12: c.draw_texture(DB.t("world/grand_hall_12"), at, Color(0.86, 0.94, 1.0, 0.26))      # 1.18.0: what it will be, faint against the sky
	c.draw_texture(tex, at, Color(0.52, 0.55, 0.80) if night else (Color(1.0, 0.9, 0.84) if dusk else Color.WHITE))
	if night or dusk: c.draw_texture(DB.t("world/grand_hall_%d_lit" % GrandHall.stage()), at)
	if burst > 0.0:
		var t := 2.6 - burst; c.draw_rect(Rect2(0, 0, w, h), Color(1, 1, 0.9, clampf(0.7 - t * 2.4, 0.0, 0.7)))
		for b in bits: var p: Vector2 = b[0] + b[1] * t + Vector2(sin(t * 5.0 + b[3]) * 5.0, 70.0 * t * t); c.draw_rect(Rect2(p.round(), Vector2(2 if int(t * 9.0 + b[3]) % 2 else 3, 2)), Color(b[2], clampf(burst, 0.0, 1.0)))
	c.draw_rect(Rect2(0.5, 0.5, w - 1, h - 1), UIKit.INK, false, 1.0)
