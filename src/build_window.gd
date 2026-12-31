class_name BuildWindow
extends GameWindow
## The build menu: four shelves of pictures. Click a picture to read about it, click Place to put it down.

const SHELVES := [
	["Shop floor", ["market_stall", "bargain_bin", "singles_binder", "goods_rack", "window_display", "snack_bar", "deck_table", "trade_counter", "preorder_desk", "appraisal_desk", "vending_machine", "tavern", "auction_block", "museum"]],
	["Workroom", ["paper_mill", "ink_vat", "card_press", "card_cutter", "pack_sealer", "sleeve_cutter", "binder_bench", "mat_loom", "smelter", "tannery", "loom", "craft_table", "restoration_table", "mail_desk", "type_desk", "grading_desk"]],
	["Staff and stock", ["cottage", "townhouse", "storehouse", "cellar_hatch", "kitchen", "alchemist", "library", "training_yard"]],
	["Decor", []]]                     # 0.90.0: the decorations are listed from Decor.CATALOG, sorted and filtered (decor_list)
const DECOR_SHELF := 3
const FLOORING := ["road", "cobble"]
static var shelf := 0
static var picked := ""
static var decor_cat := ""             # 0.90.0: the kind of piece shown ("" for all), and the set ("" for all)
static var decor_set := ""

static func decor_list() -> Array:
	## Every piece the Decor shelf shows, with the filters applied: kind, then those you can place first, then by appeal.
	var out: Array = []
	for id in Decor.CATALOG:
		var c: Dictionary = Decor.CATALOG[id]
		if decor_cat != "" and String(c.cat) != decor_cat: continue
		if decor_set != "" and String(c.theme) != decor_set: continue
		out.append(id)
	out.sort_custom(func(a, b):
		var ka := [Decor.CAT_ORDER.find(String(Decor.CATALOG[a].cat)), 1 if G.build_lock(a) != "" else 0, int(Decor.CATALOG[a].appeal)]
		var kb := [Decor.CAT_ORDER.find(String(Decor.CATALOG[b].cat)), 1 if G.build_lock(b) != "" else 0, int(Decor.CATALOG[b].appeal)]
		return ka < kb)
	if decor_set == "" and decor_cat in ["", "rug"]: out = FLOORING + out
	return out
func _list(i: int) -> Array: return decor_list() if i == DECOR_SHELF else SHELVES[i][1]

static func appeal_meter(light := true) -> Control:
	## 0.90.0: the shop's appeal at a glance: the figure, its level, and how far to the next level.
	var a := G.appeal(); var span := Decor.level_span(a); var v := UIKit.vbox(0)
	var top := UIKit.hbox(4); v.add_child(top); top.add_child(UIKit.icon_rect("star"))
	top.add_child(UIKit.label("Appeal %d" % int(a), "LightStrong" if light else "Strong")); top.add_child(UIKit.spacer()); top.add_child(UIKit.label(Decor.level_name(a), "CaptionLight" if light else "Caption"))
	var bar := UIKit.bar("bar_xp", 120, 6); bar.size_flags_horizontal = Control.SIZE_EXPAND_FILL; v.add_child(bar)
	bar.value = 1.0 if float(span[1]) < 0.0 else clampf((a - float(span[0])) / (float(span[1]) - float(span[0])), 0.0, 1.0)
	v.tooltip_text = ("Next: %s at %d." % [Decor.level_name(float(span[1])), int(span[1])] if float(span[1]) > 0.0 else "This is the highest level.") + " +%d%% customers." % int(round(G.appeal_traffic() * 100.0))
	v.mouse_filter = Control.MOUSE_FILTER_STOP; return v

func cover() -> String: return "brown"
func _init(h) -> void:
	hud = h; frame("Build", 566, 318)
	var want := _first_open()                         # whatever the journal is asking for comes up first, until it is built
	if picked == "" or not _on_shelf(picked) or (DB.BUILDINGS.has(want) and not G.has_building(want)): picked = want
	if not _on_shelf(picked) and not _list(shelf).is_empty(): picked = _list(shelf)[0]
	if picked == "": picked = "road"
	rebuild()

func _on_shelf(id: String) -> bool: return _list(shelf).has(id)
func _first_open() -> String:
	## Open on whatever the journal is asking for, if it is a building; otherwise the first thing on the shelf.
	var want: String = {"press": "paper_mill", "blank": "ink_vat", "print": "card_press", "card": "card_cutter", "case": "market_stall", "study": "library", "restore": "restoration_table", "tools": "smelter"}.get(DB.JOURNAL[min(int(G.state.journal), DB.JOURNAL.size() - 1)][0], "")
	if want == "cottage" and G.has_building("cottage"): want = "craft_table"
	if want != "" and not G.has_building(want):
		for i in SHELVES.size():
			if SHELVES[i][1].has(want): shelf = i; return want
	return picked if picked != "" else (_list(shelf)[0] if not _list(shelf).is_empty() else "road")

func built(id: String) -> int:
	var n := 0
	for b in G.state.buildings:
		if b.type == id: n += 1
	return n

func refresh() -> void:
	## Left, the shelves of things to place; right, everything about the one you have picked; along the bottom, what it costs and the button that places it.
	var cols := columns([366, 0]); var left: VBoxContainer = cols[0]; var r: VBoxContainer = cols[1]
	var tabs := UIKit.hbox(3); left.add_child(tabs)
	for i in SHELVES.size():
		var bt := UIKit.button(SHELVES[i][0], func(): shelf = i; picked = _list(i)[0] if not _list(i).is_empty() else "road"; Sfx.play("ui_click", 0.5); rebuild(), "Pill"); bt.toggle_mode = true; bt.set_pressed_no_signal(i == shelf); tabs.add_child(bt)
	if shelf == DECOR_SHELF: _decor_filters(left)
	var g := GridContainer.new(); g.columns = 4; g.add_theme_constant_override("h_separation", 4); g.add_theme_constant_override("v_separation", 4)
	for id in _list(shelf):
		var t := BuildTile.new(); t.setup(id, id == picked, built(id)); t.pressed.connect(func(): picked = id; Sfx.play("ui_click", 0.5); rebuild()); g.add_child(t)
	left.add_child(UIKit.fill(g))
	if _list(shelf).is_empty(): left.get_child(left.get_child_count() - 1).add_child(UIKit.note("This set has nothing of that kind."))
	var d: Dictionary = DB.BUILDINGS[picked]; var locked: bool = G.build_lock(picked) != ""; var at: Dictionary = DB.batlas[picked]
	var pc := PanelContainer.new(); pc.theme_type_variation = "Hero"; pc.size_flags_vertical = Control.SIZE_EXPAND_FILL; r.add_child(pc); var pv_out := UIKit.vbox(4); pc.add_child(pv_out)
	var pv := UIKit.vbox(4); pv_out.add_child(UIKit.fill(pv))          # everything about it scrolls if it is long: a long list of needs must never push the window past its frame
	var top := UIKit.hbox(8); pv.add_child(top); top.add_child(UIKit.well(DB.fixture_tex(picked, 0, 1), Vector2(62, 54)))
	var tv := UIKit.vbox(0); tv.size_flags_horizontal = Control.SIZE_EXPAND_FILL; tv.alignment = BoxContainer.ALIGNMENT_CENTER; top.add_child(tv)
	var nm := UIKit.label(d.name, "LightTitle"); nm.size = Vector2(180, 0); nm.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; tv.add_child(nm)
	var where_l := UIKit.label(_where_words(picked, at), "CaptionLight"); where_l.size = Vector2(180, 0); where_l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; tv.add_child(where_l)
	if built(picked) > 0: tv.add_child(UIKit.label("You have %d" % built(picked), "CaptionLight"))
	if Decor.is_decor(picked): _decor_about(pv, picked)
	else: pv.add_child(UIKit.note(d.desc, "Dim"))
	var f := footer()
	if shelf == DECOR_SHELF: var am := appeal_meter(false); am.size_flags_horizontal = Control.SIZE_EXPAND_FILL; f.add_child(am)      # 0.90.0: the shop's appeal, while decorating
	else: var hint := UIKit.label("Walk up to a fixture and press %s to move, flip or repaint it." % G.key_name("interact"), "Soft"); hint.clip_text = true; hint.size_flags_horizontal = Control.SIZE_EXPAND_FILL; f.add_child(hint)
	pv.add_child(UIKit.spacer(0, 0)); pv.get_child(pv.get_child_count() - 1).size_flags_vertical = Control.SIZE_EXPAND_FILL
	if locked:
		pv.add_child(UIKit.status("Locked", "bad")); pv.add_child(UIKit.note(G.build_lock_long(picked), "LightWarn")); return
	pv.add_child(UIKit.label("Costs", "CaptionLight"))
	if not d.cost.is_empty():
		var cw := PanelContainer.new(); cw.theme_type_variation = "Card"; var cg := GridContainer.new(); cg.columns = 2; cg.add_theme_constant_override("h_separation", 10); cg.add_theme_constant_override("v_separation", 0); cw.add_child(cg); pv.add_child(cw)
		for ck in d.cost:                                                  # two to a row, so a long list of materials never pushes the window wider
			var has_n: int = G.funds() if ck == "gold" else G.count(ck)
			var cl := UIKit.icon_label(ck, "%s %s" % [Coin.s(d.cost[ck]) if ck == "gold" else str(int(d.cost[ck])), "gold" if ck == "gold" else String(DB.ITEMS[ck][0]).to_lower()], "Red" if has_n < int(d.cost[ck]) else ""); cl.tooltip_text = "You have %s." % (Coin.s(has_n) if ck == "gold" else str(has_n)); cl.mouse_filter = Control.MOUSE_FILTER_STOP; cg.add_child(cl)
		if G.rare_hint(d.cost) != "": pv.add_child(UIKit.note(G.rare_hint(d.cost), "Dim"))
		var short := []
		for k in d.cost:
			var have: int = G.funds() if k == "gold" else G.count(k)
			if have < int(d.cost[k]): short.append("%s more %s" % [Coin.s(int(d.cost[k]) - have) if k == "gold" else str(int(d.cost[k]) - have), ("gold" if k == "gold" else String(DB.ITEMS[k][0]).to_lower())])
		if not short.is_empty(): pv.add_child(UIKit.note("You need " + ", ".join(short) + ".", "LightBad"))
	else: pv.add_child(UIKit.label("Free", "LightGood"))
	var b := UIKit.button("Place it", func(): hud.close_window(); hud.world.town.start_placing(picked), "Primary"); b.disabled = not G.can_pay(d.cost); pv_out.add_child(b)

# ------------------------------------------------------------------ 0.90.0: decorating
func _where_words(id: String, at: Dictionary) -> String:
	if Decor.is_decor(id):
		match Decor.spot(id):
			"wall": return "Hangs on a back wall  ·  %d wide" % int(at.tw)
			"rug": return "Goes on the floor  ·  %d by %d" % [int(at.tw), int(at.th)]
		return "Either room  ·  %d by %d tiles" % [int(at.tw), int(at.th)]
	return "%s  ·  %d by %d tiles" % [{"front": "Shop floor", "back": "Back room", "any": "Either room"}[DB.side_of(id)], int(at.tw), int(at.th)]

func _decor_filters(left: VBoxContainer) -> void:
	## The kind of piece to show, and which set: two drop-down lists side by side.
	var row := UIKit.hbox(4); left.add_child(row)
	var kb := OptionButton.new(); kb.focus_mode = Control.FOCUS_NONE; kb.add_item("Every kind"); kb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	for c in Decor.CAT_ORDER: kb.add_item(String(Decor.CATS[c]))
	kb.select(Decor.CAT_ORDER.find(decor_cat) + 1)
	kb.item_selected.connect(func(k): decor_cat = "" if k == 0 else String(Decor.CAT_ORDER[k - 1]); _repick(); Sfx.play("ui_click", 0.5); rebuild()); row.add_child(kb)
	var ob := OptionButton.new(); ob.focus_mode = Control.FOCUS_NONE; ob.add_item("Every set"); ob.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	for th in Decor.THEME_ORDER: ob.add_item(String(Decor.THEMES[th][0]))
	ob.select(Decor.THEME_ORDER.find(decor_set) + 1)
	ob.item_selected.connect(func(k): decor_set = "" if k == 0 else String(Decor.THEME_ORDER[k - 1]); _repick(); Sfx.play("ui_click", 0.5); rebuild()); row.add_child(ob)
func _repick() -> void:
	var l := _list(DECOR_SHELF)
	if not l.has(picked): picked = l[0] if not l.is_empty() else picked

func _decor_about(pv: VBoxContainer, id: String) -> void:
	## A piece: its appeal, its set and how far along that set is, and what placing it on the shop floor would do to the shop's appeal.
	var c: Dictionary = Decor.CATALOG[id]; var info := G.appeal_info()
	var row := UIKit.hbox(4); pv.add_child(row); row.add_child(UIKit.chip("+%d appeal" % int(c.appeal), "Good" if int(c.appeal) > 0 else ""))
	var th := String(c.theme)
	if th != "":
		var n: int = int(info.sets.get(th, 0)); var nx := Decor.next_tier(n, th)
		var tl := UIKit.label(String(Decor.THEMES[th][0]), "CaptionLight"); tl.add_theme_color_override("font_color", Color(Decor.THEMES[th][1]).lightened(0.35)); row.add_child(tl)
		row.add_child(UIKit.spacer()); row.add_child(UIKit.label("%d/%d" % [n, Decor.set_size(th)], "CaptionLight"))
		pv.add_child(UIKit.note(("Set bonus now +%d. " % int(Decor.set_bonus(n, th)) if Decor.set_bonus(n, th) > 0.0 else "") + ("With %d different pieces: +%d." % [int(nx[0]), int(nx[1])] if not nx.is_empty() else "Full set."), "Dim"))
	elif c.get("drag", false): pv.add_child(UIKit.note(String(DB.BUILDINGS[id].desc), "Dim"))
	if int(c.appeal) > 0 and G.build_lock(id) == "" and hud != null and hud.world != null:
		var fr: Rect2i = hud.world.shop_rect(); var at: Dictionary = DB.fix(id, 0)
		var tx: int = fr.position.x + fr.size.x / 2 - int(at.tw) / 2; var ty: int = fr.position.y if Decor.spot(id) == "wall" else fr.position.y + 2
		var now := G.appeal(); var then := G.appeal_if(id, tx, ty)
		pv.add_child(UIKit.label("Shop appeal %d → %d" % [int(now), int(round(then))], "LightGood" if then - now >= 1.0 else "CaptionLight"))
