class_name StoryCard
extends ColorRect
## A plain dark page with one paragraph of story on it. Click or press a key to turn the page.

var hud
var lines: Array
var done: Callable
var i := 0
var text: Label
var shown := 0.0

func _init(h, l: Array, d: Callable, heading := "") -> void:
	hud = h; lines = l; done = d
	color = Color("120d18"); set_anchors_preset(Control.PRESET_FULL_RECT); process_mode = Node.PROCESS_MODE_ALWAYS; mouse_filter = Control.MOUSE_FILTER_STOP
	var v := UIKit.vbox(10); v.set_anchors_preset(Control.PRESET_FULL_RECT); v.alignment = BoxContainer.ALIGNMENT_CENTER; add_child(v)
	if heading != "":
		var hd := UIKit.label(heading, "TitleLight"); hd.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; v.add_child(hd)
	text = UIKit.label("", "Light", true); text.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; text.custom_minimum_size = Vector2(380, 70); text.size_flags_horizontal = Control.SIZE_SHRINK_CENTER; v.add_child(text)
	var more := UIKit.label("Click to continue", "Soft"); more.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; v.add_child(more)
	text.text = lines[0]; text.visible_characters = 0

func _process(dt: float) -> void:
	shown += dt * 55.0; text.visible_characters = int(shown)

func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.pressed: advance()

func _unhandled_key_input(e: InputEvent) -> void:
	if e.pressed and not e.echo: advance(); get_viewport().set_input_as_handled()

func _input(e: InputEvent) -> void:
	if e is InputEventJoypadButton and e.pressed: advance(); get_viewport().set_input_as_handled()      # (a controller could not turn the page)

func advance() -> void:
	if shown < text.text.length(): shown = 9999.0; return
	i += 1; Sfx.play("ui_click")
	if i >= lines.size():
		get_tree().paused = false; queue_free(); done.call(); return
	text.text = lines[i]; shown = 0.0; text.visible_characters = 0
