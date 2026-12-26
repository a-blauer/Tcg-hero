class_name GameWindow
extends PanelContainer
## Base for every in-game window: a title bar, a close button and a body that rebuilds when state changes.

var hud
var body: VBoxContainer
var title_label: Label
var sub_label: Label      # a quiet line beside the title: what kind of thing this is, or its state
var foot: HBoxContainer   # the action bar along the bottom; shown once footer() is called
var dirty := false
var live := []        # callables run every frame for progress bars and counters
var _foot_bar: PanelContainer
var _gold: Label                   # the shop's gold in the band (0.92.11: beside it, your purse: see money)
var money: MoneyView
var _bag_btn: Button      # in the title band: puts what you carry into the shop's stock

var band: PanelContainer
var head: HBoxContainer            # 0.90.0: the band's row: title, its line, the tabs, then gold and the close key, always in that order
var tab_row: HBoxContainer         # the page tabs, between the title and the gold

const FULL := Vector2(632, 352)   # 0.90.0: one size for every full window, the books and the stations alike, so nothing jumps as you move between them

func frame(title: String, w: int, h: int) -> void:
	## Every window is the same shell: a title band, the page, and an action bar along the bottom for the things you can do.
	if w >= 500: w = int(FULL.x); h = int(FULL.y) if h >= 300 else h
	custom_minimum_size = Vector2(w, h)
	add_theme_stylebox_override("panel", _shell(cover()))
	var root := UIKit.vbox(0); add_child(root)
	band = PanelContainer.new(); band.theme_type_variation = "Head"; band.add_theme_stylebox_override("panel", UIKit.band_box(cover())); root.add_child(band)
	head = UIKit.hbox(6); head.custom_minimum_size.y = 25; band.add_child(head)
	title_label = UIKit.label(title, "TitleLight"); title_label.size_flags_vertical = Control.SIZE_SHRINK_CENTER; head.add_child(title_label)
	sub_label = UIKit.label("", "CaptionLight"); sub_label.size_flags_vertical = Control.SIZE_SHRINK_CENTER; head.add_child(sub_label)
	tab_row = UIKit.hbox(1); tab_row.size_flags_vertical = Control.SIZE_SHRINK_END; head.add_child(tab_row)
	head.add_child(UIKit.spacer())
	_header(head)
	_bag_btn = UIKit.button("", func(): var hh = hud; Sfx.play("ui_open", 0.6); hh.close_window(false); hh.open(ShelfWindow.new(hh)), "Ghost")      # 0.75.0: nothing is put away for you: this opens the stock, where you choose what goes in
	_bag_btn.size_flags_vertical = Control.SIZE_SHRINK_CENTER; _bag_btn.visible = false; head.add_child(_bag_btn); _carry()
	money = MoneyView.new(false); money.size_flags_vertical = Control.SIZE_SHRINK_CENTER; money.mouse_filter = Control.MOUSE_FILTER_STOP; money.visible = title != "Paused"; head.add_child(money)      # 0.92.11: the shop's gold and your purse, named, as on the main screen
	_gold = money.shop_lbl
	var cb := UIKit.button("", func(): hud.close_window(), "CloseButton"); cb.tooltip_text = "Close  (Esc)"; cb.size_flags_vertical = Control.SIZE_SHRINK_CENTER; cb.custom_minimum_size = Vector2(20, 20); cb.name = "Close"; head.add_child(cb)      # 1.7.0: a wax seal with its cross pressed in
	pad = MarginContainer.new(); pad.size_flags_vertical = Control.SIZE_EXPAND_FILL; margins(true); root.add_child(pad)
	body = UIKit.vbox(6); body.size_flags_vertical = Control.SIZE_EXPAND_FILL; pad.add_child(body)
	_foot_bar = PanelContainer.new(); _foot_bar.theme_type_variation = "Foot"; _foot_bar.visible = false; root.add_child(_foot_bar)
	foot = UIKit.hbox(4); _foot_bar.add_child(foot)
	G.changed.connect(_mark); _purse()

var pad: MarginContainer
func margins(on: bool) -> void:
	## 1.18.0: the clear edge round a page of words; a page that is a picture (Desk.page) goes to the frame on every side.
	if pad == null: return
	for side in ["left", "right", "bottom"]: pad.add_theme_constant_override("margin_" + side, 8 if on else 0)
	pad.add_theme_constant_override("margin_top", 7 if on else 0)

static func close_icon() -> Texture2D:
	## The close key's cross, drawn on whole pixels. 0.92.0: the kit's own (art92_uiart_kit.py).
	return UIKit.kit("close_x")

func add_tab(t: String, cb: Callable, icon := "", key := "", badge := 0) -> Button:
	## 0.90.0: one page tab in the band. Its meta "tab" is its page; Q and E turn from one to the next (see cycle()).
	var b := UIKit.button(t, cb, "HeadTab"); b.toggle_mode = true; b.set_meta("tab", t); b.size_flags_vertical = Control.SIZE_SHRINK_END
	if icon != "": b.icon = DB.icon(icon)
	if key != "": b.tooltip_text = "%s  (%s)" % [t, key]
	if badge > 0:
		var dot := UIKit.chip(str(badge) if badge < 10 else "9+", "Warn"); dot.mouse_filter = Control.MOUSE_FILTER_IGNORE; dot.set_anchors_preset(Control.PRESET_TOP_RIGHT); dot.position = Vector2(-5, -9); b.add_child(dot)
	tab_row.add_child(b); return b

func tab_keys() -> void:
	## The Q and E keycaps at either end of the tabs: the keys that turn the page.
	if tab_row == null or tab_row.get_child_count() < 2: return
	var q := keycap("Q"); q.tooltip_text = "Previous page  (Q)"; tab_row.add_child(q); tab_row.move_child(q, 0)
	var e := keycap("E"); e.tooltip_text = "Next page  (E)"; tab_row.add_child(e)

static func keycap(k: String, dark := true) -> Control:
	## A small key with a letter on it, as the HUD and the band show the keys to press.
	var pc := PanelContainer.new(); pc.size_flags_vertical = Control.SIZE_SHRINK_CENTER; pc.mouse_filter = Control.MOUSE_FILTER_STOP
	pc.add_theme_stylebox_override("panel", UIKit.key_box(Color("5e4130") if dark else Color("efe3c6"), UIKit.NIGHT if dark else Color("8f7a56"), "normal", 3, -1, 0))
	var l := UIKit.label(k, "LightStrong" if dark else "Strong"); l.add_theme_font_size_override("font_size", 11); l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; l.custom_minimum_size.x = 7; pc.add_child(l)
	return pc

func tabs_here(shown := false) -> Array:
	var out := []
	if band == null: return out
	for bt in band.find_children("*", "Button", true, false):
		if bt.theme_type_variation == "HeadTab" and bt.has_meta("tab") and bt.visible and not (shown and (bt.disabled or not bt.is_visible_in_tree())): out.append(bt)
	return out

static func badge(bt: Button, n: int) -> void:
	## 0.90.0: a small brass count on a tab's top right corner, straddling its edge, for what waits on that page. The tab keeps its width.
	for old in bt.get_children():
		if old.name == "Badge": bt.remove_child(old); old.queue_free()
	if n <= 0: return
	var dot := UIKit.chip(str(n) if n < 10 else "9+", "Warn"); dot.name = "Badge"; dot.mouse_filter = Control.MOUSE_FILTER_IGNORE; bt.add_child(dot)
	dot.set_anchors_preset(Control.PRESET_TOP_RIGHT); dot.grow_horizontal = Control.GROW_DIRECTION_BEGIN; dot.offset_left = 0; dot.offset_right = 9; dot.offset_top = -10; dot.offset_bottom = 0      # (1.17.0: higher and further out: it hid the end of the word)

func cycle(dir: int) -> bool:
	## Q and E: the page before or after the one that is open.
	var ts := tabs_here(true)
	if ts.size() < 2: return false
	var at := 0
	for i in ts.size():
		if ts[i].button_pressed: at = i
	var to := posmod(at + dir, ts.size()); ts[to].pressed.emit()
	if is_instance_valid(ts[at]) and is_instance_valid(ts[to]): ts[at].set_pressed_no_signal(false); ts[to].set_pressed_no_signal(true)      # 0.92.10: marked at once, so a second press before the page is laid out again turns on from here
	return true

static func _shell(c := "green") -> StyleBox: return UIKit.shell_box(c)
func cover() -> String: return "green"      # 1.7.0: the cloth a window is bound in: green for the shop's own books; others name their own

func _carry() -> void:
	## While you stand in your shop carrying materials, every window offers to put them away: stations work only from the stock.
	if _bag_btn == null or G.state.is_empty(): return
	var mine: bool = self is LoadWindow or (self is BuildingWindow and String(get("shop")) == "" and String((get("b") as Dictionary).get("type", "")) != "town_hall")      # windows about the shop's own work; not a sale, a town shop or the stock window itself. 0.90.0: not the hero's book either: its Bag page stores things itself
	var n: int = G.bag_loose() if (mine and hud != null and hud.world != null and hud.world.in_shop()) else 0
	_bag_btn.visible = n > 0; _bag_btn.text = "Carrying %d" % n
	_bag_btn.tooltip_text = "Stations use the shop's stock. Click to store what you are carrying."

func _purse() -> void:
	_carry()
	if money != null: money.refresh()

func footer() -> HBoxContainer:
	## The action bar. Quiet tools go in first, on the left; add UIKit.spacer() and then the main action, which sits on the right.
	_foot_bar.visible = true; return foot

func columns(widths: Array) -> Array:
	## The page split into columns with a hairline between them. A width of 0 takes whatever room is left. Returns the columns, each a VBox.
	var row := UIKit.hbox(0); row.size_flags_vertical = Control.SIZE_EXPAND_FILL; body.add_child(row); var out := []
	for i in widths.size():
		if i > 0: row.add_child(VSeparator.new())
		var c := UIKit.vbox(4); c.size_flags_vertical = Control.SIZE_EXPAND_FILL
		if int(widths[i]) > 0: c.custom_minimum_size.x = int(widths[i])
		else: c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.add_child(c); out.append(c)
	return out

func _header(_h: HBoxContainer) -> void: pass
var fixed := false                  # a window whose body was laid out once from outside (the pause menu): a change in the game must not clear it
var watch_sales := false            # 0.88.0: a window whose page shows the stock on sale or the day's takings is laid out again when a card sells
func _mark() -> void:
	if fixed or (G.selling and not watch_sales): _purse()      # 0.88.0: staff ringing up sale after sale no longer lays out every open window again and again
	else: dirty = true
func refresh() -> void: pass

var _built_frame := -100       # the frame this window was last laid out on
var _built_ms := 0
func rebuild() -> void:
	# 0.59.2: a window laid out twice on two frames running came out broken and stayed broken: its page grew to the full height of its lists,
	# pushed the action bar off the bottom and ran out of the frame (seen whenever something kept changing while it was open, such as staff
	# serving at the counter). It is now never laid out again until the last layout has settled: a second call waits its turn.
	if Engine.get_process_frames() - _built_frame < 3: dirty = true; return
	_built_frame = Engine.get_process_frames(); _built_ms = Time.get_ticks_msec()
	var scrolls := []
	for s in _scrolls(body): scrolls.append(s.scroll_vertical)
	UIKit.quiet_until = Time.get_ticks_msec() + 200                  # what is laid out again under the pointer does not greet it again
	live.clear(); margins(true); UIKit.clear(body); UIKit.clear(foot); _foot_bar.visible = false; _purse(); refresh()
	if not is_inside_tree() or scrolls.is_empty(): return
	await get_tree().process_frame
	if not is_instance_valid(self): return
	var after := _scrolls(body)
	for i in min(after.size(), scrolls.size()): after[i].scroll_vertical = scrolls[i]

var _opened := {}
func keep_scroll(sc: ScrollContainer, at: float, key := "list") -> void:
	## 1.18.0: a list opens with what is picked in view: once, after that it stays where you move it.
	if _opened.has(key): return
	_opened[key] = true; sc.ready.connect(func(): _scroll_to.call_deferred(sc, at))
func _scroll_to(sc, at: float) -> void: if is_instance_valid(sc): sc.scroll_vertical = int(maxf(0.0, at))

func _scrolls(n: Node) -> Array:
	var out := []
	for c in n.get_children():
		if c is ScrollContainer: out.append(c)
		out.append_array(_scrolls(c))
	return out

func _process(_dt: float) -> void:
	# A window redraws its contents whenever the game's state changes. Doing that between a mouse press and its
	# release would throw the click away, so it waits until the button is up.
	if dirty and not Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT) and Engine.get_process_frames() - _built_frame >= 3 and Time.get_ticks_msec() - _built_ms >= 150: dirty = false; rebuild()      # at most about six times a second, however often the game changes
	if get_child_count() > 0 and get_child(0) is Control and ((get_child(0) as Control).size.y > size.y + 1.0 or (body != null and body.size.y > size.y)):      # and if a page ever does come out taller than its frame, it is fitted again
		queue_sort(); (get_child(0) as Control).size = size; (body.get_parent() as Container).queue_sort()
	for f in live: f.call()

func grid(cols: int) -> GridContainer:
	var g := GridContainer.new(); g.columns = cols; return g
