extends RefCounted
## What a shop takes in a day if it prints only Commons, only Rares, Rares and up, or a mix: same shop, same customers, same shelf.
const WAYS := [["mix of all", [0, 1, 2, 3, 4]], ["only Commons", [0]], ["C and U", [0, 1]], ["only Rares", [2]], ["Rare and up", [2, 3, 4]]]
func run(pk) -> void:
	G.imbue_only = ""; randomize(); await pk.wait(0.2); var sets := 4; var days := 4
	for n in [0, 1, 3, 5, 8, 11]:
		for wy in WAYS:
			var r := {"sold": 0, "gold": 0.0, "by": [0.0, 0.0, 0.0, 0.0, 0.0], "sealed": 0, "pg": 0.0, "crowd": 0, "none": 0, "buys": 0, "have": [], "wait": [0.0, 0.0, 0.0, 0.0, 0.0], "n": [0, 0, 0, 0, 0]}; var ink := 0.0; var nk := 0; var forms := 0
			for k in sets:
				seed(1000 * n + k); pk._know260(n, r)
				for sp in G.state.printed: for v in 5: if not v in wy[1]: G.state.printed[sp][v] = false
				for id in G.state.found_spells.keys(): if not G.spell_rarity(String(id)) in wy[1]: G.state.found_spells.erase(id)
				forms += G.reprint_forms().size(); var press := {"type": "card_press", "lvl": 1, "uid": -5}
				for key in Buyers.plan(20): var ic: Dictionary = G.ink_cost(G.key_card(String(key)), press); nk += 1; for q in ic: ink += float(ic[q])
				pk._shop260(n, false); pk._days260(n, k, days, false, r)
			var dd := float(days * sets)
			print("HARV layer %2d  %-13s knows %3d | visitors %3.0f  found nothing %3.0f%%  buy %3.0f%% | cards sold a day %5.0f  each %5.1f | gold a day %6.0f | ink a card %.1f" % [n, wy[0], forms / sets, r.crowd / dd, 100.0 * r.none / maxf(1.0, r.crowd), 100.0 * r.buys / maxf(1.0, r.crowd), r.sold / dd, r.gold / maxf(1.0, r.sold), r.gold / dd, ink / maxf(1.0, nk)])
			if wy[0] == "mix of all": print("HARV           sold a day: %s | days in the shop before it sells: %s" % [", ".join(range(5).map(func(v): return "%s %.1f" % ["CUREM"[v], r.n[v] / dd])), ", ".join(range(5).map(func(v): return "%s %.1f" % ["CUREM"[v], r.wait[v] / maxf(1.0, r.n[v])]))])
	print("HARV done"); pk.get_tree().quit()
