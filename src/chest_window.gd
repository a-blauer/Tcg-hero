class_name ChestWindow
extends GameWindow
## 0.74.0: a bedroom chest. Left: what you carry. Right: what is in the chest. Nothing moves unless you move it, and nothing in a chest
## is used by the shop: it is yours. 1.18.0: laid out as the stock is (DeskStock): pick a thing, and the bar along the bottom moves it.
var idx := 0
var sel := ""

func cover() -> String: return "brown"
func _init(h, i: int) -> void:
	hud = h; idx = i; frame("Chest", 604, 332); sub_label.text = "bedroom %d  ·  stations never use what is in it" % (i + 1)
	for id in DB.ITEM_ORDER: if G.carried(id) > 0 or G.chest_count(idx, id) > 0: sel = id; break
	rebuild()

func _do(moved: int, full_text: String) -> void:
	if moved > 0: Sfx.play("pickup", 0.6)
	else: Sfx.play("error", 0.7); G.toast.emit(full_text, "house")
	dirty = true
func _store(id: String, k: int) -> void: _do(G.chest_put(idx, id, k), "The chest cannot hold any more %s (%d)." % [String(DB.ITEMS[id][0]).to_lower(), int(DB.CHEST_CAP)])
func _take(id: String, k: int) -> void: _do(G.chest_take(idx, id, k), "Your bag has no room for more %s." % String(DB.ITEMS[id][0]).to_lower())
func _cell(id: String, n: int, inside: bool) -> Dictionary:
	return {"id": id, "n": str(n), "on": id == sel, "full": inside and n >= int(DB.CHEST_CAP), "tip": "%s\nDouble-click: %s" % [String(DB.ITEMS[id][0]), "take all of it." if inside else "store all of it."], "pick": func(): sel = id; Sfx.play("ui_click", 0.4); rebuild(), "twice": func(): sel = id; (_take(id, -1) if inside else _store(id, -1))}

func refresh() -> void:
	var st := Desk.page(self, "chest"); var mine := []; var theirs := []
	for id in DB.ITEM_ORDER:
		if G.carried(id) > 0: mine.append(_cell(id, G.carried(id), false))
		if G.chest_count(idx, id) > 0: theirs.append(_cell(id, G.chest_count(idx, id), true))
	DeskStock.bag(self, st, mine, "Your bag is empty.", 4.0); Desk.words(st, "In the chest", Vector2(306, 7), 100, "LightStrong", 15); Desk.words(st, "holds %d of each" % int(DB.CHEST_CAP), Vector2(410, 8), 118, "Dim", 13, HORIZONTAL_ALIGNMENT_RIGHT)
	DeskStock.shelves(st, Rect2(236, 30, 356, 232), 3, 116.0, 23.2, theirs, 30, false)
	if theirs.is_empty(): var s := Desk.sheet(st, "note", Vector2(312, 112), Vector2(204, 50), "red"); Desk.text(s, "The chest is empty. Put things here that the shop should not use.", Vector2(12, 9), 180, "", 14, 2, HORIZONTAL_ALIGNMENT_CENTER)
	if sel == "" or not DB.ITEMS.has(sel): DeskStock.bar(self, "", "", "", [["Store all", false, func(): pass, "Pick something first."], ["Take all", false, func(): pass, "Pick something first."]]); return
	var a := G.carried(sel); var b := G.chest_count(idx, sel); var id := sel
	DeskStock.bar(self, sel, "Bag %d" % a, "chest %d of %d" % [b, int(DB.CHEST_CAP)], [["Store 1", a > 0, func(): _store(id, 1), "Into the chest."], ["Store 10", a >= 10, func(): _store(id, 10), "Into the chest."], ["Store all", a > 0, func(): _store(id, -1), "Into the chest."], "", ["Take 1", b > 0, func(): _take(id, 1), "Into your bag."], ["Take 10", b >= 10, func(): _take(id, 10), "Into your bag."], ["Take all", b > 0, func(): _take(id, -1), "Into your bag."]])
