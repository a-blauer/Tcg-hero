class_name Guide
extends Node2D
## 1.27.0: the gold arrow of the first goals. The player printed his first card and nothing told him where to cut it, or that it then waits in a bin. The arrow
## stands over whatever the line at the left of the screen names (the Card Press, the Finished Cards bin, a Display Case...), or, while that is in another room of the
## shop, over the doorway or the stairs that lead there. After the first sale it is gone: by then the way is known.
##
## Town keeps one and asks it to look round a few times a second (Town._physics_process). What it stands over is read out of the line itself (NAMED), so that the
## two can never say different things.
const NAMED := [["Finished Cards bin", "bin"], ["Card Press", "card_press"], ["Card Cutter", "card_cutter"], ["in a Display Case", "market_stall"], ["Stock hatch", "hatch"], ["Essence Altar", "imbue_altar"], ["Serve the customer", "till"], ["sign by the front door", "sign"], ["Go upstairs", "up"], ["Basement", "cellar"], ["Paper Vat", "paper_mill"], ["Ink Mill", "ink_vat"]]
const LAST := "blank"                # the last goal it helps with (1.29.0: ink too: it was the first sale)
const PICTURE := ["....#######....", "....#hhYYs#....", "....#hhYYs#....", "....#hhYYs#....", "....#hhYYs#....", "#####hhYYs#####", "#hhhhhYYYYssss#", ".#hhhhYYYYsss#.", "..#hhhYYYYss#..", "...#hhYYYYs#...", "....#hYYYs#....", ".....#hYs#.....", "......#Y#......", ".......#......."]
var world: World
var t := 0.0
var over := ""                       # what it stands over ("" when it is not there), for the tests
var foot := Vector2.ZERO             # the point its tip bobs above

func _init(w: World) -> void:
	world = w; z_index = 60; name = "Guide"; visible = false
	var m := CanvasItemMaterial.new(); m.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED; material = m      # as bright at night as at noon

## Test 2: goals that send you to somebody in town, by what the line calls the place: the arrow stands over it out on the square, and the gold mark on the round map is there.
const IN_TOWN := [["Hesper's stall", "market"], ["at the Gilded Hand", "tavern"]]
static func shop_named(w: World, line: String) -> Dictionary:
	for n in IN_TOWN:
		if line.contains(String(n[0])): for s in w.town.signs: if String(s.id) == String(n[1]) and is_instance_valid(s.n): return s
	return {}

static func named(line: String) -> String:
	for n in NAMED: if line.contains(String(n[0])): return String(n[1])
	return ""

func look() -> void:
	## Where it stands now. Only in the shop, only for the first goals, and never over an open window or while the shop is being laid out.
	var was := over; over = ""
	if world.in_shop() and world.player != null and world.hud != null and world.hud.decor == null and not G.state.is_empty() and not G.goal_past(LAST):
		var line := G.goal_now(world.town.queue.size() if not Net.client() else int(not Net.till.is_empty())); var what := named(line)
		if what != "": _stand(what)
	elif world.zone.is_empty() and world.player != null and world.hud != null and not G.state.is_empty() and not G.goal_past(LAST) and world.isle_at(world.player.position) == "city":
		var s := shop_named(world, G.goal_now(0))
		if not s.is_empty(): over = String(s.id); foot = Vector2(s.n.position.x + s.n.size.x / 2.0, s.n.position.y + (-3.0 if s.n.visible else s.n.size.y - 5.0)).round()      # (over its name, while that is up)
	visible = over != ""
	if over != was: t = 0.0
	queue_redraw()

func _room(p: Vector2) -> String:
	if world.upstairs_at(p): return "up"
	return "back" if p.y < float(world.shop_rect().position.y * World.T) - 8.0 else "front"

func _stand(what: String) -> void:
	var T := World.T; var at := Vector2.INF; var spot := Vector2.INF     # its tip, and where the hero would stand for it
	match what:
		"bin": var cb := world.card_bin(); at = Vector2((cb.x + 1) * T, cb.y * T - 34); spot = world.bin_spot()
		"hatch": var sh := world.stock_hatch(); at = Vector2((sh.x + 1) * T, float(world.shop_rect().position.y * T) - 46.0); spot = world.stock_spot()
		"till": spot = world.town.till(); at = spot + Vector2(0, -44)
		"sign": if world.town.sign_node != null and is_instance_valid(world.town.sign_node): at = world.town.sign_node.position + Vector2(0, -16); spot = world.town.sign_node.position
		"cellar": spot = world.cellar_spot(); at = spot + Vector2(0, -58)
		"up": spot = world.up_bed_spot(0); at = spot + Vector2(-12, -34)
		_:
			var near := 1e12
			for b in G.state.buildings:
				if String(b.type) != what: continue
				var n = world.town.nodes.get(int(b.uid))
				if n == null or not is_instance_valid(n): continue
				if what == "market_stall" and G.case_room(b) <= 0: continue      # a case that is full is no use
				var d: float = n.position.distance_squared_to(world.player.position)
				if d < near: near = d; spot = n.position; at = n.position + Vector2(0, float(n.offset.y) - 3.0)
	if spot == Vector2.INF: return
	over = what; var here := _room(world.player.position); var there := _room(spot)
	if here != there:                                                 # in another room: the way there
		var sd := world.staff_door(); var top := float(world.shop_rect().position.y * T)
		if here == "up": over = "stairs"; at = world.up_stair_spot() + Vector2(0, -30)
		elif there == "up" and here == "front": over = "stairs"; at = Vector2((world.bed_stair().x + 1) * T, top - 46.0)
		elif here == "front": over = "door"; at = Vector2((sd.x + 1) * T, top - 46.0)
		else: over = "door"; at = Vector2((sd.x + 1) * T, float(world.back_rect().end.y * T) - 12.0)
	foot = at.round()

func _process(dt: float) -> void:
	if not visible: return
	t += dt; position = foot + Vector2(0, -roundf(3.0 + 3.0 * absf(sin(t * 3.4))))

func _draw() -> void:
	if over == "": return
	var ci := get_canvas_item(); var h := PICTURE.size(); var col := {"#": Color("2a1408"), "h": Color("fff2a8"), "Y": Color("ffcf3f"), "s": Color("e0912a")}
	for y in h:
		for x in 15:
			var c: String = PICTURE[y][x]
			if col.has(c): RenderingServer.canvas_item_add_rect(ci, Rect2(x - 7, y - h, 1, 1), col[c])
