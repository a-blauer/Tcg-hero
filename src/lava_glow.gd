class_name LavaGlow
extends Node
## 0.92.0: lava gives off light. Pools and rivers of lava (the "lava" ground: Emberfall's lakes and river, the Cinder Isle's moat, the pools in
## its secret caves) are lit with Lighting's "lava" kind. The ground is cut into cells of CELL tiles; every cell on or near the screen that
## holds enough lava gets one light, at the middle of its lava, so a lake glows as one soft sheet of orange at night and lights its banks,
## without a light for every tile. Worked out from the ground, which every player has the same, so joiners see what the host sees.

const CELL := 6                     # tiles to a side of a cell
const MIN_LAVA := 5                 # a cell needs this many lava tiles to give off light
const K := 1.35                     # how far a cell's light reaches, against the "lava" kind's own
const EVERY := 0.25                 # seconds between looks at the ground on screen
const PAD := 160.0                  # and how far past the screen's edge it looks, so light comes in before the lava does
const COL := Color(1.0, 0.70, 0.42) # a lake's light: hotter and yellower than a vent's, so the melt keeps its own orange under it at night
const TINT := 0.22                  # and a lighter warm wash than one lava light's (Lighting.KINDS "tint"): a lake has many, and their wash adds up

var world
var lights := {}                    # cell (Vector2i) -> LightSpot
var t := 0.0

func _init(w = null) -> void:
	world = w; name = "LavaGlow"

func _process(dt: float) -> void:
	t -= dt
	if t > 0.0 or world == null or world.player == null or world.light_root == null: return
	t = EVERY
	refresh()

func refresh() -> void:
	## Light every cell of lava on or near the screen, and put out the lights of cells that have gone out of sight.
	var lava: int = int(world.gi.get("lava", -1))
	if lava < 0: return
	var ct: Transform2D = world.get_viewport().get_canvas_transform(); var vs: Vector2 = world.get_viewport().get_visible_rect().size
	var view: Rect2 = (ct.affine_inverse() * Rect2(Vector2.ZERO, vs)).grow(PAD)
	var span := 16.0 * CELL
	var c0 := Vector2i(floori(view.position.x / span), floori(view.position.y / span)); var c1 := Vector2i(floori(view.end.x / span), floori(view.end.y / span))
	var keep := {}
	for cy in range(c0.y, c1.y + 1):
		for cx in range(c0.x, c1.x + 1):
			var at := centre(Vector2i(cx, cy), lava)
			if at.x < 0.0: continue
			var key := Vector2i(cx, cy); keep[key] = true
			var l = lights.get(key)
			if l == null or not is_instance_valid(l):
				var nl: LightSpot = Lighting.spot(world.light_root, "lava", at, K, COL); nl.tint = TINT; lights[key] = nl
			elif (l as Node2D).position.distance_to(at) > 1.0: (l as Node2D).position = at
	for key in lights.keys():
		if not keep.has(key):
			var l = lights[key]
			if is_instance_valid(l): l.queue_free()
			lights.erase(key)

func centre(cell: Vector2i, lava: int) -> Vector2:
	## The middle of the lava in one cell, in pixels; (-1, -1) if it holds too little (or that ground has not been made yet).
	var n := 0; var sum := Vector2.ZERO
	for ty in range(cell.y * CELL, cell.y * CELL + CELL):
		if ty < 0 or ty >= World.NH: continue
		for tx in range(cell.x * CELL, cell.x * CELL + CELL):
			if tx < 0 or tx >= World.N: continue
			if world.cgen[(ty >> 4) * World.CW + (tx >> 4)] == 0: continue
			if world.ground[ty * World.N + tx] == lava: n += 1; sum += Vector2(tx * 16 + 8, ty * 16 + 8)
	return sum / float(n) if n >= MIN_LAVA else Vector2(-1, -1)

func count() -> int:
	## How many cells of lava are lit right now (for the tests).
	var n := 0
	for key in lights:
		if is_instance_valid(lights[key]): n += 1
	return n
