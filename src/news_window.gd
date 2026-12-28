class_name NewsWindow
extends GameWindow
## 1.26.0: for a save from before: what is different in the shop now, said once when it is opened (Game._shop380 leaves what it changed in state.news380).
func cover() -> String: return "green"
func _init(h) -> void: hud = h; frame("What's new in your shop", 632, 352); rebuild()
static func lines(news: Dictionary) -> Array:
	## [[icon, title, what it means], ...]
	var gone: Array = news.get("leave", []); var staff := "You can have three people on staff at a time."
	if not gone.is_empty(): staff += " %s on leave. You can call them back when there is room." % ("%s is" % String(gone[0]) if gone.size() == 1 else ("%s and %s are" % [gone[0], gone[1]] if gone.size() == 2 else "%d of yours are" % gone.size()))
	if bool(news.get("rooms", false)): staff += " One Staff Lockers and one Staff Room are enough now, so the cost of the others is back in your shop."
	return [["clock", "Open from 2 pm to 8 pm", "The shop opens and closes by itself. As many customers come in as before. Use the morning to print cards, or go out."],
		["essence", "Essence teaches you cards", "4 Common, 2 Uncommon, or 1 Rare or better essence teaches you a new card. After that you can print it as often as you like, for paper and ink. You already know every card you have printed before."],
		["gold", "Customers have budgets", "Most have a little to spend and a few have a lot, so expensive cards take longer to sell. Put out something for everyone."],
		["booster", "Booster packs", "You need to know 8 Commons and 3 Rares to make them, and every card in a pack is different. Each new Rare you learn makes your packs worth more."],
		["wages", "Three people on staff", staff], ["star", "Every morning", "You'll see what is running low and what to do next. Pin a task to keep it on the left of your screen."]]
func refresh() -> void:
	var st := Desk.page(self, "morning"); var s := Desk.sheet(st, "note", Vector2(12, 8), Vector2(586, 210), "red"); var y := 8.0; var x := 12.0; var i := 0
	for l in lines(G.state.news380 if G.state.get("news380") is Dictionary else {}):
		x = 12.0 + (i % 2) * 290.0; y = 9.0 + (i / 2) * 66.0; i += 1; var big := UIKit.sprite("ups24", String(l[0]))
		if big != null: Desk.pic(s, big, Vector2(x, y + 3))
		else: Desk.put(s, UIKit.big_icon(String(l[0]), 24), Vector2(x, y + 3))
		Desk.words(s, String(l[1]), Vector2(x + 31, y - 1), 240, "Strong", 15); Desk.text(s, String(l[2]), Vector2(x + 31, y + 15), 244, "Soft", 12, 4)
	Desk.key(st, "Got it", func(): hud.close_window(), Vector2(-11, 274), Vector2(100, 25), "Primary").name = "Start"
