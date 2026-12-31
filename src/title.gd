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

var view: Control
var fan: Fan
var board: TextureRect
func _ready() -> void:
	## 1.7.0: a view over Inkhaven at dusk from the hill you stand on, a hand of real cards held up in front of it (a different five each
	## time), and the menu on a shop sign hung from two chains.
	set_anchors_preset(Control.PRESET_FULL_RECT); theme = DB.theme
	view = Under.new(); add_child(view)                                # the digging version: the street, and then slowly down through everything that is under it
	fan = Fan.new(); add_child(fan)
	var logo := TextureRect.new(); logo.texture = DB.t("ui/logo"); logo.position = Vector2(222, 10); add_child(logo)
	var tw := logo.create_tween().set_loops(); tw.tween_property(logo, "position:y", 14.0, 1.6).set_trans(Tween.TRANS_SINE); tw.tween_property(logo, "position:y", 10.0, 1.6).set_trans(Tween.TRANS_SINE)
	board = TextureRect.new(); board.position = Vector2(18, 96); board.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_child(board)
	for k in 3: var ch := TextureRect.new(); ch.texture = DB.atlas("ui/title_board", Rect2(0, 5, 184, 35)); ch.position = Vector2(0, -35 * (k + 1) + 5); ch.mouse_filter = Control.MOUSE_FILTER_IGNORE; board.add_child(ch)
	menu_plate = PanelContainer.new(); menu_plate.add_theme_stylebox_override("panel", StyleBoxEmpty.new()); menu_plate.position = Vector2(32, 151); menu_plate.custom_minimum_size.x = 156; add_child(menu_plate)
	menu = UIKit.vbox(3); menu_plate.add_child(menu)
	var ver := UIKit.label("Version %s" % String(ProjectSettings.get_setting("application/config/version", "")), "Light"); ver.size = Vector2(120, 14); ver.position = Vector2(8, 342); add_child(ver)
	panel_holder = CenterContainer.new(); panel_holder.position = Vector2.ZERO; panel_holder.size = Vector2(640, 360); panel_holder.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_child(panel_holder)      # the title is not inside a sized parent, so it is given the screen's size outright
	G.settings_changed.connect(_lay); _lay()
	if OS.get_cmdline_user_args().is_empty(): G.bring_tests()
	_menu()

func _lay() -> void:
	## The UI size setting: the panels shrink toward the middle of the screen (the sign is part of the picture and keeps its size).
	var k := G.ui_scale(); panel_holder.pivot_offset = Vector2(320, 180)
	var p: Control = null
	for c in panel_holder.get_children(): if not c.is_queued_for_deletion(): p = c
	if p != null and k > 1.0: k = Slide.pick(p.size.max(p.custom_minimum_size), k)
	panel_holder.scale = Vector2(k, k); Slide.step(panel_holder, p, -1.0); _sized = p.size if p != null else Vector2.ZERO
	big = G.ui_scale() > 1.0
var big := false
func _process(dt: float) -> void: if big: _slide(dt)
var _sized := Vector2.ZERO

func _slide(dt: float) -> void:
	## 1.9.0: a panel larger than the screen follows the pointer (Slide).
	var p: Control = null
	for c in panel_holder.get_children(): if not c.is_queued_for_deletion(): p = c
	if p == null: return
	if p.size != _sized: _lay()
	else: Slide.step(panel_holder, p, dt)

func _latest() -> int:
	var best := -1; var bt := -1.0
	for s in G.SLOTS:                                                   # 2.0.0: by the time written in the save itself, which a copied file keeps
		var info := G.save_info(s)
		if not info.is_empty() and float(info.at) > bt: bt = float(info.at); best = s
	return best

func _menu() -> void:
	UIKit.clear(menu); UIKit.clear(panel_holder); menu_plate.visible = true; board.visible = true; fan.visible = true
	var latest := _latest()
	if latest >= 0:                                                     # the game you were last in, by name, and one press to be back in it
		var info := G.save_info(latest); var cb := UIKit.button("Continue", func(): _load(latest), "Primary"); menu.add_child(cb)
		var cl := UIKit.label("%s  ·  day %d  ·  level %d" % [String(info.town), int(info.day), int(info.level)], "CaptionLight"); cl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; cl.clip_text = true; menu.add_child(cl)
	menu.add_child(UIKit.button("New Game", _new_game, "Primary" if latest < 0 else ""))
	if latest >= 0: menu.add_child(UIKit.button("Load Game", _load_panel))
	menu.add_child(UIKit.button("Play Together", _together))
	var low := UIKit.hbox(3); menu.add_child(low)                       # the rest, kept small
	for o in [["Settings", _settings], ["Credits", _credits], ["Quit", func(): get_tree().quit()]]:
		var ob := UIKit.button(String(o[0]), o[1], "Small"); ob.add_theme_font_size_override("font_size", 12); ob.size_flags_horizontal = Control.SIZE_EXPAND_FILL; low.add_child(ob)
	menu_plate.reset_size(); _fit_board()

static var _boards := {}
func _fit_board() -> void:
	## 1.10.0: the sign is cut to the number of keys on it: whole planks taken out of its middle, its frame and corners kept.
	var full := DB.t("ui/title_board").get_image(); var want := clampi(int(menu_plate.get_combined_minimum_size().y) + 55 + 12, 120, full.get_height())
	if not _boards.has(want):
		if full.is_compressed(): full.decompress()
		full.convert(Image.FORMAT_RGBA8); var foot := 40; var im := Image.create(full.get_width(), want, false, Image.FORMAT_RGBA8)
		im.blit_rect(full, Rect2i(0, 0, full.get_width(), want - foot), Vector2i.ZERO); im.blit_rect(full, Rect2i(0, full.get_height() - foot, full.get_width(), foot), Vector2i(0, want - foot)); _boards[want] = ImageTexture.create_from_image(im)
	board.texture = _boards[want]; board.size = Vector2(full.get_width(), want)

func _panel(title: String, w: int, edge := 7) -> VBoxContainer:
	## A panel over the title: the same frame and title band as every window in the game, with the way back on the band.
	UIKit.clear(panel_holder); menu_plate.visible = false; board.visible = false; fan.visible = false
	var p := PanelContainer.new(); p.custom_minimum_size = Vector2(w, 0); p.add_theme_stylebox_override("panel", UIKit.shell_box()); panel_holder.add_child(p)
	var col := UIKit.vbox(0); p.add_child(col)
	var band := PanelContainer.new(); band.add_theme_stylebox_override("panel", UIKit.band_box()); col.add_child(band)
	var h := UIKit.hbox(6); h.custom_minimum_size.y = 22; band.add_child(h); var bk := UIKit.button("Back", _menu, "Ghost"); bk.size_flags_vertical = Control.SIZE_SHRINK_CENTER; h.add_child(bk)      # 0.90.0: Back at the left of the band, as in every window
	var tl := UIKit.label(title, "TitleLight"); tl.size_flags_vertical = Control.SIZE_SHRINK_CENTER; h.add_child(tl); h.add_child(UIKit.spacer())
	var pad := MarginContainer.new(); col.add_child(pad)
	for side in ["left", "right", "top", "bottom"]: pad.add_theme_constant_override("margin_" + side, edge)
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
	v.add_child(UIKit.label("Start with a small shop in the city, and dig up what you need from under its floor.", "Soft", true))
	v.add_child(UIKit.label("Save slot", "Soft"))
	var srow := GridContainer.new(); srow.columns = 3; srow.add_theme_constant_override("h_separation", 4); srow.add_theme_constant_override("v_separation", 4); v.add_child(srow); var sb := []
	var first_free := 0
	for s in G.SLOTS:
		if G.save_info(s).is_empty(): first_free = s; break
	slot_pick = first_free
	for s in G.SLOTS:
		var info := G.save_info(s)
		var bt := UIKit.button("Slot %d: %s" % [s + 1, "empty" if info.is_empty() else String(info.town)], func(): slot_pick = s, "Pill"); bt.toggle_mode = true; bt.clip_text = true; bt.custom_minimum_size.x = 150; sb.append(bt); srow.add_child(bt)
		if not info.is_empty(): bt.tooltip_text = "%s, day %d. Starting here overwrites it." % [String(info.town), int(info.day)]
		bt.pressed.connect(func():
			for i in G.SLOTS: sb[i].set_pressed_no_signal(i == slot_pick))
	sb[slot_pick].set_pressed_no_signal(true)
	if range(G.SLOTS).any(func(si): return not G.save_info(si).is_empty()): v.add_child(UIKit.note("Starting in a used slot overwrites that save."))
	v.add_child(UIKit.spacer(0, 2))
	var foot := UIKit.hbox(6); v.add_child(foot); foot.add_child(UIKit.label("Step 1 of 3", "Caption")); foot.add_child(UIKit.spacer())
	foot.add_child(UIKit.button("Next: your character", func():
		var nm := name_edit.text.strip_edges()
		if nm == "": nm = "Larkspur"
		var sd: int = int(seed_edit.text) if seed_edit.text.is_valid_int() else int(randi() % 900000 + 1000)
		_look_step(nm, pick, sd, slot_pick), "Primary"))

func _look_step(nm: String, biome: String, sd: int, slot_: int) -> void:
	## Who runs the shop: the tamer's hair, face and colours.
	var v := _panel("%s: create your character" % nm, 632, 3)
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
	## Host one of your shops for friends, or join a friend's. 1.9.0: a code of eight letters is all a friend needs, and only the first time: games on this
	## network and shops you have joined before are listed, one press each.
	if Net.on: Net.leave()
	Net.stop_looking(); Net.meet.look_round(true)
	var v := _panel("Play Together", 470)
	v.add_child(UIKit.label("One player hosts. Everyone shares that shop, and each player has their own hero.", "Soft", true))
	var nrow := UIKit.hbox(6); v.add_child(nrow); nrow.add_child(UIKit.label("Your name"))
	var name_edit := LineEdit.new(); name_edit.text = Net.my_name; name_edit.max_length = 14; name_edit.custom_minimum_size.x = 120; nrow.add_child(name_edit)
	v.add_child(UIKit.section("Host"))
	var any := false; var hrow := GridContainer.new(); hrow.columns = 3; hrow.add_theme_constant_override("h_separation", 4); hrow.add_theme_constant_override("v_separation", 4); v.add_child(hrow)
	for s in G.SLOTS:
		var info := G.save_info(s)
		if info.is_empty(): continue
		any = true
		var hb := UIKit.button("Host %s" % String(info.town), func():
			Net.set_name_(name_edit.text); Net.meet.scout(Net.PORT)
			if not G.load_game(s): return
			var err = Net.host_start()
			if err != "": say(err); return
			main.start_game(false)); hb.clip_text = true; hb.custom_minimum_size.x = 140; hb.tooltip_text = "%s, day %d." % [String(info.town), int(info.day)]; hrow.add_child(hb)
	v.add_child(UIKit.note("After that, your code for friends is in the Esc menu.") if any else UIKit.note("No shop to host yet. Start a new game first."))
	v.add_child(UIKit.section("Join"))
	var jrow := UIKit.hbox(6); v.add_child(jrow); jrow.add_child(UIKit.label("Friend's code"))
	var code := LineEdit.new(); code.placeholder_text = "ABCD-EFGH"; code.max_length = 60; code.custom_minimum_size.x = 130; code.tooltip_text = "Your friend finds it in their Esc menu."; jrow.add_child(code)
	var status := UIKit.note(""); status.custom_minimum_size.y = 24; status.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; var jb := UIKit.button("Join", func(): pass, "GoldButton"); jrow.add_child(jb)
	var list := UIKit.vbox(3); v.add_child(list); v.add_child(status)
	var go := func(text: String):
		Net.set_name_(name_edit.text)
		if text.strip_edges() == "": status.text = "Type the code from your friend's Esc menu."; return
		var err: String = Net.join_by(text); status.text = err if err != "" else "Looking for the game..."; jb.text = "Join" if err != "" else "Cancel"
	jb.pressed.connect(func():
		if Net.looking(): Net.leave(); Net.stop_looking(); Net.meet.look_round(true); jb.text = "Join"; status.text = ""
		else: go.call(code.text))
	code.text_submitted.connect(func(t): if not Net.looking(): go.call(t))
	var shown := ["?"]; var fill := func():                          # what can be joined with one press: games on this network, then shops joined before
		if Net.looking(): return
		var rows := []; var had := {}
		for q in Net.games(): had[NetMeet.topic(String(q.code))] = q
		for ip in Net.meet.near:
			var g: Dictionary = Net.meet.near[ip]; var q = had.get(String(g.topic)); rows.append([String(g.n), "%s is playing on your network" % String(g.by), String(q.code) if q != null else ""])
		for q in Net.games():
			if not Net.meet.near.values().any(func(g): return String(g.topic) == NetMeet.topic(String(q.code))): rows.append([String(q.n), "%s's shop (joined before)" % String(q.by), String(q.code)])
		if str(rows) == shown[0]: return
		shown[0] = str(rows); UIKit.clear(list)
		for r in rows.slice(0, 3):
			var row := UIKit.hbox(6); list.add_child(row); var nm := UIKit.label(String(r[0]).substr(0, 18), "Strong"); nm.custom_minimum_size.x = 120; row.add_child(nm)
			var by := UIKit.label(String(r[1]), "Caption"); by.size_flags_horizontal = Control.SIZE_EXPAND_FILL; row.add_child(by); var c9 := String(r[2])
			row.add_child(UIKit.button("Join", func():
				if c9 != "": go.call(c9)
				else: status.text = "The first time, type the code from your friend's Esc menu."; code.grab_focus(), "Small"))
	fill.call(); var tm := Timer.new(); tm.wait_time = 0.6; tm.autostart = true; tm.timeout.connect(fill); v.add_child(tm)
	var on_fail := func(why: String): status.text = why; jb.text = "Join"; Net.meet.look_round(true)
	var on_find := func(text: String): status.text = text
	var on_in := func(new_here: bool):
		if new_here: _join_look()
		else: main.start_game(false)
	Net.failed.connect(on_fail); Net.welcomed.connect(on_in); Net.finding.connect(on_find)
	v.tree_exiting.connect(func():
		if Net.failed.is_connected(on_fail): Net.failed.disconnect(on_fail)
		if Net.welcomed.is_connected(on_in): Net.welcomed.disconnect(on_in)
		if Net.finding.is_connected(on_find): Net.finding.disconnect(on_find)
		if not Net.on: Net.stop_looking()
		Net.meet.look_round(false))

func back_in(code: String) -> void:
	## 1.9.0: the line to the host dropped. The way back is looked for at once, and your hero is as they were.
	var v := _panel("Connection Lost", 380); var status := UIKit.label("Reconnecting...", "", true); v.add_child(status)
	var stop := UIKit.button("Stop", func(): Net.leave(); Net.stop_looking(); _menu(), "GoldButton"); v.add_child(stop)
	var on_find := func(text: String): status.text = text
	var on_fail := func(why: String): status.text = why; stop.text = "OK"
	var on_in := func(_n: bool): main.start_game(false)
	Net.finding.connect(on_find); Net.failed.connect(on_fail); Net.welcomed.connect(on_in)
	v.tree_exiting.connect(func():
		if Net.finding.is_connected(on_find): Net.finding.disconnect(on_find)
		if Net.failed.is_connected(on_fail): Net.failed.disconnect(on_fail)
		if Net.welcomed.is_connected(on_in): Net.welcomed.disconnect(on_in))
	var err: String = Net.find(code)
	if err != "": status.text = err

func _join_look() -> void:
	## The first time in someone's game: who are you?
	var v := _panel("%s: create your character" % String(G.state.town_name), 632, 3)
	var ed := LookEditor.new(new_look); v.add_child(ed)
	var foot := UIKit.hbox(6); v.add_child(foot); foot.add_child(UIKit.spacer())
	foot.add_child(UIKit.button("Join game", func(): G.state.player["look"] = Looks.fix(ed.look); main.start_game(false), "Primary"))

func _load_panel() -> void:
	var v := _panel("Load Game", 430)
	for s in G.SLOTS:
		var info := G.save_info(s); var cd := UIKit.card(0); var row := UIKit.hbox(8); cd[1].add_child(row); v.add_child(cd[0])      # one card for each slot
		var num := UIKit.label(str(s + 1), "Big"); num.custom_minimum_size.x = 16; num.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; row.add_child(num)
		if info.is_empty(): row.add_child(UIKit.label("Empty", "Soft")); continue
		var c := UIKit.vbox(-2); c.size_flags_horizontal = Control.SIZE_EXPAND_FILL; row.add_child(c)
		c.add_child(UIKit.label(String(info.town), "Strong"))
		c.add_child(UIKit.label("Day %d  ·  level %d  ·  %s gold  ·  %s  ·  played %dh %02dm" % [info.day, info.level, Coin.s(info.gold), DB.n(int(info.cards), "card"), int(info.time) / 3600, (int(info.time) % 3600) / 60], "Caption"))
		var lb := UIKit.button("Load", func(): _load(s), "GoldButton"); lb.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(lb)
		if FileAccess.file_exists(G.backup_path(s)):
			var gb := UIKit.button("Undo", func(): G.restore_backup(s); _load_panel(), "Small"); gb.size_flags_vertical = Control.SIZE_SHRINK_CENTER; gb.tooltip_text = "Restore this shop to how it was before friends last joined. Press again to undo that."; row.add_child(gb)
		var db := UIKit.button("Delete", func(): pass, "Small"); db.pressed.connect(func():      # 1.9.0: it asks first
			if db.text == "Delete": db.text = "Sure?"
			else: G.delete_save(s); _load_panel()); db.size_flags_vertical = Control.SIZE_SHRINK_CENTER; db.tooltip_text = "Permanently delete this save."; row.add_child(db)

func _settings() -> void:
	var v := _panel("Settings", 380); v.add_child(SettingsPanel.new())

func _credits() -> void:
	var v := _panel("Credits", 380)
	v.add_child(UIKit.label("TCG Hero", "Title"))
	v.add_child(UIKit.label("A game about running a card shop and digging deep under it.", "", true))
	v.add_child(HSeparator.new())
	v.add_child(UIKit.label("Built with the Godot Engine.", "", true))
	v.add_child(UIKit.label("Typeface: Jersey, by Sarah Cadigan-Fried, used under the SIL Open Font License.", "", true))
	v.add_child(UIKit.label("The pixel art, music and code were made for this game.", "", true))
	v.add_child(UIKit.label("So were the sounds, from real recordings by Versilian Studios and Ben Burnes.", "", true))
	v.add_child(UIKit.label("Birds, water, wind and rain recorded by kvgarlic, gluckose, Falcet, Felix Blume, Lisa Redfern and rubberduck.", "", true))
	v.add_child(UIKit.label("Combat is inspired by Sephiria by TEAM HORAY.", "Soft", true))


class Fan extends Control:
	## Five real cards, a small hand of them low in the right corner so that the view is the picture. 1.10.0: the one you point at comes up large enough to
	## read. A different five each time.
	const R := 150.0
	const PIVOT := Vector2(540, 470)
	const SMALL := 0.40
	const BIG := 0.92
	var cards: Array = []
	var t := 0.0
	var up := -1
	func _ready() -> void:
		set_anchors_preset(Control.PRESET_FULL_RECT); mouse_filter = Control.MOUSE_FILTER_IGNORE
		var pool: Array = DB.species_list.filter(func(q): return CardPic.has(String(q)) and String(DB.species[q].biome) != "boss"); pool.shuffle(); var el := {}
		for q in pool:
			if cards.size() >= 5: break
			if el.has(DB.species[q].element): continue                     # five elements, so the hand is five colours
			el[DB.species[q].element] = true; var c := CardView.new(); c.hints = false; c.show_card({"uid": hash(q) % 9999, "sp": String(q), "v": [2, 3, 4, 3, 1][cards.size()], "mods": [], "lvl": 1, "gen": 0}); c.pivot_offset = Vector2(68, 113); c.scale = Vector2(SMALL, SMALL); c.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR; add_child(c); cards.append([c, 0.0])
	static func rest(i: int) -> float: return deg_to_rad((i - 2) * 13.0)
	static func middle(i: int) -> Vector2: return Vector2(clampf(PIVOT.x + sin(rest(i)) * R, 480.0, 572.0), 246.0)      # where a card's middle is once it has come up
	static func pointed(m: Vector2, was: int, n: int) -> int:
		## Which card the pointer is on, by where the cards lie in the hand and not by where they are at the moment. 1.13.0: it went by the card itself, which
		## moves out from under the pointer as it comes up: near the outer edge of either end one it came up, was lost, went down and came up again, for ever.
		var d := m - PIVOT; var a := atan2(d.x, -d.y); var best := -1; var bo := deg_to_rad(10.5)
		if d.length() > R - 62.0 and d.length() < R + 47.0:
			for i in n: var o := absf(a - rest(i)) - (0.02 if i == was else 0.0); if o < bo: bo = o; best = i
		if best < 0 and was >= 0 and Rect2(middle(was) - Vector2(68, 113) * BIG, Vector2(136, 226) * BIG).has_point(m): best = was      # reading the one that is up
		return best
	func _process(dt: float) -> void:
		t += dt; var m := get_local_mouse_position(); var was := up; up = -1
		if t > 0.9 and is_visible_in_tree(): up = pointed(m, was, cards.size())
		if up != was and up >= 0: Sfx.play("card", 0.35)
		for i in cards.size():
			var c: CardView = cards[i][0]; cards[i][1] = move_toward(float(cards[i][1]), 1.0 if i == up else 0.0, dt * 6.0); var l := smoothstep(0.0, 1.0, float(cards[i][1])); var deal := 1.0 - pow(1.0 - clampf((t - 0.15 - i * 0.09) / 0.55, 0.0, 1.0), 3.0)
			var a := deg_to_rad((i - 2) * 13.0 + sin(t * 0.7 + i * 0.8) * 1.0) * deal; var ctr := PIVOT + Vector2(sin(a), -cos(a)) * R + Vector2(0, (1.0 - deal) * 120.0 + sin(t * 0.9 + i) * 1.0)
			ctr = ctr.lerp(middle(i), l); var k := lerpf(SMALL, BIG, l); c.scale = Vector2(k, k)
			c.position = ctr - c.pivot_offset; c.rotation = a * (1.0 - l); c.z_index = 1 if l > 0.05 else 0


class Under extends CutView:
	## The title of the digging version: the shop in the evening. Leave it alone, and the lift takes you down past every layer to the bottom, and up again.
	const REST := 7.0; const PACE := 34.0
	var at := 0.0; var wait := REST; var way := 1.0; var pace := 0.0; var shade: Control
	func _ready() -> void:
		var hh := Looks.figure(Looks.fix({}), [0, 0, 0], true); Looks.pose(hh, 17); ride(hh); cage = CutView.stop_at(0); king = true
		shade = Control.new(); shade.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_child(shade); shade.draw.connect(func(): for y in 20: shade.draw_rect(Rect2(0, y * 6, 640, 6), Color(0.04, 0.02, 0.10, 0.62 * (1.0 - y / 20.0) * clampf(cam / 200.0, 0.0, 1.0))))
	func _process(dt: float) -> void:
		var low: float = float(CutView.info().h) - 360.0
		if wait > 0.0: wait -= dt; pace = move_toward(pace, 0.0, dt * 40.0)
		else:
			var left: float = (low - at) if way > 0.0 else at; pace = move_toward(pace, minf(PACE if way > 0.0 else 330.0, maxf(5.0, left * 0.9)), dt * (16.0 if way > 0.0 else 120.0)); at = clampf(at + way * pace * dt, 0.0, low)
			if left < 1.0: wait = REST * (1.0 if way < 0.0 else 0.8); way = -way; pace = 0.0
		cam = at; cage = clampf(at + 236.0, CutView.stop_at(0), CutView.stop_at(DigThemes.LAST)); super(dt); shade.queue_redraw()

class Vista extends Control:
	## The view, in layers that slide a little against one another with the pointer: sky, mountains, the city, the fields, the brow of the hill.
	## On the hill the hero looks out with a fox beside them; stars twinkle, windows go on and off, and the blimp crosses the sunset.
	var t := 0.0
	var fig: Node2D
	var look := Vector2.ZERO
	func _ready() -> void:
		set_anchors_preset(Control.PRESET_FULL_RECT); mouse_filter = Control.MOUSE_FILTER_IGNORE
		fig = Looks.figure(Looks.fix({}), [0, 0, 0], true); add_child(fig); Looks.pose(fig, 34)
	func _process(dt: float) -> void:
		t += dt; look = look.lerp(((get_local_mouse_position() - Vector2(320, 180)) / Vector2(320, 180)).clamp(-Vector2.ONE, Vector2.ONE), minf(1.0, dt * 2.5)); queue_redraw()
	func _shadow(cx: int, cy: int, w: int) -> void:
		## A contact shadow: rows of the shadow colour at one alpha, an ellipse w wide and a third as tall.
		var h := maxi(2, w / 3); var col := Color(0.05, 0.04, 0.08, 0.45)
		for r in h:
			var k := 1.0 - pow((r + 0.5 - h / 2.0) / (h / 2.0), 2.0); var hw := int(roundf(w / 2.0 * sqrt(maxf(k, 0.0))))
			if hw > 0: draw_rect(Rect2(cx - hw, cy - h / 2 + r, hw * 2, 1), col)
	func _draw() -> void:
		draw_texture(DB.t("ui/title_sky"), Vector2.ZERO)
		for i in 26:                                                    # stars that come and go
			var s := hash(i * 77 + 5); var p := Vector2(s % 640, (s / 640) % 96); var a := maxf(0.0, sin(t * (0.6 + (s % 7) * 0.13) + i))
			draw_rect(Rect2(p, Vector2.ONE), Color(0.82, 0.88, 1.0, a)); if i % 5 == 0: draw_rect(Rect2(p - Vector2(1, 0), Vector2(3, 1)), Color(0.7, 0.8, 1.0, a * 0.6)); draw_rect(Rect2(p - Vector2(0, 1), Vector2(1, 3)), Color(0.7, 0.8, 1.0, a * 0.6))
		var bx := fposmod(300.0 + t * 7.0, 760.0) - 60.0
		draw_texture(DB.t("ui/title_far"), Vector2(-30 - look.x * 3.0, 0).round())
		draw_texture(DB.t("ui/title_blimp"), Vector2(roundf(bx), 128.0 + roundf(sin(t * 0.9))))
		var cx := roundf(-30 - look.x * 6.0); draw_texture(DB.t("ui/title_city"), Vector2(cx, 0))
		for i in 9:                                                     # a few windows go dark and light again
			var s := hash(i * 31 + 9); if sin(t * 0.35 + (s % 60)) > 0.55: continue
			draw_rect(Rect2(cx + 250 + s % 280, 214 + (s / 300) % 24, 2, 3), Color("ffdc78"))
		for i in 5:                                                     # smoke off the chimneys, drifting with the evening air
			var s := hash(i * 53 + 3); var bx2 := cx + 236.0 + s % 300; var by := 206.0 + (s / 300) % 18
			for q in 6: var k := fposmod(t * 0.16 + q / 6.0 + i * 0.17, 1.0); draw_rect(Rect2(Vector2(bx2 + k * 16.0 + sin(t + q + i) * 1.5, by - k * 30.0).round(), Vector2(1 + int(k * 3.0), 1 + int(k * 2.0))), Color(0.80, 0.66, 0.82, 0.42 * (1.0 - k)))
		for i in 9:                                                     # birds circling the clock tower
			var an := t * (0.55 + i * 0.02) + i * 0.9; var bp := Vector2(cx + 385.0 + cos(an) * (44.0 + i * 5.0), 132.0 + sin(an * 1.3) * 9.0 + i * 2.0).round(); var wing: bool = sin(t * 11.0 + i * 2.0) > 0.0
			draw_rect(Rect2(bp, Vector2.ONE), Color("2c1252")); draw_rect(Rect2(bp + Vector2(-2, -1 if wing else 1), Vector2(2, 1)), Color("2c1252")); draw_rect(Rect2(bp + Vector2(1, -1 if wing else 1), Vector2(2, 1)), Color("2c1252"))
		var fs := fposmod(t, 11.0)
		if fs < 0.7: var q0 := Vector2(120.0 + hash(int(t / 11.0)) % 300, 20.0 + hash(int(t / 11.0) + 9) % 40); for q in 14: draw_rect(Rect2((q0 + Vector2(fs * 190.0 - q * 3.0, fs * 62.0 - q)).round(), Vector2(2, 1)), Color(1, 1, 0.92, (1.0 - q / 14.0) * (1.0 - fs / 0.7)))
		draw_texture(DB.t("ui/title_mid"), Vector2(-60 - look.x * 11.0, 0).round())
		var fx := roundf(-80 - look.x * 18.0); draw_texture(DB.t("ui/title_front"), Vector2(fx, 0)); var hx := fx + 404.0; var hy := 318.0
		_shadow(int(hx), int(hy), 16); _shadow(int(hx) - 24, int(hy) + 2, 20); fig.position = Vector2(hx, hy)
		draw_texture_rect(DB.creature_frame("burrow_fox", 0, int(t * 1.6) % 2), Rect2(hx - 40, hy - 21, 32, 32), false)
