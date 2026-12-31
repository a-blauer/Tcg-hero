class_name LoadWindow
extends GameWindow
## 1.15.0: load a machine from the shop's stock: a line for each thing it can be loaded with, and how much of it to have inside.
## Staff use only what is in here (src/loads.gd). Setting it lower than what is inside takes the rest back out.
var b: Dictionary
var want := {}              # by row: how many batches you want inside, once you have moved it
var refill := {}            # by row: whether to fill it to that much again each time it runs dry
var _go: Button

func cover() -> String: return "brown"
func _init(h, building: Dictionary) -> void:
	hud = h; b = building; fixed = true; frame("Load the %s" % String(DB.BUILDINGS[b.type].name), 452, 0)      # fixed: staff at work must not lay it out again under your hand
	sub_label.text = G.model_name(b) if String(DB.BUILDINGS[b.type].name) != G.model_name(b) else ""; rebuild()

func target(key: String) -> int: return clampi(int(want.get(key, Loads.batches(b, key))), 0, Loads.most(b, key))
func _start(key: String) -> void:
	## An empty machine is offered twenty batches to begin with. (Not each pigment in the store: which ones go in the mill is yours to say.)
	if want.has(key) or key != "" or Loads.batches(b) > 0: return
	want[key] = int((b.get("topup", {}) as Dictionary).get(key, mini(20, Loads.most(b))))

func refresh() -> void:
	body.add_child(UIKit.label("Staff here use only what you load. The rest of your stock is left alone.", "Soft", true))
	var rs := Loads.rows(b)
	if rs.is_empty(): body.add_child(UIKit.label("You have no pigment in stock. It grows in the gardens under your shop.", "Warn", true))
	var list := UIKit.vbox(4)
	for r in rs: list.add_child(_row(r))
	if rs.size() > 4: body.add_child(UIKit.fill(list, 212))
	else: body.add_child(list)
	var foot := UIKit.hbox(6); body.add_child(foot)
	foot.add_child(UIKit.button("Back", func(): _back(), "")); foot.add_child(UIKit.spacer())
	_go = UIKit.button("Load", func(): _load(), "GoldButton"); _go.name = "Load"; _go.custom_minimum_size.x = 84; foot.add_child(_go)
	live.append(_word)

func _word() -> void:
	## What the button will do: put more in, take some out, or nothing yet.
	var up := false; var down := false; var kept := false
	for r in Loads.rows(b):
		var k := String(r.key); var d: int = target(k) - Loads.batches(b, k)
		if d > 0: up = true
		if d < 0: down = true
		if refill.has(k) and bool(refill[k]) != (b.get("topup", {}) as Dictionary).has(k): kept = true
	_go.disabled = not (up or down or kept); _go.text = "Take out" if down and not up else ("Save" if kept and not up else "Load")

func _row(r: Dictionary) -> Control:
	var key := String(r.key); _start(key)
	var cd := UIKit.card(3); cd[0].size_flags_horizontal = Control.SIZE_EXPAND_FILL; cd[0].name = "Row_" + (key if key != "" else "all")
	# ---- what goes in, and what comes of it
	var top := UIKit.hbox(8); cd[1].add_child(top); var ins := {}; var outs := {}
	for id in r.uses:
		var il := UIKit.icon_label(String(id), "", "Strong"); top.add_child(il); ins[id] = il.get_child(1); il.tooltip_text = "%d for each batch." % int(r.uses[id]); il.mouse_filter = Control.MOUSE_FILTER_STOP
	if not (r.makes as Dictionary).is_empty(): top.add_child(UIKit.arrow())
	for id in r.makes: var ol := UIKit.icon_label(String(id), ""); top.add_child(ol); outs[id] = ol.get_child(1)
	if (r.makes as Dictionary).is_empty(): top.add_child(UIKit.arrow()); var ol := UIKit.icon_label("deck", ""); top.add_child(ol); outs["_"] = ol.get_child(1)
	top.add_child(UIKit.spacer())
	if key != "" and G._wanted_elsewhere(key):                         # coal and the like: said, so it is not all ground up by mistake
		var also: Array = G.goes_into(key).filter(func(o): return not String(o).begins_with("ink_")); top.add_child(UIKit.label("Also used for %s" % Jobs.plural(String(DB.ITEMS[also[0]][0]).to_lower(), 2), "Caption"))
	var left := UIKit.label("", "Caption"); top.add_child(left)
	# ---- how much
	var row := UIKit.hbox(5); cd[1].add_child(row); var s := HSlider.new(); s.name = "Amount"
	var by := func(d: int) -> void: want[key] = clampi(target(key) + d, 0, Loads.most(b, key)); s.set_value_no_signal(want[key]); Sfx.play("ui_click", 0.6)
	var dn := UIKit.button("-", func(): by.call(-1), "Small"); dn.custom_minimum_size.x = 20; dn.tooltip_text = "One batch less"; row.add_child(dn)
	s.min_value = 0; s.step = 1; s.max_value = maxi(1, Loads.most(b, key)); s.value = target(key); s.custom_minimum_size = Vector2(120, 12)
	s.size_flags_horizontal = Control.SIZE_EXPAND_FILL; s.size_flags_vertical = Control.SIZE_SHRINK_CENTER; s.focus_mode = Control.FOCUS_NONE; row.add_child(s)
	s.value_changed.connect(func(v: float) -> void: want[key] = int(v))
	var up := UIKit.button("+", func(): by.call(1), "Small"); up.custom_minimum_size.x = 20; up.tooltip_text = "One batch more"; row.add_child(up)
	var mx := UIKit.button("Max", func(): by.call(1 << 20), "Small"); mx.name = "Max"; mx.tooltip_text = "Everything you have in stock"; row.add_child(mx)
	var c := CheckBox.new(); c.name = "Refill"; c.text = "Refill"; c.add_theme_constant_override("check_v_offset", 2); c.focus_mode = Control.FOCUS_NONE; c.button_pressed = (b.get("topup", {}) as Dictionary).has(key)
	c.tooltip_text = "When it runs out, load this much again from the stock."; c.toggled.connect(func(on: bool) -> void: refill[key] = on; Sfx.play("ui_click", 0.6)); row.add_child(c)
	live.append(func() -> void:                                         # the figures follow the slider, and what staff use up meanwhile
		var most := Loads.most(b, key); var t := target(key); s.max_value = maxi(1, most); s.editable = most > 0
		if want.has(key) or int(s.value) != t: s.set_value_no_signal(t)
		dn.disabled = t <= 0; up.disabled = t >= most; mx.disabled = t >= most
		for id in ins: (ins[id] as Label).text = _many(String(id), t * int(r.uses[id]))
		for id in outs: (outs[id] as Label).text = "%d %s" % [t, "card" if t == 1 else "cards"] if id == "_" else _many(String(id), t * int(r.makes[id]))
		var rest := []
		for id in r.uses: rest.append(str(maxi(0, G.count(id) + Loads.n(b, id) - t * int(r.uses[id]))))
		left.text = "%s left in stock" % G.and_list(rest))
	return cd[0]

static func _many(id: String, n: int) -> String: return "%d %s" % [n, Jobs.plural(String(DB.ITEMS[id][0]).to_lower(), n)]
func _load() -> void:
	var moved := false
	for r in Loads.rows(b):
		var k := String(r.key); var t := target(k)
		if t != Loads.batches(b, k) or t == 0: Loads.put(b, k, t); moved = true
		if refill.has(k): Loads.keep_full(b, k, maxi(1, t) if bool(refill[k]) else 0)
		elif (b.get("topup", {}) as Dictionary).has(k) and t > 0: Loads.keep_full(b, k, t)      # and a refill goes on to the new amount
	Sfx.play("place" if moved else "confirm", 0.7); _back()

func _back() -> void:
	var hh = hud; var bb := b; hh.close_window(false)
	if not bb.is_empty() and G.state.buildings.has(bb): hh.open_building(bb)
