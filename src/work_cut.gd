class_name WorkCut
extends WorkGame
## Cutting by hand, seen from above: sleeves from film, binder covers from hide, mats from cloth, parts from board.
## Three cuts, each harder than the last (film and printed sheets: two cuts apart and a trim). Set the knife on the gold dot and draw it along the dotted line to the far end.
## Stray too far and the knife slips out of the cut.

const MAT := Rect2(50, 34, 292, 208)
var sheet := MAT                # what is being cut: a printed sheet of cards is smaller than the mat
var paths := []                 # each a PackedVector2Array, start to end
var ci := 0                     # which cut is next
var cutting := false
var idx := 0                    # how far along the line the knife has come
var dev_sum := 0.0
var dev_n := 0
var trails := []                # the cuts as they were made
var trail := PackedVector2Array()
var stuff := "film"
var slip := 16.0

func begin() -> void:
	view = "top"; steps = ["Make the first cut", "Make the second cut", "Make the third cut"]; hint = "Drag the knife from the gold dot along the dotted line."
	stuff = String(opts.get("stuff", "film")); slip = 15.0 * ease
	if stuff == "cards": sheet = Rect2(62, 60, 268, 138)                    # three finished cards side by side, with a strip to trim off along the foot
	if stuff == "film": sheet = Rect2(62, 48, 268, 164)                     # three sleeves welded side by side in one strip of film, with a ragged strip along their open ends
	var flip := 1.0 if rng.randf() < 0.5 else -1.0; var y0 := sheet.position.y + 2.0; var y1 := sheet.end.y - 2.0
	if stuff == "cards":                                                 # a printed sheet: two straight cuts between the cards, then one along the foot
		steps = ["Cut between the first two cards", "Cut between the last two", "Trim the bottom edge"]; hint = "Drag the knife from the gold dot straight down the line."
		for k in 3:
			var cp := PackedVector2Array()
			for i in 101:
				var t := float(i) / 100.0
				cp.append(Vector2(sheet.position.x + sheet.size.x * (k + 1) / 3.0, lerpf(y0, y1 - 22.0, t)) if k < 2 else Vector2(lerpf(sheet.position.x + 2.0, sheet.end.x - 2.0, t), y1 - 20.0))
			paths.append(cp)
		return
	if stuff == "film":                                                  # sleeves (0.50.0): the same two cuts apart, then the open ends trimmed square. What comes off the mat is three sleeves, not three odd shapes
		steps = ["Cut between the first two sleeves", "Cut between the last two", "Trim the open ends"]; hint = "Start on the gold dot and cut straight down between the sleeves."
		for k in 3:
			var fp := PackedVector2Array()
			for i in 101:
				var t := float(i) / 100.0
				fp.append(Vector2(sheet.position.x + sheet.size.x * (k + 1) / 3.0, lerpf(y0 + 20.0, y1, t)) if k < 2 else Vector2(lerpf(sheet.position.x + 2.0, sheet.end.x - 2.0, t), y0 + 18.0))
			paths.append(fp)
		return
	for k in 3:
		var pts := PackedVector2Array(); var x := sheet.position.x + 62.0 + k * 84.0
		for i in 101:
			var t := float(i) / 100.0; var px := x
			if k == 1: px = x + flip * (t - 0.5) * 44.0
			elif k == 2: px = x + flip * sin(t * TAU * 0.9) * 16.0
			pts.append(Vector2(px, lerpf(y0, y1, t)))
		if k == 1 and flip < 0.0: pts.reverse()
		paths.append(pts)

func press(p: Vector2) -> void:
	if ci >= paths.size(): return
	if p.distance_to(paths[ci][0]) < 13.0: cutting = true; idx = 0; dev_sum = 0.0; dev_n = 0; trail = PackedVector2Array([p]); Sfx.play("swing1", 0.3); say("Keep the knife on the line all the way to the other dot.")
	else: pop("Start on the gold dot", p, GOLD)
func release(_p: Vector2) -> void:
	if cutting: _end_cut(false)
func moved(p: Vector2, _rel: Vector2) -> void:
	if not cutting: return
	var pts: PackedVector2Array = paths[ci]; var best := idx; var bd := 1e9
	for j in range(idx, mini(pts.size(), idx + 14)):
		var d := p.distance_to(pts[j])
		if d < bd: bd = d; best = j
	if best > idx:
		for j in range(idx + 1, best + 1): dev_sum += bd; dev_n += 1
		idx = best
	if trail.is_empty() or trail[trail.size() - 1].distance_to(p) > 1.5: trail.append(p)
	if bd > slip: pop("The knife slipped", p, RED); _end_cut(false)
	elif idx >= pts.size() - 2: _end_cut(true)

func _end_cut(clean_end: bool) -> void:
	cutting = false; var pts: PackedVector2Array = paths[ci]; var frac := 1.0 if clean_end else float(idx) / float(pts.size() - 1)
	var acc := clampf(1.0 - (dev_sum / maxf(1.0, float(dev_n)) - 1.2 * ease) / 5.5, 0.0, 1.0); var sc := acc * frac * (1.0 if clean_end else 0.8)
	mark(["First cut", "Second cut", "Third cut"][ci], sc); word(sc, "A clean cut", "An okay cut", "A rough cut", pts[idx] + Vector2(0, -10)); Sfx.play("snip", 0.5)
	trails.append(trail); ci += 1
	if ci >= paths.size(): step = steps.size() - 1; hint = "Three sleeves, cut and stacked." if stuff == "film" else "Cut and stacked."; wrap_up(0.9)
	elif stuff == "film": next_step("Now cut between the other two." if ci == 1 else "Last one. Trim the open ends square, left to right.")
	elif stuff == "cards": next_step("Now the next line." if ci == 1 else "Last one. Trim the bottom edge, left to right.")
	else: next_step("Now the next line. It %s." % ("is slanted" if ci == 1 else "curves both ways"))

func paint() -> void:
	## 0.92.0: the cutting board from above, the sheet on it (cards at the large card's own size, or sleeves, leather, cloth or board in their
	## own materials), the dotted lines to cut, the cuts already made, and the craft knife in your hand.
	spr("mat", MAT.position.x - 10, MAT.position.y - 9)
	var ramp: String = {"film": "ice", "leather": "leather", "cloth": "cloth_red", "board": "wood_light", "cards": "ui_paper"}.get(stuff, "ice")
	var base := P(ramp, 3); var cut_c := P(ramp, 0)
	shadow_r(sheet.position.x + 4, sheet.position.y + 5, sheet.size.x, sheet.size.y, 0.3)
	R(sheet.position.x, sheet.position.y, sheet.size.x, sheet.size.y, P(ramp, 1)); R(sheet.position.x + 1, sheet.position.y + 1, sheet.size.x - 2, sheet.size.y - 2, base)
	R(sheet.position.x + 1, sheet.position.y + 1, sheet.size.x - 2, 1, P(ramp, -1))
	match stuff:
		"cards": _cards()
		"film": _sleeves(base)
		"leather":
			for k in 22: R(sheet.position.x + 6 + (k * 53) % int(sheet.size.x - 14), sheet.position.y + 6 + (k * 97) % int(sheet.size.y - 12), 4, 1, P(ramp, 2))
			R(sheet.position.x + 1, sheet.end.y - 4, sheet.size.x - 2, 3, P(ramp, 2))
		"cloth":
			for k in 26: R(sheet.position.x + 1, sheet.position.y + 4 + k * 8, sheet.size.x - 2, 1, P(ramp, 2))
			for k in 36: R(sheet.position.x + 4 + k * 8, sheet.position.y + 1, 1, sheet.size.y - 2, P(ramp, 4))
		_:
			for k in 9: R(sheet.position.x + 1, sheet.position.y + 10 + k * 23, sheet.size.x - 2, 1, P(ramp, 2))
			for k in 5: R(sheet.position.x + 20 + k * 57, sheet.position.y + 14 + (k * 37) % 150, 9, 1, P(ramp, 1))
	for k in paths.size():
		var pts: PackedVector2Array = paths[k]
		if k < ci:
			var tr: PackedVector2Array = trails[k]
			for j in range(1, tr.size()): line(tr[j - 1] + Vector2(1, 0), tr[j] + Vector2(1, 0), 1, P(ramp, -1))
			for j in range(1, tr.size()): line(tr[j - 1], tr[j], 1, cut_c)
			continue
		var live := k == ci
		for j in range(0, pts.size(), 3): R(pts[j].x, pts[j].y, 1, 2, Color(P("ink", 1), 0.8 if live else 0.3))
		if live:
			var s0 := pts[0]; var e := pts[pts.size() - 1]
			if not cutting: cue_ring(s0, 8.0); ballm(s0.x, s0.y, 3, "gold", 4)
			ring(e.x, e.y, 6, 1, Color(P("ink", 1), 0.8)); disc(e.x, e.y, 2, Color(P("ink", 1), 0.8))
	if cutting:
		for j in range(1, trail.size()): line(trail[j - 1], trail[j], 1, cut_c)
		var pts2: PackedVector2Array = paths[ci]; bar_h(sheet.position.x, 24, sheet.size.x, float(idx) / float(pts2.size() - 1), P("leaf", 4), "")
	# the knife, its point where the hand is: lifted clear of the sheet until it is cutting
	var m := Vector2(clampf(mouse.x, 4.0, W - 4.0), clampf(mouse.y, 4.0, H - 4.0)); var lift := Vector2.ZERO if cutting else Vector2(-2, -5)
	if not cutting: spr("knife", m.x + 3, m.y + 2, Color(P("shadow", 0), 0.3))
	spr("knife", m.x + lift.x - 1, m.y + lift.y - 1)

func _sleeves(base: Color) -> void:
	## The strip of film: three sleeves side by side, each a pocket a little bigger than a card, welded shut down both sides and along the foot,
	## open at the top. A card shows faintly inside each for size. Above them, the ragged strip that the last cut trims away.
	var cw := sheet.size.x / 3.0; var top := sheet.position.y + 20.0; var foot := sheet.end.y - 6.0
	for k in 12: line(Vector2(sheet.position.x + 3 + k * 23, sheet.position.y + 3), Vector2(sheet.position.x + 12 + k * 23, sheet.position.y + 15), 1, P("ice", 2))      # the offcut strip, scuffed
	for k in 3:
		var x := sheet.position.x + k * cw + 5.0; var w := cw - 10.0; var h := foot - top
		R(x, top, w, h, P("ice", 3))                                          # the pocket: two layers of film, so it is a step darker than the single strip round it
		R(x + 6, top + 9, w - 12, h - 16, P("ice", 2)); R(x + 6, top + 9, w - 12, 1, P("ice", 1)); R(x + 8, top + 13, w - 16, 9, P("ice", 1))      # a card inside it, seen through the film
		for j in range(0, int(h), 4): R(x, top + j, 1, 2, P("ice", 0)); R(x + w - 1, top + j, 1, 2, P("ice", 0))      # the welds down each side
		for j in range(0, int(w), 4): R(x + j, foot - 1, 2, 1, P("ice", 0))                                           # and along the foot
		line(Vector2(x + w * 0.5 - 7, top), Vector2(x + w * 0.5 + 7, top), 1, P("ice", 1)); R(x + w * 0.5 - 6, top + 1, 12, 2, P("ice", 2))      # the thumb notch at the open end
		line(Vector2(x + 5, top + 5), Vector2(x + 14, top + h - 8), 1, P("foam", 2))                                     # a shine across the film

func _cards() -> void:
	## The printed sheet: up to three cards side by side, each exactly as it will look in the shop, waiting to be cut apart.
	## (0.92.0: at the large card's own size, never a small card blown up)
	var cards: Array = opts.get("cards", []); var cw := sheet.size.x / 3.0
	for k in 3: card_big(sheet.position.x + k * cw + (cw - 80.0) / 2.0, sheet.position.y + 7.0, card_at(cards, k))
