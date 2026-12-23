class_name WorkPressPlaten
extends WorkGame
## The Platen Press, seen from where the pressman stands. The belt keeps it turning: the platen swings open toward you and
## shut against the type, over and over, and the rollers ink the type from the disc above every time it opens.
## The work is feeding: lay a blank card on the platen each time it opens. The press prints it and hands it back.

const PERIOD := 1.7
const BED := Rect2(100, 70, 110, 62)
const OPEN := Rect2(98, 146, 114, 72)          # the platen lying open, and standing shut against the type
const SHUT := Rect2(104, 72, 102, 58)
const DISC := Vector2(155, 36)
const FEED := Rect2(236, 150, 66, 52)          # the blank cards
const PILE := Vector2(-8, 176)                 # where the printed ones are laid
const LEVER := Vector2(346, 62)
const SWEET := 0.31                            # the best moment to feed, in turns of the wheel
var on := false
var spin := 0.0
var ph := 0.0                   # where the press is in its turn, 0 to 1
var cards: Array = []
var fed := 0                    # cards laid on the platen so far
var done := 0                   # cards printed and laid on the pile
var card_on := -1               # the card on the platen now
var printed := false
var fly := []                   # cards in the hand: {k, t, a, b, face}
var sum := 0.0
var empties := 0
var lever_a := 0.0
var tol := 0.1
var hit := 0.0

func begin() -> void:
	cards = (opts.get("cards", []) as Array).duplicate(); view = "side"; steps = ["Pull the belt lever to start the press", "Feed a card each time the press opens"]; hint = "Pull the belt lever to start the press."
	tool_note = "Inks and prints by itself, %d cards per run." % maxi(1, cards.size()); tol = 0.1 * ease
	if last_piece.get("on", false):                               # 0.95.0: the belt was never thrown off: the press is still turning for the next run
		on = true; lever_a = 1.0; spin = float(last_piece.get("spin", 1.0)); ph = float(last_piece.get("ph", 0.0)); step = 1; hint = "Click to feed a card each time the press opens."
func leave(c: Dictionary) -> void: c["on"] = on; c["spin"] = spin; c["ph"] = ph

func count() -> int: return maxi(1, cards.size())
func shut() -> float:
	## How far shut the platen is at this point in the turn.
	if ph < 0.14: return 1.0 - smoothstep(0.0, 0.14, ph)
	if ph < 0.52: return 0.0
	return smoothstep(0.52, 0.68, ph)
func platen() -> Rect2:
	var c := shut(); return Rect2(OPEN.position.lerp(SHUT.position, c), OPEN.size.lerp(SHUT.size, c))
func knob() -> Vector2: return LEVER + Vector2.RIGHT.rotated(lerpf(-0.5404, 0.588, lever_a)) * 35.0      # 0.92.0: one rigid lever swinging about its pivot (at rest where it always was)
func can_feed() -> bool: return on and fed < count() and card_on < 0 and ph >= 0.1 and ph < 0.52

func press(p: Vector2) -> void:
	if not on:
		if p.distance_to(knob()) < 22.0 or Rect2(LEVER.x - 14, LEVER.y - 36, 60, 76).has_point(p): on = true; Sfx.play("grab", 0.5); next_step("Click to feed a card each time the press opens.")
		return
	if fed >= count() or not Rect2(60, 60, 260, 236).has_point(p): return
	if card_on >= 0: return
	if ph < 0.1 or ph >= 0.52: pop("Wait for it to open", OPEN.get_center() + Vector2(0, -50), GOLD); return
	var q := near(ph, SWEET, tol, 0.13); sum += q; card_on = fed; fed += 1; printed = false
	fly.append({"k": card_on, "t": 0.0, "a": FEED.get_center(), "b": OPEN.get_center(), "face": false}); Sfx.play("card", 0.5)
	word(q, "Perfect timing", "In time", "Almost too late" if ph > SWEET else "A little early", OPEN.get_center() + Vector2(0, -52))

func tick(dt: float) -> void:
	lever_a = move_toward(lever_a, 1.0 if on else 0.0, dt * 6.0); hit = maxf(0.0, hit - dt * 4.0)
	spin = move_toward(spin, 1.0 if on else 0.0, dt * 1.2)          # 0.95.0: the belt keeps it turning, run after run
	for f in fly.duplicate():
		f.t += dt / 0.16
		if float(f.t) >= 1.0:
			fly.erase(f)
			if bool(f.face): done += 1; Sfx.play("card", 0.35)
	var was := ph; ph = fposmod(ph + dt * spin / PERIOD, 1.0)
	if was < 0.69 and ph >= 0.69 and spin > 0.5:                              # the platen meets the type
		hit = 1.0; Sfx.play("press", 0.5); thump(2.0)
		if card_on >= 0: dust(Vector2(155, 226), 4, 80.0)
		if card_on >= 0: printed = true
		elif fed > 0 and fed < count(): empties += 1; pop("You missed one", SHUT.get_center() + Vector2(0, -40), GOLD)
	if was < 0.15 and ph >= 0.15 and printed and card_on >= 0:                # open again: the printed card comes off and goes on the pile
		fly.append({"k": card_on, "t": 0.0, "a": OPEN.get_center(), "b": PILE + Vector2(22, 14), "face": true}); card_on = -1; printed = false
	if done >= count() and ending < 0.0 and fly.is_empty():
		mark("Feeding", sum / float(count())); mark("You kept up", float(count()) / float(count() + empties)); step = steps.size(); hint = "Done. %d card%s printed." % [count(), "" if count() == 1 else "s"]; stepped.emit(); wrap_up(0.9)

func _card(c: Vector2, k: int, face: bool, w := 31.0, h := 52.0) -> void:
	## 0.92.0: a card as it really is (0.95.0: the real card, 31 x 52): blank before it is printed, the finished card after. Foreshortened (h under 52) it is seen
	## edge on as the platen swings up, and only its paper shows.
	if h < 50.0 or not face or k >= cards.size():
		var r := Rect2(roundf(c.x - w / 2.0), roundf(c.y - h / 2.0), w, maxf(2.0, roundf(h))); paperm(r.position.x, r.position.y, r.size.x, r.size.y, 3); return
	card(roundf(c.x - 20.0), roundf(c.y - 26.0), cards[k])

func paint() -> void:
	## 0.92.0: the platen press, from where the pressman stands, in dark green enamel lined in brass: the flywheel edge on with its belt,
	## the frame, the ink disc at its head, the bed of type, the rollers, the platen swinging open and shut, the feed board of blank cards,
	## the pile of printed ones, and the belt lever.
	var bench := float(H - 36); var c := shut(); var pr := platen()
	R(46, -10, 10, 90, P("leather", 0)); R(47, -10, 8, 90, P("leather", 2)); for k in 5: R(48, -10 + fposmod(k * 20.0 + ph * 160.0, 90.0), 6, 2, P("leather", 4))
	blk(42, 62, 18, bench - 62.0 - 4.0, "leaf_dark", 2); R(44, 64, 2, bench - 70.0, P("leaf_dark", 4)); for k in 7: R(44, 66 + fposmod(k * 23.0 + ph * 161.0, bench - 76.0), 14, 3, P("steel", 4))
	cylh(60, 136, 30, 8, "steel", 4)                                                         # its shaft into the frame
	shadow_e(155, bench - 1.0, 80, 4)
	blk(84, 56, 142, bench - 56.0, "leaf_dark", 2); R(88, 60, 1, bench - 64.0, P("brass", 3)); R(221, 60, 1, bench - 64.0, P("brass", 2)); blk(76, bench - 8, 158, 8, "leaf_dark", 1)
	plate(128, 196, 54, 12, "brass", 3, false); R(133, 200, 44, 1, P("brass", 1)); R(133, 203, 28, 1, P("brass", 1))
	discm(DISC.x, DISC.y, 28, "steel", 4); disc(DISC.x, DISC.y, 22, P("ink", 1)); _cap(DISC.x, DISC.y, 22, DISC.x - 8, DISC.y - 8, 12, P("ink", 2))
	for k in 3: var dd := Vector2.RIGHT.rotated(ph * TAU / 3.0 + floorf(age / PERIOD) * 0.9 + k * TAU / 3.0); R(DISC.x + dd.x * 17.0 - 1.0, DISC.y + dd.y * 17.0 - 1.0, 3, 3, P("ink", 3))
	ballm(DISC.x, DISC.y, 3, "brass", 3)
	blk(BED.position.x, BED.position.y, BED.size.x, BED.size.y, "steel", 3); R(BED.position.x + 7, BED.position.y + 6, BED.size.x - 14, BED.size.y - 12, P("ink", 0))
	for k in 5: var lw := BED.size.x - 24 - (k % 2) * 20; R(BED.position.x + 12, BED.position.y + 11 + k * 9, lw, 3, P("ink", 2)); R(BED.position.x + 12, BED.position.y + 11 + k * 9, lw, 1, P("ink", 3))
	var rt := clampf(ph / 0.26, 0.0, 1.0) if ph < 0.26 else clampf(1.0 - (ph - 0.26) / 0.26, 0.0, 1.0); var ry := lerpf(DISC.y + 22.0, BED.end.y - 12.0, smoothstep(0.0, 1.0, rt))
	for sx in [BED.position.x - 2.0, BED.end.x - 2.0]: cylv(sx, DISC.y + 10, 4, ry - DISC.y - 4.0, "steel", 4)
	for k in 2: cylh(BED.position.x + 4, ry + k * 8.0, BED.size.x - 8, 6, "ink", 2)
	for sx2 in [pr.position.x + 4.0, pr.end.x - 6.0]: barm(Vector2(sx2, pr.end.y - 2.0), Vector2(sx2 + (-10.0 if sx2 < 150.0 else 10.0), bench - 12.0), 3, "leaf_dark", 2)
	R(pr.position.x + 3, pr.end.y, pr.size.x - 6, 4, Color(P("shadow", 0), 0.36 * (1.0 - c)))
	if c < 0.55:
		blk(pr.position.x, pr.position.y, pr.size.x, pr.size.y, "steel", 4); R(pr.position.x + 6, pr.position.y + 6, pr.size.x - 12, pr.size.y - 12, P("ui_paper", 1)); R(pr.position.x + 6, pr.position.y + 6, pr.size.x - 12, 1, P("ui_paper", 3))
		for gx in [pr.position.x + 22.0, pr.end.x - 24.0]: R(gx, pr.end.y - 14.0, 2, 8, P("brass", 4))                 # the pins a card is laid against
		if card_on >= 0 and (fly.is_empty() or int(fly[-1].k) != card_on or bool(fly[-1].face)): _card(pr.get_center(), card_on, printed, 31.0, 52.0 * (1.0 - c * 0.85))
	else:
		blk(pr.position.x, pr.position.y, pr.size.x, pr.size.y, "leaf_dark", 3); for k in 3: R(pr.position.x + 10, pr.position.y + 10 + k * 14, pr.size.x - 20, 4, P("leaf_dark", 1))
		ballm(pr.get_center().x, pr.get_center().y, 6, "brass", 3)
	if hit > 0.0: ring(SHUT.get_center().x, SHUT.get_center().y, 30.0 + (1.0 - hit) * 26.0, 2, Color(P("foam", 1), hit * 0.5))
	# the feed board with the blank cards, and the pile of printed ones
	poly(PackedVector2Array([Vector2(FEED.position.x - 6, FEED.end.y + 4), Vector2(FEED.end.x + 4, FEED.end.y - 6), Vector2(FEED.end.x + 4, FEED.end.y), Vector2(FEED.position.x - 6, FEED.end.y + 10)]), P("wood", 1))
	blk(FEED.position.x - 4, FEED.position.y + 10, FEED.size.x + 8, FEED.size.y - 8, "wood", 3); blk(FEED.position.x + 6, bench - 22, 8, 22, "wood", 2); blk(FEED.end.x - 12, bench - 22, 8, 22, "wood", 2)
	for k in mini(4, count() - fed): _card(FEED.get_center() + Vector2(0, -4 - k * 3), 0, false)
	blk(PILE.x - 6, PILE.y - 14, 52, 58, "wood", 3); blk(PILE.x, bench - 6, 8, 6, "wood", 2)
	for k in mini(3, done): _card(PILE + Vector2(20, 14 - k * 2), done - 1, k == mini(3, done) - 1)
	for f in fly: var t := smoothstep(0.0, 1.0, float(f.t)); _card((f.a as Vector2).lerp(f.b, t) + Vector2(0, -sin(t * PI) * 14.0), int(f.k), bool(f.face))
	if can_feed() and absf(ph - SWEET) <= tol: cue_ring(FEED.get_center() + Vector2(0, -4), 30.0); ring(OPEN.get_center().x, OPEN.get_center().y, 26, 2, P("gold", 4))
	for n in count(): ballm(324 - (count() - 1) * 6.0 + n * 12.0, 112, 3, "leaf" if n < done else "stone", 4 if n < done else 1)      # a pip for each card to print
	plate(LEVER.x - 9, LEVER.y - 34, 18, 68, "leaf_dark", 2)
	var kn := knob(); lever_arm(LEVER, kn, 7, 4, "steel", 3); ballm(LEVER.x, LEVER.y, 5, "brass", 3)
	spr("knob_%d" % (1 if on else 0), kn.x - 10, kn.y - 10)
	if not on: cue_ring(kn, 12.0); arrow(kn + Vector2(10, 12), kn + Vector2(10, 32))

func prize(c: Vector2) -> Vector2: return show_cards(c, cards)
