class_name WorkTan
extends WorkGame
## Tanning by hand, seen from above. First the hide is scraped clean on the beam: long, steady strokes with the scraper, and no
## going back over what is already clean, which thins the leather. A stroke can start off the hide. Then it is laced into the frame: pull each
## peg out along its cord and let go on the ring; it slips back a little, onto the gold mark.

const HIDE := Rect2(96, 62, 200, 150)     # the box the hide lies in
const CW := 5.0                           # one patch of hide
const NX := 40
const NY := 30
const FAST := 300.0                       # faster than this and the scraper skips
var flesh := {}                 # patch -> what is still on it, 0 to 1
var thin := 0.0                 # how much clean hide was scraped again
var total := 0
var scraping := false
var skip_t := 0.0
var cords := []                 # each lacing cord: {at, dir, pull, want, done, sc}
var grab := -1
var run := 0.0                  # how far the scraper went this frame
var pace := 0.0                 # how fast it is going, pixels a second
const SLIP := 0.12
# 1.7.2: a better Tannery has a better blade, and draws more cords at a pull: the knife by hand; a long two-handed scraper and cords tied in pairs;
# a roller of blades as wide as half the hide, and one peg that draws all four
const HIDES := {"leather": "", "scaleleather": "leaf_dark", "drakeleather": "cloth_red", "frostleather": "ice"}
var wide := 2                   # how many patches the blade reaches each side of the hand
var link := 1                   # how many cords one pull draws
var bump := 0.0
var spin := 0.0

func _in_hide(ix: int, iy: int) -> bool:
	## The shape of a hide: a broad body, four legs and a neck.
	var u := (float(ix) + 0.5) / NX * 2.0 - 1.0; var v := (float(iy) + 0.5) / NY * 2.0 - 1.0
	if u * u / 0.46 + v * v / 0.42 < 1.0: return true
	var p := Vector2(absf(u), absf(v))                                                                  # the four legs, each a rounded strip out to a corner
	if _seg(p, Vector2(0.42, 0.36), Vector2(0.8, 0.8)) < 0.17: return true
	if _seg(Vector2(u, v), Vector2(-0.6, 0.0), Vector2(-0.88, 0.0)) < 0.2: return true                  # the neck
	return _seg(Vector2(u, v), Vector2(0.6, 0.0), Vector2(0.93, 0.0)) < 0.07                            # the tail
func _seg(p: Vector2, a: Vector2, b: Vector2) -> float:
	var t := clampf((p - a).dot(b - a) / (b - a).length_squared(), 0.0, 1.0); return p.distance_to(a.lerp(b, t))

var art: FieldArt                # 0.92.9: the flesh on the hide, drawn as pixel art over the clean skin (src/field_art.gd)

func begin() -> void:
	view = "top"; steps = ["Scrape the hide clean", "Tie it into the frame"]; hint = "Hold and drag the scraper over the hide in long, steady strokes."
	wide = [2, 4, 8][clampi(tier, 1, 3) - 1]; link = [1, 2, 4][clampi(tier, 1, 3) - 1]
	tool_note = "" if batch <= 1 else ("A long scraper and paired cords: %d batches at a time." if tier == 2 else "A roller of blades: %d batches at a time.") % batch
	# 0.92.9: the hide is drawn (art_src/art96_work.py): a patch is part of it where the drawing covers most of the patch
	var fl3 := FieldArt.from_texture(spr_tex("hide_fl3"), spr_rect("hide_fl3")); var aw := spr_rect("hide_fl3").size.x
	art = FieldArt.new(NX * int(CW), NY * int(CW), int(CW), PackedFloat32Array([0.04, 0.36, 0.68]), 0.22, 6.0, rng.randi())
	art.fills = [FieldArt.from_texture(spr_tex("hide_fl1"), spr_rect("hide_fl1")), FieldArt.from_texture(spr_tex("hide_fl2"), spr_rect("hide_fl2")), fl3]
	art.inside.resize(fl3.size() / 4)
	for i in art.inside.size(): art.inside[i] = 1 if fl3[i * 4 + 3] > 0 else 0
	art.lit = [P("leather", 4), P("leather", 4), P("leather", 4)]; art.dark = [P("leather", 2), P("leather", 1), P("leather", 1)]; art.step_dark = [null, P("leather", 2), P("leather", 1)]
	for iy in NY:
		for ix in NX:
			var n := 0
			for yy in int(CW):
				for xx in int(CW): n += 1 if fl3[((iy * int(CW) + yy) * aw + ix * int(CW) + xx) * 4 + 3] > 0 else 0
			if n >= 10: flesh[Vector2i(ix, iy)] = 1.0
	for iy in NY:
		for ix in NX: _art_cell(Vector2i(ix, iy))
	art.redraw_all()
	total = flesh.size()
	for c in [[Vector2(-1, -1), 0], [Vector2(1, -1), 1], [Vector2(1, 1), 2], [Vector2(-1, 1), 3]]:
		var d: Vector2 = (c[0] as Vector2).normalized()
		cords.append({"at": HIDE.get_center() + Vector2(c[0].x * 78.0, c[0].y * 58.0), "dir": d, "pull": 0.0, "want": rng.randf_range(0.5, 0.82), "done": false, "sc": 0.0})

func clean() -> float:
	var left := 0.0
	for k in flesh: left += float(flesh[k])
	return 1.0 - left / maxf(1.0, float(total))
func _peg(c: Dictionary) -> Vector2: return (c.at as Vector2) + (c.dir as Vector2) * (14.0 + 44.0 * float(c.pull))

func press(p: Vector2) -> void:
	if step == 0: scraping = true; Sfx.play("grab", 0.3)      # 0.87.0: start anywhere, off the hide too, so a stroke can run its whole length; only the hide under the blade is scraped
	elif step == 1:
		for i in cords.size():
			if not cords[i].done and p.distance_to(_peg(cords[i])) < 16.0: grab = i; Sfx.play("grab", 0.4)
func release(_p: Vector2) -> void:
	scraping = false
	if grab >= 0:
		var c: Dictionary = cords[grab]; grab = -1
		if float(c.pull) < 0.2: c.pull = 0.0; return                                                    # barely touched: nothing is tied off
		c.pull = maxf(0.0, float(c.pull) - SLIP); c.done = true; c.sc = near(float(c.pull), float(c.want), 0.035 * ease, 0.16); thump(1.5); bump = 1.0
		for o in _tied(c):
			o.done = true; o.sc = c.sc
		mark("Cord %d" % (scores.size()), float(c.sc)); word(float(c.sc), "Tight", "Close enough", "Too tight" if float(c.pull) > float(c.want) else "Loose", _peg(c) + Vector2(0, -10)); Sfx.play("clack", 0.4)
		var all := true
		for k in cords: all = all and bool(k.done)
		if all: hint = "Tied."; wrap_up(1.0)

func _tied(c: Dictionary) -> Array:
	## The cords drawn along with this one: the one across from it, or all of them.
	var i := cords.find(c)
	return [] if link == 1 else ([cords[(i + 2) % 4]] if link == 2 else cords.filter(func(o): return o != c))
func moved(p: Vector2, rel: Vector2) -> void:
	if step == 0 and scraping and held:
		run += rel.length()
		if pace > FAST * ease: skip_t = 0.5; say("Too fast. The scraper is skipping. Use slow, steady strokes."); return
		if rel.length() < 0.2: return
		var n := int(ceil(rel.length() / 2.0))                                                             # everything the blade crossed since the last move, not only where it is now
		for i in n:
			var q := p - rel + rel * (float(i + 1) / float(n))
			var ix := int(floor((q.x - HIDE.position.x) / CW)); var iy := int(floor((q.y - HIDE.position.y) / CW))
			for dy in range(-wide, wide + 1):                                                                   # the blade is five patches wide or more
				var k := Vector2i(ix, iy + dy)
				if not flesh.has(k): continue
				var take := (rel.length() / float(n)) / 3.6                                                 # one steady stroke cleans what it crosses
				if float(flesh[k]) <= 0.0: thin += take * 0.0004
				else:
					flesh[k] = maxf(0.0, float(flesh[k]) - take); _art_near(k)
					if rng.randf() < 0.03: offcuts(q + Vector2(0, dy * CW), 1, "leather", 3, 0.4)
		if skip_t <= 0.0: say("Use long, steady strokes. Don't go over the clean parts again.")
	elif step == 1 and grab >= 0 and held:
		var c: Dictionary = cords[grab]; c.pull = clampf((p - (c.at as Vector2)).dot(c.dir as Vector2) / 44.0 - 14.0 / 44.0, 0.0, 1.0)
		for o in _tied(c): o.pull = clampf(float(c.pull) * float(o.want) / float(c.want), 0.0, 1.0)
		if float(c.pull) >= 1.0: c.done = true; c.sc = 0.0; mark("Cord %d" % scores.size(), 0.0); pop("Torn", _peg(c), RED); Sfx.play("fumble", 0.5); grab = -1; _tied(c).map(func(o): o.done = true)

func tick(dt: float) -> void:
	bump = maxf(0.0, bump - dt * 5.0); spin += run * 0.12
	skip_t = maxf(0.0, skip_t - dt); pace = lerpf(pace, run / maxf(0.001, dt), 0.5); run = 0.0
	if step == 0 and ending < 0.0 and clean() >= 0.97:
		var sc := clampf(1.0 - thin, 0.0, 1.0); mark("Scraping", sc); word(sc, "Clean", "Clean, slightly thin", "Scraped too thin", HIDE.get_center()); scraping = false
		for k in flesh: flesh[k] = 0.0
		art.vals.fill(0.0); art.redraw_all()
		next_step("Drag each peg out along its cord and let go on the ring.")
	if step == 1 and ending < 0.0:
		var all := true
		for k in cords: all = all and bool(k.done)
		if all: hint = "Tied."; wrap_up(1.0)

func paint() -> void:
	## 0.92.0: the hide from above, on the oak scraping beam and then laced into its frame: the clean skin pale, the rough layer still on it in
	## three brown tones (thick, less, a last film; 0.92.9: drawn, no fat, no red), its edge outlined; the scraper in your hand; the cords, their pegs and the rings where
	## each is to be let go.
	var c0 := HIDE.get_center()
	if step == 0:                                                                                           # the beam it lies over
		shadow_r(HIDE.position.x - 10, HIDE.position.y - 4, HIDE.size.x + 28, HIDE.size.y + 20, 0.3)
		blk(HIDE.position.x - 14, HIDE.position.y - 10, HIDE.size.x + 28, HIDE.size.y + 20, "bark_dark", 2, true)      # 0.92.9: dark weathered oak, so the brown of the hide stands out on it
		for k in 5: R(HIDE.position.x - 10, HIDE.position.y - 4 + k * 36, HIDE.size.x + 20, 1, P("bark_dark", 1))
	else:                                                                                                   # the frame, and the cords out to it
		# 0.92.9: four round poles, their shadows on the boards, lashed together at the corners with cord
		var fx0 := HIDE.position.x - 50; var fy0 := HIDE.position.y - 44; var fw := HIDE.size.x + 100; var fh := HIDE.size.y + 88
		for sh in [true, false]:
			var o := Vector2(2, 3) if sh else Vector2.ZERO
			if sh:
				for r in [Rect2(fx0, fy0, fw, 8), Rect2(fx0, fy0 + fh - 8, fw, 8), Rect2(fx0, fy0, 8, fh), Rect2(fx0 + fw - 8, fy0, 8, fh)]: R(r.position.x + o.x, r.position.y + o.y, r.size.x, r.size.y, Color(P("shadow", 0), 0.3))
				continue
			cylv(fx0, fy0 - 3, 8, fh + 6, "bark", 3); cylv(fx0 + fw - 8, fy0 - 3, 8, fh + 6, "bark", 3)
			cylh(fx0 - 3, fy0, fw + 6, 8, "bark", 3); cylh(fx0 - 3, fy0 + fh - 8, fw + 6, 8, "bark", 3)
		if tier >= 2:                                                                                           # 1.7.2: a better frame has iron at its corners, the best one a brass wheel that winds all four cords
			for q in [Vector2(fx0 - 4, fy0 - 4), Vector2(fx0 + fw - 14, fy0 - 4), Vector2(fx0 - 4, fy0 + fh - 14), Vector2(fx0 + fw - 14, fy0 + fh - 14)]: blk(q.x, q.y, 18, 18, "iron" if tier == 2 else "brass", 3); rivet(q.x + 3, q.y + 3, "steel"); rivet(q.x + 13, q.y + 13, "steel")
		else: for q in [Vector2(fx0, fy0), Vector2(fx0 + fw - 8, fy0), Vector2(fx0, fy0 + fh - 8), Vector2(fx0 + fw - 8, fy0 + fh - 8)]:
			for k in 3: R(q.x - 1 + k * 3, q.y - 1, 2, 10, P("straw", 2)); R(q.x - 1 + k * 3, q.y - 1, 1, 10, P("straw", 4))      # the lashing: turns of cord crossing the joint
	# 0.92.9: the hide as a drawing: the clean skin, and the flesh still on it over that (FieldArt). Laced, each leg is drawn out toward its
	# peg as far as its cord pulls it, the body over the legs' roots
	var hp := HIDE.position
	if step == 0:
		spr("hide_clean", hp.x + 2, hp.y + 3, Color(P("shadow", 0), 0.35)); _skin("hide_clean", hp); art.update(); draw_texture(art.tex, hp)
	else:
		for pass_ in 2:                                                                              # its shadow on the boards first, then the skin
			var sh := Vector2(2, 3) if pass_ == 0 else Vector2.ZERO; var md := Color(P("shadow", 0), 0.3) if pass_ == 0 else Color.WHITE
			for i in cords.size():
				var c: Dictionary = cords[i]; var st := Vector2(signf((c.dir as Vector2).x), signf((c.dir as Vector2).y))
				for j in _reach(c) + 1: _skin("hide_leg%d" % i, hp + sh + st * j, md)
			_skin("hide_core", hp + sh, md)
	if step == 0:
		_pict(Vector2(316, 82), false); bar_h(326, 78, 60, clean(), P("leaf", 4)); _pict(Vector2(316, 118), true); bar_h(326, 114, 60, clampf(thin * 4.0, 0.0, 1.0), P("cloth_red", 3))
		var sp := mouse; var on := scraping and held                                                           # the scraper: a blade between two handles
		if HIDE.grow(40).has_point(sp):
			var lift := 0.0 if on else 2.0                                                                 # 0.92.9: the fleshing knife, drawn; lifted off the hide until it bears down
			if tier == 1: spr_c("scraper", sp + Vector2(2 + lift, 3 + lift), Color(P("shadow", 0), 0.35)); spr_c("scraper", sp - Vector2(lift, lift) * 0.5)
			else: _blade(sp - Vector2(lift, lift) * 0.5)
			if on: var hy := 14.0 if tier == 1 else (wide * CW + 6.0)
			if skip_t > 0.0: ring(sp.x, sp.y, 16, 2, P("cloth_red", 3))                                        # too fast: it skips
		if not on and clean() < 0.02: arrow(Vector2(HIDE.position.x + 20, HIDE.position.y - 14), Vector2(HIDE.end.x - 20, HIDE.position.y - 14))
	else:
		for i in cords.size():
			var c: Dictionary = cords[i]; var pg := _peg(c); var a: Vector2 = c.at; var d: Vector2 = c.dir; var tip := a + Vector2(signf(d.x), signf(d.y)) * _reach(c)
			var m := a + d * (14.0 + 44.0 * float(c.want))
			if not c.done:                                                   # 0.87.0: the cord's track, and a ring on it where to let go: the peg slips back from there onto the gold mark
				var rel := a + d * (14.0 + 44.0 * minf(0.97, float(c.want) + SLIP)); var on := grab == i and absf(float(c.pull) - (float(c.want) + SLIP)) <= 0.035 * ease
				for k in 12: var t0 := 14.0 + 50.0 * k / 12.0; line(a + d * t0, a + d * (t0 + 2.0), 1, Color(P("ui_paper", 3), 0.4))
				line(a + d * (14.0 + 44.0 * (float(c.want) + SLIP - 0.035 * ease)), a + d * (14.0 + 44.0 * (float(c.want) + SLIP + 0.035 * ease)), 7, Color(P("leaf", 4), 0.55 if on else 0.3))
				var pr := 8.0 + (0.0 if on else 1.5 * sin(age * 5.0)); var over: bool = grab == i and float(c.pull) > float(c.want) + SLIP + 0.035 * ease
				ring(rel.x, rel.y, pr, 2, P("leaf", 5) if on else (P("cloth_red", 3) if over else P("ui_paper", 3)))
				if grab == i and not on and not over: arrow(pg + d * 6.0, pg + d * 20.0)             # further out
			line(m + d.orthogonal() * 7.0, m - d.orthogonal() * 7.0, 2, P("gold", 4) if not c.done else P("brass", 1))
			line(tip + Vector2(1, 2), pg + Vector2(1, 2), 1, Color(P("shadow", 0), 0.3)); line(tip, pg, 1, P("straw", 4)); line(pg, a + d * 70.0, 1, P("straw", 2))
			var pc: String = ("leaf" if float(c.sc) >= 0.85 else ("gold" if float(c.sc) >= 0.5 else "cloth_red")) if c.done else ("gold" if grab == i else "wood")
			ballm(pg.x, pg.y, 6, pc, 3); disc(pg.x, pg.y, 2, P("ink", 0))
		if grab < 0 and scores.size() == 1:
			for c2 in cords:
				if not c2.done: cue_ring(_peg(c2), 10.0); break

func _art_cell(k: Vector2i) -> void:
	## 0.92.9: what the drawing is told about a patch: its flesh, or for a patch just off the hide, the most flesh next to it (so the
	## flesh reaches right to the hide's edge instead of thinning out against the bare board).
	if flesh.has(k): art.set_xy(k.x, k.y, float(flesh[k])); return
	var best := 0.0
	for dy in [-1, 0, 1]:
		for dx in [-1, 0, 1]:
			var q := k + Vector2i(dx, dy)
			if flesh.has(q): best = maxf(best, float(flesh[q]))
	art.set_xy(k.x, k.y, best)
func _art_near(k: Vector2i) -> void:
	for dy in [-1, 0, 1]:
		for dx in [-1, 0, 1]: _art_cell(k + Vector2i(dx, dy))

func _reach(c: Dictionary) -> int:
	## 0.92.9: how many pixels a leg is drawn out toward its peg, each way.
	return int(roundf(7.0 * float(c.pull)))

func _pict(c: Vector2, thinned: bool) -> void:
	## 0.92.0: a small hide, for the gauges: clean, and (with a red slash) scraped too thin. 0.92.9: drawn.
	spr_c("hide_icon", c)
	if thinned: line(c + Vector2(-5, 4), c + Vector2(5, -4), 2, P("cloth_red", 3))

func _blade(p: Vector2) -> void:
	## The long scraper of the second Tannery, and the roller of blades of the third.
	var hh := wide * CW + 3.0; shadow_r(p.x - 4, p.y - hh, 13, hh * 2.0 + 4, 0.35)
	if tier == 2:
		blk(p.x - 5, p.y - hh, 11, hh * 2.0, "steel", 3); R(p.x - 5, p.y - hh, 2, hh * 2.0, P("steel", 5)); R(p.x + 3, p.y - hh + 2, 1, hh * 2.0 - 4, P("steel", 1))
	else:
		cylv(p.x - 8, p.y - hh, 16, hh * 2.0, "steel", 3)
		for k in 5:
			var o := fposmod(k * 6.4 + spin * 4.0, 16.0)
			for j in int(hh * 2.0 / 4.0): R(p.x - 8 + fposmod(o + j * 1.2, 16.0), p.y - hh + j * 4, 2, 4, P("steel", 5) if o < 8.0 else P("steel", 1))
	for sy in [-1.0, 1.0]: blk(p.x - 6, p.y + sy * (hh + 6) - 6, 12, 13, "wood", 3, true); R(p.x - 5, p.y + sy * hh - 1, 10, 3, P("brass", 3))

static var _skins := {}
func _skin(name: String, at_: Vector2, mod := Color.WHITE) -> void:
	## 1.7.2: a piece of the hide, in the color of the leather being made: brown, green scale, red drake or pale frost.
	var ramp := String(HIDES.get(String(opts.get("leather", "leather")), ""))
	if ramp == "": spr(name, at_.x, at_.y, mod); return
	var key := name + ramp
	if not _skins.has(key):
		var r := spr_rect(name); var im: Image = spr_tex(name).get_image(); if im.is_compressed(): im.decompress()
		im = im.get_region(r); im.convert(Image.FORMAT_RGBA8); var n := top_step(ramp)
		for y in im.get_height():
			for x in im.get_width():
				var c := im.get_pixel(x, y)
				if c.a > 0.1: var l := c.get_luminance(); im.set_pixel(x, y, Color(P(ramp, clampi(int(roundf(l * 1.75 * n)), 0, n)), c.a))
		_skins[key] = ImageTexture.create_from_image(im)
	var o := _off(_meta[model(name)]); draw_texture(_skins[key], (at_ + o).round(), mod)

func prize(c: Vector2) -> Vector2:
	var ramp := String(HIDES.get(String(opts.get("leather", "leather")), "")); if ramp == "": ramp = "leather"
	return show_leather(c, ramp)
