class_name DeskWren
## 1.18.0: Wren's page: who she is and what you can ask at the left, her answer on the open notebook at the right, with a row of pictures under it that show the
## same thing: what to pick up, where to take it, what comes of it.

## What the pictures are: "icon:" a thing, "fix:" a station, "foe:" an enemy of a zone, "tool:" a travel tool, "kit:" a piece of the interface, "up:" a mark of the Staff page, "hall" the finished Hall.
const MAKE := [["icon:deck", "Pick a card you know"], ["fix:card_press", "Print it"], ["fix:card_cutter", "Cut it"], ["fix:market_stall", "Put it on show"]]
const LEARN := [["foe:meadow", "Beat an enemy"], ["icon:essence", "Store the essence"], ["fix:imbue_altar", "Learn a new card"], ["fix:card_press", "Print it any time"]]
const PICS := {
	"Where do cards come from?": MAKE,
	"How do I learn new cards?": LEARN,
	"Where do I find better essence?": [["orb:1", "4 for a Common"], ["orb:2", "2 for an Uncommon"], ["orb:3", "1 for a Rare"], ["orb:5", "1 for a Mythic"]],
	"What about the creatures themselves?": [["beast:0", "They fight back"], ["icon:essence", "Now and then, essence"]],
	"How is the shop laid out?": [["fix:town_hall", "The counter, in front"], ["fix:market_stall", "Cases for customers"], ["fix:card_press", "Stations, in back"], ["kit:sign_open", "The sign on the door"]],
	"How do I unlock stations?": [["icon:gold", "Sell cards"], ["fix:mailbox", "Fill special orders"], ["icon:star", "The rank goes up"], ["fix:smelter", "New stations open"]],
	"How do I get staff to make things?": [["icon:pop", "Give someone the job"], ["icon:fiber", "Load materials"], ["fix:paper_mill", "They work"], ["icon:paper", "It lands in stock"]],
	"What do staff cost?": [["up:wages", "A wage each working day"], ["up:promote", "Days earn a promotion"], ["up:quick", "You pick the upgrade"], ["up:leave", "Or put them on leave"]],
	"How does the shop sell?": [["fix:market_stall", "Put cards on show"], ["kit:sign_open", "Open from 2 to 8"], ["fix:town_hall", "Serve at the counter"], ["icon:gold", "Take the gold"]],
	"Why don't my expensive cards sell?": [["orb:1", "Cheap cards for most"], ["orb:3", "Rares for a few"], ["orb:5", "Mythics now and then"]],
	"How do I fight well?": [["icon:shield", "Block at the red flash"], ["icon:sk_step", "Dash off marked ground"], ["icon:sword", "Hold to charge"], ["icon:mana", "Hits give mana back"]],
	"How do I gain levels?": [["icon:sword", "Fight"], ["icon:map", "Explore"], ["icon:hammer", "Work the stations"], ["icon:deck", "Play cards"]],
	"How do I dig?": [["icon:pick_0", "Hold left on the wall"], ["icon:essence", "What glows is worth it"], ["icon:pick_2", "Better tools, harder rock"]],
	"What can I build underground?": [["prop:torch", "Lights"], ["icon:seed_woad", "A garden"], ["prop:dg_beam", "Beams"], ["thing:dg_digger", "Machines"]],
	"How do I go farther down?": [["foe:meadow", "Beat the lord"], ["icon:gold", "Pay the buy-in"], ["tool:forest", "Win the tool"], ["thing:dg_lift", "Take the lift"]],
	"What is the Grand Card Hall?": [["hall", "The finished Hall"], ["icon:gold", "Gold"], ["icon:stone", "Materials"], ["trophy:meadow", "Boss trophies"]],
	"What is the Ring?": [["fix:tavern", "Sit down at a table"], ["icon:deck", "Play your deck"], ["icon:star", "Win a card each day"]],
	"What are the relics for?": [["foe:meadow", "Beat a lord"], ["icon:heart", "Its relic helps you"], ["thing:dg_lift", "All twelve: the bottom"]]}
## For "What should I do next?", by goal.
const GOAL := {"foe": [["foe:meadow", "Beat an enemy"], ["icon:essence", "Pick up its essence"], ["icon:wood", "Cut trees on the way"], ["icon:stone", "Break rocks"]], "print": MAKE, "card": MAKE, "store": MAKE, "case": [["fix:market_stall", "Put cards on show"], ["kit:sign_open", "Open from 2 to 8"]], "five": MAKE, "learn": LEARN,
	"sell": [["fix:market_stall", "Put cards on show"], ["kit:sign_open", "Open from 2 to 8"], ["fix:town_hall", "Serve at the counter"], ["icon:gold", "Your first gold"]], "duel": [["fix:tavern", "Sit down at a table"], ["icon:deck", "Play a game"]],
	"press": [["icon:fiber", "Gather fiber"], ["fix:paper_mill", "Build a Paper Vat"], ["icon:paper", "Make paper"]], "blank": [["icon:woad", "Gather pigment"], ["fix:ink_vat", "Build an Ink Mill"], ["icon:ink_c", "Grind the inks"]],
	"cave": [["icon:potion", "Bring potions"], ["foe:cave", "Go below"], ["icon:essence", "More essence there"]], "tool": [["icon:gold", "Pay the buy-in"], ["fix:tavern", "Three tries"], ["tool:forest", "Win your first tool"], ["thing:dg_lift", "Take the lift"]], "down": [["thing:dg_lift", "Take the lift"], ["icon:essence", "New essence"], ["icon:deck", "New cards"]], "chief": [["foe:meadow", "Beat the chief"], ["thing:dg_digger", "His plans"]], "machine": [["icon:ingot", "Iron bars"], ["thing:dg_digger", "Set it down"], ["icon:coal", "Coal, and it digs"]],
	"worker": [["icon:pop", "Hire someone"], ["up:wages", "10 gold each working day"], ["fix:town_hall", "They serve for you"]], "hall2": [["icon:wood", "Bring wood"], ["icon:stone", "And stone"], ["icon:house", "Expand the shop"]],
	"hall1": [["trophy:meadow", "The Slime King's crown"], ["icon:gold", "Gold and materials"], ["hall", "The Hall, one day"]], "deck": [["icon:deck", "25 of your cards"], ["icon:essence", "Spells count too"], ["fix:tavern", "Play them"]], "dungeon": [["icon:potion", "Bring potions"], ["foe:cave", "Fight your way down"], ["icon:star", "Beat the boss"]],
	"fourth": [["foe:forest", "Beat two more lords"], ["tool:autumn", "Win two more tools"], ["thing:dg_lift", "The lift goes on"]], "eighth": [["icon:pick_3", "Mithril tools"], ["thing:dg_lift", "The lift goes on"]], "bottom": [["foe:tundra", "All twelve lords"], ["thing:dg_lift", "All the way down"]], "keeper": [["icon:potion", "Bring potions"], ["icon:sword", "Your best weapon"]], "study": [["fix:library", "Study Shelves"], ["icon:book", "Pay for a study"]], "bounty": [["icon:star", "Take a job"], ["icon:gold", "Claim your pay"]],
	"cup": [["icon:deck", "Twenty cards"], ["fix:tavern", "Host a tournament"], ["icon:star", "Win it"]], "mythic": [["orb:5", "Mythic essence"], ["icon:deck", "The rarest card"]], "relics": [["foe:meadow", "Lords"], ["icon:heart", "Six relics"]],
	"city": [["icon:house", "Expand the shop"], ["icon:star", "Up to a Factory"]], "vault": [["thing:dg_lift", "The bottom"]], "grand": [["hall", "All twelve stages"]]}

static func page(win) -> void:
	var st := Desk.page(win, "wren"); var q := String(win.topic); var text := String(DB.MENTOR[q]); var goal := int(G.state.journal); var pics: Array = PICS.get(q, [])
	if text == "":
		if goal < DB.JOURNAL.size(): text = "Your next goal is: %s. %s Come back when you have done it." % [DB.JOURNAL[goal][1], DB.JOURNAL[goal][2]]; pics = GOAL.get(String(DB.JOURNAL[goal][0]), [])
		else: text = "You have done everything in your grandmother's journal. The rest is up to you."; pics = [["hall", "The Hall"], ["orb:5", "The rarest cards"], ["icon:house", "A bigger shop"]]
	Desk.put(st, Bust.new().setup("actors/wren"), Vector2(9, 9), Vector2(150, 141)); Desk.words(st, "Wren", Vector2(166, 24), 67, "LightTitle", 19, HORIZONTAL_ALIGNMENT_CENTER); Desk.text(st, "She ran the press for your grandmother. Ask her anything.", Vector2(167, 50), 65, "Light", 13, 6, HORIZONTAL_ALIGNMENT_CENTER)      # 1.25.0: at her own size
	var list := Control.new(); list.mouse_filter = Control.MOUSE_FILTER_PASS; var i := 0; list.custom_minimum_size = Vector2(218, DB.MENTOR.size() * 24.0)
	for k in DB.MENTOR:
		var on: bool = k == q; Desk.hot(list, Vector2(0, i * 24.0), Vector2(216, 22), func(b): b.draw_style_box(UIKit.paper_box(Color("fddcb0") if on else (UIKit.PAPER_HI if b.is_hovered() else Color("e5d4b0")), UIKit.LINE, 0, 0, UIKit.BRASS if on else Color(0, 0, 0, 0)), Rect2(0, 0, 216, 22)); Desk.draw_words(b, String(k), Vector2(9, 1), 202.0, 15, UIKit.INK, HORIZONTAL_ALIGNMENT_LEFT, on), func(): win.topic = k; win.rebuild()); i += 1
	win.keep_scroll(Desk.scroll(st, list, Vector2(11, 162), Vector2(226, 132)), 0.0)
	var s := Desk.sheet(st, "note", Vector2(252, 6), Vector2(349, 290), "gold"); Desk.words(s, q, Vector2(16, 12), 317, "Title", 19); Desk.rule(s, Vector2(16, 35), 317); Desk.text(s, "\"%s\"" % text, Vector2(16, 42), 317, "", 15, 0)
	var n := pics.size(); var top := 42.0 + Desk.tall("\"%s\"" % text, 317, "", 15) + 8.0
	if n == 0 or top > 196.0: return                                    # a long answer needs the page to itself
	var h := clampf(290.0 - 38.0 - top, 60.0, 92.0); var y := 290.0 - 38.0 - h; var w := 76.0; var gap := 5.0; var x := roundf((349.0 - (n * w + (n - 1) * gap)) / 2.0)
	for p in pics:
		_picture(s, String(p[0]), Vector2(x, y), Vector2(w, h)); Desk.text(s, String(p[1]), Vector2(x - 2, y + h + 2), w + 4, "Soft", 13, 2, HORIZONTAL_ALIGNMENT_CENTER); x += w + gap
static func _picture(into: Control, key: String, at: Vector2, sz: Vector2) -> void:
	## One picture in a sunk frame.
	Desk.box(into, UIKit.sunk_box(Color("1f150e"), UIKit.NIGHT, 2, 2), at, sz); var id := key.get_slice(":", 1); var t: Texture2D = null; var k := 1.0
	match key.get_slice(":", 0):
		"orb": Desk.paint(into, at, sz, func(ci): AltarView.orb(ci, sz / 2.0, 20.0 if sz.y > 80.0 else 15.0, DB.ESSENCE_COL[int(id)], 0.0, 1.0)); return
		"icon": t = UIKit.smooth(DB.icon(id), 3 if sz.y > 80.0 else 2)
		"kit": t = UIKit.kit(id)
		"up": t = DeskStaff.art(id, 48)
		"fix": t = DB.fixture_tex(id)
		"tool": t = Travel.icon(id, 48)
		"trophy": t = Trophy.icon(id, 48)
		"hall": t = DB.t("world/grand_hall_12")
		"beast": t = DB.creature_frame(String(DB.by_biome["meadow"][int(id)]), 0, 0)
		"prop": t = _tight(DB.prop_tex(id)); k = 2.0
		"thing": t = _tight(DigThings.thing_tex(id)); k = 2.0 if t.get_width() < 34 else 1.0
		"foe": var fs: Array = DB.foes_by_biome.get(id, DB.foes_by_biome["meadow"]); t = _tight(DB.creature_frame(String(fs[0]), 0, 0)); k = 2.0
	if t == null: t = UIKit.smooth(DB.icon("star"), 2)
	var ts := t.get_size() * k; var f := minf(1.0, minf((sz.x - 6.0) / ts.x, (sz.y - 6.0) / ts.y)); ts = (ts * f).round(); var r := TextureRect.new(); r.texture = t; r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; r.stretch_mode = TextureRect.STRETCH_SCALE; r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	r.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST if f >= 1.0 else CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS; Desk.put(into, r, at + ((sz - ts) / 2.0).round(), ts)
static func _tight(t: Texture2D) -> Texture2D:
	## A picture without the empty space round it, so that a torch or a goblin fills its frame.
	if t == null: return null
	var im := t.get_image(); if im == null: return t
	if im.is_compressed(): im.decompress()
	var r := im.get_used_rect(); return ImageTexture.create_from_image(im.get_region(r)) if r.size.x > 0 else t
