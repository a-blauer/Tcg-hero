class_name ToolPrize
extends Control
## 1.24.0: a travel tool you have just won, laid over the card table: the tool itself in front of the place it gets you past, whom you beat and what they say, and the
## way that is open now. It stays until you put it away; the card every win brings (PrizeCard) comes after it.
signal closed
const VIEW := Rect2(134, 54, 372, 92)
var z := ""; var t := 0.0; var b: Button; var says: Bust.Says; var opens: Label; var title: Label; var face: Bust
func _init(zone: String) -> void:
	z = zone; mouse_filter = Control.MOUSE_FILTER_STOP; set_anchors_preset(Control.PRESET_FULL_RECT); theme = DB.theme; size = Vector2(640, 360)
func _ready() -> void:
	title = _line("You won the %s!" % Travel.name_of(z), "Title", 24, Rect2(70, 14, 500, 28), 6); title.add_theme_color_override("font_color", Color("ffe08a"))
	opens = _line(("The lift goes down to %s now." if DigLift.why_not(DB.ZONE_ORDER.find(z)).is_empty() else "You will need " + ("these" if Travel.plural(z) else "it") + " in %s.") % String(DB.BIOME[z].name), "LightStrong", 20, Rect2(120, 206, 400, 24), 5)
	_line(("Everyone here has %s now. " % ("them" if Travel.plural(z) else "it") if Net.on else "") + ("Take the lift in your basement." if DigLift.why_not(DB.ZONE_ORDER.find(z)).is_empty() else "Beat %s, and the lift will take you there." % String(BossBook.ALL[DigLift.lord_of(DB.ZONE_ORDER.find(z) - 1)].name).replace("The ", "the ")), "Light", 16, Rect2(120, 228, 400, 20), 4)
	face = Bust.new().setup(ToolDuel.actor(z), -1.0, Vector2(168, 150)); face.position = Vector2(10, 210); add_child(face)                    # 1.25.0: they stand there themselves
	says = Bust.Says.new().setup(String(ToolDuel.foe(z).won), 270.0, 3, "left"); says.position = Vector2(180, 262); add_child(says)
	b = UIKit.button("Take it" if not Travel.plural(z) else "Take them", _shut, "GoldButton"); b.custom_minimum_size = Vector2(120, 24); add_child(b); b.reset_size(); b.position = Vector2(320 - b.size.x / 2.0, 314); Sfx.play("level_up", 0.8)
func _line(s: String, look: String, fs: int, r: Rect2, edge: int) -> Label:
	var l := UIKit.label(s, look); l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; l.position = r.position; l.size = r.size; l.add_theme_font_size_override("font_size", fs); l.add_theme_constant_override("outline_size", edge); l.add_theme_color_override("font_outline_color", UIKit.NIGHT); add_child(l); return l
func _process(dt: float) -> void: t += dt; queue_redraw()
func _shut() -> void:
	if t < 0.6: return
	Sfx.play("reward", 0.6); closed.emit(); queue_free()
func _draw() -> void:
	draw_rect(Rect2(0, 0, 640, 360), Color(0.04, 0.03, 0.06, 0.95 * clampf(t * 4.0, 0.0, 1.0))); var g := clampf((t - 0.15) / 0.5, 0.0, 1.0); var m := Vector2(320, 122)
	for i in 14:                                                         # slow gold rays behind it, as behind a won card
		var a := i * TAU / 14.0 + t * 0.12; draw_colored_polygon(PackedVector2Array([m, m + Vector2.from_angle(a) * 300.0, m + Vector2.from_angle(a + 0.13) * 300.0]), Color(1.0, 0.85, 0.5, 0.10 * g))
	var fr := VIEW.grow(5); draw_rect(fr.grow(1), UIKit.NIGHT); draw_rect(fr, UIKit.BRASS_LO); draw_rect(fr.grow(-1), UIKit.BRASS_HI); draw_rect(fr.grow(-3), UIKit.BRASS_LO); draw_rect(fr.grow(-4), UIKit.NIGHT)
	draw_texture_rect_region(DB.t("ui/cut"), VIEW, CutView.strip(z, 92), Color(0.86, 0.86, 0.92))
	var k := clampf((t - 0.1) / 0.35, 0.0, 1.0); var pop := 1.0 + 0.25 * sin(k * PI) if k < 1.0 else 1.0; var sz := roundf(96.0 * minf(k * 1.6, 1.0) * pop / 2.0) * 2.0; var up := roundf(2.0 * sin(t * 2.0)) if k >= 1.0 else 0.0
	var c := Vector2(320, 148 + up); draw_texture_rect(Travel.icon(z, 48), Rect2(c - Vector2(sz, sz) / 2.0 + Vector2(3, 4), Vector2(sz, sz)), false, Color(0, 0, 0, 0.45 * k)); draw_texture_rect(Travel.icon(z, 48), Rect2(c - Vector2(sz, sz) / 2.0, Vector2(sz, sz)), false)
	for i in 12:                                                         # a few glints, each in its own time
		var u := fmod(t * 0.45 + i * 0.37, 1.0); var q := m + Vector2(cos(i * 2.4) * (70.0 + 13.0 * (i % 5)), sin(i * 2.4) * 44.0 + 14.0 - u * 12.0); var al := sin(u * PI) * g; var col := Color(1.0, 0.93, 0.7, al)
		draw_rect(Rect2(q.round() - Vector2(1, 0), Vector2(3, 1)), col); draw_rect(Rect2(q.round() - Vector2(0, 1), Vector2(1, 3)), col)
