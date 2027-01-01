class_name Town
extends Node2D
## Player buildings, the eight trading towns, townsfolk, and anything you can walk up to and use.

const T := DB.TILE
var world
var nodes := {}            # building uid -> Sprite2D
var things := []           # interactables: {pos, r, text, cb}
var placing := ""
var ghost: Sprite2D
var boost_uid := 0
var sim_t := 0.0
var folk: Array = []
var moving := {}           # the building being carried to a new spot, if any
var room: ShopRoom
var front: ShopFront        # 0.90.0: the shop's windows, its doorway and the street outside them
var facade: Sprite2D
var customers := []         # people in the shop right now, buying
var cust_t := 5.0
var walkers := []           # people out in the city square
var haunts := []            # where they go: shop doors, benches, the fountain, their own front doors
var keepers := []           # the shopkeepers, each by their own door
var signs := []             # the name over each shop, shown as you come near
var pigeons := []
var far_folk := []          # people on the streets beyond the barriers
var glow: CityGlow          # 0.92.0: the lit windows after dark (src/city_glow.gd)
var chimneys := []          # 0.92.0: where each chimney's smoke rises, in world pixels: for the ambient-life work (smoke, sparks)
var chimney_lit := []       # 0.92.0 (ambient): whether the house under each of those is lit (someone is home): Ambient draws smoke from those
var homes_at := []          # 0.92.0: the houses in sight as CityPlan.houses() placed them, for their doorsteps and yards
var bits := []              # 0.92.0: what stands round the doors and yards: [prop, tile] (for the tests)

var paid_t := 0.0                        # while what somebody paid and said is still rising over the counter, whoever is next keeps their own name and price to themselves
const AFTER_GOLD := 0.62              # 2.1.0: seconds from the gold somebody paid to what they say: the bubble comes when the number has gone
const PAID_UP := Vector2(0, -46)         # how far over somebody's feet the gold they paid rises: clear of what they say below it ("Thank you!"), which it used to lie on

func _ready() -> void:
	ghost = Sprite2D.new(); ghost.centered = false; ghost.visible = false; ghost.z_index = 60; add_child(ghost)
	G.changed.connect(relook); G.opened_up.connect(_opened_up)

func counter() -> Dictionary:
	for b in G.state.buildings:
		if b.type == "town_hall": return b
	return {}
func hall_center() -> Vector2i:
	## The tile customers stand on at the counter: the middle of the side it faces.
	var b := counter()
	if b.is_empty(): return Vector2i(int(G.state.hall[0]) + 2, int(G.state.hall[1]) + 1)
	return world.tile_of(front_pos(b, 0.5))

# ------------------------------------------------------------------ fixtures can face four ways
var place_rot := 0
func fx(b: Dictionary) -> Dictionary: return DB.fix(String(b.type), int(b.get("rot", 0)), int(b.get("lvl", 1)))
var running := {}          # station uid -> it is being worked: its machine is moving
var _prog := {}; var _anim_t := 0.0; var _anim_f := 0
var _seen := {}            # 0.88.0: station uid -> when (seconds) its work last got anywhere
var _pace := {}            # 0.88.0: station uid -> how fast it is going, as the station's own speed (1.0 for a plain model, one hand, fed)
var _nfr := {}             # 0.88.0: "type@lvl" -> how many frames its machine has
const FRAME_T := 0.13      # 0.88.0: how long one frame of a working machine is shown at plain speed: one stroke of the work in about a second
func _watch() -> void:
	## After each tick of the stations: which of them got anywhere, and how fast. 0.88.0: a machine is kept running for a moment after its last
	## step, so in a joiner's game (where the host's progress arrives when it arrives) it runs steadily rather than stopping and starting.
	var now := Time.get_ticks_msec() / 1000.0; var mine := hand_uid()
	for b in G.state.buildings:
		var id := int(b.uid); var p := float(b.get("prog", 0.0))
		if _prog.has(id) and p != float(_prog[id]) and b.get("on", true):
			var gap := now - float(_seen.get(id, now - 0.25)); var step := p - float(_prog[id]); var d: Dictionary = DB.BUILDINGS.get(String(b.type), {})
			if step > 0.0 and gap > 0.01 and d.has("rate"): _pace[id] = lerpf(float(_pace.get(id, 1.0)), step / minf(gap, 1.0) * float(d.rate) * float(DB.PACE.station), 0.5)
			_seen[id] = now
		_prog[id] = p
		running[id] = now - float(_seen.get(id, -99.0)) < 0.7 or id == mine or _peer_works(id) or String(b.type) == "imbue_altar"      # 1.0.3: the altar's card floats and its motes rise whether anyone is at it or not
func hand_uid() -> int:
	## 0.88.0: the station this player is working by hand right now (its work window is open), or -1. Sent to the others with the avatar.
	var h = world.hud if world != null else null
	if h == null or not (h.window is WorkWindow) or not is_instance_valid(h.window): return -1
	var st: Dictionary = h.window.b
	return int(st.get("uid", -1)) if DB.BUILDINGS.has(String(st.get("type", ""))) else -1
func _peer_works(id: int) -> bool:
	## 0.88.0: someone playing with us has this station's work window open: it runs in everyone's game.
	for pid in Net.peers:
		var av = Net.peers[pid].get("av", {})
		if av is Dictionary and int(av.get("ws", -1)) == id: return true
	return false
func machine_frames(type: String, lvl: int) -> int:
	var k := "%s@%d" % [type, lvl]
	if not _nfr.has(k): _nfr[k] = DB.frames(type, lvl)
	return int(_nfr[k])
func _animate(dt: float) -> void:
	## A machine that is working moves; one that is waiting for a hand or for something to work on stands still.
	## 0.88.0: each machine goes through its own frames, as fast as its work goes (a better model or a hungry hand shows), and a machine that
	## stops finishes the stroke it is in and comes to rest on its first frame. Each frame keeps its own foot on the floor: frames are not all
	## the same height (a lever up is taller than a lever down), and drawing them all from the first frame's height made the whole machine bob.
	_anim_t += dt
	if _anim_t < 0.05: return
	var step := _anim_t; _anim_t = 0.0; _anim_f += 1
	for b in G.state.buildings:
		var id := int(b.uid); var n: Sprite2D = nodes.get(id)
		if n == null or not is_instance_valid(n): continue
		var lv := int(b.get("lvl", 1)); var fr: int = machine_frames(String(b.type), lv)
		var on: bool = running.get(id, false)
		if n.has_meta("smoke"): (n.get_meta("smoke") as CPUParticles2D).emitting = on
		if fr <= 1: continue
		var ph := float(n.get_meta("ph", 0.0)); var f := int(ph) % fr
		if on or f != 0:
			ph += step / (FRAME_T / clampf(sqrt(float(_pace.get(id, 1.0))), 0.6, 1.8)); f = int(ph) % fr
			if not on and f == 0: ph = 0.0
			n.set_meta("ph", fmod(ph, float(fr)))
		if n.has_meta("fire"): _fire(b, n, on, f)
		if int(n.get_meta("fr", 0)) != f:
			var t := DB.fixture_tex(b.type, int(b.get("rot", 0)), lv, f); n.texture = t; n.offset.y = -t.region.size.y + 2; n.set_meta("fr", f)
func _fire(b: Dictionary, n: Sprite2D, on: bool, f: int) -> void:
	## 0.88.0: the glow in the mouth of a working firebox. The smelter's flares as its bellows blow (frames 2 to 4 are the squeeze).
	var g: Sprite2D = n.get_meta("fire"); g.visible = on; g.position.x = 8.5 if n.flip_h else -8.5
	if not on: return
	var hot: bool = String(b.type) == "smelter" and f >= 2 and f <= 4
	g.modulate.a = (0.85 if hot else 0.45) + randf() * 0.15; g.scale = Vector2(0.11, 0.05) * (1.35 if hot else 1.0)
func relook() -> void:
	## A station that has had a better model fitted is drawn as that machine from now on.
	for b in G.state.buildings:
		var n: Sprite2D = nodes.get(int(b.uid))
		if n == null or not is_instance_valid(n) or int(n.get_meta("lvl", 1)) == int(b.get("lvl", 1)): continue
		var d := fx(b); n.set_meta("fr", 0); n.set_meta("ph", 0.0); n.texture = DB.fixture_tex(b.type, int(b.get("rot", 0)), int(b.get("lvl", 1))); n.offset = Vector2(-int(d.w) / 2, -int(d.h) + 2); n.set_meta("lvl", int(b.get("lvl", 1)))
		n.scale = Vector2(1.12, 0.9); create_tween().tween_property(n, "scale", Vector2.ONE, 0.25).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)   # the new machine is set down
		var lt := fix_light(n, d)                                      # 0.92.0: and it gives off its own light, from where it glows (a master's lamp, a range's ovens)
		if lt != null or n.has_meta("light"):
			if n.has_meta("light"): n.get_meta("light").queue_free(); n.remove_meta("light")
			if lt != null: n.set_meta("light", lt)
func rect_of(b: Dictionary) -> Rect2i:
	var d := fx(b); return Rect2i(int(b.tx), int(b.ty), 1, 1) if DB.BUILDINGS[b.type].get("drag", false) else Rect2i(int(b.tx), int(b.ty), int(d.tw), int(d.th))
func mid_of(b: Dictionary) -> Vector2:
	var d := fx(b); return Vector2((int(b.tx) + int(d.tw) / 2.0) * T, (int(b.ty) + int(d.th) / 2.0) * T)
func front_pos(b: Dictionary, gap := 0.6) -> Vector2:
	## A spot on the floor on the side the fixture faces, `gap` tiles clear of it. A negative gap gives the spot behind it.
	var d := fx(b); var r := posmod(int(b.get("rot", 0)), 4); var dir := Vector2(DB.FACE[r])
	var half: float = (int(d.th) if r % 2 == 0 else int(d.tw)) / 2.0
	return mid_of(b) + dir * (half + absf(gap)) * T * signf(gap)
func front_cells(r: Rect2i, rot: int) -> Array:
	## The row of tiles right in front of a footprint.
	var out := []
	match posmod(rot, 4):
		0:
			for x in range(r.position.x, r.end.x): out.append(Vector2i(x, r.end.y))
		2:
			for x in range(r.position.x, r.end.x): out.append(Vector2i(x, r.position.y - 1))
		1:
			for y in range(r.position.y, r.end.y): out.append(Vector2i(r.position.x - 1, y))
		3:
			for y in range(r.position.y, r.end.y): out.append(Vector2i(r.end.x, y))
	return out
func _free_floor(p: Vector2) -> bool:
	var t: Vector2i = world.tile_of(p)
	return world.shop_side(t) in ["front", "back"] and world.solid[t.y * World.N + t.x] & 4 == 0
func near_hall(p: Vector2) -> bool: return world.in_shop() or (world.zone.is_empty() and world.isle_at(p) == "city")      # at home: in the shop or out in its city

func near_any_town(t: Vector2i, r: int) -> bool:
	for b in world.centers:
		if Vector2(t - world.centers[b]).length() < r: return true
	for b in world.stations:
		if Vector2(t - world.stations[b]).length() < r: return true
	return false

func build_all() -> void:
	if glow == null or not is_instance_valid(glow): glow = CityGlow.new(); glow.name = "CityGlow"; world.add_child(glow)      # 0.92.0
	for b in DB.BIOMES:
		var c: Vector2i = world.centers[b]
		# the zones are wild country: nothing stands in them but a blimp station, to be found. Trade is done at home, in the city.
		for si in world.zone_stations(b): _dock(b, si)                # 1.5.0: three stations to a zone
	_dock("vault")                                                      # 1.2.0: the tournaments moved into town (the Champions' Hall): nothing flies to the old isle, and nobody is on it
	_dock("home"); _build_city()
	room = ShopRoom.new(); room.world = world; room.z_index = -10; world.add_child(room)
	front = ShopFront.new(); front.world = world; world.add_child(front); front.rebuild()
	Decor.world_ref = world                                            # 0.90.0: appeal needs to know which room a piece stands in
	for b in G.state.buildings: _add_node(b)
	migrate93(); keep_street()                                         # 0.93.0
	_spawn_folk(); _place_mentor()

func _dress(id: String, t: Vector2i, lit := false) -> Sprite2D:
	## One piece of the city: a house front, a lamp, a tree. Nothing here can be used; it is there to walk among.
	var d: Dictionary = DB.batlas[id]
	var s := Sprite2D.new(); s.texture = DB.building_tex(id); s.centered = false; s.offset = Vector2(-int(d.w) / 2, -int(d.h) + 2)
	s.position = Vector2((t.x + int(d.tw) / 2.0) * T, (t.y + int(d.th)) * T); world.ents.add_child(s); s.add_child(Atmosphere.shadow(s.texture, s.offset))
	_solid(Rect2i(t.x, t.y, int(d.tw), int(d.th)), true)
	if lit: Lighting.spot(world.light_root, "window", s.position + Vector2(0, -4), 0.9); s.set_meta("lit", true)      # 0.92.0: a lit house throws a small warm pool in front of it, not a street's worth (round 2: a little smaller)
	_lights_of(s, d)
	if d.has("glass") and glow != null: glow.add(s, id, lit)                                 # 0.92.0: its panes glow after dark
	return s

func _lights_of(s: Sprite2D, d: Dictionary) -> void:
	## 0.92.0: lights a picture names for itself: a forge's hearth, an essence jar, a beacon or a lantern ("light": [[x, y, kind]], "lamp": [x, y] or [[x, y]]).
	for l in d.get("light", []): Lighting.spot(world.light_root, String(l[2]), s.position + Vector2(float(l[0]), float(l[1])), 0.8)
	var lamps: Array = d.get("lamp", [])
	if not lamps.is_empty() and not (lamps[0] is Array): lamps = [lamps]
	for l in lamps: Lighting.spot(world.light_root, "lamp", s.position + Vector2(float(l[0]), float(l[1])), 0.55)

func _build_city() -> void:
	## Inkhaven: a city of streets, of which you walk the middle. Your shop stands on the north side of the square; round the
	## square and along the streets off it are the shops you deal with, each turned to face the street it stands on. Every street
	## out of the quarter is closed a little way along, and the town carries on past the barrier, block after block.
	var c: Vector2i = world.centers["city"]; var taken: Array = [Rect2i(-6, -13, 12, 8), Rect2i(18, -11, 6, 5), DB.GRAND_HALL_SITE]      # your own shop, and the blimp mooring
	for lid in DB.LOT_SITES: taken.append(Rect2i(int(DB.LOT_SITES[lid][0]), int(DB.LOT_SITES[lid][1]), 4, 2))      # the six properties on Mill Row
	for id in DB.SHOP_ORDER:
		var site: Array = CityPlan.SITES[id]; var d: Dictionary = DB.batlas[site[0]]; var stall: bool = String(site[0]).begins_with("npc_stall")
		var s := _dress(String(site[0]), c + Vector2i(int(site[1]), int(site[2])), not stall); taken.append(Rect2i(int(site[1]), int(site[2]), int(d.tw), int(d.th)))
		var side: String = "r" if String(site[0]).ends_with("_r") else ("l" if String(site[0]).ends_with("_l") else "")
		var door: Vector2 = s.position + (Vector2(22, -2) if side == "r" else (Vector2(-22, -2) if side == "l" else Vector2(int(d.get("dx", 0)), 5)))      # 0.85.0: a door that is not in the middle says where it is
		if not stall: _chimney(s, d)
		_open_shop(id, s, d, door, stall, side)
		if DB.BOARDS.has(id): _add_board(id, Vector2((c.x + int(DB.BOARD_AT[id][0])) * T + 8, (c.y + int(DB.BOARD_AT[id][1])) * T + 12))      # spread over the quarter, not bunched on the square
	var gs: Rect2i = DB.GRAND_HALL_SITE                               # the Grand Card Hall, or the lot where it will stand (GrandHall)
	grand = Sprite2D.new(); grand.centered = false; grand.position = Vector2((c.x + gs.position.x + gs.size.x / 2.0) * T, (c.y + gs.end.y) * T - 14.0); world.ents.add_child(grand)      # its feet: the row its walls stand on; the steps come out over the plaza
	if glow != null: glow.add_file(grand, "world/grand_hall_%d" % GrandHall.stage(), true)      # 0.92.0
	grand_sync()
	for k in 4: haunts.append({"pos": grand.position + Vector2([-70, -34, 40, 78][k], 40 + (k % 2) * 10), "face": "up", "home": false, "kind": "bench"})      # people stop on the plaza to look up at it
	for lot in DB.LOTS: _add_lot(String(lot.id))
	for h in CityPlan.houses():
		taken.append(Rect2i(int(h.tx), int(h.ty), int(h.tw), int(h.th)))
		homes_at.append(h)
		var s := _dress(String(h.id), c + Vector2i(int(h.tx), int(h.ty)), (int(h.tx) * 7 + int(h.ty) * 13 + 70) % 10 < (6 if h.face == "b" else 8)); var d: Dictionary = DB.batlas[h.id]      # 0.92.0: lit or not by where it stands, so every player sees the same windows lit
		if randf() < 0.6: _chimney(s, d)
		var inside: bool = CityPlan.WALK.grow(-2).encloses(Rect2i(int(h.tx), int(h.ty), int(h.tw), int(h.th)))
		if inside and h.face in ["f", "l", "r"]: haunts.append({"pos": house_door(s, d, String(h.face)), "face": "up" if h.face == "f" else "side", "home": true, "house": String(h.id), "door": s.position + (Vector2(float(d.door[0]), float(d.door[1])) if d.has("door") else Vector2.ZERO)})      # 0.88.0: at the door as it is drawn
	built = taken.duplicate()                                              # 1.1.0: every building's ground, so nothing tall is stood in front of one
	Fences.town_begin(c, CityPlan.DECOR)
	for it in CityPlan.DECOR:                                              # 1.7.0: every tree, bench, fence and barrel of the town, each set down by hand (art_src/town_plan.py)
		if DB.props.has(it[0]): _prop(String(it[0]), c + Vector2i(it[1], it[2]), it[3], it[4], bool(it[5])); taken.append(Rect2i(it[1], it[2], it[3], it[4]))
	_clutter(c, taken)                                                     # 0.92.0: the city lived in
	# 0.92.8: the whole walled city is open to walk: no barriers at the quarter's street ends and no unseen walls round it or along Gate Street
	for side in [-3, 3]:
		if DB.props.has("lamp"): _prop("lamp", c + Vector2i(World.GATE_DX + side, World.WALL_DY + 3), 1, 1)
		if DB.props.has("banner_meadow") and not DB.batlas.has("north_gate"): _prop("banner_meadow", c + Vector2i(World.GATE_DX + side, World.WALL_DY - 1), 1, 1)
	if DB.batlas.has("north_gate"):                                        # 0.92.0: the gatehouse: its towers stand on the wall either side, the arch over the way
		var gd: Dictionary = DB.batlas["north_gate"]; var gt := Sprite2D.new(); gt.texture = DB.building_tex("north_gate"); gt.centered = false
		gt.offset = Vector2(-int(gd.w) / 2, -int(gd.h) + 2); gt.position = Vector2((c.x + World.GATE_DX + 0.5) * T, (c.y + World.WALL_DY + 2) * T); world.ents.add_child(gt)
		gt.add_child(Atmosphere.shadow(gt.texture, gt.offset)); _lights_of(gt, gd)
		var bars := Sprite2D.new(); bars.texture = DB.atlas("world/props", Rect2(int(DB.props["dgate"].x) + 8, int(DB.props["dgate"].y) + 8, 40, 34)); bars.centered = false; bars.offset = Vector2(-20, -36); bars.scale = Vector2(1, 1); bars.position = gt.position + Vector2(0, -1); world.ents.add_child(bars)      # the dig test: its bars are down
	# people going up and down the lanes and tracks, about their day
	var tracks: Array = CityPlan.plan().roads.filter(func(r): return (r.p as Array).size() >= 5)
	for i in 14:
		var s := Sprite2D.new(); s.texture = DB.t("actors/villager_" + DB.TOWNSFOLK[i % DB.TOWNSFOLK.size()]); s.hframes = 17; s.vframes = Looks.ROWS; s.offset = Vector2(0, -17); Looks.vary(s, s.texture.resource_path, fmod(i * 0.31, 1.0))
		var rd: Dictionary = tracks[i % tracks.size()]; var pts := PackedVector2Array()
		for v in CityPlan.line_of(rd.p, 1.5): pts.append((Vector2(c) + v + Vector2(0.5, 0.5)) * T)
		var at := randi() % pts.size(); s.position = pts[at]; world.ents.add_child(s); far_folk.append({"n": s, "pts": pts, "i": at, "to_b": randf() < 0.5, "t": randf() * 4.0, "speed": randf_range(22.0, 34.0)})
	facade = _dress(front_id(), c + Vector2i(-3, -8), true); _front()
	things.append({"pos": world.shop_door() + Vector2(0, -6), "r": 26.0, "wide": 22.0, "text": "Enter %s" % G.state.town_name, "cb": func(): DoorFade.go(world, world.enter_shop), "shop": true})
	for k in [-62.0, -40.0, 42.0, 60.0]: haunts.append({"pos": world.shop_door() + Vector2(k, 2), "face": "up", "home": false, "kind": "window"})      # looking in at your windows
	for i in 35:
		var s := Sprite2D.new(); s.texture = DB.t("actors/villager_" + DB.TOWNSFOLK[i % DB.TOWNSFOLK.size()]); s.hframes = 17; s.vframes = Looks.ROWS; s.offset = Vector2(0, -17)
		var child: bool = i >= 28; if child: s.texture = DB.t(Looks.child(i))      # 0.92.0: children are drawn as children
		Looks.vary(s, s.texture.resource_path, fmod(i * 0.173, 1.0) if i % 3 > 0 else -1.0)
		var h: Dictionary = haunts[randi() % haunts.size()]; s.position = h.pos + Vector2(randf_range(-12, 12), randf_range(0, 10)); world.ents.add_child(s)
		var bub := Speech.tag(); bub.position = Vector2(-24, -56); bub.visible = false; s.add_child(bub)      # 1.17.0: what they call to each other, in a bubble (it hung in the air as bare letters)
		walkers.append({"n": s, "goal": s.position, "wait": randf_range(0, 4), "t": randf() * 5.0, "speed": randf_range(52.0, 66.0) if child else randf_range(24.0, 38.0), "child": child, "name": String(DB.names(Looks.fem(s.texture.resource_path), true)[(i * 7 + 3) % DB.names(Looks.fem(s.texture.resource_path), true).size()]), "bub": bub, "face": "front", "night": i % 5 == 0, "said": 0})
	var bird := Image.create(6, 5, false, Image.FORMAT_RGBA8)                                   # pigeons on the square: they scatter when you walk through them
	for px in [[1, 2, "8a8e9a"], [2, 2, "9aa0ac"], [3, 2, "9aa0ac"], [2, 1, "9aa0ac"], [3, 1, "b0b6c0"], [4, 1, "8a8e9a"], [4, 0, "6a6e7a"], [5, 1, "e8a040"], [0, 3, "6a6e7a"], [1, 3, "7a7e8a"], [2, 3, "c0704a"], [3, 4, "c0704a"]]: bird.set_pixel(px[0], px[1], Color(px[2]))
	var btex := ImageTexture.create_from_image(bird); var pfr: Array = Ambient.frames("life_pigeon")      # 0.92.0 (ambient): drawn in the new style, with frames to flap (art_src/art92_ambient_life.py)
	for i in 9:
		var bs := Sprite2D.new(); bs.texture = btex; bs.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST; bs.offset = Vector2(0, -2); bs.position = Vector2((c.x + randf_range(-8, 8)) * T, (c.y + randf_range(-2, 6)) * T); world.ents.add_child(bs)
		if pfr.size() == 6: bs.texture = pfr[0]; bs.centered = false; bs.offset = Vector2(-4, -6); bs.set_meta("frames", pfr)
		pigeons.append({"n": bs, "t": randf() * 3.0, "home": bs.position, "up": 0.0, "v": Vector2.ZERO})
	_busy_things()

var built: Array = []          # 1.1.0: the ground every building of the city stands on (Rect2i, in tiles from the square's middle)
func tall_of(id: String) -> int:
	## How many tiles of what stands behind it a thing hides: a tree four, a lamp or a banner two, anything low none.
	if not DB.props.has(id): return 0
	var h := int(DB.props[id].h); return 4 if h >= 44 else (2 if h >= 26 else 0)
func hides(t: Vector2i, tall: int) -> bool:
	## Whether something that tall, stood on this tile, would be in front of a building: on the few rows before its wall, across its width.
	if tall <= 0: return false
	for r0 in built:
		var r: Rect2i = r0
		if t.x >= r.position.x - 1 and t.x <= r.end.x and t.y >= r.end.y and t.y < r.end.y + tall: return true
	return false

func _prop(id: String, tl: Vector2i, tw: int, th: int, solid := true) -> Sprite2D:
	## A lamp, a tree, a bench: something that stands in the street and is in the way.
	var fs := Fences.town_prop(world, id, tl)                           # 1.18.0: the farms' fences
	if fs != null:
		if solid: _solid(Rect2i(tl.x, tl.y, tw, th), true)
		return fs
	var m: Dictionary = DB.props[id]
	var ps := Sprite2D.new(); ps.texture = DB.prop_tex(id); ps.centered = false; ps.offset = Vector2(-int(m.w) / 2, -int(m.h) + 2); ps.position = Vector2((tl.x + tw / 2.0) * T, (tl.y + th) * T); world.ents.add_child(ps)
	if solid: _solid(Rect2i(tl.x, tl.y, tw, th), true)
	if id == "lamp": Lighting.spot(world.light_root, "street_lamp", ps.position + Vector2(0, -2))      # 0.92.0: a street lamp: a small bright pool round its foot, its glow at its head (round 2), the street between lamps stays blue
	for l in m.get("lamps", []): Lighting.spot(world.light_root, "lamp", ps.position + Vector2(float(l[0]), float(l[1])), 0.8)      # 0.92.0: lamps drawn as part of a prop (the big fountain's)
	if id in ["fountain", "fountain_square", "bench", "well"] and CityPlan.WALK.grow(-2).has_point(tl - world.centers["city"]): _place_to_be(id, ps)
	return ps

func _place_to_be(id: String, ps: Sprite2D) -> void:
	## Where people spend a while: two seats to a bench, a place to stand before the well, four round the fountain.
	if id == "bench":
		for k in 2: haunts.append({"pos": ps.position + Vector2(-8 + 16 * k, 9), "face": "front", "home": false, "kind": "bench", "seat": ps.position + Vector2(-7 + 14 * k, 1)})
	elif id == "well": haunts.append({"pos": ps.position + Vector2(-4, 9), "face": "up", "home": false, "kind": "fountain"})
	else:
		var hw := float(DB.props[id].w) / 2.0
		for q in [[-hw * 0.5, 10, "up"], [hw * 0.5, 10, "up"], [-hw - 9, -4, "side"], [hw + 9, -4, "side"]]: haunts.append({"pos": ps.position + Vector2(q[0], q[1]), "face": q[2], "home": false, "kind": "fountain", "door": ps.position})

## 0.92.0: what stands outside each shop (nothing round the two stalls on the square itself: nine tenths of it stays open floor)
const CLUTTER := {"bakery": ["sacks", "chalkboard"], "tavern": ["cart", "barrel"], "smith": ["crates2", "barrel"], "apoth": ["pots", "planter"],
	"outfit": ["chalkboard", "pots"], "exchange": ["planter", "planter"], "guild": ["planter", "planter"], "rival": ["chalkboard", "pots"]}
const CLUTTER_W := {"cart": 2, "laundry": 3}
func _clutter(c: Vector2i, taken: Array) -> void:
	## 0.92.0: the city lived in: sacks and a chalk board by the bakery door, a cart at the tavern, crates at the smith's, planters either side
	## of the guild's and the Exchange's doors, flower pots and a cat on a doorstep, washing on a line in a back yard. Each stands against a
	## wall, beside a door and never before it, at a corner or in a yard; never in a lane (on paving only where it is wide: the square and the
	## forecourts before the shops), never on a tile something already stands on.
	var doors := []
	for id in CityPlan.SITES:
		var st: Array = CityPlan.SITES[id]; var d: Dictionary = DB.batlas[st[0]]
		doors.append(Vector2i(int(st[1]) + int(d.tw) / 2 + int(float(d.get("dx", 0)) / T), int(st[2]) + int(d.th)))
	var ok := func(t: Vector2i, w: int) -> bool:
		for k in w:
			var q := t + Vector2i(k, 0)
			if not CityPlan.WALK.grow(-2).has_point(q): return false
			if CityPlan.street(q.x, q.y) and not CityPlan.PLAZA.grow(-2).has_point(q) and not Rect2i(-12, -6, 24, 1).has_point(q) and not Rect2i(2, 17, 10, 3).has_point(q): return false
			for dr in doors:
				if absi(q.x - dr.x) <= 1 and q.y >= dr.y and q.y <= dr.y + 2: return false
			for tk in taken:
				if (tk as Rect2i).has_point(q): return false
			if world.blocked(Vector2((c.x + q.x + 0.5) * T, (c.y + q.y + 0.5) * T), false): return false
		return true
	var put := func(id: String, spots: Array) -> void:
		if not DB.props.has(id): return
		var w: int = int(CLUTTER_W.get(id, 1))
		for t in spots:
			if ok.call(t, w): _prop(id, c + t, w, 1); taken.append(Rect2i(t.x, t.y, w, 1)); bits.append([id, t]); return
	for id in CLUTTER:
		if not CityPlan.SITES.has(id): continue
		var st: Array = CityPlan.SITES[id]; var d: Dictionary = DB.batlas[st[0]]; var x0 := int(st[1]); var y0 := int(st[2]); var tw := int(d.tw); var th := int(d.th)
		var dx: int = x0 + tw / 2 + int(float(d.get("dx", 0)) / T)
		var spots := [Vector2i(dx - 3, y0 + th), Vector2i(dx + 2, y0 + th), Vector2i(x0, y0 + th), Vector2i(x0 + tw - 1, y0 + th), Vector2i(x0 - 1, y0 + th - 1), Vector2i(x0 + tw, y0 + th - 1), Vector2i(x0 - 1, y0 + th - 2), Vector2i(x0 + tw, y0 + th - 2)]
		for item in CLUTTER[id]: put.call(String(item), spots)
	for h in homes_at:                                                        # the houses of the quarter: a doorstep, a corner, a yard
		var tx := int(h.tx); var ty := int(h.ty); var tw := int(h.tw); var th := int(h.th)
		if not CityPlan.WALK.grow(-2).encloses(Rect2i(tx, ty, tw, th)): continue
		var k: int = absi(tx * 31 + ty * 17) % 7
		match String(h.face):
			"f": put.call(["pots", "cat", "sacks", "barrel", "pots", "crates2", ""][k], [Vector2i(tx - 1, ty + th - 1), Vector2i(tx + tw, ty + th - 1)])
			"b":
				if k % 2 == 0: put.call("laundry", [Vector2i(tx, ty + th + 1), Vector2i(tx + 1, ty + th + 1)])
				else: put.call(["pots", "cart", "crates2", "sacks"][k % 4], [Vector2i(tx, ty + th), Vector2i(tx + tw - 1, ty + th)])
			_: put.call(["pots", "cat", "barrel", "pots", "sacks", "", "pots"][k], [Vector2i(tx + (0 if h.face == "r" else tw - 1), ty + th), Vector2i(tx + 1, ty + th)])

func _watchman(i: int) -> void:
	G.toast.emit("Watchman: %s" % ["This street is closed. Residents only.", "Only delivery carts past this point. Everything you need is on the square.", "Residents only past this point. The square is back the way you came.", "This district is closed until the festival."][i % 4], "house"); Sfx.play("ui_click")

func house_door(s: Sprite2D, d: Dictionary, face: String) -> Vector2:
	## 0.88.0: where someone stands to go in at a house's door: the spot the art was drawn with (out on the lane for a house end-on to it,
	## on the street before a front door), or as near as an older picture allows.
	if d.has("stand"): return s.position + Vector2(float(d.stand[0]), float(d.stand[1]))
	return s.position + (Vector2(31 if face == "r" else -31, -5) if face in ["l", "r"] else Vector2(int(d.get("dx", 0)), 7))

func _chimney(s: Sprite2D, d: Dictionary) -> void:
	var sm := CPUParticles2D.new(); sm.texture = DB.t("fx/puff"); sm.amount = 6; sm.lifetime = 3.0; sm.position = Vector2(-int(d.w) / 2 + int(d.w) * 0.72, -int(d.h) + 3); sm.z_index = 1; sm.direction = Vector2(0.35, -1); sm.spread = 12.0
	if d.has("smoke"): sm.position = Vector2(float(d.smoke[0]), float(d.smoke[1]))      # 0.88.0: from the chimney as it is drawn
	sm.gravity = Vector2.ZERO; sm.initial_velocity_min = 5.0; sm.initial_velocity_max = 9.0; sm.scale_amount_min = 0.14; sm.scale_amount_max = 0.29; sm.color = Color(0.92, 0.9, 0.88, 0.45); s.add_child(sm)
	chimneys.append(s.position + sm.position); chimney_lit.append(s.has_meta("lit"))
	sm.add_to_group("chimney_smoke"); sm.emitting = Ambient.life_mode() == "off"      # 0.92.0 (ambient): Ambient draws the smoke on whole pixels; this is the smoke on Scene life Off

func front_id() -> String:
	## Which front your shop shows to the square: it starts as the largest building on it, and grows with the shop.
	return "front2_%d" % clampi(int(G.state.hall_level), 1, 6)      # 1.10.0: at the true size of what is inside

var grand_was := ""; var grand_heap: Sprite2D; var grand_rows := 0
## How many rows of ground the Hall covers at each stage: an empty lot can be walked round close by; the finished one has a great deal of building behind its front.
const GRAND_DEEP := [2, 3, 4, 6, 6, 6, 8, 8, 8, 10, 11, 11, 11]
var grand_life: Array = []
func _grand_life(st: int) -> void:
	## What moves about it: two builders at work while it goes up, and its flags once it is done.
	for n in grand_life: if is_instance_valid(n): n.queue_free()
	grand_life.clear()
	if GrandHall.finished():
		for k in 2:
			var f := Sprite2D.new(); f.texture = DB.t("world/hall_flags"); f.hframes = 8; f.centered = false; f.offset = Vector2(-3, -31); f.position = Vector2(-64 + k * 114, -111); f.frame = k * 3; grand.add_child(f); grand_life.append(f)
			var tf := f.create_tween().set_loops(); tf.tween_callback(func(): f.frame = (f.frame + 1) % 8).set_delay(0.13)
	elif st >= 1:
		for k in 2:
			var b := Sprite2D.new(); b.texture = DB.t("actors/villager_" + String(DB.VILLAGERS[(3 + k * 4) % DB.VILLAGERS.size()])); b.hframes = 17; b.vframes = Looks.ROWS; b.offset = Vector2(0, -17); b.frame = 49; b.flip_h = k == 1; Looks.vary(b, b.texture.resource_path, 0.2 + k * 0.45)
			b.position = grand.position + Vector2([-58, 74][k], 21 + k * 3); b.set_meta("net_mirror", true); world.ents.add_child(b); grand_life.append(b)
			var tb := b.create_tween().set_loops(); tb.tween_callback(func(): b.frame = 49 if b.frame != 49 else 50).set_delay(0.38 + k * 0.07)
const GRAND_TALL := [96, 110, 160, 160, 160, 164, 184, 196, 204, 226, 262, 262, 264]
func grand_view(p: Vector2) -> Vector2:
	## How far the view moves up for someone standing on the plaza, so that the top of the Hall is in it.
	var d := p - grand.position; var k := smoothstep(200.0, 130.0, absf(d.x)) * smoothstep(130.0, 70.0, d.y) * smoothstep(-6.0, 6.0, d.y)
	if k <= 0.0: return Vector2.ZERO
	return Vector2(0, -clampf(d.y + float(GRAND_TALL[GrandHall.stage()]) + 2.0 - 180.0 / float(world.cam.zoom.y), 0.0, 104.0) * k)
func grand_sync(new_part := false) -> void:
	## Puts the Hall in town as it stands: its picture and lit windows, its shadow, the ground it covers, and the heap of what has been brought for its next stage.
	var st := GrandHall.stage(); var heap := 0 if GrandHall.finished() or GrandHall.share() <= 0.0 else clampi(1 + int(GrandHall.share() * 3.99), 1, 4); var key := "%d/%d" % [st, heap]
	if key == grand_was or grand == null or not is_instance_valid(grand): return
	var first := grand_was == ""; var was := int(grand_was.get_slice("/", 0)) if not first else st; grand_was = key
	var tex := DB.t("world/grand_hall_%d" % st); grand.texture = tex; grand.offset = Vector2(-tex.get_width() / 2, -tex.get_height() + 17)
	if glow != null: glow.refile(grand, "world/grand_hall_%d" % st)
	if first or was != st:
		var gs: Rect2i = DB.GRAND_HALL_SITE; var c: Vector2i = world.centers["city"]
		if grand_rows > 0: _solid(Rect2i(c.x + gs.position.x, c.y + gs.end.y - grand_rows, gs.size.x - 1, grand_rows), false)
		grand_rows = int(GRAND_DEEP[st]); _solid(Rect2i(c.x + gs.position.x, c.y + gs.end.y - grand_rows, gs.size.x - 1, grand_rows), true)
		_grand_life(st)
	if grand_heap == null or not is_instance_valid(grand_heap): grand_heap = Sprite2D.new(); grand_heap.centered = false; grand_heap.region_enabled = true; grand_heap.texture = DB.t("world/hall_piles"); grand_heap.offset = Vector2(-28, -32); grand_heap.position = grand.position + Vector2(-88, 26); world.ents.add_child(grand_heap)
	grand_heap.visible = heap > 0; grand_heap.region_rect = Rect2(maxi(0, heap - 1) * 56, 0, 56, 34)
	if not first and was != st or new_part:                             # the new part goes up in a cloud of dust and a shower of paper
		if world.zone.is_empty() and world.player.position.distance_to(grand.position) < 420.0:
			for k in 14: world.fx("dust", 5, grand.position + Vector2(randf_range(-110, 110), randf_range(-40, 12)), 0, Color("e8dcc0"), 14.0, 2.0)
			for k in 7: world.fx("sparkle", 12, grand.position + Vector2(randf_range(-100, 100), randf_range(-200, -30)), 0, Color("ffe08a"), 22.0)
			world.shake = maxf(world.shake, 2.0); Sfx.play("build")

func _open_shop(id: String, s: Sprite2D, d: Dictionary, door: Vector2, stall: bool, side := "") -> void:
	## A shop on the square: its keeper by the door, its name over it, and somewhere for people to stand and look in.
	var sh: Dictionary = DB.SHOPS[id]
	var k := Sprite2D.new(); k.texture = DB.t(String(sh.actor)); k.hframes = 17; k.vframes = Looks.ROWS; k.offset = Vector2(0, -17); k.frame = 17; k.position = door + (Vector2(36, -4) if stall else (Vector2(8, 10) if side == "r" else (Vector2(-8, 10) if side == "l" else Vector2(15, 4)))); world.ents.add_child(k)
	if float(sh.hue) > 0.0: Looks.vary(k, String(sh.actor), float(sh.hue))      # 0.92.0: two shops with one keeper's picture dress them differently, in palette colours
	keepers.append({"n": k, "t": randf() * 3.0, "stall": stall})
	var plate := PanelContainer.new(); plate.theme = DB.theme; plate.theme_type_variation = "Dark"; plate.z_index = 30; plate.mouse_filter = Control.MOUSE_FILTER_IGNORE; plate.visible = false
	var v := VBoxContainer.new(); v.add_theme_constant_override("separation", -3); plate.add_child(v)
	var l1 := Label.new(); l1.text = String(sh.name); l1.add_theme_color_override("font_color", Color("ffe08a")); l1.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; v.add_child(l1)
	var l2 := Label.new(); l2.text = String(sh.what); l2.add_theme_color_override("font_color", Color("d9cbb0")); l2.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; v.add_child(l2)
	world.ents.add_child(plate); plate.reset_size(); plate.position = Vector2(s.position.x - plate.size.x / 2.0, s.position.y - float(d.h) - plate.size.y - 2.0)
	signs.append({"n": plate, "door": door, "id": id})
	things.append({"pos": door + (Vector2(18, 0) if stall else Vector2(4, 2)), "r": 30.0, "text": ("%s  (%s)" if stall else "Enter %s  (%s)") % [String(sh.name), String(sh.what).to_lower()], "cb": world.hud.open_shop.bind(id) if stall else func(): DoorFade.go(world, world.enter_house.bind(id, door)), "town_shop": id})      # a stall trades over its counter in the open; a shop you walk into
	if stall:                                                         # at the counter of a stall, to either side
		for k2 in 2: haunts.append({"pos": door + Vector2(-14 + k2 * 20, 9), "face": "up", "home": false, "kind": "stall"})
	else:                                                             # in at the door, and two places to look in at the window
		haunts.append({"pos": door + Vector2(0, 2), "face": "side" if side != "" else "up", "home": false, "kind": "shop", "door": door + Vector2(-8 if side == "r" else (8 if side == "l" else 0), 0)})
		if side == "": for k2 in 2: haunts.append({"pos": door + Vector2(-26 - k2 * 16, 5), "face": "up", "home": false, "kind": "window"})

var shop_sign: Sprite2D
func hang_sign() -> void:
	## The sign over the street door, as grand as the one you have paid for.
	if facade == null or not is_instance_valid(facade): return
	if shop_sign == null or not is_instance_valid(shop_sign): shop_sign = Sprite2D.new(); shop_sign.centered = false; shop_sign.z_index = 1; world.ents.add_child(shop_sign)
	var k := "sign_%d" % G.sign_tier(); var d: Dictionary = DB.fatlas[k + "_0"]; var fd: Dictionary = DB.batlas[front_id()]
	shop_sign.texture = DB.fixture_tex(k, 0)
	if DB.batlas.has("storefront_" + k): d = DB.batlas["storefront_" + k]; shop_sign.texture = DB.building_tex("storefront_" + k)      # 0.92.0: the sign drawn for the street
	shop_sign.position = facade.position; shop_sign.offset = Vector2(int(fd.w) / 2 - int(d.w) - 4, -46 - int(d.h))
	for l in shop_sign.get_children(): l.queue_free()
	if G.sign_tier() >= 3: Lighting.spot(shop_sign, "lamp", shop_sign.offset + Vector2(int(d.w) / 2.0, 6), 0.5)      # 0.92.0: the lantern sign is lit at night

var front_bits := []         # what stands outside the shop to bring people in
func dress_front() -> void:
	## The sandwich board, banners, awning, lights and lit sign you have bought, on and around the shop front for the whole square to see.
	for n in front_bits:
		if is_instance_valid(n): n.queue_free()
	front_bits.clear()
	if facade == null or not is_instance_valid(facade): return
	var fd: Dictionary = DB.batlas[front_id()]; var door: Vector2 = world.shop_door(); var fw := float(int(fd.w)); var wall := facade.position + Vector2(0, 1)
	var put := func(tex: String, pos: Vector2, off: Vector2, frames := 1) -> Sprite2D:
		var sp := Sprite2D.new(); sp.texture = DB.t("world/" + tex); sp.centered = false; sp.vframes = frames; sp.position = pos; sp.offset = off; world.ents.add_child(sp); front_bits.append(sp)
		if frames > 1: var tw := sp.create_tween().set_loops(); tw.tween_callback(func(): sp.frame = 1 - sp.frame).set_delay(0.55)
		return sp
	if G.front_has("banner"):
		put.call("storefront_banner", facade.position + Vector2(-fw / 2.0 - 5.0, 3), Vector2(-7, -40)); var rb: Sprite2D = put.call("storefront_banner", facade.position + Vector2(fw / 2.0 + 5.0, 3), Vector2(-7, -40)); rb.flip_h = true
	if G.front_has("lights"):
		var ls: Sprite2D = put.call("storefront_lights", wall, Vector2(-fw / 2.0 + 6.0, -54.0)); ls.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED; ls.region_enabled = true; ls.region_rect = Rect2(0, 0, fw - 12.0, 12)
		var lt := ls.create_tween().set_loops(); lt.tween_callback(func(): ls.region_rect.position.y = 12.0 - ls.region_rect.position.y).set_delay(0.6)
	if G.front_has("awning"):
		var aw: Sprite2D = put.call("storefront_awning", wall, Vector2(door.x - facade.position.x - 26.0, door.y - facade.position.y - 58.0))
		var shift := float(Decor.FRONT_AWNING.get(Decor.facade("awning"), Decor.FRONT_AWNING.red)[1])
		if shift > 0.0: aw.material = hue_mat(shift)                   # 0.93.0: the stripes in the colour picked on the Decorate screen
	if G.front_has("led"): put.call("storefront_led", wall, Vector2(door.x - facade.position.x - 15.0, door.y - facade.position.y - 76.0), 2)
	if G.front_has("board"): put.call("storefront_board", door + Vector2(-34, 9), Vector2(-8, -22))

var lot_nodes := {}         # property id -> {n: its building on Mill Row, look, door, l2: the second line of its name plate, thing}
func lot_look(id: String) -> String:
	## What a property looks like from the street: boarded up and for sale, bought but empty, or the works it has been made into.
	var st := "sale" if not G.lot_owned(id) else String(G.lot(id).get("kind", ""))
	if st == "" or not DB.batlas.has("works_%s_%s" % [st, id]): st = "empty" if G.lot_owned(id) else "sale"
	return "works_%s_%s" % [st, id]         # 0.85.0: every property its own building: a long shed, a boathouse, a barn, a warehouse, a cooper's yard, a hall
func lot_words(id: String) -> Array:
	## [the line under its name, what the interact key says].
	var l: Dictionary = G.lot_def(id)
	if not G.lot_owned(id): return ["For sale: %s gold" % Coin.s(int(l.price)), "%s is for sale: %s gold" % [String(l.name), Coin.s(int(l.price))]]
	var st: Dictionary = G.lot(id); var kind := String(st.get("kind", ""))
	if kind == "": return ["You own this. It isn't set up yet", "Enter %s  (not set up yet)" % String(l.name)]
	var nm := "%s, level %d%s" % [String(DB.WORKS[kind].name), int(st.lvl), "" if st.get("on", true) else " (paused)"]
	return [nm, "Enter %s  (%s)" % [String(l.name), nm.to_lower()]]
func _add_lot(id: String) -> void:
	var c: Vector2i = world.centers["city"]; var site: Array = DB.LOT_SITES[id]; var look := lot_look(id); var d: Dictionary = DB.batlas[look]
	var s := _dress(look, c + Vector2i(int(site[0]), int(site[1])), false); var door: Vector2 = s.position + Vector2(0, 5); var l: Dictionary = G.lot_def(id)
	if glow != null: glow.set_lit(s, _lot_lit(look))                       # 0.92.0: a works at work has its lights on; a lot for sale or standing empty is dark
	var plate := PanelContainer.new(); plate.theme = DB.theme; plate.theme_type_variation = "Dark"; plate.z_index = 30; plate.mouse_filter = Control.MOUSE_FILTER_IGNORE; plate.visible = false
	var v := VBoxContainer.new(); v.add_theme_constant_override("separation", -3); plate.add_child(v)
	var l1 := Label.new(); l1.text = String(l.name); l1.add_theme_color_override("font_color", Color("ffe08a")); l1.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; v.add_child(l1)
	var l2 := Label.new(); l2.text = String(lot_words(id)[0]); l2.add_theme_color_override("font_color", Color("d9cbb0")); l2.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; v.add_child(l2)
	world.ents.add_child(plate); plate.reset_size(); plate.position = Vector2(s.position.x - plate.size.x / 2.0, s.position.y - float(d.h) - plate.size.y - 2.0)
	signs.append({"n": plate, "door": door, "id": "lot_" + id})
	var th := {"pos": door, "r": 26.0, "text": String(lot_words(id)[1]), "lot": id, "cb": func():
		if G.lot_owned(id): DoorFade.go(world, world.enter_house.bind("lot_" + id, door))          # yours: in through the door
		else: open_lot(id)}
	things.append(th); lot_nodes[id] = {"n": s, "look": look, "door": door, "l2": l2, "plate": plate, "thing": th, "words": String(lot_words(id)[0])}
func _lot_lit(look: String) -> bool: return not ("_sale_" in look or "_empty_" in look)      # 0.92.0
func open_lot(id: String) -> void:
	## A property's page in Operations: where it is bought, set up, upgraded and paused.
	var ow := OpsWindow.new(world.hud); OpsWindow.tab = "Properties"; ow.lot_pick = id; ow.rebuild(); world.hud.open(ow)
func _lots_tick() -> void:
	## A property changes on the street the moment it changes hands, is set up, or is made into something else.
	for id in lot_nodes:
		var ln: Dictionary = lot_nodes[id]; var s: Sprite2D = ln.n
		if not is_instance_valid(s): continue
		var look := lot_look(id); var words := lot_words(id)
		if look != String(ln.look):
			ln.look = look; var d: Dictionary = DB.batlas[look]; s.texture = DB.building_tex(look); s.offset = Vector2(-int(d.w) / 2, -int(d.h) + 2)
			for sh in s.get_children():                                  # its shadow, and any smoke, belonged to what stood here before
				if sh.name != "Lit": sh.queue_free()                       # 0.92.0: (its lit picture is kept, and changed to the new look)
			s.add_child(Atmosphere.shadow(s.texture, s.offset))
			if glow != null: glow.retex(s, look, _lot_lit(look))
			if look.begins_with("works_ink") or look.begins_with("works_print"): _chimney(s, d)
		if String(words[0]) != String(ln.words):
			ln.words = String(words[0]); ln.l2.text = String(words[0]); ln.thing.text = String(words[1]); ln.plate.reset_size(); ln.plate.position.x = s.position.x - ln.plate.size.x / 2.0

var crate_bits := []        # the crates your properties sent, stacked by the shop door until they are carried in
var crates_shown := -1
var carried := {}           # the crate the owner has in their arms
var carry_bit: Sprite2D
var porter: Sprite2D        # whoever is on Deliveries, seen from the street as they carry the crates in
var porter_ph := 0.0
func crate_spot() -> Vector2: return world.shop_door() + Vector2(36, 9)
func _crate_sprite() -> Sprite2D:
	var sp := Sprite2D.new(); sp.texture = DB.prop_tex("crate"); sp.centered = false; sp.offset = Vector2(-8, -15); return sp
func _crates_tick(dt := 0.0) -> void:
	var out: bool = world.zone.is_empty() and world.isle_at(world.player.position) == "city"
	_porter_tick(dt, out)
	if not carried.is_empty() and (not out or not G.crates().has(carried) or world.player.position.distance_to(crate_spot()) > 150.0): drop_crate(true)      # walked off with it, or it went some other way
	var n: int = mini(G.crates_waiting() - (1 if porter != null and porter_ph >= 0.5 else 0), 6)
	if n == crates_shown: return
	crates_shown = n
	for b in crate_bits:
		if is_instance_valid(b): b.queue_free()
	crate_bits.clear()
	var at := crate_spot()
	for i in n:                                                         # three on the ground, two on those, one on top
		var row: int = 0 if i < 3 else (1 if i < 5 else 2); var k: int = i if i < 3 else (i - 3 if i < 5 else 0)
		var sp := _crate_sprite(); sp.offset.y -= row * 9; sp.position = at + Vector2(k * 13 + row * 6.5, 0); sp.z_index = row; world.ents.add_child(sp); crate_bits.append(sp)
func _porter_tick(dt: float, out: bool) -> void:
	## From the street you see whoever is on Deliveries walk out to the stack, lift a crate and carry it in through the door.
	var ph := G.dock_phase(); var h = G.dock_hand()
	if ph < 0.0 or not out or h == null:
		if porter != null and is_instance_valid(porter): porter.queue_free()
		porter = null; return
	if porter == null or not is_instance_valid(porter):
		porter = Sprite2D.new(); porter.texture = DB.t("actors/villager_" + DB.VILLAGERS[int(h.look) % DB.VILLAGERS.size()]); porter.hframes = 17; porter.vframes = Looks.ROWS; porter.offset = Vector2(0, -17); Looks.vary(porter, porter.texture.resource_path, float(h.hue))
		var box := _crate_sprite(); box.name = "box"; box.position = Vector2(0, -19); box.visible = false; porter.add_child(box); world.ents.add_child(porter); porter_ph = ph
	porter_ph = ph if absf(ph - porter_ph) > 0.25 else minf(0.999, maxf(ph, porter_ph + dt / G.dock_time()))      # the count is kept four times a second; the walk is drawn smoothly between
	var a = world.shop_door() + Vector2(0, 2); var b := crate_spot() + Vector2(-9, 3); var with_box: bool = porter_ph >= 0.5
	var k := clampf(porter_ph * 2.0, 0.0, 1.0) if not with_box else clampf((porter_ph - 0.5) * 2.0, 0.0, 1.0)
	var was: Vector2 = porter.position; porter.position = a.lerp(b, k) if not with_box else b.lerp(a, k); porter.flip_h = with_box
	Looks.go(porter, 0, minf(6.0, was.distance_to(porter.position))); (porter.get_node("box") as Sprite2D).visible = with_box
func pick_crate() -> void:
	## The owner lifts one crate off the stack.
	if not carried.is_empty(): return
	var c := G.next_crate()
	if c.is_empty(): Sfx.play("error", 0.7); G.toast.emit("There is no room in stock for these crates. Build Stock Shelves.", "house"); return
	c["held"] = true; carried = c; Sfx.play("pickup", 0.6)
	carry_bit = _crate_sprite(); carry_bit.position = Vector2(0, -20); carry_bit.z_index = 3; world.player.add_child(carry_bit)
func drop_crate(told := false) -> void:
	## Back on the stack.
	if carried.is_empty(): return
	carried.erase("held"); carried = {}
	if carry_bit != null and is_instance_valid(carry_bit): carry_bit.queue_free()
	carry_bit = null
	if told: G.toast.emit("You put the crate back on the stack.", "house")
func put_crate() -> void:
	## Through the shop door with it, and into stock.
	if carried.is_empty(): return
	var c := carried; var what := String(c.what); var had: int = (c.cards as Array).size() if what == "cards" else int(c.n); var words := G.crate_words(c); drop_crate()
	var got := G.unload_crate(c)
	if got <= 0: Sfx.play("error", 0.7); G.toast.emit("There is no room in stock for %s." % words, "house"); return
	Sfx.play("place", 0.6); world.number(world.shop_door() + Vector2(0, -30), "+%d %s" % [got, "cards" if what == "cards" else Jobs.plural(String(DB.ITEMS[what][0]).to_lower(), got)], Color("c8f0a0"))
	if got < had: G.toast.emit("Only %d fit. The rest are back on the stack." % got, "house")
	elif G.crates().is_empty(): G.toast.emit("That was the last crate.", "house")

var boards := {}            # shop id -> the notice board beside it
var grand: Sprite2D         # the Grand Card Hall on the High Street, as far as it has been built
func _add_board(id: String, at: Vector2) -> void:
	var sp := Sprite2D.new(); sp.texture = DB.t("world/notice_board"); sp.centered = false; sp.offset = Vector2(-13, -30); sp.position = at; world.ents.add_child(sp); boards[id] = sp

var mail_mark: Node2D
func _mail_mark() -> void:
	## A letter, bobbing over the Letter Box, for as long as there is an order in it that nobody has opened the box to read.
	var box = null
	for b in G.state.buildings:
		if String(b.type) == "mailbox": box = b
	var bn = nodes.get(int(box.uid)) if box != null else null
	if bn == null or not is_instance_valid(bn) or not world.in_shop() or G.orders_new() <= 0:
		if mail_mark != null and is_instance_valid(mail_mark): mail_mark.queue_free()
		mail_mark = null; return
	if mail_mark == null or not is_instance_valid(mail_mark):
		mail_mark = Node2D.new(); mail_mark.z_index = 3; world.ents.add_child(mail_mark)
		var plate := Sprite2D.new(); plate.texture = DB.icon("paper"); plate.name = "letter"; mail_mark.add_child(plate)
		var l := Label.new(); l.theme = DB.theme; l.text = "!"; l.add_theme_font_override("font", DB.fonts["Jersey15-Regular"]); l.add_theme_font_size_override("font_size", 12); l.add_theme_color_override("font_color", Color("ffd75e"))
		l.add_theme_color_override("font_outline_color", Color("1a1420")); l.add_theme_constant_override("outline_size", 4); l.position = Vector2(6, -12); mail_mark.add_child(l)
		var tw := mail_mark.create_tween().set_loops(); tw.tween_property(plate, "position:y", -3.0, 0.45).set_trans(Tween.TRANS_SINE); tw.tween_property(plate, "position:y", 0.0, 0.45).set_trans(Tween.TRANS_SINE)
		if world.in_shop(): Sfx.play("paper", 0.5)
	mail_mark.position = bn.position + Vector2(0, float(bn.offset.y) - 9.0)

var load_marks := {}       # machine uid -> what bobs over it
var guide: Guide           # 1.27.0: the gold arrow of the first goals
func _load_marks() -> void:
	## 1.15.0: over a machine with someone to work it and nothing in it, what it wants: its material, bobbing, until it is loaded.
	var dry := Loads.waiting() if world.in_shop() else []; var on := dry.map(func(b): return int(b.uid))
	for u in load_marks.keys():
		if is_instance_valid(load_marks[u]) and on.has(u) and is_instance_valid(nodes.get(u)): continue
		if is_instance_valid(load_marks[u]): load_marks[u].queue_free()
		load_marks.erase(u)
	for b in dry:
		var bn = nodes.get(int(b.uid))
		if bn == null or not is_instance_valid(bn): continue
		if not load_marks.has(int(b.uid)):
			var m := Node2D.new(); m.z_index = 3; m.name = "LoadMark"; world.ents.add_child(m); load_marks[int(b.uid)] = m
			var ic := Sprite2D.new(); ic.texture = DB.icon(String(Loads.rows(b)[0].uses.keys()[0])); m.add_child(ic)
			var l := Label.new(); l.theme = DB.theme; l.text = "!"; l.add_theme_font_override("font", DB.fonts["Jersey15-Regular"]); l.add_theme_font_size_override("font_size", 12); l.add_theme_color_override("font_color", Color("ffd75e"))
			l.add_theme_color_override("font_outline_color", Color("1a1420")); l.add_theme_constant_override("outline_size", 4); l.position = Vector2(8, -12); m.add_child(l)
			var tw := m.create_tween().set_loops(); tw.tween_property(ic, "position:y", -3.0, 0.45).set_trans(Tween.TRANS_SINE); tw.tween_property(ic, "position:y", 0.0, 0.45).set_trans(Tween.TRANS_SINE)
			G.tip("load250", "A machine is empty, so its staff can't work. Open it and choose Load.")
		load_marks[int(b.uid)].position = bn.position + Vector2(0, float(bn.offset.y) - 9.0)

var front_now := ""
func _front() -> void:
	## The shop's front on the square, as big as the shop now is: its picture, its sign, and the ground it stands on.
	front_now = front_id(); var d: Dictionary = DB.batlas[front_now]
	if facade != null and is_instance_valid(facade):
		facade.texture = DB.building_tex(front_now); facade.offset = Vector2(-int(d.w) / 2, -int(d.h) + 2)
		for sh in facade.get_children():                                # its shadow is cut to the old front
			if sh.name != "Lit": sh.queue_free()                        # 0.92.0: (its lit picture is kept, and changed to the new front)
		facade.add_child(Atmosphere.shadow(facade.texture, facade.offset))
		if glow != null: glow.retex(facade, front_now)
		ShopFront.dress_facade(facade, int(d.w))                        # 0.90.0: the shop window seen from inside, seen from the square
	var c: Vector2i = world.centers["city"]; var half := maxi(3, int(d.w) / 32)
	_solid(Rect2i(c.x - half, c.y - 11, half * 2, 6), true)             # a wider front stands on more of the street: nobody walks through its corners
	for th in things:
		if th.has("shop"): th.text = "Enter %s" % G.state.town_name
	hang_sign(); dress_front()
func refresh_facade() -> void:
	## The shop has grown: a new front on the street, and a bigger floor inside.
	_front(); world.rebuild_shop()

func shop_zone() -> Dictionary: return world.blocks[World.SHOP_SLOT]
func shop_live() -> bool:
	## Someone is in the shop: this game's tamer, or (playing together) anyone else's. Customers come in for whoever is there.
	return world.in_shop() or (world.dig != null and world.dig.on()) or Net.anyone_in("z%d" % World.SHOP_SLOT)      # (or right under it, in the dig: you hear the bell)
func city_live() -> bool: return (world.zone.is_empty() and world.isle_at(world.player.position) == "city") or Net.anyone_in("city")
func city_eyes() -> Array:
	## Where everyone standing in the city is.
	var out := []
	if world.zone.is_empty() and world.isle_at(world.player.position) == "city": out.append(world.player.position)
	if Net.on:
		for id in Net.peers:
			if String(Net.peers[id].get("area", "")) == "city" and not (Net.peers[id].av as Dictionary).is_empty(): out.append(Net.peers[id].av.p)
	return out

var see_t := 0.0
func _looks_tick(dt: float) -> void:
	## 1.29.0: whoever stands and waits for you (Wren, a keeper behind a counter, the foreman) turns to you as you move about near them. In each player's own game, as they are.
	see_t += dt; var who: Array = [mentor] if is_instance_valid(mentor) else []
	for n in world.live.get("house", []):
		if is_instance_valid(n) and n is Sprite2D and n.has_meta("keeper"): who.append(n)
	for s in who: var to: Vector2 = world.player.position - s.position; Looks.stand(s, to if to.length() < 90.0 else Vector2.DOWN, see_t)

func _square_local(dt: float) -> void:
	## What each player sees for themselves in the square: the name over the nearest shop, and the pigeons they walk through.
	var night := G.is_night(); var pp: Vector2 = world.player.position
	var near_sign = null; var near_d := 64.0                                    # one name at a time: the shop you are nearest to
	for sg in signs:
		sg.n.visible = false
		if pp.distance_to(sg.door) < near_d: near_d = pp.distance_to(sg.door); near_sign = sg
	if near_sign != null: near_sign.n.visible = true
	if easel != null: var hr := G.hour(); easel.visible = hr > 7.4 and hr < 18.6; easel.texture = bit("easel", clampi(int((hr - 8.0) / 2.6), 0, 3))      # the picture gets on through the day
	for b in pigeons:
		var s: Sprite2D = b.n; b.t -= dt
		if b.up > 0.0:                                                              # in the air: up and away, then down again somewhere quieter
			b.up -= dt; s.position += b.v * dt; s.offset.y = -2.0 - sin(clampf(b.up, 0.0, 1.6) / 1.6 * PI) * 26.0; s.flip_v = false; s.scale.y = 1.0 if int(b.up * 14.0) % 2 == 0 else 0.6
			if s.has_meta("frames"): s.scale.y = 1.0; s.offset.y = roundf(s.offset.y - 4.0); s.texture = s.get_meta("frames")[[3, 4, 5, 4][int(b.up * 14.0) % 4]]; s.flip_h = b.v.x < 0.0      # 0.92.0 (ambient): wings beat, frame by frame
			if b.up <= 0.0: s.offset.y = -2.0; s.scale.y = 1.0
			if b.up <= 0.0 and s.has_meta("frames"): s.offset.y = -6.0; s.texture = s.get_meta("frames")[0]
		elif s.position.distance_to(pp) < 26.0 or (night and s.visible):
			b.up = 1.6; b.v = (s.position - pp).normalized().rotated(randf_range(-0.6, 0.6)) * randf_range(40.0, 70.0); Sfx.play("rustle", 0.25, 0.3)
			if night: s.visible = false
		elif b.t <= 0.0:
			b.t = randf_range(0.3, 1.8); s.visible = not night
			if randf() < 0.6: s.position += Vector2(randf_range(-5, 5), randf_range(-3, 3)); s.flip_h = randf() < 0.5      # a hop and a peck
			if s.has_meta("frames"): s.position = s.position.round(); s.texture = s.get_meta("frames")[1 if randf() < 0.45 else 0]      # 0.92.0 (ambient): on whole pixels; pecking or looking about
			if s.position.distance_to(b.home) > 110.0: s.position = b.home

func _gossip(i: int) -> void: G.toast.emit(gossip_line(i, world.player.position), "house"); Sfx.play("ui_click")

func gossip_line(i: int, from: Vector2) -> String:
	## A word with someone on the square: they stop, turn to whoever spoke, and say their piece. Half of it is worth knowing.
	var f: Dictionary = walkers[i]; if life != null: life.talked_to(f, from)
	var want: Array = G.town(String(G.state.start_biome)).wanted; var lines := [
		"The Exchange is paying extra for %s cards today." % (String(DB.species[want[0]].name) if not want.is_empty() else "rare"),
		"Bram at Hammer & Tongs says an upgraded blade is worth two new ones.",
		"%s is at the Gilded Hand today. Good luck beating them." % String(G.tavern_tables().reduce(func(a, b): return b if int(b.tier) > int(a.tier) else a).name),      # 0.88.0: the strongest player sitting there today
		"The Guild has new jobs on its board this morning.",
		"Mirin only brews a few potions a day, so go early.",
		"I stopped by %s. %s" % [G.state.town_name, "It was closed in the middle of the afternoon." if G.shop_hours() and not G.state.get("shop_open", false) else ("The display cases were empty, though." if not G.state.cards.any(func(c): return c.get("stall", false)) else "I might go back and buy something.")],
		"My floor shook last night. Were you digging?", "It's a lovely day.", "My nephew wants a holo. All the kids do."]
	f.said = int(f.said) + 1; return "%s: %s" % [String(f.name), lines[(i * 5 + int(G.state.day) * 3 + int(f.said) - 1) % lines.size()]]

# ------------------------------------------------------------------ customers
func shop_cases() -> Array: return G.cases()
func _customer_want() -> String:
	## Some customers come in after something in particular. The bigger the shop's name, the fancier what they ask for.
	var hl := int(G.state.hall_level); var r := randf()
	if hl >= 4 and r < 0.10: return "graded"
	if hl >= 2 and r < (0.20 if hl == 2 else 0.32): return "holo"      # 1.5.1: holographic is the one finish
	return ""


var life: TownLife = null
# ---- 1.28.0: what people are busy at in the square: a player's open case, an easel, a table to play cards at
static var _bits_at := {}
static func bit(name: String, k := 0) -> AtlasTexture:
	## One of the small things townspeople have about them (art_src/art400_town.py).
	if _bits_at.is_empty(): _bits_at = JSON.parse_string(FileAccess.get_file_as_string("res://data/town_bits.json"))
	var r: Array = _bits_at[name]; var a := AtlasTexture.new(); a.atlas = DB.t("world/town_bits"); a.region = Rect2(float(r[0]) + float(r[2]) * (k % int(r[4])), float(r[1]), float(r[2]), float(r[3])); return a
func _stand_bit(name: String, foot: Vector2) -> Sprite2D:
	var s := Sprite2D.new(); s.texture = bit(name); s.centered = false; var z := s.texture.get_size(); s.offset = Vector2(-floorf(z.x / 2.0), 2.0 - z.y); s.position = foot; world.ents.add_child(s); s.add_child(Looks.shadow(int(z.x) - 6, 4)); return s
const STAGE := Vector2(-5.0, 3.6); const EASEL := Vector2(9.0, 5.0); const CARDS := Vector2(-20.4, 1.7)      # in tiles from the middle of the square
var easel: Sprite2D
func stage_at() -> Vector2: return (Vector2(world.centers["city"]) + STAGE) * T
func easel_at() -> Vector2: return (Vector2(world.centers["city"]) + EASEL) * T
func cards_at() -> Vector2: return (Vector2(world.centers["city"]) + CARDS) * T
func _busy_things() -> void:
	_stand_bit("case", stage_at() + Vector2(0, 9)); easel = _stand_bit("easel", easel_at()); _stand_bit("table", cards_at())
	for k in [-19.0, 19.0]: _stand_bit("stool", cards_at() + Vector2(k, 0.0))
func call_birds(p: Vector2, dt: float) -> void:
	## The pigeons come to where somebody throws them crumbs.
	for b in pigeons:
		if b.up > 0.0 or b.n.position.distance_to(p) > 150.0: continue
		b.home = p
		if b.n.position.distance_to(p) > 14.0 and randf() < dt * 3.0: b.n.flip_h = p.x < b.n.position.x; b.n.position = b.n.position.move_toward(p + Vector2(randf_range(-12, 12), randf_range(-5, 7)), 5.0).round()
func _walker_tick(dt: float) -> void:
	## The life of the square. By day everyone is on an errand: to a shop door, a bench, the fountain. At dusk most go home and
	## shut the door behind them; a few night owls stay out under the lamps. Playing together it is the host's game that moves
	## them, for as long as anyone at all is in the city.
	if world.zone.is_empty() and world.isle_at(world.player.position) == "city": _square_local(dt)
	if Net.client() or not city_live(): return
	var night := G.is_night(); var eyes := city_eyes()
	for k in keepers:
		k.t += dt; k.n.visible = not night or eyes.any(func(e): return k.n.position.distance_to(e) < 400.0)
		if life != null: life.keeper(k, dt)                                      # 1.28.0: out at half past six, a broom in hand
	if life == null: life = TownLife.new(self); life.ready()
	life.tick(dt)                                                               # 1.10.0: what everyone out in the town is doing (TownLife)
	for f in far_folk:                                                          # up their street and back again
		var s: Sprite2D = f.n; f.t += dt; var goal: Vector2 = f.pts[f.i]; var to2: Vector2 = goal - s.position
		if to2.length() < 4.0:
			f.i = int(f.i) + (1 if f.to_b else -1)
			if int(f.i) < 0 or int(f.i) >= f.pts.size(): f.to_b = not f.to_b; f.i = clampi(int(f.i), 0, f.pts.size() - 1)
		else: s.position += to2.normalized() * float(f.speed) * dt; Looks.go(s, _facing(f, s, to2), float(f.speed) * dt)
		s.visible = not night
var queue := []             # customers at the counter with a card in hand, first come first served
var clerk_t := 0.0
var sign_node: Node2D = null

func till() -> Vector2:
	## Where the customer at the head of the line stands: across the counter from whoever is serving.
	var b := counter()
	if b.is_empty(): var hc := hall_center(); return Vector2((hc.x + 0.5) * T, (hc.y + 1.8) * T)
	return front_pos(b, 0.8)
func till_dir() -> Vector2:
	var b := counter(); return Vector2(DB.FACE[posmod(int(b.get("rot", 0)), 4)]) if not b.is_empty() else Vector2.DOWN
func door() -> Vector2: return Vector2(shop_zone().entry.x * T, (shop_zone().entry.y + 2.2) * T)

func selling(c: Dictionary) -> bool:
	## Whether this customer is still at the counter to be served.
	return queue.has(c) or (c.get("remote", false) and int(Net.till.get("cid", 0)) == int(c.cid))

func bubble(c: Dictionary) -> void:
	## What a waiting customer holds up: the price they are offering, in the colour of the card's rarity, and how long they will wait.
	if c.has("tag") and is_instance_valid(c.tag): c.tag.queue_free()
	var l := Label.new(); l.theme = DB.theme; l.text = Coin.s(bill(c)); l.add_theme_font_override("font", DB.fonts["Jersey15-Regular"]); l.add_theme_color_override("font_color", DB.RARITY_COL[int(c.card.v)].lightened(0.55) if c.has("card") else Color("d8f0ff"))
	l.add_theme_color_override("font_outline_color", Color("1a1420")); l.add_theme_constant_override("outline_size", 4); l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	c.n.add_child(l); c["tag"] = l; var row := _wants(c); l.add_child(row); l.reset_size(); var wide: float = maxf(maxf(24.0, l.size.x), row.get_combined_minimum_size().x); l.custom_minimum_size.x = wide; l.size = Vector2(wide, 12); row.position.x = (wide - row.get_combined_minimum_size().x) / 2.0      # 1.29.3: a long price, or many things, stand in the middle too
	var bar := ColorRect.new(); bar.color = Color("8af0a0"); bar.position = Vector2(wide / 2.0 - 10.0, 15); bar.size = Vector2(20, 2); bar.name = "wait"; l.add_child(bar)
	var who: Dictionary = c.get("who", {})
	if not who.is_empty() and who.get("known", false):                # someone you know by name: it is written over them, with a heart for each they hold for the shop
		var nl := Label.new(); nl.theme = DB.theme; nl.text = String(who.name); nl.add_theme_font_override("font", DB.fonts["Jersey10-Regular"]); nl.add_theme_font_size_override("font_size", 16); nl.add_theme_color_override("font_color", Color("ffd0dc") if G.hearts(who) >= 3 else Color("e8e0f0"))
		nl.add_theme_color_override("font_outline_color", Color("1a1420")); nl.add_theme_constant_override("outline_size", 4); nl.position = Vector2(wide / 2.0 - 40.0, -25); nl.size = Vector2(80, 12); nl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; nl.name = "who"; l.add_child(nl)      # (over the row of what they are buying, which used to stand in the middle of it)
	if c.has("drop") or c.has("pickup"): _repair_tag(c, l)            # 0.90.0
	_tag_spot(c, queue.find(c))
func line_gap() -> float: return 16.0 if till_dir().y != 0.0 else 20.0      # how far apart people stand in the line at the counter (side by side they need more room)
func _tag_spot(c: Dictionary, i: int) -> void:
	## Where the price hangs (1.29.3): over the head of whoever is next, and beside everybody behind them, on the right and on the left in turn. Over every head, a line
	## of five was a pile of names and numbers nobody could read.
	var l: Label = c.tag; var wide: float = l.size.x; var d := till_dir(); var nl = l.get_node_or_null("who")
	l.modulate.a = 0.0 if i <= 0 and paid_t > 0.0 else 1.0
	if nl != null: nl.visible = i <= 0
	if i <= 0 and d.y >= 0.0: l.position = Vector2(-wide / 2.0, -52)
	elif d.y == 0.0: l.position = Vector2(-wide / 2.0, -52 if i % 2 == 0 else 14)      # a line that runs across: over and under it in turn
	else: l.position = Vector2(14.0 if i % 2 == 1 else -14.0 - wide, -32)

func _wants(c: Dictionary) -> Control:
	## 0.89.0: over a waiting customer, what they are buying and how many: a card in its rarity's color, and each kind of goods, with a count when more than one.
	var kinds := []                                                   # [icon, count, tint]
	if c.has("card"): kinds.append(["blank_card" if not c.card.has("spell") else "deck", 1 + (c.get("also", []) as Array).size(), DB.RARITY_COL[int(c.card.v)].lightened(0.35)])
	var gn := {}
	for g in c.get("goods", []): gn[String(g[0])] = int(gn.get(String(g[0]), 0)) + 1
	for k in gn: kinds.append([{"spellcard": "deck", "playmat": "binder"}.get(k, k) if not DB.icons.has(k) else k, int(gn[k]), Color.WHITE])
	return wants_row(kinds)
static func wants_row(kinds: Array, wide := 24.0) -> Control:
	## The row itself, from [icon, count, tint] for each kind: built here for your own customers, and from the host's list for a joiner's.
	var row := HBoxContainer.new(); row.add_theme_constant_override("separation", 1); row.mouse_filter = Control.MOUSE_FILTER_IGNORE; row.name = "wants"; row.set_meta("kinds", kinds)
	for kd in kinds:
		var t := TextureRect.new(); t.texture = DB.icon(String(kd[0])); t.custom_minimum_size = Vector2(10, 10); t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		t.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST; t.self_modulate = kd[2]; t.mouse_filter = Control.MOUSE_FILTER_IGNORE; row.add_child(t)
		if int(kd[1]) > 1:
			var nl := Label.new(); nl.text = "%d" % int(kd[1]); nl.add_theme_font_override("font", DB.fonts["Jersey10-Regular"]); nl.add_theme_font_size_override("font_size", 12); nl.add_theme_color_override("font_color", Color("fff6d8"))
			nl.add_theme_color_override("font_outline_color", Color("1a1420")); nl.add_theme_constant_override("outline_size", 3); nl.mouse_filter = Control.MOUSE_FILTER_IGNORE; row.add_child(nl)
	row.reset_size(); row.position = Vector2(wide / 2.0 - row.get_combined_minimum_size().x / 2.0, -12); return row

func bill(c: Dictionary) -> int:
	## Everything the customer is paying for: the card at the price agreed, and anything picked up from the Goods Rack.
	return (G.lot_price(c) if c.has("card") else G.goods_total(c.get("goods", []))) + (G.host_fee(int(G.host().get("tier", 0))) if c.has("entrant") else 0)
func carrying(c: Dictionary) -> String:
	if c.has("entrant"): return "tournament buy-in" + ("" if (c.get("goods", []) as Array).is_empty() else " and " + G.goods_words(c.goods))      # 1.6.0
	if c.has("drop"): return "repair drop-off"                         # 0.90.0
	if c.has("pickup"): return "repair pickup"
	var goods: Array = c.get("goods", [])
	var more: int = (c.get("also", []) as Array).size()
	if c.has("card"): return (G.inst_name(c.card) if c.card.has("spell") else String(DB.species[c.card.sp].name)) + ("" if more == 0 else (" and 1 more card" if more == 1 else " and %d more cards" % more)) + ("" if goods.is_empty() else " and " + G.goods_words(goods).to_lower())
	return G.goods_words(goods)
func racks() -> Array: return G.state.buildings.filter(func(b): return b.type == "goods_rack")

func counter_names(c: Dictionary) -> void:
	## The three names to pick among when a regular you know comes to the counter: theirs and two that are not, in an order that stays put.
	var who: Dictionary = c.get("who", {})
	if who.is_empty() or not who.get("known", false) or c.get("greeted", false) or c.has("names"): return
	var opts: Array = [String(who.name)] + G.decoys(who, 2); c["crossed"] = String(opts[1]) if G.perk("good_memory") > 0.0 else ""; opts.shuffle(); c["names"] = opts
func counter_ready(c: Dictionary) -> void:
	## Everything the counter needs to know about this customer, worked out once: what they would pay, their patience, the names to greet them by.
	if c.has("card"): G.haggle_setup(c)
	counter_names(c)
	if not c.has("line"): c["line"] = People.opening(c)               # 2.1.0: what they say as they come up, in their own way of talking
func counter_do(c: Dictionary, what: String, n := 0, text := "") -> void:
	## One thing said or asked at the counter. It happens in the game that owns the customer: a joiner's game sends it here (see Net.sale_).
	##   "name": ask a stranger their name.  "greet": greet a regular as `text`.  "chat": pass the time of day.  "ask": name a price of n for all they carry.
	var who: Dictionary = c.get("who", {}); var kind := String(c.get("kind", "browser"))
	match what:
		"name":
			if who.is_empty() or who.get("known", false) or c.get("greeted", false): return
			People.named(who); who["known"] = true; c["greeted"] = true; G.loyal_add(who, "ask"); G.prof_gain("charisma", 3); c["said"] = People.say(who, "name"); bubble(c)
		"greet":
			if who.is_empty() or c.get("greeted", false): return
			c["greeted"] = true
			if text == String(who.name): G.loyal_add(who, "name"); G.prof_gain("charisma", 10); c["said"] = People.say(who, "met")
			else: G.loyal_add(who, "wrong"); c["said"] = People.say(who, "wrong")
		"chat":
			if who.is_empty() or c.get("chatted", false): return
			c["chatted"] = true; G.loyal_add(who, "chat"); G.prof_gain("charisma", 6); var talk := People.chat(c, self); c["said"] = String(talk.say)
			if talk.has("gift"): G.add(String(talk.gift[0]), int(talk.gift[1])); Sfx.play("reward", 0.7); G.toast.emit("%s gave you %s." % [String(who.name), DB.n(int(talk.gift[1]), String(DB.ITEMS[talk.gift[0]][0]).to_lower())], String(talk.gift[0]))
		"ask":
			if not c.has("card"): return
			var out := G.haggle_ask(c, n)
			if String(out.res) == "gone":                                 # 2.1.2: asked for far too much, and they put it back
				who["soured"] = true; G.today()["lost"] = int(G.today().lost) + 1; G.add_rep(-1); last_gone = "%s left. That was far more than they wanted to pay." % G.who_name(who, kind); G.toast.emit(last_gone, "house"); walk_out(c, "gone"); return
			c["said"] = People.say(who, String(out.res), {"price": "%s gold%s" % [Coin.s(int(out.price)), G.lot_words(c)]}); c["last"] = String(out.res); bubble(c)
			if String(out.res) == "far": who["soured"] = true             # they will think of it next time

func haggle_chance(c: Dictionary) -> float:
	return clampf(0.45 + (0.2 if c.get("exact", false) else 0.0) + (0.15 if G.has_study("bargain") else 0.0) + min(0.15, G.prosperity() / 400.0), 0.1, 0.9)

func serve(c: Dictionary, price: int, by_player: bool, who := "") -> void:
	## The sale itself: the card leaves the case for good, the gold lands, and the customer goes home pleased. 1.27.0: served by hand, everything goes for the one
	## price agreed at the counter (G.lot_price), whatever `price` says; the clerk rings each thing up at its ticket.
	if c.get("remote", false): Net.sale_.rpc_id(1, "sell", int(c.cid), price, ""); return      # playing together: the customer is in the host's game, which rings it up
	if not queue.has(c): return
	if c.has("drop") or c.has("pickup"): _repair_serve(c, by_player, who); return      # 0.90.0: a card left for repair, or the fee for one
	if c.has("entrant"): _entrant_serve(c, by_player, who); return     # 1.6.0: a buy-in for tonight's tournament
	var s: Sprite2D = c.n; var what := carrying(c); var clerked: bool = not by_player and who == ""; var kd := String(c.get("kind", "browser"))      # 1.19.0: served by whoever minds your counter, at the prices they get
	var goods: Array = c.get("goods", []); var fair := false
	if c.has("card"):
		var also: Array = c.get("also", []); var each: Array = [price] + also.map(func(a): return Coin.q(int(a.price) * G.counter_gain(a.card)))
		if not clerked:                                                 # each card and each thing off the rack at its share of the one price
			fair = G.lot_price(c) <= int(c.get("open", G.lot_price(c))); each = G.shares([Coin.q(c.get("price", 0))] + also.map(func(a): return Coin.q(a.price)) + goods.map(func(g): return Coin.q(g[1])), G.lot_price(c)); price = int(each[0])
			for i in goods.size(): var gg: Array = (goods[i] as Array).duplicate(); gg[1] = each[1 + also.size() + i]; goods = goods.slice(0, i) + [gg] + goods.slice(i + 1)
		G.ring_up(c.card, price, kd, c.get("exact", false), by_player)
		for i in also.size(): G.ring_up(also[i].card, int(each[1 + i]), kd, false, by_player); price += int(each[1 + i])      # the rest of what they carried up
		if clerked and Crew.one_more():                                 # an Upseller talks them into another
			var om := G.also_one(c.card, kd, String(c.get("isle", "")), -1, int(c.get("came", -1)))
			if not om.is_empty(): var op := Coin.q(int(om.price) * G.counter_gain(om.card)); G.ring_up(om.card, op, kd, false, false); price += op; remark(c, "And this one too.")
		G.case_refill()
	else: price = 0
	People.bought(c, fair)                                            # 2.1.0: and what they went home with
	if c.has("who"):                                                  # they remember how it went: served by you, and at the price they first offered, counts for most
		G.loyal_add(c.who, "sale" if by_player else "clerk")
		if by_player and fair: G.loyal_add(c.who, "fair")
	if by_player: G.prof_gain("charisma", 2)
	price += G.sell_goods(goods, by_player and not c.has("card"), G.counter_gain() if clerked else 1.0); queue.erase(c); c.state = "paid"; c.wait = 1.1; c.goal = s.position
	if c.has("tag") and is_instance_valid(c.tag): c.tag.queue_free()
	paid_t = 0.6; world.number(s.position + PAID_UP, "+%s gold" % Coin.s(price), Color("ffe08a"), true); FxSheet.play(world.fx_root, "coins", s.position + Vector2(0, 2), "gold"); Sfx.play("till", 0.9)
	remark(c, "bye", {}, true, AFTER_GOLD)
	if by_player and who == "": G.toast.emit("Sold: %s for %s gold." % [what, Coin.s(price)], "gold")
	elif who != "": G.toast.emit("%s sold %s for %s gold." % [who, what, Coin.s(price)], "gold"); last_sale = "Sold: %s for %s gold." % [what, Coin.s(price)]

var last_sale := ""; var last_gone := ""
func walk_out(c: Dictionary, text: String) -> void:
	if c.get("remote", false): Net.sale_.rpc_id(1, "out", int(c.cid), 0, text); return
	if not queue.has(c): return
	if c.has("card"): c.card.erase("held")
	for a in c.get("also", []): a.card.erase("held")
	if c.has("pickup"):                                               # 0.90.0: they will come back for it tomorrow
		var po := G.repair_by(int(c.pickup))
		if not po.is_empty(): po["back"] = int(G.state.day) + 1
	if c.has("entrant"): G.host_left(int(c.entrant))                  # 1.6.0: gone home without buying in
	queue.erase(c); c.state = "out"; c.goal = door(); c.age = 0.0
	if c.has("tag") and is_instance_valid(c.tag): c.tag.queue_free()
	remark(c, text)

# ------------------------------------------------------------------ 2.1.0: what the people in the shop say
var quiet_t := 0.0                  # how long until somebody may say something that nobody needs to hear
func remark(c: Dictionary, what: String, more := {}, must := true, late := 0.0) -> void:
	## A few words over a customer's head, in their own way of talking: what is an occasion (People.say: "hi", "none", "bye"...), or the words themselves. Never more than three
	## bubbles in the room; what only passes the time (must false) waits until it is quiet. late: so many seconds from now (once the gold they paid has risen).
	if what == "" or not is_instance_valid(c.get("n")) or not world.in_shop() and not Net.on: return
	var up: int = world.fx_root.get_children().filter(func(q): return q is Speech and q.over != null and q.over != c.n).size()
	if up >= (3 if must else 1) or (not must and quiet_t > 0.0): return
	var who: Dictionary = c.get("who", {}); quiet_t = 5.0; var line := People.say(who, what, more) if People.OCCASIONS.has(what) else what; var nm := String(who.name) if who.get("known", false) else ""
	if line == "": return
	Speech.after(world.fx_root, c.n, nm, line).t = -late; Net.show("csay", c.n.position, [c.n.get_instance_id(), nm, line, late])
func _hello(c: Dictionary) -> void:
	## Through the door: somebody who knows you says so, a stranger now and then says what they think of the place.
	var who: Dictionary = c.get("who", {}); var back: bool = who.get("known", false)
	if randf() < (0.75 if back else 0.25): remark(c, "hi2" if back else "hi", {}, false)

func flip_sign() -> void:
	## 1.26.0: the shop opens at 2 by itself and shuts at 8. In between, the sign closes it for the rest of the day, or opens it again. 2.2.2: and before 2, for the whole day.
	if G.weekend(): Sfx.play("ui_click"); G.toast.emit("The shop is closed on weekends. It opens on %s." % G.opens_at(), "house"); return
	if not G.before_open() and not G.shop_hours(): Sfx.play("error"); G.toast.emit("The shop is closed for the night. It opens %s." % ("at " + G.opens_at() if not G.opens_at().contains(" at ") else "on " + G.opens_at()), "house"); return
	set_shut(not G.shut_today() if G.before_open() else bool(G.state.get("shop_open", false)))
func set_shut(on: bool, quiet := false) -> void:
	## 2.2.2: no customers today, or customers after all. quiet: whoever asked can see it without being told (the window at the start of the day). Everyone else who plays is told.
	var early := G.before_open()
	if not G.keep_shut(on):
		Sfx.play("error"); if G.shut_why() != "": G.toast.emit(G.shut_why(), "house")
		return
	Sfx.play("ui_open", 0.9); var who: String = Net.my_name
	if not quiet: G.toast.emit(("The shop stays closed today.%s" % (" Your staff still work." if not G.state.crew.is_empty() else "") if early else ("The shop is closed. It opens again tomorrow at %s." % G.clock_text(DB.SHOP_OPEN) if not G.weekend(int(G.state.day) + 1) else "The shop is closed until Monday.")) if on else ("The shop opens at %s." % G.clock_text(DB.SHOP_OPEN) if early else "The shop is open until %s." % G.clock_text(DB.SHOP_CLOSE)), "house")
	if Net.on: Net.air_on(Net.SHOP); Net.show("toast", Vector2.INF, [("%s closed the shop for today." if on else ("%s is opening the shop today after all." if early else "%s opened the shop.")) % who, "house"]); Net.air_off()
func _opened_up() -> void:
	## 2 pm, for whoever is in the shop.
	bell()
	if int(G.state.stats.sold) == 0: G.tip("first_open", "The shop is open. When a customer brings a card to the counter, stand there and press %s." % G.key_name("interact"))
	else: G.tip("market", "Want more customers? Decorate the shop (%s) to raise its appeal." % G.key_name("build"))

func _shop_dress() -> void:
	## The sign by the door.
	if sign_node == null or not is_instance_valid(sign_node):
		sign_node = Node2D.new(); sign_node.z_index = 2; world.ents.add_child(sign_node); sign_node.draw.connect(_draw_door_sign)
	var e: Vector2i = shop_zone().entry; sign_node.position = Vector2((e.x + 2.2) * T, (e.y + 0.4) * T); var open: bool = G.state.get("shop_open", false)
	if front != null:                                                 # 0.90.0: hung in the shop window by the door, for the street to read
		var fg := front.geo(); var px := float(fg.db) + 30.0
		for pn in front.panes():                                      # 0.98.0: in the middle of the first pane past the door, clear of the door post
			if float(pn[0]) >= float(fg.db): px = roundf((float(pn[0]) + float(pn[1])) / 2.0); break
		sign_node.position = Vector2(px, float(fg.y1) + 9.0)
	if not sign_node.has_meta("open") or bool(sign_node.get_meta("open")) != open: sign_node.set_meta("open", open); sign_node.queue_redraw()
func door_sign_text() -> String: return "OPEN" if G.state.get("shop_open", false) else "CLOSED"
func _draw_door_sign() -> void:
	## 0.98.0: the card in the shop window, OPEN in green or CLOSED in red, on two strings from the top of the frame: a plate like the
	## shop's other signs, sized to its word.
	var open: bool = G.state.get("shop_open", false); var r := ShopRoom.plate_size(door_sign_text(), "card")
	for sx in [-r.x / 2.0 + 4.0, r.x / 2.0 - 5.0]: sign_node.draw_rect(Rect2(roundf(sx), -9, 1, 3), Color("1f1a28"))
	ShopRoom.plate(sign_node, 0.0, -7.0, door_sign_text(), Color("3f8a40") if open else Color("8a3a34"), INF, "card")

func _customer_tick(dt: float) -> void:
	## When the sign says OPEN, people come in off the street, look over a display case, pick a card and take it to the counter.
	## There they wait, in a line, to be served: by you, or by the clerk once you have hired one. They do not wait for ever.
	paid_t = maxf(0.0, paid_t - dt); quiet_t = maxf(0.0, quiet_t - dt)
	if world.in_shop(): _shop_dress()                                # the sign by the door is each player's own to see
	elif sign_node != null and is_instance_valid(sign_node): sign_node.queue_free(); sign_node = null
	if Net.client(): return                                           # playing together the customers are in the host's game, and shown here
	if not shop_live():
		for c in customers:
			if c.has("card"): c.card.erase("held")
			for a_ in c.get("also", []): a_.card.erase("held")
			if c.has("who"): c.who.erase("in")
			c.n.queue_free()
		customers.clear(); queue.clear(); _clear_sitters(); return
	G.cases_tidy(); G.bin_tidy()
	var cases := shop_cases(); var stocked: int = G.state.cards.filter(func(c): return c.get("stall", false) and not c.get("held", false)).size()
	cust_t -= dt
	if cust_t <= 0.0:
		cust_t = G.customer_gap()
		var rack_ok: bool = G.rack_level() > 0 and not G.goods_stock().is_empty(); var cards_ok: bool = not cases.is_empty() and stocked > customers.size() - queue.size()
		if not _repair_visit(cases.size()) and G.state.get("shop_open", false) and (cards_ok or rack_ok) and customers.size() < 3 + cases.size() + (2 if rack_ok else 0):
			var s := Sprite2D.new(); s.texture = DB.t("actors/villager_" + DB.TOWNSFOLK[randi() % DB.TOWNSFOLK.size()]); s.hframes = 17; s.vframes = Looks.ROWS; s.offset = Vector2(0, -17); Looks.vary(s, s.texture.resource_path, randf())
			var e: Vector2i = shop_zone().entry; s.position = Vector2(e.x * T, (e.y + 1.5) * T); world.ents.add_child(s)
			var way: Array = front.way_in(randf() < 0.5) if front != null and world.in_shop() else []      # 0.90.0: they come along the pavement and in at the door
			if not way.is_empty(): s.position = way.pop_front()
			var for_goods: bool = rack_ok and (not cards_ok or randf() < (0.6 if G.launch_on() else 0.25))      # some come in only for sleeves, a binder, a mat or a pack
			var cs: Dictionary = racks()[randi() % racks().size()] if for_goods else cases[randi() % cases.size()]
			var who := G.roll_patron(); var kind := String(who.kind)
			var reg: Dictionary = G.visitor(kind, String(who.isle))          # a face: someone who has been in before, or a new one who will be remembered
			s.texture = DB.t(Looks.visitor(kind, int(reg.look))); Looks.vary(s, s.texture.resource_path, float(reg.hue))      # the same person looks the same every visit (0.92.0: a child is drawn as one; 1.21.0: and no two collectors are the same man)
			People.arrive(reg); var came: int = -1 if G.sure_sale else Buyers.came(kind)      # 2.1.0: and what they have come for: a card of one rarity
			var nc := {"purse": Buyers.roll(kind, came), "came": came, "n": s, "state": "in", "goal": front_pos(cs, 0.6), "t": 0.0, "age": 0.0, "side": 1.0, "stuck": 0.0, "want": _customer_want() if kind in ["browser", "collector", "patron"] else "", "kind": kind, "isle": String(who.isle), "goods_only": for_goods, "who": reg, "walk": way}
			customers.append(nc); _snack_first(nc)
			if way.is_empty(): bell(); _hello(nc)          # the bell over the door: someone has come in
	_host_town(dt)                                                     # 1.6.0: tonight's tournament players: in to buy in, to their seats, and home again
	if G.clerk() and not queue.is_empty() and queue[0].get("ready", false):                  # the clerk rings them through, one at a time
		clerk_t += dt * G.hand_speed(Crew.clerk())                        # 1.19.0: the quicker they are, the sooner
		if clerk_t >= 3.5 / (1.5 if G.has_study("patter") else 1.0) / (2.0 if G.project("second_till") else 1.0): clerk_t = 0.0; serve(queue[0], Coin.q(int(queue[0].price) * G.counter_gain(queue[0].get("card", {}))), false)
	else: clerk_t = 0.0
	for c in customers.duplicate():
		var s: Sprite2D = c.n; c.t += dt; c.age += dt
		if String(c.state) == "queue": c.goal = till() + till_dir() * line_gap() * queue.find(c)      # the line moves up as those ahead are served
		if not (c.get("walk", []) as Array).is_empty():                                  # 0.90.0: still out on the pavement, on the way in at the door
			var wk: Array = c.walk; var to_w: Vector2 = wk[0] - s.position
			if to_w.length() < 2.0:
				wk.pop_front()
				if wk.is_empty(): c.age = 0.0; bell(); _hello(c)          # the bell over the door: someone has come in
			else: s.position += to_w.normalized() * minf(44.0 * dt, to_w.length()); Looks.go(s, _facing(c, s, to_w), 44.0 * dt)
			continue
		var to: Vector2 = c.goal - s.position
		if to.length() > 5.0 and c.age < 14.0:
			# 1.10.0: they find their way over the floor as the staff do (shop_path), afresh when where they are going changes or something stops them.
			# They used to walk straight at it and shuffle sideways along whatever stood between.
			if not c.has("path") or (c.get("path_to", Vector2.INF) as Vector2).distance_to(c.goal) > 4.0 or c.stuck > 0.5: c["path"] = shop_path(s.position, c.goal) if to.length() > 18.0 or c.stuck > 0.5 else []; c["path_to"] = c.goal; c.stuck = 0.0
			var way: Array = c.path
			while way.size() > 1 and s.position.distance_to(way[0]) < 3.0: way.pop_front()
			if way.size() == 1 and (s.position.distance_to(way[0]) < 3.0 or (way[0] as Vector2).distance_to(c.goal) < 8.0): way.clear()
			var aim_c: Vector2 = (way[0] if not way.is_empty() else c.goal) - s.position
			var before: Vector2 = s.position; s.position = world.slide(s.position, aim_c.normalized() * minf(44.0 * dt, aim_c.length()), 3.0); to = aim_c
			if s.position.distance_to(before) < 0.15: c.stuck += dt
			else: c.stuck = maxf(0.0, c.stuck - dt)
			Looks.go(s, _facing(c, s, to), maxf(16.0 * dt, s.position.distance_to(before))); continue
		s.position = c.goal if c.age >= 14.0 else s.position; c.age = 0.0; c.stuck = 0.0; s.frame = 34 + int(c.t * 2.0) % 2
		match String(c.state):
			"in":
				c.state = "browse"; c.wait = randf_range(1.6, 3.0)
				if randf() < 0.3: remark(c, "browse", {}, false)
			"browse":
				c.wait -= dt
				if c.wait <= 0.0:
					var want: String = c.get("want", ""); var kind: String = String(c.get("kind", "browser")); var pd: Dictionary = DB.PATRONS[kind]
					if c.get("goods_only", false):                        # at the rack: one to three things, then the counter
						var purse_g: int = int(c.get("purse", -1)); var gl := G.pick_goods(kind, true, -1, purse_g)
						if gl.is_empty(): remark(c, "none" if G.goods_stock().is_empty() else "dear", {"want": "card goods"}); G.today()["lost"] = int(G.today().lost) + 1; c.state = "out"; c.goal = door(); continue
						if randf() > float(DB.BUY_GOODS) and not G.sure_sale: _just_looking(c); continue
						var gw: float = float(pd.wait) * G.rank_patience() * G.appeal_patience() * (float(DB.SNACK_WAIT) if c.get("fed", false) else 1.0)
						c["goods"] = gl; c["price"] = 0; c["exact"] = false; c["patience"] = gw; c["wait0"] = gw
						var cases2 := shop_cases()                              # with the goods under their arm, some look in the cases too: a card goes on the same bill
						if not cases2.is_empty() and randf() < float(G.ALSO_CARD.get(kind, 0.3)) * G.basket_k * G.snack_k(c):
							var left_g: int = maxi(0, purse_g - G.goods_total(gl)) if purse_g >= 0 else -1; var pick2 := G.customer_pick("", kind, String(c.get("isle", "")), left_g, int(c.get("came", -1)), c.get("who", {}))
							if not pick2.is_empty() and (randf() <= G.buy_chance(kind, pick2.exact, c) or G.sure_sale):
								c["card"] = pick2.card; c["price"] = pick2.price; c["exact"] = pick2.exact; c["fond"] = pick2.fond; c["also"] = G.customer_also(pick2.card, kind, String(c.get("isle", "")), G.snack_k(c), maxi(0, left_g - int(pick2.price)) if left_g >= 0 else -1, int(c.get("came", -1))); c["also_gold"] = G.also_total(c); c["also_words"] = G.also_words(c)
								c.erase("goods_only"); c.state = "stop"; c.goal = front_pos(cases2[randi() % cases2.size()], 0.6); c["wait"] = randf_range(1.4, 2.4); c.age = 0.0; c.stuck = 0.0; continue
							elif not pick2.is_empty(): pick2.card.erase("held")
						_join_line(c)
						if not G.clerk(): G.tip("serve", "A customer is waiting. Press E at the counter.")
						continue
					var purse: int = int(c.get("purse", -1)); var came: int = int(c.get("came", -1)); var pick := G.customer_pick(want, kind, String(c.get("isle", "")), purse, came, c.get("who", {}))
					G.note_ask(came, -1 if pick.is_empty() else Buyers.rarity(pick.card, kind))
					if pick.is_empty():                                    # nothing in the cases for the likes of them: they say so, and you know what to stock
						var dear: bool = G.too_dear                           # 1.26.0: there was something they liked, and they did not have the money for it
						if _to_bin(c, kind): continue                                # nothing in the cases for them, but something in the bin: they go and look
						remark(c, "dear" if dear else "none", {"want": People.want_words(c)}); People.let_down(c); G.today()["lost"] = int(G.today().lost) + 1
						c.state = "out"; c.goal = door(); continue
					if G.price_tier() == 2 and not pick.exact and randf() < 0.25:      # premium prices: some look at the ticket and put it back
						pick.card.erase("held")
						if _to_bin(c, kind): continue
						remark(c, "dear"); G.today()["lost"] = int(G.today().lost) + 1; c.state = "out"; c.goal = door(); continue
					if randf() > G.buy_chance(kind, pick.exact, c):          # they turn it over, look at the ticket, and put it back
						pick.card.erase("held")
						if _to_bin(c, kind): continue
						_just_looking(c); continue
					var wt: float = float(pd.wait) * G.rank_patience() * G.appeal_patience() * (float(DB.SNACK_WAIT) if c.get("fed", false) else 1.0)
					c["card"] = pick.card; c["price"] = pick.price; c["exact"] = pick.exact; c["fond"] = pick.fond; c["goods"] = []; c["also"] = G.customer_also(pick.card, kind, String(c.get("isle", "")), G.snack_k(c), maxi(0, purse - int(pick.price)) if purse >= 0 else -1, came); c["also_gold"] = G.also_total(c); c["also_words"] = G.also_words(c); c["patience"] = wt; c["wait0"] = wt
					var gn := G.basket_goods(kind, 1 + (c.also as Array).size(), G.snack_k(c))      # cards in hand, some go by the Goods Rack before the counter: sleeves, a binder, a mat, a pack, all on one bill
					if gn > 0 and not racks().is_empty(): c["rack_n"] = gn; c.state = "stop"; c.goal = front_pos(racks()[randi() % racks().size()], 0.6); c["wait"] = randf_range(1.4, 2.4); c.age = 0.0; c.stuck = 0.0
					else: _join_line(c)
					if want != "" and not pick.exact:                      # they asked, you had none: they settle, and you know what to make
						remark(c, String(DB.ASK[want]))
						match want:
							"holo": G.tip("ask_holo", "Customers want holo cards. A few of the cards you print are holo. Put one on display.")
							"graded": G.tip("ask_graded", "Collectors want graded cards. You can grade them at a Grading Desk.")
					if not G.clerk(): G.tip("serve", "A customer is waiting. Press E at the counter.")
			"stop":                                                      # one more stop before the counter: at the Goods Rack with cards in hand, or at a case with goods in hand
				if s.position.distance_to(c.goal) < 9.0 or c.age > 8.0: c.wait -= dt; s.frame = 34 + int(c.t * 3.0) % 2
				if c.wait <= 0.0:
					if c.has("rack_n"): c["goods"] = G.pick_goods(String(c.get("kind", "browser")), false, int(c.rack_n), maxi(Buyers.LEAST, int(c.purse) - int(c.get("price", 0)) - int(c.get("also_gold", 0))) if c.has("purse") else -1); c.erase("rack_n")
					c.age = 0.0; c.stuck = 0.0; _join_line(c)
					if not G.clerk(): G.tip("serve", "A customer is waiting. Press E at the counter.")
			"bin":                                                       # at the Bargain Bin: a moment to rummage, then one card and the money left for it
				c.wait -= dt; s.frame = 34 + int(c.t * 3.0) % 2
				if c.wait <= 0.0:
					if not _bin(s, String(c.get("kind", "browser"))): remark(c, "none", {"want": People.want_words(c)}); People.let_down(c); G.today()["lost"] = int(G.today().lost) + 1
					c.state = "out"; c.goal = door(); c.age = 0.0
			"snack":                                                     # 0.90.0: at the Snack Bar on the way in: fed, they browse in a better mood
				c.wait -= dt; s.frame = 34 + int(c.t * 3.0) % 2
				if c.wait <= 0.0:
					if _snack(s) > 1.0: c["fed"] = true; _happy_mark(c)
					if c.has("entrant") and c.has("snack_got"):
						if c.get("home", false) and not G.host().is_empty(): G.host()["sales"] = int(G.host().sales) + int(c.snack_got)
						else: c["sales"] = int(c.get("sales", 0)) + int(c.snack_got)
						c.erase("snack_got")
					c.state = String(c.get("after_state", "in")); c.goal = c.get("after", door()); c.age = 0.0; c.stuck = 0.0
			"queue":
				if queue.find(c) == 0 and not c.get("ready", false): checkout()      # 1.29.0: somebody is at the counter and next: a sound of its own (the door's bell says somebody came in)
				c["ready"] = queue.find(c) == 0; s.frame = 34 + int(c.t * 2.0) % 2
				c["serving"] = maxf(0.0, float(c.get("serving", 0.0)) - dt)
				if (world.hud.window is SaleWindow and world.hud.window.c == c) or float(c.serving) > 0.0: continue      # being served, here or by another player: the clock stops
				c.patience -= dt
				if c.has("tag") and is_instance_valid(c.tag):
					_tag_spot(c, queue.find(c)); var k: float = clampf(float(c.patience) / float(c.wait0), 0.0, 1.0); var bar: ColorRect = c.tag.get_node("wait"); bar.size.x = 20.0 * k; bar.color = Color("8af0a0") if k > 0.5 else (Color("ffe08a") if k > 0.22 else Color("ff8a7a"))
				if c.patience <= 0.0:
					if c.has("who"): G.loyal_add(c.who, "left")
					walk_out(c, "wait"); G.today()["lost"] = int(G.today().lost) + 1; G.add_rep(-2)
			"paid":
				c.wait -= dt
				if c.wait <= 0.0: c.state = "out"; c.goal = door(); c.age = 0.0
			"toseat": _sit(c)                                            # 1.6.0: at their place at the Play Tables
			"out":
				if c.has("who"): c.who.erase("in")
				customers.erase(c)
				if front != null: front.see_off(s)                          # 0.90.0: out of the door and off along the pavement
				else: s.queue_free()

var also_card_k := 1.0              # the tests turn this up (everyone who came for goods looks in the cases) or off
func _just_looking(c: Dictionary) -> void:
	## A customer who found something and did not buy it. Not a lost sale: nothing was wrong with the shop.
	remark(c, "look"); G.today()["looked"] = int(G.today().get("looked", 0)) + 1
	c.state = "out"; c.goal = door(); c.age = 0.0

func _of_type(type: String) -> Array: return G.state.buildings.filter(func(b): return b.type == type)
func _to_bin(c: Dictionary, kind: String) -> bool:
	## A customer with nothing to buy walks over to the Bargain Bin, if there is one with something in it for them.
	var bins := _of_type("bargain_bin")
	if bins.is_empty() or not G.bin_ready(kind): return false
	c.state = "bin"; c.goal = front_pos(bins[randi() % bins.size()], 0.6); c["wait"] = 1.2; c.age = 0.0; c.stuck = 0.0; return true
func _join_line(c: Dictionary) -> void:
	## To the counter. (0.90.0: the Snack Bar comes first now, on the way in: see _snack_first.)
	c.state = "queue"; queue.append(c); bubble(c)
var snack_roll := -1.0              # the tests set this to decide whether a customer stops for a snack (0 always, 1 never); the game rolls
func _snack_first(c: Dictionary) -> void:
	## 0.90.0: a customer coming in may stop at the Snack Bar first, if it has a meal to spare. Fed, they are 20% likelier to buy whatever
	## they pick up for the rest of their visit (G.snack_k), and wait longer at the counter.
	var bars := _of_type("snack_bar")
	if bars.is_empty() or not G.snack_ready(): return
	if (snack_roll if snack_roll >= 0.0 else randf()) >= float(DB.SNACK_WANT.get(String(c.get("kind", "browser")), 0.6)): return
	c["after"] = c.goal; c.state = "snack"; c.goal = front_pos(bars[randi() % bars.size()], 0.6); c["wait"] = 1.0
func _happy_mark(c: Dictionary) -> void:
	## A small heart over someone the Snack Bar served: they are in a buying mood. It stays for the rest of their visit.
	if not is_instance_valid(c.n) or c.n.has_node("fed"): return
	var hm := Sprite2D.new(); hm.name = "fed"; hm.texture = DB.icon("heart"); hm.scale = Vector2(0.5, 0.5); hm.position = Vector2(7, -37); hm.set_meta("mark", "heart"); hm.z_index = 2; c.n.add_child(hm)

func _bin(s: Sprite2D, kind: String) -> bool:
	## A customer who would have left with nothing takes a card from the Bargain Bin instead.
	var got := G.bin_sale(kind)
	if got <= 0: return false
	world.number(s.position + Vector2(0, -32), "+%s from the bin" % Coin.s(got), Color("ffe08a")); Sfx.play("coin", 0.5); return true

func _snack(s: Sprite2D) -> float:
	## A customer joining the line buys a snack if the Snack Bar has food to spare, and waits longer for it.
	var got := G.snack_sale()
	for c in customers:
		if c.n == s and c.has("entrant"): c["snack_got"] = got
	if got <= 0: return 1.0
	world.number(s.position + Vector2(0, -44), "+%s snack" % Coin.s(got), Color("c8f0a0")); return float(DB.SNACK_WAIT)

# ------------------------------------------------------------------ 0.90.0: repairs at the counter
func _repair_visit(n_cases: int) -> bool:
	## Someone whose card is in the mail comes in to pay for it, or someone brings a worn card in to be restored. Either goes straight to the counter.
	if not G.state.get("shop_open", false) or customers.size() >= 3 + n_cases + 2: return false
	for o in G.pickups_due():
		if customers.any(func(c): return int(c.get("pickup", -1)) == int(o.uid)): continue
		_repair_customer(o, {}); return true
	if G.drop_ready() and not customers.any(func(c): return c.has("drop")) and randf() < G.drop_chance():      # one at a time, so the orders never pass their limit
		var t := G.today(); t["drops"] = int(t.get("drops", 0)) + 1; _repair_customer({}, G.drop_offer()); return true
	return false

func _repair_customer(o: Dictionary, offer: Dictionary) -> Dictionary:
	## In through the door and up to the counter: to pay for order o, or to leave the card in offer.
	var who: Dictionary; var kind := "browser"
	if not o.is_empty():
		kind = String(o.kind); who = G.regular_by(int(o.who))
		if who.is_empty(): who = {"id": int(o.who), "name": String(o.name), "kind": kind, "look": int(o.look), "hue": float(o.hue), "known": true}      # the town forgot them; the order did not
	else:
		var p := G.roll_patron(); kind = "browser" if String(p.kind) in ["kid", "tourist"] else String(p.kind); who = G.visitor(kind, String(p.isle))
	var s := Sprite2D.new(); s.hframes = 17; s.vframes = Looks.ROWS; s.offset = Vector2(0, -17)
	s.texture = DB.t(Looks.visitor(kind, int(who.get("look", 0)))); Looks.vary(s, s.texture.resource_path, float(who.get("hue", 0.0)))
	var e: Vector2i = shop_zone().entry; s.position = Vector2(e.x * T, (e.y + 1.5) * T); world.ents.add_child(s)
	People.arrive(who)
	var w: float = float(DB.PATRONS[kind].wait) * G.rank_patience() * 1.5
	var c := {"n": s, "state": "stop", "goal": till() + till_dir() * line_gap() * (queue.size() + 1), "t": 0.0, "age": 0.0, "side": 1.0, "stuck": 0.0, "want": "", "kind": kind, "isle": "", "who": who,
		"goods": [], "exact": false, "patience": w, "wait0": w, "wait": 0.3}
	if o.is_empty(): c["drop"] = offer; c["price"] = 0
	else: c["pickup"] = int(o.uid); c["price"] = G.repair_fee(o)
	customers.append(c)
	bell()
	if not G.clerk(): G.tip("repair", "A customer has a card for you to restore. Press E at the counter.")
	return c

func counter_text(c: Dictionary) -> String:
	## What the interact key says at the counter for a repair or a buy-in; "" for an ordinary sale.
	if c.has("entrant"): return "Take %s's buy-in: %s gold" % [String(c.get("ename", "a player")), Coin.s(int(c.get("bill", bill(c))))]
	if c.has("drop"): return "Accept a repair"
	if c.has("pickup"): return "Repair pickup: %s gold" % Coin.s(int(c.get("bill", bill(c))))
	return ""

func _repair_serve(c: Dictionary, by_player: bool, who := "") -> void:
	## A card left for repair, or the fee for one paid. Served by you, a friend or the clerk alike.
	var s: Sprite2D = c.n; var got := 0
	if c.has("drop"):
		var o := G.take_repair(c.get("who", {}), String(c.get("kind", "browser")), c.drop); c.erase("drop")
		world.number(s.position + Vector2(0, -34), "Due day %d" % int(o.due), Color("e8e0ff")); Sfx.play("paper", 0.7)
		if who != "": last_sale = "%s accepted %s's card for repair." % [who, String(o.name)]
	else:
		var o := G.repair_by(int(c.pickup))
		got = G.pay_repair(o, by_player) if not o.is_empty() else 0
		paid_t = 0.6; world.number(s.position + PAID_UP, "+%s gold" % Coin.s(got), Color("ffe08a"), true); FxSheet.play(world.fx_root, "coins", s.position + Vector2(0, 2), "gold"); Sfx.play("till", 0.9)
		remark(c, "fixed" if G.repair_late(o) == 0 else "late", {}, true, AFTER_GOLD)
		if c.has("who") and G.repair_late(o) == 0: c.who["mended"] = int(G.state.day)
		if who != "": last_sale = "%s took %s gold for a repair." % [who, Coin.s(got)]
	if by_player: G.prof_gain("charisma", 2)
	queue.erase(c); c.state = "paid"; c.wait = 1.1; c.goal = s.position
	if c.has("tag") and is_instance_valid(c.tag): c.tag.queue_free()

static var _marks := {}
static func mark_tex(id: String) -> Texture2D:
	## 0.90.0: the little pictures held up over a customer at the counter: "worn", a dog-eared, creased card; "mail", a sealed envelope.
	if _marks.has(id): return _marks[id]
	var rows: Array = {"worn": [".kkkkkkk...", "kccccccbk..", "kcpppppbsk.", "kcpqpppbssk", "kcppqppbbbk", "kcpppqpppck", "kcppppqppck", "kcpppppqpck",
		"kcpppppppck", "kccccccccck", "kclllllllck", "kccccccccck", "kcllllcccck", "kccccccccck", ".kkkkkkkkk."],
		"mail": ["kkkkkkkkkkkkk", "kbcccccccccbk", "kcbcccccccbck", "kccbcccccbcck", "kcccbbrbbccck", "kccccrrrcccck", "kcccccrccccck", "kcccccccccccK", "kkkkkkkkkkkkk"]}[id]
	var pal := {"k": Color("3a2630"), "K": Color("2a1a22"), "c": Color("f6ecd2"), "s": Color("cbb68e"), "S": Color("cbb68e"), "p": Color("9fb08a"), "q": Color("7a8c6a"), "b": Color("a8875a"), "l": Color("bfae8c"), "r": Color("c0403a")}
	var img := Image.create(String(rows[0]).length(), rows.size(), false, Image.FORMAT_RGBA8)
	for y in rows.size():
		for x in String(rows[y]).length():
			var ch := String(rows[y])[x]
			if pal.has(ch): img.set_pixel(x, y, pal[ch])
	_marks[id] = ImageTexture.create_from_image(img); return _marks[id]

func _repair_tag(c: Dictionary, l: Label) -> void:
	## Over a customer at the counter with a repair: the worn card they hold up, or the price of one and the envelope it came back in.
	var ic := Sprite2D.new(); ic.name = "icon"; ic.texture = mark_tex("worn" if c.has("drop") else "mail"); ic.centered = true
	if c.has("drop"): l.text = ""; ic.position = Vector2(12, 4)
	else: l.add_theme_color_override("font_color", Color("ffe08a")); ic.position = Vector2(-4, 7)
	l.set_meta("mark", ["worn" if c.has("drop") else "mail", ic.position]); l.add_child(ic)

const ROAD_G := ["nat", "path", "ruin_floor"]
func _small(type: String) -> bool: return DB.BUILDINGS[type].get("drag", false) or Decor.is_decor(type) or type in ["training_yard"]      # 0.90.0: every decoration is set down lightly
func is_paving() -> bool: return placing != "" and moving.is_empty() and (DB.BUILDINGS[placing].kind == "road" or DB.BUILDINGS[placing].get("drag", false))

func set_road(t: Vector2i, style: int) -> void:
	## style: 1 carpet, 2 tiles, 0 back to bare boards.
	G.state.roads = G.state.roads.filter(func(r): return int(r[0]) != t.x or int(r[1]) != t.y)
	if style > 0: G.state.roads.append([t.x, t.y, style - 1])
	var bare: int = world.gi.planks if (world.shop_side(t) != "back" or world.up_rect().has_point(t)) else world.gi.workfloor
	world._put(t.x, t.y, [bare, world.gi.rug, world.gi.tile][style], 13, world.solid[t.y * World.N + t.x] & 4); world.rebake(Rect2i(t.x, t.y, 1, 1))

func _erase_at(t: Vector2i) -> void:
	if world.shop_side(t) not in ["front", "back"]: return
	if DB.BUILDINGS[placing].kind == "road":
		world._need(t.x, t.y)
		if world.solid[t.y * World.N + t.x] & 4 == 0 and world.ground_at(t) in [world.gi.rug, world.gi.tile]: set_road(t, 0); Sfx.play("step", 0.6)
	else:
		for b in G.state.buildings:
			if DB.BUILDINGS[b.type].get("drag", false) and int(b.tx) == t.x and int(b.ty) == t.y: demolish(b); return

func _dock(nm: String, si := 0) -> void:
	var dt: Vector2i = world.dock_tile(nm, si); var own: bool = not Landing.yard(nm, si).is_empty(); var s: Sprite2D = Landing.dock(self, nm, si, dt) if own else _npc_building("blimp_dock", dt)      # 1.9.0: each landing its own
	var ship := Airship.moor(s, nm if own else "home", si if own else 3)      # 1.17.0: and its blimp, a picture of its own
	if glow != null: glow.add(ship, String(ship.get_meta("cell")), true)
	things.append({"pos": world.dock_pos(nm, si), "r": 30.0, "text": "Look at the mail blimp", "cb": world.hud.open_blimp})

func _npc_building(id: String, t: Vector2i) -> Sprite2D:
	var d: Dictionary = DB.batlas[id]
	var s := Sprite2D.new(); s.texture = DB.building_tex(id); s.centered = false; s.offset = Vector2(-int(d.w) / 2, -int(d.h) + 2)
	s.position = Vector2((t.x + int(d.tw) / 2.0) * T, (t.y + int(d.th)) * T); world.ents.add_child(s)
	_solid(Rect2i(t.x, t.y, int(d.tw), int(d.th)), true)
	if not id.begins_with("npc_stall"): Lighting.spot(world.light_root, "window", s.position + Vector2(0, -4), 1.2)      # 0.92.0: a shop's lit front
	_lights_of(s, d)
	if d.has("glass") and glow != null: glow.add(s, id, true)
	return s

func _solid(r: Rect2i, on: bool) -> void:
	if life != null: life.stale = true                                 # the town's streets have changed
	for y in range(r.position.y, r.end.y):
		for x in range(r.position.x, r.end.x):
			world._need(x, y); var i := y * World.N + x
			world.solid[i] = (world.solid[i] | 4) if on else (world.solid[i] & ~4)

func wall_taken(row: int, x: int) -> bool:
	## 0.90.0: whether a wall piece hangs on this room's back wall at this column or the one either side (the wall's own shelves and frames step aside).
	for b in G.state.buildings:
		if int(b.get("ty", -1)) != row or Decor.spot(String(b.type)) != "wall" or int(b.get("hang", 0)) != 0: continue
		if x >= int(b.tx) - 1 and x <= int(b.tx) + int(DB.fix(String(b.type), 0).tw): return true
	return false
func _decor_node(b: Dictionary, s: Sprite2D, d: Dictionary) -> void:
	## 0.90.0: a decoration in the shop. A wall piece is drawn where it hangs but sorted with the wall, so anyone standing in front of
	## it passes in front; a rug lies under everything; anything that has a flame or a lamp in it glows.
	## 0.93.0: a wall piece in the high row hangs ROW_LIFT higher; one on a freestanding wall is sorted just in front of that wall; a ceiling
	## piece throws a soft shadow on the floor under it; a window piece sits in its pane (or the box under it); an outside piece is lit as the street is.
	var sp := Decor.spot(String(b.type)); var wall := sp == "wall"
	if wall:
		s.position.y = int(b.ty) * T + 1; s.offset.y += T - 1 - (Decor.ROW_LIFT if int(b.get("row", 0)) == 1 else 0); room.queue_redraw(); room.wall_rev += 1
	elif sp == "rug": s.z_index = -6
	elif sp == "window": _window_pose(b, s)
	elif sp == "over":
		var cords := Node2D.new(); cords.position = s.offset + Vector2(0, int(d.get("hy", 0))); s.add_child(cords)      # its cords run on up out of sight, to the ceiling
		cords.draw.connect(func():
			for hx in d.get("hooks", []):
				for k in 10: cords.draw_rect(Rect2(float(hx), -4.0 * (k + 1), 1.0, 4.0), Color(0.16, 0.13, 0.19, 0.9 - k * 0.09)))
		var sh := Sprite2D.new(); sh.texture = DB.t("fx/light_soft"); sh.z_index = -5; sh.modulate = Color(0.08, 0.05, 0.1, 0.42)
		var tex_w := float(sh.texture.get_width()); sh.scale = Vector2(int(d.tw) * T * 1.1 / tex_w, int(d.th) * T * 0.9 / tex_w)
		sh.position = s.position + Vector2(0, -int(d.th) * T / 2.0); world.ents.add_child(sh); s.set_meta("shadow", sh)
	if outside(b): s.set_meta("out", true); s.modulate = out_tint
	var lt := fix_light(s, d)                                          # 0.92.0: the light its picture gives off, where it glows (a candle, a lamp, a hearth, a crystal)
	if lt != null: s.set_meta("light", lt)
	elif DB.BUILDINGS[b.type].get("light", false):
		var l: PointLight2D = world._town_light(s.position + Vector2(0, (-20.0 if wall else -float(int(d.h)) * 0.55)), 0.8 if int(d.tw) < 2 else 1.1, Color(1.0, 0.82, 0.55)); s.set_meta("light", l)
	var at := mid_of(b) + Vector2(0, 3)
	if wall: at = Vector2((int(b.tx) + int(d.tw) / 2.0) * T, int(b.ty) * T + 10.0)
	if sp in ["window", "street"] or outside(b): return                 # out past the front wall: reached from the Decorate screen, not on foot
	things.append({"pos": at, "r": 16.0 + maxi(int(d.tw), int(d.th)) * 4.0 if sp != "rug" else 12.0, "text": DB.BUILDINGS[b.type].name, "cb": world.hud.open_building.bind(b), "uid": int(b.uid)})

# ------------------------------------------------------------------ 0.93.0: where a decoration may go
signal acted(rec: Dictionary)   # 0.93.0: a change made to the shop (placed, moved, turned, painted, put away): the Decorate screen keeps them to undo
var place_row := 0          # a wall piece being placed: the row it goes in (0 eye level, 1 high)
var place_hang := 0         # a wall piece being placed: the freestanding wall it goes on (its uid), or 0 for a room's back wall
var place_pane := -1        # a window piece being placed: which pane of the shop window
var out_tint := Color.WHITE # what ShopFront says the light out in the street is (darker and bluer at night)
const ROW_SPLIT := 21       # pixels above a wall's foot where the eye-level row ends and the high row begins

func street_rect() -> Rect2i:
	## 0.93.0: the pavement in front of the shop that takes outside pieces: two rows along the front wall, a little past each corner.
	var r: Rect2i = world.shop_rect(); return Rect2i(r.position.x - 3, r.end.y + 1, r.size.x + 6, 2)
func door_cols() -> Vector2i:
	## The columns of the street door: the way in is kept clear. [first, past the last]
	var r: Rect2i = world.shop_rect(); var dx := r.position.x + r.size.x / 2; return Vector2i(dx - World.DOOR_HALF - 1, dx + World.DOOR_HALF + 1)      # and its posts, where the open sign hangs
func outside(b: Dictionary) -> bool:
	## A piece out past the front wall: on the pavement, or in the shop window.
	var sp := Decor.spot(String(b.type))
	return sp in ["street", "window"] or (sp == "floor" and Decor.is_decor(String(b.type)) and world != null and street_rect().has_point(Vector2i(int(b.tx), int(b.ty))))
func can_go_out(type: String) -> bool:
	## What may stand on the pavement: the outside pieces, and any plant.
	return Decor.spot(type) == "street" or (Decor.is_decor(type) and Decor.spot(type) == "floor" and String(Decor.CATALOG[type].cat) == "plant")
func by_uid(uid: int) -> Dictionary:
	for b in G.state.buildings:
		if int(b.get("uid", 0)) == uid: return b
	return {}
func hung_on(uid: int) -> Array: return G.state.buildings.filter(func(b): return int(b.get("hang", 0)) == uid)
func face_of(p: Dictionary) -> Rect2:
	## A freestanding wall's face, in pixels: where wall pieces can hang on it (one or two rows over its columns).
	var f: Array = Decor.FACES[String(p.type)]
	var foot := float((int(p.ty) + 1) * T); var h := 3.0 + ROW_SPLIT + (Decor.ROW_LIFT if int(f[1]) > 1 else 0) - 3.0
	return Rect2(float(int(p.tx) * T), foot - h - 3.0, float(int(f[0]) * T), h + 3.0)
func part_at(m: Vector2) -> Dictionary:
	## The freestanding wall whose face the mouse is over, if any (the nearest, if two overlap on screen).
	var best := {}; var by := -1e9
	for p in G.state.buildings:
		if not Decor.FACES.has(String(p.type)) or (not moving.is_empty() and is_same(p, moving)): continue
		if face_of(p).grow(2).has_point(m) and float(p.ty) > by: best = p; by = float(p.ty)
	return best
func panes() -> Array: return front.panes() if front != null else []
func pane_of(b: Dictionary) -> int: return int(b.get("pane", -1))
func pane_at(mx: float) -> int:
	var best := -1; var bd := 1e9; var ps := panes()
	for i in ps.size():
		var dd := absf(mx - (float(ps[i][0]) + float(ps[i][1])) / 2.0)
		if dd < bd: bd = dd; best = i
	return best
func _window_pose(b: Dictionary, s: Sprite2D) -> void:
	## A window piece: in the glass, cut to its pane's width and to the height of the glass, sitting on the sill; or in the box under the pane.
	var ps := panes(); var i := pane_of(b)
	if i < 0 or i >= ps.size(): s.visible = false; return
	var p: Array = ps[i]; var mid := (float(p[0]) + float(p[1])) / 2.0; var y1 := float(world.shop_rect().end.y * T)
	if Decor.slot(String(b.type)) == "box": s.position = Vector2(roundf(mid), y1 + ShopFront.SILL + 9.0); s.offset.x = -float(s.texture.get_width()) / 2.0; return
	var tex: AtlasTexture = s.texture; var full: Rect2 = tex.region; var pw := floorf(float(p[1]) - float(p[0])); var keep := minf(full.size.y, 12.0)
	var cut := AtlasTexture.new(); cut.atlas = tex.atlas; var cw := minf(full.size.x, pw)
	cut.region = Rect2(full.position.x + floorf((full.size.x - cw) / 2.0), full.end.y - keep, cw, keep); s.texture = cut
	s.centered = false; s.offset = Vector2(-floorf(cw / 2.0), -keep); s.position = Vector2(roundf(mid), y1 + 13.0); s.z_index = -8
func place_info() -> Dictionary: return {"row": place_row, "hang": place_hang, "pane": place_pane}

func tint_out(c: Color) -> void:
	## ShopFront: how light it is out in the street now. What stands on the pavement or in the window is lit the same.
	out_tint = c
	for uid in nodes:
		var n: Sprite2D = nodes[uid]
		if n.has_meta("out"): n.modulate = c

func keep_street() -> void:
	## 0.93.0: the shop has grown and its front wall moved out: what stands on the pavement moves out with it, and a window piece whose
	## pane is gone is put away. Safe to call any time (it does nothing when the front has not moved).
	if world == null or Net.client(): return
	var y1: int = world.shop_rect().end.y; var was := int(G.state.get("street_y", y1)); G.state["street_y"] = y1
	var dy := y1 - was; var ps := panes(); var moved := false
	for b in G.state.buildings.duplicate():
		var sp := Decor.spot(String(b.type))
		if sp == "window" and (pane_of(b) < 0 or pane_of(b) >= ps.size()): store(b, true); moved = true; continue
		if dy != 0 and Decor.is_decor(String(b.type)) and sp in ["street", "floor"] and int(b.ty) > was and int(b.ty) <= was + 3:
			if nodes.has(int(b.uid)): _remove_node(b)
			b.ty = int(b.ty) + dy; moved = true
			if _street_why(String(b.type), Vector2i(int(b.tx), int(b.ty)), posmod(int(b.get("rot", 0)), 4)) != "": G.state.buildings.erase(b); G.store_add(String(b.type)); continue
			_add_node(b)
		elif dy != 0 and sp == "window" and nodes.has(int(b.uid)): _remove_node(b); _add_node(b)
	if moved: G.changed.emit()

## 0.93.0: what used to stand outside the shop and hang on its walls by itself becomes decorations of the player's own: the board, the
## pots, the bargain crate, the bench and the lamps out front are placed where they stood (anything that no longer fits is put away), the
## window boxes go in the shop window, and a shop that has been open a while is given the shelves, frames and odds and ends that used to
## line its walls, in storage, to set out wherever the player likes.
const STOOP_AS := {"board": "d_chalk_board", "pot": "d_fern_urn", "bargain": "d_card_spinner", "bench": "d_street_bench", "lamp": "d_street_lamp"}
const OLD_CLUTTER := {"d_card_case": 2, "d_proof_frame": 2, "d_poster": 1, "d_cat_chair": 1, "d_fern": 1}
func migrate93() -> void:
	if G.state.get("decor93", false) or Net.client() or world == null: return
	G.state["decor93"] = true; G.state["street_y"] = world.shop_rect().end.y
	if not G.state.has("decor_store"): G.state["decor_store"] = {}
	var old_shop: bool = int(G.state.get("day", 1)) > 1 or not G.state.buildings.is_empty()
	if not old_shop: return
	var r: Rect2i = world.shop_rect(); var dc := r.position.x + r.size.x / 2; var sr := street_rect()
	for it in G.state.get("stoop", ShopFront.STOOP):
		var k := String(it[0])
		if k == "planter":                                             # a window box under every other pane
			for i in range(0, panes().size(), 2):
				if _window_why("d_win_flowers", {"pane": i}) == "": _put93("d_win_flowers", Vector2i(dc, r.end.y), {"pane": i})
			continue
		if not STOOP_AS.has(k): continue
		var type: String = STOOP_AS[k]; var d: Dictionary = DB.fix(type, 0)
		var t := Vector2i(dc + int(round(float(it[1]))) - int(d.tw) / 2, sr.position.y + (0 if float(it[2]) < 2.5 else 1) + 1 - int(d.th))
		t.y = clampi(t.y, sr.position.y, sr.end.y - int(d.th))
		var done := false
		for dxx in [0, -1, 1, -2, 2]:                                  # where it stood, or the nearest place along the pavement that is free
			var tt := t + Vector2i(dxx * (-1 if float(it[1]) < 0.0 else 1), 0)
			if _street_why(type, tt, 0) == "": _put93(type, tt, {}); done = true; break
		if not done: G.store_add(type)
	G.state.erase("stoop")
	for k in OLD_CLUTTER:
		if DB.BUILDINGS.has(k): G.store_add(k, int(OLD_CLUTTER[k]))
	G.changed.emit()
func _put93(type: String, t: Vector2i, info: Dictionary) -> void:
	var b := {"uid": G.uid(), "type": type, "tx": t.x, "ty": t.y, "lvl": G.first_model(type), "prog": 0.0, "on": true, "rot": 0}
	_set_spot(b, t, info); G.state.buildings.append(b); _add_node(b)

func fix_light(s: Sprite2D, d: Dictionary) -> LightSpot:
	## 0.92.0: a fixture or decoration whose picture gives off light names its kind in its atlas entry ("light": "candle", "lamp", "hearth"...)
	## and where in the picture the glow is (lx, ly); the light is put there, mirrored with the picture, and freed with it (meta "light").
	var kind := String(d.get("light", ""))
	if kind == "" or not Lighting.KINDS.has(kind): return null
	var px := float(d.get("lx", int(d.w) / 2.0))
	if s.flip_h: px = float(int(d.w)) - px
	var k := 1.0 if int(d.get("tw", 1)) < 2 else 1.15
	if kind == "lamp" and int(d.get("tw", 1)) >= 2: k = 0.5          # a lamp on a bench or a counter is a desk lamp: a small warm pool, not a room's worth
	return Lighting.spot(world.light_root, kind, s.position + s.offset + Vector2(px, float(d.get("ly", int(d.h) / 2.0))), k)

func _pave(_r: Rect2i) -> void: pass      # indoors there is nothing to pave: the floor is already laid

func _add_node(b: Dictionary) -> void:
	var d: Dictionary = fx(b); var rot := posmod(int(b.get("rot", 0)), 4)
	var s := Sprite2D.new(); s.texture = DB.fixture_tex(b.type, rot, int(b.get("lvl", 1))); s.centered = false; s.offset = Vector2(-int(d.w) / 2, -int(d.h) + 2 - int(d.get("pad", 0))); s.set_meta("lvl", int(b.get("lvl", 1)))      # 0.90.0: pad: a wall piece's picture has no empty floor under it
	s.position = Vector2((int(b.tx) + int(d.tw) / 2.0) * T, (int(b.ty) + int(d.th)) * T); world.ents.add_child(s); nodes[int(b.uid)] = s; s.set_meta("was", {"uid": int(b.uid), "type": String(b.type), "tx": int(b.tx), "ty": int(b.ty), "rot": rot, "row": int(b.get("row", 0)), "hang": int(b.get("hang", 0)), "pane": int(b.get("pane", -1))})
	s.flip_h = b.get("flip", false) and rot == 0; s.self_modulate = DB.TINTS[int(b.get("tint", 0)) % DB.TINTS.size()][1]
	_solid_b(b, true)
	if DB.BUILDINGS[b.type].get("drag", false): return
	if Decor.is_decor(String(b.type)):                                 # 0.90.0: a decoration: hung on the wall, laid on the floor, or standing
		_decor_node(b, s, d); return
	var lt := fix_light(s, d)                                          # 0.92.0: a fixture that gives off light (a lamp, a fire, a glowing machine) lights the room from where it glows
	if lt != null: s.set_meta("light", lt)
	elif b.type in ["town_hall", "forge", "kitchen", "smelter", "alchemist", "library", "museum", "lamp", "brazier", "fountain", "tavern"] and not DB.fatlas.has(DB.look(String(b.type), int(b.get("lvl", 1))) + "_0"):
		var l: PointLight2D = world._town_light(s.position + Vector2(0, -12 if b.type != "lamp" else -24), 1.2 if b.type != "lamp" else 1.6, Color(1.0, 0.8, 0.5)); s.set_meta("light", l); if b.type == "lamp": l.texture_scale *= 1.5
	if b.type in ["kitchen", "smelter", "alchemist"]:                 # 0.88.0: smoke from the chimney (vapour off the flasks) only while it is being worked
		var sm := CPUParticles2D.new(); sm.texture = DB.t("fx/puff"); sm.amount = 7; sm.lifetime = 2.4; sm.position = Vector2(0, -int(d.h) + 6); sm.z_index = 1; sm.direction = Vector2(0.3, -1); sm.spread = 14.0
		sm.gravity = Vector2.ZERO; sm.initial_velocity_min = 6.0; sm.initial_velocity_max = 10.0; sm.scale_amount_min = 0.14; sm.scale_amount_max = 0.29; sm.color = Color(0.92, 0.9, 0.88, 0.55); s.add_child(sm)
		if b.type == "smelter": sm.amount = 10; sm.color = Color(0.55, 0.52, 0.52, 0.6); sm.initial_velocity_max = 13.0
		if b.type == "alchemist": sm.amount = 5; sm.lifetime = 1.6; sm.position = Vector2(0, -int(d.h) + 10); sm.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE; sm.emission_rect_extents = Vector2(int(d.w) / 3.0, 1); sm.color = Color(0.85, 0.95, 0.9, 0.4); sm.initial_velocity_min = 4.0; sm.initial_velocity_max = 7.0
		sm.emitting = false; s.set_meta("smoke", sm)
	if b.type in ["kitchen", "smelter"] and rot == 0:                  # 0.88.0: the firebox mouth glows while the fire is worked (drawn only facing the front, where the mouth shows)
		var g := Sprite2D.new(); g.texture = DB.t("fx/light_soft"); var cm := CanvasItemMaterial.new(); cm.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD; g.material = cm
		g.position = Vector2(8.5 if s.flip_h else -8.5, -12); g.modulate = Color(1.0, 0.55, 0.2, 0.5); g.scale = Vector2(0.11, 0.05); g.z_index = 1; g.visible = false; s.add_child(g); s.set_meta("fire", g)
	if b.type == "town_hall":                                         # the counter is a checkout and nothing else: with a customer at it, nearest() offers to serve them; without one, it says so
		things.append({"pos": mid_of(b) + Vector2(0, 3), "r": 19.0 + maxi(int(d.tw), int(d.th)) * 5.5, "text": "Checkout  (nobody is waiting)", "uid": int(b.uid), "cb": func():
			G.toast.emit("Customers pay here. Press %s for the shop menu." % G.key_name("shop"), "house"); Sfx.play("ui_click", 0.5)})
		return
	things.append({"pos": mid_of(b) + Vector2(0, 3), "r": 19.0 + maxi(int(d.tw), int(d.th)) * 5.5, "text": DB.BUILDINGS[b.type].name, "cb": world.hud.open_building.bind(b), "uid": int(b.uid)})

# ------------------------------------------------------------------ interaction
func nearest() -> Dictionary:
	## What the interact key would use right now. A door always wins over a villager standing in front of it.
	if world.dig != null and world.dig.on() and world.dig.rails != null and world.dig.rails.ride != null: return world.dig.rails.near()      # in a mine cart
	var best := {}; var bd := 1e9
	for th in things:
		var d: float = world.player.position.distance_to(th.pos)
		if th.has("wide"): d = Vector2(maxf(0.0, absf(world.player.position.x - th.pos.x) - float(th.wide)), world.player.position.y - th.pos.y).length()
		if d < th.r and d < bd: bd = d; best = th
	if world.dig != null and world.dig.on() and best.is_empty() and world.dig.danger != null and not world.dig.danger.near().is_empty(): return world.dig.danger.near()
	if world.dig != null and world.dig.on() and best.is_empty(): return world.dig.build.near_bed()      # a garden bed under the shop
	if world.in_shop():                                                                       # the counter, when someone is waiting at it, and the sign by the door
		var pp: Vector2 = world.player.position
		if Net.client() and not Net.till.is_empty() and pp.distance_to(till() - till_dir() * 14.0) < 38.0:      # playing together: the customer at the counter is in the host's game, and any player may serve them
			var rc: Dictionary = Net.till.duplicate(true); rc["remote"] = true
			if rc.has("entrant"): return {"pos": till(), "r": 40.0, "text": counter_text(rc), "cb": func(): serve(rc, 0, true)}      # 1.6.0: a buy-in, taken for the host
			return {"pos": till(), "r": 40.0, "text": counter_text(rc) if counter_text(rc) != "" else "Serve the %s: %s gold" % [String(rc.what), Coin.s(int(rc.bill))], "cb": func(): world.hud.open(SaleWindow.new(world.hud, self, rc))}
		if not queue.is_empty() and queue[0].get("ready", false) and queue[0].has("entrant") and pp.distance_to(till() - till_dir() * 14.0) < 38.0:      # 1.6.0: a buy-in: no haggling
			var ec: Dictionary = queue[0]; return {"pos": till(), "r": 40.0, "text": counter_text(ec), "cb": func(): serve(ec, 0, true)}
		var seat_t := _your_seat_thing(pp)
		if not seat_t.is_empty(): return seat_t
		if not queue.is_empty() and queue[0].get("ready", false) and pp.distance_to(till() - till_dir() * 14.0) < 38.0:
			return {"pos": till(), "r": 40.0, "text": counter_text(queue[0]) if counter_text(queue[0]) != "" else "Serve the %s: %s gold" % [carrying(queue[0]).to_lower() if not queue[0].has("card") else carrying(queue[0]), Coin.s(bill(queue[0]))], "cb": func(): world.hud.open(SaleWindow.new(world.hud, self, queue[0]))}
		if world.upstairs_at(pp):                                                                           # 0.74.0: upstairs: the stairs down, a bed and a chest in each bedroom
			if pp.distance_to(world.up_stair_spot()) < 24.0 and (best.is_empty() or bd > 14.0): return {"pos": world.up_stair_spot(), "r": 24.0, "text": "Go downstairs", "cb": func(): DoorFade.go(world, world.use_stairs)}
			if pp.distance_to(world.mirror_spot()) < 20.0: return {"pos": world.mirror_spot(), "r": 20.0, "text": "Look in the mirror  (change how you look)", "cb": func(): world.hud.open(MirrorWindow.new(world.hud))}      # 0.92.11
			for i in World.BEDROOMS:
				if pp.distance_to(world.up_bed_spot(i)) < 20.0:
					if G.can_sleep(): return {"pos": world.up_bed_spot(i), "r": 20.0, "text": "Go to bed  (sleep until %s)" % G.clock_text(DB.DAY_START), "cb": func(): world.go_to_bed(false)}
					return {"pos": world.up_bed_spot(i), "r": 20.0, "text": "Bed  (available from %s)" % G.clock_text(DB.BED_FROM), "cb": func(): G.toast.emit("It's too early to sleep. You can go to bed from %s." % G.clock_text(DB.BED_FROM), "house")}
				if pp.distance_to(world.up_chest_spot(i)) < 20.0: return {"pos": world.up_chest_spot(i), "r": 20.0, "text": "Open the chest", "cb": func(): world.hud.open(ChestWindow.new(world.hud, i))}
		elif pp.distance_to(world.bed_spot()) < 24.0 and (best.is_empty() or bd > 14.0):                    # the stairs up
			return {"pos": world.bed_spot(), "r": 24.0, "text": "Go upstairs", "cb": func(): DoorFade.go(world, world.use_stairs)}
		elif pp.distance_to(world.cellar_spot()) < 24.0 and (best.is_empty() or bd > 14.0):                 # and the stairs down
			return {"pos": world.cellar_spot(), "r": 24.0, "text": "Go down to the basement", "cb": func(): world.dig.use_hatch()}
		if pp.distance_to(world.bin_spot()) < 28.0 and (best.is_empty() or bd > 14.0):                     # 0.61.1: the Finished Cards bin in the back room
			var n_fr: int = G.fresh_cards().size()
			return {"pos": world.bin_spot(), "r": 28.0, "text": "Finished cards  (%d)" % n_fr if n_fr > 0 else "Finished cards  (empty)", "cb": func(): world.hud.open(TrayWindow.new(world.hud))}
		if pp.distance_to(world.stock_spot()) < 30.0 and (best.is_empty() or bd > 14.0):                   # the stock hatch: opens the stock, where you store or take what you choose
			var loose := G.bag_loose()                                                                       # 0.75.0: the hatch opens the stock: you store what you choose, by hand
			return {"pos": world.stock_spot(), "r": 30.0, "text": "Open the stock  (carrying %d)" % loose if loose > 0 else "Open the stock", "cb": func(): world.hud.open(ShelfWindow.new(world.hud))}
		if sign_node != null and is_instance_valid(sign_node) and pp.distance_to(sign_node.position + Vector2(0, 14)) < 20.0 and (best.is_empty() or best.has("wide") and absf(pp.x - best.pos.x) > 22.0):      # (in the middle of the doorway it is the door)
			if G.before_open():                                        # 2.2.2: before 2 the sign can keep the shop closed for the day
				if G.shut_today(): return {"pos": sign_node.position, "r": 22.0, "text": "Open the shop today", "cb": flip_sign}
				if Net.client(): return {"pos": sign_node.position, "r": 22.0, "text": "Keep the shop closed today", "cb": flip_sign}      # only the host can skip ahead
				return {"pos": sign_node.position, "r": 22.0, "text": "Wait until the shop opens  (%s)" % G.clock_text(DB.SHOP_OPEN), "cb": world.wait_to_open, "also": flip_sign, "also_says": "Keep it closed today"}
			if not G.shop_hours(): return {"pos": sign_node.position, "r": 22.0, "text": "Closed until %s" % G.opens_at(), "cb": flip_sign}
			return {"pos": sign_node.position, "r": 22.0, "text": "Close the shop for today" if G.state.get("shop_open", false) else "Open the shop", "cb": flip_sign}
	if not world.in_shop() and world.in_house() == "" and grand != null and is_instance_valid(grand):      # the Grand Card Hall: looked over, and built on, from its own steps
		grand_sync(); var gd: float = Vector2(maxf(0.0, absf(world.player.position.x - grand.position.x) - 26.0), world.player.position.y - grand.position.y - 18.0).length()
		if gd < 34.0 and gd < bd: bd = gd; best = {"pos": grand.position + Vector2(0, 14), "r": 60.0, "text": "The Grand Card Hall" if GrandHall.stage() > 0 else "An empty lot: the Grand Card Hall will stand here", "cb": func(): world.hud.open(GrandWindow.new(world.hud))}
	if not world.in_shop() and world.in_house() == "":                                        # the crates waiting by the shop door (anyone playing may carry them in): lifted one at a time, and carried in through it
		var cd: float = world.player.position.distance_to(crate_spot() + Vector2(13, -4)); var dd: float = world.player.position.distance_to(world.shop_door())
		if not carried.is_empty():
			if dd < 30.0 and dd <= cd: return {"pos": world.shop_door(), "r": 30.0, "text": "Carry it in: %s" % G.crate_words(carried), "cb": put_crate}
			if cd < 24.0: return {"pos": crate_spot(), "r": 24.0, "text": "Put the crate back", "cb": drop_crate.bind(false)}
		elif G.crates_waiting() > 0 and cd < 24.0 and cd < bd: bd = cd; best = {"pos": crate_spot(), "r": 24.0, "text": "Pick up a crate (%d waiting)" % G.crates_waiting(), "cb": pick_crate}
	if not world.in_shop() and world.in_house() == "":                                        # the notice boards round the square: a flier on each brings people in for a few days
		for bid in boards:
			var bs: Sprite2D = boards[bid]
			if not is_instance_valid(bs): continue
			var left: int = G.board_days(bid); bs.texture = DB.t("world/notice_board_flier" if left > 0 else "world/notice_board")
			var d3: float = world.player.position.distance_to(bs.position)
			if d3 >= 20.0 or d3 >= bd: continue                              # a joiner posts fliers too: the boards and the fliers are the shop's
			bd = d3
			if left >= int(DB.TRAFFIC.flier_days): best = {"pos": bs.position, "r": 20.0, "text": "Your flier is up (%d days left)" % left, "cb": func(): G.toast.emit("Your flier will stay up for %d more days." % left, "house")}
			elif G.fliers() > 0: best = {"pos": bs.position, "r": 20.0, "text": "Post a flier (you have %d)" % G.fliers(), "cb": func():
				if G.post_flier(bid): Sfx.play("paper", 0.5); G.toast.emit("Your flier will be up for %d days (%d of %d boards)." % [int(DB.TRAFFIC.flier_days), G.boards_up(), DB.BOARDS.size()], "house")}
			else: best = {"pos": bs.position, "r": 20.0, "text": "Notice board", "cb": func(): G.toast.emit("You have no fliers. Print some in the shop menu (H).", "house")}
	if not best.is_empty(): return best
	if Net.client():                                                  # playing together: the staff and the people in the street are in the host's game, and answer whoever speaks to them
		for s in Net.mirror.values():
			if not is_instance_valid(s) or not s.has_meta("talk"): continue
			var who: Array = s.get_meta("talk"); var md: float = world.player.position.distance_to(s.position)
			var ph := _promotable(String(who[2])) if String(who[0]) == "f" else {}
			if md < 15.0 and md < bd and not ph.is_empty(): bd = md; best = _promote_word(ph, s.position)
			elif md < 15.0 and md < bd: bd = md; best = {"pos": s.position, "r": 15.0, "text": "Talk to %s" % String(who[2]), "cb": func(): Net.talk_.rpc_id(1, String(who[0]), int(who[1])); Sfx.play("ui_click")}
		return best
	if world.zone.is_empty():
		for i in walkers.size():
			var wd: float = world.player.position.distance_to(walkers[i].n.position)
			if walkers[i].n.visible and not walkers[i].child and wd < 15.0 and wd < bd: bd = wd; best = {"pos": walkers[i].n.position, "r": 15.0, "text": "Talk to %s" % String(walkers[i].name), "cb": _gossip.bind(i)}
	for i in folk.size():
		var fd: float = world.player.position.distance_to(folk[i].n.position)
		if folk[i].n.visible and fd < 15.0 and fd < bd and Crew.fresh(folk[i].h): bd = fd; best = _promote_word(folk[i].h, folk[i].n.position)
		elif folk[i].n.visible and fd < 15.0 and fd < bd: bd = fd; best = {"pos": folk[i].n.position, "r": 15.0, "text": "Talk to %s" % String(folk[i].h.name), "cb": _talk.bind(i)}
	return best

var mentor: Sprite2D
func _place_mentor() -> void:
	## Wren worked your grandmother's press. She stands by the Town Hall and answers questions.
	if mentor == null:
		mentor = Sprite2D.new(); mentor.texture = DB.t("actors/wren"); mentor.hframes = 17; mentor.vframes = Looks.ROWS; mentor.offset = Vector2(0, -17); mentor.frame = 17; world.ents.add_child(mentor)
	mentor.position = world.shop_door() + Vector2(3.2 * T, -4.0)
	things = things.filter(func(th): return not th.has("mentor"))
	things.append({"pos": mentor.position, "r": 20.0, "text": "Talk to Wren", "cb": func(): world.hud.open(MentorWindow.new(world.hud)), "mentor": true})

func _promotable(nm: String) -> Dictionary:
	for h in G.state.crew: if String(h.name) == nm and Crew.fresh(h): return h
	return {}
func _promote_word(h: Dictionary, at: Vector2) -> Dictionary:
	## 1.19.0: somebody on the staff who is ready for a promotion you have not looked at yet: a word with them opens it.
	return {"pos": at, "r": 15.0, "text": "Promote %s" % String(h.name), "cb": func(): Sfx.play("ui_open", 0.6); world.hud.open(StaffWindow.new(world.hud, h))}
func _up_mark(f: Dictionary) -> void:
	## Two gold chevrons over their head until then. A mark over somebody is shown to friends as well (Net._send_folk).
	var m = f.n.get_node_or_null("up")
	if Crew.fresh(f.h) == (m != null): return
	if m != null: f.n.remove_child(m); m.queue_free(); return
	m = Sprite2D.new(); m.name = "up"; m.texture = DB.icon("promote"); m.scale = Vector2(0.5, 0.5); m.position = Vector2(0, -40); m.set_meta("mark", "promote"); m.z_index = 2; f.n.add_child(m)
func _talk(i: int) -> void: G.toast.emit(talk_line(i, world.player.position), "house"); Sfx.play("ui_click")

func talk_line(i: int, from: Vector2) -> String:
	## A word with one of the staff: they stop what they are doing, turn to whoever spoke, and answer.
	var f: Dictionary = folk[i]; f.wait = 2.5; f.goal = f.n.position; f.n.flip_h = from.x < f.n.position.x
	var said: String = DB.FOLK_LINES[(i * 7 + int(G.state.day) + int(f.get("said", 0))) % DB.FOLK_LINES.size()]; f.said = int(f.get("said", 0)) + 1
	if int(f.h.get("glad", -9)) >= int(G.state.day) - 1 and int(f.said) % 2 == 1: said = "Thank you for the promotion. I won't let you down."      # 1.19.0
	elif Crew.ready(f.h) and int(f.said) % 2 == 1: said = "I've learned a lot here. I think I'm ready for more."
	elif int(f.said) % 3 == 0: said = {"thriving": "I've never seen the shop this busy.", "content": "Can't complain. Well, I can, but I won't.", "uneasy": "People are unhappy here. It slows us all down.", "miserable": "We're unhappy. Nobody's at full speed."}[G.mood_text()]
	return "%s: %s" % [String(f.h.name), said]

func interact() -> void:
	var th := nearest()
	if not th.is_empty(): th.cb.call()
func station_here() -> Dictionary:
	## The station you are standing at, if it is one that can be worked by hand: {} otherwise.
	var th := nearest()
	if th.is_empty() or not th.has("uid"): return {}
	for b in G.state.buildings:
		if int(b.uid) == int(th.uid): return b if not Jobs.for_station(b).is_empty() else {}
	return {}
func machine_by() -> Dictionary:
	## 2.1.4: the nearest machine you could pick up from here, even when something else (the lift, a ladder) is nearer.
	var best := {}; var bd := 1e9
	for th in things:
		if not th.has("also"): continue
		var d: float = world.player.position.distance_to(th.pos); if d < float(th.r) and d < bd: bd = d; best = th
	return best
func work_here() -> void:
	## Steps straight up to the bench of the station you are standing at, without opening its menu. 2.1.4: under the shop the same key picks up the machine beside you, and sets down the one you carry. 2.2.2: at the sign by the door it keeps the shop closed for the day.
	var at := nearest()
	if at.has("also_says"): at.also.call(); return
	if world.dig != null and world.dig.on():
		if world.dig.rails != null and world.dig.rails.ride != null: return
		var th := machine_by()
		if not th.is_empty(): th.also.call()
		else: world.dig.mach.set_down()
		return
	var b := station_here()
	if not b.is_empty(): Jobs.open(world.hud, b, Jobs.for_station(b))

func bell() -> void:
	## The bell over the door: for whoever is in the shop, whichever of you that is.
	if world.in_shop(): Sfx.play("bell", 0.5)
	elif world.dig != null and world.dig.on(): Sfx.src = Vector2.INF; Sfx.play("bell", 0.26)      # heard through the floor
	else: Net.show("sfx", till(), ["bell", 0.5, 0.06])
func checkout() -> void:
	## 1.29.0: somebody is ready to pay. Only while nobody is on the counter to see to them, and for whoever is in the shop, as the bell.
	if G.clerk(): return
	if world.in_shop(): Sfx.play("checkout", 0.7, 0.0)
	elif world.dig != null and world.dig.on(): Sfx.src = Vector2.INF; Sfx.play("checkout", 0.42, 0.0)      # heard through the floor
	else: Net.show("sfx", till(), ["checkout", 0.7, 0.0])
func _physics_process(dt: float) -> void:
	if world.player == null or get_tree().paused: return
	sim_t += dt; _animate(dt)
	if not Net.client(): Net.air_on(Net.SHOP)                          # 1.9.0: the shop's trade is seen and heard by whoever is in the shop, and its news by everyone
	if sim_t >= 0.25:
		if not Net.client():                                            # the shop's trade is the host's to run
			G.closing = not customers.is_empty() and not G.shop_hours() and G.hour() >= DB.SHOP_CLOSE      # (whoever is still in the shop at 8 is seen out by the clerk)
			if G.run_hours() or G.closing: G.sim_buildings(sim_t, 0)      # the staff work from noon to 8; a machine that needs nobody runs from 6
			G.flag("")
		sim_t = 0.0; _watch(); _lots_tick(); _mail_mark(); _load_marks()
		if guide == null or not is_instance_valid(guide): guide = Guide.new(world); world.ents.add_child(guide)
		guide.look()
	_crates_tick(dt)
	G.at_shop = shop_live()                                          # someone is in the shop: this tamer, or anyone playing with them
	if not Net.client() and G.at_shop: _folk_tick(dt)                # playing together the staff are in the host's game, and shown to the others
	_walker_tick(dt); _customer_tick(dt); _looks_tick(dt)
	if not Net.client(): Net.air_off()
	if placing != "":
		_ghost_tick()
		if is_paving() and not (world.hud != null and world.hud.decor != null and world.hud.decor.over_ui()):      # 0.93.0: not through the Decorate screen's tray
			if Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT) and can_place(placing, _place_tile()) == "": place_at(placing, _place_tile())
			elif Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT): _erase_at(_place_tile())

# ------------------------------------------------------------------ placement
func start_placing(type: String, rot := 0) -> void:
	placing = type; place_rot = posmod(rot, 4); ghost.visible = true; _ghost_art()
func _ghost_art() -> void:
	var gl := int(moving.get("lvl", 1)) if not moving.is_empty() else 1                         # a station being carried keeps the look of its model
	var d: Dictionary = DB.fix(placing, place_rot, gl); ghost.texture = DB.fixture_tex(placing, place_rot, gl); ghost.offset = Vector2(-int(d.w) / 2, -int(d.h) + 2 - int(d.get("pad", 0)))
func can_turn(type: String) -> bool: return DB.fatlas.has(type + "_1")
func turns_of(type: String) -> int: return 2 if Decor.spot(type) == "rug" else 4      # 0.90.0: a rug lies one way or the other
func turn_placing(step := 1) -> void:
	## While you are holding a fixture: turn it a quarter turn.
	if placing == "" or not can_turn(placing): return
	place_rot = posmod(place_rot + step, turns_of(placing)); _ghost_art(); Sfx.play("ui_click", 1.2); queue_redraw()

func start_move(b: Dictionary) -> void:
	_solid_b(b, false)
	moving = b; start_placing(b.type, int(b.get("rot", 0))); nodes[int(b.uid)].modulate.a = 0.35

func stop_placing() -> void:
	if not moving.is_empty():
		nodes[int(moving.uid)].modulate = out_tint if nodes[int(moving.uid)].has_meta("out") else Color.WHITE      # 0.93.0: a piece outside keeps the street's light
		_solid_b(moving, true)
		moving = {}
	placing = ""; place_rot = 0; ghost.visible = false; queue_redraw()
	if world.hud: world.hud.hint.text = ""

func _place_tile() -> Vector2i:
	var d: Dictionary = DB.fix(placing, place_rot); var m := get_global_mouse_position()
	var t := Vector2i(int(floor(m.x / T - int(d.tw) / 2.0 + 0.5)), int(floor(m.y / T - int(d.th) + 0.5)))
	var sp := Decor.spot(placing) if Decor.is_decor(placing) else ""
	if sp == "wall":                                                   # 0.90.0: a wall piece snaps to the nearest back wall (0.93.0: or to the freestanding wall under the mouse)
		var p := part_at(m)
		if not p.is_empty():
			var f: Array = Decor.FACES[String(p.type)]; place_hang = int(p.uid); t.x = clampi(t.x, int(p.tx), int(p.tx) + int(f[0]) - int(d.tw)); t.y = int(p.ty) + 1
			place_row = 1 if int(f[1]) > 1 and m.y < t.y * T - ROW_SPLIT else 0
		else:
			place_hang = 0; t.y = wall_row(Vector2i(t.x, int(floor(m.y / T))))
			place_row = 1 if m.y < t.y * T - ROW_SPLIT else 0
		if Decor.is_tall(placing): place_row = 0
	elif sp == "window":                                               # 0.93.0: a window piece goes in the pane nearest the mouse
		place_pane = pane_at(m.x); var ps := panes()
		if place_pane >= 0: t = Vector2i(int(floor((float(ps[place_pane][0]) + float(ps[place_pane][1])) / 2.0 / T)), world.shop_rect().end.y)
	return t
func wall_rooms() -> Array:
	## The rooms whose back wall takes wall pieces: the shop floor, the back room, the loft and the room upstairs.
	var out := [world.shop_rect(), world.back_rect()]
	if world.has_loft(): out.append(world.loft_rect())
	out.append(world.up_rect()); return out
func wall_row(t: Vector2i) -> int:
	## The top row of the room whose back wall is nearest above this tile (a wall piece hangs over that row), or the tile's own row if none is near.
	var best := t.y; var bd := 999
	for r in wall_rooms():
		if t.x < r.position.x or t.x >= r.end.x: continue
		var dy: int = t.y - r.position.y
		if dy >= -World.WALL_ROWS - 1 and dy < r.size.y and absi(dy) < bd: bd = absi(dy); best = r.position.y
	return best

var skip_uid := 0              # 0.90.0: a piece being turned, which must not count as in its own way
func _solid_b(b: Dictionary, on: bool) -> void:
	## Mark a fixture's tiles as taken, or free them. Rugs and wall pieces take no floor.
	if Decor.blocks(String(b.type)) or Decor.spot(String(b.type)) == "street": _solid(rect_of(b), on)      # 0.93.0: a freestanding wall, and a piece on the pavement, take their tiles too
func wall_rows(type: String, row: int) -> Array: return [0, 1] if Decor.is_tall(type) else [clampi(row, 0, 1)]
func _wall_why(type: String, t: Vector2i, info := {}) -> String:
	## 0.90.0: why a wall piece cannot hang here, or "". 0.93.0: a wall has two rows; a tall piece takes both. info: its row and what it
	## hangs on (place_info() when it is being placed).
	if info.is_empty(): info = place_info()
	var d: Dictionary = DB.fix(type, 0); var rows := wall_rows(type, int(info.get("row", 0))); var hang := int(info.get("hang", 0))
	if hang != 0:                                                    # on a freestanding wall: within its face, in a row it has
		var p := by_uid(hang)
		if p.is_empty() or not Decor.FACES.has(String(p.type)): return "Hang it on a wall"
		var f: Array = Decor.FACES[String(p.type)]
		if t.x < int(p.tx) or t.x + int(d.tw) > int(p.tx) + int(f[0]) or t.y != int(p.ty) + 1: return "It is too wide for that wall"
		if int(rows.max()) >= int(f[1]): return "It is too tall for a half wall" if Decor.is_tall(type) else "A half wall only has one row"
	else:
		var room: Rect2i = Rect2i()
		for r in wall_rooms():
			if r.position.y == t.y and t.x >= r.position.x and t.x + int(d.tw) <= r.end.x: room = r
		if room.size == Vector2i.ZERO: return "Wall pieces hang on a room's back wall, or on a freestanding wall"
		var gaps := []                                                   # the openings in that wall, with a tile spare on each side for their signs
		if room == world.shop_rect(): gaps = [world.staff_door().x, world.bed_stair().x, world.stock_hatch().x, world.cellar_stair().x]
		elif room == world.back_rect():
			gaps = [world.card_bin().x]
			if world.has_loft(): gaps.append(world.loft_door().x)
		elif room == world.up_rect():
			for i in World.BEDROOMS: gaps.append(world.up_door(i).x)
			gaps.append(world.up_door(World.MIRROR_DOOR).x + 3)              # and the mirror
		for gx in gaps:
			if t.x <= int(gx) + 2 and t.x + int(d.tw) - 1 >= int(gx) - 1: return "Keep the doorways clear"
		if room == world.back_rect():                                    # 0.98.0: and the Finished Cards sign over the bin, however wide it is
			var bsr: Rect2 = ShopRoom.bin_sign(world)[0]
			if float(t.x * T) < bsr.end.x and float((t.x + int(d.tw)) * T) > bsr.position.x: return "Keep the Finished Cards bin clear"
	for b in G.state.buildings:
		if int(b.get("uid", 0)) == skip_uid or (not moving.is_empty() and is_same(b, moving)) or Decor.spot(String(b.type)) != "wall" or int(b.ty) != t.y or int(b.get("hang", 0)) != hang: continue
		var bw := int(DB.fix(String(b.type), 0).tw)
		if t.x < int(b.tx) + bw and int(b.tx) < t.x + int(d.tw):
			for rw in wall_rows(String(b.type), int(b.get("row", 0))):
				if rw in rows: return "Something is already hanging there"
	return ""
func _over_why(type: String, t: Vector2i, rot: int) -> String:
	## 0.93.0: why a ceiling piece cannot hang here, or "". It leaves the floor free, but two cannot hang in one place, and it must be far
	## enough from the back wall to be seen hanging over the floor.
	var d: Dictionary = DB.fix(type, rot); var r := Rect2i(t.x, t.y, int(d.tw), int(d.th)); var room: Rect2i = world.room_at(t)
	if not room.encloses(r): return "It does not fit there"
	for y in range(r.position.y, r.end.y):
		for x in range(r.position.x, r.end.x):
			if world.shop_side(Vector2i(x, y)) not in ["front", "back"]: return "It can't go over the floor"
	if r.position.y < room.position.y + 4: return "Hang it farther from the back wall"
	for b in G.state.buildings:
		if int(b.get("uid", 0)) == skip_uid or (not moving.is_empty() and is_same(b, moving)) or Decor.spot(String(b.type)) != "over": continue
		if rect_of(b).intersects(r): return "Something is already hanging there"
	return ""
func _street_why(type: String, t: Vector2i, rot: int) -> String:
	## 0.93.0: why an outside piece cannot stand here, or "": on the pavement along the front wall, clear of the door and of the window boxes.
	var d: Dictionary = DB.fix(type, rot); var r := Rect2i(t.x, t.y, int(d.tw), int(d.th))
	if not street_rect().encloses(r): return "Outdoor pieces go on the sidewalk in front of the shop"
	var dc := door_cols()
	if r.position.x < dc.y and r.end.x > dc.x: return "Keep the way to the door clear"
	for y in range(r.position.y, r.end.y):
		for x in range(r.position.x, r.end.x):
			world._need(x, y)
			if world.solid[y * World.N + x] & 4 != 0: return "Something is in the way"
	if r.position.y == street_rect().position.y:                     # the front row: not in front of a window box
		var px0 := float(r.position.x * T); var px1 := float(r.end.x * T); var ps := panes()
		for b in G.state.buildings:
			if Decor.slot(String(b.type)) != "box" or Decor.spot(String(b.type)) != "window" or (not moving.is_empty() and is_same(b, moving)): continue
			var i := pane_of(b)
			if i >= 0 and i < ps.size() and px0 < float(ps[i][1]) - 4.0 and px1 > float(ps[i][0]) + 4.0: return "There is a window box there"
	return ""
func _window_why(type: String, info := {}) -> String:
	## 0.93.0: why a window piece cannot go in this pane, or "": one in the glass and one in the box under it, and a box only where nothing stands in front.
	if info.is_empty(): info = place_info()
	var i := int(info.get("pane", -1)); var ps := panes()
	if i < 0 or i >= ps.size(): return "Window pieces go in the shop window"
	var sl := Decor.slot(type)
	for b in G.state.buildings:
		if int(b.get("uid", 0)) == skip_uid or (not moving.is_empty() and is_same(b, moving)) or Decor.spot(String(b.type)) != "window": continue
		if pane_of(b) == i and Decor.slot(String(b.type)) == sl: return "There is already something in that window" if sl == "glass" else "That window already has a box"
	if sl == "box":
		var sr := street_rect(); var y := sr.position.y
		for x in range(int(floor(float(ps[i][0]) / T)), int(ceil(float(ps[i][1]) / T))):
			if x * T + T <= float(ps[i][0]) + 4.0 or x * T >= float(ps[i][1]) - 4.0: continue
			world._need(x, y)
			if world.solid[y * World.N + x] & 4 != 0: return "Something is in front of that window"
	return ""
func _rug_why(type: String, t: Vector2i, rot: int) -> String:
	## 0.90.0: why a rug cannot lie here, or "". It goes under furniture, but not on another rug.
	var d: Dictionary = DB.fix(type, rot); var r := Rect2i(t.x, t.y, int(d.tw), int(d.th)); var room: Rect2i = world.room_at(t)
	if not room.encloses(r): return "It does not fit there"
	for y in range(r.position.y, r.end.y):
		for x in range(r.position.x, r.end.x):
			if world.shop_side(Vector2i(x, y)) not in ["front", "back"]: return "It can't go on the floor"
	for b in G.state.buildings:
		if int(b.get("uid", 0)) == skip_uid or (not moving.is_empty() and is_same(b, moving)) or Decor.spot(String(b.type)) != "rug": continue
		if rect_of(b).intersects(r): return "There is already a rug there"
	return ""
func clear_why(room: Rect2i, side: String, x: int, y: int) -> String:
	## Why nothing may take up this tile of a room, or "": it is the way to a door, the stairs, the stock hatch or the Finished Cards bin. 1.25.1: on its own, so that
	## what is brought in from an older shop (BringIn) keeps the same rules as what you place.
	var front_r: Rect2i = world.shop_rect(); var door_x := front_r.position.x + front_r.size.x / 2; var sd: Vector2i = world.staff_door()
	if side == "front" and y >= room.end.y - 2 and x >= door_x - 2 and x <= door_x + 1: return "Keep the path to the front door clear"
	if side == "front" and y <= room.position.y + 1 and x >= sd.x - 1 and x <= sd.x + 2: return "Keep the staff door clear"
	if side == "front" and y <= room.position.y + 1 and x >= world.bed_stair().x - 1 and x <= world.cellar_stair().x + 2: return "Keep the stairs clear"
	if room == world.up_rect():
		var ust: Vector2i = world.up_stair()
		if x >= ust.x - 2 and y >= ust.y - 1: return "Keep the stairs clear"
		for i in World.BEDROOMS:
			if y <= room.position.y + 1 and x >= world.up_door(i).x - 1 and x <= world.up_door(i).x + 2: return "Keep the bedroom doors clear"
		if y <= room.position.y + 1 and x >= world.up_door(World.MIRROR_DOOR).x + 2 and x <= world.up_door(World.MIRROR_DOOR).x + 4: return "Keep the mirror clear"      # 0.92.11
	if side == "front" and y <= room.position.y + 1 and x >= world.stock_hatch().x - 1 and x <= world.stock_hatch().x + 2: return "Keep the stock hatch clear"
	if side == "back" and room == world.back_rect() and y >= room.end.y - 2 and x >= sd.x - 1 and x <= sd.x + 2: return "Keep the staff door clear"
	if side == "back" and room == world.back_rect() and y <= room.position.y + 1 and x >= world.card_bin().x - 1 and x <= world.card_bin().x + 2: return "Keep the Finished Cards bin clear"
	if world.has_loft():
		var ld: Vector2i = world.loft_door()
		if x >= ld.x - 1 and x <= ld.x + 2 and ((room == world.back_rect() and y <= room.position.y + 1) or (room == world.loft_rect() and y >= room.end.y - 2)): return "Keep the loft stairs clear"
	return ""
func can_place(type: String, t: Vector2i, rot := -1, free := false, info := {}) -> String:
	if rot < 0: rot = place_rot
	var paid := moving.is_empty() and not free and G.stored(type) <= 0 and not G.can_pay(DB.BUILDINGS[type].cost)      # 0.93.0: a piece from storage costs nothing
	if Decor.is_decor(type) and (Decor.spot(type) not in ["floor", "part"] or (can_go_out(type) and street_rect().has_point(t))):      # 0.90.0: wall pieces and rugs have rules of their own (0.93.0: and ceiling, window and outside pieces)
		if not world.in_shop(): return "Decorations go inside your shop"
		var why_d := ""
		match Decor.spot(type):
			"wall": why_d = _wall_why(type, t, info)
			"rug": why_d = _rug_why(type, t, rot)
			"over": why_d = _over_why(type, t, rot)
			"window": why_d = _window_why(type, info)
			_: why_d = _street_why(type, t, rot)
		if why_d != "": return why_d
		if paid: return "Not enough materials"
		return ""
	var d: Dictionary = DB.fix(type, rot); var want := DB.side_of(type)
	if not world.in_shop(): return "Fixtures go inside your shop"
	if DB.BUILDINGS[type].kind == "road" and world.ground_at(t) == (world.gi.rug if type == "road" else world.gi.tile): return "You have already placed this"
	var side: String = world.shop_side(t)
	if side == "" or side == "door": return "It can't go on the floor"
	if side == "bed": return "Bedrooms have to stay clear"
	if want != "any" and want != side: return "This goes in the front room" if want == "front" else "This goes in the back room"
	var room: Rect2i = world.room_at(t)
	for y in range(t.y, t.y + int(d.th)):
		for x in range(t.x, t.x + int(d.tw)):
			if not room.has_point(Vector2i(x, y)): return "It does not fit there"
			if DB.BUILDINGS[type].kind != "road":
				var shut := clear_why(room, side, x, y)
				if shut != "": return shut
			var s: int = world.solid[y * World.N + x]
			if s & 4 != 0: return "Something is in the way"
	if DB.BUILDINGS[type].kind not in ["decor", "road"]:
		for c in front_cells(Rect2i(t.x, t.y, int(d.tw), int(d.th)), rot):
			if not room.has_point(c):
				if rot != 0: return "It would face a wall. Press R to turn it"
			elif world.solid[c.y * World.N + c.x] & 4 != 0: return "Leave room to stand in front of it"
	var pr: Vector2i = world.tile_of(world.player.position)
	if Rect2i(t.x, t.y, int(d.tw), int(d.th)).has_point(pr): return "You are standing in the way"
	if paid: return "Not enough materials"
	return ""

func ghost_pose(type: String, t: Vector2i, rot: int, info: Dictionary) -> void:
	## Where the ghost stands: a fixture on its tiles, a wall piece on its wall in its row, a window piece in its pane.
	var d: Dictionary = DB.fix(type, rot); var gl := int(moving.get("lvl", 1)) if not moving.is_empty() else 1
	ghost.texture = DB.fixture_tex(type, rot, gl); ghost.centered = false; ghost.z_index = 0
	ghost.offset = Vector2(-int(d.w) / 2, -int(d.h) + 2 - int(d.get("pad", 0)))
	ghost.position = Vector2((t.x + int(d.tw) / 2.0) * T, (t.y + int(d.th)) * T)
	if Decor.is_decor(type) and Decor.spot(type) == "wall": ghost.position.y = t.y * T + 1; ghost.offset.y += T - 1 - (Decor.ROW_LIFT if int(info.get("row", 0)) == 1 and not Decor.is_tall(type) else 0)
	elif Decor.is_decor(type) and Decor.spot(type) == "window":
		var b := {"type": type, "pane": int(info.get("pane", -1))}; _window_pose(b, ghost)
		if Decor.slot(type) == "glass": ghost.z_index = -7

func _ghost_tick() -> void:
	var t := _place_tile()
	ghost_pose(placing, t, place_rot, place_info())
	var why := can_place(placing, t)
	ghost.modulate = Color(0.7, 1.0, 0.7, 0.8) if why == "" else Color(1.0, 0.45, 0.4, 0.8)
	world.hud.set_place_hint(why)
	queue_redraw()

func place_box(type: String, t: Vector2i, rot: int, info: Dictionary) -> Rect2:
	## 0.93.0: the outline that shows where a piece would go: its tiles, or its stretch of wall and its row, or its pane.
	var d: Dictionary = DB.fix(type, rot); var sp := Decor.spot(type) if Decor.is_decor(type) else ""
	if sp == "wall":
		var rows := wall_rows(type, int(info.get("row", 0))); var top := t.y * T - 3 - ROW_SPLIT + 3 - (Decor.ROW_LIFT if rows.max() == 1 else 0) - 3
		var bot := t.y * T - 3 - (Decor.ROW_LIFT if rows.min() == 1 else 0)
		return Rect2(t.x * T, top, int(d.tw) * T, bot - top)
	if sp == "window":
		var ps := panes(); var i := int(info.get("pane", -1)); var y1 := float(world.shop_rect().end.y * T)
		if i < 0 or i >= ps.size(): return Rect2()
		return Rect2(float(ps[i][0]), y1 + ShopFront.SILL - 7.0, float(ps[i][1]) - float(ps[i][0]), 16.0) if Decor.slot(type) == "box" else Rect2(float(ps[i][0]), y1 + 1.0, float(ps[i][1]) - float(ps[i][0]), 12.0)
	return Rect2(t.x * T, t.y * T, int(d.tw) * T, int(d.th) * T)

func _draw() -> void:
	if placing == "": return
	var t := _place_tile(); var d: Dictionary = DB.fix(placing, place_rot); var info := place_info()
	var ok := can_place(placing, t) == ""; var sp := Decor.spot(placing) if Decor.is_decor(placing) else ""
	var box := place_box(placing, t, place_rot, info)
	# 0.93.0: first, every place a piece of this kind may go: the walls and their two rows, the freestanding walls, the panes, the pavement, the rooms
	var hint := Color(0.6, 1.0, 0.6, 0.35)
	if sp == "wall":
		for rr in wall_rooms():
			var y0 := float(rr.position.y * T)
			draw_rect(Rect2(rr.position.x * T, y0 - 3 - ROW_SPLIT - Decor.ROW_LIFT, rr.size.x * T, ROW_SPLIT + Decor.ROW_LIFT), hint, false, 1.0)
			draw_line(Vector2(rr.position.x * T, y0 - 3 - ROW_SPLIT + 3), Vector2(rr.end.x * T, y0 - 3 - ROW_SPLIT + 3), Color(0.6, 1.0, 0.6, 0.18), 1.0)
		for p in G.state.buildings:
			if Decor.FACES.has(String(p.type)): draw_rect(face_of(p), hint, false, 1.0)
	elif sp == "window":
		for i in panes().size():
			for sl in ["glass", "box"]:
				if Decor.slot(placing) == sl: draw_rect(place_box(placing, t, 0, {"pane": i}), hint, false, 1.0)
	elif sp == "street" or (can_go_out(placing) and street_rect().has_point(t)):
		var sr := street_rect(); var dc := door_cols()
		draw_rect(Rect2(sr.position.x * T, sr.position.y * T, (dc.x - sr.position.x) * T, sr.size.y * T), hint, false, 1.0)
		draw_rect(Rect2(dc.y * T, sr.position.y * T, (sr.end.x - dc.y) * T, sr.size.y * T), hint, false, 1.0)
	else:
		var want := DB.side_of(placing)                    # outline the room, or rooms, this piece may stand in
		var rooms := [[world.shop_rect(), "front"], [world.back_rect(), "back"]]
		if world.has_loft(): rooms.append([world.loft_rect(), "back"])
		rooms.append([world.up_rect(), "back"])
		for rr in rooms:
			if want == "any" or want == rr[1]: draw_rect(Rect2(Vector2(rr[0].position) * T, Vector2(rr[0].size) * T), Color(0.6, 1.0, 0.6, 0.45), false, 1.0)
	draw_rect(box, Color(0.5, 1.0, 0.5, 0.25) if ok else Color(1.0, 0.3, 0.3, 0.25))
	draw_rect(box, Color(0.8, 1.0, 0.8, 0.9) if ok else Color(1.0, 0.5, 0.5, 0.9), false, 1.0)
	if sp == "over":                                                   # a ceiling piece: a line up from its tiles to where it hangs
		var c := box.get_center(); draw_line(Vector2(c.x, box.position.y), Vector2(c.x, box.position.y - 40), Color(0.8, 1.0, 0.8, 0.5) if ok else Color(1.0, 0.5, 0.5, 0.5), 1.0)
	if ok and Decor.is_decor(placing) and moving.is_empty():               # 0.90.0: what it would add to the shop's appeal, here
		var gain := G.appeal_if(placing, t.x, t.y, place_rot) - G.appeal(); var f: Font = DB.fonts["Jersey10-Regular"]
		var txt := "+%d appeal" % int(round(gain)) if gain >= 0.5 else "+%.1f appeal" % gain
		var tw := f.get_string_size(txt, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x; var at := Vector2(box.get_center().x - tw / 2.0, box.position.y - 4 if sp not in ["wall", "window"] else box.end.y + 12)      # 0.93.0: under a wall or window piece, clear of the hint over the screen
		draw_string_outline(f, at, txt, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, 4, Color("1a1420")); draw_string(f, at, txt, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, Color("ffe08a") if gain >= 1.0 else Color("d8d0c0"))
	if DB.BUILDINGS[placing].kind not in ["decor", "road"]:                    # an arrow on the side it faces: where staff and customers will stand
		var fr := Rect2(t.x * T, t.y * T, int(d.tw) * T, int(d.th) * T); var dir := Vector2(DB.FACE[place_rot]); var c := fr.get_center() + dir * (fr.size * 0.5 + Vector2(4, 4))
		var side := Vector2(-dir.y, dir.x); var col := Color(1.0, 0.95, 0.6, 0.95)
		draw_colored_polygon(PackedVector2Array([c + dir * 6.0, c + side * 5.0, c - side * 5.0]), col)

func try_place() -> void:
	if not moving.is_empty(): move_to(_place_tile()); return
	if is_paving(): return
	if place_at(placing, _place_tile()):
		if (not G.can_pay(DB.BUILDINGS[placing].cost) and G.stored(placing) <= 0) or DB.BUILDINGS[placing].kind not in ["decor", "road", "home"]: stop_placing()

func _set_spot(b: Dictionary, t: Vector2i, info: Dictionary) -> void:
	## 0.93.0: write where a piece goes into it: its tiles, and for a wall piece its row and what it hangs on, for a window piece its pane.
	b.tx = t.x; b.ty = t.y
	for k in ["row", "hang", "pane"]: b.erase(k)
	if not Decor.is_decor(String(b.type)): return
	match Decor.spot(String(b.type)):
		"wall":
			if int(info.get("row", 0)) == 1 and not Decor.is_tall(String(b.type)): b["row"] = 1
			if int(info.get("hang", 0)) != 0: b["hang"] = int(info.hang)
		"window": b["pane"] = int(info.get("pane", -1))

func move_to(t: Vector2i, info := {}) -> bool:
	if info.is_empty(): info = place_info()
	if moving.is_empty() or can_place(placing, t, -1, false, info) != "": Sfx.play("error"); return false
	var b := moving; var keep: Array = [b.get("flip", false), int(b.get("tint", 0))]; var old := Vector2i(int(b.tx), int(b.ty)); var was := pose(b)
	_remove_node(b); moving = {}; _set_spot(b, t, info); b.flip = keep[0] and place_rot == 0; b.tint = keep[1]; b.rot = place_rot
	if b.type == "town_hall": G.state.hall = [t.x, t.y]
	var r := rect_of(b)
	if Decor.blocks(String(b.type)): world.clear_props(r)
	if not _small(b.type): _pave(r)
	_add_node(b)
	if Decor.FACES.has(String(b.type)):                                 # 0.93.0: what hangs on a freestanding wall goes with it
		for h in hung_on(int(b.uid)):
			if nodes.has(int(h.uid)): _remove_node(h)
			h.tx = int(h.tx) + t.x - old.x; h.ty = int(h.ty) + t.y - old.y; _add_node(h)
	world.rebake(r.grow(2)); Sfx.play("place"); world.fx("dust", 4, nodes[int(b.uid)].position, 0, Color.WHITE, 12.0, 3.0)
	stop_placing(); G.changed.emit(); acted.emit({"do": "move", "uid": int(b.uid), "was": was}); return true

func place_at(type: String, t: Vector2i, info := {}) -> bool:
	if info.is_empty(): info = place_info()
	var why := can_place(type, t, -1, false, info)
	if why != "": Sfx.play("error"); return false
	var d: Dictionary = DB.fix(type, place_rot)
	var from_store := G.stored(type) > 0
	if from_store: G.unstore(type)                                     # 0.93.0: a piece you put away comes out of storage first
	else: G.pay(DB.BUILDINGS[type].cost)
	if DB.BUILDINGS[type].kind == "road":
		set_road(t, 1 if type == "road" else 2); Sfx.play("step", 0.8); G.changed.emit(); return true
	var b := {"uid": G.uid(), "type": type, "tx": t.x, "ty": t.y, "lvl": G.first_model(type), "prog": 0.0, "on": true, "rot": place_rot}
	_set_spot(b, t, info)
	G.state.buildings.append(b)
	var r := Rect2i(t.x, t.y, int(d.tw), int(d.th))
	if Decor.blocks(type) and not outside(b): world.clear_props(r)
	if not _small(type): _pave(r); G.state.roads = G.state.roads.filter(func(q): return int(q[2]) >= 0 or not r.grow(2).has_point(Vector2i(int(q[0]), int(q[1]))))
	_add_node(b); world.rebake(r.grow(2))
	if Decor.is_decor(type): Sfx.play("place", 1.3); FxSheet.play(world.fx_root, "gleam", nodes[int(b.uid)].position + Vector2(0, -10), "magic_gold")      # 0.90.0
	elif _small(type): Sfx.play("chop_board", 0.6)
	else: Sfx.play("place"); world.fx("dust", 4, nodes[int(b.uid)].position, 0, Color.WHITE, 12.0, 3.0); world.shake = 2.0
	G.flag(""); G.changed.emit(); acted.emit({"do": "place", "uid": int(b.uid), "store": from_store, "cost": {} if from_store else (DB.BUILDINGS[type].cost as Dictionary).duplicate()})
	if (G.needs_hand(b) or G.on_line(b)) and G.fill_posts() > 0:      # anyone with nothing to do takes the new station (0.88.0: or joins Card Production)
		var hh = G.hand_at(str(int(b.uid)))
		if hh != null: G.toast.emit("%s is now working at the %s." % [String(hh.name), String(DB.BUILDINGS[type].name)], "house")
	return true

func demolish(b: Dictionary) -> void:
	## Take a fixture down: half of what it cost comes back. 0.93.0: a decoration is put away in storage instead, to be placed again for
	## nothing (and so is everything hung on a freestanding wall that is taken down).
	if Decor.is_decor(String(b.type)): store(b); return
	var cost: Dictionary = DB.BUILDINGS[b.type].cost; var back := {}
	for k in cost: G.add(k, int(cost[k]) / 2); back[k] = int(cost[k]) / 2
	if Loads.loads(b): Loads.put_back(b)                               # 1.15.0: what was loaded in it goes back in the stock
	_remove_node(b)
	G.state.buildings.erase(b); G.cases_tidy(); G.changed.emit(); Sfx.play("place", 0.6); acted.emit({"do": "remove", "b": b.duplicate(true), "refund": back})
func store(b: Dictionary, quiet := false) -> void:
	if not quiet: acted.emit({"do": "store", "bs": [b.duplicate(true)] + hung_on(int(b.get("uid", 0))).map(func(h): return h.duplicate(true))})
	for h in hung_on(int(b.get("uid", 0))): store(h, true)
	if nodes.has(int(b.uid)): _remove_node(b)
	G.state.buildings.erase(b); G.unstore(String(b.type), -1)
	if not quiet: G.changed.emit(); Sfx.play("place", 0.6); FxSheet.play(world.floor_fx, "dust", Vector2((int(b.tx) + 0.5) * T, (int(b.ty) + 1) * T), "sand")

func _remove_node(b: Dictionary) -> void:
	_solid_b(b, false)
	var n: Sprite2D = nodes[int(b.uid)]
	if n.has_meta("light"): n.get_meta("light").queue_free()
	if n.has_meta("shadow") and is_instance_valid(n.get_meta("shadow")): n.get_meta("shadow").queue_free()
	n.queue_free(); nodes.erase(int(b.uid))
	if Decor.spot(String(b.type)) == "wall" and room != null: room.queue_redraw(); room.wall_rev += 1      # 0.90.0: the wall's own dressing comes back
	things = things.filter(func(th): return int(th.get("uid", 0)) != int(b.uid))

static var _hue_shader: Shader
static func hue_mat(shift: float) -> ShaderMaterial:
	## 0.93.0: turns the coloured parts of a picture round the colour wheel and leaves its whites and greys alone (the awning's stripes).
	if _hue_shader == null:
		_hue_shader = Shader.new(); _hue_shader.code = """shader_type canvas_item;
uniform float shift = 0.0;
vec3 rgb2hsv(vec3 c) { vec4 K = vec4(0.0, -1.0 / 3.0, 2.0 / 3.0, -1.0); vec4 p = mix(vec4(c.bg, K.wz), vec4(c.gb, K.xy), step(c.b, c.g)); vec4 q = mix(vec4(p.xyw, c.r), vec4(c.r, p.yzx), step(p.x, c.r)); float d = q.x - min(q.w, q.y); return vec3(abs(q.z + (q.w - q.y) / (6.0 * d + 1e-10)), d / (q.x + 1e-10), q.x); }
vec3 hsv2rgb(vec3 c) { vec3 p = abs(fract(c.xxx + vec3(1.0, 2.0 / 3.0, 1.0 / 3.0)) * 6.0 - 3.0); return c.z * mix(vec3(1.0), clamp(p - 1.0, 0.0, 1.0), c.y); }
void fragment() { vec4 t = texture(TEXTURE, UV); vec3 h = rgb2hsv(t.rgb); if (h.y > 0.3) { h.x = fract(h.x + shift); t.rgb = hsv2rgb(h); } COLOR = t * COLOR; }"""
	var m := ShaderMaterial.new(); m.shader = _hue_shader; m.set_shader_parameter("shift", shift); return m

func net_look() -> void:
	## 0.93.0: playing together, someone changed a room's finish or the shop's paint: draw them again.
	if room != null: room.wall_rev += 1; room.queue_redraw()
	if front != null: front.rebuild()
	if facade != null: refresh_facade()

func settle() -> void:
	## 1.25.1: the shop has grown. What hangs on the back room's wall, what stands in the loft and what stands out front all move with their walls, in the picture as
	## well (the shelves and clocks stayed hanging in the middle of the bigger room, and the rest was only drawn in its place when the save was next opened).
	keep_street(); BringIn.all(world)
	for b in G.state.buildings:
		if Decor.spot(String(b.type)) == "window" and nodes.has(int(b.uid)): _remove_node(b); _add_node(b)
	net_sync(true)

func net_sync(quiet := false) -> void:
	## Playing together: another player built, moved, turned or removed something. Make what stands here match the shop as it now is.
	if facade != null and front_now != front_id(): _front()                # or made the shop itself bigger
	var want := {}
	for b in G.state.buildings: want[int(b.uid)] = b
	for uid in nodes.keys():
		var n: Sprite2D = nodes[uid]; var was: Dictionary = n.get_meta("was", {}); var b = want.get(uid)
		if was.is_empty(): continue
		if b == null or String(b.type) != String(was.type) or int(b.tx) != int(was.tx) or int(b.ty) != int(was.ty) or posmod(int(b.get("rot", 0)), 4) != int(was.rot) \
				or int(b.get("row", 0)) != int(was.get("row", 0)) or int(b.get("hang", 0)) != int(was.get("hang", 0)) or int(b.get("pane", -1)) != int(was.get("pane", -1)): _remove_node(was)
	for uid in want:
		if not nodes.has(uid):
			_add_node(want[uid])
			if world.in_shop() and nodes.has(uid) and not quiet: Net.hushed += 1; world.fx("dust", 4, nodes[uid].position, 0, Color.WHITE, 12.0, 1.6); Sfx.src = nodes[uid].position; Sfx.play("place", 0.6); Sfx.src = Vector2.INF; Net.hushed -= 1      # 1.9.0: set down by a friend: with a thump and some dust, as it is for them
		else: restyle(want[uid])
	relook()

func restyle(b: Dictionary) -> void:
	var n: Sprite2D = nodes[int(b.uid)]; n.flip_h = b.get("flip", false) and posmod(int(b.get("rot", 0)), 4) == 0; n.self_modulate = DB.TINTS[int(b.get("tint", 0)) % DB.TINTS.size()][1]

func turn(b: Dictionary) -> bool:
	## Turn a fixture where it stands, a quarter turn at a time, to the next way it fits. A long fixture swings about its middle.
	if not can_turn(String(b.type)): return false
	var old := rect_of(b); var keep := posmod(int(b.get("rot", 0)), 4); var cen := Vector2(old.position) + Vector2(old.size) / 2.0; var was := pose(b)
	var blocks: bool = Decor.blocks(String(b.type)); skip_uid = int(b.uid)      # 0.90.0: a rug does not block the floor, and must not clear what stands on it
	if blocks: _solid(old, false)
	for k in [1, 2, 3]:
		var r = (keep + k) % turns_of(String(b.type)); var d := DB.fix(b.type, r)
		if r == keep: continue
		var t0 := Vector2i(int(floor(cen.x - int(d.tw) / 2.0 + 0.01)), int(floor(cen.y - int(d.th) / 2.0 + 0.01))); var t := t0; var found := false
		for off in [Vector2i.ZERO, Vector2i(0, 1), Vector2i(0, -1), Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 2), Vector2i(0, -2), Vector2i(2, 0), Vector2i(-2, 0), Vector2i(1, 1), Vector2i(-1, 1), Vector2i(1, -1), Vector2i(-1, -1)]:      # a long piece may need to shuffle a step to swing round
			var why := can_place(String(b.type), t0 + off, r, true)
			if why == "" or why == "You are standing in the way": t = t0 + off; found = true; break
			if int(d.tw) == int(d.th): break
		if not found: continue
		if blocks: _solid(old, true)
		skip_uid = 0; _remove_node(b); b.rot = r; b.tx = t.x; b.ty = t.y; b.flip = false
		if b.type == "town_hall": G.state.hall = [t.x, t.y]
		_add_node(b); var put_away: Array = hung_on(int(b.uid)).map(func(h): return h.duplicate(true))
		for h in hung_on(int(b.uid)): store(h, true)                      # 0.93.0: a freestanding wall turned round puts what hung on it away
		world.rebake(old.merge(rect_of(b)).grow(2)); Sfx.play("place", 1.0); G.changed.emit(); acted.emit({"do": "turn", "uid": int(b.uid), "was": was, "bs": put_away}); return true
	if blocks: _solid(old, true)
	skip_uid = 0; Sfx.play("error"); return false

# ------------------------------------------------------------------ 0.93.0: the Decorate screen's tools: paint, flip, finishes, the shop front, pick, undo
func pose(b: Dictionary) -> Dictionary:
	## Where a piece stands and how it faces, as much as is needed to put it back.
	var p := {"tx": int(b.tx), "ty": int(b.ty), "rot": int(b.get("rot", 0)), "flip": bool(b.get("flip", false))}
	for k in ["row", "hang", "pane"]:
		if b.has(k): p[k] = b[k]
	return p
func spot_info(b: Dictionary) -> Dictionary: return {"row": int(b.get("row", 0)), "hang": int(b.get("hang", 0)), "pane": int(b.get("pane", -1))}

func repaint(b: Dictionary, tint: int) -> void:
	var was := int(b.get("tint", 0)); if was == tint: return
	b.tint = tint; restyle(b); Sfx.play("ui_click", 1.1); G.changed.emit(); acted.emit({"do": "tint", "uid": int(b.uid), "was": was})
func can_flip(b: Dictionary) -> bool: return posmod(int(b.get("rot", 0)), 4) == 0 and Decor.spot(String(b.type)) not in ["window"]
func flip_piece(b: Dictionary) -> void:
	if not can_flip(b): return
	b.flip = not b.get("flip", false); restyle(b); Sfx.play("ui_click", 0.9); G.changed.emit(); acted.emit({"do": "flip", "uid": int(b.uid)})

func set_finish(room_id: String, part: String, id: String) -> bool:
	## A room's walls or floor in a new finish. Going back to what it had at first is free; anything else costs Decor.FINISH_COST.
	var was := ShopRoom.finish_of(room_id, part)
	if was == id: return true
	var first := (String(Decor.DEFAULT_WALL.get(room_id, "")) if part == "wall" else "") == id
	var cost: Dictionary = {} if first else Decor.FINISH_COST
	if not G.pay(cost): Sfx.play("error"); return false
	if not G.state.has("finish"): G.state["finish"] = {}
	var f: Dictionary = (G.state.finish as Dictionary).get(room_id, {}).duplicate(); f[part] = id; G.state.finish[room_id] = f
	net_look(); Sfx.play("place", 1.2); G.changed.emit(); acted.emit({"do": "finish", "room": room_id, "part": part, "was": was, "paid": cost.duplicate()}); return true
func set_facade(key: String, id: String) -> bool:
	## The shop front's paint ("paint") or its frames ("frame"). Leaf green and oak are how it was built, and free to go back to.
	var was := Decor.facade(key)
	if was == id: return true
	var cost: Dictionary = {} if id == String(Decor.FRONT_FIRST.get(key, "")) else Decor.FRONT_COST
	if not G.pay(cost): Sfx.play("error"); return false
	var f: Dictionary = (G.state.get("facade", {}) as Dictionary).duplicate(); f[key] = id; G.state["facade"] = f
	net_look(); Sfx.play("place", 1.2); G.changed.emit(); acted.emit({"do": "facade", "key": key, "was": was, "paid": cost.duplicate()}); return true

var _hit_img := {}
func piece_at(m: Vector2, only := "") -> Dictionary:
	## The piece under the mouse: the one drawn in front, judged by the pixels of its picture (a rug only if nothing stands on it there).
	## only: "decor" for decorations, "station" for everything else.
	var best := {}; var best_k := -INF
	for b in G.state.buildings:
		var n = nodes.get(int(b.uid))
		if n == null or not is_instance_valid(n) or not n.visible: continue
		var deco := Decor.is_decor(String(b.type))
		if (only == "decor" and not deco) or (only == "station" and deco): continue
		var lr: Rect2 = n.get_rect(); var at: Vector2 = m - n.global_position - lr.position
		if at.x < 0 or at.y < 0 or at.x >= lr.size.x or at.y >= lr.size.y: continue
		var tex: Texture2D = n.texture
		if tex != null:
			var key := tex.get_instance_id()
			if not _hit_img.has(key): _hit_img[key] = tex.get_image()
			var img: Image = _hit_img[key]
			if img != null:
				var px := int(lr.size.x) - 1 - int(at.x) if n.flip_h else int(at.x)
				if img.get_pixel(clampi(px, 0, img.get_width() - 1), clampi(int(at.y), 0, img.get_height() - 1)).a < 0.2: continue
		var k: float = n.z_index * 100000.0 + n.global_position.y + (0.5 if deco else 0.0)
		if k > best_k: best_k = k; best = b
	return best

func _readd(b: Dictionary) -> bool:
	## Put a piece back as it was (undo): it must still fit.
	var why := can_place(String(b.type), Vector2i(int(b.tx), int(b.ty)), int(b.get("rot", 0)), true, spot_info(b))
	if why != "" and why != "You are standing in the way": return false
	G.state.buildings.append(b)
	if Decor.blocks(String(b.type)) and not outside(b): world.clear_props(rect_of(b))
	_add_node(b); world.rebake(rect_of(b).grow(2)); return true
func _repose(b: Dictionary, was: Dictionary) -> bool:
	var old := Vector2i(int(b.tx), int(b.ty)); var keep := pose(b)
	_remove_node(b)
	for k in ["row", "hang", "pane"]: b.erase(k)
	for k in was: b[k] = was[k]
	var why := can_place(String(b.type), Vector2i(int(b.tx), int(b.ty)), int(b.get("rot", 0)), true, spot_info(b))
	if why != "" and why != "You are standing in the way":
		for k in ["row", "hang", "pane"]: b.erase(k)
		for k in keep: b[k] = keep[k]
		_add_node(b); return false
	_add_node(b)
	if Decor.FACES.has(String(b.type)):
		for h in hung_on(int(b.uid)):
			if nodes.has(int(h.uid)): _remove_node(h)
			h.tx = int(h.tx) + int(b.tx) - old.x; h.ty = int(h.ty) + int(b.ty) - old.y; _add_node(h)
	world.rebake(Rect2i(old, Vector2i.ONE).merge(rect_of(b)).grow(4)); return true

func undo(rec: Dictionary) -> String:
	## Take back one change made on the Decorate screen. "" when it worked, or why it could not be.
	match String(rec.get("do", "")):
		"place":
			var b := by_uid(int(rec.uid))
			if b.is_empty(): return "It is already gone"
			for h in hung_on(int(b.uid)): store(h, true)
			if Loads.loads(b): Loads.put_back(b)
			_remove_node(b); G.state.buildings.erase(b); G.cases_tidy()
			if rec.store: G.store_add(String(b.type))
			else:
				for k in rec.cost: G.add(k, int(rec.cost[k]))
		"move", "turn":
			var b := by_uid(int(rec.uid))
			if b.is_empty(): return "It is already gone"
			if not _repose(b, rec.was): return "Something is in the way now"
			for h in rec.get("bs", []):
				if G.stored(String(h.type)) > 0 and _readd(h.duplicate(true)): G.unstore(String(h.type))
		"store":
			var bs: Array = rec.bs
			if G.stored(String(bs[0].type)) <= 0: return "It is no longer in storage"
			if not by_uid(int(bs[0].uid)).is_empty(): return "It is already placed"
			if not _readd((bs[0] as Dictionary).duplicate(true)): return "Something is in the way now"
			G.unstore(String(bs[0].type))
			for i in range(1, bs.size()):
				if G.stored(String(bs[i].type)) > 0 and _readd((bs[i] as Dictionary).duplicate(true)): G.unstore(String(bs[i].type))
		"remove":
			if not G.can_pay(rec.refund): return "You no longer have the refund for it"
			if not _readd((rec.b as Dictionary).duplicate(true)): return "Something is in the way now"
			G.pay(rec.refund)
		"tint":
			var b := by_uid(int(rec.uid))
			if b.is_empty(): return "It is already gone"
			b.tint = int(rec.was); restyle(b)
		"flip":
			var b := by_uid(int(rec.uid))
			if b.is_empty(): return "It is already gone"
			b.flip = not b.get("flip", false); restyle(b)
		"finish":
			var f: Dictionary = (G.state.finish as Dictionary).get(String(rec.room), {}).duplicate(); f[String(rec.part)] = String(rec.was); G.state.finish[String(rec.room)] = f
			for k in rec.paid: G.add(k, int(rec.paid[k]))
			net_look()
		"facade":
			var fa: Dictionary = (G.state.get("facade", {}) as Dictionary).duplicate(); fa[String(rec.key)] = String(rec.was); G.state["facade"] = fa
			for k in rec.paid: G.add(k, int(rec.paid[k]))
			net_look()
		_: return "Nothing to undo"
	Sfx.play("ui_close", 1.3); G.changed.emit(); return ""

# ------------------------------------------------------------------ the staff on the shop floor
func _spawn_folk() -> void:
	## The people on the shop floor are the staff you hired, each with their own face, standing at the post you gave them.
	folk = folk.filter(func(f):
		if G.state.crew.has(f.h): return true
		f.n.queue_free(); return false)
	for h in G.state.crew:
		if folk.any(func(f): return is_same(f.h, h)): continue
		var s := Sprite2D.new(); s.texture = DB.t("actors/villager_" + DB.VILLAGERS[int(h.look) % DB.VILLAGERS.size()]); s.hframes = 17; s.vframes = Looks.ROWS; s.offset = Vector2(0, -17); Looks.vary(s, s.texture.resource_path, float(h.hue))
		var hc := hall_center(); s.position = Vector2((hc.x + randf_range(-3, 3)) * T, (hc.y + 1.5 + randf_range(0, 2)) * T); world.ents.add_child(s)
		var sp0 := staff_spot(_post_of(h))
		if sp0 != Vector2.ZERO and world.player != null and world.player.position.distance_to(sp0) > 60.0: s.position = sp0      # already at work when you walk in; a new hire walks over from the door
		s.visible = Crew.here(h)
		folk.append({"n": s, "h": h, "goal": s.position, "wait": 0.0, "t": randf() * 4.0, "at": "?", "seen": float(G.state.time)})

func hall_center_px() -> Vector2: var c := hall_center(); return Vector2(c.x * T, (c.y + 2.0) * T)
func _post_of(h: Dictionary) -> String:
	## Where someone works as a place to stand: their post, or (0.88.0) for Card Production the machine they are at, as "m<uid>"; "" while they wait for work.
	var post := String(h.get("post", ""))
	if post != "line": return post
	return "m%d" % int(h.at) if int(h.get("at", 0)) != 0 else ""
func staff_spot(post: String) -> Vector2:
	## Where someone on this post stands: behind the counter, or in front of their station.
	if post == "counter":
		var cb := counter()
		if cb.is_empty(): return Vector2.ZERO
		var behind := front_pos(cb, -0.55)
		return behind if _free_floor(behind) else front_pos(cb, 0.3)      # no room behind it (hard against a wall): they serve from the front
	if post == "dock":                                                 # inside the front door, where the crates come in
		var e: Vector2i = shop_zone().entry; var by_door := Vector2((e.x - 2.5) * T, (e.y - 0.6) * T)
		return by_door if _free_floor(by_door) else Vector2((e.x + 3.5) * T, (e.y - 0.6) * T)
	if post.begins_with("m"): post = post.substr(1)
	for b in G.state.buildings:
		if str(int(b.uid)) == post:
			var f := front_pos(b, 0.45)
			if _free_floor(f): return f
			var bk := front_pos(b, -0.45)                                  # its front is against something: they work it from behind, as at the counter
			return bk if _free_floor(bk) else f
	return Vector2.ZERO
func post_mid(post: String) -> Vector2:
	if post.begins_with("m"): post = post.substr(1)
	for b in G.state.buildings:
		if str(int(b.uid)) == post or (post == "counter" and b.type == "town_hall"): return mid_of(b)
	return Vector2.ZERO

func via_door(from: Vector2, goal: Vector2) -> Vector2:
	## The next point to walk to on the way to a goal inside the shop: the goal itself when it is in the same room, otherwise the staff door, then through it.
	var sd: Vector2i = world.staff_door(); var top := float(sd.y) * T; var bot := float(sd.y + World.WALL_ROWS) * T; var dx := float(sd.x + 1) * T
	var zf := -1 if from.y < top else (1 if from.y > bot else 0); var zg := -1 if goal.y < top else (1 if goal.y > bot else 0)
	if zf == zg: return goal
	var out_back := Vector2(dx, top - 0.6 * T); var out_front := Vector2(dx, bot + 0.6 * T)
	if zf == 0: return (out_back if zg < 0 else out_front) if absf(from.x - dx) < 5.0 else Vector2(dx, from.y)      # in the doorway: keep to its middle and come out the far side
	var near := out_back if zf < 0 else out_front
	if absf(from.x - dx) > 3.0 or absf(from.y - near.y) > 6.0: return near
	return out_front if zf < 0 else out_back

func _facing(d: Dictionary, s: Sprite2D, v: Vector2) -> int:
	## Which side someone on foot shows (Looks.way): 1.29.0: the nearest of eight. They keep the way they face until they have clearly turned, or on a path between two of them
	## they would flicker from one to the other many times a second (0.63.0).
	var side := Looks.way(v, int(d.get("side", -1))); d["side"] = side
	s.flip_h = v.x < 0.0 and side in Looks.TURNS if absf(v.x) > 0.001 else s.flip_h and side in Looks.TURNS
	return side
func shop_path(from: Vector2, to: Vector2) -> Array:
	## 0.55.0: the way across the shop for someone on foot, found properly: over the floor of both rooms and through the staff door, round
	## every station, bench and case, in half-tile steps. Returns the points to walk to in turn ([] when there is no way at all).
	## Staff used to walk straight at their goal and shuffle sideways when something was in the way, which left them pushing at benches.
	var fr: Rect2i = world.shop_rect(); var bk: Rect2i = world.back_rect(); var box = (world.up_bounds() if world.upstairs_at(from) else fr.merge(bk)).grow(1)      # 0.74.0: each floor is searched on its own; the stairs join them (see _folk_tick)
	var C := 8.0; var ox := float(box.position.x) * T; var oy := float(box.position.y) * T; var gw = box.size.x * 2; var gh = box.size.y * 2
	var cell := func(p: Vector2) -> Vector2i: return Vector2i(clampi(int((p.x - ox) / C), 0, gw - 1), clampi(int((p.y - oy) / C), 0, gh - 1))
	var mid := func(c: Vector2i) -> Vector2: return Vector2(ox + (c.x + 0.5) * C, oy + (c.y + 0.5) * C)
	var open := func(c: Vector2i) -> bool: return c.x >= 0 and c.y >= 0 and c.x < gw and c.y < gh and world.free_at(mid.call(c), 3.5)
	var a: Vector2i = cell.call(from); var z: Vector2i = cell.call(to)
	if not open.call(z):                                              # the goal itself is taken (a spot hard against a bench): the nearest open floor to it
		var best := z; var bd := 1e9
		for dy in range(-3, 4):
			for dx in range(-3, 4):
				var q := z + Vector2i(dx, dy)
				if open.call(q) and Vector2(dx, dy).length() < bd: bd = Vector2(dx, dy).length(); best = q
		if bd > 1e8: return []
		z = best
	var came := {a: a}; var queue: Array = [a]; var qi := 0; var found := a == z
	while qi < queue.size() and not found:
		var cur: Vector2i = queue[qi]; qi += 1
		for d in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1), Vector2i(1, 1), Vector2i(-1, 1), Vector2i(1, -1), Vector2i(-1, -1)]:
			var nx: Vector2i = cur + d
			if came.has(nx) or not open.call(nx): continue
			if d.x != 0 and d.y != 0 and not (open.call(cur + Vector2i(d.x, 0)) and open.call(cur + Vector2i(0, d.y))): continue      # no cutting corners
			came[nx] = cur; queue.append(nx)
			if nx == z: found = true; break
	if not found: return []
	var cells: Array = []; var c2 := z
	while c2 != a: cells.push_front(c2); c2 = came[c2]
	var out: Array = []; var last_d := Vector2i.ZERO                  # only the corners: a straight run is one point
	for i in cells.size():
		var dn: Vector2i = (cells[i + 1] - cells[i]) if i + 1 < cells.size() else Vector2i(9, 9)
		if dn != last_d and i > 0: out.append(mid.call(cells[i]))
		elif i == cells.size() - 1: out.append(mid.call(cells[i]))
		last_d = dn
	if cells.is_empty() or out.is_empty() or (out[out.size() - 1] as Vector2).distance_to(to) > 0.5:
		if world.free_at(to, 3.5): out.append(to)
	return out

func _folk_tick(dt: float) -> void:
	if folk.size() != G.state.crew.size(): _spawn_folk()
	for f in folk:
		var s: Sprite2D = f.n; f.t += dt; var post := _post_of(f.h); var spot := staff_spot(post)      # 0.88.0: on Card Production, the machine they are at now
		var unseen: bool = float(G.state.time) - float(f.get("seen", -1e9)) > 20.0; f["seen"] = float(G.state.time)      # nobody was in the shop to see them come or go
		if not Crew.here(f.h):                                                              # 1.19.0: not paid today; 2.0.1: or not their shift: they walk out at the front door
			if not s.visible or unseen or not Crew.paid(f.h): s.visible = false; f.at = ""; f.erase("off"); f.erase("path"); continue
			if not f.has("off"): f["off"] = randf_range(0.0, 2.5); if f.has("box"): (f.box as Node).queue_free(); f.erase("box")
			f.off = float(f.off) - dt; if float(f.off) > 0.0: s.frame = Looks.at(Looks.side_of(s.frame), int(f.t * 2.0) % 2); continue
			var out: Vector2 = door() - Vector2(0, 1.2 * T)
			if s.position.distance_to(out) < 9.0 or float(f.off) < -40.0: s.visible = false; f.at = ""; f.erase("off"); f.erase("path"); continue
			post = "off"; spot = Vector2.ZERO; f.at = post; if not f.has("far") and (f.goal as Vector2).distance_to(out) > 1.0: f.goal = out
		elif not s.visible or f.has("off"):                                                 # in at the front door as their shift begins, one after the other
			f.erase("off"); f.erase("path"); f.erase("far"); f.at = "?"; f.wait = 0.0
			if unseen: s.visible = true; s.position = spot if spot != Vector2.ZERO else hall_center_px(); f.erase("in")      # (at work when you walk in)
			elif not s.visible:
				if not f.has("in"): f["in"] = folk.find(f) * 1.8 + randf_range(0.0, 0.6)
				f["in"] = float(f["in"]) - dt; if float(f["in"]) > 0.0: continue
				f.erase("in"); s.visible = true; s.position = door() - Vector2(0, 1.2 * T); f.goal = s.position
		_up_mark(f)
		if post != String(f.at): f.at = post; f.wait = 0.0                                  # given a new post: go there now
		var working: bool = post != "" and spot != Vector2.ZERO
		var lugging: bool = post == "dock" and working and G.dock_phase() >= 0.5            # on Deliveries, with a crate: in at the front door and through to the back room
		if post == "dock" and working and G.dock_phase() >= 0.0:
			var sd: Vector2i = world.staff_door(); f.goal = Vector2((sd.x + 1) * T, (sd.y + World.WALL_ROWS + 0.6) * T) if lugging else spot; f.wait = 0.6; f.job = false
		if lugging != f.has("box"):
			if lugging: var bx := _crate_sprite(); bx.position = Vector2(0, -19); s.add_child(bx); f["box"] = bx
			else:
				if is_instance_valid(f.box): f.box.queue_free()
				f.erase("box")
		if not f.has("far") and world.upstairs_at(s.position) != world.upstairs_at(f.goal):      # 0.74.0: wanted on the other floor: to the stairs first
			f["far"] = f.goal; f.goal = world.up_stair_spot() if world.upstairs_at(s.position) else world.bed_spot(); f["via"] = f.goal; f.erase("path")
		elif f.has("far") and f.goal != f.get("via", f.goal): f.erase("far")                    # 1.26.0: sent somewhere else on the way to the stairs. They used to be carried upstairs from wherever that was
		var to: Vector2 = f.goal - s.position
		if f.has("far") and to.length() < 7.0:                                                  # at the stairs: up or down, and on to where they were going
			s.position = world.bed_spot() if world.upstairs_at(s.position) else world.up_stair_spot(); f.goal = f.far; f.erase("far"); f.erase("path"); f["stuck"] = 0.0; continue
		if to.length() < 3.0:
			if post == "counter" and working:
				Looks.stand(s, till() - s.position, f.t)      # they look across the counter at the customer
			else:
				var at_work: bool = working and f.get("job", false)
				if at_work: s.frame = Looks.at(Looks.face(s, post_mid(post) - s.position), 15 + int(f.t * 3.0) % 2)      # 0.88.0: at work they face the machine
				else: s.frame = Looks.at(Looks.side_of(s.frame), int(f.t * 2.0) % 2)      # 1.29.0: standing about, they stay turned the way they came (they snapped round to one side)
			f.wait -= dt
			if f.wait <= 0.0:
				if post == "counter" and working: f.goal = spot; f.wait = 1.0; f.job = true
				elif working and randf() < 0.8: f.goal = spot + Vector2(randf_range(-5, 5), randf_range(-3, 3)); f.wait = randf_range(5.0, 11.0); f.job = true      # at the station, shifting about as the work needs
				else:                                                                             # fetching something, or nothing to do: a walk round the back room
					var fr: Rect2i = world.back_rect() if (working or randf() < 0.7) else world.shop_rect()
					if working and world.upstairs_at(spot): fr = world.up_rect()                    # whoever works upstairs fetches things upstairs
					elif not working and randf() < 0.5: fr = world.up_rect()                        # with nothing to do, as often as not they are up in the room over the shop
					f.goal = Vector2((fr.position.x + randf_range(1, fr.size.x - 1)) * T, (fr.position.y + randf_range(2, fr.size.y - 1)) * T); f.wait = randf_range(1.0, 2.5) if working else randf_range(2.0, 6.0); f.job = false
		else:
			# they follow a path found over the floor (shop_path): asked for when the goal changes, and again if something is put in their way
			var before := s.position
			if float(f.get("stuck", 0.0)) > 0.5:                              # 0.59.2: held up. Twice in the same place and they stop pushing: close enough is close enough, and a new errand follows
				f["jam"] = (int(f.get("jam", 0)) + 1) if (f.get("jam_at", Vector2.INF) as Vector2).distance_to(s.position) < 4.0 else 1; f["jam_at"] = s.position
				if int(f.jam) >= 2: f["jam"] = 0; f.goal = s.position; f.wait = minf(float(f.wait), 1.0); f["stuck"] = 0.0; f.erase("path"); continue
			if not f.has("path") or (f.get("path_to", Vector2.INF) as Vector2).distance_to(f.goal) > 1.0 or float(f.get("stuck", 0.0)) > 0.5:
				f["path"] = shop_path(s.position, f.goal); f["path_to"] = f.goal; f["stuck"] = 0.0
				if (f.path as Array).is_empty():                             # no way there at all (walled in by benches): they are put where they should be, rather than left pushing
					f["tries"] = int(f.get("tries", 0)) + 1
					if int(f.tries) >= 2:
						f["tries"] = 0
						if working: s.position = spot; f.goal = spot
						else: f.goal = s.position
					continue
			var path: Array = f.path
			while path.size() > 1 and s.position.distance_to(path[0]) < 2.5: path.pop_front()
			var aim_p: Vector2 = path[0] if not path.is_empty() else f.goal
			if path.size() <= 1 and s.position.distance_to(aim_p) < 3.0 and aim_p.distance_to(f.goal) > 3.0: f.goal = aim_p; f["via"] = aim_p      # as near as the floor allows
			# 0.59.2: they line up with the next point before the long run to it. A path runs down the middle of the floor cells; someone a pixel off
			# that line used to walk straight at a far point, catch a shoulder on the door frame or a bench, and creep sideways for seconds.
			var dv: Vector2 = aim_p - s.position; var mv: float = 38.0 * dt; var step: Vector2 = dv.normalized(); var move := Vector2.ZERO
			if absf(dv.x) <= absf(dv.y): move.x = clampf(dv.x, -mv * 0.7, mv * 0.7); move.y = signf(dv.y) * minf(absf(dv.y), sqrt(maxf(0.0, mv * mv - move.x * move.x)))
			else: move.y = clampf(dv.y, -mv * 0.7, mv * 0.7); move.x = signf(dv.x) * minf(absf(dv.x), sqrt(maxf(0.0, mv * mv - move.y * move.y)))
			s.position = world.slide(s.position, move, 3.5); Looks.go(s, _facing(f, s, step), maxf(14.0 * dt, s.position.distance_to(before)))
			if s.position.distance_to(before) < 0.05: f["stuck"] = float(f.get("stuck", 0.0)) + dt      # held up: after half a second the way is found afresh
			else: f["stuck"] = 0.0; f["tries"] = 0



# ------------------------------------------------------------------ 1.6.0: a tournament at your Play Tables
## The players of a tournament you are hosting come in through the day, queue at the counter with the buy-in (some by way of the Snack
## Bar or the Goods Rack), and go to a seat at the Play Tables, where they sit until they are beaten. Game holds who they are and where
## each sits (G.host()); here they are only people to see, rebuilt from that whenever you come back into the shop.
var sitters := {}          # place in host().people -> the Sprite2D sitting at their seat
var host_spawn_t := 0.0
const SEATS := {0: [[5.5, 27.0, 20.0], [37.5, 59.0, 20.0]], 1: [[7.0, 28.0, 21.0], [7.0, 28.0, 53.0]], 2: [[6.5, 28.0, 17.0], [38.5, 60.0, 17.0]], 3: [[6.5, 26.5, 21.0], [6.5, 26.5, 53.0]]}
## For each way the Play Tables can stand, its two tables: the seat of the chair at the table's left, at its right, and their height, in
## pixels of the fixture's picture (art92_cityin_fixtures.py: four chairs to a table, so that from any side two of them face each other).
func play_tables() -> Array:
	var out: Array = G.state.buildings.filter(func(b): return b.type == "tavern")
	out.sort_custom(func(a, b): return int(a.uid) < int(b.uid)); return out
func seat_info(s: int) -> Dictionary:
	## Seat s: the Play Tables it is at, where the sitter's hips go (world pixels), which way they face (the one at a table's left faces
	## "right", across the cards), and the floor beside it to walk to. Seats 2m and 2m+1 face each other across one table.
	var tbl := play_tables(); var set := s / DB.HOST_SEATS
	if s < 0 or set >= tbl.size(): return {}
	var b: Dictionary = tbl[set]; var n = nodes.get(int(b.uid))
	if n == null or not is_instance_valid(n): return {}
	var rot := posmod(int(b.get("rot", 0)), 4); var j := s % DB.HOST_SEATS; var tb := j / 2; var side := j % 2
	var row: Array = SEATS[rot][tb]; var at: Vector2 = n.position + n.offset + Vector2(float(row[side]), float(row[2]))
	var r := rect_of(b); var rr := Rect2(Vector2(r.position) * T, Vector2(r.size) * T); var walk := front_pos(b, 0.6); var bd := INF
	for cand in [Vector2(at.x, rr.end.y + 7.0), Vector2(at.x, rr.position.y - 5.0), Vector2(rr.position.x - 7.0, at.y + 6.0), Vector2(rr.end.x + 7.0, at.y + 6.0)]:
		if _free_floor(cand) and cand.distance_to(at) < bd: bd = cand.distance_to(at); walk = cand
	return {"b": b, "at": at, "face": "right" if side == 0 else "left", "walk": walk, "base": n.position.y + 1.0 + tb, "table": tb}
static var _seat_tex := {}
static func seated_tex(path: String) -> Array:
	## A townsperson sitting on a chair, side on and facing right: [texture, where the hips are]. 1.28.0: a picture of their sheet (it was made from their standing one).
	if not _seat_tex.has(path): _seat_tex[path] = [Looks.cut(path, Looks.other(0, Looks.SIT)), Vector2(float(Looks.d().hip[0]), float(Looks.d().hip[1]))]
	return _seat_tex[path]
func _person_tex(p: Dictionary) -> Array:
	## The sheet and the clothes a tournament player wears: the same every time they are seen.
	if p.get("master", false): return [G.tour_face(String(p.name)), -1.0]
	return ["actors/villager_" + DB.TOWNSFOLK[int(p.look) % DB.TOWNSFOLK.size()], float(p.hue)]
func _standing(p: Dictionary, at: Vector2) -> Sprite2D:
	var tx := _person_tex(p); var s := Sprite2D.new(); s.texture = DB.t(String(tx[0])); s.hframes = 17; s.vframes = Looks.ROWS; s.offset = Vector2(0, -17); Looks.vary(s, s.texture.resource_path, float(tx[1]))
	s.set_meta("sheet", String(tx[0])); s.position = at; s.frame = 17; world.ents.add_child(s); return s
func _seat_pose(s: Sprite2D, si: Dictionary) -> void:
	## A sitter, side on, on the chair at one end of a table, facing the one across it: drawn over the Play Tables, their lap at the
	## table's edge.
	var path := String(s.get_meta("sheet", s.texture.resource_path)); s.set_meta("sheet", path)
	var st := seated_tex(path); var hip: Vector2 = st[1]; var left := String(si.face) == "left"
	s.texture = st[0]; s.hframes = 1; s.vframes = 1; s.frame = 0; s.region_enabled = false; s.centered = false; s.flip_h = left
	s.position = Vector2(roundf(float(si.at.x)), float(si.base))
	s.offset = Vector2(-(31.0 - hip.x) if left else -hip.x, roundf(float(si.at.y)) - s.position.y - hip.y); s.set_meta("seat_face", String(si.face))
func _stand_pose(s: Sprite2D, at: Vector2) -> void:
	if s.has_meta("sheet"): s.texture = DB.t(String(s.get_meta("sheet")))
	s.centered = true; s.hframes = 17; s.vframes = Looks.ROWS; s.offset = Vector2(0, -17); s.frame = 17; s.flip_h = false; s.position = at; s.remove_meta("seat_face")
func _sit(c: Dictionary) -> void:
	## A player has walked to their seat: they sit down, and from now on are a sitter, not a customer.
	var h := G.host(); var k := int(c.entrant); customers.erase(c); queue.erase(c)
	if h.is_empty() or k >= (h.people as Array).size() or String(h.people[k].st) != "seated": c.state = "out"; c.goal = door(); c.age = 0.0; customers.append(c); return
	var si := seat_info(int(h.people[k].seat))
	if si.is_empty(): c.n.queue_free(); return
	if sitters.has(k) and is_instance_valid(sitters[k]) and sitters[k] != c.n: sitters[k].queue_free()
	_seat_pose(c.n, si); c.n.set_meta("seat", int(h.people[k].seat)); sitters[k] = c.n
func _clear_sitters() -> void:
	for k in sitters:
		if is_instance_valid(sitters[k]): sitters[k].queue_free()
	sitters.clear()
func _hours(n: float) -> float: return n * DB.DAY_LEN / 24.0
func _entrant(k: int, p: Dictionary) -> Dictionary:
	## Player k comes in at the door, perhaps by way of the Snack Bar or the Goods Rack, and queues at the counter to buy in.
	var e: Vector2i = shop_zone().entry; var s := _standing(p, Vector2(e.x * T, (e.y + 1.5) * T))
	var way: Array = front.way_in(randf() < 0.5) if front != null and world.in_shop() else []
	if not way.is_empty(): s.position = way.pop_front()
	var w := _hours(DB.HOST_WAIT)
	var c := {"n": s, "state": "stop", "goal": till() + till_dir() * line_gap() * (queue.size() + 1), "t": 0.0, "age": 0.0, "side": 1.0, "stuck": 0.0, "want": "", "kind": "player", "isle": "",
		"goods": [], "exact": false, "patience": w, "wait0": w, "wait": 0.3, "price": 0, "entrant": k, "ename": String(p.name), "walk": way}
	if not racks().is_empty() and not G.goods_stock().is_empty() and randf() < 0.3: c["rack_n"] = 1 + randi() % 2; c.goal = front_pos(racks()[randi() % racks().size()], 0.6); c["wait"] = randf_range(1.2, 2.0)
	customers.append(c)
	var bars := _of_type("snack_bar")
	if not bars.is_empty() and G.snack_ready() and (snack_roll if snack_roll >= 0.0 else randf()) < 0.35:
		c["after"] = c.goal; c["after_state"] = "stop"; c.state = "snack"; c.goal = front_pos(bars[randi() % bars.size()], 0.6); c["wait"] = 1.0
	if way.is_empty(): bell()
	if not G.clerk(): G.tip("buyin", "A tournament player is at the counter. Press E to take the buy-in.")
	return c
func _entrant_serve(c: Dictionary, by_player: bool, who := "") -> void:
	## The buy-in is paid (with anything else they picked up), and they go to the seat they were given.
	var s: Sprite2D = c.n; var k := int(c.entrant); var goods_gold := G.goods_total(c.get("goods", []))
	var ppl: Array = G.host().get("people", [])
	if k < ppl.size() and String(ppl[k].st) == "seated":                # already in (a friend took the buy-in): no second one
		queue.erase(c); var si2 := seat_info(int(ppl[k].seat)); c.state = "toseat"; c.goal = si2.walk if not si2.is_empty() else s.position; c.age = 0.0; return
	var extra := G.sell_goods(c.get("goods", []), by_player) + int(c.get("sales", 0))
	var fee := G.host_register(k, extra); queue.erase(c)
	if c.has("tag") and is_instance_valid(c.tag): c.tag.queue_free()
	if fee <= 0:
		remark(c, "Are there any seats left?"); c.state = "out"; c.goal = door(); c.age = 0.0; return
	paid_t = 0.6; world.number(s.position + PAID_UP, "+%s gold" % Coin.s(fee + goods_gold), Color("ffe08a"), true); FxSheet.play(world.fx_root, "coins", s.position + Vector2(0, 2), "gold"); Sfx.play("till", 0.9)
	remark(c, "Where do I sit?" if randf() < 0.3 else "Wish me luck!", {}, true, AFTER_GOLD)
	if by_player: G.prof_gain("charisma", 1)
	if who != "": last_sale = "%s took %s's buy-in." % [who, String(c.ename)]
	var si := seat_info(int(G.host().people[k].seat))
	c.state = "toseat"; c.goal = si.walk if not si.is_empty() else s.position; c.age = 0.0; c.stuck = 0.0
func _host_town(dt: float) -> void:
	## Each tick in the shop: players due in come in (one at a time through the door), the seated sit where Game says, and the beaten
	## stand up and go home.
	var h := G.host()
	if h.is_empty() or int(h.day) != int(G.state.day):
		if not sitters.is_empty(): _send_home(sitters.keys())
		return
	var people: Array = h.people; var hr := G.hour(); var mine := {}
	for c in customers:
		if c.has("entrant") and not c.get("home", false): mine[int(c.entrant)] = c
	host_spawn_t -= dt
	if String(h.phase) == "reg" and G.state.get("shop_open", false) and host_spawn_t <= 0.0:
		for k in people.size():
			var p: Dictionary = people[k]
			if String(p.st) in ["due", "in"] and hr >= float(p.arrive) and not mine.has(k):
				p["st"] = "in"; mine[k] = _entrant(k, p); host_spawn_t = 1.4; break
	for k in mine:                                                     # gone home in Game's eyes (they waited too long, or the bracket was drawn)
		var c: Dictionary = mine[k]
		if String(people[k].st) == "left" and String(c.state) in ["stop", "queue", "snack"]:
			if queue.has(c): walk_out(c, "I'll come back another night.")
			else: c.state = "out"; c.goal = door(); c.age = 0.0; c["home"] = true
		elif String(people[k].st) == "seated" and String(c.state) in ["stop", "queue", "snack", "in"]:      # bought in another way (a friend at the counter took it): straight to their seat
			queue.erase(c)
			if c.has("tag") and is_instance_valid(c.tag): c.tag.queue_free()
			var si0 := seat_info(int(people[k].seat)); c.state = "toseat"; c.goal = si0.walk if not si0.is_empty() else c.n.position; c.age = 0.0; c.stuck = 0.0
		elif String(c.state) == "toseat" and String(people[k].st) == "seated":      # their seat changed on the way (a new round): to the new one
			var si1 := seat_info(int(people[k].seat))
			if not si1.is_empty(): c.goal = si1.walk
	for k in people.size():                                            # the seated: sitting where they belong
		var p: Dictionary = people[k]
		if k == int(h.you) or String(p.st) != "seated" or mine.has(k): continue
		var si := seat_info(int(p.seat))
		if si.is_empty(): continue
		if sitters.has(k) and is_instance_valid(sitters[k]):
			if int(sitters[k].get_meta("seat", -1)) == int(p.seat): continue
			var sp: Sprite2D = sitters[k]; sitters.erase(k); _stand_pose(sp, seat_info(int(sp.get_meta("seat", 0))).get("walk", sp.position))      # a new round: to their new table
			customers.append({"n": sp, "state": "toseat", "goal": si.walk, "t": 0.0, "age": 0.0, "side": 1.0, "stuck": 0.0, "want": "", "kind": "player", "isle": "", "goods": [], "entrant": k, "ename": String(p.name)})
			continue
		var s := _standing(p, si.walk); _seat_pose(s, si); s.set_meta("seat", int(p.seat)); sitters[k] = s
	var gone := []
	for k in sitters:
		if k >= people.size() or String(people[k].st) != "seated": gone.append(k)
	if not gone.is_empty(): _send_home(gone)
func _send_home(ks: Array) -> void:
	## Beaten, or the night is over: they get up from the table and go home, now and then by way of the Snack Bar.
	var h := G.host()
	for k in ks:
		var sp = sitters.get(k); sitters.erase(k)
		if sp == null or not is_instance_valid(sp): continue
		var at: Vector2 = seat_info(int(sp.get_meta("seat", 0))).get("walk", sp.position + Vector2(0, 10)); _stand_pose(sp, at)
		var c := {"n": sp, "state": "out", "goal": door(), "t": 0.0, "age": 0.0, "side": 1.0, "stuck": 0.0, "want": "", "kind": "player", "isle": "", "goods": [], "entrant": int(k), "home": true}
		var bars := _of_type("snack_bar")
		if not h.is_empty() and not bars.is_empty() and G.snack_ready() and randf() < 0.25:
			c["after"] = door(); c["after_state"] = "out"; c.state = "snack"; c.goal = front_pos(bars[randi() % bars.size()], 0.6); c["wait"] = 1.0
		if world.in_shop() and not h.is_empty() and k < (h.people as Array).size() and int(h.people[k].place) > 0 and randf() < 0.6:
			world.number(at + Vector2(0, -34), ["Good game.", "Maybe next time.", "Well played.", "So close!"][randi() % 4] if int(h.people[k].place) != 1 else "Champion!", Color("e8e0ff"))
		customers.append(c)
func _your_seat_thing(pp: Vector2) -> Dictionary:
	## At your own seat: your next match, when there is one to play, or your place for tonight.
	var h := G.host()
	if h.is_empty() or int(h.you) < 0 or int(h.day) != int(G.state.day) or not String(h.phase) in ["reg", "play"]: return {}
	var si := seat_info(int(h.people[int(h.you)].seat))
	if si.is_empty() or pp.distance_to(si.walk) > 22.0: return {}
	var rv := G.host_rival()
	if rv >= 0:
		var m := G.host_your_match(); var standing: int = (h.draws[-1] as Array).size()
		return {"pos": si.walk, "r": 22.0, "text": "Play your %s against %s" % ["match for third place" if bool(m.third) else G.host_round_of(standing), String(h.people[rv].name)], "cb": _play_host}
	return {"pos": si.walk, "r": 22.0, "text": "Your seat for the %s" % String(DB.TOURNEYS[int(h.tier)].name), "cb": func(): world.hud.open(HostWindow.new(world.hud))}
func _play_host() -> void:
	var cfg := G.host_match()
	if not cfg.is_empty(): world.hud.open(RingWindow.new(world.hud, cfg))
