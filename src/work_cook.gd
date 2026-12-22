class_name WorkCook
extends WorkGame
## Cooking by hand at the Staff Kitchen (0.88.0), seen from above: a cutting board on the left, the stove on the right, and the bowls the
## prepared food waits in along the front. What is on the bench is the recipe being cooked, and the steps are the ones it needs:
##   knead the dough (wheat): push it away to the gold line and let it fold back, five times;
##   cut each ingredient: draw the knife down through it along each gold line, all the way through;
##   mash the berries: press the masher down on each one as they roll about the bowl;
##   then cook it. A pan for a sear: heat it, drag the bowls in, flip each piece when the bar over it reaches the green and
##   take it out when its bar reaches the green again. Or a pot for a stew: hold it at a simmer, stir before it catches, and add each bowl when the
##   ring comes round to its mark;
##   and serve it: pour the juices over along the line, or ladle it into the bowl, and salt it if the recipe has salt.
## The heat follows the dial slowly, and an open hearth wanders: the better kitchens hold it steadier. Nothing burns by itself
## before it is in the pan, and nothing is lost to a slow hand except some colour on the food.

const BOARD := Rect2(10, 32, 200, 156)          # the cutting board
const MID := Vector2(110, 110)                  # the middle of the board
const STOVE := Rect2(222, 20, 166, 172)
const HOB := Vector2(304, 104)                  # where the pan or the pot sits
const PAN_R := 52.0
const POT_R := 50.0
const TRACK := Rect2(236, 218, 136, 8)          # the heat dial's track
const ROW_Y := 226.0                            # the bowls along the front of the bench
const DOUGH := Vector2(110, 152)
const DOUGH_R := 22.0
const KNEADS := 5
const PLATE_R := 52.0
const CUTS := ["mushroom", "pumpkin", "coconut", "lotus", "glowcap", "pear", "chili", "yam", "starfruit", "meat"]
const POTTED := ["coconut", "lotus", "glowcap", "barley"]
const WORD := {"meat": "meat", "mushroom": "mushrooms", "pumpkin": "pumpkin", "coconut": "coconut", "lotus": "lotus root", "glowcap": "glowcaps", "pear": "prickly pears",
	"chili": "chili", "yam": "yams", "starfruit": "starfruit", "berries": "berries", "frostberry": "frostberries", "wheat": "dough", "barley": "barley"}
const TAG := {"meat": "Meat", "mushroom": "Mushroom", "pumpkin": "Pumpkin", "coconut": "Coconut", "lotus": "Lotus", "glowcap": "Glowcap", "pear": "Pear", "chili": "Chili", "yam": "Yam", "starfruit": "Starfruit"}
const RAW := {"meat": "b8404a", "mushroom": "dccaa8", "pumpkin": "f09a3a", "coconut": "f4f0e6", "lotus": "f0dcd0", "glowcap": "8ae0e8", "pear": "e0507e", "chili": "d83a2a", "yam": "cfa8dc", "starfruit": "f0d850", "bread": "f0dcb0", "barley": "e0d0a0"}
const GOLDEN := {"meat": "8e4e26", "mushroom": "b07636", "pumpkin": "cc6c18", "coconut": "d8b070", "lotus": "d8a060", "glowcap": "58a8a0", "pear": "b04048", "chili": "9e2412", "yam": "c88a48", "starfruit": "d89a2a", "bread": "d69a48", "barley": "c8a060"}

var plan := []                  # each step: {"do": knead / cut / mash / sear / simmer / serve, "k": what}
var dish := "food"
var ins := {}
var salt := false
var sauce := ""                 # what the sauce is made of, for a seared dish: berries, frostberry, or "" for the pan juices
var ez := 1.0                   # how forgiving this kitchen is: the hand's ease and the model's steadiness together
var rest := 0.0                 # a moment to look at a finished step before the next
var bowls := []                 # {k, ready, into, cue, added, pos}
var carry := -1                 # the bowl in hand
var parts := []                 # steam, spatter, smoke, crumbs, salt: {p, v, t, life, c, s}
var snd_t := 0.0
# the heat
var heat := 0.06
var want := 0.06
var on_dial := false
var in_band := 0.0
var all_time := 0.0
# kneading
var knead_n := 0
var kneading := false
var stretch := 0.0
var knead_want := 48.0
var fold_t := 0.0
var smooth := 0.0
var torn := 0
var knead_sc := []
# cutting
var food := ""
var cuts := []                  # where it has been cut, along the food
var guides := []                # {x, done, sc}
var stroke := {}
var strays := 0
var scraps := []                # crumbs left on the board after cutting
# mashing
var berries := []               # {p, v, burst, r}
var mashes := 0
var misses := 0
var juice := 0.0
var splats := []
# searing
var pieces := []                # {k, p, d: [under first, under second], side, mult, sc, flip}
var lay_sc := []
var on_plate := []              # pieces taken out, where they lie on the plate
# simmering
var prog := 0.0
var stick := 0.0
var foam := 0.0
var scorches := 0
var spills := 0
var stir_a := 0.0
var stir_v := 0.0
var stirring := false
var chunks := []                # what floats in the pot
var add_sc := []
var specks := []                # burnt bits, once it has caught
var base_col := Color("c8c0b0")
var done_col := Color("9a6a40")
# serving
var serve_phase := 0            # 0: pour or ladle, 1: salt, 2: done
var trail := []
var drizzling := false
var drip_off := 0.0
var drip_seen := 0.0
var ladles := 0
var ladle_sc := []
var ladle_on := false
var fill := 0.0
var salt_amt := 0.0
var salting := false
var salt_dots := []

# ------------------------------------------------------------------ the recipe
func begin() -> void:
	view = "top"; ez = ease * (1.0 + 0.12 * float(tier - 1))
	ins = opts.get("in", {"meat": 1}); var out: Dictionary = opts.get("out", {"food": 1})
	dish = String(out.keys()[0]) if not out.is_empty() else "food"
	salt = ins.has("salt"); var mash_k := "berries" if ins.has("berries") else ("frostberry" if ins.has("frostberry") else "")
	var potted := false
	for k in POTTED: potted = potted or ins.has(k)
	var solid := ins.has("wheat")
	for k in CUTS: solid = solid or ins.has(k)
	if not solid: potted = true                                                         # nothing to lay in a pan: berries on their own are stewed down
	sauce = mash_k if not potted else ""
	if ins.has("wheat"): plan.append({"do": "knead", "k": "wheat"}); bowls.append({"k": "bread", "ready": false, "into": "pan"})
	if ins.has("barley"): bowls.append({"k": "barley", "ready": true, "into": "pot"})
	for k in CUTS:
		if ins.has(k): plan.append({"do": "cut", "k": k}); bowls.append({"k": k, "ready": false, "into": "pot" if potted else "pan"})
	if mash_k != "": plan.append({"do": "mash", "k": mash_k}); bowls.append({"k": mash_k, "ready": false, "into": "base" if potted else "sauce"})
	plan.append({"do": "simmer" if potted else "sear", "k": ""}); plan.append({"do": "serve", "k": ""})
	for p in plan: steps.append(_step_name(p))
	for i in bowls.size(): bowls[i]["pos"] = Vector2(32 + i * 46, ROW_Y); bowls[i]["added"] = false; bowls[i]["cue"] = -1.0
	if potted:                                                                          # what goes in when: the meat browns first, then the rest
		var into := []
		for b in bowls:
			if String(b.into) == "pot": into.append(b)
		into.sort_custom(func(a, b2): return _order(String(a.k)) < _order(String(b2.k)))
		for i in into.size(): into[i]["cue"] = [[0.3], [0.2, 0.55], [0.18, 0.42, 0.66]][mini(into.size(), 3) - 1][i]
		base_col = Color({"coconut": "ece4d0", "lotus": "d8c49a", "glowcap": "6ab8c0", "barley": "c8c0a8", "frostberry": "5a68b8"}.get(_pot_kind(), "b02a3a"))
		done_col = Color({"coconut": "e0b86a", "lotus": "b8884a", "glowcap": "3a9aa8", "barley": "9a6a3a", "frostberry": "3a3a8a"}.get(_pot_kind(), "7a1428"))
	tool_note = ["", "Steadier heat than a hearth, and bigger pots: %d meals at a time." % batch, "Answers the dial fast and holds it. %d meals at a time." % batch][clampi(tier, 1, 3) - 1] if batch > 1 else ["", "Steadier heat than a hearth.", "Answers the dial fast, and holds it."][clampi(tier, 1, 3) - 1]
	_start(0)

func _order(k: String) -> int: return {"barley": 0, "meat": 1}.get(k, 2)
func _pot_kind() -> String:
	for k in ["coconut", "lotus", "glowcap", "barley"]:
		if ins.has(k): return k
	return "frostberry" if ins.has("frostberry") else "berries"
func _step_name(p: Dictionary) -> String:
	match String(p.do):
		"knead": return "Knead the dough"
		"cut": return "Cut the %s" % String(WORD[p.k])
		"mash": return "Mash the %s" % String(WORD[p.k])
		"sear": return "Sear it in the pan"
		"simmer": return "Simmer the %s" % {"coconut": "curry", "lotus": "soup", "glowcap": "broth", "barley": "stew"}.get(_pot_kind(), "berries")
	return "Season and serve" if salt else "Serve"
func now() -> String: return String(plan[step].do) if step < plan.size() else ""
func is_pot() -> bool: return String(plan[plan.size() - 2].do) == "simmer"

func _start(i: int) -> void:
	## Sets the bench out for step i.
	var p: Dictionary = plan[i]
	match String(p.do):
		"knead": hint = "Press the dough and push it up to the gold line. Let go there."; knead_want = 44.0
		"cut":
			food = String(p.k); cuts.clear(); guides.clear(); stroke = {}; strays = 0
			for x in _guide_xs(food): guides.append({"x": x, "done": false, "sc": 0.0})
			hint = "Draw the knife down through the %s on each gold line." % String(WORD[food])
		"mash":
			berries.clear(); mashes = 0; misses = 0; juice = 0.0; splats.clear(); var n := 7 if String(p.k) == "berries" else 9
			for k in n: berries.append({"p": MID + Vector2.RIGHT.rotated(k * 2.4) * rng.randf_range(8.0, 34.0), "v": Vector2.RIGHT.rotated(rng.randf() * TAU) * rng.randf_range(12.0, 20.0), "burst": false, "r": 6.0 if String(p.k) == "berries" else 5.0})
			hint = "Press the masher down on each berry to crush it."
		"sear": hint = "Turn up the heat. Then drag each bowl into the pan."; in_band = 0.0; all_time = 0.0
		"simmer": hint = "Turn the heat up until the pot simmers in the green."; in_band = 0.0; all_time = 0.0; prog = 0.0; stick = 0.0
		"serve":
			serve_phase = 0; trail.clear()
			hint = "Ladle it from the pot into the bowl. Aim for the middle." if is_pot() else ("Drag along the dotted line to drizzle the sauce." if sauce != "" else "Drag along the dotted line to pour the juices over.")

func _finish_step() -> void:
	rest = 0.8
func _advance() -> void:
	if step + 1 >= plan.size(): hint = "Served."; Sfx.play("bell", 0.5); wrap_up(1.6); return
	next_step(""); _start(step); stepped.emit()

# ------------------------------------------------------------------ the shapes of things on the board
func _len(k: String) -> float: return {"meat": 132.0, "mushroom": 104.0, "glowcap": 104.0, "pumpkin": 84.0, "coconut": 58.0, "lotus": 136.0, "pear": 106.0, "chili": 140.0, "yam": 128.0, "starfruit": 124.0}.get(k, 100.0)
func _guide_xs(k: String) -> Array:
	var L := _len(k)
	match k:
		"mushroom", "glowcap": return [24.0, 36.0, 81.0, 93.0]
		"pear": return [16.0, 32.0, 74.0, 90.0]
		"yam": return [20.0, 40.0, 88.0, 108.0]
		"starfruit": return [19.0, 39.0, 85.0, 105.0]
		"chili": return [30.0, 48.0, 66.0, 84.0, 102.0, 120.0]
		"coconut": return [14.5, 29.0, 43.5]
		"lotus": return [22.0, 44.0, 68.0, 92.0, 114.0]
	var n := 4; var out := []
	for i in n: out.append(roundf(L * float(i + 1) / float(n + 1)))
	return out
func _prof(k: String, x: float) -> Vector2:
	## The food's outline at a point along it: how far above and below its middle line it reaches. (0, 0) where there is none.
	var v := _outline(k, x)
	return v if v.y - v.x >= 1.0 else Vector2.ZERO
func _outline(k: String, x: float) -> Vector2:
	var L := _len(k)
	if x < 0.0 or x >= L: return Vector2.ZERO
	match k:
		"meat":
			var e := minf(x, L - x); var h := 22.0
			if e < 12.0: h = 22.0 * sqrt(maxf(0.0, 1.0 - pow((12.0 - e) / 12.0, 2.0)))
			return Vector2(-h + 2.0 * sin(x * 0.09), h - 1.5 * sin(x * 0.13 + 1.0))
		"mushroom", "glowcap":
			var u := x if x < 57.0 else x - 57.0
			if u >= 47.0: return Vector2.ZERO
			if u < 17.0: return Vector2(-5.0, 5.0) if u > 1.0 else Vector2(-4.0, 4.0)
			var h2 := 19.0 * sqrt(maxf(0.0, 1.0 - pow((u - 17.0) / 30.0, 2.0)))
			return Vector2(-h2, h2) if h2 >= 1.0 else Vector2.ZERO
		"pumpkin", "coconut":
			var r := L / 2.0; var h3 := sqrt(maxf(0.0, r * r - pow(x + 0.5 - r, 2.0))) * (0.9 if k == "pumpkin" else 1.0)
			return Vector2(-h3, h3) if h3 >= 1.0 else Vector2.ZERO
		"lotus":
			var e2 := minf(x, L - x); var h4 := 14.0 - 4.0 * exp(-pow((x - 68.0) / 5.0, 2.0))
			if e2 < 6.0: h4 *= sqrt(maxf(0.0, 1.0 - pow((6.0 - e2) / 6.0, 2.0)))
			return Vector2(-h4, h4) if h4 >= 1.0 else Vector2.ZERO
		"pear", "yam", "starfruit":
			var w: float = {"pear": 48.0, "yam": 60.0, "starfruit": 58.0}[k]; var gap: float = {"pear": 58.0, "yam": 68.0, "starfruit": 66.0}[k]
			var u2 := x if x < w else x - gap
			if u2 < 0.0 or u2 >= w: return Vector2.ZERO
			var hh: float = {"pear": 16.0, "yam": 15.0, "starfruit": 15.0}[k] * sqrt(maxf(0.0, 1.0 - pow((u2 + 0.5 - w / 2.0) / (w / 2.0), 2.0)))
			if k == "yam": hh *= 1.0 + 0.1 * sin(u2 * 0.4 + (0.0 if x < w else 2.0))
			return Vector2(-hh, hh) if hh >= 1.0 else Vector2.ZERO
		"chili":
			var bend := 6.0 * sin(x / L * PI)
			if x < 10.0: return Vector2(-2.0 + bend, 2.0 + bend)
			var h5 := 9.0 if x < 22.0 else 9.0 * (1.0 - pow((x - 22.0) / 118.0, 1.6))
			if x < 14.0: h5 = 9.0 * sqrt((x - 9.0) / 5.0)
			return Vector2(-maxf(1.0, h5) + bend, maxf(1.0, h5) + bend)
	return Vector2.ZERO
func _origin() -> Vector2: return Vector2(roundf(MID.x - _len(food) / 2.0), MID.y - 6.0)
func _shift(x: float) -> float:
	## Each cut piece slides a little away from the next, so the cuts can be seen.
	var idx := 0
	for c in cuts:
		if x > float(c): idx += 1
	return float(idx) * 4.0 - float(cuts.size()) * 2.0
func to_local(sx: float) -> float:
	var l := sx - _origin().x; return l - _shift(l - _shift(l))
func guide_screen_x(i: int) -> float:
	var gx := float(guides[i].x); return _origin().x + gx + _shift(gx)

# ------------------------------------------------------------------ the hand
func press(p: Vector2) -> void:
	if rest > 0.0: return
	if _cooking() and (p.distance_to(knob()) < 12.0 or Rect2(TRACK.position.x - 6, TRACK.position.y - 8, TRACK.size.x + 12, TRACK.size.y + 14).has_point(p)):
		on_dial = true; _dial(p); Sfx.play("grab", 0.3); return
	match now():
		"knead":
			if fold_t <= 0.0 and p.distance_to(DOUGH) < DOUGH_R + 8.0: kneading = true; stretch = 0.0; Sfx.play("grab", 0.3)
		"cut": stroke = {"xs": [], "lo": p.y, "hi": p.y, "done": false, "last": p}; _trace(p, p)
		"mash": _mash(p)
		"sear":
			for i in bowls.size():
				if _bowl_live(i) and p.distance_to(bowls[i].pos) < 20.0: carry = i; Sfx.play("grab", 0.4); return
			var best := -1; var bd := 13.0
			for i in pieces.size():
				var pc: Dictionary = pieces[i]
				if int(pc.side) < 2 and p.distance_to(pc.p) < bd: bd = p.distance_to(pc.p); best = i
			if best >= 0: _turn(best)
		"simmer":
			for i in bowls.size():
				if _bowl_live(i) and p.distance_to(bowls[i].pos) < 20.0: carry = i; Sfx.play("grab", 0.4); return
			if p.distance_to(HOB) < POT_R: stirring = true; stir_a = (p - HOB).angle()
		"serve":
			if serve_phase == 0 and is_pot():
				if p.distance_to(HOB) < POT_R + 6.0: ladle_on = true; Sfx.play("water", 0.3)
			elif serve_phase == 0:
				if p.distance_to(_drip_pts()[0]) < 14.0: drizzling = true; trail = [p]; drip_off = 0.0; drip_seen = 0.0; Sfx.play("pour", 0.35)
				else: say("Start at the gold ring on the left of the line.")
			elif serve_phase == 1 and p.distance_to(MID) < PLATE_R + 10.0: salting = true

func release(p: Vector2) -> void:
	on_dial = false
	match now():
		"knead":
			if kneading:
				var edge := _dough_edge(); var line := _knead_line(); kneading = false
				if stretch < 10.0: return                                                                         # only touched: not a knead
				var sc := near(edge, line, 3.0 * ez, 14.0)
				knead_sc.append(sc); smooth = minf(1.0, smooth + sc / float(KNEADS)); knead_n += 1; fold_t = 0.35; Sfx.play("thud", 0.5)
				word(sc, "Smooth", "A little short" if edge > line else "A little far", "Too short" if edge > line else "Too far", Vector2(DOUGH.x, line - 10.0))
				_after_knead()
		"cut":
			if not stroke.is_empty() and not bool(stroke.done) and not (stroke.xs as Array).is_empty():
				pop("Not all the way through", p + Vector2(0, -14), GOLD); say("Start above the food and draw the knife right through it.")
			stroke = {}
		"sear", "simmer":
			stirring = false
			if carry >= 0:
				var b: Dictionary = bowls[carry]; carry = -1
				if p.distance_to(HOB) < (PAN_R if now() == "sear" else POT_R) + 6.0: _tip(b)
		"serve":
			if ladle_on:
				ladle_on = false
				if p.distance_to(MID) >= PLATE_R: say("Let go over the bowl on the board.")
				else:
					var sc2 := near(p.distance_to(MID), 0.0, 5.0 * ez, 24.0); ladle_sc.append(sc2); ladles += 1; fill = float(ladles) / 2.0; Sfx.play("pour", 0.5)
					word(sc2, "Neat", "A little splash", "Spilt on the rim", p + Vector2(0, -16))
					for k in 6: parts.append({"p": p + Vector2(rng.randf_range(-8, 8), rng.randf_range(-4, 4)), "v": Vector2(rng.randf_range(-6, 6), rng.randf_range(-24, -12)), "t": 0.0, "life": 1.0, "c": Color(1, 1, 1, 0.5), "s": 2.0})
					if ladles >= 2: _served(_avg(ladle_sc))
			elif drizzling:
				drizzling = false; _drizzled()
			elif salting:
				salting = false
				if salt_amt > 0.04:
					var sc3 := near(salt_amt, 0.55, 0.07 * ez, 0.25); mark("Salt", sc3); word(sc3, "Just right", "A touch under" if salt_amt < 0.55 else "A touch salty", "Bland" if salt_amt < 0.55 else "Too salty", MID + Vector2(0, -PLATE_R - 8))
					serve_phase = 2; _advance()

func moved(p: Vector2, rel: Vector2) -> void:
	if on_dial and held: _dial(p); return
	match now():
		"knead":
			if kneading and held:
				stretch = clampf(DOUGH.y - p.y, 0.0, 140.0)
				if _dough_edge() < _knead_line() - 26.0 * ez:                                                 # pushed through: the dough tears
					kneading = false; knead_sc.append(0.0); torn += 1; knead_n += 1; fold_t = 0.35; pop("Torn", Vector2(DOUGH.x, _knead_line() - 10.0), RED); Sfx.play("fumble", 0.5); _after_knead()
		"cut":
			if not stroke.is_empty() and held: _trace(p - rel, p)
		"simmer":
			if stirring and held:
				var r := p.distance_to(HOB); var a := (p - HOB).angle()
				if r > 8.0 and r < POT_R + 4.0:
					var da := wrapf(a - stir_a, -PI, PI); stick = maxf(0.0, stick - absf(da) / TAU * 0.5); stir_v = lerpf(stir_v, da * 30.0, 0.3)
				stir_a = a
		"serve":
			if drizzling and held:
				var pts := _drip_pts(); var last: Vector2 = trail[trail.size() - 1]
				if p.x <= last.x: return
				var d := _off_path(p); drip_seen += p.x - last.x; drip_off += minf(d, 16.0) * (p.x - last.x); trail.append(p)
				if p.x >= pts[pts.size() - 1].x: drizzling = false; _drizzled()

func _after_knead() -> void:
	knead_want = 44.0 + float(knead_n) * 4.0 + rng.randf_range(-3.0, 3.0)                                 # the dough gets springier: each push a little longer
	if knead_n >= KNEADS:
		var sc := _avg(knead_sc); mark("Kneading", sc); bowls[_bowl_of("bread")].ready = true; hint = "Kneaded."; _finish_step()

func _dial(p: Vector2) -> void: want = clampf((p.x - TRACK.position.x) / TRACK.size.x, 0.0, 1.0)
func knob() -> Vector2: return Vector2(TRACK.position.x + TRACK.size.x * want, TRACK.get_center().y)
func _cooking() -> bool: return now() == "sear" or now() == "simmer"
func band() -> Vector2:
	## The green band of the heat, as (low, high).
	var c := 0.62 if now() != "simmer" else 0.46; var h := (0.1 if now() != "simmer" else 0.09) * ez
	return Vector2(c - h, c + h)
func _bowl_of(k: String) -> int:
	for i in bowls.size():
		if String(bowls[i].k) == k: return i
	return -1
func _bowl_live(i: int) -> bool:
	if not _cooking() or rest > 0.0: return false
	var b: Dictionary = bowls[i]
	return bool(b.ready) and not bool(b.added) and String(b.into) == ("pan" if now() == "sear" else "pot")
func _avg(a: Array) -> float:
	var s := 0.0
	for v in a: s += float(v)
	return s / maxf(1.0, float(a.size()))

# ---- cutting
func _trace(a: Vector2, b: Vector2) -> void:
	## Everything the knife passed over since the last move: where it crossed the food, and how far up and down it went.
	stroke.lo = minf(float(stroke.lo), b.y); stroke.hi = maxf(float(stroke.hi), b.y)
	var n := int(ceil(a.distance_to(b) / 2.0)) + 1; var o := _origin()
	for i in n:
		var q := a.lerp(b, float(i + 1) / float(n)); var lx := to_local(q.x); var pr := _prof(food, lx)
		if pr != Vector2.ZERO and q.y >= o.y + pr.x and q.y <= o.y + pr.y: (stroke.xs as Array).append(lx)
	if bool(stroke.done) or (stroke.xs as Array).is_empty(): return
	var xs: Array = stroke.xs; var lx0 := float(xs[0]); var pr0 := _prof(food, lx0)
	if float(stroke.lo) <= o.y + pr0.x + 3.0 and float(stroke.hi) >= o.y + pr0.y - 3.0: stroke.done = true; _cut(xs)

func _cut(xs: Array) -> void:
	var sum := 0.0; var lo := 9999.0; var hi := -9999.0
	for x in xs: sum += float(x); lo = minf(lo, float(x)); hi = maxf(hi, float(x))
	var cx := sum / float(xs.size()); var best := -1; var bd := 9999.0
	for i in guides.size():
		if not bool(guides[i].done) and absf(float(guides[i].x) - cx) < bd: bd = absf(float(guides[i].x) - cx); best = i
	var at_ := Vector2(_origin().x + cx + _shift(cx), _origin().y - 30.0); Sfx.play("chop", 0.6)
	for k in 5: parts.append({"p": Vector2(at_.x, _origin().y + rng.randf_range(-12, 12)), "v": Vector2(rng.randf_range(-30, 30), rng.randf_range(-30, 10)), "t": 0.0, "life": 0.35, "c": Color(RAW.get(food, "e0d0b0")), "s": 1.0})
	for c in cuts:
		if absf(float(c) - cx) < 3.0: pop("Already cut there", at_, GOLD); return
	cuts.append(cx); cuts.sort()
	if best < 0 or bd > 12.0: strays += 1; pop("Off the line", at_, RED); Sfx.play("fumble", 0.4); return
	var place := near(bd, 0.0, 1.5 * ez, 7.0); var straight := near(hi - lo, 0.0, 2.5 * ez, 9.0); var sc := place * (0.6 + 0.4 * straight)
	guides[best].done = true; guides[best].sc = sc
	word(sc, "Clean cut", "A little off" if place < straight else "A little crooked", "Uneven" if place < straight else "Crooked", at_)
	var left := 0
	for g in guides:
		if not bool(g.done): left += 1
	if left == 0:
		var s := 0.0
		for g in guides: s += float(g.sc)
		var v := clampf(s / float(guides.size()) - 0.15 * float(strays), 0.0, 1.0); mark("%s cuts" % String(TAG[food]), v)
		for k in 10: scraps.append(Vector2(rng.randf_range(BOARD.position.x + 14, BOARD.end.x - 14), rng.randf_range(BOARD.position.y + 14, BOARD.end.y - 14)))
		bowls[_bowl_of(food)].ready = true; hint = "Cut."; _finish_step()

# ---- mashing
func _mash(p: Vector2) -> void:
	if p.distance_to(MID) > 60.0: return
	var hit := 0; var mr := 9.0 * ez
	for b in berries:
		if not bool(b.burst) and (b.p as Vector2).distance_to(p) < mr + float(b.r) - 1.0:
			b.burst = true; hit += 1; splats.append({"p": b.p, "r": float(b.r) + 3.0, "seed": rng.randi() % 7}); juice = minf(1.0, juice + 1.0 / float(berries.size()))
	mashes += 1; Sfx.play("plop" if hit > 0 else "thud", 0.5)
	if hit == 0: misses += 1; pop("Missed", p + Vector2(0, -14), GOLD)
	else: pop(["Squish", "Crushed", "Two at once", "Three!"][mini(hit, 3)] if hit > 1 else ["Squish", "Crushed", "Pop"][rng.randi() % 3], p + Vector2(0, -14), GREEN)
	var left := 0
	for b in berries:
		if not bool(b.burst): left += 1
	if left == 0:
		var sc := clampf(1.0 - 0.12 * float(misses) / ez, 0.0, 1.0); mark("Mashing", sc); word(sc, "Smooth mash", "A few misses", "Splashed about", MID + Vector2(0, -60))
		bowls[_bowl_of(String(plan[step].k))].ready = true; hint = "Mashed."; _finish_step()

# ---- searing
func _tip(b: Dictionary) -> void:
	## A bowl tipped into the pan or the pot.
	b.added = true
	if now() == "sear":
		var sc := near(heat, (band().x + band().y) / 2.0, (band().y - band().x) / 2.0, 0.25); lay_sc.append(sc)
		word(sc, "Sizzle", "Warm pan" if heat < band().x else "Very hot pan", "Cold pan" if heat < band().x else "Smoking pan", HOB + Vector2(0, -PAN_R - 6))
		var n := 1 if String(b.k) == "bread" else (3 if String(b.k) == "meat" or String(b.k) == "yam" or String(b.k) == "pumpkin" else 2)
		for i in n:
			var spot := _free_spot(String(b.k)); pieces.append({"k": String(b.k), "p": spot, "d": [0.0, 0.0], "side": 0, "mult": rng.randf_range(0.9, 1.1) * (1.15 - 0.3 * spot.distance_to(HOB) / PAN_R) * (0.8 if String(b.k) == "bread" else 1.0), "sc": 0.0, "flip": 0.0, "warned": false})
		Sfx.play("rustle", 0.6)
	else:
		var sc2 := near(prog, float(b.cue), 0.05 * ez, 0.16); add_sc.append(sc2); Sfx.play("plop", 0.6)
		word(sc2, "Right on time", "A little early" if prog < float(b.cue) else "A little late", "Too early" if prog < float(b.cue) else "Too late", HOB + Vector2(0, -POT_R - 8))
		for i in 5: chunks.append({"k": String(b.k), "a": rng.randf() * TAU, "r": rng.randf_range(8.0, POT_R - 14.0), "ph": rng.randf() * TAU})
		for i in 6: parts.append({"p": HOB + Vector2(rng.randf_range(-10, 10), 0), "v": Vector2(rng.randf_range(-30, 30), rng.randf_range(-40, -10)), "t": 0.0, "life": 0.4, "c": Color(base_col.lightened(0.3), 0.8), "s": 2.0})

func _free_spot(k: String) -> Vector2:
	var spots := [Vector2(-22, -22), Vector2(20, -24), Vector2(-26, 8), Vector2(18, 10), Vector2(-4, 32), Vector2(30, 34), Vector2(-30, 34), Vector2(0, -4)]
	if k == "bread": spots = [Vector2(0, -6), Vector2(-14, 18), Vector2(18, 14)] + spots
	for s in spots:
		var free := true
		for pc in pieces:
			if int(pc.side) < 2 and (pc.p as Vector2).distance_to(HOB + s) < (26.0 if k == "bread" or String(pc.k) == "bread" else 18.0): free = false
		if free: return HOB + s
	return HOB + Vector2(rng.randf_range(-30, 30), rng.randf_range(-30, 30))

func _turn(i: int) -> void:
	var pc: Dictionary = pieces[i]; var side := int(pc.side); var d: float = pc.d[side]
	if d < 0.2: say("Not yet: let it brown. Wait for its bar to reach the green."); pop("Not yet", (pc.p as Vector2) + Vector2(0, -14), GOLD); return
	var sc := near(d, 1.0, 0.13 * ez, 0.45); var at_: Vector2 = (pc.p as Vector2) + Vector2(0, -14)
	word(sc, "Golden", "A little pale" if d < 1.0 else "Well browned", "Pale" if d < 1.0 else "Burnt", at_)
	if side == 0:
		pc.sc = sc; pc.side = 1; pc.flip = 0.25; Sfx.play("clack", 0.4); Sfx.play("rustle", 0.5)
	else:
		pc.sc = (float(pc.sc) + sc) / 2.0; pc.side = 2; on_plate.append(pc); Sfx.play("place", 0.4)
		var all_out := true
		for q in pieces: all_out = all_out and int(q.side) == 2
		var left := false
		for b in bowls: left = left or (String(b.into) == "pan" and not bool(b.added))
		if all_out and not left:
			var s := 0.0
			for q in pieces: s += float(q.sc)
			mark("Searing", s / float(pieces.size())); mark("Heat", clampf(0.6 * in_band / maxf(0.01, all_time) + 0.4 * _avg(lay_sc), 0.0, 1.0))
			hint = "Seared."; _finish_step()

func plate_spot(i: int, n: int) -> Vector2:
	## Where the i-th piece of n lies on the plate: fanned round the middle, the bread under it all.
	var pc: Dictionary = on_plate[i]
	if String(pc.k) == "bread": return MID + Vector2(-12, -10)
	var k := 0; var m := 0
	for j in n:
		if String(on_plate[j].k) == "bread": continue
		if j < i: k += 1
		m += 1
	if m <= 3: return MID + Vector2(-float(m - 1) * 6.0, 2.0) + Vector2(12.0, 6.0) * float(k)
	var row1 := (m + 1) / 2; var r := 0 if k < row1 else 1; var c := k if r == 0 else k - row1; var in_row := row1 if r == 0 else m - row1      # more than three: two rows, overlapping
	return MID + Vector2(-float(in_row - 1) * 7.0 + 14.0 * float(c), -4.0 + 18.0 * float(r) + 3.0 * float(c))

# ---- simmering
func _simmer(dt: float) -> void:
	var bd := band(); all_time += dt
	if heat >= bd.x and heat <= bd.y: in_band += dt
	if heat > 0.2: prog = minf(1.0, prog + 0.07 * clampf(heat / 0.46, 0.0, 1.25) * dt)
	stick += 0.1 * (0.25 + heat) * (1.5 if _pot_kind() == "berries" or _pot_kind() == "frostberry" else 1.0) * dt
	if stick >= 1.0:
		scorches += 1; stick = 0.45; pop("Scorched", HOB + Vector2(0, -20), RED); Sfx.play("fumble", 0.5)
		for k in 8: specks.append(Vector2.RIGHT.rotated(rng.randf() * TAU) * rng.randf_range(6.0, POT_R - 8.0))
	if heat > bd.y + 0.04: foam = minf(1.0, foam + (heat - bd.y) * 1.6 * dt)
	else: foam = maxf(0.0, foam - 0.4 * dt)
	if foam >= 1.0:
		spills += 1; foam = 0.0; heat = maxf(0.0, heat - 0.18); pop("Boiled over", HOB + Vector2(0, -POT_R - 6), RED); Sfx.play("water", 0.7)
		for k in 10: parts.append({"p": HOB + Vector2.RIGHT.rotated(rng.randf() * TAU) * POT_R, "v": Vector2(rng.randf_range(-20, 20), rng.randf_range(-20, 20)), "t": 0.0, "life": 0.6, "c": Color(base_col.lightened(0.4), 0.9), "s": 2.0})
	stir_v = lerpf(stir_v, 0.0, 1.0 - exp(-dt * 2.0))
	for b in bowls:
		if String(b.into) == "pot" and not bool(b.added) and prog > float(b.cue) + 0.22:
			b.added = true; add_sc.append(0.0); pop("Too late", HOB + Vector2(0, -POT_R - 8), RED)
			for i in 5: chunks.append({"k": String(b.k), "a": rng.randf() * TAU, "r": rng.randf_range(8.0, POT_R - 14.0), "ph": rng.randf() * TAU})
	var due := -1
	for i in bowls.size():
		if _bowl_live(i) and prog >= float(bowls[i].cue) - 0.07 * ez: due = i
	if foam > 0.4: say("It is boiling up. Turn the heat down.")
	elif stick > 0.65: say("It is catching on the bottom. Stir in circles.")
	elif due >= 0: say("Add the %s now: drag the bowl into the pot." % String(WORD.get(bowls[due].k, "next bowl")))
	elif heat < bd.x and prog < 0.05: say("Turn the heat up until the pot simmers in the green.")
	elif heat < bd.x: say("Too cool: it has stopped simmering. Turn the heat up.")
	else: say("Keep it simmering. Stir now and then.")
	if prog >= 1.0:
		mark("Heat", clampf(in_band / maxf(0.01, all_time) * 1.1, 0.0, 1.0)); mark("Stirring", clampf(1.0 - 0.3 * float(scorches) - 0.25 * float(spills), 0.0, 1.0))
		if not add_sc.is_empty(): mark("Timing", _avg(add_sc))
		hint = "Cooked."; Sfx.play("water", 0.5); _finish_step()

# ---- serving
func _drip_pts() -> Array:
	var out := []
	for i in 13:
		var t := float(i) / 12.0; out.append(MID + Vector2(-40.0 + 80.0 * t, 4.0 - 14.0 * sin(t * TAU * 0.9)))
	return out
func _off_path(p: Vector2) -> float:
	var pts := _drip_pts(); var best := 999.0
	for i in pts.size() - 1:
		var a: Vector2 = pts[i]; var b: Vector2 = pts[i + 1]; var t := clampf((p - a).dot(b - a) / (b - a).length_squared(), 0.0, 1.0); best = minf(best, p.distance_to(a.lerp(b, t)))
	return best
func _drizzled() -> void:
	var pts := _drip_pts(); var span: float = pts[pts.size() - 1].x - pts[0].x
	var cover := clampf(drip_seen / span, 0.0, 1.0); var sc := clampf((1.0 - maxf(0.0, drip_off / maxf(1.0, drip_seen) - 2.0 * ez) / (7.0 * ez)) * cover, 0.0, 1.0)
	word(sc, "Neatly done", "A little wobbly", "Messy" if cover > 0.8 else "Only half done", MID + Vector2(0, -PLATE_R - 8)); _served(sc)
func _served(sc: float) -> void:
	mark("Plating", sc)
	if salt: serve_phase = 1; say("Hold over the dish to salt it. Let go in the green.")
	else: serve_phase = 2; _advance()

# ------------------------------------------------------------------ the clock
func tick(dt: float) -> void:
	if rest > 0.0:
		rest -= dt
		if rest <= 0.0: _advance()
	fold_t = maxf(0.0, fold_t - dt)
	var resp: float = [0.3, 0.42, 0.65][clampi(tier, 1, 3) - 1]; var wander: float = [0.07, 0.035, 0.0][clampi(tier, 1, 3) - 1]
	var aim := want + wander * sin(age * 0.7) * sin(age * 0.23 + 1.0) if want > 0.08 else want
	heat = move_toward(heat, clampf(aim, 0.0, 1.0), resp * dt)
	match now():
		"mash":
			for b in berries:
				if bool(b.burst): continue
				b.p += (b.v as Vector2) * dt; var off: Vector2 = (b.p as Vector2) - MID
				if off.length() > 44.0 - float(b.r): b.p = MID + off.normalized() * (44.0 - float(b.r)); b.v = (b.v as Vector2).bounce(off.normalized()).rotated(rng.randf_range(-0.4, 0.4))
		"sear": _sear(dt)
		"simmer":
			if rest <= 0.0: _simmer(dt)
		"serve":
			if salting and held:
				salt_amt = minf(1.0, salt_amt + 0.42 * dt)
				if rng.randf() < 0.7: salt_dots.append(mouse + Vector2(rng.randf_range(-6, 6), rng.randf_range(4, 10)))
	_effects(dt)

func _sear(dt: float) -> void:
	var bd := band(); var any := false
	for pc in pieces:
		if int(pc.side) >= 2: continue
		any = true; pc.flip = maxf(0.0, float(pc.flip) - dt)
		var rate := 0.24 * pow(clampf((heat - 0.18) / 0.44, 0.0, 2.2), 1.3) * float(pc.mult); var s := int(pc.side)
		pc.d[s] = float(pc.d[s]) + rate * dt
		if float(pc.d[s]) > 1.55 and not bool(pc.warned): pc.warned = true; pop("Burning", (pc.p as Vector2) + Vector2(0, -14), RED)
	if any:
		all_time += dt
		if heat >= bd.x and heat <= bd.y: in_band += dt
	if rest > 0.0: return
	var waiting := false; var unturned := false                                                                # what to do now, in a line
	for bw in bowls: waiting = waiting or (String(bw.into) == "pan" and not bool(bw.added))
	for pc in pieces: unturned = unturned or int(pc.side) == 0
	if heat > bd.y + 0.12 and any: say("Too hot: it will burn. Turn the heat down.")
	elif pieces.is_empty(): say("Turn up the heat. Then drag each bowl into the pan." if heat < bd.x else "The pan is hot. Drag each bowl into the pan.")
	elif waiting: say("Drag the other bowl into the pan too.")
	elif unturned: say("Click each piece to flip it when its bar is in the green.")
	else: say("Click each piece to take it out when its bar is green again.")

func _effects(dt: float) -> void:
	for p in parts.duplicate():
		p.t = float(p.t) + dt; p.p = (p.p as Vector2) + (p.v as Vector2) * dt
		if float(p.t) >= float(p.life): parts.erase(p)
	snd_t -= dt
	if now() == "sear":
		for pc in pieces:
			if int(pc.side) >= 2 or heat < 0.3: continue
			if rng.randf() < dt * 5.0 * heat: parts.append({"p": (pc.p as Vector2) + Vector2(rng.randf_range(-6, 6), -2), "v": Vector2(rng.randf_range(-4, 4), rng.randf_range(-22, -14)), "t": 0.0, "life": 1.1, "c": Color(1, 1, 1, 0.45), "s": 3.0})
			if rng.randf() < dt * 14.0 * heat: parts.append({"p": (pc.p as Vector2) + Vector2.RIGHT.rotated(rng.randf() * TAU) * rng.randf_range(8, 14), "v": Vector2.RIGHT.rotated(rng.randf() * TAU) * 20.0, "t": 0.0, "life": 0.16, "c": Color("fff0b0"), "s": 1.0})
			if float(pc.d[int(pc.side)]) > 1.5 and rng.randf() < dt * 6.0: parts.append({"p": pc.p, "v": Vector2(rng.randf_range(-5, 5), rng.randf_range(-20, -12)), "t": 0.0, "life": 1.4, "c": Color(0.2, 0.18, 0.2, 0.55), "s": 3.0})
		var frying := false
		for pc in pieces: frying = frying or (int(pc.side) < 2 and heat >= 0.3)
		if frying and snd_t <= 0.0: snd_t = 0.32; Sfx.play("rustle", 0.12 + 0.3 * heat, 0.25)
	elif now() == "simmer" or (now() == "serve" and is_pot()):
		if heat > 0.25 and rng.randf() < dt * (3.0 + 7.0 * heat): parts.append({"p": HOB + Vector2(rng.randf_range(-30, 30), rng.randf_range(-24, 24)), "v": Vector2(rng.randf_range(-4, 4), rng.randf_range(-24, -14)), "t": 0.0, "life": 1.3, "c": Color(1, 1, 1, 0.4), "s": 3.0})
		if now() == "simmer" and heat > 0.33 and snd_t <= 0.0: snd_t = 1.0; Sfx.play("water", 0.12 + 0.25 * heat, 0.15)
	if now() == "serve" or ending >= 0.0:                                                                    # the dish steams on the plate
		if rng.randf() < dt * 4.0: parts.append({"p": MID + Vector2(rng.randf_range(-24, 24), rng.randf_range(-12, 12)), "v": Vector2(rng.randf_range(-3, 3), rng.randf_range(-18, -10)), "t": 0.0, "life": 1.4, "c": Color(1, 1, 1, 0.35), "s": 3.0})

# ------------------------------------------------------------------ drawing
func hsh(a: int, b: int) -> int: return absi((a * 73856093) ^ (b * 19349663) ^ 0x5bd1) % 997
## 0.92.0: what each ingredient is, as one of the palette's ramps and the step of its body: lit a step up, shaded a step down.
const FOOD_RAMP := {"meat": ["berry", 2], "mushroom": ["wood", 3], "glowcap": ["magic_teal", 2], "pumpkin": ["cloth_orange", 2], "coconut": ["wood", 2], "lotus": ["skin_1", 1],
	"pear": ["crystal_pink", 2], "chili": ["petal_red", 2], "yam": ["cloth_purple", 2], "starfruit": ["cloth_yellow", 2], "bread": ["wheat", 3], "barley": ["straw", 3]}

func paint() -> void:
	_counter(); _stove(); _board(); _props(); _row(); _dial_draw()
	match now():
		"knead": _draw_knead()
		"cut": _draw_cut()
		"mash": _draw_mash()
		"sear": _draw_pan(); _draw_plate()
		"simmer": _draw_pot(); _draw_ring()
		"serve":
			if is_pot(): _draw_pot(); _draw_bowl_dish()
			else: _draw_pan(); _draw_plate()
			if serve_phase == 1: _salt_gauge()
		_:
			if is_pot(): _draw_pot(); _draw_bowl_dish()
			else: _draw_pan(); _draw_plate()
	for p in parts:
		var a := 1.0 - float(p.t) / float(p.life); var c: Color = p.c; var q: Vector2 = p.p
		if c.a < 0.6: disc(q.x + 3.0 * sin(float(p.t) * 4.0 + q.y * 0.1), q.y, 1.0 + float(p.t) * 4.0, Color(c, c.a * a * minf(1.0, float(p.t) * 6.0)))      # steam and smoke: a puff that spreads as it rises
		else: R(q.x, q.y, float(p.s), float(p.s), Color(c, c.a * a))
	if carry >= 0:                                                                                              # the bowl in hand
		_bowl(mouse, bowls[carry], true)

func _counter() -> void:
	## The kitchen counter: pale stone tiles with dark grout, under everything. 0.92.0: each tile lit along its top and left edge.
	for ty in 9:
		for tx in 13:
			var x := -8.0 + tx * 32.0; var y := -6.0 + ty * 32.0
			R(x, y, 32, 32, P("stone", 1)); R(x + 1, y + 1, 30, 30, P("stone", 3)); R(x + 1, y + 1, 30, 1, P("stone", 4)); R(x + 1, y + 2, 1, 28, P("stone", 4)); R(x + 2, y + 30, 29, 1, P("stone", 2))

func _board() -> void:
	var b := BOARD; shadow_r(b.position.x + 3, b.position.y + 4, b.size.x, b.size.y, 0.32)                      # its shadow
	blk(b.position.x, b.position.y, b.size.x, b.size.y, "wood_light", 2)
	for k in 9: R(b.position.x + 2 + (k * 37) % 40, b.position.y + 10 + k * 17 + (k % 3) * 2, b.size.x - 44, 1, P("wood", 4))      # the grain
	for k in 6: R(b.position.x + 8 + hsh(k, 2) % 180, b.position.y + 6 + hsh(k, 9) % 140, 10 + hsh(k, 4) % 16, 1, P("wood_light", 3))      # old knife marks
	disc(b.end.x - 11, b.position.y + 9, 3, P("wood_light", 0)); disc(b.end.x - 11, b.position.y + 9, 2, P("stone", 2))      # the hanging hole
	for si in mini(scraps.size(), 8):                                                                       # 0.92.9: a few crumbs, not a scatter of specks
		var s: Vector2 = scraps[si]; var sc3 := _done_col(food, 0.0); R(s.x, s.y, 3, 2, sc3); R(s.x, s.y + 2, 3, 1, tone(sc3, -1)); R(s.x, s.y, 1, 1, tone(sc3, 1))

func _row() -> void:
	for i in bowls.size():
		if i != carry: _bowl(bowls[i].pos, bowls[i], false, i)

func _bowl(p: Vector2, b: Dictionary, lifted: bool, idx := -1) -> void:
	## A small earthenware bowl: empty and showing what is to go in it until that is ready, then holding it.
	if lifted: shadow_e(p.x + 3, p.y + 9, 17, 5)
	else: shadow_e(p.x + 2, p.y + 5, 17, 4)
	var live := idx >= 0 and _bowl_live(idx); var added := bool(b.get("added", false))
	discm(p.x, p.y, 18, "sandstone", 4 if not added else 3); disc(p.x, p.y, 13, P("sandstone", 1)); disc(p.x, p.y - 1, 12, P("sandstone", 2)); _ringc(p.x, p.y - 1, 12, 2, P("sandstone", 3), 1, 6.0)
	var k := String(b.k)
	if added: R(p.x - 4, p.y + 2, 3, 2, P("sandstone", 1)); return
	if not bool(b.ready):
		draw_texture_rect(DB.icon(k if k != "bread" else "wheat"), Rect2(p.x - 8, p.y - 9, 16, 16), false, Color(1, 1, 1, 0.55)); return
	match k:
		"bread": ballm(p.x, p.y, 9, "wheat", 4)
		"berries", "frostberry":
			var br := "berry" if k == "berries" else "petal_blue"
			for q in [Vector2(-4, -3), Vector2(3, -4), Vector2(-5, 3), Vector2(2, 2), Vector2(6, -1)]: ballm(p.x + q.x, p.y + q.y, 4, br, 2)
		"barley":
			for j in 12: R(p.x - 8 + hsh(j, 1) % 16, p.y - 7 + hsh(j, 5) % 14, 2, 1, P("straw", 4 if j % 3 else 2))
		_:
			for j in 7:
				var q := p + Vector2(-7 + hsh(j, 3) % 14, -6 + hsh(j, 7) % 12); _chunk(k, q, 0.0, 1.0)
	if live: cue_ring(p, 20)                                                                                 # its turn
	if String(b.into) == "pot" and float(b.cue) >= 0.0:                                                     # when it goes in the pot, its number on the clock round the pot
		ballm(p.x + 14, p.y - 14, 6, "gold" if live else "sandstone", 3); plain(str(_cue_rank(b)), p.x + 9, p.y - 9, P("ink", 0), 10)

func _cue_rank(b: Dictionary) -> int:
	var n := 1
	for o in bowls:
		if String(o.into) == "pot" and float(o.cue) >= 0.0 and float(o.cue) < float(b.cue): n += 1
	return n

func _chunk(k: String, q: Vector2, d: float, sc: float) -> void:
	## A small piece of a cut ingredient, coloured by how cooked it is: in a bowl at sc 1, bigger and outlined floating in a pot.
	var c := _done_col(k, d); var u := maxf(1.0, roundf(sc * 2.0) / 2.0)
	if sc > 1.2: _bit(k, q, u, edge_of(c), 1.0)
	_bit(k, q, u, c, 0.0)
	match k:
		"lotus": R(q.x - roundf(u * 0.5), q.y - roundf(u * 0.5), maxf(1.0, u), maxf(1.0, u), P("skin_1", 0))
		"chili": R(q.x, q.y, 1, 1, P("straw", 4))
		"meat": R(q.x - 2.0 * u, q.y - 1.5 * u, 4.0 * u, 1, P("fur_cream", 3) if d < 0.3 else tone(c, 1))
		"glowcap": R(q.x - u, q.y + 0.5 * u, 2.0 * u, 1.5 * u, P("ice", 4))
		"mushroom": R(q.x - u, q.y + 0.5 * u, 2.0 * u, 1.5 * u, P("fur_cream", 3))
		_: R(q.x - 1.5 * u, q.y - 1.5 * u, 3.0 * u, 1, tone(c, 1))
func _bit(k: String, q: Vector2, u: float, c: Color, g: float) -> void:
	match k:
		"chili": ring(q.x, q.y, 2.0 * u + g, u + g, c)
		"starfruit": R(q.x - 2.5 * u - g, q.y - 0.5 * u - g, 5.0 * u + 2 * g, u + 2 * g, c); R(q.x - 0.5 * u - g, q.y - 2.5 * u - g, u + 2 * g, 5.0 * u + 2 * g, c); R(q.x - 1.5 * u - g, q.y - 1.5 * u - g, 3.0 * u + 2 * g, 3.0 * u + 2 * g, c)
		"lotus": disc(q.x, q.y, 2.0 * u + g, c)
		"glowcap", "mushroom": R(q.x - 2.0 * u - g, q.y - 1.5 * u - g, 4.0 * u + 2 * g, 2.0 * u + 2 * g, c); R(q.x - u - g, q.y, 2.0 * u + 2 * g, 2.0 * u + g, c)
		"meat":                                                                                                # 0.92.9: rounded lumps, once they are big enough to round
			if u * 3.0 + 2.0 * g >= 5.0: _rr(q.x - 2.0 * u - g, q.y - 1.5 * u - g, 4.0 * u + 2 * g, 3.0 * u + 2 * g, c)
			else: R(q.x - 2.0 * u - g, q.y - 1.5 * u - g, 4.0 * u + 2 * g, 3.0 * u + 2 * g, c)
		_:
			if u * 1.5 + g >= 2.5: disc(q.x, q.y, 1.5 * u + g, c)
			else: R(q.x - 1.5 * u - g, q.y - 1.5 * u - g, 3.0 * u + 2 * g, 3.0 * u + 2 * g, c)

func _done_col(k: String, d: float) -> Color:
	## Raw, to golden at 1, to dark at 1.5, to charred at 2. 0.92.0: in quarter steps, each a colour of the palette, so a piece browns a
	## step at a time and never flickers between two.
	var dq := roundf(clampf(d, 0.0, 2.0) * 4.0) / 4.0; var raw := Color(RAW.get(k, "d0b080")); var gold := Color(GOLDEN.get(k, "b07a3a"))
	if dq <= 1.0: return snap(raw.lerp(gold, dq))
	if dq <= 1.5: return snap(gold.lerp(gold.darkened(0.5), (dq - 1.0) / 0.5))
	return snap(gold.darkened(0.5).lerp(P("coal", 1), clampf((dq - 1.5) / 0.5, 0.0, 1.0)))

# ---- the stove, by model: an open hearth, an iron range, a steel range
func _flame_col(h: float) -> Color:
	## 0.92.0: the fire's colour in the palette's own steps: dull red, orange, yellow, white-hot.
	if h < 0.2: return P("ember", 1)
	if h < 0.4: return P("ember", 2)
	if h < 0.6: return P("fire", 2)
	if h < 0.8: return P("fire", 3)
	return P("fire", 4)
func _stove() -> void:
	var s := STOVE; shadow_r(s.position.x + 3, s.position.y + 4, s.size.x, s.size.y, 0.36)
	var fc := _flame_col(heat)
	if tier <= 1:                                                                                              # brick round a firepit, an iron grate over it
		blk(s.position.x, s.position.y, s.size.x, s.size.y, "clay", 2)
		for row in 12:
			R(s.position.x + 1, s.position.y + 3 + row * 14, s.size.x - 2, 1, P("clay", 3))
			for col in 6:
				var bx := s.position.x + 2 + col * 28 - (14 if row % 2 else 0); var by := s.position.y + 2 + row * 14
				if bx + 26 > s.position.x and bx < s.end.x - 2: R(maxf(bx, s.position.x + 1), by, minf(26.0, s.end.x - 1 - maxf(bx, s.position.x + 1)), 1, P("clay", 0))
				R(clampf(bx, s.position.x + 1, s.end.x - 2), by, 1, 13, P("clay", 0))
		disc(HOB.x, HOB.y, 66, P("clay", 0)); disc(HOB.x, HOB.y, 65, P("coal", 0)); disc(HOB.x, HOB.y, 56, P("coal", 1))
		for k in 5:                                                                                          # logs, their ends glowing with the fire
			var lx := HOB.x - 46 + k * 20; var ly := HOB.y + 26 - (k % 2) * 8; cylh(lx, ly, 14, 6, "bark", 2)
			if heat > 0.1: R(lx + 12, ly + 1, 2, 4, fc)
		for k in 14:                                                                                         # the fire, licking round the pan
			var a := float(k) / 14.0 * TAU + 0.3; var ln := (4.0 + 16.0 * heat) * (0.6 + 0.4 * sin(age * (6.0 + k % 4) + k * 1.9))
			var base := HOB + Vector2.RIGHT.rotated(a) * 54.0
			if heat > 0.05: line(base, base + Vector2.RIGHT.rotated(a) * ln * 0.6, 4, fc); line(base, base + Vector2.RIGHT.rotated(a) * ln * 0.3, 2, tone(fc, 1))
		for k in 7: cylh(HOB.x - 62, HOB.y - 36 + k * 12, 124, 3, "iron", 2)                                # the grate
	elif tier == 2:                                                                                            # a black iron range, a ring that glows
		blk(s.position.x, s.position.y, s.size.x, s.size.y, "iron", 1)
		for c in [s.position + Vector2(5, 5), Vector2(s.end.x - 7, s.position.y + 5), Vector2(s.position.x + 5, s.end.y - 7), s.end - Vector2(7, 7)]: rivet(c.x, c.y, "iron")
		disc(HOB.x, HOB.y, 64, P("iron", 0)); ring(HOB.x, HOB.y, 62, 3, P("iron", 2)); R(HOB.x - 40, HOB.y - 61, 30, 1, P("iron", 4))
		var rc := P("iron", 1) if heat < 0.15 else _flame_col(heat * 0.75)
		ring(HOB.x, HOB.y, 58, 4, rc); ring(HOB.x, HOB.y, 44, 2, P("iron", 1) if heat < 0.3 else _flame_col(heat * 0.5))
		blk(s.position.x + 40, s.end.y - 13, 86, 9, "iron", 1)                                               # the firebox door, its slits showing the fire
		for k in 6: R(s.position.x + 46 + k * 13, s.end.y - 10, 8, 3, fc if heat > 0.1 else P("coal", 1))
	else:                                                                                                      # a steel range: a ring of gas flame
		blk(s.position.x, s.position.y, s.size.x, s.size.y, "steel", 3); R(s.position.x + 1, s.position.y + 1, s.size.x - 2, 1, P("steel", 5))
		disc(HOB.x, HOB.y, 64, P("steel", 0)); disc(HOB.x, HOB.y, 63, P("steel", 1)); ring(HOB.x, HOB.y, 62, 2, P("steel", 5))
		for k in 24:
			var a2 := float(k) / 24.0 * TAU; var b2 := HOB + Vector2.RIGHT.rotated(a2) * 55.0; var ln2 := (2.0 + 9.0 * heat) * (0.8 + 0.2 * sin(age * 11.0 + k))
			if heat > 0.05: line(b2, b2 + Vector2.RIGHT.rotated(a2) * ln2, 2, P("magic_blue", 2)); R(b2.x, b2.y, 1, 1, P("light_cool", 2)); R((b2 + Vector2.RIGHT.rotated(a2) * ln2).x, (b2 + Vector2.RIGHT.rotated(a2) * ln2).y, 1, 1, fc)
		for k in 4: barm(HOB + Vector2.RIGHT.rotated(k * PI / 2 + PI / 4) * 40, HOB + Vector2.RIGHT.rotated(k * PI / 2 + PI / 4) * 64, 3, "iron", 1)      # the pan supports
	if heat > 0.1: glow(HOB, 92, fc if tier < 3 else P("magic_blue", 3), 0.08 + 0.22 * heat)                # its glow

func _flame_icon(p: Vector2) -> void:
	## A small flame drawn by the heat gauge, so the gauge says what it is without a word.
	poly(PackedVector2Array([p + Vector2(0, -6), p + Vector2(4, 1), p + Vector2(2, 4), p + Vector2(-2, 4), p + Vector2(-4, 1)]), P("ember", 0))
	poly(PackedVector2Array([p + Vector2(0, -5), p + Vector2(3, 1), p + Vector2(1, 3), p + Vector2(-1, 3), p + Vector2(-3, 1)]), P("fire", 2))
	R(p.x - 1, p.y, 2, 3, P("fire", 4))
func _dial_draw() -> void:
	## The heat: a gauge with the green band to hold it in, and under it the dial you set. The gauge follows the dial slowly.
	var bd := band() if _cooking() else Vector2(-1.0, -1.0)
	meter_h(TRACK.position.x, 198, TRACK.size.x, heat, maxf(0.0, bd.x), maxf(0.0, bd.y), ""); _flame_icon(Vector2(TRACK.position.x - 9, 205))
	blk(TRACK.position.x - 2, TRACK.position.y, TRACK.size.x + 4, 8, "iron", 1); R(TRACK.position.x, TRACK.position.y + 2, TRACK.size.x, 4, P("ink", 1))
	R(TRACK.position.x, TRACK.position.y + 2, TRACK.size.x * want, 4, _flame_col(want))
	var k := knob(); var live := _cooking()
	ballm(k.x, k.y, 7, "gold" if on_dial else ("brass" if live else "iron"), 3); R(k.x, k.y - 5, 1, 4, P("ink", 0))
	if live and heat < 0.1 and not on_dial: cue_ring(k, 10); arrow(k + Vector2(13, 0), k + Vector2(36, 0))

# ---- the work on the board
func _knead_line() -> float: return DOUGH.y - DOUGH_R * 0.7 - knead_want
func _dough_edge() -> float:
	var tip := DOUGH + Vector2(0, -stretch * (1.0 if kneading else clampf(fold_t / 0.35, 0.0, 1.0))); return tip.y - DOUGH_R * 0.7
func _draw_knead() -> void:
	for k in 6:                                                                                                 # flour dusted over the board
		var q := Vector2(BOARD.position.x + 30 + hsh(k, 11) % 140, DOUGH.y - 60 + hsh(k, 13) % 86)
		R(q.x - 4, q.y, 9, 2, Color(P("ui_paper", 4), 0.6)); R(q.x - 2, q.y - 1, 5, 4, Color(P("ui_paper", 4), 0.6))
	var s := stretch if kneading else stretch * clampf(fold_t / 0.35, 0.0, 1.0); var tip := DOUGH + Vector2(0, -s)
	var good := false
	if knead_n < KNEADS and rest <= 0.0:                                                                       # where to push it: the gold line, and the band that is close enough
		var ly := _knead_line(); good = kneading and absf(_dough_edge() - ly) <= 3.0 * ez
		R(BOARD.position.x + 24, ly - 3.0 * ez, BOARD.size.x - 48, 6.0 * ez, Color(P("leaf", 5), (0.55 if good else 0.3) + 0.1 * sin(age * 5.0)))
		for x in range(int(BOARD.position.x + 24), int(BOARD.end.x - 24), 6): R(x, ly - 1, 4, 2, P("leaf", 5) if good else P("gold", 4))
		R(BOARD.position.x + 20, ly - 4, 2, 8, P("gold", 4)); R(BOARD.end.x - 22, ly - 4, 2, 8, P("gold", 4))
		if not kneading and fold_t <= 0.0:                                                                    # which way to push: chevrons up from the dough
			for k in 2:
				var cy := DOUGH.y - DOUGH_R - 10.0 - k * 7.0 - fmod(age * 10.0, 7.0)
				line(Vector2(DOUGH.x - 5, cy + 4), Vector2(DOUGH.x, cy), 2, P("gold", 4)); line(Vector2(DOUGH.x, cy), Vector2(DOUGH.x + 5, cy + 4), 2, P("gold", 4))
	var n := 10
	shadow_e(DOUGH.x + 2, DOUGH.y + DOUGH_R - 2, DOUGH_R, 4)
	for pass_ in 2:                                                                                              # the dough: a ball drawn out toward the hand
		for i in n + 1:
			var t := float(i) / float(n); var c := DOUGH.lerp(tip, t); var r := DOUGH_R * (1.0 - 0.3 * t) * (1.0 - 0.15 * clampf(s / 80.0, 0.0, 1.0))
			if pass_ == 0: disc(c.x, c.y, r + 1, P("fur_cream", 0))
			else: disc(c.x, c.y, r, P("fur_cream", 2)); disc(c.x - r * 0.25, c.y - r * 0.3, r * 0.55, P("fur_cream", 3))
	if knead_n < KNEADS and rest <= 0.0:                                                                         # the dough's far edge, marked: that is what goes to the line
		var ey := _dough_edge(); var ec := P("leaf", 5) if good else P("ui_paper", 4); R(DOUGH.x - 30, ey, 8, 1, ec); R(DOUGH.x + 22, ey, 8, 1, ec)
	for k in int((1.0 - smooth) * 9.0):                                                                         # lumps, fewer as it is worked
		var q := DOUGH + Vector2(-14 + hsh(k, knead_n) % 28, -12 + hsh(knead_n, k) % 24); R(q.x, q.y, 3, 2, P("fur_cream", 1)); R(q.x, q.y - 1, 2, 1, P("fur_cream", 4))
	if smooth > 0.5: R(DOUGH.x - 8, DOUGH.y - 14, 6, 2, Color(P("foam", 2), 0.5 * smooth))                    # a sheen on good dough
	for k in torn: line(DOUGH + Vector2(-10 + k * 7, -4), DOUGH + Vector2(-6 + k * 7, 8), 1, P("fur_cream", 0))
	var hand := mouse if kneading else (tip if fold_t > 0.0 else Vector2(-99, -99))                            # the heel of the hand on the dough
	if kneading: _hand(hand + Vector2(0, 6))
	for i in KNEADS: ballm(BOARD.end.x - 14 - (KNEADS - 1 - i) * 10, BOARD.end.y - 10, 3, "gold" if i < knead_n else "wood_light", 3 if i < knead_n else 1)      # the kneads done, out of five

func _draw_cut() -> void:
	var o := _origin(); var L := _len(food); var inside := snap(Color(RAW.get(food, "f0e0c0")).lightened(0.15)); var fr: Array = FOOD_RAMP.get(food, ["wood_light", 3])
	if food == "glowcap": glow(o + Vector2(L / 2.0, 0), L * 0.7, P("magic_teal", 3), 0.3)                     # glowcaps light the board round them
	for x in int(L):                                                                                              # its shadow and its edge first, a pixel all round
		var pr := _prof(food, x)
		if pr == Vector2.ZERO: continue
		var sx := o.x + x + _shift(x); R(sx + 1, o.y + pr.x + 3, 1, pr.y - pr.x + 2, Color(P("shadow", 0), 0.3)); R(sx - 1, o.y + pr.x - 1, 3, pr.y - pr.x + 2, P(String(fr[0]), 0))
	for x in int(L):
		var pr2 := _prof(food, x)
		if pr2 == Vector2.ZERO: continue
		var sx2 := o.x + x + _shift(x); var face := false
		for c in cuts:
			if absf(float(x) + 0.5 - float(c)) < 1.6: face = true
		_column(food, x, sx2, o.y, pr2, face, inside)
	var first := -1
	for i in guides.size():                                                                                       # the lines to cut along
		var g: Dictionary = guides[i]
		if bool(g.done): continue
		if first < 0: first = i
		var gx := float(g.x); var pr3 := _prof(food, gx); var sx3 := roundf(o.x + gx + _shift(gx)); var on := absf(mouse.x - sx3) <= 1.5 * ez and stroke.is_empty()
		var gc := P("leaf", 5) if on else P("gold", 4); var y := o.y + pr3.x - 10.0
		while y < o.y + pr3.y + 10.0: R(sx3, y, 1, 3, gc); y += 5.0
		R(sx3 - 2, o.y + pr3.x - 13, 5, 2, gc); R(sx3 - 1, o.y + pr3.x - 11, 3, 1, gc)
	if not stroke.is_empty() and held and not (stroke.xs as Array).is_empty() and not bool(stroke.done):         # 0.88.0: the slit the blade has opened so far
		var lx := float((stroke.xs as Array)[0]); var prs := _prof(food, lx); var sxs := roundf(o.x + lx + _shift(lx))
		var y0s := maxf(o.y + prs.x, float(stroke.lo)); var y1s := minf(o.y + prs.y, mouse.y)
		if y1s > y0s: R(sxs, y0s, 1, y1s - y0s, P("ink", 0)); R(sxs + 1, y0s, 1, y1s - y0s, inside)
	if rest <= 0.0:                                                                                               # the knife, in a hand
		_knife(mouse, not stroke.is_empty() and held)
		if cuts.is_empty() and stroke.is_empty() and first >= 0:                                                 # down through it, along the gold line
			var fx := float(guides[first].x); var pf := _prof(food, fx); var ax := roundf(o.x + fx + _shift(fx)) - 12.0
			arrow(Vector2(ax, o.y + pf.x - 8.0), Vector2(ax, o.y + pf.y + 8.0))

func _column(k: String, x: int, sx: float, my: float, pr: Vector2, face: bool, inside: Color) -> void:
	## One column of pixels of the food on the board: lit along its top, shaded along its bottom, and pale inside where it was cut.
	var t := my + pr.x; var b := my + pr.y; var h := b - t
	if face:
		R(sx, t, 1, h, inside)
		match k:
			"lotus":
				for oy in [-6.0, 0.0, 6.0]:
					if absf(oy) < pr.y - 3.0: R(sx, my + (pr.x + pr.y) / 2.0 + oy - 1.0, 1, 2, P("skin_1", 0))
			"meat": R(sx, t, 1, 3, P("fur_cream", 3))
			"coconut": R(sx, t, 1, 2, P("wood", 1)); R(sx, b - 2, 1, 2, P("wood", 1))
			"pear":
				if x % 3 == 0: R(sx, my + (x * 7) % 9 - 4.0, 1, 1, P("ink", 1))
			"chili", "pumpkin": R(sx, my + (pr.x + pr.y) / 2.0 - 1.0, 1, 2, P("fur_cream", 3))
			"yam": R(sx, t, 1, 1, P("cloth_purple", 0)); R(sx, b - 1, 1, 1, P("cloth_purple", 0))
		return
	var fr: Array = FOOD_RAMP.get(k, ["wood_light", 3]); var rp := String(fr[0]); var st := int(fr[1])
	var base := P(rp, st); var lit := P(rp, st + 1); var dk := P(rp, maxi(0, st - 1))
	var stem := false
	if (k == "mushroom" or k == "glowcap"):
		var u := float(x) if x < 57 else float(x - 57); stem = u < 17.0
		if stem: rp = "fur_cream" if k == "mushroom" else "ice"; base = P(rp, 2 if k == "mushroom" else 3); lit = tone(base, 1); dk = tone(base, -1)
	if k == "chili" and x < 10: base = P("leaf", 3); lit = P("leaf", 4); dk = P("leaf", 2)
	R(sx, t, 1, h, base); R(sx, t, 1, minf(3.0, h / 3.0), lit); R(sx, b - minf(3.0, h / 3.0), 1, minf(3.0, h / 3.0), dk)
	match k:                                                                                                       # what each one has on its skin
		"meat":
			R(sx, t, 1, 3, P("fur_cream", 3)); R(sx, t, 1, 1, P("fur_cream", 4))
			for yy in range(int(t) + 5, int(b) - 2, 3):
				if hsh(x, yy) % 23 == 0: R(sx, yy, 2, 1, P("berry", 4))
		"mushroom", "glowcap":
			if not stem and hsh(x, 1) % 9 == 0: R(sx, t + 3 + hsh(x, 2) % int(maxf(1.0, h - 6.0)), 2, 2, P("fur_cream", 3) if k == "mushroom" else P("foam", 1))
		"pumpkin":
			if fmod(float(x), 10.5) < 1.0: R(sx, t + 1, 1, h - 2, dk)
			if absf(float(x) - 42.0) < 3.0: R(sx, t - 4, 1, 6, P("grass_autumn", 2)); R(sx, t - 4, 1, 1, P("grass_autumn", 4))
		"coconut":
			if hsh(x, 3) % 3 == 0: R(sx, t + hsh(x, 4) % int(maxf(1.0, h)), 1, 3, P("wood", 1))
		"lotus":
			if absf(float(x) - 68.0) < 1.0: R(sx, t, 1, h, dk)
		"pear":
			if hsh(x, 5) % 4 == 0: R(sx, t + 2 + hsh(x, 6) % int(maxf(1.0, h - 4.0)), 1, 1, P("straw", 4))
		"yam":
			if hsh(x, 7) % 7 == 0: R(sx, t + 2 + hsh(x, 8) % int(maxf(1.0, h - 4.0)), 2, 1, P("cloth_purple", 0))
		"starfruit": R(sx, (t + b) / 2.0 - 5.0, 1, 1, dk); R(sx, (t + b) / 2.0 + 5.0, 1, 1, dk)
		"chili":
			if x > 10: R(sx, t + 1, 1, 1, P("petal_red", 4))

func _draw_mash() -> void:
	shadow_e(MID.x + 3, MID.y + 8, 58, 52)
	discm(MID.x, MID.y, 58, "salt", 3); disc(MID.x, MID.y, 50, P("salt", 1)); disc(MID.x, MID.y - 1, 48, P("salt", 2))
	ring(MID.x, MID.y, 54, 1, P("petal_blue", 2))                                                                 # a blue band round the rim
	var br := "berry" if String(plan[step].k) == "berries" else "petal_blue"; var jc := P(br, 1)
	if juice > 0.0: disc(MID.x, MID.y + 2, 46.0 * sqrt(juice), Color(jc, 0.85)); disc(MID.x - 8, MID.y - 6, 30.0 * sqrt(juice), Color(P(br, 2), 0.6))
	for s in splats:
		var q: Vector2 = s.p; disc(q.x, q.y, float(s.r), jc); R(q.x - 2, q.y - 1, 3, 2, P(br, 3)); R(q.x + 2 - int(s.seed) % 4, q.y + 2, 1, 1, P("straw", 4))
	var first := true
	for b in berries:
		if bool(b.burst): continue
		var q2: Vector2 = b.p; var r := float(b.r)
		ballm(q2.x, q2.y, r + 1.0, br, 2)
		if br == "berry": R(q2.x - 2, q2.y - r, 4, 2, P("leaf", 3))
		if first and mashes == 0: cue_ring(q2, r + 5.0)
		first = false
	if rest <= 0.0 and mouse.distance_to(MID) < 64.0:                                                         # the masher: a round plate full of holes
		var mr := 9.0 * ez; var down := held; var m := mouse + Vector2(0, -2.0 if not down else 0.0)
		barm(m + Vector2(mr * 0.7, mr * 0.7), m + Vector2(mr + 20, mr + 20), 2, "steel", 3); barm(m + Vector2(mr + 12, mr + 12), m + Vector2(mr + 26, mr + 26), 3, "wood", 3)
		ring(m.x, m.y, mr + 1, 2, P("steel", 0)); ring(m.x, m.y, mr, 1, P("steel", 4))
		for k in 5: R(m.x - mr + 3 + k * (mr * 2 - 6) / 4.0, m.y - 1, 1, 2, P("steel", 1))

# ---- the pan and what is in it
func _draw_pan() -> void:
	var c := HOB
	barm(c + Vector2(PAN_R, 0), c + Vector2(PAN_R + 29, 0), 7, "iron", 1); blk(c.x + PAN_R + 17, c.y - 3, 11, 6, "wood_dark", 3)      # the handle, and its wooden grip
	discm(c.x, c.y, PAN_R + 2, "iron", 2); disc(c.x, c.y, PAN_R - 4, P("iron", 0)); disc(c.x - 8, c.y - 10, PAN_R - 22, P("iron", 1)); _ringc(c.x, c.y, PAN_R - 4, 1, P("iron", 3), 1, 0.0)
	if heat > 0.35:
		for k in 4: R(c.x - 30 + hsh(k, int(age * 8.0)) % 60, c.y - 30 + hsh(int(age * 8.0), k) % 60, 3, 1, Color(P("light_warm", 2), 0.18 * heat))      # the oil shimmering
	R(c.x - PAN_R + 10, c.y - 30, 12, 2, Color(P("iron", 4), 0.5))
	for pc in pieces:
		if int(pc.side) < 2: _piece(pc, pc.p)
	for pc in pieces:                                                                                             # 0.88.0: over every piece, how far the side underneath has browned
		if int(pc.side) < 2: _gauge(pc)

const GAUGE_TOP := 1.7                  # the right-hand end of a piece's bar: well past burnt
const BURN := 1.45                      # from here on the bar is red: it is burning
func _ready_band() -> Vector2: return Vector2(1.0 - 0.13 * ez, 1.0 + 0.13 * ez)
func _half_h(k: String) -> float: return {"meat": 7.0, "bread": 17.0, "yam": 10.0, "pumpkin": 5.0, "pear": 7.0, "mushroom": 7.0, "chili": 5.0, "starfruit": 11.0}.get(k, 7.0)
func gauge_pos(pc: Dictionary) -> Vector2:
	var lift := 4.0 * sin(float(pc.flip) / 0.25 * PI) if float(pc.flip) > 0.0 else 0.0
	return (pc.p as Vector2) + Vector2(0, -lift - _half_h(String(pc.k)) - 11.0)
func _gauge(pc: Dictionary) -> void:
	## 0.88.0: a small bar over the piece that fills as the side in the pan browns: gold while it cooks, green when it is time
	## to turn it (or take it out), red once it burns. Two pips at its left say which side is down. Seen for every piece at once.
	## 0.92.0: when it is time, a green mark over it says which: a turning arrow to flip it, an arrow toward the plate to take it out.
	var side := int(pc.side); var d := float(pc.d[side]); var g := gauge_pos(pc); var w := 26.0; var x0 := roundf(g.x - w / 2.0); var y0 := roundf(g.y)
	var rb := _ready_band(); var ready := d >= rb.x and d <= rb.y; var burning := d > BURN
	var pulse := 0.5 + 0.5 * sin(age * 9.0)
	box(x0 - 1, y0 - 1, w + 2, 7, P("ink", 1), P("leaf", 5) if ready and pulse > 0.4 else (P("cloth_red", 2) if burning and pulse > 0.4 else P("ink", 0)))
	R(x0 + w * rb.x / GAUGE_TOP, y0, w * (rb.y - rb.x) / GAUGE_TOP, 5, Color(P("leaf", 4), 0.45)); R(x0 + w * BURN / GAUGE_TOP, y0, w * (GAUGE_TOP - BURN) / GAUGE_TOP, 5, Color(P("cloth_red", 2), 0.4))
	var fc := P("gold", 4) if d < rb.x else (P("leaf", 5) if ready else (P("cloth_orange", 3) if not burning else P("cloth_red", 2)))
	R(x0, y0 + 1, maxf(1.0, w * minf(d, GAUGE_TOP) / GAUGE_TOP), 3, fc); R(x0, y0 + 1, maxf(1.0, w * minf(d, GAUGE_TOP) / GAUGE_TOP), 1, tone(fc, 1))
	for s2 in 2:                                                                                                  # which side is down: the first pip, then the second
		R(x0 - 6, y0 - 1 + s2 * 4, 4, 3, P("ink", 0)); R(x0 - 5, y0 + s2 * 4, 2, 1, (P("leaf", 5) if s2 < side else (P("ui_paper", 4) if s2 == side else P("stone", 2))))
	if ready:
		var gp := Vector2(g.x, y0 - 6.0 - roundf(pulse * 2.0))
		if side == 0: _glyph(gp, [[-3, -4, 6, 1], [-4, -3, 1, 3], [3, -3, 1, 2], [1, -1, 5, 1], [2, 0, 3, 1], [3, 1, 1, 1]])      # turn it over
		else: _glyph(gp, [[-3, -1, 8, 1], [-2, -2, 1, 3], [-1, -3, 1, 5]])                                       # out, to the plate
func _glyph(p: Vector2, rects: Array) -> void:
	## A tiny green sign drawn pixel by pixel, outlined: the rects are [x, y, w, h] from its middle.
	for q in rects: R(p.x + float(q[0]) - 1, p.y + float(q[1]) - 1, float(q[2]) + 2, float(q[3]) + 2, P("leaf", 0))
	for q in rects: R(p.x + float(q[0]), p.y + float(q[1]), float(q[2]), float(q[3]), P("leaf", 5))

func _piece(pc: Dictionary, p: Vector2) -> void:
	## A piece in the pan: the colour of the side facing up, a rim the colour of the side underneath, which is what tells when to turn it.
	var k := String(pc.k); var side := int(pc.side)
	var up_d: float = 0.0 if side == 0 else float(pc.d[0]); var under_d: float = float(pc.d[mini(side, 1)])
	var lift := 4.0 * sin(float(pc.flip) / 0.25 * PI) if float(pc.flip) > 0.0 else 0.0; var q := p + Vector2(0, -lift)
	var top := _done_col(k, up_d); var rim := _done_col(k, under_d)
	if side < 2: _shape(k, q + Vector2(1, 2), 3, Color(P("shadow", 0), 0.4))
	if side < 2:                                                                                                  # 0.88.0: a piece that wants turning glows green; one that is burning glows red
		var rb := _ready_band(); var dn := float(pc.d[side]); var gl := 0.35 + 0.25 * sin(age * 9.0)
		if dn >= rb.x and dn <= rb.y: _shape(k, q, 5, Color(P("leaf", 5), gl))
		elif dn > BURN: _shape(k, q, 5, Color(P("cloth_red", 2), gl))
	_shape(k, q, 3, edge_of(rim)); _shape(k, q, 2, rim); _shape(k, q, 0, top)
	var dk := tone(top, -1); var lt := tone(top, 1)
	match k:                                                                                                       # what can be seen on top
		"meat":
			R(q.x - 11, q.y - 6, 22, 2, P("fur_cream", 3) if up_d < 0.5 else (P("straw", 3) if up_d < 1.4 else lt))      # the fat along one edge
			var mb := P("fur_cream", 2) if up_d < 0.5 else dk                                                       # 0.92.9: two streaks of marbling, not a scatter of dots
			line(Vector2(q.x - 9, q.y + 2), Vector2(q.x - 1, q.y), 1, mb); line(Vector2(q.x - 1, q.y), Vector2(q.x + 5, q.y + 1), 1, mb); line(Vector2(q.x + 2, q.y + 4), Vector2(q.x + 8, q.y + 2), 1, mb)
			if up_d > 0.55:                                                                                         # the sear: dark lines across it
				for j in 3: line(Vector2(q.x - 8 + j * 7, q.y + 5), Vector2(q.x - 4 + j * 7, q.y - 3), 1, tone(top, -2))
			R(q.x - 9, q.y - 3, 3, 1, Color(P("foam", 2), 0.35))
		"bread":
			var sc2 := tone(top, -2) if up_d > 0.3 else P("fur_cream", 2)                                            # 0.92.9: three scores across the crust, its dome lit
			for j in 3: line(Vector2(q.x - 9 + j * 6, q.y + 8), Vector2(q.x - 3 + j * 6, q.y - 8), 1, sc2)
			_ringc(q.x, q.y, 15, 3, lt, -1, -6.0)
			R(q.x - 10, q.y - 12, 8, 2, Color(P("foam", 2), 0.25))
		"pear":
			for j in 5: R(q.x - 5 + j * 2, q.y - 1 + (j % 2) * 2, 1, 1, P("ink", 1))
			R(q.x - 6, q.y - 5, 4, 1, lt)
		"yam": ring(q.x, q.y, 10, 2, P("cloth_purple", 2) if up_d < 0.5 else tone(top, -2)); R(q.x - 4, q.y - 4, 3, 2, lt)
		"pumpkin": R(q.x - 12, q.y + 3, 24, 2, dk); R(q.x - 8, q.y - 3, 6, 1, lt)
		"mushroom":
			R(q.x - 1, q.y + 1, 3, 5, P("fur_cream", 3) if up_d < 0.5 else lt)
			for j in 4: R(q.x - 6 + j * 4, q.y - 1, 1, 2, dk)
		"chili": for j in 3: R(q.x - 8 + j * 8, q.y - 1 + (j % 2) * 2, 2, 2, P("straw", 4) if up_d < 0.6 else lt)
		"starfruit": disc(q.x, q.y, 2, lt)
	if float(pc.d[mini(side, 1)]) > 1.5 and side < 2: R(q.x - 2, q.y - 1, 2, 2, P("coal", 0)); R(q.x + 3, q.y + 2, 1, 1, P("coal", 0))

func _shape(k: String, q: Vector2, g: float, c: Color) -> void:
	match k:
		"meat": _rr(q.x - 13 - g, q.y - 7 - g, 26 + 2 * g, 15 + 2 * g, c)
		"bread": disc(q.x, q.y, 17 + g, c)
		"yam": disc(q.x, q.y, 10 + g, c)
		"pumpkin": _rr(q.x - 13 - g, q.y - 5 - g, 26 + 2 * g, 11 + 2 * g, c)
		"pear": _rr(q.x - 8 - g, q.y - 7 - g, 16 + 2 * g, 14 + 2 * g, c)
		"mushroom": _rr(q.x - 9 - g, q.y - 7 - g, 18 + 2 * g, 9 + 2 * g, c); R(q.x - 3 - g, q.y + 1, 6 + 2 * g, 6 + g, c)
		"chili": for j in 3: disc(q.x - 8 + j * 8, q.y + (j % 2) * 2, 5 + g, c)
		"starfruit":
			var pts := PackedVector2Array()
			for j in 10: pts.append(q + Vector2.UP.rotated(j * PI / 5.0) * ((11.0 if j % 2 == 0 else 5.0) + g))
			for j in 5: poly(PackedVector2Array([q, pts[j * 2], pts[(j * 2 + 1) % 10]]), c); poly(PackedVector2Array([q, pts[j * 2], pts[(j * 2 + 9) % 10]]), c)
		_: disc(q.x, q.y, 7 + g, c)
func _rr(x: float, y: float, w: float, h: float, c: Color) -> void:
	R(x + 2, y, w - 4, h, c); R(x + 1, y + 1, w - 2, h - 2, c); R(x, y + 2, w, h - 4, c)

func _knife(p: Vector2, down: bool) -> void:
	## 0.88.0: a cook's knife in a hand, seen from above and a little in front. The pointer is where the edge meets the food;
	## the blade rises from there up to the right, edge down, to the bolster and the handle, and the fist round the handle.
	## While a cut is going it is pressed down and rocks a little as it goes through. 0.92.0: steel, walnut, skin and a navy sleeve,
	## each outlined in a dark step of its own colour.
	var a := -0.9 + (0.12 * sin(p.y * 0.3) if down else 0.0); var d := Vector2(cos(a), sin(a)); var n := Vector2(d.y, -d.x)      # d: along the blade toward the handle; n: from the edge to the spine
	var c := p + d * 7.0 - n * 1.0                                    # 1.5.0: drawn so that the point of the blade is exactly where the pointer is (it used to sit 5 px to its left)
	var tip := c - d * 7.0 + n * 1.0; var heel := c + d * 30.0; var spine_h := heel + n * 9.0; var spine_t := tip + d * 9.0 + n * 6.0
	if not down: poly(PackedVector2Array([tip + Vector2(2, 5), heel + Vector2(2, 5), spine_h + Vector2(2, 5), spine_t + Vector2(2, 5)]), Color(P("shadow", 0), 0.3))      # its shadow, lifted
	var fist := heel + d * 13.0 + n * 4.0
	line(fist + d * 4.0, fist + d * 4.0 + Vector2(16, -28), 13, P("cloth_navy", 0)); line(fist + d * 4.0, fist + d * 4.0 + Vector2(16, -28), 11, P("cloth_navy", 2))      # the forearm, in a sleeve
	line(fist + d * 6.0 + Vector2(1, -2), fist + d * 6.0 + Vector2(6, -10), 3, P("cloth_navy", 3))
	_quad(heel + n * 1.5, heel + n * 7.5, heel + n * 7.5 + d * 26.0, heel + n * 1.5 + d * 26.0, 1.0, P("wood_dark", 0)); _quad(heel + n * 2.5, heel + n * 6.5, heel + n * 6.5 + d * 25.0, heel + n * 2.5 + d * 25.0, 0.0, P("wood_dark", 2))      # the handle
	R((heel + n * 4.5 + d * 23.0).x - 1, (heel + n * 4.5 + d * 23.0).y - 1, 2, 2, P("brass", 4))
	disc(fist.x, fist.y, 9, P("skin_2", 0)); disc(fist.x, fist.y, 8, P("skin_2", 2)); disc(fist.x - 2, fist.y - 3, 4, P("skin_2", 3))      # the fist round the handle
	for f in 4:                                                                                                   # the knuckles, along the top of the grip
		var kq := fist + d * (-6.0 + f * 4.0) + n * 6.0; disc(kq.x, kq.y, 3, P("skin_2", 0)); disc(kq.x, kq.y, 2, P("skin_2", 2))
	var th := fist - d * 9.0 + n * 6.0; line(fist + n * 4.0, th, 5, P("skin_2", 0)); line(fist + n * 4.0, th, 3, P("skin_2", 2))      # the thumb along the spine, by the bolster
	var blade := PackedVector2Array([tip, heel, spine_h, spine_t])
	var mid := (tip + heel + spine_h + spine_t) / 4.0; var out := PackedVector2Array()
	for q in blade: out.append(q + (q - mid).normalized() * 1.5)
	poly(out, P("steel", 0)); poly(blade, P("steel", 4) if down else P("steel", 3))
	poly(PackedVector2Array([spine_t, spine_h, spine_h - n * 3.0, spine_t - n * 2.0]), P("steel", 2))             # the flat of the blade, darker toward the spine
	line(tip, heel, 1, P("steel", 5))                                                                              # the edge, bright
	_quad(heel - n * 0.5, heel + n * 9.5, heel + n * 9.5 + d * 3.0, heel - n * 0.5 + d * 3.0, 0.0, P("iron", 3))  # the bolster
	if down: R(c.x - 3, c.y, 7, 1, Color(P("foam", 2), 0.5))                                                      # where it bites

func _quad(a: Vector2, b: Vector2, c2: Vector2, d2: Vector2, grow: float, col: Color) -> void:
	var m := (a + b + c2 + d2) / 4.0; var pts := PackedVector2Array()
	for q in [a, b, c2, d2]: pts.append(q + ((q as Vector2) - m).normalized() * grow)
	poly(pts, col)

func _hand(p: Vector2) -> void:
	## The heel of a hand pressing down, the fingers above.
	for f in 4: R(p.x - 9 + f * 5, p.y - 14 - (2 if f == 1 or f == 2 else 0), 5, 10, P("skin_2", 0)); R(p.x - 8 + f * 5, p.y - 13 - (2 if f == 1 or f == 2 else 0), 3, 9, P("skin_2", 2))
	disc(p.x, p.y, 10, P("skin_2", 0)); disc(p.x, p.y, 9, P("skin_2", 2)); R(p.x - 6, p.y + 4, 12, 3, P("skin_2", 1)); R(p.x - 5, p.y - 6, 4, 2, P("skin_2", 3))

func _props() -> void:
	## Things that live on a kitchen counter: a salt box and a folded cloth.
	var sx := 140.0; var sy := 228.0
	shadow_r(sx - 12, sy - 9, 28, 24, 0.3); blk(sx - 14, sy - 13, 26, 22, "wood_dark", 3); R(sx - 12, sy - 11, 22, 18, P("salt", 3)); R(sx - 12, sy - 11, 22, 2, P("salt", 1))
	for j in 4: R(sx - 10 + hsh(j, 1) % 18, sy - 7 + hsh(j, 2) % 12, 2, 1, P("salt", 4))
	var cx := 186.0; var cy := 226.0
	shadow_r(cx - 14, cy - 8, 32, 26, 0.3); blk(cx - 16, cy - 12, 30, 26, "cloth_white", 3)
	for j in 3: R(cx - 15, cy - 8 + j * 8, 28, 2, P("cloth_red", 2))
	R(cx - 15, cy + 10, 28, 1, P("cloth_white", 1))

func _salt_gauge() -> void:
	## How much salt is on, on an upright gauge, with a salt box drawn over it so it says what it is without a word.
	meter_v(194, 44, 120, salt_amt, 0.55 - 0.07 * ez, 0.55 + 0.07 * ez, "")
	blk(194, 26, 15, 13, "wood_dark", 3); R(196, 28, 11, 9, P("salt", 3)); R(197, 29, 2, 1, P("salt", 4)); R(202, 32, 2, 1, P("salt", 4))

func _draw_plate() -> void:
	## The plate on the board, and what has come out of the pan onto it.
	var c := MID; shadow_e(c.x + 3, c.y + 6, PLATE_R, PLATE_R - 4)
	discm(c.x, c.y, PLATE_R + 1, "salt", 3); ring(c.x, c.y, PLATE_R - 7, 1, P("salt", 2)); disc(c.x, c.y, PLATE_R - 8, P("salt", 4))
	ring(c.x, c.y, PLATE_R - 3, 1, P("petal_blue", 2))
	if now() == "sear" and on_plate.is_empty() and not pieces.is_empty():                                         # where the done pieces go
		for k in 20: var ta := TAU * k / 20.0 + age * 0.5; R(c.x + cos(ta) * (PLATE_R - 18) - 1, c.y + sin(ta) * (PLATE_R - 18) - 1, 2, 2, Color(P("gold", 4), 0.7))
	for bread in [true, false]:                                                                                  # the bread under, the rest laid over it in a row
		for i in on_plate.size():
			if (String(on_plate[i].k) == "bread") == bread: _piece(on_plate[i], plate_spot(i, on_plate.size()))
	var jc := P("berry", 1) if sauce == "berries" else (P("petal_blue", 1) if sauce == "frostberry" else P("wood", 1))
	for i in trail.size() - 1:                                                                                    # the sauce as it fell: a glossy run of drops
		var a0: Vector2 = trail[i]; var b0: Vector2 = trail[i + 1]; var n := int(a0.distance_to(b0) / 2.0) + 1
		for t in n:
			var q: Vector2 = a0.lerp(b0, float(t) / float(n)); var w := 1.5 + float(hsh(int(q.x), 3) % 2) * 0.5
			disc(q.x, q.y + 1, w, tone(jc, -1)); disc(q.x, q.y, w, jc)
	for i in range(0, trail.size(), 3): R((trail[i] as Vector2).x - 1, (trail[i] as Vector2).y - 1, 2, 1, tone(jc, 2))
	if now() == "serve" and serve_phase == 0:
		var pts := _drip_pts()
		if not drizzling:
			for i in pts.size() - 1:
				var a: Vector2 = pts[i]; var b: Vector2 = pts[i + 1]
				for t in 3: var q: Vector2 = a.lerp(b, t / 3.0); R(q.x, q.y, 2, 2, P("gold", 4))
			cue_ring(pts[0], 7)
		else:
			for i in pts.size() - 1: R(pts[i].x, pts[i].y, 1, 1, Color(P("gold", 4), 0.6))
			_jug(mouse, jc)
	for d in salt_dots: R(d.x, d.y + 1, 1, 1, Color(P("shadow", 0), 0.3)); R(d.x, d.y, 1, 1, P("foam", 2))

func _jug(p: Vector2, c: Color) -> void:
	## A small sauce jug, tipped, the sauce running from its lip.
	blk(p.x + 2, p.y - 20, 12, 14, "salt", 3); R(p.x + 3, p.y - 19, 10, 2, c); blk(p.x + 13, p.y - 16, 3, 6, "salt", 2)
	R(p.x, p.y - 8, 3, 8, c); R(p.x, p.y - 8, 1, 8, tone(c, 1))

# ---- the pot and the stew
func _arc(c: Vector2, r: float, a0: float, a1: float, wd: float, col: Color) -> void:
	## 0.92.0: a band round a circle from angle a0 to a1, in whole pixels (draw_arc smooths its edges, which pixel art never does).
	var n := int(absf(a1 - a0) * r / 0.8) + 1; var o := floorf(wd / 2.0)
	for i in n + 1:
		var p := c + Vector2.RIGHT.rotated(lerpf(a0, a1, float(i) / float(n))) * r; R(roundf(p.x) - o, roundf(p.y) - o, wd, wd, col)
func _draw_pot() -> void:
	var c := HOB; var mt := "copper" if tier >= 2 else "iron"
	for sd in [-1.0, 1.0]: blk(c.x + sd * (POT_R + 6) - 6, c.y - 5, 12, 10, mt, 2)                            # the ears
	discm(c.x, c.y, POT_R + 5, mt, 3); ring(c.x, c.y, POT_R + 1, 1, P(mt, 1)); disc(c.x, c.y, POT_R, P(mt, 0))
	var t := clampf(prog, 0.0, 1.0) if now() != "serve" else 1.0; var lc := snap(base_col.lerp(done_col, roundf(t * 4.0) / 4.0))
	var lvl := POT_R - 3.0 - (fill * 10.0 if now() == "serve" else 0.0)
	disc(c.x, c.y, lvl, lc); disc(c.x - 10, c.y - 10, lvl * 0.55, tone(lc, 1))
	if _pot_kind() == "glowcap": glow(c, lvl + 10.0, P("magic_teal", 3), 0.2 + 0.08 * sin(age * 3.0))
	var spin := age * 0.4 + stir_a * 0.0
	for k in 4:                                                                                                   # the swirl the spoon leaves
		var a := float(k) * TAU / 4.0 + spin + stir_v * 0.1; var r := 14.0 + k * 8.0
		R(c.x + cos(a) * r, c.y + sin(a) * r, 6, 1, tone(lc, 2))
	for j in 9:                                                                                                    # what rides on top: drops of oil in a curry, herbs in a soup, light in a glowcap broth
		var q0 := c + Vector2.RIGHT.rotated(float(j) * 2.1 + age * 0.2) * (10.0 + float(hsh(j, 5) % 30)) * (lvl / (POT_R - 3.0))
		match _pot_kind():
			"coconut": disc(q0.x, q0.y, 1 + j % 2, Color(P("cloth_orange", 3), 0.8 * t)); R(q0.x - 1, q0.y - 1, 1, 1, Color(P("foam", 2), 0.5 * t))
			"lotus": R(q0.x, q0.y, 2, 1, P("leaf", 3))
			"glowcap": R(q0.x, q0.y, 1, 1, Color(P("foam", 1), 0.5 + 0.5 * sin(age * 4.0 + j)))
			"barley": R(q0.x, q0.y, 2, 1, Color(P("straw", 2), t))
			_: R(q0.x, q0.y, 2, 2, Color(P("berry", 2), 0.7))
	for s in specks: R(c.x + s.x, c.y + s.y, 2, 1, P("coal", 0))
	for ch in chunks:
		var a2 := float(ch.a) + age * (0.15 + 0.6 * absf(stir_v) * 0.05); var q := c + Vector2.RIGHT.rotated(a2) * float(ch.r) * (lvl / (POT_R - 3.0)) + Vector2(0, sin(age * 2.0 + float(ch.ph)) * 1.5)
		_chunk(String(ch.k), q, clampf(prog * 1.1, 0.0, 1.0) if String(ch.k) == "meat" else 0.3, 2.0)
	if _pot_kind() == "barley" and bool(bowls[_bowl_of("barley")].added):
		for j in 30: R(c.x - 34 + hsh(j, 1) % 68, c.y - 34 + hsh(j, 2) % 68, 2, 1, P("straw", 4))
	var bub := int(heat * 14.0)                                                                                   # bubbles: none when cold, a few at a simmer, many at a boil
	for k in bub:
		var ph := fmod(age * (1.4 + k * 0.13) + k * 0.37, 1.0); var q2 := c + Vector2(cos(k * 2.39) * (8.0 + (k * 7) % 34), sin(k * 2.39) * (8.0 + (k * 7) % 34))
		ring(q2.x, q2.y, 1.0 + ph * 2.5, 1, Color(tone(lc, 2), 1.0 - ph))
	if foam > 0.05: ring(c.x, c.y, lvl, 2.0 + foam * 12.0, Color(P("foam", 0), 0.75))                          # boiling up toward the rim
	if stick > 0.5: ring(c.x, c.y, lvl, 2, Color(P("soil", 0), (stick - 0.5) * 1.2))                            # catching on the bottom, at the edge first
	if (stirring and held) or ladle_on:                                                                          # the spoon, or the ladle full of stew
		var m := mouse; barm(m, m + Vector2(30, 30), 2, "wood" if not ladle_on else "iron", 3)
		if ladle_on: discm(m.x, m.y, 7, "iron", 3); disc(m.x, m.y, 5, lc)
		else: ballm(m.x, m.y, 5, "wood", 3)
	elif now() == "simmer" and rest <= 0.0 and stick > 0.5 and carry < 0: cue_ring(c, 22)                     # stir it
	if now() == "serve" and serve_phase == 0 and not ladle_on: cue_ring(c, 16)                                 # ladle it out

func _spoon_icon(p: Vector2) -> void:
	## A small wooden spoon drawn by the sticking bar, so the bar says what it is for without a word.
	barm(p + Vector2(-5, 4), p + Vector2(2, -3), 1, "wood", 3); ballm(p.x + 3, p.y - 4, 3, "wood", 3)
func _draw_ring() -> void:
	## How far the stew has cooked, round the pot like a clock, with the time to add each bowl marked on it.
	var c := HOB; var r := POT_R + 12.0
	_arc(c, r, -PI / 2.0, -PI / 2.0 + TAU, 4, P("ink", 1))
	for b in bowls:
		if String(b.into) != "pot" or float(b.cue) < 0.0: continue
		var a0 := -PI / 2.0 + TAU * (float(b.cue) - 0.05 * ez); var a1 := -PI / 2.0 + TAU * (float(b.cue) + 0.05 * ez)
		_arc(c, r, a0, a1, 4, P("leaf", 2) if bool(b.added) else P("leaf", 5))
		var ic := c + Vector2.RIGHT.rotated(-PI / 2.0 + TAU * float(b.cue)) * (r + 11.0)
		if not bool(b.added): ballm(ic.x, ic.y, 6, "gold", 3); plain(str(_cue_rank(b)), ic.x - 5, ic.y + 5, P("ink", 0), 10)
	if prog > 0.0: _arc(c, r, -PI / 2.0, -PI / 2.0 + TAU * prog, 2, P("cloth_yellow", 3))
	var hp := c + Vector2.RIGHT.rotated(-PI / 2.0 + TAU * prog) * r; ballm(hp.x, hp.y, 3, "ui_paper", 3)
	bar_h(TRACK.position.x, 246, TRACK.size.x, stick, P("cloth_red", 2) if stick > 0.7 else P("gold", 4)); _spoon_icon(Vector2(TRACK.position.x - 9, 250))

func _draw_bowl_dish() -> void:
	## The serving bowl on the board, filling as it is ladled.
	var c := MID; shadow_e(c.x + 3, c.y + 6, PLATE_R - 4, PLATE_R - 8)
	discm(c.x, c.y, PLATE_R - 4, "petal_blue", 2); disc(c.x, c.y, PLATE_R - 10, P("salt", 3)); ring(c.x, c.y, PLATE_R - 7, 1, P("petal_blue", 3))
	var lc := snap(done_col)
	if fill > 0.0:
		disc(c.x, c.y, (PLATE_R - 12) * sqrt(minf(1.0, fill)), lc); disc(c.x - 6, c.y - 6, (PLATE_R - 22) * sqrt(minf(1.0, fill)), tone(lc, 1))
		for ch in chunks.slice(0, int(10.0 * fill)): _chunk(String(ch.k), c + Vector2.RIGHT.rotated(float(ch.a)) * float(ch.r) * 0.6 * sqrt(fill), 0.9 if String(ch.k) == "meat" else 0.3, 2.0)
		for d in salt_dots: R(d.x, d.y + 1, 1, 1, Color(P("shadow", 0), 0.3)); R(d.x, d.y, 1, 1, P("foam", 2))
	if serve_phase == 0 and not ladle_on: ring(c.x, c.y, 5.0 * ez + 2.0, 1, Color(P("leaf", 5), 0.7))
