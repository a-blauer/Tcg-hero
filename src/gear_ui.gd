class_name GearUI
## 1.1.0: the hero's own page of the book. On the left the hero as they stand, with a place round them for everything worn and the weapon in
## hand, their class, and the four stats that points go into. On the right the pack: every weapon and piece of armor you own, as tiles. Pick
## one to see what it does beside what you have on, and put it on.
const SLOTS := ["weapon", "head", "body", "hands", "feet", "charm"]
const STAT_LABEL := {"hp": "Health", "def": "Defense %", "atk": "Attack %", "crit": "Critical %", "speed": "Speed %", "mana": "Mana", "regen": "Mana regen", "gold": "Sales %", "essence": "Essence %", "steal": "Life steal %", "spell": "Abilities %", "mend": "Mending"}
const SLOT_NAME := {"weapon": "Weapon", "head": "Head", "body": "Body", "hands": "Hands", "feet": "Feet", "charm": "Charm"}

static func is_gear(id: String) -> bool:
	## Whether an id is a weapon or a piece of armor (and not a material or a made thing).
	if ":" in id: return DB.ZONE_SETS.has(id.split(":")[0])
	var parts := id.split("_"); return parts.size() == 2 and parts[1].is_valid_int() and (DB.WEAPONS.has(parts[0]) or DB.GEAR_WEIGHT.has(parts[0]))
static func slot_of(id: String) -> String: return "weapon" if (":" in id or DB.WEAPONS.has(id.split("_")[0])) else String(id.split("_")[0])
static func icon_of(id: String) -> String:
	if ":" in id: return String(DB.zone_weapon(id).icon)
	var parts := id.split("_")
	if DB.WEAPONS.has(parts[0]): return "w_%s_%d" % [parts[0], int(parts[1])]
	return "g_%s_%d" % [parts[0], DB.gear_art(int(parts[1])) if int(parts[1]) >= 100 else int(parts[1])]
static func icon_tex(id: String) -> Texture2D:
	## The 24 px picture of a weapon or piece of armor: a zone piece has its own (assets/ui/zgear.png, drawn by art_src/art111_zone_icons.py).
	var z := DB.item_zone(id)
	if z != "" and zsheet() != null:
		var zi := DB.ZONE_ORDER.find(z); var col: int = int(id.split(":")[1]) if ":" in id else 4 + ((int(id.split("_")[1]) - 100) % 2) * 4 + ["head", "body", "hands", "feet"].find(id.split("_")[0])
		var at := AtlasTexture.new(); at.atlas = zsheet(); at.region = Rect2(col * 24, zi * 24, 24, 24); return at
	var b24: Texture2D = DB.icon24(icon_of(id)); return b24 if b24 != null else DB.icon(icon_of(id))
const BIG := Vector2(96, 80)
static var _big: Texture2D = null
static var _big_tried := false
static func big_tex(id: String) -> Texture2D:
	## 1.3.0: the large picture of a piece of armor (assets/ui/gear_big.png, art_src/art130_gear_big.py): a row for each zone set, then one
	## for each grade; across it the helm, the body, the gloves, the boots. Weapons have none.
	if not _big_tried:
		_big_tried = true
		if ResourceLoader.exists("res://assets/ui/gear_big.png"): _big = load("res://assets/ui/gear_big.png")
	if _big == null or ":" in id: return null
	var parts := id.split("_"); var col := ["head", "body", "hands", "feet"].find(parts[0])
	if col < 0 or parts.size() < 2: return null
	var n := int(parts[1]); var row: int = (n - 100) if n >= 100 else 24 + clampi(n, 1, 6) - 1
	if row < 0 or (row + 1) * int(BIG.y) > _big.get_height(): return null
	var at := AtlasTexture.new(); at.atlas = _big; at.region = Rect2(col * BIG.x, row * BIG.y, BIG.x, BIG.y); return at
static var _zs: Texture2D = null
static var _zs_tried := false
static func zsheet() -> Texture2D:
	if not _zs_tried:
		_zs_tried = true
		if ResourceLoader.exists("res://assets/ui/zgear.png"): _zs = load("res://assets/ui/zgear.png")
	return _zs
static func info(id: String) -> Dictionary:
	## One thing in the pack, whatever it is: {id, slot, name, zone, level, stats, dmg, sub, worn}
	var slot := slot_of(id); var zone := DB.item_zone(id)
	if slot == "weapon":
		var d: Dictionary = DB.zone_weapon(id) if ":" in id else DB.weapon(id.split("_")[0], int(id.split("_")[1]))
		var hone := int(G.state.player.wlv.get(String(d.type), 1)) - 1
		var in_hand: bool = (G.zw_hand() == id) if ":" in id else (G.zw_hand() == "" and String(G.state.player.weapon) == String(d.type) and G.wgrade(String(d.type)) == int(d.grade))
		return {"id": id, "slot": slot, "name": String(d.name) + (" +%d" % hone if hone > 0 else ""), "zone": zone, "level": int(d.level), "stats": d.stats, "dmg": float(d.dmg) * (1.0 + 0.18 * hone), "sub": String(d.kind), "worn": in_hand,
			"proc": String(d.proc[2]) if d.has("proc") else "", "desc": String(d.desc), "type": String(d.type), "grade": int(d.grade)}
	var g := DB.gear(id)
	return {"id": id, "slot": slot, "name": String(g.name), "zone": zone, "level": int(g.level), "stats": g.stats, "dmg": 0.0, "sub": ("%s set" % String(g.set)) if g.has("set") else String(SLOT_NAME[slot]), "worn": G.worn(slot) == id, "proc": "", "desc": "", "grade": G.gear_grade(id)}
static func pack(slot := "") -> Array:
	## Everything you own that is worn or wielded, best first; only one place's worth if a place is named.
	var st: Array = G.gear_stored(); var ids: Array = G.gear_all().filter(func(id): return not st.has(id))      # 1.1.1: what is on you and what is in your bag; what is put away at the shop is not
	var out: Array = []
	for id in ids:
		var it := info(String(id))
		if slot == "" or String(it.slot) == slot: out.append(it)
	out.sort_custom(func(a, b):
		if SLOTS.find(String(a.slot)) != SLOTS.find(String(b.slot)): return SLOTS.find(String(a.slot)) < SLOTS.find(String(b.slot))
		if int(a.level) != int(b.level): return int(a.level) > int(b.level)
		return String(a.id) < String(b.id))
	return out
static func in_place(slot: String) -> Dictionary:
	## What is on in one place now ({} if nothing).
	if slot == "weapon": return info(G.zw_hand() if G.zw_hand() != "" else "%s_%d" % [String(G.state.player.weapon), G.wgrade()])
	return info(G.worn(slot)) if G.worn(slot) != "" else {}
static func put_on(win, id: String) -> void:
	var it := info(id)
	if String(it.slot) == "weapon":
		if ":" in id: G.take_zw(id)
		else: G.take_up(String(it.type), int(it.grade))
		if win.hud != null and win.hud.world != null: win.hud.world.player.refresh_weapon()
	else: G.equip(id)
	Sfx.play("equip", 0.6)

static func tile(it: Dictionary, on: bool, cb: Callable, px := 34) -> Button:
	var b := Button.new(); b.theme_type_variation = "Slot"; b.custom_minimum_size = Vector2(px + 2, px); b.focus_mode = Control.FOCUS_NONE; b.toggle_mode = true; b.set_pressed_no_signal(on)
	b.pressed.connect(cb); UIKit.juice(b)
	if it.is_empty(): return b
	var ic := TextureRect.new(); ic.texture = icon_tex(String(it.id)); ic.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST; ic.stretch_mode = TextureRect.STRETCH_KEEP_CENTERED; ic.mouse_filter = Control.MOUSE_FILTER_IGNORE
	ic.position = Vector2((px + 2 - 24) / 2.0, (px - 24) / 2.0 - 1); ic.size = Vector2(24, 24); b.add_child(ic)
	var zone := String(it.zone)
	if zone != "":                                                    # a zone's own: its colour under it, and over its picture
		var bar := ColorRect.new(); bar.color = DB.ZONE_COL[zone]; bar.position = Vector2(4, px - 6); bar.size = Vector2(px - 6, 2); bar.mouse_filter = Control.MOUSE_FILTER_IGNORE; b.add_child(bar)
	if it.worn:
		var dot := ColorRect.new(); dot.color = Color("1a1220"); dot.position = Vector2(px - 8, 3); dot.size = Vector2(6, 6); dot.mouse_filter = Control.MOUSE_FILTER_IGNORE; b.add_child(dot)
		var d2 := ColorRect.new(); d2.color = Color("7dff8a"); d2.position = Vector2(1, 1); d2.size = Vector2(4, 4); d2.mouse_filter = Control.MOUSE_FILTER_IGNORE; dot.add_child(d2)
	b.tooltip_text = "%s%s\n%s" % [String(it.name), "  (on)" if it.worn else "", lines(it)]
	return b
static func lines(it: Dictionary) -> String:
	var out: Array = []
	if float(it.dmg) > 0.0: out.append("Damage %d" % int(round(float(it.dmg))))
	if not (it.stats as Dictionary).is_empty(): out.append(DB.stat_line(it.stats))
	if String(it.proc) != "": out.append(String(it.proc).capitalize().substr(0, 1) + String(it.proc).substr(1))
	return "\n".join(out)

class Doll extends Control:
	var fig: Node2D
	func _init() -> void:
		custom_minimum_size = Vector2(72, 92); mouse_filter = Control.MOUSE_FILTER_IGNORE
	func dress() -> void:
		if fig != null: fig.queue_free()
		var look: Dictionary = Looks.fix(G.state.player.get("look", {})); var t: Array = []
		for slot in ["body", "head", "feet"]:
			var gid := G.worn(slot); var tr := int(gid.split("_")[1]) if gid != "" else 0
			if tr >= 100 and not Looks.zone_art(["body", "helm", "boots"][t.size()], tr, look): tr = DB.gear_art(tr)
			t.append(tr)
		fig = Looks.figure(look, t, true); fig.scale = Vector2(2, 2); fig.position = Vector2(36, 82); add_child(fig); Looks.pose(fig, 0)
	func _draw() -> void:
		draw_rect(Rect2(6, 80, 60, 6), Color(0, 0, 0, 0.18))

static func page(win) -> void:
	var cols: Array = win.columns([238, 0]); var left: VBoxContainer = cols[0]; var right: VBoxContainer = cols[1]
	var cl := G.hero_class(); var pts := G.stat_points()
	# ---- the hero, and what is on
	var head := UIKit.hbox(6); left.add_child(head)
	head.add_child(UIKit.label(String(DB.CLASSES[cl].name) if cl != "" else "No class", "Title")); head.add_child(UIKit.label("Level %d" % int(G.state.player.level), "Soft")); head.add_child(UIKit.spacer())
	var zs := G.zone_set(); var st := G.set_tier()
	var set_l := UIKit.label(("%s set" % zs) if zs != "" else (("%s set" % String(DB.GEAR_TIER[st])) if st > 0 else "No set"), "Green" if (zs != "" or st > 0) else "Soft"); set_l.mouse_filter = Control.MOUSE_FILTER_STOP
	set_l.tooltip_text = "Wear four pieces of the same grade or better: +%d health and +%d%% attack per grade.\nWear all four pieces of a zone set: +10 health, +3%% attack and +2%% critical." % [int(G.SET_HP), int(G.SET_ATK)]
	head.add_child(set_l)
	var stage := UIKit.hbox(4); stage.alignment = BoxContainer.ALIGNMENT_CENTER; left.add_child(stage)
	var doll := Doll.new()
	for side in [["head", "body", "hands"], [], ["weapon", "feet", "charm"]]:
		if side.is_empty():
			var plate := PanelContainer.new(); plate.theme_type_variation = "Inset"; plate.add_child(doll); stage.add_child(plate); continue
		var col := UIKit.vbox(3); col.alignment = BoxContainer.ALIGNMENT_CENTER; stage.add_child(col)
		for sl in side:
			var cur := in_place(String(sl)); var row := UIKit.hbox(3); col.add_child(row)
			var tb := tile(cur, win.gear_sel == sl, func(): win.gear_sel = String(sl); win.hero_item = String(cur.get("id", "")); Sfx.play("ui_click", 0.7); win.rebuild(), 32)
			if cur.is_empty():
				var gh := UIKit.big_icon("g_%s_1" % sl, 24, true); gh.position = Vector2(5, 3); gh.size = Vector2(24, 24); tb.add_child(gh); tb.tooltip_text = "%s: nothing on" % String(SLOT_NAME[sl])
			var nm := UIKit.label(String(SLOT_NAME[sl]), "Soft"); nm.custom_minimum_size.x = 40
			if side[0] == "head": row.add_child(nm); nm.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT; row.add_child(tb)
			else: row.add_child(tb); row.add_child(nm)
	doll.dress()
	# ---- the four stats
	var pl := UIKit.label("%d to spend" % pts if pts > 0 else "", "Gold"); left.add_child(UIKit.section("Stats", pl))
	for s in DB.STATS:
		var row := UIKit.hbox(5); row.custom_minimum_size.y = 19; left.add_child(row); row.tooltip_text = String(DB.STAT_WORDS[s]) + ("\nYour class adds one a level." if cl != "" and String(DB.CLASSES[cl].grow) == s else "")
		var ic := TextureRect.new(); ic.texture = DB.icon(String(DB.STAT_ICON[s])); ic.custom_minimum_size = Vector2(16, 16); ic.stretch_mode = TextureRect.STRETCH_KEEP_CENTERED; ic.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST; row.add_child(ic)
		var nl := UIKit.label(String(DB.STAT_NAME[s]), "Gold" if cl != "" and String(DB.CLASSES[cl].grow) == s else ""); nl.custom_minimum_size.x = 52; row.add_child(nl)
		var vl := UIKit.label(str(G.stat_total(s)), "Title"); vl.custom_minimum_size.x = 22; vl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT; row.add_child(vl)
		var gives: Array = []
		for k in DB.STAT_GIVE[s]: gives.append(String(DB.STAT_SHORT[k]) % int(round(float(DB.STAT_GIVE[s][k]) * G.stat_total(s))))
		var gl := UIKit.label(", ".join(gives), "Soft"); gl.size_flags_horizontal = Control.SIZE_EXPAND_FILL; gl.clip_text = true; row.add_child(gl)
		var plus := UIKit.button("+", func(): Sfx.play("confirm" if G.stat_add(String(s)) else "error", 0.6), "Small"); plus.custom_minimum_size = Vector2(20, 16); plus.add_theme_constant_override("outline_size", 0); plus.size_flags_vertical = Control.SIZE_SHRINK_CENTER; plus.disabled = pts <= 0; plus.name = "Plus_" + String(s)
		plus.tooltip_text = "Put a point into %s" % String(DB.STAT_NAME[s]) if pts > 0 else "No points to spend. You get %d each level." % int(DB.STAT_POINTS); row.add_child(plus)
	var tot := GridContainer.new(); tot.columns = 3; tot.add_theme_constant_override("h_separation", 10); tot.add_theme_constant_override("v_separation", 0); left.add_child(tot)
	for kvp in [["Damage", str(int(round(G.weapon_damage())))], ["Health", str(int(G.max_hp()))], ["Mana", str(int(G.max_mana()))], ["Crit", "%d%%" % int(round(float(G.bonus.crit)))], ["Speed", "+%d%%" % int(round(float(G.bonus.speed)))], ["Guard", "%d%%" % int(round(float(G.bonus.def)))]]:
		var k2 := UIKit.kv(String(kvp[0]), String(kvp[1])); k2.custom_minimum_size.x = 70; tot.add_child(k2)
	# ---- the pack
	var items: Array = pack(String(win.gear_sel) if String(win.gear_sel) != "all" else "")
	var all_b := UIKit.button("Show all", func(): win.gear_sel = "all"; win.rebuild(), "Pill"); all_b.visible = String(win.gear_sel) != "all"
	right.add_child(UIKit.section("Pack" if String(win.gear_sel) == "all" else "Pack: %s" % String(SLOT_NAME[win.gear_sel]).to_lower(), all_b))
	if items.is_empty(): right.add_child(UIKit.note("Nothing for this slot yet. Craft armor in town or find it on enemies."))
	var grid := GridContainer.new(); grid.columns = 9; grid.add_theme_constant_override("h_separation", 2); grid.add_theme_constant_override("v_separation", 2)
	if not items.any(func(it): return String(it.id) == String(win.hero_item)): win.hero_item = String(items[0].id) if not items.is_empty() else ""
	for it in items:
		grid.add_child(tile(it, String(it.id) == String(win.hero_item), func(): win.hero_item = String(it.id); Sfx.play("ui_click", 0.7); win.rebuild(), 32))
	var sc := UIKit.scroll(grid, Vector2(324, 70)); sc.size_flags_vertical = Control.SIZE_EXPAND_FILL; right.add_child(sc)
	if String(win.hero_item) == "": return
	detail(win, right, String(win.hero_item))

static func detail(win, parent: Control, id: String) -> void:
	## One weapon or piece of armor, beside what is on in its place: what it does, and what you can do with it (equip it, take it off, put it
	## away at the shop or take it out, sell it). The Hero page and the Bag both show this.
	var it := info(id); var cur := in_place(String(it.slot)); var zone := String(it.zone); var stored: bool = G.gear_stored().has(id)
	var in_shop: bool = win.hud != null and win.hud.world != null and win.hud.world.in_shop()
	var box := PanelContainer.new(); box.theme_type_variation = "Inset"; parent.add_child(box); var bv := UIKit.vbox(2); box.add_child(bv)
	var top := UIKit.hbox(6); bv.add_child(top)
	var bt := big_tex(id)                                                # 1.3.0: armor is shown large, on a dark plate; a weapon keeps its small picture
	if bt != null:
		var plate := PanelContainer.new(); plate.theme_type_variation = "Well"; plate.name = "BigGear"; top.add_child(plate)
		var bigp := TextureRect.new(); bigp.texture = bt; bigp.custom_minimum_size = BIG; bigp.stretch_mode = TextureRect.STRETCH_KEEP_CENTERED; bigp.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST; plate.add_child(bigp)
	var big := TextureRect.new(); big.texture = icon_tex(id); big.custom_minimum_size = Vector2(24, 24); big.stretch_mode = TextureRect.STRETCH_KEEP_CENTERED; big.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST; big.visible = bt == null; top.add_child(big)
	var tv := UIKit.vbox(-3); tv.size_flags_horizontal = Control.SIZE_EXPAND_FILL; top.add_child(tv)
	var nl2 := UIKit.label(String(it.name), "Title"); nl2.clip_text = true
	if zone != "": nl2.add_theme_color_override("font_color", (DB.ZONE_COL[zone] as Color).darkened(0.5))
	tv.add_child(nl2)
	tv.add_child(UIKit.label("%s%s" % [String(it.sub), ("  ·  %s" % String(DB.BIOME[zone].name)) if zone != "" else ""], "Soft"))
	var why := G.equip_why(id)
	if it.worn: top.add_child(UIKit.chip("Equipped", "Good"))
	elif stored: top.add_child(UIKit.chip("In storage", "Soft"))
	if float(it.dmg) > 0.0: bv.add_child(_cmp("Damage", float(it.dmg), float(cur.get("dmg", 0.0)), it.worn))
	var keys: Array = (it.stats as Dictionary).keys()
	for k in (cur.get("stats", {}) as Dictionary):
		if not keys.has(k): keys.append(k)
	for k in keys: bv.add_child(_cmp(String(STAT_LABEL.get(k, k)), float(it.stats.get(k, 0.0)), float(cur.get("stats", {}).get(k, 0.0)), it.worn))
	if String(it.proc) != "": bv.add_child(UIKit.label(String(it.proc).substr(0, 1).to_upper() + String(it.proc).substr(1) + ".", "Green"))
	if why != "": bv.add_child(UIKit.label(why, "Warn"))
	var acts := UIKit.hbox(4); bv.add_child(acts)
	if it.worn:
		if String(it.slot) != "weapon":
			var ob := UIKit.button("Take off", func(): G.unequip(String(it.slot)); Sfx.play("ui_click"), "Small"); ob.name = "TakeOff"; ob.disabled = G.gear_free() <= 0; ob.tooltip_text = "Your bag is full" if ob.disabled else "Moves to your bag"; acts.add_child(ob)
	elif stored:
		var tb := UIKit.button("Take", func(): Sfx.play("pickup" if G.gear_take(id) else "error", 0.6), "GoldButton"); tb.name = "TakeGear"; tb.disabled = not in_shop or G.gear_free() <= 0
		tb.tooltip_text = "Go to your shop to take it out" if not in_shop else ("Your bag is full" if G.gear_free() <= 0 else "Moves to your bag"); acts.add_child(tb)
	else:
		var eb := UIKit.button("Equip", func(): put_on(win, id), "GoldButton"); eb.name = "Equip"; eb.disabled = why != ""; eb.tooltip_text = why; acts.add_child(eb)
		var sb := UIKit.button("Store", func(): Sfx.play("ui_click" if G.gear_store(id) else "error", 0.7), "Small"); sb.name = "StoreGear"; sb.disabled = not in_shop; sb.tooltip_text = "Move to shop storage" if in_shop else "You can only store gear at your shop"; acts.add_child(sb)
		if zone != "":
			var gold := G.gear_scrap(id); var sl := UIKit.button("Sell %s" % Coin.s(gold), func(): Sfx.play("coin" if G.gear_sell(id) > 0 else "error", 0.7), "Small"); sl.name = "SellGear"; sl.tooltip_text = "Sell for %s gold. You can't buy it back." % Coin.s(gold); acts.add_child(sl)

static func _cmp(name: String, mine: float, theirs: float, worn: bool) -> HBoxContainer:
	var d := int(round(mine)) - int(round(theirs)); var row := UIKit.hbox(6)
	var l := UIKit.label(name, "Soft"); l.size_flags_horizontal = Control.SIZE_EXPAND_FILL; row.add_child(l); row.add_child(UIKit.label(str(int(round(mine)))))
	var dl := UIKit.label("" if worn or d == 0 else ("+%d" % d if d > 0 else str(d)), "Green" if d > 0 else "Warn"); dl.custom_minimum_size.x = 30; dl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT; row.add_child(dl)
	return row
