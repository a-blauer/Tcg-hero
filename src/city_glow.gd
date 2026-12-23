class_name CityGlow
extends Node2D
## 0.92.0: Inkhaven's lit windows after dark. Every building in the city has a "lit" picture beside its day picture
## (assets/buildings/buildings_lit.png, cell for cell, and grand_hall_N_lit.png for the Grand Hall): only its window panes, glowing warm.
## CityGlow lays that picture over each building that is lit and fades it in as night falls (Lighting.lit_k, worked out from the shared
## clock, so a joiner sees what the host sees), and paints warm light into the light map over each lit pane (it is a light_painter): a
## tight pool on the pane, so it shows at its full colour in the dark, and a faint wider spill on the wall round it, fainter where many
## panes crowd one front, so a big front glows round each window and is not lit like day all over. By day the panes are dark glass,
## drawn in the day picture.

const WARM := Color(1.0, 0.74, 0.44)
var items := []                     # {s: the building, o: its lit picture, boxes: the panes [x, y, w, h] in the picture's own pixels, haze: the spill round each, lit: bool}
var k := 0.0                        # how far the night has come: 0 by day, 1 after dark

func _ready() -> void:
	add_to_group("light_painter")

static func lit_tex(id: String) -> Texture2D:
	## The lit picture of a building cell: the same place in buildings_lit.png as its day picture has in buildings.png.
	var key := "lit:" + id
	if not DB.tex.has(key):
		var m: Dictionary = DB.batlas[id]
		if m.has("fix") or m.has("props") or m.has("decor") or m.has("decor2") or m.has("decor3") or not ResourceLoader.exists("res://assets/buildings/buildings_lit.png"): DB.tex[key] = null
		else: DB.tex[key] = DB.atlas("buildings/buildings_lit", Rect2(int(m.x), int(m.y), int(m.w), int(m.h)))
	return DB.tex[key]

func add(s: Sprite2D, id: String, lit: bool) -> void:
	## A building from the atlas: its lit picture over it, and its panes for the light map.
	var o := Sprite2D.new(); o.name = "Lit"; o.centered = false; s.add_child(o)
	var it := {"s": s, "o": o, "boxes": [], "haze": [], "lit": lit}; items.append(it); retex(s, id)

func add_file(s: Sprite2D, path: String, lit: bool) -> void:
	## A building drawn as a picture of its own (the Grand Hall): its lit picture is the file beside it, "<path>_lit".
	var o := Sprite2D.new(); o.name = "Lit"; o.centered = false; s.add_child(o)
	var it := {"s": s, "o": o, "boxes": [], "haze": [], "lit": lit, "path": ""}; items.append(it); refile(s, path)

func _find(s: Sprite2D) -> Dictionary:
	for it in items:
		if it.s == s: return it
	return {}

func retex(s: Sprite2D, id: String, lit = null) -> void:
	## The building now shows another picture (a property set up as a works, the shop grown): its lit picture and panes follow.
	var it := _find(s)
	if it.is_empty() or not DB.batlas.has(id): return
	var o: Sprite2D = it.o; o.texture = lit_tex(id); o.offset = s.offset
	it.boxes = (DB.batlas[id].get("glass", []) as Array).duplicate(); it.haze = _haze(it.boxes)
	if lit != null: it.lit = bool(lit)

func refile(s: Sprite2D, path: String) -> void:
	var it := _find(s)
	if it.is_empty() or String(it.get("path", "")) == path: return
	it.path = path; var o: Sprite2D = it.o; var lp := "res://assets/" + path + "_lit.png"
	o.texture = DB.t(path + "_lit") if ResourceLoader.exists(lp) else null; o.offset = s.offset
	it.boxes = _blocks(o.texture.get_image()) if o.texture != null else []
	it.haze = _haze(it.boxes)

static func _blocks(img: Image) -> Array:
	## The lit part of a picture of its own, in squares of 8 pixels: each square with lit panes in it counts as one pane.
	var out := []
	if img == null: return out
	if img.is_compressed(): img.decompress()
	for by in range(0, img.get_height(), 8):
		for bx in range(0, img.get_width(), 8):
			var r := img.get_region(Rect2i(bx, by, mini(8, img.get_width() - bx), mini(8, img.get_height() - by))).get_used_rect()
			if r.size.x > 0: out.append([bx + r.position.x, by + r.position.y, r.size.x, r.size.y])
	return out

static func _haze(boxes: Array) -> Array:
	## How strong the spill round each pane is: full round a cottage's few windows, less the more panes stand close round it.
	var r := []
	for b in boxes: r.append(Rect2(float(b[0]) - 8.0, float(b[1]) - 8.0, float(b[2]) + 16.0, float(b[3]) + 16.0))
	var out := []
	for i in r.size():
		var n := 0
		for j in r.size():
			if i != j and (r[i] as Rect2).intersects(r[j]): n += 1
		out.append(0.5 / (1.0 + 0.5 * n))
	return out

func set_lit(s: Sprite2D, lit: bool) -> void:
	var it := _find(s)
	if not it.is_empty(): it.lit = lit

func _process(_dt: float) -> void:
	k = Lighting.me.lit_k if Lighting.me != null else 0.0
	for it in items:
		var o: Sprite2D = it.o
		if not is_instance_valid(o): continue
		o.visible = bool(it.lit) and k > 0.01 and o.texture != null
		o.modulate.a = k

func paint_light(c: CanvasItem) -> void:
	## Lighting calls this while it draws its light map (world coordinates, added): a soft warm pool over every lit pane on screen.
	if k <= 0.01 or Lighting.me == null: return
	var fall: Texture2D = Lighting.me.falloff; var view: Rect2 = Lighting.me._view_rect(170.0)      # big buildings: the foot can be well below the screen while the windows show
	var col := Color(WARM.r * 0.95 * k, WARM.g * 0.95 * k, WARM.b * 0.95 * k)
	for it in items:
		if not bool(it.lit): continue
		var s: Sprite2D = it.s
		if not is_instance_valid(s) or not s.is_visible_in_tree(): continue
		var base: Vector2 = s.global_position + s.offset
		if not view.has_point(s.global_position): continue
		var hz: Array = it.get("haze", [])
		for i in it.boxes.size():
			var b: Array = it.boxes[i]
			var mid := base + Vector2(float(b[0]) + float(b[2]) / 2.0, float(b[1]) + float(b[3]) / 2.0)
			var tight := Vector2(float(b[2]) * 2.5 + 2.0, float(b[3]) * 2.5 + 2.0)
			c.draw_texture_rect(fall, Rect2(mid - tight / 2.0, tight), false, col)
			var h: float = float(hz[i]) if i < hz.size() else 0.2
			var size := Vector2(float(b[2]) + 20.0, float(b[3]) + 20.0)
			c.draw_texture_rect(fall, Rect2(mid - size / 2.0, size), false, Color(col.r * h, col.g * h, col.b * h))
