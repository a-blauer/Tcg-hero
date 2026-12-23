class_name Arsenal
extends RefCounted
## 1.12.0: how each weapon handles. DB.WEAPONS has the nine kinds; a weapon found in a zone can have a hand of its own here: its own combo, reach and
## pace, and a charged attack nothing else has (HeavyMoves). What is not said is as its kind does it. Everything asks style(), never DB.WEAPONS.
##   combo   one row a swing: [how hard, seconds of swing, seconds of recovery, reach, step forward, arc in degrees]
##           for what is shot, thrown or cast: [how hard, seconds to draw or raise, seconds after, 0, 0, 0]
##   charge  id: which charged attack (HeavyMoves), time to charge, how hard, how much it slows you
##   perhit  how much of a blow's extras (modifiers, mana) each hit carries: a weapon that hits twice as often gets half
## tests/bench_arms.gd plays every one of them against the same targets: no weapon may stand out from the others of its grade.
const OWN := {
	# ---------------------------------------------------------------- Greenmeadow: light and quick
	"meadow:0": {"desc": "A light, quick blade. Four-cut combo. Hold right mouse to block, even mid-swing.",
		"combo": [[0.84, 0.09, 0.12, 32, 55, 90], [0.84, 0.09, 0.12, 32, 55, 85], [0.84, 0.09, 0.12, 32, 55, 90], [1.52, 0.13, 0.22, 37, 70, 150]],
		"charge": {"id": "clover", "time": 0.50, "coef": 0.95, "slow": 0.55}, "heavy": "Charged attack: four cuts, one to each side. Each enemy you hit heals you a little."},
	"meadow:1": {"desc": "Very wide sweeps with a long reach, a little weaker than a sword's cut.",
		"combo": [[1.60, 0.22, 0.30, 52, 50, 170], [1.60, 0.22, 0.30, 52, 50, 170], [2.25, 0.27, 0.42, 56, 70, 230]],
		"charge": {"id": "reap", "time": 0.80, "coef": 3.1, "slow": 0.45}, "heavy": "Charged attack: a full circle that drags every enemy in toward you."},
	"meadow:2": {"desc": "Both knives cut at once, like a pair of shears. Three-hit combo.", "hold": "shears",
		"combo": [[0.82, 0.08, 0.13, 32, 60, 70], [0.82, 0.08, 0.13, 32, 60, 70], [1.20, 0.10, 0.20, 34, 80, 90]],
		"charge": {"id": "snip", "time": 0.45, "coef": 1.9, "slow": 0.6}, "heavy": "Charged attack: snap both blades shut. This is always a critical hit."},
	"meadow:3": {"desc": "A small, light bow. Shoots faster than any other, but each arrow does less.",
		"combo": [[0.92, 0.11, 0.13, 0, 0, 0]], "shot": {"speed": 400.0, "life": 0.62},
		"charge": {"id": "lark", "time": 0.60, "coef": 1.35, "slow": 0.6}, "heavy": "Charged attack: a singing arrow that swoops through three enemies."},
	"meadow:4": {"desc": "Throws petals that curl toward enemies.",
		"combo": [[0.77, 0.07, 0.115, 0, 0, 0]], "shot": {"look": "petal", "ramp": "petal_yellow", "turn": 5.5},
		"charge": {"id": "petals", "time": 0.70, "coef": 0.30, "slow": 0.55}, "heavy": "Charged attack: a ring of petals circles you for 4 seconds and cuts enemies."},
	"meadow:5": {"desc": "Heavy iron shoes. They fly slower than axes and hit harder on the way out.",
		"combo": [[1.42, 0.14, 0.17, 0, 0, 0]], "shot": {"look": "shoe", "back": 0.35, "speed": 265.0, "range": 105.0},
		"charge": {"id": "shoe", "time": 0.60, "coef": 1.75, "slow": 0.5}, "heavy": "Charged attack: a heavy throw that stuns an enemy and bounces to two more."},
	# ---------------------------------------------------------------- Thornwood: reach and patience
	"forest:0": {"desc": "A long, thorny blade. Slower than a sword, with more reach. Hold right mouse to block.",
		"combo": [[1.15, 0.13, 0.22, 42, 60, 65], [1.15, 0.13, 0.22, 42, 60, 65], [1.85, 0.17, 0.34, 48, 90, 85]],
		"charge": {"id": "bramble", "time": 0.65, "coef": 1.7, "slow": 0.5}, "heavy": "Charged attack: a thrust that sends thorns along the ground and holds enemies."},
	"forest:1": {"desc": "Two slow chops. Does 25% more damage to enemies below a third of their health.", "finish": 0.25,
		"combo": [[1.95, 0.24, 0.42, 44, 110, 90], [2.60, 0.28, 0.50, 46, 140, 110]],
		"charge": {"id": "chop", "time": 0.95, "coef": 4.6, "slow": 0.35}, "heavy": "Charged attack: one huge chop. It splits small shields and fells a tree in one hit."},
	"forest:2": {"desc": "The fastest cuts of all, up close.",
		"combo": [[0.54, 0.05, 0.07, 29, 50, 65], [0.54, 0.05, 0.07, 29, 50, 65], [0.54, 0.05, 0.07, 29, 50, 65], [0.54, 0.05, 0.07, 29, 50, 65], [1.22, 0.09, 0.18, 32, 70, 110]],
		"charge": {"id": "pounce", "time": 0.50, "coef": 2.5, "slow": 0.6}, "heavy": "Charged attack: leap onto an enemy and poison everything where you land."},
	"forest:3": {"desc": "A tall, strong bow. Slow to draw. Hits hard from very far away.",
		"combo": [[1.70, 0.24, 0.26, 0, 0, 0]], "shot": {"speed": 520.0, "life": 0.80},
		"charge": {"id": "pin", "time": 0.95, "coef": 3.7, "slow": 0.35}, "heavy": "Charged attack: a full draw that goes through every enemy and pins the first."},
	"forest:4": {"desc": "Throws seeds. The third bursts and slows enemies.",
		"combo": [[1.0, 0.12, 0.17, 0, 0, 0], [1.0, 0.12, 0.17, 0, 0, 0], [1.45, 0.20, 0.26, 0, 0, 0]], "shot": {"ramp": "leaf", "orb": "chill"},
		"charge": {"id": "roots", "time": 0.80, "coef": 2.1, "slow": 0.45}, "heavy": "Charged attack: roots burst from the ground where you aim and hold enemies."},
	"forest:5": {"desc": "Quick, short throws. They do as much damage coming back.",
		"combo": [[0.92, 0.10, 0.13, 0, 0, 0]], "shot": {"back": 0.66, "speed": 330.0, "range": 88.0},
		"charge": {"id": "hover", "time": 0.65, "coef": 0.74, "slow": 0.5}, "heavy": "Charged attack: both hatchets spin in place where you aim, then fly back."},
	# ---------------------------------------------------------------- Emberleaf Vale: weight and fire
	"autumn:0": {"desc": "A heavy blade for wide cuts. Two-hit combo. Hold right mouse to block.",
		"combo": [[1.28, 0.14, 0.26, 35, 70, 120], [1.82, 0.18, 0.34, 40, 90, 175]],
		"charge": {"id": "harvest", "time": 0.65, "coef": 2.5, "slow": 0.5}, "heavy": "Charged attack: a huge cut that does more damage the more enemies it hits."},
	"autumn:1": {"desc": "Slow and very heavy. The second blow stuns.", "stun": 0.5,
		"combo": [[1.95, 0.26, 0.44, 42, 150, 100], [2.75, 0.30, 0.55, 44, 200, 120]],
		"charge": {"id": "seeds", "time": 0.95, "coef": 3.3, "slow": 0.35}, "heavy": "Charged attack: a slam that throws burning seeds all around."},
	"autumn:2": {"desc": "Wide, hooked cuts. They reach more enemies than other daggers.",
		"combo": [[0.64, 0.07, 0.10, 32, 55, 80], [0.64, 0.07, 0.10, 32, 55, 80], [0.64, 0.07, 0.10, 32, 55, 80], [1.18, 0.11, 0.22, 36, 70, 140]],
		"charge": {"id": "hook", "time": 0.55, "coef": 1.25, "slow": 0.55}, "heavy": "Charged attack: hook every enemy in front of you, pull them close and cut twice."},
	"autumn:3": {"desc": "Two shots, then reload. Each bolt splashes enemies near the one it hits.", "ammo": 2, "reload": 0.75,
		"combo": [[1.24, 0.0, 0.16, 0, 0, 0]], "splash": 24.0,
		"charge": {"id": "keg", "time": 0.75, "coef": 2.2, "slow": 0.45}, "heavy": "Charged attack: fire a small keg that bursts and slows everything it soaks."},
	"autumn:4": {"desc": "Slow balls of fire. The third leaves the ground burning.",
		"combo": [[1.06, 0.14, 0.20, 0, 0, 0], [1.06, 0.14, 0.20, 0, 0, 0], [1.30, 0.22, 0.28, 0, 0, 0]], "shot": {"ramp": "fire", "speed": 215.0, "orb": "flame"},
		"charge": {"id": "lantern", "time": 0.80, "coef": 1.7, "slow": 0.45}, "heavy": "Charged attack: throw a lantern that sets a wide patch of ground on fire."},
	"autumn:5": {"desc": "A wide spray of seeds. Does the most damage up close.",
		"combo": [[0.42, 0.06, 0.16, 0, 0, 0]], "shot": {"n": 8, "fan": 0.62, "life": 0.21, "look": "seed"},
		"charge": {"id": "gourd", "time": 0.80, "coef": 1.7, "slow": 0.45}, "heavy": "Charged attack: fire the whole gourd. It bursts into a ring of seeds."},
	# ---------------------------------------------------------------- the other zones: a look and a colour for what they shoot
	"coast:4": {"shot": {"ramp": "water"}}, "swamp:4": {"shot": {"ramp": "magic_green"}}, "fungal:4": {"shot": {"ramp": "magic_pink"}}, "steppe:4": {"shot": {"ramp": "foam"}}, "desert:4": {"shot": {"ramp": "magic_gold"}},
	"barrens:4": {"shot": {"ramp": "magic_violet"}}, "volcanic:4": {"shot": {"ramp": "lava"}}, "crystal:4": {"shot": {"ramp": "crystal_pink"}}, "tundra:4": {"shot": {"ramp": "ice"}},
}
const SHOOTS := ["crossbow", "bow", "axes", "cannon", "staff", "wand"]      # whose attack is something that flies
const MAGIC := ["staff", "wand"]                                            # whose blows grow with ability damage, as the rest grow with attack

static var _made := {}
static func style(id: String, type: String) -> Dictionary:
	## How the weapon with this id ("" for a crafted one) handles.
	id = DB.bare(id); var key := id if id != "" else type
	if _made.has(key): return _made[key]
	var s: Dictionary = (DB.WEAPONS[type] as Dictionary).duplicate(true); var o: Dictionary = OWN.get(id, {})
	for k in o:
		if k == "shot": s["shot"] = (s.get("shot", {}) as Dictionary).merged(o[k], true)
		else: s[k] = o[k]
	s["type"] = type; s["id"] = id; _made[key] = s; return s
static func now() -> Dictionary: return style(G.zw_hand(), String(G.state.player.weapon))
