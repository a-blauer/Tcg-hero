class_name StationView
extends Control
## 1.18.0: a station as it stands in the shop: its corner of the room, with the wall and the floor in the finish you chose, a lamp and a few things on the
## wall, and whoever works there beside it. It took the place of a small picture in the middle of a big dark box. zoom 2 shows it twice as large.
var b := {}
var zoom := 1.0
var line := 0.0                 # the row the wall meets the floor on, in the room's own pixels
var seated: Array = []          # people sitting at it: [look, hue, seat]
var worker: Variant = null
var bare := false               # without the things on the wall
var _t := 0.0
var _fr := 0
const HANG := {"paper_mill": ["c_rolls", "pegs"], "ink_vat": ["c_shelf", "sconce_lit"], "card_press": ["c_notes", "sconce_lit"], "card_cutter": ["pegs", "sconce_lit"], "smelter": ["pegs", ""], "kitchen": ["c_mugs", "pegs"], "loom": ["c_shelf", "sconce_lit"], "tannery": ["pegs", "sconce_lit"],
	"alchemist": ["c_shelf", "sconce_lit"], "mail_desk": ["c_notes", "sconce_lit"], "pack_sealer": ["c_poster0", "sconce_lit"], "restoration_table": ["frame1", "sconce_lit"], "sleeve_cutter": ["pegs", "sconce_lit"], "binder_bench": ["c_shelf", "sconce_lit"], "mat_loom": ["c_poster2", "sconce_lit"],
	"storehouse": ["c_boxes", ""], "cottage": ["pegs", "c_mugs"], "townhouse": ["c_mugs", "win_high"], "training_yard": ["c_poster1", "sconce_lit"], "tavern": ["frame0", "frame3"], "craft_table": ["pegs", "sconce_lit"], "master_press": ["frame2", "sconce_lit"]}

func _init(building: Dictionary, sz: Vector2, z := 1.0) -> void:
	b = building; zoom = z; custom_minimum_size = sz; size = sz; clip_contents = true; texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST; mouse_filter = Control.MOUSE_FILTER_PASS; ShopRoom.load_pieces()
func room() -> String:
	if spot() != "": return "back" if Decor.room_of(String(b.type), int(b.get("tx", 0)), int(b.get("ty", 0))) == "back" else "front"
	return "up" if String(b.type) == "craft_table" else ("front" if DB.side_of(String(b.type)) == "front" else "back")
func spot() -> String: return Decor.spot(String(b.type)) if Decor.is_decor(String(b.type)) else ""      # a decoration: whether it stands, lies or hangs
func _ready() -> void:
	## The people in it: sprites of their own, so each can wear their own colors.
	var w := size / zoom; line = clampf(maxf(floorf(w.y * 0.56) if w.y < 74.0 else w.y - 32.0, _pic().get_height() - 12.0), 0.0, w.y - 12.0)      # a tall one stands lower, so its top is not cut off
	if worker != null: _stand(int(worker.look), float(worker.hue), Vector2(foot().x + _pic().get_width() / 2.0 + 9.0, foot().y + 1.0), 0, true, "actors/villager_" + String(DB.VILLAGERS[int(worker.look) % DB.VILLAGERS.size()]))
	for s in seated:
		var path := "actors/villager_" + String(DB.TOWNSFOLK[int(s[0]) % DB.TOWNSFOLK.size()]); var st: Array = Town.seated_tex(path); var row: Array = Town.SEATS[0][int(s[2]) / 2]; var right: bool = int(s[2]) % 2 == 1; var r := TextureRect.new(); r.texture = st[0]; r.flip_h = right; r.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST; r.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var tl := foot() - Vector2(_pic().get_width() / 2.0, _pic().get_height() - 1.0); var hip: Vector2 = st[1]; r.scale = Vector2(zoom, zoom); r.position = ((tl + Vector2(float(row[1 if right else 0]), float(row[2])) - (Vector2(32.0 - hip.x, hip.y) if right else hip)) * zoom).round(); Looks.vary(r, path, float(s[1])); add_child(r)
func _stand(_look: int, hue: float, at: Vector2, row: int, flip: bool, path: String) -> void:
	var a := AtlasTexture.new(); a.atlas = DB.t(path); a.region = Rect2(0, row * 40, 32, 40); var r := TextureRect.new(); r.texture = a; r.flip_h = flip; r.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST; r.mouse_filter = Control.MOUSE_FILTER_IGNORE; r.scale = Vector2(zoom, zoom); r.position = ((at - Vector2(16, 38)) * zoom).round(); Looks.vary(r, path, hue); add_child(r)
func foot() -> Vector2:
	## Where the middle of its foot stands.
	var w := size / zoom; var h := float(_pic().get_height())
	match spot():
		"rug": return Vector2(floorf(w.x / 2.0), minf(w.y - 3.0, floorf((line + w.y + h) / 2.0) - 1.0))
		"wall", "window": return Vector2(floorf(w.x / 2.0), floorf(line - (ShopRoom.WALL_H - h) / 2.0) - 1.0)
		"over": return Vector2(floorf(w.x / 2.0), h + 2.0)
	return Vector2(floorf(w.x / 2.0) - (12.0 if worker != null else 0.0), minf(w.y - 5.0, line + 15.0))
func _pic() -> Texture2D: return DB.fixture_tex(String(b.type), 0, int(b.get("lvl", 1)), _fr)
func _process(dt: float) -> void:
	if worker == null or not b.get("on", true): return
	var n := DB.frames(String(b.type), int(b.get("lvl", 1)))
	if n < 2: return
	_t += dt
	if _t > 0.14: _t = 0.0; _fr = (_fr + 1) % n; queue_redraw()
func _draw() -> void:
	var w := size / zoom; var rm := room(); draw_set_transform(Vector2.ZERO, 0.0, Vector2(zoom, zoom)); var a: Array = ShopRoom.fin_at.walls[ShopRoom.finish_of(rm, "wall")]; var top := line - ShopRoom.WALL_H; var x := 0.0
	if top > 0.0: draw_rect(Rect2(0, 0, w.x, top), Color("4a3a30")); draw_rect(Rect2(0, top - 1, w.x, 1), UIKit.NIGHT); draw_rect(Rect2(0, top - 2, w.x, 1), Color("bcac97"))
	while x < w.x: draw_texture_rect_region(ShopRoom.fin_tex, Rect2(x, top, 16, ShopRoom.WALL_H), Rect2(float(a[0]), float(a[1]), 16, ShopRoom.WALL_H)); x += 16.0
	var fl := ShopRoom.finish_of(rm, "floor"); var y := line
	while y < w.y:
		x = 0.0
		while x < w.x:
			if fl != "": var f: Array = ShopRoom.fin_at.floors[fl]; draw_texture_rect_region(ShopRoom.fin_tex, Rect2(x, y, 32, 32), Rect2(float(f[0]), float(f[1]), 32, 32))
			else: draw_texture_rect_region(DB.t("world/ground"), Rect2(x, y, 32, 32), Rect2(DB.ground_order.find("planks" if rm != "back" else "workfloor") * 128 + int(x) % 128, int(y - line) % 128, 32, 32))
			x += 32.0
		y += 32.0
	draw_rect(Rect2(0, line, w.x, 1), Color(0.08, 0.05, 0.1, 0.5)); draw_rect(Rect2(0, line + 1, w.x, 2), Color(0.08, 0.05, 0.1, 0.2))
	var p := _pic(); var ft := foot(); var hw := p.get_width() / 2.0
	if not bare and not spot() in ["wall", "window", "over"]:
		var hung: Array = HANG.get(String(b.type), ["frame0", "sconce_lit"]); var side := (w.x / 2.0 - hw) / 2.0
		for k in 2: if String(hung[k]) != "": _hang(String(hung[k]), ft.x - hw - side * 0.9 if k == 0 else ft.x + hw + (34.0 if worker != null else side * 0.9), top)
	if not spot() in ["rug", "wall", "window", "over"]:
		for k in 3: draw_rect(Rect2(ft.x - hw + 1 + k * 2, ft.y - 1 + k, p.get_width() - 2 - k * 4, 1), Color(0.06, 0.03, 0.08, 0.34 - k * 0.08))
	draw_texture(p, (ft - Vector2(hw, p.get_height() - 1.0)).round(), DB.TINTS[int(b.get("tint", 0)) % DB.TINTS.size()][1])
	for k in 4: draw_rect(Rect2(0, k, w.x, 1), Color(0.06, 0.03, 0.08, 0.36 - k * 0.09)); draw_rect(Rect2(k, 0, 1, w.y), Color(0.06, 0.03, 0.08, 0.24 - k * 0.06)); draw_rect(Rect2(w.x - 1 - k, 0, 1, w.y), Color(0.06, 0.03, 0.08, 0.24 - k * 0.06))
func _hang(nm: String, cx: float, top: float) -> void:
	## A thing on the wall, its middle at cx.
	if not ShopRoom.at.has(nm): return
	var a: Array = ShopRoom.at[nm]; var standing: bool = nm in ["c_rolls", "c_boxes", "c_crate", "c_plant", "chest", "case", "c_cat"]
	if cx - float(a[2]) / 2.0 < 1.0 or cx + float(a[2]) / 2.0 > size.x / zoom - 1.0: return
	draw_texture_rect_region(ShopRoom.tex, Rect2(roundf(cx - float(a[2]) / 2.0), roundf(line + 5.0 - float(a[3])) if standing else roundf(maxf(3.0, top + 7.0)), float(a[2]), float(a[3])), Rect2(float(a[0]), float(a[1]), float(a[2]), float(a[3])))
static func framed(building: Dictionary, sz: Vector2, z := 1.0) -> PanelContainer:
	## The same in a sunk frame, for a plate or a page.
	var pc := PanelContainer.new(); pc.add_theme_stylebox_override("panel", UIKit.sunk_box(Color("1f150e"), UIKit.NIGHT, 2, 2)); pc.custom_minimum_size = sz; var v := StationView.new(building, sz - Vector2(4, 4), z); pc.add_child(v); return pc
