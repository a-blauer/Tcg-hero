class_name FoeVoice
extends RefCounted
## 1.23.0: what a fight sounds like from the other side. One bright tick used to stand for every blow of every enemy; now each has a voice of its own people,
## a sound for what it strikes with, and one for the blow going through the air. Three moments, the same three the eye is given (1.22.0):
##   it draws back   a grunt of effort, now and then. A spell is heard gathering, by its element.
##   the flash       what it strikes with is made ready ("ready_..."), CUE seconds before the blow lands, whatever the enemy. Only if it is coming for you.
##   it strikes      the blow itself ("foe_..."), at its loudest as it lands.
## The sounds are painted by art_src/sfx90/sounds_foes.py; how loud each is, is in data/audio_mix.json. Every game plays these for itself, from the enemy it
## shows (Telegraphs calls tick), so nothing of it is sent to the others.
## A new enemy needs a line in WHO (checked); a wild creature goes by its body plan.
##   what it strikes with, whose voice, how high (1 as recorded, less is bigger)
const WHO := {
	"foe_poacher": ["club", "v_goblin", 1.0], "foe_snarer": ["bow", "v_goblin", 1.13], "foe_poacher_captain": ["blade", "v_goblin", 0.82],
	"foe_mauler": ["tusk", "cry_growl", 0.84], "foe_hornet": ["sting", "v_bug", 1.15],
	"foe_goblin": ["blade", "v_satyr", 1.0], "foe_goblin_spear": ["spear", "v_satyr", 1.1], "foe_goblin_shaman": ["staff", "v_satyr", 0.86],
	"foe_lurker": ["fang", "v_bug", 0.78], "foe_stump": ["wood", "v_shroom", 0.8],
	"foe_raider": ["blade", "v_jackal", 1.0], "foe_hexer": ["staff", "v_jackal", 1.12], "foe_warlord": ["blade", "v_jackal", 0.8],
	"foe_dunestalker": ["fang", "cry_hiss", 0.88], "foe_scarab": ["snap", "v_bug", 1.25],
	"foe_troll": ["club", "v_troll", 1.0], "foe_rimestalker": ["spear", "v_walrus", 1.0], "foe_troll_chief": ["blade", "v_troll", 0.86],
	"foe_yeti": ["stone", "v_troll", 0.78], "foe_chillwraith": ["ghost", "v_ghost", 1.12],
	"foe_lizard": ["spear", "v_lizard", 1.0], "foe_bogwitch": ["staff", "v_toad", 1.12], "foe_mire_seer": ["staff", "v_lizard", 0.84],
	"foe_gulper": ["gulp", "cry_bloop", 0.74], "foe_leech": ["fang", "cry_bloop", 1.15],
	"foe_cultist": ["blade", "v_imp", 1.0], "foe_cinder": ["club", "v_bull", 1.0], "foe_pyre_priest": ["staff", "v_imp", 0.82],
	"foe_magmahound": ["fang", "cry_growl", 1.08], "foe_slaggolem": ["stone", "cry_rumble", 1.0],
	"foe_ghoul": ["claw", "v_ghoul", 1.0], "foe_cutter": ["spear", "v_dwarf", 1.0], "foe_baron": ["blade", "v_dwarf", 0.85],
	"foe_shardstalker": ["snap", "v_bug", 0.7], "foe_prismeye": ["ghost", "v_ghost", 1.35],
	"foe_deckhand": ["blade", "v_fin", 1.0], "foe_harpooner": ["spear", "v_fin", 1.1], "foe_reef_captain": ["blade", "v_fin", 0.78],
	"foe_snapper": ["snap", "cry_hiss", 1.15], "foe_brineeel": ["fang", "cry_hiss", 1.0],
	"foe_scarecrow": ["blade", "v_straw", 1.0], "foe_crowcaller": ["staff", "v_crow", 0.9], "foe_harvest_king": ["blade", "v_straw", 0.76],
	"foe_gourd": ["wood", "v_imp", 0.66], "foe_murdercrow": ["beak", "v_crow", 1.14],
	"foe_rotter": ["club", "v_shroom", 1.0], "foe_sporepriest": ["staff", "v_shroom", 1.14], "foe_mold_mother": ["staff", "v_shroom", 0.84],
	"foe_sporehulk": ["wood", "v_shroom", 0.64], "foe_moldcrawler": ["snap", "v_bug", 1.0],
	"foe_marauder": ["blade", "v_centaur", 1.0], "foe_howler": ["bow", "v_centaur", 1.1], "foe_khan": ["blade", "v_centaur", 0.82],
	"foe_dusthyena": ["fang", "v_jackal", 0.88], "foe_vulture": ["beak", "v_crow", 0.76],
	"foe_bonepicker": ["club", "v_bones", 1.0], "foe_gravewarden": ["spear", "v_bones", 0.84], "foe_ossuary": ["blade", "v_bones", 0.72],
	"foe_bonehound": ["fang", "cry_growl", 1.22], "foe_gravewisp": ["ghost", "v_ghost", 0.9],
	"boss_king_slime": ["gulp", "cry_bloop", 0.6], "boss_hollow_stag": ["tusk", "v_ghost", 0.8], "boss_autumn": ["blade", "v_straw", 0.66], "boss_coast": ["snap", "cry_bloop", 0.62], "boss_swamp": ["fang", "cry_growl", 0.66],
	"boss_fungal": ["wood", "v_shroom", 0.6], "boss_steppe": ["tusk", "v_bull", 0.72], "boss_desert": ["stone", "cry_rumble", 0.8], "boss_tundra": ["tusk", "v_bull", 0.8], "boss_volcanic": ["claw", "cry_growl", 0.62],
	"boss_crystal": ["stone", "cry_rumble", 1.15], "boss_barrens": ["snap", "v_bones", 0.68], "boss_final": ["stone", "cry_rumble", 0.7], "boss_broodmother": ["fang", "v_bug", 0.6], "boss_iron_warden": ["blade", "cry_rumble", 0.92],
	"boss_wyrm": ["fang", "cry_hiss", 0.66], "boss_lich_owl": ["beak", "v_ghost", 0.7]}
const PLAN := {"quad": "fang", "humanoid": "blade", "biped": "claw", "bird": "beak", "serpent": "fang", "blob": "gulp", "bug": "sting", "crab": "snap", "floater": "ghost", "frog": "gulp", "golem": "stone", "seal": "fang", "shroom": "wood"}
const READY := {"blade": "ready_blade", "club": "ready_club", "spear": "ready_spear", "claw": "ready_claw", "fang": "ready_fang", "sting": "ready_sting", "snap": "ready_snap", "stone": "ready_stone",
	"wood": "ready_wood", "beak": "ready_beak", "ghost": "ready_ghost", "bow": "ready_bow", "staff": "ready_magic", "gulp": "ready_gulp", "tusk": "ready_rush"}
const BLOW := {"blade": "foe_slash", "club": "foe_club", "spear": "foe_jab", "claw": "foe_rip", "fang": "foe_bite", "sting": "foe_zip", "snap": "foe_pinch", "stone": "foe_smash",
	"wood": "foe_whump", "beak": "foe_peck", "ghost": "foe_chill", "bow": "foe_club", "staff": "foe_club", "gulp": "foe_bite", "tusk": "foe_bite"}
const HANDS := ["blade", "club", "spear", "bow", "staff"]
const MAGIC := ["volley", "burst", "nova", "rain", "lines", "cross", "pools", "cage", "hex", "cloud", "summon", "quake", "heal", "breath"]
const GATHER := {"fire": "gather_fire", "frost": "gather_ice", "storm": "gather_storm", "shadow": "gather_shadow", "nature": "gather_green", "water": "gather_water", "crystal": "gather_crystal", "earth": "gather_earth"}
const BLAST := {"slime": "goo", "fire": "boom", "frost": "blast_ice", "ice": "blast_ice", "storm": "blast_storm", "shadow": "blast_shadow", "nature": "blast_green", "water": "blast_water", "crystal": "blast_crystal", "earth": "blast_earth"}
## What a shot sounds like as it leaves, by what it is (ShotLook).
const SHOT := {"arrow": "bow", "harpoon": "throw", "needle": "foe_jab", "barb": "foe_jab", "stinger": "foe_zip", "fern": "shot_flock", "leaf": "shot_flock", "feather": "shot_flock", "petal": "shot_flock", "crow": "shot_flock", "acorn": "shot_rock", "rock": "shot_rock",
	"stone": "shot_rock", "iron": "shot_rock", "bone": "shot_rock", "coin": "shot_rock", "venom": "shot_spit", "goo": "shot_spit", "slime": "shot_spit", "ink": "shot_spit", "flask": "throw", "web": "shot_puff", "magma": "shot_fire",
	"flame": "shot_fire", "candle": "shot_fire", "fireball": "shot_fire", "ice": "shot_ice", "crystal": "shot_ice", "snowflake": "shot_ice", "glint": "shot_ice", "spark": "shot_spark", "beam": "shot_spark", "gust": "shot_wind", "jet": "shot_wind",
	"bubble": "shot_wind", "fish": "shot_wind", "sonic": "shot_wind", "wisp": "shot_wind", "spirit": "shot_wind", "spores": "shot_puff", "glowspores": "shot_puff", "moldspores": "shot_puff", "dust": "shot_puff"}

static func who(c) -> Array:
	var id := String(c.inst.sp)
	if WHO.has(id): return WHO[id]
	var pl := String(c.sp.plan); var n := absi(id.hash()); return [PLAN.get(pl, "fang"), String(DB.CRY.get(pl, "cry_growl")) if pl != "bug" else "v_bug", 0.86 + 0.3 * float(n % 100) / 100.0]      # (no two kinds of wild creature quite alike)
static func big(c) -> float: return clampf(pow(maxf(0.3, float(c.body.k)), -0.4), 0.74, 1.2)      # a giant sounds bigger, a runt smaller

static func arm(c) -> String:
	## What this blow is struck with: its own weapon, unless it is something else this once.
	var k := String(c.atk_kind); var own := String(who(c)[0]); var hand: bool = own in HANDS
	match k:
		"spit", "volley", "burst", "nova", "spin":
			if k == "spin": return "blade" if not (own in ["snap", "stone"]) else own
			var s := String(SHOT.get(ShotLook.of(String(c.inst.sp), k), "")); return "bow" if s == "bow" else ("gulp" if s == "shot_spit" and not hand else ("staff" if s in ["shot_fire", "shot_ice", "shot_spark", "shot_wind", "shot_puff"] else own))
		"net": return "spear" if hand else "gulp"
		"harpoon": return "spear" if hand else "gulp"
		"charge", "rush": return own if hand or own in ["snap", "sting", "stone"] else "tusk"
		"leap": return own if own != "bow" else "claw"
		"drain": return "fang" if not hand else own
	return own

static func play(c, nm: String, vol: float, pitch := 1.0, vary := 0.07) -> void:
	if nm == "": return
	var was := Sfx.src; Sfx.src = c.global_position; Net.hushed += 1; Sfx.play(nm, vol, vary, pitch * big(c)); Net.hushed -= 1; Sfx.src = was

static func cry(c, vol: float, vary := 0.08) -> void:
	## A shout, a call, the last thing it says: out loud, for everybody who is there.
	var w := who(c); Sfx.play(String(w[1]), vol, vary, float(w[2]) * big(c))

static var _last := 0.0; static var _said := {}
static func tick(c, comes: bool) -> void:
	## Once a frame for every enemy that can be heard. comes: whether its blow would reach this game's hero.
	var h: Array = c.heard; var on: bool = c.state == Creature.S_WINDUP and not c.tele.is_empty(); var id := int(c.tele.get("id", 0)) if on else 0
	if on and int(h[0]) != id: c.heard = [id, 0, 0]; h = c.heard; _draws_back(c)
	if on and int(h[1]) == 0 and c.since_cue() >= 0.0:
		h[1] = 1
		if comes: play(c, String(READY.get(arm(c), "ready_blade")), 0.8, float(who(c)[2]) * 0.35 + 0.65)
	if int(h[0]) != 0 and int(h[2]) == 0 and not on:
		h[2] = 1
		if c.state == Creature.S_ATTACK: _strikes(c)

static func _draws_back(c) -> void:
	var k := String(c.atk_kind); var w := who(c); var now := Time.get_ticks_msec() / 1000.0; var loud: bool = c.loud()
	if k in MAGIC and (k in Creature.CASTS or String(w[0]) in ["staff", "ghost"]): play(c, String(GATHER.get(String(c.sp.element), "gather_shadow")), 0.6, 1.0, 0.05)
	if now - _last < 0.22 or (not loud and (randf() > 0.55 or now - float(_said.get(c.inst.sp, -9.0)) < 1.4)): return      # not every time, and never a crowd at once
	_last = now; _said[c.inst.sp] = now; play(c, String(w[1]), 0.75 if loud else 0.5, float(w[2]))

static func _strikes(c) -> void:
	var k := String(c.atk_kind)
	if k in ["spit", "volley", "burst", "nova", "net", "harpoon", "slam", "quake", "heal", "rally", "hex", "cloud", "summon", "rain", "lines", "cross", "pools", "cage"]: return      # (these are heard by what they send or set off)
	if k == "breath": play(c, "shot_fire" if String(c.sp.element) == "fire" else "shot_ice", 0.7, 0.8); return
	var a := arm(c); play(c, String(BLOW.get(a if not (a == "tusk" and k in ["charge", "rush"]) else "stone", "foe_slash")) if not (k in ["charge", "rush"]) else "dash", 0.65 if k != "sweep" else 0.8, (float(who(c)[2]) * 0.4 + 0.6) * (0.88 if k == "sweep" else 1.0))

static func shot(look: String) -> String: return String(SHOT.get(look, "shot_wind"))
static func blast(el: String) -> String: return String(BLAST.get(el, "boom"))
static func winds(c) -> void:
	## A great beast or a lord gathers itself (BossFight.wind): what it is about to strike with, or its element, turn about.
	var w := who(c); var n := int(c.heard[1]); c.heard[1] = n + 1
	if n % 3 == 1: Sfx.play(String(GATHER.get(String(c.sp.element), "gather_earth")), 0.6, 0.06, 0.88)
	else: Sfx.play(String(READY.get(String(w[0]), "ready_stone")), 0.75, 0.08, 0.8)
