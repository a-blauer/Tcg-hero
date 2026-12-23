class_name YardTouch
extends Control
## The practice yard on a phone or a tablet: a stick under the left thumb, three buttons under the right, and the abilities pressed on their bar. It
## comes up at the first touch. The hero aims at whoever is nearest, or the way they are walking.
const STICK := Vector2(62, 288)
const REACH := 34.0
var yard: Yard
var on := false
var held := {}                       # finger -> what it is on: "stick", an action, or "" (nothing of ours)
var tilt := Vector2.ZERO
var walk := Vector2.RIGHT

func _ready() -> void: set_anchors_preset(Control.PRESET_FULL_RECT); mouse_filter = Control.MOUSE_FILTER_IGNORE
func edge() -> float: return 640.0 - (Yard.WIDE if yard.panel.open else 0.0)
func buttons() -> Array: return [["attack", Vector2(edge() - 40, 286), 28.0, "Attack"], ["special", Vector2(edge() - 96, 306), 20.0, "Special"], ["dash", Vector2(edge() - 36, 232), 20.0, "Dash"]]
func _wake() -> void:
	on = true; yard.panel.help.visible = false; yard.get_parent().cursor.visible = false
	for a in ["attack", "special"]:                                   # a finger on the glass also counts as the mouse: that is for the panel, not for swinging
		for e in InputMap.action_get_events(a): if e is InputEventMouseButton: InputMap.action_erase_event(a, e)
func _input(e: InputEvent) -> void:
	if e is InputEventScreenTouch:
		if not on: _wake()
		if e.pressed:
			held[e.index] = _under(e.position)
			if held[e.index] == "stick": _lean(e.position)
			elif held[e.index] != "": Input.action_press(held[e.index])
		else:
			var h := String(held.get(e.index, "")); held.erase(e.index)
			if h == "stick": tilt = Vector2.ZERO; _walk()
			elif h != "": Input.action_release(h)
		queue_redraw()
	elif e is InputEventScreenDrag and held.get(e.index, "") == "stick": _lean(e.position); queue_redraw()
func _under(at: Vector2) -> String:
	if yard.panel.open and at.x > edge(): return ""
	for b in buttons(): if at.distance_to(b[1]) < float(b[2]) + 6.0: return String(b[0])
	for i in yard.hud.skill_icons.size(): if (yard.hud.skill_icons[i] as Control).get_global_rect().grow(3.0).has_point(at): return "skill%d" % (i + 1)
	return "stick" if at.x < 190.0 and at.y > 170.0 else ""
func _lean(at: Vector2) -> void: tilt = ((at - STICK) / REACH).limit_length(1.0); _walk()
func _walk() -> void:
	for q in [["move_left", -tilt.x], ["move_right", tilt.x], ["move_up", -tilt.y], ["move_down", tilt.y]]:
		if float(q[1]) > 0.2: Input.action_press(q[0], float(q[1]))
		else: Input.action_release(q[0])
func _physics_process(_dt: float) -> void:
	if not on: return
	if tilt.length() > 0.3: walk = tilt.normalized()
	var best = null; var bd := 190.0
	for c in yard.world.creatures:
		if is_instance_valid(c) and c.state != Creature.S_DEAD and c.position.distance_to(yard.p.position) < bd: bd = c.position.distance_to(yard.p.position); best = c
	yard.p.auto_aim = (best.position - yard.p.position).normalized() if best != null else walk
func _draw() -> void:
	if not on: return
	var f: Font = DB.fonts["Jersey10-Regular"]; draw_circle(STICK, REACH + 6.0, Color(0.09, 0.05, 0.08, 0.42)); draw_arc(STICK, REACH + 6.0, 0.0, TAU, 40, Color(0.96, 0.9, 0.78, 0.55), 1.0); draw_circle(STICK + tilt * REACH, 15.0, Color(0.96, 0.9, 0.78, 0.75))
	for b in buttons():
		var down: bool = held.values().has(b[0]); draw_circle(b[1], float(b[2]), Color(0.75, 0.55, 0.12, 0.85) if down else Color(0.09, 0.05, 0.08, 0.55)); draw_arc(b[1], float(b[2]), 0.0, TAU, 40, Color(0.96, 0.9, 0.78, 0.7), 1.0)
		draw_string(f, b[1] + Vector2(-30, 5), String(b[3]), HORIZONTAL_ALIGNMENT_CENTER, 60, 14, Color("f6ecd2"))
