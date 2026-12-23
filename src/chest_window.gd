class_name ChestWindow
extends GameWindow
## 0.74.0: a bedroom chest. Left: what you carry. Right: what is in the chest. Nothing moves unless you move it, and nothing in a chest
## is used by the shop: it is yours.
var idx := 0

func cover() -> String: return "brown"
func _init(h, i: int) -> void:
	hud = h; idx = i; frame("Chest", 604, 332); sub_label.text = "bedroom %d" % (i + 1); rebuild()

func _row(into: VBoxContainer, id: String, n: int) -> HBoxContainer:
	var row := UIKit.hbox(4); into.add_child(row); row.add_child(UIKit.icon_rect(id)); var name := String(DB.ITEMS[id][0])
	var nm := UIKit.label(name); nm.size_flags_horizontal = Control.SIZE_EXPAND_FILL; nm.clip_text = true; nm.tooltip_text = name; nm.mouse_filter = Control.MOUSE_FILTER_STOP; row.add_child(nm)
	var cl := UIKit.label("x%d" % n, "Strong"); cl.custom_minimum_size.x = 34; cl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT; row.add_child(cl)
	return row
func _do(moved: int, full_text: String) -> void:
	if moved > 0: Sfx.play("pickup", 0.6)
	else: Sfx.play("error", 0.7); G.toast.emit(full_text, "house")
	dirty = true

func refresh() -> void:
	var cols := columns([296, 0]); var left: VBoxContainer = cols[0]; var right: VBoxContainer = cols[1]
	left.add_child(UIKit.section("Your bag", UIKit.label("%d of %d slots" % [G.slots_used(), G.bag_slots()], "Soft")))
	var mine := UIKit.vbox(2)
	for id in DB.ITEM_ORDER:
		var n := G.carried(id)
		if n <= 0: continue
		var r := _row(mine, id, n)
		for k in [10, -1]:
			var b := UIKit.button("Store all" if k < 0 else "Store %d" % k, func(): _do(G.chest_put(idx, id, k), "The chest cannot hold any more %s (%d)." % [String(DB.ITEMS[id][0]).to_lower(), int(DB.CHEST_CAP)]), "Small"); b.custom_minimum_size.x = 50
			b.disabled = k > 0 and n < k; r.add_child(b)
	if mine.get_child_count() == 0: left.add_child(UIKit.note("Your bag is empty."))
	else: left.add_child(UIKit.fill(UIKit.scroll(mine, Vector2(280, 218))))
	right.add_child(UIKit.section("In the chest", UIKit.label("holds %d of each" % int(DB.CHEST_CAP), "Soft")))
	var theirs := UIKit.vbox(2)
	for id in DB.ITEM_ORDER:
		var n := G.chest_count(idx, id)
		if n <= 0: continue
		var r := _row(theirs, id, n)
		for k in [10, -1]:
			var b := UIKit.button("Take all" if k < 0 else "Take %d" % k, func(): _do(G.chest_take(idx, id, k), "Your bag has no room for more %s." % String(DB.ITEMS[id][0]).to_lower()), "Small"); b.custom_minimum_size.x = 50
			b.disabled = k > 0 and n < k; r.add_child(b)
	if theirs.get_child_count() == 0: right.add_child(UIKit.note("Empty.", "Soft"))
	else: right.add_child(UIKit.fill(UIKit.scroll(theirs, Vector2(270, 218))))
	var f := footer(); f.add_child(UIKit.note("Stations never take items from a chest.", "Caption")); f.get_child(0).size_flags_horizontal = Control.SIZE_EXPAND_FILL
	f.add_child(UIKit.button("Done", func(): hud.close_window(), "Primary"))
