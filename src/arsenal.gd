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
	"meadow:0": {"desc": "A light, quick blade. Four-cut combo.",
		"combo": [[0.78, 0.09, 0.12, 32, 55, 90], [0.78, 0.09, 0.12, 32, 55, 85], [0.78, 0.09, 0.12, 32, 55, 90], [1.41, 0.13, 0.22, 37, 70, 150]],
		"charge": {"id": "clover", "time": 0.50, "coef": 0.978, "slow": 0.55}, "heavy": "Charged attack: four quick cuts ahead of you. Each enemy you hit heals you a little."},
	"meadow:1": {"desc": "Very wide sweeps with a long reach, a little weaker than a sword's cut.",
		"combo": [[1.36, 0.22, 0.3, 52, 50, 170], [1.36, 0.22, 0.3, 52, 50, 170], [1.92, 0.27, 0.42, 56, 70, 230]],
		"charge": {"id": "reap", "time": 0.80, "coef": 5.27, "slow": 0.45}, "heavy": "Charged attack: a full circle that drags every enemy in toward you."},
	"meadow:2": {"desc": "Both knives slash together, back and forth. Three-hit combo.",
		"combo": [[0.94, 0.112, 0.182, 32, 60, 90, 3], [0.94, 0.112, 0.182, 32, 60, 90, 3], [1.37, 0.14, 0.28, 34, 80, 110, 3]],
		"charge": {"id": "snip", "time": 0.45, "coef": 1.86, "slow": 0.6}, "heavy": "Charged attack: one long slash with both knives. It is always a critical hit."},
	"meadow:3": {"desc": "A small, light bow. Shoots faster than any other, but each arrow does less.",
		"combo": [[0.91, 0.11, 0.13, 0, 0, 0]], "shot": {"speed": 400.0, "life": 0.62},
		"charge": {"id": "lark", "time": 0.60, "coef": 2.29, "slow": 0.6}, "heavy": "Charged attack: a singing arrow that swoops through three enemies."},
	"meadow:4": {"desc": "Throws petals that curl toward enemies.",
		"combo": [[0.87, 0.07, 0.115, 0, 0, 0]], "shot": {"look": "petal", "ramp": "petal_yellow", "turn": 5.5},
		"charge": {"id": "petals", "time": 0.70, "coef": 0.35, "slow": 0.55}, "heavy": "Charged attack: a ring of petals circles you for 4 seconds and cuts enemies."},
	"meadow:5": {"desc": "Heavy iron shoes. They fly slower than axes and hit harder on the way out.", "special": "trip",
		"combo": [[1.45, 0.14, 0.17, 0, 0, 0]], "shot": {"look": "shoe", "back": 0.35, "speed": 265.0, "range": 105.0},
		"charge": {"id": "shoe", "time": 0.60, "coef": 2.46, "slow": 0.5}, "heavy": "Charged attack: a heavy throw that stuns an enemy and bounces to two more."},
	# ---------------------------------------------------------------- Thornwood: reach and patience
	"forest:0": {"desc": "A long, thorny blade. Slower than a sword, with more reach.",
		"combo": [[1.01, 0.13, 0.22, 42, 60, 65], [1.01, 0.13, 0.22, 42, 60, 65], [1.63, 0.17, 0.34, 48, 90, 85]],
		"charge": {"id": "bramble", "time": 0.65, "coef": 2.57, "slow": 0.5}, "heavy": "Charged attack: a thrust that sends thorns along the ground and holds enemies."},
	"forest:1": {"desc": "Two slow chops. Does 25% more damage to enemies below a third of their health.", "finish": 0.25, "special": "leap",
		"combo": [[1.57, 0.24, 0.42, 44, 110, 90], [2.09, 0.28, 0.5, 46, 140, 110]],
		"charge": {"id": "chop", "time": 0.95, "coef": 6.83, "slow": 0.35}, "heavy": "Charged attack: one huge chop. It splits small shields and fells a tree in one hit."},
	"forest:2": {"desc": "Very fast cuts, up close.",
		"combo": [[0.62, 0.07, 0.098, 29, 50, 65], [0.62, 0.07, 0.098, 29, 50, 65], [0.62, 0.07, 0.098, 29, 50, 65], [0.62, 0.07, 0.098, 29, 50, 65], [1.39, 0.126, 0.252, 32, 70, 110]],
		"charge": {"id": "pounce", "time": 0.50, "coef": 4.02, "slow": 0.6}, "heavy": "Charged attack: leap onto an enemy and poison everything where you land."},
	"forest:3": {"desc": "A tall, strong bow. Slow to draw. Hits hard from very far away.", "special": "rain",
		"combo": [[1.68, 0.24, 0.26, 0, 0, 0]], "shot": {"speed": 520.0, "life": 0.80},
		"charge": {"id": "pin", "time": 0.95, "coef": 3.74, "slow": 0.35}, "heavy": "Charged attack: a full draw that goes through every enemy and pins the first."},
	"forest:4": {"desc": "Throws seeds. The third bursts and slows enemies.",
		"combo": [[1.03, 0.12, 0.17, 0, 0, 0], [1.03, 0.12, 0.17, 0, 0, 0], [1.49, 0.20, 0.26, 0, 0, 0]], "shot": {"ramp": "leaf", "orb": "chill"},
		"charge": {"id": "roots", "time": 0.80, "coef": 3.03, "slow": 0.45}, "heavy": "Charged attack: roots burst from the ground where you aim and hold enemies."},
	"forest:5": {"desc": "Quick, short throws. They do as much damage coming back.", "special": "twirl",
		"combo": [[0.79, 0.10, 0.13, 0, 0, 0]], "shot": {"back": 0.66, "speed": 330.0, "range": 88.0},
		"charge": {"id": "hover", "time": 0.65, "coef": 0.39, "slow": 0.5}, "heavy": "Charged attack: both hatchets spin in place where you aim, then fly back."},
	# ---------------------------------------------------------------- Emberleaf Vale: weight and fire
	"autumn:0": {"desc": "A heavy blade for wide cuts. Two-hit combo.",
		"combo": [[1.12, 0.14, 0.26, 35, 70, 120], [1.59, 0.18, 0.34, 40, 90, 175]],
		"charge": {"id": "harvest", "time": 0.65, "coef": 3.26, "slow": 0.5}, "heavy": "Charged attack: a huge cut that does more damage the more enemies it hits."},
	"autumn:1": {"desc": "Slow and very heavy. The second blow stuns.", "stun": 0.5, "special": "crack",
		"combo": [[1.64, 0.26, 0.44, 42, 150, 100], [2.3, 0.3, 0.55, 44, 200, 120]],
		"charge": {"id": "seeds", "time": 0.95, "coef": 3.91, "slow": 0.35}, "heavy": "Charged attack: a slam that throws burning seeds all around."},
	"autumn:2": {"desc": "Wide, hooked cuts. They reach more enemies than other daggers.",
		"combo": [[0.77, 0.098, 0.14, 32, 55, 80], [0.77, 0.098, 0.14, 32, 55, 80], [0.77, 0.098, 0.14, 32, 55, 80], [1.41, 0.154, 0.308, 36, 70, 140]],
		"charge": {"id": "hook", "time": 0.55, "coef": 2.12, "slow": 0.55}, "heavy": "Charged attack: hook every enemy in front of you, pull them close and cut twice."},
	"autumn:3": {"desc": "One bolt at a time. Each one splashes enemies near the one it hits.", "ammo": 1, "reload": 0.62,
		"combo": [[1.52, 0.0, 0.16, 0, 0, 0]], "splash": 24.0,
		"charge": {"id": "keg", "time": 0.75, "coef": 3.54, "slow": 0.45}, "heavy": "Charged attack: fire a small keg that bursts and slows everything it soaks."},
	"autumn:4": {"desc": "Slow balls of fire. The third leaves the ground burning.", "special": "firewave",
		"combo": [[0.93, 0.14, 0.20, 0, 0, 0], [0.93, 0.14, 0.20, 0, 0, 0], [1.14, 0.22, 0.28, 0, 0, 0]], "shot": {"ramp": "fire", "speed": 215.0, "orb": "flame"},
		"charge": {"id": "lantern", "time": 0.80, "coef": 1.61, "slow": 0.45}, "heavy": "Charged attack: throw a lantern that sets a wide patch of ground on fire."},
	"autumn:5": {"desc": "A wide spray of seeds. Does the most damage up close.",
		"combo": [[0.30, 0.06, 0.16, 0, 0, 0]], "shot": {"n": 8, "fan": 0.62, "life": 0.21, "look": "seed"},
		"charge": {"id": "gourd", "time": 0.80, "coef": 1.95, "slow": 0.45}, "heavy": "Charged attack: fire the whole gourd. It bursts into a ring of seeds."},
	# ---------------------------------------------------------------- Saltwind Coast
	"coast:0": {"desc": "Broad cuts that carry you forward. Four-cut combo.",
		"combo": [[0.76, 0.1, 0.15, 34, 105, 100], [0.76, 0.1, 0.15, 34, 105, 100], [0.76, 0.1, 0.15, 34, 105, 100], [1.36, 0.14, 0.26, 40, 130, 165]],
		"charge": {"id": "boarding", "time": 0.60, "coef": 2.76, "slow": 0.50}, "heavy": "Charged attack: rush in with a cut, and a wave rolls on ahead of you."},
	"coast:1": {"desc": "Huge, slow swings that throw enemies far back.",
		"combo": [[1.47, 0.24, 0.36, 47, 90, 140], [2.02, 0.28, 0.46, 51, 120, 200]], "knock": 260.0,
		"charge": {"id": "anchor", "time": 0.85, "coef": 5.17, "slow": 0.40}, "heavy": "Charged attack: throw the anchor. Its chain drags back everyone it catches."},
	"coast:2": {"desc": "Light cuts from one hand and the other. The last is a slash with both.",
		"combo": [[0.64, 0.077, 0.112, 30, 55, 65], [0.64, 0.077, 0.112, 30, 55, 65], [0.64, 0.077, 0.112, 30, 55, 65], [0.64, 0.077, 0.112, 30, 55, 65], [0.64, 0.077, 0.112, 30, 55, 65], [1.65, 0.14, 0.28, 34, 75, 120, 3]],
		"charge": {"id": "shells", "time": 0.50, "coef": 1.25, "slow": 0.60}, "heavy": "Charged attack: throw two shells that bounce from enemy to enemy."},
	"coast:3": {"desc": "One heavy harpoon at a time. It goes through the first enemy.",
		"combo": [[1.95, 0, 0.16, 0, 0, 0]], "ammo": 1, "reload": 0.72, "shot": {"look": "harpoon", "pierce": true, "life": 0.55, "speed": 440.0}, "special": "zip",
		"charge": {"id": "haul", "time": 0.70, "coef": 4.09, "slow": 0.45}, "heavy": "Charged attack: a harpoon that drags an enemy, and anyone close by, to you."},
	"coast:4": {"desc": "Throws pearls that bounce to a second enemy.",
		"combo": [[0.76, 0.06, 0.125, 0, 0, 0]], "shot": {"ramp": "water", "bounce": 1, "turn": 3.4}, "special": "bubble",
		"charge": {"id": "bubble", "time": 0.75, "coef": 3.3, "slow": 0.50}, "heavy": "Charged attack: a big bubble that closes around an enemy, then bursts."},
	# ---------------------------------------------------------------- Mirefen
	"swamp:0": {"desc": "Long thrusts, straight ahead. Narrow, but they reach far.",
		"combo": [[0.68, 0.11, 0.17, 46, 70, 46, 1], [0.68, 0.11, 0.17, 46, 70, 46, 1], [1.17, 0.15, 0.28, 50, 110, 60, 1]],
		"charge": {"id": "leech", "time": 0.65, "coef": 1.62, "slow": 0.50}, "heavy": "Charged attack: a long thrust that bites three times and heals you."},
	"swamp:1": {"desc": "Steady overhead chops. Every one lands just as hard.",
		"combo": [[1.32, 0.23, 0.34, 44, 110, 90]], "special": "hurl",
		"charge": {"id": "bogslam", "time": 0.90, "coef": 5.77, "slow": 0.40}, "heavy": "Charged attack: a slam that leaves deep mud. Enemies get stuck in it."},
	"swamp:2": {"desc": "Jabs with both fangs at once, over and over, like a snake's bite.",
		"combo": [[0.76, 0.098, 0.154, 33, 65, 70, 2], [0.76, 0.098, 0.154, 33, 65, 70, 2], [1.27, 0.14, 0.266, 36, 85, 90, 2]],
		"charge": {"id": "venom", "time": 0.50, "coef": 1.1, "slow": 0.60}, "heavy": "Charged attack: stab deep. A moment later the venom bursts out of them."},
	"swamp:3": {"desc": "Light and quick to load. Fires two reeds side by side.",
		"combo": [[0.68, 0, 0.12, 0, 0, 0]], "ammo": 1, "reload": 0.40, "perhit": 0.6, "shot": {"look": "reed", "n": 2, "life": 0.55, "speed": 400.0}, "special": "gas",
		"charge": {"id": "gasbolt", "time": 0.60, "coef": 2.07, "slow": 0.55}, "heavy": "Charged attack: a hollow bolt that bursts into a big cloud of poison."},
	"swamp:4": {"desc": "Slow bolts that bend toward enemies. The third is an orb that bursts.",
		"combo": [[0.76, 0.12, 0.17, 0, 0, 0], [0.76, 0.12, 0.17, 0, 0, 0], [1.10, 0.2, 0.26, 0, 0, 0]], "shot": {"ramp": "magic_green", "speed": 215.0, "turn": 3.2, "life": 1.05}, "special": "bog",
		"charge": {"id": "wisps", "time": 0.80, "coef": 1.12, "slow": 0.45}, "heavy": "Charged attack: three wisps that hunt enemies down. Each hit heals you."},
	# ---------------------------------------------------------------- Sporehollow
	"fungal:0": {"desc": "Two slow cuts, then two quick ones.",
		"combo": [[0.85, 0.14, 0.2, 35, 60, 110], [0.85, 0.14, 0.2, 35, 60, 110], [0.53, 0.075, 0.08, 33, 45, 80], [0.73, 0.08, 0.18, 34, 60, 120]],
		"charge": {"id": "sporeline", "time": 0.65, "coef": 1.71, "slow": 0.50}, "heavy": "Charged attack: a cut that runs along the ground as a line of bursting toadstools."},
	"fungal:1": {"desc": "Springy swings, faster than they look. Four-hit combo.",
		"combo": [[1.03, 0.16, 0.22, 44, 90, 120], [1.03, 0.16, 0.22, 44, 90, 120], [1.03, 0.16, 0.22, 44, 90, 120], [1.69, 0.22, 0.36, 48, 120, 180]], "special": "leap",
		"charge": {"id": "bounce", "time": 0.80, "coef": 2.31, "slow": 0.40}, "heavy": "Charged attack: three quick slams, bouncing from one to the next. The last is hardest."},
	"fungal:2": {"desc": "The most cuts of any daggers: eight in a row, each a light one.",
		"combo": [[0.58, 0.063, 0.084, 29, 45, 60], [0.58, 0.063, 0.084, 29, 45, 60], [0.58, 0.063, 0.084, 29, 45, 60], [0.58, 0.063, 0.084, 29, 45, 60], [0.58, 0.063, 0.084, 29, 45, 60], [0.58, 0.063, 0.084, 29, 45, 60], [0.58, 0.063, 0.084, 29, 45, 60], [1.47, 0.126, 0.252, 32, 65, 120]],
		"charge": {"id": "needles", "time": 0.50, "coef": 0.312, "slow": 0.60}, "heavy": "Charged attack: throw nine poisoned needles in a fan."},
	"fungal:3": {"desc": "Lobs one puffball where you aim. It bursts when it lands.",
		"combo": [[1.92, 0.08, 0.18, 0, 0, 0]], "perhit": 0.8, "reload": 0.60, "shot": {"lob": true, "n": 1}, "special": "spring",
		"charge": {"id": "puffball", "time": 0.80, "coef": 2.52, "slow": 0.45}, "heavy": "Charged attack: a giant puffball. Its spores hang in the air."},
	"fungal:4": {"desc": "Slow spores that hang in the air and never lose their target.",
		"combo": [[0.82, 0.08, 0.15, 0, 0, 0]], "shot": {"ramp": "magic_pink", "speed": 145.0, "turn": 9.0, "life": 1.9}, "special": "mines",
		"charge": {"id": "cap", "time": 0.75, "coef": 3.26, "slow": 0.50}, "heavy": "Charged attack: a giant toadstool springs up under enemies and stuns them."},
	# ---------------------------------------------------------------- Stormcrag Steppe
	"steppe:0": {"desc": "Fast, sweeping cuts you can make on the move.",
		"combo": [[0.62, 0.1, 0.16, 38, 40, 150], [0.62, 0.1, 0.16, 38, 40, 150]], "stride": 0.7,
		"charge": {"id": "ridethrough", "time": 0.55, "coef": 3.78, "slow": 0.65}, "heavy": "Charged attack: race straight ahead and cut everyone on the way."},
	"steppe:1": {"desc": "Two long thrusts, then a wide spin.",
		"combo": [[1.25, 0.18, 0.28, 58, 80, 44, 1], [1.25, 0.18, 0.28, 58, 80, 44, 1], [1.69, 0.26, 0.42, 52, 60, 230]], "special": "shoulder",
		"charge": {"id": "lance", "time": 0.90, "coef": 3.72, "slow": 0.50}, "heavy": "Charged attack: run at them, point first, and carry them along with you."},
	"steppe:2": {"desc": "Wide cuts on the move. You keep walking while you fight.",
		"combo": [[0.71, 0.105, 0.154, 33, 30, 140], [0.71, 0.105, 0.154, 33, 30, 140], [0.71, 0.105, 0.154, 33, 30, 140], [1.23, 0.14, 0.28, 36, 40, 170]], "stride": 0.7,
		"charge": {"id": "dervish", "time": 0.50, "coef": 0.886, "slow": 0.75}, "heavy": "Charged attack: a whirling dance of six cuts. You can walk while you do it."},
	"steppe:3": {"desc": "Made for shooting on the run: drawing it does not slow you down.",
		"combo": [[0.98, 0.13, 0.17, 0, 0, 0]], "stride": 1.0, "shot": {"speed": 430.0, "life": 0.60}, "special": "roll",
		"charge": {"id": "gallop", "time": 0.60, "coef": 0.666, "slow": 0.85}, "heavy": "Charged attack: six arrows in a row, at a full run."},
	"steppe:4": {"desc": "Throws blades of wind that go through enemies. The third bursts.",
		"combo": [[0.65, 0.12, 0.17, 0, 0, 0], [0.65, 0.12, 0.17, 0, 0, 0], [0.99, 0.2, 0.26, 0, 0, 0]], "shot": {"ramp": "foam", "send": "wave", "pierce": true, "size": 12.0, "wide": 5.0, "speed": 260.0, "life": 0.62}, "special": "gust",
		"charge": {"id": "tornado", "time": 0.80, "coef": 0.306, "slow": 0.45}, "heavy": "Charged attack: a tornado that wanders ahead and pulls enemies in."},
	# ---------------------------------------------------------------- Sunscar Dunes
	"desert:0": {"desc": "A hooked blade. The last cut of the combo pulls enemies close.",
		"combo": [[0.64, 0.11, 0.17, 34, 60, 95], [0.64, 0.11, 0.17, 34, 60, 95], [1.06, 0.16, 0.28, 43, 20, 175]], "hook": true,
		"charge": {"id": "sunblade", "time": 0.60, "coef": 1.83, "slow": 0.50}, "heavy": "Charged attack: send out a spinning blade of light. It cuts coming and going."},
	"desert:1": {"desc": "The slowest and heaviest weapon there is. One blow at a time.",
		"combo": [[1.79, 0.33, 0.56, 50, 150, 130]], "special": "crack",
		"charge": {"id": "obelisk", "time": 1.00, "coef": 4.72, "slow": 0.35}, "heavy": "Charged attack: a stone obelisk drops out of the sky where you aim."},
	"desert:2": {"desc": "Two quick cuts, then a jab with both stings at once.",
		"combo": [[0.64, 0.084, 0.126, 31, 55, 65], [0.64, 0.084, 0.126, 31, 55, 65], [1.34, 0.126, 0.266, 38, 90, 50, 2]],
		"charge": {"id": "sting", "time": 0.55, "coef": 3.83, "slow": 0.60}, "heavy": "Charged attack: lunge a long way with both stings and stun whoever they hit."},
	"desert:3": {"desc": "Fires one ball of sunfire that bursts on whoever it hits.",
		"combo": [[2.24, 0.07, 0.17, 0, 0, 0]], "perhit": 0.8, "reload": 0.62, "shot": {"sun": true, "n": 1, "speed": 330.0, "life": 0.55}, "special": "flash",
		"charge": {"id": "smallsun", "time": 0.85, "coef": 0.708, "slow": 0.40}, "heavy": "Charged attack: a small sun that drifts ahead and burns everything near it."},
	"desert:4": {"desc": "The fastest wand, but its sparks do not fly far.",
		"combo": [[0.53, 0.045, 0.085, 0, 0, 0]], "shot": {"ramp": "magic_gold", "life": 0.42, "speed": 300.0, "turn": 6.0}, "special": "blink",
		"charge": {"id": "scarabs", "time": 0.70, "coef": 0.53, "slow": 0.50}, "heavy": "Charged attack: let loose six scarabs. Each bites two enemies."},
	# ---------------------------------------------------------------- Bone Barrens
	"barrens:0": {"desc": "Rough, ragged cuts. Every one hits twice.",
		"combo": [[0.39, 0.11, 0.18, 32, 60, 85], [0.39, 0.11, 0.18, 32, 60, 85], [0.68, 0.16, 0.3, 37, 80, 130]], "twice": true, "perhit": 0.5,
		"charge": {"id": "saw", "time": 0.65, "coef": 0.782, "slow": 0.50}, "heavy": "Charged attack: hold the saw out ahead of you. It hits seven times."},
	"barrens:1": {"desc": "Quick for its size, with a short reach. Four-hit combo.",
		"combo": [[1.06, 0.16, 0.23, 40, 95, 100], [1.06, 0.16, 0.23, 40, 95, 100], [1.06, 0.16, 0.23, 40, 95, 100], [1.53, 0.2, 0.36, 43, 120, 130]], "special": "hurl",
		"charge": {"id": "shards", "time": 0.80, "coef": 1.53, "slow": 0.45}, "heavy": "Charged attack: chop twice. Each chop throws shards of bone ahead."},
	"barrens:2": {"desc": "Raking cuts, one hand after the other, with a hard third.",
		"combo": [[0.67, 0.084, 0.126, 32, 60, 90], [0.67, 0.084, 0.126, 32, 60, 90], [1.16, 0.126, 0.238, 35, 75, 130]],
		"charge": {"id": "dive", "time": 0.50, "coef": 2.84, "slow": 0.60}, "heavy": "Charged attack: dive at the weakest enemy near you. After a kill, dive again."},
	"barrens:3": {"desc": "Its arrows break on whoever they hit. The pieces fly on.",
		"combo": [[1.09, 0.17, 0.19, 0, 0, 0]], "shot": {"split": 3, "splitc": 0.24, "life": 0.62}, "special": "snare",
		"charge": {"id": "splinter", "time": 0.80, "coef": 3.35, "slow": 0.45}, "heavy": "Charged attack: a heavy arrow that breaks into seven flying splinters."},
	"barrens:4": {"desc": "Throws three bones at once in a fan. The third cast is an orb.",
		"combo": [[0.30, 0.12, 0.18, 0, 0, 0], [0.30, 0.12, 0.18, 0, 0, 0], [1.01, 0.2, 0.26, 0, 0, 0]], "perhit": 0.5, "shot": {"ramp": "magic_violet", "send": "needle", "look": "bone", "n": 3, "fan": 0.17, "speed": 300.0, "life": 0.50}, "special": "skullring",
		"charge": {"id": "skulls", "time": 0.80, "coef": 0.959, "slow": 0.45}, "heavy": "Charged attack: four skulls rise around you and fly at enemies."},
	# ---------------------------------------------------------------- Emberfall
	"volcanic:0": {"desc": "Heavy cuts with a very wide last one.",
		"combo": [[0.92, 0.15, 0.26, 36, 75, 110], [0.92, 0.15, 0.26, 36, 75, 110], [1.51, 0.2, 0.4, 43, 100, 210]],
		"charge": {"id": "heatblade", "time": 0.70, "coef": 3.2, "slow": 0.45}, "heavy": "Charged attack: for 5 seconds, your cuts throw fire ahead of you."},
	"volcanic:1": {"desc": "Every swing shakes the ground a little way past the maul.",
		"combo": [[1.27, 0.24, 0.38, 44, 110, 120], [1.77, 0.28, 0.48, 47, 140, 150]], "tremor": 0.35, "special": "leap",
		"charge": {"id": "eruption", "time": 0.95, "coef": 2.61, "slow": 0.35}, "heavy": "Charged attack: a slam, and a moment later the ground there blows up."},
	"volcanic:2": {"desc": "Four fast, slashing cuts that cross in front of you.",
		"combo": [[0.67, 0.091, 0.133, 31, 60, 100], [0.67, 0.091, 0.133, 31, 60, 100], [0.67, 0.091, 0.133, 31, 60, 100], [1.18, 0.126, 0.28, 35, 75, 140]],
		"charge": {"id": "firex", "time": 0.50, "coef": 1.61, "slow": 0.60}, "heavy": "Charged attack: cut a burning X in the air that flies at your enemies."},
	"volcanic:3": {"desc": "Breathes a short, wide burst of fire. Strongest up close.",
		"combo": [[0.22, 0.05, 0.2, 0, 0, 0]], "perhit": 0.2, "reload": 0.58, "shot": {"flame": true, "n": 9, "fan": 0.55, "speed": 230.0, "life": 0.30}, "special": "blastjump",
		"charge": {"id": "flamethrower", "time": 0.80, "coef": 0.308, "slow": 0.50}, "heavy": "Charged attack: a second of steady flame. You can turn it as it burns."},
	"volcanic:4": {"desc": "Throws cinders that burst on whoever they hit.",
		"combo": [[0.62, 0.075, 0.15, 0, 0, 0]], "shot": {"ramp": "lava", "r": 17.0, "rim": 0.4, "turn": 3.0}, "special": "embers",
		"charge": {"id": "meteors", "time": 0.80, "coef": 0.694, "slow": 0.50}, "heavy": "Charged attack: five meteors come down where you aim."},
	# ---------------------------------------------------------------- Glimmer Highlands
	"crystal:0": {"desc": "Three quick thrusts, then a wide cut.",
		"combo": [[0.56, 0.085, 0.11, 41, 65, 50, 1], [0.56, 0.085, 0.11, 41, 65, 50, 1], [0.56, 0.085, 0.11, 41, 65, 50, 1], [1.07, 0.14, 0.25, 39, 75, 165]],
		"charge": {"id": "fiveblades", "time": 0.70, "coef": 0.792, "slow": 0.50}, "heavy": "Charged attack: five blades of light appear and fly out one by one."},
	"crystal:1": {"desc": "Two swings, then a narrow, crushing smash.",
		"combo": [[1.22, 0.2, 0.29, 46, 85, 115], [1.22, 0.2, 0.29, 46, 85, 115], [2.02, 0.28, 0.46, 46, 150, 70]], "special": "crack",
		"charge": {"id": "geode", "time": 0.85, "coef": 3.1, "slow": 0.40}, "heavy": "Charged attack: a slam that drives a cone of crystal spikes out of the ground."},
	"crystal:2": {"desc": "Three quick cuts, then a spinning one that hits all around you.",
		"combo": [[0.66, 0.084, 0.126, 31, 50, 70], [0.66, 0.084, 0.126, 31, 50, 70], [0.66, 0.084, 0.126, 31, 50, 70], [1.3, 0.168, 0.252, 36, 20, 300]],
		"charge": {"id": "image", "time": 0.50, "coef": 2.5, "slow": 0.60}, "heavy": "Charged attack: jump back and leave an image of you that bursts."},
	"crystal:3": {"desc": "A bolt of light, almost too fast to see. It goes through everyone.",
		"combo": [[1.65, 0, 0.16, 0, 0, 0]], "ammo": 1, "reload": 0.60, "shot": {"look": "ray", "pierce": true, "speed": 760.0, "life": 0.36}, "special": "flash",
		"charge": {"id": "refract", "time": 0.75, "coef": 3.29, "slow": 0.45}, "heavy": "Charged attack: a ray that splits in three on the first enemy it hits."},
	"crystal:4": {"desc": "Bolts that split in two on the way. The third is an orb that bursts.",
		"combo": [[0.79, 0.12, 0.17, 0, 0, 0], [0.79, 0.12, 0.17, 0, 0, 0], [1.28, 0.2, 0.26, 0, 0, 0]], "shot": {"ramp": "crystal_pink", "splitat": 0.22}, "special": "mirror",
		"charge": {"id": "prism", "time": 0.80, "coef": 0.522, "slow": 0.45}, "heavy": "Charged attack: set down a prism that shoots at enemies for five seconds."},
	# ---------------------------------------------------------------- Frostreach
	"tundra:0": {"desc": "Two steady cuts, then a long lunge.",
		"combo": [[0.66, 0.11, 0.17, 34, 60, 90], [0.66, 0.11, 0.17, 34, 60, 90], [1.19, 0.15, 0.3, 54, 210, 46, 1]],
		"charge": {"id": "crescent", "time": 0.65, "coef": 2.5, "slow": 0.50}, "heavy": "Charged attack: a wide crescent of frost flies out and freezes enemies."},
	"tundra:1": {"desc": "Wide, heavy sweeps, back and forth. Two-hit combo.",
		"combo": [[1.49, 0.25, 0.36, 50, 70, 190], [1.49, 0.25, 0.36, 50, 70, 190]], "special": "shoulder",
		"charge": {"id": "blizzard", "time": 0.90, "coef": 2.23, "slow": 0.40}, "heavy": "Charged attack: spin three times on the move. The cold slows whoever you hit."},
	"tundra:2": {"desc": "Long knives. A little slower, with more reach.",
		"combo": [[0.69, 0.112, 0.168, 37, 60, 75], [0.69, 0.112, 0.168, 37, 60, 75], [0.69, 0.112, 0.168, 37, 60, 75], [1.23, 0.154, 0.308, 41, 80, 120]],
		"charge": {"id": "iceslide", "time": 0.50, "coef": 0.95, "slow": 0.60}, "heavy": "Charged attack: slide ahead, cutting. Spikes of ice come up behind you."},
	"tundra:3": {"desc": "Slow to draw. Looses two arrows at once.",
		"combo": [[0.62, 0.2, 0.22, 0, 0, 0]], "perhit": 0.6, "shot": {"n": 2, "fan": 0.09, "speed": 450.0, "life": 0.70}, "special": "icehop",
		"charge": {"id": "hail", "time": 0.85, "coef": 0.42, "slow": 0.40}, "heavy": "Charged attack: icicles rain down over a wide area."},
	"tundra:4": {"desc": "Snowflakes that swing out wide and go right through enemies.",
		"combo": [[0.53, 0.07, 0.13, 0, 0, 0]], "shot": {"ramp": "ice", "look": "flake", "pierce": true, "turn": 3.6, "swerve": 2.4, "speed": 235.0, "life": 1.0}, "special": "nova",
		"charge": {"id": "bigflake", "time": 0.75, "coef": 1.0, "slow": 0.50}, "heavy": "Charged attack: a huge snowflake that shatters into eight."},
}
## 1.13.0: the right button's moves: [its name in the list of controls, the line about it, the mana it takes, the seconds before it is ready again]. A kind of weapon has one in DB.WEAPONS
## ("special"), and a zone's own weapon may have another above. guard, whirl, parry and motes are held or answered in Player; the first nine others are
## Arms.special's, the rest ArmsMore.special's.
const RIGHT := {
	"guard": ["Block", "Right mouse: block, even mid-swing. Time it right to parry.", 0, 0], "parry": ["Parry", "Right mouse: parry. It makes you attack faster.", 0, 1.4],
	"whirl": ["Whirlwind", "Hold right mouse to charge a whirlwind. Let go to spin.", 10, 5], "leap": ["Leap", "Right mouse: leap to where you aim and slam down.", 12, 6], "crack": ["Crack the ground", "Right mouse: hit the ground. Rocks burst up in a line ahead of you.", 12, 6],
	"hurl": ["Hurl it", "Right mouse: throw it. It cuts everyone on the way out and back.", 12, 6], "shoulder": ["Shoulder rush", "Right mouse: rush ahead and knock everyone out of your way.", 10, 5],
	"burst": ["Bursting bolt", "Right mouse: a bolt that sticks to an enemy and blows up a moment later.", 12, 6], "zip": ["Zip line", "Right mouse: fire a line and pull yourself to where it lands.", 8, 4], "gas": ["Gas bolt", "Right mouse: a bolt that leaves a cloud of poison.", 12, 8],
	"flash": ["Flash", "Right mouse: a blinding flash where you aim. It stuns enemies.", 14, 9], "hop": ["Jump back", "Right mouse: jump back and shoot three arrows.", 12, 5], "icehop": ["Jump back", "Right mouse: jump back and shoot three. You leave a patch of ice.", 12, 6],
	"rain": ["Arrow rain", "Right mouse: arrows rain down where you aim.", 14, 7], "roll": ["Roll", "Right mouse: roll the way you are moving. Your next three shots are faster.", 8, 4], "snare": ["Set a trap", "Right mouse: set a trap. It bites and holds the first to step on it.", 12, 7],
	"cross": ["Throw both", "Right mouse: throw both at once. They cross over each other.", 12, 5], "twirl": ["Spin both", "Right mouse: both hatchets spin around you and cut anyone close.", 12, 5], "trip": ["Drop a shoe", "Right mouse: leave a trap on the ground. It stuns the first to step on it.", 10, 7],
	"bomb": ["Roll a bomb", "Right mouse: roll a bomb.", 14, 6], "blastjump": ["Blast jump", "Right mouse: fire at your feet. The blast throws you back, out of danger.", 14, 7], "spring": ["Spring away", "Right mouse: bounce away and leave a toadstool that bursts.", 12, 6],
	"wave": ["Push away", "Right mouse: push everything away and break enemy shots.", 10, 6], "firewave": ["Ring of fire", "Right mouse: a ring of fire that pushes enemies away and burns them.", 12, 7], "bog": ["Mud", "Right mouse: a patch of mud where you aim. Enemies get stuck in it.", 12, 8],
	"gust": ["Gust", "Right mouse: a strong wind that blows away everyone ahead of you.", 10, 6], "skullring": ["Circling skulls", "Right mouse: three skulls circle you for 5 seconds and bite enemies.", 14, 9], "mirror": ["Mirror", "Right mouse: for a moment, enemy shots fly back at them.", 12, 8],
	"motes": ["Gather orbs", "Hold right mouse to gather small orbs. Let go to send them.", 3, 4], "bubble": ["Bubble", "Right mouse: a bubble that takes the next hit for you, then pops.", 14, 12], "mines": ["Plant a toadstool", "Right mouse: plant a toadstool that bursts when an enemy comes near.", 10, 5],
	"blink": ["Sand step", "Right mouse: vanish in a puff of sand and come up where you aim.", 12, 5], "embers": ["Circling embers", "Right mouse: embers circle you for 5 seconds and burn enemies.", 14, 9], "nova": ["Freeze", "Right mouse: a ring of frost that freezes everyone close to you.", 14, 9]}
const CHARGE_MANA := {"clover": 8, "leech": 8, "wisps": 8, "heatblade": 10, "prism": 10, "smallsun": 9, "tornado": 9, "reap": 8, "chop": 7, "seeds": 8, "anchor": 8, "bogslam": 9, "bounce": 8, "lance": 8, "obelisk": 9, "shards": 7, "eruption": 10, "geode": 8, "blizzard": 9, "snip": 5, "pounce": 6, "hook": 6, "shells": 6, "venom": 7, "needles": 6, "dervish": 6, "sting": 6, "dive": 6, "firex": 6, "image": 7, "iceslide": 7, "bramble": 7, "harvest": 7, "boarding": 7, "sporeline": 8, "ridethrough": 7, "sunblade": 7, "saw": 6, "fiveblades": 8, "crescent": 7, "lark": 6, "petals": 8, "shoe": 6, "pin": 7, "roots": 8, "hover": 6, "keg": 7, "lantern": 8, "gourd": 7, "haul": 7, "bubble": 7, "gasbolt": 8, "puffball": 8, "cap": 8, "gallop": 6, "scarabs": 7, "splinter": 7, "skulls": 8, "flamethrower": 8, "meteors": 9, "refract": 8, "hail": 8, "bigflake": 8}
const ANSWER := {"meadow": "A parry also heals you.", "forest": "A parry also holds enemies in thorns.", "autumn": "A parry also burns enemies around you.", "coast": "A parry also washes enemies away.", "swamp": "A parry also leaves a cloud of poison.",
	"fungal": "A parry also blinds enemies around you.", "steppe": "A parry also gives you speed and a dash.", "desert": "A parry also stuns enemies with a flash.", "barrens": "A parry also throws bone splinters.", "volcanic": "A parry also sets off a blast.",
	"crystal": "A parry also sends out blades of light.", "tundra": "A parry also freezes enemies around you."}
const SHOOTS := ["crossbow", "bow", "axes", "cannon", "staff", "wand"]      # whose attack is something that flies
const MAGIC := ["staff", "wand"]                                            # whose blows grow with ability damage, as the rest grow with attack

## 1.13.0: which side of the picture (drawn pointing right) a one-sided weapon's edge is on: 1 the lower, -1 the upper; what is not here is the same on
## both. The hero turns it over in the hand (Player.edge_over, HoldPose) so that the edge leads every cut, and faces down at rest.
const EDGE := {"axes": 1, "forest:5": 1, "autumn:0": -1, "coast:0": -1, "volcanic:0": 1, "meadow:1": -1, "forest:1": -1, "forest:0": 1, "forest:2": 1, "autumn:2": -1, "swamp:1": -1, "swamp:2": 1, "steppe:0": 1, "steppe:1": 1, "steppe:2": 1, "desert:0": -1, "desert:2": 1,
	"barrens:0": 1, "barrens:1": -1, "barrens:2": -1, "volcanic:2": 1, "tundra:2": 1, "crystal:2": 1,
	"staff": 1, "autumn:4": 1, "swamp:4": 1, "steppe:4": 1, "cannon": 1, "autumn:5": 1, "volcanic:3": 1}      # 2.0.0: a crook opens, and a lantern hangs, on the side you face; a cannon has its fuse on top      # 1.13.1: a curved knife cuts with its belly, the point swept back; only a sickle, a kukri and claws lead with the point
static func edge(id: String, type: String) -> int: id = DB.bare(id); return int(EDGE.get(id if id != "" else type, 0))

static var _made := {}
static func style(id: String, type: String) -> Dictionary:
	## How the weapon with this id ("" for a crafted one) handles.
	id = DB.bare(id); var key := id if id != "" else type
	if _made.has(key): return _made[key]
	var s: Dictionary = (DB.WEAPONS[type] as Dictionary).duplicate(true); var o: Dictionary = OWN.get(id, {})
	for k in o:
		if k == "shot": s["shot"] = (s.get("shot", {}) as Dictionary).merged(o[k], true)
		else: s[k] = o[k]
	var sp := String(s.special); s["right"] = String(RIGHT[sp][1])
	s["sp_mana"] = float(RIGHT[sp][2]); s["right_cost"] = cost_words(float(RIGHT[sp][2]), float(RIGHT[sp][3]), " an orb" if sp == "motes" else "")
	# 1.13.1: a zone weapon has magic in it, and its charged attack takes mana: CHARGE_MANA. What is made by hand has none, and takes none.
	s["charge"] = (s.charge as Dictionary).duplicate()
	if id != "": s.charge["mana"] = float(CHARGE_MANA.get(String(s.charge.id), 6.0))
	s["heavy_cost"] = cost_words(float(s.charge.get("mana", 0.0)), 0.0)
	if sp in ["guard", "parry"] and ANSWER.has(id.get_slice(":", 0)): s["right"] = ("Right mouse: block or parry. " if sp == "guard" else "Right mouse: parry. ") + String(ANSWER[id.get_slice(":", 0)])
	s["type"] = type; s["id"] = id; _made[key] = s; return s
static func cost_words(m: float, cd: float, each := "") -> String:
	var a := "%d mana%s" % [int(m), each] if m > 0.0 else "No mana"; return a + (", %s s cooldown" % (str(int(cd)) if is_equal_approx(cd, roundf(cd)) else "%.1f" % cd) if cd > 0.0 else "")
static func now() -> Dictionary: return style(G.zw_hand(), String(G.state.player.weapon))
