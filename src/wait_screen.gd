class_name WaitScreen
extends Control
## 1.26.0: waiting for the shop to open. The shop goes dim, the hands of a clock run round to 2 in the afternoon, and the staff have worked all the while (Game.skip_to).
var hud
var t := 0.0
var done := false
var from := 0.0
const LEN := 2.6
const TURN := [0.45, 1.9]        # when the hands start and stop
const AT := Vector2(320, 158)
const R := 58.0

func _ready() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT); process_mode = Node.PROCESS_MODE_ALWAYS; mouse_filter = Control.MOUSE_FILTER_STOP; theme = DB.theme; from = G.hour(); get_tree().paused = true; Sfx.play("ui_close", 0.5)
func _process(dt: float) -> void:
	t += minf(dt, 0.05)                                                # (the morning is worked through in one frame: that frame does not count)
	if t >= TURN[0] and not done: done = true; G.skip_to(DB.SHOP_OPEN); Sfx.play("ratchet", 0.6)
	if t >= LEN: get_tree().paused = false; hud.world.sleeping = false; queue_free(); return
	queue_redraw()
func _draw() -> void:
	var a := clampf(minf(t / 0.35, (LEN - t) / 0.4), 0.0, 1.0); var k := smoothstep(0.0, 1.0, clampf((t - TURN[0]) / (TURN[1] - TURN[0]), 0.0, 1.0)); var h := lerpf(from, DB.SHOP_OPEN, k); var ci := get_canvas_item(); var f: Font = DB.fonts["Jersey15-Regular"]; var f2: Font = DB.fonts["Jersey10-Regular"]
	draw_rect(Rect2(0, 0, 640, 360), Color(0.06, 0.05, 0.10, 0.9 * a))
	if a < 1.0: draw_set_transform(Vector2(0, roundf((1.0 - a) * 10.0)))
	FxDraw.disc(ci, AT + Vector2(0, 4), int(R) + 6, int(R) + 6, Color(0, 0, 0, 0.4 * a)); FxDraw.disc(ci, AT, int(R) + 6, int(R) + 6, Color(UIKit.NIGHT, a)); FxDraw.disc(ci, AT, int(R) + 4, int(R) + 4, Color(Color("825106"), a)); FxDraw.disc(ci, AT - Vector2(0, 1), int(R) + 2, int(R) + 2, Color(Color("d9a441"), a)); FxDraw.disc(ci, AT, int(R) - 1, int(R) - 1, Color(UIKit.NIGHT, a)); FxDraw.disc(ci, AT, int(R) - 2, int(R) - 2, Color(UIKit.PAPER_HI, a))
	var fr := DB.SHOP_OPEN / 12.0 * TAU - TAU / 4.0; var to := DB.SHOP_CLOSE / 12.0 * TAU - TAU / 4.0      # the hours the shop is open, in green round the edge
	for i in 60:
		var g := lerpf(fr, to, i / 59.0); draw_rect(Rect2((AT + Vector2.RIGHT.rotated(g) * (R - 7.0)).round() - Vector2(2, 2), Vector2(4, 4)), Color(Color("7fbf5f"), a))
	for i in 12:
		var g := i * TAU / 12.0; var big: bool = i % 3 == 0; var p := (AT + Vector2.RIGHT.rotated(g) * (R - 7.0)).round(); var z := 4.0 if big else 2.0; draw_rect(Rect2(p - Vector2(z, z) / 2.0, Vector2(z, z)), Color(UIKit.INK, a))
	_hand(fmod(h, 1.0) * TAU, R - 16.0, 2.0, Color(UIKit.INK, a)); _hand(h / 12.0 * TAU, R - 30.0, 4.0, Color(Color("9a2f28"), a)); FxDraw.disc(ci, AT, 4, 4, Color(UIKit.INK, a))
	draw_string_outline(f, Vector2(0, 254), G.clock_text(h), HORIZONTAL_ALIGNMENT_CENTER, 640, 30, 6, Color(0.05, 0.04, 0.08, a)); draw_string(f, Vector2(0, 254), G.clock_text(h), HORIZONTAL_ALIGNMENT_CENTER, 640, 30, Color(1, 0.88, 0.58, a))
	draw_string(f2, Vector2(0, 278), "The shop is open." if k >= 1.0 else "Waiting for the shop to open", HORIZONTAL_ALIGNMENT_CENTER, 640, 17, Color(0.98, 0.95, 0.87, a)); draw_set_transform(Vector2.ZERO)
func _hand(ang: float, l: float, w: float, col: Color) -> void:
	## A hand of the clock, in whole pixels; 0 points up.
	var d := Vector2.UP.rotated(ang)
	for i in int(l): draw_rect(Rect2((AT + d * i - Vector2(w, w) / 2.0).round(), Vector2(w, w)), col)
