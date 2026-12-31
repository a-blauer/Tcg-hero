class_name ShopBell
extends Control
## While you are under the shop (Dig): a small note at the top of the screen that somebody is waiting at the counter upstairs, and how long they still will.
## With a clerk at the counter there is nothing for you to do about it, and it stays away.
var hud; var show_k := 0.0; var word := ""; var left := 1.0; var n := 0
func _init(h) -> void: hud = h; mouse_filter = Control.MOUSE_FILTER_IGNORE; size = Vector2(170, 24); visible = false
func _who() -> Dictionary:
	var w = hud.world
	if w == null or w.dig == null or not w.dig.on() or G.state.is_empty() or G.clerk(): return {}
	if Net.client(): return Net.till
	return w.town.queue[0] if not w.town.queue.is_empty() and w.town.queue[0].get("ready", false) else {}
func _process(dt: float) -> void:
	var c := _who(); show_k = move_toward(show_k, 0.0 if c.is_empty() else 1.0, dt * 4.0)
	if not c.is_empty(): left = clampf(float(c.get("patience", 1.0)) / maxf(0.1, float(c.get("wait0", 1.0))), 0.0, 1.0); n = hud.world.town.queue.size() if not Net.client() else 1
	visible = show_k > 0.01 and hud.window == null and not hud.paused
	if visible: modulate.a = show_k; scale = hud.dock_box.scale; position = Vector2(320.0 - size.x * scale.x / 2.0, (4.0 if hud.world.boss == null or not is_instance_valid(hud.world.boss) else 46.0) - 10.0 * (1.0 - show_k)); queue_redraw()
func _draw() -> void:
	draw_style_box(UIKit.glass_box(6, 4), Rect2(Vector2.ZERO, size)); var t := Time.get_ticks_msec() / 1000.0; var sw := sin(t * 11.0) * 2.0 * clampf(1.4 - fmod(t, 2.2), 0.0, 1.0); var o := Vector2(12 + sw * 0.5, 5).round()
	for r in [[Rect2(3, 0, 2, 2), "8a5a1e"], [Rect2(2, 2, 4, 2), "f2c84b"], [Rect2(1, 4, 6, 4), "f2c84b"], [Rect2(1, 4, 2, 4), "ffe89a"], [Rect2(0, 8, 8, 2), "d39a2c"], [Rect2(3, 10, 2, 2), "8a5a1e"]]: draw_rect(Rect2(o + (r[0] as Rect2).position, (r[0] as Rect2).size), Color(String(r[1])))
	var f: Font = DB.fonts["Jersey10-Regular"]; draw_string(f, Vector2(26, 14), "A customer is waiting" if n <= 1 else "%d customers are waiting" % n, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, Color("fff0d0"))
	draw_rect(Rect2(26, 18, 134, 2), Color(0, 0, 0, 0.5)); draw_rect(Rect2(26, 18, roundf(134.0 * left), 2), Color("8af0a0") if left > 0.5 else (Color("ffd75a") if left > 0.25 else Color("ff7a6a")))
