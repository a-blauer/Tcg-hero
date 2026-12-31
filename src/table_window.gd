class_name TableWindow
extends GameWindow
## 0.88.0: sitting down at one of the Gilded Hand's tables: each of you puts the buy-in on the table and the winner takes both. Play, or leave them to their
## drink. 1.25.0: from your own chair, as with those who play for the travel tools (duel_window.gd): they sit across from you with their cards up, both
## buy-ins lie on the cloth, and the paper at the right says how hard they play and what for. (It was a small window with a small face.)
var p := {}

func cover() -> String: return "red"
func _init(h, player: Dictionary) -> void:
	hud = h; p = player; frame("The Gilded Hand", 632, 352); rebuild()

func why_not() -> String:
	## Why you cannot sit down right now, or "".
	if int(p.get("pack", 0)) > 0 and int(p.stake) > 0 and G.tavern_out(String(p.name)): return "You won their pack today. They will have another tomorrow."
	if G.funds() < Coin.q(int(p.stake)): return "You need %s gold to buy in." % Coin.s(int(p.stake))
	return ""

func says() -> String:
	## What they say as you sit down: something else once you have beaten them.
	var f: Array = DB.TAVERN_FACES.get(String(p.name), []); return "Have a seat." if f.is_empty() else String(f[2 if G.tavern_beaten().has(String(p.name)) else 1])

func refresh() -> void:
	var tier: Array = DB.TAVERN_TIERS[int(p.tier)]; var stake := int(p.stake); sub_label.text = "A game with %s" % String(p.name); var st := Desk.page(self, "duel")
	# ---- the scene: them, the table in front of them, and the two buy-ins on it
	Desk.put(st, Bust.new().setup(String(p.actor), float(p.hue)), Vector2(46, 31), Vector2(168, 172)); var tb := AtlasTexture.new(); tb.atlas = DB.t("ui/desk_duel"); tb.region = DuelWindow.TABLE; Desk.pic(st, tb, DuelWindow.TABLE.position)
	Desk.put(st, Bust.Says.new().setup(says(), 150.0), Vector2(212, 19))
	if stake > 0:
		var pk := int(p.get("pack", 0))
		for k in 2 if pk == 0 else 1: _pile(st, Vector2(94 + k * 150, 214 + (1 - k) * 14), clampi(2 + int(p.tier), 2, 5)); Desk.words(st, ["Your buy-in", "Theirs"][k], Vector2(66 + k * 150, 232 + (1 - k) * 14), 84, "Light", 13, HORIZONTAL_ALIGNMENT_CENTER)
		if pk > 0:                                                         # what they play for lies on their side of the cloth
			var gone := why_not() != "" and G.tavern_out(String(p.name)); Desk.paint(st, Vector2(240, 190), Vector2(40, 60), func(ci): if not gone: ci.draw_rect(Rect2(3, 50, 34, 4), Color(0, 0, 0, 0.35)); ci.draw_texture_rect_region(DB.t("dig/packs"), Rect2(1, -8, 38, 61), Rect2((pk - 1) * PackOpen.PW, PackOpen.PH * 2.0, PackOpen.PW, PackOpen.PH)); ci.draw_rect(Rect2(5, 10, 30, 23), UIKit.NIGHT); Desk.crop(ci, {"sp": Foil.poster(pk), "v": pk}, Rect2(5, 9, 30, 25)))
			Desk.words(st, "Their pack" if not gone else "Won today", Vector2(216, 244), 88, "Light", 13, HORIZONTAL_ALIGNMENT_CENTER)
	else: Desk.words(st, "Nothing on the table: this one is for practice", Vector2(56, 229), 262, "Light", 14, HORIZONTAL_ALIGNMENT_CENTER)
	# ---- the paper: who they are, how hard they play, what it costs
	var at: Rect2 = DuelWindow.PAPER; var x := at.position.x; var y := at.position.y; var w := at.size.x; var m: Dictionary = DB.RING_MASTERS.get(String(p.name), {})
	Desk.words(st, String(p.name), Vector2(x, y - 2), w, "Title", 20); y += 21
	var col: Color = (tier[2] as Color).darkened(0.42); Desk.words(st, String(tier[0]), Vector2(x, y), 60, "Strong", 15).add_theme_color_override("font_color", col)
	Desk.paint(st, Vector2(x + 48, y + 5), Vector2(60, 10), func(ci):
		for k in 4: ci.draw_rect(Rect2(k * 9, 0, 7, 7), UIKit.INK); ci.draw_rect(Rect2(k * 9 + 1, 1, 5, 5), col if k <= int(p.tier) else UIKit.PAPER_LO), "How hard they play: %s" % String(tier[0])); y += 20
	var how := "Plays whatever cards they have from %s." % String(DB.BIOME[String(p.island)].name) if m.is_empty() and int(tier[4]) == 0 else "Plays with %s." % String(Ring.STYLE[Ring.style_of(String(p.name))].words)
	Desk.text(st, how, Vector2(x, y), w, "", 14, 2); y += Desk.tall(how, w, "", 14) + 4.0
	Desk.rule(st, Vector2(x, y), w); y += 5
	if stake == 0: Desk.text(st, "Your first game is free. They will teach you how to play.", Vector2(x, y), w, "", 14, 3); y += 34
	else:
		if int(p.get("pack", 0)) > 0: Desk.words(st, "If you win", Vector2(x, y + 18), 80, "Soft", 14); Desk.words(st, "a %s" % Foil.name_of(int(p.pack)), Vector2(x + 60, y + 18), w - 60, "Strong", 15, HORIZONTAL_ALIGNMENT_RIGHT); Desk.words(st, "%s sells them for %s gold" % ["Vellum & Vane", Coin.s(Foil.price(int(p.pack)))], Vector2(x, y + 35), w, "Soft", 13)
		for r in [["Your buy-in", stake], ["The winner gets", stake * 2]] if int(p.get("pack", 0)) == 0 else [["Your buy-in", stake]]: Desk.words(st, String(r[0]), Vector2(x, y), 110, "Soft", 14); Desk.icon(st, "gold", Vector2(x + w - 62, y)); Desk.words(st, Coin.s(int(r[1])), Vector2(x + w - 44, y), 44, "Strong", 15, HORIZONTAL_ALIGNMENT_RIGHT); y += 18
	if int(p.get("pack", 0)) > 0 and stake > 0: y += 36
	Desk.rule(st, Vector2(x, y + 2), w); y += 7
	var lent: int = G.house_lends()                                    # 1.8.0: nobody is turned away for want of cards
	if lent > 0: var t := "Your deck has %s. The house lends you %s to fill it." % [DB.n(Ring.DECK - lent, "card"), DB.n(lent, "basic one")] if lent < Ring.DECK else "The house lends you a deck of %d basic cards." % Ring.DECK; Desk.text(st, t, Vector2(x, y), w, "Soft", 14, 3); y += Desk.tall(t, w, "Soft", 14) + 4.0
	if G.tavern_beaten().has(String(p.name)): Desk.words(st, "You have beaten them before", Vector2(x, y), w, "Green", 14)
	var why := why_not(); var f := footer(); f.add_child(UIKit.button("Leave", func(): hud.close_window(), "Ghost")); f.add_child(UIKit.label(why, "Soft")); f.add_child(UIKit.spacer())
	var pb := UIKit.button("Play" if stake == 0 else "Play for %s gold" % Coin.s(stake), play, "GoldButton"); pb.name = "Play"; pb.disabled = why != ""; pb.tooltip_text = why if why != "" else ("You can't lose anything." if stake == 0 else ("Win, and their booster pack is yours. Lose, and they keep your buy-in. If it's a draw, you get it back." if int(p.get("pack", 0)) > 0 else "Both players put in their buy-in. The winner takes both. If it's a draw, you get yours back.")); f.add_child(pb)

func _pile(st: Control, at: Vector2, n: int) -> void:
	## A few coins on the cloth.
	Desk.paint(st, at, Vector2(30, 20), func(ci):
		for k in n:
			var o := Vector2([0, 11, 5, 16, 9][k], [8, 9, 3, 4, 0][k]); ci.draw_rect(Rect2(o + Vector2(1, 6), Vector2(12, 4)), Color(0.05, 0.03, 0.08, 0.35))
			for q in 2: ci.draw_rect(Rect2(o + Vector2(0, 5 - q * 3), Vector2(12, 4)), UIKit.INK); ci.draw_rect(Rect2(o + Vector2(1, 5 - q * 3), Vector2(10, 3)), Color("b8862b")); ci.draw_rect(Rect2(o + Vector2(1, 5 - q * 3), Vector2(10, 1)), Color("f2c84b")))

func play() -> void:
	## The buy-in goes on the table and the game begins. Leaving before the end forfeits the pot.
	if why_not() != "": Sfx.play("error"); rebuild(); return
	var cfg: Dictionary = G.tavern_sit(p)
	if cfg.is_empty(): Sfx.play("error"); rebuild(); return
	Sfx.play("coin", 0.6); var hh = hud; var who := String(p.name); var stake := int(p.stake)
	hh.close_window(false); var rw := RingWindow.new(hh, cfg); hh.open(rw)
	G.changed.connect(rw._purse)                                       # the Ring's own page is never laid out again, so its gold would not show the pot coming in
	rw.tree_exiting.connect(func():
		if rw.phase != "over" and stake > 0: G.toast.emit("You left the table. %s keeps your buy-in." % who, "house"))
