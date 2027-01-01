class_name GearUI
## Weapons and armor in the menus: what each piece is, its picture, its tile, and the hero as they stand. (The Hero page is BookHero; things
## are equipped from the Bag.)
const SLOTS := ["weapon", "head", "body", "hands", "feet", "charm"]
const STAT_LABEL := {"hp": "Health", "def": "Defense %", "atk": "Attack %", "crit": "Critical %", "speed": "Speed %", "mana": "Mana", "regen": "Mana regen", "luck": "Luck %", "essence": "Essence %", "steal": "Life steal %", "spell": "Abilities %", "mend": "Healing"}
const SLOT_NAME := {"weapon": "Weapon", "head": "Helm", "body": "Chest", "hands": "Gloves", "feet": "Boots", "charm": "Charm"}

static func is_gear(id: String) -> bool:
	## Whether an id is a weapon or a piece of armor (and not a material or a made thing).
	if ":" in id: return DB.ZONE_SETS.has(id.split(":")[0])
	var parts := DB.bare(id).split("_"); return parts.size() == 2 and parts[1].is_valid_int() and (DB.WEAPONS.has(parts[0]) or DB.GEAR_WEIGHT.has(parts[0]))
static func slot_of(id: String) -> String: return "weapon" if (":" in id or DB.WEAPONS.has(id.split("_")[0])) else String(id.split("_")[0])
static func icon_of(id: String) -> String:
	if ":" in id: return String(DB.zone_weapon(id).icon)
	var parts := DB.bare(id).split("_")
	if DB.WEAPONS.has(parts[0]): return "w_%s_%d" % [parts[0], int(parts[1])]
	return "g_%s_%d" % [parts[0], DB.gear_art(int(parts[1])) if int(parts[1]) >= 100 else int(parts[1])]
static func icon_tex(id: String) -> Texture2D:
	## The 24 px picture of a weapon or piece of armor: a zone piece has its own (assets/ui/zgear.png, drawn by art_src/art111_zone_icons.py).
	var z := DB.item_zone(id)
	if z != "" and zsheet() != null:
		var zi := DB.ZONE_ORDER.find(z); var wk: int = int(DB.bare(id).split(":")[1]) if ":" in id else -1; var col: int = (wk if wk < 4 else wk + 8) if wk >= 0 else 4 + ((DB.gear_no(id) - 100) % 2) * 4 + ["head", "body", "hands", "feet"].find(id.split("_")[0])      # (1.12.0: the magic and the extra weapon are the thirteenth and fourteenth pictures of a row)
		var at := AtlasTexture.new(); at.atlas = zsheet(); at.region = Rect2(col * 24, zi * 24, 24, 24); return at
	var b24: Texture2D = DB.icon24(icon_of(id)); return b24 if b24 != null else DB.icon(icon_of(id))
static func worn_tex(id: String) -> Texture2D:
	## 1.3.2: a piece of armor as it looks in the game: your own hero wearing it, facing you. Gloves and weapons are not drawn on the
	## hero, so they have none.
	if ":" in id or G.state.is_empty(): return null
	var parts := id.split("_"); var k := ["body", "head", "feet"].find(parts[0])
	if k < 0 or parts.size() < 2: return null
	var worn := [0, 0, 0]; worn[k] = DB.gear_no(id)
	var at := AtlasTexture.new(); at.atlas = Looks.baked(G.state.player.get("look", {}), worn); at.region = Rect2(0, 40, 32, 40); return at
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
		return {"id": id, "slot": slot, "name": String(d.name), "zone": zone, "hone": hone, "heavy": String(Arsenal.style(id if ":" in id else "", String(d.type)).heavy), "right": String(Arsenal.style(id if ":" in id else "", String(d.type)).right), "right_cost": String(Arsenal.style(id if ":" in id else "", String(d.type)).right_cost), "heavy_cost": String(Arsenal.style(id if ":" in id else "", String(d.type)).heavy_cost), "level": int(d.level), "stats": d.stats, "dmg": float(d.dmg) * (1.0 + 0.18 * hone), "sub": String(d.kind), "worn": in_hand,
			"mods": Mods.lines(id), "rank": Mods.rank(id), "desc": String(d.desc), "type": String(d.type), "grade": int(d.grade), "abil": ""}
	var g := DB.gear(id)
	return {"id": id, "slot": slot, "name": String(g.name), "zone": zone, "level": int(g.level), "stats": g.stats, "dmg": 0.0, "sub": ("Light armor" if g.light else "Heavy armor") if g.has("set") else String(SLOT_NAME[slot]), "worn": G.worn(slot) == id, "mods": Mods.lines(id), "rank": Mods.rank(id), "hone": 0, "desc": "", "grade": G.gear_grade(id), "abil": Abil.of(id)}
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

static func tile(it: Dictionary, on: bool, cb: Callable, px := 34, look := "Slot") -> Button:
	var b := Button.new(); b.theme_type_variation = look; b.custom_minimum_size = Vector2(px + 2, px); b.focus_mode = Control.FOCUS_NONE; b.toggle_mode = true; b.set_pressed_no_signal(on)
	b.pressed.connect(cb); UIKit.juice(b)
	if it.is_empty(): return b
	var ic := TextureRect.new(); ic.texture = icon_tex(String(it.id)); ic.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST; ic.stretch_mode = TextureRect.STRETCH_KEEP_CENTERED; ic.mouse_filter = Control.MOUSE_FILTER_IGNORE
	ic.position = Vector2((px + 2 - 24) / 2.0, (px - 24) / 2.0 - 1); ic.size = Vector2(24, 24); b.add_child(ic)
	var zone := String(it.zone)
	if zone != "":                                                    # a zone's own: its colour under it, and over its picture
		var bar := ColorRect.new(); bar.color = DB.ZONE_COL[zone]; bar.position = Vector2(4, px - 6); bar.size = Vector2(px - 6, 2); bar.mouse_filter = Control.MOUSE_FILTER_IGNORE; b.add_child(bar)
	var md := Mods.read(String(it.id))                                # 1.12.0: its level in the corner, and a pip for each modifier
	if int(md.plus) > 0:
		var pl := UIKit.label("+%d" % int(md.plus), "Strong"); pl.add_theme_color_override("font_color", Color("fff2c8")); pl.add_theme_color_override("font_outline_color", Color("1a1220")); pl.add_theme_constant_override("outline_size", 4)
		pl.position = Vector2(px - 16, px - 20); pl.mouse_filter = Control.MOUSE_FILTER_IGNORE; b.add_child(pl)
	for i in (md.keys as Array).size():
		var pb := ColorRect.new(); pb.color = Color("1a1220"); pb.position = Vector2(3, 3 + i * 6); pb.size = Vector2(5, 5); pb.mouse_filter = Control.MOUSE_FILTER_IGNORE; b.add_child(pb)
		var pc := ColorRect.new(); pc.color = (RANK_COL[Mods.rank(String(it.id))] as Color).lightened(0.45); pc.position = Vector2(1, 1); pc.size = Vector2(3, 3); pc.mouse_filter = Control.MOUSE_FILTER_IGNORE; pb.add_child(pc)
	if String(it.get("abil", "")) != "":                               # 2.2.0: the ability that comes with it, small, in the corner
		var ab := TextureRect.new(); ab.texture = DB.icon("sk_" + String(it.abil)); ab.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST; ab.position = Vector2(1, px - 17); ab.mouse_filter = Control.MOUSE_FILTER_IGNORE; b.add_child(ab)
	if it.worn:
		var dot := ColorRect.new(); dot.color = Color("1a1220"); dot.position = Vector2(px - 8, 3); dot.size = Vector2(6, 6); dot.mouse_filter = Control.MOUSE_FILTER_IGNORE; b.add_child(dot)
		var d2 := ColorRect.new(); d2.color = Color("7dff8a"); d2.position = Vector2(1, 1); d2.size = Vector2(4, 4); d2.mouse_filter = Control.MOUSE_FILTER_IGNORE; dot.add_child(d2)
	b.tooltip_text = "%s%s\n%s" % [String(it.name), "  (on)" if it.worn else "", lines(it)]
	return b
static func lines(it: Dictionary) -> String:
	var out: Array = []; var nd := Abil.need_words(String(it.id))
	if String(it.get("abil", "")) != "": out.append("%s, level %d: %s" % [String(DB.SKILLS[it.abil].name), int(it.level), Abil.words(String(it.abil), int(it.level))])
	if nd != "": out.append("Needs %s" % nd + ("" if G.equip_why(String(it.id)) == "" else ". You have %d." % G.stat_total(String(Abil.need(String(it.id)).stat))))
	if float(it.dmg) > 0.0: out.append("Damage %d" % int(round(float(it.dmg))))
	if not (it.stats as Dictionary).is_empty(): out.append(DB.stat_line(it.stats))
	out.append_array(it.mods)
	for q in Knacks.about(String(it.id)): out.append(power_words(q))
	return "\n".join(out)
const RANK_COL := [Color("6a5a48"), Color("3f7a3a"), Color("2f62b0"), Color("7a3fae"), Color("b06a10")]      # 1.12.0: how good a roll a piece is: plain, then as the cards' rarities go
static func mod_rows(to: Control, it: Dictionary, small := 0) -> void:
	## A piece's modifiers, a line each with a small mark in the colour of how good a roll it is.
	for l in it.mods:
		var row := UIKit.hbox(4); var dot := Control.new(); dot.custom_minimum_size = Vector2(5, 14); var c: Color = RANK_COL[int(it.rank)]
		dot.draw.connect(func(): dot.draw_rect(Rect2(1, 5, 3, 5), c); dot.draw_rect(Rect2(0, 6, 5, 3), c)); row.add_child(dot)
		var t := UIKit.label(String(l), "Green", true); t.size_flags_horizontal = Control.SIZE_EXPAND_FILL; t.add_theme_constant_override("line_spacing", -3)
		if small > 0: t.add_theme_font_size_override("font_size", small)
		row.add_child(t); to.add_child(row)
static func power_words(q: Array) -> String:
	## One power of a piece of gear in a line: "Bramble Hide (2 pieces): What strikes you up close is struck back."
	var head := String(q[0]) + (" (%s)" % String(q[3]) if String(q[3]) != "" else "") if String(q[0]) != "" else "2 pieces" if String(q[3]) == "with 2 pieces" else "All %s" % String(q[3]); return "%s: %s" % [head, String(q[1])]
static func powers(to: Control, id: String, small := 0) -> void:
	## 1.9.0: what a piece of gear lets you do, under its numbers: green when it is awake.
	for q in Knacks.about(id):
		var l := UIKit.label(power_words(q), "Green" if q[2] else "Soft", true); l.add_theme_constant_override("line_spacing", -3); if small > 0: l.add_theme_font_size_override("font_size", small)
		to.add_child(l)

class Doll extends Control:
	var fig: Node2D
	var plain := false:                # 1.7.0: no shadow of its own (it stands on a stand that is drawn)
		set(v): plain = v; queue_redraw()
	func _init() -> void:
		custom_minimum_size = Vector2(72, 92); mouse_filter = Control.MOUSE_FILTER_IGNORE
	func dress(over := {}) -> void:
		## over: a piece to try on, {slot: its number}, in place of what is worn there.
		if fig != null: fig.queue_free()
		var look: Dictionary = Looks.fix(G.state.player.get("look", {})); var t: Array = []
		for slot in ["body", "head", "feet"]:
			var gid := G.worn(slot); var tr: int = int(over.get(slot, DB.gear_no(gid) if gid != "" else 0))
			if tr >= 100 and not Looks.zone_art(["body", "helm", "boots"][t.size()], tr, look): tr = DB.gear_art(tr)
			t.append(tr)
		fig = Looks.figure(look, t, true); fig.scale = Vector2(2, 2); fig.position = Vector2(36, 82); add_child(fig); Looks.pose(fig, 17)
	func _draw() -> void:
		if not plain: draw_rect(Rect2(6, 80, 60, 6), Color(0, 0, 0, 0.18)); return
		for r in [[-15, 80, 30], [-19, 81, 38], [-20, 82, 40], [-19, 83, 38], [-14, 84, 28]]: draw_rect(Rect2(36 + int(r[0]), int(r[1]), int(r[2]), 1), Color(0.1, 0.05, 0.05, 0.38))

static func detail(win, parent: Control, id: String) -> void:
	## One weapon or piece of armor, beside what is on in its place: what it does, and what you can do with it (equip it, take it off, put it
	## away at the shop or take it out, sell it). The Hero page and the Bag both show this.
	var it := info(id); var cur := in_place(String(it.slot)); var zone := String(it.zone); var stored: bool = G.gear_stored().has(id)
	var in_shop: bool = win.hud != null and win.hud.world != null and win.hud.world.in_shop()
	var bv := UIKit.vbox(3); parent.add_child(bv)
	var top := UIKit.hbox(6); bv.add_child(top)
	var bt := worn_tex(id)                                               # 1.3.2: armor is shown on your hero, twice the size, exactly as it is drawn in the game
	if bt != null:
		var plate := PanelContainer.new(); plate.theme_type_variation = "Well"; plate.name = "BigGear"; top.add_child(plate)
		var bigp := TextureRect.new(); bigp.texture = bt; bigp.custom_minimum_size = Vector2(64, 80); bigp.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; bigp.stretch_mode = TextureRect.STRETCH_SCALE; bigp.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST; plate.add_child(bigp)
	var big := TextureRect.new(); big.texture = icon_tex(id); big.custom_minimum_size = Vector2(24, 24); big.stretch_mode = TextureRect.STRETCH_KEEP_CENTERED; big.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST; big.visible = bt == null; top.add_child(big)
	var tv := UIKit.vbox(-3); tv.size_flags_horizontal = Control.SIZE_EXPAND_FILL; top.add_child(tv)
	var nl2 := UIKit.label(String(it.name), "Title"); nl2.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; nl2.custom_minimum_size.x = 90; nl2.add_theme_constant_override("line_spacing", -5)
	if zone != "": nl2.add_theme_color_override("font_color", (DB.ZONE_COL[zone] as Color).darkened(0.5))
	tv.add_child(nl2)
	tv.add_child(UIKit.label("%s%s" % [String(it.sub), ("\n%s" % DB.place(zone)) if zone != "" else ""], "Soft", true))
	var why := G.equip_why(id); var nd := Abil.need_words(id)
	if nd != "" and why == "": tv.add_child(UIKit.label("Needs %s" % nd, "Soft"))
	if String(it.abil) != "": ability(bv, String(it.abil), int(it.level))
	if it.worn: tv.add_child(UIKit.label("Equipped", "Green"))
	elif not cur.is_empty(): bv.add_child(UIKit.label("Compared to your %s" % String(cur.name), "Soft", true))
	if float(it.dmg) > 0.0: bv.add_child(_cmp("Damage", float(it.dmg), float(cur.get("dmg", 0.0)), it.worn))
	var keys: Array = (it.stats as Dictionary).keys()
	for k in (cur.get("stats", {}) as Dictionary):
		if not keys.has(k): keys.append(k)
	for k in keys: bv.add_child(_cmp(String(STAT_LABEL.get(k, k)), float(it.stats.get(k, 0.0)), float(cur.get("stats", {}).get(k, 0.0)), it.worn))
	if int(it.get("hone", 0)) > 0: bv.add_child(UIKit.label("Smith's upgrades: +%d of 5" % int(it.hone), "Soft", true))
	mod_rows(bv, it)
	if String(it.slot) == "weapon": bv.add_child(UIKit.label("%s (%s)" % [String(it.right), String(it.right_cost)], "Soft", true)); bv.add_child(UIKit.label("%s (%s)" % [String(it.heavy), String(it.heavy_cost)], "Soft", true))
	if why != "": bv.add_child(UIKit.label(why, "Warn", true))      # 1.10.1: it wraps: one long line used to push the whole page past its edge, the numbers with it
	var acts := HFlowContainer.new(); acts.add_theme_constant_override("h_separation", 4); acts.add_theme_constant_override("v_separation", 4); bv.add_child(acts)
	if it.worn:
		if String(it.slot) != "weapon":
			var ob := UIKit.button("Take off", func(): G.unequip(String(it.slot)); Sfx.play("ui_click"), "Small"); ob.name = "TakeOff"; ob.disabled = G.gear_free() <= 0; ob.tooltip_text = "Your bag is full" if ob.disabled else "Moves to your bag"; acts.add_child(ob)
	elif stored:
		var tb := UIKit.button("Take", func(): Sfx.play("pickup" if G.gear_take(id) else "error", 0.6), "GoldButton"); tb.name = "TakeGear"; tb.disabled = not in_shop or G.gear_free() <= 0
		tb.tooltip_text = "Go to your shop to take it out" if not in_shop else ("Your bag is full" if G.gear_free() <= 0 else "Moves to your bag"); acts.add_child(tb)
	else:
		var eb := UIKit.button("Equip", func(): put_on(win, id), "GoldButton"); eb.name = "Equip"; eb.disabled = why != ""; eb.tooltip_text = why; acts.add_child(eb)
		var sb := UIKit.button("Store", func(): Sfx.play("ui_click" if G.gear_store(id) else "error", 0.7), "Small"); sb.name = "StoreGear"; sb.disabled = not in_shop; sb.tooltip_text = "Move to shop storage" if in_shop else "You can only store gear at your shop"; acts.add_child(sb)
		if G.can_sell(id):
			var gold := G.gear_scrap(id); var sl := UIKit.button("Sell %s" % Coin.s(gold), func(): Sfx.play("coin" if G.gear_sell(id) > 0 else "error", 0.7), "Small"); sl.name = "SellGear"; sl.tooltip_text = "Sell for %s gold. You can't buy it back." % Coin.s(gold); acts.add_child(sl)
	powers(bv, id, 12)

static func ability(to: Control, a: String, lv: int) -> void:
	## 2.2.0: the ability a piece of armor brings: its picture, how strong it is on this piece, and what it does.
	var row := UIKit.hbox(6); to.add_child(row); var ic := SkillIcon.new().setup(a, 28); ic.size_flags_vertical = Control.SIZE_SHRINK_BEGIN; ic.key = str(Abil.key_of(a)); row.add_child(ic); row.name = "Ability"
	var v := UIKit.vbox(-2); v.size_flags_horizontal = Control.SIZE_EXPAND_FILL; row.add_child(v); var h := UIKit.hbox(6); v.add_child(h); h.add_child(UIKit.label(String(DB.SKILLS[a].name), "Strong")); h.add_child(UIKit.label("Level %d" % lv, "Brass"))
	var t := UIKit.label(Abil.words(a, lv), "", true); t.add_theme_font_size_override("font_size", 13); t.add_theme_constant_override("line_spacing", -3); t.size_flags_horizontal = Control.SIZE_EXPAND_FILL; v.add_child(t)
	var c := UIKit.label(Abil.cost_words(a), "Soft"); c.add_theme_font_size_override("font_size", 12); v.add_child(c)

static func _cmp(name: String, mine: float, theirs: float, worn: bool) -> HBoxContainer:
	var d := int(round(mine)) - int(round(theirs)); var row := UIKit.hbox(6)
	var l := UIKit.label(name, "Soft"); l.size_flags_horizontal = Control.SIZE_EXPAND_FILL; row.add_child(l); row.add_child(UIKit.label(str(int(round(mine)))))
	var dl := UIKit.label("" if worn or d == 0 else ("+%d" % d if d > 0 else str(d)), "Green" if d > 0 else "Warn"); dl.custom_minimum_size.x = 30; dl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT; row.add_child(dl)
	return row
