class_name MorningWindow
extends GameWindow
## 1.26.0: the start of a day: breakfast on the kitchen table, a list of what the shop is running low on, and what to do next. One idea can be pinned to the
## note at the left. It comes up by itself once a day for everybody who plays (HUD._morning), and any time from the Today page of the shop menu. Morning works
## out what it says; the page is painted by art_src/art380_morning.py.
const ROWS := 7                  # as many things that are low as the list has room for
var said := []                   # the ideas as they stood when it was opened: they do not change places while they are being read
func cover() -> String: return "green"
func _init(h) -> void:
	hud = h; var early := G.hour() < 12.0 and G.hour() >= DB.DAY_START; frame("Good morning" if early else "What to do next", 632, 352); said = Morning.ideas(); rebuild()

func refresh() -> void:
	sub_label.text = "%s, day %d" % [G.day_name(), int(G.state.day)] + (".  The shop is closed until Monday." if G.weekend() else ".  No customers today.%s" % (" Your staff still work." if not G.state.crew.is_empty() else "") if _shut() else "")
	var st := Desk.page(self, "morning"); _low(st); _next(st)
static func _shut() -> bool: return G.shut_today() or (G.shop_hours() and not G.state.get("shop_open", false))
func _door(st: Control) -> void:
	## 2.2.2: whether customers come in today: at 2 as always, or not at all. The staff work either way.
	var early := G.before_open(); var x := 313.0; Desk.words(st, "Your shop", Vector2(254, 278), 54, "LightStrong", 15)
	for q in [[false, "%s %s" % ["Opens at" if early else "Open until", G.clock_text(DB.SHOP_OPEN if early else DB.SHOP_CLOSE).replace(":00", "")], "Customers come in from %s to %s." % [G.clock_text(DB.SHOP_OPEN), G.clock_text(DB.SHOP_CLOSE)]], [true, "Closed today", "No customers come in today. Your staff work as always."]]:
		var on: bool = q[0]; var why := G.shut_why() if on else ""; var b := UIKit.button(String(q[1]), func(): hud.world.town.set_shut(on, true); rebuild(), "Pill"); b.toggle_mode = true; b.set_pressed_no_signal(_shut() == on); b.disabled = why != ""; b.tooltip_text = why if why != "" else String(q[2]); b.name = "Shut" if on else "Opens"; Desk.put(st, b, Vector2(x, 276), Vector2(88, 21)); x += 91.0
func _low(st: Control) -> void:
	var l := Morning.low(); var s := Desk.sheet(st, "note", Vector2(12, 9), Vector2(226, 208), "red"); Desk.words(s, "Running low", Vector2(13, 7), 150, "Title", 18); Desk.rule(s, Vector2(12, 28), 202)
	if l.is_empty(): Desk.icon(s, "check", Vector2(12, 36)); Desk.text(s, "Nothing is running low. Your shop has what it needs for today.", Vector2(33, 35), 178, "", 14); return
	for i in mini(l.size(), ROWS):
		var r: Dictionary = l[i]; var y := 32.0 + i * 25.0; Desk.icon(s, String(r.icon), Vector2(12, y + 3)); Desk.words(s, String(r.name), Vector2(33, y - 1), 128, "Strong", 14); Desk.words(s, String(r.n), Vector2(160, y - 1), 54, "Red" if r.bad else "Strong", 14, HORIZONTAL_ALIGNMENT_RIGHT); Desk.words(s, String(r.says), Vector2(33, y + 11), 181, "Soft", 12)
func _next(st: Control) -> void:
	var top := Desk.sheet(st, "note_kraft", Vector2(251, 9), Vector2(347, 29), ""); var goal := G.goal_now(hud.world.town.queue.size() if hud != null and hud.world != null and hud.world.town != null else 0)
	Desk.icon(top, "star", Vector2(8, 7)); Desk.words(top, "Main goal", Vector2(27, 6), 60, "Strong", 14); Desk.words(top, goal if goal != "" else "All done. The rest is up to you.", Vector2(84, 7), 255, "", 13)
	var mine := Morning.pin(); var rows: Array = said.filter(func(d): return String(d.id) != String(mine.get("id", "")))
	if not mine.is_empty(): rows.push_front(mine)
	rows = rows.slice(0, Morning.MOST)
	for i in rows.size(): _idea(st, rows[i], Vector2(251, 45 + i * 45), not mine.is_empty() and i == 0)
	if rows.is_empty(): var no := Desk.sheet(st, "note", Vector2(251, 45), Vector2(347, 42), ""); Desk.text(no, "Everything is in order. Today is yours: sell some cards, or see what is down there.", Vector2(12, 6), 322, "", 14, 2)
	if G.weekend():                                                    # 2.1.0
		var sk := Desk.key(st, "Skip to Monday", func(): var ww = hud.world; hud.close_window(false); ww.skip_weekend(), Vector2(-117, 274), Vector2(100, 25), "", "Only the host can skip ahead." if Net.client() else "", "Sleep through the rest of the weekend."); sk.name = "Skip"
	elif G.before_open() or G.shop_hours(): _door(st)
	else: Desk.words(st, "Pin one to keep it on the left of your screen." if mine.is_empty() else "Your pinned task stays on the left of your screen until it's done.", Vector2(254, 278), 236, "Light", 13)
	var b := Desk.key(st, "Start the day" if G.before_open() or (G.weekend() and G.hour() < 12.0) else "Close", func(): hud.close_window(), Vector2(-11, 274), Vector2(100, 25), "Primary"); b.name = "Start"
func _idea(st: Control, d: Dictionary, at: Vector2, on: bool) -> void:
	## One idea on a paper of its own: its picture, what to do, why, and the key that pins it.
	var s := Desk.sheet(st, "note_mint" if on else "note_photo", at, Vector2(347, 42), ""); s.name = "Idea_" + String(d.id).replace(":", "_").replace(".", "_"); var big := UIKit.sprite("ups24", String(d.icon))
	if big != null: Desk.pic(s, big, Vector2(8, 9))
	else: Desk.put(s, UIKit.big_icon(String(d.icon), 24), Vector2(8, 9))
	if on: Desk.pic(s, UIKit.kit("pin_red"), Vector2(3, -2))
	Desk.words(s, String(d.title), Vector2(39, 2), 236, "Strong", 15)
	if on and Morning.words(d) != "": Desk.bar(s, Morning.share(d), Vector2(40, 27), 176, 7); Desk.words(s, Morning.words(d), Vector2(220, 21), 56, "Strong", 13)
	else: Desk.text(s, String(d.why), Vector2(39, 17), 240, "Soft", 12, 2)
	Desk.key(s, "Unpin" if on else "Pin", func(): _pin(d, on), Vector2(-9, 11), Vector2(52, 20), "Small", "", "Take it off the left of your screen." if on else "Keeps it on the left of your screen until it's done.").name = "Pin"
func _pin(d: Dictionary, on: bool) -> void:
	if on: Morning.take_down(); Sfx.play("paper", 0.6)
	else: Morning.pin_up(d); Sfx.play("place", 0.6)
	rebuild()
