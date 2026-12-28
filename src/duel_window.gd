class_name DuelWindow
extends GameWindow
## 1.24.0: the back table of the Gilded Hand, from your chair: whoever plays for the next travel tool sits across from you with their cards up, the tool lies on
## its cushion between you, and a brass piece on the cloth stands for each try you have paid for. At the right, on paper: who they are, what they play for, how
## good they are against your own deck, and what they have shown you of theirs. All the rules are ToolDuel's. Page: art280_desks.py `duel`; people: art350_rivals.py.
const FACE := Vector2(168, 176)
const SEAT := Vector2(46, 34)                                          # where their picture lies; the table is drawn again in front of it
const TABLE := Rect2(7, 203, 360, 69)
const PAPER := Rect2(390, 12, 200, 256)
var z := ""; var says := ""; var rest_y := 174.0
var who_pic: Bust; var tool_pic: TextureRect; var bubble: Bust.Says

func cover() -> String: return "red"
func _init(h, zone: String) -> void:
	hud = h; z = zone; frame(ToolDuel.place(), 632, 352); shut_early(); rebuild()
func shut_early() -> void:
	## What they say as you sit down: the first time, or once you know each other.
	var b := ToolDuel._look(z); var f := ToolDuel.foe(z); says = String(f.hello) if int(b.get("lost", 0)) == 0 else (String(f.lost) if ToolDuel.left(z) > 0 else String(f.out))

static func _foot(t: Texture2D) -> float:
	## How far down its picture a tool reaches, so that each lies on the cushion.
	var im: Image = (t as AtlasTexture).atlas.get_image().get_region(Rect2i((t as AtlasTexture).region)) if t is AtlasTexture else t.get_image()
	if im.is_compressed(): im.decompress()
	return float(im.get_used_rect().end.y)

func refresh() -> void:
	sub_label.text = "Play for the %s" % Travel.name_of(z)
	var st := Desk.page(self, "duel")
	# ---- the scene
	who_pic = Desk.put(st, Bust.new().setup(ToolDuel.actor(z), -1.0, FACE).hold(0.0), SEAT, FACE) as Bust; who_pic.name = "Rival"      # 1.25.0: they breathe and blink as everybody seen up close does
	var tb := AtlasTexture.new(); tb.atlas = DB.t("ui/desk_duel"); tb.region = TABLE; Desk.pic(st, tb, TABLE.position)
	Desk.pic(st, Desk.tex("cushion"), Vector2(256, 206)); var ic := Travel.icon(z, 48); rest_y = 174.0 + 48.0 - _foot(ic); tool_pic = Desk.pic(st, ic, Vector2(269, rest_y)); tool_pic.tooltip_text = "%s. %s" % [Travel.name_of(z), String(Travel.TOOLS[z].say)]; tool_pic.mouse_filter = Control.MOUSE_FILTER_STOP; tool_pic.name = "Prize"
	var n := ToolDuel.left(z)
	for k in ToolDuel.TRIES: Desk.pic(st, Desk.tex("token_on" if k < n else "token_off"), Vector2(76 + k * 34, 225 - (k % 2) * 3)).name = "Token%d" % k
	if n > 0: Desk.words(st, "You have %s" % ToolDuel.tries(n), Vector2(60, 245), 130, "Light", 14, HORIZONTAL_ALIGNMENT_CENTER)
	bubble = Desk.put(st, Bust.Says.new().setup(says, 150.0, 6), Vector2(212, 19)) as Bust.Says; bubble.name = "Bubble"
	_words(st)
	# ---- what you can do
	var f := footer(); var own := ToolDuel.own_cards(); var why := ToolDuel.why(z)
	var db := UIKit.button("Your deck: %d of %d" % [own, Ring.DECK], func(): var hh = hud; hh.close_window(false); hh.open_menu("Cards"), "Small" if own >= Ring.DECK else ""); db.tooltip_text = "Open the Cards page  (%s)" % G.key_name("cards"); db.name = "Deck"; f.add_child(db)
	f.add_child(UIKit.label(why, "Soft")); f.add_child(UIKit.spacer())
	var pb := UIKit.button("Play" if n > 0 else "Pay %s gold and play" % Coin.s(Travel.price(z)), play, "GoldButton"); pb.name = "Play"; pb.disabled = why != ""
	pb.tooltip_text = why if why != "" else ("This uses one of your tries, unless it ends in a draw." if n > 0 else "The buy-in is good for %d tries. Win one of them and the %s %s yours." % [ToolDuel.TRIES, Travel.name_of(z), "are" if Travel.plural(z) else "is"]); f.add_child(pb)

func _words(st: Control) -> void:
	var f := ToolDuel.foe(z); var x := PAPER.position.x; var y := PAPER.position.y; var w := PAPER.size.x; var lv: Array = ToolDuel.LEVELS[int(f.level)]
	Desk.words(st, ToolDuel.who(z), Vector2(x, y - 2), w - 52, "Title", 20); Desk.words(st, "%d of %d" % [ToolDuel.number(z), ToolDuel.FOES.size()], Vector2(x + w - 50, y + 3), 50, "Soft", 14, HORIZONTAL_ALIGNMENT_RIGHT); y += 20
	Desk.words(st, String(f.job), Vector2(x, y), w, "Soft", 14); y += 17
	var col: Color = (lv[1] as Color).darkened(0.42); Desk.words(st, String(lv[0]), Vector2(x, y), 60, "Strong", 15).add_theme_color_override("font_color", col)
	Desk.paint(st, Vector2(x + 48, y + 5), Vector2(60, 10), func(ci):
		for k in 4: ci.draw_rect(Rect2(k * 9, 0, 7, 7), UIKit.INK); ci.draw_rect(Rect2(k * 9 + 1, 1, 5, 5), col if k <= int(f.level) else UIKit.PAPER_LO), "How hard they play: %s" % String(lv[0])); y += 20
	Desk.rule(st, Vector2(x, y), w); y += 3
	Desk.pic(st, Travel.icon(z, 24), Vector2(x, y + 2)); Desk.words(st, "Plays for the %s" % Travel.name_of(z), Vector2(x + 30, y - 1), w - 30, "Strong", 15); Desk.words(st, "%s the way into %s." % ["They open" if Travel.plural(z) else "It opens", String(DB.BIOME[z].name)], Vector2(x + 30, y + 13), w - 30, "Soft", 13); y += 31
	Desk.rule(st, Vector2(x, y), w); y += 3
	Desk.words(st, String(f.plays), Vector2(x, y), w, "", 14); y += 17
	var theirs := ToolDuel.strength(ToolDuel.deck(z)); var mine := Ring.deck_power(G.deck_cards().slice(0, 8)); var top := maxf(1.0, maxf(theirs, mine))
	for r in [["Their deck", theirs, "bar_hp"], ["Your deck", mine, "bar_xp"]]:
		Desk.words(st, String(r[0]), Vector2(x, y), 62, "Soft", 14); Desk.bar(st, float(r[1]) / top, Vector2(x + 64, y + 5), 100, 7, String(r[2])); Desk.words(st, str(int(r[1])), Vector2(x + 168, y), 32, "Strong", 14, HORIZONTAL_ALIGNMENT_RIGHT); y += 15
	Desk.rule(st, Vector2(x, y + 1), w); y += 4; var seen: Array = ToolDuel._look(z).get("seen", [])
	if seen.is_empty():
		var how := ["The buy-in gets you %d tries." % ToolDuel.TRIES, "Win one and everyone in your shop can use the %s for free." % Travel.name_of(z), "You play with %d cards of your own. The house lends you nothing here." % Ring.DECK]
		Desk.text(st, " ".join(how), Vector2(x, y), w, "Soft", 14, 5); return
	Desk.words(st, "Cards you have seen", Vector2(x, y - 1), w, "Strong", 14); y += 16; var all := _kinds(); var k := 0
	for key in all:
		var at := Vector2(x + (k % 7) * 28.5, y + (k / 7) * 28); k += 1; var two := " x2" if int(key[2]) > 1 else ""
		if not seen.has(key[0]): Desk.paint(st, at, Vector2(26, 26), _unknown)
		elif String(key[0]).begins_with("s:"): var id := String(key[0]).substr(2); Desk.card_bit(st, at, {"spell": id}, "%s%s. %s" % [String(Ring.SPELLS[id].name), two, String(Ring.SPELLS[id].text)])
		else: Desk.card_bit(st, at, {"sp": key[0], "v": key[1]}, "%s %s%s" % [String(DB.RARITY[int(key[1])]), String(DB.species[key[0]].name), two])
func _kinds() -> Array:
	## Every card of their deck once: [key, rarity, how many]; those you have seen first.
	var out := []; var at := {}
	for c in ToolDuel.deck(z):
		var key: String = ("s:" + String(c.spell)) if Ring.is_spell(c) else String(c.sp)
		if at.has(key): out[at[key]][2] = int(out[at[key]][2]) + 1
		else: at[key] = out.size(); out.append([key, int(c.get("v", 0)), 1])
	var seen: Array = ToolDuel._look(z).get("seen", []); return (out.filter(func(q): return seen.has(q[0])) + out.filter(func(q): return not seen.has(q[0]))).slice(0, 14)
static func _unknown(ci: CanvasItem) -> void:
	Desk.slip(ci); Desk.draw_words(ci, "?", Vector2(0, 2), 26, 17, UIKit.INK_SOFT, HORIZONTAL_ALIGNMENT_CENTER)

func play() -> void:
	if not ToolDuel.sit(z): Sfx.play("error"); rebuild(); return
	Sfx.play("coin" if ToolDuel.left(z) == ToolDuel.TRIES - 1 else "ui_click", 0.7); open_game(hud, z)
static func open_game(hh, zone: String) -> RingWindow:
	var cfg := ToolDuel.game(zone); hh.close_window(false); var rw := RingWindow.new(hh, cfg); hh.open(rw); G.changed.connect(rw._purse)
	rw.tree_exiting.connect(func(): if rw.phase != "over": cfg.on_leave.call())
	return rw
