extends RefCounted
# What a day at the counter brings in, in gold, sold three ways: at the first offer, haggled over sensibly by how keen they look, and by a clerk with no upgrades. Run it before and after changing prices:
#   PEEK_DIR=/tmp/x xvfb-run ... godot --path . -- --peek --only=ext --file=$PWD/dev_tools/selling.gd      (a minute and a half)
# 2.2.2, for a shop whose best place is the meadow, forest, coast, fungal, barrens, tundra:  haggled 66 185 1002 2008 7366 15261,  clerk 62 170 878 1728 6314 13168. Of what the cards were worth: haggled 1.07 1.09 1.26 1.30 1.36 1.36.
# 2.3.0 (nobody pays over worth, and cards are worth more by rank: G.RANK_WORTH):            haggled 58 160 938 2249 5781 13751,  clerk 58 160 899 2143 5503 13029. Of worth: 0.87 0.88 0.92 0.92 0.92 0.93, before any card shown across the counter (Wish).
func run(pk):
	G.imbue_only = ""; seed(7); var days := 3; var sets := 12; var new_: bool = "KEEN" in G.get_script().get_script_constant_map()
	get_script().set_meta("clerk", 0.88 if new_ else 1.0); print("HARV ", "new" if new_ else "old")
	for n in [0, 1, 3, 5, 8, 11]:
		var s := {"n": 0, "tick": 0.0, "open": 0.0, "hag": 0.0, "clerk": 0.0, "full": 0, "people": 0, "none": 0, "kinds": {}}; var r := {"have": []}
		for k in sets:
			pk._know260(n, r); pk._shop260(n, false); _days(pk, n, k, days, s)
		var dd := float(days * sets)
		print("HARV %-8s people %4.0f none %3.0f%% | sold %4.1f a day | worth %7.0f  first offer %7.0f  haggled %7.0f  clerk %7.0f | of worth: %.2f %.2f %.2f | %s" % [DB.ZONE_ORDER[n], s.people / dd, 100.0 * s.none / s.people, s.n / dd, s.tick / dd, s.open / dd, s.hag / dd, s.clerk / dd, s.open / s.tick, s.hag / s.tick, s.clerk / s.tick, ""])
	G.gap_scale = 1.0; pk.get_tree().quit()
func _days(pk, n: int, set_i: int, days: int, s: Dictionary) -> void:
	var people := int(round(G.customers_per_day())); var rep0: int = G.state.rep; var room: int = pk.ECON.shelf[n]
	for d in days + 2:
		G.state.day = 100 * (n + 1) + 20 * set_i + d; G.state["today"] = {}; G.market_day(); var on: bool = d >= 2
		for key in Buyers.plan(maxi(0, int(room * 2.1) - G.state.cards.size())): var c := G.key_card(String(key)); c.merge({"uid": G.uid(), "stall": false, "show": false, "mint": false, "q": pk.ECON.made[n], "day0": int(G.state.day)}, true); G.state.cards.append(c)
		pk._shelve260(room)
		for i in people:
			var who := G.roll_patron(); var kind := String(who.kind); var came := Buyers.came(kind); var purse := Buyers.roll(kind, came)
			if on: s.people += 1
			var pick := G.customer_pick("", kind, String(who.isle), purse, came)
			if pick.is_empty(): if on: s.none += 1
			if pick.is_empty(): continue
			if randf() > G.buy_chance(kind, bool(pick.exact)): pick.card.erase("held"); continue
			var also: Array = G.customer_also(pick.card, kind, String(who.isle), 1.0, purse - int(pick.price), came)
			var c := {"card": pick.card, "price": pick.price, "exact": pick.exact, "fond": false, "kind": kind, "also": also, "goods": [], "who": {"loyal": 10, "id": 1, "kind": kind, "taste": "zone:none", "v": "friendly"}}
			if on:
				var worth := 0.0
				for q in G.lot_cards(c): worth += float(G.ticket(q))
				var cl := 0.0
				for q in [pick] + also: cl += float(q.price) * get_script().get_meta("clerk")
				G.haggle_setup(c); s.open += G.lot_price(c) / 10.0; s.tick += worth / 10.0; s.clerk += cl / 10.0; s.n += G.lot_cards(c).size()
				var m := G.haggle_mood(c); var asks: Array = G.haggle_asks(c)
				if not asks.is_empty():
					var at: int = mini(asks.size() - 1, {"keen": 2, "interested": 1, "lukewarm": 0}[m]) if "KEEN" in G.get_script().get_script_constant_map() else {"keen": 1, "interested": 0, "lukewarm": 0}[m]
					for t in 3:
						var out: Dictionary = G.haggle_ask(c, int(asks[at]))
						if String(out.res) in ["deal", "final", "gone"]: break
						at = maxi(0, at - 1); asks = G.haggle_asks(c)
						if asks.is_empty(): break
						at = mini(at, asks.size() - 1)
				s.hag += G.lot_price(c) / 10.0
			for q in [pick] + also: G.ring_up(q.card, int(q.price), kind, false); G.state.rep = rep0
			pk._shelve260(room)
