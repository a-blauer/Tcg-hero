class_name CardPic
extends RefCounted
## 0.92.0: the new creature pictures and field models (the lead's spec: /home/claude/ag/art/CARD_SPEC.md).
##   assets/card_art/<id>.png: one composed picture per form, stacked top to bottom, each at the size its card shows it, 1:1:
##     rows 0-2 (Common, Uncommon, Rare) 124 x 100, row 3 (Epic) 134 x 104, row 4 (Mythic, the whole face) 134 x 224.
##     data/card_art.json {"<id>": {"focus": [[x, y] per row]}}: the face or the action, where small views crop round it.
##   assets/creatures_field/<id>.png: the creature standing on the card-game table, 5 rows (forms) of 6 frames, 80 x 64 cells,
##     feet on row 61, facing right (the rival's side is drawn mirrored). data/field.json {"<id>": {"box", "eye", "hit"}}.
## A species without its files yet keeps the older drawing (CardArt, DB.draw_creature): the game works at every step of the merge.
## A smaller view shows the whole picture shrunk to its size (0.92.8); a view as big as the card window or bigger shows it 1:1.

const ROWS := [Rect2(0, 0, 124, 100), Rect2(0, 100, 124, 100), Rect2(0, 200, 124, 100), Rect2(0, 300, 134, 104), Rect2(0, 404, 134, 224)]
const CELL := Vector2(80, 64)              # one field-model frame
const FOOT := 61.0                          # the row its feet stand on
## The frames of a field model, and the world-sheet frames the table used to ask for (0 idle, 1 breath, 6 wind-up, 7 strike, 8 hurt).
const IDLE_A := 0
const IDLE_B := 1
const WINDUP := 2
const STRIKE := 3
const HURT := 4
const FELLED := 5
const FROM_WORLD := {0: 0, 1: 1, 6: 2, 7: 3, 8: 4, 9: 2, 10: 3}

static var _has := {}
static var _hasf := {}
static var _data = null
static var _fdata = null

static func _json(path: String) -> Dictionary:
	if not FileAccess.file_exists(path): return {}
	var f := FileAccess.open(path, FileAccess.READ); var d = JSON.parse_string(f.get_as_text())
	return d if d is Dictionary else {}

static func forget() -> void:
	## Look for the files again (a preview run after new art was dropped in).
	_has.clear(); _hasf.clear(); _data = null; _fdata = null

# ------------------------------------------------------------------ the pictures
static func has(sp: String) -> bool:
	## Whether this species has its new card pictures.
	if not _has.has(sp): _has[sp] = ResourceLoader.exists("res://assets/card_art/%s.png" % sp)
	return _has[sp]
static func tex(sp: String) -> Texture2D: return DB.t("card_art/" + sp)
static func row(v: int) -> Rect2: return ROWS[clampi(v, 0, 4)]
static func info(sp: String) -> Dictionary:
	if _data == null: _data = _json("res://data/card_art.json")
	return _data.get(sp, {})
static func focus(sp: String, v: int) -> Vector2:
	## The point of interest of a form's picture, in that row's own coordinates.
	var f: Array = info(sp).get("focus", [])
	var r := row(v)
	if v < f.size() and f[v] is Array and (f[v] as Array).size() >= 2: return Vector2(float(f[v][0]), float(f[v][1]))
	return Vector2(r.size.x * 0.5, r.size.y * (0.62 if v == 4 else 0.45))
static func crop(sp: String, v: int, size: Vector2) -> Rect2:
	## The part of a form's picture a smaller view shows: `size` round its focus, kept inside the picture. Texture coordinates.
	var r := row(v); var sz := Vector2(minf(size.x, r.size.x), minf(size.y, r.size.y)); var fp := focus(sp, v)
	var at := (fp - sz / 2.0).round()
	at.x = clampf(at.x, 0.0, r.size.x - sz.x); at.y = clampf(at.y, 0.0, r.size.y - sz.y)
	return Rect2(r.position + at, sz)
static func draw(ci: CanvasItem, sp: String, v: int, at: Vector2, mod := Color.WHITE) -> void:
	## The whole picture of a form, its top-left corner at `at`.
	var r := row(v); ci.draw_texture_rect_region(tex(sp), Rect2(at.round(), r.size), r, mod)
static func draw_crop(ci: CanvasItem, sp: String, v: int, into: Rect2, mod := Color.WHITE) -> void:
	## 0.92.8: a smaller view shows the whole picture (the card window's part of it), shrunk to fill `into`.
	var r := row(v); var win := r
	if v == 3: win = Rect2(r.position + Vector2(5, 2), Vector2(124, 100))
	elif v == 4: win = Rect2(r.position + Vector2(5, 24), Vector2(124, 100))
	var t := fitted(tex(sp), "c:%s:%d" % [sp, v], win, into.size); ci.draw_texture(t, (into.position + (into.size - t.get_size()) / 2.0).round(), mod)

static var _fit := {}
static func fitted(t: Texture2D, key: String, src: Rect2, size: Vector2) -> Texture2D:
	## `src` of a texture shrunk to `size`, cut evenly on the long side so it fills the box without stretching (made once, kept).
	var w := maxi(1, int(round(size.x))); var h := maxi(1, int(round(size.y))); var k := "%s:%dx%d" % [key, w, h]
	if _fit.has(k): return _fit[k]
	var sc := maxf(w / src.size.x, h / src.size.y)
	if sc >= 1.0:                                                       # big enough: never blown up, shown at its own size
		var p0 := Rect2i(src.position + ((src.size - Vector2(minf(w, src.size.x), minf(h, src.size.y))) / 2.0).round(), Vector2i(mini(w, int(src.size.x)), mini(h, int(src.size.y))))
		var im0 := t.get_image().get_region(p0); var o0 := ImageTexture.create_from_image(im0); _fit[k] = o0; return o0
	var cw := w / sc; var ch := h / sc
	var cut := Rect2i(int(round(src.position.x + (src.size.x - cw) / 2.0)), int(round(src.position.y + (src.size.y - ch) / 2.0)), int(round(cw)), int(round(ch)))
	var img := t.get_image().get_region(cut); img.convert(Image.FORMAT_RGBA8); img.resize(w, h, Image.INTERPOLATE_LANCZOS)
	var out := ImageTexture.create_from_image(img); _fit[k] = out; return out

# ------------------------------------------------------------------ the field models
static func has_field(sp: String) -> bool:
	if not _hasf.has(sp): _hasf[sp] = ResourceLoader.exists("res://assets/creatures_field/%s.png" % sp)
	return _hasf[sp]
static func field(sp: String) -> Dictionary:
	if _fdata == null: _fdata = _json("res://data/field.json")
	return _fdata.get(sp, {})
static func field_box(sp: String) -> Rect2:
	## The creature's own box in its cell (frames 0 and 1): how tall and wide it stands.
	var b: Array = field(sp).get("box", [])
	return Rect2(float(b[0]), float(b[1]), float(b[2]), float(b[3])) if b.size() >= 4 else Rect2(16, 13, 48, 48)
static func field_point(sp: String, key: String, flip: bool) -> Vector2:
	## "eye" or "hit" of a field model, measured from the middle of its feet (mirrored for the rival's side).
	var e: Array = field(sp).get(key, [])
	var pt := Vector2(float(e[0]), float(e[1])) if e.size() >= 2 else (field_box(sp).get_center() if key == "hit" else Vector2(field_box(sp).end.x - 10.0, field_box(sp).position.y + 8.0))
	var o := pt - Vector2(CELL.x / 2.0, FOOT)
	return Vector2(-o.x, o.y) if flip else o
static func draw_field(ci: CanvasItem, sp: String, v: int, frame: int, foot: Vector2, flip := false, mod := Color.WHITE) -> void:
	## One frame of a field model, the middle of its feet on `foot`. Facing right; `flip` mirrors it to face left (the rival's side).
	var src := Rect2(clampi(frame, 0, 5) * CELL.x, clampi(v, 0, 4) * CELL.y, CELL.x, CELL.y)
	var at := (foot - Vector2(CELL.x / 2.0, FOOT)).round()
	ci.draw_texture_rect_region(DB.t("creatures_field/" + sp), Rect2(at, Vector2(-CELL.x if flip else CELL.x, CELL.y)), src, mod)
static func field_height(sp: String) -> float:
	## How tall the creature stands on the table: from a field model, or from its world sprite as the older table drew it.
	if has_field(sp): return field_box(sp).size.y
	var s = DB.species[sp]; var z := int(s.size); var b: Array = s.get("box", [0, 0, z, z])
	var k: float = clampf(floor(minf(76.0 / float(b[2]), 58.0 / float(b[3]))), 1.0, 3.0)
	return minf(58.0, float(b[3]) * k)
