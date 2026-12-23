class_name PrizeCard
extends Control
## 1.10.1: a card you have won, laid over the table at its full size so you can read it: it turns over from its back, and stays until you
## put it away. Its tags say what they mean when pointed at, as they do everywhere. Several are shown one after another.
signal closed
var cards := []; var at := 0; var t := 0.0; var view: CardView; var b: Button; var note: Label; var title: Label

func _init(won: Array, heading := "You won a card!") -> void:
	cards = won; mouse_filter = Control.MOUSE_FILTER_STOP; set_anchors_preset(Control.PRESET_FULL_RECT); theme = DB.theme; size = Vector2(640, 360); set_meta("heading", heading)
func _ready() -> void:
	title = UIKit.label("", "Title"); title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; title.position = Vector2(120, 14); title.size = Vector2(400, 26); title.add_theme_font_size_override("font_size", 24); title.add_theme_color_override("font_color", Color("ffe08a"))
	title.add_theme_constant_override("outline_size", 6); title.add_theme_color_override("font_outline_color", UIKit.NIGHT); add_child(title)
	note = UIKit.label("", "Light"); note.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; note.position = Vector2(120, 286); note.size = Vector2(400, 18); note.add_theme_constant_override("outline_size", 4); note.add_theme_color_override("font_outline_color", UIKit.NIGHT); add_child(note)
	b = UIKit.button("", _next, "GoldButton"); b.custom_minimum_size = Vector2(120, 24); add_child(b); _show()
func _show() -> void:
	if view != null: view.queue_free()
	var c: Dictionary = cards[at]; t = 0.0; view = CardView.new(); view.face_down = true; add_child(view); view.show_card(c); view.position = Vector2(252, 46); view.pivot_offset = Vector2(68, 113); view.scale = Vector2(0.9, 0.9); view.modulate.a = 0.0
	var own: int = G.spell_count(String(c.spell)) if c.has("spell") else G.state.cards.filter(func(q): return String(q.get("sp", "")) == String(c.get("sp", "-"))).size()
	title.text = String(get_meta("heading")); note.text = "%s  ·  %s" % [String(DB.RARITY[Ring.rarity_of(String(c.spell)) if c.has("spell") else clampi(int(c.v), 0, 4)]), "Your first one" if own <= 1 else "You now own %d" % own]
	b.text = "Next card  (%d of %d)" % [at + 1, cards.size()] if at + 1 < cards.size() else "Add to my cards"; b.reset_size(); b.position = Vector2(320 - b.size.x / 2.0, 312); Sfx.play("card", 0.7)
func _process(dt: float) -> void:
	t += dt
	if view == null: return
	var k := clampf((t - 0.25) / 0.45, 0.0, 1.0); view.modulate.a = clampf(t * 5.0, 0.0, 1.0)
	if k >= 0.5 and view.face_down: view.face_down = false; Sfx.play("reward", 0.8)
	note.visible = not view.face_down                                   # (its rarity is not given away while it lies face down)
	view.scale = Vector2(maxf(0.02, absf(cos(k * PI))), 1.0) * lerpf(0.9, 1.0, clampf(t / 0.7, 0.0, 1.0)) if k < 1.0 else Vector2.ONE; queue_redraw()
func _next() -> void:
	if t < 0.7: t = 0.7; return
	at += 1
	if at < cards.size(): _show()
	else: Sfx.play("ui_close", 0.7); closed.emit(); queue_free()
func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT: accept_event(); t = maxf(t, 0.7)      # a click hurries the turning over; only the button puts it away
func _draw() -> void:
	draw_rect(Rect2(0, 0, 640, 360), Color(0.04, 0.03, 0.06, 0.78 * clampf(t * 4.0, 0.0, 1.0) if at == 0 else 0.78))
	var col: Color = DB.RARITY_COL[Ring.rarity_of(String(cards[mini(at, cards.size() - 1)].spell)) if cards[mini(at, cards.size() - 1)].has("spell") else clampi(int(cards[mini(at, cards.size() - 1)].v), 0, 4)]; var m := Vector2(320, 159); var g := clampf((t - 0.45) * 2.5, 0.0, 1.0)
	for i in 14:                                                         # slow rays behind it in its rarity's color
		var a := i * TAU / 14.0 + t * 0.12; var d := Vector2.from_angle(a); var s := Vector2.from_angle(a + 0.13)
		draw_colored_polygon(PackedVector2Array([m, m + d * 210.0, m + s * 210.0]), Color(col.lightened(0.3), 0.09 * g))
