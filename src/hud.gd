class_name Hud
extends CanvasLayer
## Everything drawn over the world: bars, clock, minimap, prompts, notices and windows.

var world
var root: Control
var holder: CenterContainer
var window: Control = null
var paused := false
var hp_bar: ProgressBar; var mp_bar: ProgressBar; var xp_bar: ProgressBar
var fed_icon: TextureRect; var food_bar: ProgressBar; var hp_lbl: Label; var lv_lbl: Label; var gold_lbl: Label; var purse_lbl: Label; var money: MoneyView; var clock_lbl: Label; var zone_lbl: Label
var pips: Control; var mini: Control; var prompt: Label; var hint: Label; var place_lbl: Label; var place_sub: Label; var place_tw: Tween
var tip_box: PanelContainer; var tip_label: Label; var tip_queue := []; var tip_t := 0.0
var toasts: VBoxContainer; var quest_t: Label; var quest_d: Label
var slots := {}
var save_t := 0.0
var dim: ColorRect
var death: Label
var top_right: PanelContainer
var top_min := Vector2.ZERO
var boss_box: VBoxContainer
var boss_bar: ProgressBar
var boss_lbl: Label
var quest_panel: PanelContainer
var aims: Aims           # 1.14.0: the next travel tool and the Grand Card Hall, under the task
var sky: Control
var status_lbl: Label
var drops := []
var sky_layer: CanvasLayer      # 0.92.0: the layer weather is drawn on: under the world's light map, so rain at night is night rain; glowing spores and motes above it
var splash := []                # 0.92.0: raindrops breaking on the ground: [x, y, age]
var quest_show := 0.0     # the task line glows for a moment when the task changes
var news_queue := []      # notices that can wait: shown one at a time, with a pause between them, and only when nothing else is up
var news_gap := 0.0
var task_t := 0.0
var morn_t := 1.0; var quiet_n := 0
func _morning() -> void:
	## 1.26.0: once a day, for everybody who plays: what the shop is short of and what to do next, as soon as there is a quiet moment for it. The first day has none.
	if (G.has_meta("bot") and not Morning.in_test) or G.state.is_empty() or G.has_meta("yard") or world == null or world.player == null: return
	if not G.state.player.has("morning") or int(G.state.day) < 2: Morning.mark_seen()
	var news: bool = (G.state.has("news380") or G.state.has("news2000")) and not Net.client()
	if Morning.seen() and not news: return
	var p = world.player; quiet_n = 0 if blocking() or world.sleeping or p.dead or not toasts.visible or world.foe_near(p.position, 260.0) or boss_box.visible else quiet_n + 1
	if quiet_n < 2: return
	quiet_n = 0
	if news: open(NewsWindow.new(self)); G.state.erase("news2000" if G.state.has("news2000") else "news380")      # an older save, opened for the first time since: what is different now (the newest first)
	else: Morning.mark_seen(); open(MorningWindow.new(self))
func _task_text() -> String:
	var here: String = world.task_here() if world != null else ""
	return here if here != "" else G.goal_now(world.town.queue.size() if world != null and world.town != null else 0)
var move_icon: MoveIcon   # the weapon's own move, on the right button
var skill_icons := []     # the five abilities on the bar
var rep_lbl: Label; var rep_bar: ProgressBar; var rep_t := 0.0
var tl_box: Control; var dock_box: Control; var pdock_box: Control
var belt_off := false               # 1.27.0: the bar is shown as put away (the hero is indoors)
var ui_k := 1.0          # the size the heads-up display and its windows are drawn at
var rep_row: Control; var prompt_row: Control; var prompt_key: Control; var prompt_key2: Control; var prompt2: Label; var prompt_key3: Control; var prompt3: Label      # 0.90.0
var spend: Spend
var calm := 1.0          # 0.90.0: how far the vitals and the action bar have faded back (1: fully shown)
var status_box: HBoxContainer; var status_key := ""      # 0.90.0: what is on you, as icons
var map_was := true
var treasure: Treasure           # 1.7.0: the big moment for a special find
func find_gear(id: String) -> void:
	var it := GearUI.info(id); var z := String(it.zone); var g := int(it.grade); var from := "%s, from %s" % [String(it.sub), String(DB.BIOME[z].name)] if z != "" else String(it.sub)
	for q in Knacks.about(id): if String(it.slot) != "weapon" and String(q[0]) != "": from = String(q[1]); break      # 1.12.0: its power, or else its first modifier
	if from.begins_with(String(it.sub)) and not (it.mods as Array).is_empty(): from = ". ".join((it.mods as Array).slice(0, 2)) + "."
	var a := String(it.abil); var nd := Abil.need_words(id)               # 2.2.0: the first thing to know of a piece of armor is its ability, and of any piece whether you can use it
	if a != "": from = "%s, level %d" % [String(DB.SKILLS[a].name), int(it.level)] + (". Needs %s." % nd if nd != "" else "")
	elif G.equip_why(id) != "": from = "Needs %s. You have %d." % [nd, G.stat_total(String(Abil.need(id).stat))]
	treasure.show_find({"tex": GearUI.icon_tex(id), "name": String(it.name), "sub": from, "col": DB.ZONE_COL.get(z, DB.GEAR_COL[clampi(g, 1, 6)]), "tier": clampi(2 + int(it.rank), 2, 5) if z != "" else clampi(g, 1, 5)})
func find_essence(_b: String, g: int) -> void:
	if g >= 2: treasure.show_find({"tex": UIKit.kit("jar_%d" % g), "name": "%s essence" % String(DB.ESSENCE[g]), "sub": "%d teach%s you a new %s card" % [Learn.need(g - 1), "es" if Learn.need(g - 1) == 1 else "", String(DB.ESSENCE[g])], "col": DB.RARITY_COL[g - 1], "tier": g})
func find_card(c: Dictionary) -> void:
	treasure.show_find({"card": c, "name": G.inst_name(c), "sub": "A card for your binder", "col": DB.RARITY_COL[clampi(int(c.get("v", 0)), 0, 4)], "tier": clampi(int(c.get("v", 0)) + 1, 1, 5)})
func find_thing(icon: String, name_: String, words: String, tier := 4) -> void: treasure.show_find({"tex": DB.icon24(icon), "name": name_, "sub": words, "col": Color("ffd04a"), "tier": tier})
func find_relic(b: String) -> void:
	treasure.show_find({"tex": UIKit.sprite("map_marks", "boss_done_big") if DB.icon24("relic") == null else DB.icon24("relic"), "name": String(DB.RELICS[b][0]), "sub": String(DB.RELICS[b][1]), "col": Color("ffd04a"), "tier": 5})
var decor = null         # 0.93.0: the Decorate screen, while it is open
var bits := []           # the pieces of the heads-up display that step aside while a window is open

func _init() -> void:
	layer = 10; process_mode = Node.PROCESS_MODE_ALWAYS

func _ready() -> void:
	root = Control.new(); root.set_anchors_preset(Control.PRESET_FULL_RECT); root.theme = DB.theme; root.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_child(root)
	sky = Control.new(); sky.set_anchors_preset(Control.PRESET_FULL_RECT); sky.mouse_filter = Control.MOUSE_FILTER_IGNORE; sky.draw.connect(_draw_sky)
	sky_layer = CanvasLayer.new(); sky_layer.layer = 1; add_child(sky_layer); sky_layer.add_child(sky)      # 0.92.0: weather falls in the world's light (under the light map at layer 2), not over the HUD's
	for i in 150: drops.append(Vector3(randf() * 700.0, randf() * 400.0, randf()))
	# 0.90.0: the heads-up display, made over. Vitals top left (a brass level medallion with experience round its rim, health with its figure
	# in it, mana and dash, the food bowl); the task under them as one line; the compass top right (gold, day and time, the place, and the
	# round map); the action bar bottom centre with its keys on it; the prompt above it as a key and a few words. See UI_DESIGN.md.
	var tl := Vitals.new(); tl.hud = self; tl.position = Vector2(4, 4); tl.size = Vector2(170, 47); tl.custom_minimum_size = tl.size; tl.mouse_filter = Control.MOUSE_FILTER_IGNORE; root.add_child(tl); bits.append(tl); tl_box = tl
	hp_bar = _hud_bar(UIKit.BAR_RED, Vector2(42, 6), Vector2(116, 9)); hp_bar.visible = false; tl.add_child(hp_bar)      # 1.7.0: Vitals draws the bars itself (with what a blow has just taken still showing pale); these keep the figures
	hp_lbl = UIKit.label("", "Light"); hp_lbl.add_theme_font_size_override("font_size", 11); hp_lbl.add_theme_constant_override("outline_size", 3); hp_lbl.add_theme_color_override("font_outline_color", UIKit.NIGHT); hp_lbl.remove_theme_constant_override("shadow_offset_x")
	hp_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT; hp_lbl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER; hp_lbl.position = Vector2(47, 2); hp_lbl.size = Vector2(104, 16); hp_lbl.mouse_filter = Control.MOUSE_FILTER_IGNORE; tl.add_child(hp_lbl)
	mp_bar = _hud_bar(UIKit.BAR_BLUE, Vector2(42, 19), Vector2(80, 6)); mp_bar.visible = false; tl.add_child(mp_bar)
	pips = Control.new(); pips.position = Vector2(132, 17); pips.size = Vector2(32, 10); pips.custom_minimum_size = pips.size; pips.draw.connect(_draw_pips); pips.mouse_filter = Control.MOUSE_FILTER_IGNORE; tl.add_child(pips)
	fed_icon = UIKit.icon_rect("food"); fed_icon.mouse_filter = Control.MOUSE_FILTER_STOP; fed_icon.position = Vector2(42, 25); fed_icon.size = Vector2(16, 16); tl.add_child(fed_icon)      # 0.76.0: lit when you have eaten today
	food_bar = _hud_bar(UIKit.BAR_FOOD, Vector2(60, 31), Vector2(40, 5)); food_bar.mouse_filter = Control.MOUSE_FILTER_IGNORE; tl.add_child(food_bar)      # 0.82.0: the food bar
	xp_bar = UIKit.bar("bar_xp", 30, 4); xp_bar.visible = false; tl.add_child(xp_bar)      # experience is the arc round the medallion (Vitals draws it); the bar is kept for anything that reads it
	lv_lbl = UIKit.label("", "Gold"); lv_lbl.visible = false; tl.add_child(lv_lbl)
	spend = Spend.new(); spend.hud = self; spend.position = Vector2(27, -2); spend.size = Vector2(17, 17); spend.visible = false; tl.add_child(spend)      # 1.10.1: points nobody has spent yet
	tl.tooltip_text = ""
	var tr := PanelContainer.new(); tr.add_theme_stylebox_override("panel", UIKit.box(Color(0, 0, 0, 0), Color(0, 0, 0, 0), 0, 5, 1)); root.add_child(tr); tr.position = Vector2(480, 4); top_right = tr; bits.append(tr); tr.mouse_filter = Control.MOUSE_FILTER_PASS
	var v2 := UIKit.vbox(-3); tr.add_child(v2)
	money = MoneyView.new(true); money.mouse_filter = Control.MOUSE_FILTER_STOP; v2.add_child(money); gold_lbl = money.shop_lbl; purse_lbl = money.purse_lbl      # 0.92.11: the shop's gold and your purse, each on its own named line
	clock_lbl = UIKit.label("", "CaptionLight"); clock_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT; v2.add_child(clock_lbl)
	zone_lbl = UIKit.label("", "Light"); zone_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT; zone_lbl.add_theme_font_size_override("font_size", 13); v2.add_child(zone_lbl)
	var rr := UIKit.hbox(3); rr.alignment = BoxContainer.ALIGNMENT_END; v2.add_child(rr); rep_lbl = UIKit.label("", "LightWarn"); rep_lbl.add_theme_font_size_override("font_size", 12); rr.add_child(rep_lbl); rep_bar = UIKit.bar("bar_xp", 40, 4); rep_bar.size_flags_vertical = Control.SIZE_SHRINK_CENTER; rep_bar.visible = false; rr.add_child(rep_bar)      # 0.90.0: only when a goal waits to be claimed
	rep_row = rr
	for l in [zone_lbl, clock_lbl, rep_lbl] + money.find_children("*", "Label", true, false): l.add_theme_constant_override("outline_size", 4); l.add_theme_color_override("font_outline_color", UIKit.NIGHT)      # 1.7.0: no box: the words stand on the world, each with a dark edge
	v2.move_child(zone_lbl, 0); zone_lbl.add_theme_font_override("font", DB.fonts["Jersey15-Regular"]); zone_lbl.add_theme_font_size_override("font_size", 15)
	mini = Control.new(); mini.custom_minimum_size = Vector2(62, 62); mini.size = Vector2(62, 62); mini.position = Vector2(640 - 66, 4); mini.draw.connect(_draw_mini); mini.mouse_filter = Control.MOUSE_FILTER_IGNORE; root.add_child(mini); bits.append(mini)
	var q := PanelContainer.new(); q.add_theme_stylebox_override("panel", UIKit.piece("hud_task", 8, 5, 14, 6, 6, 1, 13, 4)); q.custom_minimum_size = Vector2(0, 0); q.position = Vector2(4, 48); root.add_child(q); q.mouse_filter = Control.MOUSE_FILTER_STOP
	quest_panel = q; bits.append(q); root.add_child(InkCard.new(self))      # 1.29.0: and under it, while it is being learned, how ink is made
	var qv := UIKit.vbox(2); q.add_child(qv); var qh := UIKit.hbox(4); qv.add_child(qh); aims = Aims.new(); aims.visible = false; qv.add_child(aims); var pin := Control.new(); pin.custom_minimum_size = Vector2(5, 9); pin.size_flags_vertical = Control.SIZE_SHRINK_BEGIN; pin.mouse_filter = Control.MOUSE_FILTER_IGNORE
	pin.custom_minimum_size = Vector2(9, 9); pin.draw.connect(func(): pin.draw_texture(UIKit.kit("pin_red"), Vector2(-1, 4))); qh.add_child(pin)
	quest_t = UIKit.label("", "Strong", true); quest_t.add_theme_font_size_override("font_size", 13); quest_t.add_theme_constant_override("line_spacing", -4); quest_t.custom_minimum_size.x = 112; quest_t.size = Vector2(112, 0); qh.add_child(quest_t); quest_d = UIKit.label("", "CaptionLight", true); quest_d.visible = false      # the task, in a few words, always there at the left; the long version is in the journal and in this line's tooltip
	var dock := CenterContainer.new(); dock.position = Vector2(0, 326); dock.size = Vector2(640, 32); dock.mouse_filter = Control.MOUSE_FILTER_IGNORE; root.add_child(dock); bits.append(dock); dock_box = dock
	var belt := PanelContainer.new(); belt.add_theme_stylebox_override("panel", UIKit.piece("hud_belt", 12, 6, 12, 6, 11, 2, 11, 3, true)); belt.mouse_filter = Control.MOUSE_FILTER_IGNORE; dock.add_child(belt); var belt_row := UIKit.hbox(5); belt_row.mouse_filter = Control.MOUSE_FILTER_IGNORE; belt.add_child(belt_row)
	var hb := UIKit.hbox(5); belt_row.add_child(hb)
	for s in [["weapon", "sword", G.key_name("tools")], ["potion", "potion", G.key_name("potion")], ["essence", "essence", ""]]:
		var cell := Control.new(); cell.custom_minimum_size = Vector2(24, 24); cell.mouse_filter = Control.MOUSE_FILTER_STOP; hb.add_child(cell)
		var p := PanelContainer.new(); p.add_theme_stylebox_override("panel", UIKit.piece("hud_pouch", 4, 4, 4, 4, 0, 0, 0, 0)); p.size = Vector2(24, 24); p.mouse_filter = Control.MOUSE_FILTER_IGNORE; cell.add_child(p)
		var ic := UIKit.icon_rect(s[1]); cell.add_child(ic); ic.position = Vector2(4, 4); ic.size = Vector2(16, 16)
		var n := UIKit.label("", "Light"); n.add_theme_font_size_override("font_size", 11); n.add_theme_constant_override("outline_size", 3); n.add_theme_color_override("font_outline_color", UIKit.NIGHT); n.remove_theme_constant_override("shadow_offset_x")
		n.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT; n.position = Vector2(-8, 11); n.size = Vector2(31, 13); n.mouse_filter = Control.MOUSE_FILTER_IGNORE; cell.add_child(n)
		if String(s[2]) != "": var kc := GameWindow.keycap(String(s[2]).left(1)); kc.position = Vector2(-3, -5); kc.mouse_filter = Control.MOUSE_FILTER_IGNORE; cell.add_child(kc)
		cell.tooltip_text = {"weapon": "What you hold  (%s: tools or weapon, %s: another weapon)" % [G.key_name("tools"), G.key_name("swap")], "potion": "Potions  (press %s to drink)" % G.key_name("potion"), "essence": "Essence you are carrying"}[s[0]]
		slots[s[0]] = [ic, n, s[2]]
	var bsep := ColorRect.new(); bsep.color = Color("411907"); bsep.custom_minimum_size = Vector2(1, 18); bsep.size_flags_vertical = Control.SIZE_SHRINK_CENTER; belt_row.add_child(bsep)
	var sb := UIKit.hbox(3); belt_row.add_child(sb)                      # the ability bar, beside the belt
	move_icon = MoveIcon.new(); sb.add_child(move_icon); var bsep2: ColorRect = bsep.duplicate(); var gap := MarginContainer.new(); for mg in ["margin_left", "margin_right"]: gap.add_theme_constant_override(mg, 2)
	gap.mouse_filter = Control.MOUSE_FILTER_IGNORE; gap.add_child(bsep2); sb.add_child(gap)      # 2.2.1: a line between the weapon's own move and the five abilities: the move was taken for a sixth
	for i in G.BAR:
		var ic := SkillIcon.new().setup("", 24); ic.key = str(i + 1); ic.place = String(Abil.PLACES[i]); ic.mouse_filter = Control.MOUSE_FILTER_STOP; sb.add_child(ic); skill_icons.append(ic)
	var pdock := CenterContainer.new(); pdock.position = Vector2(0, 306); pdock.size = Vector2(640, 20); pdock.mouse_filter = Control.MOUSE_FILTER_IGNORE; root.add_child(pdock); pdock_box = pdock
	var prow := PanelContainer.new(); prow.add_theme_stylebox_override("panel", UIKit.glass_box(4, 2)); prow.mouse_filter = Control.MOUSE_FILTER_IGNORE; pdock.add_child(prow); prompt_row = prow
	var ph := UIKit.hbox(4); ph.mouse_filter = Control.MOUSE_FILTER_IGNORE; prow.add_child(ph)
	prompt_key = GameWindow.keycap(G.key_name("interact")); ph.add_child(prompt_key)
	prompt = UIKit.label("", "Light"); prompt.add_theme_font_size_override("font_size", 13); prompt.visible = false; ph.add_child(prompt)
	prompt_key2 = GameWindow.keycap(G.key_name("work")); ph.add_child(prompt_key2); prompt2 = UIKit.label("Work by hand", "Light"); prompt2.add_theme_font_size_override("font_size", 13); ph.add_child(prompt2)
	prompt_key3 = GameWindow.keycap(G.key_name("tools")); ph.add_child(prompt_key3); prompt3 = UIKit.label("", "Light"); prompt3.add_theme_font_size_override("font_size", 13); ph.add_child(prompt3); prompt_key3.visible = false; prompt3.visible = false
	# 0.78.0: the name of a place, said once when you first come to it: large, in the upper middle of the screen, and gone in a few seconds
	place_lbl = UIKit.label("", "LightTitle"); place_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; place_lbl.position = Vector2(120, 70); place_lbl.size = Vector2(400, 24); place_lbl.mouse_filter = Control.MOUSE_FILTER_IGNORE; place_lbl.modulate.a = 0.0
	root.add_child(ShopBell.new(self))
	place_lbl.add_theme_constant_override("outline_size", 5); place_lbl.add_theme_color_override("font_outline_color", UIKit.NIGHT); root.add_child(place_lbl)
	place_sub = UIKit.label("", "CaptionLight"); place_sub.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; place_sub.position = Vector2(120, 94); place_sub.size = Vector2(400, 14); place_sub.mouse_filter = Control.MOUSE_FILTER_IGNORE; place_sub.modulate.a = 0.0
	place_sub.add_theme_constant_override("outline_size", 4); place_sub.add_theme_color_override("font_outline_color", UIKit.NIGHT); root.add_child(place_sub)
	feed_box = Control.new(); feed_box.position = Vector2(6, 236); feed_box.size = Vector2(150, 64); feed_box.mouse_filter = Control.MOUSE_FILTER_IGNORE; feed_box.draw.connect(_draw_feed); root.add_child(feed_box)
	status_lbl = UIKit.label("", "Light"); status_lbl.add_theme_font_size_override("font_size", 12); status_lbl.position = Vector2(84, 30); root.add_child(status_lbl); bits.append(status_lbl)
	status_box = UIKit.hbox(2); status_box.mouse_filter = Control.MOUSE_FILTER_IGNORE; root.add_child(status_box); bits.append(status_box)
	hint = UIKit.label("", "Gold"); hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; hint.size = Vector2(400, 14); hint.position = Vector2(120, 48); root.add_child(hint)
	toasts = UIKit.vbox(3); toasts.position = Vector2(640 - 204, 74); toasts.custom_minimum_size.x = 200; toasts.alignment = BoxContainer.ALIGNMENT_BEGIN; toasts.mouse_filter = Control.MOUSE_FILTER_IGNORE; root.add_child(toasts)
	dim = ColorRect.new(); dim.color = Color(UIKit.NIGHT, 0.70); dim.set_anchors_preset(Control.PRESET_FULL_RECT); dim.visible = false; root.add_child(dim)
	death = UIKit.label("You were knocked out", "TitleLight"); death.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; death.size = Vector2(640, 24); death.position = Vector2(0, 150); death.visible = false; root.add_child(death)
	boss_box = UIKit.vbox(-1); boss_box.position = Vector2(195, 4); boss_box.visible = false; root.add_child(boss_box)
	boss_lbl = UIKit.label("", "TitleLight"); boss_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; boss_lbl.custom_minimum_size.x = 250; boss_lbl.add_theme_constant_override("outline_size", 4); boss_lbl.add_theme_color_override("font_outline_color", UIKit.NIGHT); boss_box.add_child(boss_lbl)
	var bframe := PanelContainer.new(); bframe.add_theme_stylebox_override("panel", UIKit.piece("hud_boss", 18, 5, 18, 5, 12, 4, 12, 4)); bframe.mouse_filter = Control.MOUSE_FILTER_IGNORE; boss_box.add_child(bframe)      # 0.90.0: the bar in a frame of its own
	boss_bar = _hud_bar(UIKit.BAR_RED, Vector2.ZERO, Vector2(246, 9)); bframe.add_child(boss_bar)
	treasure = Treasure.new(); root.add_child(treasure)
	holder = CenterContainer.new(); holder.set_anchors_preset(Control.PRESET_FULL_RECT); holder.mouse_filter = Control.MOUSE_FILTER_IGNORE; root.add_child(holder)
	tip_box = PanelContainer.new(); tip_box.theme_type_variation = "Dark"; tip_box.mouse_filter = Control.MOUSE_FILTER_STOP; tip_box.visible = false; root.add_child(tip_box)
	tip_box.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND; tip_box.tooltip_text = "Click or press X to close. You can read old tips under Goals, Story."
	tip_box.gui_input.connect(func(ev): if ev is InputEventMouseButton and ev.pressed: dismiss())
	var th := UIKit.hbox(5); th.mouse_filter = Control.MOUSE_FILTER_IGNORE; tip_box.add_child(th); var tic := UIKit.icon_rect("book"); tic.mouse_filter = Control.MOUSE_FILTER_IGNORE; th.add_child(tic); var tv := UIKit.vbox(0); tv.mouse_filter = Control.MOUSE_FILTER_IGNORE; th.add_child(tv)
	tip_label = UIKit.label("", "Light", true); tip_label.add_theme_font_size_override("font_size", 13); tip_label.custom_minimum_size.x = 220; tv.add_child(tip_label)      # 0.90.0: no "Tip" heading and no "X or click to close" line: the book says what it is, the tooltip how to close it
	var tx := GameWindow.keycap("X"); tx.mouse_filter = Control.MOUSE_FILTER_IGNORE; tx.size_flags_vertical = Control.SIZE_SHRINK_BEGIN; th.add_child(tx)
	G.tip_shown.connect(func(text):
		tip_queue.append(text)
		while tip_queue.size() > 2: tip_queue.pop_front())                 # never a backlog: older ones are in the journal
	tip_queue.append_array(G.tips_wait.slice(-2)); G.tips_wait = []
	G.toast.connect(toast); G.news.connect(func(text, icon): news_queue.append([text, icon]); news_queue = news_queue.slice(-3)); G.journal_changed.connect(_quest); _quest(); G.ranked_up.connect(func(r: int): Ranks.found(self, r))
	G.settings_changed.connect(_lay); _lay()

func _lay() -> void:
	## The UI size setting. Each piece shrinks toward the edge of the screen it sits on; windows shrink toward the middle.
	var k := G.ui_scale(); ui_k = k; var sc := Vector2(k, k)
	for c in [tl_box, top_right, mini, quest_panel, dock_box, pdock_box, feed_box, status_lbl, hint, toasts, boss_box, tip_box]: c.scale = sc
	toasts.position = Vector2(636.0 - 200.0 * k, 4.0 + 70.0 * k); mini.position = Vector2(636.0 - 62.0 * k, 4.0); _lay_right()
	quest_panel.position = Vector2(4, 4.0 + 50.0 * k)
	status_lbl.position = Vector2(4.0 + 6.0 * k, 4.0 + 40.0 * k)
	dock_box.pivot_offset = Vector2(320, 32); dock_box.position.y = 326.0
	pdock_box.pivot_offset = Vector2(320, 20); pdock_box.position.y = 336.0 - 34.0 * k
	feed_box.pivot_offset = Vector2(0, 64); feed_box.position.y = 294.0 - 58.0 * k
	hint.pivot_offset = Vector2(200, 0); hint.position.y = 4.0 + 44.0 * k
	boss_box.pivot_offset = Vector2(125, 0); boss_box.position.y = 4.0 if k <= 1.0 else 6.0 + 50.0 * k      # 1.9.0: larger than normal there is no room for it between the vitals and the compass: it goes under them
	for pl in [[place_lbl, 70.0], [place_sub, 94.0]]: pl[0].pivot_offset = Vector2(200, 0); pl[0].scale = sc if k > 1.0 else Vector2.ONE; pl[0].position.y = float(pl[1]) if k <= 1.0 else 212.0 + (float(pl[1]) - 70.0) * k      # the notices reach the middle then, so the name comes up lower
	DB.theme.set_font_size("font_size", "TooltipLabel", roundi(13.0 * maxf(1.0, k)))
	_size_window()

func _lay_right() -> void:
	## The compass: gold, the day and the place, hard against the round map at the top right, whatever their width.
	var k := ui_k; top_right.reset_size(); top_right.position = Vector2(636.0 - (65.0 * k if map_was else 0.0) - top_right.size.x * k, 4.0)
	toasts.position = Vector2(636.0 - 200.0 * k, maxf(4.0 + 70.0 * k, 4.0 + (top_right.size.y + 3.0) * k))      # 0.92.11: notices start under the compass, however many lines it has

func _slide(dt: float) -> void:
	## A window's height is only known once it has been laid out, and changes with its page.
	if window.size != _sized: _sized = window.size; _size_window()
	else: Slide.step(holder, window, dt)
var _sized := Vector2.ZERO

func _size_window() -> void:
	## A window follows the UI size, except the ones that take the whole screen (a bench task, a pack being opened).
	var full: bool = window != null and window.custom_minimum_size.x >= 640.0 and window.custom_minimum_size.y >= 360.0 and not (window is MenuWindow and ui_k > 1.0)      # the hero's book fills the screen as it is; larger, it slides
	var kw := 1.0 if full else (ui_k if window == null else Slide.pick(window.size.max(window.custom_minimum_size), ui_k, window is RingWindow))
	holder.pivot_offset = Vector2(320, 180); holder.scale = Vector2(kw, kw); Slide.step(holder, window, -1.0)

func setup() -> void:
	if not G.offline_report.is_empty(): _offline()

func blocking() -> bool: return window != null or paused or decor != null or DoorFade.busy() or (world.town != null and world.town.placing != "")
func open_decor() -> void:
	## 0.93.0: the Decorate screen: the shop in view, the pieces in a tray along the bottom.
	if decor != null or world == null or not world.in_shop(): return
	if window != null: close_window()
	if world.town.placing != "": world.town.stop_placing()
	hint.text = ""; decor = DecorScreen.new(self); root.add_child(decor)
var first_wait := 0.0
func window_open() -> bool: return window != null
func doing() -> String:
	## 1.9.0: what this player is busy with, for the others here to read under their name: nobody has to wonder why a friend stands still.
	if world != null and world.sleeping: return "Asleep"
	if decor != null: return "Decorating"
	if window is RingWindow: return "Playing cards"
	if window is WorkWindow: return "Working"
	if window is SaleWindow: return "Serving"
	if window is PackReveal: return "Opening cards"
	return "In a menu" if window != null or paused else ""

# ------------------------------------------------------------------ windows
func open(w: Control) -> void:
	close_window(false)
	if world.town.placing != "": world.town.stop_placing(); hint.text = ""
	window = w; holder.add_child(w); dim.visible = true; Sfx.play("ui_open", 0.6); _size_window()
	w.modulate.a = 0.0; w.pivot_offset = w.custom_minimum_size / 2.0; w.scale = Vector2(0.94, 0.94)
	var tw := w.create_tween().set_parallel(true); tw.tween_property(w, "modulate:a", 1.0, 0.12); tw.tween_property(w, "scale", Vector2.ONE, 0.14).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)

func close_window(sound := true) -> void:
	if window != null:
		window.queue_free(); window = null; dim.visible = false
		if sound: Sfx.play("ui_close", 0.6)
	if paused: paused = false; get_tree().paused = false

func open_menu(tab: String) -> void:
	## A page of the hero's book. Its key again closes the book; from another page of it, the page simply turns (0.90.0).
	var prof: bool = tab == "Skills" and window is MenuWindow and window.tab == "Hero" and window.skills_view == "prof"      # K while the professions are showing turns to the skills
	tab = MenuWindow.page_of(tab)
	if window is MenuWindow and window.tab == tab and not prof: close_window(); return
	if window is MenuWindow:
		if prof: window.skills_view = "combat"
		window.fresh = window.tab != tab; window.tab = tab; Sfx.play("ui_click", 0.7); window.rebuild(); return
	open(MenuWindow.new(self, tab))
func open_profs() -> void:
	## P: the Hero page turned to Professions.
	if window is MenuWindow and window.tab == "Hero" and window.skills_view == "prof": close_window(); return
	if window is MenuWindow: window.skills_view = "prof"; window.fresh = true; window.tab = "Hero"; Sfx.play("ui_click", 0.7); window.rebuild(); return
	open(ProfWindow.new(self))
func open_shop_menu() -> void:
	## Everything about running the shop that is not a sale: open and close, staff, marketing, the production line, expansion, projects. From anywhere, on its own key.
	if window is BuildingWindow and window.shop == "" and String(window.b.get("type", "")) == "town_hall": close_window(); return
	var cb: Dictionary = world.town.counter()
	if cb.is_empty(): G.toast.emit("You have no shop yet.", "house"); return
	BuildingWindow.hall_tab = "Today"                                # 0.77.0: the key always opens on Today: the door, and what needs you
	open(BuildingWindow.new(self, cb))
func open_building(b: Dictionary) -> void:
	if DB.BUILDINGS[b.type].kind == "blimp": open_blimp(); return
	if String(b.type) == "mailbox": G.orders_look()                   # the letters have been seen: the mark over the box comes down
	open(BuildingWindow.new(self, b))
func open_blimp() -> void:
	## The dig test: there is nowhere to fly to.
	G.toast.emit("This is the mail blimp. It doesn't take passengers.", "lock"); Sfx.play("thud", 0.6)
func open_tournament() -> void: open(TournamentWindow.new(self))
# ------------------------------------------------------------------ what you just picked up
var feed_box: Control
var feed := []                   # newest last: {"id", "n", "text", "col", "t"}
var card_box: Control = null
func boss_card(name: String, title: String) -> void:
	## 1.7.0: a boss's name, as the fight begins: across the lower part of the screen on a dark band with a gold rule above and below.
	if card_box != null and is_instance_valid(card_box): card_box.queue_free()
	card_box = Control.new(); card_box.mouse_filter = Control.MOUSE_FILTER_IGNORE; card_box.position = Vector2(0, 236); card_box.size = Vector2(640, 52); root.add_child(card_box)
	var band := ColorRect.new(); band.color = Color(UIKit.NIGHT, 0.72); band.size = Vector2(640, 52); band.mouse_filter = Control.MOUSE_FILTER_IGNORE; card_box.add_child(band)
	for y in [2, 48]:
		var r := ColorRect.new(); r.color = Color("c89a4a"); r.size = Vector2(300, 1); r.position = Vector2(170, y); r.mouse_filter = Control.MOUSE_FILTER_IGNORE; card_box.add_child(r)
	var a := UIKit.label(name, "LightTitle"); a.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; a.position = Vector2(40, 5); a.size = Vector2(560, 24); a.add_theme_constant_override("outline_size", 5); a.add_theme_color_override("font_outline_color", UIKit.NIGHT); card_box.add_child(a)
	var b := UIKit.label(title, "Gold"); b.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; b.position = Vector2(40, 29); b.size = Vector2(560, 14); card_box.add_child(b)
	card_box.modulate.a = 0.0; var tw := create_tween(); tw.tween_property(card_box, "modulate:a", 1.0, 0.25); tw.tween_interval(1.7); tw.tween_property(card_box, "modulate:a", 0.0, 0.5); tw.tween_callback(card_box.queue_free)
var notches: Array = []
func _notch(at: Array) -> void:
	## The marks on a boss's bar: where it is roused.
	if notches.size() == at.size() and at == notches.map(func(n): return n.get_meta("at")): return
	for n in notches: n.queue_free()
	notches.clear()
	for fr in at:
		var nt := ColorRect.new(); nt.color = UIKit.NIGHT; nt.size = Vector2(1, 9); nt.position = Vector2(roundf(246.0 * float(fr)), 0); nt.mouse_filter = Control.MOUSE_FILTER_IGNORE; nt.set_meta("at", fr); boss_bar.add_child(nt); notches.append(nt)
func place(name: String, sub := "") -> void:
	## The name of a place you have just found.
	place_lbl.text = name; place_sub.text = sub
	if place_tw != null and place_tw.is_valid(): place_tw.kill()
	place_tw = create_tween(); place_tw.set_parallel(true)
	for l in [place_lbl, place_sub]:
		l.modulate.a = 0.0; place_tw.tween_property(l, "modulate:a", 1.0, 0.5); place_tw.tween_property(l, "modulate:a", 0.0, 1.0).set_delay(3.2)
func got(id: String, n := 1, text := "", col := Color("fbf1df")) -> void:
	## A small line at the edge of the screen for each thing picked up. The same thing picked up again within a moment adds to its line instead of making another.
	for f in feed:
		if String(f.id) == id and String(f.text) == text and float(f.t) < 2.2: f.n = int(f.n) + n; f.t = 0.0; feed_box.queue_redraw(); return
	feed.append({"id": id, "n": n, "text": text, "col": col, "t": 0.0})
	if feed.size() > 5: feed.pop_front()
	feed_box.queue_redraw()
func _feed_tick(dt: float) -> void:
	if feed.is_empty(): return
	for f in feed: f.t = float(f.t) + dt
	feed = feed.filter(func(f): return float(f.t) < 2.8); feed_box.queue_redraw()
func _draw_feed() -> void:
	var f10: Font = DB.fonts["Jersey10-Regular"]; var y := 52.0
	for i in range(feed.size() - 1, -1, -1):
		var f: Dictionary = feed[i]; var a := clampf((2.8 - float(f.t)) / 0.5, 0.0, 1.0) * clampf(float(f.t) / 0.08 + 0.4, 0.0, 1.0)
		var nm: String = String(f.text) if String(f.text) != "" else ("gold" if String(f.id) == "gold" else String(DB.ITEMS[f.id][0]).to_lower() if DB.ITEMS.has(f.id) else String(f.id))
		var line := "+%s %s" % [Coin.s(f.n) if String(f.id) == "gold" and String(f.text) == "" else str(int(f.n)), nm]
		if DB.ITEMS.has(f.id) or String(f.id) in ["gold", "essence"]: feed_box.draw_texture(DB.icon(String(f.id)), Vector2(0, y - 12), Color(1, 1, 1, a))      # 0.92.0: the icon as drawn, 16 px (it was squeezed to 12)
		feed_box.draw_string_outline(f10, Vector2(19, y), line, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, 3, Color(UIKit.NIGHT, a)); feed_box.draw_string(f10, Vector2(19, y), line, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, Color(f.col, a))
		y -= 16.0

func fly_to(nm: String, si := -1) -> void:
	## Off to a place by blimp; to a zone, at one of its stations you have found (si -1: the first of them).
	if G.isle_gate(nm) == "tool": G.toast.emit(Travel.need_line(nm), "lock"); return
	if G.isle_gate(nm) != "": G.toast.emit("The blimp flies to %s once you find one of its stations." % String(DB.BIOME[nm].name), "lock"); return
	if DB.BIOMES.has(nm) and (si < 0 or not G.station_found(nm, si)): si = int(G.stations_found(nm)[0]) if not G.stations_found(nm).is_empty() else 0
	var f := Flight.new(); f.hud = self; f.dest = nm; f.si = maxi(si, 0); root.add_child(f)
func open_trade(biome: String, fee: float) -> void: open(TradeWindow.new(self, biome, fee))
func _hands_hint(p) -> String:
	if world.dig == null or not world.dig.on() or world.dig.build.on: return ""
	var foe: bool = world.creatures.any(func(c): return is_instance_valid(c) and c.state != Creature.S_DEAD and c.aggro and c.position.distance_to(p.position) < 130.0)
	if p.tooled(): return "Draw your weapon" if foe else ""
	return "" if foe or (world.dig.look(p) as Array).is_empty() else "Take out your tools"
func open_shop(id: String) -> void:
	## One of the shops on the city square.
	if id == "hall": open(GrandWindow.new(self)); return
	if id == "stable": open(TravelWindow.new(self)); return            # 1.14.0: the travel shop
	if id == "arena": open_tournament(); return                        # 1.2.0: the steward's desk at the Champions' Hall
	if id in ["market", "exchange"]: open(TradeWindow.new(self, String(G.state.start_biome), 0.0, "goods" if id == "market" else "cards"))
	else: open(BuildingWindow.new(self, {"shop": id, "uid": -1, "lvl": 1, "type": ""}))
func set_place_hint(why: String) -> void:
	if world.town.placing == "": hint.text = ""
	elif world.town.is_paving(): hint.text = "Hold left mouse to place.  Hold right mouse to remove.  Press Esc when done."
	else:
		var turn := "Press R or use the mouse wheel to turn it.  " if world.town.can_turn(world.town.placing) else ""
		var out := "Right-click to put it back." if not world.town.moving.is_empty() else "Right-click to cancel."
		hint.text = ("Left-click to place it.  " + turn + out) if why == "" else (why + ".  " + turn + out)

func open_pause() -> void:
	var w := GameWindow.new(); w.hud = self; w.frame("Paused", 300, 0); w.fixed = true
	var b := w.body
	var show_main := func(): pass
	var hp := UIKit.hero(8); b.add_child(hp[0]); var hv := UIKit.vbox(-2); hv.size_flags_horizontal = Control.SIZE_EXPAND_FILL; hp[1].add_child(hv)      # where you are, and the way back in
	hv.add_child(UIKit.label(String(G.state.town_name), "LightTitle")); hv.add_child(UIKit.label("Day %d, %s  ·  level %d  ·  %s gold" % [int(G.state.day), G.clock_text(), int(G.state.player.level), Coin.s(int(G.state.gold))], "CaptionLight"))
	var res := UIKit.button("Resume", func(): close_window(), "Primary"); res.size_flags_vertical = Control.SIZE_SHRINK_CENTER; hp[1].add_child(res)
	var two := GridContainer.new(); two.columns = 2; two.add_theme_constant_override("h_separation", 4); two.add_theme_constant_override("v_separation", 4); b.add_child(two)
	var add2 := func(bt: Button): bt.size_flags_horizontal = Control.SIZE_EXPAND_FILL; two.add_child(bt)
	add2.call(UIKit.button("Save game", func(): world.store_player(); G.save_game(); toast("Game saved.", "check")))
	add2.call(UIKit.button("Settings", func():
		UIKit.clear(b); b.add_child(SettingsPanel.new()); w.title_label.text = "Settings"      # 0.90.0: the way back is at the left of the band, where the eye returns
		var bk := UIKit.button("Back", func(): close_window(false); open_pause(), "Ghost"); bk.size_flags_vertical = Control.SIZE_SHRINK_CENTER; bk.tooltip_text = "Back to the pause menu"; w.head.add_child(bk); w.head.move_child(bk, 0)))
	_together_card(w)
	b.add_child(HSeparator.new())
	var out := UIKit.hbox(4); b.add_child(out)                         # the two ways out, kept quiet and apart
	for o in [["Save and return to title", func(): world.store_player(); G.save_game(); paused = false; get_tree().paused = false; get_tree().root.get_node("Main").show_title()], ["Save and quit", func(): world.store_player(); G.save_game(); get_tree().quit()]]:
		var ob := UIKit.button(String(o[0]), o[1], "Small"); ob.size_flags_horizontal = Control.SIZE_EXPAND_FILL; out.add_child(ob)
	open(w); paused = true; get_tree().paused = not Net.on            # playing together the world goes on while you are in a menu

func _together_card(w: GameWindow) -> void:
	## Playing together (1.9.0): who is here, the code friends join by, and who may not come back.
	var nc := UIKit.card(2); w.body.add_child(nc[0]); var c: VBoxContainer = nc[1]
	var again := func(): close_window(false); open_pause()
	if not Net.on:
		var row := UIKit.hbox(6); c.add_child(row); var tx := UIKit.vbox(-2); tx.size_flags_horizontal = Control.SIZE_EXPAND_FILL; row.add_child(tx)
		tx.add_child(UIKit.label("Play together", "Strong")); tx.add_child(UIKit.label("Friends join with a code. Nobody else can get in.", "Caption", true))
		var fb := UIKit.button("Let friends join", func(): pass, "Small"); fb.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(fb)
		fb.pressed.connect(func():
			fb.disabled = true; fb.text = "Opening..."; Net.meet.scout(Net.PORT)
			for i in 30:
				if Net.meet.scouted(): break
				await get_tree().create_timer(0.05, true, false, true).timeout
			var err: String = Net.host_start()
			if err != "": toast(err, "house")
			if window == w: again.call())
		return
	var all: Array = [[0, Net.my_name + " (you)", ""]]
	for id in Net.peers: all.append([id, String(Net.peers[id].get("name", "Hero")), String(Net.peers[id].get("area", ""))])
	c.add_child(UIKit.section("Playing together"))
	if not Net.is_host: c.add_child(UIKit.label(", ".join(all.map(func(q): return q[1])), "", true)); return
	var many: bool = all.size() > 3; var pg := GridContainer.new(); pg.columns = 2 if many else 1; pg.add_theme_constant_override("h_separation", 8); pg.add_theme_constant_override("v_separation", 1); c.add_child(pg)
	for q in all.slice(1):
		var r := UIKit.hbox(4); r.size_flags_horizontal = Control.SIZE_EXPAND_FILL; pg.add_child(r); var nl := UIKit.label(String(q[1])); nl.size_flags_horizontal = Control.SIZE_EXPAND_FILL; r.add_child(nl); var who := int(q[0])
		var rb := UIKit.button("Remove", func(): pass, "Small"); rb.tooltip_text = "Remove them from the game. They can't come back unless you let them."; r.add_child(rb)
		rb.pressed.connect(func():
			if rb.text == "Remove": rb.text = "Sure?"
			else: Net.remove(who); again.call())
	if all.size() == 1: c.add_child(UIKit.label("Open to friends. No one has joined yet.", "Caption"))
	var crow := UIKit.hbox(6); c.add_child(crow); crow.add_child(UIKit.label("Your code", "Soft")); var cl := UIKit.label(Net.join_code(), "Title"); cl.size_flags_horizontal = Control.SIZE_EXPAND_FILL; crow.add_child(cl)
	var cpb := UIKit.button("Copy", func(): DisplayServer.clipboard_set(Net.join_code()); toast("Code copied. Send it only to friends.", "house"), "Small"); cpb.tooltip_text = "Copy the code, then paste it to your friend."; crow.add_child(cpb)
	var nb := UIKit.button("New code", func(): Net.fresh_code(); again.call(), "Small"); nb.tooltip_text = "The old code stops working. Friends will need the new one."; crow.add_child(nb)
	if many: return
	c.add_child(UIKit.label("On the title screen, friends choose Play Together and type this code. They only need it once.", "Caption", true))
	var orow := UIKit.hbox(6); c.add_child(orow); var ol := UIKit.label("Let friends join whenever you play", "Caption"); ol.size_flags_horizontal = Control.SIZE_EXPAND_FILL; orow.add_child(ol)
	var ob := UIKit.button("On" if G.state.get("meet_open", false) else "Off", func(): pass, "Small"); ob.custom_minimum_size.x = 34; orow.add_child(ob); ob.pressed.connect(func(): G.state["meet_open"] = not G.state.get("meet_open", false); ob.text = "On" if G.state.meet_open else "Off")
	for u in (G.state.get("out", {}) as Dictionary).keys().slice(0, 2):
		var r2 := UIKit.hbox(6); c.add_child(r2); var ul := UIKit.label("%s was removed." % String(G.state.out[u]), "Caption"); ul.size_flags_horizontal = Control.SIZE_EXPAND_FILL; r2.add_child(ul); r2.add_child(UIKit.button("Let back in", func(): Net.let_back(String(u)); again.call(), "Small"))

func _offline() -> void:
	var r: Dictionary = G.offline_report; G.offline_report = {}
	var w := GameWindow.new(); w.hud = self; w.frame("While you were away", 300, 0); w.fixed = true
	w.body.add_child(UIKit.label("%s kept working for %s and %s at half speed." % [G.state.town_name, DB.n(int(r.away) / 3600, "hour"), DB.n((int(r.away) % 3600) / 60, "minute")], "Soft", true))
	if int(r.gold) > 0: w.body.add_child(UIKit.icon_label("gold", "+%s gold earned by your staff" % Coin.s(r.gold)))
	if int(r.cards) > 0: w.body.add_child(UIKit.icon_label("deck", "+%s printed" % DB.n(int(r.cards), "card")))
	for k in r.items: w.body.add_child(UIKit.icon_label(k, "+%d %s" % [r.items[k], DB.ITEMS[k][0]]))
	if int(r.gold) <= 0 and int(r.cards) <= 0 and r.items.is_empty(): w.body.add_child(UIKit.label("Not much happened. Assign staff to your stations.", "", true))
	w.body.add_child(UIKit.button("Back to work", func(): close_window(), "GoldButton")); open(w)

func _input(e: InputEvent) -> void:
	## While you hold a fixture to place, a click anywhere on the floor places it: the health, task and clock panels sit over part of the room, and
	## would otherwise keep the click to themselves.
	if decor != null or window != null or world == null or world.town == null or String(world.town.placing) == "" or not (e is InputEventMouseButton and e.pressed): return
	if e.button_index not in [MOUSE_BUTTON_LEFT, MOUSE_BUTTON_RIGHT]: return
	var under := get_viewport().gui_get_hovered_control()
	if paused or under == null or under is BaseButton: return        # nothing in the way, or a real button: leave it be
	if e.button_index == MOUSE_BUTTON_LEFT: world.town.try_place()
	elif not world.town.is_paving(): world.town.stop_placing(); hint.text = ""
	get_viewport().set_input_as_handled()

func _unhandled_input(e: InputEvent) -> void:
	if world == null or world.player == null: return
	var placing: bool = world.town.placing != ""
	if decor != null:
		if not paused: decor.handle(e)
		return
	if world.dig != null and world.dig.build != null and world.dig.build.on and not paused and window == null and world.dig.build.input(e): get_viewport().set_input_as_handled(); return      # building under the shop (DigBuild)
	if e.is_action_pressed("pause"):
		if placing: world.town.stop_placing(); hint.text = ""
		elif window is FirstWindow: pass                                # a first weapon has to be chosen
		elif window != null: close_window()
		else: open_pause()
	elif paused: return
	elif e.is_action_pressed("bag"): open_menu("Bag")
	elif e.is_action_pressed("cards"): open_menu("Cards")
	elif e.is_action_pressed("map"): open_menu("Map")
	elif e.is_action_pressed("journal"): open_menu("Goals")
	elif e.is_action_pressed("shop"): open_shop_menu()
	elif e.is_action_pressed("profs"): open_profs()
	elif window != null and e is InputEventKey and e.pressed and not e.echo and (e.physical_keycode == KEY_Q or e.physical_keycode == KEY_E) and window.has_method("cycle"):      # 0.90.0: Q and E turn the pages of a window with tabs
		if window.cycle(-1 if e.physical_keycode == KEY_Q else 1): Sfx.play("ui_click", 0.6)
	elif e.is_action_pressed("skills"): open_menu("Skills")
	elif e.is_action_pressed("build"):
		if window is BuildWindow: close_window()
		elif world.dig != null and world.dig.on() and window == null: world.dig.build.open()
		elif not world.in_shop(): G.toast.emit("Fixtures are placed inside your shop.", "house"); Sfx.play("error")
		else: open_decor()
	elif placing and e is InputEventKey and e.pressed and not e.echo and e.keycode == KEY_R: world.town.turn_placing()
	elif placing and e is InputEventMouseButton and e.pressed:
		if e.button_index == MOUSE_BUTTON_LEFT: world.town.try_place()
		elif e.button_index == MOUSE_BUTTON_WHEEL_UP: world.town.turn_placing(-1)
		elif e.button_index == MOUSE_BUTTON_WHEEL_DOWN: world.town.turn_placing(1)
		elif e.button_index == MOUSE_BUTTON_RIGHT and not world.town.is_paving(): world.town.stop_placing(); hint.text = ""

# ------------------------------------------------------------------ frame
const TIP_CHARS := 58               # 0.89.0: the longest line a tooltip may have; Godot's tooltips never wrap on their own and ran off the screen
static func wrap_tip(t: String) -> String:
	## Breaks a tooltip's long lines at the spaces, so no line is wider than about a third of the screen.
	var out := []
	for line in t.split("\n"):
		while line.length() > TIP_CHARS:
			var cut := line.rfind(" ", TIP_CHARS)
			if cut <= 0: cut = line.find(" ", TIP_CHARS)
			if cut <= 0: break
			out.append(line.substr(0, cut)); line = line.substr(cut + 1)
		out.append(line)
	return "\n".join(out)
func _tip_tick() -> void:
	## Whatever the pointer is over has its tooltip wrapped before it shows: every window, the bench, the HUD alike.
	var h: Control = get_viewport().gui_get_hovered_control()
	if h == null or h.tooltip_text.length() <= TIP_CHARS or (h is CardThumb and (h as CardThumb).base_tip != "") or ((h is TipButton or h is MoneyView) and TipText.wants(h.tooltip_text)): return      # (those are laid out: CardTip, TipText)
	var w := wrap_tip(h.tooltip_text)
	if w != h.tooltip_text: h.tooltip_text = w
func tip_now() -> void:
	## The newest hint is about what is in front of you: it does not wait behind the others.
	if not tip_queue.is_empty(): tip_queue = [tip_queue[-1]]; tip_t = -99.0
func _process(dt: float) -> void:
	_feed_tick(dt); _tip_tick()
	if ui_k > 1.0 and window != null: _slide(dt)
	if world == null or world.player == null: return
	if G.ask_first and window == null and not paused and decor == null and not G.state.is_empty() and String(G.state.player.get("first", "")) == "" and world.freeze <= 0.0:
		first_wait += dt
		if first_wait > 0.8: first_wait = 0.0; open(FirstWindow.new(self))      # 2.2.0: a new hero picks a first weapon
	var p = world.player
	hp_bar.value = p.hp / G.max_hp(); mp_bar.value = p.mana / G.max_mana(); hp_lbl.text = "%d/%d" % [mini(ceili(p.hp), ceili(G.max_hp())), ceili(G.max_hp())]
	spend.tick(dt); lv_lbl.text = str(int(G.state.player.level)); xp_bar.value = float(G.state.player.xp) / G.xp_need(int(G.state.player.level))
	fed_icon.modulate = Color(1, 1, 1, 1.0 if G.player_fed() else 0.28); food_bar.value = G.full() / 100.0
	var dish_h := String(G.state.player.get("dish", "")); fed_icon.tooltip_text = ("Food bar %d%% full: +%d health, %d%% faster%s." % [int(G.full()), int(DB.FED.hp), int(DB.FED.speed), ("; " + DB.ITEMS[dish_h][0] + ": " + DB.stat_short(DB.MEALS[dish_h].buff)) if DB.MEALS.has(dish_h) and not (DB.MEALS[dish_h].buff as Dictionary).is_empty() else ""]) if G.player_fed() else "Your food bar is empty. Eat a meal from your Bag."
	money.shop_lbl.get_parent().visible = world.in_shop() or money.t_shop > 0.0; money.refresh(); clock_lbl.text = "%s  ·  Day %d  ·  %s" % [G.day_name(-1, true), G.state.day, G.clock_text()]; clock_lbl.add_theme_color_override("font_color", Color("fc8a7c") if not G.dock_hours() else (UIKit.DIM if not G.state.get("shop_open", false) else (Color("fec665") if G.hour() >= DB.SHOP_CLOSE - 1.0 else Color("a5e08c"))))      # 1.26.0: green while the shop is open, amber in its last hour, red once the day is over
	var zl: int = world.level_at(p.position); zone_lbl.text = ("%s  Lv %d" % [world.zone_name(p.position), G.rec_level(zl)]) if zl > 0 else String(world.zone_name(p.position))      # indoors there is no danger to rate
	var bs = world.boss if world.boss != null and is_instance_valid(world.boss) else world.leader      # 2.4.0: or whoever leads the town or fort you are in, once the fight is on
	boss_box.visible = bs != null and is_instance_valid(bs) and bs.state != Creature.S_DEAD and bs.position.distance_to(p.position) < 420.0 and (bs.is_boss or bs.aggro)
	if boss_box.visible:
		_notch(bs.fight.cuts if bs.fight != null else (bs.ghost.cuts if bs.ghost != null else ([0.66, 0.33] if bs.is_boss else []))); boss_bar.value = bs.hp / bs.max_hp; boss_lbl.text = String(DB.ISLE_BOSS_NAME[String(bs.inst.tag).substr(5)]) if String(bs.inst.get("tag", "")).begins_with("isle_") else (String(bs.inst.title) if bs.inst.has("title") else G.inst_name(bs.inst))
	slots.weapon[0].texture = DB.icon(String(G.weapon_now().icon)) if not p.tooled() else DB.icon("pick_%d" % G.tool_grade())
	slots.potion[1].text = str(G.carried("potion")); slots.essence[1].text = str(G.bag().packs.size()); slots.essence[1].add_theme_color_override("font_color", Color("f0c187") if G.bag().packs.size() >= G.essence_cap() else UIKit.CREAM)
	slots.weapon[1].text = ""
	var laying_out: bool = world != null and world.dig != null and world.dig.build != null and world.dig.build.on      # 2.1.3: (building under the shop has the screen to itself, too)
	for bit in bits: bit.visible = window == null and decor == null and not laying_out and not (bit == quest_panel and boss_box.visible and ui_k > 1.0)      # a window has the screen to itself, and so does the Decorate screen
	var map_on: bool = not (world.in_shop() or world.in_house() != "")      # 0.90.0: indoors there is nothing to map: the round map steps aside and the compass moves into the corner
	if mini.visible and not map_on: mini.visible = false
	if map_on != map_was or top_right.get_combined_minimum_size() != top_min: map_was = map_on; top_min = top_right.get_combined_minimum_size(); _lay_right()      # (at once when a line gets longer: it used to lie under the round map for a moment)
	move_icon.show_move(p, dt); var bar: Array = G.skill_bar()
	for i in G.BAR:
		var ic: SkillIcon = skill_icons[i]; var sid := String(bar[i]); ic.id = sid if G.skill_rank(sid) > 0 else ""
		if ic.id != "":
			var sd: Dictionary = DB.SKILLS[sid]; ic.cooldown = float(p.skill_cd.get(sid, 0.0)) / float(sd.cd); ic.dim = p.mana < float(sd.mana)
			ic.tooltip_text = "%s, level %d  (%d mana)\n%s\nFrom your %s." % [String(sd.name), int(G.abil_lv[sid]), int(sd.mana), Abil.words(sid, int(G.abil_lv[sid])), G.gear_name(G.worn(ic.place)) if G.worn(ic.place) != "" else "armor"]
		else: ic.cooldown = 0.0; ic.dim = false; ic.tooltip_text = "Empty"
		ic.queue_redraw()
	rep_t -= dt
	if rep_t <= 0.0:
		rep_t = 0.5; var span := G.rep_span(); var n_claim := G.claimable()
		rep_lbl.text = "%d %s to claim  (%s)" % [n_claim, "goal" if n_claim == 1 else "goals", G.key_name("journal")]; rep_bar.value = float(span[0]) / float(max(1, span[1])); rep_row.visible = n_claim > 0      # 0.90.0: said only when there is something to claim
		top_right.tooltip_text = "Rank %d: %s" % [G.rep_rank(), String(DB.REP_RANKS[G.rep_rank() - 1][1])]
		_lay_right()
	task_t -= dt
	if task_t <= 0.0:                                                  # the line follows you: underground it is the dungeon's own task, back outside it is the journal's again
		task_t = 0.5
		if world != null and int(G.state.journal) < DB.JOURNAL.size() and quest_t.text != _task_text(): quest_t.text = _task_text(); quest_show = 3.0; quest_panel.reset_size()
	if world != null and aims.tick(dt, not world.zone.is_empty() and String(world.zone.get("kind", "")) in ["delve", "grotto"]): quest_panel.reset_size()
	morn_t -= dt
	if morn_t <= 0.0: morn_t = 0.5; _morning()
	quest_show -= dt; quest_panel.self_modulate = Color(1.0, 0.86, 0.62) if quest_show > 0.0 and fmod(quest_show, 0.6) > 0.3 else Color.WHITE
	quest_panel.tooltip_text = quest_d.text
	news_gap -= dt
	if not news_queue.is_empty() and news_gap <= 0.0 and toasts.get_child_count() == 0 and window == null:
		var nw: Array = news_queue.pop_front(); toast(String(nw[0]), String(nw[1])); news_gap = 6.0
	pips.queue_redraw(); mini.queue_redraw()
	var txt := ""; var work := ""                                      # (what the second key does here: 2.1.4, a machine under the shop is picked up and set down with it)
	if not blocking() and not p.dead:
		var th: Dictionary = world.town.nearest()
		if not th.is_empty(): txt = String(th.text)
		if world.dig != null and world.dig.on() and not world.town.machine_by().is_empty(): work = "Pick it up" if th.has("also") else "Pick up the machine"
		elif th.has("also_says"): work = String(th.also_says)              # 2.2.2: the sign by the door
		elif th.has("uid") and world.in_shop() and not world.town.station_here().is_empty(): work = "Work by hand"
		elif world.dig != null and world.dig.on() and world.dig.mach != null: work = world.dig.mach.offers
	var hint3 := _hands_hint(p) if not blocking() and not p.dead else ""      # test 2: with a tool in hand and somebody after you, or the other way about: which key changes it
	prompt3.text = hint3; prompt3.visible = hint3 != ""; prompt_key3.visible = prompt3.visible; prompt_key.visible = txt != ""
	prompt.text = txt; prompt.visible = txt != ""; prompt_row.visible = prompt.visible or prompt3.visible or work != ""; prompt_key2.visible = work != ""; prompt2.visible = work != ""; prompt2.text = work      # 0.90.0: the key as a key, then the words
	# 0.90.0: in the shop or a house, at full health and out of a fight, the vitals and the action bar step back; anything happening brings them up
	var quiet: bool = (world.in_shop() or world.in_house() != "") and p.hp >= G.max_hp() - 0.5 and not boss_box.visible
	calm = move_toward(calm, 0.55 if quiet else 1.0, dt * 2.5); tl_box.modulate.a = calm; dock_box.modulate.a = lerpf(0.7, 1.0, (calm - 0.55) / 0.45)
	if belt_off != p.at_ease():                                        # 1.27.0: indoors the weapon and the abilities are put away, and the bar shows it
		belt_off = p.at_ease(); var off := Color(0.62, 0.60, 0.62, 0.38) if belt_off else Color.WHITE
		for si in skill_icons: (si as Control).modulate = off
		move_icon.modulate = off; (slots.weapon[0] as Control).modulate = off
	(tl_box as Vitals).step(dt); tl_box.queue_redraw()
	death.visible = p.dead
	G.set_meta("aim", not blocking() and not p.at_ease())             # the crosshair is for where a weapon can be used
	# one tip at a time, at the top of the screen, and it stays: fourteen seconds, or until the next one is waiting.
	# While a window is open the tip steps aside (and its clock stops), so it never sits on top of a button.
	if window == null: tip_t -= dt
	if not tip_queue.is_empty() and tip_t < -TIP_GAP and window == null and not boss_box.visible:                 # 1.8.0: hints wait until a boss fight is over
		tip_label.text = tip_queue.pop_front(); tip_t = TIP_TIME; tip_box.reset_size(); Sfx.play("ui_open", 0.4)
	tip_box.visible = tip_t > 0.0 and window == null and decor == null and not laying_out
	hint.visible = decor == null and not laying_out; prompt_row.visible = prompt_row.visible and decor == null and not laying_out
	if tip_box.visible: tip_box.position = Vector2(320.0 - tip_box.size.x * ui_k / 2.0, pdock_box.position.y - 3.0 * ui_k - tip_box.size.y * ui_k)      # 0.90.0: just above the prompt, never on it; tip_box.modulate.a = clampf(tip_t / 0.6, 0.0, 1.0)
	if not get_tree().paused:
		save_t += dt
		if save_t > 90.0: save_t = 0.0; world.store_player(); G.save_game()
	var shop: bool = world.in_shop() or world.in_house() != ""; var under: bool = not world.zone.is_empty() and not shop; var b: String = world.biome_at(p.position)
	var music := "music_night" if G.is_night() else "music_town"
	if window is RingWindow or world.in_house() == "arena": music = "music_ring"
	elif boss_box.visible: music = "music_" + BossBook.tune(String(world.boss.inst.get("tag", "")) if world.boss != null and is_instance_valid(world.boss) else "chief_")
	elif under and world.dig != null and world.dig.on(): music = world.dig.tune(p.position)      # quiet to dig by; darker far out, and near whoever lives there
	elif under: music = "music_bottom" if String(world.zone.get("kind", "")) == "delve" else "music_far_1"
	elif world.in_shop() and not G.is_night(): music = "music_open" if G.state.shop_open else "music_shop"      # 2.3.0: one song to work by, and another for when the doors are open
	Sfx.music(music)
	var wet: bool = world.weather == "rain" and not under
	Sfx.ambience("" if shop else (String(world.dig.th.get("air", "amb_cave")) if world.dig != null and world.dig.on() else "amb_cave") if under else ("amb_rain" if wet else ("amb_night" if G.is_night() else ("amb_coast" if b == "coast" else ("amb_forest" if b in ["forest", "swamp", "fungal", "autumn"] else "amb_field")))))
	# 0.90.0: what is on you is shown as small framed icons beside your vitals (the words are in their tooltips), not as words on the screen
	var st := []
	if p.burn_t > 0.0: st.append(["el_fire", "Burning"])
	if p.chill_t > 0.0: st.append(["el_frost", "Chilled"])
	if p.snare_t > 0.0: st.append(["tether", "Caught in a net"])
	if p.fury > 0.0: st.append(["crit", "Fury"])
	var sk := str(st)
	if sk != status_key:
		status_key = sk; UIKit.clear(status_box)
		for e2 in st:
			var cell := PanelContainer.new(); cell.add_theme_stylebox_override("panel", UIKit.glass_box(1, 1)); cell.tooltip_text = String(e2[1]); cell.mouse_filter = Control.MOUSE_FILTER_STOP
			var ic2 := UIKit.icon_rect(String(e2[0])); cell.add_child(ic2); status_box.add_child(cell)
	status_lbl.text = ""; status_box.position = Vector2(4.0 + 176.0 * ui_k, 4.0 + 4.0 * ui_k); status_box.scale = Vector2(ui_k, ui_k)
	sky.visible = not under and not shop and (world.weather != "clear" or (world.atmos != null and not world.atmos.haze().is_empty()))      # 1.1.3: a zone's own haze lies over it in any weather
	if sky.visible and not get_tree().paused:
		var w: String = world.weather; var fall := Vector2(-90, 420) if w == "rain" else (Vector2(-18, 46) if w in ["snow", "ash"] else (Vector2(120, 14) if w == "dust" else (Vector2(-30, 26) if w == "leaves" else Vector2(6, -12))))
		sky_layer.layer = 4 if w in ["spores", "motes"] else 1      # 0.92.0: what glows of itself is never darkened; what falls is lit like the ground under it
		for i in drops.size():
			var d: Vector3 = drops[i]; d.x += fall.x * dt * (0.7 + d.z * 0.6) + sin(d.y * 0.05 + d.z * 9.0) * (0.0 if w == "rain" else 10.0) * dt; d.y += fall.y * dt * (0.7 + d.z * 0.6)
			if d.y > 370.0: d.y -= 380.0
			if d.y < -10.0: d.y += 380.0
			if d.x < -20.0: d.x += 680.0
			if d.x > 660.0: d.x -= 680.0
			drops[i] = d
		for sp in splash: sp[2] = float(sp[2]) + dt                     # 0.92.0: rain breaking on the ground, here and there
		splash = splash.filter(func(sp): return float(sp[2]) < 0.24)
		if w == "rain":
			for k in 2 if randf() < 0.5 else 1: splash.append([randf() * 640.0, 20.0 + randf() * 340.0, 0.0])
		sky.queue_redraw()

var _fog_tex: Texture2D = null
func _fog_make() -> Texture2D:
	## A tile of soft cloud that repeats without a seam: white, with how thick it is in its alpha.
	var n := FastNoiseLite.new(); n.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH; n.frequency = 0.012; n.fractal_octaves = 3; n.seed = 77
	var src: Image = n.get_seamless_image(256, 256); var img := Image.create(256, 256, false, Image.FORMAT_RGBA8)
	for y in 256:
		for x in 256: img.set_pixel(x, y, Color(1, 1, 1, smoothstep(0.25, 0.85, src.get_pixel(x, y).r)))
	return ImageTexture.create_from_image(img)
func _draw_sky() -> void:
	## 0.92.0: weather in whole pixels and the palette's colours, drawn under the world's light map: rain at night is dim and blue, and
	## lit gold where it falls past a lamp. Rain is slanting streaks, longer and paler near you, breaking in small splashes on the ground;
	## snow drifts in three sizes of flake; ash falls grey with now and then an ember in it; dust blows in streaks; autumn leaves rock
	## as they fall; spores and motes glow of themselves. Fog stays soft, as fog is.
	var w: String = world.weather; var ci := sky.get_canvas_item()
	var hz: Array = world.atmos.haze() if world.atmos != null else []
	if not hz.is_empty() and w != "fog":                                # 1.1.3: the zone's haze: two slow layers of soft cloud in its own color, staying with the ground
		if _fog_tex == null: _fog_tex = _fog_make()
		sky.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED; sky.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
		var hc: Color = hz[0]; var ha: float = float(hz[1]); var cam_h: Vector2 = world.cam.get_screen_center_position(); var tm_h := Time.get_ticks_msec() * 0.001
		for k in 2:
			var sc_h := 3.0 if k == 0 else 5.0; var off_h := (cam_h * (0.9 if k == 0 else 0.7) + Vector2(tm_h * (9.0 if k == 0 else -5.0), tm_h * (2.5 if k == 0 else 3.5))) / sc_h
			sky.draw_texture_rect_region(_fog_tex, Rect2(0, 0, 640, 360), Rect2(off_h, Vector2(640, 360) / sc_h), Color(hc.r, hc.g, hc.b, ha * (1.0 if k == 0 else 0.8)))
		sky.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	if w == "clear": return
	if w == "fog":
		## 0.66.5: fog is soft. It was six flat bands across the screen, and their edges showed as lines when you walked. Now it is an even veil with two
		## layers of slow cloud drifting through it, which stay with the ground as you move, so there is no edge anywhere.
		sky.draw_rect(Rect2(0, 0, 640, 360), Color(0.82, 0.86, 0.9, 0.09))
		if _fog_tex == null: _fog_tex = _fog_make()
		sky.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED; sky.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
		var cam: Vector2 = world.cam.get_screen_center_position(); var tm := Time.get_ticks_msec() * 0.001
		for k in 2:
			var sc := 2.6 if k == 0 else 4.2; var off := (cam * (0.9 if k == 0 else 0.7) + Vector2(tm * (7.0 if k == 0 else -4.0), tm * (2.0 if k == 0 else 3.0))) / sc
			sky.draw_texture_rect_region(_fog_tex, Rect2(0, 0, 640, 360), Rect2(off, Vector2(640, 360) / sc), Color(0.86, 0.89, 0.93, 0.13 if k == 0 else 0.10))
		return
	var n := drops.size() if w in ["rain", "snow", "dust", "ash"] else (70 if w == "leaves" else 60)
	if w in ["rain", "snow", "ash", "dust"]: sky.draw_rect(Rect2(0, 0, 640, 360), {"rain": Color(0.2, 0.3, 0.5, 0.10), "snow": Color(0.9, 0.95, 1.0, 0.08), "ash": Color(0.3, 0.2, 0.2, 0.12), "dust": Color(0.8, 0.6, 0.3, 0.10)}[w])
	if w == "rain":
		for sp in splash:                                             # a drop breaking: a point, a small crown, two flecks thrown out
			var x := roundf(sp[0]); var y := roundf(sp[1]); var f := int(float(sp[2]) / 0.08); var c := FxDraw.c("water", 7) if f < 2 else FxDraw.c("water", 6)
			if f == 0: FxDraw.px(ci, Vector2(x, y), c)
			elif f == 1: FxDraw.rect(ci, x - 1, y, 3, 1, c); FxDraw.px(ci, Vector2(x - 2, y - 1), c); FxDraw.px(ci, Vector2(x + 2, y - 1), c)
			else: FxDraw.px(ci, Vector2(x - 3, y - 1), c); FxDraw.px(ci, Vector2(x + 3, y - 1), c)
	for i in n:
		var d: Vector3 = drops[i]; var p := Vector2(roundf(d.x), roundf(d.y))
		match w:
			"rain":                                                  # near drops long and pale, far ones short and dim
				var L := 4.0 + roundf(d.z * 5.0); FxDraw.line(ci, p, p + Vector2(-roundf(L * 0.27), L), FxDraw.c("water", 7) if d.z > 0.66 else (FxDraw.c("water", 6) if d.z > 0.33 else FxDraw.c("water", 5)))
			"snow":                                                  # near flakes a small white cross, then a square, the far ones a point
				if d.z > 0.6: FxDraw.rect(ci, p.x - 1, p.y, 3, 1, FxDraw.c("foam", 2)); FxDraw.rect(ci, p.x, p.y - 1, 1, 3, FxDraw.c("foam", 2))
				elif d.z > 0.28: FxDraw.rect(ci, p.x, p.y, 2, 2, FxDraw.c("snow", 7)); FxDraw.px(ci, p, FxDraw.c("foam", 2))
				else: FxDraw.px(ci, p, FxDraw.c("foam", 1))
			"ash":                                                   # grey flakes, lit on top, and now and then an ember in them
				if i % 13 == 0: FxDraw.rect(ci, p.x, p.y, 1 + int(d.z * 1.5), 1 + int(d.z * 1.5), FxDraw.c("fire", 3) if int(d.z * 10.0 + Time.get_ticks_msec() / 250) % 3 != 0 else FxDraw.c("ember", 3))      # an ember, flickering
				elif d.z > 0.4: FxDraw.rect(ci, p.x, p.y, 2, 2, FxDraw.c("ash", 5)); FxDraw.rect(ci, p.x, p.y, 2, 1, FxDraw.c("ash", 7))
				else: FxDraw.px(ci, p, FxDraw.c("ash", 7))
			"dust": FxDraw.rect(ci, p.x, p.y, 2 + roundf(d.z * 4.0), 1, FxDraw.c("sand", 7) if d.z > 0.5 else FxDraw.c("sand", 5))
			"leaves":                                                # a leaf rocking as it falls: it shows its face (lit, with its shaded edge), then its edge
				var tone: Color = [FxDraw.c("leaf_autumn", 4), FxDraw.c("leaf_red", 3), FxDraw.c("leaf_gold", 3)][i % 3]; var dk := FxDraw.dark_of(tone, 2)
				if int(d.y * 0.12 + d.z * 7.0) % 2 == 0:
					FxDraw.rect(ci, p.x, p.y + 2, 4, 1, dk); FxDraw.rect(ci, p.x, p.y, 4, 2, tone); FxDraw.px(ci, p, FxDraw.c("leaf_gold", 4)); FxDraw.px(ci, p + Vector2(4, 1), dk)
				else: FxDraw.rect(ci, p.x, p.y, 3, 1, dk); FxDraw.px(ci, p + Vector2(1, -1), tone)
			"spores":                                                # a mote of glow: a bright heart, a softer rim on the near ones
				if d.z > 0.6: FxDraw.rect(ci, p.x - 1, p.y, 3, 1, FxDraw.c("magic_teal", 2)); FxDraw.rect(ci, p.x, p.y - 1, 1, 3, FxDraw.c("magic_teal", 2)); FxDraw.px(ci, p, FxDraw.c("magic_teal", 4))
				else: FxDraw.px(ci, p, FxDraw.c("magic_teal", 3))
			"motes":
				if d.z > 0.6: FxDraw.rect(ci, p.x - 1, p.y, 3, 1, FxDraw.c("magic_violet", 2)); FxDraw.rect(ci, p.x, p.y - 1, 1, 3, FxDraw.c("magic_violet", 2)); FxDraw.px(ci, p, FxDraw.c("magic_pink", 4))
				else: FxDraw.px(ci, p, FxDraw.c("magic_violet", 4))
			_: FxDraw.px(ci, p, FxDraw.c("foam", 2), 2)

func slides(lines: Array, done: Callable, heading := "") -> void:
	## Full-screen story cards, one paragraph at a time.
	var w = StoryCard.new(self, lines, done, heading); root.add_child(w); get_tree().paused = true

func story(steps: Array, done: Callable, heading := "") -> void:
	## The opening and the endings, on the ground cut open.
	root.add_child(StoryCut.new(self, steps, done, heading)); get_tree().paused = true

func show_ending() -> void:
	Sfx.play("level_up")
	story(StoryCut.ending(), func():
		var w := GameWindow.new(); w.hud = self; w.frame("It's quiet down here now", 330, 0); w.fixed = true
		w.body.add_child(UIKit.label("Day %d.  %s printed.  %s found." % [G.state.day, DB.n(int(G.state.stats.pressed), "card"), DB.n(G.state.codex.size(), "different card")], "Brass"))
		w.body.add_child(UIKit.label("You can keep playing in this world for as long as you like. Or start New Game+ and keep your level, weapons, perks, cards and studies. Every layer will be four levels harder, and every card will be worth more.", "", true))
		w.body.add_child(UIKit.button("Start New Game+", func(): close_window(false); get_tree().root.get_node("Main").new_game_plus(), "GoldButton"))
		w.body.add_child(UIKit.button("Stay in this world", func(): close_window()))
		open(w), String(G.state.town_name))

func show_grand_ending() -> void:
	## 1.14.0: the last stage is up: the Hall is finished, and with it the story of the shop.
	Sfx.play("level_up")
	story(StoryCut.hall(), func():
		var w := GameWindow.new(); w.hud = self; w.frame("The Grand Card Hall is finished", 330, 0); w.fixed = true
		w.body.add_child(UIKit.label("Day %d.  %s printed.  %d sold.  %s gold earned." % [G.state.day, DB.n(int(G.state.stats.pressed), "card"), G.state.stats.sold, Coin.s(int(G.state.stats.earned))], "Brass", true))
		w.body.add_child(UIKit.label("You did what you set out to do. There are still cards to find, tournaments to win and a shop to run, so stay as long as you like.", "", true))
		w.body.add_child(UIKit.button("Keep playing", func(): close_window(), "GoldButton")); open(w), "The Grand Card Hall")

func _draw_pips() -> void:
	var p = world.player if world else null
	if p == null: return
	var tex := DB.t("ui/dash_pip")
	for i in p.dash_max:
		pips.draw_texture_rect_region(tex, Rect2(4 + i * 11, 0, 9, 9), Rect2(0 if i < p.dash_charges else 9, 0, 9, 9))

func _mspr(name: String, at: Vector2) -> void:
	## 0.92.0: one of the round map's marks, centred on a point and set on whole pixels.
	var t: AtlasTexture = UIKit.sprite("hud", name)
	if t != null: mini.draw_texture(t, (at - t.get_size() / 2.0).round())

var mini_disc: ImageTexture
func _disc() -> ImageTexture:
	## The round map's ground underground where nothing is charted: plain dark, the same circle as the map.
	if mini_disc == null:
		var im := Image.create(60, 60, false, Image.FORMAT_RGBA8)
		for y in 60:
			for x in 60:
				if Vector2(x - 29.5, y - 29.5).length() <= 30.0: im.set_pixel(x, y, Color("141019"))
		mini_disc = ImageTexture.create_from_image(im)
	return mini_disc

func _draw_mini() -> void:
	if world == null or world.map_tex == null: return
	if world.dig != null and world.dig.on():
		if not world.dig.away: world.dig.chart().mini(self)
		return
	if world.charted():                                                # a dungeon or a cave: the lie of the whole place (dim), what you have walked (bright), the way out, and a gold mark on where to go
		# 0.90.0: round like the map above ground, so the corner of the screen looks the same wherever you are
		var zr: Rect2i = world.zone.rect; var pt: Vector2 = world.player.position / DB.TILE - Vector2(zr.position)
		var k := 1.0 if String(world.zone.kind) == "grotto" else 0.5      # a cave is small: a pixel to the tile. A dungeon is drawn at half that, so more of it shows
		if mini_dtex == null or Time.get_ticks_msec() - mini_dms > 200:
			mini_dms = Time.get_ticks_msec(); var src: Image = world.delve_map; var im := Image.create(60, 60, false, Image.FORMAT_RGBA8); var bg := Color("141019")      # 0.92.0: ink 0
			for y in 60:
				for x in 60:
					if Vector2(x - 29.5, y - 29.5).length() > 30.0: continue
					var sx := int(floor(pt.x + (x - 30) / k)); var sy := int(floor(pt.y + (y - 30) / k)); var c := bg
					if src != null and sx >= 0 and sy >= 0 and sx < src.get_width() and sy < src.get_height():
						var q: Color = src.get_pixel(sx, sy)
						if q.a > 0.0: c = bg.lerp(Color(q, 1.0), q.a)
					im.set_pixel(x, y, c)
			if mini_dtex == null: mini_dtex = ImageTexture.create_from_image(im)
			else: mini_dtex.update(im)
		mini.draw_texture(mini_dtex, Vector2(1, 1))
		var in_c := func(q: Vector2) -> bool: return q.distance_to(Vector2(31, 31)) < 26.0
		var rim := func(q: Vector2) -> Vector2: return Vector2(31, 31) + (q - Vector2(31, 31)).limit_length(23.0)
		for q in world.zone.pois:
			if not (q.kind in ["chest", "spring"]) or not world.chart_seen(Vector2i(int(q.tx), int(q.ty))) or (q.kind == "chest" and G.state.poi.has("c%s" % str(q.id))): continue
			var qd: Vector2 = Vector2(31, 31) + (Vector2(int(q.tx), int(q.ty)) - Vector2(zr.position) - pt) * k
			if in_c.call(qd): _mspr("m_chest" if q.kind == "chest" else "m_spring", qd)
		var dg: Vector2i = world.delve_goal()
		if dg.x >= 0: _mspr("m_goal", rim.call(Vector2(31, 31) + (Vector2(dg) - Vector2(zr.position) - pt) * k))
		_mspr("m_exit", rim.call(Vector2(31, 31) + (Vector2(world.zone.entry) - Vector2(zr.position) - pt) * k))
		_mini_you(); return
	if not world.zone.is_empty():
		mini.draw_texture(_disc(), Vector2(1, 1))
		var ex: Vector2 = (Vector2(world.zone.entry) * DB.TILE - world.player.position) / 28.0; ex = Vector2(31, 31) + ex.limit_length(23.0)
		_mspr("m_exit", ex)      # the way out: a lit square with a ladder in it
		_mini_you(); return
	# Above ground: the country round you, a pixel to every two tiles (three screens across), drawn from the ground itself: water, roads, rock,
	# woods, walkways. On it: the dungeon's mouth, the blimp, where to go next, the way home, the other tamers, and what is alive nearby.
	var pt: Vector2i = world.tile_of(world.player.position)
	if mini_tex == null or absi(pt.x - mini_at.x) >= 2 or absi(pt.y - mini_at.y) >= 2 or mini_stamp != world.chart_stamp:
		mini_at = pt; mini_stamp = world.chart_stamp; var data := PackedByteArray(); data.resize(60 * 60 * 4)
		for y in 60:                                                   # 0.88.0: in the map's own colors, and round: a window on the map
			var near := Lands.border(world, pt.y + (y - 30) * 2) >= 0      # 1.18.0: round Mirefen's borders and Emberfall's it shows what is drawn there
			for x in 60:
				var o := (y * 60 + x) * 4; var rr := Vector2(x - 29.5, y - 29.5).length()
				if rr > 30.0: continue
				var c: Color = MapPaint.mini_col(world, Vector2i(pt.x + (x - 30) * 2, pt.y + (y - 30) * 2), near)
				data[o] = int(c.r * 255.0); data[o + 1] = int(c.g * 255.0); data[o + 2] = int(c.b * 255.0); data[o + 3] = 255
		for ky in range((pt.y - 60) >> 4, ((pt.y + 59) >> 4) + 1):          # the trees: a darker pixel where one stands, so a wood reads as a wood
			for kx in range((pt.x - 60) >> 4, ((pt.x + 59) >> 4) + 1):
				for pr in world.props_of(Vector2i(kx, ky)):
					if not pr.alive or not world.tree_like(String(pr.id)): continue
					var mx: int = (int(pr.tx) - pt.x) / 2 + 30; var my: int = (int(pr.ty) - pt.y) / 2 + 30
					if mx < 0 or my < 0 or mx >= 60 or my >= 60 or data[(my * 60 + mx) * 4 + 3] == 0: continue
					var o2 := (my * 60 + mx) * 4; var tc := MapPaint.tree_col(Color8(data[o2], data[o2 + 1], data[o2 + 2]))
					data[o2] = tc.r8; data[o2 + 1] = tc.g8; data[o2 + 2] = tc.b8
		var img := Image.create_from_data(60, 60, false, Image.FORMAT_RGBA8, data)
		if mini_tex == null: mini_tex = ImageTexture.create_from_image(img)
		else: mini_tex.update(img)
	var sub: Vector2 = ((world.player.position / DB.TILE - Vector2(mini_at)) * 0.5).round()      # the picture is redrawn every two tiles: between times it slides, a whole pixel at a time
	mini.draw_texture_rect_region(mini_tex, Rect2(1, 1, 60, 60), Rect2(clampf(sub.x, -1.0, 1.0), clampf(sub.y, -1.0, 1.0), 60, 60))
	var pp: Vector2 = world.player.position / DB.TILE
	var at := func(tile: Vector2, edge: bool) -> Vector2:              # where a tile falls on the minimap; held at the rim if it is further off and edge is asked for
		var d: Vector2 = (tile - pp) * 0.5
		if edge and d.length() > 23.0: d = d.normalized() * 23.0
		return Vector2(31, 31) + d
	var on := func(q: Vector2) -> bool: return q.distance_to(Vector2(31, 31)) < 26.0
	for c in world.creatures:                                          # what is alive nearby: enemies red, everything else pale
		if not is_instance_valid(c) or c.state == Creature.S_DEAD: continue
		var cq: Vector2 = at.call(c.position / DB.TILE, false)
		if on.call(cq): _mspr("m_foe" if (c.is_foe or c.aggro) else "m_life", cq)
	var here: String = world.isle_at(world.player.position)
	if DB.BIOMES.has(here):
		var mo: Dictionary = world.mouth_of(here)
		if not mo.is_empty():                                           # the way into the dungeon: a dark arch
			var mq: Vector2 = at.call(Vector2(mo.tx, mo.ty), false)
			if on.call(mq): _mspr("m_mouth", mq)
		for cv in world.pois:                                          # 1.10.2: the caves
			if cv.kind != "cave" or String(cv.biome) != here: continue
			var vq: Vector2 = at.call(Vector2(cv.tx, cv.ty), false)
			if on.call(vq): _mspr("m_cave", vq)
		for si in world.zone_stations(here):                           # the blimp stations: orange once found, faint before (1.5.0: three to a zone)
			var sq: Vector2 = at.call(Vector2(world.dock_tile(here, si)) + Vector2(2, 1), false); var found: bool = G.station_found(here, si)
			if on.call(sq): _mspr("m_station" if found else "m_station_far", sq)
	var rg: Dictionary = world.route_goal(here)
	if here == "city":                                                # test 2: the gate is shut: the gold mark is the shop your goal sends you to
		var gs := Guide.shop_named(world, G.goal_now(0)) if not G.goal_past(Guide.LAST) else {}; rg = {"t": (gs.door as Vector2) / DB.TILE} if not gs.is_empty() else {}
	if not rg.is_empty(): _mspr("m_goal", at.call(Vector2(rg.t), true))      # where the road leads next: a gold mark, held at the rim while it is far off
	_mspr("m_home", at.call(world.home_way(here) / DB.TILE, true))     # the way home: the shop door, the station you have found here, or the road back south
	if Net.on:                                                        # the other tamers here: blue, held at the rim so you can always tell which way they are
		for other in world.players_here():
			if other == world.player or not is_instance_valid(other): continue
			_mspr("m_hero", at.call(other.position / DB.TILE, true))
	_mini_you()

func _mini_you() -> void:
	## You, as an arrow the way you face (one of eight, drawn as pixel art), and the brass rim of the round map with north marked on it.
	var dir: Vector2 = (world.player.aim as Vector2) if (world.player.aim as Vector2).length() > 0.1 else Vector2.UP
	var ar: AtlasTexture = UIKit.sprite("hud", "arrow_%d" % UIKit.dir8(dir))
	if ar != null: mini.draw_texture(ar, Vector2(26, 26))
	var rim: AtlasTexture = UIKit.sprite("hud", "mini_rim")
	if rim != null: mini.draw_texture(rim, Vector2(0, -4))
	var h := G.hour(); var day := h >= 6.0 and h < 20.0; var a := (h / 24.0) * TAU + PI / 2.0; var o := (Vector2(31, 31) + Vector2(cos(a), sin(a)) * 29.0).round()      # 1.7.0: the time of day: the sun or the moon on the rim, at the top at noon and at the foot at midnight
	mini.draw_circle(o, 5.0, Color("201109")); mini.draw_circle(o, 4.0, Color("fec665") if day else Color("a8c0ff")); mini.draw_circle(o + (Vector2(-1, -1) if day else Vector2(1.5, -1)), 1.6 if day else 2.4, Color("fff6d8") if day else Color("232750"))

var mini_tex: ImageTexture
var mini_dtex: ImageTexture; var mini_dms := 0      # 0.90.0: underground, the round window on the chart
var mini_at := Vector2i(-999, -999)
var mini_stamp := -1

func _quest() -> void:
	if G.state.is_empty(): return
	if G.state.journal < DB.JOURNAL.size():
		quest_t.text = _task_text(); quest_d.text = String(DB.JOURNAL[G.state.journal][2]) + "\nReward: " + G.reward_words(G.goal_reward(int(G.state.journal)))
	else: quest_t.text = "Keep exploring"; quest_d.text = "You have finished every goal."
	quest_show = 3.0; quest_panel.reset_size()

const TIP_TIME := 7.0          # how long a tip stays if you leave it alone
const TIP_GAP := 25.0          # and the least quiet between one tip and the next
func dismiss() -> void:
	## Close whatever is on the screen that is not a window: the tip, and every notice.
	if tip_t > 0.0: tip_t = 0.0
	for c in toasts.get_children(): c.queue_free()
	news_queue.clear(); news_gap = 6.0
	quest_show = minf(quest_show, 0.0)

func _unhandled_key_input(ev: InputEvent) -> void:
	if ev is InputEventKey and ev.pressed and not ev.echo and ev.keycode == KEY_X and window == null and (tip_t > 0.0 or toasts.get_child_count() > 0): dismiss()

func toast(text: String, icon := "star") -> void:
	for c in toasts.get_children():                                    # the same thing twice is said once
		if c.has_meta("text") and String(c.get_meta("text")) == text and not c.is_queued_for_deletion(): return
	if toasts.get_child_count() >= 2: toasts.get_child(0).queue_free()
	var p := PanelContainer.new(); p.add_theme_stylebox_override("panel", UIKit.piece("hud_notice", 7, 4, 6, 6, 9, 2, 6, 5)); p.mouse_filter = Control.MOUSE_FILTER_STOP; p.set_meta("text", text)
	p.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND; p.gui_input.connect(func(ev): if ev is InputEventMouseButton and ev.pressed: p.queue_free())
	var h := UIKit.hbox(5); p.add_child(h); var ic := UIKit.icon_rect(icon); ic.size_flags_vertical = Control.SIZE_SHRINK_BEGIN; h.add_child(ic); var l := UIKit.label(text, "", true); l.add_theme_font_size_override("font_size", 13); l.add_theme_constant_override("line_spacing", -3); l.custom_minimum_size.x = 164; h.add_child(l)
	toasts.add_child(p); p.modulate.a = 0.0; p.create_tween().tween_property(p, "modulate:a", 1.0, 0.15)      # it fades up
	var tw := p.create_tween(); tw.tween_interval(2.0 + text.length() * 0.03); tw.tween_property(p, "modulate:a", 0.0, 0.5); tw.tween_callback(p.queue_free)      # long enough to read: longer lines stay longer

func _hud_bar(col: Color, at: Vector2, sz: Vector2) -> ProgressBar:
	## 0.90.0: a bar of the heads-up display: a dark sunk track with a hard outline, and its fill lit along the top.
	var p := ProgressBar.new(); p.show_percentage = false; p.max_value = 1.0; p.step = 0.0; p.position = at; p.size = sz; p.custom_minimum_size = sz; p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	p.add_theme_stylebox_override("background", UIKit.bar_box(UIKit.WOOD_LO, true)); p.add_theme_stylebox_override("fill", UIKit.bar_box(col)); return p

class Vitals extends Control:
	## 0.90.0: the plate behind the health and mana bars, and the level medallion at its left end: brass round a walnut disc, the level
	## in it, and how far through the level you are as a bright arc running round the brass from the top.
	## 0.92.0: the medallion is pixel art made on whole pixels (it was circles and arcs at fractional sizes, smoother than the art's own
	## pixels), in palette steps: a dark rim, the brass ring lit on its upper left, gold where the level's experience has reached, a dark line,
	## and the walnut disc. It is made again only when the arc moves on by a step.
	var hud
	var hp_s := -1.0         # the bar as it is drawn: it runs to the figure, and what a blow took stays pale behind it for a moment
	var hp_g := -1.0
	var mp_s := -1.0
	var hold := 0.0
	func step(dt: float) -> void:
		var h: float = hud.hp_bar.value; var m: float = hud.mp_bar.value
		if hp_s < 0.0: hp_s = h; hp_g = h; mp_s = m
		if h < hp_s - 0.004: hold = 0.45
		hp_s = move_toward(hp_s, h, dt * 3.0); mp_s = move_toward(mp_s, m, dt * 3.0); hold -= dt
		if hold <= 0.0: hp_g = move_toward(hp_g, hp_s, dt * 0.8)
		hp_g = maxf(hp_g, hp_s)
	static var _faces := {}
	static func face() -> ImageTexture:
		## 1.7.0: you, as you look now, helm and all, in a round window: your own figure's head. 1.10.1: at one and a half times its size, so the whole
		## face shows, hair to chin, above the plate with your level. (At twice its size only the forehead fitted.) Two texels to a pixel of the screen.
		var look: Dictionary = G.state.player.get("look", {}); var worn := [0, 0, 0]; var i := 0
		for slot in ["body", "head", "feet"]:
			var gid := G.worn(slot); var tr := DB.gear_no(gid) if gid != "" else 0
			if tr >= 100 and not Looks.zone_art(["body", "helm", "boots"][i], tr, Looks.fix(look)): tr = DB.gear_art(tr)
			worn[i] = tr; i += 1
		var k := str(look) + str(worn)
		if _faces.has(k): return _faces[k]
		var src: Image = Looks.baked(look, worn).get_image().get_region(Rect2i(0, 40, 32, 40))
		var im := Image.create(64, 64, false, Image.FORMAT_RGBA8)
		for y in 64:
			for x in 64:
				var d := Vector2(x - 31.5, y - 31.5).length() / 2.0
				if d > 16.2: continue
				var c := Color("3a8a8c") if d < 12.0 or (x / 2 + y / 2) % 2 == 0 else Color("146169"); var q := src.get_pixel(clampi(5 + (x + 2) / 3, 0, 31), clampi(2 + y / 3, 0, 39))
				if q.a > 0.5: c = q
				im.set_pixel(x, y, c)
		if _faces.size() > 24: _faces.clear()
		_faces[k] = ImageTexture.create_from_image(im); return _faces[k]
	func _fill(at: Vector2, w: float, h: int, v: float, cols: Array) -> void:
		## A bar cut to a point, lit along its top.
		var n := int(roundf(w * clampf(v, 0.0, 1.0)))
		if n <= 0: return
		for y in h:
			var inset := absi(y - h / 2); var len := mini(n, int(w) - inset)
			if len > 0: draw_rect(Rect2(at.x, at.y + y, len, 1), cols[2] if y == 0 else (cols[0] if y == h - 1 else cols[1]))
		if v < 0.995 and v > 0.02: draw_rect(Rect2(at.x + mini(n, int(w) - h / 2) - 1, at.y + 1, 1, h - 2), cols[3])
	func _draw() -> void:
		draw_texture(UIKit.kit("hud_hp"), Vector2(38, 4)); draw_texture(UIKit.kit("hud_mp"), Vector2(38, 18))
		if hp_g > hp_s: _fill(Vector2(38, 6), 120.0, 9, hp_g, [Color("e0b0a0"), Color("fbd9c4"), Color("ffffff"), Color("ffffff")])
		_fill(Vector2(38, 6), 120.0, 9, hp_s, [Color("8b0a2b"), Color("c32d3f"), Color("ff5a5a"), Color("feb0a0")] if hp_s > 0.25 or fmod(Time.get_ticks_msec() / 1000.0, 0.7) < 0.4 else [Color("c32d3f"), Color("ff5a5a"), Color("fc8a7c"), Color("ffffff")])
		_fill(Vector2(38, 20), 89.0, 5, mp_s, [Color("224890"), Color("3b73c4"), Color("5aa6ff"), Color("b0d8fd")])
		draw_texture_rect(face(), Rect2(5, 5, 32, 32), false); draw_texture(UIKit.kit("hud_medal"), Vector2.ZERO)
		var xp: float = clampf(float(G.state.player.xp) / float(maxi(1, G.xp_need(int(G.state.player.level)))), 0.0, 1.0); var steps := int(xp * 72.0)      # experience: gold running round the ring from the top
		for i in steps:
			var a := i / 72.0 * TAU - PI / 2.0; var v := Vector2(20.5, 20.5) + Vector2(cos(a), sin(a)) * 18.0
			if v.y < 33.0 or v.x < 11.0 or v.x > 30.0: draw_rect(Rect2(v.floor(), Vector2(2, 2)), Color("fec665") if (cos(a) + sin(a)) < 0.3 else Color("e6b832"))
		var f: Font = DB.fonts["Jersey15-Regular"]; var lv := str(int(G.state.player.level)); draw_string(f, Vector2(11, 43), lv, HORIZONTAL_ALIGNMENT_CENTER, 20, 12, UIKit.BRASS_HI)
	func _get_tooltip(at: Vector2) -> String:
		if at.distance_to(Vector2(21, 21)) < 21.0: return "Level %d  ·  %d of %d experience" % [int(G.state.player.level), int(G.state.player.xp), G.xp_need(int(G.state.player.level))]
		return ""

class Spend extends Control:
	## 1.10.1: a small gold plus on the rim of the level medal while there are stat or skill points to spend, breathing slowly. A click opens the page they are spent on.
	var hud; var t := 0.0; var look := 0.0
	func _init() -> void: mouse_filter = Control.MOUSE_FILTER_STOP; mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	func tick(dt: float) -> void:
		t += dt; look -= dt
		if look <= 0.0:
			look = 0.4; var st: int = maxi(0, G.stat_points()); var sk: int = maxi(0, G.skill_points()); visible = st + sk > 0; var says := []
			if st > 0: says.append("%d stat point%s" % [st, "" if st == 1 else "s"])
			if sk > 0: says.append("%d passive%s" % [sk, "" if sk == 1 else "s"])
			tooltip_text = "You have %s to pick. Press %s." % [" and ".join(says), G.key_name("skills")]
		if visible: queue_redraw()
	func _gui_input(e: InputEvent) -> void:
		if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT: accept_event(); hud.open_menu("Hero")
	func _draw() -> void:
		var c := Vector2(8, 8); var g := 0.5 + 0.5 * sin(t * 3.2); draw_circle(c, 8.0 + g, Color(1.0, 0.85, 0.35, 0.16 + 0.14 * g))
		for r in [[7.0, UIKit.NIGHT], [6.0, Color("9d6c0b")], [5.0, Color("e6b832").lerp(Color("fff2c0"), 0.35 * g)]]:      # a disc in whole pixels: dark ring, brass, gold
			for y in range(-int(r[0]), int(r[0]) + 1):
				var w := int(sqrt(float(r[0] * r[0]) + 2.0 - y * y)); draw_rect(Rect2(c.x - w, c.y + y, w * 2 + 1, 1), r[1])
		draw_rect(Rect2(c.x - 3, c.y - 1, 7, 3), UIKit.NIGHT); draw_rect(Rect2(c.x - 1, c.y - 3, 3, 7), UIKit.NIGHT)
