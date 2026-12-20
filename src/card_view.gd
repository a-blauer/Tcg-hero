class_name CardView
extends Control
## One full-size card (136 x 226): a picture of the creature on its home island, three numbers, one move.
## Everything on it is what the card does in the Ring. Nothing is ever cut off: every line is measured first.

const W := 136
const H := 226
const PAPER := Color("f3e8cc")
const PAPER_D := Color("e4d4ae")
const INK := Color("2e2226")
var card := {}
var face_down := false
var shine := 0.0

func _init() -> void:
	custom_minimum_size = Vector2(W, H); mouse_filter = Control.MOUSE_FILTER_IGNORE; clip_contents = true

var spell_face: SpellFace = null
func show_card(c: Dictionary) -> void:
	card = c; queue_redraw()
	if c.has("spell") and spell_face == null: spell_face = SpellFace.new(); spell_face.show_behind_parent = false; add_child(spell_face)      # 0.58.0: a spell or utility proof shows its own face
	if spell_face != null: spell_face.visible = c.has("spell") and not face_down
	if c.has("spell"): spell_face.show_spell(String(c.spell), c)

func _process(dt: float) -> void:
	if not card.is_empty() and is_visible_in_tree(): shine = fmod(shine + dt * 0.45, 1.6); queue_redraw()

static func trait_text(m: String) -> String:
	var d: Dictionary = DB.MODS[m]; var parts := []
	for k in [["hp", "health"], ["atk", "attack"], ["spd", "speed"]]:
		if d.has(k[0]): parts.append("%+d%% %s" % [int(round((float(d[k[0]]) - 1.0) * 100.0)), k[1]])
	if d.has("def"): parts.append("+20% health")
	if d.has("haste"): parts.append("attacks sooner")
	if d.has("hostile"): parts.append("always hostile")
	if d.has("passive"): parts.append("quick to trust")
	if d.has("glow"): parts.append("glows")
	return "%s: %s" % [d.name, ", ".join(parts)]

static func deck_text(c: Dictionary) -> String:
	var e = DB.ELEMENT[DB.species[c.sp].element]
	var units: float = (int(c.v) + 1) * (float({"echo": 1.0, "living": 1.4, "essence": 1.4, "pedigree": 1.7}.get(String(c.get("grade", "living")), 1.4)))
	return e[1] % (units * float(e[2]))

static func fit(font: Font, text: String, width: float, sizes: Array) -> int:
	## The largest of the given sizes at which the text fits the width.
	for sz in sizes:
		if font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, sz).x <= width: return sz
	return sizes[-1]

const ART := Rect2(6, 24, 124, 100)        # the picture window

## 0.92.0: the frame is drawn art (art_src/art92_cardsframe_frames.py: assets/ui/cards.png, 6 kinds x 5 rarities of 136 x 226): the border,
## the name plate and its spirit coin, the window, the ribbon and the attack and health gems, the text box. The card's own words and numbers are
## laid on it here, in palette colours, on whole pixels. Epic creatures run their picture to the card's sides (134 x 104 at (1, 22)); Mythic
## creatures are full art (the picture is the whole face) with the face on dark translucent plates.
const INK0 := Color("141019")
const INK2 := Color("2b2536")
const LORE := Color("59483c")
const LIGHT := Color("f8ecd4")
const LIGHT_D := Color("d1c5ad")
const NUM := Color("fbf1df")
## The element's badge, in its palette ramp: [deep, mid, light].
const ELEM_RAMP := {"nature": [Color("055d35"), Color("0b7c33"), Color("98bd58")], "earth": [Color("614228"), Color("8e6e4c"), Color("b8a58b")], "fire": [Color("6a1c1c"), Color("b0351f"), Color("f6a63a")],
	"frost": [Color("566e85"), Color("7a9ab2"), Color("cfedfb")], "water": [Color("133662"), Color("285888"), Color("6ea2c9")], "storm": [Color("845f03"), Color("af8b22"), Color("f3cf76")],
	"crystal": [Color("742266"), Color("a64388"), Color("f689bd")], "shadow": [Color("2c1252"), Color("4f2d75"), Color("996aae")]}
static func frame_src(kind: int, v: int) -> Rect2: return Rect2(clampi(v, 0, 4) * W, clampi(kind, 0, 5) * H, W, H)

static func num(ci: CanvasItem, at: Vector2, w: float, text: String, size := 20, col := NUM) -> void:
	## A number on a gem or a coin: the pixel face, light, with a dark ring round it.
	var f: Font = DB.fonts["Jersey20-Regular"] if size >= 20 else DB.fonts["Jersey15-Regular"]      # the pixel face only at its own size; small numbers in the reading face
	ci.draw_string_outline(f, at, text, HORIZONTAL_ALIGNMENT_CENTER, w, size, 4 if size >= 20 else 3, INK0); ci.draw_string(f, at, text, HORIZONTAL_ALIGNMENT_CENTER, w, size, col)

static func badge(ci: CanvasItem, c: Vector2, element: String) -> void:
	## Its element, set into the corner of the picture: a disc in the element's colours, a dark ring, the element's mark.
	var e: Array = ELEM_RAMP.get(element, ELEM_RAMP["earth"])
	ci.draw_circle(c, 10.0, INK0); ci.draw_circle(c, 9.0, e[1]); ci.draw_arc(c, 8.0, PI * 1.05, PI * 1.7, 8, e[2], 1.0); ci.draw_arc(c, 8.0, PI * 0.05, PI * 0.7, 8, e[0], 1.0)
	ci.draw_texture(DB.icon("el_" + element), (c - Vector2(8, 8)).round())

static func finish(ci: CanvasItem, card: Dictionary, win: Rect2, t: float, v: int) -> void:
	## Foil, holo and the slow light of a rare card, laid over the picture (before the frame goes on).
	var fin := String(card.get("finish", ""))
	if fin == "foil":                                              # gold leaf: warm bars of light that slide across
		for k in 3:
			var fx := roundf(fmod(t * 90.0 + k * 52.0, 200.0) - 30.0)
			ci.draw_colored_polygon(PackedVector2Array([Vector2(clampf(fx, win.position.x, win.end.x), win.position.y), Vector2(clampf(fx + 8, win.position.x, win.end.x), win.position.y), Vector2(clampf(fx - 28, win.position.x, win.end.x), win.end.y), Vector2(clampf(fx - 36, win.position.x, win.end.x), win.end.y)]), Color(1.0, 0.82, 0.4, 0.2))
	elif fin == "holo":                                            # prism film: soft bands of colour run across the picture as it tilts
		var hc := [Color("fd8b7f"), Color("f6c469"), Color("fee5b9"), Color("93ea9b"), Color("84bffb"), Color("c599fb")]
		for k in 14:
			var hx := win.position.x + k * 10.0; var col: Color = hc[(k + int(t * 6.0)) % 6]
			ci.draw_colored_polygon(PackedVector2Array([Vector2(minf(hx, win.end.x), win.position.y), Vector2(minf(hx + 10, win.end.x), win.position.y), Vector2(clampf(hx - 10, win.position.x, win.end.x), win.end.y), Vector2(clampf(hx - 20, win.position.x, win.end.x), win.end.y)]), Color(col.r, col.g, col.b, 0.13))
		for i in 7:                                               # and a few clean four-point glints
			var px := win.position.x + 6 + (i * 47 + int(t * 30.0)) % int(win.size.x - 12); var py := win.position.y + 6 + (i * 29) % int(win.size.y - 12)
			if (i + int(t * 5.0)) % 3 == 0: ci.draw_rect(Rect2(px - 2, py, 5, 1), Color("fff2dc")); ci.draw_rect(Rect2(px, py - 2, 1, 5), Color("fff2dc")); ci.draw_rect(Rect2(px, py, 1, 1), Color("ffffff"))
	if String(card.get("promo", "")) != "":                        # 1.1.0: a promo found out in the world: stars drifting over the picture, and its stamp
		for i in 9:
			var sx := win.position.x + 5 + (i * 37 + int(t * 12.0)) % int(win.size.x - 10); var sy := win.position.y + 5 + (i * 23 + int(t * 7.0)) % int(win.size.y - 10)
			var on := (i + int(t * 4.0)) % 3 != 0
			if on: ci.draw_rect(Rect2(sx - 1, sy, 3, 1), Color("fff2c0")); ci.draw_rect(Rect2(sx, sy - 1, 1, 3), Color("fff2c0"))
		var sp := Vector2(win.position.x + 4, win.end.y - 14)
		ci.draw_rect(Rect2(sp, Vector2(31, 11)), INK0); ci.draw_rect(Rect2(sp + Vector2(1, 1), Vector2(29, 9)), Color("e6b832")); ci.draw_rect(Rect2(sp + Vector2(1, 1), Vector2(29, 1)), Color("fec665"))
		ci.draw_string(DB.fonts["Jersey10-Regular"], sp + Vector2(0, 9), "PROMO", HORIZONTAL_ALIGNMENT_CENTER, 31, 12, INK0)
	if v >= 2 and t < 1.0:                                         # rare and better: a slow band of light across the picture
		var sx := roundf(win.position.x + t * (win.size.x + 40.0) - 20.0)
		for k in 2:
			var x0 := sx + k * 6.0
			if x0 > win.position.x + 2 and x0 < win.end.x - 2: ci.draw_line(Vector2(x0, win.position.y), Vector2(maxf(win.position.x, x0 - 26.0), win.end.y), Color(1, 0.97, 0.88, 0.10 if k == 0 else 0.06), 3.0 if k == 0 else 1.0)

static func cut(ci: CanvasItem, off: Vector2i, band: Color, w := W, h := H) -> void:
	## A bad cut: the print sits off the middle of the card, so the border is wider on one side; the card's own edge is drawn again.
	if off == Vector2i.ZERO: return
	if off.x > 0: ci.draw_rect(Rect2(0, 0, off.x + 1, h), band)
	elif off.x < 0: ci.draw_rect(Rect2(w + off.x - 1, 0, -off.x + 1, h), band)
	if off.y > 0: ci.draw_rect(Rect2(0, 0, w, off.y + 1), band)
	elif off.y < 0: ci.draw_rect(Rect2(0, h + off.y - 1, w, -off.y + 1), band)
	ci.draw_rect(Rect2(1, 0, w - 2, 1), INK0); ci.draw_rect(Rect2(1, h - 1, w - 2, 1), INK0); ci.draw_rect(Rect2(0, 1, 1, h - 2), INK0); ci.draw_rect(Rect2(w - 1, 1, 1, h - 2), INK0)

func _draw() -> void:
	var f: Font = DB.fonts["Jersey10-Regular"]; var f15: Font = DB.fonts["Jersey15-Regular"]
	if card.is_empty() or face_down:                              # the back: the shop's own mark, the same on every card
		if spell_face != null: spell_face.visible = false
		Logo.draw_back(self, Rect2(0, 0, W, H), Logo.of(G.state)); return
	if card.has("spell"):
		if spell_face != null: spell_face.visible = true
		return
	var s = DB.species[card.sp]; var v: int = clampi(int(card.v), 0, 4); var st := Ring.stats(card); var rc: Color = DB.RARITY_COL[v]
	var full := v >= 4; var wide := v >= 3                                                   # epic: the picture runs to the card's edges. Mythic: it runs under the whole face.
	var off := CardMake.miscut(card); draw_set_transform(Vector2(off))                       # a bad cut: everything printed sits off the middle
	var art := ART if not wide else (Rect2(1, 1, W - 2, H - 2) if full else Rect2(1, 22, W - 2, 104))
	# ---- the picture first; the frame and the face go over it
	draw_rect(Rect2(1, 1, W - 2, H - 2), PAPER)
	if CardPic.has(String(card.sp)):                               # 0.92.0: the creature's own composed picture, at its own size
		CardPic.draw(self, String(card.sp), v, art.position)
		CardMake.slipped(self, card, art if not full else Rect2(1, 1, W - 2, 127))      # a plate that slipped: its colour past one edge
	else:
		CardArt.slip = CardMake.misprint(card); CardArt.slip_col = CardMake.fringe(card)          # a badly printed card has one colour off its outlines
		CardArt.paint(self, card, art if not full else Rect2(1, 1, W - 2, 127), shine + float(CardArt.seed_of(card) % 7))
		CardArt.slip = Vector2.ZERO
		if full: draw_rect(Rect2(1, 128, W - 2, H - 129), Color("2b2536"))                         # an older picture covers only the top: the rest of the face is dark
	var win := art if not full else Rect2(1, 1, W - 2, 127)
	CardMake.picture(self, card, win, shine)                                                 # thin ink, blots, or a gloss: how it was inked and printed
	finish(self, card, win, shine, v)
	draw_texture_rect_region(DB.t("ui/cards"), Rect2(0, 0, W, H), frame_src(0, v))
	if full:                                                       # mythic: a slow gold sheen runs along the border
		var gx := roundf(fmod(shine * 120.0, 320.0) - 40.0)
		for k in 3: draw_line(Vector2(gx + k * 2.0, 0), Vector2(gx + k * 2.0 - 40.0, H), Color(1.0, 0.94, 0.7, 0.16 - 0.04 * k), 1.0)
	# ---- the face: the cost on its coin, the name on its plate
	num(self, Vector2(6, 21), 20, str(st.cost))
	var nm: String = s.name; var room := 87.0 if wide and not full else 97.0; var ncol := LIGHT if full else INK2
	if f15.get_string_size(nm, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x <= room: draw_string(f15, Vector2(29, 18), nm, HORIZONTAL_ALIGNMENT_LEFT, room + 2, 16, ncol)
	else: draw_string(f, Vector2(29, 18), nm, HORIZONTAL_ALIGNMENT_LEFT, room + 2, fit(f, nm, room, [16, 15, 14, 13, 12, 11]), ncol)      # a boss's long name in smaller letters, never cut
	var bp := Vector2(art.end.x - 12, art.position.y + 12) if not full else Vector2(W - 15, 35)
	badge(self, bp, String(s.element))
	if int(card.get("slab", 0)) > 0:                               # graded: the number, on the slab's label in the other corner
		var lp := (art.position + Vector2(2, 2)) if not full else Vector2(6, 25)
		draw_rect(Rect2(lp, Vector2(20, 16)), INK0); draw_rect(Rect2(lp + Vector2(1, 1), Vector2(18, 14)), Color("d0deff")); draw_string(f15, lp + Vector2(1, 13), str(int(card.slab)), HORIZONTAL_ALIGNMENT_CENTER, 18, 16, INK2)
	# ---- what kind of card: the ribbon under the picture, the attack and health gems at its ends
	var vn: String = s.variants[v] if v < s.variants.size() else ""
	var kind_text: String = str(DB.RARITY[v]) + ("  " + vn if vn != "" else "")
	if f.get_string_size(kind_text, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x > 78.0: kind_text = vn        # the edge and the ribbon already say how rare it is
	var rl: Color = Color(DB.RARITY_COL[v]).lightened(0.55) if v > 0 else Color("cac9cf")
	draw_string(f, Vector2(28, 132), kind_text, HORIZONTAL_ALIGNMENT_CENTER, W - 56, fit(f, kind_text, 78.0, [16, 14, 13]), rl)
	num(self, Vector2(4, 133), 22, str(st.atk)); num(self, Vector2(109, 133), 22, str(st.hp))
	# ---- the text box
	var ec: Color = ELEM_RAMP.get(String(s.element), ELEM_RAMP["earth"])[0] if not full else ELEM_RAMP.get(String(s.element), ELEM_RAMP["earth"])[2]
	var body := LIGHT if full else INK2; var lore_c := LIGHT_D if full else LORE
	draw_texture_rect(DB.icon("boot"), Rect2(W - 36, 143, 12, 12), false); draw_string(f, Vector2(W - 24, 153), str(st.spd), HORIZONTAL_ALIGNMENT_LEFT, 16, 16, Color("94c5bc") if full else Color("146169"))
	var tb := text_box(card)                                         # 0.91.0: its move and keywords on the first line, its own ability under them (see text_box)
	draw_string(f15 if tb.head_f == 15 else f, Vector2(10, 154), tb.head, HORIZONTAL_ALIGNMENT_LEFT, 94, int(tb.head_size), ec)
	var y := 154.0
	for part in tb.parts:
		for line in part[0]:
			y += float(part[2]); draw_string(f, Vector2(10, y), line, HORIZONTAL_ALIGNMENT_LEFT, 118, int(part[1]), [body, ec, lore_c][int(part[3])])
	var lore: Array = _wrap(f, String(s.get("blurb", "")), 114, 9)      # never a part of it: all of the line or none
	if card.mods.is_empty() and y + 3.0 + 10.0 * lore.size() <= 201.0:      # room to spare, and only if the whole of it fits: a line about the creature itself
		draw_rect(Rect2(40, y + 4, W - 80, 1), Color("d1c5ad") if not full else Color("9d6c0b"))
		for line in lore:
			y += 10.0; draw_string(f, Vector2(10, y + 4), line, HORIZONTAL_ALIGNMENT_CENTER, 116, 16, lore_c)
	var need := -3.0
	for i in min(3, card.mods.size()): need += f.get_string_size(String(DB.MODS[card.mods[i]].name), HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x + 11.0
	var squeeze := minf(1.0, (W - 18.0) / maxf(1.0, need)); var tx := 0.0      # three long traits: the row is drawn a little narrower rather than the last one being dropped
	draw_set_transform(Vector2(9, 0) + Vector2(off), 0.0, Vector2(squeeze, 1.0))
	for i in min(3, card.mods.size()):
		var tn: String = DB.MODS[card.mods[i]].name; var tw := f.get_string_size(tn, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x + 8.0
		draw_rect(Rect2(tx, 190, tw, 13), Color("146169")); draw_rect(Rect2(tx, 190, tw, 1), Color("3a8a8c")); draw_rect(Rect2(tx, 202, tw, 1), Color("043e47")); draw_string(f, Vector2(tx + 4, 200), tn, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, Color("e4f6fa")); tx += tw + 3.0
	draw_set_transform(Vector2(off))
	# ---- foot: how it was made, its number in the set, what it is worth
	var fin := String(card.get("finish", ""))
	var gl: String = ("Mint " if card.get("mint", false) else "") + ({"foil": "Foil", "holo": "Holo"}.get(fin, "" if card.get("mint", false) else String(DB.GRADE[String(card.get("grade", "living"))][0])))
	if card.has("q"): gl = ({"foil": "Foil ", "holo": "Holo "}.get(fin, "")) + String(DB.QUALITY[clampi(int(card.q), 1, 5)])      # a card off your own line says how well it was made
	if String(card.get("promo", "")) != "": gl = "Promo"
	var footc := LIGHT if full else Color("146169")
	if DB.BIOME.has(s.biome): draw_colored_polygon(PackedVector2Array([Vector2(11, 209), Vector2(14, 212), Vector2(11, 215), Vector2(8, 212)]), INK0); draw_colored_polygon(PackedVector2Array([Vector2(11, 210), Vector2(13, 212), Vector2(11, 214), Vector2(9, 212)]), DB.BIOME[s.biome].col)
	draw_string(f, Vector2(17, 217), gl, HORIZONTAL_ALIGNMENT_LEFT, 62, fit(f, gl, 62.0, [16, 14, 13]), footc)
	if card.has("grade"):
		draw_string(f, Vector2(9, 217), Coin.s(G.card_value(card)), HORIZONTAL_ALIGNMENT_RIGHT, 106, 16, Color("fec665") if full else Color("9d6c0b")); draw_texture(DB.icon("gold"), Vector2(116, 205))
	CardMake.stock(self, card, Rect2(1, 1, W - 2, H - 2), [Rect2(4, 4, W - 8, 18), Rect2(2, 113, 28, 26), Rect2(W - 30, 113, 28, 26), Rect2(1, 205, W - 2, 20)])      # what the paper is like: never over the name or the numbers
	if int(card.get("magic", 0)) > 0:                                # 0.65.0: printed on magic paper: a rule of its color over the foot, and a small star at each end
		var mc: Color = DB.AURA_COL[clampi(int(card.magic), 1, 4)]; draw_rect(Rect2(5, 204, W - 10, 2), mc); draw_rect(Rect2(5, 204, W - 10, 1), mc.lightened(0.45))
		for sx in [8.0, W - 9.0]:
			draw_rect(Rect2(sx - 3, 204, 7, 1), NUM); draw_rect(Rect2(sx, 201, 1, 7), NUM); draw_rect(Rect2(sx - 1, 203, 3, 3), mc.lightened(0.5))
	draw_set_transform(Vector2.ZERO)
	cut(self, off, rc if not full else Color("e6b832")); CardMake.edge(self, card, W, H)

static func text_box(c: Dictionary) -> Dictionary:
	## 0.91.0: what the text box of a creature card says, measured to fit: a first line with its move and keywords, then its own ability (in
	## smaller letters only if it would not fit otherwise), then what its move does and what its keywords mean, each only if all of it fits.
	## {head, head_f (15 or 10), parts: [[lines, size, line step, 0 plain / 1 its ability / 2 a keyword's meaning]], fits: its ability is all there}.
	var f: Font = DB.fonts["Jersey10-Regular"]; var f15: Font = DB.fonts["Jersey15-Regular"]
	var st := Ring.stats(c); var mv: Array = Ring.MOVE[st.pat]; var kws := Ring.kw_names(st.kw)
	var head := String(mv[0]) + (", " + kws if kws != "" else ""); var hf := 15
	if f15.get_string_size(head, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x > 92.0: hf = 10
	if f.get_string_size(head, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x > 92.0: head = kws        # the move's own line below names it
	var hs := 16
	if f.get_string_size(head, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x > 92.0: hs = 13          # three keywords: in smaller letters
	var bottom := 188.0 if not (c.get("mods", []) as Array).is_empty() else 201.0
	var trig := Ring.trig_text(String(st.tr), int(st.tn)); var blocks := []
	if trig != "": blocks.append([trig, 1])
	if String(st.pat) != "bite": blocks.append(["%s: %s" % [mv[0], mv[1]], 0])      # 1.2.2: a plain strike needs no line of its own
	for g in Ring.glossary(st.kw): blocks.append([g, 2])
	var parts := []; var y := 154.0
	for k in blocks.size():
		var ls := wrap_at(f, String(blocks[k][0]), 116.0, 16); var step := 11.0; var sz := 16
		if k == 0 and y + step * ls.size() > bottom: ls = wrap_at(f, String(blocks[k][0]), 116.0, 13); step = 9.0; sz = 13
		if y + step * ls.size() > bottom:
			if k == 0: break
			continue                                                     # a reminder that does not fit is left out; a shorter one after it may still fit
		parts.append([ls, sz, step, int(blocks[k][1])]); y += step * ls.size()
	return {"head": head, "head_f": hf, "head_size": hs, "parts": parts, "fits": trig == "" or (not parts.is_empty() and int(parts[0][3]) == 1), "move_shown": parts.any(func(p): return int(p[3]) == 0)}

static func wrap_at(font: Font, text: String, width: float, size: int) -> Array:
	var lines := [""]
	for w in text.split(" "):
		var trial: String = (lines[-1] + " " + w).strip_edges()
		if font.get_string_size(trial, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x > width and lines[-1] != "": lines.append(w)
		else: lines[-1] = trial
	return lines

func _wrap(font: Font, text: String, width: float, max_lines: int) -> Array:
	var lines := [""]
	for w in text.split(" "):
		var trial: String = (lines[-1] + " " + w).strip_edges()
		if font.get_string_size(trial, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x > width and lines[-1] != "": lines.append(w)
		else: lines[-1] = trial
	return lines.slice(0, max_lines)
