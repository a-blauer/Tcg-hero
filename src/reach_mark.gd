class_name ReachMark
extends Node2D
## 1.10.0: what your next swing would gather. The tree, rock or plant you are facing, if it is near enough to strike, gets a bright edge, and over it the
## icon of what it gives. Nothing else on the land is marked, and nothing that can't be gathered ever is. Put away while an enemy is close.
const RIM := Color("fff0b4")
const WORDS := {"axe": "Click to chop", "pick": "Click to mine", "": "Click to pick"}
var w; var on_i := -1; var t := 0.0; var up := 0.0; var rims: Array = []; var tick_t := 0.0
static var _flat: ShaderMaterial

static func flat() -> ShaderMaterial:
	if _flat == null:
		var sh := Shader.new(); sh.code = "shader_type canvas_item;\nrender_mode unshaded;\nuniform vec4 col : source_color;\nvoid fragment() { COLOR = vec4(col.rgb, texture(TEXTURE, UV).a * col.a); }"
		_flat = ShaderMaterial.new(); _flat.shader = sh; _flat.set_shader_parameter("col", RIM)
	return _flat

func _ready() -> void: z_index = 40

func _process(dt: float) -> void:
	t += dt; tick_t -= dt; up = move_toward(up, 1.0 if on_i >= 0 else 0.0, dt * 9.0)
	if tick_t <= 0.0: tick_t = 0.06; _look()
	if on_i >= 0 and not w.prop_at.has(on_i): _take(-1)
	queue_redraw()

func _look() -> void:
	var p: Player = w.player; var j := -1
	if p != null and not p.dead and not (w.hud != null and w.hud.blocking()) and not _fight(p): j = w.prop_index(p.position + Vector2(0, -6), p.aim, 22.0, 0.9)
	if j != on_i: _take(j)

func _fight(p: Player) -> bool:
	for c in w.creatures: if is_instance_valid(c) and c.state != Creature.S_DEAD and c.is_foe and c.aggro and p.position.distance_to(c.position) < 120.0: return true
	return false

func _take(j: int) -> void:
	for r in rims: if is_instance_valid(r): r.queue_free()
	rims.clear(); on_i = j
	if j < 0: return
	var q: Dictionary = w.prop_at[j]; var n = q.node
	if n == null or not is_instance_valid(n) or not n is Sprite2D: return
	for o in [Vector2(1, 0), Vector2(-1, 0), Vector2(0, 1), Vector2(0, -1)]:
		var r := Sprite2D.new(); r.texture = n.texture; r.centered = n.centered; r.offset = n.offset; r.flip_h = n.flip_h; r.position = o; r.material = flat(); r.show_behind_parent = true; r.set_meta("rim", true); n.add_child(r); rims.append(r)

func _draw() -> void:
	if on_i < 0 or up <= 0.0 or not w.prop_at.has(on_i): return
	var q: Dictionary = w.prop_at[on_i]; var m: Dictionary = DB.props[q.id]; var kind := String(m.harvest); var icon := "gold" if kind == "loot" else ("essence" if kind == "soul" else kind)
	var at := Vector2(int(q.tx) * 16 + 8, int(q.ty) * 16 + 13 - minf(float(m.h) + 9.0, 44.0) - sin(t * 3.2) * 1.2 - (1.0 - up) * 4.0).round()
	if absf(at.x - w.player.position.x) < 22.0 and w.player.position.y > at.y and w.player.position.y - at.y < 48.0: at.y = roundf(w.player.position.y - 48.0)      # never over the hero's own face
	draw_set_transform(at, 0.0, Vector2.ONE); var a := up
	draw_rect(Rect2(-10, -10, 20, 20), Color(UIKit.NIGHT, 0.78 * a)); draw_rect(Rect2(-11, -9, 1, 18), Color(UIKit.NIGHT, 0.78 * a)); draw_rect(Rect2(10, -9, 1, 18), Color(UIKit.NIGHT, 0.78 * a))
	draw_rect(Rect2(-10, -10, 20, 1), Color(RIM, 0.8 * a)); draw_rect(Rect2(-10, 9, 20, 1), Color(RIM, 0.35 * a)); draw_rect(Rect2(-2, 10, 5, 1), Color(UIKit.NIGHT, 0.78 * a)); draw_rect(Rect2(-1, 11, 3, 1), Color(UIKit.NIGHT, 0.78 * a))
	var tex := DB.icon(icon); if tex != null: draw_texture(tex, Vector2(-8, -8), Color(1, 1, 1, a))
	if int(G.state.stats.get("gathered", 0)) < 12:                    # said in words until you have done it a few times
		var f: Font = DB.fonts["Jersey10-Regular"]; var s := String(WORDS.get(String(Player.TOOL_FOR.get(kind, "")), WORDS[""])); var tw := f.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x
		draw_string_outline(f, Vector2(-roundf(tw / 2.0), -14), s, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, 4, Color(UIKit.NIGHT, a)); draw_string(f, Vector2(-roundf(tw / 2.0), -14), s, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, Color(RIM, a))
