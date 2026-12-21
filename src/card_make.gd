class_name CardMake
## How a card off your own line shows the work that went into it: poor printing sits off its outlines and blots, and a poor cut leaves the borders uneven.
## A card carries "qs": [paper, ink, printing, cutting], each 1 to 5. A card with none (one you bought) is drawn sound. 1.5.0: paper and ink are always
## sound (how well they were made decides how much came of the work), so only printing and cutting show; a card from before keeps the marks it had.
## Nothing here touches the card's name or its numbers: only the stock, the picture and the border.

const STEPS := ["Paper", "Ink", "Printing", "Cutting"]
const SAY := [["gray and speckled", "a little dull", "clean", "bright", "bright and clean"], ["washed out and patchy", "a little thin", "even", "rich", "rich and even"],
	["badly misaligned and smudged", "slightly misaligned", "true", "crisp", "perfectly aligned"], ["badly off center with a rough corner", "a little off center", "square", "even", "perfectly even"]]

static func made(card: Dictionary) -> bool: return card.has("qs") and (card.qs as Array).size() >= 4
static func step(card: Dictionary, i: int) -> int:
	## How one step went: -2 badly, -1 poorly, 0 soundly, 1 finely, 2 perfectly.
	if not made(card): return 0
	var q := float(card.qs[i])
	return -2 if q < 1.5 else (-1 if q < 2.5 else (0 if q < 3.5 else (1 if q < 4.5 else 2)))
static func words(card: Dictionary) -> String:
	## What the four steps left on this card, a line for each.
	if not made(card): return ""
	var out := PackedStringArray()
	for i in [2, 3]: out.append("%s: %s" % [STEPS[i], SAY[i][step(card, i) + 2]])
	return "\n".join(out)
static func _rng(card: Dictionary, salt: int) -> RandomNumberGenerator:
	var r := RandomNumberGenerator.new(); r.seed = hash([CardArt.seed_of(card), int(card.get("uid", 0)), salt]); return r

static func miscut(card: Dictionary) -> Vector2i:
	## How far the print sits off the middle of the card, in pixels each way: the border is that much wider on one side and thinner on the other.
	var c := step(card, 3)
	if c >= 0: return Vector2i.ZERO
	var r := _rng(card, 3); var a := -c; var o := Vector2i((r.randi() % 3 - 1) * a, (r.randi() % 3 - 1) * a)
	return o if o != Vector2i.ZERO else Vector2i(a, 0)
static func misprint(card: Dictionary) -> Vector2:
	## How far the colour sits off its outlines.
	var c := step(card, 2)
	if c >= 0: return Vector2.ZERO
	var r := _rng(card, 2); return Vector2(float(-c) if r.randf() < 0.5 else float(c), float([-1, 0, 1][r.randi() % 3]))
static func fringe(card: Dictionary) -> Color:
	## Which plate slipped: the colour of the fringe it leaves.
	return [Color(0.25, 0.85, 1.0, 0.6), Color(1.0, 0.3, 0.75, 0.55), Color(1.0, 0.9, 0.3, 0.6)][_rng(card, 22).randi() % 3]

static func slipped(ci: CanvasItem, card: Dictionary, win: Rect2) -> void:
	## 0.92.8: a plate that slipped, shown crisply: its colour runs past the picture's edge on the side it slid to, and tints the picture
	## a touch. (A faint second print laid one pixel off made every detailed picture look blurred.)
	var sl := misprint(card)
	if sl == Vector2.ZERO: return
	var col := fringe(card); var a := absf(sl.x) + absf(sl.y)
	ci.draw_rect(win, Color(col, 0.05 * a))
	if sl.x != 0.0: ci.draw_rect(Rect2(win.end.x - 1 if sl.x > 0 else win.position.x - absf(sl.x) + 1, win.position.y, absf(sl.x), win.size.y), Color(col, 0.75))
	if sl.y != 0.0: ci.draw_rect(Rect2(win.position.x, win.end.y - 1 if sl.y > 0 else win.position.y - absf(sl.y) + 1, win.size.x, absf(sl.y)), Color(col, 0.75))

static func picture(ci: CanvasItem, card: Dictionary, win: Rect2, t: float) -> void:
	## Laid over the picture once it is painted: thin ink, blots, and on the best cards a gloss.
	if not made(card): return
	var ink := step(card, 1); var pr := step(card, 2); var paper := Color("f6ecd2")
	if ink < 0:
		ci.draw_rect(win, Color(paper, 0.17 * -ink))                                              # thin ink: the paper shows through everywhere
		var r := _rng(card, 1)
		for k in (4 if ink == -2 else 2):                                                        # and more in patches
			var w := r.randf_range(14.0, 36.0); var h := r.randf_range(8.0, 22.0); var p := Vector2(r.randf_range(win.position.x, win.end.x - w), r.randf_range(win.position.y, win.end.y - h)).round()
			ci.draw_rect(Rect2(p, Vector2(w, h).round()), Color(paper, 0.13)); ci.draw_rect(Rect2(p + Vector2(3, 2), (Vector2(w, h) - Vector2(6, 4)).round()), Color(paper, 0.1))
	if pr < 0:
		var r2 := _rng(card, 21)
		for k in (4 if pr == -2 else 1):                                                         # blots where the plate was over-inked
			var p2 := Vector2(r2.randf_range(win.position.x + 6, win.end.x - 8), r2.randf_range(win.position.y + 6, win.end.y - 8)).round(); var s := 1 + r2.randi() % 2
			ci.draw_rect(Rect2(p2, Vector2(s + 1, s)), Color(0.1, 0.07, 0.12, 0.7)); ci.draw_rect(Rect2(p2 + Vector2(-1, 0), Vector2(1, 1)), Color(0.1, 0.07, 0.12, 0.4))
		if pr == -2:                                                                             # and a pale band where the roller ran dry
			var by := roundf(r2.randf_range(win.position.y + 18, win.end.y - 26)); ci.draw_rect(Rect2(win.position.x, by, win.size.x, 3), Color(paper, 0.2)); ci.draw_rect(Rect2(win.position.x, by + 3, win.size.x, 1), Color(paper, 0.1))
	if int(card.get("q", 3)) >= 4:                                                               # fine work has a gloss on it
		for k in 2:
			var gx := win.position.x + 22.0 + k * 13.0
			ci.draw_line(Vector2(minf(gx + 26.0, win.end.x), win.position.y), Vector2(gx, win.position.y + 26.0), Color(1, 1, 1, 0.07 if k == 0 else 0.04), 3.0 if k == 0 else 1.0)
	if int(card.get("q", 3)) >= 5:                                                               # and pristine work catches the light
		var gp := win.position + Vector2(9, 9); var a := 0.45 + 0.45 * sin(t * 2.4)
		ci.draw_rect(Rect2(gp.x - 3, gp.y, 7, 1), Color(1, 1, 1, a)); ci.draw_rect(Rect2(gp.x, gp.y - 3, 1, 7), Color(1, 1, 1, a)); ci.draw_rect(Rect2(gp.x - 1, gp.y - 1, 3, 3), Color(1, 1, 1, a * 0.5))

static func stock(ci: CanvasItem, card: Dictionary, face: Rect2, keep: Array) -> void:
	## Laid over the whole face: what the paper itself is like. `keep` are the places that hold the name and the numbers, left clean.
	if not made(card): return
	var p := step(card, 0)
	if p >= 0:
		if p == 2: ci.draw_rect(face, Color(1, 1, 1, 0.05))
		return
	ci.draw_rect(face, Color(0.42, 0.36, 0.26, 0.09 * -p))                                        # grey stock
	var r := _rng(card, 0)
	if p == -2:                                                                                   # 0.92.0: and a yellowed stain spreading from one edge, two clean tones
		var sc := Vector2(face.position.x + (6.0 if r.randf() < 0.5 else face.size.x - 30.0), face.position.y + r.randf_range(30.0, face.size.y - 60.0)).round()
		ci.draw_rect(Rect2(sc, Vector2(24, 18)), Color(0.66, 0.52, 0.24, 0.12)); ci.draw_rect(Rect2(sc + Vector2(4, 3), Vector2(15, 11)), Color(0.66, 0.52, 0.24, 0.1))
	for k in (16 if p == -2 else 7):                                                             # a few fibres in the paper, two or three pixels long (never a speckle)
		var at := Vector2(r.randf_range(face.position.x + 2, face.end.x - 5), r.randf_range(face.position.y + 2, face.end.y - 3)).round(); var horiz := r.randf() < 0.6; var ln := 2 + r.randi() % 2
		var clean := false
		for kr in keep:
			if (kr as Rect2).has_point(at): clean = true
		if clean: continue
		ci.draw_rect(Rect2(at, Vector2(ln, 1) if horiz else Vector2(1, ln)), Color(0.36, 0.28, 0.18, 0.5))

static func wear(ci: CanvasItem, card: Dictionary, w := 136.0, h := 226.0) -> void:
	## 0.92.0: a worn card (bought worn, or left for repair): dull, creased, smudged, the corners rubbed through and one folded over. Clean marks, no speckle.
	var r := RandomNumberGenerator.new(); r.seed = hash([int(card.get("uid", 0)), "wear"])
	ci.draw_rect(Rect2(0, 0, w, h), Color(0.42, 0.34, 0.24, 0.3))
	for i in 2:                                                       # two creases right across it: a lit ridge and its shadow
		var y0 := roundf(r.randf_range(40, h - 40)); var y1 := roundf(y0 + r.randf_range(-30, 30)); var n := int(w)
		for x in n:
			var y := roundf(lerpf(y0, y1, float(x) / float(n - 1))); ci.draw_rect(Rect2(x, y, 1, 1), Color(0.98, 0.95, 0.87, 0.5)); ci.draw_rect(Rect2(x, y + 1, 1, 1), Color(0.24, 0.18, 0.12, 0.38))
	for i in 5:                                                       # smudges of grime: soft, two tones, clean edges
		var at := Vector2(r.randi_range(8, int(w) - 18), r.randi_range(30, int(h) - 20)); var sw := r.randi_range(5, 9); var sh := r.randi_range(3, 5)
		ci.draw_rect(Rect2(at, Vector2(sw, sh)), Color(0.3, 0.24, 0.16, 0.18)); ci.draw_rect(Rect2(at + Vector2(1, 1), Vector2(sw - 2, sh - 2)), Color(0.3, 0.24, 0.16, 0.14))
	for q in 3:                                                       # the corners rubbed through to the white of the stock
		var cx := 1.0 if q % 2 == 0 else w - 4.0; var cy := 1.0 if q < 2 else h - 4.0
		ci.draw_rect(Rect2(cx, cy, 3, 3), Color(0.95, 0.91, 0.82, 0.75)); ci.draw_rect(Rect2(cx + (2.0 if q % 2 == 0 else -1.0), cy, 2, 1), Color(0.95, 0.91, 0.82, 0.5))
	var f := 22.0                                                     # the top corner, folded over: the page shows behind it
	ci.draw_colored_polygon(PackedVector2Array([Vector2(w - f, 0), Vector2(w + 1, 0), Vector2(w + 1, f + 1)]), Color("f3e8cc"))
	ci.draw_colored_polygon(PackedVector2Array([Vector2(w - f, 0), Vector2(w, f), Vector2(w - f, f)]), Color("d1c5ad"))
	ci.draw_colored_polygon(PackedVector2Array([Vector2(w - f + 2, 2), Vector2(w - 3, f - 1), Vector2(w - f + 2, f - 1)]), Color("e6e0d2"))
	for k in int(f): ci.draw_rect(Rect2(w - f + k, k, 1, 1), Color("59483c"))

static func edge(ci: CanvasItem, card: Dictionary, w: float, h: float) -> void:
	## Laid over the border last: a rough cut leaves a furred corner and a nick or two in the edge.
	if step(card, 3) > -2: return
	var r := _rng(card, 33); var core := Color("efe6d0"); var c := r.randi() % 4; var cx := 0.0 if c % 2 == 0 else w - 1.0; var cy := 0.0 if c < 2 else h - 1.0; var sx := 1.0 if c % 2 == 0 else -1.0; var sy := 1.0 if c < 2 else -1.0
	for i in 4:
		for j in 4 - i: ci.draw_rect(Rect2(cx + sx * i, cy + sy * j, 1, 1), Color(core, 0.95 if i + j < 2 else 0.6))
	for k in 3:
		var along := r.randf_range(12.0, h - 14.0)
		ci.draw_rect(Rect2(0.0 if r.randf() < 0.5 else w - 1.0, roundf(along), 1, 2), Color(core, 0.8))
