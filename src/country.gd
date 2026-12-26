class_name Country
## 1.18.0: the open country between the places that have names. What stands there (crags, great stones, thickets, fallen giants, tall flowers) and what lies
## flat (drifts of flowers, long grass, dunes, leaves, salt, threads of mushroom), a few of them together at a time, so that a walk is not over one lawn.
## Painted by art_src/art283_country.py, set out by art_src/art283_strew.py and kept in data/strew.json:
##   {zone: {"props": {id: [x, y, ...]}, "marks": {name: [x, y, turned, ...]} (in pixels), "cut": [y, x0, x1, ...]}}, all from the zone's north-west corner.
## "cut" is where the zone's own small plants are left out, so nothing grows up through a dune.
static var _d := {}
static var _cut := {}                   # zone -> {tile: true}
static var marks := {}                  # piece of land -> [[where it is on the sheet, x, y, turned], ...] in pixels of the world
static var _pics := {}
static var _sheet: Image; static var _turned: Image
static func of(b: String) -> Dictionary:
	if _d.is_empty(): _d = DB._json("res://data/strew.json") if FileAccess.file_exists("res://data/strew.json") else {"": {}}
	return _d.get(b, {})
static func cut(b: String, x: int, y: int) -> bool:
	if not _cut.has(b):
		var C := {}; var L: Array = of(b).get("cut", [])
		for q in range(0, L.size(), 3): for xx in range(int(L[q + 1]), int(L[q + 2]) + 1): C[int(L[q]) * World.N + xx] = true
		_cut[b] = C
	return (_cut[b] as Dictionary).has(y * World.N + x)
static func lay(w: World, b: String, y0: int) -> void:
	var D := of(b); if D.is_empty(): return
	IslePlan.cur = b + " country"
	for id in D.get("props", {}):
		var L: Array = D.props[id]
		for q in range(0, L.size(), 2): IslePlan._put_at(w, String(id), Vector2i(int(L[q]), y0 + int(L[q + 1])), 4)
	if _pics.is_empty():
		_pics = DB._json("res://data/strewn.json"); _sheet = DB.t("world/strewn").get_image(); _sheet.convert(Image.FORMAT_RGBA8); _turned = _sheet.duplicate(); _turned.flip_x(); DB.tex.erase("world/strewn")
	for id in D.get("marks", {}):
		if not _pics.has(id): continue
		var r: Array = _pics[id]; var L: Array = D.marks[id]
		for q in range(0, L.size(), 3):
			var x := int(L[q]); var y := int(L[q + 1]) + y0 * World.T; var e := [r, x, y, int(L[q + 2]) == 1]
			if Lands.beyond(w, b, (x + int(r[2]) / 2) / World.T, (y + int(r[3]) / 2) / World.T): continue      # on the other side of a barrier, where this land's ground is not drawn
			for ky in range(y / 256, (y + int(r[3]) - 1) / 256 + 1):
				for kx in range(x / 256, (x + int(r[2]) - 1) / 256 + 1):
					var k := Vector2i(kx, ky)
					if not marks.has(k): marks[k] = []
					marks[k].append(e)
static func paint(img: Image, k: Vector2i) -> void:
	## What lies flat, painted into a piece of ground as it is drawn.
	for e in marks.get(k, []):
		var r: Array = e[0]; var src := Rect2i(int(r[0]), int(r[1]), int(r[2]), int(r[3]))
		if e[3]: src.position.x = _sheet.get_width() - src.position.x - src.size.x
		img.blend_rect(_turned if e[3] else _sheet, src, Vector2i(int(e[1]) - k.x * 256, int(e[2]) - k.y * 256))
