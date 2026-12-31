class_name Looks
## What a person looks like. The tamer is drawn in layers (body, hair, beard, helm, boots: see art_src/gen_humans.py), every part
## that can be chosen in a KEY colour; a look says which hair and beard, and which colour each key becomes.
##
##   look = {"build": "a" or "b", "face": shape, "eyes": shape, "brows": .., "nose": .., "mouth": .., "ears": .., "marks": .., "hair": style, "beard": .., "outfit": .., "hat": .., "eyewear": .., "earrings": ..,
##           "skin": swatch, "hair_col": .., "eye": .., "lip": .., "shirt": .., "coat": .., "legs": .., "boot": .., "scarf": .., "belt": .., "trim": .., "hat_col": ..}
##
## 1.27.0: the face is put together from parts: the bodies are drawn without one (art_src/art92_people.py `hero`), and face_paths lays it on. The same look, painted
## large for the character creator and the card table, is HeroBust (src/hero_bust.gd).
## 1.28.0: everybody is modeled in the round and drawn by art_src/art400_people.py (the anime look the user chose). 1.29.0: seen from all eight sides. A sheet has fifteen rows of
## seventeen pictures: see COLS below.
## Every colour is one of the swatches in data/humans.json: a ramp of the master palette (0.92.0), named by the ramp ("skin_3", "cloth_red"),
## with the five steps a part is painted in. A look saved before 0.92.0 named its colours by hex; data/humans.json "legacy" turns each into its ramp.
const SLOTS := {"skin": "skin", "hair_col": "hair", "eye": "eye", "shirt": "shirt", "coat": "coat", "legs": "legs", "boot": "boot", "scarf": "scarf", "belt": "belt", "trim": "trim", "hat_col": "hat", "lip": "lip"}      # look key -> the key colour it replaces
const GROUP := {"skin": "skin", "hair_col": "hair", "eye": "eye", "shirt": "cloth", "coat": "cloth", "legs": "cloth", "boot": "cloth", "scarf": "cloth", "belt": "cloth", "trim": "cloth", "hat_col": "cloth", "lip": "lip"}   # look key -> which swatches it chooses from
const BUILD_NAMES := {"a": "Masculine", "b": "Feminine"}
const OUTFIT_NAMES := {"vest": "Vest", "tunic": "Tunic", "coat": "Long coat", "dress": "Dress", "jerkin": "Jerkin", "apron": "Apron", "robe": "Robe"}      # 1.1.2: three more
const SLEEVES := {"tunic": "coat", "coat": "coat", "robe": "coat", "jerkin": "skin"}      # what the sleeves are in each outfit (else the shirt): as art_src/art92_people_draw.py SLEEVE
const NO_SCARF := ["dress", "robe"]                                # outfits worn without the scarf
const HAT_NAMES := {"none": "None", "cap": "Cap", "straw": "Straw hat", "bandana": "Bandana", "hood": "Hood", "beanie": "Beanie", "beret": "Beret", "headscarf": "Headscarf", "wizard": "Wizard hat", "drover": "Wide hat", "wrap": "Head wrap", "mushroom": "Mushroom hat", "circlet": "Circlet"}
const HAIR_NAMES := {"short": "Short", "messy": "Messy", "pony": "Ponytail", "long": "Long", "bob": "Bob", "bun": "Bun", "braid": "Braid", "curly": "Curly", "crest": "Crest", "swept": "Swept", "twin": "Twin tails", "bald": "Bald",
	"buzz": "Buzz cut", "spiky": "Spiky", "afro": "Afro", "locs": "Locs", "pigtails": "Pigtails", "topknot": "Topknot", "shaggy": "Shaggy", "wavy": "Wavy", "quiff": "Quiff", "mullet": "Mullet", "buns": "Two buns", "receding": "Receding",
	"crew": "Crew cut", "sidepart": "Side part", "slick": "Slicked back", "undercut": "Undercut", "flattop": "Flat top", "curtains": "Curtains", "lowpony": "Low ponytail", "tousled": "Windblown"}      # 1.1.2: eight more
const BEARD_NAMES := {"none": "None", "stubble": "Stubble", "moustache": "Mustache", "goatee": "Goatee", "short": "Short", "chops": "Sideburns", "full": "Full", "long": "Long"}
const EYES_NAMES := {"round": "Round", "wide": "Big", "narrow": "Narrow", "sleepy": "Sleepy", "sharp": "Sharp", "gentle": "Gentle", "deep": "Deep-set", "small": "Small", "lashes": "Long lashes"}      # 0.92.11: the shape of the eyes, marks on the face, and what is worn over the eyes
const MARK_NAMES := {"plain": "None", "rosy": "Rosy cheeks", "freckles": "Freckles", "mole": "Beauty mark", "scar": "Scar", "nosescar": "Scar on the nose", "lines": "Wrinkles", "paint": "Face paint", "bandage": "Bandage"}
const EYEWEAR_NAMES := {"none": "None", "glasses": "Round glasses", "specs": "Square glasses", "shades": "Sunglasses", "patch": "Eyepatch", "monocle": "Monocle"}
const FACE_NAMES := {"oval": "Oval", "round": "Round", "square": "Square", "long": "Long", "pointed": "Pointed", "full": "Full"}      # 1.27.0: the shape of the face, and everything on it
const BROW_NAMES := {"natural": "Natural", "thin": "Thin", "thick": "Thick", "straight": "Straight", "arched": "Arched", "stern": "Stern", "worried": "Worried"}
const NOSE_NAMES := {"button": "Button", "small": "Small", "straight": "Straight", "long": "Long", "broad": "Broad", "hooked": "Hooked", "upturned": "Upturned"}
const MOUTH_NAMES := {"smile": "Smile", "calm": "Calm", "smirk": "Smirk", "full": "Full lips", "small": "Small", "grin": "Grin", "frown": "Frown"}
const EAR_NAMES := {"round": "Round", "pointed": "Pointed"}
const EARRING_NAMES := {"none": "None", "stud": "Studs", "hoop": "Hoops", "drop": "Drops"}
const LIP_NAMES := {"lip_natural": "Natural", "lip_rose": "Rose", "lip_coral": "Coral", "lip_red": "Red", "lip_berry": "Berry", "lip_plum": "Plum"}
const PARTS := {"hair": "hairs", "beard": "beards", "outfit": "outfits", "hat": "hats", "eyes": "eyes", "marks": "marks", "eyewear": "eyewear", "face": "faces", "brows": "brows", "nose": "noses", "mouth": "mouths", "ears": "ears", "earrings": "earrings"}      # look key -> its list in data/humans.json
const COVERS_EARS := ["hood", "headscarf"]                          # hats that hide the ears and what hangs from them
const PART_NAMES := {"skin": "Skin", "hair_col": "Hair color", "eye": "Eye color", "shirt": "Shirt", "coat": "Vest", "legs": "Pants", "boot": "Boots", "scarf": "Scarf", "belt": "Belt", "trim": "Metal", "hat_col": "Hat color", "lip": "Lip color"}
const SHADER := "shader_type canvas_item;
uniform vec3 key[96];
uniform vec3 to[96];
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

# ---- 1.28.0: a person's sheet. Three rows for the sides somebody is seen from (0 side on, facing right; 1 from the front; 2 from behind), and twice more the same three with other pictures.
# 1.29.0: and two sides more, between those: 3 coming toward us at a slant, to the right, and 4 going away at a slant. Their rows stand after the nine there were: row(). The other three of
# the eight ways are 0, 3 and 4 turned over (TURNS). `v` is always one of these five sides.
const COLS := 17
const ROWS := 15
const TURNS := [0, 3, 4]              # the sides that are turned over to face left
static func row(v: int, more := 0) -> int:
	## The row of the sheet for a side; more: which of its three rows.
	return v + 3 * more if v < 3 else 6 + 2 * more + v
static func side_of(frame: int) -> int:
	## Which side a picture of the sheet shows.
	var r := frame / COLS; return r % 3 if r < 9 else 3 + (r - 9) % 2
static func at(v: int, pic: int) -> int: return row(v) * COLS + pic      # one of the first seventeen pictures (at rest, a blow, at work), from any side
static func way(to: Vector2, was := -1) -> int:
	## Which side somebody shows who faces that way. was: the side they show now: they keep it until they have turned a little past the line between two, or they would flicker on it.
	if to == Vector2.ZERO: return maxi(was, 0)
	var t := rad_to_deg(atan2(to.y, absf(to.x)))                       # -90 straight away from us, 0 across, 90 straight at us
	if was >= 0 and absf(t - float([0, 90, -90, 45, -45][was])) < 27.0: return was
	return 0 if absf(t) <= 22.5 else (1 if t > 67.5 else (2 if t < -67.5 else (3 if t > 0.0 else 4)))
static func left(to: Vector2, v: int) -> bool: return to.x < 0.0 and v in TURNS      # whether the picture of that side is turned over
static func face(s: Sprite2D, to: Vector2) -> int:
	## Turns somebody the way they are going or looking (the nearest of the eight), and gives the side they show now.
	var v := way(to, side_of(s.frame))
	if v in TURNS and absf(to.x) > 0.01: s.flip_h = to.x < 0.0
	elif not v in TURNS: s.flip_h = false
	return v
# the first three rows: 0-1 at rest, 2-7 walking (every other picture of twelve), 8 a dash, 9 hurt, 10-11 a blow, 12 on guard, 13-14 a spell, 15-16 at work over a bench
# the next three: 0-5 the walk's other pictures, 6-13 running, and
const CHEER := 14; const SIT := 15; const REACH := 16
# the last three: 0-7 jogging, and
const KNEES := 8; const LYING := 9; const KNEEL := 10; const TALK := 12; const LAUGH := 14; const HIPS := 15; const WAVE := 16
const WALK_PX := 18.6; const JOG_PX := 36.0; const RUN_PX := 53.0      # how far a pair of steps carries somebody: their feet stay where they are set down
static func step(v: int, ph: float) -> int:
	## A picture of the walk. v: the side they show; ph: how many pairs of steps have been taken.
	var k := int(floorf(fposmod(ph, 1.0) * 12.0)); return (row(v) * COLS + 2 + k / 2) if k % 2 == 0 else (row(v, 1) * COLS + k / 2)
static func jog(v: int, ph: float) -> int: return row(v, 2) * COLS + int(floorf(fposmod(ph, 1.0) * 8.0))
static func run(v: int, ph: float) -> int: return row(v, 1) * COLS + 6 + int(floorf(fposmod(ph, 1.0) * 8.0))
static func other(v: int, pic: int) -> int: return row(v, 1 if pic in [CHEER, SIT, REACH] else 2) * COLS + pic      # (CHEER to REACH stand in the second rows)
static func last(v: int, pic: int) -> int: return row(v, 2) * COLS + pic                                          # KNEES to WAVE, in the last rows
static func go(s: Sprite2D, v: int, far: float, fast := false) -> void:
	## Somebody on foot has gone this far: moves their feet on by as much. v: the side they show.
	var small := 0.62 if String(s.texture.resource_path).contains("child") else 1.0      # (a child takes shorter steps)
	var ph := fposmod(float(s.get_meta("ph", 0.0)) + far / ((JOG_PX if fast else WALK_PX) * small), 1.0); s.set_meta("ph", ph); s.frame = jog(v, ph) if fast else step(v, ph)

static func stand(s: Sprite2D, to: Vector2, tm: float) -> void:
	## Somebody standing, turned toward something, and breathing.
	s.frame = at(face(s, to), int(tm * 1.4) % 2)

static func cut(path: String, frame: int) -> Texture2D:
	## One picture of a sheet, by itself.
	var im: Image = DB.t(path).get_image()
	if im.is_compressed(): im.decompress()
	return ImageTexture.create_from_image(im.get_region(Rect2i(frame % COLS * 32, frame / COLS * 40, 32, 40)))

static func d() -> Dictionary:
	if data.is_empty(): data = JSON.parse_string(FileAccess.get_file_as_string("res://data/humans.json"))
	return data

static func base() -> Dictionary:
	## The hero as first drawn: short red hair, red vest, teal scarf. 1.29.0: a man's cut on the masculine build (it was a ponytail, and people took him for a woman).
	var k: Dictionary = d().default
	return {"build": "a", "outfit": "vest", "hat": "none", "hair": "short", "beard": "none", "eyes": "round", "marks": "plain", "eyewear": "none", "face": "oval", "brows": "natural", "nose": "straight", "mouth": "smile", "ears": "round", "earrings": "none", "skin": k.skin, "hair_col": k.hair, "eye": k.eye, "shirt": k.shirt, "coat": k.coat, "legs": k.legs, "boot": k.boot, "scarf": k.scarf, "belt": k.belt, "trim": k.trim, "hat_col": k.hat, "lip": k.lip}

static func fix(look) -> Dictionary:
	## A look with nothing missing and nothing this build cannot draw.
	var out := base()
	if look is Dictionary:
		for k in out:
			if look.has(k): out[k] = String(look[k])
	if not out.build in ["a", "b"]: out.build = "a"
	for k in PARTS:
		if not (d()[PARTS[k]] as Array).has(out[k]) and not (k == "eyes" and out[k] == "shut"): out[k] = base()[k]      # (shut: asleep, src/sleep.gd)
	if look is Dictionary and not look.has("nose") and out.build == "b": out.nose = "button"; out.marks = "rosy" if not look.has("marks") else out.marks      # 1.27.0: a look from before there was a choice
	for k in SLOTS:
		if d().get("legacy", {}).has(out[k]): out[k] = String(d().legacy[out[k]])      # 0.92.0: an old save's hex colour becomes the palette ramp it was redrawn in
		if not d().tones.has(out[k]) and out[k] != base()[k]: out[k] = base()[k]      # (the belt, buckle and hat start in colours of their own, which are not swatches)
	return out

const SHORT_CUTS := ["short", "crew", "buzz", "sidepart", "tousled", "messy", "spiky", "slick", "undercut", "quiff", "swept", "flattop", "crest", "topknot", "receding", "curtains", "mullet", "shaggy", "lowpony", "bald"]
static func random(rng: RandomNumberGenerator = null, build := "") -> Dictionary:
	## Somebody at random, of one build or of either. The odds are for somebody you might meet: most have two eyes and no scar.
	var r := rng if rng != null else RandomNumberGenerator.new()
	if rng == null: r.randomize()
	var out := base(); out.build = build if build != "" else ("a" if r.randf() < 0.5 else "b"); var man: bool = out.build == "a"
	var one := func(list: Array): return list[r.randi() % list.size()]
	var some := func(part: String, usual: String, odds: float): out[part] = usual if r.randf() < odds else String(one.call((d()[PARTS[part]] as Array).filter(func(v): return v != usual and v != "mole")))
	var hs: Array = d().hairs; out.hair = one.call(hs)
	if r.randf() < 0.85: out.hair = one.call(SHORT_CUTS) if man else one.call(hs.filter(func(x): return not x in SHORT_CUTS or x in ["short", "shaggy", "tousled", "curtains", "swept", "lowpony"]))      # 1.1.2: a man mostly gets a man's cut, a woman mostly longer hair
	if man: some.call("beard", "none", 0.55)
	out.outfit = one.call(["vest", "vest", "tunic", "coat", "jerkin", "apron", "robe"] if man else ["vest", "tunic", "coat", "dress", "dress", "apron", "robe"])
	some.call("hat", "none", 0.72); some.call("eyewear", "none", 0.8); some.call("face", "oval", 0.2); some.call("eyes", "round", 0.15); some.call("brows", "natural", 0.35); some.call("nose", "straight" if man else "button", 0.2)
	some.call("mouth", "smile", 0.35); some.call("marks", "plain" if man else "rosy", 0.5); some.call("ears", "round", 0.85); some.call("earrings", "none", 0.9 if man else 0.6)
	if man and out.eyes == "lashes": out.eyes = "round"
	for k in SLOTS:
		var sw: Array = d().swatch[GROUP[k]]; var lim := sw.size()
		if k == "skin": lim = 7                                        # the last few skins are for those who want to be green (or ashen, or lilac)
		if k == "hair_col": lim = 9 if r.randf() < 0.8 else sw.size()
		out[k] = sw[r.randi() % lim]
	if man or r.randf() < 0.5: out.lip = "lip_natural"
	return out

static func tone(look: Dictionary, part: String, i: int) -> Color:
	## One of the tones a part of a look is drawn in: 0 darkest .. 4 lightest, 5 the line round it.
	return Color(String(tones_of(look, part)[i]))
static func tones_of(look: Dictionary, part: String) -> Array:
	## The six tones a part is painted in, as hex. Lips that are not painted go with the skin.
	if part == "lip" and String(look.get("lip", "lip_natural")) == "lip_natural": return d().lip_of.get(String(look.get("skin", "")), d().tones.lip_natural)
	return d().tones.get(String(look.get(part, "")), d().keys[SLOTS[part]])

static func _pairs(look: Dictionary) -> Array:
	var from := []; var to := []
	for k in SLOTS:
		if not d().keys.has(SLOTS[k]): continue
		var a: Array = d().keys[SLOTS[k]]; var b: Array = tones_of(look, k)
		if a == b: continue
		for i in 6: from.append(Color(String(a[i]))); to.append(Color(String(b[i])))
	for k in SLOTS:                                                    # 1.28.0: the outline round each part is a color of its own: the darkest of what it goes round, or nearly ink where that is pale
		var ek: Array = d().edge_keys.get(SLOTS[k], []); var name := String(look.get(k, ""))
		if ek.is_empty() or k == "lip": continue
		if not d().edges.has(name): name = String(d().default[SLOTS[k]])
		for i in 2: from.append(Color(String(ek[i]))); to.append(Color(String(d().edges[name][i])))
	return [from, to]

static func material(look: Dictionary) -> ShaderMaterial:
	## Colours anything drawn in the key colours to this look. One material serves every layer of one person.
	if _shader == null: _shader = Shader.new(); _shader.code = SHADER
	var m := ShaderMaterial.new(); m.shader = _shader; paint(m, look); return m

static func paint(m: ShaderMaterial, look: Dictionary) -> void:
	var p := _pairs(fix(look)); var kf := PackedVector3Array(); var kt := PackedVector3Array()
	for i in 96:
		var a: Color = p[0][i] if i < p[0].size() else Color.BLACK; var b: Color = p[1][i] if i < p[1].size() else Color.BLACK
		kf.append(Vector3(a.r, a.g, a.b)); kt.append(Vector3(b.r, b.g, b.b))
	m.set_shader_parameter("key", kf); m.set_shader_parameter("to", kt); m.set_shader_parameter("n", mini(96, p[0].size()))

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
	var under: bool = helm in [1, 2, 3, 5] or (hat_on(look, helm) and not String(look.hat) in ["beret", "circlet"])      # a helm or a hat that covers the crown: only the hair below its rim shows
	var cut := String(look.hair)
	if under and helm == 0 and String(look.hat) in COVERS_EARS and cut in TUCKED: cut = "short"      # 1.17.0
	return "actors/hero_hair_%s%s" % [cut, "_low" if under else ""]
const TUCKED := ["crest", "pony", "lowpony", "twin", "pigtails", "braid", "bun", "buns", "topknot", "afro", "spiky", "long", "wavy", "bob", "locs", "mullet", "shaggy", "curly"]      # tucked in under a hood or a headscarf (as in art400_heads.py)

const FACE_ORDER := ["face", "ears", "shade", "marks", "nose", "mouth", "earrings", "brows", "eyes", "eyewear"]
static func face_parts(lk: Dictionary, helm := 0) -> Dictionary:
	## 1.27.0: the parts of a face, in the order they are laid on the bare body and under the hair: part -> its picture. The body has none of it: a head with nothing on it, and the narrowest jaw.
	var out := {"face": "actors/hero_face%s_%s" % [bf(lk), String(lk.face)]}; var hatted := hat_on(lk, helm); var shut: bool = (hatted and String(lk.hat) in COVERS_EARS) or _covers(helm)
	if String(lk.ears) == "pointed" and not shut: out["ears"] = "actors/hero_ears_pointed"
	if hatted and (d().shades as Array).has(String(lk.hat)): out["shade"] = "actors/hero_shade_" + String(lk.hat)
	if String(lk.marks) != "plain": out["marks"] = "actors/hero_marks%s_%s" % [bf(lk), String(lk.marks)]
	for part in ["nose", "mouth", "earrings", "brows", "eyes", "eyewear"]:
		var v := String(lk[part])
		if v == "none" or (part == "earrings" and shut): continue
		out[part] = "actors/hero_%s%s_%s" % [part, bf(lk) if not part in ["earrings", "eyewear"] else "", v]
	return out
static func _covers(helm: int) -> bool:
	if helm >= 100: helm = int(ZONE_SHAPE[clampi(helm - 100, 0, ZONE_SHAPE.size() - 1)])
	return helm in [1, 2, 3, 5]
static func face_paths(lk: Dictionary, helm := 0) -> Array: return face_parts(lk, helm).values()

static func layers(look: Dictionary, worn := [0, 0, 0], arms := false) -> Array:
	## The pictures that make up a person, bottom first. worn: grades of body armour, helm and boots (0: none).
	var lk := fix(look); var out := [body_path(lk, int(worn[0]))]
	if arms: out.append(arm_path("arms", lk, int(worn[0])))            # 1.29.0: under the face and the hair: long hair falls over the shoulders (they were laid on last)
	out.append_array(face_paths(lk, int(worn[1])))
	if lk.hair != "bald": out.append(hair_path(lk, int(worn[1])))
	if lk.beard != "none": out.append("actors/hero_beard_" + lk.beard)
	if int(worn[2]) > 0 and not long_clothes(lk, int(worn[0])): out.append(boots_path(lk, int(worn[2])))
	if int(worn[1]) > 0: out.append("actors/hero_helm_%d" % int(worn[1]))
	elif hat_on(lk, 0): out.append("actors/hero_hat_" + String(lk.hat))
	return out
static func arm_path(which: String, look: Dictionary, body: int) -> String: return "actors/hero_%s%s%s" % [which, bf(look), {"coat": "_coat", "skin": "_bare"}.get(sleeve(look), "") if body == 0 else ""]      # which: arms (both), armm (the main one) or armo
static func arm_paths(look: Dictionary, body: int) -> Array: return [arm_path("armm", look, body), arm_path("armo", look, body)]
static func arm_look(look: Dictionary, worn: Array) -> Dictionary:
	## 1.29.0: what a hanging arm is colored by: an armored sleeve is in its metal, a gloved hand in the glove's. worn: grades of body armor, helm, boots and gloves.
	var l := look.duplicate(); var of := func(tier: int, ramps: Array) -> String: return zone_ramp(tier) if tier >= 100 else String(ramps[tier])
	if int(worn[0]) > 0: l["shirt"] = of.call(int(worn[0]), Player.SLEEVE_RAMP)
	if worn.size() > 3 and int(worn[3]) > 0 and (int(worn[0]) > 0 or sleeve(look) != "skin"): l["skin"] = of.call(int(worn[3]), Player.GLOVE_RAMP)
	return l
static func hang_arms(fig: Node2D, look: Dictionary, worn: Array) -> void:
	## The two arms of a friend's hero, each by itself, to be shown while it hangs (Player.at_rest).
	var lk := fix(look); var m := material(arm_look(lk, worn)); var p := arm_paths(lk, int(worn[0]))
	for i in [1, 0]: var s := Sprite2D.new(); s.name = ["armm", "armo"][i]; s.texture = DB.t(p[i]); s.hframes = COLS; s.vframes = ROWS; s.offset = Vector2(0, -17); s.material = m; fig.add_child(s); fig.move_child(s, 2 - i)

static func long_clothes(look: Dictionary, body: int) -> bool: return body == 0 and String(look.get("outfit", "vest")) in ["coat", "dress", "robe"]
static func in_boots(look: Dictionary, worn: Array) -> Dictionary:
	## 1.28.0: under a long coat, a dress or a robe only the feet of a pair of boots show: they are the plain ones, in the color of the pair that is worn.
	if int(worn[2]) <= 0 or not long_clothes(look, int(worn[0])): return look
	var l := look.duplicate(); l["boot"] = String(d().boot_of.get(str(int(worn[2])), l.get("boot", ""))); return l

static func baked(look: Dictionary, worn := [0, 0, 0], arms := true) -> ImageTexture:
	## The whole sheet of a person as one coloured picture, for places that draw by hand. Kept once made.
	var lk := fix(look); var id := JSON.stringify([lk, worn, arms])
	if _baked.has(id): return _baked[id]
	var img: Image = null; var maps := [{}, {}]
	for k in 2:
		var p := _pairs(in_boots(lk, worn) if k == 0 else fix(arm_look(lk, worn)))
		for i in p[0].size(): maps[k][(p[0][i] as Color).to_rgba32() | 255] = p[1][i]
	for path in layers(lk, worn, arms):                                # each layer takes its colors before it is laid on: a line that is see-through darkens what is there
		var map: Dictionary = maps[1 if String(path).contains("hero_arm") else 0]
		var li: Image = DB.t(path).get_image(); li.convert(Image.FORMAT_RGBA8); var raw := li.get_data()
		for i in range(0, raw.size(), 4):
			if raw[i + 3] == 0: continue
			var kc := (raw[i] << 24) | (raw[i + 1] << 16) | (raw[i + 2] << 8) | 255
			if map.has(kc): var c: Color = map[kc]; raw[i] = c.r8; raw[i + 1] = c.g8; raw[i + 2] = c.b8
		li = Image.create_from_data(li.get_width(), li.get_height(), false, Image.FORMAT_RGBA8, raw)
		if img == null: img = li
		else: img.blend_rect(li, Rect2i(Vector2i.ZERO, li.get_size()), Vector2i.ZERO)
	if _baked.size() > 24: _baked.clear()
	var tex := ImageTexture.create_from_image(img); _baked[id] = tex; return tex

static func scale() -> float:
	## How much farther from their shoulders people's hands stand than on the figure the hand positions in player.gd were first written for.
	return 1.15

static func shoulders(frame: int, look := {}) -> Array:
	## Where the two shoulders are in a picture of the sheet, in pixels from the feet: [main x, y, other x, y]. They sit closer together on the second build.
	return (d().shoulders_f if bf(look) == "f" else d().shoulders)[clampi(frame / COLS, 0, ROWS - 1)][frame % COLS]
static func fists(frame: int, look := {}) -> Array:
	## 1.29.0: and where the two fists are when the arms do nothing of their own: [main x, y, other x, y], the pixel in the middle of each.
	return (d().fists_f if bf(look) == "f" else d().fists)[clampi(frame / COLS, 0, ROWS - 1)][frame % COLS]

static func figure(look: Dictionary, worn := [0, 0, 0], arms := true) -> Node2D:
	## A person as a stack of sprites, coloured to a look: set .frame on each child (or call pose()).
	var root := Node2D.new(); root.material = material(in_boots(fix(look), worn))
	for path in layers(look, worn, arms):
		var s := Sprite2D.new(); s.texture = DB.t(path); s.hframes = 17; s.vframes = Looks.ROWS; s.offset = Vector2(0, -17); s.use_parent_material = true; root.add_child(s)
		if String(path).contains("hero_arm") and int(worn[0]) > 0: s.use_parent_material = false; s.material = material(arm_look(fix(look), worn))
	return root

static func pose(fig: Node2D, frame: int, flip := false) -> void:
	for s in fig.get_children():
		if s is Sprite2D: s.frame = clampi(frame, 0, COLS * ROWS - 1); s.flip_h = flip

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
	while kf.size() < 96: kf.append(Vector3.ZERO); kt.append(Vector3.ZERO)
	m.set_shader_parameter("key", kf); m.set_shader_parameter("to", kt); m.set_shader_parameter("n", mini(96, int(sws[2])))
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
		for j in 2:                                                      # 1.28.0: and the outline round it, where it is not one of the ramp's own colors
			var e0 := String(folk().edges[from][j]); var e1 := Color(String(folk().edges[to][j]))
			if not a.has(e0): var ec := Color(e0); kf.append(Vector3(ec.r, ec.g, ec.b)); kt.append(Vector3(e1.r, e1.g, e1.b))
		i += 1
	return [kf, kt, mini(96, kf.size())]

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
## 1.29.1: a strip has more rows than one: the same 32 angles as seen when the thing points toward us or away, and shows less of its length (art_src/art401_turned.py). A bow's
## are its five steps of the draw, lying flat, and the same five with the stave upright.
const LEVELS := [1.0, 0.80, 0.62, 0.46]
static func level(long: float) -> int:
	## The row that shows about so much of its length.
	var b := 0
	for i in LEVELS.size(): if absf(float(LEVELS[i]) - long) < absf(float(LEVELS[b]) - long): b = i
	return b
static func row_of(long: float, how := 0) -> int:
	## 2.0.0: the row for a thing at rest. how: 0 its flat is turned to us; 1 we look along the flat and see the edge (a sword held upright, from the front): the three rows after LEVELS, at 1, 0.8 and 0.62 of
	## its length; 2 it is carried by a level handle, edge down (an axe, a pick, a sickle, a hatchet): the last row, whose columns are the ways the handle may point across the ground.
	return LEVELS.size() + 3 if how == 2 else (LEVELS.size() + (0 if long > 0.9 else (1 if long > 0.71 else 2)) if how == 1 else level(long))
static func seen(ang: float, flat := 1.0) -> float: return lerpf(1.0, Vector2(cos(ang), sin(ang) * 0.5).length(), flat)      # how much of its length is seen of something that points this way across the ground. flat: 1 held level, 0 upright, as a blade is that comes down past you side on
static func wframe(ang: float) -> int:
	## Which of the 32 drawn angles of a held weapon is nearest to ang (radians, clockwise from pointing right).
	return posmod(int(round(ang / TAU * WEAPON_ANGLES)), WEAPON_ANGLES)

static func held(spr: Sprite2D, path: String) -> void:
	## Puts a held thing's strip of angles on a sprite: the grip is at the middle of each cell (see art_src/art92_people_gear.py).
	var tex := DB.t(path); spr.texture = tex; var strip: bool = tex.get_width() % WEAPON_ANGLES == 0 and tex.get_width() / WEAPON_ANGLES >= 20 and tex.get_height() % (tex.get_width() / WEAPON_ANGLES) == 0      # 1.12.0: a bow's has rows, one for each step of the draw
	var cell := tex.get_width() / WEAPON_ANGLES if strip else tex.get_height(); spr.hframes = WEAPON_ANGLES if strip else 1; spr.vframes = tex.get_height() / cell;  spr.centered = false; spr.offset = Vector2(-cell / 2, -cell / 2); spr.flip_v = false; spr.flip_h = false; spr.self_modulate = Color.WHITE

static func aim_held(hand: Node2D, spr: Sprite2D, ang: float, mirror := false, row := 0, fist := Vector2.INF) -> void:
	## Points a held thing: the hand keeps the angle (other code reads it), the picture shows the angle drawn nearest and is never turned.
	## 0.92.11: mirror shows it turned over along its own length (an axe's edge on the other side of the handle): the picture drawn at the
	## opposite angle, flipped top to bottom about the grip, is exactly that.
	## 2.0.1: fist: where the middle of the hand is, from the grip: the picture is moved by a pixel where that is what it takes for its handle to run through it.
	hand.rotation = ang; spr.rotation = -ang; spr.flip_v = mirror
	if spr.hframes > 1:
		spr.frame = clampi(row, 0, spr.vframes - 1) * WEAPON_ANGLES + wframe(-ang if mirror else ang)
		var cell := spr.texture.get_width() / WEAPON_ANGLES; spr.offset = Vector2(-cell / 2, -cell / 2) + (in_fist(spr.texture, spr.frame, mirror, fist) if fist.is_finite() else Vector2.ZERO)

static var _strips := {}         # the pictures of the strips measured so far
static var _nudge := {}          # and how far each is moved
static func in_fist(tex: Texture2D, frame: int, mirror: bool, fist: Vector2) -> Vector2:
	## 2.0.1: How far a picture is moved for the handle to run through the middle of the fist on it, in whole pixels. A handle is drawn through the corner between four pixels, a fist is
	## three pixels wide, and a slanting line goes in steps: between them, most things stood a pixel or two beside the hand ("It looks like my weapons arent even in my hands").
	if tex == null: return Vector2.ZERO
	var key := "%d:%d:%d:%d:%d" % [tex.get_instance_id(), frame, int(mirror), roundi(fist.x * 4.0), roundi(fist.y * 4.0)]
	if not _nudge.has(key): _nudge[key] = _measure_grip(tex, frame, mirror, fist)
	return _nudge[key][0]
static func held_way(frame: int, mirror: bool, rows: int) -> Vector2:
	## Which way the handle runs in a picture of a strip, as it is seen.
	var a := (frame % WEAPON_ANGLES) * TAU / WEAPON_ANGLES; if mirror: a = -a
	if rows != 10 and frame / WEAPON_ANGLES == LEVELS.size() + 3:             # carried by a level handle: a is the way it points across the ground (art401_turned.py, level)
		var s := sin(a); var tip := deg_to_rad((-38.0 if s > 0.0 else 12.0) * s * s); var d := Vector2(cos(a) * cos(tip), 0.5 * s * cos(tip) + sin(tip)); return d.normalized() if d.length() > 0.55 else Vector2(0, 1)
	return Vector2.from_angle(a)
static func _measure_grip(tex: Texture2D, frame: int, mirror: bool, fist: Vector2) -> Array:
	## [how far to move it, how far the handle is from the middle of the fist then].
	var id := tex.get_instance_id()
	if not _strips.has(id):
		var got := tex.get_image()
		if got != null and got.is_compressed(): got.decompress()
		_strips[id] = got
	var im: Image = _strips[id]
	if im == null or im.is_empty(): return [Vector2.ZERO, 0.0]
	var S := im.get_width() / WEAPON_ANGLES; var rows := im.get_height() / S; if rows == 10: return [Vector2.ZERO, 0.0]      # (a bow is held by the middle of its stave)
	var u := held_way(frame, mirror, rows); var n := u.orthogonal(); var at := fist.dot(u); var c := S / 2.0; var x0 := frame % WEAPON_ANGLES * S; var y0 := frame / WEAPON_ANGLES * S; var lo := {}; var hi := {}
	for y in S:
		for x in S:
			var q := Vector2(x + 0.5 - c, (S - 1 - y if mirror else y) + 0.5 - c); var far := q.dot(u) - at; var off := q.dot(n)
			if far < -3.0 or far > 5.5 or absf(off) > 4.0 or im.get_pixel(x0 + x, y0 + y).a < 0.5: continue
			var k := floori(far); lo[k] = minf(float(lo.get(k, 99.0)), off); hi[k] = maxf(float(hi.get(k, -99.0)), off)
	if lo.is_empty(): return [Vector2.ZERO, 0.0]
	var mid := 0.0
	for k in lo: mid += (float(lo[k]) + float(hi[k])) * 0.5 / lo.size()
	var best := Vector2.ZERO; var least := 1e9; var err := 0.0
	for sy in [-1, 0, 1]:
		for sx in [-1, 0, 1]:
			var s := Vector2(sx, sy); var e := absf(mid + s.dot(n) - fist.dot(n)); var w := e + 0.12 * absf(s.dot(u)) + 0.02 * s.length()
			if w < least: least = w; best = s; err = e
	return [best, err]
