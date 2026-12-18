class_name Sleep
extends Control
## The night: the screen goes dark, the clock jumps to 6 in the morning, and you are told what day it is and what the night cost.

var hud
var late := false               # you did not go to bed: it is 2 am and you have dropped where you stood
var t := 0.0
var done := false
var out := {}
const LEN := 3.8

func _ready() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT); process_mode = Node.PROCESS_MODE_ALWAYS; mouse_filter = Control.MOUSE_FILTER_STOP
	get_tree().paused = true; Sfx.play("ui_close", 0.5)

func _process(dt: float) -> void:
	t += dt
	if t >= LEN * 0.42 and not done: done = true; out = hud.world.bed(late); Sfx.play("ui_open", 0.5)
	if t >= LEN: get_tree().paused = false; hud.world.sleeping = false; queue_free(); return
	queue_redraw()

const STARS := [[38, 40], [96, 22], [150, 64], [210, 30], [262, 82], [318, 18], [372, 58], [430, 26], [488, 74], [540, 36], [600, 60], [70, 110], [182, 120],
	[250, 140], [408, 112], [470, 132], [566, 118], [624, 96], [20, 150], [130, 160], [520, 160], [350, 96]]

func _draw() -> void:
	## 0.92.0: the night as a picture on whole pixels in palette colours: a deep sky, stars that twinkle, a crescent moon; the words under it.
	var a: float = clampf(minf(t, LEN - t) / 0.55, 0.0, 1.0); draw_rect(Rect2(0, 0, 640, 360), Color(Color("141019"), a))
	draw_rect(Rect2(0, 200, 640, 160), Color(Color("1f1a28"), a)); draw_rect(Rect2(0, 260, 640, 100), Color(Color("23202b"), a))
	for i in STARS.size():
		var tw := 0.45 + 0.55 * absf(sin(t * 1.7 + i * 1.3)); var st: Array = STARS[i]
		draw_rect(Rect2(st[0], st[1], 1, 1), Color(Color("d0deff"), a * tw))
		if i % 4 == 0: draw_rect(Rect2(st[0] - 1, st[1], 3, 1), Color(Color("a8c0ff"), a * tw * 0.6)); draw_rect(Rect2(st[0], st[1] - 1, 1, 3), Color(Color("a8c0ff"), a * tw * 0.6))
	for dy in range(-13, 14):                                          # the moon: a disc with a smaller one taken out of its right side
		for dx in range(-13, 14):
			var inside := dx * dx + dy * dy <= 169; var bite := (dx - 6) * (dx - 6) + (dy + 3) * (dy + 3) <= 121
			if inside and not bite: draw_rect(Rect2(512 + dx, 70 + dy, 1, 1), Color(Color("f9f5fd") if dx + dy < -6 else (Color("e6e2da") if dx + dy < 4 else Color("b3afa8")), a))
	var f: Font = DB.fonts["Jersey15-Regular"]; var f2: Font = DB.fonts["Jersey10-Regular"]
	if not done:
		var words := "You fall asleep on your feet." if late else "Good night."
		draw_string(f, Vector2(0, 176), words, HORIZONTAL_ALIGNMENT_CENTER, 640, 32, Color(Color("d0deff"), a)); return
	draw_string(f, Vector2(0, 166), "Day %d" % int(G.state.day), HORIZONTAL_ALIGNMENT_CENTER, 640, 32, Color(Color("fec665"), a))
	var line := "%s. The shop is %s." % [G.clock_text(DB.DAY_START), "open" if G.state.get("shop_open", false) else "closed: flip the door sign to open"]
	draw_string(f2, Vector2(0, 190), line, HORIZONTAL_ALIGNMENT_CENTER, 640, 16, Color(Color("e6e2da"), a))
	if out.get("home", false): draw_string(f2, Vector2(0, 208), "The night blimp brought you home." + (" It cost %s gold." % Coin.s(int(out.fare)) if int(out.get("fare", 0)) > 0 else ""), HORIZONTAL_ALIGNMENT_CENTER, 640, 16, Color(Color("f0c187"), a))
