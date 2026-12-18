class_name CardArt
## The picture on a card. No two cards of the same creature need look alike: each card carries a number that decides how its
## picture is staged. The staging borrows from how printed card games direct their art:
##   - a picture is either calm or in motion, and the two are composed differently (level and centred, or tilted and off-centre);
##   - the creature must read as a silhouette at the size of a thumbnail, so it is always the lightest, sharpest thing in the frame;
##   - different cards are different moments, not the same moment from another side: a creature at rest, on the move, facing you
##     down, walking away into its country, mid-strike, close enough to see its eye, or small in a wide landscape;
##   - rarer cards get more of the card: the picture runs to the card's edges, and on the rarest it runs under the whole face.
## Everything here is drawn from the creature's own frames and its island's backdrop, so it always matches the creature in the world.

const KINDS := ["stand", "stride", "wide", "front", "pack", "charge", "close", "pounce"]      # never from behind: a card shows its creature's face
const BY_RARITY := [["stand", "stride", "wide", "front"], ["stand", "stride", "wide", "front", "pack"], ["stride", "wide", "front", "pack", "charge", "close"],
	["front", "charge", "close", "pounce", "pack"], ["front", "charge", "close", "pounce", "wide"]]
const SIGHT := {"meadow": "lm_windmill", "forest": "lm_hollow_tree", "desert": "lm_obelisk", "tundra": "lm_frozen_ship", "swamp": "lm_stilt_hut", "volcanic": "lm_obsidian_spire",
	"crystal": "lm_great_crystal", "coast": "lm_lighthouse", "autumn": "lm_chapel", "fungal": "lm_giant_cap", "steppe": "lm_dolmen_steppe", "barrens": "lm_titan_skull"}
const TIME_TINT := [Color(1, 1, 1), Color(1.0, 0.74, 0.62), Color(0.42, 0.48, 0.82)]       # day, dusk, night

static func seed_of(card: Dictionary) -> int:
	return absi(int(card.get("art", int(card.get("uid", 1)) * 7919 + 13)))

static func shot(card: Dictionary) -> Dictionary:
	## How this card's picture is staged: which moment, what hour, which way it faces.
	var sd := seed_of(card); var v := clampi(int(card.v), 0, 4); var pool: Array = BY_RARITY[v]; var s = DB.species[card.sp]
	var kind: String = pool[sd % pool.size()]
	if card.has("shot"): kind = String(card.shot)                                  # a staging asked for by name (the picture audit does this)
	if kind == "behind": kind = "stand"
	if s.flying and kind == "stride": kind = "pounce"
	var hour := (sd / 7) % 20; var time := 0 if hour < 11 else (1 if hour < 16 else 2)
	if String(s.element) == "shadow" and hour % 2 == 0: time = 2
	return {"kind": kind, "time": time, "flip": (sd / 3) % 2 == 1, "pan": (sd / 11) % 100 / 100.0, "seed": sd}

static func frame_of(card: Dictionary) -> int:
	return {"stand": 0, "stride": 3, "wide": 0, "front": 11, "pack": 1, "charge": 7, "close": 0, "pounce": 9}[shot(card).kind]

static func blit(ci: CanvasItem, tex: Texture2D, src: Rect2, pos: Vector2, k: float, clip: Rect2, flip := false, mod := Color.WHITE) -> void:
	## Draws part of a texture, scaled by k, and cuts it off cleanly at the edge of the picture.
	var dst := Rect2(pos, src.size * k); var vis := dst.intersection(clip)
	if vis.size.x <= 0.0 or vis.size.y <= 0.0: return
	var sx := (vis.position.x - dst.position.x) / k; var sy := (vis.position.y - dst.position.y) / k; var sw := vis.size.x / k; var sh := vis.size.y / k
	var sr := Rect2(src.position.x + ((src.size.x - sx - sw) if flip else sx), src.position.y + sy, sw, sh)
	ci.draw_texture_rect_region(tex, Rect2(vis.position, Vector2(-vis.size.x if flip else vis.size.x, vis.size.y)), sr, mod)

## Every creature is drawn four times over for its cards, each at the size one kind of shot needs, so a card picture is always
## shown pixel for pixel and never as a small sprite blown up (art_src/gen_creatures.py, TIERS):
##   m  the standing shots (to fit 92 x 60): idle, walk, strike, leap and the back view
##   p  the smaller animals at the back of a pack, and the lone one in a wide landscape (58 x 37)
##   l  the front view that fills the frame (116 x 84)
##   x  the close-up, larger than the frame (230 x 132)
static func art_size(sp, tier: String, v: int) -> Vector2:
	## How wide and tall the creature itself is in one of its card drawings.
	var a = sp.get("art", {}).get(tier)
	if a == null: var b: Array = sp.get("box", [0, 0, 32, 32]); return Vector2(float(b[2]), float(b[3]))
	var ab: Array = a.a[clampi(v, 0, 4)]; return Vector2(float(ab[2]), float(ab[3]))

static func eye_off(sp, v: int, flip: bool) -> Vector2:
	## Where the creature's eye is in its close-up drawing, measured from the middle of its feet.
	var a = sp.get("art", {}).get("x")
	if a == null or not a.has("e"): var d0 := art_size(sp, "x", v); return Vector2((-0.28 if flip else 0.28) * d0.x, -0.7 * d0.y)
	var ab: Array = a.a[clampi(v, 0, 4)]; var e: Array = a.e[clampi(v, 0, 4)]
	var o := Vector2(float(e[0]) - (float(ab[0]) + float(ab[2]) / 2.0), float(e[1]) - (float(ab[1]) + float(ab[3])))
	return Vector2(-o.x, o.y) if flip else o

static var slip := Vector2.ZERO            # a badly printed card: how far one colour sits off the outlines, and which colour (CardMake sets these round a paint)
static var slip_col := Color.TRANSPARENT
static func _creature(ci: CanvasItem, card: Dictionary, tier: String, frame: int, foot: Vector2, clip: Rect2, flip: bool, mod := Color.WHITE) -> void:
	## One of them, standing with the middle of its feet on `foot`.
	if slip != Vector2.ZERO:                                                    # the slipped colour first, so it shows as a fringe down one side
		var sl := slip; slip = Vector2.ZERO; _creature(ci, card, tier, frame, foot + sl, clip, flip, slip_col); slip = sl
	var s = DB.species[card.sp]; var vi := clampi(int(card.v), 0, 4); var a = s.get("art", {}).get(tier); var col := -1
	if a != null:
		for i in a.f.size():
			if int(a.f[i]) == frame: col = i
	if col < 0:                                                                # no card drawing of this (a creature added without one): its sprite, as it walks the world
		var z := int(s.size); var b: Array = s.get("box", [0, 0, z, z]); var src0 := Rect2(frame * z + float(b[0]), vi * z + float(b[1]), float(b[2]), float(b[3]))
		blit(ci, DB.t("creatures/" + String(card.sp)), src0, Vector2(foot.x - float(b[2]) / 2.0, foot.y - float(b[3])).round(), 1.0, clip, flip, mod); return
	var cw := float(a.w); var chh := float(a.h); var ab: Array = a.a[vi]; var cx := float(ab[0]) + float(ab[2]) / 2.0; var by := float(ab[1]) + float(ab[3])
	blit(ci, DB.t("cards_%s/%s" % [tier, card.sp]), Rect2(col * cw, vi * chh, cw, chh), Vector2(foot.x - ((cw - cx) if flip else cx), foot.y - by).round(), 1.0, clip, flip, mod)

static func place(card: Dictionary, win: Rect2) -> Dictionary:
	## Where the creature of this card's picture stands, and how much of it the frame shows. The picture is drawn from this, and
	## the tests read it to check that no card frames its creature badly.
	##   rect: the creature's own box in the picture (before any tilt). seen: the share of that box inside the frame.
	var s = DB.species[card.sp]; var sh := shot(card); var kind: String = sh.kind; var v := clampi(int(card.v), 0, 4); var dir := -1.0 if sh.flip else 1.0
	var mid := win.position.x + win.size.x / 2.0; var ground := win.end.y - 9.0; var fly := -8.0 if s.flying else 0.0
	var tier: String = {"front": "l", "close": "x", "wide": "p"}.get(kind, "m"); var d := art_size(s, tier, v); var foot := Vector2(mid, ground + fly); var eye := Vector2.ZERO
	match kind:
		"stride": foot.x = mid - 8.0 * dir
		"wide": foot = Vector2(win.position.x + win.size.x * (0.62 if (int(sh.seed) / 5) % 2 == 0 else 0.36), ground + 2.0 + fly)
		"front": foot = Vector2(mid, ground + 5.0 + fly)
		"pack": foot = Vector2(mid + 2.0, ground + 4.0 + fly)
		"charge": foot = Vector2(mid + dir * 6.0, ground + fly)
		"pounce": foot = Vector2(mid - dir * 2.0, ground - 20.0)
		"close":
			# Close enough that it does not fit. The frame is set on its eye: a third of the way down, a little behind the middle so
			# there is room in front of its face. Then it is settled so that it never hangs above the bottom edge.
			var eo := eye_off(s, v, sh.flip); var want := Vector2(mid - dir * 4.0, win.position.y + win.size.y * 0.40)
			foot = want - eo; foot.y = max(foot.y, win.end.y - 5.0)
			if d.x <= win.size.x - 12.0: foot.x = clampf(foot.x, win.position.x + 6.0 + d.x / 2.0, win.end.x - 6.0 - d.x / 2.0)      # narrow enough to show from end to end
			var ex: float = clampf(foot.x + eo.x, win.position.x + 22.0, win.end.x - 22.0); foot.x = ex - eo.x                       # the eye stays well inside, whatever else gives
			var ey: float = clampf(foot.y + eo.y, win.position.y + 16.0, win.end.y - 30.0); foot.y = max(ey - eo.y, win.end.y - 5.0) if d.y > win.size.y - 12.0 else foot.y
			eye = foot + eo
	var r := Rect2(foot.x - d.x / 2.0, foot.y - d.y, d.x, d.y); var vis := r.intersection(win)
	return {"kind": kind, "tier": tier, "foot": foot, "rect": r, "size": d, "eye": eye, "seen": (vis.get_area() / max(1.0, r.get_area())) if vis.size.x > 0.0 and vis.size.y > 0.0 else 0.0}

static func fault(card: Dictionary, win: Rect2) -> String:
	## What is wrong with how this card frames its creature, or "" when nothing is. The rules every staging must keep:
	## a creature shown whole is wholly inside the frame and clear of the plates along the bottom; it is never a speck; and a
	## close-up keeps the front and top of the creature (where its head is) in the frame, with more than a third of it showing.
	var pl := place(card, win); var r: Rect2 = pl.rect; var kind: String = pl.kind; var share: float = r.get_area() / win.get_area()
	if kind == "close":
		var e: Vector2 = pl.eye
		if float(pl.seen) < 0.22: return "close-up shows only %d%% of it" % int(float(pl.seen) * 100.0)
		if e.x < win.position.x + 14.0 or e.x > win.end.x - 14.0 or e.y < win.position.y + 10.0: return "close-up loses its eye off the side or top"
		if e.y > win.end.y - 18.0: return "close-up puts its eye under the plates"
		if r.end.y < win.end.y - 8.0 and r.size.y > win.size.y * 0.6: return "close-up leaves it hanging above the bottom"
		return ""
	var slack := 0.80 if kind in ["charge", "pounce"] else 0.985                       # a tilted creature is measured by its upright box, which is a little generous
	if float(pl.seen) < slack: return "%d%% of it is outside the frame" % int((1.0 - float(pl.seen)) * 100.0)
	if kind != "pounce" and r.end.y > win.end.y - 1.0: return "its feet are under the frame's edge"
	if share < (0.012 if kind == "wide" else 0.05): return "too small in the frame (%.1f%% of it)" % (share * 100.0)
	if kind == "wide" and share > 0.26: return "too large for a wide shot"
	return ""

static func paint(ci: CanvasItem, card: Dictionary, win: Rect2, t: float) -> void:
	var s = DB.species[card.sp]; var sh := shot(card); var kind: String = sh.kind; var sd: int = sh.seed; var z := int(s.size); var b: Array = s.get("box", [0, 0, z, z])
	var bw := float(b[2]); var bh := float(b[3]); var tint: Color = TIME_TINT[sh.time]; var v := int(card.v)
	var bgname: String = String(s.biome) if ResourceLoader.exists("res://assets/cards/bg_%s.png" % s.biome) else "boss"
	var elem: Color = Creature.ELEM_COL[s.element]
	ci.draw_rect(win, Color("1a1420"))
	# ---- the country behind it: painted at the size it is shown. Where the camera stands decides how much sky there is.
	var wide := kind == "wide"
	var bx: Texture2D = DB.t("cards/bgx_" + (String(s.biome) if ResourceLoader.exists("res://assets/cards/bgx_%s.png" % s.biome) else "boss"))
	var cam_y: float = {"front": 28.0, "pounce": 24.0, "charge": 44.0, "close": 40.0, "wide": 42.0}.get(kind, 50.0)
	cam_y = min(cam_y, 160.0 - win.size.y); var px0: float = sh.pan * (240.0 - win.size.x)
	blit(ci, bx, Rect2(0, 0, 240, 160), Vector2(win.position.x - px0, win.position.y - cam_y), 1.0, win, false, tint if kind != "close" else tint.darkened(0.15))
	if wide and SIGHT.has(s.biome):                                                              # the island's landmark, far off on the horizon
		var m: Dictionary = DB.props[SIGHT[s.biome]]; var lw := float(m.w) * 0.5; var lh := float(m.h) * 0.5; var lx := win.position.x + (16.0 if (sd / 5) % 2 == 0 else win.size.x - lw - 16.0)
		ci.draw_texture_rect_region(DB.t("world/props"), Rect2(lx, win.position.y + (104.0 - cam_y) - lh, lw, lh), Rect2(float(m.x), float(m.y), float(m.w), float(m.h)), Color(0.62, 0.68, 0.8) * tint)
	# ---- sun, moon, stars
	var sun := Vector2(win.position.x + (22.0 if sh.flip else win.size.x - 24.0), win.position.y + (16.0 if sh.time != 1 else 34.0))
	if sh.time == 1 and kind != "close":
		for r in [15.0, 11.0, 8.0]: ci.draw_circle(sun, r, Color(1.0, 0.82, 0.5, 0.18))
		ci.draw_circle(sun, 6.0, Color(1.0, 0.92, 0.7, 0.9))
	elif sh.time == 2:
		for i in 16: ci.draw_rect(Rect2(win.position.x + (i * 53 + sd) % int(win.size.x - 2), win.position.y + 3 + (i * 17 + sd / 3) % 34, 1, 1), Color(1, 1, 1, 0.5 + 0.5 * sin(t * 4.0 + i)))
		if kind != "close": ci.draw_circle(sun, 7.0, Color(0.92, 0.95, 1.0, 0.95)); ci.draw_circle(sun + Vector2(3, -2), 6.0, Color(0.42, 0.48, 0.82).darkened(0.25))
	# ---- the creature, staged
	var pl := place(card, win); var foot: Vector2 = pl.foot; var d: Vector2 = pl.size; var dir := -1.0 if sh.flip else 1.0
	var mid := win.position.x + win.size.x / 2.0; var ground := win.end.y - 9.0; var lit := Color.WHITE if sh.time < 2 else Color(0.78, 0.84, 1.0)
	var fly := -8.0 if s.flying else 0.0
	var shadow := func(x: float, w: float): ci.draw_texture_rect(DB.t("fx/shadow"), Rect2(x - w / 2.0, ground - 3.0, w, 7.0), false, Color(1, 1, 1, 0.75))
	match kind:
		"stand":
			shadow.call(foot.x, d.x * 0.8); _creature(ci, card, "m", 0, foot, win, sh.flip, lit)
		"stride":
			shadow.call(foot.x, d.x * 0.8); _creature(ci, card, "m", 3, foot, win, sh.flip, lit)
			for i in 3: ci.draw_circle(Vector2(foot.x - (d.x * 0.5 + 5.0 + i * 7.0) * dir, ground - 2.0 - i), 3.0 - i * 0.8, Color(1, 1, 1, 0.35 - i * 0.1))
		"wide":
			shadow.call(foot.x, d.x * 0.8); _creature(ci, card, "p", 2, foot, win, sh.flip, lit)
		"front":
			for i in 9:                                                                         # light fans out behind it
				var a := -PI / 2 + (i - 4) * 0.36; var c0 := Vector2(mid, ground - 20.0)
				ci.draw_colored_polygon(PackedVector2Array([c0, c0 + Vector2.from_angle(a - 0.08) * 90.0, c0 + Vector2.from_angle(a + 0.08) * 90.0]), Color(elem.r, elem.g, elem.b, 0.14) if sh.time == 2 else Color(1, 1, 0.85, 0.13))
			shadow.call(mid, d.x * 0.9); _creature(ci, card, "l", 11, foot, win, false, lit)
		"pack":
			# the others stand past the ends of the one in front and further up the field, so three animals never read as one
			var d2 := art_size(s, "p", v); var haze := lit.darkened(0.3).lerp(Color(0.6, 0.7, 0.9), 0.25)
			var pdx: float = min(d.x * 0.5 + d2.x * 0.3, win.size.x / 2.0 - d2.x * 0.3)
			_creature(ci, card, "p", 2, Vector2(mid - pdx, ground - clampf(d.y * 0.45, 10.0, 26.0) + fly), win, sh.flip, haze)
			_creature(ci, card, "p", 4, Vector2(mid + pdx + 2.0, ground - clampf(d.y * 0.3, 7.0, 18.0) + fly), win, sh.flip, haze)
			shadow.call(foot.x, d.x * 0.8); _creature(ci, card, "m", 1, foot, win, sh.flip, lit)
		"charge":
			for i in 7:                                                                         # the air torn behind it
				var y := win.position.y + 14.0 + i * 12.0 + (sd + i * 5) % 7; var x0 := mid - dir * (20.0 + (i * 13) % 30); var ln := 26.0 + (i * 17) % 30
				ci.draw_rect(Rect2(min(x0, x0 - dir * ln), y, ln, 1), Color(1, 1, 1, 0.55)); ci.draw_rect(Rect2(min(x0 - dir * 6.0, x0 - dir * (ln + 6.0)), y + 1, ln * 0.6, 1), Color(1, 1, 1, 0.25))
			for i in 4: ci.draw_circle(Vector2(foot.x - dir * (d.x * 0.5 + i * 8.0), ground - 1.0 - i * 2.0), 4.5 - i, Color(1, 0.96, 0.86, 0.45 - i * 0.1))
			ci.draw_set_transform(foot, -0.14 * dir, Vector2.ONE)
			_creature(ci, card, "m", 7, Vector2.ZERO, Rect2(-300, -300, 600, 600), sh.flip, lit); ci.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
		"close":
			for r in [46.0, 34.0, 24.0]: ci.draw_circle(Vector2(mid + dir * 10.0, win.position.y + 44.0), r, Color(elem.r, elem.g, elem.b, 0.10))
			_creature(ci, card, "x", 0, foot, win, sh.flip, lit)
		"pounce":
			ci.draw_texture_rect(DB.t("fx/shadow"), Rect2(mid + dir * 14.0 - d.x * 0.3, ground - 2.0, d.x * 0.6, 6.0), false, Color(1, 1, 1, 0.5))
			for i in 5: ci.draw_line(Vector2(mid - dir * (30.0 - i * 6.0), win.position.y + 8.0 + i * 5.0), Vector2(mid - dir * (8.0 - i * 5.0), win.position.y + 26.0 + i * 7.0), Color(1, 1, 1, 0.22), 1.0)
			ci.draw_set_transform(foot, 0.30 * dir, Vector2.ONE)
			_creature(ci, card, "m", 9, Vector2.ZERO, Rect2(-300, -300, 600, 600), sh.flip, lit); ci.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	# ---- the edges of the picture fall away, so the eye stays on the creature
	for i in 5:
		var a := 0.20 - i * 0.04; ci.draw_rect(Rect2(win.position.x, win.position.y + i * 2.0, win.size.x, 2), Color(0.05, 0.03, 0.1, a * 0.8)); ci.draw_rect(Rect2(win.position.x, win.end.y - 2.0 - i * 2.0, win.size.x, 2), Color(0.05, 0.03, 0.1, a))
		ci.draw_rect(Rect2(win.position.x + i * 2.0, win.position.y, 2, win.size.y), Color(0.05, 0.03, 0.1, a * 0.7)); ci.draw_rect(Rect2(win.end.x - 2.0 - i * 2.0, win.position.y, 2, win.size.y), Color(0.05, 0.03, 0.1, a * 0.7))
	if sh.time == 2 or String(s.element) in ["fire", "crystal", "storm"]:                       # embers, sparks, motes: whatever its element sheds
		for i in 8:
			var px := win.position.x + fposmod(i * 41.0 + sd % 31 + sin(t * 1.3 + i) * 5.0, win.size.x - 4.0) + 2.0; var py := win.position.y + fposmod(i * 23.0 - t * (9.0 + i), win.size.y - 6.0) + 3.0
			ci.draw_rect(Rect2(px, py, 1, 1), Color(elem.r, elem.g, elem.b, 0.9).lightened(0.4))
