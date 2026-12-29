class_name ShotLook
## 0.88.0: what an enemy's shot looks like. Every creature, enemy and boss that fires something fires a thing of its own: a goblin archer
## looses arrows, a cactus throws needles, a cobra spits venom, a squirrel throws acorns, an ice golem flings shards, a bat screams in rings.
## A look is a shape, a palette, a trail and an impact. The shapes are written here as plain geometry (circles, ellipses, polygons, thick
## lines, rings, arcs) laid out along the line of flight, and turned into pixel art at whatever angle is needed: each pixel of a small
## image asks which shape covers its centre, and the shape's edge gets a dark outline. Every image is made once and kept.
##
## Nothing here changes how a shot plays: its speed, damage, size and timing are the creature's (Creature._shoot). Only the picture is chosen here.

## Each look: "shape" (see _layers), "pal" (colors the shape uses: 0.92.0 named as palette ramp and step, "steel:4"), "line" (outline, or "" for none), "mode" ("dir": points along its flight;
## "spin": tumbles; "still": does not turn; "upright": points along its flight but never upside down), "spin" (turns a second), "frames"
## and "fps" (how it moves while it flies), "trail" and "hit" (Projectile draws them), "box" (image size), "shadow" (the shadow's scale).
const DANGER := Color(1.0, 0.34, 0.24, 0.92)
const LOOKS := {
	"arrow": {"shape": "arrow", "pal": ["wood:3", "steel:4", "cloth_white:3", "cloth_red:2"], "line": "wood_dark:0", "mode": "dir", "trail": "streak", "hit": "stick", "box": 20},
	"harpoon": {"shape": "harpoon", "pal": ["wood:2", "steel:5", "steel:1", "straw:3"], "line": "wood_dark:0", "mode": "dir", "trail": "rope", "hit": "stick", "box": 24},
	"needle": {"shape": "needle", "pal": ["straw:4", "wood:1", "fire:5"], "line": "grass_swamp:1", "mode": "dir", "trail": "streak", "hit": "stick", "box": 14},
	"barb": {"shape": "barb", "pal": ["wood_dark:1", "wood_dark:2", "leaf_gold:3"], "line": "hair_black:0", "mode": "dir", "trail": "streak", "hit": "stick", "box": 18},
	"stinger": {"shape": "barb", "pal": ["leather:1", "leather:2", "sandstone:3", "magic_green:3"], "line": "wood_dark:0", "mode": "dir", "trail": "drip", "hit": "stick", "box": 18},
	"fern": {"shape": "leaf", "pal": ["leaf:5", "leaf:3", "leaf:1", "leaf_dark:2"], "line": "leaf_dark:0", "mode": "dir", "trail": "", "hit": "flutter", "box": 16},
	"leaf": {"shape": "leaf", "pal": ["leaf_autumn:4", "leaf_autumn:3", "leaf_autumn:1", "bark:2"], "alts": [["leaf_red:3", "leaf_red:2", "leaf_red:0", "bark:2"], ["leaf_gold:3", "leaf_gold:2", "leaf_gold:0", "bark:2"]], "line": "wood_dark:0", "mode": "spin", "spin": 9.0, "trail": "", "hit": "flutter", "box": 16},
	"petal": {"shape": "petal", "pal": ["leaf_blossom:5", "leaf_blossom:3", "petal_white:4"], "line": "leaf_blossom:0", "mode": "spin", "spin": 11.0, "trail": "petals", "hit": "flutter", "box": 12},
	"venom": {"shape": "glob", "pal": ["leaf:5", "leaf:3", "magic_green:4"], "line": "leaf_dark:0", "mode": "dir", "frames": 4, "fps": 12.0, "trail": "drip", "hit": "splash", "box": 20},
	"goo": {"shape": "glob", "pal": ["leaf:3", "leaf:1", "magic_green:4"], "line": "leaf_dark:0", "mode": "dir", "frames": 4, "fps": 10.0, "trail": "drip", "hit": "splash", "box": 20},      # 1.13.2: the Slime King's own
	"slime": {"shape": "glob", "pal": ["crystal_blue:2", "magic_blue:1", "foam:1"], "line": "water:0", "mode": "dir", "frames": 4, "fps": 10.0, "trail": "drip", "hit": "splash", "box": 20},
	"magma": {"shape": "glob", "pal": ["lava:3", "fire:1", "fire:4", "ember:0"], "line": "ember:0", "mode": "dir", "frames": 4, "fps": 12.0, "trail": "ember", "hit": "flare", "box": 20},
	"ink": {"shape": "glob", "pal": ["cloth_navy:1", "shadow:0", "ground_crystal:6"], "line": "coal:0", "mode": "dir", "frames": 4, "fps": 12.0, "trail": "drip", "hit": "splash", "box": 20},
	"flame": {"shape": "flame", "pal": ["ember:3", "magic_gold:2", "fire:5"], "line": "fire:1", "mode": "dir", "frames": 4, "fps": 16.0, "trail": "ember", "hit": "flare", "box": 20},
	"candle": {"shape": "flame", "pal": ["light_warm:0", "magic_gold:3", "foam:2"], "line": "cloth_orange:1", "mode": "dir", "frames": 4, "fps": 14.0, "trail": "wax", "hit": "flare", "box": 20},
	"fireball": {"shape": "fireball", "pal": ["fire:3", "fire:4", "fire:5"], "line": "fire:1", "mode": "dir", "frames": 4, "fps": 16.0, "trail": "ember", "hit": "flare", "box": 28, "shadow": 0.42},
	"ice": {"shape": "shard", "pal": ["foam:1", "ice:4", "ice:2"], "line": "water:2", "mode": "dir", "trail": "frost", "hit": "shatter", "box": 18},
	"crystal": {"shape": "gem", "pal": ["crystal_pink:4", "crystal_pink:2", "crystal_pink:1"], "line": "crystal_pink:0", "mode": "spin", "spin": 12.0, "trail": "glitter", "hit": "shatter", "box": 14},
	"snowflake": {"shape": "snowflake", "pal": ["foam:2", "ice:4"], "line": "water:2", "mode": "spin", "spin": 4.0, "trail": "frost", "hit": "shatter", "box": 14},
	"spark": {"shape": "spark", "pal": ["foam:2", "magic_gold:2", "fire:5"], "line": "", "mode": "still", "frames": 4, "fps": 20.0, "trail": "crackle", "hit": "zap", "box": 16},
	"gust": {"shape": "gust", "pal": ["ui_paper:2", "sand:2"], "line": "", "mode": "still", "frames": 4, "fps": 14.0, "trail": "dust", "hit": "cloud", "box": 14},
	"jet": {"shape": "jet", "pal": ["crystal_blue:2", "magic_blue:1", "foam:1", "magic_blue:4"], "line": "water:1", "mode": "dir", "trail": "drip", "hit": "splash", "box": 20},
	"bubble": {"shape": "bubble", "pal": ["ice:4", "crystal_blue:2", "foam:2"], "line": "water:2", "mode": "still", "frames": 2, "fps": 6.0, "trail": "bubbles", "hit": "pop", "box": 12},
	"fish": {"shape": "fish", "pal": ["snow:3", "snow:7", "slate:3", "neutral:0"], "line": "slate:0", "mode": "spin", "spin": 10.0, "trail": "drip", "hit": "flop", "box": 16},
	"acorn": {"shape": "acorn", "pal": ["wood:3", "wood_light:3", "wood:1", "wood:2"], "line": "wood_dark:0", "mode": "spin", "spin": 11.0, "trail": "", "hit": "chips", "box": 14},
	"rock": {"shape": "rock", "pal": ["stone_warm:3", "stone_warm:4", "stone_warm:2", "stone_warm:1"], "line": "stone_warm:0", "mode": "spin", "spin": 8.0, "trail": "dust", "hit": "chips", "box": 14, "shadow": 0.38},
	"stone": {"shape": "rock", "pal": ["stone:3", "stone:4", "stone:2", "stone:1"], "line": "stone:0", "mode": "spin", "spin": 8.0, "trail": "dust", "hit": "chips", "box": 14, "shadow": 0.38},
	"iron": {"shape": "rock", "pal": ["iron:3", "iron:5", "iron:1", "rust:2"], "line": "iron:0", "mode": "spin", "spin": 10.0, "trail": "", "hit": "chips", "box": 14, "shadow": 0.38},
	"bone": {"shape": "bone", "pal": ["fur_cream:3", "bark_pale:3"], "line": "soil:2", "mode": "spin", "spin": 13.0, "trail": "", "hit": "chips", "box": 14},
	"web": {"shape": "web", "pal": ["petal_white:4", "silver:2"], "line": "obsidian:2", "mode": "spin", "spin": 3.0, "trail": "thread", "hit": "webs", "box": 14},
	"wisp": {"shape": "flame", "pal": ["ground_crystal:0", "petal_violet:1", "magic_violet:4"], "line": "petal_violet:2", "mode": "dir", "frames": 4, "fps": 12.0, "trail": "smoke", "hit": "fade", "box": 20},
	"spirit": {"shape": "flame", "pal": ["magic_teal:4", "foam:1", "foam:2"], "line": "leaf_teal:2", "mode": "dir", "frames": 4, "fps": 12.0, "trail": "smoke", "hit": "fade", "box": 20},
	"coin": {"shape": "coin", "pal": ["gold:3", "magic_gold:3", "brass:2"], "line": "brass:0", "mode": "still", "frames": 8, "fps": 16.0, "trail": "glitter", "hit": "coins", "box": 12},
	"glint": {"shape": "glint", "pal": ["petal_white:4", "petal_violet:4"], "line": "magic_pink:0", "mode": "still", "frames": 4, "fps": 14.0, "trail": "glitter", "hit": "glint", "box": 16},
	"beam": {"shape": "beam", "pal": ["foam:2", "magic_pink:3", "crystal_blue:3", "fire:4"], "line": "cloth_purple:1", "mode": "dir", "trail": "glitter", "hit": "glint", "box": 24},
	"spores": {"shape": "cloud", "pal": ["magic_green:4", "fire:5", "reed:3", "grass_meadow:4"], "line": "grass_swamp:3", "mode": "still", "frames": 4, "fps": 6.0, "trail": "spore", "hit": "cloud", "box": 14},
	"glowspores": {"shape": "cloud", "pal": ["fire:4", "fire:5", "cloth_yellow:2", "cloth_yellow:1"], "line": "grass_steppe:0", "mode": "still", "frames": 4, "fps": 6.0, "trail": "spore", "hit": "cloud", "box": 14},
	"moldspores": {"shape": "cloud", "pal": ["petal_violet:4", "petal_white:2", "petal_violet:3", "ground_crystal:2"], "line": "obsidian:1", "mode": "still", "frames": 4, "fps": 6.0, "trail": "spore", "hit": "cloud", "box": 14},
	"dust": {"shape": "cloud", "pal": ["petal_yellow:4", "foam:2", "sand:4", "fire:4"], "line": "mud:3", "mode": "still", "frames": 4, "fps": 6.0, "trail": "glitter", "hit": "cloud", "box": 14},
	"sonic": {"shape": "sonic", "pal": ["petal_white:3", "magic_violet:3"], "line": "", "mode": "dir", "frames": 3, "fps": 12.0, "trail": "", "hit": "ring", "box": 20},
	"crow": {"shape": "crow", "pal": ["coal:1", "ink:3", "leaf_gold:2", "cloth_white:2", "obsidian:4"], "line": "coal:0", "mode": "upright", "frames": 4, "fps": 14.0, "trail": "feather", "hit": "flutter", "box": 16},
	"feather": {"shape": "feather", "pal": ["slate:4", "slate:2", "fur_cream:4"], "line": "ink:0", "mode": "dir", "trail": "feather", "hit": "flutter", "box": 22},      # 1.28.0: the Black Wing's (they had no look, and flew as violet flames)
	"flask": {"shape": "flask", "pal": ["foam:0", "leaf:5", "wood:3", "foam:2"], "line": "leaf_dark:0", "mode": "spin", "spin": 10.0, "trail": "", "hit": "glass", "box": 14},
}

## Who fires what. Every creature, enemy and boss that can fire a shot is here by name; a few fire two kinds (by the move: a boss's waves
## are water, its plain shots are bubbles). Anything not named falls back to its element (ELEMENT), so no shot is ever a plain ball.
const SPECIES := {
	# creatures
	"honey_beetle": "barb", "capling": "spores", "thorn_spider": "web", "fern_raptor": "fern", "dune_scorpion": "stinger", "prickle_walker": "needle",
	"sun_cobra": "venom", "frost_lynx": "ice", "ice_golem": "ice", "rime_wisp": "snowflake", "reed_heron": "jet", "lantern_jelly": "spark",
	"bloom_shambler": "petal", "cinder_imp": "flame", "magma_slime": "magma", "ember_salamander": "flame", "soot_bat": "sonic", "ember_drake": "fireball",
	"prism_moth": "glint", "crystal_golem": "crystal", "glimmer_wisp": "glint", "gem_serpent": "crystal", "tide_crab": "bubble", "reef_jelly": "bubble",
	"sea_serpent": "jet", "harbor_pelican": "fish", "acorn_squirrel": "acorn", "scarecrow": "crow", "glow_capling": "glowspores", "spore_slime": "spores",
	"puff_moth": "dust", "rot_toad": "spores", "stalker_spider": "web", "elder_morel": "spores", "dust_devil": "gust", "bone_beetle": "bone",
	"rib_stalker": "bone", "ore_crawler": "rock", "blind_newt": "jet", "gloom_slime": "crystal", "tomb_scarab": "coin", "candle_wisp": "candle",
	"gargoyle": "stone", "archive_serpent": "ink",
	# enemies
	"foe_snarer": "arrow", "foe_howler": "arrow", "foe_harpooner": "harpoon", "foe_bogwitch": "flask", "foe_cultist": "flame", "foe_pyre_priest": "fireball",
	"foe_cutter": "crystal", "foe_baron": "crystal", "foe_crowcaller": "crow", "foe_goblin_shaman": "wisp", "foe_ossuary": "bone", "foe_hornet": "barb",
	"foe_dunestalker": "venom", "foe_chillwraith": "snowflake", "foe_prismeye": "beam", "foe_moldcrawler": "moldspores", "foe_gravewisp": "wisp",
	# bosses
	"boss_king_slime": "goo", "boss_hollow_stag": "spirit", "boss_autumn": "leaf", "boss_coast": "bubble", "boss_swamp": "jet", "boss_fungal": "spores",
	"boss_steppe": "spark", "boss_desert": "rock", "boss_barrens": "bone", "boss_volcanic": "fireball", "boss_crystal": "crystal", "boss_tundra": "ice",
	"boss_broodmother": "web", "boss_iron_warden": "iron", "boss_wyrm": "fireball", "boss_lich_owl": "ice", "boss_final": "wisp",
}
## A move that fires something else than the creature's usual shot: [species, move] -> look.
const BY_MOVE := {"boss_coast|spit": "jet", "boss_coast|tide": "jet", "boss_crystal|prism": "beam"}
const ELEMENT := {"nature": "fern", "earth": "rock", "fire": "flame", "frost": "ice", "water": "bubble", "storm": "spark", "crystal": "crystal", "shadow": "wisp"}
## The moves that fire shots (Creature._shoot): a plain shot, a fan, a ring, a spiral, and the lines laid on the ground that go off as a stream of shots.
const SHOOTS := ["spit", "volley", "burst", "nova", "spin", "leafstorm", "lines", "cross", "stampede", "tide", "burrow", "prism"]

static var cache := {}

static func of(sp_id: String, move := "") -> String:
	## The look of a shot this kind of creature fires with this move.
	if BY_MOVE.has(sp_id + "|" + move): return String(BY_MOVE[sp_id + "|" + move])
	if SPECIES.has(sp_id): return String(SPECIES[sp_id])
	var el := String(DB.species.get(sp_id, {}).get("element", "shadow")); return String(ELEMENT.get(el, "wisp"))

static func shooters() -> Array:
	## Every species that can fire a shot, by what the game would have it do: [id, [moves that shoot]]. The test uses this to check each has its own look.
	var out := []
	for id in DB.species:
		var s: Dictionary = DB.species[id]; var mv := []
		if String(s.attack) in ["spit", "volley"]: mv.append("spit")       # its plain blow (Creature.plain)
		var ab: Array = DB.FOE_ABILITY.get(id, DB.ABILITY.get(String(s.attack), []))
		mv.append_array(ab if DB.FOE_ABILITY.has(id) or int(s.tier) >= 3 else ab.slice(0, 1))
		if bool(s.get("boss", false)): mv.append_array(DB.BOSS_MOVES.get(id, [String(s.attack), "slam", "rain", String(s.attack), "summon"])); mv.append(String(DB.BOSS_PLAIN.get(id, "")))
		var sh := mv.filter(func(m): return String(m) in SHOOTS)
		if not sh.is_empty(): out.append([id, sh])
	return out

static func col(h: String) -> Color:
	## 0.92.0: a colour named by its palette ramp and step ("steel:4"), so every shot is painted in the master palette; a plain hex still works.
	if ":" in h: var q := h.split(":"); return FxDraw.c(q[0], int(q[1]))
	return Color(h)

static func pal(look: String, alt := 0) -> Array:
	var L: Dictionary = LOOKS.get(look, LOOKS.wisp); var p: Array = L.pal
	if alt > 0 and L.has("alts"): p = L.alts[(alt - 1) % L.alts.size()]
	return p.map(func(h): return col(String(h)))

static func line_col(look: String) -> Color:
	## The look's outline colour (its own darkest step); a look drawn without one (a spark, a gust) gives its darkest fill colour.
	var L: Dictionary = LOOKS.get(look, LOOKS.wisp)
	if String(L.get("line", "")) != "": return col(String(L.line))
	var p: Array = pal(look); return FxDraw.dark_of(p[p.size() - 1], 1)

static func frames(look: String) -> int: return int(LOOKS.get(look, {}).get("frames", 1))

static var made_at := -1       # the frame the last pictures were made in, and how many were made in it
static var made_n := 0
const MAKE_PER_FRAME := 4       # a burst of new angles all at once would stall a frame: past this many, the nearest angle already made stands in until the next frame

static func body(look: String, ang: float, frame: int, alt := 0, exact := false) -> ImageTexture:
	## The look's picture at this angle and frame, as pixel art. Made once and kept.
	var L: Dictionary = LOOKS.get(look, LOOKS.wisp); var mode := String(L.get("mode", "dir"))
	var steps := 32 if mode != "still" else 1
	var ai := posmod(int(round(ang / TAU * steps)), steps) if mode != "still" else 0
	frame = posmod(frame, int(L.get("frames", 1)))
	var key := "%s|%d|%d|%d" % [look, ai, frame, alt]
	if cache.has(key): return cache[key]
	var now := Engine.get_process_frames()
	if now != made_at: made_at = now; made_n = 0
	if made_n >= MAKE_PER_FRAME and steps > 1 and not exact:
		for k in range(1, steps / 2 + 1):
			for sg in [1, -1]:
				var near := "%s|%d|%d|%d" % [look, posmod(ai + k * sg, steps), frame, alt]
				if cache.has(near): return cache[near]
	made_n += 1
	var a := ai * TAU / steps; var d := Vector2(cos(a), sin(a)); var n := Vector2(-d.y, d.x)
	if mode == "upright" and d.x < -0.01: n = -n                      # a bird flying left is the same bird flying right, turned round, not upside down
	var layers := _layers(String(L.shape), pal(look, alt), frame)
	var S := int(L.get("box", 16)) | 1; var img := Image.create(S, S, false, Image.FORMAT_RGBA8); var fill := PackedByteArray(); fill.resize(S * S)
	for y in S:
		for x in S:
			var p := Vector2(x + 0.5 - S * 0.5, y + 0.5 - S * 0.5); var q := Vector2(p.dot(d), p.dot(n))
			for ly in layers:
				if _in(ly, q): img.set_pixel(x, y, ly[ly.size() - 1]); fill[y * S + x] = 1; break
	if String(L.get("line", "")) != "":
		var oc := col(String(L.line))
		for y in S:
			for x in S:
				if fill[y * S + x] == 1: continue
				if (x > 0 and fill[y * S + x - 1] == 1) or (x < S - 1 and fill[y * S + x + 1] == 1) or (y > 0 and fill[(y - 1) * S + x] == 1) or (y < S - 1 and fill[(y + 1) * S + x] == 1): img.set_pixel(x, y, oc)
	FxDraw.unchecker(img)                                             # 0.92.0: no checkerboard where two tones meet on a slant
	var big := Image.create(S + 2, S + 2, false, Image.FORMAT_RGBA8); big.blit_rect(img, Rect2i(0, 0, S, S), Vector2i(1, 1)); FxDraw.outline_img(big, DANGER); img = big      # 1.22.0: and a red edge outside its dark one: whatever flies with that edge is meant for you
	var tex := ImageTexture.create_from_image(img); cache[key] = tex; return tex      # an odd size, so the middle of the shot is the middle of a pixel and a line along it is one pixel wide

static func _in(ly: Array, q: Vector2) -> bool:
	match String(ly[0]):
		"c": return q.distance_squared_to(Vector2(ly[1], ly[2])) <= float(ly[3]) * float(ly[3])
		"e": var dx := (q.x - float(ly[1])) / float(ly[3]); var dy := (q.y - float(ly[2])) / float(ly[4]); return dx * dx + dy * dy <= 1.0
		"p": return Geometry2D.is_point_in_polygon(q, ly[1])
		"l":
			var a := Vector2(ly[1], ly[2]); var b := Vector2(ly[3], ly[4]); var ab := b - a
			var k := clampf((q - a).dot(ab) / maxf(ab.length_squared(), 0.0001), 0.0, 1.0); return q.distance_to(a + ab * k) <= float(ly[5])
		"r": var r := q.distance_to(Vector2(ly[1], ly[2])); return r >= float(ly[3]) and r <= float(ly[4])
		"er":                                                         # the rim of an ellipse, this thick: its near half (1), its far half (-1)
			var ex := (q.x - float(ly[1])) / float(ly[3]); var ey := (q.y - float(ly[2])) / float(ly[4]); var dd := sqrt(ex * ex + ey * ey)
			return dd <= 1.0 and dd >= 1.0 - float(ly[5]) / minf(float(ly[3]), float(ly[4])) and (q.y - float(ly[2])) * float(ly[6]) >= 0.0
		"a":
			var v := q - Vector2(ly[1], ly[2]); var r2 := v.length()
			if r2 < float(ly[3]) or r2 > float(ly[4]): return false
			var an := fposmod(v.angle() - float(ly[5]), TAU); return an <= fposmod(float(ly[6]) - float(ly[5]), TAU)
	return false

static func _P(pts: Array) -> PackedVector2Array:
	var out := PackedVector2Array()
	for i in range(0, pts.size(), 2): out.append(Vector2(pts[i], pts[i + 1]))
	return out

static func _layers(shape: String, c: Array, f: int) -> Array:
	## The shape, front to back: the first layer that covers a pixel colors it. +x is the way it flies, +y its right-hand side (below, flying right).
	match shape:
		"arrow":                                                      # a barbed iron head, a wooden shaft, two feathers at the tail
			return [["p", _P([7.5, 0, 3.5, -2.2, 4.4, 0, 3.5, 2.2]), c[1]], ["p", _P([-4.2, -0.4, -6.8, -2.8, -8.8, -2.8, -7.2, -0.4]), c[2]], ["p", _P([-4.2, 0.4, -6.8, 2.8, -8.8, 2.8, -7.2, 0.4]), c[3]],
				["l", -7.5, 0, 4.5, 0, 0.62, c[0]]]
		"harpoon":                                                    # a broad barbed head on a short spear, and a lashing behind it (its rope trails after it)
			return [["l", 6.6, -0.6, 9.2, -0.1, 0.32, Color.WHITE], ["p", _P([10.5, 0, 5.2, -3.3, 6.4, -0.8, 6.4, 0.8, 5.2, 3.3]), c[1]], ["l", 3.6, 0, 5.8, 0, 1.15, c[2]], ["l", -8.0, 0, 5.0, 0, 0.8, c[0]]]
		"needle":                                                     # a long cactus spine: brown at its root, pale along its length, sharp and bright at its point
			return [["p", _P([6.4, 0, 3.0, -0.6, 3.0, 0.6]), c[2]], ["p", _P([-2.4, -0.95, -4.8, -1.05, -4.8, 1.05, -2.4, 0.95]), c[1]], ["p", _P([3.2, -0.62, -2.4, -0.95, -2.4, 0.95, 3.2, 0.62]), c[0]]]
		"barb":                                                       # a stinger: a slender glossy spike, widest near its root; a scorpion's carries a bead of venom on its point
			var out := [["l", -2.0, -0.6, 5.0, -0.25, 0.5, c[2]], ["c", -2.6, 0.4, 0.75, c[1]], ["p", _P([7.8, 0, -1.0, -1.35, -3.4, -0.95, -4.0, 0, -3.4, 0.95, -1.0, 1.35]), c[0]]]
			if c.size() > 3: out.push_front(["c", 8.0, 0, 1.0, c[3]])
			return out
		"leaf":                                                       # a pointed leaf: a darker underside, a midrib and a stem
			return [["l", -4.2, 0.0, 4.4, 0.0, 0.42, c[2]], ["l", -7.0, 0.0, -4.4, 0.0, 0.42, c[3]], ["p", _P([5.4, 0, 3.4, 2.4, 0, 3.0, -3.4, 2.2, -5.0, 0]), c[1]], ["p", _P([5.4, 0, 3.4, -2.4, 0, -3.1, -3.4, -2.2, -5.0, 0]), c[0]]]
		"feather":                                                    # a long flight feather, its quill ahead, the vane split here and there
			return [["l", 8.8, 0, 3.0, 0, 0.55, c[2]], ["l", 3.0, 0, -6.4, 0, 0.42, c[2]], ["p", _P([4.0, 0, 1.8, -2.4, -2.6, -3.0, -3.6, -1.7, -5.0, -2.9, -8.6, -1.2, -9.4, 0]), c[0]], ["p", _P([4.0, 0, 1.8, 2.2, -4.4, 2.8, -5.4, 1.5, -6.8, 2.3, -9.4, 0]), c[1]]]
		"petal":
			return [["c", -2.0, 0, 0.8, c[2]], ["e", 0, 1.0, 3.0, 1.2, c[1]], ["e", 0, 0, 3.4, 2.1, c[0]]]
		"glob":                                                       # a wobbling glob, squashed and stretched in turn, with drops flying loose behind it
			var rx: float = [3.8, 3.3, 2.9, 3.3][f]; var ry: float = [2.8, 3.2, 3.6, 3.2][f]; var tail := -5.6 - (0.4 if f % 2 == 0 else 0.0)
			var out := [["c", 1.7, -1.3, 0.95, c[2]], ["e", 0.4, 1.1, rx * 0.85, ry * 0.55, c[1]], ["e", 0.6, 0, rx, ry, c[0]], ["c", tail, 0.3 * (f - 1.5), 1.1, c[0]], ["c", tail - 2.6, -0.25 * (f - 1.5), 0.6, c[0]]]
			if c.size() > 3: out.push_front(["c", -0.8, -0.6, 0.7, c[3]]); out.push_front(["c", 1.6, 1.4, 0.6, c[3]])      # magma: a crust forming on it
			return out
		"flame", "fireball":                                          # a head of fire, a white-hot heart and three tongues of flame behind it that lick and flicker
			var big := 1.3 if shape == "fireball" else 1.0
			var j: Array = [[0.0, 0.0, 0.0, 0.0], [0.5, -1.0, 0.8, -0.6], [-0.3, 0.6, -0.8, 0.8], [0.4, -0.4, 0.5, -1.1]][f]
			var a := float(j[0]); var tail := PackedVector2Array()
			for i in range(0, 18, 2): tail.append(Vector2([1.5, -1.5, -6.6 + float(j[1]), -3.8, -9.0 + float(j[2]), -3.8, -6.4 + float(j[3]), -1.5, 1.5][i / 2], [-3.0, -3.1 + a, -2.4 + a, -0.9, 0.3 * a, 0.9, 2.5 - a, 3.0, 3.0][i / 2]) * big)
			var lick := _P([1.2 * big, -1.5 * big, (-4.2 + float(j[2]) * 0.5) * big, (0.4 * a) * big, 1.2 * big, 1.5 * big])
			return [["c", 2.6 * big, -0.3, 0.95 * big, c[2]], ["c", 2.0 * big, 0, 1.9 * big, c[1]], ["p", lick, c[1]], ["c", 1.5 * big, 0, 3.0 * big, c[0]], ["p", tail, c[0]]]
		"shard":                                                      # a long splinter of ice, sharp in front and snapped off behind, lit along its upper face
			return [["l", 0.0, -1.3, 6.0, -0.3, 0.3, Color.WHITE], ["p", _P([7.6, 0, 1.5, -2.4, -5.6, -1.0, -4.4, 0.2]), c[0]], ["p", _P([7.6, 0, -4.4, 0.2, -5.6, 1.4, 1.5, 2.2]), c[2]],
				["p", _P([7.6, 0, 1.5, -2.4, -5.6, -1.0, -4.4, 0.2, -5.6, 1.4, 1.5, 2.2]), c[1]]]
		"gem":                                                        # a cut crystal, turning: a bright table, a lit upper face and a dark lower one
			return [["p", _P([2.0, -2.7, -2.0, -2.7, -1.2, -0.9, 1.2, -0.9]), c[0]], ["p", _P([5.6, 0, 2.0, -2.7, -2.0, -2.7, -5.6, 0]), c[1]], ["p", _P([5.6, 0, 2.0, 2.7, -2.0, 2.7, -5.6, 0]), c[2]]]
		"snowflake":
			var out := [["c", 0, 0, 1.0, c[0]]]
			for i in 6:
				var dv := Vector2.RIGHT.rotated(i * TAU / 6.0); var e := dv * 5.0; var m := dv * 3.1
				out.append(["l", 0, 0, e.x, e.y, 0.5, c[0]])
				for s in [-1.0, 1.0]: var tip := m + dv.rotated(s * 0.9) * 1.6; out.append(["l", m.x, m.y, tip.x, tip.y, 0.45, c[1]])
			return out
		"spark":                                                      # a white-hot point in a yellow glow, and forks of lightning that jump about it
			var out := [["c", 0, 0, 1.2, c[0]], ["c", 0, 0, 2.2, c[1]]]
			var seeds: Array = [[0.3, 1.9, 3.5, 5.0], [1.0, 2.6, 4.1, 5.6], [0.6, 2.3, 3.8, 5.3], [1.4, 2.9, 4.6, 6.0]][f]
			for k in 4:
				var a0 := float(seeds[k]); var p1 := Vector2.RIGHT.rotated(a0) * 3.4 + Vector2.RIGHT.rotated(a0 + 1.57) * (0.9 if (k + f) % 2 == 0 else -0.9); var p2 := Vector2.RIGHT.rotated(a0) * 6.0
				out.append(["l", 1.2 * cos(a0), 1.2 * sin(a0), p1.x, p1.y, 0.48, c[2]]); out.append(["l", p1.x, p1.y, p2.x, p2.y, 0.48, c[2]])
			return out                                                    # 0.92.0: its glow is its light (Projectile.GLOW), not a see-through disc
		"gust":                                                       # a little whirlwind: loops of wind and dust, wide at the top and narrowing down, swaying as they turn
			var out := []
			for k in 4:
				var y := -4.0 + k * 2.6; var rx := 5.2 - k * 1.25; var sx := sin(f * PI / 2.0 + k * 1.3) * 0.7
				out.append(["er", sx, y, rx, 1.4, 0.8, 1.0, c[0]]); out.append(["er", sx, y, rx, 1.4, 0.8, -1.0, c[1]])
			return out
		"jet":                                                        # a bead of water drawn out into a tail behind it
			return [["c", 3.0, -1.0, 0.9, c[2]], ["l", -5.0, -0.5, 1.0, -1.3, 0.35, c[3]], ["e", 1.6, 1.2, 2.0, 1.1, c[1]], ["c", 2.0, 0, 2.6, c[0]], ["p", _P([2.0, -2.6, -7.2, -0.5, -7.8, 0, -7.2, 0.5, 2.0, 2.6]), c[0]]]
		"bubble":
			var r := 3.6 if f == 0 else 3.3
			return [["c", -1.2, -1.3, 0.75, c[2]], ["r", 0, 0, r - 1.0, r, c[1]], ["c", 0, 0, r - 1.0, c[0]]]      # 0.92.0: a pale body, a blue rim and a glint (it was see-through)
		"fish":                                                       # a silver fish, tumbling end over end
			return [["c", 3.2, -0.5, 0.55, c[3]], ["e", 0.4, 1.05, 2.8, 0.8, c[1]], ["e", 0.4, -1.2, 2.8, 0.8, c[2]], ["p", _P([5.0, 0, 3.5, -1.6, 0.5, -2.2, -2.5, -1.4, -3.2, 0, -2.5, 1.4, 0.5, 2.0, 3.5, 1.5]), c[0]],
				["p", _P([1.2, -2.0, -0.8, -3.1, -1.8, -1.7]), c[2]], ["p", _P([-2.6, 0, -5.9, -2.8, -5.0, -0.4, -4.4, 0, -5.0, 0.4, -5.9, 2.8]), c[2]]]
		"acorn":                                                      # a nut under a scaly cap, with its stalk
			return [["l", -1.6, -2.6, -1.6, 2.6, 0.3, c[3]], ["e", -1.5, 0, 1.6, 2.9, c[2]], ["l", -3.0, 0, -4.4, -0.7, 0.5, c[2]], ["c", 1.8, -0.9, 0.8, c[1]], ["c", 3.8, 0, 0.55, c[3]], ["e", 0.9, 0, 3.0, 2.3, c[0]]]
		"rock":                                                       # a rough, many-sided lump of stone, light on one side and dark on the other, with a crack
			return [["l", -0.6, -0.2, 1.6, 1.4, 0.38, c[3]], ["p", _P([2.6, -3.4, -0.8, -3.8, -3.6, -2.2, -2.2, -0.6, 1.2, -1.0]), c[1]], ["p", _P([4.0, -0.6, 2.2, 3.2, -1.6, 3.6, -0.6, 1.0, 1.6, 0.2]), c[2]],
				["p", _P([4.0, -0.6, 2.6, -3.4, -0.8, -3.8, -3.6, -2.2, -4.0, 1.0, -1.6, 3.6, 2.2, 3.2]), c[0]]]
		"bone":
			return [["l", -3.0, 0.7, 3.0, 0.7, 0.35, c[1]], ["l", -3.2, 0, 3.2, 0, 0.95, c[0]], ["c", -3.8, -1.0, 1.25, c[0]], ["c", -3.8, 1.0, 1.25, c[0]], ["c", 3.8, -1.0, 1.25, c[0]], ["c", 3.8, 1.0, 1.25, c[0]]]
		"web":                                                        # a wad of sticky silk with loose strands standing out of it
			var out := [["c", 0.7, 0.6, 1.0, c[1]], ["e", 0, 0, 2.5, 2.1, c[0]]]
			var ang := [0.3, 1.5, 2.4, 3.5, 4.6, 5.6]; var ln := [5.0, 3.8, 4.8, 4.2, 5.2, 3.6]
			for i in 6: var e := Vector2.RIGHT.rotated(ang[i]) * float(ln[i]); out.append(["l", 0, 0, e.x, e.y, 0.38, c[0]])
			return out
		"coin":                                                       # a gold coin turning over and over: its face narrows to an edge and widens again
			var rx := maxf(0.7, 3.0 * absf(cos(f * PI / 8.0)))
			if rx < 1.6: return [["e", 0, 0, rx, 3.0, c[0]]]          # 0.92.0: seen edge-on it is one bright sliver, no face to light
			return [["e", -0.5 * rx / 3.0, -1.0, maxf(0.5, rx * 0.35), 0.9, c[1]], ["e", 0, 0, maxf(0.4, rx - 0.9), 2.1, c[0]], ["e", 0, 0, rx, 3.0, c[2]]]
		"glint":                                                      # a four-pointed glint of light that swells and shrinks, with a smaller cross between its points
			var g: float = [6.0, 5.0, 4.0, 5.0][f]; var h := g * 0.45
			return [["c", 0, 0, 1.2, c[0]], ["p", _P([0, -g, 0.7, -0.7, g, 0, 0.7, 0.7, 0, g, -0.7, 0.7, -g, 0, -0.7, -0.7]), c[0]], ["p", _P([h, -h, 0.5, 0, h, h, 0, 0.5, -h, h, -0.5, 0, -h, -h, 0, -0.5]), c[1]]]
		"beam":                                                       # a bolt of light, bright at its head and thinning behind, with a rainbow fringe
			return [["c", 6.0, 0, 1.7, c[0]], ["p", _P([7.0, 0, 5.0, -0.9, -10.0, -0.3, -10.0, 0.3, 5.0, 0.9]), c[0]], ["l", -8.0, -0.6, 5.0, -1.5, 0.42, c[2]], ["l", -8.0, 0.6, 5.0, 1.5, 0.42, c[3]],
				["p", _P([7.6, 0, 5.0, -2.0, -10.0, -0.7, -10.0, 0.7, 5.0, 2.0]), c[1]]]
		"cloud":                                                      # a small cloud of spores: puffs of different sizes, billowing, lit on top
			var b: Array = [[0.0, 0.3, 0.2], [0.3, 0.0, 0.4], [0.4, 0.3, 0.0], [0.1, 0.5, 0.2]][f]
			return [["c", 1.3, -1.6, 0.85, c[1]], ["c", -1.6, -0.4, 0.7, c[1]], ["c", 0.0, -3.0, 0.6, c[1]], ["e", 0.2, 2.2, 3.0, 0.8, c[2]],
				["c", 1.7, -0.6, 2.0 + float(b[0]), c[0]], ["c", -1.7, 0.5, 1.9 + float(b[1]), c[0]], ["c", 0.0, -2.1, 1.5 + float(b[2]), c[0]], ["c", 0.3, 1.5, 1.6, c[0]]]
		"sonic":                                                      # rings of sound going out ahead of it, the newest brightest
			var out := []
			for i in 3:
				var r0 := 2.0 + i * 2.6 + f * 0.85; var span := 0.95 - i * 0.12
				out.append(["a", -5.0, 0, r0, r0 + 1.2, -span, span, c[0] if i == (2 - f) else c[1]])
			return out
		"crow":                                                       # a crow in flight, beating its wings
			var wing: Array = [_P([1.2, -0.6, -0.6, -5.8, -2.6, -5.4, -2.0, -0.6]), _P([1.2, -0.6, -2.6, -3.6, -4.6, -3.0, -1.6, 0.0]), _P([1.2, 0.2, -0.8, 4.6, -2.8, 4.2, -1.8, 0.4]), _P([1.2, -0.6, -2.6, -3.6, -4.6, -3.0, -1.6, 0.0])][f]
			var edge: Array = [[-0.6, -5.4, 0.8, -1.0], [-2.6, -3.3, 0.4, -0.9], [-0.8, 4.2, 0.6, 0.6], [-2.6, -3.3, 0.4, -0.9]][f]
			return [["c", 3.3, -0.9, 0.42, c[3]], ["p", _P([5.9, -0.3, 4.0, -1.1, 4.0, 0.3]), c[2]], ["l", edge[0], edge[1], edge[2], edge[3], 0.36, c[4]], ["p", wing, c[1]], ["c", 2.8, -0.5, 1.5, c[0]], ["e", 0, 0.2, 2.8, 1.5, c[0]], ["p", _P([-2.0, 0, -5.6, -1.6, -5.6, 1.4]), c[0]]]
		"flask":                                                      # a stoppered bottle of something green, end over end
			return [["c", 1.7, -1.3, 0.6, c[3]], ["e", 1.0, 0.9, 2.3, 1.5, c[1]], ["c", 1.0, 0, 2.7, c[0]], ["l", -1.6, 0, -3.0, 0, 0.95, c[0]], ["l", -3.3, 0, -4.4, 0, 1.05, c[2]]]
	return [["c", 0, 0, 3.0, Color.WHITE]]
