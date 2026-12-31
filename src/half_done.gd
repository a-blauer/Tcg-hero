class_name HalfDone
## 2.0.1: A card that is only half restored keeps what has been done to it, whoever stopped: you, or somebody on the staff. Whoever comes to the table next goes on from there
## ("Have your progress on restoring a card pick up where you left off if you or a worker leave midway through a card").
## It is kept with the card itself: card.half = {p: how far it has come, 0 to 1 (a third for each of the three steps; n: 3 says so, since until 2.1.1 there were four), by: "you" or "staff", whoever was at it last,
##   hold: when it was last in somebody's hands (so nobody takes it from them), h: what your own work left, down to where the dirt still lies (WorkRestore.pack)}.
## A worn card is one of G.state.cards or a customer's order. A damaged one out of the ground is the player's own (player.old_next) or, once a worker has begun it, the table's (b.old).
const FRESH := 40.0                # seconds of the clock: a card last touched this lately is still in somebody's hands
const STAFF := 0.8                 # how well the staff do a step: good work, not great

static func of(c) -> float:
	if not (c is Dictionary and c.get("half") is Dictionary): return 0.0
	return clampf(float(c.half.get("p", 0.0)) * (1.0 if int(c.half.get("n", 4)) == 3 else 4.0 / 3.0), 0.0, 0.995)      # (from when there was a fourth: painting. What was done of the other three still counts)
static func held(c: Dictionary) -> bool:
	## Whether somebody is at work on it by hand just now, here or in a friend's game.
	if c.has("uid") and int(c.uid) == G.restoring: return true
	var h = c.get("half"); return h is Dictionary and float(h.get("hold", -1e9)) > 0.0 and absf(float(G.state.time) - float(h.hold)) < FRESH
static func yours(c: Dictionary) -> bool: return of(c) > 0.0 and String(c.half.get("by", "")) == "you"
static func put(c: Dictionary, p: float, by: String, more := {}) -> void:
	var h: Dictionary = (c.get("half", {}) as Dictionary).duplicate() if c.get("half") is Dictionary else {}
	h["p"] = snappedf(clampf(p, 0.0, 0.995), 0.001); h["n"] = 3; h["by"] = by; h.merge(more, true); c["half"] = h
static func words(c) -> String:
	var p := of(c); return "" if p < 0.01 else "%d%% done" % maxi(1, int(p * 100.0))

# ------------------------------------------------------------------ the staff
static func _tables(but: Dictionary) -> Array: return G.state.buildings.filter(func(b): return String(b.type) == "restoration_table" and int(b.uid) != int(but.get("uid", -1)))
static func _in_hand() -> bool: return G.restoring <= -20              # a damaged card is on this player's bench
static func damaged_free(b := {}) -> int:
	## The damaged cards in stock that nobody has begun, and nobody holds.
	var n: int = G.count("old_card") - int(_in_hand()); var nx = G.state.player.get("old_next")
	if not _in_hand() and nx is Dictionary and of(nx) > 0.0: n -= 1
	for t in _tables({}): if t.get("old") is Dictionary: n -= 1
	return n
static func pick(b: Dictionary) -> Dictionary:
	## What the worker at this table is on: the card they had begun; or the next, customers' cards first, then your own worn ones, then what you dug up. A card you left half done yourself
	## waits for you as long as there is anything else to do. {} for nothing.
	var taken := {}; for t in _tables(b): taken[int(t.get("on_card", -1))] = true
	var wait: Array = G.to_restore().filter(func(c): return not held(c) and not taken.has(int(c.uid)))
	for c in wait: if int(c.uid) == int(b.get("on_card", -1)): return c
	if b.get("old") is Dictionary and G.count("old_card") - int(_in_hand()) > 0: return b.old
	b.erase("old"); b.erase("on_card")
	for c in wait: if not yours(c): b["on_card"] = int(c.uid); return c
	var nx = G.state.player.get("old_next"); var own: bool = nx is Dictionary and not _in_hand()
	if damaged_free(b) > 0:
		if own and of(nx) <= 0.0: G.state.player.erase("old_next"); b["old"] = nx      # (looked at and put down again: that very one)
		else: b["old"] = Foil.old()
		return b.old
	for c in wait: b["on_card"] = int(c.uid); return c
	if own and G.count("old_card") > 0 and of(nx) > 0.0: G.state.player.erase("old_next"); b["old"] = nx; return b.old
	return {}
static func work(b: Dictionary, by: float) -> void:
	## A tick of a worker at a Restoration Table: by, how much of a whole card they do in it.
	var c := pick(b)
	if c.is_empty() or not Loads.can(b, G.restore_cost()): b.prog = of(c); return
	var p := of(c)
	if b.has("twin"): p = maxf(p, 0.99); b.erase("twin")                 # 1.19.0: Big batches: the next is done with it
	p += by; b.prog = minf(p, 1.0)
	if p < 1.0: put(c, p, "staff"); return
	b.prog = 0.0; if Crew.doubles(G.worker_of(b)): b["twin"] = true
	if b.get("old") is Dictionary and is_same(c, b.old):
		b.erase("old"); var got := G.restore_old(b, 1, c)
		if not got.is_empty(): G.news.emit("A damaged card was restored: %s, worth %s gold." % [Foil.called(got), Coin.s(G.card_value(got))], "blank_card")
	else: b.erase("on_card"); G.restore_card(c, 1, b)
static func rest(b: Dictionary) -> void:
	## Nobody is at the table: what they were on lies there as it is.
	if b.get("old") is Dictionary: b.prog = of(b.old); return
	var c: Dictionary = G.card_any(int(b.get("on_card", -1))) if b.has("on_card") else {}; b.prog = of(c) if c.get("worn", false) else 0.0

# ------------------------------------------------------------------ you
static func yours_next() -> Dictionary:
	## The damaged card that comes onto your own bench: the one you had begun; else one a worker has begun, if they are not at it, or there is no other; else a new one.
	var nx = G.state.player.get("old_next")
	if nx is Dictionary and of(nx) > 0.0: return Foil.next_old()
	for t in _tables({}):
		if t.get("old") is Dictionary and (not G.staffed.has(int(t.uid)) or damaged_free() <= 0):
			G.state.player["old_next"] = t.old; t.erase("old"); t.prog = 0.0; break
	return Foil.next_old()
static func damaged_best() -> float:
	## How far the damaged card is that you would get now.
	var nx = G.state.player.get("old_next")
	if nx is Dictionary and of(nx) > 0.0: return of(nx)
	for t in _tables({}): if t.get("old") is Dictionary and (not G.staffed.has(int(t.uid)) or damaged_free() <= 0): return of(t.old)
	return 0.0
