class_name Clay
extends RefCounted
## 1.28.0: the pictures of a creature that is drawn from a model (art_src/art400_sheets.py). Its sheets are assets/clay/<id>[_giant|_runt|_alpha].png and
## what is on them is data/clay/<id>.json. Every creature, enemy and boss has them (tests: _clay400).
##
##   sides       s from the side (facing right), q coming at a slant, f coming, r going at a slant, b going; the other three are s, q and r turned round.
##               Creature.view says which: 0 s, 1 f, 2 b (as it always was), 3 q, 4 r.
##   movements   idle 6, walk 8, run 8, back 3 (drawing back for a blow), hit 4, hurt 1, tired 4, gather 4 and burst 2 (a spell, or shots all round), fall 4, eat 6;
##               a boss has acts of its own by name.
##   colors      a sheet holds numbers, and its first rows are what color each number is, a row for each look. mat(look) is what shows it. For a page, pic() gives
##               a plain picture.
##   steps       how many pixels one round of its walk and of its run carry it (0: it goes by the clock). Its feet are drawn for exactly that, so they do not slide.
const COL := [0, 2, 4, 1, 3]        # Creature.view to the order the sides are kept in
const TURN := [0.0, 90.0, -90.0, 45.0, -45.0]      # how far each view is turned toward you, in degrees
const SIZED := {"giant": 1.3, "runt": 0.78, "alpha": 1.755}
static var _all := {}
static var _mats := {}
static var _pics := {}

static func of(id: String) -> Dictionary:
	## Everything about a creature's pictures: {step, way, sizes}. Empty for one that is not drawn this way.
	if not _all.has(id):
		var path := "res://data/clay/%s.json" % id; var q = JSON.parse_string(FileAccess.get_file_as_string(path)) if FileAccess.file_exists(path) else null
		if q is Dictionary:
			for s in q.sizes:
				var z: Dictionary = q.sizes[s]; z["f"] = PackedInt32Array(z.f); z["id"] = id; z["size"] = s
				for a in z.a: z.a[a] = PackedInt32Array(z.a[a])
				if z.has("b"): for a in z.b: z.b[a] = (z.b[a] as Array).map(func(l): return PackedInt32Array(l))
		_all[id] = q if q is Dictionary else {}
	return _all[id]
static func has(id: String) -> bool: return not of(id).is_empty()
static func book(id: String, sc := 1.0) -> Array:
	## The pictures for a creature drawn sc times its usual size: [them, how much they still have to be enlarged].
	var S: Dictionary = of(id).sizes
	if not is_equal_approx(sc, 1.0):
		for n in SIZED: if S.has(n) and absf(log(sc / float(SIZED[n]))) < 0.1: return [S[n], 1.0]
	return [S[""], sc]
const DIR := "clay/"
static func path(z: Dictionary) -> String: return DIR + String(z.id) + ("_" + String(z.size) if String(z.size) != "" else "")
static func tex(z: Dictionary) -> Texture2D:
	var p := path(z)
	if _asked.has(p): _take(p)
	return DB.t(p)
static var _asked := {}             # sheets on their way, and since when
static func warm(id: String) -> void:
	## Its sheet is fetched in the background, to be there when it is wanted: a boss's is large, and it used to hold the game up as it appeared.
	if not has(id): return
	var p := path(of(id).sizes[""])
	if _asked.has(p) or DB.tex.has(p): return
	if ResourceLoader.load_threaded_request("res://assets/" + p + ".png") == OK: _asked[p] = Time.get_ticks_msec()
static func _take(p: String) -> void: _asked.erase(p); var q: Resource = ResourceLoader.load_threaded_get("res://assets/" + p + ".png"); if q != null: DB.tex[p] = q
static func spare() -> void:
	for p in _asked.keys(): if Time.get_ticks_msec() - int(_asked[p]) > DB.SHEET_STAYS * 1000: _take(p)      # nobody came: it goes the way of the others (DB.spare)
static func reach(z: Dictionary) -> int:
	## The side of a square, standing on its place, that none of its pictures goes out of.
	if not z.has("reach"):
		var f: PackedInt32Array = z.f; var m := 0
		for i in range(0, f.size(), 6): m = maxi(m, maxi(maxi(-f[i + 4], f[i + 4] + f[i + 2]) * 2, -f[i + 5]))
		z["reach"] = m
	return z.reach
static func mat(look: int) -> ShaderMaterial:
	if not _mats.has(look):
		var sh: Shader = _mats.get("sh")
		if sh == null:
			sh = Shader.new(); sh.code = "shader_type canvas_item;\nuniform int look;\nvarying vec4 tint;\nvoid vertex() { tint = COLOR; }\nvoid fragment() {\n	vec4 t = texture(TEXTURE, UV); vec3 c = texelFetch(TEXTURE, ivec2(int(t.r * 255.0 + 0.5), look), 0).rgb;\n	COLOR = vec4(c * tint.rgb, t.a * tint.a);\n}"; _mats["sh"] = sh
		var m := ShaderMaterial.new(); m.shader = sh; m.set_shader_parameter("look", look); _mats[look] = m
	return _mats[look]

static func side_of(d: Vector2) -> int:
	## Which view shows it going that way (Creature.view).
	return [2, 4, 0, 3, 1][clampi(roundi(rad_to_deg(atan2(d.y, absf(d.x))) / 45.0), -2, 2) + 2]
static func count(z: Dictionary, anim: String) -> int: return int((z.a[anim] as PackedInt32Array)[0]) if (z.a as Dictionary).has(anim) else 0
static func at(z: Dictionary, anim: String, view: int, i: int) -> int:
	## Where a picture is kept: the i-th of a movement from one side.
	var a: PackedInt32Array = z.a.get(anim, z.a.idle); return a[1 + COL[view]] + posmod(i, a[0])
static func rect(z: Dictionary, k: int) -> Rect2: var f: PackedInt32Array = z.f; return Rect2(f[k * 6], f[k * 6 + 1], f[k * 6 + 2], f[k * 6 + 3])
static func off(z: Dictionary, k: int, flip := false) -> Vector2:
	## Where its corner goes, from the point it stands on.
	var f: PackedInt32Array = z.f; return Vector2(-(f[k * 6 + 4] + f[k * 6 + 2]) if flip else f[k * 6 + 4], f[k * 6 + 5])

static func bars(id: String, anim: String, view: int) -> PackedInt32Array:
	## The stack of bars its body is, for whatever hits it: [top, bottom, left, right] after one another, from the point it stands on (HurtShape).
	var B: Dictionary = of(id).sizes[""].get("b", {}); var L: Array = B.get(anim, B.get("idle", [])); return L[COL[view]] if L.size() == 5 else PackedInt32Array()

static func pic(id: String, look := 0, anim := "idle", view := 0, i := 0, size := "") -> ImageTexture:
	## A plain picture of it, for a page or a list: as large as what is on it.
	var key := "%s:%d:%s:%d:%d:%s" % [id, look, anim, view, i, size]
	if not _pics.has(key) and anim == "idle" and view == 3 and i == 0 and size == "" and BossBook.cut(id).size() == 6:      # a boss as it stands: cut from the sheet of all of them, and not from its own (reading that back takes a while)
		var b := BossBook.cut(id); _pics[key] = ImageTexture.create_from_image(DB.t("ui/boss_book").get_image().get_region(Rect2i(int(b[0]), int(b[1]), int(b[2]), int(b[3]))))
	if not _pics.has(key):
		if _pics.size() > 260: _pics.clear()
		var z: Dictionary = of(id).sizes.get(size, of(id).sizes[""]); var im: Image = tex(z).get_image(); var r := Rect2i(rect(z, at(z, anim, view, i)))
		if im.is_compressed(): im.decompress()
		if im.get_format() != Image.FORMAT_RGBA8: im.convert(Image.FORMAT_RGBA8)
		look = mini(look, rows(z) - 1); var out := Image.create(r.size.x, r.size.y, false, Image.FORMAT_RGBA8)
		for y in r.size.y: for x in r.size.x: var p := im.get_pixel(r.position.x + x, r.position.y + y); if p.a > 0.5: out.set_pixel(x, y, im.get_pixel(p.r8, look))
		_pics[key] = ImageTexture.create_from_image(out)
	return _pics[key]
static func rows(z: Dictionary) -> int: return 1 if String(z.id).begins_with("foe_") or z.has("one") else 5
static func old(frame: int) -> Array:
	## What the pictures of the old sheets were, for whoever still asks by number: [movement, view, which].
	return [["idle", 0, 0], ["idle", 0, 3], ["walk", 0, 0], ["walk", 0, 2], ["walk", 0, 4], ["walk", 0, 6], ["back", 0, 1], ["hit", 0, 1], ["hurt", 0, 0], ["back", 0, 2], ["hit", 0, 3], ["walk", 1, 0], ["walk", 1, 4], ["walk", 2, 0], ["walk", 2, 4]][clampi(frame, 0, 14)]
static func picture(id: String, look := 0, frame := 0) -> AtlasTexture:
	var o := old(frame); var a := AtlasTexture.new(); a.atlas = pic(id, look, String(o[0]), int(o[1]), int(o[2])); a.region = Rect2(Vector2.ZERO, a.atlas.get_size()); return a
