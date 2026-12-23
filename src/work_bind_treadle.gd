class_name WorkBindTreadle
extends WorkBind
## The third Binder Bench: a treadle sewing machine. Hold to work the treadle; the needle sews where it stands and the leather runs under
## it, so the hand's part is to steer the cover left and right and keep the chalk line under the needle. Ease off for the tight bends.

const NEEDLE := Vector2(170, 150)
const TOP_V := 128.0            # the leather's speed, treadle hard down
const LEN := 430.0
var d := 0.0                    # how far has been sewn
var speed := 0.0
var steer := 0.0                # how far the cover has been pushed over
var seed0 := 0.0
var seam := []                  # [how far along, where the needle fell, how near] for each stitch
var good_px := 0.0
var bob := 0.0
var fresh := false

func begin() -> void:
	view = "top"; runs_on = true; hide = String(last_piece.get("hide", "")); steps = ["Hold to sew, and steer the line under the needle"]; hint = "Hold to sew. Steer the chalk line under the needle."
	if hide == "": pick()
	tool_note = "Sews by itself, %d covers per run. Slow down for the curves." % batch if batch > 1 else "Sews by itself. Slow down for the curves."
	seed0 = float(last_piece.get("seed0", rng.randf_range(0.0, 900.0))); steer = float(last_piece.get("steer", _line(0.0))); speed = float(last_piece.get("speed", 0.0)); seam = (last_piece.get("seam", []) as Array).duplicate(true); hold_on(last_piece)
	for s in seam: s[0] = float(s[0]) - LEN
func leave(c: Dictionary) -> void: c["seed0"] = seed0 + d; c["steer"] = steer; c["speed"] = speed; c["seam"] = seam.slice(-40); c["held"] = held; c["mouse"] = mouse; c["hide"] = hide

func _line(at: float) -> float:
	## Where the chalk line runs across the cover, `at` pixels along this piece: long curves, and a tight bend now and then.
	var x := (seed0 + at) / 100.0; return 34.0 * sin(x * 1.25) + 15.0 * sin(x * 2.9 + 0.7) + 12.0 * tanh(6.0 * sin(x * 0.83 + 2.0))
func miss() -> float: return _line(d) - steer
func tol() -> float: return 5.0 * ease

func tick(dt: float) -> void:
	speed = move_toward(speed, TOP_V if held else 0.0, dt * (190.0 if held else 330.0)); steer = lerpf(steer, clampf((NEEDLE.x - mouse.x) * 0.75, -78.0, 78.0) * -1.0, minf(1.0, dt * 11.0))
	if speed < 1.0:
		if d > 4.0: say("Hold to sew. Move left and right to steer.")
		return
	var was := d; d += speed * dt; bob += speed * dt / 8.0; var q := near(miss(), 0.0, tol(), 12.0); good_px += q * (d - was)
	if int(d / 7.0) > int(was / 7.0): seam.append([d, steer, q])
	if fmod(age, 0.1) < dt: Sfx.play("ratchet", 0.08 + 0.08 * speed / TOP_V)
	if q < 0.4: say("Off the line. Move %s, or slow down." % ("right" if miss() > 0.0 else "left"))
	else: say("Good. Keep the line under the needle.")
	if d >= LEN and ending < 0.0: mark("Seam", held_in(good_px, d)); wrap_up(0.05)

func paint() -> void:
	blk(10, 26, 316, 214, "wood", 2); R(14, 30, 308, 206, P("wood", 1)); for k in 9: R(14, 30 + k * 23, 308, 1, P("wood", 0))      # the machine's table
	var off := NEEDLE.x - steer                                                                         # the cover runs under the needle toward you, and side to side as it is steered
	var x0 := off - 96.0; R(x0 + 4, 30, 192, 206, Color(P("shadow", 0), 0.3)); R(x0, 30, 192, 206, P(hide, 2)); R(x0, 30, 1, 206, P(hide, 4)); R(x0 + 191, 30, 1, 206, P(hide, 0)); R(x0 + 1, 30, 1, 206, P(hide, 3))
	for k in 90: R(x0 + 4 + (k * 53) % 184, 31.0 + fposmod((k * 37) % 204 + d, 204.0), 1 + k % 2, 1, P(hide, 3 if k % 3 == 0 else 1))
	for k in 4:                                                                                          # where one cover ends and the next is joined on
		var yy := NEEDLE.y + d - LEN * float(k - 1); if yy > 34.0 and yy < 230.0: R(x0, yy, 192, 2, P(hide, 0)); R(x0, yy + 2, 192, 1, P(hide, 4))
	var y := NEEDLE.y
	while y > 32.0:
		var at := d + NEEDLE.y - y; if int(at / 5.0) % 3 != 2: R(off + _line(at) - 1.0, y - 5, 2, 5, P("ui_paper", 4))
		y -= 5.0
	var prev := Vector2.INF
	for s in seam:
		var p := Vector2(off + float(s[1]), NEEDLE.y + d - float(s[0]))
		if p.y > 234.0: prev = Vector2.INF; continue
		if prev != Vector2.INF: stitch(prev, p)
		R(p.x - 1, p.y - 1, 2, 2, P("ink", 0)); prev = p
	R(NEEDLE.x - tol(), 34, tol() * 2.0, NEEDLE.y - 46.0, Color(P("leaf", 4), 0.1))                       # the way ahead: the line should come down this strip
	# the machine's head, from above: a black iron arm lined in gold, its balance wheel, the foot and the needle
	shadow_r(NEEDLE.x + 6, NEEDLE.y - 16, 190, 40, 0.34); blk(NEEDLE.x + 12, NEEDLE.y - 24, 176, 34, "coal", 2); R(NEEDLE.x + 16, NEEDLE.y - 20, 168, 1, P("gold", 3)); R(NEEDLE.x + 16, NEEDLE.y + 5, 168, 1, P("gold", 3))
	for k in 5: var gx := NEEDLE.x + 40 + k * 26; ringm(gx, NEEDLE.y - 7, 6, 2, "gold", 3); R(gx + 8, NEEDLE.y - 8, 8, 2, P("gold", 2))
	ballm(NEEDLE.x + 12, NEEDLE.y - 7, 15, "coal", 2); ring(NEEDLE.x + 12, NEEDLE.y - 7, 12, 1, P("gold", 3))
	blk(NEEDLE.x + 186, NEEDLE.y - 34, 12, 54, "steel", 3); for k in 6: var wy := fposmod(bob * 9.0 + k * 9.0, 52.0); R(NEEDLE.x + 187, NEEDLE.y - 33 + wy, 10, 2, P("steel", 1))
	blk(NEEDLE.x - 9, NEEDLE.y - 9, 5, 20, "steel", 4); blk(NEEDLE.x + 5, NEEDLE.y - 9, 5, 20, "steel", 4); R(NEEDLE.x - 9, NEEDLE.y - 9, 19, 4, P("steel", 3))
	var up := absf(sin(bob * PI)); ballm(NEEDLE.x, NEEDLE.y - 1, 3, "steel", 4); R(NEEDLE.x, NEEDLE.y - 1, 1, 1 + int(3.0 * up), P("foam", 2))
	line(NEEDLE + Vector2(0, -4), NEEDLE + Vector2(12, -14), 1, P("cloth_white", 4))
	if absf(miss()) > tol() and held: arrow(NEEDLE + Vector2(14 if miss() > 0.0 else -14, 30), NEEDLE + Vector2(44 if miss() > 0.0 else -44, 30))
	if not held: cue_ring(NEEDLE, 16.0)
	bar_h(70, 250, 200, d / LEN, P("leaf", 4), "")
