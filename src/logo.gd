class_name Logo
extends RefCounted
## The shop's mark: a small picture the owner draws, printed on the back of every card the shop makes.
## A mark is {"px": 256 numbers (a 16 x 16 grid, row by row; 0 is bare, 1.. a colour of PAL), "back": which of BACKS the card's back is}.

const N := 16
## The colours a mark is drawn in. Bare first.
const PAL := [Color(0, 0, 0, 0), Color("f6f0e0"), Color("241a16"), Color("e8b230"), Color("19a8d8"), Color("2f5fd0"), Color("d81f8a"), Color("d0302a"), Color("f4d020"), Color("f08a20"), Color("4f9a44"), Color("7a4eb0")]
const PAL_NAME := ["Bare", "White", "Black", "Gold", "Cyan", "Blue", "Magenta", "Red", "Yellow", "Orange", "Green", "Violet"]
## What each colour takes to print, as cyan, magenta, yellow, black. White is the bare stock: no ink.
const PAL_INK := [[0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 1], [0, .2, .8, 0], [1, 0, 0, 0], [.8, .5, 0, 0], [0, 1, 0, 0], [0, .8, .7, 0], [0, 0, 1, 0], [0, .5, .9, 0], [.6, 0, .8, 0], [.5, .8, 0, 0]]
## The colour of the back itself, of the pattern on it, and of its deepest shade (0.92.0: palette steps 1, 2 and 0 of cloth_purple, cloth_navy,
## cloth_green, cloth_red, cloth_black, cloth_teal, cloth_brown and rust; the drawn backs are assets/ui/card_backs.png).
const BACKS := [[Color("4f2d75"), Color("7a4c9c"), Color("2c1252")], [Color("232750"), Color("323e6c"), Color("161438")], [Color("1e6334"), Color("4e8a4c"), Color("034024")], [Color("871d29"), Color("b8443c"), Color("56061c")],
	[Color("23202b"), Color("36323e"), Color("13111a")], [Color("146169"), Color("3a8a8c"), Color("043e47")], [Color("633922"), Color("8a5c3c"), Color("421c0d")], [Color("863c23"), Color("b4643a"), Color("5d1b11")]]
const BACK_NAME := ["Violet", "Navy", "Forest", "Wine", "Charcoal", "Teal", "Umber", "Rust"]
## Marks to start from: nobody has to face an empty grid.
const STAMPS := {
	"Paw": ["................", "................", "....33....33....", "...3333..3333...", "...3333..3333...", ".33.33....33.33.", "3333........3333", "3333..3333..3333", ".33..333333..33.", "....33333333....", "...3333333333...", "...3333333333...", "...3333333333...", "....333..333....", "................", "................"],
	"Star": ["................", ".......33.......", ".......33.......", "......3333......", "......3333......", "3333333333333333", ".33333333333333.", "..333333333333..", "...3333333333...", "....33333333....", "....33333333....", "...3333333333...", "...33333..3333..", "..3333....3333..", "..33........33..", "................"],
	"Crown": ["................", "................", "................", ".3.....33.....3.", ".33....33....33.", ".33...3333...33.", ".333..3333..333.", ".3333.3333.3333.", ".33333333333333.", ".33333333333333.", ".33333333333333.", ".33733733733733.", ".33333333333333.", ".33333333333333.", "................", "................"],
	"Leaf": ["................", "..........:::...", "........::::::..", "......::::::::..", ".....:::::2:::..", "....:::::2::::..", "...:::::2:::::..", "...::::2:::::...", "..::::2:::::....", "..:::2:::::.....", "..::2:::::......", "..:2::::........", "..2:::..........", ".22.............", "22..............", "................"],
	"Flame": ["................", "........7.......", ".......77.......", ".......777......", "......7777......", "......77777.....", ".....7779777....", "....77799777.7..", "....779997777...", "...7779997777...", "...77998997777..", "...77988899777..", "...77988889777..", "....779889977...", ".....7799977....", "................"],
	"Shield": ["................", "..444444444444..", "..455555555554..", "..455555555554..", "..455553355554..", "..455533335554..", "..455333333554..", "..455533335554..", "..455553355554..", "..455555555554..", "...4555555554...", "...4555555554...", "....45555554....", ".....455554.....", "......4444......", "................"],
	"Moon": ["................", ".....1111.......", "...111111.......", "..11111.........", "..1111..........", ".1111...........", ".1111...........", ".1111.......1...", ".1111......11...", ".11111....111...", "..11111..1111...", "..1111111111....", "...11111111.....", ".....1111.......", "................", "................"],
	"Gem": ["................", "................", "....44444444....", "...4411111144...", "..441144441144..", ".44114444441144.", ".41144444444114.", ".44444444444444.", "..444444444444..", "...4444444444...", "....44444444....", ".....444444.....", "......4444......", ".......44.......", "................", "................"]}
const STAMP_ORDER := ["Paw", "Star", "Crown", "Leaf", "Flame", "Shield", "Moon", "Gem"]
const _KEY := ".123456789:;"                                              # how a stamp's rows spell the colours: . bare, 1-9, then : and ; for the tenth and eleventh

static func stamp(name: String) -> Array:
	var px := []
	for row in STAMPS[name]:
		for ch in String(row): px.append(maxi(0, _KEY.find(ch)))
	return px
static func first() -> Dictionary: return {"px": stamp("Paw"), "back": 0}
static func of(state: Dictionary) -> Dictionary:
	## The shop's mark as it stands: the one drawn, or the paw every shop starts with.
	var l = state.get("logo")
	return l if (l is Dictionary and (l.get("px", []) as Array).size() == N * N) else first()
static var _tex := {}
static func texture(logo: Dictionary) -> ImageTexture:
	## The mark as a 16 x 16 picture, bare where nothing is drawn.
	var key := hash(logo.px)
	if _tex.has(key): return _tex[key]
	var im := Image.create(N, N, false, Image.FORMAT_RGBA8)
	for i in N * N: im.set_pixel(i % N, i / N, PAL[clampi(int(logo.px[i]), 0, PAL.size() - 1)])
	if _tex.size() > 40: _tex.clear()
	_tex[key] = ImageTexture.create_from_image(im); return _tex[key]
static func ink(logo: Dictionary) -> Dictionary:
	## What printing this mark on a card's back takes: by how much of it there is and what colours it is in. One to three units of ink.
	var sum := [0.0, 0.0, 0.0, 0.0]; var n := 0
	for v in logo.px:
		var c := clampi(int(v), 0, PAL_INK.size() - 1)
		if c == 0: continue
		n += 1
		for k in 4: sum[k] += float(PAL_INK[c][k])
	var total := 0.0
	for k in 4: total += sum[k]
	if n == 0 or total <= 0.0: return {}
	var units := 1 if n < 70 else (2 if n < 150 else 3); var out := {}; var order := [0, 1, 2, 3]
	order.sort_custom(func(a, b): return sum[a] > sum[b])
	for u in units:                                                    # the inks it uses most, one unit each, the commonest first and again if there is only one
		var k: int = order[u] if u < 4 and sum[order[u]] > total * 0.15 else order[0]
		out[DB.INKS[k]] = int(out.get(DB.INKS[k], 0)) + 1
	return out
static func draw_back(ci: CanvasItem, r: Rect2, logo: Dictionary, fill := false) -> void:
	## fill: a small one fills the rectangle too, cut down from the full back (1.27.0: the cards lying on the benches), instead of being drawn at its own size in the middle.
	## The back of a card, drawn into a rectangle (0.92.0: the drawn backs in assets/ui/card_backs.png, at their own size): a full card
	## (136 x 226) or a small one (40 x 52) shows its drawing whole; any other size shows the middle of the full back with the gold rules and
	## corners laid along its own edges. The shop's mark sits in the medallion at its own 16 pixels, never blown up.
	var i := clampi(int(logo.get("back", 0)), 0, BACKS.size() - 1); var tex: Texture2D = DB.t("ui/card_backs"); r = Rect2(r.position.round(), r.size.round())
	var mk := texture(logo); var c := r.get_center()
	if not fill and (r.size.x <= 60.0 or r.size.y <= 70.0):         # the small back, centred in the rectangle
		var at := (c - Vector2(20, 26)).round(); ci.draw_texture_rect_region(tex, Rect2(at, Vector2(40, 52)), Rect2(i * 40, 226, 40, 52))
		ci.draw_texture_rect(mk, Rect2(at + Vector2(12, 18), Vector2(16, 16)), false); return
	var w := minf(r.size.x, 136.0); var h := minf(r.size.y, 226.0); var o := (r.position + (r.size - Vector2(w, h)) / 2.0).round()
	ci.draw_texture_rect_region(tex, Rect2(o, Vector2(w, h)), Rect2(i * 136 + roundf((136.0 - w) / 2.0), roundf((226.0 - h) / 2.0), w, h))
	if w < 136.0 or h < 226.0:                                      # cut down: its own rules and corners round the edge
		var bk: Array = BACKS[i]; var g := [Color("c9973a"), Color("825106"), Color("141019")]
		ci.draw_rect(Rect2(o.x + 1, o.y + 1, w - 2, 3), bk[2]); ci.draw_rect(Rect2(o.x + 1, o.y + h - 4, w - 2, 3), bk[2]); ci.draw_rect(Rect2(o.x + 1, o.y + 1, 3, h - 2), bk[2]); ci.draw_rect(Rect2(o.x + w - 4, o.y + 1, 3, h - 2), bk[2])
		for k in 2:                                                  # the double rule, 4 and 6 px in
			var d := 4.0 + k * 2.0; var col: Color = g[k]
			ci.draw_rect(Rect2(o.x + d, o.y + d, w - 2 * d, 1), col); ci.draw_rect(Rect2(o.x + d, o.y + h - 1 - d, w - 2 * d, 1), col); ci.draw_rect(Rect2(o.x + d, o.y + d, 1, h - 2 * d), col); ci.draw_rect(Rect2(o.x + w - 1 - d, o.y + d, 1, h - 2 * d), col)
		ci.draw_rect(Rect2(o.x + 1, o.y, w - 2, 1), g[2]); ci.draw_rect(Rect2(o.x + 1, o.y + h - 1, w - 2, 1), g[2]); ci.draw_rect(Rect2(o.x, o.y + 1, 1, h - 2), g[2]); ci.draw_rect(Rect2(o.x + w - 1, o.y + 1, 1, h - 2), g[2])
		for q in 4:
			var sx := 0.0 if q % 2 == 0 else w - 12.0; var sy := 0.0 if q < 2 else h - 12.0
			ci.draw_texture_rect_region(tex, Rect2(o + Vector2(sx, sy), Vector2(12, 12)), Rect2(i * 136 + (0.0 if q % 2 == 0 else 124.0), 0.0 if q < 2 else 214.0, 12, 12))
	ci.draw_texture_rect(mk, Rect2((c - Vector2(8, 8)).round(), Vector2(16, 16)), false)
