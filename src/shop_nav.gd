class_name ShopNav
## 0.77.0: one set of tabs for everything about running the shop. They sit in the title band of the shop's own pages (Today, Marketing,
## Production, Grow), of the Staff screen and of Operations, which are all the same size and stand in the same place: moving between
## them reads as turning a page, and there is always a way back. A tab says how many things on its page are waiting for you.
const TABS := ["Today", "Staff", "Customers", "Marketing", "Production", "Grow", "Operations"]
const TIP := {"Today": "What needs your attention  (H)", "Staff": "Jobs, wages and promotions", "Customers": "The people you know by name", "Marketing": "How to bring more people in",
	"Production": "Every step of making a card", "Grow": "Shop size, sign and projects", "Operations": "City buildings, deliveries, contracts"}

static func waiting(t: String) -> int:
	## How many things on that page want doing.
	match t:
		"Staff": return G.state.crew.filter(func(h): return String(h.get("post", "")) == "").size() + G.bare_stations() + Crew.waiting() + Crew.unpaid().size()
		"Operations": return G.crates().size()
	return 0

const ICON := {"Today": "house", "Staff": "staff", "Customers": "heart", "Marketing": "star", "Production": "deck", "Grow": "hammer", "Operations": "map"}

static func add(head: HBoxContainer, hud, cur: String) -> void:
	## 0.90.0: the tabs stand in the window's own tab row, with Q and E at either end (see GameWindow.add_tab).
	var n: Node = head
	while n != null and not (n is GameWindow): n = n.get_parent()
	var win: GameWindow = n
	for t in TABS:
		var b: Button = win.add_tab(t, func(): go(hud, t), "", "H" if t == "Today" else "")
		b.tooltip_text = String(TIP[t])
	win.tab_keys(); win.title_label.text = "Shop"
	sync(head, cur)
static func sync(head: Node, cur: String) -> void:
	## Which tab is lit, and what each one counts: called whenever the page is drawn again.
	var n: Node = head
	while n != null and not (n is GameWindow): n = n.get_parent()
	for b in (n if n != null else head).find_children("*", "Button", true, false):
		if not (b is Button and b.has_meta("tab") and b.theme_type_variation == "HeadTab"): continue
		var t := String(b.get_meta("tab")); var k := waiting(t)
		b.set_pressed_no_signal(t == cur); b.text = t
		GameWindow.badge(b, k)

static func hall(hud) -> bool: return hud.window is BuildingWindow and String(hud.window.shop) == "" and String(hud.window.b.get("type", "")) == "town_hall"
static func go(hud, t: String) -> void:
	Sfx.play("ui_click", 0.7)
	match t:
		"Staff":
			if not (hud.window is StaffWindow): hud.close_window(false); hud.open(StaffWindow.new(hud))
		"Operations":
			if not (hud.window is OpsWindow): hud.close_window(false); hud.open(OpsWindow.new(hud))
		_:
			BuildingWindow.hall_tab = t
			if hall(hud): hud.window.rebuild()
			else:
				var cb: Dictionary = hud.world.town.counter()
				if cb.is_empty(): return
				hud.close_window(false); hud.open(BuildingWindow.new(hud, cb))
