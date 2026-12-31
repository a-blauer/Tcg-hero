class_name WorkRestore
extends WorkGame
## 0.88.0: Restoring a worn card by hand at the Restoration Table, seen from above. The card itself lies on the bench, drawn just as the
## game draws it everywhere else, with its wear laid over it: dust, bends, tears and faded spots. No two cards are worn alike, and the same
## card is always worn the same way: the wear grows from the card's own number.
##   1. Clean: wipe the dust off with a soft cloth. Scrub one place too long and its ink starts to lift.
##   2. Flatten: press on each bend with the bone folder and push down until it lies flat. Too little and it springs back; too much dents it.
##   3. Mend: trace each tear and crease from its gold dot with the glue brush. The closer to the line, the cleaner the mend.
##   4. Touch up: dip the brush in the ink that matches the picture around a faded spot, then dab the middle of the spot.
## A loupe at the side shows what is under the hand three times larger.
## 2.0.1: A damaged card out of the ground (card.old) lies there face up, caked in dirt (Crust): nobody can tell what it is until the dirt comes off, and wiping it off
## is how you find out. The rest is done to the card itself, as with any other. (In 2.0.0 it lay face down and only its back was ever cleaned.)
## 2.0.1: Leave halfway and the card stays as it is, down to where the dirt still lies (pack, unpack); a worker's share of the work is there too (ahead): HalfDone.

const CW := 136                 # the card, as large as the card page shows it
const CH := 226
const CP := Vector2(34, 18)     # its top left corner on the bench
const GW := 68                  # the dust is kept in cells of 2 by 2 pixels
const GH := 113
const CLOTH_R := 14.0
const PRESS_SPAN := 72.0        # how far the folder is pushed for full pressure
const LOUPE := Vector2(296, 134)
const LOUPE_R := 46.0
const WELLS := [Vector2(230, 46), Vector2(274, 46), Vector2(318, 46), Vector2(362, 46)]
const TRAY := Rect2(196, 210, 190, 40)
const WELL_R := 14.0
const DUST := Color("6e6150")
const WASH := Color("f4ecd8")

var card_inst := {}
var vp: SubViewport             # the card with its wear on it, drawn once a frame into a picture the bench lays down and the loupe enlarges
var cv: CardView
var layer: Control
var plain_vp: SubViewport       # the card as printed, with no wear: the touch-up inks are matched to it
var wr := RandomNumberGenerator.new()
var grime := PackedFloat32Array()
var wear := PackedFloat32Array()
var shade := PackedFloat32Array()
var g_img: Image                # the dust
var g_tex: ImageTexture
var w_img: Image                # 0.92.9: the pale wash where the ink was scrubbed thin, in a picture of its own under the dust, so the dust can fade off by itself
var w_tex: ImageTexture
var g_dirty := false
var dust0 := 1.0
var picked := 0.0               # how much dust the cloth has taken up
var wiping := false
var rub_t := 0.0
var warn_t := 0.0
var wore := false
var settle_t := 0.0
var faded_n := 0
var puff := -1.0                # the last of the dust brushing off
var ridges := []                # {y, h, w, need, rest, live, done}
var pressing := -1
var press_at := Vector2.ZERO
var press_off := 0.0
var pressure := 0.0
var tick_q := 0
var tears := []                 # {pts, kind, prog, dev, seen, done, t}
var tracing := -1
var off_t := 0.0
var spots := []                 # {p, r, rows, col, inks, right, near, done, got, sc, pos, own}
var smudges := []
var ink := -1                   # which well the brush was last dipped in, -1 for a dry brush
var sampled := false
var plain_img: Image = null
var cands := []                 # likely places for a faded spot: [where, how big]
var spot_n := 2
var motes := []                 # [pos, vel, life, colour, size]
var step_sc := []
var reveal := -1.0
var said_worth := false
var crust: ColorRect = null     # the dirt on a damaged card, and how thick it lies, for the shader
var thick := PackedByteArray()
var thick_img: Image
var thick_tex: ImageTexture
var crumbs := []                # what has come off it and lies round it on the bench: [where, how fast, how large, which brown, seconds under way]
var crumble_t := 0.0
var found := -1.0               # when the card came to light

func begin() -> void:
	view = "top"; steps = ["Clean", "Flatten", "Mend", "Touch up"]
	card_inst = opts.get("card", {}); tool_note = ""
	wr.seed = hash([int(card_inst.get("uid", 1)), int(card_inst.get("art", 0)), "wear"])
	_views(); _dust(); _bends(); _tears(); _spots()
	hint = _hint_for(0)
	if card_inst.has("uid"): G.restoring = int(card_inst.uid)            # a worker at the same table leaves this one alone
	var hf = card_inst.get("half")
	if hf is Dictionary: unpack(hf.get("h", {})); ahead(HalfDone.of(card_inst)); if step > 0: hint = _hint_for(step)
	_keep(true)
	if is_old() and step == 0:
		for i in 34:                                                     # some of the dirt has come off on the bench already
			var on_side := rng.randf() < CH / float(CW + CH); var off := rng.randf_range(1.0, 9.0) * rng.randf_range(0.4, 1.0); var u := rng.randf()
			var c := CP + (Vector2(-off if rng.randf() < 0.5 else CW + off, u * CH) if on_side else Vector2(u * CW, -off if rng.randf() < 0.35 else CH + off)); crumbs.append([c, Vector2.ZERO, 1 + rng.randi() % 3, 2 + rng.randi() % 3, 1.0])
func _exit_tree() -> void:
	if not over: _keep(false)
	if G.restoring == int(card_inst.get("uid", -2)): G.restoring = -1

# ------------------------------------------------------------------ 2.0.1: how far it has come
func _hint_for(s: int) -> String:
	return [("Wipe the dust off with the cloth. Don't scrub one spot." if not is_old() else "Wipe off the dirt to see which card it is."), "Press on a bend and drag down until it lies flat.", "Trace each tear from its gold dot with the glue brush.", "Point at each ink to preview it on the spot. Dip in the match."][clampi(s, 0, 3)]
func progress() -> float:
	## How far the card has come, 0 to 1: a quarter for each step.
	var part := 0.0
	match step:
		0: part = clampf((1.0 - _dust_left()) / (1.0 - DUST_DONE), 0.0, 0.99)
		1: part = float(ridges.filter(func(r): return bool(r.done)).size()) / maxf(1.0, ridges.size())
		2: for t in tears: part += (1.0 if bool(t.done) else clampf(float(t.prog) / maxf(1.0, (t.pts as PackedVector2Array).size()), 0.0, 0.99)) / maxf(1.0, tears.size())
		3: part = float(spots.filter(func(s): return bool(s.done)).size()) / maxf(1.0, spots.size())
		_: return 1.0
	return (step + part) * 0.25
var kept_t := 0.0
func _keep(here: bool) -> void:
	## Puts what has been done with the card. here: it is still in your hands.
	if not opts.has("keep") or ending >= 0.0 and over: return
	var p := progress(); (opts.keep as Callable).call(p if p > 0.004 else 0.0, {"hold": float(G.state.time) if here else 0.0, "h": pack() if p > 0.004 else {}}); kept_t = 0.0
static func _squeeze(a: PackedFloat32Array) -> String:
	var b := PackedByteArray(); b.resize(a.size())
	for i in a.size(): b[i] = int(clampf(a[i], 0.0, 1.0) * 255.0)
	return Marshalls.raw_to_base64(b.compress(FileAccess.COMPRESSION_DEFLATE))
static func _swell(s, n: int) -> PackedFloat32Array:
	var out := PackedFloat32Array(); if not s is String or s == "" or (s as String).length() > 24000: return out
	var raw := Marshalls.base64_to_raw(s); if raw.is_empty(): return out
	var b := raw.decompress(n, FileAccess.COMPRESSION_DEFLATE); if b.size() != n: return out
	out.resize(n); for i in n: out[i] = b[i] / 255.0
	return out
func pack() -> Dictionary:
	var h := {"st": step, "sc": scores.duplicate(true), "ss": step_sc.duplicate(), "fn": faded_n, "r": [], "t": []}
	if step == 0: h["g"] = _squeeze(grime)
	for w in wear: if w > 0.05: h["w"] = _squeeze(wear); break
	for r in ridges: h.r.append([snappedf(float(r.live), 0.01), bool(r.done), snappedf(float(r.sc), 0.001)])
	for t in tears: h.t.append([int(t.prog), snappedf(float(t.dev), 0.01), snappedf(float(t.seen), 0.01), bool(t.done), snappedf(float(t.sc), 0.001)])
	if step > 0:                                                         # which spots are faded was read off the picture as the dust came off: they stay the same ones
		h["s"] = spots.map(func(s): return {"p": [s.p.x, s.p.y], "r": s.r, "rows": s.rows, "col": (s.col as Color).to_html(false), "inks": s.inks.map(func(c): return (c as Color).to_html(false)), "right": s.right, "near": s.near, "done": s.done, "got": (s.got as Color).to_html(false), "ink": int(s.get("ink", -1)), "sc": s.sc, "pos": s.pos, "own": s.own, "dab": [s.get("dab", s.p).x, s.get("dab", s.p).y]})
		h["m"] = smudges.map(func(m): return [m[0].x, m[0].y, (m[1] as Color).to_html(false)]); h["real"] = sampled
	return h
func unpack(h) -> void:
	## Sets the card out as it was left. Everything is checked: it may have come from a friend's game.
	if not h is Dictionary or not h.has("st"): return
	var st := clampi(int(h.st), 0, 3); step = st; faded_n = maxi(0, int(h.get("fn", 0)))
	scores = []; step_sc = []
	for s in h.get("sc", []): if s is Array and s.size() >= 2 and scores.size() < 4: scores.append([String(s[0]), clampf(float(s[1]), 0.0, 1.0)])
	for v in h.get("ss", []): if step_sc.size() < 4: step_sc.append(clampf(float(v), 0.0, 1.0))
	var g := _swell(h.get("g", ""), GW * GH); var w := _swell(h.get("w", ""), GW * GH)
	for i in grime.size(): grime[i] = (g[i] if not g.is_empty() else grime[i]) if st == 0 else 0.0; wear[i] = w[i] if not w.is_empty() else 0.0
	if st > 0: puff = 1.0
	_all_px()
	var rs: Array = h.get("r", []); for i in mini(rs.size(), ridges.size()): var r: Dictionary = ridges[i]; var q: Array = rs[i]; if q.size() >= 3 and bool(q[1]): r.done = true; r.live = clampf(float(q[0]), -4.0, 8.0); r.rest = r.live; r.sc = clampf(float(q[2]), 0.0, 1.0)
	var ts: Array = h.get("t", []); for i in mini(ts.size(), tears.size()):
		var t: Dictionary = tears[i]; var q: Array = ts[i]; if q.size() < 5: continue
		t.prog = clampi(int(q[0]), 0, (t.pts as PackedVector2Array).size() - 1); t.dev = maxf(0.0, float(q[1])); t.seen = maxf(0.0, float(q[2])); t.done = bool(q[3]); t.sc = clampf(float(q[4]), 0.0, 1.0); t.t = 9.0
	if st > 0 and h.get("s") is Array and not (h.s as Array).is_empty() and (h.s as Array).size() <= 6:
		var out := []; var v2 := func(a) -> Vector2: return Vector2(clampf(float(a[0]), 0.0, CW), clampf(float(a[1]), 0.0, CH))
		for s in h.s:
			var inks: Array = (s.inks as Array).map(func(c): return Color.from_string(String(c), Color.GRAY))
			if inks.size() != 4: return
			out.append({"p": v2.call(s.p), "r": clampf(float(s.r), 3.0, 12.0), "rows": s.rows, "col": Color.from_string(String(s.col), Color.GRAY), "inks": inks, "right": clampi(int(s.right), 0, 3), "near": clampi(int(s.near), 0, 3), "done": bool(s.done), "got": Color.from_string(String(s.got), Color.WHITE), "sc": clampf(float(s.sc), 0.0, 1.0), "pos": clampf(float(s.pos), 0.0, 1.0), "own": bool(s.own), "dab": v2.call(s.dab)})
			if int(s.ink) >= 0: out[-1]["ink"] = clampi(int(s.ink), 0, 3)
		spots = out; sampled = bool(h.get("real", false))
		for m in h.get("m", []): if smudges.size() < 12: smudges.append([v2.call(m), Color.from_string(String(m[2]), Color.GRAY)])
func ahead(p: float) -> void:
	## Whatever a worker has done to it since is done too: good work, whole steps of it, and as much of the next as they came to.
	while step < 3 and p >= (step + 1) * 0.25 - 0.001: _staff_does(1.0)
	var part := clampf(p * 4.0 - step, 0.0, 0.99)
	if step < 4 and p > progress() + 0.004: _staff_does(part)
	if step == 3 and not spots.is_empty() and spots.all(func(s): return bool(s.done)): _all_touched()
func _staff_does(part: float) -> void:
	var all: bool = part >= 1.0
	match step:
		0:                                                                 # wiped clean from the top down
			for y in GH:
				if not all and (1.0 - _dust_left()) >= part * (1.0 - DUST_DONE): break
				for x in GW: grime[y * GW + x] = 0.0
			if all: puff = 1.0; mark("Clean", HalfDone.STAFF); step_sc.append(HalfDone.STAFF); _scrubbed_spots()
			_all_px()
		1:
			for i in ridges.size(): if (all or i < int(part * ridges.size() + 0.01)) and not bool(ridges[i].done): ridges[i].done = true; ridges[i].live = 0.0; ridges[i].rest = 0.0; ridges[i].sc = HalfDone.STAFF
			if all: _judge("Flatten", ridges)
		2:
			for i in tears.size():
				var t: Dictionary = tears[i]; var n: int = (t.pts as PackedVector2Array).size(); var f := clampf(part * tears.size() - i, 0.0, 1.0)
				if bool(t.done): continue
				if all or f >= 0.99: t.done = true; t.prog = n - 1; t.t = 9.0; t.sc = HalfDone.STAFF
				elif int(f * n) > int(t.prog): t.seen = float(t.seen) + f * n - int(t.prog); t.prog = int(f * n)
			if all: _judge("Mend", tears)
		3:
			for i in spots.size(): if i < int(part * spots.size() + 0.01) and not bool(spots[i].done): var s: Dictionary = spots[i]; s.done = true; s.ink = s.right; s.got = s.inks[s.right]; s.pos = 1.0; s.sc = HalfDone.STAFF; s.dab = s.p; s["staff"] = true
	if all and step < 3: step += 1
func _judge(name_: String, of: Array) -> void:
	var sum := 0.0; for o in of: sum += float(o.sc)
	mark(name_, sum / maxf(1.0, of.size())); step_sc.append(sum / maxf(1.0, of.size()))
func _all_px() -> void:
	for y in GH: for x in GW: _cell_px(x, y)
	g_dirty = true
func _all_touched() -> void:
	## The last spot is done.
	var sum := 0.0
	for o in spots: sum += float(o.sc)
	var s4 := clampf(sum / float(spots.size()) - 0.1 * smudges.size(), 0.0, 1.0); mark("Touch up", s4); step_sc.append(s4)
	hint = "Restored."; reveal = age; Sfx.play("infuse", 0.5); wrap_up(2.0)

# ------------------------------------------------------------------ the card and its wear, as one picture
func _views() -> void:
	vp = SubViewport.new(); vp.size = Vector2i(CW, CH); vp.transparent_bg = true; vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	vp.canvas_item_default_texture_filter = Viewport.DEFAULT_CANVAS_ITEM_TEXTURE_FILTER_NEAREST; add_child(vp)
	cv = CardView.new(); cv.hints = false; vp.add_child(cv); cv.show_card(card_inst)
	layer = Control.new(); layer.size = Vector2(CW, CH); layer.mouse_filter = Control.MOUSE_FILTER_IGNORE; vp.add_child(layer); layer.draw.connect(_wear_paint)
	plain_vp = SubViewport.new(); plain_vp.size = Vector2i(CW, CH); plain_vp.render_target_update_mode = SubViewport.UPDATE_ONCE
	plain_vp.canvas_item_default_texture_filter = Viewport.DEFAULT_CANVAS_ITEM_TEXTURE_FILTER_NEAREST; add_child(plain_vp)
	var pv := CardView.new(); pv.hints = false; plain_vp.add_child(pv); pv.show_card(card_inst); pv.set_process(false); pv.shine = 1.2      # held still, with no band of light across it

func is_old() -> bool: return bool(card_inst.get("old", false))
func _found() -> void:
	## The last of the dirt is off a damaged card: it can be read, and is named.
	found = age; var v := clampi(int(card_inst.v), 0, 4); Sfx.play(["card", "card", "reward", "tame_ok", "win"][v], 0.9)
	pop("%s %s" % ["Holo " + String(DB.RARITY[v]) if String(card_inst.get("finish", "")) == "holo" else String(DB.RARITY[v]), String(DB.species[card_inst.sp].name)], CP + Vector2(CW + 146.0, 50.0), (DB.RARITY_COL[v] as Color).lightened(0.35))

func _dust() -> void:
	## A coat of dust over the whole card, thick in places, with a darker smudge or two where it was handled.
	var nz := FastNoiseLite.new(); nz.seed = wr.randi(); nz.frequency = 0.05; nz.fractal_octaves = 2
	var smears := []
	for i in wr.randi_range(1, 3): smears.append([Vector2(wr.randf_range(8, GW - 8), wr.randf_range(10, GH - 10)), wr.randf_range(5, 11)])
	grime.resize(GW * GH); wear.resize(GW * GH); shade.resize(GW * GH); dust0 = 0.0
	for y in GH:
		for x in GW:
			var i := y * GW + x; var g := 0.62 + 0.42 * nz.get_noise_2d(x, y)
			for s in smears:
				var d := Vector2(x, y).distance_to(s[0]) / float(s[1])
				if d < 1.0: g += 0.45 * (1.0 - d)
			if x < 2 or y < 2 or x >= GW - 2 or y >= GH - 2: g += 0.2                      # dirt collects along the edges
			grime[i] = clampf(g, 0.3 if not is_old() else CAKED, 1.0); wear[i] = 0.0; shade[i] = nz.get_noise_2d(x * 3.0 + 99.0, y * 3.0); dust0 += grime[i]
	if is_old():
		thick.resize(GW * GH)
		for i in grime.size(): thick[i] = int(grime[i] * 255.0)
		thick_img = Image.create_from_data(GW, GH, false, Image.FORMAT_R8, thick); thick_tex = ImageTexture.create_from_image(thick_img)
		crust = Crust.over(int(card_inst.get("uid", 1)), thick_tex); crust.size = Vector2(CW, CH); vp.add_child(crust)
	g_img = Image.create(CW, CH, false, Image.FORMAT_RGBA8); w_img = Image.create(CW, CH, false, Image.FORMAT_RGBA8)      # 0.92.9: a pixel at a time, blended from the cells, so the drifts have smooth edges
	for y in GH:
		for x in GW: _cell_px(x, y)
	g_tex = ImageTexture.create_from_image(g_img); w_tex = ImageTexture.create_from_image(w_img)

func _cell_px(x: int, y: int) -> void:
	## One cell of the dust picture (its 2 x 2 pixels): the dust over it, and under that a pale wash where the ink has been scrubbed away.
	## 0.92.9: each pixel takes its dust from the four cells round it, blended, and sorts it into three thicknesses of one palette colour,
	## so the dust lies in soft drifts with clean edges instead of a patchwork of squares; the wash in two strengths of the paper's colour.
	if crust != null:                                                    # 2.0.1: the dirt on a damaged card is drawn by its shader, from how thick it lies
		var i0 := y * GW + x; thick[i0] = int(clampf(grime[i0], 0.0, 1.0) * 255.0)
		if wear[i0] <= 0.0 and wear[maxi(0, i0 - 1)] <= 0.0 and wear[mini(wear.size() - 1, i0 + 1)] <= 0.0: return
	for py in range(y * 2, mini(CH, y * 2 + 2)):
		for px in range(x * 2, mini(CW, x * 2 + 2)):
			var g := _blend(grime, px, py) if crust == null else 0.0; var w := _blend(wear, px, py)
			var ga := 0.0
			if g > 0.2: ga = 0.4 if g < 0.5 else (0.54 if g < 0.8 else 0.68)
			var wa := roundf(clampf((w - 0.45) / 0.55, 0.0, 1.0) * 2.0) / 2.0 * 0.72
			var gc := P("soil", 4) if g > 0.95 else P("soil", 5)
			g_img.set_pixel(px, py, Color(gc, ga) if ga > 0.0 else Color(0, 0, 0, 0)); w_img.set_pixel(px, py, Color(P("ui_paper", 3), wa) if wa > 0.0 else Color(0, 0, 0, 0))
func _blend(arr: PackedFloat32Array, px: int, py: int) -> float:
	var u := (px + 0.5) / 2.0 - 0.5; var v := (py + 0.5) / 2.0 - 0.5; var fu := floorf(u); var fv := floorf(v)
	var x0 := clampi(int(fu), 0, GW - 1); var y0 := clampi(int(fv), 0, GH - 1); var x1 := mini(x0 + 1, GW - 1); var y1 := mini(y0 + 1, GH - 1)
	var fx := clampf(u - fu, 0.0, 1.0); var fy := clampf(v - fv, 0.0, 1.0)
	return lerpf(lerpf(arr[y0 * GW + x0], arr[y0 * GW + x1], fx), lerpf(arr[y1 * GW + x0], arr[y1 * GW + x1], fx), fy)

func _bends() -> void:
	## Two or three bends across the card, each a ridge of its own height.
	var n := wr.randi_range(2, 3); var span := (CH - 60.0) / float(n)
	for k in n:
		var h := wr.randf_range(3.5, 7.0)
		ridges.append({"y": 30.0 + span * k + wr.randf_range(0.25, 0.75) * span, "h": h, "w": wr.randf_range(9.0, 15.0), "need": clampf(0.32 + (h - 3.5) / 3.5 * 0.4 + wr.randf_range(-0.05, 0.05), 0.3, 0.8), "rest": h, "live": h, "done": false, "sc": 0.0})

func _tears() -> void:
	## Two or three tears in from the edges, or creases across a corner, each on a side of its own.
	var sides := ["left", "right", "top", "bottom", "tl", "tr", "bl", "br"]
	for i in sides.size(): var j := wr.randi_range(0, sides.size() - 1); var t: String = sides[i]; sides[i] = sides[j]; sides[j] = t
	var n := wr.randi_range(2, 3); var used := {}; var any_tear := false
	for s in sides:
		if tears.size() >= n: break
		var corner: bool = String(s).length() == 2
		if corner and (used.has(String(s)[0]) or used.has(String(s)[1])): continue
		if corner and tears.size() == n - 1 and not any_tear: continue                       # at least one real tear on every card
		var pts := PackedVector2Array(); var kind := "crease" if corner else "tear"; var corner_at := Vector2.ZERO
		if corner:
			var a := wr.randf_range(18, 30); var b := wr.randf_range(18, 30)
			var p0 := Vector2(a if s[1] == "l" else CW - a, 1 if s[0] == "t" else CH - 1); var p1 := Vector2(1 if s[1] == "l" else CW - 1, b if s[0] == "t" else CH - b)
			pts = _line_pts([p0, p1]); corner_at = Vector2(0 if s[1] == "l" else CW, 0 if s[0] == "t" else CH)
			used[String(s)[0]] = true; used[String(s)[1]] = true
		else:
			var len := wr.randf_range(28, 44); var p0 := Vector2.ZERO; var dir := Vector2.ZERO
			match s:
				"left": p0 = Vector2(1, wr.randf_range(40, CH - 40)); dir = Vector2.RIGHT
				"right": p0 = Vector2(CW - 1, wr.randf_range(40, CH - 40)); dir = Vector2.LEFT
				"top": p0 = Vector2(wr.randf_range(30, CW - 30), 1); dir = Vector2.DOWN
				_: p0 = Vector2(wr.randf_range(30, CW - 30), CH - 1); dir = Vector2.UP
			dir = dir.rotated(wr.randf_range(-0.45, 0.45)); var keys := [p0]; var nk := int(len / 6.0)
			for k in nk: keys.append(p0 + dir * len * float(k + 1) / float(nk) + dir.orthogonal() * wr.randf_range(-2.6, 2.6) * (1.0 if k < nk - 1 else 0.4))
			pts = _line_pts(keys); used[String(s)[0]] = true; any_tear = true
		tears.append({"pts": pts, "kind": kind, "corner": corner_at, "prog": 0, "dev": 0.0, "seen": 0.0, "done": false, "t": 0.0, "sc": 0.0})

static func _line_pts(keys: Array) -> PackedVector2Array:
	## A line through the given points, a point about every pixel, so the hand can be followed along it.
	var out := PackedVector2Array([keys[0]])
	for k in range(1, keys.size()):
		var a: Vector2 = keys[k - 1]; var b: Vector2 = keys[k]; var n := maxi(1, int(a.distance_to(b)))
		for i in n: out.append(a.lerp(b, float(i + 1) / float(n)))
	return out

func _spots() -> void:
	## Two or three faded places in the picture, chosen from a few likely places once the picture can be read: where it has a color of its own.
	spot_n = wr.randi_range(2, 3); var tries := 0
	while cands.size() < 14 and tries < 160:
		tries += 1; var p := Vector2(wr.randf_range(22, CW - 22), wr.randf_range(38, 114)); var ok := true
		for c in cands: ok = ok and p.distance_to(c[0]) > 22.0
		if ok or cands.size() >= 9 and cands.all(func(c): return p.distance_to(c[0]) > 9.0): cands.append([p, wr.randf_range(5.5, 8.0)])
	for i in mini(spot_n, cands.size()): _add_spot(cands[i][0], cands[i][1], false)

func _pick_spots() -> void:
	## With the printed card to read: the likely places whose color is strongest and most even make the faded spots.
	var sc := []
	for c in cands:
		var m := _mode_at(c[0], c[1]); var col: Color = m[0]; var pt := _patch(c[0], c[1], col); var even: float = float(pt[2]) / (PI * float(c[1]) * float(c[1]))
		sc.append([minf(even, 1.0) * (0.15 + col.s * 1.6) * (1.0 if col.v > 0.18 and col.v < 0.92 else 0.25), c])      # a spot of real color makes a better match to find than grey or black
	sc.sort_custom(func(a, b): return float(a[0]) > float(b[0]))
	spots = spots.filter(func(o): return bool(o.own))
	for e in sc:
		if spots.filter(func(o): return not bool(o.own)).size() >= spot_n: break
		var ok := true
		for o in spots: ok = ok and (e[1][0] as Vector2).distance_to(o.p) > 24.0
		if ok: _add_spot(e[1][0], e[1][1], false)

func _mode_at(p: Vector2, r: float) -> Array:
	## The color most of a spot is painted in, and how much of the spot it covers: pixel art is laid in a few flat colors, and the ink is matched to one.
	var bins := {}; var tot := 0.0; var rr := r * 0.8
	for dy in range(-int(rr), int(rr) + 1):
		for dx in range(-int(rr), int(rr) + 1):
			var x := int(p.x) + dx; var y := int(p.y) + dy
			if dx * dx + dy * dy > rr * rr or x < 0 or y < 0 or x >= CW or y >= CH: continue
			var c := plain_img.get_pixel(x, y)
			if c.a < 0.5: continue
			var k := Vector3i(int(c.r * 15.0), int(c.g * 15.0), int(c.b * 15.0)); var b: Array = bins.get(k, [0, Color(0, 0, 0, 0)])
			b[0] = int(b[0]) + 1; b[1] = (b[1] as Color) + c; bins[k] = b; tot += 1.0
	var best := [0, Color("5a5660")]
	for k in bins:
		if int(bins[k][0]) > int(best[0]): best = bins[k]
	if int(best[0]) == 0: return [Color("5a5660"), 0.0]
	var cc: Color = (best[1] as Color) / float(best[0]); cc.a = 1.0
	return [cc, float(best[0]) / maxf(1.0, tot)]

func _patch(p: Vector2, r: float, col: Color) -> Array:
	## 1.7.0: the part of a round place that is all one color of the picture, in one piece: [rows of pixels from its middle, its middle, how
	## many pixels]. A spot used to fade whatever lay in the circle, two or three colors of it, with one ink to put it right.
	var open := {}; var ri := int(ceilf(r))
	for dy in range(-ri, ri + 1):
		for dx in range(-ri, ri + 1):
			var q := Vector2i(int(p.x) + dx, int(p.y) + dy)
			if dx * dx + dy * dy > r * r or q.x < 1 or q.y < 1 or q.x >= CW - 1 or q.y >= CH - 1: continue
			var c := plain_img.get_pixel(q.x, q.y)
			if c.a > 0.5 and absf(c.r - col.r) + absf(c.g - col.g) + absf(c.b - col.b) < 0.2: open[q] = true
	var best := []
	while not open.is_empty():
		var todo := [open.keys()[0]]; open.erase(todo[0]); var part := []
		while not todo.is_empty():
			var q: Vector2i = todo.pop_back(); part.append(q)
			for d in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
				if open.has(q + d): open.erase(q + d); todo.append(q + d)
		if part.size() > best.size(): best = part
	if best.is_empty(): return [[], p, 0]
	var mid := Vector2.ZERO; var by_y := {}
	for q in best: mid += Vector2(q); by_y[q.y] = by_y.get(q.y, []) + [q.x]
	mid = (mid / best.size()).round(); var rows := []
	for y in by_y:
		var xs: Array = by_y[y]; xs.sort(); var x0: int = xs[0]; var last: int = xs[0]
		for i in range(1, xs.size() + 1):
			if i == xs.size() or int(xs[i]) != last + 1: rows.append([y - int(mid.y), x0 - int(mid.x), last - x0 + 1]); x0 = int(xs[i]) if i < xs.size() else 0
			if i < xs.size(): last = int(xs[i])
	return [rows, mid, best.size()]

func _shape(s: Dictionary) -> void:
	## Gives a faded spot the shape of the one color it is in.
	if plain_img == null: return
	var pt := _patch(s.p, float(s.r) + 1.0, s.col)
	if int(pt[2]) >= 14: s.rows = pt[0]; s.p = pt[1]; s.r = clampf(sqrt(float(pt[2]) / PI) + 1.5, 5.0, 9.0)

func _add_spot(p: Vector2, r: float, own: bool) -> void:
	var rows := []; var ri := int(ceilf(r)); var sr := RandomNumberGenerator.new(); sr.seed = hash([wr.seed, int(p.x), int(p.y)])
	for dy in range(-ri, ri + 1):
		var hw := sqrt(maxf(0.0, r * r - dy * dy))
		var l := hw * sr.randf_range(0.75, 1.1); var rr := hw * sr.randf_range(0.75, 1.1)
		if l + rr >= 1.0: rows.append([dy, -l, l + rr])
	var col: Color = Color.from_hsv(sr.randf(), sr.randf_range(0.35, 0.7), sr.randf_range(0.4, 0.75)) if plain_img == null else _mode_at(p, r)[0]
	spots.append({"p": p, "r": r, "rows": rows, "col": col, "inks": [], "right": 0, "near": 1, "done": false, "got": Color.WHITE, "sc": 0.0, "pos": 0.0, "own": own})
	_shape(spots[spots.size() - 1]); _inks(spots[spots.size() - 1])

func _inks(s: Dictionary) -> void:
	## The four inks set out for a spot: the one that matches, one a shade off, and two that are plainly wrong, in no set order.
	var c: Color = s.col; var near_c := c.darkened(0.3) if c.v > 0.5 else c.lightened(0.3)
	var off1: Color; var off2: Color
	if c.s > 0.2: off1 = Color.from_hsv(fmod(c.h + 0.17, 1.0), c.s, c.v); off2 = Color.from_hsv(fmod(c.h + 0.52, 1.0), maxf(c.s, 0.4), clampf(c.v, 0.35, 0.8))
	else: off1 = Color.from_hsv(fmod(c.h + 0.6, 1.0), 0.5, clampf(c.v + 0.1, 0.3, 0.85)); off2 = Color.from_hsv(fmod(c.h + 0.1, 1.0), 0.55, clampf(1.0 - c.v, 0.25, 0.8))
	var all := [c, near_c, off1, off2]; var order := [0, 1, 2, 3]
	var r := RandomNumberGenerator.new(); r.seed = hash([wr.seed, s.p])
	for i in 4: var j := r.randi_range(0, 3); var t: int = order[i]; order[i] = order[j]; order[j] = t
	s.inks = []
	for k in order: s.inks.append(all[k])
	s.right = order.find(0); s.near = order.find(1)

func _sample() -> void:
	## The card as it was printed, read once it has been drawn: the faded spots and their inks are taken from it. With no screen to draw on
	## (the tests), there is no picture to read and the made-up colors stand.
	if sampled or DisplayServer.get_name() == "headless" or age < 0.05: return
	var img := plain_vp.get_texture().get_image()
	if img == null or img.is_empty(): return
	sampled = true; plain_img = img
	if step == 0: _pick_spots()
	else:
		for s in spots: s.col = _mode_at(s.p, s.r)[0]; _shape(s); _inks(s); if s.has("staff"): s.ink = s.right; s.got = s.inks[s.right]

func _wear_paint() -> void:
	## Drawn over the card in its own picture, so it bends with the card: faded spots, ink dabbed on, tears and creases, and the dust over all.
	var ci := layer
	for s in spots:
		var p: Vector2 = s.p; var a := 0.66
		if bool(s.done): a = 0.66 * (1.0 - float(s.pos)) if int(s.get("ink", -1)) == int(s.right) else 0.0
		for rw in s.rows:
			if a > 0.01: ci.draw_rect(Rect2(roundf(p.x + float(rw[1])), roundf(p.y + float(rw[0])), roundf(float(rw[2])), 1), Color(P("ui_paper", 3), a))
		if bool(s.done) and int(s.get("ink", -1)) != int(s.right):                       # the ink that went on: a patch of the wrong color, or nearly the right one
			var dp: Vector2 = s.get("dab", p); var col: Color = s.got
			for rw in s.rows: ci.draw_rect(Rect2(roundf(dp.x + float(rw[1]) * 0.85), roundf(dp.y + float(rw[0]) * 0.85), roundf(float(rw[2]) * 0.85), 1), Color(col, 0.85 if int(s.ink) != int(s.near) else 0.6))
	var now_s := _spot_now()
	if step == 3 and not now_s.is_empty():                                # 1.7.0: point at an ink, or hold it on the brush, and the spot shows how it would look
		var w := ink
		for i in WELLS.size():
			if mouse.distance_to(WELLS[i]) <= WELL_R + 2.0: w = i
		if w >= 0:
			var pc: Color = now_s.inks[w]
			for rw in now_s.rows: ci.draw_rect(Rect2(roundf((now_s.p as Vector2).x + float(rw[1])), roundf((now_s.p as Vector2).y + float(rw[0])), roundf(float(rw[2])), 1), Color(pc, 0.9))
	for sm in smudges: _blob(ci, sm[0], 3.5, Color(sm[1], 0.85))
	for t in tears:
		var pts: PackedVector2Array = t.pts; var from := int(t.prog)
		if bool(t.done):
			var ga := clampf(1.0 - float(t.t) / 1.2, 0.0, 1.0) * 0.6                       # the glue dries clear
			if ga > 0.01:
				for i in pts.size(): ci.draw_rect(Rect2(roundf(pts[i].x), roundf(pts[i].y), 1, 1), Color(P("cloth_yellow", 4), ga))
			continue
		if String(t.kind) == "crease": ci.draw_colored_polygon(PackedVector2Array([pts[0], t.corner, pts[pts.size() - 1]]), Color(P("shadow", 0), 0.14))      # the corner folded over: a little darker
		for i in pts.size():
			var q := pts[i]; var x := roundf(q.x); var y := roundf(q.y); var nrm := (pts[mini(i + 1, pts.size() - 1)] - pts[maxi(i - 1, 0)]).orthogonal().normalized()
			if i < from: ci.draw_rect(Rect2(x, y, 1, 1), P("cloth_yellow", 3)); ci.draw_rect(Rect2(roundf(q.x + nrm.x), roundf(q.y + nrm.y), 1, 1), Color(P("cloth_yellow", 4), 0.7)); continue
			if String(t.kind) == "tear":                                  # a gap two pixels wide, with torn white fibers along both lips
				ci.draw_rect(Rect2(x, y, 1, 1), P("ink", 0)); ci.draw_rect(Rect2(roundf(q.x + nrm.x), roundf(q.y + nrm.y), 1, 1), Color(P("ink", 2), 0.85))
				ci.draw_rect(Rect2(roundf(q.x + nrm.x * 2.0), roundf(q.y + nrm.y * 2.0), 1, 1), Color(P("ui_paper", 4), 0.9 if i % 2 == 0 else 0.5))
				ci.draw_rect(Rect2(roundf(q.x - nrm.x * 1.2), roundf(q.y - nrm.y * 1.2), 1, 1), Color(P("ui_paper", 4), 0.85 if i % 3 != 1 else 0.4))
			else:                                                         # a crease: a pale fold with its shadow beside it
				ci.draw_rect(Rect2(x, y, 1, 1), Color(P("ui_paper", 4), 0.85)); ci.draw_rect(Rect2(roundf(q.x + nrm.x), roundf(q.y + nrm.y), 1, 1), Color(P("shadow", 0), 0.5))
	ci.draw_texture_rect(w_tex, Rect2(0, 0, CW, CH), false)
	if puff < 1.0: ci.draw_texture_rect(g_tex, Rect2(0, 0, CW, CH), false, Color(1, 1, 1, clampf(1.0 - puff, 0.0, 1.0)) if puff >= 0.0 else Color.WHITE)      # the last of the dust fades as it lifts

func _blob(ci: CanvasItem, p: Vector2, r: float, c: Color) -> void:
	for dy in range(-int(r), int(r) + 1):
		var hw := sqrt(maxf(0.0, r * r - dy * dy)); ci.draw_rect(Rect2(roundf(p.x - hw), roundf(p.y + dy), roundf(hw * 2.0) + 1, 1), c)

# ------------------------------------------------------------------ the card's shape on the bench
func z_at(y: float) -> float:
	var z := 0.0
	for r in ridges:
		var h := float(r.live)
		if absf(h) > 0.01: var d := (y - float(r.y)) / float(r.w); z += h * exp(-d * d)
	return z
func to_card(p: Vector2) -> Vector2: return p - CP                  # a bend is seen by its light and its shadow: the card is not drawn out of shape, so its words stay whole
func to_bench(q: Vector2) -> Vector2: return CP + q
func on_card(p: Vector2, pad := 0.0) -> bool:
	var q := to_card(p); return q.x >= -pad and q.y >= -pad and q.x < CW + pad and q.y < CH + pad

# ------------------------------------------------------------------ the hand
func press(p: Vector2) -> void:
	match step:
		0:
			if on_card(p, 6.0): wiping = true; Sfx.play("rustle", 0.35); _rub(p, p)
		1:
			var q := to_card(p); var best := -1; var bd := 16.0 * ease
			for i in ridges.size():
				var d := absf(q.y - float(ridges[i].y))
				if not bool(ridges[i].done) and d < bd and q.x > -4.0 and q.x < CW + 4.0: bd = d; best = i
			if best < 0: pop("Press on a bend", p, GOLD); return
			pressing = best; press_at = p; press_off = bd; pressure = 0.0; tick_q = 0; Sfx.play("grab", 0.4); say("Push down until the bend is flat, then let go.")
		2:
			var q2 := p - CP; var best2 := -1
			for i in tears.size():
				var t: Dictionary = tears[i]
				if not bool(t.done) and q2.distance_to((t.pts as PackedVector2Array)[int(t.prog)]) < 10.0: best2 = i; break
			if best2 < 0: pop("Start on a gold dot", p, GOLD); return
			tracing = best2; Sfx.play("grab", 0.3); say("Follow the tear to its end. Stay right on the line.")
		3:
			for i in WELLS.size():
				if p.distance_to(WELLS[i]) <= WELL_R + 2.0:
					ink = i; Sfx.play("water", 0.4); _splash(WELLS[i], _ink_col(i), 4); say("Now dab the middle of the faded spot."); return
			if on_card(p): _dab(p - CP)

func release(_p: Vector2) -> void:
	wiping = false; _let_go(); _keep(true)
func _let_go() -> void:
	if pressing >= 0:
		if pressure < 0.08: ridges[pressing].live = ridges[pressing].h; pressing = -1; return     # barely touched: nothing happened
		_flatten(pressing)
	if tracing >= 0: tracing = -1

func moved(p: Vector2, rel: Vector2) -> void:
	match step:
		0:
			if wiping and held: _rub(p - rel, p)
		1:
			if pressing >= 0 and held:
				pressure = clampf((p.y - press_at.y) / PRESS_SPAN, 0.0, 1.0); var r: Dictionary = ridges[pressing]
				r.live = float(r.h) * (1.0 - pressure / float(r.need)) if pressure <= float(r.need) else -minf(3.0, (pressure / float(r.need) - 1.0) * float(r.h) * 0.9)
				var q := int(pressure * 12.0)
				if q != tick_q: tick_q = q; Sfx.play("ratchet", 0.18, 0.02)
		2:
			if tracing >= 0 and held: _trace(p)

# ------------------------------------------------------------------ 1. clean
const LIFT := 0.05             # 1.7.0: how fast a clean spot loses ink to the cloth. It takes a couple of seconds of steady scrubbing in one place
const DUST_DONE := 0.10        # this little dust left and the rest brushes off by itself: no hunting for the last specks
const CAKED := 0.52            # 2.0.1: the least dirt anywhere on a damaged card: more than its hardest clod needs to hold on (Crust.HARD), so nothing shows at first
const CLINGS := 0.85           # and how well the cloth takes it up, beside dust
const CRUMBLE := "dig_soil"    # the sound of it: soil, as it is dug, only soft and light
const LOOSE := (Crust.THIN + Crust.HARD) / 2.0      # where a clod comes off, more or less: crumbs fly
func _rub(a: Vector2, b: Vector2) -> void:
	## 1.7.0: what the cloth does goes by how far it moves. It used to do a full wipe for every mouse report, so a fast mouse wore the ink
	## through in one pass.
	var far := a.distance_to(b); var n := int(far / 2.0) + 1; var part := clampf(far / (2.0 * n), 0.0, 1.0) if far > 0.0 else 0.5
	var lo := Vector2i(GW, GH); var hi := Vector2i(-1, -1); var took := 0.0; var newly := 0; var lifting := false; var loose := 0
	for k in n:
		var q := to_card(a.lerp(b, float(k + 1) / float(n))) / 2.0; var cr := CLOTH_R / 2.0
		for cy in range(maxi(0, int(q.y - cr)), mini(GH, int(q.y + cr) + 1)):
			for cx in range(maxi(0, int(q.x - cr)), mini(GW, int(q.x + cr) + 1)):
				var d := Vector2(cx + 0.5, cy + 0.5).distance_to(q)
				if d >= cr: continue
				var kk := 1.0 - d / cr; var amt := 0.17 * kk * part * (1.0 if crust == null else CLINGS); var i := cy * GW + cx; var g := grime[i]
				if g > 0.0:
					var tk := minf(g, amt); grime[i] = g - tk; amt -= tk; took += tk
					if g > LOOSE and g - tk <= LOOSE: loose += 1
				if amt > 0.0 and kk > 0.35:
					var w0 := wear[i]; wear[i] = w0 + amt * LIFT / ease; wore = true
					if w0 < 1.0 and wear[i] >= 1.0: newly += 1
					if wear[i] > 0.55: lifting = true
				lo = Vector2i(mini(lo.x, cx), mini(lo.y, cy)); hi = Vector2i(maxi(hi.x, cx), maxi(hi.y, cy))
	if hi.x < 0: return
	for cy in range(maxi(0, lo.y - 1), mini(GH, hi.y + 2)):                                               # 0.92.0: and the cells round them, whose look takes in their neighbours
		for cx in range(maxi(0, lo.x - 1), mini(GW, hi.x + 2)): _cell_px(cx, cy)
	g_dirty = true; picked += took; faded_n += newly
	if took > 0.02 and motes.size() < 90:
		for i in mini(3, int(took * 3.0) + 1): motes.append([b + Vector2(rng.randf_range(-9, 9), rng.randf_range(-6, 6)), Vector2(rng.randf_range(-30, 30), rng.randf_range(-40, -10)), 0.0, DUST.lightened(rng.randf_range(0.0, 0.3)), 1.0 + float(rng.randi() % 2)])
	if a.distance_to(b) > 0.5 and rub_t <= 0.0: rub_t = 0.2; Sfx.play("rustle", 0.22)
	if crust != null and loose > 0:                                      # clods come off: they crumble, and roll off the card
		var way := (b - a).normalized() if far > 0.0 else Vector2.RIGHT.rotated(rng.randf() * TAU)
		for i in mini(4, 1 + loose / 14):
			if crumbs.size() < 130: crumbs.append([b + Vector2(rng.randf_range(-10, 10), rng.randf_range(-10, 10)), (way.rotated(rng.randf_range(-1.1, 1.1)) + (b - CP - Vector2(CW, CH) / 2.0).normalized() * 0.7) * rng.randf_range(90.0, 330.0), 1 + rng.randi() % 3, 2 + rng.randi() % 3, 0.0])
		if crumble_t <= 0.0: crumble_t = 0.19; Sfx.play(CRUMBLE, rng.randf_range(0.13, 0.21), 0.12, 1.35)
	if newly > 0 and warn_t <= 0.0: warn_t = 1.0; pop("The ink faded", b + Vector2(0, -16), RED); Sfx.play("fumble", 0.35); say("You are cleaning one spot too much. Only wipe the %s parts." % ("dusty" if not is_old() else "dirty"))
	elif lifting and warn_t <= 0.0: warn_t = 1.0; pop("Easy", b + Vector2(0, -16), GOLD); say("This part is clean. Move on, or you will rub off the ink.")
	if puff < 0.0 and _dust_left() <= DUST_DONE: _clean_done()

func _dust_left() -> float:
	var s := 0.0
	for g in grime: s += g
	return s / maxf(0.001, dust0)

func _clean_done() -> void:
	wiping = false; puff = 0.0
	var sc := clampf(1.0 - float(faded_n) / (150.0 * ease), 0.0, 1.0); mark("Clean", sc); step_sc.append(sc)
	word(sc, "Spotless", "Clean, slightly faded", "Clean, but faded", CP + Vector2(CW / 2.0, 40.0)); Sfx.play("paper", 0.5)
	for i in 24: motes.append([CP + Vector2(rng.randf_range(0, CW), rng.randf_range(0, CH)), Vector2(rng.randf_range(-20, 20), rng.randf_range(-50, -20)), 0.0, DUST.lightened(0.3), 2.0])
	_scrubbed_spots(); next_step("Press on a bend and drag down until it lies flat.")
	if is_old(): _found()

func _scrubbed_spots() -> void:
	## Wherever the ink was scrubbed away is one more faded spot to touch up, up to five in all.
	var bins := {}
	for y in GH:
		for x in GW:
			if wear[y * GW + x] >= 1.0:
				var k := Vector2i(x / 8, y / 8); var b: Array = bins.get(k, [0, Vector2.ZERO]); b[0] = int(b[0]) + 1; b[1] = (b[1] as Vector2) + Vector2(x * 2 + 1, y * 2 + 1); bins[k] = b
	var keys := bins.keys(); keys.sort_custom(func(a, b): return int(bins[a][0]) > int(bins[b][0]))
	for k in keys:
		var b: Array = bins[k]
		if int(b[0]) < 6 or spots.size() >= 5: continue
		var c: Vector2 = (b[1] as Vector2) / float(b[0]); var near_one := false
		for s in spots: near_one = near_one or c.distance_to(s.p) < float(s.r) + 8.0
		if not near_one: _add_spot(c, clampf(sqrt(float(b[0]) * 4.0 / PI) * 0.9, 5.0, 10.0), true)

# ------------------------------------------------------------------ 2. flatten
func _flatten(i: int) -> void:
	var r: Dictionary = ridges[i]; pressing = -1
	var pos := near(press_off, 0.0, 3.0 * ease, 10.0); var pr := near(pressure, float(r.need), 0.045 * ease, 0.2); var sc := pr * lerpf(0.55, 1.0, pos)
	var res := 0.0
	if pr < 0.85: res = float(r.h) * (1.0 - pressure / float(r.need)) * 0.6 if pressure < float(r.need) else -minf(2.5, (pressure / float(r.need) - 1.0) * float(r.h) * 0.8)
	res += float(r.h) * (1.0 - pos) * 0.35 * (1.0 if res >= 0.0 else -1.0)
	r.live = res; r.rest = res; r.done = true; r.sc = sc
	var y := to_bench(Vector2(CW / 2.0, float(r.y))).y
	word(sc, "Flat", "Nearly flat" if pressure < float(r.need) else "Slightly too hard", "It bent back" if pressure < float(r.need) else "Dented", Vector2(CP.x + CW / 2.0, y - 12.0))
	Sfx.play("press", 0.5); Sfx.play("thud", 0.3)
	for k in 10: motes.append([Vector2(CP.x + rng.randf_range(4, CW - 4), y), Vector2(rng.randf_range(-24, 24), rng.randf_range(-18, -4)), 0.0, Color(PAPER, 0.8), 1.0])
	if ridges.all(func(o): return bool(o.done)):
		var sum := 0.0
		for o in ridges: sum += float(o.sc)
		var s2 := sum / float(ridges.size()); mark("Flatten", s2); step_sc.append(s2)
		next_step("Trace each tear from its gold dot with the glue brush.")
	else: say("Now the next bend.")

# ------------------------------------------------------------------ 3. mend
func _trace(p: Vector2) -> void:
	var t: Dictionary = tears[tracing]; var pts: PackedVector2Array = t.pts; var q := p - CP; var from := int(t.prog)
	var best := from; var bd := 1e9
	for j in range(maxi(0, from - 4), mini(pts.size(), from + 16)):
		var d := q.distance_to(pts[j])
		if d < bd: bd = d; best = j
	if bd > 12.0:
		if off_t <= 0.0: off_t = 0.6; pop("Back on the line", p + Vector2(0, -12), RED); Sfx.play("fumble", 0.3)
		return
	if best > from:
		t.dev = float(t.dev) + minf(bd, 8.0) * float(best - from); t.seen = float(t.seen) + float(best - from); t.prog = best
		if rng.randf() < 0.35: motes.append([p, Vector2(rng.randf_range(-12, 12), rng.randf_range(-20, -6)), 0.0, Color(1.0, 0.92, 0.6) if bd < 2.5 * ease else Color(RED, 0.9), 1.0])
		if bd > 3.5 * ease and off_t <= 0.0: off_t = 0.5; Sfx.play("fumble", 0.15)
	if int(t.prog) >= pts.size() - 2: _mend(tracing)

func _mend(i: int) -> void:
	var t: Dictionary = tears[i]; tracing = -1; t.done = true; t.t = 0.0
	var avg := float(t.dev) / maxf(1.0, float(t.seen)); var sc := near(avg, 0.0, 1.0 * ease, 3.0); t.sc = sc
	var pts: PackedVector2Array = t.pts
	word(sc, "Clean repair" if String(t.kind) == "tear" else "The crease is gone", "Repaired", "Lumpy repair", CP + pts[pts.size() / 2] + Vector2(0, -12)); Sfx.play("seal", 0.45)
	for k in 8: var pp: Vector2 = CP + pts[rng.randi() % pts.size()]; motes.append([pp, Vector2(rng.randf_range(-16, 16), rng.randf_range(-26, -8)), 0.0, Color(1.0, 0.95, 0.7), 1.0])
	if tears.all(func(o): return bool(o.done)):
		var sum := 0.0
		for o in tears: sum += float(o.sc)
		var s3 := sum / float(tears.size()); mark("Mend", s3); step_sc.append(s3)
		ink = -1; next_step("Point at each ink to preview it on the spot. Dip in the match.")
	else: say("Now the next one. Start on its gold dot.")

# ------------------------------------------------------------------ 4. touch up
func _ink_col(i: int) -> Color:
	var s := _spot_now()
	return (s.inks[i] as Color) if not s.is_empty() else Color("5a5660")
func _spot_now() -> Dictionary:
	## The spot in hand: they are done one at a time, in order, and the inks are set out for that one.
	for s in spots:
		if not bool(s.done): return s
	return {}

func _dab(q: Vector2) -> void:
	if ink < 0: pop("Dip the brush first", q + CP + Vector2(0, -12), GOLD); say("Dip the brush in one of the inks first."); return
	var best := _spot_now(); var bd := q.distance_to(best.p) if not best.is_empty() else 1e9
	if bd > float(best.get("r", 0.0)) + 5.0:
		for o in spots:
			if not bool(o.done) and q.distance_to(o.p) < float(o.r) + 5.0: pop("Do the circled spot first", q + CP + Vector2(0, -12), GOLD); return
		smudges.append([q, _ink_col(ink)]); pop("You missed the spot", q + CP + Vector2(0, -12), RED); Sfx.play("fumble", 0.4); ink = -1; return
	var col: Color = best.inks[ink]; var pos := near(bd, 0.0, 1.5 * ease, float(best.r)); var csc := 1.0 if ink == int(best.right) else (0.6 if ink == int(best.near) else 0.12)
	var sc := csc * lerpf(0.4, 1.0, pos)
	best.done = true; best.got = col; best.ink = ink; best.pos = pos; best.sc = sc; best.dab = q
	if csc >= 1.0 and pos >= 0.85: pop("A perfect match", q + CP + Vector2(0, -14), GREEN); Sfx.play("beat_perfect", 0.6)
	elif csc >= 1.0: pop("Right ink, but off center", q + CP + Vector2(0, -14), GOLD); Sfx.play("beat_good", 0.6)
	elif csc >= 0.6: pop("Slightly off", q + CP + Vector2(0, -14), GOLD); Sfx.play("beat_good", 0.6)
	else: pop("Wrong ink", q + CP + Vector2(0, -14), RED); Sfx.play("fumble", 0.5)
	Sfx.play("plop", 0.4); _splash(q + CP, col, 7); ink = -1
	if spots.all(func(o): return bool(o.done)): _all_touched()
	else: say("Now the next spot. Dip the brush again.")

func _splash(p: Vector2, c: Color, n: int) -> void:
	for k in n: motes.append([p, Vector2(rng.randf_range(-26, 26), rng.randf_range(-34, -8)), 0.0, c, 1.0 + float(rng.randi() % 2)])

# ------------------------------------------------------------------ time
func tick(dt: float) -> void:
	rub_t -= dt; warn_t -= dt; off_t -= dt; crumble_t -= dt
	if puff >= 0.0 and puff < 1.0:                                       # the last of the dust lifts away
		puff += dt * 2.5
		for i in grime.size(): grime[i] = grime[i] * 0.8
		if crust != null:
			for i in grime.size(): thick[i] = int(clampf(grime[i], 0.0, 1.0) * 255.0) if puff < 1.0 else 0
			g_dirty = true
	settle_t += dt
	if step == 0 and wore and settle_t >= 0.25:                          # 1.7.0: ink that was only loosened settles again once the cloth has moved on
		var c := to_card(mouse) / 2.0; wore = false
		for i in wear.size():
			if wear[i] <= 0.0 or wear[i] >= 1.0: continue
			if wiping and held and Vector2(i % GW, i / GW).distance_to(c) < CLOTH_R / 2.0 + 3.0: wore = true; continue
			var was := wear[i]; wear[i] = maxf(0.0, was - settle_t * 0.35)
			if wear[i] > 0.0: wore = true
			if was > 0.4: _cell_px(i % GW, i / GW); g_dirty = true
	if settle_t >= 0.25: settle_t = 0.0
	if g_dirty:
		g_tex.update(g_img); w_tex.update(w_img); g_dirty = false
		if crust != null: thick_img.set_data(GW, GH, false, Image.FORMAT_R8, thick); thick_tex.update(thick_img)
	for t in tears:
		if bool(t.done): t.t = float(t.t) + dt
	if not sampled and spots.all(func(o): return not bool(o.done) or o.has("staff")): _sample()
	kept_t += dt; if kept_t > 15.0: _keep(true)                          # (still in your hands)
	if is_instance_valid(layer): layer.queue_redraw()

func _process(dt: float) -> void:
	super._process(dt)
	for m in motes.duplicate():
		m[2] = float(m[2]) + minf(dt, 0.05); m[0] = (m[0] as Vector2) + (m[1] as Vector2) * minf(dt, 0.05); m[1] = (m[1] as Vector2) + Vector2(0, 60) * minf(dt, 0.05)
		if float(m[2]) > 0.7: motes.erase(m)
	for c in crumbs.duplicate():                                         # what comes off slides a little way and lies still: beside the card it stays, on the card it is wiped along
		if float(c[4]) >= ROLL: continue
		c[4] = float(c[4]) + minf(dt, 0.05); c[0] = (c[0] as Vector2) + (c[1] as Vector2) * minf(dt, 0.05); c[1] = (c[1] as Vector2) * exp(-5.0 * minf(dt, 0.05))
		if float(c[4]) >= ROLL and on_card(c[0], 1.0): crumbs.erase(c)
	if over and not said_worth and not card_inst.is_empty() and not card_inst.get("worn", false):      # the work is done and the card counted as restored: what it is worth now
		var ro := G.repair_of(card_inst)                                 # 0.90.0: a customer's card: what they will pay for it
		said_worth = true; pop("Fee %s" % Coin.s(G.repair_fee(ro)) if not ro.is_empty() else "Now worth %s" % Coin.s(G.card_value(card_inst)), CP + Vector2(CW + 58.0, 20.0), GOLD)
		if card_inst.get("mint", false): pop("Mint", CP + Vector2(CW / 2.0, 70.0), GREEN)

# ------------------------------------------------------------------ drawing
const ROLL := 0.5               # how long a crumb is under way
func _crumb(c: Array) -> void:
	var p := (c[0] as Vector2).round(); var n := int(c[2]); var s := int(c[3])
	R(p.x + 1, p.y + 1, n, maxi(1, n - 1), Color(P("shadow", 0), 0.35)); R(p.x, p.y, n, maxi(1, n - 1), P("soil", s))
	if n > 1: R(p.x, p.y, n - 1, 1, P("soil", s + 2))
func paint() -> void:
	var tex := vp.get_texture()
	for c in crumbs: if float(c[4]) >= ROLL: _crumb(c)
	for y in CH:                                                         # the shadow it throws on the bench: wider where the card stands up off it
		var z := maxf(0.0, z_at(y)); R(CP.x + 3, CP.y + y + 3, CW + z * 1.3, 1, Color(P("shadow", 0), 0.36))
	draw_texture_rect(tex, Rect2(CP, Vector2(CW, CH)), false)
	for y in CH:                                                         # a bend: lit where it faces the lamp at the top of the bench, in shade where it faces away, a shine along its crest
		var z := z_at(y); var sl := z_at(y + 1) - z_at(y - 1)
		if absf(z) < 0.05: continue
		if sl < -0.03: R(CP.x + 1, CP.y + y, CW - 2, 1, Color(P("light_warm", 2), minf(0.42, -sl * 0.5)))
		elif sl > 0.03: R(CP.x + 1, CP.y + y, CW - 2, 1, Color(P("shadow", 0), minf(0.5, sl * 0.6)))
		if z > 1.0 and absf(sl) < 0.12: R(CP.x + 1, CP.y + y, CW - 2, 1, Color(P("foam", 2), 0.22))
		if z > 0.6: R(CP.x + CW, CP.y + y, roundf(z * 0.4), 1, P("ui_paper", 2))                              # the edge of the paper, standing up
		elif z < -0.3: R(CP.x + 1, CP.y + y, CW - 2, 1, Color(P("shadow", 0), minf(0.3, -z * 0.1)))          # a dent from pressing too hard
	match step:
		0: _paint_clean()
		1: _paint_flatten()
		2: _paint_mend()
		3: _paint_touch()
	for c in crumbs: if float(c[4]) < ROLL: _crumb(c)
	if found >= 0.0 and age - found < 1.3: _paint_found(age - found)
	_tray(); _loupe(); _hand()
	for m in motes: R((m[0] as Vector2).x, (m[0] as Vector2).y, float(m[4]), float(m[4]), Color(m[3] as Color, clampf(1.0 - float(m[2]) / 0.7, 0.0, 1.0)))
	if reveal >= 0.0: _paint_reveal(age - reveal)

func _hand() -> void:
	## The tool for the step in hand, held where the hand is.
	if reveal >= 0.0 or not Rect2(-O.x, -O.y + 26, SW, SH - 26).has_point(mouse): return
	match step:
		0:
			if puff < 0.0:
				_cloth(mouse, held and wiping)
		1:
			_folder(press_at + Vector2(0, pressure * 4.0) if pressing >= 0 else mouse, pressing >= 0)
		2:
			_brush(mouse, P("cloth_yellow", 4), tracing >= 0)
		3:
			_brush(mouse, _ink_col(ink) if ink >= 0 else P("fur_cream", 1), held)

func _tray() -> void:
	## The tray of tools along the foot of the bench: a cloth, a bone folder, a glue pot with its brush, and a fine brush. The one in use is out of it.
	var t := TRAY; shadow_r(t.position.x + 3, t.position.y + 3, t.size.x, t.size.y, 0.32)
	blk(t.position.x, t.position.y, t.size.x, t.size.y, "wood_dark", 3); R(t.position.x + 3, t.position.y + 3, t.size.x - 6, t.size.y - 6, P("wood_dark", 1)); R(t.position.x + 3, t.position.y + 3, t.size.x - 6, 1, P("wood_dark", 0))
	for k in 3: R(t.position.x + 3 + (k + 1) * (t.size.x - 6) / 4.0, t.position.y + 3, 1, t.size.y - 6, P("wood_dark", 3))
	var cell := (t.size.x - 6) / 4.0; var cy := t.get_center().y
	for k in 4:
		var cx := t.position.x + 3 + cell * (k + 0.5)
		if k == step and reveal < 0.0: ring(cx, cy, 9, 1, Color(P("gold", 4), 0.35 + 0.2 * sin(age * 4.0))); continue
		match k:
			0: _cloth(Vector2(cx, cy), false, 0.0)
			1: _folder(Vector2(cx - 2, cy), false, 0.6)
			2: discm(cx - 8, cy + 4, 7, "sandstone", 3); disc(cx - 8, cy + 3, 4, P("cloth_yellow", 4)); _brush(Vector2(cx - 6, cy + 2), P("cloth_yellow", 4), false, 0.75)
			3: _brush(Vector2(cx - 10, cy + 10), P("ink", 2), false)

func _paint_clean() -> void:
	## How much dust is left, on a bar with the cloth drawn by it; a red mark for every place the ink was rubbed thin.
	bar_h(206, 26, 180, clampf((_dust_left() - DUST_DONE) / (1.0 - DUST_DONE), 0.0, 1.0), P("soil", 6)); _cloth(Vector2(196, 29), false, 0.6, 0.5)
	var faded := mini(6, maxi(1, faded_n / 20)) if faded_n > 0 else 0                                     # as many as the places it faded in
	for k in faded: ballm(210 + k * 10, 44, 3, "cloth_red", 2)
	if puff < 0.0 and _dust_left() < 0.4:                                                                  # 1.7.0: what is still dusty is marked with a soft glint, so you need not go over the whole card again
		for by in range(0, GH, 8):
			for bx in range(0, GW, 8):
				var su := 0.0; var nn := 0
				for y in range(by, mini(GH, by + 8), 2):
					for x in range(bx, mini(GW, bx + 8), 2): su += grime[y * GW + x]; nn += 1
				if su / maxi(1, nn) > 0.18 and (crust == null or su / maxi(1, nn) < Crust.HARD): var gp := CP + Vector2(bx * 2 + 8, by * 2 + 8); var ga := 0.45 + 0.35 * sin(age * 5.0 + bx + by); R(gp.x - 2, gp.y, 5, 1, Color(P("gold", 4), ga)); R(gp.x, gp.y - 2, 1, 5, Color(P("gold", 4), ga))
	if picked < 0.5 and not held and puff < 0.0:                                                          # rub it: back and forth across the card
		var c := CP + Vector2(CW / 2.0, 88); cue_ring(c, 12); arrow(c + Vector2(-18, 20), c + Vector2(-52, 20)); arrow(c + Vector2(18, 20), c + Vector2(52, 20))

func _cloth(p: Vector2, down: bool, dirt := -1.0, sc := 1.0) -> void:
	## A folded soft cloth, grey with the dust it has taken up.
	var d := clampf(picked / maxf(1.0, dust0) * 1.4, 0.0, 0.8) if dirt < 0.0 else dirt
	var st := 4 if d < 0.2 else (3 if d < 0.45 else 2); var cr := "fur_cream" if d < 0.6 else "soil"; var o := Vector2(1, 2) if down else Vector2.ZERO
	if cr == "soil": st = 6
	if not down and sc >= 1.0: shadow_r(p.x - 9, p.y - 5, 22, 16, 0.3)
	poly(PackedVector2Array([p + o + Vector2(-12, -8) * sc, p + o + Vector2(8, -10) * sc, p + o + Vector2(12, 6) * sc, p + o + Vector2(-9, 9) * sc]), P(cr, 0))
	poly(PackedVector2Array([p + o + Vector2(-11, -7) * sc, p + o + Vector2(7, -9) * sc, p + o + Vector2(11, 5) * sc, p + o + Vector2(-8, 8) * sc]), P(cr, st))
	line(p + o + Vector2(-8, -2) * sc, p + o + Vector2(8, -4) * sc, 1, P(cr, maxi(1, st - 1))); line(p + o + Vector2(-6, 3) * sc, p + o + Vector2(9, 1) * sc, 1, P(cr, maxi(1, st - 1)))
	R(p.x + o.x - 10 * sc, p.y + o.y - 7 * sc, 6 * sc, 1, P(cr, mini(top_step(cr), st + 1)))

func _paint_flatten() -> void:
	var r_now: Dictionary = ridges[pressing] if pressing >= 0 else {}
	for i in ridges.size():                                               # each bend still to do: a gold arrow at either edge of the card
		var r: Dictionary = ridges[i]
		if bool(r.done): continue
		var y := CP.y + float(r.y); var bob := 2.0 * sin(age * 4.0 + i)
		_tri(Vector2(CP.x - 5 + bob, y), Vector2(1, 0)); _tri(Vector2(CP.x + CW + 5 - bob, y), Vector2(-1, 0))
		if pressing < 0 and absf(to_card(mouse).y - float(r.y)) < 16.0 * ease and on_card(mouse, 4.0):
			for k in int(CW / 6.0): R(CP.x + k * 6 + 1, y, 3, 1, Color(P("gold", 4), 0.8))
	var need := float(r_now.need) if not r_now.is_empty() else -1.0
	if need > 0.0: meter_v(200, 24, 150, pressure, need - 0.045 * ease, need + 0.045 * ease, "")
	else: meter_v(200, 24, 150, 0.0, -1.0, -1.0, "")                     # nothing to aim for until the folder is on a bend
	_folder(Vector2(207, 186), false, 0.4)
	if pressing < 0 and ridges.all(func(o): return not bool(o.done)):     # press on the bend and push down
		var c := CP + Vector2(CW / 2.0, float(ridges[0].y)); cue_ring(c, 10); arrow(c + Vector2(22, -6), c + Vector2(22, 26))

func _tri(p: Vector2, d: Vector2) -> void:
	## A small gold pointer with its tip at p, pointing along d, outlined.
	var t := Vector2(-d.y, d.x)
	poly(PackedVector2Array([p + d, p - d * 10.0 + t * 6.0, p - d * 10.0 - t * 6.0]), P("gold", 0)); poly(PackedVector2Array([p, p - d * 8.0 + t * 4.0, p - d * 8.0 - t * 4.0]), P("gold", 4))

func _folder(p: Vector2, down: bool, sc := 1.0) -> void:
	## The bone folder: a flat creamy blade with a rounded end.
	var a := 20.0 * sc; var st := 4 if down else 3
	if down: shadow_r(p.x - a, p.y + 2, a * 2.0, 3, 0.3)
	poly(PackedVector2Array([p + Vector2(-a, -3), p + Vector2(a - 2, -3), p + Vector2(a + 2, 0), p + Vector2(a - 2, 3), p + Vector2(-a, 3)]), P("fur_cream", 0))
	poly(PackedVector2Array([p + Vector2(-a + 1, -2), p + Vector2(a - 2, -2), p + Vector2(a, 0), p + Vector2(a - 2, 2), p + Vector2(-a + 1, 2)]), P("fur_cream", st))
	R(p.x - a + 2, p.y - 2, a * 2.0 - 6, 1, P("fur_cream", 4)); R(p.x - a + 2, p.y + 1, a * 2.0 - 6, 1, P("fur_cream", st - 1))

func _paint_mend() -> void:
	for t in tears:
		if bool(t.done): continue
		var pts: PackedVector2Array = t.pts; var at_p := CP + pts[int(t.prog)]; var e := CP + pts[pts.size() - 1]
		ring(at_p.x, at_p.y, 5.0 + 1.0 * sin(age * 6.0), 2.0, P("gold", 0)); ring(at_p.x, at_p.y, 4.0 + 1.0 * sin(age * 6.0), 1.0, P("gold", 4)); R(at_p.x, at_p.y, 1, 1, P("gold", 4))
		R(e.x - 1, e.y - 1, 3, 3, P("gold", 0)); R(e.x, e.y, 1, 1, P("gold", 4))

func _brush(p: Vector2, tip: Color, down: bool, sc := 1.0) -> void:
	## A fine brush, held slanted up and to the right, its tip at the hand.
	var o := Vector2(0, 1) if down else Vector2.ZERO; var q := p + o
	barm(q + Vector2(5, -5), q + Vector2(24, -24) * sc, 1, "wood_dark", 3)
	line(q + Vector2(3, -3), q + Vector2(6, -6), 2, P("brass", 4)); line(q, q + Vector2(3, -3), 2, tip); R(q.x, q.y, 1, 1, tone(tip, -1))

func _paint_touch() -> void:
	var s := _spot_now()
	for i in WELLS.size():                                                # four little pots of ink, set out for the spot in hand
		var w: Vector2 = WELLS[i]; var c := _ink_col(i)
		shadow_e(w.x + 1, w.y + WELL_R - 1, WELL_R - 1, 3); discm(w.x, w.y, WELL_R, "slate", 3); _ink_disc(w, WELL_R - 3, c); _ink_disc(w + Vector2(-3, -5), 1.5, c.lightened(0.4))
		if i == ink: ring(w.x, w.y, WELL_R + 3, 2, P("gold", 4))
		elif mouse.distance_to(w) <= WELL_R + 2.0: ring(w.x, w.y, WELL_R + 2, 1, Color(P("ui_paper", 4), 0.7))
	if not s.is_empty():                                                  # the spot in hand: a gold ring around it
		var c2 := CP + (s.p as Vector2); ring(c2.x, c2.y, float(s.r) + 4.0 + sin(age * 5.0), 2.0, P("gold", 0)); ring(c2.x, c2.y, float(s.r) + 3.0 + sin(age * 5.0), 1.0, P("gold", 4))

func _ink_disc(c: Vector2, r: float, col: Color) -> void:
	## The ink in a well, in its own colour and not the palette's nearest: the inks are matched to the card's picture, so they must show as
	## they are (0.92.0).
	var ri := int(roundf(r))
	for dy in range(-ri, ri + 1):
		var hw := _hwi(ri, dy); draw_rect(Rect2(roundf(c.x) - hw, roundf(c.y) + dy, hw * 2 + 1, 1), col)

func _loupe() -> void:
	## A glass on a stand that shows what is under the hand three times larger. 0.92.0: a brass rim on a walnut stand.
	var c := LOUPE; var r := LOUPE_R; var tex := vp.get_texture()
	shadow_r(c.x + r - 2, c.y + 70, 10, 3, 0.36); cylv(c.x + r - 4, c.y + 20, 6, 52, "wood_dark", 3)
	shadow_e(c.x + 3, c.y + 5, r + 3, r + 1); ringm(c.x, c.y, r + 4, 5, "brass", 3)
	disc(c.x, c.y, r, P("ink", 1) if on_card(mouse, 2.0) and reveal < 0.0 else Color(P("ice", 3), 0.28))      # 1.7.1: nothing under it: the bench shows through the glass
	var q := to_card(mouse)
	if on_card(mouse, 2.0) and reveal < 0.0:
		var k := 3.0; var ri := int(r)
		for dy in range(-ri, ri + 1):
			var hw := int(sqrt(float(ri * ri - dy * dy))); var sy := q.y + float(dy) / k
			if sy < 0.0 or sy >= CH: continue
			var x0 := q.x - float(hw) / k; var x1 := q.x + float(hw) / k; var cx0 := clampf(x0, 0.0, CW); var cx1 := clampf(x1, 0.0, CW)
			if cx1 <= cx0: continue
			draw_texture_rect_region(tex, Rect2(c.x + (cx0 - q.x) * k, c.y + dy, (cx1 - cx0) * k, 1), Rect2(cx0, floorf(sy), cx1 - cx0, 1))
			var z := z_at(sy); var sl := z_at(sy + 1) - z_at(sy - 1)                       # the bend, seen close
			if sl < -0.03: R(c.x + (cx0 - q.x) * k, c.y + dy, (cx1 - cx0) * k, 1, Color(P("light_warm", 2), minf(0.42, -sl * 0.5)))
			elif sl > 0.03: R(c.x + (cx0 - q.x) * k, c.y + dy, (cx1 - cx0) * k, 1, Color(P("shadow", 0), minf(0.5, sl * 0.6)))
			elif z > 1.0: R(c.x + (cx0 - q.x) * k, c.y + dy, (cx1 - cx0) * k, 1, Color(P("foam", 2), 0.2))
		R(c.x - 6, c.y, 4, 1, Color(P("ui_paper", 4), 0.7)); R(c.x + 3, c.y, 4, 1, Color(P("ui_paper", 4), 0.7)); R(c.x, c.y - 6, 1, 4, Color(P("ui_paper", 4), 0.7)); R(c.x, c.y + 3, 1, 4, Color(P("ui_paper", 4), 0.7))
	else: _ringc(c.x, c.y, r - 3, 4, Color(P("foam", 1), 0.3), -1, -r * 0.2)                                  # the empty glass, catching a little light
	R(c.x - r * 0.6, c.y - r * 0.62, 10, 2, Color(P("foam", 2), 0.25)); R(c.x - r * 0.68, c.y - r * 0.5, 2, 6, Color(P("foam", 2), 0.2))

func _paint_found(t: float) -> void:
	## A damaged card has come to light: a glow round it in the color of its rarity, stronger the rarer it is, and a band of light across it.
	var v := clampi(int(card_inst.v), 0, 4); var gl := clampf(1.0 - absf(t - 0.35) / (0.55 + v * 0.1), 0.0, 1.0); var col := (DB.RARITY_COL[v] as Color).lightened(0.25)
	for k in 2 + v / 2:
		var x := CP.x - 1 - k; var y := CP.y - 1 - k; var w := CW + 2 + k * 2; var h := CH + 2 + k * 2; var gc := Color(col, gl * (0.8 - k * 0.2))
		R(x, y, w, 1, gc); R(x, y + h - 1, w, 1, gc); R(x, y + 1, 1, h - 2, gc); R(x + w - 1, y + 1, 1, h - 2, gc)
	var sweep := t / 0.8
	if sweep < 1.4:
		for y in CH:
			var cx := lerpf(-60.0, CW + 60.0, sweep) - float(y) * 0.35; var x0 := clampf(cx - 7.0, 0.0, CW); var x1 := clampf(cx + 7.0, 0.0, CW)
			if x1 > x0: R(CP.x + x0, CP.y + y, x1 - x0, 1, Color(P("foam", 2), 0.32))

func _paint_reveal(t: float) -> void:
	## Done: a band of light runs over the card, and it sparkles.
	var gl := clampf(1.0 - absf(t - 0.6) / 0.9, 0.0, 1.0)                   # a gold glow around the card, swelling and fading
	for k in 3:
		var a := gl * (0.55 - k * 0.16); var x := CP.x - 1 - k; var y := CP.y - 1 - k; var w := CW + 2 + k * 2; var h := CH + 2 + k * 2; var gc := Color(P("gold", 4), a)
		R(x, y, w, 1, gc); R(x, y + h - 1, w, 1, gc); R(x, y + 1, 1, h - 2, gc); R(x + w - 1, y + 1, 1, h - 2, gc)
	glow(CP + Vector2(CW / 2.0, CH / 2.0), CH * 0.7, P("gold", 4), 0.3 * gl)
	var sweep := t / 0.9
	if sweep < 1.4:
		for y in CH:
			var cx := lerpf(-60.0, CW + 60.0, sweep) - float(y) * 0.35
			var x0 := clampf(cx - 7.0, 0.0, CW); var x1 := clampf(cx + 7.0, 0.0, CW)
			if x1 > x0: R(CP.x + x0, CP.y + y, x1 - x0, 1, Color(P("foam", 2), 0.4))
			var x2 := clampf(cx + 11.0, 0.0, CW); var x3 := clampf(cx + 14.0, 0.0, CW)
			if x3 > x2: R(CP.x + x2, CP.y + y, x3 - x2, 1, Color(P("foam", 2), 0.25))
	var r := RandomNumberGenerator.new(); r.seed = wr.seed
	for i in 12:                                                          # four-pointed glints around the card, one after another
		var at := 0.2 + i * 0.13; var lt := t - at
		var side := i % 4; var p: Vector2 = CP + [Vector2(r.randf_range(4, CW - 4), r.randf_range(2, 10)), Vector2(CW - r.randf_range(2, 10), r.randf_range(10, CH - 10)), Vector2(r.randf_range(4, CW - 4), CH - r.randf_range(2, 10)), Vector2(r.randf_range(2, 10), r.randf_range(10, CH - 10))][side]
		if i % 3 == 2: p = CP + Vector2(r.randf_range(16, CW - 16), r.randf_range(30, 120))
		if lt < 0.0 or lt > 0.8: continue
		var sz := int(5.0 * sin(lt / 0.8 * PI)) + 1; var a2 := clampf(1.3 - lt / 0.8, 0.0, 1.0)
		R(p.x - sz, p.y, sz * 2 + 1, 1, Color(P("foam", 2), a2)); R(p.x, p.y - sz, 1, sz * 2 + 1, Color(P("foam", 2), a2)); R(p.x - 1, p.y - 1, 3, 3, Color(P("cloth_yellow", 4), a2 * 0.7))
	if t > 0.3: _badge(CP + Vector2(CW / 2.0, 6.0 - 3.0 * maxf(0.0, 1.0 - t * 2.0)), 2, clampf((t - 0.3) * 4.0, 0.0, 1.0), t - 0.3)      # restored

# ------------------------------------------------------------------ a steady hand, for the tests and the screenshots
func auto(good: bool) -> void:
	## Does the step in hand as a careful hand would, or a careless one, through the same moves the mouse makes.
	match step:
		0:
			if not good:
				var sp := CP + Vector2(70, 90); down(sp)
				for i in 70: at(sp + Vector2(10.0 if i % 2 == 0 else -10.0, 0))
				up()
			for pass_n in 3:
				var y := 6.0
				while y < CH and step == 0:
					var a := to_bench(Vector2(-6, y)); var b := to_bench(Vector2(CW + 6, y)); down(a)
					for k in 30: at(a.lerp(b, float(k + 1) / 30.0))
					up(); y += 20.0
				if step != 0: break
		1:
			for i in ridges.size():
				if bool(ridges[i].done): continue
				var r: Dictionary = ridges[i]; var p := to_bench(Vector2(CW / 2.0 + (i - 1) * 20.0, float(r.y))) + Vector2(0, 0.0 if good else 9.0)
				down(p); var want := float(r.need) + (0.0 if good else 0.3)
				for k in 10: at(p + Vector2(0, PRESS_SPAN * want * float(k + 1) / 10.0))
				up()
		2:
			for t in tears:
				if bool(t.done): continue
				var pts: PackedVector2Array = t.pts; down(CP + pts[int(t.prog)])
				for i in range(int(t.prog) + 1, pts.size(), 2):
					var nrm := (pts[mini(i + 1, pts.size() - 1)] - pts[i - 1]).orthogonal().normalized()
					at(CP + pts[i] + (Vector2.ZERO if good else nrm * (3.0 if (i / 8) % 2 == 0 else -3.0)))
				at(CP + pts[pts.size() - 1]); up()
		3:
			for s in spots.duplicate():
				if bool(s.done): continue
				var w: int = int(s.right) if good else (int(s.right) + 2) % 4
				at(CP + (s.p as Vector2)); down(WELLS[w]); up()
				var dp := CP + (s.p as Vector2) + (Vector2.ZERO if good else Vector2(float(s.r) * 0.8, 0)); at(dp); down(dp); up()
