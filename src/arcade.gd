class_name Arcade
extends Control
## The station workshop: every station at every model, to work by hand without playing through the game to reach it.
## It stands in for the game's own screen, so a piece of work opens here exactly as it does in the shop.

const ROWS := [["paper_mill", "Paper"], ["ink_vat", "Ink"], ["card_press", "Printing"], ["card_cutter", "Cutting"], ["alchemist", "Alchemy"], ["pack_sealer", "Packs"]]
const GAME := {"paper_mill": "sheet", "ink_vat": "stir", "card_press": "press", "card_cutter": "cut", "alchemist": "pour", "pack_sealer": "crimp"}
const WORD := ["Rough work", "Good work", "Great work"]
var window: Control             # the piece of work that is open
var menu: Control
var pick := ["paper_mill", 1]
var best := {}                  # "station:model" -> the best grade earned on it
var cards: Array = []
var foot: VBoxContainer

func _ready() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT); theme = DB.theme; mouse_filter = Control.MOUSE_FILTER_STOP
	for sp in DB.species:
		if cards.size() < 12 and int(DB.species[sp].get("tier", 1)) <= 2: cards.append(G.make_inst(sp, 1, 1.0))
	_menu()

func _draw() -> void:
	draw_rect(Rect2(0, 0, 640, 360), Color("241c2c")); draw_rect(Rect2(0, 0, 640, 34), Color(0.06, 0.04, 0.08, 0.5))
	if window != null: return
	draw_style_box(UIKit.band_box(), Rect2(10, 4, 620, 26)); draw_string(DB.fonts["Jersey20-Regular"], Vector2(20, 24), "Station workshop", HORIZONTAL_ALIGNMENT_LEFT, 300, 20, Color("f6ecd2"))
	draw_string(DB.fonts["Jersey10-Regular"], Vector2(300, 22), "Every station, every model. Pick one and work it.", HORIZONTAL_ALIGNMENT_RIGHT, 320, 16, UIKit.BRASS_HI)

func station(ty: String, lv: int) -> Dictionary: return {"uid": -5, "type": ty, "lvl": lv}
func models(ty: String) -> int: return G.model_max(station(ty, 1))

func _menu() -> void:
	if menu != null and is_instance_valid(menu): menu.queue_free()
	menu = Control.new(); menu.set_anchors_preset(Control.PRESET_FULL_RECT); menu.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_child(menu)
	var grid := UIKit.vbox(4); grid.position = Vector2(10, 38); grid.size = Vector2(620, 0); menu.add_child(grid)
	for row in ROWS:
		var ty := String(row[0]); var line := UIKit.hbox(3); grid.add_child(line)
		var name := UIKit.label(String(row[1]), "LightStrong"); name.custom_minimum_size = Vector2(62, 26); name.vertical_alignment = VERTICAL_ALIGNMENT_CENTER; line.add_child(name)
		for lv in range(1, models(ty) + 1):
			var st := station(ty, lv); var on: bool = pick[0] == ty and int(pick[1]) == lv
			var b := UIKit.button(G.model_name(st), func(): pick = [ty, lv]; Sfx.play("ui_open", 0.4); _menu(), "GoldButton" if on else "Small")
			b.add_theme_font_override("font", DB.fonts["Jersey10-Regular"]); b.add_theme_font_size_override("font_size", 16)
			b.custom_minimum_size = Vector2(104 if models(ty) > 3 else 140, 26); line.add_child(b)
			if best.has("%s:%d" % [ty, lv]): b.tooltip_text = String(WORD[int(best["%s:%d" % [ty, lv]])])
	# what is picked: its name, what it costs in the shop, how it is worked, and the way in
	var card := PanelContainer.new(); card.theme_type_variation = "Dark"; card.position = Vector2(10, 232); card.custom_minimum_size = Vector2(620, 118); card.size = Vector2(620, 118); menu.add_child(card)
	var pad := MarginContainer.new(); card.add_child(pad)
	for sd in ["left", "right", "top", "bottom"]: pad.add_theme_constant_override("margin_" + sd, 4)
	var box := UIKit.hbox(10); pad.add_child(box); foot = UIKit.vbox(3); foot.size_flags_horizontal = Control.SIZE_EXPAND_FILL; box.add_child(foot)
	var ty2 := String(pick[0]); var lv2 := int(pick[1]); var st2 := station(ty2, lv2)
	var head := UIKit.label("%s  (model %d of %d)" % [G.model_name(st2), lv2, models(ty2)], "LightStrong"); foot.add_child(head)
	var how: Array = DB.MODEL_WORK.get(ty2, []); var words := String(how[lv2 - 1]) if lv2 - 1 < how.size() else ""
	var note := UIKit.label(words, "CaptionLight", true); note.custom_minimum_size = Vector2(430, 0); foot.add_child(note)
	var price := "The first model: every shop starts with it." if lv2 == 1 else "In the shop this model costs %s." % G.cost_words(G.model_cost(station(ty2, lv2 - 1)))
	foot.add_child(UIKit.label(price, "Dim"))
	if best.has("%s:%d" % [ty2, lv2]): foot.add_child(UIKit.label("Your best here: %s." % String(WORD[int(best["%s:%d" % [ty2, lv2]])]).to_lower(), "Dim"))
	var go := UIKit.button("Work it", func(): open_work(ty2, lv2), "GoldButton"); go.custom_minimum_size = Vector2(150, 44); go.size_flags_vertical = Control.SIZE_SHRINK_CENTER; box.add_child(go)
	queue_redraw()

func job(ty: String, lv: int) -> Dictionary:
	## A piece of work like the one the station itself would write out, with everything it needs already on the shelf.
	var st := station(ty, lv); var nb: int = G.batch(st); var n: int = DB.RUN * nb; var q := String(DB.QUALITY[clampi(lv, 1, 5)]).to_lower()
	for k in DB.ITEM_ORDER: G.state.items[k] = (0 if String(k).begins_with("mlog") or String(k).begins_with("mpaper") else 500)      # no magic logs or paper: they would be used before the plain
	G.bag().items.erase("potion")
	match ty:
		"paper_mill": return {"title": Jobs.title(st), "game": "sheet", "uses": {"fiber": 3 * nb}, "makes": {"paper": nb}, "note": "Good: two sheets. Great: two sheets, a grade better.", "make": func(g: int) -> String: return "%d %s paper" % [[1, 2, 2][g] * nb, String(DB.QUALITY[clampi(lv + (1 if g == 2 else 0), 1, 5)]).to_lower()]}
		"ink_vat":
			var ink := String(["ink_m", "ink_c", "ink_y", "ink_k", "ink_m"][lv - 1]); var col: Color = DB.INK_COL[ink]
			return {"title": Jobs.title(st), "game": "stir", "uses": {"berries": nb}, "makes": {ink: 2 * nb}, "opts": {"kind": "berries", "dark": col, "bit": col.lightened(0.3) if ink != "ink_k" else Color("5a5660")}, "note": "Good: twice the ink. Great: twice the ink, a grade better.", "make": func(g: int) -> String: return "%d %s ink" % [2 * nb * [1, 2, 2][g], String(DB.INK_WORD[ink])]}
		"card_press": return {"title": Jobs.title(st), "game": "press", "uses": {"ink_c": 2 * nb, "ink_m": 2 * nb, "ink_y": 2 * nb, "ink_k": 2 * nb}, "makes": {}, "opts": {"cards": cards.slice(0, n), "inks": ["ink_c", "ink_m", "ink_y", "ink_k"] if lv != 1 else ["ink_m", "ink_y", "ink_k"]}, "note": "Prints up to %d proofs. Good: half a grade better. Great: a full grade." % n, "can": func() -> bool: return true, "make": func(_g: int) -> String: return "%d printed sheet%s, ready to cut" % [mini(n, cards.size()), "" if n == 1 else "s"]}
		"card_cutter": return {"title": Jobs.title(st), "game": "cut", "uses": {}, "makes": {}, "opts": {"stuff": "cards", "cards": cards.slice(0, n)}, "note": "Cuts up to %d cards. Good: half a grade better. Great: a full grade." % n, "can": func() -> bool: return true, "make": func(_g: int) -> String: return "%d %s cards" % [mini(n, cards.size()), q]}
		"alchemist": return {"title": Jobs.title(st), "game": "pour", "uses": {"gel": 2}, "makes": {"potion": 1}, "opts": {"pours": 3, "colours": [Color("6ac06a"), Color("8a5ad0"), Color("d05a6a")]}}
	return {"title": Jobs.title(st), "game": "crimp", "uses": {}, "makes": {}, "opts": {"foil": Color("7a4eb0")}, "note": "A tight, even seam sells for more.", "can": func() -> bool: return true, "make": func(_g: int) -> String: return "a booster pack"}

func open_work(ty: String, lv: int) -> void:
	close_window(false); menu.visible = false
	window = WorkWindow.new(self, station(ty, lv), job(ty, lv)); add_child(window); Sfx.play("ui_open", 0.6); queue_redraw()
func open(w: Control) -> void:
	close_window(false); menu.visible = false; window = w; add_child(w); queue_redraw()
func close_window(sound := true) -> void:
	if window != null and is_instance_valid(window):
		if window is WorkWindow and int(window.best_grade) >= 0:
			var key := "%s:%d" % [String(window.b.type), int(window.b.lvl)]; best[key] = maxi(int(best.get(key, 0)), int(window.best_grade))
		window.queue_free()
		if sound: Sfx.play("ui_close", 0.6)
	window = null
	if menu != null: _menu()
