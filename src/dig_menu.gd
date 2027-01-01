class_name DigMenu
extends Control
## 2.1.3: building under the shop, with the very menu the shop has ("the building menu while underground is quite bad, and a lot different than the one in our shop"): the band along the
## top, the list down the side (DigShelf), the card beside it, and a small bar over whatever you click. You stand in the middle of what the list leaves open and walk about as you
## build. What is placed, moved and taken down is DigBuild's.
const TABS := [["next", "Next up"], ["light", "Lights"], ["floor", "Floors"], ["garden", "Garden"], ["work", "Tunnels"], ["mach", "Machines"], ["decor", "Decor"]]
static var tab := "next"
static var folded := false
var b: DigBuild; var hud; var top: PanelContainer; var page: DigShelf; var hint: Label; var hint_bg: PanelContainer; var fold_btn: Button; var sel_bar: PanelContainer; var meter: Control; var tab_btns := {}; var slide := 0.0; var said := ["", -1.0]

func _init(build: DigBuild) -> void: b = build; hud = b.w.hud; set_anchors_preset(Control.PRESET_FULL_RECT); mouse_filter = Control.MOUSE_FILTER_IGNORE; theme = DB.theme
func _ready() -> void:
	G.changed.connect(_changed)
	var bd := BuildList.band(TABS, tab, set_tab); top = bd[0]; add_child(top); var r: HBoxContainer = bd[1]; tab_btns = bd[2]
	meter = Control.new(); meter.custom_minimum_size = Vector2(138, 22); meter.size_flags_vertical = Control.SIZE_SHRINK_CENTER; meter.mouse_filter = Control.MOUSE_FILTER_STOP; meter.draw.connect(_draw_meter); r.add_child(meter); r.add_child(UIKit.spacer(2))
	var done := UIKit.button("Done", b.close, "GoldButton"); done.size_flags_vertical = Control.SIZE_SHRINK_CENTER; done.tooltip_text = "Back to digging (%s or Esc)" % G.key_name("build"); r.add_child(done)
	sel_bar = PanelContainer.new(); sel_bar.theme_type_variation = "HeroSlim"; sel_bar.visible = false; sel_bar.mouse_filter = Control.MOUSE_FILTER_STOP; add_child(sel_bar)
	hint_bg = PanelContainer.new(); hint_bg.theme_type_variation = "Dark"; hint_bg.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_child(hint_bg); hint = UIKit.label("", "Light"); hint.add_theme_font_size_override("font_size", 12); hint.mouse_filter = Control.MOUSE_FILTER_IGNORE; hint_bg.add_child(hint)
	fold_btn = UIKit.button("", func(): fold(not folded), "Small"); fold_btn.name = "Fold"; fold_btn.custom_minimum_size = Vector2(16, 40); fold_btn.size = Vector2(16, 40); add_child(fold_btn); refresh()
	slide = side_w() / 2.0; modulate.a = 0.0; create_tween().tween_property(self, "modulate:a", 1.0, 0.15)
func leave() -> void:
	if G.changed.is_connected(_changed): G.changed.disconnect(_changed)
	b.w.aside = Vector2.ZERO; queue_free()

func side_w() -> float: return 0.0 if folded else BuildList.W
func fold(on: bool) -> void: folded = on; Sfx.play("ui_click", 0.8 if on else 1.0); _fold_look()
func _fold_look() -> void:
	if page != null: page.visible = not folded
	move_child(fold_btn, 0); fold_btn.text = ">" if folded else "<"; fold_btn.position = Vector2(side_w() + (2.0 if folded else 1.0), 172); fold_btn.tooltip_text = "Show the list (Tab)" if folded else "Hide the list (Tab)"
func set_tab(t: String) -> void:
	b.let_go(); tab = t; Sfx.play("ui_click", 0.7)
	for k in tab_btns: tab_btns[k].set_pressed_no_signal(k == t)
	refresh()
func turn_tab(n: int) -> void:
	var i := TABS.find_custom(func(q): return q[0] == tab); set_tab(String(TABS[posmod(i + n, TABS.size())][0]))
func refresh() -> void:
	var was := page.shown if page != null else ""
	if page != null: page.queue_free(); remove_child(page)
	page = DigShelf.new(self); page.shown = was; add_child(page); move_child(page, 0); _fold_look()
var stale := false
func _changed() -> void: if not stale: stale = true; _again.call_deferred()
func _again() -> void:
	stale = false
	if is_inside_tree() and page != null: var at := page.sc.scroll_vertical; page.again(); page.sc.set_deferred("scroll_vertical", at); meter.queue_redraw()
func over_ui() -> bool: var c := get_viewport().gui_get_hovered_control(); return c != null and c != self and is_ancestor_of(c)

func _draw_meter() -> void:
	## How you are doing, since nothing down here waits while you build, and how the garden is.
	var p = b.w.player; var f: Font = DB.fonts["Jersey10-Regular"]; var f15: Font = DB.fonts["Jersey15-Regular"]; meter.draw_texture(DB.icon("heart"), Vector2(0, 3)); var k := clampf(float(p.hp) / maxf(1.0, G.max_hp()), 0.0, 1.0)
	meter.draw_string(f15, Vector2(19, 11), "%d" % int(ceilf(p.hp)), HORIZONTAL_ALIGNMENT_LEFT, -1, 14, UIKit.CREAM); meter.draw_string(f, Vector2(22 + f15.get_string_size("%d" % int(ceilf(p.hp)), HORIZONTAL_ALIGNMENT_LEFT, -1, 14).x, 11), "of %d" % int(G.max_hp()), HORIZONTAL_ALIGNMENT_LEFT, -1, 12, UIKit.DIM)
	var bar := Rect2(19, 14, 58, 4); meter.draw_rect(bar.grow(1), UIKit.NIGHT); meter.draw_rect(bar, Color("3b281c")); meter.draw_rect(Rect2(bar.position, Vector2(roundf(bar.size.x * k), 4)), UIKit.BAR_RED)
	var g := garden(); meter.draw_string(f, Vector2(88, 9), "Garden", HORIZONTAL_ALIGNMENT_LEFT, -1, 11, UIKit.DIM); meter.draw_string(f, Vector2(88, 20), g[0], HORIZONTAL_ALIGNMENT_LEFT, 52, 12, g[1])
	meter.tooltip_text = "Garden beds on this layer: %d.\nRipe: %d. Empty: %d. Too dark to grow: %d." % [g[2], g[3], g[4], g[5]]
func garden() -> Array:
	## [in a word or two, its color, how many beds, ripe, empty, in the dark]
	var all: Array = Dig.st().beds.keys(); var ripe := 0; var bare := 0; var dark := 0
	for q in all:
		var o: Dictionary = Dig.st().beds[q]; var i := int(q)
		if String(o.k) == "": bare += 1
		elif DigBuild.grown(o) >= 1.0: ripe += 1
		elif not b.lit(Vector2i(i % Dig.W, i / Dig.W)): dark += 1
	var n := all.size(); var t := "No beds yet" if n == 0 else ("%d too dark" % dark if dark > 0 else ("%d empty" % bare if bare > 0 else ("%d ripe" % ripe if ripe > 0 else DB.n(n, "bed"))))
	return [t, UIKit.BAR_RED.lightened(0.35) if dark > 0 else (UIKit.BRASS_HI if bare > 0 or ripe > 0 else UIKit.CREAM), n, ripe, bare, dark]

# ------------------------------------------------------------------ something you built, picked out
func pick_out() -> void:
	## The bar over what you clicked: what can be done with it.
	UIKit.clear(sel_bar); sel_bar.visible = not b.sel.is_empty()
	if b.sel.is_empty(): return
	var row := UIKit.hbox(2); sel_bar.add_child(row); var nm := UIKit.label(String(b.sel.name), "LightStrong"); nm.add_theme_font_size_override("font_size", 13); nm.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(nm); row.add_child(UIKit.spacer(4))
	var add := func(text: String, cb: Callable, tip: String) -> void: var bt := UIKit.button(text, cb, "Small"); bt.name = "Do_" + text.replace(" ", "_"); bt.tooltip_text = tip; bt.add_theme_font_size_override("font_size", 12); bt.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(bt)
	if not String(b.sel.kind) in ["floor", "rail"]: add.call("Move", func(): b.carry_it(b.sel), "Move it somewhere else. You can also drag it.")
	if String(b.sel.id) == "digger": add.call("Turn", func(): b.turn_it(), "Turn it (R). It digs straight on, the way it faces.")
	if String(b.sel.kind) == "machine": add.call("Pick up", func(): b.take_down(b.sel); b.deselect(), "It goes into your bag. Set it down again anywhere, for free (Delete)")
	else: add.call("Take down", func(): b.take_down(b.sel); b.deselect(), "You get its materials back (Delete, or a right-click)")
	sel_bar.reset_size(); _place_sel()
func _place_sel() -> void:
	if not sel_bar.visible: return
	var r := b.box_of(b.sel); var ct := get_viewport().get_canvas_transform(); var a: Vector2 = ct * r.position; var c: Vector2 = ct * r.end; var sz := sel_bar.size; var y := a.y - sz.y - 4.0
	if y < BuildList.TOP_H + 4.0: y = c.y + 4.0
	sel_bar.position = Vector2(clampf((a.x + c.x) / 2.0 - sz.x / 2.0, side_w() + 4.0, 636.0 - sz.x), clampf(y, BuildList.TOP_H + 4.0, 338.0 - sz.y)).round()

func _process(dt: float) -> void:
	if not is_instance_valid(b) or b.w.cam == null: return
	slide = move_toward(slide, side_w() / 2.0, dt * 700.0); b.w.aside = Vector2(-slide, 0.0); _place_sel(); meter.queue_redraw(); say_hint(words())
func words() -> String:
	if not b.carry.is_empty(): return "Click where it goes.%s  Right-click to leave it where it was." % ("  R turns it." if String(b.carry.id) == "digger" else "")
	if b.hand != "":
		if b.hand.begins_with("seed_"): return "Click a garden bed to plant them.  Right-click to stop."
		return "Click where it goes%s.%s  Right-click to stop." % [", or hold to keep placing" if DigBuild.FLOORS.has(b.hand) or b.hand in ["rail", "earth"] else "", "  R turns it." if b.hand == "digger" else ""]
	if not b.sel.is_empty(): return "Drag it to move it.%s  Delete %s." % ["  R turns it." if String(b.sel.id) == "digger" else "", "picks it up" if String(b.sel.kind) == "machine" else "takes it down"]
	return "Click something in the list to place it, or something you built to change it."
func say_hint(t: String) -> void:
	if said == [t, side_w()]: return
	said = [t, side_w()]; hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; hint.text = t; hint_bg.reset_size(); var i := t.find(".  ")
	if hint_bg.size.x > 640.0 - side_w() - 8.0 and i >= 0: hint.text = t.left(i + 1) + "\n" + t.substr(i + 1).strip_edges(); hint_bg.reset_size()
	hint_bg.position = Vector2(roundf((side_w() + 640.0) / 2.0 - hint_bg.size.x / 2.0), 357.0 - hint_bg.size.y)
