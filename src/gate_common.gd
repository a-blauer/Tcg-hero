class_name GateCommon
extends RefCounted
## 1.10.0: the Gateway Common: the first thing outside the North Gate, and everything a new shop's stations are built from and fed with, laid by hand in
## sight of the wall. West of the road the woodlot, east of it the stone field, and beyond them, either side, a bed of each plant the four inks are ground
## from. A new hero who walks out for five minutes comes home with enough for the Paper Vat, the Ink Mill and a week of cards. Each piece is
## [prop, x, y] in tiles from the gate, north being less. It is there to start a shop with, once: what is taken from it does not grow back (World.once).
const WOODLOT := [["tree_oak0", -9, -9], ["tree_oak1", -13, -8], ["tree_oak0", -17, -10], ["tree_oak1", -11, -13], ["tree_oak0", -15, -14], ["tree_oak0", -20, -14], ["tree_oak1", -8, -17], ["tree_oak0", -12, -18], ["tree_oak1", -17, -18], ["tree_oak0", -21, -19],
	["tree_oak0", -14, -22], ["tree_oak1", -19, -23], ["fallen_log", -10, -11], ["fallen_log", -18, -12], ["stump", -13, -11], ["stump", -15, -16], ["stump", -9, -14], ["stump", -17, -21], ["log_pile", -6, -12], ["chop_block", -7, -10], ["lantern_post", -5, -9],
	["clump_forest_fern", -11, -16], ["clump_forest_fern", -20, -17], ["clump_forest_fern", -18, -17], ["clump_forest_cap", -12, -20], ["clump_meadow_grass", -4, -14], ["clump_meadow_grass", -5, -15], ["clump_meadow_daisy", -3, -15]]
const STONES := [["rock_stone", 9, -8], ["rock_stone", 12, -7], ["rock_moss", 14, -9], ["rock_stone", 11, -11], ["rock_stone", 16, -7], ["rock_moss", 17, -11], ["rock_stone", 13, -13], ["rock_stone", 19, -9], ["rock_moss", 10, -14], ["rock_stone", 16, -14], ["rock_stone", 20, -13],
	["standing_stone", 15, -11], ["cairn", 22, -10], ["cart", 8, -11], ["lantern_post", 7, -8], ["clump_meadow_grass", 9, -15], ["clump_meadow_grass", 7, -14], ["clump_meadow_poppy", 8, -15]]
const HAY := [["bush_green", -4, -20], ["bush_green", -6, -23], ["bush_green", 9, -18], ["bush_green", 20, -17], ["bush_green", -23, -11], ["bench", -4, -6], ["bench", 6, -6]]
const BEDS := [["pig_woad", 12, -21, 0], ["bush_berry", 21, -22, 1], ["pig_marigold", -9, -27, 2], ["pig_soot", 27, -14, 3]]

static func ground(w: World) -> void:
	## Before the roads: the leaf floor of the woodlot, the bare earth of the stone field, and a trodden way off the road to each.
	var g := w.gate_tile()
	w.plan_ell(g + Vector2i(-14, -15), 9.5, 8.0, "forest"); w.plan_ell(g + Vector2i(-18, -20), 5.0, 4.5, "forest")
	w.plan_ell(g + Vector2i(14, -10), 7.5, 4.6, "soil"); w.plan_ell(g + Vector2i(19, -11), 4.0, 3.4, "soil")
	w.plan_ell(g + Vector2i(-5, -10), 3.6, 1.6, "path"); w.plan_ell(g + Vector2i(6, -9), 3.4, 1.5, "path")

static func dress(w: World) -> void:
	## Once the roads are laid, and before anything else grows.
	var g := w.gate_tile(); IslePlan.cur = "meadow common"
	for L in [WOODLOT, STONES, HAY]:
		for p in L:
			for step in [Vector2i.ZERO, Vector2i(signi(int(p[1])), 0), Vector2i(signi(int(p[1])) * 2, 0), Vector2i(0, -1)]:
				var t: Vector2i = g + Vector2i(int(p[1]), int(p[2])) + step
				if Landing._free(w, String(p[0]), t, int(DB.props[p[0]].solid) == 1): IslePlan._put_at(w, String(p[0]), t, 2, true); w.once[t.y * World.N + t.x] = true; break
	var rng := RandomNumberGenerator.new(); rng.seed = 1100
	for b in BEDS:
		var id := String(b[0]); var mid: Vector2i = g + Vector2i(int(b[1]), int(b[2])); var tiles: Array = []; var many := 7 if int(DB.props[id].solid) == 1 or id == "bush_berry" else 11
		for q in IslePlan._patch(rng, many + 5, int(DB.props[id].solid) == 1, id):
			if tiles.size() < many and Landing._free(w, id, mid + q, false) and IslePlan._put_at(w, id, mid + q, 2, true): tiles.append((mid.y + q.y) * World.N + mid.x + q.x); w.once[(mid.y + q.y) * World.N + mid.x + q.x] = true
		if tiles.is_empty(): continue
		var gid := w.gardens.size(); w.gardens.append({"mid": mid, "tiles": tiles, "id": id}); w.pig_patches.append({"biome": "meadow", "tx": mid.x, "ty": mid.y, "ink": int(b[3])})
		for i in tiles: w.garden_of[i] = gid
		w.sites.append({"kind": "garden", "id": id, "ink": int(b[3]), "tx": mid.x, "ty": mid.y, "biome": "meadow", "tiles": tiles, "once": true})
	w.sites.append({"kind": "timber", "id": "tree_oak0", "tx": g.x - 14, "ty": g.y - 15, "biome": "meadow", "name": "Gateway Woodlot", "once": true})
	w.sites.append({"kind": "stone", "id": "rock_stone", "tx": g.x + 14, "ty": g.y - 10, "biome": "meadow", "name": "Gateway Stones", "once": true})
