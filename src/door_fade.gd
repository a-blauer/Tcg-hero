class_name DoorFade
extends ColorRect
## Through a door, up a ladder, down the stairs: the picture goes dark for a moment and comes back on the other side. (It used to jump, with one empty picture between
## the two places while the view and the light caught up.) What is on the screen itself, the health and the goal and the bar, stays lit.
## Only what the player does himself goes through here. The functions that put the hero somewhere (World.enter_shop, enter_house, leave, Dig.go_down) still do it at once.
const IN := 0.13; const HOLD := 0.10; const OUT := 0.26
static var one: DoorFade = null; static var at_once := false      # (the tests go through doors at once)
var shut := true                   # nobody walks until the other side is there
static func busy() -> bool: return is_instance_valid(one) and one.shut
static func go(world, through: Callable, hold := HOLD, dims := IN) -> void:
	if busy(): return
	if at_once or world.hud == null: through.call(); return
	if is_instance_valid(one): one.queue_free()
	var f := DoorFade.new(); one = f; f.color = Color(UIKit.NIGHT, 0.0); f.mouse_filter = Control.MOUSE_FILTER_IGNORE; f.z_index = -1; var root: Control = world.hud.root
	root.add_child(f); root.move_child(f, 0); f.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var tw := f.create_tween(); tw.tween_property(f, "color:a", 1.0, dims); tw.tween_callback(through); tw.tween_interval(hold)
	tw.tween_callback(func(): f.shut = false); tw.tween_property(f, "color:a", 0.0, OUT); tw.tween_callback(f.queue_free)
