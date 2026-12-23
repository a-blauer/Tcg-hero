class_name Landing
extends RefCounted
## 1.9.0: the thirty-six blimp landings, each a place of its own. A zone's three are of three makes (art_src/art190_docks.py paints them): 0 the Landing, a
## boarded stage with a tall mast; 1 the West Field, a mound with the blimp pegged down; 2 the East Field, a stair tower. What is trodden round each is
## laid by ground(), and what its people have left standing there by dress(), by hand: every piece is [prop, x, y], in tiles from the middle of the yard.
## The dock stands on x -1 to 2, y -2 to -1, and the hero boards just below it: keep x -3 to 4 clear.

## What the yard is trodden to, and what the corner where the goods stand is laid with.
const FLOOR := {"meadow": ["path", "soil"], "forest": ["soil", "path"], "autumn": ["path", "soil"], "coast": ["sand", "path"], "swamp": ["soil", "path"], "fungal": ["soil", "path"],
	"steppe": ["path", "soil"], "desert": ["ruin_floor", "path"], "barrens": ["soil", "ruin_floor"], "volcanic": ["ruin_floor", "soil"], "crystal": ["ruin_floor", "path"], "tundra": ["path", "soil"]}
const YARD := {
	"meadow": [
		[["wagon", -6, -1], ["stook", -8, 0], ["hay_bale", -8, 2], ["hay_bale", -6, 2], ["lantern_post", 5, 2], ["bench", 7, 3], ["barrel", 6, -1], ["crate", 7, -1], ["sacks", 7, 0], ["flower_y", 8, 2], ["flower_w", -4, 3]],
		[["apple_crates", 6, -1], ["cart", 7, 1], ["sacks", 5, 0], ["lantern_post", -5, 2], ["bench", -6, 3], ["laundry", -7, -1], ["planter", -8, 1], ["flower_r", -4, 3], ["flower_r", 5, 3], ["flower_y", 6, 4]],
		[["scarecrow_post", -6, -2], ["cabbages", -8, 0], ["cabbages", -7, 0], ["cabbages", -6, 0], ["cabbages", -5, 0], ["cabbages", -8, 1], ["cabbages", -7, 1], ["cabbages", -6, 1], ["fence", -8, 3], ["fence", -7, 3], ["fence", -6, 3], ["lantern_post", -4, 3], ["barrel_stack", 6, 0], ["bench", 6, 3]]],
	"forest": [
		[["log_pile", 7, 0], ["chop_block", -6, 1], ["stump", -7, 2], ["lantern_post", -5, 3], ["bench_log", 6, 3], ["fern", 8, 2], ["fern", -8, 0]],
		[["lumber_stack", -7, 0], ["lantern_post", -5, 3], ["saw_bench", 7, 1], ["stump", 6, 3], ["stump", 8, 3], ["crate", 5, -1], ["mushrooms", -7, 2], ["fern", -8, 3]],
		[["tent_forest", -7, 0], ["campfire", -5, 2], ["bench_log", -7, 3], ["crates2", 6, 0], ["barrel", 7, 1], ["lantern_post", 5, 3], ["fern", 8, 2], ["mushrooms", 7, 3]]],
	"autumn": [
		[["pumpkin_pile", -7, 0], ["pumpkin", -8, 2], ["pumpkin", -6, 2], ["pumpkin", -5, 1], ["barrel_stack", 7, 0], ["lantern_post", 5, 2], ["bench", 7, 3], ["grass_russet", -7, 3], ["grass_russet", 8, 2]],
		[["cider_press", 7, 0], ["apple_crates", 6, 2], ["barrel", 8, 2], ["barrel", 5, 0], ["bench", -6, 3], ["lantern_post", -5, 2], ["planter", -7, 1], ["grass_russet", -8, 2], ["grass_russet", 5, 3]],
		[["scarecrow_post", -6, -2], ["stook", -8, -1], ["stook", -8, 1], ["stook", -6, 1], ["stook", -7, 3], ["wagon", 7, 1], ["sacks", 5, 0], ["lantern_post", 5, 3], ["pumpkin", 7, 3], ["pumpkin", 8, 3]]],
	"coast": [
		[["fish_rack", 7, 0], ["crate", 5, 0], ["barrel", 6, 2], ["anchor", -5, 1], ["rowboat", -7, 3], ["driftwood", -7, 0], ["lantern_post", 5, 3], ["shell", -5, 3], ["seagrass", 8, 3]],
		[["cannon", 7, 0], ["cannon", 7, 2], ["crates2", 5, 0], ["anchor", -7, 0], ["lantern_post", -5, 2], ["bench", -6, 3], ["barrel", -8, 1], ["shell", 5, 3], ["seagrass", 8, 3]],
		[["tent_coast", -7, 0], ["campfire", -5, 2], ["driftwood", -7, 3], ["fish_rack", 6, 0], ["barrel_stack", 8, 1], ["lantern_post", 5, 3], ["shell", -5, 4], ["shell", 7, 3], ["seagrass", -8, 2]]],
	"swamp": [
		[["eel_trap", -6, 0], ["eel_trap", -7, 1], ["barrel", -5, 1], ["reeds_rush", -8, 2], ["reeds_rush", -7, 3], ["bottle_tree", 7, 0], ["lantern_post", 5, 2], ["bench", 7, 3], ["reeds", 8, 2]],
		[["cauldron", 7, 0], ["pots", 5, 0], ["pots", 6, 2], ["bottle_tree", -7, 0], ["bottle_tree", -5, 2], ["lantern_post", 5, 3], ["reeds_rush", -8, 2], ["reeds", -7, 3], ["reeds", 8, 3]],
		[["rack_swamp", -7, 0], ["eel_trap", -5, 1], ["rowboat", -7, 3], ["crates2", 6, 0], ["barrel", 7, 1], ["lantern_post", 5, 3], ["reeds_rush", 8, 2], ["reeds_rush", 7, 3], ["bush_swamp", -8, 2]]],
	"fungal": [
		[["cap_basket", 6, 0], ["cap_basket", 7, 1], ["crate", 5, 0], ["shroom_lamp", -5, 2], ["shroom_lamp", 5, 3], ["bench", -7, 3], ["glowshrooms", -7, 1], ["mushrooms", -8, 2], ["mushrooms", 8, 3], ["flower_glow", -6, 1]],
		[["spore_bed", 7, 1], ["cap_basket", 5, 0], ["cap_basket", 6, 3], ["shroom_lamp", -5, 2], ["shroom_lamp", -8, 0], ["glowshrooms", -7, 2], ["glowshrooms", -6, 3], ["mushrooms", 8, 3], ["flower_glow", -7, 0]],
		[["tent_fungal", -7, 0], ["shroom_lamp", -5, 2], ["pots", -8, 2], ["bench_log", -7, 3], ["cauldron", 7, 0], ["cap_basket", 5, 0], ["shroom_lamp", 5, 3], ["glowshrooms", 7, 2], ["mushrooms", 8, 2], ["flower_glow", 6, 3]]],
	"steppe": [
		[["saddle_rail", 7, 0], ["saddle_rail", 7, 2], ["hay_bale", 5, 0], ["banner_steppe", -5, 2], ["rug_red", -7, 1], ["pots", -8, -1], ["bench", -7, 3], ["lantern_post", 5, 3], ["drygrass", 8, 3]],
		[["tent_steppe", 7, 0], ["campfire", 5, 2], ["rug_hide", 7, 3], ["tail_standard", -7, 0], ["tail_standard", -5, 2], ["pots", -8, 1], ["sacks", -7, 2], ["drygrass", -8, 3], ["drygrass", 8, 2]],
		[["war_drum", -7, 0], ["banner_steppe", -5, 1], ["banner_steppe", -8, 2], ["bench_log", -7, 3], ["wagon", 7, 0], ["hay_bale", 6, 2], ["hay_bale", 8, 2], ["lantern_post", 5, 3], ["drygrass", -5, 3]]],
	"desert": [
		[["stall_desert", -7, 0], ["water_jars", -5, 0], ["rug_blue", -7, 2], ["urn", -8, 3], ["brazier", 5, 2], ["crates2", 6, 0], ["sacks", 7, 1], ["bench", 7, 3], ["cactus", 8, -1]],
		[["tent_desert", 7, 0], ["rug_red", 7, 2], ["water_jars", 5, 0], ["urn", 8, 3], ["brazier", -5, 2], ["cactus", -7, 0], ["cactus", -8, 2], ["bench", -6, 3]],
		[["pillar_desert", -8, -1], ["pillar_desert", -6, -1], ["pillar_desert", -8, 2], ["urn", -6, 1], ["urn", -7, 3], ["cart", 7, 0], ["water_jars", 6, 2], ["water_jars", 7, 2], ["brazier", 5, 3], ["cactus", -5, 3]]],
	"barrens": [
		[["bone_cart", -7, 0], ["skull_pole", -5, 2], ["bones", -7, 2], ["bone_pile", 7, 0], ["crate", 5, 0], ["lantern_post", 5, 3], ["bench", 7, 3], ["skull", 8, 2]],
		[["tent_barrens", 7, 0], ["campfire", 5, 2], ["bone_pile", 7, 3], ["pillar_barrens", -7, 0], ["pillar_barrens", -5, 2], ["skull", -7, 2], ["bones", -8, 3], ["crate", 5, -1]],
		[["skull_heap", -6, 0], ["skull_heap", -8, 1], ["skull_pole", -5, 3], ["bones", -7, 3], ["crates2", 6, 0], ["barrel", 7, 1], ["cart", 8, 2], ["lantern_post", 5, 3], ["skull", 6, 3]]],
	"volcanic": [
		[["anvil_block", -6, 0], ["slag_heap", -7, 1], ["brazier", -5, 2], ["barrel", -8, 2], ["minecart", 7, 0], ["slag_heap", 6, 2], ["brazier", 5, 3], ["crate", 5, 0]],
		[["claim_stake", -7, 0], ["slag_heap", -6, 2], ["slag_heap", -8, 2], ["brazier", -5, 3], ["minecart", 6, 0], ["minecart", 7, 2], ["crates2", 8, 0], ["brazier", 5, 3]],
		[["winch", -7, 0], ["chain_post", -5, 2], ["chain_post", -8, 2], ["slag_heap", -7, 3], ["anvil_block", 6, 0], ["barrel_stack", 8, 1], ["brazier", 5, 3], ["vent", 7, 3]]],
	"crystal": [
		[["crystal_heap", 7, 0], ["crate", 5, 0], ["crystal_p", 6, 2], ["lamp", 5, 3], ["lamp", -5, 2], ["bench", -7, 3], ["crystal_c", -7, 0], ["flower_glow", -8, 2], ["flower_glow", 8, 3]],
		[["sluice", 7, 1], ["crystal_heap", 6, 3], ["crates2", 5, 0], ["lamp", -5, 2], ["crystal_c", -7, 0], ["crystal_c", -8, 2], ["bench", -6, 3], ["flower_glow", 8, 3]],
		[["crystal_p", -6, -1], ["crystal_c", -8, 0], ["crystal_p", -8, 2], ["crystal_c", -6, 3], ["lamp", -5, 1], ["minecart", 7, 0], ["crystal_heap", 7, 2], ["lamp", 5, 3], ["barrel", 5, 0]]],
	"tundra": [
		[["sled_tundra", -7, 0], ["sacks", -5, 0], ["barrel", -8, 2], ["lantern_post", -5, 2], ["hide_line", 7, 1], ["bench", 7, 3], ["frostgrass", 5, 3], ["frostgrass", -7, 3]],
		[["tent_tundra", 7, 0], ["campfire", 5, 2], ["bench_log", 7, 3], ["log_sled", -7, 0], ["log_sled", -6, 2], ["lantern_post", -5, 3], ["icespike", -8, 3], ["frostgrass", 8, 2]],
		[["ice_hole", -7, 1], ["fish_rack", -6, -1], ["barrel", -8, 0], ["crates2", -5, 1], ["bench", -7, 3], ["bonfire", 7, 1], ["sled_tundra", 7, 3], ["lantern_post", 5, 3], ["icespike", 8, -1]]],
}

static func ground(w: World, site: Vector2i, b: String, si: int) -> void:
	## The yard: open land, and the ground worn round the dock in a shape that suits how it is boarded and where the goods stand.
	w.plan_ell(site, 9.0, 7.0, "land"); w.plan_clear(site, 9, 7)
	var f: Array = FLOOR.get(b, ["path", "soil"]); var s := -1 if (w.order.find(b) % 2 == 0) else 1
	match si:
		0:                                                          # a broad apron before the stage, and a track along to where the goods stand
			w.plan_ell(site + Vector2i(6, 1), 3.0, 2.2, f[1]); w.plan_ell(site + Vector2i(-6, 1), 3.2, 2.4, f[1])
			w.plan_ell(site + Vector2i(1, 0), 5.0, 2.6, f[0]); w.plan_ell(site + Vector2i(1, 2), 3.4, 2.2, f[0])
		1:                                                          # a ring trodden round the mound
			w.plan_ell(site + Vector2i(6, 1), 3.4, 3.0, f[1])
			w.plan_ell(site + Vector2i(0, -1), 4.4, 3.8, f[0]); w.plan_ell(site + Vector2i(-4, 2), 2.2, 1.6, f[0])
		_:                                                          # the foot of the stair, and two worn corners with a path between them
			w.plan_ell(site + Vector2i(-6, 0), 3.4, 2.8, f[1]); w.plan_ell(site + Vector2i(6, 1), 2.6, 2.2, f[0])
			w.plan_ell(site + Vector2i(0, 1), 4.6, 1.7, f[0]); w.plan_ell(site + Vector2i(s, 4), 1.6, 2.4, f[0])
	for y in range(-6, 7):                                           # and nothing grows on it, whoever dresses the zone (IslePlan._put_at)
		for x in range(-8, 9):
			if (x / 8.5) * (x / 8.5) + (y / 6.5) * (y / 6.5) <= 1.0: w.pads[(site.y + y) * World.N + site.x + x] = true

static func dress(w: World) -> void:
	## Once the roads are laid: what stands in each yard. A piece the road needs the room of steps outward, or is left out.
	for b in YARD:
		for si in 3:
			var key: String = b if si == 0 else "%s#%d" % [b, si]
			if not w.stations.has(key): continue
			var site: Vector2i = (w.stations[key] as Vector2i) + Vector2i(1, 2)
			for p in YARD[b][si]:
				var solid := IslePlan._solid_prop(String(p[0])); var out := signi(int(p[1]))
				for step in ([[0, 0], [out, 0], [0, 1], [out, 1], [0, -1]] if solid else [[0, 0]]):
					var t := site + Vector2i(int(p[1]) + int(step[0]), int(p[2]) + int(step[1]))
					if _free(w, String(p[0]), t, solid): IslePlan._put_at(w, String(p[0]), t, 2, true); break

static func _free(w: World, id: String, t: Vector2i, solid: bool) -> bool:
	var m: Dictionary = DB.props.get(id, {}); var half := 0
	if m.is_empty(): return false
	if solid: half = maxi(1, int(ceil(float(m.w) / 32.0)))
	for dy in range(-1 if solid else 0, 2 if solid else 1):
		for dx in range(-half, half + 1):
			var q := t + Vector2i(dx, dy)
			if w.plan_hit(q, ["road"]): return false
			if dy == 0 and (w.solid_extra.has(q.y * World.N + q.x) or not w._land(q) or w.plan_wet(q)): return false
	return not w.placed.has(t.y * World.N + t.x)
