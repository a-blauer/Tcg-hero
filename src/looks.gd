class_name Looks
## What a person looks like. The tamer is drawn in layers (body, hair, beard, helm, boots: see art_src/gen_humans.py), every part
## that can be chosen in a KEY colour; a look says which hair and beard, and which colour each key becomes.
##
##   look = {"hair": style, "beard": style, "skin": hex, "hair_col": hex, "eye": hex, "shirt": hex, "coat": hex, "legs": hex, "boot": hex, "scarf": hex}
##
## Every colour is one of the swatches in data/humans.json: a ramp of the master palette (0.92.0), named by the ramp ("skin_3", "cloth_red"),
## with the five steps a part is painted in. A look saved before 0.92.0 named its colours by hex; data/humans.json "legacy" turns each into its ramp.
const SLOTS := {"skin": "skin", "hair_col": "hair", "eye": "eye", "shirt": "shirt", "coat": "coat", "legs": "legs", "boot": "boot", "scarf": "scarf", "belt": "belt", "trim": "trim", "hat_col": "hat"}      # look key -> the key colour it replaces
const GROUP := {"skin": "skin", "hair_col": "hair", "eye": "eye", "shirt": "cloth", "coat": "cloth", "legs": "cloth", "boot": "cloth", "scarf": "cloth", "belt": "cloth", "trim": "cloth", "hat_col": "cloth"}   # look key -> which swatches it chooses from
const BUILD_NAMES := {"a": "Masculine", "b": "Feminine"}
const OUTFIT_NAMES := {"vest": "Vest", "tunic": "Tunic", "coat": "Long coat", "dress": "Dress", "jerkin": "Jerkin", "apron": "Apron", "robe": "Robe"}      # 1.1.2: three more
const SLEEVES := {"tunic": "coat", "coat": "coat", "robe": "coat", "jerkin": "skin"}      # what the sleeves are in each outfit (else the shirt): as art_src/art92_people_draw.py SLEEVE
const NO_SCARF := ["dress", "robe"]                                # outfits worn without the scarf
const HAT_NAMES := {"none": "None", "cap": "Cap", "straw": "Straw hat", "bandana": "Bandana", "hood": "Hood", "beanie": "Beanie", "beret": "Beret", "headscarf": "Headscarf", "wizard": "Wizard hat"}
const HAIR_NAMES := {"short": "Short", "messy": "Messy", "pony": "Ponytail", "long": "Long", "bob": "Bob", "bun": "Bun", "braid": "Braid", "curly": "Curly", "crest": "Crest", "swept": "Swept", "twin": "Twin tails", "bald": "Bald",
	"buzz": "Buzz cut", "spiky": "Spiky", "afro": "Afro", "locs": "Locs", "pigtails": "Pigtails", "topknot": "Topknot", "shaggy": "Shaggy", "wavy": "Wavy", "quiff": "Quiff", "mullet": "Mullet", "buns": "Two buns", "receding": "Receding",
	"crew": "Crew cut", "sidepart": "Side part", "slick": "Slicked back", "undercut": "Undercut", "flattop": "Flat top", "curtains": "Curtains", "lowpony": "Low ponytail", "tousled": "Tousled"}      # 1.1.2: eight more
const BEARD_NAMES := {"none": "None", "stubble": "Stubble", "moustache": "Mustache", "goatee": "Goatee", "short": "Short", "chops": "Sideburns", "full": "Full", "long": "Long"}
const EYES_NAMES := {"round": "Round", "narrow": "Narrow", "sleepy": "Sleepy", "lashes": "Lashes"}      # 0.92.11: the shape of the eyes, marks on the face, and what is worn over the eyes
const MARK_NAMES := {"rosy": "Rosy", "plain": "Plain", "freckles": "Freckles", "scar": "Scar", "mole": "Beauty mark"}
const EYEWEAR_NAMES := {"none": "None", "glasses": "Round glasses", "specs": "Square glasses", "shades": "Sunglasses", "patch": "Eyepatch"}
const PART_NAMES := {"skin": "Skin", "hair_col": "Hair color", "eye": "Eye color", "shirt": "Shirt", "coat": "Vest", "legs": "Pants", "boot": "Boots", "scarf": "Scarf", "belt": "Belt", "trim": "Buckle", "hat_col": "Hat color"}
const SHADER := "shader_type canvas_item;
uniform vec3 key[72];
uniform vec3 to[72];
uniform int n = 0;
varying vec4 tint;
void vertex() { tint = COLOR; }
void fragment() {
	vec4 c = texture(TEXTURE, UV);
	for (int i = 0; i < n; i++) {
		vec3 d = abs(c.rgb - key[i]);
		if (max(d.r, max(d.g, d.b)) < 0.006) { c.rgb = to[i]; break; }
	}
	COLOR = c * tint;
}"
static var data := {}
static var _shader: Shader
static var _baked := {}

static func d() -> Dictionary:
	if data.is_empty(): data = JSON.parse_string(FileAccess.get_file_as_string("res://data/humans.json"))
	return data

static func base() -> Dictionary:
	## The tamer as first drawn: red ponytail, red vest, teal scarf.
	var k: Dictionary = d().default
	return {"build": "a", "outfit": "vest", "hat": "none", "hair": "pony", "beard": "none", "eyes": "round", "marks": "rosy", "eyewear": "none", "skin": k.skin, "hair_col": k.hair, "eye": k.eye, "shirt": k.shirt, "coat": k.coat, "legs": k.legs, "boot": k.boot, "scarf": k.scarf, "belt": k.belt, "trim": k.trim, "hat_col": k.hat}

static func fix(look) -> Dictionary:
	## A look with nothing missing and nothing this build cannot draw.
	var out := base()
	if look is Dictionary:
		for k in out:
			if look.has(k): out[k] = String(look[k])
	if not (d().hairs as Array).has(out.hair): out.hair = "pony"
	if not (d().beards as Array).has(out.beard): out.beard = "none"
	if not out.build in ["a", "b"]: out.build = "a"
	if not (d().get("outfits", ["vest"]) as Array).has(out.outfit): out.outfit = "vest"
	if not (d().get("hats", ["none"]) as Array).has(out.hat): out.hat = "none"
	if not (d().get("eyes", ["round"]) as Array).has(out.eyes): out.eyes = "round"
	if not (d().get("marks", ["rosy"]) as Array).has(out.marks): out.marks = "rosy"
	if not (d().get("eyewear", ["none"]) as Array).has(out.eyewear): out.eyewear = "none"
	for k in SLOTS:
		if d().get("legacy", {}).has(out[k]): out[k] = String(d().legacy[out[k]])      # 0.92.0: an old save's hex colour becomes the palette ramp it was redrawn in
		if not d().tones.has(out[k]) and out[k] != base()[k]: out[k] = base()[k]      # (the belt, buckle and hat start in colours of their own, which are not swatches)
	return out

static func random(rng: RandomNumberGenerator = null) -> Dictionary:
	var r := rng if rng != null else RandomNumberGenerator.new()
	if rng == null: r.randomize()
	var out := base(); var hs: Array = d().hairs; out.hair = hs[r.randi() % hs.size()]; out.build = "a" if r.randf() < 0.5 else "b"
	var bs: Array = (d().beards as Array).slice(1); out.beard = "none" if (out.build == "b" or r.randf() < 0.6) else bs[r.randi() % bs.size()]
	var ofs: Array = ["vest", "tunic", "coat", "dress", "dress", "apron", "robe"] if out.build == "b" else ["vest", "vest", "tunic", "coat", "jerkin", "apron", "robe"]
	out.outfit = ofs[r.randi() % ofs.size()]
	var short_h: Array = ["short", "crew", "sidepart", "tousled", "messy", "slick", "undercut", "quiff", "flattop", "buzz", "spiky", "curtains", "crest", "receding", "lowpony", "topknot", "mullet", "shaggy", "bald"]
	if out.build == "a" and r.randf() < 0.8: out.hair = short_h[r.randi() % short_h.size()]      # 1.1.2: a man mostly gets a man's cut, a woman mostly longer hair
	elif out.build == "b" and r.randf() < 0.8:
		var long_h: Array = hs.filter(func(x): return not short_h.has(x) or x in ["short", "shaggy", "tousled"]); out.hair = long_h[r.randi() % long_h.size()]
	var hats: Array = (d().get("hats", ["none"]) as Array).slice(1); out.hat = "none" if r.randf() < 0.72 else hats[r.randi() % hats.size()]
	var es: Array = d().get("eyes", ["round"]); out.eyes = "round" if r.randf() < 0.4 else es[r.randi() % es.size()]
	var ms: Array = d().get("marks", ["rosy"]); out.marks = "rosy" if r.randf() < 0.5 else ms[r.randi() % ms.size()]
	var ws: Array = (d().get("eyewear", ["none"]) as Array).slice(1); out.eyewear = "none" if (ws.is_empty() or r.randf() < 0.8) else ws[r.randi() % ws.size()]
	for k in SLOTS:
		var sw: Array = d().swatch[GROUP[k]]; var lim := sw.size()
		if k == "skin": lim = 7                                        # the last few skins are for those who want to be green (or ashen, or lilac)
		if k == "hair_col": lim = 9 if r.randf() < 0.8 else sw.size()
		out[k] = sw[r.randi() % lim]
	return out

static func tone(look: Dictionary, part: String, i: int) -> Color:
	## One of the tones a part of a look is drawn in: 0 darkest .. 4 lightest, 5 the line round it.
	var t: Array = d().tones.get(String(look.get(part, "")), d().keys[SLOTS[part]]); return Color(String(t[i]))

static func _pairs(look: Dictionary) -> Array:
	var from := []; var to := []
	for k in SLOTS:
		if not d().keys.has(SLOTS[k]): continue
		var a: Array = d().keys[SLOTS[k]]; var b: Array = d().tones.get(String(look[k]), a)
		if a == b: continue
		for i in 6: from.append(Color(String(a[i]))); to.append(Color(String(b[i])))
	return [from, to]

static func material(look: Dictionary) -> ShaderMaterial:
	## Colours anything drawn in the key colours to this look. One material serves every layer of one person.
	if _shader == null: _shader = Shader.new(); _shader.code = SHADER
	var m := ShaderMaterial.new(); m.shader = _shader; paint(m, look); return m

static func paint(m: ShaderMaterial, look: Dictionary) -> void:
	var p := _pairs(fix(look)); var kf := PackedVector3Array(); var kt := PackedVector3Array()
	for i in 72:
		var a: Color = p[0][i] if i < p[0].size() else Color.BLACK; var b: Color = p[1][i] if i < p[1].size() else Color.BLACK
		kf.append(Vector3(a.r, a.g, a.b)); kt.append(Vector3(b.r, b.g, b.b))
	m.set_shader_parameter("key", kf); m.set_shader_parameter("to", kt); m.set_shader_parameter("n", mini(72, p[0].size()))

static func bf(look: Dictionary) -> String: return "f" if String(look.get("build", "a")) == "b" else ""
static func sleeve(look: Dictionary) -> String: return String(SLEEVES.get(String(look.get("outfit", "vest")), "shirt"))      # which of the look's colours the sleeves are
## 1.1.0: what each zone's two sets of armor are made of (heavy, then light, zone by zone in DB.ZONE_ORDER): its main material, trim and accent.
## From art_src/art111_zone_sets.py, which draws them.
const ZONE_MATS := [["leaf", "brass", "petal_yellow"], ["cloth_green", "straw", "petal_white"], ["bark", "leaf_dark", "magic_green"], ["leaf_dark", "bark_pale", "leaf"], ["copper", "leaf_autumn", "leaf_gold"], ["cloth_orange", "straw", "leaf_red"], ["water_teal", "silver", "foam"], ["cloth_teal", "salt", "crystal_pink"], ["rust", "reed", "magic_green"], ["grass_swamp", "mud", "water_swamp"], ["moss_fungal", "petal_violet", "magic_pink"], ["cloth_purple", "moss_fungal", "magic_teal"], ["wheat", "brass", "cloth_red"], ["leather", "fur_cream", "cloth_blue"], ["gold", "sandstone", "magic_gold"], ["sand", "cloth_white", "cloth_teal"], ["salt", "barrens", "ember"], ["barrens", "cloth_brown", "salt"], ["obsidian", "ember", "fire"], ["basalt", "cloth_red", "lava"], ["crystal_blue", "silver", "light_magic"], ["crystal_violet", "cloth_white", "crystal_pink"], ["ice", "steel", "snow"], ["fur_cream", "ice", "cloth_blue"]]
const ZONE_SHAPE := [2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 4, 2, 2]      # whether each zone set's helm covers the hair (2) or sits on it (4): art_src/art111_zone_sets.py
static func zone_ramp(tier: int) -> String: return String(ZONE_MATS[clampi(tier - 100, 0, ZONE_MATS.size() - 1)][0])
static func zone_art(part: String, tier: int, look: Dictionary) -> bool:
	## Whether a zone's piece has a picture of its own to be worn as. Gloves and sleeves are colours, so they always do.
	match part:
		"body": return ResourceLoader.exists("res://assets/actors/hero_body%s_%d.png" % [bf(look), tier])
		"helm": return ResourceLoader.exists("res://assets/actors/hero_helm_%d.png" % tier)
		"boots": return ResourceLoader.exists("res://assets/actors/hero_boots%s_%d.png" % [bf(look), tier])
	return true
static func metal_tones(tier: int, ramps: Array) -> Array:
	## The colours of an armored sleeve, glove or boot: the grade's metal, or a zone set's own material.
	return ramp_tones(zone_ramp(tier) if tier >= 100 else String(ramps[tier]))

static func body_path(look: Dictionary, tier: int) -> String:
	## The body's own sheet: by build, by armour, and with no armour on by what is worn instead.
	var of := String(look.get("outfit", "vest")); return "actors/hero_body%s_%d%s" % [bf(look), tier, ("_" + of) if (tier == 0 and of != "vest") else ""]
static func boots_path(look: Dictionary, tier: int) -> String: return "actors/hero_boots%s_%d" % [bf(look), tier]
static func hat_on(look: Dictionary, helm: int) -> bool: return helm == 0 and String(look.get("hat", "none")) != "none"
static func hair_path(look: Dictionary, helm: int) -> String:
	if helm >= 100: helm = int(ZONE_SHAPE[clampi(helm - 100, 0, ZONE_SHAPE.size() - 1)])      # 1.1.0: a zone's helm is cut like one of the grades'
	var under: bool = helm in [1, 2, 3, 5] or (hat_on(look, helm) and not String(look.hat) in ["bandana", "beret"])      # a helm or a hat that covers the crown: only the hair below its rim shows
	var cut := String(look.hair)
	if under and helm == 0 and String(look.hat) == "hood" and cut in TUCKED: cut = "short"      # 1.17.0
	return "actors/hero_hair_%s%s" % [cut, "_low" if under else ""]
const TUCKED := ["crest", "pony", "lowpony", "twin", "pigtails", "braid", "bun", "buns", "topknot", "afro", "spiky"]      # tucked in under a hood (as in art92_people_draw.py)

static func face_paths(lk: Dictionary) -> Array:
	## 0.92.11: what changes the face, laid straight over the body and under the hair: the eyes' shape, a mark, and eyewear.
	var out := []
	if String(lk.get("eyes", "round")) != "round": out.append("actors/hero_eyes%s_%s" % [bf(lk), String(lk.eyes)])      # 1.1.2: a woman's face is drawn differently, so these are drawn for each build
	if String(lk.get("marks", "rosy")) != "rosy": out.append("actors/hero_marks%s_%s" % [bf(lk), String(lk.marks)])
	if String(lk.get("eyewear", "none")) != "none": out.append("actors/hero_eyewear_" + String(lk.eyewear))
	return out

static func layers(look: Dictionary, worn := [0, 0, 0], arms := false) -> Array:
	## The pictures that make up a person, bottom first. worn: grades of body armour, helm and boots (0: none).
	var lk := fix(look); var out := [body_path(lk, int(worn[0]))]
	out.append_array(face_paths(lk))
	if lk.hair != "bald": out.append(hair_path(lk, int(worn[1])))
	if lk.beard != "none": out.append("actors/hero_beard_" + lk.beard)
	if int(worn[2]) > 0: out.append(boots_path(lk, int(worn[2])))
	if int(worn[1]) > 0: out.append("actors/hero_helm_%d" % int(worn[1]))
	elif hat_on(lk, 0): out.append("actors/hero_hat_" + String(lk.hat))
	if arms: out.append("actors/hero_arms%s%s" % [bf(lk), {"coat": "_coat", "skin": "_bare"}.get(sleeve(lk), "") if int(worn[0]) == 0 else ""])
	return out

static func baked(look: Dictionary, worn := [0, 0, 0], arms := true) -> ImageTexture:
	## The whole sheet of a person as one coloured picture, for places that draw by hand. Kept once made.
	var lk := fix(look); var id := JSON.stringify([lk, worn, arms])
	if _baked.has(id): return _baked[id]
	var img: Image = null
	for path in layers(lk, worn, arms):
		var li: Image = DB.t(path).get_image(); li.convert(Image.FORMAT_RGBA8)
		if img == null: img = li.duplicate()
		else: img.blend_rect(li, Rect2i(Vector2i.ZERO, li.get_size()), Vector2i.ZERO)
	var p := _pairs(lk); var map := {}
	for i in p[0].size(): map[(p[0][i] as Color).to_rgba32()] = p[1][i]
	if not map.is_empty():
		var raw := img.get_data(); var n := raw.size()
		for i in range(0, n, 4):
			if raw[i + 3] == 0: continue
			var kc := (raw[i] << 24) | (raw[i + 1] << 16) | (raw[i + 2] << 8) | 255
			if map.has(kc): var c: Color = map[kc]; raw[i] = c.r8; raw[i + 1] = c.g8; raw[i + 2] = c.b8
		img = Image.create_from_data(img.get_width(), img.get_height(), false, Image.FORMAT_RGBA8, raw)
	if _baked.size() > 24: _baked.clear()
	var tex := ImageTexture.create_from_image(img); _baked[id] = tex; return tex

static func scale() -> float:
	## How much bigger people are drawn than the figure the hand positions in player.gd were first written for.
	return float(d().get("scale", 1.0))

static func shoulders(row: int, frame: int, look := {}) -> Array:
	## Where the two shoulders are in a frame of the sheet, in pixels from the feet: [main x, y, other x, y]. They sit closer together on the second build.
	return (d().shoulders_f if (bf(look) == "f" and d().has("shoulders_f")) else d().shoulders)[row][frame % 17]

static func figure(look: Dictionary, worn := [0, 0, 0], arms := true) -> Node2D:
	## A person as a stack of sprites, coloured to a look: set .frame on each child (or call pose()).
	var root := Node2D.new(); root.material = material(look)
	for path in layers(look, worn, arms):
		var s := Sprite2D.new(); s.texture = DB.t(path); s.hframes = 17; s.vframes = 3; s.offset = Vector2(0, -17); s.use_parent_material = true; root.add_child(s)
	return root

static func pose(fig: Node2D, frame: int, flip := false) -> void:
	for s in fig.get_children():
		if s is Sprite2D: s.frame = frame; s.flip_h = flip

static func swatch_color(id: String) -> Color:
	## 0.92.0: the colour a swatch is shown in on a button: its light middle tone.
	var t: Array = d().tones.get(id, [])
	return Color(String(t[3])) if t.size() > 3 else Color(id) if id.begins_with("#") else Color.WHITE

# ---- 0.92.0: children, and townsfolk dressed in other colours
static func child(i: int) -> String:
	## A child's sheet (actors/child_<letter>): drawn at a child's own size, never a grown-up scaled down.
	var ks: Array = d().get("children", ["child_a"]); return "actors/" + String(ks[posmod(i, ks.size())])

static func fem(sheet: String) -> bool: return (folk().get("women", []) as Array).has(sheet.get_file().get_basename().trim_suffix("_s"))      # 1.21.0: whether a picture is of a woman or a girl, for the name that goes with it
static func visitor(kind: String, i: int) -> String:
	## 1.21.0: the sheet of one of the shop's customers: the same person at every visit, at the counter and in their portrait. A child is a child there too.
	match kind:
		"kid": return child(i)
		"collector": return "actors/" + String(DB.COLLECTORS[posmod(i, DB.COLLECTORS.size())])
		"patron": return "actors/" + String(DB.FINE_FOLK[posmod(i, DB.FINE_FOLK.size())])
	return "actors/villager_" + String(DB.TOWNSFOLK[posmod(i, DB.TOWNSFOLK.size())])
static func someone(woman: bool, n: int, among: Array) -> int:
	## The place in a list of townsfolk of the n-th who is a woman, or a man.
	var fits: Array = range(among.size()).filter(func(k): return fem("villager_" + String(among[k])) == woman); return int(fits[posmod(n, fits.size())])

static var _folk := {}
static var _folk_mats := {}
static func folk() -> Dictionary:
	if _folk.is_empty(): _folk = JSON.parse_string(FileAccess.get_file_as_string("res://data/people.json"))
	return _folk

static func vary(n: CanvasItem, sheet: String, hue: float) -> void:
	## Dresses a townsperson in other clothes without leaving the palette: each part a crowd may change (data/people.json) is swapped, step
	## for step, for another ramp of the same kind (bright cloth for bright cloth, dark for dark), picked by hue. Skin and hair never change,
	## so the same person stays recognisable. Replaces the old way of tinting the whole sprite. One material is shared by every sprite that
	## wears the same colours, so a crowd still draws in few batches.
	n.self_modulate = Color.WHITE; n.set_meta("vary", hue)
	var name := sheet.get_file().get_basename().trim_suffix("_s")
	var sw: Dictionary = folk().get("sheets", {}).get(name, {})
	if sw.is_empty() or hue < 0.0: n.material = null; return
	var k := int(floor(fposmod(hue, 1.0) * 64.0)); var key := "%s:%d" % [name, k]
	if _folk_mats.has(key): n.material = _folk_mats[key]; return
	var sws := _swaps(sw, k); var kf: PackedVector3Array = sws[0]; var kt: PackedVector3Array = sws[1]
	if _shader == null: _shader = Shader.new(); _shader.code = SHADER
	var m := ShaderMaterial.new(); m.shader = _shader
	while kf.size() < 72: kf.append(Vector3.ZERO); kt.append(Vector3.ZERO)
	m.set_shader_parameter("key", kf); m.set_shader_parameter("to", kt); m.set_shader_parameter("n", mini(72, int(sws[2])))
	_folk_mats[key] = m; n.material = m
static var _dyed := {}
static func dyed(sheet: String, hue: float) -> Texture2D:
	## 1.21.0: someone's sheet in the clothes vary() gives them, for a place that draws it by hand.
	var name := sheet.get_file().get_basename(); var sw: Dictionary = folk().get("sheets", {}).get(name, {}); var base: Texture2D = DB.t(sheet)
	if sw.is_empty() or hue < 0.0: return base
	var key := "%s:%d" % [sheet, int(floor(fposmod(hue, 1.0) * 64.0))]      # 1.25.0: by its whole path: a portrait has the name of the sheet it goes with
	if not _dyed.has(key):
		var sws := _swaps(sw, int(floor(fposmod(hue, 1.0) * 64.0))); var img := base.get_image().duplicate() as Image; var to := {}
		if img.is_compressed(): img.decompress()
		for q in int(sws[2]): to[Color(sws[0][q].x, sws[0][q].y, sws[0][q].z).to_html(false)] = Color(sws[1][q].x, sws[1][q].y, sws[1][q].z)
		for y in img.get_height():
			for x in img.get_width():
				var c := img.get_pixel(x, y)
				if c.a > 0.0 and to.has(c.to_html(false)): var d: Color = to[c.to_html(false)]; d.a = c.a; img.set_pixel(x, y, d)
		if _dyed.size() > 12: _dyed.clear()
		_dyed[key] = ImageTexture.create_from_image(img)
	return _dyed[key]
static func _swaps(sw: Dictionary, k: int) -> Array:
	## [the colors that change, what each becomes, how many]
	var kf := PackedVector3Array(); var kt := PackedVector3Array(); var i := 0
	for part in sw:
		var from: String = sw[part]; var fam: Array = []
		for f in folk().families:
			if (folk().families[f] as Array).has(from): fam = folk().families[f]; break
		if fam.is_empty(): continue
		var to: String = String(fam[(fam.find(from) + 1 + (k / (7 + i * 3)) % maxi(1, fam.size() - 1)) % fam.size()]) if (k + i * 5) % 4 != 0 else from      # a quarter keep their own colour
		var a: Array = folk().ramps.get(from, []); var b: Array = folk().ramps.get(to, [])
		for j in mini(a.size(), 8):
			var c0 := Color(String(a[j])); var c1 := Color(String(b[int(round(float(j) * (b.size() - 1) / maxf(1.0, a.size() - 1)))]))
			kf.append(Vector3(c0.r, c0.g, c0.b)); kt.append(Vector3(c1.r, c1.g, c1.b))
		i += 1
	return [kf, kt, mini(72, kf.size())]

# ---- 0.92.0: palette ramps, the shadow under a person, and how held things are drawn
static var _pal := {}
static func ramp(name: String) -> Array:
	## A ramp of the master palette (data/palette.json), dark to light, as colours.
	if _pal.is_empty(): _pal = JSON.parse_string(FileAccess.get_file_as_string("res://data/palette.json")).ramps
	if not _pal.has(name): return [Color.BLACK, Color.DIM_GRAY, Color.GRAY, Color.LIGHT_GRAY, Color.WHITE]
	return (_pal[name] as Array).map(func(h): return Color(String(h)))

static func ramp_tones(name: String) -> Array:
	## [line, shade, mid, light] of a ramp, the way an arm or a hand is painted.
	var r := ramp(name); var n := r.size()
	return [r[0], r[1], r[mini(2, n - 1)], r[mini(3, n - 1)]]

static func look_tones(look: Dictionary, part: String) -> Array:
	## [line, shade, mid, light] of one of a look's parts, in the colour the player chose.
	return [tone(look, part, 0), tone(look, part, 1), tone(look, part, 2), tone(look, part, 3)]

const SHADOW := Color(0.102, 0.078, 0.141)      # the palette's shadow, step 0 (#1a1424)
static func shadow(w := 16, h := 5) -> Node2D:
	## The contact shadow under someone standing: a pixel ellipse w x h at one alpha with a half-alpha rim, drawn, never a scaled blob.
	var n := Node2D.new(); n.z_index = -1
	n.draw.connect(func():
		for y in h:
			var fy := (y + 0.5 - h / 2.0) / (h / 2.0)
			for x in w:
				var fx := (x + 0.5 - w / 2.0) / (w / 2.0); var d := fx * fx + fy * fy
				if d <= 1.0: n.draw_rect(Rect2(x - w / 2, y - h / 2 - 1, 1, 1), Color(SHADOW, 0.36 if d < 0.52 else 0.18)))
	return n

const WEAPON_ANGLES := 32
static func wframe(ang: float) -> int:
	## Which of the 32 drawn angles of a held weapon is nearest to ang (radians, clockwise from pointing right).
	return posmod(int(round(ang / TAU * WEAPON_ANGLES)), WEAPON_ANGLES)

static func held(spr: Sprite2D, path: String) -> void:
	## Puts a held thing's strip of angles on a sprite: the grip is at the middle of each cell (see art_src/art92_people_gear.py).
	var tex := DB.t(path); spr.texture = tex; var strip: bool = tex.get_width() % WEAPON_ANGLES == 0 and tex.get_width() / WEAPON_ANGLES >= 20 and tex.get_height() % (tex.get_width() / WEAPON_ANGLES) == 0      # 1.12.0: a bow's has rows, one for each step of the draw
	var cell := tex.get_width() / WEAPON_ANGLES if strip else tex.get_height(); spr.hframes = WEAPON_ANGLES if strip else 1; spr.vframes = tex.get_height() / cell;  spr.centered = false; spr.offset = Vector2(-cell / 2, -cell / 2); spr.flip_v = false; spr.flip_h = false; spr.self_modulate = Color.WHITE

static func aim_held(hand: Node2D, spr: Sprite2D, ang: float, mirror := false, row := 0) -> void:
	## Points a held thing: the hand keeps the angle (other code reads it), the picture shows the angle drawn nearest and is never turned.
	## 0.92.11: mirror shows it turned over along its own length (an axe's edge on the other side of the handle): the picture drawn at the
	## opposite angle, flipped top to bottom about the grip, is exactly that.
	hand.rotation = ang; spr.rotation = -ang; spr.flip_v = mirror
	if spr.hframes > 1: spr.frame = clampi(row, 0, spr.vframes - 1) * WEAPON_ANGLES + wframe(-ang if mirror else ang)
