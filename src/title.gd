extends Control
## Title screen: continue, new game, load, settings, credits.

const TOWN_NAMES := ["Foil & Fang", "The Mint Hand", "Paw & Paper", "Pressed Luck", "Card & Claw", "The Tame Deck", "Lantern Cards", "Ink & Antler", "Binder's Rest", "The First Pull"]
var main
var menu: VBoxContainer
var menu_plate: PanelContainer
var panel_holder: CenterContainer
var pick := "meadow"
var slot_pick := 0
var new_look := {}              # the tamer being made for a new game

func _ready() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT); theme = DB.theme
	var bg := TextureRect.new(); bg.texture = DB.t("ui/title_bg"); bg.set_anchors_preset(Control.PRESET_FULL_RECT); add_child(bg)
	add_child(Life.new())                                               # 0.92.0: the scene moves: the hero and the fox, a slime, the blimp, smoke, the lit windows, motes in the air
	var fl := CPUParticles2D.new(); fl.texture = DB.t("fx/px"); fl.amount = 22; fl.lifetime = 7.0; fl.position = Vector2(320, 318); fl.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE; fl.emission_rect_extents = Vector2(320, 40)
	fl.direction = Vector2(0.4, -1); fl.spread = 35.0; fl.gravity = Vector2.ZERO; fl.initial_velocity_min = 3.0; fl.initial_velocity_max = 8.0; fl.color = Color("fec665"); add_child(fl)
	var logo := TextureRect.new(); logo.texture = DB.t("ui/logo"); logo.position = Vector2(120, 14); add_child(logo)
	var tw := logo.create_tween().set_loops(); tw.tween_property(logo, "position:y", 18.0, 1.6).set_trans(Tween.TRANS_SINE); tw.tween_property(logo, "position:y", 14.0, 1.6).set_trans(Tween.TRANS_SINE)
	menu_plate = PanelContainer.new(); menu_plate.add_theme_stylebox_override("panel", UIKit.leather_box(UIKit.HEAD, 7, 7))      # 0.90.0: the stitched walnut plate every page of the game uses
	menu_plate.theme_type_variation = ""; menu_plate.position = Vector2(226, 130); menu_plate.custom_minimum_size.x = 188; add_child(menu_plate)      # the menu, on a plate of dark glass so it reads over the meadow
	menu = UIKit.vbox(4); menu_plate.add_child(menu)
	var ver := UIKit.label("Version %s" % String(ProjectSettings.get_setting("application/config/version", "")), "Light"); ver.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT; ver.size = Vector2(120, 14); ver.position = Vector2(506, 342); add_child(ver)
	panel_holder = CenterContainer.new(); panel_holder.position = Vector2.ZERO; panel_holder.size = Vector2(640, 360); panel_holder.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_child(panel_holder)      # the title is not inside a sized parent, so the holder is given the screen outright: panels sit in the middle of it
	G.settings_changed.connect(_lay); _lay()
	_menu()

func _lay() -> void:
	## The UI size setting: the menu and its panels shrink toward the middle of the screen.
	var k := G.ui_scale(); menu_plate.pivot_offset = Vector2(94, 0); menu_plate.scale = Vector2(k, k); panel_holder.pivot_offset = Vector2(320, 180); panel_holder.scale = Vector2(k, k)

func _latest() -> int:
	var best := -1; var bt := -1.0
	for s in 3:
		if FileAccess.file_exists(G.save_path(s)):
			var m := FileAccess.get_modified_time(G.save_path(s))
			if float(m) > bt and not G.save_info(s).is_empty(): bt = float(m); best = s
	return best

func _menu() -> void:
	UIKit.clear(menu); UIKit.clear(panel_holder); menu_plate.visible = true
	var latest := _latest()
	if latest >= 0:                                                     # the game you were last in, by name, and one press to be back in it
		var info := G.save_info(latest); var cb := UIKit.button("Continue", func(): _load(latest), "Primary"); menu.add_child(cb)
		var cl := UIKit.label("%s  ·  day %d  ·  level %d" % [String(info.town), int(info.day), int(info.level)], "CaptionLight"); cl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; cl.clip_text = true; menu.add_child(cl)
	menu.add_child(UIKit.button("New Game", _new_game, "Primary" if latest < 0 else ""))
	if latest >= 0: menu.add_child(UIKit.button("Load Game", _load_panel))
	menu.add_child(UIKit.button("Play Together", _together))
	var low := UIKit.hbox(3); menu.add_child(low)                       # the rest, kept small
	for o in [["Settings", _settings], ["Credits", _credits], ["Quit", func(): get_tree().quit()]]:
		var ob := UIKit.button(String(o[0]), o[1], "Ghost"); ob.size_flags_horizontal = Control.SIZE_EXPAND_FILL; low.add_child(ob)
	menu_plate.reset_size()

func _panel(title: String, w: int) -> VBoxContainer:
	## A panel over the title: the same frame and title band as every window in the game, with the way back on the band.
	UIKit.clear(panel_holder); menu_plate.visible = false
	var p := PanelContainer.new(); p.custom_minimum_size = Vector2(w, 0); p.add_theme_stylebox_override("panel", UIKit.shell_box()); panel_holder.add_child(p)
	var col := UIKit.vbox(0); p.add_child(col)
	var band := PanelContainer.new(); band.add_theme_stylebox_override("panel", UIKit.band_box()); col.add_child(band)
	var h := UIKit.hbox(6); h.custom_minimum_size.y = 22; band.add_child(h); var bk := UIKit.button("Back", _menu, "Ghost"); bk.size_flags_vertical = Control.SIZE_SHRINK_CENTER; h.add_child(bk)      # 0.90.0: Back at the left of the band, as in every window
	var tl := UIKit.label(title, "TitleLight"); tl.size_flags_vertical = Control.SIZE_SHRINK_CENTER; h.add_child(tl); h.add_child(UIKit.spacer())
	var pad := MarginContainer.new(); col.add_child(pad)
	for side in ["left", "right", "top", "bottom"]: pad.add_theme_constant_override("margin_" + side, 7)
	var v := UIKit.vbox(4); pad.add_child(v)
	return v

func _load(s: int) -> void:
	if G.load_game(s): main.start_game(false)

func _new_game() -> void:
	var v := _panel("Open a Shop", 480)
	var row := UIKit.hbox(6); v.add_child(row); row.add_child(UIKit.label("Shop name"))
	var name_edit := LineEdit.new(); name_edit.text = TOWN_NAMES[randi() % TOWN_NAMES.size()]; name_edit.max_length = 16; name_edit.custom_minimum_size.x = 130; row.add_child(name_edit)
	row.add_child(UIKit.label("World seed")); var seed_edit := LineEdit.new(); seed_edit.placeholder_text = "random"; seed_edit.max_length = 9; seed_edit.custom_minimum_size.x = 80; row.add_child(seed_edit)
	pick = "meadow"                                                    # every game starts on Greenmeadow: the islands open in order from there
	v.add_child(UIKit.label("Start with a small shop in the city. Greenmeadow is just past the North Gate.", "Soft", true))
	v.add_child(UIKit.label("Save slot", "Soft"))
	var srow := UIKit.hbox(4); v.add_child(srow); var sb := []
	var first_free := 0
	for s in 3:
		if G.save_info(s).is_empty(): first_free = s; break
	slot_pick = first_free
	for s in 3:
		var info := G.save_info(s)
		var bt := UIKit.button("Slot %d: %s" % [s + 1, "empty" if info.is_empty() else String(info.town)], func(): slot_pick = s, "Pill"); bt.toggle_mode = true; bt.clip_text = true; bt.custom_minimum_size.x = 150; sb.append(bt); srow.add_child(bt)
		if not info.is_empty(): bt.tooltip_text = "%s, day %d. Starting here overwrites it." % [String(info.town), int(info.day)]
		bt.pressed.connect(func():
			for i in 3: sb[i].set_pressed_no_signal(i == slot_pick))
	sb[slot_pick].set_pressed_no_signal(true)
	if range(3).any(func(si): return not G.save_info(si).is_empty()): v.add_child(UIKit.note("Starting in a used slot overwrites that save."))
	v.add_child(UIKit.spacer(0, 2))
	var foot := UIKit.hbox(6); v.add_child(foot); foot.add_child(UIKit.label("Step 1 of 3", "Caption")); foot.add_child(UIKit.spacer())
	foot.add_child(UIKit.button("Next: your character", func():
		var nm := name_edit.text.strip_edges()
		if nm == "": nm = "Larkspur"
		var sd: int = int(seed_edit.text) if seed_edit.text.is_valid_int() else int(randi() % 900000 + 1000)
		_look_step(nm, pick, sd, slot_pick), "Primary"))

func _look_step(nm: String, biome: String, sd: int, slot_: int) -> void:
	## Who runs the shop: the tamer's hair, face and colours.
	var v := _panel("%s: create your character" % nm, 520)
	var ed := LookEditor.new(new_look); v.add_child(ed); ed.changed.connect(func(): new_look = ed.look)
	var foot := UIKit.hbox(6); v.add_child(foot); foot.add_child(UIKit.label("Step 2 of 3", "Caption")); foot.add_child(UIKit.spacer())
	foot.add_child(UIKit.button("Next: shop logo", func(): new_look = ed.look; _mark_step(nm, biome, sd, slot_), "Primary"))

func _mark_step(nm: String, biome: String, sd: int, slot_: int) -> void:
	## The next thing a new shop needs: its mark, for the back of every card it will ever print.
	var v := _panel("%s: draw your logo" % nm, 470)
	var ed = LogoEditor.new(Logo.first()); v.add_child(ed)
	var foot := UIKit.hbox(6); v.add_child(foot); foot.add_child(UIKit.label("Step 3 of 3  ·  Change it later at the Card Press.", "Caption")); foot.add_child(UIKit.spacer())
	foot.add_child(UIKit.button("Open the shop", func():
		G.new_game(nm, biome, sd, slot_); G.state.player["look"] = Looks.fix(new_look); G.set_logo(ed.logo); main.start_game(true), "Primary"))

func say(text: String) -> void:
	## A plain message over the title: why a shared game ended, or could not be joined.
	var v := _panel("Play Together", 380); v.add_child(UIKit.label(text, "", true)); v.add_child(UIKit.button("OK", _menu, "GoldButton"))

func _together() -> void:
	## Host one of your shops for others to join, or join someone else's.
	if Net.on: Net.leave()
	var v := _panel("Play Together", 470)
	v.add_child(UIKit.label("One player hosts. Everyone shares that shop, each as their own hero.", "Soft", true))
	var nrow := UIKit.hbox(6); v.add_child(nrow); nrow.add_child(UIKit.label("Your name"))
	var name_edit := LineEdit.new(); name_edit.text = Net.my_name; name_edit.max_length = 14; name_edit.custom_minimum_size.x = 120; nrow.add_child(name_edit)
	v.add_child(UIKit.section("Host"))
	var any := false
	var hrow := UIKit.hbox(4); v.add_child(hrow)
	for s in 3:
		var info := G.save_info(s)
		if info.is_empty(): continue
		any = true
		var hb := UIKit.button("Host %s" % String(info.town), func():
			Net.set_name_(name_edit.text)
			if not G.load_game(s): return
			var err = Net.host_start()
			if err != "": say(err); return
			main.start_game(false)); hb.clip_text = true; hb.custom_minimum_size.x = 140; hb.tooltip_text = "%s, day %d." % [String(info.town), int(info.day)]; hrow.add_child(hb)
	v.add_child(UIKit.note("Your Esc menu then shows a join code for friends.") if any else UIKit.note("No shop to host yet. Start a new game first."))
	v.add_child(UIKit.section("Join"))
	var jrow := UIKit.hbox(6); v.add_child(jrow); jrow.add_child(UIKit.label("Join code"))
	var addr := LineEdit.new(); addr.text = String(G.settings.get("net_last", "")); addr.placeholder_text = "ABCDE-FGHJK-MNPQR"; addr.max_length = 60; addr.custom_minimum_size.x = 170; addr.tooltip_text = "From the host's Esc menu. An address works too."; jrow.add_child(addr)
	var status := UIKit.note(""); var jb := UIKit.button("Join", func(): pass, "GoldButton"); jrow.add_child(jb); v.add_child(status)
	jb.pressed.connect(func():
		Net.set_name_(name_edit.text)
		if addr.text.strip_edges() == "": status.text = "Enter the join code shown in the host's Esc menu."; return
		var typed := addr.text.strip_edges(); var looks_like_code: bool = typed.replace("-", "").replace(" ", "").length() == 15 and not typed.contains(".")
		if looks_like_code and Net.code_read(typed).is_empty(): status.text = "That code has a letter wrong. Check it against the host's."; return
		var err = Net.join_by(typed)
		status.text = err if err != "" else "Looking for the game..."; jb.disabled = err == "")
	var on_fail := func(why: String): status.text = why; jb.disabled = false
	var on_in := func(new_here: bool):
		if new_here: _join_look()
		else: main.start_game(false)
	Net.failed.connect(on_fail); Net.welcomed.connect(on_in)
	v.tree_exiting.connect(func():
		if Net.failed.is_connected(on_fail): Net.failed.disconnect(on_fail)
		if Net.welcomed.is_connected(on_in): Net.welcomed.disconnect(on_in))

func _join_look() -> void:
	## The first time in someone's game: who are you?
	var v := _panel("%s: create your character" % String(G.state.town_name), 520)
	var ed := LookEditor.new(new_look); v.add_child(ed)
	var foot := UIKit.hbox(6); v.add_child(foot); foot.add_child(UIKit.spacer())
	foot.add_child(UIKit.button("Join game", func(): G.state.player["look"] = Looks.fix(ed.look); main.start_game(false), "Primary"))

func _load_panel() -> void:
	var v := _panel("Load Game", 400)
	for s in 3:
		var info := G.save_info(s); var cd := UIKit.card(0); var row := UIKit.hbox(8); cd[1].add_child(row); v.add_child(cd[0])      # one card for each slot
		var num := UIKit.label(str(s + 1), "Big"); num.custom_minimum_size.x = 16; num.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; row.add_child(num)
		if info.is_empty(): row.add_child(UIKit.label("Empty", "Soft")); continue
		var c := UIKit.vbox(-2); c.size_flags_horizontal = Control.SIZE_EXPAND_FILL; row.add_child(c)
		c.add_child(UIKit.label(String(info.town), "Strong"))
		c.add_child(UIKit.label("Day %d  ·  level %d  ·  %s gold  ·  %d cards  ·  played %dh %02dm" % [info.day, info.level, Coin.s(info.gold), info.cards, int(info.time) / 3600, (int(info.time) % 3600) / 60], "Caption"))
		var lb := UIKit.button("Load", func(): _load(s), "GoldButton"); lb.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(lb)
		var db := UIKit.button("Delete", func(): G.delete_save(s); _load_panel(), "Small"); db.size_flags_vertical = Control.SIZE_SHRINK_CENTER; db.tooltip_text = "Permanently delete this save."; row.add_child(db)

func _settings() -> void:
	var v := _panel("Settings", 380); v.add_child(SettingsPanel.new())

func _credits() -> void:
	var v := _panel("Credits", 380)
	v.add_child(UIKit.label("TCG Hero", "Title"))
	v.add_child(UIKit.label("A game about running a card shop and hunting monsters across the wilds.", "", true))
	v.add_child(HSeparator.new())
	v.add_child(UIKit.label("Built with the Godot Engine.", "", true))
	v.add_child(UIKit.label("Typeface: Jersey, by Sarah Cadigan-Fried, used under the SIL Open Font License.", "", true))
	v.add_child(UIKit.label("Pixel art, sound, music and code made for this game.", "", true))
	v.add_child(UIKit.label("Combat is inspired by Sephiria by TEAM HORAY.", "Soft", true))


class Life extends Control:
	## 0.92.0: what moves on the title screen, all of it at the game's own scale on whole pixels: the hero (the same layered figure the
	## game draws) idling on the grass with the Burrow Fox beside them and a dew slime bobbing a little way off (an adventure about to
	## start); the blimp crossing the sky; smoke from the shop's chimney; the shop's lit windows breathing a little; nothing is scaled.
	var t := 0.0
	var fig: Node2D
	func _ready() -> void:
		set_anchors_preset(Control.PRESET_FULL_RECT); mouse_filter = Control.MOUSE_FILTER_IGNORE
		fig = Looks.figure(Looks.fix({}), [0, 0, 0], true); fig.position = Vector2(262, 306); add_child(fig)
	func _process(dt: float) -> void:
		t += dt
		if fig != null: Looks.pose(fig, int(t * 1.6) % 2)
		queue_redraw()
	func _shadow(cx: int, cy: int, w: int) -> void:
		## A contact shadow: rows of the shadow colour at one alpha, an ellipse w wide and a third as tall.
		var h := maxi(2, w / 3); var col := Color(0.102, 0.078, 0.141, 0.36)
		for r in h:
			var k := 1.0 - pow((r + 0.5 - h / 2.0) / (h / 2.0), 2.0); var hw := int(roundf(w / 2.0 * sqrt(maxf(k, 0.0))))
			if hw > 0: draw_rect(Rect2(cx - hw, cy - h / 2 + r, hw * 2, 1), col)
	func _puff(c: Vector2, r: int, col: Color) -> void:
		## A round puff on whole pixels (rows of rectangles), not a smooth circle finer than the art's pixels.
		for dy in range(-r, r + 1):
			var hw := int(floorf(sqrt(maxf(0.0, r * r - dy * dy)) + 0.5))
			if hw > 0: draw_rect(Rect2(c.x - hw, c.y + dy, hw * 2, 1), col)
	func _draw() -> void:
		var bx := fposmod(-60.0 + t * 9.0, 760.0) - 60.0; var by := 92.0 + roundf(sin(t * 0.9) * 1.0)      # the blimp, slowly across the sky
		draw_texture(DB.t("ui/title_blimp"), Vector2(roundf(bx), by))
		for k in 4:                                                     # chimney smoke: puffs that rise, drift and fade
			var a := fposmod(t * 0.35 + k * 0.25, 1.0); var r := 2.0 + a * 4.0
			var c := Vector2(594.0 + a * 14.0 + sin(t + k) * 1.0, 150.0 - a * 46.0).round()
			_puff(c, int(roundf(r)), Color(0.89, 0.86, 0.93, 0.55 * (1.0 - a)))
		var glow := 0.08 + 0.05 * sin(t * 2.1) + 0.03 * sin(t * 5.3)       # the lit windows breathe
		draw_rect(Rect2(461, 263, 89, 24), Color(1.0, 0.78, 0.45, glow)); draw_rect(Rect2(586, 262, 16, 34), Color(1.0, 0.78, 0.45, glow))
		_shadow(262, 306, 16); _shadow(236, 307, 20); _shadow(330, 311, 16)
		var ff: int = int(t * 1.6) % 2                                  # the fox, idling beside the hero
		var fox: Texture2D = DB.creature_frame("burrow_fox", 0, ff)
		draw_texture_rect(fox, Rect2(220, 284, 32, 32), false)
		var sf: int = int(t * 2.0) % 2                                  # and a slime, a little way off: trouble, but small
		var sl: Texture2D = DB.creature_frame("dew_slime", 0, sf)
		draw_texture_rect(sl, Rect2(314, 288, 32, 32), false)
