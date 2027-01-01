class_name RingWindow
extends GameWindow
## The Ring, at the table: play a card and the creature itself steps out into a lane and fights.
##
## 0.88.0: the table was laid out again. Your side is on the left (blue), the rival's on the right (red); the rival's hand and spirit run
## along the top, yours along the bottom: spirit on the left, the hand in the middle, and on the right what a fight would do and the Fight
## button. A card is dragged onto its place (or clicked, then its place); while it is held, where it can go glows, everything else is dimmed,
## and what it would do is shown on the table before you let go. Every spell has its own effect on the table, for both players.

const TW := 640.0                   # 1.2.0: the table takes the whole screen
const TH := 360.0
const TOP := 20.0                   # the rival's row along the top
const TRAY := 272.0                 # where your hand begins
const LANE_X := [208.0, 320.0, 432.0]       # 1.2.1: the field runs up and down: three lanes side by side,
const ROW_Y := [162.0, 28.0]                # your row of cards along the bottom of it and the rival's along the top
const MID_Y := 146.0                # the rail between the two rows
const BOARD := Rect2(150, 23, 340, 248)
const SEAT_X := 74.0                # both players stand on the left, each beside their own row
const SIDE_X := 504.0               # the right-hand column: the decks, Fight, Undo
const MID := 320.0
const HAND_X := 136.0
const HAND_W := 368.0
const HAND_Y := 288.0               # a card in the hand shows its top; under the pointer it rises whole
const SPIRIT_R := Rect2(4, 279, 124, 77)
const PICK_R := Rect2(512, 279, 124, 77)      # 2.1.0: what you choose between in every turn: across from your spirit, beside the hand
const OVER := Rect2(TW / 2 - 160, 70, 320, 150)
const GLASS := Color(0.09, 0.07, 0.12, 0.94)
const INK := Color("1a1220")
const MINE := Color("8ac0ff")
const THEIRS := Color("ff9a8a")
const PAPER := Color("fff0c0")
const P_INK := Color("141019")       # 0.92.0: the palette's darkest ink, for the outlines of drawn effects
const F10 := "Jersey10-Regular"
const F15 := "Jersey15-Regular"
const F20 := "Jersey20-Regular"
var cfg := {}
var s := {}
var rng := RandomNumberGenerator.new()
var table: Control
var over_all: Control
var sel_card := -1
var hover_card := -1
var hover_unit := 0
var disp := {}            # unit id -> what the table is showing for it
var show_hp := [Ring.HEALTH, Ring.HEALTH]
var hurt_t := [0.0, 0.0]
var queue := []
var cur := {}
var cur_t := 0.0
var cur_done := false
var phase := "busy"       # you | busy | over
var snap := {}
var pops := []
var fc := {}              # forecast: unit id -> damage it will take; "t0"/"t1" for the heroes; "f<id>" if it falls
var say := ""
var say_t := 0.0
var banner := ""
var banner_t := 0.0
var banner_d := 1.0
var result := ""
var rewards := []
var help := false
var tick := 0.0
var b_fight: Button
var b_undo: Button
var b_card: Button        # 2.1.0: one more card, or one more spirit: one of the two in each of your turns
var b_spirit: Button
var asking := {}          # 2.1.0: a card that lets you choose another one is waiting for it: {"hi" where it is in your hand, "of" [[target, card], ...]}
var ask_on := -1          # which of them the pointer is on
var b_again: Button
var b_done: Button
var b_help: Button
var b_close: Button
var fx_lag := 0.0             # 1.2.1: added to the delay of every effect started while it is set (a card is shown first)
var top_right := TW - 100.0      # where the rival's row ends and the two keys in the corner begin
# ---- 0.88.0
var fx := []              # spell and strike effects on the table, ticked in _process: {"k" kind, "t" time (below 0: still waiting), "d" length, "a", "b", "col", "spell"}
var spill := []           # any words that could not be fitted in their box, even in small letters (the tests want this empty)
var drawn := []           # with log_text on: every string drawn in the last frame, and the box it was given
var log_text := false
var log_off := false
var mouse := Vector2(-99, -99)
var press_i := -1
var press_at := Vector2.ZERO
var dragging := false
var aim := []             # where the held card would go under the pointer: [0, lane], [side, lane] of a creature, [-1, -1] the table; [] nowhere
var prev := {}            # what the held card would do at `aim`: {"post", "diff", "fc", "why"}
var prev_key := ""
var ver := 0              # goes up whenever the game changes, so a preview is worked out again
var fight_hover := false
var hover_icon := {}      # an aura, trap or field mark under the pointer
var icon_rects := []
var shake := 0.0
var shake_off := Vector2.ZERO
var fx_tag := ""
var rv_hand_x := 150.0    # where the rival's hand and spirit are drawn along the top, for effects that fly there
var rv_pool_x := 220.0
var over_r := OVER        # the result plate, as tall as what it has to say
var hand_hide := 0        # cards just drawn are held back from the hand until the cards flying to it land
var hand_hide_t := 0.0
var tip_rect := Rect2()   # where the last description panel was drawn (for the tests)
var played := []          # 0.94.0: every card played this match, in order: {"side", "card", "round", "trap"}; the newest are shown along the top
var played_snap := 0      # how many were played when your turn began (Undo takes yours back off the list)
var reveal := {}          # 0.94.0: the card the rival has just played, shown face up beside them for a moment: {"card", "t", "trap"}
var recap_rects := []     # where each chip of the played list was drawn, newest first (for the tests and the peek)
var fx_view: SubViewport  # 0.92.0: the effects are drawn at the game's own resolution (640 x 360), so every effect is whole pixels like the art,
var sheets: RingFx          # 1.7.0: the drawn animations among them
var fx_canvas: Control    # then laid over the table (premultiplied, as a transparent viewport keeps its colours)
var fx_rect: TextureRect
var upper: Control        # 0.92.0: what goes over the effects: the numbers, the rival's row, the tray, the hand, the tips
var faces := {}           # 0.95.0: the real card, drawn by CardView into a picture of its own, by card and size: key -> {vp, cv, used}
const HAND_CW := 62.0     # 0.95.0: a card in the hand is the real card, small (62 x 103); pointed at, it is shown full size
const HAND_CH := 103.0
## 1.7.0: how fast a match is told. The rival's cards come one at a time, each held up full size beside the mat with a line to what it is
## aimed at; blows are told one by one in words. Settings has three speeds; holding the mouse button or Space hurries things along.
const PACES := [["Slow", 0.7], ["Normal", 1.0], ["Fast", 2.0]]
const SHOWN := Rect2(502, 24, 136, 227)      # where the rival's card is held up: over the decks and the Fight key, which are not in use then
var beat := {}                  # 1.10.1: who does what to whom at the moment, for the panel beside the mat (_draw_beat)
var beat_t := 0.0
var skip_on := false            # the pointer is on its Skip button
var tell := ""                # what is happening right now, in words
var hurry := false
static func pace() -> float: return float(PACES[clampi(int(G.settings.get("ring_pace", 1)), 0, PACES.size() - 1)][1])
func _speed() -> float:
	var held_b: bool = phase == "busy" and is_inside_tree() and (Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT) or Input.is_physical_key_pressed(KEY_SPACE)) and cur_t > 0.12
	return pace() * (4.0 if phase == "busy" and (hurry or held_b) else 1.0)

func cover() -> String: return "navy"
func _init(h, config: Dictionary) -> void:
	hud = h; cfg = config; rng.randomize()
	frame("%s  -  %s" % [cfg.get("title", "The Ring"), cfg.get("name", "a rival")], 624, 0)
	band.visible = false; add_theme_stylebox_override("panel", StyleBoxEmpty.new()); custom_minimum_size = Vector2(TW, TH)      # 1.2.0: no window round the table: it is the whole screen
	for side in ["left", "right", "top", "bottom"]: (body.get_parent() as MarginContainer).add_theme_constant_override("margin_" + side, 0)
	table = Control.new(); table.custom_minimum_size = Vector2(TW, TH); table.mouse_filter = Control.MOUSE_FILTER_STOP; table.clip_contents = true
	fx_view = SubViewport.new(); fx_view.size = Vector2i(int(TW), int(TH)); fx_view.transparent_bg = true; fx_view.disable_3d = true; fx_view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	fx_view.canvas_item_default_texture_filter = Viewport.DEFAULT_CANVAS_ITEM_TEXTURE_FILTER_NEAREST; add_child(fx_view)
	fx_canvas = Control.new(); fx_canvas.size = Vector2(TW, TH); fx_canvas.mouse_filter = Control.MOUSE_FILTER_IGNORE; fx_canvas.draw.connect(_draw_fx_layer); fx_view.add_child(fx_canvas); sheets = RingFx.new(); fx_canvas.add_child(sheets)
	fx_rect = TextureRect.new(); fx_rect.texture = fx_view.get_texture(); fx_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE; fx_rect.size = Vector2(TW, TH)
	var pm := CanvasItemMaterial.new(); pm.blend_mode = CanvasItemMaterial.BLEND_MODE_PREMULT_ALPHA; fx_rect.material = pm; table.add_child(fx_rect)
	upper = Control.new(); upper.size = Vector2(TW, TH); upper.mouse_filter = Control.MOUSE_FILTER_IGNORE; upper.draw.connect(_draw_upper); table.add_child(upper)
	table.draw.connect(_draw_table); table.gui_input.connect(_table_input); table.mouse_exited.connect(func(): if not dragging: hover_card = -1; hover_unit = 0; hover_icon = {}); body.add_child(table)
	b_fight = UIKit.button("Fight!", _fight, "Primary"); b_fight.tooltip_text = "End your turn. Every creature attacks, in order."; table.add_child(b_fight)
	b_fight.mouse_entered.connect(func(): fight_hover = true); b_fight.mouse_exited.connect(func(): fight_hover = false)
	b_undo = UIKit.button("Undo", _undo, "Ghost"); b_undo.tooltip_text = "Undo everything you played this round."; table.add_child(b_undo)
	b_card = UIKit.button("Draw a card", func(): _choose("card")); b_spirit = UIKit.button("Borrow 1 spirit", func(): _choose("spirit"))
	for bt in [b_card, b_spirit]: bt.visible = false; bt.add_theme_font_size_override("font_size", 16); table.add_child(bt)
	b_again = UIKit.button(cfg.get("again", "Play again"), _again, "Primary"); b_again.visible = false; table.add_child(b_again)
	b_done = UIKit.button("Done", func(): hud.close_window(), "Ghost"); b_done.visible = false; table.add_child(b_done)
	b_help = UIKit.button("How to play", func(): help = not help, "Ghost"); table.add_child(b_help)
	b_close = UIKit.button("", func(): hud.close_window(), "CloseButton"); b_close.tooltip_text = "Close  (Esc)"; b_close.icon = close_icon(); b_close.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER; b_close.name = "Leave"; table.add_child(b_close)
	over_all = Control.new(); over_all.size = Vector2(TW, TH); over_all.mouse_filter = Control.MOUSE_FILTER_IGNORE; over_all.draw.connect(func(): var base := table; table = over_all; _draw_tip(); table = base); table.add_child(over_all)      # 1.29.0: a card held up close, and what its words mean, lie over the buttons too
	table.ready.connect(_place_buttons)
	_start()

func _place_buttons() -> void:
	## 1.2.1: Fight sits at the right-hand end of the rail between the rows; under it what a fight would do, then Undo.
	var fh: float = maxf(b_fight.get_combined_minimum_size().y, 30.0); var uh: float = b_undo.get_combined_minimum_size().y
	b_fight.size = Vector2(130, fh); b_fight.position = Vector2(SIDE_X, roundf(MID_Y + 1.0 - fh / 2.0))
	b_undo.size = Vector2(130, uh); b_undo.position = Vector2(SIDE_X, fore_rect().end.y + 4.0)
	for k in 2: var bt: Button = [b_card, b_spirit][k]; bt.size = Vector2(PICK_R.size.x - 12.0, 24); bt.position = PICK_R.position + Vector2(6, 21 + 27 * k)
	b_close.size = Vector2(18, 18); b_close.position = Vector2(TW - 20, 1)
	var hw: float = b_help.get_combined_minimum_size().x; b_help.size = Vector2(hw, 18); b_help.position = Vector2(b_close.position.x - 3 - hw, 1); top_right = b_help.position.x - 5.0
	var ah: float = maxf(b_again.get_combined_minimum_size().y, b_done.get_combined_minimum_size().y)
	b_again.size = Vector2(124, ah); b_again.position = Vector2(TW / 2 - 128, OVER.end.y - 10 - ah); b_done.size = Vector2(124, ah); b_done.position = Vector2(TW / 2 + 4, OVER.end.y - 10 - ah)

func fore_rect() -> Rect2: return Rect2(SIDE_X, b_fight.position.y + b_fight.size.y + 4.0, 130, 34)

func _header(h: HBoxContainer) -> void:
	pass

func refresh() -> void: pass
func rebuild() -> void: pass

func my_deck() -> Array: return G.ring_deck() if cfg.get("own", false) else G.play_deck()      # 1.8.0: the house lends what your deck lacks (1.24.0: but not against whoever plays for a travel tool)
func lesson() -> String:
	## 1.8.0: the first game at the tables is taught: one line at a time, for the thing to do now.
	if not cfg.get("teach", false) or phase != "you" or help: return ""
	var done := _played(); var mine: int = (s.units[0] as Array).filter(func(u): return u != null).size()
	if bool(s.pick[0]) and int(s.round) <= 2: return "Pick one on the right: another card, or 1 spirit from next round."
	match int(s.round):
		1: return "Now press Fight. Creatures attack the lane across from them." if done else "Drag a creature into a lane. The number in the corner is its cost."
		2: return "Press Fight when you are ready." if done else "If nobody is across from a creature, it hits your opponent."
		3: return "" if done else "Cards without a creature are spells. Hover over one to read it."
		4: return "" if done else "Spirit you do not spend carries over to the next round."
		5: return "" if done or mine == 0 else "Bring your opponent's health to 0 to win."
	return ""

func _start() -> void:
	var theirs: Array = cfg.get("deck", [])
	s = Ring.new_game(my_deck(), theirs, rng.randi())
	if cfg.get("teach", false):                                        # the first hand you are ever dealt has something to play in it
		for tries in 40:
			if (s.hand[0] as Array).filter(func(c): return not Ring.is_spell(c) and Ring.cost_of(s, 0, c) <= 3).size() >= 2: break
			s = Ring.new_game(my_deck(), theirs, rng.randi())
	s.hp[0] = G.ring_health(); disp.clear(); queue.clear(); cur = {}; pops.clear(); fx.clear(); show_hp = [int(s.hp[0]), int(s.hp[1])]
	played.clear(); played_snap = 0; reveal = {}; result = ""; rewards.clear(); b_again.visible = false; b_done.visible = false; sel_card = -1; phase = "busy"; _drop(); ver += 1
	_open_round()

func _again() -> void:
	if cfg.has("on_again"): cfg.on_again.call(self)
	else: _start()

# ------------------------------------------------------------------ flow
func _rival_moves() -> void:
	## The rival decides its whole turn at once; each card is then shown in turn, from the table as it stood just before it (0.88.0), so that
	## its effect, and any trap it springs, is seen when the card is played.
	var pre := Ring.clone(s); var n0: int = (s.notes as Array).size()
	var acts := Ring.ai_turn(s, 1, float(cfg.get("play", cfg.get("skill", 0.5))), rng, int(cfg.get("deep", 0)))
	(s.notes as Array).resize(n0)
	var st := pre; var took := String(s.took[1]); if took != "": Ring.choose(st, 1, took)      # (what they took is theirs before they play anything)
	queue.append({"t": "msg", "text": "%s's turn" % _short_name(), "d": 1.1, "took": took} if not acts.is_empty() else {"t": "msg", "text": "%s does not play anything." % _short_name(), "d": 1.2, "took": took})
	if cfg.has("saw"): for a0 in acts: if not reveal_trap(a0[2]): cfg.saw.call(("s:" + String(a0[2].spell)) if Ring.is_spell(a0[2]) else String(a0[2].sp))      # 1.24.0: whoever plays for a travel tool brings the same deck every time, so what you have seen of it is worth keeping
	for a in acts:
		var e := {"t": "summon", "side": 1, "lane": a[1]} if a[0] == "summon" else {"t": "cast", "side": 1, "at": a[1], "card": a[2]}
		var before := Ring.clone(st); var hi: int = (st.hand[1] as Array).find(a[2])
		if hi >= 0: Ring.play(st, 1, ["summon", hi, a[1]] if a[0] == "summon" else ["cast", hi, a[1]])
		queue.append({"t": "show", "card": a[2], "at": a[1] if a[0] == "cast" else [1, int(a[1])], "summon": a[0] == "summon"})
		e["pre"] = before; e["post"] = Ring.clone(st); e["notes"] = (st.notes as Array).duplicate(); st.notes = []
		queue.append(e)

func _open_round() -> void:
	if int(s.round) == 1 and cfg.has("style"): say = String(cfg.style); say_t = 6.0      # a master's deck is no secret: everyone in the tavern knows how they play
	var left := Ring.MAX_ROUNDS - int(s.round); queue.append({"t": "msg", "text": "Round %d" % s.round if left > 0 else "Last round!", "d": 1.0 if left > 0 else 1.6})
	if int(s.first) == 1: _rival_moves()
	queue.append({"t": "your_turn"})

func _fight() -> void:
	if phase != "you": return
	phase = "busy"; sel_card = -1; _drop(); Sfx.play("ui_click")
	if int(s.first) == 0: _rival_moves()
	queue.append({"t": "clash"})

func _choose(what: String) -> void:
	## 2.1.0: the choice of every turn: one more card, or one more spirit.
	if phase != "you" or not bool(s.pick[0]): return
	var no := Ring.why_not(s, 0, what)
	if no != "": _note(no + "."); Sfx.play("error", 0.5); return
	Ring.choose(s, 0, what); _took_fx(0, what); _sync(); _forecast()
	if what == "card": snap = Ring.clone(s); played_snap = played.size()      # a card you have seen is not put back: Undo goes back to here

func _took_fx(side: int, what: String) -> void:
	if what == "card":
		if side == 0: hand_hide = 1; hand_hide_t = 0.5
		_fx("cards", 0.0, 0.5, _deck_at(side), _hand_at(side), Color.WHITE, {"n": 1}); _snd(0.1, "card", 0.5); return
	var from := PICK_R.get_center() if side == 0 else _hero_at(1)
	_fx("stream", 0.0, 0.5, from, _pool_at(side), Color("6aa8ff"), {"n": 8}); _fx("glow", 0.35, 0.4, _pool_at(side), _pool_at(side), Color("6aa8ff"), {"r": 18.0}); _snd(0.0, "infuse", 0.5)

func _ask(hi: int) -> void:
	## A card that lets you choose another one (Rummage, Exhume): the ones there are, laid out over the table.
	asking = {"hi": hi, "of": Ring.choices(s, 0, s.hand[0][hi])}; ask_on = -1; sel_card = -1; _drop(); Sfx.play("ui_open", 0.5)
const ASK_X := 250.0
func ask_rect(i: int) -> Rect2:
	## In one row or two, left of where the card pointed at is held up to be read.
	var n: int = (asking.of as Array).size(); var per: int = n if n <= 7 else mini(7, ceili(n / 2.0)); var rows := ceili(float(n) / per); var row := i / per; var in_row := mini(per, n - row * per); var w := HAND_CW + 8.0; var h := HAND_CH + 8.0
	return Rect2(roundf(ASK_X - (in_row * w - 8.0) / 2.0 + (i % per) * w), roundf(minf(150.0, 206.0 - rows * h / 2.0) + row * h), HAND_CW, HAND_CH)
func _ask_input(e: InputEvent) -> void:
	if e is InputEventMouse:
		mouse = e.position; ask_on = -1
		for i in (asking.of as Array).size(): if ask_rect(i).has_point(e.position): ask_on = i
	if not (e is InputEventMouseButton and e.pressed): return
	if e.button_index == MOUSE_BUTTON_LEFT and ask_on >= 0: var hi := int(asking.hi); var at: Array = asking.of[ask_on][0]; asking = {}; ask_on = -1; _commit(hi, at)
	elif e.button_index in [MOUSE_BUTTON_LEFT, MOUSE_BUTTON_RIGHT]: asking = {}; ask_on = -1; Sfx.play("ui_close", 0.5)
func _draw_ask() -> void:
	var c := table; var card: Dictionary = s.hand[0][int(asking.hi)]; c.draw_rect(Rect2(0, 0, TW, TH), Color(0.04, 0.03, 0.06, 0.72)); var top := ask_rect(0).position.y
	_str(Vector2(0, top - 26), {"rummage": "Choose a card to discard", "reanimate": "Choose a creature to bring back"}.get(String(Ring.SPELLS[card.spell].op), "Choose a card"), Color("fff6d0"), Rect2(0, 0, ASK_X * 2.0, 0), HORIZONTAL_ALIGNMENT_CENTER, F15, 24, 5)
	_str(Vector2(0, top - 11), "Click anywhere else to take %s back." % Ring.name_of(card), Color("d1c5ad"), Rect2(0, 0, ASK_X * 2.0, 0), HORIZONTAL_ALIGNMENT_CENTER, F10, 16, 4)
	for i in (asking.of as Array).size():
		var r := ask_rect(i); _draw_face(asking.of[i][1], r)
		c.draw_rect(r.grow(2 if i == ask_on else 1), Color("ffe08a") if i == ask_on else Color(1, 0.86, 0.45, 0.35 + 0.2 * sin(tick * 4.0)), false, 2.0 if i == ask_on else 1.0)

func _undo() -> void:
	if phase != "you" or snap.is_empty(): return
	asking = {}; s = Ring.clone(snap); played.resize(mini(played.size(), played_snap)); sel_card = -1; _drop(); fx.clear(); pops = pops.filter(func(p): return float(p.t) >= 0.0)
	for id in disp:
		var d: Dictionary = disp[id]; d.erase("next"); d.erase("leave_t"); d.alpha = 1.0
	_sync(); _forecast(); show_hp = [int(s.hp[0]), int(s.hp[1])]; Sfx.play("ui_close", 0.5)

func _sync(st: Dictionary = {}, lag := 0.0) -> void:
	## Make the table match the game: add what is new, drop what has left. With a lag (0.88.0), changes wait until an effect has landed.
	if st.is_empty(): st = s
	var live := {}
	for side in 2:
		for l in Ring.LANES:
			var u = st.units[side][l]
			if u == null: continue
			live[int(u.id)] = true
			var f := {"hp": int(u.hp), "stun": bool(u.stun), "poison": int(u.poison), "fresh": bool(u.fresh), "atk": Ring.atk_of(st, side, u), "max": int(u.max), "shield": bool(u.shield),
				"chill": int(u.chill), "twice": bool(u.twice), "haste": bool(u.haste), "late": bool(u.late), "gear": String(u.get("gear", "")), "side": side, "lane": l, "rally": 0,
				"kws": Ring.kws_of(st, u), "mute": bool(u.get("mute", false)), "regen": bool(u.get("regen", false)), "rest": bool(u.rest), "held": Ring.name_of(u.held.card) if u.held != null else "", "fx": Ring._tr(u)}      # 0.91.0: keywords and the states they bring
			if not disp.has(int(u.id)):
				var nd := {"id": int(u.id), "card": u.card, "st": u.st, "ox": 0.0, "oy": 0.0, "flash": 0.0, "tint": Color.WHITE, "alpha": 1.0, "born": 0.0, "frame": 0, "grow": 1.0}
				nd.merge(f, true); disp[int(u.id)] = nd
			elif lag > 0.0: disp[int(u.id)]["next"] = f; disp[int(u.id)]["next_t"] = lag
			else: disp[int(u.id)].merge(f, true); disp[int(u.id)].erase("next")
	for id in disp.keys():
		if live.has(id): continue
		if lag > 0.0:
			if not disp[id].has("leave_t"): disp[id]["leave_t"] = lag
		else: disp.erase(id)
	ver += 1

func _seen(st: Dictionary) -> Dictionary:
	## A copy of the table as you can know it: the rival's traps lie face down, so nothing you are shown may depend on them.
	var c := Ring.clone(st); c.trap[1] = []; return c

func _forecast_of(st: Dictionary) -> Dictionary:
	var out := {}; var c := _seen(st); var h0 := [int(c.hp[0]), int(c.hp[1])]
	for e in Ring.resolve(c):
		if e.t in ["hit", "splash", "poison", "spell", "zap", "trig"] and e.has("dmg"): out[int(e.id)] = int(out.get(int(e.id), 0)) + int(e.dmg)
		elif e.t == "fall": out["f%d" % int(e.id)] = true
	out["t0"] = h0[0] - int(c.hp[0]); out["t1"] = h0[1] - int(c.hp[1])
	return out

func _forecast() -> void: fc = _forecast_of(s); ver += 1

func _finish() -> void:
	phase = "over"; var w := Ring.winner(s); G.state.stats.duels += 1; G.flag("duel"); _drop(); help = false
	result = "It's a draw." if w < 0 else ("You win!" if w == 0 else "%s wins." % cfg.get("name", "Your opponent"))
	if w == 0: G.state.stats.duel_wins += 1; G.add_rep(3); Sfx.play("win")
	else: Sfx.play("lose")
	var had := {}                                                      # 1.10.1: whatever new card is among yours afterwards is shown at full size
	for q in G.state.cards: had[int(q.uid)] = true
	rewards = cfg.on_end.call(w) if cfg.has("on_end") else []
	var learnt: int = G.teach(float(DB.LEARN.win) + float(DB.LEARN.win_skill) * float(cfg.get("skill", 0.5)) if w == 0 else float(DB.LEARN.loss))
	if learnt > 0: rewards = rewards.duplicate(); rewards.append("%d experience." % learnt)
	var won: Array = G.state.cards.filter(func(q): return not had.has(int(q.uid)))
	var got_tool: bool = w == 0 and cfg.get("won_tool", false)         # 1.24.0: a travel tool first, then the card
	if w == 0 and int(cfg.get("pack", 0)) > 0: PackOpen.over(self, int(cfg.pack), "You won a %s!" % Foil.name_of(int(cfg.pack)))      # the pack you played for, there on the table
	elif got_tool: var tp := ToolPrize.new(String(cfg.duel)); add_child(tp); tp.z_index = 50; tp.closed.connect(func(): _show_won(won))
	else: _show_won(won)
	b_again.visible = cfg.get("can_again", true) or (w == 0 and cfg.has("on_again") and not String(cfg.get("title", "")).ends_with("final") or (w == 0 and String(cfg.get("title", "")).ends_with("semi-final"))); b_again.text = cfg.get("again_win", "Play again") if w == 0 else cfg.get("again", "Play again")
	if w != 0 and not cfg.get("can_again", true): b_again.visible = false
	if cfg.get("tour", false): b_again.visible = true; b_again.text = String(cfg.get("again_win", "Back to the bracket"))      # 1.2.0: a tournament match always leads back to the bracket
	if cfg.has("again_says"): var says := String(cfg.again_says.call(w)); b_again.text = says; b_again.visible = says != ""      # 1.24.0: what it says depends on the tries that are left
	b_done.visible = true
	var n := 0
	for line in rewards: n += wrap_text(String(line), OVER.size.x - 24.0, F10, 16).size()
	var ah: float = b_done.size.y; var oh: float = clampf(74.0 + n * 13.0 + 6.0 + ah + 10.0, 120.0, TH - 30.0); over_r = Rect2(OVER.position.x, clampf(MID_Y - oh / 2.0, 26.0, TH - 4.0 - oh), OVER.size.x, oh)
	b_again.position.y = over_r.end.y - 10 - ah; b_done.position.y = b_again.position.y
	if not b_again.visible: b_done.position.x = TW / 2 - b_done.size.x / 2

func _show_won(won: Array) -> void:
	if not won.is_empty(): var pz := PrizeCard.new(won, "You won a card!" if won.size() == 1 else "You won %d cards!" % won.size()); add_child(pz); pz.z_index = 50

# ------------------------------------------------------------------ geometry
func slot_rect(side: int, lane: int) -> Rect2: return Rect2(LANE_X[lane] - HAND_CW / 2.0, ROW_Y[side], HAND_CW, HAND_CH)      # where a card lies: side 0 is yours
func unit_pos(side: int, lane: int) -> Vector2: return Vector2(LANE_X[lane], ROW_Y[side] + 58.0)      # the foot of its picture
func _unit_mid(side: int, lane: int) -> Vector2: return Vector2(LANE_X[lane], ROW_Y[side] + 36.0)     # the middle of its picture: where blows and spells land
func _unit_box(side: int, lane: int) -> Rect2: return slot_rect(side, lane)
func _hero_at(side: int) -> Vector2: return Vector2(SEAT_X, ROW_Y[side] + 34.0)
func _row_at(side: int) -> Vector2: return Vector2(MID, ROW_Y[side] + HAND_CH / 2.0)
func _far(side: int) -> float: return (ROW_Y[0] + HAND_CH + 6.0) if side == 0 else (ROW_Y[1] - 5.0)      # the far edge of that player's half
func _fwd(side: int) -> Vector2: return Vector2(0, -1) if side == 0 else Vector2(0, 1)                 # towards the other player
func _pool_at(side: int) -> Vector2: return Vector2(66, 318) if side == 0 else Vector2(rv_pool_x, 10)
func _hand_at(side: int) -> Vector2: return Vector2(MID, 332) if side == 0 else Vector2(rv_hand_x, 10)
func _deck_at(side: int) -> Vector2: return Vector2(613, 246) if side == 0 else Vector2(613, 47)
func hand_rect(i: int) -> Rect2:
	## Up to seven cards: side by side while they fit, fanned over one another when they do not. 1.2.1: the hand lies along the near edge
	## with the top of each card showing; the card under the pointer, or picked up, rises whole.
	var n: int = s.hand[0].size(); var w := HAND_CW; var step: float = minf(w + 5.0, (HAND_W - w) / maxf(1.0, n - 1.0))
	var total: float = step * maxf(0.0, n - 1.0) + w; var x0: float = HAND_X + roundf((HAND_W - total) / 2.0)
	return Rect2(x0 + roundf(i * step), (TH - HAND_CH - 3.0) if (i == sel_card or i == hover_card) else HAND_Y, w, HAND_CH)
func lane_rect(l: int) -> Rect2: return slot_rect(0, l).grow(4)
func _unit_at(side: int, lane: int):
	for id in disp:
		var d: Dictionary = disp[id]
		if int(d.side) == side and int(d.lane) == lane and float(d.alpha) > 0.5 and not d.has("leave_t"): return d
	return null

# ------------------------------------------------------------------ input
func _log_play(side: int, card: Dictionary) -> void:
	## 0.94.0: a card goes on the list of what was played.
	var trap: bool = Ring.is_spell(card) and String(Ring.SPELLS[card.spell].kind) == "trap"
	played.append({"side": side, "card": card, "round": int(s.round), "trap": trap})
func _hidden(pl: Dictionary) -> bool: return bool(pl.trap) and int(pl.side) == 1 and (s.trap[1] as Array).has(String(pl.card.spell))
func recap_rect(i: int) -> Rect2: return recap_rects[i] if i < recap_rects.size() else Rect2()

func _note(t: String) -> void: say = t; say_t = 2.4

func _held() -> int:
	## The card in your hand that is being played: dragged, or picked with a click.
	if phase != "you": return -1
	return sel_card if sel_card >= 0 and sel_card < s.hand[0].size() else -1

func _drop() -> void: dragging = false; press_i = -1; aim = []; prev = {}; prev_key = ""

func _table_input(e: InputEvent) -> void:
	if not asking.is_empty(): _ask_input(e); return
	if e is InputEventMouseMotion:
		mouse = e.position; skip_on = phase == "busy" and skip_rect().has_point(e.position); _hover(e.position)
		if press_i >= 0 and phase == "you" and (e.button_mask & MOUSE_BUTTON_MASK_LEFT) != 0 and not dragging and e.position.distance_to(press_at) > 5.0:
			dragging = true; sel_card = press_i; hover_card = -1; Sfx.play("card", 0.4)
		if _held() >= 0: aim = _aim_at(_held(), e.position)
		return
	if not (e is InputEventMouseButton): return
	mouse = e.position
	if e.button_index == MOUSE_BUTTON_LEFT and not e.pressed:
		if dragging:
			var hi := _held(); var at := _aim_at(hi, e.position)
			if hi >= 0 and not at.is_empty():
				var why := _why(hi, at)
				if why == "": _commit(hi, at)
				else: _note(why + "."); Sfx.play("error", 0.5); sel_card = -1
			else: sel_card = -1
			_drop(); return
		if press_i >= 0:                                               # a click on a card: pick it up, or put it back
			sel_card = -1 if sel_card == press_i else press_i; press_i = -1; aim = []; Sfx.play("ui_click", 0.5)
		return
	if not e.pressed: return
	if help: help = false; return
	if e.button_index == MOUSE_BUTTON_RIGHT: sel_card = -1; _drop(); return
	if e.button_index == MOUSE_BUTTON_LEFT and phase == "busy": hurry = true; return
	if e.button_index != MOUSE_BUTTON_LEFT or phase != "you": return
	var hc := _card_at(e.position)
	if hc >= 0: press_i = hc; press_at = e.position; return
	var hi2 := _held()
	if hi2 < 0:
		if e.position.y < TRAY and e.position.y > TOP: _note("Drag a card from your hand onto the table.")
		return
	var at2 := _aim_at(hi2, e.position)
	if at2.is_empty():
		if e.position.y >= TRAY: sel_card = -1
		return
	var why2 := _why(hi2, at2)
	if why2 != "": _note(why2 + "."); Sfx.play("error", 0.5); return
	_commit(hi2, at2)

func _card_at(pos: Vector2) -> int:
	var n: int = s.hand[0].size()
	if hover_card >= 0 and hover_card < n and hand_rect(hover_card).has_point(pos): return hover_card      # the lifted card is drawn on top
	for i in range(n - 1, -1, -1):                                       # the card on top is the one further right
		if hand_rect(i).has_point(pos): return i
	return -1

func _hover(pos: Vector2) -> void:
	hover_unit = 0; hover_icon = {}
	if dragging: hover_card = -1; return
	hover_card = _card_at(pos)
	if hover_card >= 0: return
	for id in disp:
		var d: Dictionary = disp[id]
		if not d.has("leave_t") and _unit_box(int(d.side), int(d.lane)).has_point(pos) and (hover_unit == 0 or pos.distance_to(_unit_mid(int(d.side), int(d.lane))) < pos.distance_to(_unit_mid(int(disp[hover_unit].side), int(disp[hover_unit].lane)))): hover_unit = int(id)
	if hover_unit != 0: return
	for ir in icon_rects:
		if (ir.rect as Rect2).grow(1).has_point(pos): hover_icon = ir; return

func _aim_at(hi: int, pos: Vector2) -> Array:
	## What the held card would be played on with the pointer here.
	if hi < 0 or hi >= s.hand[0].size() or pos.y >= TRAY or pos.y < TOP: return []
	var card: Dictionary = s.hand[0][hi]
	if not Ring.is_spell(card):
		for l in Ring.LANES:
			if absf(pos.x - float(LANE_X[l])) < 54.0 and BOARD.has_point(pos): return [0, l]
		return []
	if String(Ring.SPELLS[card.spell].on) == "": return [-1, -1]
	var best := []; var bd := 1e9
	for side in 2:
		for l in Ring.LANES:
			if s.units[side][l] == null or not _unit_box(side, l).has_point(pos): continue
			var dd := pos.distance_to(_unit_mid(side, l))
			if dd < bd: bd = dd; best = [side, l]
	return best

func _why(hi: int, at: Array) -> String:
	## "" if the card can be played there; else why not, in a few words.
	if at.is_empty(): return "Nothing there"
	if Ring.is_spell(s.hand[0][hi]): return Ring.can_cast(s, 0, hi, at)
	return Ring.can_summon(s, 0, hi, int(at[1]))

func _commit(hi: int, at: Array) -> void:
	var card: Dictionary = s.hand[0][hi]; var pre := Ring.clone(s)
	if Ring.is_spell(card) and int(at[0]) == -1:                         # 2.1.0: it lets you choose a card: if there are several, they are laid out first
		var ch := Ring.choices(s, 0, card)
		if ch.size() > 1: _ask(hi); return
		if ch.size() == 1: at = ch[0][0]
	if Ring.is_spell(card):
		if not Ring.cast(s, 0, hi, at): return
		sel_card = -1; _drop(); _play_fx(0, card, at, pre, s)
	else:
		if not Ring.summon(s, 0, hi, int(at[1])): return
		sel_card = -1; _drop(); _summon_fx(0, int(at[1]), pre, s); show_hp = [int(s.hp[0]), int(s.hp[1])]
	_log_play(0, card)
	_forecast()

# ------------------------------------------------------------------ what a held card would do
func _preview() -> Dictionary:
	## Worked out once for each card and place: the table after the play (as you can know it), what changed, and how the fight would then go.
	var hi := _held()
	if hi < 0 or aim.is_empty(): prev = {}; prev_key = ""; return prev
	var key := "%d|%s|%d" % [hi, str(aim), ver]
	if key == prev_key: return prev
	prev_key = key; prev = {"why": _why(hi, aim), "at": aim}
	if String(prev.why) == "":
		var pre := _seen(s); var post := _seen(s)
		if Ring.is_spell(post.hand[0][hi]): Ring.cast(post, 0, hi, aim)
		else: Ring.summon(post, 0, hi, int(aim[1]))
		prev["post"] = post; prev["diff"] = _diff(pre, post); prev["fc"] = _forecast_of(post)
	return prev

func _diff(a: Dictionary, b: Dictionary) -> Dictionary:
	## What a play changed: each creature's health, attack and state, the players' health, cards and spirit.
	var out := {"u": {}, "hp": [int(b.hp[0]) - int(a.hp[0]), int(b.hp[1]) - int(a.hp[1])], "hand": [b.hand[0].size() - a.hand[0].size(), b.hand[1].size() - a.hand[1].size()],
		"spirit": [int(b.spirit[0]) - int(a.spirit[0]), int(b.spirit[1]) - int(a.spirit[1])], "next": [int(b.next[0]) - int(a.next[0]), int(b.next[1]) - int(a.next[1])]}
	var bu := {}
	for side in 2:
		for l in Ring.LANES:
			if b.units[side][l] != null: bu[int(b.units[side][l].id)] = [side, l, b.units[side][l]]
	for side in 2:
		for l in Ring.LANES:
			var u = a.units[side][l]
			if u == null: continue
			var x := {"side": side, "lane": l}
			if not bu.has(int(u.id)):
				x["gone"] = "bounce" if ((b.hand[side] as Array).has(u.card) and not (a.hand[side] as Array).has(u.card)) else "fall"
				if (b.units[1 - side] as Array).any(func(q): return q != null and q.held != null and int(q.held.id) == int(u.id)): x["gone"] = "held"
			else:
				var v: Dictionary = bu[int(u.id)][2]
				if int(v.hp) != int(u.hp): x["dhp"] = int(v.hp) - int(u.hp)
				if int(v.max) != int(u.max): x["dmax"] = int(v.max) - int(u.max)
				var da := Ring.atk_of(b, side, v) - Ring.atk_of(a, side, u)
				if da != 0: x["datk"] = da
				if v.shield and not u.shield: x["ward"] = true
				if v.stun and not u.stun: x["stun"] = true
				if int(v.poison) > 0 and int(u.poison) == 0: x["poison"] = true
				if String(v.gear) != String(u.gear) and String(v.gear) != "": x["gear"] = String(v.gear)
				if v.haste and not u.haste: x["haste"] = true
				if v.late and not u.late: x["late"] = true
				if v.twice and not u.twice: x["twice"] = true
				if (int(u.poison) > 0 and int(v.poison) == 0) or (u.stun and not v.stun): x["cured"] = true
				if bool(v.get("mute", false)) and not bool(u.get("mute", false)): x["mute"] = true      # 0.91.0
				var nk: Array = Ring.kws_of(b, v).filter(func(k): return not Ring.kws_of(a, u).has(k))
				if not nk.is_empty() and not x.has("mute"): x["kw"] = nk
				if int(bu[int(u.id)][1]) != l: x["moved"] = int(bu[int(u.id)][1])
			if x.size() > 2: out.u[int(u.id)] = x
	for id in bu:
		var found := false
		for side in 2:
			for l in Ring.LANES:
				if a.units[side][l] != null and int(a.units[side][l].id) == int(id): found = true
		if not found: out.u[int(id)] = {"side": bu[id][0], "lane": bu[id][1], "new": true}
	return out

static func change_words(x: Dictionary) -> Array:
	## A creature's change, as a few short labels: [[text, color], ...].
	var out := []
	if x.has("gone"): out.append([{"fall": "Dies", "held": "Swallowed"}.get(String(x.gone), "To hand"), Color("ff6a5a") if String(x.gone) == "fall" else Color("c8e0ff")]); return out
	var dh := int(x.get("dhp", 0)); var dm := int(x.get("dmax", 0))
	if dh < 0: out.append(["-%d" % -dh, Color("ff8a6a")])
	elif dh > 0 and dm > 0: out.append(["+%d health" % dh, Color("a8f0a8")])
	elif dh > 0: out.append(["+%d" % dh, Color("a8f0a8")])
	var da := int(x.get("datk", 0))
	if da != 0: out.append(["%+d attack" % da, Color("ffe08a") if da > 0 else Color("8ac8ff")])
	if x.get("ward", false): out.append(["Ward", Color("bfe6ff")])
	# 0.90.0: no word for a stun: the creature wears a ring of stars instead (see the draw of a creature)
	if x.get("poison", false): out.append(["Poisoned", Color("d0a0ff")])
	if x.has("gear"): out.append([String(Ring.SPELLS[x.gear].name), Color("c8d4f0")])
	if x.get("haste", false): out.append(["Attacks first", Color("ffe08a")])
	if x.get("late", false): out.append(["Attacks last", Color("8ac8ff")])
	if x.get("twice", false): out.append(["Attacks twice", Color("ffb060")])
	if x.get("cured", false): out.append(["Cured", Color("e8fff0")])
	if x.get("mute", false): out.append(["Silenced", Color("c8c0d8")])
	for k in x.get("kw", []): out.append([String(Ring.KW[k][0]), Color("ffe8a0")])
	if x.has("moved"): out.append(["Moves", Color("c8e0ff")])
	return out

# ------------------------------------------------------------------ effects
func _fx(k: String, delay: float, dur: float, a: Vector2, b: Vector2, col: Color, more := {}) -> Dictionary:
	delay += fx_lag
	var e := {"k": k, "t": -delay, "d": dur, "a": a, "b": b, "col": col, "seed": randi() % 9973, "spell": fx_tag}
	e.merge(more, true); fx.append(e); return e
func _cue(delay: float, fn: Callable) -> void: _fx("cue", delay, 0.01, Vector2.ZERO, Vector2.ZERO, Color.WHITE, {"fn": fn})
func _snd(delay: float, nm: String, vol := 0.6) -> void: _cue(delay, func(): Sfx.play(nm, vol))
func _pulse(delay: float, id: int, shrink := false) -> void:
	_cue(delay, func():
		if disp.has(id): disp[id]["grow"] = 0.0; disp[id]["shrink"] = shrink; disp[id]["flash"] = 0.7)
func _shake(delay: float, amount: float) -> void: _cue(delay, func(): shake = maxf(shake, amount))
func _burst(pos: Vector2, col: Color) -> void: _fx("ring", 0.0, 0.45, pos + Vector2(0, -16), pos, col, {"r": 30.0})
## Words that rise from where something happened. They rise 26 pixels a second, so a second line that comes 0.12 s later is put 15 higher, to end up 12 above the first.
func _pop(delay: float, pos: Vector2, text: String, col: Color, big := false) -> void: pops.append({"pos": pos, "text": text, "col": col, "t": -delay - fx_lag, "big": big})

func _units_of(st: Dictionary, side: int) -> Array:
	## [[where, id, lane], ...] for each creature of that side.
	var out := []
	for l in Ring.LANES:
		if st.units[side][l] != null: out.append([_unit_mid(side, l), int(st.units[side][l].id), l])
	return out

func _summon_fx(side: int, lane: int, pre: Dictionary, post: Dictionary) -> void:
	## A creature steps into its lane; any trap or Spike Pit it walks into goes off as it lands.
	## 1.2.1: the card itself flies from the hand that played it (the rival's turns face up on the way), lands with a thump that rings out
	## in its rarity's color and throws up dust, and a rare one lands in turning rays of light.
	var fly := 0.3; var p := unit_pos(side, lane); var ctr := slot_rect(side, lane).get_center(); var nu0 = post.units[side][lane]; var pc: Color = MINE if side == 0 else THEIRS
	_sync(post, 0.25 + fly); Sfx.play("card", 0.5)
	if nu0 != null and disp.has(int(nu0.id)):
		var v0: int = clampi(int(nu0.card.get("v", 0)), 0, 4); var rc: Color = DB.RARITY_COL[v0]; disp[int(nu0.id)].born = -fly * 3.2
		_fx("cardfly", 0.0, fly, (mouse if side == 0 and mouse.y > TOP else (_hand_at(0) if side == 0 else SHOWN.get_center())), ctr, pc.lightened(0.3), {"card": nu0.card, "flip": false, "arc": 22.0 if side == 0 else -14.0, "spin": 0.45 if side == 0 else -0.35})
		_fx("slam", fly, 0.5, ctr, ctr, rc.lightened(0.25)); _shake(fly, 1.6 + 0.5 * v0); _snd(fly, "thud", 0.5); _snd(fly, "summon", 0.7)
		if v0 >= 2:
			_fx("rays", fly - 0.04, 0.8, ctr, ctr, rc.lightened(0.35), {"n": 6 + v0 * 2})
			for i in 3: _fx("glint", fly + 0.1 * i, 0.45, ctr + Vector2(-26 + i * 26, -42 + (i % 2) * 76), ctr, Color("fff6d0"), {"r": 9.0})
		if v0 >= 4: _fx("ring", fly, 0.7, ctr, ctr, rc, {"r": 72.0}); _snd(fly, "bell", 0.5)
	fx_lag = fly
	_fx("motes", 0.0, 0.6, ctr, ctr, pc, {"r": 30.0, "n": 10})
	if (pre.trap[1 - side] as Array).has("snap_trap") and not (post.trap[1 - side] as Array).has("snap_trap"):
		fx_tag = "snap_trap"; _fx("jaws", 0.1, 0.7, p + Vector2(0, -8), p, Color("c8c0b8"), {"r": 26.0}); _snd(0.32, "clack", 0.8); _shake(0.32, 2.0); fx_tag = ""
	if Ring.has_aura(pre, 1 - side, "spikes"):
		fx_tag = "spikes"; _fx("spikes", 0.05, 0.6, p + Vector2(0, 2), p, Color("d8c8a8"), {"pts": [p + Vector2(0, 2)]}); fx_tag = ""
	if (pre.trap[1 - side] as Array).has("bog_trap") and not (post.trap[1 - side] as Array).has("bog_trap"):      # 0.91.0
		fx_tag = "bog_trap"; _fx("drip", 0.1, 0.8, p + Vector2(0, -10), p, Color("6a7a40"), {"r": 20.0}); _fx("rope", 0.2, 0.6, p + Vector2(0, -14), p, Color("8a9a50"), {"r": 22.0}); _snd(0.2, "water_3", 0.6); fx_tag = ""
	var nu = post.units[side][lane]
	var dd: Dictionary = _diff(pre, post); var fx1 := Ring._tr(nu)
	if fx1.begins_with("play_") or fx1 in ["asleep", "start_ward"]:       # 0.91.0: its "When played" goes off as it lands
		var tp := _unit_mid(side, lane); var facing: bool = pre.units[1 - side][lane] != null
		if not (fx1 in ["play_push", "play_swallow", "play_mimic", "play_eat"] and dd.u.size() <= 1): _fx("glow", 0.25, 0.5, tp, tp, Color("ffe08a"), {"r": 26.0}); _pop(0.28, tp + Vector2(0, -40), String(Ring.DOES.get(fx1, "When played")), Color("ffe08a"))
		if fx1 in ["play_ping", "play_stun", "play_weaken", "play_push", "play_swallow", "play_eat", "play_mimic"] and facing: _fx("beam", 0.3, 0.4, tp, _unit_mid(1 - side, lane), Color("ffd08a"))
		if fx1 in ["play_zap_all", "play_chill_all", "play_bounce_all", "play_quake", "play_destroy_all"]:
			for q in _units_of(pre, 1 - side) + (_units_of(pre, side) if fx1 in ["play_quake", "play_destroy_all"] else []): _fx("bolt", 0.3, 0.35, tp, q[0], Color("ffd08a"), {"w": 1.0})
		if fx1 in ["play_face", "play_steal"]: _fx("beam", 0.3, 0.4, tp, _hero_at(1 - side), Color("ffd08a"))
	for id in dd.u:
		var x: Dictionary = dd.u[id]
		if x.has("new"): continue
		var ww := change_words(x)                                         # 0.91.0: whatever it did to the others, in words
		for k in mini(2, ww.size()): _pop(0.32 + 0.12 * k, _unit_mid(int(x.side), int(x.lane)) + Vector2(0, -20 - 15 * k), String(ww[k][0]), ww[k][1])
		if String(x.get("gone", "")) == "bounce" and disp.has(id): disp[id]["gone_fly"] = true; _fx("fly", 0.3, 0.55, unit_pos(int(x.side), int(x.lane)), _hand_at(int(x.side)), Color.WHITE, {"card": disp[id].card, "side": int(x.side)})
	if int(dd.hp[side]) > 0: _pop(0.2, _hero_at(side) + Vector2(0, -22), "+%d" % int(dd.hp[side]), Color("a8f0a8")); _fx("motes", 0.0, 0.7, _hero_at(side) + Vector2(0, 20), Vector2.ZERO, Color("7ae0a0"), {"r": 16.0, "n": 8, "plus": true})
	if int(dd.hp[1 - side]) < 0: _pop(0.55, _hero_at(1 - side) + Vector2(0, -26), "%d" % int(dd.hp[1 - side]), Color("ff6a5a"), true); _cue(0.55, func(): hurt_t[1 - side] = 0.35; Sfx.play("hurt", 0.6))      # 1.27.0: a Cinder Imp
	for sd in 2: if int(dd.hp[sd]) != 0: var sd2: int = sd; _cue(0.5, func(): show_hp[sd2] = int(post.hp[sd2]))
	fx_lag = 0.0

func _play_fx(side: int, card: Dictionary, at: Array, pre: Dictionary, post: Dictionary) -> void:
	## 0.88.0: a spell or utility card has been played: its own effect, then the numbers, then the table catches up.
	var id := String(card.spell); var d: Dictionary = Ring.SPELLS[id]; var diff := _diff(pre, post); fx_tag = id
	var hushed: bool = String(d.kind) == "spell" and id != "dispel" and (pre.trap[1 - side] as Array).has("hush") and not (post.trap[1 - side] as Array).has("hush")
	var hit := 0.3; var show := 0.5                                       # 1.2.1: the card is shown in the middle of the table first, then burns away as its effect begins
	_fx("spellcard", 0.0, 0.85, (mouse if side == 0 and mouse.y > TOP else (_hand_at(0) if side == 0 else SHOWN.get_center())), Vector2(MID, MID_Y), _spell_col(id), {"card": card, "back": side == 1 and String(d.kind) == "trap"}); Sfx.play("card", 0.5); _snd(0.2, "ward", 0.35)
	fx_lag = show
	if hushed:                                                          # Hush: the spell is spent and does nothing
		_fx("fizzle", 0.0, 0.6, _hero_at(side) + Vector2(40, -10), Vector2.ZERO, Color("b8b0c0"), {"r": 14.0})
		_fx("jaws", 0.15, 0.6, _row_at(1 - side) + Vector2(0, -10), Vector2.ZERO, Color("c8c0b8"), {"r": 18.0}); _snd(0.4, "clack", 0.7)
	else: hit = _recipe(side, id, at, pre, diff)
	fx_lag = 0.0; hit += show
	_sync(post, hit)
	for uid in diff.u:
		if String(diff.u[uid].get("gone", "")) == "bounce" and disp.has(uid): disp[uid]["gone_fly"] = true      # it flies to the hand: the creature in the lane goes at once
	for uid in diff.u:                                                  # the numbers, as each effect lands
		var x: Dictionary = diff.u[uid]; var w := change_words(x)
		if x.has("new") or w.is_empty() or (x.has("gone") and (String(x.gone) == "bounce" or String(d.op) in ["kill", "sacrifice"])): continue
		var p := _unit_mid(int(x.side), int(x.lane)) + Vector2(0, -8)
		for k in mini(2, w.size()): _pop(hit + 0.12 * k, p + Vector2(0, -15 * k), String(w[k][0]), w[k][1], k == 0 and int(x.get("dhp", 0)) <= -4)
	for sd in 2:
		var dh := int(diff.hp[sd])
		if dh == 0: continue
		_pop(hit, _hero_at(sd) + Vector2(0, -26), ("%+d" % dh), Color("a8f0a8") if dh > 0 else Color("ff6a5a"), dh <= -3)
		var sd2 := sd
		_cue(hit, func(): show_hp[sd2] = int(post.hp[sd2]); hurt_t[sd2] = 0.35 if dh < 0 else 0.0)
	if side == 0 and int(diff.hand[0]) > 0 and not hushed: hand_hide = int(diff.hand[0]); hand_hide_t = (0.75 if String(d.kind) != "field" else 0.9) + (0.0 if id in ["insight", "study", "bargain", "soul_pact"] else 0.1)
	if int(diff.spirit[side]) > 0 and String(d.op) != "aura": _pop(hit + 0.1, _pool_at(side) + (Vector2(0, -26) if side == 0 else Vector2(0, 16)), "+%d spirit" % int(diff.spirit[side]), Color("a8c8ff"))
	if int(diff.next[side]) != 0: _pop(hit + 0.2, _pool_at(side) + (Vector2(0, -38) if side == 0 else Vector2(0, 28)), "%+d next round" % int(diff.next[side]), Color("a8c8ff"))
	fx_tag = ""

func _spell_col(id: String) -> Color:
	var d: Dictionary = Ring.SPELLS[id]
	match String(d.op):
		"dmg", "blast", "dmg_all", "face": return Color("ff9a3a")
		"heal", "heal_me", "heal_all", "cleanse": return Color("7ae0a0")
		"venom", "poison_all", "poison", "pact", "sacrifice": return Color("b070f0")
		"shield": return Color("8ad0ff")
	return SpellFace.col_of(id).lightened(0.3)

func _recipe(side: int, id: String, at: Array, pre: Dictionary, diff: Dictionary) -> float:
	## The look of each card when played. Returns when it lands (the numbers come up then, and the table catches up).
	var d: Dictionary = Ring.SPELLS[id]; var me := _hero_at(side); var foe := 1 - side; var dir := 1.0 if side == 0 else -1.0
	var src := me + Vector2(26.0, -8); var tg := me; var tid := 0; var fw := _fwd(side)
	if int(at[0]) >= 0:
		tg = _unit_mid(int(at[0]), int(at[1]))
		if pre.units[int(at[0])][int(at[1])] != null: tid = int(pre.units[int(at[0])][int(at[1])].id)
	var col := _spell_col(id); var theirs := _units_of(pre, foe); var mine := _units_of(pre, side)
	match id:
		"spark", "zap":
			var big := id == "spark"
			_fx("bolt", 0.0, 0.32, src, tg, Color("fff07a"), {"w": 2.0 if big else 1.0}); _fx("boom", 0.18, 0.35, tg, tg, Color("ffe46a"), {"r": 13.0 if big else 9.0}); _snd(0.0, "crit", 0.5)
			if id == "zap": _fx("cards", 0.3, 0.6, _deck_at(side), _hand_at(side), Color.WHITE, {"n": 1}); _snd(0.35, "card", 0.5)
			return 0.18
		"firebolt":
			_fx("orb", 0.0, 0.34, src, tg, Color("ff8a2a"), {"arc": 12.0, "sz": 4.0}); _fx("boom", 0.34, 0.4, tg, tg, Color("ff8a2a"), {"r": 18.0}); _snd(0.0, "shoot", 0.5); _snd(0.34, "boom", 0.45); return 0.34
		"fireball":
			_fx("orb", 0.0, 0.5, src, tg, Color("ff7a1a"), {"arc": 55.0, "sz": 7.0}); _fx("boom", 0.5, 0.5, tg, tg, Color("ff8a2a"), {"r": 30.0}); _shake(0.5, 3.0); _snd(0.0, "shoot", 0.6); _snd(0.5, "boom", 0.8)
			for n in [int(at[1]) - 1, int(at[1]) + 1]:
				if n >= 0 and n < Ring.LANES and pre.units[int(at[0])][n] != null: _fx("boom", 0.56, 0.35, _unit_mid(int(at[0]), n), Vector2.ZERO, Color("ffb05a"), {"r": 12.0})
			return 0.5
		"smite":
			_fx("sword", 0.0, 0.42, tg + Vector2(0, -80), tg, Color("ffe08a")); _fx("boom", 0.4, 0.45, tg, tg, Color("fff0a0"), {"r": 24.0}); _fx("ring", 0.4, 0.5, tg, tg, Color("ffe08a"), {"r": 40.0}); _shake(0.4, 3.0); _snd(0.38, "swing_heavy", 0.8); _snd(0.42, "thud", 0.7); return 0.4
		"banish":
			_fx("vortex", 0.0, 0.85, tg, tg, Color("7a3ad0"), {"r": 30.0}); _snd(0.0, "blink", 0.6); _snd(0.45, "c_die", 0.5); return 0.5
		"cull", "execute":
			_fx("slash", 0.05, 0.45, tg, Vector2(1, 1), Color("ffffff") if id == "cull" else Color("ff5a5a"))
			if id == "execute": _fx("slash", 0.18, 0.45, tg, Vector2(-1, 1), Color("ff5a5a"))
			_snd(0.05, "swing2", 0.7); _snd(0.2, "snip", 0.6); return 0.25 if id == "cull" else 0.35
		"storm":
			var pts := theirs.map(func(q): return q[0])
			_fx("hail", 0.0, 0.75, _row_at(foe), Vector2.ZERO, Color("dff4ff"), {"pts": pts}); _fx("wash", 0.0, 0.7, Vector2(0, MID_Y), Vector2(0, _far(foe)), Color("bfe6ff"), {"sub": "half"}); _snd(0.1, "water_2", 0.5); _snd(0.35, "hit_2", 0.6); return 0.4
		"inferno":
			var pts2 := theirs.map(func(q): return q[0])
			_fx("flames", 0.0, 0.9, Vector2.ZERO, Vector2.ZERO, Color("ff7a1a"), {"pts": pts2, "side": foe}); _shake(0.3, 3.0); _snd(0.0, "boom", 0.6); _snd(0.3, "boom", 0.6)
			for q in theirs: _fx("boom", 0.32, 0.45, q[0], Vector2.ZERO, Color("ff9a3a"), {"r": 20.0})
			return 0.38
		"dart":
			var hb := _hero_at(foe)
			_fx("arrow", 0.0, 0.3, src, hb, Color("e8d8b0")); _fx("boom", 0.3, 0.3, hb, hb, Color("fff0c0"), {"r": 10.0}); _snd(0.0, "shoot", 0.6); _snd(0.3, "hit", 0.6); return 0.3
		"meteor":
			var hb2 := _hero_at(foe)
			_fx("rock", 0.0, 0.6, hb2 + Vector2(-140.0, -150.0 * dir), hb2, Color("ff7a2a")); _fx("boom", 0.6, 0.6, hb2, hb2, Color("ff9a3a"), {"r": 36.0}); _fx("ring", 0.6, 0.6, hb2 + Vector2(0, 30), hb2, Color("ffc08a"), {"r": 60.0}); _shake(0.6, 5.0); _snd(0.1, "telegraph", 0.6); _snd(0.6, "boom", 1.0); return 0.6
		"snare":
			_fx("rope", 0.0, 0.7, tg, tg, Color("d8b070"), {"r": 22.0}); _snd(0.1, "ratchet", 0.6); return 0.35
		"venom":
			_fx("orb", 0.0, 0.28, src, tg, Color("9ae05a"), {"arc": 16.0, "sz": 3.0}); _fx("drip", 0.22, 0.85, tg, tg, Color("a060e0"), {"r": 16.0}); _snd(0.25, "water_3", 0.5); return 0.25
		"wither":
			_fx("drip", 0.0, 0.8, tg, tg, Color("8a8478"), {"r": 18.0, "dust": true}); _pulse(0.3, tid, true); _snd(0.0, "rustle", 0.6); return 0.3
		"gust", "recall":
			var to := _hand_at(int(at[0]))
			if id == "gust": _fx("wind", 0.0, 0.5, tg, fw, Color("e0f0ff")); _snd(0.0, "rustle_2", 0.7)
			else: _fx("glow", 0.0, 0.4, tg, tg, Color("c8e0ff"), {"r": 26.0}); _snd(0.0, "blink", 0.5)
			if tid != 0 and disp.has(tid): _fx("fly", 0.22, 0.55, unit_pos(int(at[0]), int(at[1])), to, Color.WHITE, {"card": disp[tid].card, "side": int(at[0])})
			if id == "gust": _fx("cards", 0.5, 0.55, _deck_at(side), _hand_at(side), Color.WHITE, {"n": 1})
			return 0.22
		"mend", "cleanse":
			var hc := Color("5aff8a") if id == "mend" else Color("ffffff")
			_fx("glow", 0.0, 0.8, tg, tg, hc, {"r": 28.0}); _fx("motes", 0.0, 0.9, tg + Vector2(0, 20), tg, hc, {"r": 18.0, "n": 18, "plus": id == "mend", "big": true}); _fx("ring", 0.05, 0.5, tg + Vector2(0, 20), tg, hc, {"r": 26.0})
			if id == "cleanse": _fx("ring", 0.15, 0.5, tg, tg, Color("e8fff0"), {"r": 28.0})
			_snd(0.0, "heal", 0.6); return 0.3
		"whet", "fury":
			if id == "fury": _fx("flare", 0.0, 0.7, tg, tg, Color("ff5a3a"), {"r": 22.0}); _fx("ring", 0.2, 0.45, tg, tg, Color("ff7a5a"), {"r": 30.0})
			else: _fx("glint", 0.05, 0.5, tg + Vector2(10, -8), tg, Color("fff6c0"), {"r": 12.0}); _fx("glint", 0.15, 0.45, tg + Vector2(-12, 4), tg, Color("fff6c0"), {"r": 8.0})
			_pulse(0.25, tid); _snd(0.0, "grind" if id == "whet" else "crit", 0.6); return 0.25
		"bark", "stoneskin":
			_fx("plates", 0.0, 0.6, tg, tg, Color("8a5a30") if id == "bark" else Color("a8a8b0"), {"r": 24.0}); _pulse(0.35, tid); _snd(0.3, "chop_board" if id == "bark" else "rock_hit", 0.6); return 0.35
		"ward":
			_fx("bubble", 0.0, 0.7, tg, tg, Color("8ad0ff"), {"r": 26.0}); _snd(0.0, "ward", 0.7); return 0.3
		"quicken":
			_fx("speed", 0.0, 0.55, tg, fw, Color("fff0a0")); _pulse(0.25, tid); _snd(0.0, "dash", 0.6); return 0.25
		"frenzy":
			_fx("claws", 0.0, 0.55, tg, tg, Color("ff6a3a")); _pulse(0.3, tid); _snd(0.05, "swing1", 0.6); _snd(0.2, "swing3", 0.6); return 0.3
		"tonic", "feast":
			var big2 := id == "feast"
			_fx("glow", 0.0, 0.8, me, me, Color("7ae0a0"), {"r": 34.0 if big2 else 26.0}); _fx("motes", 0.0, 0.95, me + Vector2(0, 30), me, Color("7ae0a0"), {"r": 22.0, "n": 22 if big2 else 14, "plus": true})
			if big2: _fx("ring", 0.2, 0.6, me + Vector2(0, 30), me, Color("a8f0c8"), {"r": 40.0})
			_snd(0.0, "heal", 0.7); return 0.35
		"insight", "study":
			_fx("cards", 0.0, 0.8, _deck_at(side), _hand_at(side), Color.WHITE, {"n": int(d.n)}); _fx("glow", 0.0, 0.5, src, src, Color("c8e0ff"), {"r": 16.0}); _snd(0.1, "paper", 0.6); _snd(0.3, "card", 0.5); return 0.45
		"kindle", "stash", "overcharge", "wellspring":
			var pool := _pool_at(side)
			if id == "overcharge": _fx("bolt", 0.0, 0.45, pool + Vector2(-24, -14), pool + Vector2(24, -14), Color("bfe0ff"), {"w": 1.0}); _fx("bolt", 0.12, 0.4, pool + Vector2(-20, 10), pool + Vector2(22, -4), Color("ffffff"), {"w": 1.0}); _snd(0.0, "crit", 0.5)
			_fx("stream", 0.0 if id != "stash" else 0.1, 0.75 if id != "stash" else 0.9, src, pool, Color("6aa8ff") if id != "stash" else Color("b8d0ff"), {"n": 12 if id != "stash" else 8})
			_fx("glow", 0.5, 0.5, pool, pool, Color("6aa8ff"), {"r": 22.0}); _snd(0.0, "infuse", 0.6)
			_fx("cards", 0.35, 0.55, _deck_at(side), _hand_at(side), Color.WHITE, {"n": 1})
			if id == "wellspring": _fx("icon", 0.1, 0.6, src, _row_at(side), Color("6aa8ff"), {"icon": String(Ring.SPELL_ICON[id])})
			return 0.5
		"siphon":
			_fx("boom", 0.12, 0.3, tg, tg, Color("ff5a6a"), {"r": 12.0}); _fx("beam", 0.0, 0.55, tg, src, Color("ff5a6a")); _fx("stream", 0.15, 0.7, tg, me, Color("7ae0a0"), {"n": 10}); _snd(0.0, "infuse", 0.6); return 0.15
		"chain":
			var pts3 := [src, tg]
			for q in theirs:
				if int(q[2]) != int(at[1]): pts3.append(q[0])
			_fx("bolt", 0.0, 0.7, src, tg, Color("cfe8ff"), {"pts": pts3, "w": 2.0})
			for i in range(1, pts3.size()): _fx("boom", 0.1 + 0.15 * (i - 1), 0.3, pts3[i], Vector2.ZERO, Color("cfe8ff"), {"r": 12.0})
			_snd(0.0, "crit", 0.6); _snd(0.2, "crit", 0.5); return 0.2
		"crescendo":
			var stack := maxi(0, int(pre.chain[side]))
			for i in stack + 1: _fx("ring", 0.06 * i, 0.4, src, src, Color("d0a0ff"), {"r": 14.0 + 6.0 * i})
			_fx("orb", 0.1, 0.32, src, tg, Color("d0a0ff"), {"arc": 20.0, "sz": 3.0 + float(mini(stack, 3))}); _fx("boom", 0.42, 0.35, tg, tg, Color("d0a0ff"), {"r": 14.0 + 4.0 * stack}); _snd(0.0, "bell", 0.5); return 0.42
		"plague":
			for q in theirs: _fx("drip", 0.05, 0.9, q[0], Vector2.ZERO, Color("8ac060"), {"r": 16.0})
			_fx("wash", 0.0, 0.8, Vector2(0, MID_Y), Vector2(0, _far(foe)), Color("8ac060"), {"sub": "half"}); _snd(0.0, "rustle_3", 0.6); return 0.35
		"frost_nova":
			var c0 := _row_at(foe)
			_fx("ring", 0.0, 0.6, c0, c0, Color("cff0ff"), {"r": 120.0}); _fx("wash", 0.0, 0.7, Vector2(0, MID_Y), Vector2(0, _far(foe)), Color("cff0ff"), {"sub": "half"})
			for q in theirs: _fx("shards", 0.15, 0.7, q[0], Vector2.ZERO, Color("cff0ff"), {"r": 20.0})
			_snd(0.0, "water", 0.5); _snd(0.15, "clack", 0.5); return 0.3
		"rally_cry", "war_drum":
			for i in (3 if id == "war_drum" else 1): _fx("ring", 0.16 * i, 0.55, me + Vector2(0, 20), me, Color("ffd07a"), {"r": 110.0})
			for q in mine: _pulse(0.25 + 0.05 * int(q[2]), int(q[1]))
			if id == "war_drum": _fx("icon", 0.0, 0.6, src, _row_at(side), Color("ffd07a"), {"icon": String(Ring.SPELL_ICON[id])}); _snd(0.0, "thud", 0.7); _snd(0.16, "thud", 0.6); _snd(0.32, "thud", 0.6)
			else: _snd(0.0, "bell", 0.6)
			return 0.3
		"mass_mend":
			for q in mine: _fx("motes", 0.0, 0.85, q[0] + Vector2(0, 18), Vector2.ZERO, Color("7ae0a0"), {"r": 14.0, "n": 10, "plus": true}); _fx("glow", 0.0, 0.6, q[0], Vector2.ZERO, Color("7ae0a0"), {"r": 20.0})
			_snd(0.0, "heal", 0.7); return 0.35
		"second_wind":
			_fx("motes", 0.0, 0.7, me + Vector2(0, 20), me, Color("ffffff"), {"r": 18.0, "n": 12}); _fx("cards", 0.15, 0.65, me, _hand_at(side), Color("fff6e0"), {"n": 1, "ghost": true}); _snd(0.0, "blink", 0.5); return 0.45
		"bargain", "soul_pact":
			_fx("motes", 0.0, 0.7, me + Vector2(0, 26), me, Color("c03050"), {"r": 18.0, "n": 10 if id == "bargain" else 18}); _fx("glow", 0.0, 0.5, me, me, Color("a02040"), {"r": 26.0})
			_fx("cards", 0.2, 0.7, _deck_at(side), _hand_at(side), Color.WHITE, {"n": int(d.n)}); _snd(0.0, "seal", 0.6); _snd(0.3, "card", 0.5); return 0.3
		"offering":
			if tid != 0: _fx("motes", 0.0, 0.7, tg + Vector2(0, 18), tg, Color("b070f0"), {"r": 20.0, "n": 16}); _pulse(0.0, tid, true)
			_fx("stream", 0.25, 0.7, tg, _pool_at(side), Color("6aa8ff"), {"n": 10}); _fx("cards", 0.35, 0.6, _deck_at(side), _hand_at(side), Color.WHITE, {"n": int(d.n)}); _snd(0.0, "c_die", 0.5); _snd(0.3, "infuse", 0.5); return 0.3
		"dispel":
			_fx("ring", 0.0, 0.6, Vector2(MID, MID_Y), Vector2.ZERO, Color("ffffff"), {"r": 220.0}); _fx("shards", 0.2, 0.6, _row_at(foe) + Vector2(0, -6), Vector2.ZERO, Color("ffffff"), {"r": 18.0})
			if String(pre.field) != "": _fx("wash", 0.0, 0.6, Vector2(0, 0), Vector2(TW, 0), Color("ffffff"), {"sub": "clear"})
			_snd(0.0, "blink", 0.6); _snd(0.2, "clack", 0.5); return 0.3
		"spring":
			for q in mine: _fx("ripple", 0.05, 0.8, q[0] + Vector2(0, 18), Vector2.ZERO, Color("6ab8f0"))
			_fx("icon", 0.0, 0.6, src, _row_at(side), Color("6ab8f0"), {"icon": String(Ring.SPELL_ICON[id])}); _snd(0.0, "water", 0.6); return 0.4
		"spikes":
			var pts4 := []
			for l in Ring.LANES: pts4.append(unit_pos(foe, l) + Vector2(0, 2))
			_fx("spikes", 0.1, 0.65, Vector2.ZERO, Vector2.ZERO, Color("d8c8a8"), {"pts": pts4}); _fx("icon", 0.0, 0.6, src, _row_at(side), Color("d8c8a8"), {"icon": String(Ring.SPELL_ICON[id])}); _snd(0.15, "clack", 0.6); return 0.4
		"lantern", "focus":
			_fx("glow", 0.0, 0.8, me + Vector2(0, -6), me, Color("ffd890") if id == "lantern" else Color("f0a0e8"), {"r": 34.0}); _fx("glint", 0.15, 0.5, me + Vector2(14 * dir, -24), me, Color("fff6d0"), {"r": 12.0})
			_fx("icon", 0.0, 0.6, src, _row_at(side), Color("ffd890"), {"icon": String(Ring.SPELL_ICON[id])}); _snd(0.0, "bell", 0.5); return 0.4
		"bulwark":
			_fx("wall", 0.0, 0.8, me + Vector2(40.0, 30), me, Color("a8a090")); _fx("icon", 0.0, 0.6, src, _row_at(side), Color("a8a090"), {"icon": String(Ring.SPELL_ICON[id])}); _snd(0.2, "thud", 0.7); return 0.4
		"armory":
			for q in mine: _fx("bubble", 0.1, 0.6, q[0], Vector2.ZERO, Color("8ad0ff"), {"r": 20.0})
			_fx("icon", 0.0, 0.6, src, _row_at(side), Color("c8d4f0"), {"icon": String(Ring.SPELL_ICON[id])}); _snd(0.0, "equip", 0.6); return 0.4
		"bone_altar":
			_fx("smoke", 0.0, 0.9, me + Vector2(0, 30), me, Color("5a4a60"), {"r": 24.0}); _fx("icon", 0.0, 0.6, src, _row_at(side), Color("d8d0c0"), {"icon": String(Ring.SPELL_ICON[id])}); _snd(0.0, "c_die", 0.4); return 0.4
		"toll_gate":
			_fx("bars", 0.0, 0.7, _hero_at(foe) + Vector2(40.0, 34.0), Vector2.ZERO, Color("8a8a98")); _fx("icon", 0.0, 0.6, src, _row_at(side), Color("c8c0a8"), {"icon": String(Ring.SPELL_ICON[id])}); _shake(0.35, 2.0); _snd(0.33, "clack", 0.8); return 0.4
		# ---- 0.91.0: the new cards
		"adrenaline":
			_fx("flare", 0.0, 0.6, tg, tg, Color("ff7a3a"), {"r": 20.0}); _fx("speed", 0.05, 0.5, tg, fw, Color("ffb070")); _pulse(0.25, tid); _snd(0.0, "crit", 0.6); return 0.25
		"wild_growth", "overgrowth":
			var big3 := id == "overgrowth"
			_fx("vines", 0.0, 0.8 if big3 else 0.65, tg, tg, Color("5ac060"), {"r": 26.0 if big3 else 20.0, "n": 7 if big3 else 4}); _fx("motes", 0.1, 0.7, tg + Vector2(0, 16), tg, Color("a8f0a0"), {"r": 16.0, "n": 10, "plus": true})
			if big3: _fx("ring", 0.3, 0.5, tg, tg, Color("8ae08a"), {"r": 34.0}); _shake(0.35, 1.5)
			_pulse(0.35, tid); _snd(0.0, "rustle", 0.6); return 0.35
		"verdant_surge":
			_fx("wash", 0.0, 0.7, Vector2(0, _far(side)), Vector2(0, MID_Y), Color("7ad07a"), {"sub": "half"})
			for q in mine: _fx("vines", 0.1, 0.6, q[0], Vector2.ZERO, Color("5ac060"), {"r": 18.0, "n": 4}); _pulse(0.4, int(q[1]))
			_snd(0.0, "rustle_2", 0.7); return 0.4
		"hallow":
			_fx("lane", 0.0, 0.9, Vector2.ZERO, Vector2.ZERO, Color("ffe08a"), {"side": side, "lane": int(at[1])}); _fx("glint", 0.3, 0.5, tg + Vector2(12, -14), tg, Color("fff6c0"), {"r": 12.0}); _snd(0.0, "bell", 0.6); return 0.35
		"summoning_circle":
			var pl := _pool_at(side) + (Vector2(0, -30) if side == 0 else Vector2(0, 20))
			_fx("ring", 0.0, 0.7, pl, pl, Color("b8a0ff"), {"r": 26.0}); _fx("ring", 0.15, 0.6, pl, pl, Color("d8c8ff"), {"r": 16.0}); _fx("motes", 0.0, 0.8, pl + Vector2(0, 10), pl, Color("d8c8ff"), {"r": 14.0, "n": 12}); _fx("glint", 0.4, 0.5, pl, pl, Color("ffffff"), {"r": 10.0}); _snd(0.0, "infuse", 0.6); return 0.4
		"vigor_totem":
			_fx("plates", 0.0, 0.6, me + Vector2(0, 10), me, Color("8ac070"), {"r": 22.0}); _fx("icon", 0.1, 0.6, src, _row_at(side), Color("8ac070"), {"icon": String(Ring.SPELL_ICON[id])}); _snd(0.0, "thud", 0.6); return 0.4
		"kin_fury", "pack_unity":
			if id == "kin_fury":
				for q in mine:
					if int(q[1]) != tid: _fx("beam", 0.0, 0.5, q[0], tg, Color("ffb060"))
				_fx("flare", 0.1, 0.6, tg, tg, Color("ff8a3a"), {"r": 20.0}); _pulse(0.3, tid)
			else:
				for q in mine: _fx("beam", 0.0, 0.5, q[0], me + Vector2(0, -10), Color("ffb060")); _pulse(0.3, int(q[1]))
				_fx("ring", 0.1, 0.5, me + Vector2(0, 20), me, Color("ffb060"), {"r": 90.0})
			_snd(0.0, "bell", 0.5); return 0.3
		"blood_price":
			_fx("drip", 0.0, 0.6, tg, tg, Color("c02040"), {"r": 14.0}); var ft := _unit_mid(1 - side, int(at[1]))
			_fx("orb", 0.15, 0.3, tg, ft, Color("ff4a5a"), {"arc": 10.0, "sz": 4.0}); _fx("boom", 0.45, 0.35, ft, ft, Color("ff4a5a"), {"r": 16.0}); _snd(0.0, "c_die", 0.3); _snd(0.45, "boom", 0.5); return 0.45
		"last_charge":
			var ft2 := _unit_mid(1 - side, int(at[1]))
			_fx("speed", 0.0, 0.4, tg, fw, Color("fff0c0")); _fx("boom", 0.3, 0.5, ft2, ft2, Color("ffd08a"), {"r": 26.0}); _fx("smoke", 0.3, 0.7, tg, tg, Color("d8d0c0"), {"r": 18.0}); _shake(0.3, 3.0); _snd(0.0, "dash", 0.6); _snd(0.3, "boom", 0.8); return 0.32
		"meditate":
			_fx("glow", 0.0, 0.9, tg, tg, Color("c8d8ff"), {"r": 30.0}); _fx("ripple", 0.0, 0.8, tg + Vector2(0, 18), tg, Color("c8d8ff")); _pulse(0.2, tid, true)
			_fx("cards", 0.35, 0.6, _deck_at(side), _hand_at(side), Color.WHITE, {"n": 3}); _snd(0.0, "bell", 0.4); _snd(0.4, "card", 0.5); return 0.4
		"spirit_tap":
			_fx("drip", 0.0, 0.6, tg, tg, Color("8a8478"), {"r": 14.0, "dust": true}); _fx("stream", 0.1, 0.7, tg, _pool_at(side), Color("6aa8ff"), {"n": 10}); _pulse(0.1, tid, true); _snd(0.0, "infuse", 0.5); return 0.45
		"shield_wall":
			_fx("rope", 0.0, 0.6, tg, tg, Color("a8a090"), {"r": 18.0})
			for q in mine:
				if int(q[1]) != tid: _fx("bubble", 0.15, 0.6, q[0], Vector2.ZERO, Color("8ad0ff"), {"r": 22.0})
			_fx("wall", 0.0, 0.7, tg + fw * 44.0, tg, Color("a8a090"), {"flat": true}); _snd(0.0, "ward", 0.6); return 0.3
		"devour":
			var best = Ring._strongest(pre, side, tid); var bp := _unit_mid(side, 1) if best == null else tg
			if best != null:
				for l in Ring.LANES:
					if pre.units[side][l] != null and int(pre.units[side][l].id) == int(best.id): bp = _unit_mid(side, l)
			_fx("claws", 0.0, 0.4, tg, tg, Color("c04050")); _fx("smoke", 0.2, 0.7, tg, tg, Color("704050"), {"r": 18.0}); _fx("stream", 0.3, 0.6, tg, bp, Color("ff6a7a"), {"n": 12})
			if best != null: _pulse(0.7, int(best.id))
			_snd(0.0, "swing2", 0.6); _snd(0.25, "c_die", 0.5); return 0.6
		"bone_armor":
			_fx("drip", 0.0, 0.5, tg, tg, Color("c02040"), {"r": 12.0}); _fx("plates", 0.1, 0.6, tg, tg, Color("e8e0c8"), {"r": 22.0})
			for n2 in [int(at[1]) - 1, int(at[1]) + 1]:
				if n2 >= 0 and n2 < Ring.LANES and pre.units[side][n2] != null: _fx("bubble", 0.3, 0.6, _unit_mid(side, n2), Vector2.ZERO, Color("e8e0c8"), {"r": 20.0})
			_snd(0.1, "rock_hit", 0.6); return 0.4
		"life_for_life":
			_fx("smoke", 0.0, 0.7, tg, tg, Color("d8d0c0"), {"r": 18.0}); _fx("stream", 0.2, 0.7, tg, me, Color("7ae0a0"), {"n": 12}); _fx("glow", 0.6, 0.5, me, me, Color("7ae0a0"), {"r": 26.0}); _snd(0.0, "c_die", 0.4); _snd(0.5, "heal", 0.6); return 0.6
		"blood_rite":
			_fx("drip", 0.0, 0.7, me + Vector2(0, -6), me, Color("c02040"), {"r": 16.0}); _fx("flare", 0.2, 0.6, tg, tg, Color("d02040"), {"r": 20.0}); _pulse(0.4, tid); _snd(0.0, "seal", 0.6); return 0.4
		"overexert":
			_fx("claws", 0.0, 0.5, tg, tg, Color("ffb060")); _fx("speed", 0.0, 0.6, tg, fw, Color("ffe0a0")); _pulse(0.3, tid); _snd(0.0, "dash", 0.5); return 0.3
		"sidestep", "shove":
			var dest := int(at[1]); var row := int(at[0])
			for nb in [dest + 1, dest - 1]:
				if nb >= 0 and nb < Ring.LANES and pre.units[row][nb] == null: dest = nb; break
			if dest == int(at[1]): dest = int(at[1]) + 1 if int(at[1]) < Ring.LANES - 1 else int(at[1]) - 1
			_fx("swap", 0.0, 0.55, tg, _unit_mid(row, dest), Color("c8e0ff") if id == "sidestep" else Color("ffb0a0"))
			if id == "shove": _fx("wind", 0.0, 0.45, tg, -fw, Color("e0f0ff"))
			else: _fx("speed", 0.0, 0.4, tg, fw, Color("c8e0ff"))
			_snd(0.0, "dash", 0.5); return 0.3
		"tidal_wave":
			_fx("tide", 0.0, 0.9, Vector2(0, MID_Y), Vector2(0, _far(foe)), Color("5ab0f0"))
			for uid in diff.u:
				if String(diff.u[uid].get("gone", "")) == "bounce" and disp.has(uid): _fx("fly", 0.45, 0.55, unit_pos(int(diff.u[uid].side), int(diff.u[uid].lane)), _hand_at(foe), Color.WHITE, {"card": disp[uid].card, "side": foe})
			_shake(0.3, 2.0); _snd(0.0, "water_2", 0.8); return 0.45
		"mirror_image", "doppelganger":
			var lane2 := -1
			for l in [1, 0, 2]:
				if pre.units[side][l] == null: lane2 = l; break
			var to2 := _unit_mid(side, maxi(0, lane2)); var u0 = pre.units[int(at[0])][int(at[1])]
			if id == "doppelganger": _fx("beam", 0.0, 0.5, tg, to2, Color("c8a0ff")); _fx("vortex", 0.0, 0.5, tg, tg, Color("a080e0"), {"r": 18.0})
			else: _fx("glint", 0.0, 0.5, tg + Vector2(10, -12), tg, Color("e0f0ff"), {"r": 12.0})
			if u0 != null: _fx("ghost", 0.1, 0.6, tg, to2, Color("c8e0ff") if id == "mirror_image" else Color("c8a0ff"), {"card": u0.card, "flip": side == 1})
			_snd(0.0, "blink", 0.6); return 0.6
		"steal_strength":
			var mine_at := _unit_mid(side, int(at[1]))
			_fx("beam", 0.0, 0.5, tg, mine_at, Color("ffd060")); _fx("stream", 0.1, 0.6, tg, mine_at, Color("ffe08a"), {"n": 10}); _fx("glint", 0.5, 0.4, mine_at, mine_at, Color("fff6c0"), {"r": 12.0}); _pulse(0.1, tid, true); _snd(0.0, "infuse", 0.6); return 0.4
		"silence", "hex":
			_fx("hush", 0.0, 0.8, tg, tg, Color("c8c0d8") if id == "silence" else Color("9ad070"), {"r": 26.0})
			if id == "hex": _fx("vortex", 0.0, 0.7, tg, tg, Color("6ab050"), {"r": 24.0}); _fx("shards", 0.35, 0.5, tg, tg, Color("9ad070"), {"r": 18.0}); _pulse(0.4, tid, true)
			_snd(0.0, "blink", 0.5); return 0.4
		"weary":
			_fx("smoke", 0.0, 0.9, tg + Vector2(0, -16), tg, Color("a8a0b8"), {"r": 16.0}); _fx("rope", 0.1, 0.7, tg, tg, Color("a8a0b8"), {"r": 20.0}); _snd(0.0, "rustle_3", 0.6); return 0.4
		"disarm":
			_fx("slash", 0.0, 0.4, tg, Vector2(1, -1), Color("c8e0ff")); _fx("icon", 0.1, 0.6, tg, tg + Vector2(-30.0 * dir, -50), Color("c8e0ff"), {"icon": "w_dagger_2"}); _snd(0.0, "clack", 0.6); return 0.2
		"provoke":
			_fx("wall", 0.0, 0.7, tg + fw * 44.0, tg, Color("c8d4f0"), {"flat": true}); _fx("ring", 0.1, 0.6, tg, tg, Color("c8d4f0"), {"r": 34.0}); _pulse(0.3, tid); _snd(0.0, "thud", 0.6); return 0.3
		"take_wing":
			_fx("wind", 0.0, 0.6, tg, fw, Color("f0f8ff")); _fx("motes", 0.0, 0.8, tg + Vector2(0, 16), tg, Color("ffffff"), {"r": 20.0, "n": 14}); _pulse(0.3, tid); _snd(0.0, "rustle_2", 0.6); return 0.3
		"vampiric":
			_fx("drip", 0.0, 0.6, tg, tg, Color("c02040"), {"r": 14.0}); _fx("glow", 0.1, 0.7, tg, tg, Color("ff5a6a"), {"r": 24.0}); _pulse(0.3, tid); _snd(0.0, "seal", 0.5); return 0.3
		"stampede":
			for q in mine: _fx("trample", 0.05 * int(q[2]), 0.6, q[0], q[0] + fw * 90.0, Color("d8b888"))
			_fx("speed", 0.0, 0.5, _row_at(side), fw, Color("ffe0a0")); _shake(0.2, 2.5); _snd(0.0, "thud", 0.7); _snd(0.2, "thud", 0.6); return 0.35
		"shatter":
			_fx("shatter", 0.0, 0.5, tg, tg, Color("dfe8ff"), {"r": 24.0}); _fx("boom", 0.2, 0.35, tg, tg, Color("c8d8ff"), {"r": 14.0}); _snd(0.0, "clack", 0.7); _snd(0.2, "hit", 0.6); return 0.22
		"earthquake":
			_fx("quake", 0.0, 0.9, Vector2(0, _far(1)), Vector2(0, _far(0)), Color("8a7050")); _shake(0.1, 5.0); _shake(0.4, 3.0); _snd(0.0, "boom", 0.7); _snd(0.3, "thud", 0.7); return 0.35
		"rummage":
			if not pre.hand[side].is_empty() and pre.hand[side].size() > 1: _fx("smoke", 0.0, 0.5, _hand_at(side) + (Vector2(-140, -10) if side == 0 else Vector2(0, 10)), Vector2.ZERO, Color("a89880"), {"r": 12.0})
			_fx("cards", 0.15, 0.7, _deck_at(side), _hand_at(side), Color.WHITE, {"n": 2}); _snd(0.0, "paper", 0.6); return 0.4
		"kindred_call", "arcane_search":
			_fx("icon", 0.0, 0.5, src, _deck_at(side), Color("c8e0ff"), {"icon": "paw" if id == "kindred_call" else "book"}); _fx("cards", 0.4, 0.55, _deck_at(side), _hand_at(side), Color.WHITE, {"n": 1})
			if id == "arcane_search": _fx("glint", 0.35, 0.4, _deck_at(side), Vector2.ZERO, Color("fff6c0"), {"r": 10.0})
			_snd(0.0, "card", 0.5); return 0.45
		"exhume":
			var lane3 := 1
			for l in [1, 0, 2]:
				if pre.units[side][l] == null: lane3 = l; break
			var ep := _unit_mid(side, lane3)
			_fx("smoke", 0.0, 0.9, ep + Vector2(0, 16), ep, Color("6a5a70"), {"r": 22.0}); _fx("motes", 0.1, 0.8, ep + Vector2(0, 18), ep, Color("d8c8ff"), {"r": 18.0, "n": 14})
			var gc = pre.grave[side][int(at[1])] if int(at[0]) == Ring.PICK_DEAD else null      # the one that was chosen, or the biggest
			if gc == null: for c4 in pre.grave[side]: if not Ring.is_spell(c4) and (gc == null or Ring.power(c4) > Ring.power(gc)): gc = c4
			if gc != null: _fx("ghost", 0.15, 0.6, ep + Vector2(0, 30), ep, Color("d8c8ff"), {"card": gc, "flip": side == 1})
			_snd(0.0, "c_die", 0.4); _snd(0.4, "blink", 0.6); return 0.6
		"return_to_earth":
			_fx("ripple", 0.0, 0.8, me + Vector2(0, 30), me, Color("a88a60")); _fx("cards", 0.0, 0.6, me, _deck_at(side), Color("d8c8a0"), {"n": mini(3, (pre.grave[side] as Array).size()), "ghost": true}); _fx("cards", 0.45, 0.5, _deck_at(side), _hand_at(side), Color.WHITE, {"n": 1}); _snd(0.0, "rustle", 0.6); return 0.5
		"scavenge":
			_fx("shards", 0.0, 0.6, me + Vector2(0, 26), me, Color("e8e0c8"), {"r": 16.0}); _fx("cards", 0.2, 0.7, _deck_at(side), _hand_at(side), Color.WHITE, {"n": mini(int(Ring.SPELLS[id].n), (pre.grave[side] as Array).size())}); _snd(0.0, "card", 0.6); return 0.45
		"arcane_echo", "momentum":
			var k4 := int(pre.chain[side])
			for i in k4 + 1: _fx("ring", 0.08 * i, 0.45, src, src, Color("d0a0ff") if id == "arcane_echo" else Color("8ab0ff"), {"r": 12.0 + 6.0 * i})
			if id == "arcane_echo": _fx("cards", 0.25, 0.6, _deck_at(side), _hand_at(side), Color.WHITE, {"n": 1 + k4})
			else: _fx("stream", 0.2, 0.6, src, _pool_at(side), Color("6aa8ff"), {"n": 6 + 3 * k4})
			_snd(0.0, "bell", 0.5); return 0.4
		"royal_decree":                                                 # 1.27.0: nobody fights this round: a gold line falls between the two sides
			var mid := Vector2(MID, MID_Y); _fx("ring", 0.0, 0.8, mid, mid, Color("ffd75e"), {"r": 130.0}); _fx("beam", 0.1, 0.8, Vector2(LANE_X[0] - 60.0, MID_Y), Vector2(LANE_X[2] + 60.0, MID_Y), Color("ffd75e"))
			for q in mine + theirs: _fx("glint", 0.3, 0.5, q[0], q[0], Color("fff6c0"), {"r": 12.0})
			_snd(0.0, "bell", 0.8); return 0.4
		"heirloom":
			_fx("icon", 0.0, 0.5, tg + Vector2(0, -50), tg + Vector2(0, -10), Color("ffd75e"), {"icon": String(Ring.SPELL_ICON[id])}); _fx("glint", 0.4, 0.5, tg, tg, Color("ffd75e"), {"r": 14.0}); _pulse(0.45, tid); _snd(0.0, "bell", 0.6); return 0.45
		"prism_burst":
			var cols := [Color("ff8a8a"), Color("8ae0ff"), Color("ffe08a"), Color("a8f0a8")]
			for i in 3: _fx("beam", 0.04 * i, 0.4, src + Vector2(0, (i - 1) * 6), tg, cols[i])
			_fx("shards", 0.3, 0.5, tg, tg, Color("e8f0ff"), {"r": 18.0}); _fx("boom", 0.32, 0.35, tg, tg, Color("e0e8ff"), {"r": 14.0}); _snd(0.0, "crit", 0.5); return 0.32
		"ossuary_bell":
			_fx("ring", 0.0, 0.6, me + Vector2(0, -10), me, Color("e8e0c8"), {"r": 30.0}); _fx("ring", 0.2, 0.6, me + Vector2(0, -10), me, Color("e8e0c8"), {"r": 44.0}); _fx("smoke", 0.0, 0.8, me + Vector2(0, 30), me, Color("5a4a60"), {"r": 20.0})
			_fx("icon", 0.0, 0.6, src, _row_at(side), Color("e8e0c8"), {"icon": String(Ring.SPELL_ICON[id])}); _snd(0.0, "bell", 0.7); return 0.4
		"feather_cloak", "war_harness", "blood_charm", "tower_shield":
			_fx("clamp", 0.0, 0.65, tg, tg, Color("c8d4f0"), {"icon": String(Ring.SPELL_ICON[id])}); _pulse(0.38, tid); _snd(0.36, "equip", 0.8)
			match id:
				"feather_cloak": _fx("wind", 0.35, 0.5, tg, fw, Color("f0f8ff"))
				"war_harness": _fx("speed", 0.35, 0.5, tg, fw, Color("e8c890"))
				"blood_charm": _fx("drip", 0.35, 0.6, tg, tg, Color("c02040"), {"r": 12.0})
				"tower_shield": _fx("wall", 0.35, 0.6, tg + fw * 44.0, tg, Color("c8d4f0"), {"flat": true})
			return 0.38
		"bog_trap", "counter_charm":
			var row2 := _row_at(side) + Vector2(0, -6)
			_fx("cards", 0.0, 0.4, src, row2, SpellFace.KIND_COL["trap"], {"n": 1, "back": true})
			if id == "bog_trap": _fx("drip", 0.35, 0.6, row2 + Vector2(0, -12), row2, Color("6a7a40"), {"r": 12.0})
			else: _fx("bars", 0.3, 0.55, row2 + Vector2(0, 30), Vector2.ZERO, Color("a8a0c0"))
			_snd(0.0, "card", 0.5); _snd(0.5, "clack", 0.6); return 0.5
	match String(d.kind):
		"trap":
			var row := _row_at(side) + Vector2(0, -6)
			_fx("cards", 0.0, 0.4, src, row, SpellFace.KIND_COL["trap"], {"n": 1, "back": true}); _fx("jaws", 0.35, 0.55, row + Vector2(0, -14), row, Color("c8c0b8"), {"r": 16.0}); _snd(0.0, "card", 0.5); _snd(0.58, "clack", 0.7); return 0.5
		"gear":
			_fx("clamp", 0.0, 0.65, tg, tg, Color("c8d4f0"), {"icon": String(Ring.SPELL_ICON[id])}); _pulse(0.38, tid); _snd(0.36, "equip", 0.8); return 0.38
		"field":
			_fx("wash", 0.0, 0.95, Vector2(0, 0), Vector2(TW, 0), Color({"full_moon": "6a7ad8", "drought": "ff9a3a", "fog": "d8d8e0", "thunderstorm": "5a6a90", "blood_moon": "c03040"}.get(id, "ffffff")), {"sub": id, "from": side})
			if id == "thunderstorm":
				for i in 3: _fx("bolt", 0.25 + 0.15 * i, 0.3, Vector2(150 + i * 150, 20), Vector2(170 + i * 140, 170), Color("cfe8ff"), {"w": 1.5})
				_shake(0.3, 2.0)
			if id == "full_moon": _fx("cards", 0.4, 0.55, _deck_at(side), _hand_at(side), Color.WHITE, {"n": 1})
			_snd(0.0, "water_2" if id == "fog" else ("crit" if id == "thunderstorm" else "bell"), 0.5); return 0.45
	_fx("orb", 0.0, 0.32, src, tg, col, {"arc": 16.0, "sz": 4.0}); _fx("boom", 0.32, 0.35, tg, tg, col, {"r": 14.0}); return 0.32      # (every card has its own look above; this is a fallback)

# ------------------------------------------------------------------ animation
func _process(dt: float) -> void:
	super._process(dt)
	tick += dt; beat_t += dt; say_t -= dt; dt *= _speed(); banner_t -= dt; hand_hide_t -= dt
	for k in faces.keys():                                           # a card face not drawn lately stops being painted, then is let go
		var fe: Dictionary = faces[k]; var idle: float = tick - float(fe.used)
		if idle > 6.0: (fe.vp as SubViewport).queue_free(); faces.erase(k)
		else: (fe.vp as SubViewport).render_target_update_mode = SubViewport.UPDATE_ALWAYS if idle < 0.5 else SubViewport.UPDATE_DISABLED
	if not reveal.is_empty():
		reveal.t = float(reveal.t) + dt
	if hand_hide_t <= 0.0: hand_hide = 0
	shake = maxf(0.0, shake - dt * 14.0)
	shake_off = Vector2(randf_range(-1, 1), randf_range(-1, 1)) * shake if shake > 0.05 else Vector2.ZERO
	if not s.is_empty() and s.has("notes") and not (s.notes as Array).is_empty():      # 0.59.0: a trap went off, a Lifeline held: said once, in plain words
		var nt: Dictionary = (s.notes as Array).pop_front(); _note(("Your " if int(nt.side) == 0 else "Their ") + String(nt.text)); Sfx.play("crit", 0.5, 0.2)
	for i in 2: hurt_t[i] = max(0.0, hurt_t[i] - dt)
	for p in pops: p.t += dt
	pops = pops.filter(func(p): return p.t < 0.95)
	for e in fx:
		e.t = float(e.t) + dt
		if float(e.t) >= 0.0 and not e.has("on"):
			e["on"] = true
			if e.has("fn"): (e.fn as Callable).call()
	fx = fx.filter(func(e): return float(e.t) < float(e.d))
	for id in disp.keys():
		var d: Dictionary = disp[id]; d.flash = max(0.0, float(d.flash) - dt * 4.0); d.born = min(1.0, float(d.born) + dt * 3.2); d.grow = minf(1.0, float(d.get("grow", 1.0)) + dt * 2.2)
		if d.has("next"):
			d.next_t = float(d.next_t) - dt
			if float(d.next_t) <= 0.0:
				var hurt: bool = int(d.next.hp) < int(d.hp); d.merge(d.next, true); d.erase("next")
				if hurt: d.flash = 1.0; d.frame = 8; d["unflinch"] = 0.25
		if d.has("unflinch"):
			d.unflinch = float(d.unflinch) - dt
			if float(d.unflinch) <= 0.0: d.erase("unflinch"); d.frame = 0
		if d.has("leave_t"):
			d.leave_t = float(d.leave_t) - dt
			if float(d.leave_t) <= 0.0:
				d.alpha = float(d.alpha) - dt * 3.0; d.frame = 8
				if float(d.alpha) <= 0.0 or d.get("gone_fly", false): disp.erase(id)
	if cur.is_empty() and not queue.is_empty(): cur = queue.pop_front(); cur_t = 0.0; cur_done = false; _begin(cur)
	if not cur.is_empty():
		cur_t += dt; _run(cur, cur_t)
		if cur_t >= float(cur.get("d", 0.0)): _end(cur); cur = {}; hurry = false
	if phase != "you" and (dragging or sel_card >= 0 or not asking.is_empty()): sel_card = -1; asking = {}; _drop()
	b_fight.disabled = phase != "you"; b_undo.disabled = phase != "you" or not _played(); b_fight.visible = phase == "you" and not help and asking.is_empty(); b_undo.visible = b_fight.visible; b_help.visible = asking.is_empty()
	for k in 2: var bt: Button = [b_card, b_spirit][k]; bt.visible = b_fight.visible and bool(s.pick[0]); bt.disabled = Ring.why_not(s, 0, ["card", "spirit"][k]) != ""; bt.tooltip_text = Ring.why_not(s, 0, ["card", "spirit"][k]) if bt.disabled else PICK_TIP[k]
	table.queue_redraw(); fx_canvas.queue_redraw(); upper.queue_redraw(); over_all.queue_redraw(); fx_rect.position = shake_off.round()

const PICK_TIP := ["Draw 1 more card from your deck.", "Gain 1 spirit now. You gain 1 less next round."]
func _played() -> bool: return not snap.is_empty() and (s.pick[0] != snap.pick[0] or s.hand[0].size() != snap.hand[0].size() or int(s.spirit[0]) != int(snap.spirit[0]))

func _begin(e: Dictionary) -> void:
	if String(e.t) != "show" and not reveal.is_empty() and not String(e.t) in ["summon", "cast"]: reveal = {}
	var words := _words(e)
	if words != "": tell = words; beat = _beat_of(e); beat_t = 0.0
	match String(e.t):
		"show":                                                          # 1.7.0: the rival's card is held up to be read before it does anything
			var spell_s: bool = Ring.is_spell(e.card); var trap_s: bool = spell_s and String(Ring.SPELLS[e.card.spell].kind) == "trap"
			e.d = 1.7 if trap_s else (2.5 if spell_s else 1.9); reveal = {"card": e.card, "t": 0.0, "trap": trap_s, "at": e.at, "summon": e.summon}; Sfx.play("card", 0.6)
		"msg":
			e.d = float(e.d)
			if e.get("small", false): _note(String(e.text))
			else: banner = e.text; banner_t = float(e.d); banner_d = float(e.d)
			if String(e.get("took", "")) != "": _took_fx(1, String(e.took))
		"your_turn":
			e.d = 0.0; tell = ""; beat = {}; _sync(); snap = Ring.clone(s); played_snap = played.size(); phase = "you"; _forecast(); show_hp = [int(s.hp[0]), int(s.hp[1])]
			banner = "Your turn"; banner_t = 1.2; banner_d = 1.2
			if not (cfg.has("style") and say == String(cfg.style) and say_t > 0.0):      # a master's word on how they play is left to be read first
				_note("You play first this round." if int(s.first) == 0 else "%s has played." % cfg.get("name", "Your opponent"))
			if Ring.MAX_ROUNDS - int(s.round) in [5, 2, 0]: say = ends_words(s); say_t = 8.0      # 2.1.4: a match has an end, and says so before it comes ("i was in a losing position and this randomly happened")
		"summon":
			reveal = {}; e.d = 1.35; var post: Dictionary = e.get("post", s)
			_summon_fx(int(e.side), int(e.lane), e.get("pre", post), post)
			var su = (post.units[int(e.side)] as Array)[int(e.lane)]
			if su != null: _log_play(int(e.side), su.card)
			for nt in e.get("notes", []): _note(("Your " if int(nt.side) == 0 else "Their ") + String(nt.text))
		"cast":
			var post2: Dictionary = e.get("post", s); var trap: bool = String(Ring.SPELLS[e.card.spell].kind) == "trap"
			reveal = {}; e.d = 2.0; _play_fx(int(e.side), e.card, e.at, e.get("pre", post2), post2); _log_play(int(e.side), e.card)
			_note("%s sets a trap." % cfg.get("name", "Your opponent") if trap else "%s plays %s." % [cfg.get("name", "Your opponent"), String(Ring.SPELLS[e.card.spell].name)])
			for nt in e.get("notes", []): _note(("Your " if int(nt.side) == 0 else "Their ") + String(nt.text))
		"clash":
			e.d = 0.0
			for id in disp: disp[id].fresh = false
			if bool(s.pick[0]) and Ring.why_not(s, 0, "card") == "": _took_fx(0, "card")      # nothing chosen: it is the card
			var n0: int = (s.notes as Array).size(); var evs := Ring.resolve(s); fc = {}; var said := []
			for k in range((s.notes as Array).size() - 1, n0 - 1, -1):          # 0.88.0: a trap or a Lifeline is told at the strike it belongs to
				var nt2: Dictionary = s.notes[k]
				if int(nt2.get("at", -1)) >= 0: said.push_front(nt2); (s.notes as Array).remove_at(k)
			for i in evs.size():
				for nt3 in said:
					if int(nt3.at) == i: queue.append({"t": "note", "side": nt3.side, "text": nt3.text})
				queue.append(evs[i])
			for nt4 in said:
				if int(nt4.at) >= evs.size(): queue.append({"t": "note", "side": nt4.side, "text": nt4.text})
			queue.append({"t": "round_end"})
		"note":
			e.d = 1.3; _note(("Your " if int(e.side) == 0 else "Their ") + String(e.text)); Sfx.play("crit", 0.5, 0.2)
		"act": e.d = 0.35
		"hit", "splash":
			e.m = 0.42; e.d = 0.95 if e.t == "hit" else 0.6; _shot(e)
			if e.get("guard", false): _pop(0.1, _unit_mid(int(e.side), int(e.lane)) + Vector2(0, -36), "Guard", Color("c8e0ff"))      # 0.91.0: it took a blow meant for the player
		"face":
			e.m = 0.5; e.d = 1.15; _shot(e)
			if e.get("trample", false):                                  # 0.91.0: Trample: what was left of the blow runs on to the player
				var f0: Array = e.get("from", [])
				if f0.size() == 2: _fx("trample", 0.0, 0.55, _unit_mid(int(e.side), int(f0[1])), _hero_at(int(e.side)), Color("8a6a48")); _pop(0.0, _unit_mid(int(e.side), int(f0[1])) + Vector2(0, -6), "Trample", Color("ffd08a"), true)
				_shake(0.15, 2.5); Sfx.play("thud", 0.6)
		"trig":                                                           # 0.91.0: a creature's own ability goes off
			e.d = 1.1; var tp := _unit_mid(int(e.side), int(e.lane))
			_fx("glow", 0.0, 0.45, tp, tp, Color("ffe08a"), {"r": 24.0}); _pop(0.0, tp + Vector2(0, -30), String(e.text), Color("ffe08a")); Sfx.play("bell", 0.3)
			if disp.has(int(e.id)):
				var dt: Dictionary = disp[int(e.id)]
				if e.has("left"): dt.hp = int(e.left); dt.max = maxi(int(dt.max), int(e.left))
				for q in ["atk", "shield", "stun", "poison"]: if e.has(q): dt[q] = e[q]      # 1.27.0: what has become of it shows at once
			if e.has("php"): show_hp[int(e.php[0])] = int(e.php[1])
		"heal_p":                                                         # Lifelink
			e.d = 0.85; var hh := _hero_at(int(e.side)); show_hp[int(e.side)] = int(e.left)
			if disp.has(int(e.id)): _fx("stream", 0.0, 0.5, _unit_mid(int(disp[int(e.id)].side), int(disp[int(e.id)].lane)), hh, Color("7ae0a0"), {"n": 8})
			_pop(0.15, hh + Vector2(0, -26), "+%d" % int(e.n), Color("a8f0a8")); Sfx.play("heal", 0.35)
		"zap":                                                            # Thunderstorm, or a creature's own end-of-round bolt
			e.d = 0.85; var zp := _unit_mid(int(e.side), int(e.lane)); var f1: Array = e.get("from", [])
			_fx("bolt", 0.0, 0.3, (_unit_mid(int(f1[0]), int(f1[1])) if f1.size() == 2 else zp + Vector2(6, -70)), zp, Color("cfe8ff"), {"w": 1.0}); Sfx.play("crit", 0.35)
			if disp.has(int(e.id)): disp[int(e.id)].hp = int(e.left); disp[int(e.id)].flash = 1.0; _pop(0.0, zp + Vector2(0, -22), "-%d" % int(e.dmg), Color("cfe8ff"))
		"spell":
			e.m = 0.45; e.d = 1.1; fx_tag = "pitfall"; _fx("jaws", 0.0, 0.5, _unit_mid(int(e.side), int(e.lane)), Vector2.ZERO, Color("c8c0b8"), {"r": 22.0}); _snd(0.2, "clack", 0.8); fx_tag = ""
		"block":
			e.d = 0.9; _fx("shatter", 0.0, 0.45, _unit_mid(int(e.side), int(e.lane)), Vector2.ZERO, Color("bfe6ff"), {"r": 24.0}); Sfx.play("block", 0.6)
			_pop(0.0, _unit_mid(int(e.side), int(e.lane)) + Vector2(0, -22), "Blocked", Color("bfe6ff"))
			if disp.has(int(e.id)): disp[int(e.id)].shield = false
		"poison":
			e.d = 0.8
			if disp.has(int(e.id)): _fx("drip", 0.0, 0.5, _unit_mid(int(e.side), int(e.lane)), Vector2.ZERO, Color("a060e0"), {"r": 10.0})
		"stunned":
			e.d = 1.0; var sp9 := unit_pos(int(e.side), int(e.lane)) + Vector2(0, -44); _fx("motes", 0.0, 0.5, sp9, sp9 + Vector2(0, -8), Color("fff6a0"), {"r": 14.0, "n": 8})      # 0.90.0: the stars burst as the blow is missed; no word
			if disp.has(int(e.id)): disp[int(e.id)].stun = false
		"rest":                                                          # 1.27.0: asleep, or getting its breath back
			e.d = 0.8; var sp8 := unit_pos(int(e.side), int(e.lane)) + Vector2(0, -44); _pop(0.0, sp8, "Z z z", Color("c8d4f0"))
			if disp.has(int(e.id)): disp[int(e.id)].rest = false
		"join":                                                          # one that another has made, or has let out, takes its place
			e.d = 0.8; var ju: Dictionary = e.u; var jp := slot_rect(int(e.side), int(e.lane)).get_center(); _fx("ring", 0.0, 0.5, jp, jp, Color("ffe8b0"), {"r": 34.0}); _fx("motes", 0.0, 0.5, jp, jp, Color("ffe8b0"), {"r": 24.0, "n": 8}); Sfx.play("summon", 0.5)
			disp[int(e.id)] = {"id": int(e.id), "card": ju.card, "st": ju.st, "ox": 0.0, "oy": 0.0, "flash": 0.0, "tint": Color.WHITE, "alpha": 1.0, "born": 0.0, "frame": 0, "grow": 1.0, "hp": int(ju.hp), "max": int(ju.max), "stun": bool(ju.stun), "poison": int(ju.poison), "fresh": true, "atk": int(ju.st.atk) + int(ju.buff),
				"shield": bool(ju.shield), "chill": int(ju.chill), "twice": false, "haste": false, "late": false, "gear": String(ju.gear), "side": int(e.side), "lane": int(e.lane), "rally": 0, "kws": (ju.kw as Array).duplicate(), "mute": bool(ju.mute), "regen": bool(ju.regen), "rest": bool(ju.rest), "held": "", "fx": Ring._tr(ju)}
		"leave":                                                         # it goes back to its owner's hand
			e.d = 0.8; Sfx.play("card", 0.5)
			if disp.has(int(e.id)): _fx("fly", 0.0, 0.55, unit_pos(int(e.side), int(e.lane)), _hand_at(int(e.side)), Color.WHITE, {"card": disp[int(e.id)].card, "side": int(e.side)}); disp.erase(int(e.id))
		"fall":
			e.m = 0.45; e.d = 0.9; Sfx.play("c_die", 0.5)
			if disp.has(int(e.id)):
				var fc0 := slot_rect(int(e.side), int(e.lane)).get_center()
				_fx("smoke", 0.1, 0.6, fc0, Vector2.ZERO, Color("d8d0c0"), {"r": 22.0}); _fx("shards", 0.05, 0.5, fc0, Vector2.ZERO, Color("e8e0d0"), {"r": 26.0})
		"round_end": e.d = 0.5
	if String(e.t) in ["trig", "zap", "poison"] and not queue.is_empty() and String(queue[0].t) == String(e.t) and String(queue[0].get("text", "")) == String(e.get("text", "")) and str(queue[0].get("from", "")) == str(e.get("from", "")): e.d = 0.1      # 1.27.0: the same thing done to several of them is shown all at once

func _who(id: int, cap := true) -> String:
	## A creature in play by name, with whose it is when it is yours.
	if not disp.has(id): return "It" if cap else "it"
	var d: Dictionary = disp[id]; var nm := _card_name(d.card); return nm if int(d.side) == 1 else (("Your " if cap else "your ") + nm.trim_prefix("The "))

func _words(e: Dictionary) -> String:
	## 1.7.0: one beat of the match in plain words, for the slip beside the mat (and the strap, while the rival's card is held up).
	var id := int(e.get("id", -1))
	match String(e.t):
		"show":
			var nm := _card_name(e.card); var me := _short_name()
			if reveal_trap(e.card): return "%s sets a trap face down." % me
			if e.get("summon", false): return "%s plays %s." % [me, nm]
			var at: Array = e.at; var u = _unit_at(int(at[0]), int(at[1])) if at.size() == 2 and int(at[0]) >= 0 else null
			return "%s plays %s." % [me, nm] if u == null else "%s plays %s on %s." % [me, nm, _who(int(u.id), false)]
		"act": return "%s attacks." % _who(id)
		"hit", "splash":
			var a = _attacker(e); var by := _who(int(a.id)) if a != null else "The attack"
			return "%s %s %s for %d." % [by, "hits" if e.t == "hit" else "also hits", _who(id, false), int(e.get("dmg", 0))]
		"face":
			var a2 = _attacker(e); return "%s hits %s for %d." % [_who(int(a2.id)) if a2 != null else "The attack", "you" if int(e.side) == 0 else _short_name(), int(e.dmg)]
		"trig": return "%s: %s." % [_who(id), String(e.text)]
		"heal_p": return "%s %d health." % ["You gain" if int(e.side) == 0 else "%s gains" % _short_name(), int(e.n)]
		"zap": return "%s is hit for %d." % [_who(id), int(e.dmg)]
		"spell": return "%s triggers a trap." % _who(id, false)
		"block": return "%s blocks the attack." % _who(id)
		"poison": return "%s takes poison damage." % _who(id, false)
		"stunned": return "%s is stunned and can't attack." % _who(id)
		"rest": return "%s is resting." % _who(id)
		"join": return "%s joins the fight." % (("Your " + _card_name(e.u.card).trim_prefix("The ")) if int(e.side) == 0 else _card_name(e.u.card))
		"leave": return "%s goes back to hand." % _who(id)
		"fall": return "%s dies." % _who(id)
		"note": return ("Your " if int(e.side) == 0 else "Their ") + String(e.text)
	return ""
func _beat_of(e: Dictionary) -> Dictionary:
	## 1.10.1: the same beat as a picture: {a: who acts, b: whom it reaches, n: how much, k: "hit", "heal" or "" , mine: whose doing it is}. Each of
	## a and b is {card} for a creature or {hero: side} for a player.
	var one := func(id: int) -> Dictionary: return {"card": disp[id].card, "side": int(disp[id].side)} if disp.has(id) else {}
	var a = _attacker(e); var out := {"a": {"card": a.card, "side": int(a.side)} if a != null else {}, "b": {}, "n": 0, "k": "", "round": int(s.round)}
	match String(e.t):
		"show": out.a = {"hero": 1}; out.b = {"card": e.card, "side": 1, "down": reveal_trap(e.card)}
		"act": out.a = one.call(int(e.id))
		"hit", "splash", "zap", "poison": out.b = one.call(int(e.id)); out.n = int(e.get("dmg", 0)); out.k = "hit"
		"face": out.b = {"hero": int(e.side)}; out.n = int(e.dmg); out.k = "hit"
		"heal_p": out.b = {"hero": int(e.side)}; out.n = int(e.n); out.k = "heal"
		"trig", "stunned", "rest", "block", "fall", "leave", "spell": out.a = one.call(int(e.get("id", -1)))
		"join": out.a = {"card": e.u.card, "side": int(e.side)}
	var who: Dictionary = out.a if not (out.a as Dictionary).is_empty() else out.b
	out["mine"] = int(who.get("side", who.get("hero", -1))) if not who.is_empty() else -1
	return out
func beat_rect() -> Rect2: return Rect2(SIDE_X - 2.0, MID_Y - 34.0, 134, 112)
func skip_rect() -> Rect2: var r := beat_rect(); return Rect2(r.end.x - 47.0, r.end.y - 17.0, 42, 13)
func _draw_beat() -> void:
	## 1.10.1: the panel that follows the fight: a strip in the color of whose doing it is, the two sides of the blow as pictures with the damage
	## between them, what happened in words, and a small Skip button.
	var c := table; var r := beat_rect(); var mine := int(beat.get("mine", -1)); var col: Color = [Color("2f5f96"), Color("8a2f34"), Color("5a4a63")][mine if mine >= 0 else 2]
	c.draw_rect(Rect2(r.position + Vector2(2, 3), r.size), Color(0, 0, 0, 0.35))
	c.draw_rect(Rect2(r.position + Vector2(1, 0), r.size - Vector2(2, 0)), INK); c.draw_rect(Rect2(r.position + Vector2(0, 1), r.size - Vector2(0, 2)), INK)      # a dark plate, its corners off, a thread of brass inside it
	c.draw_rect(r.grow(-1), Color("2a2233")); c.draw_rect(r.grow(-2), Color("8a6a34"), false, 1.0)
	var top := Rect2(r.position + Vector2(3, 3), Vector2(r.size.x - 6, 14)); c.draw_rect(top, col); c.draw_rect(Rect2(top.position, Vector2(top.size.x, 1)), col.lightened(0.3)); c.draw_rect(Rect2(top.position.x, top.end.y - 1, top.size.x, 1), col.darkened(0.35))
	var head := "Round %d" % int(s.round) if mine < 0 else ("Your side" if mine == 0 else "Opponent's side")
	_str(Vector2(top.position.x, top.end.y - 3), head, UIKit.CREAM, top, HORIZONTAL_ALIGNMENT_CENTER, F15, 14)
	var y := top.end.y + 4.0; var A: Dictionary = beat.get("a", {}); var B: Dictionary = beat.get("b", {}); var mid := r.get_center().x
	if not A.is_empty() and not B.is_empty(): _beat_pic(Rect2(r.position.x + 9, y, 36, 36), A); _beat_pic(Rect2(r.end.x - 45, y, 36, 36), B)
	elif not A.is_empty() or not B.is_empty(): _beat_pic(Rect2(mid - 18, y, 36, 36), A if not A.is_empty() else B)
	var pair := not A.is_empty() and not B.is_empty(); var k := String(beat.get("k", ""))
	if pair:                                                             # an arrow from one to the other, the number over it
		var g := clampf(beat_t * 5.0, 0.0, 1.0); var ax := mid - 13.0; var bx := ax + 26.0 * g; var ay := y + 27.0; var acol := Color("ff9a7a") if k == "hit" else Color("f0c187")
		c.draw_rect(Rect2(ax, ay - 1, maxf(0.0, bx - ax - 4.0), 3), INK); c.draw_rect(Rect2(ax, ay, maxf(0.0, bx - ax - 4.0), 1), acol)
		for i in 5: c.draw_rect(Rect2(bx - 1 - i, ay - i, 1, i * 2 + 1), acol)
	if int(beat.get("n", 0)) > 0:
		var up := 1.0 - clampf(beat_t * 6.0, 0.0, 1.0); var nx := Rect2(mid - 20, 0, 40, 0) if pair else Rect2(mid + 18, 0, 36, 0)
		_str(Vector2(nx.position.x, y + 18.0 - up * 5.0), ("-%d" if k == "hit" else "+%d") % int(beat.n), Color("ff8a7a") if k == "hit" else Color("9ae07a"), nx, HORIZONTAL_ALIGNMENT_CENTER, F20, 20, 5)
	var words := tell if tell != "" else "Round %d begins." % int(s.round); var ls := wrap_text(words, r.size.x - 14.0, F10, 16); var ty := y + 48.0 if not (A.is_empty() and B.is_empty()) else y + 34.0
	for i in mini(3, ls.size()): _str(Vector2(r.position.x + 7, ty + i * 11.0), String(ls[i]), UIKit.CREAM, Rect2(r.position.x + 7, 0, r.size.x - 14, 0), HORIZONTAL_ALIGNMENT_CENTER, F10, 16)
	var sk := skip_rect(); c.draw_rect(sk, INK); c.draw_rect(sk.grow(-1), Color("b8862b") if skip_on or hurry else Color("4a3c56")); c.draw_rect(Rect2(sk.position + Vector2(1, 1), Vector2(sk.size.x - 2, 1)), Color("e6b832") if skip_on or hurry else Color("6a5a7a"))
	_str(Vector2(sk.position.x + 4, sk.end.y - 3), "Skip", UIKit.CREAM, Rect2(sk.position.x + 4, 0, 24, 0), HORIZONTAL_ALIGNMENT_LEFT, F10, 13)
	for i in 2:
		for q in 4: c.draw_rect(Rect2(sk.end.x - 12 + i * 5 + q, sk.position.y + 3 + q, 1, 7 - q * 2), UIKit.CREAM)
func _beat_pic(r: Rect2, one: Dictionary) -> void:
	## One side of a blow: the creature's or card's own picture in a small frame, or the player.
	var c := table; var side := int(one.get("side", one.get("hero", 0))); var rim: Color = Color("5a90d0") if side == 0 else Color("d05a52"); c.draw_rect(r.grow(1), INK); c.draw_rect(r, rim); var inn := r.grow(-2)
	c.draw_rect(inn, Color("171320"))
	if one.has("hero"): c.draw_texture_rect_region(_their_face() if side == 1 else _my_face(), inn, Rect2(10, 8, 44, 44)); return      # 1.25.0: as they are up close, everybody. 1.27.0: you too
	if bool(one.get("down", false)): _draw_back(inn); return
	var card: Dictionary = one.card
	if Ring.is_spell(card): SpellFace.picture_crop(c, String(card.spell), inn)
	else: CardPic.draw_crop(c, String(card.sp), clampi(int(card.v), 0, 4), inn)
func _my_face() -> Texture2D: return HeroBust.portrait(G.state.player.get("look", {}))
func _their_face() -> Texture2D:
	## Whoever you play, up close, in the clothes they wear.
	var who := String(cfg.get("face", cfg.get("actor", "actors/trader"))).get_file(); return Looks.dyed("portraits/" + who, float(cfg.get("hue", -1.0)))
func reveal_trap(card: Dictionary) -> bool: return Ring.is_spell(card) and String(Ring.SPELLS[card.spell].kind) == "trap"

func _shot(e: Dictionary) -> void:
	## A creature's own strike: a ranged one sends its shot across; every blow lands with a spark in the striker's color.
	var a = _attacker(e)
	if a == null: return
	var from := _unit_mid(int(a.side), int(a.lane)); var to := _hero_at(int(e.side)) if e.t == "face" else _unit_mid(int(e.side), int(e.lane))
	var col: Color = Creature.ELEM_COL.get(String(a.st.el), Color.WHITE)
	var land := float(e.m) * 0.3
	if String(a.st.pat) in ["spit", "volley"]: _fx("orb", 0.0, land, from, to, col, {"arc": 14.0 if String(a.st.pat) == "spit" else 26.0, "sz": 2.5})
	_fx("spark", land, 0.25, to, Vector2.ZERO, col, {"r": 10.0 if e.t != "splash" else 6.0})
	if e.t != "splash": _fx("ring", land, 0.3, to, to, col.lightened(0.3), {"r": 20.0}); _fx("slash", land - 0.03, 0.28, to, Vector2(1, -0.6) if int(a.side) == 0 else Vector2(-1, 0.6), Color.WHITE)

func _attacker(e: Dictionary):
	var f: Array = e.get("from", [])
	return _unit_at(int(f[0]), int(f[1])) if f.size() == 2 else null

func _run(e: Dictionary, t: float) -> void:
	match String(e.t):
		"act":
			if disp.has(int(e.id)): var d: Dictionary = disp[int(e.id)]; d.frame = 6; d.oy = 6.0 * (1.0 if int(d.side) == 0 else -1.0) * min(1.0, t / 0.12)      # it draws back
		"hit", "splash", "face", "spell":
			var a = _attacker(e)
			if a != null and e.t != "splash" and not String(a.st.pat) in ["spit", "volley"]:
				var k := minf(1.0, t / float(e.m)); var from0 := slot_rect(int(a.side), int(a.lane)).get_center()
				var to0: Vector2 = (_hero_at(int(e.side)) + Vector2(20, 0)) if e.t == "face" else slot_rect(int(e.side), int(e.lane)).get_center()
				var vec := to0 - from0; var reach := clampf(vec.length() - (64.0 if e.t != "face" else 30.0), 14.0, 120.0)
				var o := vec.normalized() * reach * (smoothstep(0.0, 0.3, k) - smoothstep(0.45, 1.0, k)); a.frame = 7 if k < 0.6 else 0; a.ox = o.x; a.oy = o.y
			elif a != null and e.t != "splash": a.frame = 7 if t / float(e.m) < 0.5 else 0
			if t >= float(e.m) * (0.3 if e.t != "spell" else 0.45) and not cur_done:
				cur_done = true
				if e.t == "face":
					show_hp[int(e.side)] = int(e.left); hurt_t[int(e.side)] = 0.35; Sfx.play("hurt", 0.7); Sfx.play("thud", 0.5); shake = maxf(shake, 1.5)
					_pop(0.0, _hero_at(int(e.side)) + Vector2(0, -26), "-%d" % int(e.dmg), Color("ff6a5a"), true)
				elif disp.has(int(e.id)):
					var d2: Dictionary = disp[int(e.id)]; d2.hp = int(e.left); d2.flash = 1.0; d2.frame = 8; Sfx.play("hit", 0.6, 0.1); shake = maxf(shake, minf(3.0, 0.5 * int(e.dmg)))
					_pop(0.0, _unit_mid(int(d2.side), int(d2.lane)) + Vector2(0, -8), "-%d" % int(e.dmg), Color.WHITE, int(e.dmg) >= 4)
					var a2 = _attacker(e)
					if a2 != null and e.t == "hit": d2.stun = bool(e.stun); d2.poison = int(e.poison); d2.chill = int(e.chill)
		"poison":
			if not cur_done and disp.has(int(e.id)):
				cur_done = true; var d3: Dictionary = disp[int(e.id)]; d3.hp = int(e.left); d3.flash = 1.0
				_pop(0.0, _unit_mid(int(d3.side), int(d3.lane)) + Vector2(0, -22), "-%d poison" % int(e.dmg), Color("c08aff")); Sfx.play("hit", 0.3)
		"fall":
			if disp.has(int(e.id)): disp[int(e.id)].alpha = maxf(0.0, 1.0 - t / float(e.m)); disp[int(e.id)].frame = 8

func _end(e: Dictionary) -> void:
	match String(e.t):
		"hit", "face", "act", "spell":
			var a = _attacker(e) if e.t != "act" else disp.get(int(e.id))
			if a != null and e.t != "act": a.ox = 0.0; a.oy = 0.0; a.frame = 0
			if e.t in ["hit", "spell"] and disp.has(int(e.id)): disp[int(e.id)].frame = 0
		"fall":
			if disp.has(int(e.id)): disp.erase(int(e.id))
		"round_end":
			for id in disp: disp[id].ox = 0.0; disp[id].oy = 0.0; disp[id].frame = 0
			show_hp = [int(s.hp[0]), int(s.hp[1])]
			if Ring.finished(s): _finish()
			else: Ring.begin_round(s); _sync(); _open_round()

# ------------------------------------------------------------------ text
func _str(pos: Vector2, text: String, col: Color, box := Rect2(), align := HORIZONTAL_ALIGNMENT_LEFT, font := F10, size := 16, outline := 0, min_size := 10) -> float:
	## 0.88.0: every word on the table is drawn here: measured, made smaller before it would leave its box (and never off the table), and
	## noted for the tests. `box` gives the width it may take (its x and width; a box of no width means the rest of the table). Returns the width drawn.
	if text == "": return 0.0
	var f: Font = DB.fonts[font]; var lo: float = box.position.x if box.size.x > 0.0 else pos.x; var hi: float = box.end.x if box.size.x > 0.0 else TW - 2.0
	if not log_off: lo = maxf(2.0, lo); hi = minf(TW - 2.0, hi)          # (a card being dragged is drawn in its own frame: only its box holds it)
	var tw := f.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x
	while tw > hi - lo and size > min_size: size -= 1; tw = f.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x
	var x := pos.x
	if box.size.x > 0.0 and align == HORIZONTAL_ALIGNMENT_CENTER: x = box.position.x + (box.size.x - tw) / 2.0
	elif box.size.x > 0.0 and align == HORIZONTAL_ALIGNMENT_RIGHT: x = box.end.x - tw
	x = roundf(clampf(x, lo, maxf(lo, hi - tw)))
	if tw > hi - lo + 0.5 and not log_off: spill.append(text)
	if log_text and not log_off: drawn.append({"text": text, "rect": Rect2(x, pos.y - f.get_ascent(size), tw, f.get_height(size)), "lo": lo, "hi": hi})
	if outline > 0: table.draw_string_outline(f, Vector2(x, pos.y), text, HORIZONTAL_ALIGNMENT_LEFT, -1, size, outline, Color(INK, col.a))
	table.draw_string(f, Vector2(x, pos.y), text, HORIZONTAL_ALIGNMENT_LEFT, -1, size, col)
	return tw

func _txt(pos: Vector2, text: String, col: Color, align := HORIZONTAL_ALIGNMENT_LEFT, w := -1.0, font := F10, size := 16) -> void:
	## 0.87.0: text is measured and kept on the table: centered text wider than its box used to run off the left edge of the screen. (0.88.0: through _str.)
	_str(pos, text, col, Rect2(pos.x, pos.y, w, 0) if w > 0.0 else Rect2(4, pos.y, TW - 8, 0), align, font, size, 3)

static func wrap_text(text: String, width: float, font := F10, size := 16) -> Array:
	## The words broken into lines no wider than `width`, measured in the font they will be drawn in.
	var f: Font = DB.fonts[font]; var out := []
	for para in text.split("\n"):
		var cur_l := ""
		for wd in para.split(" "):
			var t := wd if cur_l == "" else cur_l + " " + wd
			if cur_l != "" and f.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x > width: out.append(cur_l); cur_l = wd
			else: cur_l = t
		out.append(cur_l)
	return out

func _pill(center: Vector2, text: String, col: Color, bg := Color(0.08, 0.06, 0.1, 0.9), size := 16, font := F10) -> Rect2:
	## A short word on a small dark plate, kept on the table.
	var f: Font = DB.fonts[font]; var tw := f.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x; var h := 13.0 if size <= 16 else 18.0
	var r := Rect2(roundf(clampf(center.x - tw / 2.0 - 4.0, 3.0, TW - 3.0 - tw - 8.0)), roundf(center.y - h / 2.0), tw + 8.0, h)
	table.draw_rect(r.grow(1), Color(INK, bg.a)); table.draw_rect(r, bg)
	_str(Vector2(r.position.x + 4, r.position.y + h - 3.0), text, col, Rect2(r.position.x + 3, 0, r.size.x - 6, 0), HORIZONTAL_ALIGNMENT_CENTER, font, size)
	return r

# ------------------------------------------------------------------ drawing: the arena
func _draw_arena() -> void:
	## 1.7.0: the table is one drawn picture (assets/ui/ring_table.png, art_src/art170_ring.py): planks, a sewn cloth mat, the strap between: the
	## rival's row along the top, yours along the bottom, a brass rail between. The candles burn, dust drifts in their light, the rail
	## glows on your side while it is your turn; a field lies over the mat while it lasts.
	var c := table
	c.draw_texture(DB.t("ui/ring_table"), Vector2.ZERO)
	for cp in [Vector2(528, 314), Vector2(620, 300)]:
		_pdisc(c, cp + Vector2(0, 2), 13.0 + sin(tick * 5.0 + cp.x), Color(1.0, 0.78, 0.35, 0.07)); _candle(cp, int(tick * 7.0 + cp.x) % 3)
	for i in 16:                                                          # dust in the candlelight, rising slowly
		var mx: float = BOARD.position.x + 6.0 + _rnd(7, i) * (BOARD.size.x - 12.0) + sin(tick * 0.6 + i) * 4.0
		var my: float = BOARD.end.y - 4.0 - fposmod(_rnd(11, i) * BOARD.size.y + tick * (3.0 + 4.0 * _rnd(3, i)), BOARD.size.y - 8.0)
		c.draw_rect(Rect2(roundf(mx), roundf(my), 1, 1), Color(1.0, 0.95, 0.8, 0.10 + 0.08 * sin(tick * 1.7 + i * 2.0)))
	if phase == "you":
		var ga := 0.35 + 0.25 * sin(tick * 3.0)
		c.draw_rect(Rect2(BOARD.position.x + 3, MID_Y + 6, BOARD.size.x - 6, 1), Color(MINE, ga)); c.draw_rect(Rect2(BOARD.position.x + 3, MID_Y + 7, BOARD.size.x - 6, 2), Color(MINE, ga * 0.3))
	var gl := fposmod(tick, 6.0)                                          # now and then a glint crosses the medallion
	if gl < 0.5: c.draw_line(Vector2(MID - 9 + gl * 36.0, MID_Y - 9), Vector2(MID - 13 + gl * 36.0, MID_Y + 9), Color(1, 1, 0.9, 0.5 * sin(PI * gl * 2.0)), 2.0)
	_draw_piles()
	match String(s.field):                                                # a field lies over the whole mat while it lasts
		"full_moon": c.draw_rect(BOARD, Color(0.2, 0.25, 0.65, 0.16)); c.draw_circle(Vector2(MID, MID_Y), 9.0, Color("f0f0ff")); c.draw_circle(Vector2(MID + 3, MID_Y - 2), 8.0, Color(0.2, 0.22, 0.45, 0.5))
		"drought":
			c.draw_rect(BOARD, Color(1.0, 0.55, 0.15, 0.10))
			for i in 4: c.draw_line(Vector2(BOARD.position.x, 50 + i * 60 + sin(tick * 2.0 + i) * 2.0), Vector2(BOARD.end.x, 50 + i * 60 + sin(tick * 2.0 + i + 1.5) * 2.0), Color(1, 0.9, 0.7, 0.10), 1.0)
		"thunderstorm":                                                  # 0.91.0
			c.draw_rect(BOARD, Color(0.1, 0.12, 0.25, 0.16))
			for i in 5: c.draw_circle(Vector2(BOARD.position.x + fposmod(i * 90.0 + tick * 6.0, BOARD.size.x), MID_Y + (i % 2) * 3.0), 12.0, Color(0.25, 0.27, 0.35, 0.4))
			if fmod(tick, 3.1) < 0.08: c.draw_rect(BOARD, Color(1, 1, 1, 0.08))
		"blood_moon": c.draw_rect(BOARD, Color(0.55, 0.08, 0.12, 0.14)); c.draw_circle(Vector2(MID, MID_Y), 9.0, Color("e04050")); c.draw_circle(Vector2(MID - 2, MID_Y - 2), 3.0, Color(1, 0.7, 0.7, 0.4))
		"fog":
			for i in 6: c.draw_circle(Vector2(BOARD.position.x + fposmod(i * 70.0 + tick * 9.0, BOARD.size.x), 70.0 + (i % 3) * 76.0), 40.0, Color(0.9, 0.9, 0.95, 0.08))
	for sd in 2:                                                          # 0.91.0: a Hallowed Lane: that player's place in it is lit
		for l in Ring.LANES:
			if int(s.mark[sd][l]) > 0:
				var mr := slot_rect(sd, l).grow(4); var mc := Color("ffe08a")
				c.draw_rect(mr, Color(mc, 0.12)); c.draw_rect(mr, Color(mc, 0.6), false, 1.0)

func _candle(at: Vector2, fr: int) -> void:
	## A candle's flame: three pixels wide at the wick, leaning a little as it burns, a pool of warm light on the felt round its dish.
	var c := table; var lean: int = [0, 1, -1][fr]
	_pdisc(c, at + Vector2(1, 12), 15.0, Color(1.0, 0.82, 0.45, 0.05)); _pdisc(c, at + Vector2(1, 12), 9.0, Color(1.0, 0.82, 0.45, 0.06))
	c.draw_rect(Rect2(at + Vector2(-1, -3), Vector2(3, 4)), Color("f6a63a")); c.draw_rect(Rect2(at + Vector2(0, -2), Vector2(1, 3)), Color("fff6d8"))
	c.draw_rect(Rect2(at + Vector2(lean, -5), Vector2(1, 2)), Color("f6a63a")); c.draw_rect(Rect2(at + Vector2(-1, 0), Vector2(3, 1)), Color("e26a26"))

static func card_back(c: CanvasItem, r: Rect2, a := 1.0) -> void:
	## The back of a card of the Ring: wine red, a cream line inside the edge, a gilt diamond in the middle.
	c.draw_rect(r, Color(P_INK, a)); c.draw_rect(r.grow(-1), Color(0.53, 0.11, 0.16, a)); c.draw_rect(r.grow(-2), Color(0.95, 0.91, 0.8, a), false, 1.0)
	var m := (r.position + r.size / 2.0).floor()
	for k in range(-2, 3): c.draw_rect(Rect2(m.x - (2 - absi(k)), m.y + k, (2 - absi(k)) * 2 + 1, 1), Color(0.9, 0.72, 0.2, a))

func _draw_piles() -> void:
	## Each player's deck, face down in its tray on the right: thinner as it is drawn, with how many are left.
	var c := table
	for sd in 2:
		var n: int = s.deck[sd].size(); var at := Vector2(605, ROW_Y[sd] + (7 if sd == 1 else 72))
		for k in clampi(ceili(n / 5.0), 0, 3): card_back(c, Rect2(at + Vector2(-k, -k), Vector2(18, 24)))
		_str(at + Vector2(-34, 17), str(n), PAPER if n > 0 else Color("d1c5ad"), Rect2(at.x - 42, 0, 28, 0), HORIZONTAL_ALIGNMENT_RIGHT, F15, 16, 5)

static func gem(c: CanvasItem, at: Vector2, col: Color, lit := true) -> void:
	## A crystal of spirit: a small cut stone, lit on its upper left.
	var p := at.round()
	for k in range(-4, 5): c.draw_rect(Rect2(p.x - (4 - absi(k)), p.y + k, (4 - absi(k)) * 2 + 1, 1), P_INK)
	for k in range(-3, 4): c.draw_rect(Rect2(p.x - (3 - absi(k)), p.y + k, (3 - absi(k)) * 2 + 1, 1), col)
	if lit: c.draw_rect(Rect2(p.x - 1, p.y - 2, 2, 1), col.lightened(0.55)); c.draw_rect(Rect2(p.x - 2, p.y - 1, 1, 1), col.lightened(0.55)); c.draw_rect(Rect2(p.x, p.y + 1, 2, 2), col.darkened(0.25))



const FLAME := [[[0, 3], [-1, 4], [-2, 5], [-3, 6], [-3, 6], [-4, 7], [-4, 7]], [[1, 2], [0, 4], [-2, 5], [-2, 5], [-3, 6], [-4, 7], [-4, 7]], [[-1, 1], [-1, 3], [-2, 4], [-3, 5], [-3, 6], [-3, 7], [-4, 7]]]
func _flame(at: Vector2, fr: int) -> void:
	## 0.92.0: a brazier's flame, three drawn frames in whole pixels (the fire ramp), with a soft warm glow round it.
	var c := table; var rows: Array = FLAME[fr]; var n := rows.size(); var by := roundf(at.y) - n
	_pdisc(c, at + Vector2(0, -4), 13.0, Color(1.0, 0.7, 0.35, 0.08)); _pdisc(c, at + Vector2(0, -4), 8.0, Color(1.0, 0.75, 0.4, 0.08))
	for i in n:
		var r0: Array = rows[i]; var x0 := roundf(at.x) + float(r0[0]); var w := float(r0[1]) - float(r0[0]) + 1.0
		c.draw_rect(Rect2(x0, by + i, w, 1), Color("e26a26") if i < 2 else Color("f6a63a"))
		if i >= 2 and w > 4.0: c.draw_rect(Rect2(x0 + 2, by + i, w - 4, 1), Color("ffdc78"))
		if i >= 4 and w > 6.0: c.draw_rect(Rect2(x0 + 3, by + i, w - 6, 1), Color("fff6d8"))

static func _shadow(c: CanvasItem, at: Vector2, rx: float, ry: float, a := 1.0) -> void:
	## 0.92.0: a contact shadow in whole pixels: the shadow colour at one alpha, with a half-alpha rim (ART_GUIDE section 5).
	var cx := roundf(at.x); var cy := roundf(at.y); var col := Color(0.102, 0.078, 0.141, 0.36 * a); var rim := Color(0.102, 0.078, 0.141, 0.18 * a)
	for dy in range(-int(ceil(ry)), int(ceil(ry)) + 1):
		var q := 1.0 - (dy * dy) / maxf(0.1, ry * ry); if q < 0.0: continue
		var hw := roundf(rx * sqrt(q)); var hi := roundf((rx - 1.5) * sqrt(maxf(0.0, 1.0 - (dy * dy) / maxf(0.1, (ry - 0.7) * (ry - 0.7)))))
		c.draw_rect(Rect2(cx - hw, cy + dy, hw * 2.0 + 1.0, 1), rim)
		if hi > 0.0 and absf(dy) < ry - 0.5: c.draw_rect(Rect2(cx - hi, cy + dy, hi * 2.0 + 1.0, 1), rim)
static var _pal_cols := PackedColorArray()
static var _snapped := {}
static func snap_col(col: Color) -> Color:
	## 0.92.0: an effect's colour moved to the nearest colour of the master palette (data/palette.json), keeping its alpha, so the table's
	## effects share the art's colours.
	if _pal_cols.is_empty():
		var pj = JSON.parse_string(FileAccess.get_file_as_string("res://data/palette.json"))
		for rn in pj.ramps:
			for hx in pj.ramps[rn]: _pal_cols.append(Color(String(hx)))
	var key := Color(col.r, col.g, col.b).to_rgba32()
	if not _snapped.has(key):
		var best := col; var bd := 99.0
		for pc in _pal_cols:
			var dd := (pc.r - col.r) * (pc.r - col.r) * 0.3 + (pc.g - col.g) * (pc.g - col.g) * 0.59 + (pc.b - col.b) * (pc.b - col.b) * 0.11
			if dd < bd: bd = dd; best = pc
		_snapped[key] = best
	var o: Color = _snapped[key]; return Color(o.r, o.g, o.b, col.a)
static func _pdisc(c: CanvasItem, at: Vector2, r: float, col: Color) -> void:
	## 0.92.0: a disc in whole pixels of the game (a circle drawn by the engine would be finer than the art round it).
	var cx := roundf(at.x); var cy := roundf(at.y); var ri := int(ceil(r)); var rr := r * r + r * 0.8
	for dy in range(-ri, ri + 1):
		if rr - dy * dy < 0.0: continue
		var hw := floorf(sqrt(rr - dy * dy)); c.draw_rect(Rect2(cx - hw, cy + dy, hw * 2.0 + 1.0, 1), col)
static func _pring(c: CanvasItem, at: Vector2, r: float, col: Color) -> void:
	## 0.92.0: a one-pixel ring in whole pixels of the game.
	var cx := roundf(at.x); var cy := roundf(at.y); var ro := r + 0.5; var rin := r - 0.5; var ri := int(ceil(ro))
	for dy in range(-ri, ri + 1):
		if ro * ro - dy * dy < 0.0: continue
		var ho := floorf(sqrt(ro * ro - dy * dy)); var hi := floorf(sqrt(rin * rin - dy * dy)) if rin * rin - dy * dy >= 0.0 else -1.0
		if hi < 0.0: c.draw_rect(Rect2(cx - ho, cy + dy, ho * 2.0 + 1.0, 1), col); continue
		c.draw_rect(Rect2(cx - ho, cy + dy, ho - hi, 1), col); c.draw_rect(Rect2(cx + hi + 1.0, cy + dy, ho - hi, 1), col)

func _draw_heroes() -> void:
	## Each player in a framed seat on the left, beside their own row: their health under them, and beside them what they have in play
	## for the rest of the match (utility cards by their mark; traps, the rival's face down).
	var c := table; icon_rects.clear()
	for side in 2:
		var tx: float = SEAT_X; var top: float = ROW_Y[side] + 2.0; var feet: float = top + 55.0
		var sh := Vector2(randf_range(-2, 2), randf_range(-2, 2)) if hurt_t[side] > 0.0 else Vector2.ZERO
		var tint := Color(3, 1.4, 1.4) if hurt_t[side] > 0.0 else Color.WHITE
		var bob := 1.0 if fmod(tick + side * 0.7, 2.4) < 1.2 else 0.0; var win := Rect2(tx - 26, top + 4, 52, 54); var fallen: bool = int(show_hp[side]) <= 0
		var dst := win; dst.position += sh; dst.position.y += bob; dst.size.y -= bob
		c.draw_texture_rect_region(_their_face() if side == 1 else _my_face(), Rect2(dst.position.round(), dst.size), Rect2(6, 5, 52, 54.0 - bob), Color(0.5, 0.45, 0.55) if fallen else tint)      # 1.7.0: head and shoulders, facing you, in a frame. 1.25.0: as they are up close; 1.27.0: you too
		var pr := Rect2(tx - 32, top + 67, 64, 30)
		c.draw_texture_rect(DB.icon("heart"), Rect2(tx - 28, pr.position.y + 4, 16, 16), false)
		_str(Vector2(tx - 9, pr.position.y + 19), str(show_hp[side]), Color("ff9a8a") if show_hp[side] <= 5 else Color.WHITE, Rect2(tx - 10, 0, 40, 0), HORIZONTAL_ALIGNMENT_LEFT, F20, 20, 6)
		var hb := Rect2(tx - 27, pr.position.y + 22, 54, 4); var ratio: float = clampf(show_hp[side] / float(maxi(Ring.HEALTH, int(s.hp[side]))), 0.0, 1.0)
		c.draw_rect(hb.grow(1), P_INK); c.draw_rect(hb, Color("3b0f1a")); c.draw_rect(Rect2(hb.position, Vector2(hb.size.x * ratio, 4)), Color("c32d3f")); c.draw_rect(Rect2(hb.position, Vector2(hb.size.x * ratio, 1)), Color("ff8a7a"))
		var lost := _hero_loss(side)                                     # what a fight would cost this player
		if lost > 0:
			var keep: float = clampf((show_hp[side] - lost) / float(maxi(Ring.HEALTH, int(s.hp[side]))), 0.0, 1.0)
			c.draw_rect(Rect2(hb.position.x + hb.size.x * keep, hb.position.y, hb.size.x * (ratio - keep), 4), Color(1, 0.85, 0.6, 0.5 + 0.4 * sin(tick * 7.0)))
			_pill(Vector2(tx, top + 8), "-%d" % lost, Color("ffb08a"))
		var marks := []
		for a in s.aura[side]: marks.append({"id": String(a), "kind": "aura"})
		for t in s.trap[side]: marks.append({"id": String(t), "kind": "trap"})
		if int(s.prep[side]) > 0: marks.append({"id": "summoning_circle", "kind": "prep"})      # 0.91.0
		var rows: int = maxi(5, ceili(marks.size() / 2.0)); var stepy: float = minf(18.0, 98.0 / rows)
		for i in marks.size():
			var r := Rect2(110 + (i % 2) * 18, roundf(top + (i / 2) * stepy), 16, 16); var m: Dictionary = marks[i]      # two columns beside the seat, each mark at its own 16 pixels
			var kc: Color = SpellFace.KIND_DARK["trap" if m.kind == "trap" else "utility"]
			c.draw_rect(r, kc)
			if m.kind == "trap" and side == 1: c.draw_rect(Rect2(r.position + Vector2(4, 3), Vector2(8, 10)), Color("b4643a")); c.draw_rect(Rect2(r.position + Vector2(5, 4), Vector2(6, 8)), Color("c58355"))      # face down
			else: c.draw_texture(DB.icon(String(Ring.SPELL_ICON[m.id])), r.position)
			icon_rects.append({"rect": r, "side": side, "id": m.id, "kind": m.kind})

func _hero_loss(side: int) -> int:
	if phase != "you": return 0
	var p := _preview()
	if p.has("fc"): return maxi(0, int(p.fc.get("t%d" % side, 0)) - int(p.diff.hp[side]))
	return int(fc.get("t%d" % side, 0))

func _fc_now() -> Dictionary:
	var p := _preview()
	return p.fc if p.has("fc") else fc

func _draw_targets() -> void:
	## While a card is held: where it can go glows; what it cannot be played on is dimmed.
	var hi := _held()
	if hi < 0: return
	var c := table; var card: Dictionary = s.hand[0][hi]; var pulse := 0.5 + 0.5 * sin(tick * 6.0); var dim := Color(0.05, 0.03, 0.08, 0.42)
	var afford: bool = Ring.cost_of(s, 0, card) <= int(s.spirit[0])
	if not Ring.is_spell(card):
		c.draw_rect(Rect2(BOARD.position.x + 3, BOARD.position.y + 3, BOARD.size.x - 6, MID_Y - 7 - BOARD.position.y - 3), Color(dim, 0.25))
		for l in Ring.LANES:
			var r := lane_rect(l); var ok := Ring.can_summon(s, 0, hi, l) == ""
			if ok:
				c.draw_rect(r, Color(1, 0.88, 0.4, 0.12 + 0.12 * pulse)); c.draw_rect(r.grow(1.0 if aim == [0, l] else 0.0), Color("ffe08a"), false, 2.0 if aim == [0, l] else 1.0)
			elif s.units[0][l] == null: c.draw_rect(r, dim)
		return
	var d: Dictionary = Ring.SPELLS[card.spell]; var ok_t: Array = Ring.targets(s, 0, card) if afford else []
	if String(d.on) == "":
		var glow: bool = not ok_t.is_empty()
		var fr := BOARD.grow(-4)
		c.draw_rect(fr, Color(0.75, 0.65, 1.0, 0.05 + 0.05 * pulse) if glow else dim); c.draw_rect(fr, Color("c8a8ff") if glow else Color("a05050"), false, 2.0 if aim == [-1, -1] and glow else 1.0)
		return
	for q in ok_t:                                                       # each card it can be aimed at is ringed in light; the rest are dimmed as they are drawn
		var on: bool = aim == [int(q[0]), int(q[1])]; var col := Color("fff0a0") if on else Color("e0c8ff")
		var tr := slot_rect(int(q[0]), int(q[1])).grow(3.0 + (2.0 if on else 1.0) * pulse)
		c.draw_rect(tr, Color(col, 0.30 if on else 0.16)); c.draw_rect(tr, Color(INK, 0.5), false, 4.0); c.draw_rect(tr, col, false, 2.0)

# ------------------------------------------------------------------ drawing: creatures
func _draw_unit(d: Dictionary, ghost := false) -> void:
	## 1.2.1: a creature in play is its card, lying in its place: the real card, as in the hand. Its attack and health now are written over
	## the card's own; what it carries hangs down its right edge; it lifts when it strikes, shakes when it is hit, and tips over and greys
	## when it falls.
	if float(d.get("born", 1.0)) < 0.0: return                           # still on its way from the hand
	var c := table; var side: int = d.side; var r := slot_rect(side, int(d.lane)); var kws: Array = d.get("kws", [])
	var off := Vector2(float(d.ox), float(d.get("oy", 0.0))); var moving: bool = off.length() > 1.0
	var lift: float = ((3.0 + 1.5 * sin(tick * 3.0 + float(d.id))) if kws.has("flying") else 0.0) + (3.0 if moving else 0.0)      # 0.91.0: a flier hovers over its shadow
	var k: float = ease(float(d.born), 0.4); var a: float = float(d.alpha) * (0.55 if ghost else 1.0)
	var g := float(d.get("grow", 1.0)); var gs := 1.0 + (0.14 if not d.get("shrink", false) else -0.12) * sin(PI * g) if g < 1.0 else 1.0
	var gone: float = clampf(1.0 - float(d.alpha), 0.0, 1.0) if not ghost else 0.0      # how far it has fallen
	var sc: float = gs * (1.0 + 0.22 * (1.0 - k)) * (1.0 - 0.12 * gone); var rot: float = gone * 0.3 * (1.0 if int(d.id) % 2 == 0 else -1.0)
	if float(d.flash) > 0.3 and not moving: off += Vector2(randf_range(-2, 2), randf_range(-2, 2)) * float(d.flash)       # struck: it shakes
	var mod := Color(1, 1, 1, a)
	if not ghost and _dimmed(d): mod = Color(0.45, 0.42, 0.5, a)       # a card is held that cannot be aimed at it
	if gone > 0.0: mod = Color(1.0 - 0.5 * gone, 1.0 - 0.55 * gone, 1.0 - 0.5 * gone, a)
	if float(d.flash) > 0.0: mod = Color(1.0 + 3.0 * float(d.flash), 1.0 + 3.0 * float(d.flash), 1.0 + 3.0 * float(d.flash), a)
	var p0 := (r.position + off + Vector2(0, -lift + 8.0 * gone)).round(); var ctr := p0 + r.size / 2.0; var half := Rect2(-r.size / 2.0, r.size)
	c.draw_rect(Rect2(r.position + off + Vector2(2, 3), r.size).grow(1.0 if lift > 0.0 else 0.0), Color(0, 0, 0, (0.22 if lift > 0.0 else 0.34) * a))      # its shadow on the mat
	c.draw_set_transform(ctr + shake_off.round(), rot, Vector2(sc, sc))
	c.draw_texture_rect(_face(d.card, HAND_CW), half, false, mod)
	if gone > 0.15:                                                       # it cracks as it goes
		var cr := Color(INK, minf(1.0, gone * 2.0) * a)
		c.draw_polyline(PackedVector2Array([Vector2(-31, -20), Vector2(-12, -8), Vector2(-4, -18), Vector2(10, 2), Vector2(31, -6)]), cr, 1.0)
		c.draw_polyline(PackedVector2Array([Vector2(-8, -51), Vector2(-2, -22), Vector2(-12, -8), Vector2(-6, 20), Vector2(-16, 51)]), cr, 1.0)
	if not ghost and hover_unit == int(d.id) and _held() < 0: c.draw_rect(half.grow(1), Color(1, 0.95, 0.7, 0.9), false, 1.0)
	c.draw_set_transform(shake_off.round())
	if k < 1.0: c.draw_rect(Rect2(p0, r.size).grow(2.0 + 10.0 * k), Color(1, 0.97, 0.88, (1.0 - k) * 0.8), false, 1.0)
	if d.get("shield", false) and not ghost:                             # a ward: a rim of pale light round the card
		var wr := Rect2(p0, r.size).grow(2.0 + sin(tick * 3.0)); c.draw_rect(wr, Color(0.66, 0.75, 1.0, 0.14)); c.draw_rect(wr, Color("d0deff"), false, 1.0); c.draw_rect(wr.grow(1), Color(0.66, 0.75, 1.0, 0.45), false, 1.0)
	if a < 0.5 and not ghost: return
	# its numbers now, over the card's own: attack on the left, health on the right
	var atk := int(d.get("atk", d.st.atk)); var hp := maxi(0, int(d.hp)); var mx := maxi(1, int(d.get("max", d.st.hp)))
	if atk != int(d.st.atk) or hp != int(d.st.hp) or mx != int(d.st.hp) or ghost:
		if atk != int(d.st.atk) or ghost: _badge(p0 + Vector2(7, 58), str(atk), Color("e8a030"), Color("ffe08a") if atk > int(d.st.atk) else (Color("8ac8ff") if atk < int(d.st.atk) else Color.WHITE), a)
		if hp != int(d.st.hp) or mx != int(d.st.hp) or ghost: _badge(p0 + Vector2(55, 58), str(hp), Color("c83048"), Color("ffb0b0") if hp < mx else (Color("b8ffb8") if mx > int(d.st.hp) else Color.WHITE), a)
	if ghost: return
	# what it carries: gear, poison, a second strike, haste, a chill; then its keywords
	var tags := []
	if String(d.get("gear", "")) != "": tags.append("gear")
	if int(d.get("poison", 0)) > 0: tags.append("poison")
	if d.get("twice", false): tags.append("twice")
	if d.get("haste", false): tags.append("haste")
	if d.get("late", false): tags.append("late")
	if d.get("rest", false): tags.append("rest")
	if int(d.get("chill", 0)) > 0: tags.append("chill")
	if d.get("mute", false): tags.append("mute")
	for kw in kws:                                                       # 0.91.0: its keywords, after what has been done to it
		if tags.size() < 5: tags.append("kw_" + String(kw))
	for i in tags.size():
		var tr := Rect2(p0 + Vector2(r.size.x + 3, 2 + i * 18), Vector2(16, 16)); c.draw_rect(tr.grow(1), Color("141019"))      # 1.2.1: a column down the card's right edge, each mark at its own 16 pixels
		match String(tags[i]):
			"gear": c.draw_rect(tr, SpellFace.KIND_DARK["gear"]); c.draw_texture(DB.icon(String(Ring.SPELL_ICON[d.gear])), tr.position)
			"poison": c.draw_rect(tr, Color("2c1252")); _pdisc(c, tr.position + Vector2(8, 10), 3.0, Color("b07cff")); c.draw_rect(Rect2(tr.position + Vector2(7, 4), Vector2(3, 3)), Color("b07cff")); c.draw_rect(Rect2(tr.position + Vector2(8, 3), Vector2(1, 1)), Color("b07cff")); c.draw_rect(Rect2(tr.position + Vector2(6, 9), Vector2(2, 2)), Color("dbb7fd"))
			"twice": c.draw_rect(tr, Color("6a1c1c")); _str(tr.position + Vector2(1, 12), "x2", Color("f6a63a"), Rect2(tr.position.x, 0, 16, 0), HORIZONTAL_ALIGNMENT_CENTER, F10, 13)
			"haste": c.draw_rect(tr, Color("685620")); c.draw_texture(DB.icon("boot"), tr.position)
			"late": c.draw_rect(tr, Color("1f3d66")); c.draw_texture(DB.icon("clock"), tr.position)
			"rest": c.draw_rect(tr, Color("3a3a5c")); _str(tr.position + Vector2(1, 12), "Zz", Color("d0deff"), Rect2(tr.position.x, 0, 16, 0), HORIZONTAL_ALIGNMENT_CENTER, F10, 13)
			"chill": c.draw_rect(tr, Color("133662")); c.draw_texture(DB.icon("el_frost"), tr.position)
			"mute":
				c.draw_rect(tr, Color("36323e"))
				for q in 10: c.draw_rect(Rect2(tr.position + Vector2(3 + q, 3 + q), Vector2(1, 1)), Color("c0c0c5")); c.draw_rect(Rect2(tr.position + Vector2(12 - q, 3 + q), Vector2(1, 1)), Color("c0c0c5"))
			_: c.draw_rect(tr, Color("2b2536")); c.draw_texture(DB.icon(String(Ring.KW_ICON.get(String(tags[i]).trim_prefix("kw_"), "star"))), tr.position)
	if d.get("stun", false):                                             # stunned: a glowing cord drawn across the card
		var gl := 0.75 + 0.25 * sin(tick * 5.0); var cp := p0 + Vector2(31, 36)
		for q in 48:
			var an := q * TAU / 48.0; var pt := (cp + Vector2(cos(an) * 34.0, sin(an) * 5.0)).round()
			c.draw_rect(Rect2(pt, Vector2(1, 1)), Color(1.0, 0.78, 0.52, gl)); c.draw_rect(Rect2(pt + Vector2(0, 1), Vector2(1, 1)), Color(1.0, 0.71, 0.4, gl * 0.8))
		c.draw_rect(Rect2(cp + Vector2(-2, 3), Vector2(5, 3)), Color("141019")); c.draw_rect(Rect2(cp + Vector2(-1, 4), Vector2(3, 1)), Color(1.0, 0.86, 0.66, gl))
	if phase == "you" and not d.has("leave_t"):                          # what a fight would do to it
		var f: Dictionary = _fc_now(); var dmg := int(f.get(int(d.id), 0))
		if dmg > 0:
			var falls: bool = f.has("f%d" % int(d.id)); var fp := p0 + Vector2(31, 34)
			if falls: _skull(fp + Vector2(-9, 0)); _pill(fp + Vector2(5, 0), "-%d" % dmg, Color("ff7a6a"))
			else: _pill(fp, "-%d" % dmg, Color("ffd0a0"))

func _dimmed(d: Dictionary) -> bool:
	var hi := _held()
	if hi < 0 or not Ring.is_spell(s.hand[0][hi]) or String(Ring.SPELLS[s.hand[0][hi].spell].on) == "": return false
	if Ring.cost_of(s, 0, s.hand[0][hi]) > int(s.spirit[0]): return true
	for q in Ring.targets(s, 0, s.hand[0][hi]):
		if int(q[0]) == int(d.side) and int(q[1]) == int(d.lane): return false
	return true

func _badge(at: Vector2, text: String, ring: Color, col: Color, a := 1.0) -> void:
	var c := table; _pdisc(c, at, 8.0, Color(INK, a)); _pdisc(c, at, 7.0, Color(ring, a)); _pdisc(c, at, 5.5, Color(ring.darkened(0.45), a)); c.draw_rect(Rect2(at.round() + Vector2(-4, -6), Vector2(4, 1)), Color(ring.lightened(0.35), a))
	_str(at + Vector2(-8, 5), text, Color(col, a), Rect2(at.x - 8, 0, 16, 0), HORIZONTAL_ALIGNMENT_CENTER, F15, 16, 0, 12)

func _skull(at: Vector2) -> void:
	var c := table; c.draw_circle(at + Vector2(0, -1), 4.5, INK); c.draw_rect(Rect2(at + Vector2(-3, 1), Vector2(6, 4)), INK)
	c.draw_circle(at + Vector2(0, -1), 3.5, Color("f0e8d8")); c.draw_rect(Rect2(at + Vector2(-2, 1), Vector2(4, 3)), Color("f0e8d8"))
	c.draw_rect(Rect2(at + Vector2(-2, -2), Vector2(2, 2)), INK); c.draw_rect(Rect2(at + Vector2(1, -2), Vector2(2, 2)), INK)

func _draw_order() -> void:
	## Who strikes when: a number beside each creature; while Fight is under the pointer (or a creature is), arrows show whom each one hits.
	if phase != "you": return
	var c := table; var p := _preview(); var st: Dictionary = p.post if p.has("post") else s; var n := 1
	var show_all: bool = fight_hover
	for o in Ring.order(st):
		var side: int = o[0]; var lane: int = o[1]; var sr0 := slot_rect(side, lane); var up := Vector2(sr0.get_center().x, sr0.position.y - 2.0 if side == 0 else sr0.end.y + 2.0)      # on the edge that faces the other player
		_pdisc(c, up, 6.0, INK); _pdisc(c, up, 5.0, (MINE if side == 0 else THEIRS).darkened(0.45))
		_str(up + Vector2(-6, 4), str(n), Color.WHITE, Rect2(up.x - 6, 0, 12, 0), HORIZONTAL_ALIGNMENT_CENTER, F10, 13)
		var u = st.units[side][lane]
		if u != null and (show_all or (hover_unit == int(u.id) and _held() < 0)):
			var col := MINE if side == 0 else THEIRS; var from := _unit_mid(side, lane) + _fwd(side) * 30.0
			var tgts := []
			var aims := Ring.aims_of(st, side, lane, u)
			if aims.size() > 1 or (aims.size() == 1 and int(aims[0]) != lane):
				for l in aims: tgts.append(_unit_mid(1 - side, l))
			elif aims.is_empty():
				var g := Ring._guard_of(st, 1 - side)                    # 0.91.0: a Guard takes what would hit the player
				tgts.append(_unit_mid(1 - side, g) - _fwd(side) * 30.0 if g >= 0 else _hero_at(1 - side) + Vector2(34, 0))
			else: tgts.append(_unit_mid(1 - side, lane) - _fwd(side) * 30.0)
			for t in tgts: _arrow(from, t, col)
		n += 1

func _arrow(a: Vector2, b: Vector2, col: Color) -> void:
	var c := table; var pts := PackedVector2Array(); var bend := -14.0 if absf(a.y - b.y) < 4.0 else -6.0
	for i in 13: pts.append(_arc_pt(a, b, bend, i / 12.0))
	c.draw_polyline(pts, Color(INK, 0.6), 4.0); c.draw_polyline(pts, Color(col, 0.95), 2.0)
	var dirv := (pts[12] - pts[10]).normalized(); var nrm := Vector2(-dirv.y, dirv.x)
	c.draw_colored_polygon(PackedVector2Array([b + dirv * 2.0, b - dirv * 7.0 + nrm * 4.5, b - dirv * 7.0 - nrm * 4.5]), col)

func _draw_preview() -> void:
	## What the held card would do, written on the table before you let go.
	var p := _preview()
	if p.is_empty(): return
	if String(p.why) != "":
		if _stuck(_held()): return                                        # the line over the stands already says why it cannot be played at all
		var at: Array = p.at; var where := Vector2(MID, MID_Y)
		if int(at[0]) >= 0: where = _unit_mid(int(at[0]), int(at[1])) + Vector2(0, -30)
		elif not Ring.is_spell(s.hand[0][_held()]): where = slot_rect(0, int(at[1])).get_center()
		_pill(where, String(p.why), Color("ffb0a0")); return
	if not Ring.is_spell(s.hand[0][_held()]):                            # a creature: shown, faintly, where it would stand
		var u = p.post.units[0][int(p.at[1])]
		if u != null: _draw_unit({"id": int(u.id), "side": 0, "lane": int(p.at[1]), "card": u.card, "st": u.st, "hp": int(u.hp), "max": int(u.max), "atk": Ring.atk_of(p.post, 0, u), "ox": 0.0, "oy": 0.0, "flash": 0.0, "alpha": 1.0, "born": 1.0, "frame": 0}, true)
	for id in p.diff.u:
		var x: Dictionary = p.diff.u[id]; var w := change_words(x)
		var base := _unit_mid(int(x.side), int(x.lane)) + Vector2(0, -6 if w.size() > 1 else 0)
		for k in mini(2, w.size()):
			if String(w[k][0]) == "Dies": var pr := _pill(base + Vector2(5, 14 * k), "Dies", w[k][1]); _skull(Vector2(pr.position.x - 7, pr.get_center().y))
			else: _pill(base + Vector2(0, 14 * k), String(w[k][0]), w[k][1])
	for sd in 2:
		var dh := int(p.diff.hp[sd])
		if dh != 0: _pill(_hero_at(sd) + Vector2(0, -24), "%+d" % dh, Color("a8f0a8") if dh > 0 else Color("ff8a6a"))
	if int(p.diff.hand[0]) > 0 and Ring.is_spell(s.hand[0][_held()]): _pill(Vector2(HAND_X + HAND_W / 2.0, TRAY + 8), "+%d card%s" % [int(p.diff.hand[0]) + 1, "" if int(p.diff.hand[0]) == 0 else "s"], Color("c8e0ff"))
	if int(p.diff.spirit[0]) + Ring.cost_of(s, 0, s.hand[0][_held()]) > 0: _pill(Vector2(66, TRAY - 2), "+%d spirit" % (int(p.diff.spirit[0]) + Ring.cost_of(s, 0, s.hand[0][_held()])), Color("a8c8ff"))
	if int(p.diff.next[0]) != 0: _pill(Vector2(66, TRAY - 16), "%+d next round" % int(p.diff.next[0]), Color("a8c8ff"))

# ------------------------------------------------------------------ drawing: effects
static func _arc_pt(a: Vector2, b: Vector2, h: float, u: float) -> Vector2: return a.lerp(b, u) + Vector2(0, -h * 4.0 * u * (1.0 - u))
static func _rnd(sd: int, i: int) -> float: return fposmod(sin(float(sd) * 12.9898 + float(i) * 78.233) * 43758.5453, 1.0)

func _draw_fx(e: Dictionary) -> void:
	var t: float = float(e.t)
	if t < 0.0 or String(e.k) == "cue": return
	var c: CanvasItem = fx_canvas; var u: float = clampf(t / float(e.d), 0.0, 1.0); var a: Vector2 = e.a; var b: Vector2 = e.b; var col: Color = snap_col(e.col); var sd: int = int(e.seed); var r: float = float(e.get("r", 16.0))
	if sheets.draw(e, c, u, t, a, b, col, sd, r): return      # 1.7.0: most looks are drawn animations now
	match String(e.k):
		"arrow":
			var hp2 := _arc_pt(a, b, 8.0, u); var dv := (_arc_pt(a, b, 8.0, minf(1.0, u + 0.05)) - hp2).normalized()
			if dv == Vector2.ZERO: dv = (b - a).normalized()
			c.draw_line(hp2 - dv * 12.0, hp2, Color("8a6a40"), 2.0); c.draw_colored_polygon(PackedVector2Array([hp2 + dv * 4.0, hp2 - dv * 2.0 + Vector2(-dv.y, dv.x) * 3.0, hp2 - dv * 2.0 - Vector2(-dv.y, dv.x) * 3.0]), Color("e8e8f0"))
			c.draw_line(hp2 - dv * 12.0, hp2 - dv * 9.0 + Vector2(-dv.y, dv.x) * 3.0, col, 1.0); c.draw_line(hp2 - dv * 12.0, hp2 - dv * 9.0 - Vector2(-dv.y, dv.x) * 3.0, col, 1.0)
		"glow":
			var g := sin(PI * u)
			for i in 4: c.draw_circle(a, r * (1.0 - i * 0.2), Color(col, 0.09 * g))
		"cards":
			var n2: int = int(e.get("n", 1))
			for i in n2:
				var lu3 := (u - i * 0.14) / maxf(0.3, 1.0 - (n2 - 1) * 0.14)
				if lu3 <= 0.0 or lu3 >= 1.0: continue
				var p3 := _arc_pt(a, b, 34.0, ease(lu3, -1.8)); var rot := (1.0 - lu3) * 0.8 * (1.0 if i % 2 == 0 else -1.0)
				c.draw_set_transform(p3 + Vector2.ZERO, rot, Vector2.ONE)
				var back: bool = e.get("back", false) or not e.get("ghost", false)
				var bk: Color = Logo.BACKS[clampi(int(Logo.of(G.state).get("back", 0)), 0, 7)][0]      # 0.92.0: the shop's own back colour, with its gold rule
				c.draw_rect(Rect2(-6, -8, 12, 16), INK); c.draw_rect(Rect2(-5, -7, 10, 14), col.darkened(0.2) if e.get("back", false) else (bk if back else Color(1, 1, 1, 0.6)))
				if back or e.get("back", false): c.draw_rect(Rect2(-4, -6, 8, 12), Color("c9973a"), false, 1.0); c.draw_rect(Rect2(-1, -1, 2, 2), Color("dfad65"))
				c.draw_set_transform(Vector2.ZERO)
		"wash":
			var half5: bool = String(e.get("sub", "")) == "half"; var k5: float = ease(minf(1.0, u * 1.6), 0.6); var al5 := 1.0 if u < 0.6 else (1.0 - u) / 0.4; var sweep := 1.0 - k5; var rr2: Rect2
			if half5:                                                        # over one player's half, from a's edge of it towards b's
				var fy: float = lerpf(a.y, b.y, k5); var sg := signf(b.y - a.y); rr2 = Rect2(BOARD.position.x + 3, minf(a.y, fy), BOARD.size.x - 6, absf(fy - a.y))
				c.draw_rect(rr2, Color(col, 0.13 * al5))
				for i in 4: c.draw_rect(Rect2(rr2.position.x, fy - sg * (i + 1) * 4.0 - (0.0 if sg > 0.0 else 4.0), rr2.size.x, 4), Color(col.lightened(0.4), 0.12 * (4 - i) * al5 * sweep))
			else:                                                            # over the whole mat, from the side of whoever played it
				var from_r: bool = int(e.get("from", 0)) == 1; var fw5: float = BOARD.size.x * k5
				rr2 = Rect2(BOARD.position.x if not from_r else BOARD.end.x - fw5, BOARD.position.y, fw5, BOARD.size.y)
				c.draw_rect(rr2, Color(col, 0.24 * al5)); var edge: float = rr2.end.x if not from_r else rr2.position.x
				for i in 4: c.draw_rect(Rect2(edge - (i + 1) * 4.0 * (1.0 if not from_r else -1.0), BOARD.position.y, 4, BOARD.size.y), Color(col.lightened(0.4), 0.12 * (4 - i) * al5 * sweep))
			match String(e.get("sub", "")):
				"full_moon": c.draw_circle(Vector2(MID, MID_Y + 12.0 - 12.0 * ease(u, 0.5)), 10.0, Color(0.95, 0.95, 1.0, al5)); c.draw_circle(Vector2(MID + 4, MID_Y + 9.0 - 12.0 * ease(u, 0.5)), 9.0, Color(0.2, 0.22, 0.45, 0.6 * al5))
				"drought":
					for i in 5: c.draw_line(Vector2(rr2.position.x, 44 + i * 50 + sin(t * 9.0 + i) * 3.0), Vector2(rr2.end.x, 44 + i * 50 + sin(t * 9.0 + i + 2.0) * 3.0), Color(1, 0.9, 0.6, 0.3 * al5), 1.0)
				"thunderstorm":
					c.draw_rect(Rect2(rr2.position.x, MID_Y - 10, rr2.size.x, 20), Color(0.15, 0.17, 0.25, 0.4 * al5))
				"blood_moon": c.draw_circle(Vector2(MID, MID_Y + 12.0 - 12.0 * ease(u, 0.5)), 10.0, Color(0.85, 0.2, 0.25, al5))
				"fog":
					for i in 8: c.draw_circle(Vector2(rr2.position.x + _rnd(sd, i) * maxf(1.0, rr2.size.x), 50.0 + _rnd(sd, i + 9) * 200.0), 22.0 + 10.0 * _rnd(sd, i + 3), Color(0.92, 0.92, 0.96, 0.22 * al5))
		"clamp":
			var k3 := ease(minf(1.0, u / 0.5), 2.2); var gap := 16.0 + 28.0 * (1.0 - k3); var al6 := 1.0 if u < 0.8 else (1.0 - u) / 0.2
			for sgn in [-1.0, 1.0]:
				var bx: float = a.x + sgn * gap
				c.draw_rect(Rect2(bx - 1.5, a.y - 16, 3, 32), Color(col, al6)); c.draw_rect(Rect2(minf(bx, bx - sgn * 6.0), a.y - 16, 6, 3), Color(col, al6)); c.draw_rect(Rect2(minf(bx, bx - sgn * 6.0), a.y + 13, 6, 3), Color(col, al6))
			if u > 0.45 and u < 0.75:
				for i in 6: var an5 := i * TAU / 6.0; c.draw_line(a + Vector2.from_angle(an5) * 6.0, a + Vector2.from_angle(an5) * (8.0 + 30.0 * (u - 0.45)), Color(1, 1, 0.9, (0.75 - u) / 0.3), 1.0)
			if e.has("icon"): var iy := a.y - 40.0 + 34.0 * ease(minf(1.0, u / 0.45), 2.0); c.draw_texture_rect(DB.icon(String(e.icon)), Rect2(a.x - 8, iy - 8, 16, 16), false, Color(1, 1, 1, al6))
		"hail":
			for p5 in e.get("pts", []):
				for i in 8:
					var d2 := _rnd(sd, i + int((p5 as Vector2).x)) * 0.45; var lu5 := (u - d2) / 0.35
					if lu5 <= 0.0 or lu5 >= 1.0: continue
					var hx: float = (p5 as Vector2).x + (_rnd(sd, i + 40) - 0.5) * 34.0; var hy: float = (p5 as Vector2).y - 70.0 + lu5 * 78.0
					c.draw_line(Vector2(hx - 3.0, hy - 8.0), Vector2(hx, hy), Color(col, 0.6), 1.0); c.draw_circle(Vector2(hx, hy), 1.6, col)
		"rope":
			var k4 := ease(minf(1.0, u / 0.5), 2.0); var al12 := 1.0 if u < 0.75 else (1.0 - u) / 0.25
			for i in 2:
				var rx := r * (1.7 - 0.7 * k4) - i * 3.0; var cy := a.y - 4.0 + i * 10.0; var line3 := PackedVector2Array()
				for j in 25: var an7 := j * TAU / 24.0 + t * 4.0 * (1.0 if i == 0 else -1.0); line3.append(Vector2(a.x + cos(an7) * rx, cy + sin(an7) * rx * 0.3))
				c.draw_polyline(line3, Color(INK, al12 * 0.7), 3.0); c.draw_polyline(line3, Color(col, al12), 1.5)
		"sword":
			var k5 := ease(u, 2.4); var sp := a.lerp(b, k5); var al13 := 1.0 if u < 0.9 else (1.0 - u) / 0.1
			c.draw_line(sp + Vector2(0, -28), sp + Vector2(0, -60), Color(col, 0.35 * al13), 6.0)
			var tp := sp.round()                                       # 0.92.0: a blade drawn point down at its own size (it was a sword icon blown up and turned)
			c.draw_rect(Rect2(tp + Vector2(-2, -27), Vector2(5, 24)), Color(P_INK, al13)); c.draw_rect(Rect2(tp + Vector2(-1, -26), Vector2(3, 23)), Color("c0c6d2", al13)); c.draw_rect(Rect2(tp + Vector2(1, -26), Vector2(1, 23)), Color("838995", al13)); c.draw_rect(Rect2(tp + Vector2(-1, -26), Vector2(1, 20)), Color("dde1eb", al13))
			c.draw_rect(Rect2(tp + Vector2(0, -3), Vector2(1, 3)), Color("a6aebb", al13))
			c.draw_rect(Rect2(tp + Vector2(-8, -31), Vector2(17, 5)), Color(P_INK, al13)); c.draw_rect(Rect2(tp + Vector2(-7, -30), Vector2(15, 3)), Color("e6b832", al13)); c.draw_rect(Rect2(tp + Vector2(-7, -30), Vector2(15, 1)), Color("fec665", al13))
			c.draw_rect(Rect2(tp + Vector2(-2, -40), Vector2(5, 10)), Color(P_INK, al13)); c.draw_rect(Rect2(tp + Vector2(-1, -39), Vector2(3, 8)), Color("8c5c38", al13)); c.draw_rect(Rect2(tp + Vector2(-2, -43), Vector2(5, 4)), Color("c08f1d", al13))
		"wind":
			var dv4: Vector2 = b; var pv4 := Vector2(-dv4.y, dv4.x); var al14 := sin(PI * u)
			for i in 3:
				var cx := a + dv4 * (-30.0 + 60.0 * u) + pv4 * ((i - 1) * 10.0)
				c.draw_arc(cx, 9.0 + i * 2.0, PI * 0.9 + t * 8.0, PI * 2.1 + t * 8.0, 10, Color(col, al14), 1.5)
				c.draw_line(cx - dv4 * 26.0 + pv4 * (-4 + i * 3.0), cx - dv4 * 6.0 + pv4 * (-4 + i * 3.0), Color(col, 0.6 * al14), 1.0)
		"icon":
			var k6 := ease(u, -1.6); var ip := _arc_pt(a, b, 30.0, k6).round(); var al15 := 1.0 if u < 0.85 else (1.0 - u) / 0.15
			c.draw_circle(ip, 13.0 - 3.0 * k6, Color(col, 0.3 * al15)); c.draw_texture_rect(DB.icon(String(e.icon)), Rect2(ip - Vector2(8, 8), Vector2(16, 16)), false, Color(1, 1, 1, al15))      # 0.92.0: the mark at its own size
			if u > 0.8: c.draw_arc(b, 8.0 + 20.0 * (u - 0.8), 0, TAU, 20, Color(col, (1.0 - u) * 4.0), 1.5)
		"fly":                                                        # a card goes back to a hand: it shrinks and turns as it flies
			var k8 := ease(u, -1.5); var fp := _arc_pt(a, b, 30.0, k8); var sc := 1.0 - 0.6 * k8; var al17 := 1.0 if u < 0.8 else (1.0 - u) / 0.2
			c.draw_set_transform(fp, k8 * 0.7, Vector2(sc, sc)); c.draw_texture_rect(_face(e.card, HAND_CW), Rect2(-HAND_CW / 2.0, -HAND_CH / 2.0, HAND_CW, HAND_CH), false, Color(1, 1, 1, al17)); c.draw_set_transform(Vector2.ZERO)
		"plates":
			var k9 := ease(minf(1.0, u / 0.55), 2.0); var al18 := 1.0 if u < 0.8 else (1.0 - u) / 0.2
			for i in 4:
				var an9 := i * TAU / 4.0 + PI / 4.0; var p7 := a + Vector2.from_angle(an9) * (r * 0.75 + 26.0 * (1.0 - k9))
				c.draw_set_transform(p7 + Vector2.ZERO, an9, Vector2.ONE); c.draw_rect(Rect2(-4, -7, 8, 14), Color(INK, al18)); c.draw_rect(Rect2(-3, -6, 6, 12), Color(col, al18)); c.draw_rect(Rect2(-3, -6, 2, 12), Color(col.lightened(0.3), al18)); c.draw_set_transform(Vector2.ZERO)
		"wall":
			var k10 := ease(minf(1.0, u / 0.4), 0.5); var al20 := 1.0 if u < 0.75 else (1.0 - u) / 0.25; var hgt2 := 46.0 * k10
			var wr := Rect2(a.x - 8, a.y - hgt2, 16, hgt2)
			if e.get("flat", false): wr = Rect2(a.x - 34.0 * k10, a.y - 5, 68.0 * k10, 10)      # across a card's front: a low wall, laid from the middle out
			c.draw_rect(wr.grow(1), Color(INK, al20)); c.draw_rect(wr, Color(col, al20))
			if e.get("flat", false):
				for j in int(wr.size.x / 9.0): c.draw_line(Vector2(wr.position.x + j * 9.0, wr.position.y + (0 if j % 2 == 0 else 5)), Vector2(wr.position.x + j * 9.0, wr.position.y + (5 if j % 2 == 0 else 10)), Color(col.darkened(0.35), al20), 1.0)
				c.draw_line(Vector2(wr.position.x, wr.position.y + 5), Vector2(wr.end.x, wr.position.y + 5), Color(col.darkened(0.35), al20), 1.0)
			else:
				for j in int(hgt2 / 6.0): c.draw_line(Vector2(wr.position.x, wr.end.y - j * 6.0), Vector2(wr.end.x, wr.end.y - j * 6.0), Color(col.darkened(0.35), al20), 1.0)
		"bars":
			var al21 := 1.0 if u < 0.75 else (1.0 - u) / 0.25
			for i in 5:
				var by := lerpf(a.y - 110.0, a.y - 34.0, ease(clampf((u - i * 0.04) / 0.35, 0.0, 1.0), 2.4)); var bx2 := a.x - 12.0 + i * 6.0
				c.draw_rect(Rect2(bx2 - 1.5, by, 3, 68), Color(INK, al21)); c.draw_rect(Rect2(bx2 - 1, by, 2, 68), Color(col, al21))
			c.draw_rect(Rect2(a.x - 15, lerpf(a.y - 110.0, a.y - 34.0, ease(minf(1.0, u / 0.35), 2.4)), 30, 3), Color(col.darkened(0.2), al21))
		"speed":
			var dv5: Vector2 = b; var pv5 := Vector2(-dv5.y, dv5.x); var al22 := sin(PI * u)
			for i in 5:
				var p1 := a + pv5 * (-16.0 + i * 8.0) - dv5 * (20.0 + 40.0 * u + _rnd(sd, i) * 10.0)
				c.draw_line(p1, p1 - dv5 * 20.0, Color(col, al22), 1.0)
		# ---- 0.91.0
		"swap":                                                        # two arcs that cross: one creature to the other's place
			var al25 := sin(PI * u); var k11 := ease(u, -1.6)
			for sgn2 in [1.0, -1.0]:
				var pa: Vector2 = a if sgn2 > 0 else b; var pb: Vector2 = b if sgn2 > 0 else a; var pts6 := PackedVector2Array()
				for j in 13: pts6.append(_arc_pt(pa, pb, 16.0 * sgn2, j / 12.0 * k11))
				c.draw_polyline(pts6, Color(INK, 0.5 * al25), 4.0); c.draw_polyline(pts6, Color(col, al25), 2.0)
				c.draw_circle(_arc_pt(pa, pb, 16.0 * sgn2, k11), 3.0, Color(1, 1, 1, al25))
		"ghost":                                                       # a pale copy of a creature that drifts to its place
			var k12 := ease(u, -1.4); var gp := a.lerp(b, k12); var al26 := (1.0 if u < 0.8 else (1.0 - u) / 0.2) * 0.65
			if CardPic.has_field(String(e.card.sp)): CardPic.draw_field(c, String(e.card.sp), int(e.card.v), CardPic.IDLE_A, gp + Vector2(0, 20), bool(e.get("flip", false)), Color(col.r, col.g, col.b, al26))      # 0.92.0
			else: DB.draw_creature(c, e.card.sp, int(e.card.v), 0, Rect2(gp.x - 38, gp.y - 38, 76, 58), Color(col.r, col.g, col.b, al26), bool(e.get("flip", false)), 3)
			c.draw_arc(gp + Vector2(0, -6), 26.0, 0, TAU, 24, Color(col, al26 * 0.8), 1.0)
		"lane":                                                        # a lane made someone's own: light spreads over their place in it, from the rail out
			var al27 := 1.0 if u < 0.7 else (1.0 - u) / 0.3; var ls: int = int(e.get("side", 0)); var sr5 := slot_rect(ls, int(e.get("lane", 0))).grow(4); var gh: float = sr5.size.y * ease(minf(1.0, u * 2.0), 0.5)
			var lr := Rect2(sr5.position.x, sr5.position.y if ls == 0 else sr5.end.y - gh, sr5.size.x, gh)
			c.draw_rect(lr, Color(col, 0.22 * al27)); c.draw_rect(Rect2(lr.position.x, lr.position.y, 2, lr.size.y), Color(col, 0.8 * al27)); c.draw_rect(Rect2(lr.end.x - 2, lr.position.y, 2, lr.size.y), Color(col, 0.8 * al27))
		"hush":                                                        # rings that close in, and a bar across: its words are gone
			var al28 := 1.0 if u < 0.7 else (1.0 - u) / 0.3
			for i in 3:
				var rr4 := r * (1.6 - 0.9 * ease(clampf(u * 1.5 - i * 0.15, 0.0, 1.0), 0.5))
				if rr4 > 2.0: c.draw_arc(a, rr4, 0, TAU, 28, Color(col, al28 * (0.9 - 0.25 * i)), 1.5)
			if u > 0.35: c.draw_line(a + Vector2(-r * 0.6, r * 0.6), a + Vector2(r * 0.6, -r * 0.6), Color(col, al28), 2.5)
		"quake":                                                       # cracks that open down the mat between the lanes, from the rail out
			var al30 := 1.0 if u < 0.7 else (1.0 - u) / 0.3; var reach2 := ease(minf(1.0, u * 2.0), 0.5)
			for l in 4:
				var cx3: float = [164.0, 264.0, 376.0, 476.0][l]; var crack := PackedVector2Array()
				for j in 17:
					var yy3: float = lerpf(a.y, b.y, j / 16.0)
					if absf(yy3 - MID_Y) / (absf(b.y - a.y) / 2.0) > reach2: continue
					crack.append(Vector2(cx3 + (_rnd(sd, j + l * 20) - 0.5) * 8.0, yy3))
				if crack.size() > 1: c.draw_polyline(crack, Color(INK, al30), 3.0); c.draw_polyline(crack, Color(col, al30), 1.0)
				for i in 4:
					var py2: float = lerpf(a.y, b.y, _rnd(sd, i + l * 7))
					c.draw_circle(Vector2(cx3, py2 - 6.0 * u), 3.0 + 3.0 * u, Color(col.lightened(0.2), 0.35 * al30))
		"tide":                                                        # a wave that sweeps over one player's half, from the rail to its far edge
			var al31 := 1.0 if u < 0.75 else (1.0 - u) / 0.25; var fy2: float = lerpf(a.y, b.y, ease(minf(1.0, u * 1.4), 0.6))
			var lo2 := minf(a.y, fy2); var hi2 := maxf(a.y, fy2); var up2: bool = b.y < a.y
			c.draw_rect(Rect2(BOARD.position.x + 3, lo2, BOARD.size.x - 6, hi2 - lo2), Color(col, 0.2 * al31))
			for j in 14: c.draw_arc(Vector2(BOARD.position.x + 14.0 + j * 24.0, fy2), 8.0, PI if up2 else 0.0, TAU if up2 else PI, 8, Color(col.lightened(0.5), 0.8 * al31), 2.0)
		"cardfly":                                                     # 1.2.1: a card flies from a hand to its place; the rival's turns face up on the way
			var k40 := ease(u, 0.6); var arc4: float = float(e.get("arc", 22.0)); var fp4 := _arc_pt(a, b, arc4, k40); var sc4 := lerpf(0.5, 1.22, k40); var turn := 1.0; var back4 := false
			if e.get("flip", false): turn = absf(1.0 - 2.0 * minf(1.0, u * 1.5)); back4 = u * 1.5 < 0.5
			for i in 7:
				var tu := k40 - 0.045 * (i + 1)
				if tu > 0.0: c.draw_rect(Rect2((_arc_pt(a, b, arc4, tu) + Vector2(_rnd(sd, i) - 0.5, _rnd(sd, i + 7) - 0.5) * 18.0).round(), Vector2(2, 2)), Color(col, 0.8 - 0.1 * i))
			var cr4 := Rect2(-HAND_CW / 2.0, -HAND_CH / 2.0, HAND_CW, HAND_CH)
			c.draw_set_transform(fp4 + Vector2(3, 5), (1.0 - k40) * float(e.get("spin", 0.4)), Vector2(sc4 * maxf(0.06, turn), sc4)); c.draw_rect(cr4, Color(0, 0, 0, 0.28))
			c.draw_set_transform(fp4, (1.0 - k40) * float(e.get("spin", 0.4)), Vector2(sc4 * maxf(0.06, turn), sc4))
			if back4: card_back(c, cr4)
			else: c.draw_texture_rect(_face(e.card, HAND_CW), cr4, false)
			c.draw_set_transform(Vector2.ZERO)
		"slam":                                                        # 1.2.1: a card lands: its edge rings out in its rarity's color, the card flashes, dust is thrown out all round
			var al41 := 1.0 - u; var cr5 := Rect2(a - Vector2(HAND_CW, HAND_CH) / 2.0, Vector2(HAND_CW, HAND_CH)); var out5 := ease(u, 0.4)
			c.draw_rect(cr5.grow(2.0 + 16.0 * out5), Color(col, 0.9 * al41), false, 2.0); c.draw_rect(cr5.grow(6.0 * out5), Color(1, 1, 1, 0.5 * al41), false, 1.0)
			c.draw_rect(cr5, Color(1, 1, 1, 0.4 * maxf(0.0, 1.0 - u * 3.5)))
			for i in 14:
				var an5 := i * TAU / 14.0 + _rnd(sd, i) * 0.4; var ext := (6.0 + 22.0 * _rnd(sd, i + 20)) * out5
				var dp5 := a + Vector2(cos(an5) * (34.0 + ext), sin(an5) * (54.0 + ext)); c.draw_circle(dp5, 2.0 + 3.0 * u, Color(0.86, 0.82, 0.72, 0.5 * al41))
			for i in 8:
				var an6 := i * TAU / 8.0 + 0.4; var d6 := Vector2(cos(an6), sin(an6)); var s0 := a + Vector2(d6.x * 36.0, d6.y * 56.0) + d6 * 20.0 * out5
				c.draw_line(s0, s0 + d6 * 5.0, Color(col.lightened(0.4), al41), 1.0)
		"rays":                                                        # 1.2.1: a rare card lands in turning rays of light
			var al42 := sin(PI * u); var n42: int = int(e.get("n", 8))
			for i in n42:
				var an7 := i * TAU / n42 + t * 1.4; var d7 := Vector2(cos(an7), sin(an7)); var p7 := Vector2(-d7.y, d7.x)
				c.draw_colored_polygon(PackedVector2Array([a + d7 * 34.0 + p7 * 3.0, a + d7 * 34.0 - p7 * 3.0, a + d7 * (66.0 + 10.0 * sin(t * 6.0 + i))]), Color(col, 0.38 * al42))
		"spellcard":                                                   # 1.2.1: a spell is shown in the middle of the table, lit in its color, then burns away as its effect begins
			var hold := 0.6; var cr8 := Rect2(-HAND_CW / 2.0, -HAND_CH / 2.0, HAND_CW, HAND_CH)
			if u < hold:
				var k43 := ease(minf(1.0, u / 0.28), 0.45); var cp8 := a.lerp(b, k43); var sc8 := lerpf(0.5, 1.12, k43)
				c.draw_set_transform(cp8, (1.0 - k43) * 0.3, Vector2(sc8, sc8))
				c.draw_rect(cr8.grow(4), Color(col, 0.30 + 0.20 * sin(t * 14.0))); c.draw_rect(cr8.grow(2), Color(col.lightened(0.4), 0.8), false, 1.0)
				if e.get("back", false): card_back(c, cr8)
				else: c.draw_texture_rect(_face(e.card, HAND_CW), cr8, false)
				c.draw_set_transform(Vector2.ZERO)
			else:
				var v8 := (u - hold) / (1.0 - hold)
				for i in 40:
					var q0 := b + Vector2(-HAND_CW / 2.0 + (i % 5) * 12.4 + 6.0, -HAND_CH / 2.0 + (i / 5) * 12.9 + 6.0) * 1.12
					var dv8 := Vector2(_rnd(sd, i) - 0.5, -0.3 - _rnd(sd, i + 50) * 0.7); var q1 := q0 + dv8 * 70.0 * ease(v8, 0.5); var sz8 := 7.0 * (1.0 - v8)
					c.draw_rect(Rect2((q1 - Vector2(sz8, sz8) / 2.0).round(), Vector2(sz8, sz8).ceil()), Color(col.lightened(0.5 * _rnd(sd, i + 9)), 1.0 - v8))
				c.draw_circle(b, 40.0 * ease(v8, 0.4), Color(col, 0.25 * (1.0 - v8)))
		"fizzle":
			for i in 5: c.draw_circle(a + Vector2((_rnd(sd, i) - 0.5) * r * 2.0, -u * 14.0 - i * 2.0), r * 0.35 * (0.5 + u), Color(col, 0.5 * (1.0 - u)))
			c.draw_line(a + Vector2(-5, -5), a + Vector2(5, 5), Color(1, 0.5, 0.5, 1.0 - u), 2.0); c.draw_line(a + Vector2(5, -5), a + Vector2(-5, 5), Color(1, 0.5, 0.5, 1.0 - u), 2.0)

# ------------------------------------------------------------------ drawing: your hand
static func name_fit(nm: String, w: float) -> Dictionary:
	## How a card's name is written in the hand so that it is never cut short: across the top of the card on one line if it fits, else broken at a
	## space onto two, in letters as large as will fit. (The cost sits on the corner of the picture, so the name has the whole width.)
	var f: Font = DB.fonts[F10]; var room1 := w - 8.0; var room2 := w - 8.0
	for sz in [13, 12]:
		if f.get_string_size(nm, HORIZONTAL_ALIGNMENT_LEFT, -1, sz).x <= room1: return {"lines": [nm], "size": sz}
	var words := nm.split(" ")
	for sz in [12, 11, 10, 9]:
		for k in range(words.size() - 1, 0, -1):                        # as much as will go on the first line
			var a := " ".join(words.slice(0, k)); var b := " ".join(words.slice(k))
			if f.get_string_size(a, HORIZONTAL_ALIGNMENT_LEFT, -1, sz).x <= room1 and f.get_string_size(b, HORIZONTAL_ALIGNMENT_LEFT, -1, sz).x <= room2: return {"lines": [a, b], "size": sz}
		if f.get_string_size(nm, HORIZONTAL_ALIGNMENT_LEFT, -1, sz).x <= room1: return {"lines": [nm], "size": sz}
	return {"lines": [nm], "size": 9, "tight": true}

func _playable(i: int) -> bool:
	if phase != "you" or i < 0 or i >= s.hand[0].size(): return false
	var card: Dictionary = s.hand[0][i]
	if Ring.cost_of(s, 0, card) > int(s.spirit[0]): return false
	if Ring.is_spell(card): return not Ring.targets(s, 0, card).is_empty()
	return (s.units[0] as Array).has(null)

func _name_on(r: Rect2, nm: Dictionary, ink: Color) -> void:
	var box := Rect2(r.position.x + 3, 0, r.size.x - 6, 0)
	if nm.lines.size() == 2: _str(r.position + Vector2(4, 10), nm.lines[0], ink, box, HORIZONTAL_ALIGNMENT_LEFT, F10, int(nm.size), 0, 9); _str(r.position + Vector2(4, 20), nm.lines[1], ink, box, HORIZONTAL_ALIGNMENT_LEFT, F10, int(nm.size), 0, 9)
	else: _str(r.position + Vector2(4, 12), nm.lines[0], ink, box, HORIZONTAL_ALIGNMENT_LEFT, F10, int(nm.size), 0, 9)

func _cost_coin(at: Vector2, cost: int, ok: bool) -> void:
	var c := table; _pdisc(c, at, 7.0, Color("141019")); _pdisc(c, at, 6.0, Color("c08f1d")); _pdisc(c, at, 5.0, Color("3b73c4") if ok else Color("871d29"))      # 0.92.0: the spirit coin of the card face, in whole pixels
	c.draw_rect(Rect2(at.round() + Vector2(-3, -4), Vector2(3, 2)), Color("84bffb") if ok else Color("cc6851"))
	_str(at + Vector2(-7, 5), str(cost), Color.WHITE, Rect2(at.x - 7, 0, 14, 0), HORIZONTAL_ALIGNMENT_CENTER, F15, 16, 0, 12)

func _draw_card(i: int, r := Rect2(), cd := {}) -> void:
	## A card: the one at `i` in your hand, or (0.94.0) with i below 0 the card `cd`, as the rival's card is shown when they play it.
	## 0.95.0: it is the real card, as the Cards page shows it, drawn small; what it costs now goes on its coin if that is not what is printed.
	if r.size.x <= 0.0: r = hand_rect(i)
	var card: Dictionary = cd if i < 0 else s.hand[0][i]
	_draw_face(card, r)
	if i >= 0:
		var now := Ring.cost_of(s, 0, card); var printed: int = int(Ring.SPELLS[card.spell].cost) if Ring.is_spell(card) else int(Ring.stats(card).cost)
		if now != printed: _cost_coin(r.position + Vector2(6, 6), now, now <= int(s.spirit[0]))
		_card_state(i, r)

func _draw_face(card: Dictionary, r: Rect2, a := 1.0) -> void:
	## The real card, filling r (which keeps the card's own shape), on a soft shadow.
	var c := table; r = Rect2(r.position.round(), r.size)
	c.draw_rect(Rect2(r.position + Vector2(1, 2), r.size), Color(0, 0, 0, 0.35 * a))
	c.draw_texture_rect(_face(card, r.size.x), r, false, Color(1, 1, 1, a))

func _face(card: Dictionary, w: float) -> Texture2D:
	## 0.95.0: the card as CardView draws it, painted into a picture the size it is shown at, in the screen's own pixels: full size it is exactly
	## the card of the Cards page; smaller, the whole card is drawn smaller (its pictures smoothed), never a different card.
	var dev: float = clampf(get_viewport().get_final_transform().get_scale().x if is_inside_tree() else 2.0, 1.0, 4.0)
	var key := "%s|%d|%d" % [str(card.get("uid", "")) + var_to_str(card).sha1_text(), int(w), int(dev * 10.0)]
	if not faces.has(key):
		var vp := SubViewport.new(); vp.size = Vector2i(roundi(w * dev), roundi(w * CardView.H / CardView.W * dev)); vp.size_2d_override = Vector2i(CardView.W, CardView.H)
		vp.size_2d_override_stretch = true; vp.transparent_bg = true; vp.disable_3d = true; vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
		vp.canvas_item_default_texture_filter = Viewport.DEFAULT_CANVAS_ITEM_TEXTURE_FILTER_NEAREST if w >= CardView.W else Viewport.DEFAULT_CANVAS_ITEM_TEXTURE_FILTER_LINEAR
		var cv := CardView.new(); var cc := card.duplicate(); if not cc.has("mods"): cc["mods"] = []
		cv.hints = false; vp.add_child(cv); cv.show_card(cc); add_child(vp); faces[key] = {"vp": vp, "cv": cv, "used": tick}
	faces[key].used = tick
	return (faces[key].vp as SubViewport).get_texture()

## 0.92.0: the attack and health marks of a hand card, drawn at their own size (9 x 9): "." bare, then the colours in order.
const GLYPH_SWORD := [".......aa", "......aba", ".....aba.", "c...aba..", ".c.aba...", "..cba....", "..dc.....", ".d..c....", "d........"]
const GLYPH_HEART := [".aa...aa.", "abba.abba", "abbbabbba", "abbbbbbca", "abbbbbbca", ".abbbbca.", "..abbca..", "...aca...", "....a...."]
const GLYPH_COLS := {"a": Color("141019"), "b": Color("dde1eb"), "c": Color("c08f1d"), "d": Color("8c5c38")}
const HEART_COLS := {"a": Color("540325"), "b": Color("c0304a"), "c": Color("880e37")}
static func _glyph(c: CanvasItem, g: Array, at: Vector2) -> void:
	var cols: Dictionary = HEART_COLS if g == GLYPH_HEART else GLYPH_COLS; at = at.round()
	for y in g.size():
		var row: String = g[y]
		for x in row.length():
			var k := row[x]
			if cols.has(k): c.draw_rect(Rect2(at.x + x, at.y + y, 1, 1), cols[k])

func _hand_frame(r: Rect2, band: Color) -> void:
	## 0.92.0: a card in the hand: a dark edge, a two-pixel border in its rarity's (or its kind's) colour, lit on the top and left, and paper.
	var c := table; r = Rect2(r.position.round(), r.size)
	c.draw_rect(Rect2(r.position.x, r.position.y - 1, r.size.x, r.size.y + 2), Color("141019")); c.draw_rect(Rect2(r.position.x - 1, r.position.y, r.size.x + 2, r.size.y), Color("141019"))
	c.draw_rect(r, band); c.draw_rect(Rect2(r.position, Vector2(r.size.x, 1)), band.lightened(0.3)); c.draw_rect(Rect2(r.position, Vector2(1, r.size.y)), band.lightened(0.2))
	c.draw_rect(Rect2(r.position + Vector2(0, r.size.y - 1), Vector2(r.size.x, 1)), band.darkened(0.3)); c.draw_rect(Rect2(r.position + Vector2(r.size.x - 1, 0), Vector2(1, r.size.y)), band.darkened(0.25))
	c.draw_rect(Rect2(r.position + Vector2(2, 2), r.size - Vector2(4, 4)), Color("f3e8cc")); c.draw_rect(Rect2(r.position + Vector2(2, 2), Vector2(r.size.x - 4, 1)), Color("fbf1df"))

func _card_state(i: int, r: Rect2) -> void:
	## Cards you can play now have a soft gold edge; the others are dimmed.
	var c := table
	if phase == "you" and not _playable(i): c.draw_rect(r, Color(0.1, 0.07, 0.1, 0.5))
	elif phase == "you" and i != sel_card: c.draw_rect(r.grow(1), Color(1, 0.86, 0.45, 0.35 + 0.25 * sin(tick * 4.0)), false, 1.0)
	if i == sel_card: c.draw_rect(r.grow(2), Color("ffe08a"), false, 2.0)

# ------------------------------------------------------------------ drawing: the frame around the arena
func _draw_top() -> void:
	## Along the top: the rival, the cards in their hand (face down) and their spirit; the field, if any; the round.
	var c := table
	var nm := String(cfg.get("name", "Opponent")); var x := 6.0 + _str(Vector2(8, 14), nm, Color("ffd0b0"), Rect2(8, 0, 200, 0), HORIZONTAL_ALIGNMENT_LEFT, F15, 16, 5) + 8.0
	var nh: int = s.hand[1].size(); rv_hand_x = x + nh * 4.0
	for i in nh: c.draw_rect(Rect2(x + i * 8, 4, 7, 11), INK); c.draw_rect(Rect2(x + 1 + i * 8, 5, 5, 9), Color("871d29")); c.draw_rect(Rect2(x + 2 + i * 8, 6, 3, 7), Color("c9973a")); c.draw_rect(Rect2(x + 3 + i * 8, 7, 1, 5), Color("871d29"))      # 0.92.0: the rival's cards, backs up
	x += nh * 8 + 8.0; var cap: int = maxi(int(s.spirit[1]), Ring.CAP); var inc1: int = mini(Ring.CAP, int(s.spirit[1]) + maxi(0, Ring.income(s, 1)))      # 0.91.0: spirit is banked: all ten places, and the ones next round fills ringed
	var pstep: float = minf(9.0, 90.0 / maxf(1.0, cap)); rv_pool_x = x + cap * pstep / 2.0
	for i in cap:
		var pc1 := Vector2(x + 4 + i * pstep, 10); _pdisc(c, pc1, 3.5, INK); _pdisc(c, pc1, 2.5, Color("3b73c4") if i < int(s.spirit[1]) else Color("36323e"))
		if i < int(s.spirit[1]): c.draw_rect(Rect2(pc1.round() + Vector2(-1, -2), Vector2(2, 1)), Color("84bffb"))
		if i >= int(s.spirit[1]) and i < inc1: _pring(c, pc1, 2.5, Color(0.55, 0.7, 1.0, 0.55))
	x += cap * pstep + 10.0
	var rr := Rect2(top_right - 84, 2, 84, 15); c.draw_style_box(UIKit.piece("paper_card", 5, 5, 5, 5, 0, 0, 0, 0), rr); var rn := mini(int(s.round), Ring.MAX_ROUNDS)
	_str(Vector2(rr.position.x, 14), "Round %d of %d" % [rn, Ring.MAX_ROUNDS], UIKit.INK if rn < Ring.MAX_ROUNDS - 2 else UIKit.RED, rr, HORIZONTAL_ALIGNMENT_CENTER, F15, 14); round_r = rr      # 2.1.4: how long a match can last
	var right := rr.position.x - 6.0
	if String(s.field) != "":                                            # the field, beside the round
		var fn: String = String(Ring.SPELLS[s.field].name); var fw: float = DB.fonts[F10].get_string_size(fn, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x + 24.0; var fr := Rect2(rr.position.x - 6 - fw, 2, fw, 15)
		c.draw_rect(fr.grow(1), Color("0b080e")); c.draw_rect(fr, SpellFace.KIND_COL["field"].darkened(0.45)); c.draw_texture(DB.icon(String(Ring.SPELL_ICON[s.field])), fr.position + Vector2(2, -1))
		_str(fr.position + Vector2(19, 12), fn, PAPER, Rect2(fr.position.x + 18, 0, fw - 19, 0)); icon_rects.append({"rect": fr, "side": -1, "id": String(s.field), "kind": "field"}); right = fr.position.x - 8.0
	_draw_recap(x, right)

var round_r := Rect2()
static func ends_words(st: Dictionary) -> String:
	## What happens when the rounds run out, and who would win if they did now.
	var left := Ring.MAX_ROUNDS - int(st.round); var mine := int(st.hp[0]); var theirs := int(st.hp[1]); var now := "You are ahead, %d to %d." % [mine, theirs] if mine > theirs else ("You are behind, %d to %d." % [mine, theirs] if mine < theirs else "You are tied at %d." % mine)
	return ("After this round" if left <= 0 else "After round %d" % Ring.MAX_ROUNDS) + ", whoever has more health wins. " + now
static func over_words(st: Dictionary) -> String:
	## Why it is over, in one line.
	var mine := maxi(0, int(st.hp[0])); var theirs := maxi(0, int(st.hp[1]))
	if mine > 0 and theirs > 0: return "That was round %d, and whoever has more health wins: you %d, them %d." % [Ring.MAX_ROUNDS, mine, theirs]
	return "After %d round%s, you have %d health and your opponent has %d." % [int(st.round), "" if int(st.round) == 1 else "s", mine, theirs]
func _draw_recap(x: float, right: float) -> void:
	## 0.94.0: what has been played, newest first, as small pictures along the top: the rival's ringed in red, yours in blue, this round's
	## brighter. Point at one to read the card.
	var c := table; recap_rects.clear()
	if played.is_empty() or right - x < 60.0: return
	var lw := _str(Vector2(x, 14), "Played", UIKit.PAPER, Rect2(x, 0, 40, 0), HORIZONTAL_ALIGNMENT_LEFT, F10, 14, 4); x += lw + 5.0
	var last_round := -1
	for k in range(played.size() - 1, -1, -1):
		var pl: Dictionary = played[k]
		if last_round >= 0 and int(pl.round) != last_round: x += 4.0         # a small gap between rounds
		if x + 16.0 > right: break
		last_round = int(pl.round)
		var r := Rect2(x, 2, 16, 16); var now: bool = int(pl.round) == int(s.round)
		var ring: Color = (THEIRS if int(pl.side) == 1 else MINE).darkened(0.0 if now else 0.45)
		c.draw_rect(r.grow(1), ring); c.draw_rect(r, Color("141019"))
		_chip_face(r, pl)
		if not now: c.draw_rect(r, Color(0.07, 0.05, 0.09, 0.35))
		recap_rects.append(r); icon_rects.append({"rect": r, "side": int(pl.side), "id": "", "kind": "played", "pl": pl})
		x += 19.0

func _chip_face(r: Rect2, pl: Dictionary) -> void:
	var c := table; var card: Dictionary = pl.card
	if _hidden(pl): c.draw_rect(r, Color("5a2a1a")); c.draw_rect(Rect2(r.position + Vector2(4, 3), Vector2(8, 10)), Color("b4643a")); c.draw_rect(Rect2(r.position + Vector2(5, 4), Vector2(6, 8)), Color("c58355")); return
	if Ring.is_spell(card):
		if not SpellFace.picture_crop(c, String(card.spell), r): SpellFace.icon_picture(c, String(card.spell), r)
	elif CardPic.has(String(card.sp)): CardPic.draw_crop(c, String(card.sp), int(card.v), r)
	else: DB.draw_creature(c, card.sp, int(card.v), 0, r, Color.WHITE, false, 1)

func _draw_reveal() -> void:
	## 1.7.0: the card the rival is about to play, held up full size beside the mat (a trap face down), and a line from it to where it goes.
	if reveal.is_empty() or phase == "over": return
	var c := table; var t: float = float(reveal.t); var k: float = ease(clampf(t / 0.28, 0.0, 1.0), 0.35)
	var from := Rect2(rv_hand_x - 12.0, 0, 24, 40); var r := Rect2(from.position.lerp(SHOWN.position, k).round(), from.size.lerp(SHOWN.size, k).round())
	var at: Array = reveal.get("at", []); var a := clampf((t - 0.3) / 0.25, 0.0, 1.0); var pulse := 0.5 + 0.5 * sin(tick * 5.0)
	if a > 0.0 and at.size() == 2 and int(at[0]) >= 0:
		var tr := slot_rect(int(at[0]), int(at[1])).grow(3.0 + pulse); var foe: bool = int(at[0]) == 0; var col := Color("ff8a6a") if foe else Color("ffe08a")
		c.draw_rect(tr, Color(col, 0.16 * a)); c.draw_rect(tr, Color(INK, 0.5 * a), false, 4.0); c.draw_rect(tr, Color(col, a), false, 2.0)
		var p0 := Vector2(SHOWN.position.x, SHOWN.position.y + 90.0); var p1 := Vector2(tr.end.x + 3.0, clampf(p0.y, tr.position.y + 12.0, tr.end.y - 12.0)) if p0.x > tr.end.x + 8.0 else tr.get_center(); _arrow(p0, p0.lerp(p1, a), col)
	c.draw_rect(Rect2(r.position + Vector2(3, 5), r.size), Color(0, 0, 0, 0.45))
	if bool(reveal.trap): _draw_back(r)
	elif r.size.x > 100.0: _draw_face(reveal.card, r)
	else: _draw_back(r)

func _draw_back(r: Rect2) -> void:
	## A card face down, at any size.
	var c := table; c.draw_rect(r.grow(1), P_INK); c.draw_rect(r, Color("871d29")); c.draw_rect(r.grow(-r.size.x * 0.05), Color("f3e8cc"), false, 1.0); c.draw_rect(r.grow(-r.size.x * 0.08), Color("c9973a"), false, 1.0)
	var m := r.get_center().round(); var q := roundf(r.size.x * 0.2)
	c.draw_colored_polygon(PackedVector2Array([m + Vector2(0, -q), m + Vector2(q * 0.75, 0), m + Vector2(0, q), m + Vector2(-q * 0.75, 0)]), Color("c9973a")); c.draw_colored_polygon(PackedVector2Array([m + Vector2(0, -q * 0.6), m + Vector2(q * 0.45, 0), m + Vector2(0, q * 0.6), m + Vector2(-q * 0.45, 0)]), Color("5a121c"))

func _draw_toast() -> void:
	## One line at a time, over the stands: what is going on, or what the card you hold is waiting for.
	var t := ""; var col := Color("ffe08a"); var taught := false
	var hi := _held()
	if hi >= 0:
		var card: Dictionary = s.hand[0][hi]; var cost := Ring.cost_of(s, 0, card); col = Color("fff6d0")
		if cost > int(s.spirit[0]): t = "Costs %d spirit. You have %d." % [cost, int(s.spirit[0])]; col = Color("ffb0a0")
		elif not Ring.is_spell(card): t = "Put it in an empty lane on your side." if (s.units[0] as Array).has(null) else "Your lanes are full."
		else:
			var d: Dictionary = Ring.SPELLS[card.spell]
			if Ring.targets(s, 0, card).is_empty(): t = Ring.can_cast(s, 0, hi, [-1, -1]) + "."; col = Color("ffb0a0")
			else: t = {"foe": "Aim it at an enemy creature.", "own": "Aim it at one of your creatures."}.get(String(d.on), "Drop it anywhere on the table." if dragging else "Click the table to play it.")
		if not dragging and col != Color("ffb0a0"): t += "  Right-click to put it back."
	elif not reveal.is_empty() and tell != "": t = tell; col = Color("fff6d0")
	elif round_r.has_point(mouse): t = ends_words(s); col = Color("fff6d0"); taught = true
	elif lesson() != "": t = lesson(); col = Color("fff6d0"); taught = true
	elif say_t > 0.0: t = say
	if t == "": return
	var a: float = 1.0 if hi >= 0 or taught or not reveal.is_empty() else clampf(say_t * 3.0, 0.0, 1.0)
	var ls := toast_lines(t); var bg := Color(0.08, 0.06, 0.1, 0.88 * a)
	if ls.size() == 1: _pill(Vector2(MID, MID_Y), t, Color(col, a), bg); return
	var tw := 0.0                                                       # 2.1.4: what is too long for the mat is told on two lines (its end went under the Fight button)
	for l in ls: tw = maxf(tw, DB.fonts[F10].get_string_size(String(l), HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x)
	var r := Rect2(roundf(MID - tw / 2.0 - 5.0), roundf(MID_Y - 6.5 * ls.size()), tw + 10.0, 13.0 * ls.size() + 1.0); table.draw_rect(r.grow(1), Color(INK, bg.a)); table.draw_rect(r, bg)
	for i in ls.size(): _str(Vector2(r.position.x + 5, r.position.y + 10.0 + 13.0 * i), String(ls[i]), Color(col, a), r.grow_individual(-4, 0, -4, 0), HORIZONTAL_ALIGNMENT_CENTER, F10, 16)
const TOAST_W := 330.0                 # the mat, between the stands and the Fight button
static func toast_lines(t: String) -> Array:
	## In one line if it fits, else a sentence on each, else wherever it breaks.
	var f: Font = DB.fonts[F10]; var wide := func(q: String) -> float: return f.get_string_size(q, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x
	if float(wide.call(t)) <= TOAST_W: return [t]
	var k := t.find(". ")
	if k > 0 and float(wide.call(t.left(k + 1))) <= TOAST_W and float(wide.call(t.substr(k + 2))) <= TOAST_W: return [t.left(k + 1), t.substr(k + 2)]
	return wrap_text(t, TOAST_W)

func _card_name(card: Dictionary) -> String: return Ring.name_of(card)      # 1.10.1: by its plain name: its rarity and traits are on the card

func _draw_tray() -> void:
	## Your side: your spirit on the left, what a fight would do beside Fight, and your hand along the near edge.
	var c := table
	if phase == "you": c.draw_rect(Rect2(HAND_X + 4, TRAY + 9, HAND_W - 8, 1), Color(1, 0.85, 0.4, 0.45 + 0.3 * sin(tick * 3.0)))
	var sr := SPIRIT_R
	_str(Vector2(sr.position.x + 8, sr.position.y + 15), "Spirit", Color("a8d4ff"), Rect2(sr.position.x + 6, 0, 60, 0), HORIZONTAL_ALIGNMENT_LEFT, F15, 16, 5)
	var sp := int(s.spirit[0]); var cap: int = maxi(sp, Ring.CAP); var inc := maxi(0, Ring.income(s, 0)); var next_at: int = mini(Ring.CAP, sp + inc)      # 0.91.0: banked spirit, out of ten, and what next round adds
	var nw := _str(Vector2(sr.position.x + 8, sr.position.y + 48), str(sp), Color.WHITE if sp > 0 else Color("8a8090"), Rect2(sr.position.x + 6, 0, 50, 0), HORIZONTAL_ALIGNMENT_LEFT, F20, 40, 8)
	_str(Vector2(sr.position.x + 13 + nw, sr.position.y + 33), "of %d" % cap, UIKit.PAPER, Rect2(sr.position.x + 11 + nw, 0, sr.end.x - sr.position.x - 15 - nw, 0), HORIZONTAL_ALIGNMENT_LEFT, F10, 16, 5)
	_str(Vector2(sr.position.x + 12 + nw, sr.position.y + 47), ("+%d next" % (next_at - sp)) if next_at > sp else "full", Color("a8c8ff") if next_at > sp else Color("ffe08a"), Rect2(sr.position.x + 10 + nw, 0, sr.end.x - sr.position.x - 14 - nw, 0), HORIZONTAL_ALIGNMENT_LEFT, F10, 14, 5)
	var hi := _held(); var spend := 0
	if hi >= 0: spend = Ring.cost_of(s, 0, s.hand[0][hi])
	var step: float = minf(11.0, 108.0 / maxf(1.0, cap))
	for i in cap:
		var pc := Vector2(sr.position.x + 12 + i * step, sr.position.y + 64); var full := i < sp; var going := full and i >= sp - spend and hi >= 0
		gem(c, pc, (Color("3b73c4") if not going else Color(0.52, 0.75, 0.98, 0.4 + 0.6 * absf(sin(tick * 6.0)))) if full else Color("36323e"), full and not going)      # 1.2.0: spirit is counted in cut crystals
		if not full and i < next_at: _pring(c, pc, 3.0, Color(0.6, 0.75, 1.0, 0.7))      # what next round brings
		if spend > sp and i >= sp and i < spend: _pring(c, pc, 4.0, Color("ff5a5a"))
	if b_card.visible: c.draw_style_box(UIKit.piece("paper_card", 5, 5, 5, 5, 0, 0, 0, 0), PICK_R); _str(Vector2(PICK_R.position.x, PICK_R.position.y + 15), "Pick one", UIKit.INK, PICK_R, HORIZONTAL_ALIGNMENT_CENTER, F15, 16)
	# above Fight: whose turn it is, or what a fight would do
	var fr := fore_rect() if phase != "busy" else Rect2(SIDE_X, MID_Y - 14.0, 130, 88)
	if reveal.is_empty() and phase == "busy": _draw_beat()
	elif reveal.is_empty() and phase != "over": c.draw_style_box(UIKit.piece("paper_card" if _preview().is_empty() else "paper_on", 5, 5, 5, 5, 0, 0, 0, 0), fr)
	if phase == "you":
		_str(Vector2(fr.position.x, fr.position.y + 11), "If you fight now", UIKit.INK_SOFT, fr, HORIZONTAL_ALIGNMENT_CENTER, F10, 13)
		for sd in 2:
			var lost := _hero_loss(sd); var cx: float = fr.position.x + 4 + sd * (fr.size.x - 8) / 2.0; var half := (fr.size.x - 8) / 2.0
			var who := "You" if sd == 0 else "Opponent"; var num := ("-%d" % lost) if lost > 0 else "0"
			_str(Vector2(cx, fr.end.y - 6), "%s %s" % [who, num], (Color("9c1f2b") if lost > 0 else UIKit.GREEN) if sd == 0 else (Color("9a4a08") if lost > 0 else UIKit.INK_SOFT), Rect2(cx, 0, half, 0), HORIZONTAL_ALIGNMENT_CENTER, F15, 16)
	# the hand
	var shown: int = s.hand[0].size() - hand_hide
	for i in shown:
		if i != hover_card and i != sel_card: _draw_card(i)
	for i in shown:
		if (i == hover_card or i == sel_card) and not (dragging and i == sel_card and not _aimed(i)): _draw_card(i)
	if dragging and hi >= 0 and not _aimed(hi):
		var hr := hand_rect(hi); c.draw_rect(hr, Color(1, 1, 1, 0.06)); c.draw_rect(hr, Color(1, 0.88, 0.5, 0.5), false, 1.0)
	if s.hand[0].is_empty(): _str(Vector2(HAND_X, TRAY + 50), "No cards in hand", Color("d1c5ad"), Rect2(HAND_X, 0, HAND_W, 0), HORIZONTAL_ALIGNMENT_CENTER)

func _short_name() -> String:
	if cfg.has("short"): return String(cfg.short)
	var nm := String(cfg.get("name", "Opponent")); var cut := nm.find(",")
	if cut > 0: nm = nm.left(cut)
	if nm.contains(" the "): nm = nm.get_slice(" the ", 0)
	elif nm.get_slice_count(" ") == 2 and not nm.begins_with("The "): nm = nm.get_slice(" ", 0)      # 1.7.0: by first name
	return nm if DB.fonts[F10].get_string_size(nm + "'s turn", HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x <= 92.0 else "Opponent"

func _stuck(hi: int) -> bool:
	## True when the card cannot be played anywhere right now (too dear, nothing to aim at, no empty lane).
	if hi < 0: return false
	var card: Dictionary = s.hand[0][hi]
	if Ring.cost_of(s, 0, card) > int(s.spirit[0]): return true
	return Ring.targets(s, 0, card).is_empty() if Ring.is_spell(card) else not (s.units[0] as Array).has(null)

func _aimed(hi: int) -> bool: return hi >= 0 and Ring.is_spell(s.hand[0][hi]) and String(Ring.SPELLS[s.hand[0][hi].spell].on) != ""

func _draw_held() -> void:
	## While a card is dragged: a spell aimed at a creature stays in the hand and an arrow runs from it to the pointer; any other card follows
	## the pointer, and once it is over a place it can go it gets out of the way (a creature is shown standing in the lane instead).
	var hi := _held()
	if not dragging or hi < 0: return
	var c := table; var ok := not aim.is_empty() and _why(hi, aim) == ""
	if _aimed(hi):
		var from := hand_rect(hi).get_center() + Vector2(0, -36); var to := mouse
		var col := Color("fff0a0") if ok else (Color("e0c8ff") if aim.is_empty() else Color("ff8a7a")); var pts := PackedVector2Array()
		for i in 17: pts.append(_arc_pt(from, to, 18.0, i / 16.0))
		c.draw_polyline(pts, Color(INK, 0.7), 5.0); c.draw_polyline(pts, col, 3.0)
		var dv := (pts[16] - pts[14]).normalized(); var nv := Vector2(-dv.y, dv.x)
		c.draw_colored_polygon(PackedVector2Array([to + dv * 3.0, to - dv * 9.0 + nv * 6.0, to - dv * 9.0 - nv * 6.0]), col)
		c.draw_arc(to, 5.0 + (1.5 * sin(tick * 8.0) if ok else 0.0), 0, TAU, 16, col, 1.5)
		return
	if ok and not Ring.is_spell(s.hand[0][hi]): return
	var r0 := hand_rect(hi)
	log_off = true
	if ok:                                                               # 0.92.0: over a place it can go, it is the small card (40 x 52), never a shrunk one
		var at := (mouse + Vector2(-20, -58)).round(); c.draw_rect(Rect2(at + Vector2(2, 3), Vector2(40, 52)), Color(0.05, 0.03, 0.08, 0.4))
		c.draw_set_transform(at); CardThumb.face(c, s.hand[0][hi], "card"); c.draw_set_transform(Vector2.ZERO)
	else: _draw_card(hi, Rect2((mouse + Vector2(-r0.size.x / 2.0, -r0.size.y - 4.0)).round(), r0.size))
	log_off = false

# ------------------------------------------------------------------ drawing: the card or creature under the pointer
func _tip_card() -> Dictionary:
	## 0.95.0: the card to show for the thing under the pointer, as the real card: {card, at ("hand", "unit", "icon"), live (a creature in play),
	## cap (a line said with it), cap_col}. Empty when there is no card to show (a rival's face-down trap, a waiting Banner, nothing).
	if not asking.is_empty(): return {"card": asking.of[ask_on][1], "at": "ask"} if ask_on >= 0 else {}
	if _held() >= 0 and (hover_card < 0 or dragging): return {}
	if hover_card >= 0 and hover_card < s.hand[0].size() and not dragging:
		var hc: Dictionary = s.hand[0][hover_card]; var cap := ""
		if phase == "you":
			var cost := Ring.cost_of(s, 0, hc)
			if cost > int(s.spirit[0]): cap = "It costs %d spirit. You have %d." % [cost, int(s.spirit[0])]
			elif Ring.is_spell(hc) and Ring.targets(s, 0, hc).is_empty(): cap = Ring.can_cast(s, 0, hover_card, [-1, -1]) + "."
		return {"card": hc, "at": "hand", "cap": cap, "cap_col": Color("ff9a8a")}
	if hover_unit != 0 and disp.has(hover_unit): return {"card": disp[hover_unit].card, "at": "unit", "live": disp[hover_unit]}
	if hover_icon.is_empty(): return {}
	var kind := String(hover_icon.kind)
	if kind == "played":
		var pl: Dictionary = hover_icon.pl
		if _hidden(pl): return {}
		return {"card": pl.card, "at": "icon", "cap": ("You" if int(pl.side) == 0 else String(cfg.get("name", "Your opponent")).get_slice(",", 0)) + " played it in round %d." % int(pl.round), "cap_col": MINE if int(pl.side) == 0 else THEIRS}
	if kind == "prep" or (kind == "trap" and int(hover_icon.side) == 1): return {}
	var cap2 := "A field: affects both players" if kind == "field" else ("Your trap, face down" if kind == "trap" else ("Your card, in play" if int(hover_icon.side) == 0 else "Your opponent's card, in play"))
	return {"card": Ring.spell_card(String(hover_icon.id)), "at": "icon", "cap": cap2, "cap_col": UIKit.DIM}

func _word_rows(card: Dictionary, not_: Array = []) -> Array:
	## 1.29.0: beside a card held up close: every word on it that has a meaning of its own, on the tag it has on the card, and what it does. (You could not get the pointer onto
	## the large card to ask.)
	var rows := []; var ws: Array = CardTip.meanings(card).filter(func(q): return not not_.has(q[0]))
	if not ws.is_empty(): rows.append(["head", "What the words mean" if ws.size() > 1 else "What the word means", PAPER, F15, 16])
	for q in ws: rows.append(["word", q[0], q[1], q[2], q[3]])
	return rows
func _effect_rows(card: Dictionary, live: Dictionary) -> Array:
	## 0.95.0: beside a creature's card, what is on it now that the card does not say: its numbers now, its gear, what it has gained, and its
	## state as small tags. Empty when it is just as printed.
	var rows := []; var st := Ring.stats(card); var hp := int(live.hp); var mx := int(live.get("max", st.hp)); var atk := int(live.get("atk", st.atk))
	var changed := hp != int(st.hp) or mx != int(st.hp) or atk != int(st.atk)
	var items := []
	if String(live.get("gear", "")) != "": items.append(["item", String(Ring.SPELL_ICON[live.gear]), String(Ring.SPELLS[live.gear].name), String(Ring.SPELLS[live.gear].text), Color("a8d8ff")])
	var silenced: bool = bool(live.get("mute", false))
	if not silenced:
		for k in Ring.KW_ORDER:
			if (live.get("kws", st.kw) as Array).has(k) and not (st.kw as Array).has(k): items.append(["item", String(Ring.KW_ICON.get(k, "star")), String(Ring.KW[k][0]), String(Ring.KW[k][1]), Color("c8e8a0")])
	var tags := []
	if silenced: tags.append(["mute", "Silenced"])
	if live.get("shield", false): tags.append(["shield", "Ward"])
	if int(live.get("poison", 0)) > 0: tags.append(["poison", "Poisoned" if int(live.poison) == 1 else "Poisoned: %d a round" % int(live.poison)])
	if int(live.get("chill", 0)) > 0: tags.append(["chill", "Chilled -2"])
	if live.get("stun", false): tags.append(["stun", "Stunned"])
	if live.get("rest", false): tags.append(["stun", "Resting"])
	if live.get("held") is String and String(live.held) != "": tags.append(["mute", "Holds %s" % String(live.held)])
	if live.get("haste", false): tags.append(["haste", "Attacks first"])
	if live.get("late", false): tags.append(["late", "Attacks last"])
	if live.get("twice", false): tags.append(["twice", "Attacks twice"])
	if not changed and items.is_empty() and tags.is_empty(): return rows
	rows.append(["head", "In play now", PAPER, F15, 16])
	rows.append(["stats", [["sword", str(atk)], ["heart", "%d/%d" % [maxi(0, hp), mx]]], Color.WHITE, F15, 16, ""])
	rows.append_array(items)
	if silenced: rows.append(["line", "Silenced: its keywords and its text do nothing.", Color("c8c0d0"), F10, 13])
	if not tags.is_empty(): rows.append(["tags", tags])
	return rows

func _tip_rows() -> Array:
	## What is said about the thing under the pointer, as rows: [kind, text, color, font, size] (kind "head", "line", "stats", "rule").
	## 0.95.0: only for what has no card to show (see _tip_card): a rival's face-down trap, a waiting Banner.
	var rows := []; var card = null; var live = null
	if _held() >= 0 and (hover_card < 0 or dragging): return rows          # while a card is being aimed, nothing is put in front of what it is aimed at
	var tc := _tip_card()
	if not tc.is_empty(): return _effect_rows(tc.card, tc.live) if tc.has("live") else rows
	if hover_card >= 0 and hover_card < s.hand[0].size() and not dragging: card = s.hand[0][hover_card]
	elif hover_unit != 0 and disp.has(hover_unit): live = disp[hover_unit]; card = live.card
	elif not hover_icon.is_empty() and String(hover_icon.kind) == "played":      # 0.94.0: a card on the played list
		var pl: Dictionary = hover_icon.pl; var who := ("You" if int(pl.side) == 0 else String(cfg.get("name", "Your opponent")).get_slice(",", 0)) + " played it in round %d." % int(pl.round)
		if _hidden(pl): rows.append(["head", "A trap, face down", THEIRS, F15, 16]); rows.append(["line", who, UIKit.DIM, F10, 13]); rows.append(["line", "It triggers as soon as its condition is met.", PAPER, F10, 13]); return rows
		card = pl.card; rows = _card_rows(card, null); rows.insert(1, ["line", who, MINE if int(pl.side) == 0 else THEIRS, F10, 13]); return rows
	elif not hover_icon.is_empty():
		var id := String(hover_icon.id)
		if String(hover_icon.kind) == "trap" and int(hover_icon.side) == 1:
			rows.append(["head", "A trap, face down", THEIRS, F15, 16]); rows.append(["line", "It triggers as soon as its condition is met. Dispel destroys it.", PAPER, F10, 16]); return rows
		rows.append(["head", String(Ring.SPELLS[id].name), SpellFace.col_of(id).lightened(0.45), F15, 16])
		if String(hover_icon.kind) == "prep": rows.append(["line", "Waiting: the next creature played here has +%d attack and +%d health." % [int(s.prep[int(hover_icon.side)]), int(s.prep[int(hover_icon.side)])], PAPER, F10, 16]); return rows      # 0.91.0
		rows.append(["line", ("Field: affects both players" if String(hover_icon.kind) == "field" else ("Your trap, face down" if String(hover_icon.kind) == "trap" else ("Yours" if int(hover_icon.side) == 0 else "Opponent's") + ", in play")), UIKit.DIM, F10, 13])
		rows.append(["line", String(Ring.SPELLS[id].text), PAPER, F10, 16]); return rows
	if card == null: return rows
	return _card_rows(card, live)

func _card_rows(card: Dictionary, live) -> Array:
	## What is said about one card: a creature in play (`live`), or a card in the hand or on the played list.
	var rows := []; var in_hand: bool = hover_card >= 0 and live == null
	if Ring.is_spell(card):
		var id2 := String(card.spell); var d: Dictionary = Ring.SPELLS[id2]
		rows.append(["head", String(d.name), SpellFace.col_of(id2).lightened(0.45), F15, 16, id2])
		rows.append(["line", "%s %s, %s. Costs %d spirit." % [String(DB.RARITY[Ring.rarity_of(id2)]), SpellFace.kind_words(id2).to_lower(), SpellFace.stay_words(id2), Ring.cost_of(s, 0, card)], UIKit.DIM, F10, 13])
		rows.append(["line", String(d.text), PAPER, F10, 16])
		if phase == "you" and in_hand:
			var cost := Ring.cost_of(s, 0, card)
			if cost > int(s.spirit[0]): rows.append(["line", "You have %d spirit." % int(s.spirit[0]), Color("ff9a8a"), F10, 13])
			elif Ring.targets(s, 0, card).is_empty(): rows.append(["line", Ring.can_cast(s, 0, hover_card, [-1, -1]) + ".", Color("ff9a8a"), F10, 13])
		return rows
	var st := Ring.stats(card); rows.append(["head", Ring.name_of(card), DB.RARITY_COL[int(card.v)].lightened(0.4), F15, 16, "", String(st.el)])
	# 0.94.0: the panel is read at a glance: its numbers, then one short entry per thing it does, each with its mark and a name, then what is on it now as small tags
	if live != null: rows.append(["stats", [["sword", str(int(live.get("atk", st.atk)))], ["heart", "%d/%d" % [maxi(0, int(live.hp)), int(live.get("max", st.hp))]], ["boot", str(st.spd)]], Color.WHITE, F15, 16])
	else: rows.append(["stats", [["mana", str(st.cost)], ["sword", str(st.atk)], ["heart", str(st.hp)], ["boot", str(st.spd)]], Color.WHITE, F15, 16])
	var kws: Array = live.get("kws", st.kw) if live != null else st.kw
	var silenced: bool = live != null and bool(live.get("mute", false))
	if not silenced:
		if String(st.text) != "": rows.append(["line", String(st.text), PAPER, F10, 16])
		for k in Ring.KW_ORDER:
			if kws.has(k): rows.append(["item", String(Ring.KW_ICON.get(k, "star")), String(Ring.KW[k][0]), String(Ring.KW[k][1]), Color("c8e8a0")])
	if live != null:
		if String(live.get("gear", "")) != "": rows.append(["item", String(Ring.SPELL_ICON[live.gear]), String(Ring.SPELLS[live.gear].name), String(Ring.SPELLS[live.gear].text), Color("a8d8ff")])
		var tags := []
		if silenced: tags.append(["mute", "Silenced"])
		if live.get("shield", false): tags.append(["shield", "Ward"])
		if int(live.get("poison", 0)) > 0: tags.append(["poison", "Poisoned" if int(live.poison) == 1 else "Poisoned: %d a round" % int(live.poison)])
		if int(live.get("chill", 0)) > 0: tags.append(["chill", "Chilled -2"])
		if live.get("stun", false): tags.append(["stun", "Stunned"])
		if live.get("rest", false): tags.append(["stun", "Resting"])
		if live.get("haste", false): tags.append(["haste", "Attacks first"])
		if live.get("late", false): tags.append(["late", "Attacks last"])
		if live.get("twice", false): tags.append(["twice", "Attacks twice"])
		if not tags.is_empty(): rows.append(["tags", tags])
	elif phase == "you" and in_hand and Ring.cost_of(s, 0, card) > int(s.spirit[0]): rows.append(["line", "You have %d spirit." % int(s.spirit[0]), Color("ff9a8a"), F10, 13])
	return rows

const TIP_W := 200.0
const TAG_COL := {"mute": Color("4a4654"), "shield": Color("2c4a7a"), "poison": Color("4a2380"), "chill": Color("1d4a80"), "stun": Color("7a5420"), "haste": Color("685620"), "late": Color("1f3d66"), "twice": Color("6a1c1c")}

const ITEM_IND := 19.0
func _row_lines(row: Array) -> Array:
	match String(row[0]):
		"line": return wrap_text(String(row[1]), TIP_W - 12.0, String(row[3]), int(row[4]))
		"item":                                                          # 0.94.0: [mark, name, text]; the text sits beside the name when it fits on that line, else under it
			var room := TIP_W - 12.0 - ITEM_IND; var lw: float = DB.fonts[F10].get_string_size(String(row[2]), HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x
			var tw: float = DB.fonts[F10].get_string_size(String(row[3]), HORIZONTAL_ALIGNMENT_LEFT, -1, 13).x
			if lw + 6.0 + tw <= room: return ["@inline"]
			return wrap_text(String(row[3]), room, F10, 13)
		"word": return wrap_text(String(row[2]), TIP_W - 12.0, F10, 16)
		"tags": return _tag_spots(row[1])
	return [""]
func _tag_spots(tags: Array) -> Array:
	## Where each small status tag goes: [x, y, w] from the panel's inner left, flowing onto a second line if need be.
	var out := []; var x := 0.0; var y := 0.0
	for tg in tags:
		var w: float = DB.fonts[F10].get_string_size(String(tg[1]), HORIZONTAL_ALIGNMENT_LEFT, -1, 13).x + 10.0
		if x > 0.0 and x + w > TIP_W - 12.0: x = 0.0; y += 15.0
		out.append([x, y, w]); x += w + 3.0
	return out
func _row_h(row: Array, line_n: int, lines := []) -> float:
	match String(row[0]):
		"head": return 15.0
		"stats": return 16.0
		"rule": return 5.0
		"item": return 17.0 if (lines.size() == 1 and String(lines[0]) == "@inline") else 15.0 + line_n * 11.0 + 3.0
		"word": return 16.0 + line_n * 12.0 + 4.0
		"tags": return (float(lines[-1][1]) if not lines.is_empty() else 0.0) + 17.0
	return line_n * (12.0 if int(row[4]) <= 13 else 13.0) + 2.0

var card_rect := Rect2()   # 0.95.0: where the full-size card under the pointer was drawn (for the tests)
func _draw_tip() -> void:
	tip_rect = Rect2(); card_rect = Rect2()
	if s.is_empty() or help or phase == "over": return
	var tc := _tip_card()
	if not tc.is_empty(): _draw_card_tip(tc); return
	var rows := _tip_rows()
	if rows.is_empty(): return
	var lines := []; var h := _rows_h(rows, lines)
	var x := 0.0; var y := 0.0
	var ir: Rect2 = hover_icon.rect; x = ir.get_center().x - TIP_W / 2.0; y = (ir.position.y - 4.0 - h) if ir.position.y > 60 else ir.end.y + 4.0
	x = clampf(x, 4.0, TW - 4.0 - TIP_W); y = clampf(y, 22.0, TH - 4.0 - h)
	_draw_rows(rows, lines, Rect2(roundf(x), roundf(y), TIP_W, ceilf(h)))

func _rows_h(rows: Array, lines: Array) -> float:
	var h := 8.0
	for row in rows: var ls := _row_lines(row); lines.append(ls); h += _row_h(row, ls.size(), ls)
	return h

func _draw_card_tip(tc: Dictionary) -> void:
	## 0.95.0: the real card, full size, by the thing pointed at; for a creature in play, what is on it now in a small panel beside the card.
	var cw := float(CardView.W); var ch := float(CardView.H); var x := 0.0; var y := 0.0; var side := 0
	match String(tc.at):
		"hand": var hr := hand_rect(hover_card); x = hr.get_center().x - cw / 2.0; y = TH - 4.0 - ch
		"ask": x = SHOWN.position.x + 1.0; y = 68.0
		"unit":
			var d: Dictionary = tc.live; side = 0 if int(d.lane) < 2 else 1; var ur := slot_rect(int(d.side), int(d.lane))      # beside the card: to its right, or to its left in the last lane
			x = ur.end.x + 22.0 if side == 0 else ur.position.x - 4.0 - cw; y = ur.get_center().y - ch / 2.0
		_: var ir: Rect2 = hover_icon.rect; x = ir.get_center().x - cw / 2.0; y = (ir.position.y - 4.0 - ch) if ir.position.y > 60 else ir.end.y + 4.0
	var rows: Array = _effect_rows(tc.card, tc.live) if tc.has("live") else []; rows.append_array(_word_rows(tc.card, rows.filter(func(q): return q[0] == "item").map(func(q): return q[2]))); var lines := []; var ph := _rows_h(rows, lines) if not rows.is_empty() else 0.0
	var pw := TIP_W if not rows.is_empty() else 0.0
	if String(tc.at) == "unit" and pw > 0.0:                         # the card and its panel side by side, the panel away from the creature
		if side == 0: x = clampf(x, 4.0, TW - 8.0 - cw - pw)
		else: x = clampf(x, 8.0 + pw, TW - 4.0 - cw)
	x = roundf(clampf(x, 4.0, TW - 4.0 - cw)); y = roundf(clampf(y, 22.0, TH - 4.0 - ch))
	var r := Rect2(x, y, cw, ch); card_rect = r; tip_rect = r
	_draw_face(tc.card, r)
	var cap := String(tc.get("cap", ""))
	if cap != "":                                                    # a line said with it, on a dark band across the card's foot
		var ls := wrap_text(cap, cw - 10.0, F10, 13); var bh := 4.0 + ls.size() * 11.0; var by := r.end.y - bh - 3.0      # under the card if there is room, else over it, else across its foot
		if r.end.y + 3.0 + bh <= TH - 2.0: by = r.end.y + 3.0
		elif r.position.y - 3.0 - bh >= 22.0: by = r.position.y - 3.0 - bh
		var br := Rect2(r.position.x, by, cw, bh); tip_rect = tip_rect.merge(br)
		table.draw_rect(br, Color(0.06, 0.04, 0.08, 0.92)); table.draw_rect(Rect2(br.position, Vector2(cw, 1)), Color(tc.cap_col, 0.7))
		for k in ls.size(): _str(Vector2(br.position.x + 5, br.position.y + 11 + k * 11), String(ls[k]), tc.cap_col, Rect2(br.position.x + 5, 0, cw - 10, 0), HORIZONTAL_ALIGNMENT_CENTER, F10, 13)
	if pw > 0.0:
		var px := r.end.x + 4.0 if (side == 0 or String(tc.at) != "unit") else r.position.x - 4.0 - pw
		if px + pw > TW - 4.0: px = r.position.x - 4.0 - pw
		var pr := Rect2(roundf(px), r.position.y, pw, ceilf(ph))
		_draw_rows(rows, lines, pr); tip_rect = r.merge(pr)

func _draw_rows(rows: Array, lines: Array, r: Rect2) -> void:
	## A panel of rows (see _tip_rows) in r.
	var c := table
	if r.size.y > TH - 26.0: spill.append("tip")
	if tip_rect.size.x <= 0.0: tip_rect = r
	c.draw_style_box(UIKit.soft(Color(0.07, 0.05, 0.09, 0.97), Color("6a5a7a"), 4, 0, 0, 0.5), r)
	var cy := r.position.y + 4.0
	for k in rows.size():
		var row: Array = rows[k]; var box := Rect2(r.position.x + 6, 0, TIP_W - 12, 0)
		match String(row[0]):
			"head":
				var room := TIP_W - 12.0
				if row.size() > 6 and String(row[6]) != "": c.draw_texture(DB.icon("el_" + String(row[6])), Vector2(r.end.x - 20, cy - 2)); room -= 18.0
				if row.size() > 5 and String(row[5]) != "": SpellFace.gem(c, Vector2(r.end.x - 11, cy + 6), String(row[5]), 3.0); room -= 14.0
				_str(Vector2(box.position.x, cy + 12), String(row[1]), row[2], Rect2(box.position.x, 0, room, 0), HORIZONTAL_ALIGNMENT_LEFT, F15, 16, 0, 12); cy += 15.0
			"stats":
				var sx := box.position.x
				for st in row[1]:
					c.draw_texture(DB.icon(String(st[0])), Vector2(sx, cy - 1)); sx += 17.0
					sx += _str(Vector2(sx, cy + 11), String(st[1]), Color.WHITE, Rect2(sx, 0, box.end.x - sx, 0), HORIZONTAL_ALIGNMENT_LEFT, F15, 16) + 8.0
				cy += 16.0
				c.draw_rect(Rect2(box.position.x, cy - 1, box.size.x, 1), Color("3a3048"))
			"rule": c.draw_rect(Rect2(box.position.x, cy + 2, box.size.x, 1), Color("3a3048")); cy += 5.0
			"item":
				var ib := Rect2(box.position.x, cy, 16, 16); c.draw_rect(ib.grow(1), Color("141019")); c.draw_rect(ib, Color("2b2536")); c.draw_texture(DB.icon(String(row[1])), ib.position)
				var lx := box.position.x + ITEM_IND; var lw2 := _str(Vector2(lx, cy + 12), String(row[2]), row[4], Rect2(lx, 0, box.end.x - lx, 0), HORIZONTAL_ALIGNMENT_LEFT, F10, 16)
				if lines[k].size() == 1 and String(lines[k][0]) == "@inline":
					_str(Vector2(lx + lw2 + 6.0, cy + 12), String(row[3]), PAPER, Rect2(lx + lw2 + 6.0, 0, box.end.x - lx - lw2 - 6.0, 0), HORIZONTAL_ALIGNMENT_LEFT, F10, 13); cy += 17.0
				else:
					cy += 15.0
					for ln in lines[k]: _str(Vector2(lx, cy + 9), String(ln), PAPER, Rect2(lx, 0, box.end.x - lx, 0), HORIZONTAL_ALIGNMENT_LEFT, F10, 13); cy += 11.0
					cy += 3.0
			"word":
				CardTag.paint(c, Rect2(box.position.x, cy, CardTag.width(DB.fonts[F10], String(row[1]), String(row[4]) != "", 16), CardTag.H + 1.0), String(row[1]), String(row[3]), String(row[4])); cy += 16.0
				for ln in lines[k]: _str(Vector2(box.position.x, cy + 10), String(ln), PAPER, box, HORIZONTAL_ALIGNMENT_LEFT, F10, 16); cy += 12.0
				cy += 4.0
			"tags":
				cy += 1.0
				for q in (row[1] as Array).size():
					var sp2: Array = lines[k][q]; var tg: Array = row[1][q]; var tr2 := Rect2(box.position.x + float(sp2[0]), cy + float(sp2[1]), float(sp2[2]), 13)
					c.draw_rect(tr2.grow(1), Color("141019")); c.draw_rect(tr2, TAG_COL.get(String(tg[0]), Color("3a3048"))); c.draw_rect(Rect2(tr2.position, Vector2(tr2.size.x, 1)), Color(1, 1, 1, 0.18))
					_str(Vector2(tr2.position.x, tr2.position.y + 10), String(tg[1]), PAPER, tr2, HORIZONTAL_ALIGNMENT_CENTER, F10, 13)
				cy += float(lines[k][-1][1]) + 16.0
			_:
				var lh := 12.0 if int(row[4]) <= 13 else 13.0
				for ln in lines[k]: _str(Vector2(box.position.x, cy + lh - 2.0), String(ln), row[2], box, HORIZONTAL_ALIGNMENT_LEFT, String(row[3]), int(row[4])); cy += lh
				cy += 2.0

const RULES := ["At the start of each round you draw until you have 4 cards, and you gain 2 spirit. Then pick one: another card, or 1 more spirit now and 1 less next round.",
	"Play cards with your spirit, then press Fight. You keep the spirit you do not spend, up to 10.",
	"Drag a card into place, or click it and then click where it goes. Right-click to put it back. Undo takes back everything from this round.",
	"Your cards are along the bottom, and your opponent's are along the top. Creatures go in the empty lanes on your side. Each round, every creature attacks once, in the order the small numbers show.",
	"It hits the creature facing it. If that lane is empty, it hits your opponent.",
	"Spells are used once. Utility cards stay in play or give cards and spirit. Traps are placed face down. Gear goes on a creature. A field affects both players.",
	"Dead creatures and used cards are gone for the rest of the match. Each player has %d health, and the first to reach zero loses. If nobody has after round %r, whoever has more health wins.",
	"What makes a creature special is written on its card. A word on a colored tag, such as Guard or Flying, means the same on every card.",
	"Hover over anything to read about it."]

func _draw_help() -> void:
	## How to play, over the whole table: the lines are measured, and set smaller if they would not all fit.
	var c := table; var hr := Rect2(40, 34, TW - 80, TH - 60); c.draw_rect(Rect2(0, TOP, TW, TH - TOP), Color(0.04, 0.03, 0.06, 0.5)); c.draw_style_box(UIKit.shell_box("navy"), hr.grow(8)); c.draw_style_box(UIKit.paper_box(), hr)
	_str(Vector2(hr.position.x, hr.position.y + 20), "How to play the Ring", UIKit.INK, hr, HORIZONTAL_ALIGNMENT_CENTER, F15, 20)
	var size := 16; var lh := 13.0; var sets := []
	while size >= 12:
		sets = []; var tot := 0.0
		for rule in RULES: var ls := wrap_text(String(rule).replace("%d", str(Ring.HEALTH)).replace("%r", str(Ring.MAX_ROUNDS)), hr.size.x - 40.0, F10, size); sets.append(ls); tot += ls.size() * lh + 5.0
		if tot <= hr.size.y - 50.0: break
		size -= 1; lh -= 0.5
	var y := hr.position.y + 40.0
	for ls in sets:
		c.draw_circle(Vector2(hr.position.x + 15, y - 4), 2.0, UIKit.RED)
		for ln in ls: _str(Vector2(hr.position.x + 24, y), String(ln), UIKit.INK, Rect2(hr.position.x + 24, 0, hr.size.x - 36, 0), HORIZONTAL_ALIGNMENT_LEFT, F10, size); y += lh
		y += 5.0
	if y - lh > hr.end.y - 16.0 and not log_off: spill.append("help")
	_str(Vector2(hr.position.x, hr.end.y - 6), "Click anywhere to close", UIKit.INK_SOFT, hr, HORIZONTAL_ALIGNMENT_CENTER, F10, 13)

# ------------------------------------------------------------------ drawing: all of it
func _draw_table() -> void:
	## The table, under the effects: the arena, the heroes, where a held card can go, the creatures and who strikes when.
	if s.is_empty(): return
	var c := table; drawn.clear()
	c.draw_rect(Rect2(0, 0, TW, TH), UIKit.NIGHT)
	c.draw_set_transform(shake_off.round())
	_draw_arena(); _draw_heroes(); _draw_targets()
	var ids := disp.keys(); ids.sort_custom(func(a, b): return absf(float(disp[a].ox)) + absf(float(disp[a].get("oy", 0.0))) < absf(float(disp[b].ox)) + absf(float(disp[b].get("oy", 0.0))))      # a card that is striking is drawn over the rest
	for id in ids: _draw_unit(disp[id])
	_draw_order()
	c.draw_set_transform(Vector2.ZERO)

func _draw_fx_layer() -> void:
	## 0.92.0: every effect, drawn into the table's own-size picture (fx_view).
	if s.is_empty(): return
	sheets.begin()
	for e in fx: _draw_fx(e)
	sheets.finish()

func _draw_upper() -> void:
	## Over the effects: the numbers that pop up, what a held card would do, the rival's row, the tray and the hand, the tips. The drawing
	## helpers draw on `table`; it points at this layer while it draws.
	if s.is_empty(): return
	var base := table; table = upper
	var c := table
	c.draw_set_transform(shake_off.round())
	for p in pops:
		if float(p.t) < 0.0: continue
		var a: float = clampf(1.2 - p.t * 1.3, 0.0, 1.0); var big: bool = p.get("big", false); var sz := 32 if big else 16; var fn := F15 if big else F10
		var tw: float = DB.fonts[fn].get_string_size(String(p.text), HORIZONTAL_ALIGNMENT_LEFT, -1, sz).x      # 0.87.0: centered on where it happened, but never off the table
		_str(Vector2(float(p.pos.x) - tw / 2.0, maxf(float(p.pos.y) - p.t * 26.0, TOP + (26.0 if big else 13.0))), String(p.text), Color(p.col, a), Rect2(4, 0, TW - 8, 0), HORIZONTAL_ALIGNMENT_LEFT, fn, sz, 3)
	_draw_preview()
	c.draw_set_transform(Vector2.ZERO)
	_draw_top(); _draw_toast()
	if banner_t > 0.0:
		var ba := clampf(minf(banner_t, banner_d - banner_t) * 6.0, 0.0, 1.0)
		var bw: float = maxf(170.0, DB.fonts[F15].get_string_size(banner, HORIZONTAL_ALIGNMENT_LEFT, -1, 24).x + 70.0) * (0.55 + 0.45 * ba); var br := Rect2(roundf(MID - bw / 2.0), MID_Y - 18, roundf(bw), 34)      # 1.7.0: a ribbon unrolled over the strap
		c.draw_set_transform(Vector2(0, 0)); var bs := UIKit.piece("ribbon_wide", 20, 8, 20, 8, 0, 0, 0, 0).duplicate() as StyleBoxTexture; bs.modulate_color = Color(1, 1, 1, ba); c.draw_style_box(bs, br)
		_str(Vector2(br.position.x, MID_Y + 6), banner, Color(Color("fff6d0"), ba), br.grow(-16), HORIZONTAL_ALIGNMENT_CENTER, F15, 24, 5)
	_draw_tray(); _draw_reveal(); _draw_held()
	if help: _draw_help()
	if not asking.is_empty(): _draw_ask()
	if phase == "over":
		var o := over_r; c.draw_rect(Rect2(0, TOP, TW, TH - TOP), Color(0.04, 0.03, 0.06, 0.55)); c.draw_style_box(UIKit.shell_box("navy"), o.grow(8)); c.draw_style_box(UIKit.paper_box(), o)
		var w := Ring.winner(s); var rc := Color("9a5a08") if w == 0 else (Color("9c1f2b") if w == 1 else UIKit.INK)
		_str(Vector2(o.position.x, o.position.y + 36), result, rc, o.grow(-10), HORIZONTAL_ALIGNMENT_CENTER, F15, 36, 0, 20)
		_str(Vector2(o.position.x, o.position.y + 52), over_words(s), UIKit.INK_SOFT, o.grow(-10), HORIZONTAL_ALIGNMENT_CENTER, F10, 14)
		c.draw_rect(Rect2(o.position.x + 60, o.position.y + 58, o.size.x - 120, 1), UIKit.LINE)
		var y2 := o.position.y + 74.0
		for line in rewards:
			for ln in wrap_text(String(line), o.size.x - 24.0, F10, 16): _str(Vector2(o.position.x, y2), String(ln), UIKit.INK, o.grow(-12), HORIZONTAL_ALIGNMENT_CENTER); y2 += 13.0
	table = base
