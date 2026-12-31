class_name Jobs
extends RefCounted
## The pieces of hand work a station offers. Each is a job for the bench: {"title", "game", "uses", "makes", "opts", and optionally
## "note", "can": Callable -> bool, "make": Callable(grade) -> String (does the work's result, and says what came of it)}.
## None of them holds on to a window: a job outlives the menu it was picked from.

static func makes(st: Dictionary) -> Array:
	## What the station turns into what just now, as [uses, makes].
	var d: Dictionary = DB.BUILDINGS[st.type]
	match String(d.kind):
		"prod":
			var uses := {}
			if d.has("in"): uses = d["in"]
			elif d.has("in_any"):
				uses = d.in_any[0]
				for o in d.in_any:
					if G.can_pay(o): uses = o; break
			return [uses, d.out]
		"recipe":
			var rc: Dictionary = d.recipes[clampi(int(st.get("recipe", 0)), 0, d.recipes.size() - 1)]; return [rc["in"], rc.out]
		"paper": return [G.paper_use(st), {"paper": 1}]
		"ink":
			var pg := G.mill_pick(st)
			if pg != "": return [{pg: 1}, {String(DB.PIGMENT[pg][0]): G.ink_yield(pg, st)}]
	return [{}, {}]

static func title(st: Dictionary) -> String: return G.model_name(st) if DB.MODELS.has(st.type) else String(DB.BUILDINGS[st.type].name)

static func hand(st: Dictionary, mk: Array) -> Dictionary:
	## A batch of whatever this station makes, at the bench that suits it.
	var g := "cut"; var o := {}
	match String(st.type):
		"paper_mill": g = "sheet"
		"sleeve_cutter": g = "film"
		"binder_bench": g = "bind"
		"mat_loom": g = "mat"
		"workshop": o = {"stuff": "board"}
		"smelter": g = "smelt"; o = {"metal": String((mk[1] as Dictionary).keys()[0]) if not (mk[1] as Dictionary).is_empty() else "ingot"}      # 0.88.0: the bench shows the ore and the bars of the metal being made
		"tannery": g = "tan"; o = {"leather": String((mk[1] as Dictionary).keys()[0]) if not (mk[1] as Dictionary).is_empty() else "leather"}      # 1.7.2: each region's hide in its own color
		"loom": g = "weave"; o = {"cloth": String((mk[1] as Dictionary).keys()[0]) if not (mk[1] as Dictionary).is_empty() else "cloth"}
		"kitchen": g = "cook"; o = {"in": mk[0], "out": mk[1]}      # 0.88.0: the recipe itself is cooked: its ingredients cut, mixed, cooked and served
		"alchemist": g = "pour"; o = {"pours": 3, "colours": [Color("6ac06a"), Color("8a5ad0"), Color("d05a6a")]}
	var nb := G.batches(st, mk[0])                                    # a bigger machine takes more in at a time, and gives more out
	var job := {"title": title(st), "game": g, "uses": G.times(mk[0], nb), "makes": G.times(mk[1], nb), "opts": o, "again": func() -> Dictionary: return hand(st, mk)}      # 1.7.1: "again" writes the job out afresh for the next piece, so a big machine goes on down to the last batch there is stuff for
	if String(st.type) == "paper_mill":                                # 1.5.0: how well you work decides how many sheets, not how good they are
		job["note"] = "Good work makes two sheets per batch. Great work makes three."
		job["tiers"] = [{"items": {"paper": sheets(0) * nb}}, {"items": {"paper": sheets(1) * nb}}, {"items": {"paper": sheets(2) * nb}}]
		job["make"] = func(grade: int) -> String:
			var n := 0
			for bi in G.batch(st):                                  # a bigger machine pulls more sheets at a time, as far as the pulp goes
				if not Loads.pay(st, mk[0]): break                    # 1.15.0: what is in the machine first, then the stock
				n += sheets(grade) + (1 if randf() < G.perk("double_dip") else 0) + int(G.perk("full_vat"))
			var got: int = G.add_made("paper", n) if n > 0 else 0
			return ("%d sheet%s of paper" % [got, "" if got == 1 else "s"]) if got > 0 else ""
	return job

static func sheets(grade: int) -> int:
	## Sheets a batch of paper by hand gives for rough, good and great work.
	var g := maxi(grade, 1) if G.perk("fine_felt") > 0.0 else grade
	return [1, 2, 3][g] + (int(G.perk("master_felt")) if grade == 2 else 0)
static func inks(grade: int) -> int:
	## How many times a pigment's usual ink grinding by hand gives, for rough, good and great work.
	var g := maxi(grade, 1) if G.perk("fine_sieve") > 0.0 else grade
	return [1, 2, 3][g]

static func ink(st: Dictionary, pig: String) -> Dictionary:
	## Grinding one pigment by hand at the mill. 1.5.0: how well you grind decides how much ink, not how good it is.
	var k := String(DB.PIGMENT[pig][0]); var y := G.ink_yield(pig, st)
	var nb := G.batches(st, {pig: 1}); var more := int(G.perk("master_sieve"))
	return {"title": title(st), "game": "stir", "uses": {pig: nb}, "makes": {k: y * nb}, "again": func() -> Dictionary: return ink(st, pig), "opts": {"kind": "berries", "dark": DB.INK_COL[k], "bit": (DB.INK_COL[k] as Color).lightened(0.3) if k != "ink_k" else Color("5a5660")},
		"note": "Good work makes twice as much ink. Great work makes three times as much.",
		"tiers": [{"items": {k: y * inks(0) * nb}}, {"items": {k: y * inks(1) * nb}}, {"items": {k: (y * inks(2) + more) * nb}}],
		"make": func(grade: int) -> String:
			var got := 0
			for bi in G.batch(st): got += G.grind(st, pig, 0.0, inks(grade), more if grade == 2 else 0)
			return ("%d %s ink" % [got, String(DB.INK_WORD[k])]) if got > 0 else ""}

static func print_run(st: Dictionary) -> Dictionary:
	## A run at the press by hand: the next few proofs, printed as well as you work it.
	var cost := {}; var cards := []
	var cap: int = DB.RUN * G.batch(st)                               # a bigger press prints more at a time
	for e in G.proofs():                                              # the run: the proofs marked to go first, then the oldest, as many as the press has ink for
		if cards.size() >= cap: break
		var ec: Dictionary = G.ink_cost(e.c, st)
		if not G.can_pay(ec): continue
		cards.append(e.c)
		for k in ec: cost[k] = int(cost.get(k, 0)) + int(ec[k])
	if cards.is_empty():
		for e in G.proofs():
			if cards.size() < cap: cards.append(e.c)
	return {"title": title(st), "game": "press", "uses": cost, "makes": {}, "opts": {"cards": cards, "inks": G.run_inks(st)}, "st": st, "extra_of": cost,
		"note": "Prints up to %d cards. Good work adds half a grade of quality, great work a full one." % cap, "gives": "Quality of the cards", "tiers": grade_up(st),
		"can": func() -> bool: return not G.next_proof(st).is_empty(),
		"make": func(grade: int) -> String:
			var n := 0
			for i in cap:
				if G.print_next(st, [0.0, 0.5, 1.0][grade] + G.perk("sharp_eye") + G.perk("master_eye")).is_empty(): break
				n += 1
			return ("%d printed sheet%s, ready to cut" % [n, "" if n == 1 else "s"]) if n > 0 else ""}

static func cut_run(st: Dictionary) -> Dictionary:
	var cards := []; var cap: int = DB.RUN * G.batch(st); var done := []      # 1.24.0: `done`: the cards themselves, for the ticket to show
	for e in G.line_at(1):
		if cards.size() < cap: cards.append(e.c)
	return {"title": title(st), "game": "cut", "uses": {}, "makes": {}, "opts": {"stuff": "cards", "cards": cards}, "extra_of": {"paper": cards.size()},
		"note": "Cuts up to %d cards. Good work adds half a grade of quality, great work a full one." % cap, "gives": "Quality of the cards", "tiers": grade_up(st), "cards": done,
		"can": func() -> bool: return not G.line_at(1).is_empty(),
		"make": func(grade: int) -> String:
			done.clear(); var how := {}
			for i in cap:
				var c := G.cut_next(st, [0.0, 0.5, 1.0][grade] + G.perk("sharp_blade") + G.perk("master_blade") + 0.001)
				if c.is_empty(): break
				done.append(c); how[int(c.q)] = int(how.get(int(c.q), 0)) + 1
			var back := 1 if (not done.is_empty() and randf() < G.perk("offcuts") + G.perk("spare_sheet")) else 0
			if back > 0: G.add("paper", 1)
			if done.is_empty(): return ""
			var ks: Array = how.keys(); ks.sort(); ks.reverse()          # "9 fine cards", or "2 pristine and 7 fine cards" where they came out differently
			return "%s card%s%s" % [" and ".join(ks.map(func(k): return "%d %s" % [int(how[k]), String(DB.QUALITY[int(k)]).to_lower()])), "" if done.size() == 1 else "s", ", and a sheet of paper from the scraps" if back > 0 else ""]}

static func seal(st: Dictionary) -> Dictionary:
	## Sealing a pack by hand: five different Commons and a Rare or better you printed (Packs), and the seam is your own, and a tight one sells.
	var n: int = clampi(Packs.possible(), 1, G.batch(st))              # 1.7.1: the better machines seal two and three packs in a row
	return {"title": title(st), "game": "crimp", "uses": {}, "makes": {}, "opts": {"foil": Color("7a4eb0"), "packs": n},
		"boost": func(share: float) -> void:                           # 1.7.1: great work in a row: the packs just sealed sell for more still
			var bs: Array = G.boosters()
			for i in mini(n, bs.size()): var p: Dictionary = bs[bs.size() - 1 - i]; p["q"] = float(p.get("q", 1.0)) * (1.0 + share)
			G.changed.emit(),
		"note": "Good work adds 10% to the pack's price. Great work adds 20%.", "gives": "What the pack sells for", "tiers": [{"s": "Usual price"}, {"s": "10% more"}, {"s": "20% more"}],
		"can": func() -> bool: return Packs.why() == "",
		"make": func(grade: int) -> String:
			var made := 0; var gold := 0
			for i in n:
				var p := Packs.seal()
				if p.is_empty(): break
				p["q"] = [1.0, 1.1, 1.2][grade]; made += 1; gold += Packs.price(p)
			if made == 0: return ""
			G.changed.emit()
			return ("a booster pack that will sell for %s gold" % Coin.s(gold)) if made == 1 else "%d booster packs that will sell for %s gold in all" % [made, Coin.s(gold)]}

static func restore(st: Dictionary, c: Dictionary) -> Dictionary:
	## 0.88.0: restoring one worn card by hand, on that very card: clean it, flatten it, mend it and touch up its picture.
	var id := int(c.uid); var cost := G.restore_cost()
	var find := func() -> Dictionary: return G.card_any(id)          # 0.90.0: one of yours, or a customer's left for repair
	var keep := func(p: float, h: Dictionary) -> void: _keep(find.call(), p, h)      # 2.0.1: what is done to it stays done, if you leave (HalfDone)
	return {"title": title(st), "game": "restore", "uses": cost, "makes": {}, "opts": {"card": c, "keep": keep}, "extra_of": cost,
		"note": "Good work saves gel and paper. Great work also makes the card grade 8 or better.", "gives": "How the card turns out", "tiers": [{"s": "Restored"}, {"s": "Saves materials", "more": "The card is restored, and you save some of the gel and paper."}, {"s": "Mint condition", "more": "The card comes out in mint condition, and you save even more gel and paper."}],
		"can": func() -> bool: var o: Dictionary = find.call(); return o.get("worn", false) and Loads.can(st, cost),
		"why": func() -> String: var o: Dictionary = find.call(); return "That card is already restored." if not o.get("worn", false) else "Each card needs 1 gel and 1 paper.",
		"make": func(grade: int) -> String:
			var o: Dictionary = find.call()
			if not G.restore_card(o, grade, st): return ""
			if grade >= 2: o["mint"] = true
			var back := {}
			for k in cost:
				var share := float(cost[k]) * float(DB.CRAFT_BACK[grade]) * 2.0; var n := int(floor(share)) + (1 if randf() < share - floor(share) else 0)      # one piece of each: a share is the chance of getting it back
				if n > 0: back[k] = n; G.add(String(k), n)
			var ro := G.repair_of(o)                                    # 0.90.0: a customer's card is theirs
			return ("%s's %s" % [String(ro.name), G.inst_name(o)] if not ro.is_empty() else G.inst_name(o)) + (", restored to mint condition" if grade >= 2 else ", restored") + ("" if back.is_empty() else ". Saved %s" % words(back))}

static func _keep(c: Dictionary, p: float, h: Dictionary) -> void:
	if c.is_empty(): return
	if p <= 0.0 and HalfDone.of(c) <= 0.0 and float(h.get("hold", 0.0)) <= 0.0: c.erase("half")      # looked at, and put down again
	elif p <= 0.0 and HalfDone.of(c) <= 0.0: c["half"] = {"p": 0.0, "by": "", "hold": h.hold}
	else: HalfDone.put(c, p, "you", h)
static func restore_old(st: Dictionary) -> Dictionary:
	## A damaged card out of the ground. What it is has been settled (Foil.next_old), and nothing says so until its dirt is off (WorkRestore).
	var cost := G.restore_cost(); var real := HalfDone.yours_next(); var card := real.duplicate(true); card.merge({"uid": -20 - int(real.no), "old": true, "worn": true}, true)
	var keep := func(p: float, h: Dictionary) -> void: _keep(real, p, h)
	return {"title": title(st), "game": "restore", "uses": cost, "makes": {}, "opts": {"card": card, "keep": keep}, "extra_of": cost,
		"note": "Whatever is under the dirt is yours. Great work makes it grade 8 or better.", "gives": "How the card turns out", "tiers": [{"s": "Restored"}, {"s": "Saves materials", "more": "The card is restored, and you save some of the gel and paper."}, {"s": "Mint condition", "more": "The card comes out in mint condition, and you save even more gel and paper."}],
		"can": func() -> bool: return G.count("old_card") > 0 and Loads.can(st, cost),
		"why": func() -> String: return "You have no damaged cards in stock." if G.count("old_card") <= 0 else "Each card needs 1 gel and 1 paper.",
		"make": func(grade: int) -> String:
			var got := G.restore_old(st, grade, real)
			if got.is_empty(): return ""
			card.erase("worn"); card["mint"] = got.mint; var back := {}
			for k in cost:
				var share := float(cost[k]) * float(DB.CRAFT_BACK[grade]) * 2.0; var n := int(floor(share)) + (1 if randf() < share - floor(share) else 0)
				if n > 0: back[k] = n; G.add(String(k), n)
			return "%s, worth %s gold" % [Foil.called(got), Coin.s(G.card_value(got))] + ("" if back.is_empty() else ". Saved %s" % words(back))}

static func grade_up(st: Dictionary) -> Array:
	## 0.95.0: what each grade of work gives at the press and the knife: the machine's own quality, or better.
	var q := String(DB.QUALITY[clampi(G.tier(st), 1, 5)]).to_lower()
	return [{"s": q.capitalize()}, {"s": "Half a grade up"}, {"s": "A full grade up"}]

static func tiers(job: Dictionary) -> Array:
	## 0.95.0: what rough, good and great work each give, as [{items: {item: n}, s: words}, ...] for the three grades, or [] if the job cannot say.
	## A job that makes stock and does nothing else gives what it makes once, twice or three times over.
	if job.has("tiers"): return job.tiers
	var mk: Dictionary = job.get("makes", {})
	if mk.is_empty() or job.has("make"): return []
	var out := []
	for g in 3: out.append({"items": G.times(mk, int(WorkWindow.GRADES[g][2]))})
	return out

static func by_hand(job: Dictionary) -> String:
	## The small print under a station's "by hand" button: what each grade of work gives, "rough 1, good 2, great 3". "" if the job cannot say.
	var ts := tiers(job)
	if ts.size() < 3: return ""
	var its: Dictionary = ts[0].get("items", {})
	if its.size() != 1: return ""
	var k: String = String(its.keys()[0]); var n := []
	for g in 3: n.append(int((ts[g].get("items", {}) as Dictionary).get(k, 0)))
	return "rough %d, good %d, great %d%s" % [n[0], n[1], n[2], " at +1 grade" if String(ts[2].get("s", "")) != "" else ""]

const COUNT := ["bar", "binder", "playmat", "potion", "meal", "plate", "bowl", "roast", "feast", "card", "log", "shell", "feather", "root", "pear", "yam", "mushroom", "pumpkin", "coconut", "glowcap", "pelt", "scale"]
static func plural(name: String, n: int) -> String:
	## A thing's name for n of them: "3 iron bars", but "3 leather" and "3 cyan ink".
	var last := name.get_slice(" ", name.get_slice_count(" ") - 1).to_lower()
	return name + "s" if n != 1 and last in COUNT else name
static func many(name: String, n: int) -> String:
	## An enemy's name for n of them: "4 Web Lurkers", "6 Toad Witches".
	return name if n == 1 else name + ("es" if name.right(1) in ["s", "x"] or name.right(2) in ["ch", "sh"] else "s")
static func words(d: Dictionary) -> String:
	## "3 iron bars, 2 leather": a count of things in plain words.
	var parts := []
	for k in d: parts.append("%d %s" % [int(d[k]), plural(String(DB.ITEMS[k][0]).to_lower() if DB.ITEMS.has(k) else String(k), int(d[k]))])
	return ", ".join(parts)

static func for_station(st: Dictionary) -> Dictionary:
	## The work you would do if you simply stepped up to this station and set to: {} if it has none.
	match String(DB.BUILDINGS[st.type].kind):
		"paper", "prod", "recipe":
			var mk := makes(st)
			return hand(st, mk) if not (mk[0] as Dictionary).is_empty() else {}
		"ink":
			var pg := G.mill_pick(st)
			return ink(st, pg) if pg != "" else {"none": "You have no pigment to grind."}
		"press": return print_run(st)
		"cut": return cut_run(st)
		"seal": return seal(st)
		"restore":                                                      # 0.88.0: the most valuable worn card first, as a worker would; 0.90.0: customers' cards before your own
			var wc := G.to_restore()
			if wc.is_empty() and G.count("old_card") > 0: return restore_old(st)
			return restore(st, wc[0]) if not wc.is_empty() else {"none": "Nothing to restore. Dig up damaged cards in the basement."}
	return {}
static func why_not(job: Dictionary, st := {}) -> String:
	## Why the work cannot be started at this station, or "".
	if job.is_empty(): return "This station cannot be worked by hand."
	if job.has("none"): return String(job.none)
	if job.has("can") and job.has("why") and not bool(job.can.call()): return String(job.why.call())      # 0.88.0: a job that says why for itself
	if job.has("can"): return "" if bool(job.can.call()) else {"press": G.short_words(job.get("st", {})) if job.has("st") else "Nothing is ready to print. Choose a card first, and check your ink.", "cut": "There are no printed sheets to cut.", "crimp": "You do not have enough spare cards to fill a pack."}.get(String(job.game), "Nothing to work on.")
	return "" if Loads.can(st, job.uses) else "You need %s." % G.cost_words(job.uses)
static func open(hud, st: Dictionary, job: Dictionary) -> bool:
	## Steps up to the bench with this job, if it can be done. Says why not otherwise.
	var why := why_not(job, st)
	if why != "": Sfx.play("error"); G.toast.emit(why, "hammer"); return false
	hud.close_window(false); hud.open(WorkWindow.new(hud, st, job)); return true
