class_name WorkMat
extends WorkGame
## 1.7.1: playmats, woven to a pattern. What the three Mat Looms share: the frame, the warp threads (the raised ones stand out bright),
## the mat growing row by row in two colors, and the patterns themselves. A pattern is half a row wide: the loom mirrors it.

const MAT := Rect2(60, 74, 252, 132)
const N := 12                   # threads across, in groups: six and their mirror
const CW := 21.0
const DYES := [["cloth_navy", "gold"], ["cloth_red", "cloth_white"], ["cloth_green", "wheat"], ["cloth_purple", "magic_pink"], ["cloth_teal", "cloth_white"], ["cloth_brown", "cloth_orange"]]
var dye := ["cloth_navy", "gold"]
var rows := []                  # what is woven so far, bottom first: each a string of 0 and 1, half a row wide
var row_h := 12.0
var fly := -1.0                 # the shuttle on its way across, 0 to 1
var from_left := true
var beat := 0.0                 # the beater swinging down, 1 at the cloth

static func bit(half: String, col: int) -> bool: return half[col if col < 6 else 11 - col] == "1"
func fell() -> float: return MAT.end.y - rows.size() * row_h            # the edge of the cloth
func lane() -> float: return MAT.position.y + 22.0
func throw() -> void: fly = 0.0; Sfx.play("dash", 0.18)
func weave(half: String) -> void: rows.append(half); from_left = not from_left; beat = 1.0; Sfx.play("thud", 0.3); thump(1.5)

func cells(half: String, x: float, y: float, cw: float, ch: float, a := 1.0) -> void:
	for c in N: R(x + c * cw, y, cw, ch, Color(P(dye[1] if bit(half, c) else dye[0], 3 if bit(half, c) else 2), a))
func woven(half: String, y: float, h: float) -> void:
	## One row of the mat: over and under, in little lit knots of thread.
	for c in N:
		var on := bit(half, c); var ramp: String = dye[1] if on else dye[0]; var s := 3 if on else 2; var x := MAT.position.x + c * CW
		R(x, y, CW, h, P(ramp, s))
		for k in 7:
			var up := (k + int(y / 4.0)) % 2 == 0
			for j in int(h / 4.0): R(x + k * 3, y + j * 4 + (0 if (up == (j % 2 == 0)) else 2), 2, 2, P(ramp, s + 1 if up else s - 1))
	R(MAT.position.x, y + h - 1, MAT.size.x, 1, Color(P("shadow", 0), 0.18))
func loom_back(lift := "") -> void:
	## The frame, and the warp from the back beam to the cloth. `lift` says which threads are up.
	var m := MAT; shadow_r(m.position.x - 18, m.position.y - 20, m.size.x + 42, m.size.y + 48, 0.3)
	for x in [m.position.x - 20, m.end.x + 8]: blk(x, m.position.y - 24, 12, m.size.y + 48, "wood", 2); R(x + 2, m.position.y - 22, 1, m.size.y + 44, P("wood", 3))
	R(m.position.x - 8, m.position.y - 14, m.size.x + 16, m.size.y + 24, P("wood_dark", 0))
	cylh(m.position.x - 20, m.position.y - 26, m.size.x + 40, 13, "wood", 3); for k in 42: R(m.position.x + 1 + k * 6, m.position.y - 25, 2, 11, P("cloth_white", 2))
	for q in [Vector2(m.position.x - 16, m.position.y - 21), Vector2(m.end.x + 13, m.position.y - 21), Vector2(m.position.x - 16, m.end.y + 15), Vector2(m.end.x + 13, m.end.y + 15)]: rivet(q.x, q.y, "brass")
	for c in N:
		var up := lift != "" and bit(lift, c)
		for k in 4:
			var x := m.position.x + 2 + c * CW + k * 5
			if up: R(x + 2, m.position.y - 13, 2, fell() - m.position.y + 13, Color(P("shadow", 0), 0.5)); R(x, m.position.y - 13, 2, fell() - m.position.y + 13, P("cloth_white", 4))
			else: R(x, m.position.y - 13, 1, fell() - m.position.y + 13, P("cloth_white", 1))
func loom_front() -> void:
	## The cloth, the beater and the front beam it winds on to.
	for i in rows.size(): woven(rows[i], MAT.end.y - (i + 1) * row_h, row_h)
	R(MAT.position.x, MAT.end.y, MAT.size.x, 8, P(dye[0], 1)); for k in 42: R(MAT.position.x + 1 + k * 6, MAT.end.y + 1, 3, 6, P(dye[0], 2))
	cylh(MAT.position.x - 20, MAT.end.y + 8, MAT.size.x + 40, 14, "wood", 3)
	var by := lerpf(MAT.position.y - 4.0, fell(), ease_out(beat)); if beat > 0.0 or true: cylh(MAT.position.x - 12, by - 9, MAT.size.x + 24, 9, "wood_light", 3); for k in 36: R(MAT.position.x + 2 + k * 7, by, 2, 4, P("steel", 3))
static func ease_out(t: float) -> float: return sin(clampf(t, 0.0, 1.0) * PI)
func shuttle(x: float, y: float, held_up := false) -> void:
	shadow_e(x + 2, y + 5, 15, 3)
	poly(PackedVector2Array([Vector2(x - 18, y), Vector2(x - 9, y - 6), Vector2(x + 9, y - 6), Vector2(x + 18, y), Vector2(x + 9, y + 6), Vector2(x - 9, y + 6)]), P("wood_light", 0))
	poly(PackedVector2Array([Vector2(x - 16, y), Vector2(x - 8, y - 5), Vector2(x + 8, y - 5), Vector2(x + 16, y), Vector2(x + 8, y + 5), Vector2(x - 8, y + 5)]), P("wood_light", 4 if held_up else 3))
	R(x - 7, y - 3, 14, 6, P(dye[1], 1)); for k in 4: R(x - 6 + k * 4, y - 3, 2, 6, P(dye[1], 3))
	R(x - 15, y, 2, 1, P("steel", 4)); R(x + 13, y, 2, 1, P("steel", 4))
func home(left: bool) -> Vector2: return Vector2(MAT.position.x - 32 if left else MAT.end.x + 32, lane())
func shuttle_at() -> Vector2:
	if fly < 0.0: return home(from_left)
	return home(from_left).lerp(home(not from_left), fly)
func weft() -> void:
	## The thread the shuttle is laying behind it.
	if fly < 0.0: return
	var a := home(from_left); var b := shuttle_at(); line(Vector2(clampf(a.x, MAT.position.x, MAT.end.x), lane() + 1), Vector2(clampf(b.x, MAT.position.x, MAT.end.x), lane() + 1), 2, P(dye[1], 3))
func boxes() -> void:
	## The shelves the shuttle comes to rest on, one each side.
	for l in [true, false]: var h := home(l); blk(h.x - 21, h.y + 5, 42, 6, "brass", 3); R(h.x - 21, h.y + 11, 42, 2, Color(P("shadow", 0), 0.3))

func prize(c: Vector2) -> Vector2:
	## The mat off the loom, rolled out: its pattern, a border, a fringe at each end.
	var w := 156.0; var h := 88.0; shadow_r(c.x - w / 2.0 + 4, c.y - h / 2.0 + 5, w, h, 0.3); blk(c.x - w / 2.0, c.y - h / 2.0, w, h, dye[0], 2); R(c.x - w / 2.0 + 3, c.y - h / 2.0 + 3, w - 6, h - 6, P(dye[1], 3))
	var rh := (h - 12.0) / maxf(1.0, rows.size())
	for i in rows.size():
		var y := c.y + h / 2.0 - 6.0 - (i + 1) * rh
		cells(rows[i], c.x - w / 2.0 + 6, y, (w - 12.0) / 12.0, ceilf(rh))
		for k in 24: R(c.x - w / 2.0 + 7 + k * 6, y + (k % 2) * 2, 3, 1, Color(P("shadow", 0), 0.16))
	for k in 22:
		for sx in [c.x - w / 2.0 - 5, c.x + w / 2.0]: R(sx, c.y - h / 2.0 + 2 + k * 4, 5, 2, P("cloth_white", 3 - k % 2))
	return Vector2(w / 2.0, h / 2.0)
