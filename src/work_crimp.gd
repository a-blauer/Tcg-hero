class_name WorkCrimp
extends WorkGame
## The Pack Sealer by hand, seen from above. Slide the cards into the wrapper, then draw the hot crimper along the top edge
## and back along the bottom at a steady pace: too slow burns the foil, too fast leaves the seam weak.

const PACK := Rect2(134, 44, 124, 184)
const CARDS := Vector2(60, 136)
var cards := CARDS
var carrying := false
var inside := false
var seam := 0                   # 0 the top edge, 1 the bottom
var marks := [PackedByteArray(), PackedByteArray()]     # each pixel of each seam: 0 open, 1 good, 2 scorched, 3 weak
var sealing := false
var pos := 0.0                  # how far along the seam the crimper has come
var speed := 0.0
var lo := 46.0
var hi := 82.0
var foil := Color("7a4eb0")

func begin() -> void:
	view = "top"; steps = ["Slide the cards into the wrapper", "Seal the top edge, left to right", "Seal the bottom edge, right to left"]; hint = "Drag the cards into the open wrapper."
	lo = 70.0 - 34.0 * ease; hi = 70.0 + 34.0 * ease; foil = opts.get("foil", Color("7a4eb0"))
	for k in 2: marks[k].resize(int(PACK.size.x) - 8)

func _len() -> float: return PACK.size.x - 8.0
func _seam_y() -> float: return PACK.position.y + 6.0 if seam == 0 else PACK.end.y - 6.0
func _start() -> Vector2: return Vector2(PACK.position.x + 4.0 if seam == 0 else PACK.end.x - 4.0, _seam_y())
func _x() -> float: return PACK.position.x + 4.0 + pos if seam == 0 else PACK.end.x - 4.0 - pos

func press(p: Vector2) -> void:
	if step == 0 and p.distance_to(cards) < 44.0: carrying = true; Sfx.play("card", 0.5)
	elif step >= 1 and not sealing:
		if p.distance_to(_start()) < 16.0: sealing = true; pos = 0.0; speed = (lo + hi) / 2.0; Sfx.play("telegraph", 0.3); say("Keep your speed in the green all the way to the end.")       # the first touch is not held against you
		else: pop("Start at the gold end", p, GOLD)
func release(p: Vector2) -> void:
	if carrying:
		carrying = false
		if PACK.grow(-10).has_point(p): inside = true; cards = PACK.get_center(); Sfx.play("card", 0.6); next_step("Drag the sealer along the top edge from its gold end.")
		else: cards = CARDS
	elif sealing: _end_seam()
func moved(p: Vector2, _rel: Vector2) -> void:
	if carrying: cards = p

func tick(dt: float) -> void:
	if not sealing: speed = lerpf(speed, 0.0, 1.0 - pow(0.01, dt)); return
	var along := (mouse.x - (PACK.position.x + 4.0)) if seam == 0 else (PACK.end.x - 4.0 - mouse.x)
	var now := clampf(along, pos, _len()); var v := (now - pos) / maxf(dt, 0.001); speed = lerpf(speed, v, 1.0 - pow(0.03, dt))       # the needle follows the hand over about a third of a second: a twitch does not throw it
	var cls := 1 if speed >= lo and speed <= hi else (2 if speed < lo else 3)
	for i in range(int(pos), int(now)): marks[seam][mini(i, marks[seam].size() - 1)] = cls
	if now - pos < 0.01 and speed < lo * 0.4 and pos > 2.0: marks[seam][mini(int(pos), marks[seam].size() - 1)] = 2       # held still: it burns where it sits
	pos = now
	if pos >= _len() - 0.5: _end_seam()

func _end_seam() -> void:
	sealing = false; var good := 0
	for m in marks[seam]:
		if m == 1: good += 1
	var sc := float(good) / float(marks[seam].size()); mark("Top seam" if seam == 0 else "Bottom seam", sc)
	word(sc, "A good seal", "An okay seal", "A weak seal", Vector2(PACK.get_center().x, _seam_y() + (16.0 if seam == 0 else -8.0)))
	seam += 1; speed = 0.0
	if seam >= 2: seam = 1; step = steps.size() - 1; hint = "Sealed."; wrap_up(1.0)
	else: next_step("Now the bottom edge. Start from the gold end on the right.")

func paint() -> void:
	## 0.92.0: the foil wrapper from above (your mark on its label, at its own size), its two seams as they are crimped, the stack of your
	## cards (back up) to slide in, and the hot crimping iron warming on its rest, then in your hand.
	var p := PACK
	shadow_r(p.position.x + 5, p.position.y + 7, p.size.x, p.size.y, 0.3)
	var fc := snap(foil); var fr := String(step_of(fc)[0])
	var pk := 1 if inside else 0                                                                      # the wrapper's tones, each a white mask under one step of the foil's own ramp
	for z in [["pack", 1], ["packhi", 2], ["packmid", 0], ["packlo", -1], ["packdk", -2]]: spr("%s_%d" % [z[0], pk], p.position.x - 2, p.position.y - 2, tone(fc, int(z[1])))
	var sweep := fmod(age * 60.0, 420.0) - 120.0                                                       # a sheen that crosses the foil now and then
	for yy in range(int(p.position.y) + 2, int(p.end.y) - 2, 2):
		var sx := p.position.x + sweep - (yy - p.position.y) * 0.42
		if sx > p.position.x + 1.0 and sx < p.end.x - 7.0: R(sx, yy, 6, 2, Color(P("foam", 2), 0.14))
	shop_mark(Vector2(p.position.x + 60, p.position.y + 80), 15.0)
	for k in 5: ballm(p.position.x + 46 + k * 7, p.position.y + 126, 2, "gold", 3)                    # five cards inside: five gold dots on the label
	for k in 2:
		var y := p.position.y + 3.0 if k == 0 else p.end.y - 9.0
		R(p.position.x + 4, y, p.size.x - 8, 6, tone(fc, -1))
		for i in marks[k].size():
			var m: int = marks[k][i]; var x = p.position.x + 4.0 + i if k == 0 else p.end.x - 5.0 - i
			if m == 0:
				if i % 4 < 2: R(x, y + 2, 1, 2, Color(P("ui_paper", 3), 0.35))
			else:
				var c: Color = [P("foam", 2), P("gold", 4), P("ember", 0), P(fr, 1)][m]
				R(x, y + (0 if i % 4 < 2 else 3), 1, 3, c); R(x, y + (3 if i % 4 < 2 else 0), 1, 3, tone(c, -1))
	if not inside or carrying:                                            # the cards, a stack of five, the top one back up: your own mark
		shadow_r(cards.x - 26, cards.y - 38, 60, 84, 0.3)
		for k in 5: R(cards.x - 30 + k, cards.y - 42 - k, 60, 84, P("ink", 0)); R(cards.x - 29 + k, cards.y - 41 - k, 58, 82, P("ui_paper", 3 - (4 - k) % 2))
		card_back(Rect2(roundf(cards.x) - 26, roundf(cards.y) - 38, 52, 68))
		if step == 0 and not carrying: arrow(cards + Vector2(34, 0), cards + Vector2(60, 0))
	if step < 1:                                                          # until it is wanted the crimping iron lies on its rest, warming
		blk(300, 152, 34, 10, "iron", 2); spr("crimper_0", 307, 145, Color(P("shadow", 0), 0.3)); spr("crimper_0", 304, 140); glow(Vector2(315, 151), 16, P("fire", 3), 0.25)
	if step >= 1 and ending < 0.0:
		var s0 := _start()
		if not sealing: cue_ring(s0, 8.0); ballm(s0.x, s0.y, 3, "gold", 4)
		var cx := _x() if sealing else clampf(mouse.x, 20.0, W - 20.0); var cy := _seam_y() if sealing else clampf(mouse.y, 30.0, H - 20.0)
		spr("crimper_0", cx - 8, cy - 3, Color(P("shadow", 0), 0.3)); spr("crimper_%d" % (1 if sealing and frame_of(12.0, 3) > 0 else 0), cx - 11, cy - 8)
		glow(Vector2(cx, cy + 4), 18 if sealing else 12, P("fire", 3), 0.35 if sealing else 0.2)
		if sealing and frame_of(10.0, 2) == 0: R(cx - 2 + rng.randf_range(-6.0, 6.0), cy - 10 - rng.randf_range(0.0, 6.0), 2, 2, Color(P("foam", 1), 0.4))        # a wisp off the foil
		meter_h(280, 70, 100, speed, lo, hi, "", 150.0)
		R(280, 88, 30, 3, P("ember", 1)); R(350, 88, 30, 3, P("ice", 2))                              # too slow scorches it, too fast leaves it weak

func prize(c: Vector2) -> Vector2: return show_pack(c, foil)
