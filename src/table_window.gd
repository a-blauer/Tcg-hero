class_name TableWindow
extends GameWindow
## 0.88.0: sitting down at one of the Gilded Hand's tables. Who is there, how hard they play, and what it costs to play them: each of you
## puts the buy-in on the table and the winner takes both. Play, or leave them to their drink.
var p := {}

func cover() -> String: return "red"
func _init(h, player: Dictionary) -> void:
	hud = h; p = player; frame(String(p.name), 300, 0); rebuild()

func why_not() -> String:
	## Why you cannot sit down right now, or "".
	if G.funds() < Coin.q(int(p.stake)): return "You need %s gold to buy in." % Coin.s(int(p.stake))
	return ""

func refresh() -> void:
	var tier: Array = DB.TAVERN_TIERS[int(p.tier)]
	var hp := UIKit.hero(10); body.add_child(hp[0]); var row: HBoxContainer = hp[1]
	var plate := PanelContainer.new(); plate.theme_type_variation = "Well"; var face := TextureRect.new(); face.texture = DB.portrait(String(p.actor)); face.custom_minimum_size = Vector2(64, 64)
	face.stretch_mode = TextureRect.STRETCH_KEEP_CENTERED; face.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST; Looks.vary(face, String(p.actor), float(p.hue)); face.mouse_filter = Control.MOUSE_FILTER_IGNORE; plate.add_child(face); row.add_child(plate)
	var v := UIKit.vbox(3); v.alignment = BoxContainer.ALIGNMENT_CENTER; v.size_flags_horizontal = Control.SIZE_EXPAND_FILL; row.add_child(v)
	var lvl := UIKit.hbox(5); v.add_child(lvl)
	var word := UIKit.label(String(tier[0]), "LightTitle"); word.add_theme_color_override("font_color", tier[2]); lvl.add_child(word)
	var pips := Control.new(); pips.custom_minimum_size = Vector2(4 * 8, 10); pips.size_flags_vertical = Control.SIZE_SHRINK_CENTER; pips.mouse_filter = Control.MOUSE_FILTER_IGNORE      # how hard, as four marks: one lit for Easy, all four for a Master
	pips.draw.connect(func():
		for i in 4: pips.draw_rect(Rect2(i * 8, 2, 6, 6), tier[2] if i <= int(p.tier) else Color(1, 1, 1, 0.16)))
	lvl.add_child(pips)
	var m: Dictionary = DB.RING_MASTERS.get(String(p.name), {})
	v.add_child(UIKit.label(("Plays with %s." % String(Ring.STYLE[m.style].words)) if not m.is_empty() else ("Plays a %s deck." % String(DB.BIOME[String(p.island)].name)), "CaptionLight", true))
	var stakes := UIKit.card(2); body.add_child(stakes[0])
	if int(p.stake) == 0: stakes[1].add_child(UIKit.label("Your first game is free. They will teach you how to play.", "", true))
	else: stakes[1].add_child(_line("Your buy-in", int(p.stake))); stakes[1].add_child(_line("The winner gets", int(p.stake) * 2))
	var lent: int = G.house_lends()                                    # 1.8.0: nobody is turned away for want of cards
	if lent > 0: body.add_child(UIKit.note("Your deck has %d cards. The house lends you %d basic ones to fill it." % [Ring.DECK - lent, lent] if lent < Ring.DECK else "The house lends you a deck of 20 basic cards.", "Soft"))
	if DB.REGULARS.any(func(rg): return String(rg[0]) == String(p.name)) and not G.tavern_beaten().has(String(p.name)):
		body.add_child(UIKit.note("The first time you beat them, you also win a card from their deck.", "Soft"))
	var why := why_not()
	if why != "": body.add_child(UIKit.note(why, "Warn"))
	var f := footer(); f.add_child(UIKit.button("Leave", func(): hud.close_window(), "Ghost")); f.add_child(UIKit.spacer())
	var pb := UIKit.button("Play" if int(p.stake) == 0 else "Play for %s gold" % Coin.s(int(p.stake)), play, "GoldButton"); pb.disabled = why != ""; pb.tooltip_text = why if why != "" else ("You can't lose anything." if int(p.stake) == 0 else "Both players put in their buy-in. The winner takes both. If it's a draw, you get yours back."); f.add_child(pb)

func _line(what: String, n: int) -> HBoxContainer:
	var h := UIKit.hbox(4); h.add_child(UIKit.label(what, "Soft")); h.add_child(UIKit.spacer()); h.add_child(UIKit.icon_rect("gold")); h.add_child(UIKit.label(Coin.s(n), "Strong")); return h

func play() -> void:
	## The buy-in goes on the table and the game begins. Leaving before the end forfeits the pot.
	if why_not() != "": Sfx.play("error"); rebuild(); return
	var cfg: Dictionary = G.tavern_sit(p)
	if cfg.is_empty(): Sfx.play("error"); rebuild(); return
	Sfx.play("coin", 0.6); var hh = hud; var who := String(p.name); var stake := int(p.stake)
	hh.close_window(false); var rw := RingWindow.new(hh, cfg); hh.open(rw)
	G.changed.connect(rw._purse)                                       # the Ring's own page is never laid out again, so its gold would not show the pot coming in
	rw.tree_exiting.connect(func():
		if rw.phase != "over" and stake > 0: G.toast.emit("You left the table. %s keeps the pot." % who, "house"))
