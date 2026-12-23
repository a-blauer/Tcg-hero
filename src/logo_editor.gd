class_name LogoEditor
extends HBoxContainer
## Where the shop's mark is drawn: a 16 x 16 grid, a few colours, and the card's back beside it as it will print.
## Click or drag to draw. Nothing here can be got wrong: every stroke can be undone, and there are marks to start from.

signal edited
const CELL := 10
var logo := {}
var colour := 3
var tool := "draw"              # draw, erase or fill
var mirror := false
var undo := []
var canvas: Control
var preview: Control
var ink_row: HBoxContainer
var tool_btns := {}
var pal_btns := []
var back_btns := []
var mirror_btn: Button
var undo_btn: Button
var down := false

func _init(start: Dictionary) -> void:
	logo = {"px": (start.px as Array).duplicate(), "back": int(start.get("back", 0))}; add_theme_constant_override("separation", 8)
	var left := UIKit.vbox(3); add_child(left)
	canvas = Control.new(); canvas.custom_minimum_size = Vector2(Logo.N * CELL + 2, Logo.N * CELL + 2); canvas.mouse_default_cursor_shape = Control.CURSOR_CROSS; canvas.draw.connect(_draw_canvas); canvas.gui_input.connect(_canvas_input); left.add_child(canvas)
	var tools := UIKit.hbox(2); left.add_child(tools)
	for t in [["draw", "Draw"], ["erase", "Erase"], ["fill", "Fill"]]:
		var b := UIKit.button(String(t[1]), func(): tool = String(t[0]); _sync(), "Pill"); b.toggle_mode = true; tool_btns[t[0]] = b; tools.add_child(b)
	var tools2 := UIKit.hbox(2); left.add_child(tools2)
	mirror_btn = UIKit.button("Mirror", func(): mirror = not mirror; _sync(), "Pill"); mirror_btn.toggle_mode = true; mirror_btn.tooltip_text = "Mirror: draw one side, get both."; tools2.add_child(mirror_btn)
	undo_btn = UIKit.button("Undo", func(): _undo(), "Small"); tools2.add_child(undo_btn)
	tools2.add_child(UIKit.button("Clear", func(): _keep(); (logo.px as Array).fill(0); _changed(), "Small"))
	var mid := UIKit.vbox(3); mid.custom_minimum_size.x = 150; add_child(mid)
	mid.add_child(UIKit.section("Color")); var pg := GridContainer.new(); pg.columns = 6; pg.add_theme_constant_override("h_separation", 2); pg.add_theme_constant_override("v_separation", 2); mid.add_child(pg)
	for i in range(1, Logo.PAL.size()):
		var sw := _swatch(Logo.PAL[i], String(Logo.PAL_NAME[i]), func(): _pick(i)); pal_btns.append(sw); pg.add_child(sw)
	mid.add_child(UIKit.section("Card back")); var bg := GridContainer.new(); bg.columns = 8; bg.add_theme_constant_override("h_separation", 2); mid.add_child(bg)
	for i in Logo.BACKS.size():
		var sw2 := _swatch(Logo.BACKS[i][0], String(Logo.BACK_NAME[i]), func(): logo.back = i; _changed()); sw2.custom_minimum_size = Vector2(16, 16); back_btns.append(sw2); bg.add_child(sw2)
	mid.add_child(UIKit.section("Start from")); var sg := GridContainer.new(); sg.columns = 4; sg.add_theme_constant_override("h_separation", 2); sg.add_theme_constant_override("v_separation", 2); mid.add_child(sg)
	for nm in Logo.STAMP_ORDER:
		var sb := Button.new(); sb.theme_type_variation = "Slot"; sb.custom_minimum_size = Vector2(34, 34); sb.focus_mode = Control.FOCUS_NONE; sb.tooltip_text = String(nm); sb.pressed.connect(func(): _keep(); logo.px = Logo.stamp(String(nm)); _changed())
		var dk := ColorRect.new(); dk.color = Color("231a31")      # 0.92.1: palette steps (obsidian 1); dk.position = Vector2(2, 2); dk.size = Vector2(30, 30); dk.mouse_filter = Control.MOUSE_FILTER_IGNORE; sb.add_child(dk)      # on the dark of a card back, so a pale mark shows
		var tr := TextureRect.new(); tr.texture = Logo.texture({"px": Logo.stamp(String(nm))}); tr.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST; tr.stretch_mode = TextureRect.STRETCH_SCALE; tr.position = Vector2(1, 1); tr.size = Vector2(32, 32); tr.mouse_filter = Control.MOUSE_FILTER_IGNORE; sb.add_child(tr); sg.add_child(sb)
	var right := UIKit.vbox(3); add_child(right)
	preview = Control.new(); preview.custom_minimum_size = Vector2(104, 160); preview.draw.connect(func(): Logo.draw_back(preview, Rect2(0, 0, 104, 160), logo); preview.draw_rect(Rect2(0, 0, 104, 160), UIKit.INK, false, 1.0)); right.add_child(preview)
	right.add_child(UIKit.label("Printed on the back of every card for free.", "Soft", true)); ink_row = UIKit.hbox(4); ink_row.visible = false; right.add_child(ink_row)
	_sync(); _show_ink()

func _pick(i: int) -> void:
	colour = i
	if tool == "erase": tool = "draw"
	_sync()

func _swatch(c: Color, name_: String, cb: Callable) -> Button:
	var b := Button.new(); b.theme_type_variation = "Slot"; b.toggle_mode = true; b.custom_minimum_size = Vector2(22, 18); b.focus_mode = Control.FOCUS_NONE; b.tooltip_text = name_; b.pressed.connect(cb)
	var r := ColorRect.new(); r.color = c; r.position = Vector2(3, 3); r.mouse_filter = Control.MOUSE_FILTER_IGNORE; b.add_child(r)
	b.resized.connect(func(): r.size = b.size - Vector2(6, 6)); return b

func _sync() -> void:
	for k in tool_btns: tool_btns[k].set_pressed_no_signal(k == tool)
	for i in pal_btns.size(): pal_btns[i].set_pressed_no_signal(i + 1 == colour and tool != "erase")
	for i in back_btns.size(): back_btns[i].set_pressed_no_signal(i == int(logo.back))
	mirror_btn.set_pressed_no_signal(mirror); undo_btn.disabled = undo.is_empty()

func _show_ink() -> void:
	UIKit.clear(ink_row); var c := {}
	if c.is_empty(): return
	ink_row.add_child(UIKit.label("takes", "Soft"))
	for k in c: ink_row.add_child(UIKit.icon_label(String(k), "%d" % int(c[k])))

func _keep() -> void:
	undo.append((logo.px as Array).duplicate())
	if undo.size() > 40: undo.pop_front()
func _undo() -> void:
	if undo.is_empty(): return
	logo.px = undo.pop_back(); _changed()
func _changed() -> void:
	canvas.queue_redraw(); preview.queue_redraw(); _sync(); _show_ink(); edited.emit()

func cell_at(p: Vector2) -> Vector2i: return Vector2i(int(floor((p.x - 1.0) / CELL)), int(floor((p.y - 1.0) / CELL)))
func paint(c: Vector2i) -> void:
	## One touch of the tool on one cell (and on its twin, with the mirror on).
	if c.x < 0 or c.y < 0 or c.x >= Logo.N or c.y >= Logo.N: return
	var v := 0 if tool == "erase" else colour
	if tool == "fill": _flood(c, v)
	else:
		logo.px[c.y * Logo.N + c.x] = v
		if mirror: logo.px[c.y * Logo.N + (Logo.N - 1 - c.x)] = v
	_changed()
func _flood(c: Vector2i, v: int) -> void:
	var from := int(logo.px[c.y * Logo.N + c.x])
	if from == v: return
	var todo := [c]
	while not todo.is_empty():
		var q: Vector2i = todo.pop_back()
		if q.x < 0 or q.y < 0 or q.x >= Logo.N or q.y >= Logo.N or int(logo.px[q.y * Logo.N + q.x]) != from: continue
		logo.px[q.y * Logo.N + q.x] = v
		for d in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]: todo.append(q + d)

func _canvas_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT:
		down = e.pressed
		if e.pressed: _keep(); paint(cell_at(e.position))
	elif e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_RIGHT and e.pressed:      # right click picks up the colour under it
		var c := cell_at(e.position)
		if c.x >= 0 and c.y >= 0 and c.x < Logo.N and c.y < Logo.N and int(logo.px[c.y * Logo.N + c.x]) > 0: colour = int(logo.px[c.y * Logo.N + c.x]); tool = "draw"; _sync()
	elif e is InputEventMouseMotion and down and tool != "fill": paint(cell_at(e.position))

func _draw_canvas() -> void:
	var bk: Array = Logo.BACKS[int(logo.back)]; var side := Logo.N * CELL
	canvas.draw_rect(Rect2(0, 0, side + 2, side + 2), UIKit.INK)      # 0.92.1: the kit's ink frame; canvas.draw_rect(Rect2(1, 1, side, side), bk[0].darkened(0.25))
	for i in Logo.N * Logo.N:
		var v := int(logo.px[i])
		if v > 0: canvas.draw_rect(Rect2(1 + (i % Logo.N) * CELL, 1 + (i / Logo.N) * CELL, CELL, CELL), Logo.PAL[v])
	for k in range(1, Logo.N):
		var col := Color(1, 1, 1, 0.16 if k == Logo.N / 2 else 0.06)
		canvas.draw_rect(Rect2(1 + k * CELL, 1, 1, side), col); canvas.draw_rect(Rect2(1, 1 + k * CELL, side, 1), col)
