class_name PackReveal
extends Control
## Creating cards. Each sealed essence is imbued into a blank card: the blanks lie in a row with an essence hanging over
## each, and one at a time the essence sinks into its card and the creature it was comes up on the face. Nothing is
## "opened": a card is made. The least valuable goes first, so the best comes last.
## 0.92.0: every card is shown at its own size (136 x 226), never shrunk, side by side. 0.92.1: five do not fit on the screen, so they no
## longer overlap (that hid a card's right edge, its health and value): the row slides instead, to keep the card being made, or the one under
## the pointer, whole on screen. The blank is the drawn blank card (assets/ui/cards.png).
var hud
var cards := []            # already made and already yours; this only shows them being made
var biome := ""
var strength := 1
var back_to = null         # the building whose window opened this, so closing returns there
var stage := "ready"       # ready -> imbue -> done
var t := 0.0
var st := 0.0              # time in this stage
var views := []            # one CardView per card, hidden until its card has taken
var made := 0              # how many cards have taken so far
var cur := -1              # the card being imbued right now, or -1 between cards
var ct := 0.0              # time into the current card
var gap := 0.0             # time since the last card took
var hit := false
var parts := []            # [pos, vel, life, colour, size]
var flash := 0.0
var shake := 0.0
var done_btn: Button
var over: Control
const CW := 136.0
const CH := 226.0
const WIND := 0.24         # the essence gathers itself
const DROP := 0.16         # and sinks into the card
const TAKE := 0.30         # the card takes

func _init(h, cs: Array, b: String, g: int, back = null) -> void:
	hud = h; cards = cs; biome = b; strength = g; back_to = back
	custom_minimum_size = Vector2(640, 360); size = Vector2(640, 360); mouse_filter = Control.MOUSE_FILTER_STOP; focus_mode = Control.FOCUS_ALL

func refresh() -> void: pass
func rebuild() -> void: pass

func _step() -> float: return 146.0
var slide := 0.0           # 0.92.1: how far the row has slid left (whole pixels when drawn), when it is wider than the screen
func _row_w() -> float: return (cards.size() - 1) * _step() + CW
func _slot(i: int) -> Vector2:
	var x0 := 320.0 - _row_w() / 2.0 if _row_w() <= 620.0 else 10.0 - slide
	return Vector2(roundf(x0 + i * _step()), 77.0)
func _slide_to(dt: float, mp: Vector2) -> void:
	## Keep the card that matters whole on screen: the one under the pointer, else the one being made, else the last made.
	if _row_w() <= 620.0: slide = 0.0; return
	var most := _row_w() - 620.0; var want := slide; var k := -1
	if mp.y >= 77.0 and mp.y <= 77.0 + CH:
		if mp.x > 560.0: want = most                                   # the pointer near an edge: show that end
		elif mp.x < 80.0: want = 0.0
	if want == slide:
		k = cur if cur >= 0 else (made - 1 if stage == "imbue" else -1)
		if k >= 0:
			var x := 10.0 + k * _step()
			want = clampf(slide, x + CW - 630.0, x - 10.0)
	want = clampf(want, 0.0, most)
	slide = want if absf(want - slide) < 1.0 else lerpf(slide, want, 1.0 - exp(-dt * 8.0))
func _orb_home(i: int) -> Vector2: return _slot(i) + Vector2(CW / 2.0, -15.0 + roundf(sin(t * 2.4 + i * 0.9) * 2.0))
var lift := []             # 0.92.0: how far each card still sits below its place as it takes (whole pixels)
var front := -1            # the card under the pointer, drawn on top

func _ready() -> void:
	for i in cards.size():
		var v := CardView.new(); v.show_card(cards[i]); v.position = _slot(i); v.visible = false; add_child(v); views.append(v); lift.append(0.0)
	over = Control.new(); over.mouse_filter = Control.MOUSE_FILTER_IGNORE; over.size = size; over.draw.connect(_draw_over); over.z_index = 3; add_child(over)      # sparks and the flash go over the cards
	done_btn = UIKit.button("Continue", func(): _finish(), "GoldButton"); done_btn.tooltip_text = "Proofs: print them at the Card Press, then cut them."; done_btn.position = Vector2(320 - 40, 326); done_btn.visible = false; add_child(done_btn)
	Sfx.play("ui_open", 0.7); grab_focus()

func _finish() -> void:
	hud.close_window()
	if back_to != null and G.state.buildings.has(back_to): hud.open_building(back_to)

func _advance() -> void:
	match stage:
		"ready":
			if st > 0.25: _go("imbue"); _start_next()
		"imbue":
			if cur < 0: gap = 99.0                    # between cards: do not make them wait
		"done": _finish()

func _go(s: String) -> void:
	stage = s; st = 0.0
	if s == "done":
		done_btn.visible = true
		var best := 0
		for c in cards: best = max(best, int(c.v))
		if best >= 3: Sfx.play("win", 0.8)

func _start_next() -> void:
	if made >= views.size(): _go("done"); return
	cur = made; ct = 0.0; hit = false; Sfx.play("paper", 0.7, 0.1)

func _take(i: int) -> void:
	## The moment the essence is in the card: the face comes up.
	var v: CardView = views[i]; var c: Dictionary = cards[i]; var rar := int(c.v); var col: Color = DB.RARITY_COL[rar].lightened(0.25)
	v.visible = true; lift[i] = 7.0; v.modulate = Color(2.2, 2.2, 2.2, 1.0)
	var tw := v.create_tween(); tw.tween_property(v, "modulate", Color.WHITE, 0.3)
	var mid: Vector2 = _slot(i) + Vector2(CW, CH) / 2.0; var ecol: Color = DB.ESSENCE_COL[strength]
	for n in (10 + rar * 14):
		var a := -PI / 2.0 + randf_range(-1.9, 1.9)      # thrown up and outward, away from where the essence came down
		parts.append([mid + Vector2(randf_range(-26, 26), randf_range(-40, 30)), Vector2.RIGHT.rotated(a) * randf_range(50, 130 + rar * 45), randf_range(0.35, 0.8 + rar * 0.15), (col if n % 2 == 0 else ecol).lerp(Color.WHITE, randf() * 0.5), float(randi_range(1, 2 + mini(rar, 2)))])
	shake = 1.5 + rar * 1.5; flash = 0.12 + 0.14 * rar
	Sfx.play("thud", 0.6)
	if rar >= 2: Sfx.play("summon", 0.8, 0.0)
	elif rar == 1: Sfx.play("reward", 0.5, 0.0)
	else: Sfx.play("pickup", 0.6, 0.1)

func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT: _advance(); accept_event()

func _unhandled_key_input(e: InputEvent) -> void:
	if e.is_action_pressed("dash") or e.is_action_pressed("interact"): _advance(); get_viewport().set_input_as_handled()

func _process(dt: float) -> void:
	t += dt; st += dt; flash = max(0.0, flash - dt * 2.4); shake = max(0.0, shake - dt * 16.0)
	for p in parts.duplicate():
		p[2] -= dt; p[1].y += 300.0 * dt; p[0] += p[1] * dt
		if p[2] <= 0.0: parts.erase(p)
	if stage == "imbue":
		if cur >= 0:
			ct += dt
			if ct > WIND and not hit and randf() < 0.7:      # it trails light on the way down
				var col: Color = DB.ESSENCE_COL[strength]; parts.append([_orb_pos(cur) + Vector2(randf_range(-4, 4), randf_range(-6, 0)), Vector2(randf_range(-20, 20), randf_range(-60, -20)), randf_range(0.2, 0.4), col.lerp(Color.WHITE, 0.4), 2.0])
			if not hit and ct >= WIND + DROP: hit = true; _take(cur)
			if ct >= WIND + DROP + TAKE: made += 1; cur = -1; gap = 0.0
		else:
			gap += dt
			var wait := 0.3 if made < views.size() - 1 else 0.85      # the last one is the best: hold it a moment longer
			if made >= views.size():
				if gap > 0.5: _go("done")
			elif gap > wait: _start_next()
	position = Vector2(randf_range(-shake, shake), randf_range(-shake, shake)).round() if shake > 0.1 else Vector2.ZERO
	var mp := get_local_mouse_position(); front = -1; _slide_to(dt, mp)
	for i in range(views.size() - 1, -1, -1):                       # the card under the pointer comes to the front
		if views[i].visible and Rect2(_slot(i), Vector2(CW, CH)).has_point(mp): front = i; break
	for i in views.size():
		lift[i] = maxf(0.0, float(lift[i]) - dt * 40.0); views[i].position = _slot(i) + Vector2(0, roundf(float(lift[i]))); views[i].z_index = 2 if i == front else (1 if i == cur else 0)
	queue_redraw(); over.queue_redraw()

func _orb_pos(i: int) -> Vector2:
	var home := _orb_home(i)
	if i != cur: return home
	var mid: Vector2 = _slot(i) + Vector2(CW, CH) * Vector2(0.5, 0.33)
	if ct < WIND: return home + Vector2(0, -5.0 * sin(ct / WIND * PI * 0.5))                    # it lifts a little first
	var k := clampf((ct - WIND) / DROP, 0.0, 1.0); return (home + Vector2(0, -5)).lerp(mid, k * k)

func _orb(c: Vector2, r: float) -> void:
	var col: Color = DB.ESSENCE_COL[strength]
	draw_circle(c, r + 5.0, Color(col.r, col.g, col.b, 0.16)); draw_circle(c, r + 2.0, Color("1a1220")); draw_circle(c, r + 1.0, col.darkened(0.25)); draw_circle(c, r - 1.0, col)
	draw_colored_polygon(PackedVector2Array([c + Vector2(0, -r * 0.62), c + Vector2(r * 0.42, 0), c + Vector2(0, r * 0.62), c + Vector2(-r * 0.42, 0)]), Color(1, 1, 1, 0.85))

func _blank(p: Vector2, glow: float) -> void:
	## A blank card: the frame is printed, the picture and the words are not there yet (the drawn blank, at its own size).
	var col: Color = DB.ESSENCE_COL[strength]
	draw_rect(Rect2(p + Vector2(3, 4), Vector2(CW, CH)), Color(0.08, 0.06, 0.12, 0.45))
	draw_texture_rect_region(DB.t("ui/cards"), Rect2(p, Vector2(CW, CH)), Rect2(5 * CW, 0, CW, CH))
	if glow > 0.0:
		draw_rect(Rect2(p + Vector2(6, 24), Vector2(124, 100)), Color(col.r, col.g, col.b, glow * 0.45))
		var c := p + Vector2(68, 74); draw_circle(c, minf(glow * 70.0, 46.0), Color(1, 1, 1, glow * 0.35)); draw_circle(c, minf(glow * 40.0, 26.0), Color(1, 1, 1, glow * 0.3))

func _draw() -> void:
	var f: Font = DB.fonts["Jersey10-Regular"]; var col: Color = DB.ESSENCE_COL[strength]; var n := cards.size()
	draw_rect(Rect2(-8, -8, 656, 376), Color(0.06, 0.04, 0.09, 1.0))
	for i in 14:                                                     # slow rays behind everything, in the colour of the essence
		var a := t * 0.25 + i * TAU / 14.0
		draw_colored_polygon(PackedVector2Array([Vector2(320, 186), Vector2(320, 186) + Vector2.RIGHT.rotated(a) * 460.0, Vector2(320, 186) + Vector2.RIGHT.rotated(a + 0.11) * 460.0]), Color(col.r, col.g, col.b, 0.05))
	var where: String = DB.biome_info(biome).name if DB.BIOMES.has(biome) else "underground"
	for i in n:
		if i < made or (i == cur and hit): continue                  # that card has taken: its face is showing
		var glow := 0.0
		if i == cur: glow = clampf(ct / (WIND + DROP), 0.0, 1.0) * (0.5 + 0.5 * absf(sin(ct * 40.0)))
		_blank(_slot(i), glow)
		var grow := 1.0 + (0.35 * sin(clampf(ct / WIND, 0.0, 1.0) * PI) if i == cur else 0.0)
		var wob := Vector2(sin(t * 31.0 + i), cos(t * 27.0)) * 1.2 if (stage == "imbue" and cur < 0 and i == made and i == n - 1 and n > 1) else Vector2.ZERO      # the last one can hardly wait
		_orb(_orb_pos(i) + wob, 10.0 * grow)
	if stage == "ready":
		draw_string(f, Vector2(0, 26), ("%d blank sheets, and %d %s essence from %s" % [n, n, String(DB.ESSENCE[strength]).to_lower(), where]) if n > 1 else ("A blank sheet, and a %s essence from %s" % [String(DB.ESSENCE[strength]).to_lower(), where]), HORIZONTAL_ALIGNMENT_CENTER, 640, 16, Color("e8dcf0"))
		draw_string(f, Vector2(0, 346), "Click to imbue the sheet%s" % ("" if n == 1 else "s"), HORIZONTAL_ALIGNMENT_CENTER, 640, 16, Color(1, 1, 1, 0.6 + 0.4 * sin(t * 4.0)))
	else:
		var total := 0
		for i in made:
			var c: Dictionary = cards[i]; var p := _slot(i); total += G.card_value(c)
			draw_string(f, Vector2(p.x, p.y + CH + 14), "%s gold" % Coin.s(G.card_value(c)), HORIZONTAL_ALIGNMENT_CENTER, minf(CW, _step() - 4.0), 16, DB.RARITY_COL[int(c.v)].lightened(0.35))
		if stage == "done": draw_string(f, Vector2(0, 26), ("%d cards created, worth about %s gold" % [n, Coin.s(total)]) if n > 1 else ("1 card created, worth about %s gold" % Coin.s(total)), HORIZONTAL_ALIGNMENT_CENTER, 640, 16, Color("fff6d0"))
		elif made < n: draw_string(f, Vector2(0, 26), "Imbuing card %d of %d" % [mini(made + 1, n), n] if n > 1 else "Imbuing the card", HORIZONTAL_ALIGNMENT_CENTER, 640, 16, Color(1, 1, 1, 0.6))

func _draw_over() -> void:
	if cur >= 0 and hit:                                             # a ring runs out from where the essence went in
		var mid: Vector2 = _slot(cur) + Vector2(CW, CH) * Vector2(0.5, 0.33); var q := clampf((ct - WIND - DROP) / TAKE, 0.0, 1.0); var col: Color = DB.ESSENCE_COL[strength]
		over.draw_arc(mid, 8.0 + q * CW * 0.7, 0.0, TAU, 40, Color(col.r, col.g, col.b, (1.0 - q) * 0.9).lerp(Color(1, 1, 1, (1.0 - q) * 0.9), 0.5), 2.0)
	for p in parts: over.draw_rect(Rect2((p[0] - Vector2(p[4], p[4]) / 2.0).round(), Vector2(p[4], p[4])), Color(p[3].r, p[3].g, p[3].b, clampf(p[2] * 2.0, 0.0, 1.0)))
	if flash > 0.0: over.draw_rect(Rect2(-8, -8, 656, 376), Color(1, 1, 1, flash * 0.55))
