class_name MenuWindow
extends GameWindow
## The main menu: bag and crafting, cards and deck, creatures, codex, journal and map.

const TABS := ["Hero", "Bag", "Cards", "Essence", "Codex", "Goals", "Map"]
static func slot_icon(id: String) -> Texture2D:
	## 0.92.0: what a slot of the Bag or the stock shows: the item drawn at 24 px, 1:1; the 16 px icon only if it has no 24 px drawing.
	var t: Texture2D = DB.icon24(id); return t if t != null else DB.icon(id)
var tab := "Bag"
var sel_card := 0
var cards_view := "Creatures"
var card_page := 0               # 1.7.0: the spread the binder is open at
var sel_spell := ""
var proof_sel := 0               # 1.0.2: the proof looked at on the Cards page's Proofs view
var codex_biome := "meadow"

## The pages, along the top: [name, icon, the action whose key opens it, the cloth of its pennant].
const NAV := [["Hero", "shield", "skills", "red"], ["Bag", "bag", "bag", "leather"], ["Cards", "deck", "cards", "green"], ["Essence", "essence", "", "purple"], ["Codex", "book", "", "blue"], ["Goals", "star", "journal", "orange"], ["Map", "map", "map", "teal"]]
var fresh := true           # just opened, or just turned to a new page: the page slides in and its figures count up
var bag_sel := "wood"
var bag_view := "bag"            # which numbers the Bag page shows: "bag" for what you carry, "stock" for what is in the shop's stock

var skills_view := "combat"       # 0.90.0: the right-hand page of the Hero screen shows your combat skills, or your professions
var prof_sel := "charisma"
var gear_sel := ""                # the place on the hero that is picked
var sheet: TextureRect            # 1.7.0: the picture the page stands on
var stage_: Control
var wheel := Callable()           # what the mouse wheel does on this page (the binder turns its pages)

static func page_of(t: String) -> String:
	## Older names for a page.
	return {"Gear": "Hero", "Skills": "Hero", "Journal": "Goals"}.get(t, t)

func _init(h, start: String) -> void:
	hud = h; tab = page_of(start); codex_biome = G.state.start_biome
	_book()
	for n in NAV:
		var tb := add_tab(String(n[0]), go.bind(String(n[0])), String(n[1]), G.key_name(String(n[2])) if String(n[2]) != "" else "")
		for st in ["normal", "hover", "pressed", "disabled"]: tb.add_theme_stylebox_override(st, UIKit.pennant(String(n[3]), st))
		tb.add_theme_stylebox_override("hover_pressed", UIKit.pennant(String(n[3]), "pressed")); tb.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
		for c in ["font_color", "font_hover_color", "font_pressed_color", "font_hover_pressed_color", "font_focus_color"]: tb.add_theme_color_override(c, UIKit.CREAM)
	tab_keys()
func _ready() -> void: rebuild()      # 1.7.0: laid out once it is on the screen: before that nothing knows its own size

func _book() -> void:
	## 1.7.0: the book fills the screen. Under everything is the page's picture; the pennants hang from a beam along the top of it.
	custom_minimum_size = Vector2(640, 360); size = custom_minimum_size; add_theme_stylebox_override("panel", StyleBoxEmpty.new())
	sheet = TextureRect.new(); sheet.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST; sheet.mouse_filter = Control.MOUSE_FILTER_STOP; add_child(sheet)
	body = UIKit.vbox(0); body.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_child(body)
	foot = UIKit.hbox(0); _foot_bar = PanelContainer.new(); _foot_bar.visible = false; _foot_bar.add_child(foot); add_child(_foot_bar)
	band = PanelContainer.new(); band.add_theme_stylebox_override("panel", StyleBoxEmpty.new()); band.size_flags_vertical = Control.SIZE_SHRINK_BEGIN; band.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_child(band)
	head = UIKit.hbox(6); head.custom_minimum_size.y = 28; head.mouse_filter = Control.MOUSE_FILTER_IGNORE; band.add_child(head); head.add_child(UIKit.spacer(10, 1))
	title_label = UIKit.label(""); title_label.visible = false; head.add_child(title_label); sub_label = UIKit.label(""); sub_label.visible = false; head.add_child(sub_label)
	tab_row = UIKit.hbox(2); tab_row.size_flags_vertical = Control.SIZE_SHRINK_BEGIN; tab_row.mouse_filter = Control.MOUSE_FILTER_IGNORE; head.add_child(tab_row); head.add_child(UIKit.spacer())
	money = MoneyView.new(false); money.size_flags_vertical = Control.SIZE_SHRINK_BEGIN; money.mouse_filter = Control.MOUSE_FILTER_STOP; money.custom_minimum_size.y = 19; head.add_child(money); _gold = money.shop_lbl
	var cb := UIKit.button("", func(): hud.close_window(), "CloseButton"); cb.tooltip_text = "Close  (Esc)"; cb.size_flags_vertical = Control.SIZE_SHRINK_BEGIN; cb.custom_minimum_size = Vector2(20, 20); cb.name = "Close"; head.add_child(cb); head.add_child(UIKit.spacer(4, 1))
	G.changed.connect(_mark); _purse()

func stage(scene: String) -> Control:
	## Set the page's picture and return the clear sheet over it that the page's things are laid on by hand.
	sheet.texture = DB.t("ui/scene_" + scene); stage_ = Control.new(); stage_.custom_minimum_size = Vector2(640, 360); stage_.mouse_filter = Control.MOUSE_FILTER_IGNORE; body.add_child(stage_); return stage_
func put(c: Control, at: Vector2, sz: Vector2) -> Control:
	## Lay one thing on the page, at whole pixels.
	c.position = at; c.custom_minimum_size = sz; c.size = sz; stage_.add_child(c); c.position = at; c.size = sz; return c
func column(at: Vector2, sz: Vector2, sep := 3) -> VBoxContainer:
	## A column of ordinary rows laid on the page; it scrolls if it is ever longer than its place.
	var v := UIKit.vbox(sep); put(UIKit.scroll(v, sz), at, sz); return v

func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.pressed and wheel.is_valid() and e.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]: wheel.call(-1 if e.button_index == MOUSE_BUTTON_WHEEL_UP else 1); accept_event()

func go(t: String) -> void:
	if t == tab: _sync_tabs(); return
	tab = page_of(t); fresh = true; Sfx.play("ui_click", 0.7); rebuild()

func _sync_tabs() -> void:
	## Which pennant hangs low, and a round of red wax on any page that is waiting for you.
	for bt in tabs_here():
		var t := String(bt.get_meta("tab")); bt.set_pressed_no_signal(t == tab)
		var n := 0
		if t == "Hero": n = maxi(0, G.skill_points()) + G.perks_ready() + G.stat_points()
		elif t == "Goals": n = G.milestones().filter(func(m): return m.ready).size()
		_seal(bt, n)

func _seal(bt: Button, n: int) -> void:
	## 1.7.0: how many things wait on that page: a small round of wax over the corner of its picture, never over its name.
	for old in bt.get_children():
		if old.name == "Badge": bt.remove_child(old); old.queue_free()
	if n <= 0: return
	var d := Control.new(); d.name = "Badge"; d.mouse_filter = Control.MOUSE_FILTER_IGNORE; d.position = Vector2(-1, -1); d.size = Vector2(13, 13); bt.add_child(d); var words := str(n) if n < 10 else "9+"
	d.draw.connect(func(): d.draw_texture(UIKit.kit("dot"), Vector2.ZERO); d.draw_string(DB.fonts["Jersey15-Regular"], Vector2(0, 10), words, HORIZONTAL_ALIGNMENT_CENTER, 13, 10 if n < 10 else 9, UIKit.CREAM))

func refresh() -> void:
	watch_sales = tab == "Cards"                                       # 0.88.0: only the Cards page shows what a sale takes away
	wheel = Callable(); _sync_tabs()
	match tab:
		"Hero": BookHero.build(self)
		"Bag": BookBag.build(self)
		"Cards": BookCards.build(self)
		"Essence": BookEssence.build(self)
		"Codex": BookCodex.build(self)
		"Goals": BookGoals.build(self)
		"Map": BookMap.build(self)
	if fresh:                                                          # turning a page: it fades up
		fresh = false; stage_.modulate.a = 0.0; stage_.create_tween().tween_property(stage_, "modulate:a", 1.0, 0.16).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)

func set_bar(b: ProgressBar, v: float) -> void:
	## A bar fills to its mark when the page is turned to, and simply stands at it afterwards.
	if fresh: b.value = 0.0; b.create_tween().tween_property(b, "value", v, 0.45).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT).set_delay(0.08)
	else: b.value = v

var card_filter := ""             # 0.94.0: the Cards page shows only this element ("" all of them)
var card_sort := "best"
var hide_deck := false            # leave out the cards already in your deck
var spell_kind := ""              # the spell view: only this kind of card
var owned_only := false

func _bonus_text() -> String:
	var b: Dictionary = G.bonus; var a := []
	if b.hp > 0: a.append("+%d health" % b.hp)
	if b.atk > 0: a.append("+%d%% attack" % b.atk)
	if b.def > 0: a.append("-%d%% damage" % b.def)
	if b.mana > 0: a.append("+%d mana" % b.mana)
	if b.regen > 0: a.append("+%.1f mana/s" % b.regen)
	if b.speed > 0: a.append("+%d%% speed" % b.speed)
	if b.crit > 0: a.append("+%d%% crit" % b.crit)
	if b.steal > 0: a.append("+%.1f%% lifesteal" % minf(b.steal, DB.STEAL_CAP))
	if b.kin != "": a.append("Kinship: " + DB.biome_info(b.kin).name)
	return ", ".join(a) if not a.is_empty() else "No deck bonuses yet."

var skill_sel := "rush"
var goal_tab := "Today"
# ------------------------------------------------------------------ map
class MapLegend extends Control:
	## What the marks on the map mean: each mark as the map draws it, and a word or two. Two columns.
	## 0.92.0: the same pixel-art marks the map uses (UIKit.sprite "map_marks"), each set on whole pixels.
	var rows := []
	var cols := 2
	const SPR := {"road": "road", "track": "track", "sight": "ring", "goal": "flag", "camp": "camp", "mouth": "mouth", "boss": "boss", "dock": "blimp", "dock_far": "blimp_far",
		"shop": "house_shop", "lot": "house_lot", "home": "house_home", "ink0": "ink0", "ink1": "ink1", "ink2": "ink2", "ink3": "ink3", "you": "you_0"}
	func _draw() -> void:
		var f: Font = DB.fonts["Jersey10-Regular"]; var half := floorf(size.x / 2.0)
		for i in rows.size():
			var q := Vector2(7 + (i % 2) * half, 7 + (i / 2) * 15) if cols == 2 else Vector2(9, 7 + i * 15); var k := String(rows[i][0])
			if k == "inks":
				for n2 in 4:
					var t2: AtlasTexture = UIKit.sprite("map_marks", "ink%d" % n2)
					if t2 != null: draw_texture(t2, (q + Vector2(-7 + n2 * 4, -2)).round())
			else:
				var t: AtlasTexture = UIKit.sprite("map_marks", String(SPR.get(k, "house_home")))
				if t != null:
					var sz := t.get_size(); if k == "goal": draw_texture(t, (q - Vector2(1, 9)).round())
					else: draw_texture(t, (q - (sz / 2.0 if sz.x <= 15.0 else Vector2(7, sz.y / 2.0))).round())
			draw_string(f, q + Vector2(10 if cols == 2 else 13, 5), String(rows[i][1]), HORIZONTAL_ALIGNMENT_LEFT, -1, 14, Color("2d1b12"))

var map_region := -2                # which map the Map page shows: -2 the place you are in, 0 to 3 a whole region
var map_boss := ""                  # the zone whose boss you clicked
var map_inks := false               # whether the zone map shows where ink plants grow
