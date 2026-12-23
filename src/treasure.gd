class_name Treasure
extends Control
## 1.7.0: something worth a look: a piece of gear, essence better than Common, a card, a relic, a boss's plans. 1.10.0: small, and up at the top edge of the
## screen, out of the way of whatever you are fighting: it springs up there in a little light of its own, says what it is, then drops into your pack.
## Better things have more light and a longer look. The game does not stop for it, and it never takes a click.
const AT := Vector2(320, 26)
func _at() -> Vector2:
	## Under the boss's bar while there is one; a card is taller, so its middle is lower.
	var h = get_parent().get_parent() if get_parent() != null else null; var bar: bool = h is Hud and h.boss_box != null and h.boss_box.visible
	return AT + Vector2(0, (40.0 if bar else 0.0) + (20.0 if card != null else 0.0))
var queue: Array = []          # what is still to be shown: {tex or card, name, sub, col, tier}
var now := {}
var t := 0.0
var card: CardView = null
var seed_ := 0

func _init() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT); mouse_filter = Control.MOUSE_FILTER_IGNORE; visible = false; z_index = 6

func show_find(d: Dictionary) -> void:
	for q in queue:
		if String(q.name) == String(d.name): q["n"] = int(q.get("n", 1)) + 1; return
	if not now.is_empty() and String(now.name) == String(d.name) and t < 1.0: now["n"] = int(now.get("n", 1)) + 1; return
	queue.append(d)
	if queue.size() > 4 and queue.any(func(q): return int(q.tier) < 5):                                               # a boss's hoard: keep the best
		queue.sort_custom(func(a, b): return int(a.tier) > int(b.tier)); queue = queue.slice(0, 4)

func long() -> float: return (1.5 + 0.22 * int(now.get("tier", 1))) * (0.62 if not queue.is_empty() else 1.0)

func _process(dt: float) -> void:
	if now.is_empty():
		if queue.is_empty(): visible = false; return
		now = queue.pop_front(); t = 0.0; visible = true; seed_ = randi(); var tr := int(now.tier); Sfx.play("reward" if tr < 4 else "tame_ok", 0.55 + 0.08 * tr, 0.02)
		if now.has("card"): card = CardView.new(); add_child(card); card.show_card(now.card); card.pivot_offset = Vector2(68, 113); card.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	t += dt
	if t > long() + 0.32:
		now = {}
		if card != null: card.queue_free(); card = null
		queue_redraw(); return
	if card != null:
		var p := _place(); card.scale = Vector2(p[1], p[1]) * 0.36; card.position = (p[0] as Vector2) - Vector2(68, 113); card.modulate.a = p[2]
	queue_redraw()

func _place() -> Array:
	## Where it is, how large (1 is at rest), and how solid.
	var L := long(); var rest := _at()
	if t < 0.30:
		var k := t / 0.30; var e := 1.0 - pow(1.0 - k, 3.0); var over := sin(k * PI) * 0.3; return [(rest + Vector2(0, 44)).lerp(rest, e), lerpf(0.3, 1.0, e) + over, clampf(k * 3.0, 0.0, 1.0)]
	if t < L: return [rest + Vector2(0, roundf(sin((t - 0.3) * 3.0))), 1.0, 1.0]
	var q := clampf((t - L) / 0.32, 0.0, 1.0); return [rest + Vector2(0, 22.0 * q * q), lerpf(1.0, 0.4, q), 1.0 - q]

func _draw() -> void:
	if now.is_empty(): return
	var p := _place(); var at: Vector2 = (p[0] as Vector2).round(); var col: Color = now.col; var tier := int(now.tier); var L := long(); var a: float = clampf(t / 0.25, 0.0, 1.0) * clampf((L + 0.1 - t) / 0.25, 0.0, 1.0)
	if a > 0.0:
		var n := 8 + tier; var far := 20.0 + tier * 2.0 + (22.0 if card != null else 0.0)
		for r in [[far * 0.86, 0.12], [far * 0.6, 0.18]]: draw_circle(at, r[0], Color(col, float(r[1]) * a), true, -1.0, false)
		for i in n:                                                    # the wheel of light behind it
			var an := i * TAU / n + t * 0.55; var w := (0.12 if i % 2 == 0 else 0.07) * (8.0 / n + 0.5); var len := far * (1.0 if i % 2 == 0 else 0.78)
			draw_colored_polygon(PackedVector2Array([at, at + Vector2(cos(an - w), sin(an - w)) * len, at + Vector2(cos(an + w), sin(an + w)) * len]), Color(col.lightened(0.35), (0.42 if i % 2 == 0 else 0.26) * a))
	if t < 0.55:                                                       # the burst as it lands
		var k := t / 0.55
		for q in 3: FxDraw.ring(get_canvas_item(), at, 8.0 + k * (18.0 + q * 7.0), 8.0 + k * (18.0 + q * 7.0), 2 if q == 0 else 1, Color(col.lightened(0.5), (1.0 - k) * 0.9), 0.0, TAU)
	for i in 3 + tier * 2:                                             # sparks thrown off it, falling
		var s := hash([seed_, i]); var an := (s % 628) / 100.0; var sp := 18.0 + (s / 7) % 26; var born := 0.12 + ((s / 13) % 100) / 100.0 * (L * 0.6); var life := t - born
		if life < 0.0 or life > 0.8: continue
		var pt := (at + Vector2(cos(an), sin(an)) * (10.0 + sp * life) + Vector2(0, 30.0 * life * life)).round(); var sz := 2.0 if life < 0.4 else 1.0
		draw_rect(Rect2(pt, Vector2(sz, sz)), Color(col.lightened(0.6), a)); if life < 0.2: draw_rect(Rect2(pt + Vector2(-1, 0), Vector2(sz + 2, 1)), Color(1, 1, 1, a * 0.8)); draw_rect(Rect2(pt + Vector2(0, -1), Vector2(1, sz + 2)), Color(1, 1, 1, a * 0.8))
	if now.get("tex", null) != null:
		var tx: Texture2D = now.tex; var s: float = float(p[1]) * maxf(1.0, floorf(32.0 / maxf(8.0, tx.get_width()))); var sz := tx.get_size() * s; var r := Rect2((at - sz / 2.0).round(), sz); var tint: Color = now.get("tint", Color.WHITE)
		for o in [Vector2(-1, 0), Vector2(1, 0), Vector2(0, -1), Vector2(0, 2)]: draw_texture_rect(tx, Rect2(r.position + o, r.size), false, Color(0.06, 0.03, 0.08, 0.9 * float(p[2])))
		draw_texture_rect(tx, r, false, Color(tint, float(p[2])))
	if a > 0.0 and t > 0.16:
		var f: Font = DB.fonts["Jersey15-Regular"]; var f2: Font = DB.fonts["Jersey10-Regular"]; var y := _at().y + (56.0 if card != null else 31.0); var nm := String(now.name) + ("  x%d" % int(now.n) if int(now.get("n", 1)) > 1 else "")
		draw_string_outline(f, Vector2(120, y), nm, HORIZONTAL_ALIGNMENT_CENTER, 400, 16, 5, Color(0.08, 0.04, 0.06, a)); draw_string(f, Vector2(120, y), nm, HORIZONTAL_ALIGNMENT_CENTER, 400, 16, Color(col.lightened(0.55), a))
		if String(now.get("sub", "")) != "": draw_string_outline(f2, Vector2(120, y + 12), String(now.sub), HORIZONTAL_ALIGNMENT_CENTER, 400, 13, 6, Color(0.08, 0.04, 0.06, a)); draw_string(f2, Vector2(120, y + 12), String(now.sub), HORIZONTAL_ALIGNMENT_CENTER, 400, 13, Color(0.98, 0.95, 0.87, a))
