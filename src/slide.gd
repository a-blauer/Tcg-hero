class_name Slide
extends RefCounted
## 1.9.0: windows drawn larger than normal. A window that still fits is simply larger. One that does not (the hero's book and the stations fill the screen as
## they are) is either held to the largest size that fits, or drawn at the full size asked for and slid about under the pointer: move toward an edge and
## that side of it comes into view. Settings, Display, "Big windows" chooses.
const ROOM := Vector2(640, 360)
const EDGE := Vector2(90, 54)      # the slide is done by the time the pointer is this near an edge, so nothing at the rim is hard to reach

static func fits(size: Vector2, k: float) -> float:
	## The largest size up to k that keeps a window on the screen, stopping where pixels stay even.
	if k <= 1.0 or (size.x * k <= ROOM.x and size.y * k <= ROOM.y): return k
	var best := 1.0
	for s in G.scale_steps(1.0, k): if size.x * s <= ROOM.x and size.y * s <= ROOM.y: best = maxf(best, s)
	return best

static func pick(size: Vector2, k: float, whole := false) -> float:
	return fits(size, k) if whole or bool(G.settings.get("ui_fit", false)) else k

static func aim(size: Vector2, k: float, mouse: Vector2) -> Vector2:
	## How far from the middle a window of this size sits with the pointer here.
	var over := ((size * k - ROOM + Vector2(8, 8)) / 2.0).max(Vector2.ZERO)
	for i in 2: if size[i] * k <= ROOM[i]: over[i] = 0.0
	var f := ((mouse - EDGE) / (ROOM - EDGE * 2.0)).clamp(Vector2.ZERO, Vector2.ONE)
	return over * (Vector2.ONE - f * 2.0)

static func step(holder: Control, win: Control, dt: float) -> void:
	## Each frame: follow the pointer. dt below 0: be there at once (a window just opened, or the size just changed).
	var k: float = holder.scale.x; var to := aim(win.size.max(win.custom_minimum_size), k, holder.get_viewport().get_mouse_position()) if win != null and k > 1.0 else Vector2.ZERO
	var at := to if dt < 0.0 or holder.position.distance_to(to) < 0.4 else holder.position.lerp(to, 1.0 - exp(-22.0 * dt)); var s := G.pixel_scale()
	at = (at * s).round() / s
	# set by its edges, never by "position": that would also fix whatever size a tall page has stretched the holder to for a moment
	var far := Vector2.ZERO if holder.anchor_right > 0.5 else ROOM
	holder.offset_left = at.x; holder.offset_top = at.y; holder.offset_right = at.x + far.x; holder.offset_bottom = at.y + far.y
