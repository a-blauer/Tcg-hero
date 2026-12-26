class_name CardThumb
extends Button
## Small clickable card (40 x 52). Works for cards and for living creatures.

var inst := {}
var kind := "card"       # card | essence | creature | empty
var marked := ""         # small corner note: "D" deck, "S" stall
var selected := false
var base_tip := ""      # 1.18.1: what its tooltip_text says of the card itself; whatever a page adds to it goes to the foot of the picture (CardTip)

func _init() -> void:
	custom_minimum_size = Vector2(40, 52); flat = true; focus_mode = Control.FOCUS_NONE
	for st in ["normal", "hover", "pressed", "focus", "disabled"]: add_theme_stylebox_override(st, StyleBoxEmpty.new())
	mouse_entered.connect(queue_redraw); mouse_exited.connect(queue_redraw)

func setup(i: Dictionary, k: String, mark := "") -> CardThumb:
	inst = i; kind = k; marked = mark
	if i.has("spell"):
		var sd: Dictionary = Ring.SPELLS[i.spell]; tooltip_text = "%s\n%s. Costs %d spirit.\n%s" % [String(sd.name), SpellFace.kind_words(String(i.spell)), int(sd.cost), String(sd.text)]
	elif not i.is_empty():
		var tip: String = G.inst_name(i) + ("\nCommon" if int(i.v) == 0 else "")
		var st := Ring.stats(i); var mv: Array = Ring.MOVE[st.pat]
		tip += "\nCosts %d spirit.  Attack %d, health %d, speed %d\n%s: %s" % [st.cost, st.atk, st.hp, st.spd, mv[0], mv[1]]
		if Ring.rules_text(st) != "": tip += "\n" + Ring.rules_text(st)      # 0.91.0: its keywords and ability, and what each keyword means
		for g in Ring.glossary(st.kw): tip += "\n  " + String(g)
		for m in i.mods: tip += "\n" + CardView.trait_text(m)
		if String(i.get("promo", "")) != "": tip += "\nPromo: found in %s. It is the only one." % String(DB.biome_info(String(i.promo)).name)
		if i.has("trophy"): tip += "\nWon at the Regional Championship on day %d. It is the only one." % int(i.trophy)
		if i.get("reprint", false): tip += ("\nReprint: sells for %d%% of a first print" % int(G.REPRINT_WORTH * 100.0)) if float(i.get("bonus", 1.0)) < 0.7 else "\nReprint"
		if k == "card" and i.has("q"): tip += "\n%s quality. %s" % [String(DB.QUALITY[clampi(int(i.q), 1, 5)]), CardView.quality_price(int(i.q))] + ("\n" + CardMake.words(i) if CardMake.made(i) else "")
		if k == "card": tip += ("\n" + String(DB.FINISH[i.finish][0]) if String(i.get("finish", "")) != "" else "") + ("\nGraded %d" % int(i.slab) if int(i.get("slab", 0)) > 0 else "") + ("\nWorn. Restore it to get its full value." if i.get("worn", false) else "") + ("\nAged %d nights: +%d%%" % [int(i.laid), int(G.vintage(i) * 100.0)] if int(i.get("laid", 0)) > 0 else "") + ("\n%s magic paper: +%d%%" % [String(DB.RARITY[int(i.magic)]), int(G.magic_of(i) * 100.0)] if int(i.get("magic", 0)) > 0 else "") + "\nWorth %s gold" % Coin.s(G.card_value(i)) + "\nMarket today: %s gold (%s)" % [Coin.s(G.market_price(i)), String(G.demand_word(G.mkey(i))[0]).to_lower()]
		else: tip += "  Lv %d\nWorth %s gold as a card" % [i.lvl, Coin.s(G.value_of(i, "pedigree" if int(i.get("gen", 0)) > 0 else "living"))]
		tooltip_text = tip
	base_tip = tooltip_text if not i.is_empty() else ""; HoloFx.clear(self)
	if k == "card" and String(i.get("finish", "")) == "holo": HoloFx.over(self, Vector2(40, 52), Rect2(4, 4, 32, 34), 2.0, 0.9, float(int(i.get("uid", 3)) % 97) if i.get("uid", 3) is int else 3.0, HoloFx.kind_of(i), 0.6)      # 1.5.1: the prism film, even this small
	queue_redraw(); return self

func _make_custom_tooltip(text: String) -> Object:
	## 1.18.1: the card itself, full size, with what it cannot say beside it. A page that has put words of its own in place of the card's keeps them.
	return CardTip.of(inst, kind, text.replace(base_tip, "\n")) if base_tip != "" and text.contains(base_tip) else null

func _draw() -> void:
	## A card at a glance: the creature on its island, what it costs to summon, attack and health.
	var f: Font = DB.fonts["Jersey10-Regular"]; var ink := Color("2e2226")
	if inst.is_empty():
		empty_place(self); return
	CardThumb.face(self, inst, kind)
	if marked != "":
		draw_rect(Rect2(26, 2, 12, 12), ink); draw_string(f, Vector2(29, 12), marked, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, UIKit.GOLD)
	if disabled: draw_rect(Rect2(1, 1, 38, 50), Color(0.1, 0.07, 0.1, 0.55))
	if selected or is_hovered(): draw_rect(Rect2(0, 0, 40, 52), Color(1, 1, 0.8, 0.95), false, 1.0); draw_rect(Rect2(1, 1, 38, 50), Color(1, 1, 0.8, 0.5), false, 1.0)


static func empty_place(ci: CanvasItem) -> void:
	## 1.18.0: a place for a card with none in it: a sunk bed, a line of stitches inside its edge, the mark of the card's back pressed in the middle.
	var dk := Color(0.10, 0.06, 0.09, 0.46); ci.draw_rect(Rect2(1, 1, 38, 50), Color(0.12, 0.07, 0.10, 0.26))
	for r in [Rect2(2, 1, 36, 1), Rect2(1, 2, 1, 48), Rect2(2, 2, 36, 1)]: ci.draw_rect(r, dk)
	for r in [Rect2(2, 50, 36, 1), Rect2(38, 2, 1, 48)]: ci.draw_rect(r, Color(1, 0.94, 0.8, 0.30))
	for x in range(6, 34, 4): ci.draw_rect(Rect2(x, 5, 2, 1), Color(1, 0.94, 0.8, 0.34)); ci.draw_rect(Rect2(x, 46, 2, 1), Color(1, 0.94, 0.8, 0.34))
	for y in range(6, 46, 4): ci.draw_rect(Rect2(5, y, 1, 2), Color(1, 0.94, 0.8, 0.34)); ci.draw_rect(Rect2(34, y, 1, 2), Color(1, 0.94, 0.8, 0.34))
	for k in 6: ci.draw_rect(Rect2(20 - k, 20 + k, 1, 1), dk); ci.draw_rect(Rect2(19 + k, 20 + k, 1, 1), dk); ci.draw_rect(Rect2(20 - k, 31 - k, 1, 1), dk); ci.draw_rect(Rect2(19 + k, 31 - k, 1, 1), dk)
static func back(ci: CanvasItem) -> void:
	## 1.0.2: a card not discovered yet: its back, darkened, with a question mark over the medallion.
	Logo.draw_back(ci, Rect2(0, 0, 40, 52), Logo.of(G.state)); ci.draw_rect(Rect2(1, 1, 38, 50), Color(0.08, 0.05, 0.1, 0.45))
	var f: Font = DB.fonts["Jersey10-Regular"]; ci.draw_string(f, Vector2(1, 33), "?", HORIZONTAL_ALIGNMENT_CENTER, 38, 16, Color("ffd24a"))
static func face(ci: CanvasItem, inst: Dictionary, kind := "card") -> void:
	if inst.has("spell"): SpellFace.thumb(ci, String(inst.spell), inst if kind == "card" else {}); return
	## The card itself, 40 x 52, drawn at the origin of whatever is drawing: a thumbnail, or a card lying on a workbench.
	## 0.92.0: the small frame of its rarity (assets/ui/card_thumbs.png) over a 1:1 part of its picture; how it was made shows even this small.
	var f: Font = DB.fonts["Jersey10-Regular"]; var ink := Color("141019")
	var s = DB.species[inst.sp]; var v: int = clampi(int(inst.v), 0, 4); var rc: Color = DB.RARITY_COL[v]
	var mc := CardMake.miscut(inst) if kind == "card" else Vector2i.ZERO; var sh_off := Vector2(signi(mc.x), signi(mc.y))      # a bad cut shows as a lopsided border
	ci.draw_rect(Rect2(4, 4, 32, 34), Color("2b2536"))
	if CardPic.has(String(inst.sp)): CardPic.draw_crop(ci, String(inst.sp), v, Rect2(4, 4, 32, 34))      # 0.92.0: its own picture, a 1:1 crop round its face
	else:
		var bg: String = String(s.biome) if ResourceLoader.exists("res://assets/cards/bg_%s.png" % s.biome) else "boss"
		ci.draw_texture_rect_region(DB.t("cards/bg_" + bg), Rect2(4, 4, 32, 34), Rect2(44, 34, 32, 34))
		var sh = CardArt.shot(inst) if kind == "card" else {"flip": false}
		DB.draw_creature(ci, inst.sp, v, CardArt.frame_of(inst) if kind == "card" else 0, Rect2(4, 5, 32, 31), Color.WHITE, bool(sh.flip), 2)
	if kind == "card" and CardMake.made(inst):                                                # dull where the ink or paper was poor
		CardMake.picture(ci, inst, Rect2(4, 4, 32, 34))
		var dull := maxi(0, -CardMake.step(inst, 0))
		if dull > 0: ci.draw_rect(Rect2(4, 4, 32, 34), Color(0.82, 0.77, 0.68, 0.12 * dull))
	ci.draw_texture_rect_region(DB.t("ui/card_thumbs"), Rect2(0, 0, 40, 52), Rect2(v * 40, 0, 40, 52))
	if mc != Vector2i.ZERO:                                                                   # the print sits off the middle: one border wider
		if mc.x != 0: ci.draw_rect(Rect2(1 if mc.x > 0 else 37, 3, 2, 46), rc.darkened(0.1))
		if mc.y != 0: ci.draw_rect(Rect2(3, 1 if mc.y > 0 else 49, 34, 2), rc.darkened(0.1))
	var st := Ring.stats(inst)
	ci.draw_string(f, Vector2(5, 48), str(st.atk), HORIZONTAL_ALIGNMENT_LEFT, -1, 16, Color("b0351f")); ci.draw_string(f, Vector2(5, 48), str(st.hp), HORIZONTAL_ALIGNMENT_RIGHT, 30, 16, Color("880e37"))
	ci.draw_rect(Rect2(17, 43, 6, 1), Color("d1c5ad"))
	if kind == "creature": ci.draw_rect(Rect2(2, 2, 13, 13), ink); ci.draw_texture_rect(DB.icon("paw"), Rect2(3, 3, 11, 11), false)
	else: CardView.num(ci, Vector2(3, 12), 10, str(st.cost), 13)
	for i in min(3, inst.mods.size()): ci.draw_rect(Rect2(31 - i * 4, 35, 3, 3), Color("141019")); ci.draw_rect(Rect2(31 - i * 4, 35, 2, 2), Color("7beed9"))
	if inst.get("show", false): ci.draw_rect(Rect2(27, 15, 10, 10), ink); ci.draw_texture_rect(DB.icon("star"), Rect2(28, 16, 8, 8), false)
	if int(inst.get("bond", 0)) > 0 and kind == "creature":
		for i in int(inst.bond): ci.draw_rect(Rect2(5 + i * 4, 35, 3, 3), Color("141019")); ci.draw_rect(Rect2(5 + i * 4, 35, 2, 2), Color("fd8b7f"))
	var fin := String(inst.get("finish", ""))
	if fin == "holo":
		var hc := [Color("fd8b7f"), Color("f6c469"), Color("fee5b9"), Color("93ea9b"), Color("84bffb"), Color("c599fb")]
		for k in 6: ci.draw_rect(Rect2(2 + k * 6, 2, 6, 1), hc[k]); ci.draw_rect(Rect2(2 + k * 6, 49, 6, 1), hc[5 - k])
		ci.draw_line(Vector2(6, 32), Vector2(24, 6), Color(0.8, 1, 1, 0.35), 2.0)
	if String(inst.get("promo", "")) != "":                                                  # 1.1.0: a promo: gold along its edges, and a star in the picture's corner
		ci.draw_rect(Rect2(2, 2, 36, 1), Color("e6b832")); ci.draw_rect(Rect2(2, 49, 36, 1), Color("e6b832"))
		ci.draw_rect(Rect2(28, 28, 9, 9), ink); ci.draw_texture_rect(DB.icon("star"), Rect2(29, 29, 7, 7), false)
	if int(inst.get("slab", 0)) > 0: ci.draw_rect(Rect2(13, 0, 14, 10), ink); ci.draw_rect(Rect2(14, 1, 12, 8), Color("d0deff")); ci.draw_string(f, Vector2(14, 9), str(int(inst.slab)), HORIZONTAL_ALIGNMENT_CENTER, 12, 16, ink)
