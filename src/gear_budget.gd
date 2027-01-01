class_name GearBudget
## 1.4.0: what the hero's gear is worth, by one rule for every piece, so a piece that is worth too little or too much for its grade stands
## out (tests/smoke.gd checks them; tests/balance.gd writes docs/gear_ledger.md).
##
## A piece's worth is the sum of its stats, each counted in points of health: what one point of the stat is worth to a hero around the
## middle of the game. The rules:
##   - crafted gear is worth more at every grade, in every slot, and costs more to make;
##   - a zone's piece is worth 95-135% of the crafted piece of the grade its zone stands beside (zone gear is found, so a little better;
##     the band is wide because the first zones' small numbers are rounded to whole points);
##   - a zone's light piece is worth 75-130% of its heavy piece in the same slot (light pieces trade health for crit and speed);
##   - a charm is worth 80-125% of the crafted helm of its grade (the two slots weigh the same: DB.GEAR_WEIGHT);
##   - weapons hit harder at every grade, and a zone weapon sits between the crafted grades around its zone's;
##   - each model of a machine turns out more an hour (its batch times its speed) and costs more to fit.

const WORTH := {"hp": 1.0, "def": 2.5, "atk": 2.5, "crit": 2.0, "speed": 2.5, "mana": 0.5, "regen": 6.0, "mend": 8.0, "luck": 3.0, "essence": 1.5,
	"spell": 2.0, "steal": 6.0}

static func worth(stats: Dictionary) -> float:
	var v := 0.0
	for k in stats: v += float(stats[k]) * float(WORTH.get(String(k), 1.0))
	return v

static func crafted(slot: String, g: float) -> float:
	## The worth of a crafted piece at grade g, between grades as a straight line.
	var lo := clampi(int(floor(g)), 1, 6); var hi := mini(lo + 1, 6); var a := worth(DB.gear("%s_%d" % [slot, lo]).stats); var b := worth(DB.gear("%s_%d" % [slot, hi]).stats)
	return lerpf(a, b, clampf(g - lo, 0.0, 1.0))

static func problems() -> Array:
	var out := []
	for slot in ["head", "body", "hands", "feet", "charm"]:
		for g in range(2, 7):
			var a := DB.gear("%s_%d" % [slot, g - 1]); var b := DB.gear("%s_%d" % [slot, g])
			if worth(b.stats) <= worth(a.stats): out.append("%s: grade %d is worth no more than grade %d" % [slot, g, g - 1])
			if slot != "charm" and int(b.cost.get("gold", 0)) < int(a.cost.get("gold", 0)): out.append("%s: grade %d costs less gold than grade %d" % [slot, g, g - 1])
	for slot in DB.GEAR_KIND:                                          # 2.2.0: whatever the ability on a piece, it is worth about the same
		for g in [1, 2, 4, 6, 100, 106, 122]:
			var plain := worth(DB.gear("%s_%d" % [slot, g]).stats)
			for a in Abil.SLOTS[slot]:
				var r := worth(DB.gear(Abil.put("%s_%d" % [slot, g], String(a))).stats) / plain
				if r < 0.78 or r > 1.28: out.append("%s_%d with %s: worth %d%% of a plain one" % [slot, g, a, int(round(100.0 * r))])
	for g in range(1, 7):
		var c := worth(DB.gear("charm_%d" % g).stats) / worth(DB.gear("head_%d" % g).stats)
		if c < 0.8 or c > 1.25: out.append("charm %d: worth %.0f%% of the helm of its grade" % [g, 100.0 * c])
	for zi in DB.ZONE_ORDER.size():
		for slot in ["head", "body", "hands", "feet"]:
			var heavy := worth(DB.gear("%s_%d" % [slot, 100 + zi * 2]).stats); var light := worth(DB.gear("%s_%d" % [slot, 101 + zi * 2]).stats)
			var base := crafted(slot, float(DB.ZONE_GRADE[zi]))
			if heavy / base < 0.95 or heavy / base > 1.35: out.append("%s %s (heavy): worth %.0f%% of the crafted piece beside it" % [DB.ZONE_ORDER[zi], slot, 100.0 * heavy / base])
			if light / heavy < 0.75 or light / heavy > 1.3: out.append("%s %s: the light piece is worth %.0f%% of the heavy one" % [DB.ZONE_ORDER[zi], slot, 100.0 * light / heavy])
	for type in DB.WEAPON_ORDER:
		for g in range(2, 7):
			if float(DB.weapon(type, g).dmg) <= float(DB.weapon(type, g - 1).dmg): out.append("%s: grade %d hits no harder than grade %d" % [type, g, g - 1])
	for zone in DB.ZONE_ORDER:
		for k in (DB.ZONE_WEAPONS[zone] as Array).size():
			var zw := DB.zone_weapon("%s:%d" % [zone, k]); var eq: float = DB.ZONE_GRADE[DB.ZONE_ORDER.find(zone)]
			var lo := float(DB.weapon(String(zw.type), clampi(int(floor(eq)), 1, 6)).dmg); var hi := float(DB.weapon(String(zw.type), clampi(int(ceil(eq)), 1, 6)).dmg)
			if float(zw.dmg) < lo or float(zw.dmg) > hi * 1.15: out.append("%s: hits %.0f, outside its grades' %.0f-%.0f" % [String(zw.name), float(zw.dmg), lo, hi])
	for st in DB.MODEL_BATCH:
		for t in range(2, (DB.MODEL_BATCH[st] as Array).size() + 1):
			var a2: float = float(DB.MODEL_BATCH[st][t - 2]) * float(DB.TIER_SPEED[t - 1]); var b2: float = float(DB.MODEL_BATCH[st][t - 1]) * float(DB.TIER_SPEED[t])
			if b2 <= a2: out.append("%s: model %d turns out no more an hour than model %d" % [st, t, t - 1])
		for t in range(3, 6 if DB.MODEL_GOLD.has(st) else 4):
			if DB.model_gold(st, t) <= DB.model_gold(st, t - 1): out.append("%s: model %d costs no more than model %d" % [st, t, t - 1])
	return out
