class_name Mods
extends RefCounted
## 1.12.0: what enemies drop and chests hold is never quite the same piece twice. A weapon or a piece of armor rolls up to three modifiers when it
## drops, and some of it comes as +1 to +5: each level makes the whole piece a little better. (Until now a piece did what its zone's gear did.)
## A piece is written down in its id, after the plain id of what it is: "meadow:0~2~burn.keen" is a Clover Blade +2 that burns and crits more.
## A piece with neither is just "meadow:0". Everything that reads an id goes through DB.bare() first.
const NONE := "~"
const MOST := 3                       # modifiers on one piece
const TOP := 5                        # the highest level
const EACH_W := 0.03                  # what one level adds to a weapon's damage,
const EACH_A := 0.05                  # to a piece of armor's numbers,
const EACH_M := 0.05                  # and to its modifiers

## [what it is called before the piece's name, how it works, how much, how much more for each grade, its words]
##   hit: a chance on hit. do: changes how you fight (G.wmod). stat: a number like any other piece's.
const WEAPON := {
	"burn": ["Burning", "hit", 25.0, 0.0, "%d%% chance on hit to burn"], "poison": ["Venomous", "hit", 25.0, 0.0, "%d%% chance on hit to poison"],
	"chill": ["Chilling", "hit", 30.0, 0.0, "%d%% chance on hit to slow"], "root": ["Freezing", "hit", 12.0, 0.0, "%d%% chance on hit to freeze the enemy in place"],
	"blind": ["Stunning", "hit", 10.0, 0.0, "%d%% chance on hit to stun"], "mark": ["Marking", "hit", 20.0, 0.0, "%d%% chance on hit to mark. Marked enemies take 20%% more damage"],
	"leech": ["Vampiric", "hit", 25.0, 0.0, "%d%% chance on hit to steal health"], "mend": ["Soothing", "hit", 20.0, 0.0, "%d%% chance on hit to heal you a little"],
	"haste": ["Lively", "hit", 25.0, 0.0, "%d%% chance on hit to speed you up"],
	"quick": ["Quick", "do", 8.0, 0.0, "Attacks %d%% faster"], "sharp": ["Sharp", "do", 8.0, 0.0, "Does %d%% more damage"],
	"cruel": ["Cruel", "do", 25.0, 0.0, "Critical hits do %d%% more damage"], "eager": ["Eager", "do", 25.0, 0.0, "Charged attacks are ready %d%% sooner"],
	"brutal": ["Brutal", "do", 20.0, 0.0, "Charged attacks do %d%% more damage"], "slaying": ["Slaying", "do", 18.0, 0.0, "Does %d%% more damage to bosses and leaders"],
	"reaper": ["Merciless", "do", 25.0, 0.0, "Does %d%% more damage to enemies below a third of their health"], "opener": ["Sudden", "do", 25.0, 0.0, "Does %d%% more damage to enemies at full health"],
	"shove": ["Forceful", "do", 50.0, 0.0, "Knocks enemies back %d%% further"], "siphon": ["Siphoning", "do", 6.0, 0.0, "Each kill gives you %d mana"],
	"keen": ["Keen", "stat", 6.0, 0.5, "+%d%% critical", "crit"], "arcane": ["Arcane", "stat", 7.0, 1.0, "+%d%% ability damage", "spell"], "deep": ["Deep", "stat", 12.0, 3.0, "+%d mana", "mana"],
}
const ARMOR := {
	"hearty": ["Hearty", "stat", 5.0, 5.0, "+%d health", "hp"], "sturdy": ["Sturdy", "stat", 1.6, 0.5, "%d%% less damage taken", "def"], "mighty": ["Mighty", "stat", 3.0, 0.7, "+%d%% attack", "atk"],
	"keen": ["Keen", "stat", 2.5, 0.5, "+%d%% critical", "crit"], "fleet": ["Fleet", "stat", 3.0, 0.4, "+%d%% speed", "speed"], "deep": ["Deep", "stat", 8.0, 2.0, "+%d mana", "mana"],
	"clear": ["Clear", "stat", 1.0, 0.0, "+%d mana per second", "regen"], "mending": ["Mending", "stat", 1.0, 0.0, "+%d health per second", "mend"], "arcane": ["Arcane", "stat", 4.0, 0.8, "+%d%% ability damage", "spell"],
	"lucky": ["Lucky", "stat", 3.0, 0.3, "%d%% chance to take no damage from a hit", "luck"], "rich": ["Rich", "stat", 4.0, 0.5, "+%d%% essence from enemies", "essence"],
}
## The powers that used to belong to the zones' armor sets (Knacks.SETS has what they do): key -> [the set it came from, what it is called before a name].
const POWER := {
	"roots": ["Meadowguard", "Rooted"], "fresh": ["Wildflower", "Fresh"], "bramble": ["Thornbark", "Bramble"], "moss": ["Mosswalker", "Mossy"], "reap": ["Harvest", "Reaping"], "decoy": ["Scarecrow", "Decoy"],
	"wave": ["Tideguard", "Wave"], "riptide": ["Driftweave", "Riptide"], "mire": ["Bogiron", "Miry"], "badair": ["Mirefoot", "Foul"], "spore": ["Sporeshell", "Spore"], "buds": ["Glowcap", "Glowing"],
	"racing": ["Windrider", "Racing"], "road": ["Nomad", "Wandering"], "scorch": ["Sunforged", "Scorching"], "unseen": ["Dunecloak", "Unseen"], "shards": ["Bonewall", "Bony"], "devil": ["Dustwalker", "Dusty"],
	"fired": ["Emberplate", "Fiery"], "firewalk": ["Cinderwrap", "Firewalking"], "shell": ["Prismguard", "Crystal"], "split": ["Glimmerweave", "Shining"], "cold": ["Frostbound", "Icy"], "snow": ["Snowstalker", "Snowy"],
}
const FEW_POWERS := 0.3               # how often the first modifier of a piece of armor is one of these

# ------------------------------------------------------------------ reading an id
static func read(id: String) -> Dictionary:
	## {"plus": 0 to 5, "keys": [modifier keys]}
	var q := id.split("~")
	if q.size() < 3: return {"plus": 0, "keys": []}
	var keys := []; var arm := not (":" in q[0])
	for k in q[2].split(".", false): if (has(k, arm)) and not keys.has(k) and keys.size() < MOST: keys.append(k)
	return {"plus": clampi(int(q[1]), 0, TOP), "keys": keys}
static func has(k: String, armor: bool) -> bool: return (ARMOR.has(k) or POWER.has(k)) if armor else WEAPON.has(k)
static func write(base: String, plus: int, keys: Array) -> String: return base if plus <= 0 and keys.is_empty() else "%s~%d~%s" % [base, clampi(plus, 0, TOP), ".".join(keys)]
static func how_much(k: String, armor: bool, grade: float, plus: int) -> float:
	var t: Array = (ARMOR if armor else WEAPON)[k]; return maxf(1.0, roundf((float(t[2]) + float(t[3]) * grade) * (1.0 + EACH_M * plus)))
static func title(name: String, m: Dictionary, armor: bool) -> String:
	## "Burning Clover Blade +2": the first modifier's word, the piece, its level.
	var pre := ""
	if not (m.keys as Array).is_empty(): var k: String = m.keys[0]; pre = String(POWER[k][1] if POWER.has(k) and armor else (ARMOR if armor else WEAPON)[k][0]) + " "
	return pre + name + (" +%d" % int(m.plus) if int(m.plus) > 0 else "")
static func stats(m: Dictionary, armor: bool, grade: float) -> Dictionary:
	## The modifiers that are plain numbers, as a piece's own numbers are written.
	var out := {}
	for k in m.keys:
		if POWER.has(k) and armor: continue
		var t: Array = (ARMOR if armor else WEAPON)[k]
		if String(t[1]) == "stat": out[String(t[5])] = float(out.get(String(t[5]), 0.0)) + how_much(k, armor, grade, int(m.plus))
	return out
static func fights(m: Dictionary, grade: float) -> Dictionary:
	## A weapon's modifiers that do something in a fight: key -> how much.
	var out := {}
	for k in m.keys: if String(WEAPON[k][1]) != "stat": out[k] = how_much(k, false, grade, int(m.plus))
	return out
static func powers(m: Dictionary) -> Array:
	## The powers on a piece of armor, by name.
	var out := []
	for k in m.keys: if POWER.has(k): out.append(String(Knacks.SETS[POWER[k][0]][0]))
	return out
static func lines(id: String) -> Array:
	## What a menu says of a piece's modifiers, one line each (the powers are Knacks.about's to tell).
	var m := read(id); var arm := not (":" in id); var out := []
	if (m.keys as Array).is_empty(): return out
	var d: Dictionary = DB.gear(id) if arm else DB.zone_weapon(id); var g := float(d.get("eq", d.grade))
	for k in m.keys:
		if POWER.has(k) and arm: continue
		out.append(String((ARMOR if arm else WEAPON)[k][4]) % int(how_much(k, arm, g, int(m.plus))))
	return out
static func worth(id: String) -> float:
	## How many times what a plain one fetches when it is sold.
	var m := read(id); return 1.0 + 0.2 * (m.keys as Array).size() + 0.15 * int(m.plus)
static func rank(id: String) -> int:
	## 0 plain to 4: how good a roll this was, for the colour it is shown in.
	var m := read(id); var s: int = (m.keys as Array).size() * 2 + int(m.plus); return 0 if s <= 0 else (1 if s <= 2 else (2 if s <= 4 else (3 if s <= 7 else 4)))

# ------------------------------------------------------------------ rolling one
static func roll(base: String, what := "foe") -> String:
	## One as it drops: from an enemy, a leader, a chest in the open or a hidden one, or a boss (whose are better).
	var fine: float = {"boss": 1.0, "cache": 0.6, "lead": 0.5}.get(what, 0.0); var arm := not (":" in base)
	var r := randf(); var n := 0
	if r < 0.08 + 0.14 * fine: n = 3
	elif r < 0.35 + 0.30 * fine: n = 2
	elif r < 0.82 + 0.18 * fine: n = 1
	var keys := []; var pool: Array = (ARMOR if arm else WEAPON).keys(); pool.shuffle()
	if arm and n > 0 and randf() < FEW_POWERS + 0.2 * fine: keys.append(POWER.keys()[randi() % POWER.size()])
	while keys.size() < n: keys.append(pool.pop_back())
	var plus := 0
	if randf() < 0.32 + 0.28 * fine:
		plus = 1
		while plus < TOP and randf() < 0.40 + 0.08 * fine: plus += 1
	return write(base, plus, keys)

# ------------------------------------------------------------------ gear from before
const WAS := {"meadow": "mend", "forest": "poison", "autumn": "mark", "coast": "chill", "swamp": "poison", "fungal": "blind", "steppe": "haste", "desert": "burn", "barrens": "leech", "volcanic": "burn", "crystal": "mark", "tundra": "root"}
static func keep(id: String) -> String:
	## A piece found before 1.12.0 keeps what it did: its zone's trick, or its set's power, is now its modifier.
	if "~" in id: return id
	if ":" in id: return write(id, 0, [WAS[id.split(":")[0]]]) if WAS.has(id.split(":")[0]) else id
	if DB.gear_no(id) < 100: return id
	var s := String(DB.gear(id).set)
	for k in POWER: if String(POWER[k][0]) == s: return write(id, 0, [k])
	return id
static func keep_all(p: Dictionary) -> void:
	for l in ["zw", "gear", "stored"]: if p.has(l): p[l] = (p[l] as Array).map(func(id): return keep(String(id)) if ":" in String(id) or not DB.WEAPONS.has(String(id).split("_")[0]) else id)
	if p.has("equip"): for sl in p.equip: p.equip[sl] = keep(String(p.equip[sl]))
	if String(p.get("zhand", "")) != "": p["zhand"] = keep(String(p.zhand))
