class_name YardPanel
extends Control
## The practice yard's panel, down the right side of the screen: six pages (made weapons, zone weapons, abilities, talents, modifiers, targets), what is in
## hand and what it does, and the damage meter. Everything takes effect at once, and the yard stays in view. Tab puts it away; Z and X step through the weapons.
const PAGES := [["made", "Weapons"], ["zones", "By zone"], ["skills", "Abilities"], ["talents", "Talents"], ["mods", "Modifiers"], ["yard", "Targets"]]
const W := 184.0
const IN := 172.0                    # what fits between its edges
const HELP := [["WASD", "Move"], ["Left mouse", "Attack. Hold to charge"], ["Right mouse", "The weapon's own move"], ["Space", "Dash. Hold to run"], ["1 to 5", "Abilities"], ["Z and X", "Last or next weapon"], ["Tab", "Hide the panel"]]
var yard: Yard
var open := true
var page := "made"
var frame: PanelContainer
var tabs: Array = []
var list: VBoxContainer              # the page itself, in its scroll
var scroll: ScrollContainer
var about: VBoxContainer             # what is picked: a weapon, an ability, a modifier
var meter: Control
var flap: Button                     # what brings the panel back
var help: PanelContainer
var slot := 0                        # the key the next ability goes on
var rank := 3
var picked := ""                     # the ability, talent or modifier last clicked
var plus := 0
var follow := false                  # stepped to with Z or X: the page turns to where it is
var mods: Array = []                 # the modifiers put on zone weapons
var powers := {}                     # the armor powers worn: key -> pieces

func _ready() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT); mouse_filter = Control.MOUSE_FILTER_IGNORE
	frame = PanelContainer.new(); frame.theme_type_variation = "Dark"; frame.position = Vector2(640 - W, 0); frame.size = Vector2(W, 360); frame.custom_minimum_size = Vector2(W, 360); frame.mouse_filter = Control.MOUSE_FILTER_STOP; add_child(frame)
	var pad := MarginContainer.new(); frame.add_child(pad)
	for sd in ["left", "right", "top", "bottom"]: pad.add_theme_constant_override("margin_" + sd, 0)
	var v := UIKit.vbox(3); pad.add_child(v)
	var top := UIKit.hbox(3); v.add_child(top)
	var t := UIKit.label("Practice yard", "LightTitle"); t.add_theme_font_size_override("font_size", 16); t.size_flags_horizontal = Control.SIZE_EXPAND_FILL; top.add_child(t)
	var hide := _btn("Hide", func(): toggle(), 36.0); hide.tooltip_text = "Hide the panel (Tab)"; top.add_child(hide)
	var g := GridContainer.new(); g.columns = 3; g.add_theme_constant_override("h_separation", 2); g.add_theme_constant_override("v_separation", 2); v.add_child(g)
	for q in PAGES: var b := _btn(String(q[1]), func(): turn(String(q[0])), float({"made": 55, "talents": 55, "zones": 58, "mods": 58}.get(q[0], 55))); b.clip_text = true; b.set_meta("page", q[0]); g.add_child(b); tabs.append(b)
	list = UIKit.vbox(3); list.size_flags_horizontal = Control.SIZE_EXPAND_FILL; scroll = ScrollContainer.new(); scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED; scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL; scroll.custom_minimum_size = Vector2(IN, 120); scroll.add_child(list); v.add_child(scroll)
	var card := PanelContainer.new(); card.add_theme_stylebox_override("panel", UIKit.sunk_box(Color("efe2c4"), Color("5a3a22"), 5, 3)); card.custom_minimum_size = Vector2(IN, 146); v.add_child(card)
	about = UIKit.vbox(0); about.size_flags_horizontal = Control.SIZE_EXPAND_FILL; var asc := ScrollContainer.new(); asc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED; asc.add_child(about); card.add_child(asc)
	meter = Control.new(); meter.position = Vector2(5, 55); meter.size = Vector2(IN, 34); meter.mouse_filter = Control.MOUSE_FILTER_STOP; meter.tooltip_text = "Damage per second, until you stop hitting for 3 seconds.\nClick to start over."; meter.draw.connect(_draw_meter)
	meter.gui_input.connect(func(e): if e is InputEventMouseButton and e.pressed: yard.reset_meter(); Sfx.play("ui_click", 0.5)); add_child(meter)
	flap = _btn("Weapons and abilities (Tab)", func(): toggle(), 150.0); flap.position = Vector2(484, 6); flap.visible = false; add_child(flap)
	_help(); turn("made")

func _btn(text: String, cb: Callable, wide := 0.0, on := false) -> Button:
	var b := UIKit.button(text, cb, "GoldButton" if on else "Small"); b.focus_mode = Control.FOCUS_NONE; b.add_theme_font_override("font", DB.fonts["Jersey10-Regular"]); b.add_theme_font_size_override("font_size", 14); b.custom_minimum_size = Vector2(wide, 17); b.clip_text = false
	return b
func _help() -> void:
	help = PanelContainer.new(); help.add_theme_stylebox_override("panel", UIKit.glass_box(6, 4)); help.position = Vector2(5, 93); help.mouse_filter = Control.MOUSE_FILTER_STOP; add_child(help)
	var g := GridContainer.new(); g.columns = 2; g.add_theme_constant_override("h_separation", 6); g.add_theme_constant_override("v_separation", -3); help.add_child(g)
	for q in HELP: g.add_child(_say(String(q[0]), "Gold", 12)); g.add_child(_say(String(q[1]), "Light", 12))
	var x := _btn("Hide", func(): help.visible = false, 34.0); g.add_child(x)
func _say(text: String, look := "Soft", px := 12, wrap := false) -> Label:
	var l := UIKit.label(text, look, wrap); l.add_theme_font_size_override("font_size", px); l.add_theme_constant_override("line_spacing", -4); l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if wrap: l.custom_minimum_size.x = IN - 18.0
	return l

func toggle() -> void: open = not open; frame.visible = open; flap.visible = not open; Sfx.play("ui_open" if open else "ui_close", 0.5)
func over() -> bool:
	## The pointer is on the panel, or on the display's own things: a click there is not a swing.
	if yard.touch != null and yard.touch.on: return false
	var c := get_viewport().gui_get_hovered_control(); return c != null and (c == frame or frame.is_ancestor_of(c) or c == flap or c == meter or c == help or help.is_ancestor_of(c))
func turn(to: String) -> void:
	page = to; Sfx.play("ui_click", 0.5); picked = String(G.skill_bar()[slot]) if to == "skills" else ""
	for b in tabs:
		b.theme_type_variation = "GoldButton" if b.get_meta("page") == page else "Small"
		for st in ["normal", "hover", "pressed"]:                     # with less at its sides than a button has, so six fit
			b.remove_theme_stylebox_override(st); var sb: StyleBox = b.get_theme_stylebox(st).duplicate(); sb.content_margin_left = 3.0; sb.content_margin_right = 3.0; b.add_theme_stylebox_override(st, sb)
	fill(true)
func fill(fresh := false) -> void:
	var at := 0 if fresh else scroll.scroll_vertical; UIKit.clear(list)
	match page:
		"made": _made()
		"zones": _zones()
		"skills": _skills(true)
		"talents": _skills(false)
		"mods": _mods()
		"yard": _yard()
	tell(); await get_tree().process_frame; scroll.scroll_vertical = at; frame.size = Vector2(W, 360)
	if follow: follow = false; for b in list.find_children("*", "Button", true, false): if b.toggle_mode and b.button_pressed: scroll.ensure_control_visible(b)

# ------------------------------------------------------------------ weapons
func all_ids() -> Array:
	if page == "zones" or ":" in yard.in_hand(): return DB.ZONE_ORDER.reduce(func(a, z): return a + DB.zone_weapon_ids(z), [])
	var out := []
	for t in DB.WEAPON_ORDER: for g in range(1, 7): out.append("%s_%d" % [t, g])
	return out
func step(by: int) -> void:
	var L := all_ids(); var i: int = L.find(DB.bare(yard.in_hand())); follow = true; pick(String(L[posmod(i + by, L.size())]))
func pick(id: String) -> void:
	picked = ""; yard.take(Mods.write(DB.bare(id), plus, mods) if ":" in id else id); Sfx.play("ui_click", 0.7)
	if page in ["made", "zones", "mods"]: fill()
	else: tell()
func _row(ids: Array) -> HBoxContainer:
	var h := UIKit.hbox(1); var held: String = DB.bare(yard.in_hand())
	for id in ids: var b := GearUI.tile(GearUI.info(String(id)).merged({"worn": false}, true), id == held, func(): pick(String(id)), 25); b.custom_minimum_size = Vector2(26, 26); h.add_child(b)
	return h
func _made() -> void:
	for t in DB.WEAPON_ORDER: list.add_child(_row(range(1, 7).map(func(g): return "%s_%d" % [t, g])))
func _zones() -> void:
	for z in DB.ZONE_ORDER: list.add_child(_say(String(DB.BIOME[z].name), "Light", 13)); list.add_child(_row(DB.zone_weapon_ids(z)))

# ------------------------------------------------------------------ abilities and talents
const LEVELS := [1, 11, 22]            # 2.2.0: how strong an ability is goes by the level of the armor it is on
func _ranks(active: bool) -> HBoxContainer:
	var h := UIKit.hbox(2); h.add_child(_say("Level" if active else "Rank", "Light", 13))
	for r in [1, 2, 3]:
		h.add_child(_btn(str(LEVELS[r - 1]) if active else str(r), func():
			rank = r; Sfx.play("ui_click", 0.6)
			if active: G.lend(G.skill_bar().duplicate(), int(LEVELS[r - 1]))
			else: for k in G.state.player.skills.keys(): yard.learn(String(k), r)
			fill(), 20.0, rank == r))
	return h
func _skills(active: bool) -> void:
	if active:
		list.add_child(_say("Click a key, then the ability for it.", "Light", 12)); var keys := UIKit.hbox(3); list.add_child(keys)
		for i in G.BAR:
			var ic := SkillIcon.new().setup(String(G.skill_bar()[i]), 24); ic.key = str(i + 1); ic.chosen = i == slot; ic.mouse_filter = Control.MOUSE_FILTER_STOP; keys.add_child(ic)
			ic.gui_input.connect(func(e): if e is InputEventMouseButton and e.pressed: slot = i; picked = String(G.skill_bar()[i]); Sfx.play("ui_click", 0.6); fill())
	else: list.add_child(_say("Click one to turn it on or off.", "Light", 12))
	var rk := _ranks(active); list.add_child(rk)
	if not active: rk.add_child(_btn("All", func(): _every(true), 24.0)); rk.add_child(_btn("None", func(): _every(false), 32.0))
	for s in (Abil.PLACES if active else DB.STATS):                     # by the piece of armor an ability comes with; a passive by the color of its picture
		var h := UIKit.hbox(3); var nm := _say(String(GearUI.SLOT_NAME[s]) if active else String(DB.STAT_NAME[s]).left(8), "Light", 13); nm.custom_minimum_size.x = 42; nm.size_flags_vertical = Control.SIZE_SHRINK_CENTER; h.add_child(nm); list.add_child(h)
		for id in (Abil.SLOTS[s] if active else DB.PASSIVES.filter(func(q): return String(DB.SKILLS[q].stat) == s)):
			var d: Dictionary = DB.SKILLS[id]; var ic := SkillIcon.new().setup(String(id), 22 if active else 18); var have: bool = G.skill_bar().has(id) if active else G.skill_rank(id) > 0
			ic.chosen = have; ic.mouse_filter = Control.MOUSE_FILTER_STOP; ic.tooltip_text = String(d.name); h.add_child(ic)
			ic.gui_input.connect(func(e): if e is InputEventMouseButton and e.pressed: _choose(String(id), active))
func _choose(id: String, active: bool) -> void:
	picked = id; Sfx.play("ui_click", 0.7)
	if active: var l2: Array = G.skill_bar().map(func(q): return "" if String(q) == id else q); l2[slot] = id; G.lend(l2, int(LEVELS[rank - 1])); slot = (slot + 1) % G.BAR
	else: yard.learn(id, 0 if G.skill_rank(id) > 0 else rank)
	fill()
func _every(on: bool) -> void:
	for id in DB.SKILLS: if not DB.SKILLS[id].active: yard.learn(String(id), rank if on else 0)
	picked = ""; fill()

# ------------------------------------------------------------------ modifiers
func _mods() -> void:
	var h := UIKit.hbox(2); list.add_child(h)
	for n in 6: h.add_child(_btn("+%d" % n, func(): plus = n; _remake(), 24.0, plus == n))
	list.add_child(_say("On the weapon, up to three:", "Light", 12)); _chips(Mods.WEAPON.keys(), func(k): return String(Mods.WEAPON[k][0]), func(k): return mods.has(k), func(k):
		if mods.has(k): mods.erase(k)
		elif mods.size() < Mods.MOST: mods.append(k)
		else: mods = mods.slice(1) + [k]
		picked = "m:" + String(k); _remake())
	list.add_child(_say("On armor. Click twice for two:", "Light", 12)); _chips(Mods.POWER.keys(), func(k): return String(Knacks.SETS[Mods.POWER[k][0]][0]) + (" 2" if int(powers.get(k, 0)) == 2 else ""), func(k): return powers.has(k), func(k):
		var n := int(powers.get(k, 0)) + 1; powers.erase(k)
		if n <= 2:
			while powers.values().reduce(func(a, b): return a + b, 0) + n > 4: powers.erase(powers.keys()[0])
			powers[k] = n
		picked = "p:" + String(k); Sfx.play("ui_click", 0.7); yard.wear(powers); fill())
func _chips(keys: Array, words: Callable, on: Callable, cb: Callable) -> void:
	var g := GridContainer.new(); g.columns = 2; g.add_theme_constant_override("h_separation", 2); g.add_theme_constant_override("v_separation", 2); list.add_child(g)
	for k in keys: g.add_child(_btn(words.call(k), func(): cb.call(k), 78.0, on.call(k)))
func _remake() -> void:
	## The weapon in hand, made again with what is picked. Only what is found in the zones has modifiers: with a made one in hand, a zone's of its kind is taken up.
	var id: String = DB.bare(yard.in_hand())
	if not ":" in id:
		var ty := id.split("_")[0]
		for q in DB.ZONE_ORDER.reduce(func(a, z): return a + DB.zone_weapon_ids(z), []): if String(DB.zone_weapon(q).type) == ty: id = q; break
	yard.take(Mods.write(id, plus, mods)); Sfx.play("ui_click", 0.7); fill()

# ------------------------------------------------------------------ the yard
func _yard() -> void:
	list.add_child(_btn("Sparring partner", func(): yard.spar(); Sfx.play("ui_click", 0.7), 158.0))
	list.add_child(_say("Send in enemies that fight back:", "Light", 12)); var g := GridContainer.new(); g.columns = 2; g.add_theme_constant_override("h_separation", 2); g.add_theme_constant_override("v_separation", 2); list.add_child(g)
	for i in Yard.BANDS.size(): g.add_child(_btn(String(Yard.BANDS[i][0]), func(): yard.send(i); Sfx.play("ui_click", 0.7), 78.0))
	var lv := UIKit.hbox(2); lv.add_child(_say("Level", "Light", 13)); list.add_child(lv)
	for n in [2, 5, 10, 15, 20]: lv.add_child(_btn(str(n * 3 - 2), func(): yard.foe_level = n; Sfx.play("ui_click", 0.6); fill(), 23.0, yard.foe_level == n))
	list.add_child(_btn("Clear them away", func(): yard.clear_foes(); Sfx.play("ui_click", 0.6), 158.0))
	list.add_child(_say("Rules of the yard:", "Light", 12))
	for q in [["endless_health", "Health never runs out"], ["endless_mana", "Mana never runs out"], ["no_wait", "No cooldowns"]]:
		var on: bool = yard.get(q[0]); list.add_child(_btn("%s: %s" % [String(q[1]), "yes" if on else "no"], func(): yard.set(q[0], not on); Sfx.play("ui_click", 0.6); fill(), 158.0, on))
	var h := UIKit.hbox(2); list.add_child(h)
	h.add_child(_btn("Hurt me", func(): yard.endless_health = false; yard.p.hp = G.max_hp() * 0.3; Sfx.play("hurt", 0.5); fill(), 78.0)); h.add_child(_btn("Heal me", func(): yard.p.hp = G.max_hp(); Sfx.play("ui_click", 0.6), 78.0))
	var h2 := UIKit.hbox(2); list.add_child(h2)
	h2.add_child(_btn("New dummies", func(): yard.stand_up(); Sfx.play("ui_click", 0.6), 78.0)); h2.add_child(_btn("Weak dummies", func(): yard.weaken(), 78.0))
	var snd: bool = float(G.settings.get("master", 1.0)) > 0.0; list.add_child(_btn("Sound: %s" % ("on" if snd else "off"), func(): G.settings["master"] = 0.0 if snd else 0.8; G.apply_settings(); fill(), 158.0, snd))

# ------------------------------------------------------------------ what is picked, in words
func tell() -> void:
	UIKit.clear(about)
	if picked.begins_with("m:"):
		var k := picked.substr(2); var one := DB.zone_weapon(yard.in_hand()); _head(String(Mods.WEAPON[k][0]), "Weapon modifier")
		about.add_child(_say((String(Mods.WEAPON[k][4]) % int(Mods.how_much(k, false, float(one.get("eq", one.grade)), plus))) + ".", "Strong", 13, true)); about.add_child(_say("Now: " + String(one.name), "Soft", 12, true)); return
	if picked.begins_with("p:"):
		var s: Array = Knacks.SETS[Mods.POWER[picked.substr(2)][0]]; var n := int(powers.get(picked.substr(2), 0)); _head(String(s[0]), "Armor power: %s" % ["off", "one piece on", "two pieces on"][n])
		about.add_child(_say(String(s[2 if n == 2 else 1]), "Strong", 13, true)); return
	if picked != "" and page in ["skills", "talents"]:
		var d: Dictionary = DB.SKILLS[picked]; _head(String(d.name), ("%d mana, %s second cooldown" % [int(d.mana), _num(float(d.cd))]) if d.active else "Talent: %s" % ("on" if G.skill_rank(picked) > 0 else "off"))
		about.add_child(_say(Abil.words(picked, int(LEVELS[rank - 1])) if d.active else String(d.desc) % str(d.v[maxi(G.skill_rank(picked), 1) - 1] if G.skill_rank(picked) > 0 else d.v[rank - 1]), "Strong", 13, true)); return
	var id := yard.in_hand(); var it := GearUI.info(id); var st := Arsenal.now(); var zone := String(it.zone)
	_head(String(it.name), "%s, %d damage%s" % [String(it.sub), roundi(G.weapon_damage()), ", " + String(DB.BIOME[zone].name) if zone != "" else ", grade %d" % int(it.grade)])
	about.add_child(_say(String(st.desc), "Strong", 12, true)); about.add_child(_say("%s (%s)" % [String(st.right), String(st.right_cost)], "Strong", 12, true)); about.add_child(_say("%s (%s)" % [String(it.heavy), String(st.heavy_cost)], "Strong", 12, true))
	for l in it.mods: about.add_child(_say(String(l), "Green", 12, true))
func _head(name: String, sub: String) -> void:
	var a := UIKit.label(name, "Title"); a.add_theme_font_size_override("font_size", 16); a.clip_text = true; a.custom_minimum_size = Vector2(IN - 14.0, 16); about.add_child(a); about.add_child(_say(sub, "Soft", 12, true))
static func _num(x: float) -> String: return str(int(x)) if is_equal_approx(x, roundf(x)) else "%.1f" % x

func _process(_dt: float) -> void:
	meter.queue_redraw()
	if frame.size.x > W: frame.size = Vector2(W, 360)
func _draw_meter() -> void:
	var f: Font = DB.fonts["Jersey15-Regular"]; var s: Font = DB.fonts["Jersey10-Regular"]; meter.draw_rect(Rect2(0, 0, IN, 34), Color("160c14")); meter.draw_rect(Rect2(0, 0, IN, 34), Color("8a5c10"), false, 1.0)
	meter.draw_string(f, Vector2(6, 19), _big(yard.a_second()), HORIZONTAL_ALIGNMENT_LEFT, 60, 22, Color("ffd070")); meter.draw_string(s, Vector2(6, 30), "damage a second", HORIZONTAL_ALIGNMENT_LEFT, 90, 13, Color("cdbd94"))
	var i := 0      # (the three smaller figures stand clear of the big one)
	for q in [["Last", yard.last_hit], ["Best", yard.best], ["Total", yard.total]]:
		var x := 92.0 + 27.0 * i; meter.draw_string(f, Vector2(x, 17), _big(float(q[1])), HORIZONTAL_ALIGNMENT_LEFT, 32, 14, Color("f6ecd2")); meter.draw_string(s, Vector2(x, 30), String(q[0]), HORIZONTAL_ALIGNMENT_LEFT, 32, 13, Color("cdbd94")); i += 1
static func _big(v: float) -> String: return "%.1fk" % (v / 1000.0) if v >= 10000.0 else str(roundi(v))

func _input(e: InputEvent) -> void:
	if not (e is InputEventKey and e.pressed and not e.echo): return
	match e.physical_keycode:
		KEY_TAB, KEY_ESCAPE: toggle(); get_viewport().set_input_as_handled()
		KEY_Z: step(-1); get_viewport().set_input_as_handled()
		KEY_X: step(1); get_viewport().set_input_as_handled()
