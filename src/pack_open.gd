class_name PackOpen
extends Control
## Opening a booster pack (Foil). The pack lies in front of you until you click it; its top is torn off, and its five cards come out face down, one at a time, the
## least rare first. You turn each one over yourself. The rarer the card, the longer it takes to turn, and the light round it gives its rarity away a moment before.
## The cards are yours from the moment it is torn open (Foil.open), so nothing is lost by leaving early; a pack that has not been torn stays yours too.
signal closed
const PW := 156.0; const PH := 250.0
const WIN := Rect2(18, 72, 120, 98)      # the window in the pack, where a creature shows
const CARD := Rect2(252, 33, 136, 226)
const ROW_Y := 302.0
const WAIT := [0.10, 0.18, 0.55, 0.85, 1.25]      # how long a card waits before it turns, by its rarity
var kind := 1; var stage := "pack"; var t := 0.0; var st := 0.0; var cards: Array = []; var at := -1; var view: CardView; var turned := false; var lead := ""; var heading := ""
var bits: Array = []; var title: Label; var note: Label; var worth: Label; var hint: Label; var keep: Button; var more: Button; var strip_at := Vector2.ZERO; var over_pack := false; var thumbs: Array = []; var cost := ""

static func over(parent: Control, k: int, head := "") -> PackOpen:
	## Laid over whatever is open (a window, or the card table).
	var p := PackOpen.new(); p.kind = k; p.heading = head; p.z_index = 60; var root: Control = parent.hud.root if parent.get("hud") != null else parent; root.add_child(p)
	if root != parent: parent.tree_exiting.connect(func(): if is_instance_valid(p) and not p.is_queued_for_deletion(): p.queue_free())      # (Esc closes both)
	return p
func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_STOP; theme = DB.theme; size = Vector2(640, 360); custom_minimum_size = size; focus_mode = Control.FOCUS_ALL
func _ready() -> void:
	title = _line("Title", 24, Rect2(60, 4, 520, 28), 6); title.add_theme_color_override("font_color", Color("fff0cc")); note = _line("LightStrong", 20, Rect2(120, 259, 400, 22), 5); worth = _line("Light", 16, Rect2(120, 279, 400, 18), 4); hint = _line("Light", 16, Rect2(60, 320, 180, 20), 4)
	keep = UIKit.button("Keep the cards", _shut, "GoldButton"); keep.custom_minimum_size = Vector2(110, 24); add_child(keep); keep.visible = false
	more = UIKit.button("", _again, "Primary"); more.custom_minimum_size = Vector2(110, 24); add_child(more); more.visible = false
	_new_pack(); Sfx.play("ui_open", 0.7); grab_focus()
func _line(look: String, fs: int, r: Rect2, edge: int) -> Label:
	var l := UIKit.label("", look); l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; l.position = r.position; l.size = r.size; l.add_theme_font_size_override("font_size", fs); l.add_theme_constant_override("outline_size", edge); l.add_theme_color_override("font_outline_color", UIKit.NIGHT); l.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_child(l); return l
func _new_pack() -> void:
	stage = "pack"; st = 0.0; cards = []; at = -1; bits.clear(); strip_at = Vector2.ZERO; keep.visible = false; more.visible = false; note.text = ""; worth.text = ""
	for q in thumbs: q.queue_free()
	thumbs.clear()
	if view != null: view.queue_free(); view = null
	var zs: Array = [Foil.NEAR, Foil.MID, Foil.FAR][kind - 1]; var ids: Array = (DB.by_biome[zs[randi() % zs.size()]] as Array).filter(func(sp): return int(DB.species[sp].tier) >= 2); lead = String(ids[randi() % ids.size()])
	title.text = heading if heading != "" else Foil.name_of(kind); hint.text = "Click the pack to tear it open"; hint.position = Vector2(120, 324); hint.size.x = 400

func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseMotion: over_pack = stage == "pack" and _pack_at().grow(4).has_point(e.position)
	elif e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT: accept_event(); press(e.position)
	elif e.is_action_pressed("ui_accept") or e.is_action_pressed("interact"): accept_event(); press()
func press(p := Vector2.INF) -> void:
	match stage:
		"pack":
			if p == Vector2.INF or _pack_at().grow(10).has_point(p): tear()
		"tear", "out": st = maxf(st, 0.45)
		"card":
			if not turned: st = maxf(st, 0.2 + float(WAIT[_v(at)]))      # (a click hurries a card that is about to turn)
			elif st > _turn_end() + 0.12: _next()
func _v(i: int) -> int: return clampi(int(cards[i].v), 0, 4) if i >= 0 and i < cards.size() and not cards[i].has("spell") else (clampi(Ring.rarity_of(String(cards[i].spell)), 0, 4) if i >= 0 and i < cards.size() else 0)
func _col(i: int) -> Color: return (DB.RARITY_COL[_v(i)] as Color).lightened(0.25)
func _turn_end() -> float: return 0.2 + float(WAIT[_v(at)]) + 0.3
func _pack_at() -> Rect2: return Rect2(Vector2(320 - PW / 2.0, 52 - (3.0 if over_pack else 0.0) + roundf(1.5 * sin(t * 1.8))), Vector2(PW, PH))

func tear() -> void:
	## The top comes off: from now on the cards are yours.
	cards = Foil.open(kind)
	if cards.is_empty(): _shut(); return
	stage = "tear"; st = 0.0; hint.text = ""; Sfx.play("pack_tear", 1.0)
func _next() -> void:
	## The card that has been turned over goes down into the row, and the next one comes up.
	if view != null:
		var th := CardThumb.new().setup(cards[at], "card"); th.position = _row_at(at); th.modulate.a = 0.0; add_child(th); thumbs.append(th); var v := view; view = null; var tw := v.create_tween().set_parallel(); v.pivot_offset = Vector2.ZERO
		tw.tween_property(v, "position", _row_at(at), 0.16).set_trans(Tween.TRANS_QUAD); tw.tween_property(v, "scale", Vector2(40.0 / 136.0, 52.0 / 226.0), 0.16).set_trans(Tween.TRANS_QUAD); tw.chain().tween_callback(func(): v.queue_free(); if is_instance_valid(th): th.modulate.a = 1.0)
	at += 1
	if at >= cards.size(): _done(); return
	stage = "card"; st = 0.0; turned = false; note.text = ""; worth.text = ""; hint.text = ""; hint.position = Vector2(14, 316); hint.size.x = 180
	view = CardView.new(); view.face_down = true; add_child(view); view.show_card(cards[at]); view.pivot_offset = CARD.size / 2.0; view.position = CARD.position + Vector2(0, 26); view.modulate.a = 0.0; view.hints = true; Sfx.play("card", 0.5)
func _row_at(i: int) -> Vector2: return Vector2(320 - cards.size() * 24 + 4 + i * 48, ROW_Y)
func _turn() -> void:
	turned = true; var v := _v(at); var c: Dictionary = cards[at]; view.face_down = false
	Sfx.play(["card", "card", "reward", "tame_ok", "win"][v], [0.9, 0.9, 0.8, 0.9, 1.0][v]); title.text = Foil.name_of(kind)
	note.text = "%s  ·  %s%s" % [String(Ring.SPELLS[c.spell].name) if c.has("spell") else String(DB.species[c.sp].name), "Holographic " if String(c.get("finish", "")) == "holo" else "", String(DB.RARITY[v])]; note.add_theme_color_override("font_color", _col(at)); worth.text = "Worth %s gold" % Coin.s(G.card_value(c))
	if v >= 2:
		for i in 10 + v * 12: bits.append([CARD.get_center() + Vector2(randf_range(-60, 60), randf_range(-100, 100)), Vector2.from_angle(randf() * TAU) * randf_range(20.0, 60.0 + 40.0 * v), randf_range(0.5, 1.1), _col(at) if randf() < 0.6 else Color.WHITE, 1 + randi() % 2, -14.0])
func _done() -> void:
	stage = "done"; st = 0.0; var sum := 0
	for c in cards: sum += G.card_value(c)
	at = cards.size() - 1; view = CardView.new(); add_child(view); view.show_card(cards[at]); view.position = CARD.position; turned = true
	note.text = "Worth %s gold in all" % Coin.s(sum); note.add_theme_color_override("font_color", Color("ffe08a")); worth.text = "They are in your card storage now, to sell or play with."; hint.text = ""
	var left := Foil.held(kind); keep.visible = true; more.visible = left > 0; more.text = "Open another (%d)" % left
	keep.reset_size(); more.reset_size(); keep.position = Vector2(516, 316) if left > 0 else Vector2(500, 316); more.position = Vector2(516, 288)
func _again() -> void: _new_pack()
func _shut() -> void: Sfx.play("ui_close", 0.7); G.changed.emit(); closed.emit(); queue_free()

func _process(dt: float) -> void:
	t += dt; st += dt
	for b in bits: b[0] += b[1] * dt; b[1].y -= float(b[5]) * dt * 10.0; b[2] -= dt
	bits = bits.filter(func(b): return float(b[2]) > 0.0)
	match stage:
		"tear":
			var k := clampf(st / 0.38, 0.0, 1.0); var p := _pack_at()
			if k < 1.0:
				for i in 3: bits.append([p.position + Vector2(k * PW, 24), Vector2(randf_range(-30, 40), randf_range(-70, -10)), randf_range(0.25, 0.6), [Color("e8a070"), Color("f0f2fa"), Color("ffe08a")][kind - 1] if randf() < 0.7 else Color.WHITE, 1 + randi() % 2, -26.0])
			strip_at = Vector2(26.0, -34.0) * maxf(0.0, st - 0.38) * 9.0
			if st > 0.62: stage = "out"; st = 0.0
		"out":
			if st > 0.34: _next()
		"card":
			var up := clampf(st / 0.2, 0.0, 1.0); view.modulate.a = up; view.position = CARD.position + Vector2(0, 26.0 * (1.0 - up) * (1.0 - up)); var k := clampf((st - 0.2 - float(WAIT[_v(at)])) / 0.3, 0.0, 1.0)
			if k >= 0.5 and not turned: _turn()
			view.scale = Vector2(maxf(0.02, absf(cos(k * PI))), 1.0) if k > 0.0 and k < 1.0 else Vector2.ONE
			if st > _turn_end() + 0.5 and hint.text == "": hint.text = "Click for the next card" if at + 1 < cards.size() else "Click to finish"
	hint.visible = stage == "pack" or (stage == "card" and at == 0)
	queue_redraw()

func _draw() -> void:
	draw_rect(Rect2(0, 0, 640, 360), Color(0.04, 0.03, 0.06, 0.94 * clampf(t * 5.0, 0.0, 1.0)))
	match stage:
		"pack", "tear": _glow(Vector2(320, 176), [Color("d88a58"), Color("c8d2ea"), Color("ffd24a")][kind - 1], 0.10, 230.0); _pack(_pack_at().position, stage == "tear")
		"out":
			var y := 420.0 * st / 0.34 * st / 0.34; _pile(cards.size()); _pack(_pack_at().position + Vector2(0, roundf(y)), true)
		"card":
			var v := _v(at); var c := _col(at); var k := clampf((st - 0.2) / maxf(0.1, float(WAIT[v])), 0.0, 1.0)
			if v >= 2 or turned: _glow(CARD.get_center(), c, (0.05 + 0.05 * v) * (k if not turned else 1.0), 170.0 + 26.0 * v)
			_pile(cards.size() - 1 - at)
			if v >= 2: for q in 4: draw_rect(CARD.grow(1 + q), Color(c.r, c.g, c.b, (0.7 - q * 0.16) * (k if not turned else 0.8)), false, 1.0)
		"done": _glow(CARD.get_center(), _col(at), 0.05 + 0.04 * _v(at), 220.0)
	if stage in ["card", "done", "out"]:
		for i in cards.size(): if i >= thumbs.size(): var o := _row_at(i); draw_rect(Rect2(o, Vector2(40, 52)), Color(1, 0.94, 0.8, 0.05)); draw_rect(Rect2(o, Vector2(40, 52)), Color(1, 0.94, 0.8, 0.16), false, 1.0)
	for b in bits: draw_rect(Rect2((b[0] as Vector2).round(), Vector2(int(b[4]), int(b[4]))), Color(b[3], clampf(float(b[2]) * 2.5, 0.0, 1.0)))
func _glow(m: Vector2, col: Color, a: float, r: float) -> void:
	for i in 14:
		var q := i * TAU / 14.0 + t * 0.12; draw_colored_polygon(PackedVector2Array([m, m + Vector2.from_angle(q) * r, m + Vector2.from_angle(q + 0.14) * r]), Color(col.r, col.g, col.b, a))
func _pile(n: int) -> void:
	## Those that are still to come, under the one in hand.
	for i in range(mini(n, 4), 0, -1): Logo.draw_back(self, Rect2(CARD.position + Vector2(i * 3, i * 2), CARD.size), Logo.of(G.state)); draw_rect(Rect2(CARD.position + Vector2(i * 3, i * 2), CARD.size), Color(0.04, 0.03, 0.06, 0.28 + 0.10 * i))
func _pack(o: Vector2, torn: bool) -> void:
	o = o.round(); var x := (kind - 1) * PW; var tx: Texture2D = DB.t("dig/packs"); draw_rect(Rect2(o + Vector2(8, PH + 2), Vector2(PW - 16, 5)), Color(0, 0, 0, 0.35))
	var v := kind; draw_rect(Rect2(o + WIN.position, WIN.size), UIKit.NIGHT); draw_texture_rect_region(CardPic.tex(lead), Rect2(o + WIN.position, WIN.size), CardPic.crop(lead, v, WIN.size))
	draw_texture_rect_region(tx, Rect2(o, Vector2(PW, PH)), Rect2(x, 0.0 if torn else PH * 2.0, PW, PH))
	if torn and stage == "tear":                                       # the strip: what is torn already stands up off it, the rest still lies flat; then it flies off
		var k := clampf(st / 0.38, 0.0, 1.0); var w := roundf(PW * k)
		if k < 1.0: draw_texture_rect_region(tx, Rect2(o + Vector2(w, 0), Vector2(PW - w, 30)), Rect2(x + w, PH, PW - w, 30))
		for i in int(w / 6.0):
			var u := (w - i * 6.0) / PW; var lift := -10.0 * u * u * 2.2; draw_texture_rect_region(tx, Rect2((o + Vector2(i * 6.0, lift) + strip_at).round(), Vector2(6, 30)), Rect2(x + i * 6.0, PH, 6, 30), Color(1, 1, 1, clampf(1.0 - (st - 0.42) * 5.0, 0.0, 1.0)))
	else:
		var s := fmod(t, 2.8) / 0.7                                       # now and then a light runs over the foil
		if s < 1.0 and stage == "pack":
			for y in range(24, int(PH) - 24, 2):
				var cx := lerpf(-40.0, PW + 60.0, s) - y * 0.35; var x0 := clampf(cx, 6.0, PW - 6.0); var x1 := clampf(cx + 16.0, 6.0, PW - 6.0)
				if x1 > x0: draw_rect(Rect2(o + Vector2(roundf(x0), y), Vector2(roundf(x1 - x0), 2)), Color(1, 1, 1, 0.22))
	var f: Font = DB.fonts["Jersey10-Regular"]; draw_string_outline(f, o + Vector2(16, 202), Foil.name_of(kind), HORIZONTAL_ALIGNMENT_CENTER, PW - 32, 20, 4, UIKit.NIGHT); draw_string(f, o + Vector2(16, 202), Foil.name_of(kind), HORIZONTAL_ALIGNMENT_CENTER, PW - 32, 20, Color("fff4da")); draw_string(f, o + Vector2(16, 222), "5 cards", HORIZONTAL_ALIGNMENT_CENTER, PW - 32, 16, Color(0.12, 0.08, 0.1, 0.85))
