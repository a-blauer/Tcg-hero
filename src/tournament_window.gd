class_name TournamentWindow
extends GameWindow
## 1.2.0: the steward's desk at the Champions' Hall. Before you enter (1.6.0): the Regional Championship, what it costs and pays, and when
## the doors open, beside how you have done in the shop tournaments that are the way into it. Once you are in: tonight's bracket, drawn as a bracket (eight, four, two, the champion), with your road through it lit, the
## prizes beside it, and the match you play next.

const BW := 384.0
const BH := 236.0
var board: Control
var slot_rects := {}                 # "round:place" -> where that name is drawn on the board (for the tests)

func cover() -> String: return "purple"
func _init(h) -> void:
	hud = h; frame("Champions' Hall", 632, 352); rebuild()

func refresh() -> void:
	if G.tour().is_empty(): _lobby()
	else: _bracket()

# ---------------------------------------------------------------- before you enter
func _lobby() -> void: DeskTown.arena(self)      # 1.6.0: only the Regional Championship is played here, every tenth day. The other three are held at card shops, your own among them.

func _enter(i: int) -> void:
	if G.tour_enter(i): Sfx.play("level_up", 0.6); rebuild()
	else: Sfx.play("error")

# ---------------------------------------------------------------- the bracket
func _bracket() -> void:
	var tr := G.tour(); var c: Dictionary = DB.TOURNEYS[int(tr.tier)]; var rv := G.tour_rival()
	var stage := "Finished" if bool(tr.over) else ("For third place" if bool(tr.third) else String(DB.TOUR_ROUNDS[int(tr.round)]))
	body.add_child(UIKit.page_head(String(c.name), "Tonight's bracket.", [[stage, "Round"], [Coin.s(int(c.fee)), "Buy-in"], ["%d" % Ring.deck_power(G.deck_cards().slice(0, 8)), "Strength"]]))
	var row := UIKit.hbox(6); row.size_flags_vertical = Control.SIZE_EXPAND_FILL; body.add_child(row)
	var well := PanelContainer.new(); well.theme_type_variation = "Well"; row.add_child(well)
	board = Control.new(); board.name = "Bracket"; board.custom_minimum_size = Vector2(BW, BH); board.draw.connect(_draw_board); well.add_child(board)
	var side := UIKit.vbox(3); side.size_flags_horizontal = Control.SIZE_EXPAND_FILL; row.add_child(side)
	side.add_child(UIKit.section("Prizes"))
	for k in 3:
		var pr := UIKit.hbox(4); side.add_child(pr); var won_it: bool = bool(tr.over) and int(tr.place) == k + 1
		var med := UIKit.icon_rect("star"); med.modulate = [Color("ffd24a"), Color("d8dde6"), Color("d08a52")][k]; med.size_flags_vertical = Control.SIZE_SHRINK_CENTER; pr.add_child(med)
		pr.add_child(UIKit.label(["1st", "2nd", "3rd"][k], "Gold" if won_it else "")); pr.add_child(UIKit.spacer()); pr.add_child(UIKit.label("%s gold" % Coin.s(int(c.prize[k])), "Gold" if won_it else "Soft"))
	side.add_child(UIKit.label("The champion also wins the Championship's own holo Mythic card." if int(tr.tier) == 3 else "The champion also wins a %s card." % ["Common", "Uncommon", "Rare", "Epic", "Mythic"][int(c.v)].to_lower(), "Caption", true))
	side.add_child(HSeparator.new())
	if bool(tr.over):
		var pl := int(tr.place)
		side.add_child(UIKit.section("Your results")); side.add_child(UIKit.label(["", "Champion!", "Second place.", "Third place.", "Fourth. No prize.", "You lost in the quarter-final."][mini(pl, 5)], "Gold" if pl <= 3 else "Soft", true))
		side.add_child(UIKit.label("The next Championship is in %d days." % DB.TOUR_EVERY, "Caption", true))
	else:
		side.add_child(UIKit.section("Your next match")); var who := UIKit.label(String(tr.names[rv]), "Title"); who.clip_text = true; side.add_child(who)
		var rnd := 1 if bool(tr.third) else int(tr.round)
		side.add_child(UIKit.label(["Plays consistently.", "Rarely makes a mistake.", "The best deck here tonight."][rnd] if not bool(tr.third) else "The other player who lost in the semi-finals.", "Soft", true))
		var gap := UIKit.spacer(); gap.size_flags_vertical = Control.SIZE_EXPAND_FILL; side.add_child(gap)
		var pb := UIKit.button("Play the %s" % ("match for third place" if bool(tr.third) else String(DB.TOUR_ROUNDS[int(tr.round)]).to_lower()), _play, "Primary"); pb.name = "Play"; side.add_child(pb)

func _play() -> void:
	var hh = hud; var cfg := G.tour_match(); hh.close_window(false); hh.open(RingWindow.new(hh, cfg))

func _name_of(tr: Dictionary, pl: int) -> String: return "" if pl < 0 else plate(String(tr.names[pl]))
static func plate(n: String) -> String: return String(DB.RING_MASTERS[n].short) if DB.RING_MASTERS.has(n) else n      # a name as it goes on the board: a master by the short one

func _draw_board() -> void:
	## Eight names down the left, then four, two, and the champion's plate; lines joining each pair to where its winner goes. Your own name
	## is gold wherever it stands; a beaten player's name is dimmed.
	var tr := G.tour(); slot_rects = {}
	if tr.is_empty(): return
	var f: Font = DB.fonts["Jersey10-Regular"]; var ch := 17.0; var colx := [4.0, 110.0, 204.0, 298.0]; var colw := [96.0, 84.0, 84.0, 84.0]
	var ink := Color("1a1220"); var line := Color("8a7a5c"); var lost := {}
	for rnd in 3:                                                    # who is out: everyone in a played round who did not go through
		var sl := G.tour_slots(rnd); var win: Array = tr.res[rnd]
		if win.size() == sl.size() / 2:
			for pl in sl:
				if int(pl) >= 0 and not win.has(int(pl)): lost[int(pl)] = true
	for i in 4: board.draw_string(f, Vector2(colx[i], 11), ["Quarter-finals", "Semi-finals", "Final", "Champion"][i], HORIZONTAL_ALIGNMENT_CENTER, colw[i], 16, Color("cdbf9c"))
	var ys := []
	for rnd in 4:
		var sl := G.tour_slots(rnd) if rnd < 3 else ((tr.res[2] as Array).duplicate() if (tr.res[2] as Array).size() == 1 else [-1]); var n := sl.size(); var col_y := []
		for k in n:
			var y := 0.0
			if rnd == 0: y = 19.0 + k * 24.0 + floorf(k / 2.0) * 8.0
			else: y = (float(ys[rnd - 1][k * 2]) + float(ys[rnd - 1][k * 2 + 1])) / 2.0
			col_y.append(y)
			var cw: float = colw[rnd]; var r := Rect2(colx[rnd], y, cw, ch); var pl := int(sl[k]); slot_rects["%d:%d" % [rnd, k]] = r
			var me := pl == 0; var out: bool = lost.has(pl) and not (rnd == 3)
			if rnd > 0 and rnd < 3 and pl >= 0 and (tr.res[rnd] as Array).size() == sl.size() / 2 and not (tr.res[rnd] as Array).has(pl): out = true
			elif rnd < 3 and pl >= 0 and ((tr.res[rnd] as Array).size() != sl.size() / 2 or (tr.res[rnd] as Array).has(pl)): out = false      # still standing in this round
			var bg := Color("3a2a1c") if pl < 0 else ((Color("4a3a1c") if out else Color("6a4a12")) if me else (Color("2c2430") if out else Color("4a3626")))
			if rnd == 3 and pl >= 0: bg = Color("8a6410")
			board.draw_rect(r, ink); board.draw_rect(r.grow(-1), bg)
			if me and not out: board.draw_rect(r, Color("ffd24a"), false, 1.0)
			var nm := _name_of(tr, pl); var colr := (Color("a8946a") if out else Color("ffe9a8")) if me else (Color("8a8090") if out else Color("f4ead2"))
			if nm == "": nm = "…" if rnd < 3 else "?"; colr = Color("8a7a5c")
			var fs := 14
			while fs > 10 and f.get_string_size(nm, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x > cw - 6.0: fs -= 1
			if f.get_string_size(nm, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x > cw - 6.0: nm = nm.split(" ")[0]
			board.draw_string(f, r.position + Vector2(3, 12), nm, HORIZONTAL_ALIGNMENT_LEFT, cw - 6.0, fs, colr)
			if rnd > 0:                                                 # the two it came from, joined to it
				var a := float(ys[rnd - 1][k * 2]) + ch / 2.0; var b := float(ys[rnd - 1][k * 2 + 1]) + ch / 2.0; var x0: float = colx[rnd - 1] + colw[rnd - 1]; var xm := x0 + 5.0
				var lc := Color("ffd24a") if (me and rnd <= 3) else line
				board.draw_line(Vector2(x0, a), Vector2(xm, a), line, 1.0); board.draw_line(Vector2(x0, b), Vector2(xm, b), line, 1.0); board.draw_line(Vector2(xm, a), Vector2(xm, b), line, 1.0)
				board.draw_line(Vector2(xm, y + ch / 2.0), Vector2(colx[rnd], y + ch / 2.0), lc, 1.0)
		ys.append(col_y)
	# the match for third place, under the final
	var ty := BH - 24.0; board.draw_string(f, Vector2(colx[2], ty - 3.0), "Third place", HORIZONTAL_ALIGNMENT_LEFT, 178.0, 16, Color("cdbf9c"))
	var third := ""
	if (tr.res[3] as Array).size() == 1: third = "You" if int(tr.res[3][0]) == 0 else String(tr.names[int(tr.res[3][0])])
	elif bool(tr.third): third = "You or %s" % _name_of(tr, int(tr.third_rival))
	var r3 := Rect2(colx[2], ty, 178.0, ch); board.draw_rect(r3, ink); board.draw_rect(r3.grow(-1), Color("6a4a12") if third == "You" else Color("3a2a1c")); slot_rects["third"] = r3
	board.draw_string(f, r3.position + Vector2(3, 12), third if third != "" else "The losers of the semi-finals", HORIZONTAL_ALIGNMENT_LEFT, r3.size.x - 6.0, 16 if third != "" else 13, Color("ffe9a8") if third == "You" else Color("cdbf9c"))
