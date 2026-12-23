class_name DecorScreen
extends Control
## 0.93.0: the Decorate screen, on B in the shop. The shop stays in view, with a band along the top (what you are dressing, the shop's
## appeal as you go, Undo and Done) and a tray along the bottom (the pieces, a row of kinds to pick from, and a card about the one under
## the mouse). Pick a piece to place it, as many as you like; click one in the shop to move, turn, paint, flip or put it away; drag one to
## move it. The view pans with WASD, the arrow keys or the middle mouse button, and the mouse wheel steps it in and out.

const TOP_H := 26.0
const TRAY_H := 96.0
const TILE := Vector2(50, 60)
const INFO_W := 156.0
const PAN := 240.0                       # pixels a second, at zoom 1

static var tab := "stations"             # "stations", "decor", "outside" or "rooms"
static var kind := ""                    # Decor: the kind of piece shown ("" for every kind)
static var theme_set := ""               # Decor: the set shown ("" for every set)
static var stored_only := false          # Decor and Outside: only what you have put away
static var out_part := "street"          # Outside: "street", "window" or "front"
static var room_id := "front"            # Rooms: whose walls and floor

const DECOR_KINDS := [["", "All"], ["furniture", "Furniture"], ["wall", "On walls"], ["rug", "Rugs"], ["plant", "Plants"], ["light", "Lights"], ["showpiece", "Showpieces"], ["part", "Pillars"], ["over", "Ceiling"]]
const TABS := [["stations", "Stations"], ["decor", "Decor"], ["outside", "Outside"], ["rooms", "Rooms"]]

var hud
var world
var town
var top: PanelContainer
var tray: PanelContainer
var stations: StationShelf              # 1.7.0: the Stations page: a list down the side in place of the tray
var filters: HBoxContainer
var shelf_box: HBoxContainer
var scroller: ScrollContainer
var info: PanelContainer
var info_box: VBoxContainer
var hint: Label
var hint_bg: PanelContainer
var meter: Control
var undo_btn: Button
var tab_btns := {}
var sel_bar: PanelContainer
var sel_swatches: HBoxContainer
var marks: Node2D
var sel := {}                            # the placed piece you clicked
var hover_tile := ""                     # the tile under the mouse
var picked := ""                         # the tile you picked to place
var hover_piece := {}                    # the placed piece under the mouse
var undo_stack := []
var press_at := Vector2.INF              # where a click on the selected piece started: dragging from it moves it
var dragging := false
var pan_from := Vector2.INF              # where a middle-button drag started
var keep_zoom := Vector2.ONE
var keep_limits := []
var bounds := Rect2()
var zoom := 1.0
var floor_up := false

func _init(h) -> void:
	hud = h; world = h.world; town = h.world.town
	set_anchors_preset(Control.PRESET_FULL_RECT); mouse_filter = Control.MOUSE_FILTER_IGNORE; theme = DB.theme

func _ready() -> void:
	town.acted.connect(_acted); G.changed.connect(_changed)
	floor_up = world.upstairs_at(world.player.position)
	if floor_up: room_id = "up"
	elif room_id == "up": room_id = "front"
	_camera_open()
	marks = Node2D.new(); marks.z_index = 60; marks.z_as_relative = false; marks.draw.connect(_draw_marks); town.add_child(marks)
	_build_top(); _build_tray(); _build_sel()
	hint_bg = PanelContainer.new(); hint_bg.theme_type_variation = "Dark"; hint_bg.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_child(hint_bg)
	hint = UIKit.label("", "Light"); hint.add_theme_font_size_override("font_size", 12); hint.mouse_filter = Control.MOUSE_FILTER_IGNORE; hint_bg.add_child(hint)
	refresh_tray(); _refresh_meter(); _show_info()
	modulate.a = 0.0; create_tween().tween_property(self, "modulate:a", 1.0, 0.15)
	Sfx.play("ui_open", 0.8)

func close() -> void:
	if town.placing != "": town.stop_placing()
	if town.acted.is_connected(_acted): town.acted.disconnect(_acted)
	if G.changed.is_connected(_changed): G.changed.disconnect(_changed)
	if is_instance_valid(marks): marks.queue_free()
	_camera_close(); Sfx.play("ui_close", 0.8)
	hud.decor = null; queue_free()

# ------------------------------------------------------------------ the view
func _camera_open() -> void:
	var cam: Camera2D = world.cam; keep_zoom = cam.zoom; keep_limits = [cam.limit_left, cam.limit_top, cam.limit_right, cam.limit_bottom]
	var r: Rect2i = world.up_bounds() if floor_up else world.shop_bounds()
	var px := Rect2(Vector2(r.position) * DB.TILE, Vector2(r.size) * DB.TILE)
	if not floor_up:
		var sr: Rect2i = town.street_rect(); px = px.merge(Rect2(Vector2(sr.position) * DB.TILE, Vector2(sr.size) * DB.TILE)).grow_individual(0, 0, 0, 10)
		px = px.merge(Rect2(px.position.x, float(world.shop_top() * DB.TILE), 1, 1))
	bounds = px.grow_individual(24, 30, 24, 18)
	zoom = cam.zoom.x; _apply_zoom(zoom)
func _camera_close() -> void:
	var cam: Camera2D = world.cam; cam.position = Vector2.ZERO; cam.zoom = keep_zoom
	if keep_limits.size() == 4: cam.limit_left = keep_limits[0]; cam.limit_top = keep_limits[1]; cam.limit_right = keep_limits[2]; cam.limit_bottom = keep_limits[3]
	world._limits()
func zoom_steps() -> Array: return G.scale_steps(0.5, 2.0)
func _apply_zoom(z: float) -> void:
	## The view stops at the shop's edges, with room under the tray and over the band, so every corner can be brought into the open.
	var cam: Camera2D = world.cam; zoom = z; cam.zoom = Vector2(z, z)
	var half := Vector2(320.0, 180.0) / z; var extra_top := TOP_H / z; var extra_bot := (0.0 if tab == "stations" else TRAY_H) / z
	var b := bounds.grow_individual((StationShelf.W if tab == "stations" else 0.0) / z, extra_top, 0, extra_bot)
	var cx := b.get_center()
	cam.limit_left = int(floor(minf(b.position.x, cx.x - half.x))); cam.limit_right = int(ceil(maxf(b.end.x, cx.x + half.x)))
	cam.limit_top = int(floor(minf(b.position.y, cx.y - half.y))); cam.limit_bottom = int(ceil(maxf(b.end.y, cx.y + half.y)))
	_clamp_view()
func _clamp_view() -> void:
	var cam: Camera2D = world.cam; var half := Vector2(320.0, 180.0) / zoom
	var lo := Vector2(cam.limit_left, cam.limit_top) + half; var hi := Vector2(cam.limit_right, cam.limit_bottom) - half
	var c: Vector2 = world.player.position + cam.position
	c = Vector2(clampf(c.x, lo.x, hi.x) if hi.x >= lo.x else (lo.x + hi.x) / 2.0, clampf(c.y, lo.y, hi.y) if hi.y >= lo.y else (lo.y + hi.y) / 2.0)
	cam.position = c - world.player.position
func step_zoom(dir: int) -> void:
	var st := zoom_steps(); var i := 0
	for k in st.size():
		if absf(float(st[k]) - zoom) < absf(float(st[i]) - zoom): i = k
	i = clampi(i + dir, 0, st.size() - 1)
	if absf(float(st[i]) - zoom) > 0.001: _apply_zoom(float(st[i])); Sfx.play("ui_click", 0.8 + 0.1 * i)
func look_at_px(p: Vector2) -> void:
	world.cam.position = p - world.player.position; _clamp_view()

# ------------------------------------------------------------------ the band along the top
func _build_top() -> void:
	top = PanelContainer.new(); top.theme_type_variation = "HeroSlim"; top.position = Vector2(0, 0); top.size = Vector2(640, TOP_H); top.custom_minimum_size = top.size; top.mouse_filter = Control.MOUSE_FILTER_STOP; add_child(top)
	var row := UIKit.hbox(2); top.add_child(row)
	var ttl := UIKit.label("Build", "LightStrong"); ttl.add_theme_font_size_override("font_size", 16); ttl.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(ttl); row.add_child(UIKit.spacer(8))
	for t in TABS:
		var b := Button.new(); b.text = String(t[1]); b.theme_type_variation = "Tab"; b.toggle_mode = true; b.focus_mode = Control.FOCUS_NONE
		b.set_pressed_no_signal(tab == t[0]); b.pressed.connect(set_tab.bind(String(t[0]))); b.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(b); tab_btns[String(t[0])] = b
	row.add_child(UIKit.spacer()); row.get_child(row.get_child_count() - 1).size_flags_horizontal = Control.SIZE_EXPAND_FILL
	meter = Control.new(); meter.custom_minimum_size = Vector2(212, 22); meter.size_flags_vertical = Control.SIZE_SHRINK_CENTER; meter.mouse_filter = Control.MOUSE_FILTER_STOP; meter.draw.connect(_draw_meter); row.add_child(meter)
	row.add_child(UIKit.spacer(6))
	undo_btn = UIKit.button("Undo", undo, "Ghost"); undo_btn.size_flags_vertical = Control.SIZE_SHRINK_CENTER; undo_btn.tooltip_text = "Take back the last change (Ctrl+Z)"; row.add_child(undo_btn)
	var done := UIKit.button("Done", close, "GoldButton"); done.size_flags_vertical = Control.SIZE_SHRINK_CENTER; done.tooltip_text = "Back to the shop (B or Esc)"; row.add_child(done)

func _draw_meter() -> void:
	## The shop's appeal while you dress it: the level it has reached and how far to the next, then what the inside and the street each add.
	var info_d := G.appeal_info(); var a := float(info_d.total); var span := Decor.level_span(a); var f: Font = DB.fonts["Jersey10-Regular"]; var f15: Font = DB.fonts["Jersey15-Regular"]
	meter.draw_texture(DB.icon("star"), Vector2(0, 3))
	var head := "Appeal %d" % int(a); meter.draw_string(f15, Vector2(19, 11), head, HORIZONTAL_ALIGNMENT_LEFT, -1, 14, UIKit.CREAM)
	var hw := f15.get_string_size(head, HORIZONTAL_ALIGNMENT_LEFT, -1, 14).x
	meter.draw_string(f, Vector2(23 + hw, 11), Decor.level_name(a), HORIZONTAL_ALIGNMENT_LEFT, -1, 12, UIKit.BRASS_HI)
	var bar := Rect2(19, 14, 82, 4); meter.draw_rect(bar.grow(1), UIKit.NIGHT); meter.draw_rect(bar, Color("3b281c"))
	var k := 1.0 if float(span[1]) < 0.0 else clampf((a - float(span[0])) / (float(span[1]) - float(span[0])), 0.0, 1.0)
	meter.draw_rect(Rect2(bar.position, Vector2(roundf(bar.size.x * k), bar.size.y)), UIKit.GOLD); meter.draw_rect(Rect2(bar.position, Vector2(roundf(bar.size.x * k), 1)), Color("fde59a"))
	var x := maxf(112.0, 23.0 + hw + f.get_string_size(Decor.level_name(a), HORIZONTAL_ALIGNMENT_LEFT, -1, 12).x + 8.0)
	for it in [["Inside", float(info_d.get("shop", 0.0))], ["Street", float(info_d.get("curb", 0.0))]]:
		meter.draw_string(f, Vector2(x, 9), String(it[0]), HORIZONTAL_ALIGNMENT_LEFT, -1, 11, UIKit.DIM)
		meter.draw_string(f15, Vector2(x, 20), str(int(it[1])), HORIZONTAL_ALIGNMENT_LEFT, -1, 13, UIKit.CREAM); x += 38.0
	meter.tooltip_text = "\n".join(["Inside: the shop itself. It keeps customers browsing and spending.", "Street: the windows, pavement and paint. It brings far more people in.", "%s +%d%% customers from appeal."]) % [("Next level: %s at %d." % [Decor.level_name(float(span[1])), int(span[1])]) if float(span[1]) > 0.0 else "This is the highest level.", int(round(G.appeal_traffic() * 100.0))]
func _refresh_meter() -> void:
	if meter != null: meter.queue_redraw()
	if undo_btn != null: undo_btn.disabled = undo_stack.is_empty()

# ------------------------------------------------------------------ the tray along the bottom
func _build_tray() -> void:
	tray = PanelContainer.new(); tray.theme_type_variation = "HeroSlim"; tray.position = Vector2(0, 360.0 - TRAY_H); tray.size = Vector2(640, TRAY_H); tray.custom_minimum_size = tray.size; tray.mouse_filter = Control.MOUSE_FILTER_STOP; add_child(tray)
	var v := UIKit.vbox(3); tray.add_child(v)
	filters = UIKit.hbox(3); filters.custom_minimum_size.y = 16; v.add_child(filters)
	var row := UIKit.hbox(6); row.size_flags_vertical = Control.SIZE_EXPAND_FILL; v.add_child(row)
	scroller = ScrollContainer.new(); scroller.size_flags_horizontal = Control.SIZE_EXPAND_FILL; scroller.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED; scroller.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_SHOW_NEVER
	scroller.custom_minimum_size = Vector2(0, TILE.y); scroller.gui_input.connect(_scroll_wheel); row.add_child(scroller)
	shelf_box = UIKit.hbox(3); scroller.add_child(shelf_box)
	info = PanelContainer.new(); info.theme_type_variation = "Card"; info.custom_minimum_size = Vector2(INFO_W, TILE.y); row.add_child(info)
	info_box = UIKit.vbox(0); info.add_child(info_box)
func _scroll_wheel(e: InputEvent) -> void:
	## The mouse wheel over the tray runs it along, not up and down.
	if e is InputEventMouseButton and e.pressed and e.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
		scroller.scroll_horizontal += (-1 if e.button_index == MOUSE_BUTTON_WHEEL_UP else 1) * int(TILE.x + 3) * 2; scroller.accept_event()

func set_tab(t: String) -> void:
	if town.placing != "": town.stop_placing()
	tab = t; picked = ""; deselect()
	for k in tab_btns: tab_btns[k].set_pressed_no_signal(k == t)
	if t == "outside" and not floor_up: look_at_px(Vector2(float(town.street_rect().get_center().x) * DB.TILE, float(world.shop_rect().end.y) * DB.TILE))
	if t == "rooms": _look_room()
	_apply_zoom(zoom)
	Sfx.play("ui_click", 0.7); refresh_tray(); marks.queue_redraw()

func _pill(text: String, on: bool, cb: Callable, tip := "") -> Button:
	var b := Button.new(); b.text = text; b.theme_type_variation = "Pill"; b.toggle_mode = true; b.focus_mode = Control.FOCUS_NONE; b.set_pressed_no_signal(on)
	b.add_theme_font_size_override("font_size", 12); b.pressed.connect(cb); b.size_flags_vertical = Control.SIZE_SHRINK_CENTER; b.tooltip_text = tip; return b

func refresh_tray() -> void:
	## The row of kinds and the pieces themselves, for the tab you are on.
	UIKit.clear(filters); UIKit.clear(shelf_box); scroller.scroll_horizontal = 0
	tray.visible = tab != "stations"
	var was := stations.shown if stations != null else ""; if stations != null: stations.queue_free(); remove_child(stations); stations = null
	if tab == "stations": stations = StationShelf.new(self); stations.shown = was; add_child(stations); move_child(stations, 0); _show_info(); return
	match tab:
		"decor":
			for k in DECOR_KINDS: filters.add_child(_pill(String(k[1]), kind == k[0], func(): kind = String(k[0]); Sfx.play("ui_click", 0.5); refresh_tray()))
			filters.add_child(_grow())
			var ob := OptionButton.new(); ob.focus_mode = Control.FOCUS_NONE; ob.add_item("Every set"); ob.add_theme_font_size_override("font_size", 12); ob.custom_minimum_size.x = 92
			for th in Decor.THEME_ORDER: ob.add_item(String(Decor.THEMES[th][0]))
			ob.select(Decor.THEME_ORDER.find(theme_set) + 1); ob.tooltip_text = "Show one set of pieces. Pieces of one set placed together earn a bonus."
			ob.item_selected.connect(func(i): theme_set = "" if i == 0 else String(Decor.THEME_ORDER[i - 1]); Sfx.play("ui_click", 0.5); refresh_tray()); filters.add_child(ob)
			filters.add_child(_stored_pill())
			for id in decor_ids(): shelf_box.add_child(_tile(id))
		"stations":
			pass                                                   # the list down the side (StationShelf)
		"outside":
			for p in [["street", "Pavement", "Pieces that stand on the pavement outside the windows"], ["window", "Windows", "Displays and boxes in the panes of the front window"], ["front", "Shop front", "The paint and the frames of the front, seen from the street"]]:
				filters.add_child(_pill(String(p[1]), out_part == p[0], func(): out_part = String(p[0]); Sfx.play("ui_click", 0.5); refresh_tray(), String(p[2])))
			filters.add_child(_grow())
			if out_part != "front": filters.add_child(_stored_pill())
			if out_part == "front":
				_group("Paint"); for id in Decor.PAINT_ORDER: shelf_box.add_child(_swatch_tile("paint", id))
				_group("Frames"); for id in Decor.FRAME_ORDER: shelf_box.add_child(_swatch_tile("frame", id))
				_group("Awning"); for id in Decor.AWNING_ORDER: shelf_box.add_child(_swatch_tile("awning", id))
			else:
				for id in decor_ids(): shelf_box.add_child(_tile(id))
		"rooms":
			for r in _rooms(): filters.add_child(_pill(String(Decor.ROOMS[r]), room_id == r, func(): room_id = String(r); _look_room(); Sfx.play("ui_click", 0.5); refresh_tray(); marks.queue_redraw()))
			filters.add_child(_grow())
			_group("Walls"); for id in Decor.WALL_ORDER: shelf_box.add_child(_finish_tile("wall", id))
			_group("Floor"); for id in Decor.FLOOR_ORDER: shelf_box.add_child(_finish_tile("floor", id))
	if shelf_box.get_child_count() == 0:
		var nl := UIKit.label("Nothing here yet." if not stored_only else "Nothing of this kind is in storage. Pieces you put away wait here, free to place again.", "Dim", true); nl.custom_minimum_size = Vector2(400, 0); shelf_box.add_child(nl)
	_show_info()
func _grow() -> Control: var c := Control.new(); c.size_flags_horizontal = Control.SIZE_EXPAND_FILL; c.mouse_filter = Control.MOUSE_FILTER_IGNORE; return c
func _stored_pill() -> Button:
	var n := G.stored_total()
	var b := _pill("Stored %d" % n if n > 0 else "Stored", stored_only, func(): stored_only = not stored_only; Sfx.play("ui_click", 0.5); refresh_tray(), "Only the pieces you have put away. They are free to place again.")
	return b
func _group(text: String) -> void:
	## A small heading standing up at the start of a run of tiles.
	var l := Control.new(); l.custom_minimum_size = Vector2(14, TILE.y); l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	l.draw.connect(func():
		var f: Font = DB.fonts["Jersey10-Regular"]; l.draw_set_transform(Vector2(10, TILE.y - 4), -PI / 2.0, Vector2.ONE)
		l.draw_string(f, Vector2.ZERO, text.to_upper(), HORIZONTAL_ALIGNMENT_CENTER, TILE.y - 8, 11, UIKit.BRASS)); shelf_box.add_child(l)
func _rooms() -> Array:
	if floor_up: return ["up"]
	return ["front", "back", "loft"] if world.has_loft() else ["front", "back"]
func _look_room() -> void:
	var r: Rect2i = {"front": world.shop_rect(), "back": world.back_rect(), "up": world.up_rect()}.get(room_id, world.loft_rect() if world.has_loft() else world.back_rect())
	if (room_id == "up") == floor_up: look_at_px(Vector2(r.get_center()) * DB.TILE)

func decor_ids() -> Array:
	## The pieces the tab and its filters show: those you can place first, then by appeal.
	var out := []
	for id in Decor.CATALOG:
		var c: Dictionary = Decor.CATALOG[id]; var cat := String(c.cat)
		if tab == "outside":
			if Decor.spot(id) != out_part: continue
		elif cat in ["window", "outside"] or (kind != "" and cat != kind): continue
		if theme_set != "" and tab == "decor" and String(c.theme) != theme_set: continue
		if stored_only and G.stored(id) <= 0: continue
		out.append(id)
	out.sort_custom(func(a, b):
		var ka := [0 if G.stored(a) > 0 else 1, 1 if G.build_lock(a) != "" else 0, Decor.CAT_ORDER.find(String(Decor.CATALOG[a].cat)), -int(Decor.CATALOG[a].appeal), String(Decor.CATALOG[a].name)]
		var kb := [0 if G.stored(b) > 0 else 1, 1 if G.build_lock(b) != "" else 0, Decor.CAT_ORDER.find(String(Decor.CATALOG[b].cat)), -int(Decor.CATALOG[b].appeal), String(Decor.CATALOG[b].name)]
		return ka < kb)
	if tab == "decor" and not stored_only and theme_set == "" and kind in ["", "rug"]: out.append_array(BuildWindow.FLOORING)
	return out

func _tile(id: String) -> Tile:
	var t := Tile.new(); t.setup(self, "piece", id); t.pressed.connect(pick.bind(id)); return t
func _swatch_tile(key: String, id: String) -> Tile:
	var t := Tile.new(); t.setup(self, key, id); t.pressed.connect(func(): town.set_facade(key, id); _show_info()); return t
func _finish_tile(part: String, id: String) -> Tile:
	var t := Tile.new(); t.setup(self, part, id); t.pressed.connect(func(): town.set_finish(room_id, part, id); _show_info()); return t

var fitting: Array = []                   # 1.7.0: a better machine waiting to go where an old one stands: [type, model]
func pick_up(type: String, n: int) -> void:
	## A row under "Better machines" clicked: make it if it is not made yet, then click the old one it should replace.
	deselect()
	if town.placing != "": town.stop_placing(); picked = ""
	if fitting == [type, n]: fitting = []; marks.queue_redraw(); _redraw_tiles(); return
	if int(Plans.kits().get(Plans.kit_key(type, n), 0)) <= 0:
		var y := Plans.why(type, n)
		if y != "": G.toast.emit(y, "house"); Sfx.play("error"); return
		if not Plans.make(type, n): return
		Sfx.play("build"); G.toast.emit("Built: %s. Now click the one it replaces." % Plans.title(type, n), "hammer")
	fitting = [type, n]; Sfx.play("ui_click", 1.1); refresh_tray(); marks.queue_redraw()
func fits(b: Dictionary) -> bool: return not fitting.is_empty() and not b.is_empty() and String(b.type) == String(fitting[0]) and Plans.lvl_of(b) < int(fitting[1])
func _fit_click() -> void:
	var b: Dictionary = town.piece_at(town.get_global_mouse_position())
	if not fits(b): Sfx.play("error", 0.6); G.toast.emit("Click a %s with an older model." % String(DB.BUILDINGS[fitting[0]].name), "house"); return
	var r := _piece_rect(b); var t := String(fitting[0]); var n := int(fitting[1])
	if Plans.fit(b, n):
		Sfx.play("build"); FxSheet.play(world.floor_fx, "dust_big", Vector2(r.get_center().x, r.end.y - 2.0), "sand"); G.toast.emit("The %s is in." % Plans.title(t, n), "hammer")
		if int(Plans.kits().get(Plans.kit_key(t, n), 0)) <= 0: fitting = []
		refresh_tray(); marks.queue_redraw()
func pick(id: String) -> void:
	## A tile clicked: take the piece up to place it.
	deselect(); fitting = []
	var why := G.build_lock(id)
	if why != "": G.toast.emit(G.build_lock_long(id), "lock"); Sfx.play("error"); return
	if G.stored(id) <= 0 and not G.can_pay(DB.BUILDINGS[id].cost): G.toast.emit("You need more materials for the %s." % String(DB.BUILDINGS[id].name), "house"); Sfx.play("error"); return
	if town.placing == id: town.stop_placing(); picked = ""; _redraw_tiles(); return
	if town.placing != "": town.stop_placing()
	picked = id; town.start_placing(id); Sfx.play("ui_click", 1.1); _redraw_tiles(); _show_info()
func _redraw_tiles() -> void:
	if stations != null: for r in stations.rows: r.queue_redraw()
	for t in shelf_box.get_children(): t.queue_redraw()

# ------------------------------------------------------------------ the card about a piece
func _show_info() -> void:
	if info_box == null: return
	if stations != null:
		if not sel.is_empty() and StationGuide.INFO.has(String(sel.type)): stations.explain(String(sel.type))
		return
	UIKit.clear(info_box)
	var id := hover_tile if hover_tile != "" else (String(sel.type) if not sel.is_empty() else picked)
	if id.begins_with("paint:") or id.begins_with("frame:") or id.begins_with("awning:"): _info_front(id); return
	if id.begins_with("wall:") or id.begins_with("floor:"): _info_finish(id); return
	if id == "" or not DB.BUILDINGS.has(id):
		var t: String = {"decor": "Pick a piece to place it.", "stations": "Pick a station to place it.", "outside": "Dress the windows and the pavement.", "rooms": "A finish for the walls or the floor."}[tab]
		_line(t, "Strong", 13, true); _line("Click a piece in the shop to move, turn, paint or put it away.", "Caption", 11, true); return
	var d: Dictionary = DB.BUILDINGS[id]; var deco := Decor.is_decor(id)
	_line(String(d.name), "Strong", 14)
	_line(_where(id), "Caption", 11)
	var row := UIKit.hbox(3); info_box.add_child(row)
	if deco and int(d.get("appeal", 0)) > 0: row.add_child(UIKit.chip("+%d appeal" % int(d.appeal), "Good"))
	var th := String(d.get("theme", ""))
	if deco and th != "":
		var n := int(G.appeal_info().sets.get(th, 0)); var tl := UIKit.label("%s %d/%d" % [String(Decor.THEMES[th][0]), n, Decor.set_size(th)], "Caption"); tl.add_theme_color_override("font_color", Color(Decor.THEMES[th][1]).darkened(0.15)); tl.clip_text = true; tl.size_flags_horizontal = Control.SIZE_EXPAND_FILL; row.add_child(tl)
	if not sel.is_empty() and hover_tile == "": return
	if G.build_lock(id) != "": _line(G.build_lock(id), "Red", 12); return
	if G.stored(id) > 0: _line("%d in storage, free to place" % G.stored(id), "Green", 12); return
	if (d.cost as Dictionary).is_empty(): _line("Free", "Green", 12); return
	var cr := UIKit.hbox(2); info_box.add_child(cr)
	for k in d.cost:
		var have: int = G.funds() if k == "gold" else G.count(k)
		var il := UIKit.icon_label(k, Coin.s(int(d.cost[k])) if k == "gold" else str(int(d.cost[k])), "Red" if have < int(d.cost[k]) else ""); il.tooltip_text = "%s: you have %s." % ["Gold" if k == "gold" else String(DB.ITEMS[k][0]), Coin.s(have) if k == "gold" else str(have)]; il.mouse_filter = Control.MOUSE_FILTER_STOP; cr.add_child(il)
func _line(text: String, v: String, size: int, wrap := false) -> void:
	var l := UIKit.label(text, v, wrap); l.add_theme_font_size_override("font_size", size); l.custom_minimum_size.x = INFO_W - 12
	if not wrap: l.clip_text = true; l.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	info_box.add_child(l)
func _where(id: String) -> String:
	var at: Dictionary = DB.fix(id, 0)
	if Decor.is_decor(id):
		match Decor.spot(id):
			"wall": return "On a wall, %s, %d wide" % ["both rows" if Decor.is_tall(id) else "high or eye level", int(at.tw)]
			"rug": return "On the floor, under things"
			"over": return "Hangs from the ceiling"
			"window": return "In the window box" if Decor.slot(id) == "box" else "In a pane of the front window"
			"street": return "On the pavement outside"
			"part": return "Stands; its face takes wall pieces"
		if DB.BUILDINGS[id].get("drag", false): return "Laid tile by tile: hold to paint"
		return "Stands on the floor, %d by %d" % [int(at.tw), int(at.th)]
	return "%s, %d by %d" % [{"front": "Shop floor", "back": "Back room", "any": "Either room"}[DB.side_of(id)], int(at.tw), int(at.th)]
func _info_front(key_id: String) -> void:
	var key := key_id.get_slice(":", 0); var id := key_id.get_slice(":", 1); var t: Array = Decor.front_table(key)[id]
	_line(String(t[0]), "Strong", 14); _line({"paint": "Paint for the front's panels and doors", "frame": "Wood or metal for the window frames", "awning": "Stripes for the awning over the door"}[key], "Caption", 11)
	if key == "awning" and not G.front_has("awning"): _line("The awning goes up with your second sign.", "Caption", 11, true)
	if int(t[2]) > 0: var r := UIKit.hbox(3); info_box.add_child(r); r.add_child(UIKit.chip("+%d curb appeal" % int(t[2]), "Good"))
	if Decor.facade(key) == id: _line("On your shop now", "Green", 12)
	elif id == String(Decor.FRONT_FIRST[key]): _line("As it was built: free", "Green", 12)
	else: _cost_line(Decor.FRONT_COST)
func _info_finish(part_id: String) -> void:
	var part := part_id.get_slice(":", 0); var id := part_id.get_slice(":", 1); var t: Array = (Decor.WALL_FINISHES if part == "wall" else Decor.FLOOR_FINISHES)[id]
	_line(String(t[0]), "Strong", 14); _line("%s %s" % [String(Decor.ROOMS[room_id]), "walls" if part == "wall" else "floor"], "Caption", 11)
	if int(t[1]) > 0: var r := UIKit.hbox(3); info_box.add_child(r); r.add_child(UIKit.chip("+%d appeal" % int(t[1]) if room_id == "front" else "+%d appeal, out back" % int(t[1]), "Good" if room_id == "front" else ""))
	if ShopRoom.finish_of(room_id, part) == id: _line("This room has it now", "Green", 12)
	elif (String(Decor.DEFAULT_WALL.get(room_id, "")) if part == "wall" else "") == id: _line("As it was built: free", "Green", 12)
	else: _cost_line(Decor.FINISH_COST)
func _cost_line(cost: Dictionary) -> void:
	var g := int(cost.get("gold", 0)); _line("%s gold" % Coin.s(g), "Red" if G.funds() < g else "", 12)

# ------------------------------------------------------------------ a piece in the shop, picked out
func _build_sel() -> void:
	sel_bar = PanelContainer.new(); sel_bar.theme_type_variation = "HeroSlim"; sel_bar.visible = false; sel_bar.mouse_filter = Control.MOUSE_FILTER_STOP; add_child(sel_bar)
func select(b: Dictionary) -> void:
	if b.is_empty(): deselect(); return
	sel = b; Sfx.play("ui_click", 1.2); _fill_sel(); _show_info(); marks.queue_redraw()
func deselect() -> void:
	if sel.is_empty(): return
	sel = {}; sel_bar.visible = false; _show_info(); marks.queue_redraw()
func _fill_sel() -> void:
	UIKit.clear(sel_bar); var v := UIKit.vbox(2); sel_bar.add_child(v); var row := UIKit.hbox(2); v.add_child(row)
	var b := sel; var type := String(b.type); var deco := Decor.is_decor(type); var counter := type == "town_hall"
	var nm := UIKit.label(String(DB.BUILDINGS[type].name), "LightStrong"); nm.add_theme_font_size_override("font_size", 13); nm.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(nm); row.add_child(UIKit.spacer(4))
	var add := func(text: String, cb: Callable, tip: String, kind_v := "Small") -> Button:
		var bt := UIKit.button(text, cb, kind_v); bt.tooltip_text = tip; bt.add_theme_font_size_override("font_size", 12); bt.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(bt); return bt
	add.call("Move", func(): _move(b), "Pick it up and set it down somewhere else. You can also drag it.")
	if town.can_turn(type): add.call("Turn", func(): _turn(b), "Turn it a quarter (R)")
	if town.can_flip(b) and not counter: add.call("Flip", func(): town.flip_piece(b), "Face it the other way (F)")
	if not counter and Decor.spot(type) not in ["window"]:
		var pb: Button = add.call("Paint", func(): sel_swatches.visible = not sel_swatches.visible; sel_bar.reset_size(); _place_sel(), "Tint it another shade")
		pb.toggle_mode = true
	if deco: add.call("Store", func(): _store(b), "Put it away in storage, free to place again (Delete)")
	elif not counter: add.call("Remove", func(): _store(b), "Take it down. Half of what it cost comes back (Delete)", "Small")
	sel_swatches = UIKit.hbox(2); sel_swatches.visible = false; v.add_child(sel_swatches)
	for i in DB.TINTS.size():
		var sw := UIKit.swatch(Color("d8c49c") * DB.TINTS[i][1] if i > 0 else Color("d8c49c"), int(b.get("tint", 0)) % DB.TINTS.size() == i, func(): town.repaint(b, i); _fill_sel(); sel_swatches.visible = true; sel_bar.reset_size(); _place_sel())
		sw.tooltip_text = String(DB.TINTS[i][0]); sel_swatches.add_child(sw)
	sel_bar.visible = true; sel_bar.reset_size(); _place_sel()
func _place_sel() -> void:
	## The bar of tools sits just over the piece, kept on the screen between the band and the tray.
	if sel.is_empty() or not town.nodes.has(int(sel.uid)): sel_bar.visible = false; return
	var r := _piece_rect(sel); var ct := get_viewport().get_canvas_transform()
	var a: Vector2 = ct * r.position; var bpos: Vector2 = ct * Vector2(r.end.x, r.position.y)
	var sz := sel_bar.size; var x := (a.x + bpos.x) / 2.0 - sz.x / 2.0; var y := a.y - sz.y - 4.0
	if y < TOP_H + 18.0: y = (ct * r.end).y + 4.0
	sel_bar.position = Vector2(clampf(x, 4.0 if stations == null else StationShelf.W + 4.0, 636.0 - sz.x), clampf(y, TOP_H + 18.0, 360.0 - (18.0 if stations != null else TRAY_H) - sz.y - 2.0))
func _piece_rect(b: Dictionary) -> Rect2:
	var n = town.nodes.get(int(b.uid))
	if n == null or not is_instance_valid(n): return Rect2()
	var lr: Rect2 = n.get_rect(); return Rect2(n.global_position + lr.position, lr.size)
func _move(b: Dictionary) -> void:
	deselect(); town.start_move(b); Sfx.play("ui_click", 1.0)
func _turn(b: Dictionary) -> void:
	if not town.turn(b): G.toast.emit("There is not enough room to turn it here.", "house")
	else: _fill_sel()
func _store(b: Dictionary) -> void:
	deselect(); town.demolish(b)

# ------------------------------------------------------------------ what is drawn over the shop
func _draw_marks() -> void:
	if not fitting.is_empty():                                       # every old machine the new one could replace, ringed in gold
		for b in G.state.buildings:
			if fits(b): var fr := _piece_rect(b).grow(2); if fr.size.x > 4: marks.draw_rect(fr, Color(1.0, 0.85, 0.4, 0.22)); marks.draw_rect(fr, Color("ffd76a"), false, 1.0)
	if not hover_piece.is_empty() and (sel.is_empty() or int(hover_piece.uid) != int(sel.uid)) and town.placing == "":
		var r := _piece_rect(hover_piece); if r.size.x > 0: marks.draw_rect(r.grow(1), Color(1.0, 0.95, 0.75, 0.6), false, 1.0 / zoom)
	if not sel.is_empty():
		var r := _piece_rect(sel).grow(2)
		if r.size.x > 4:
			var c := Color("ffd76a"); var L := 5.0
			marks.draw_rect(r, Color(1.0, 0.85, 0.4, 0.12))
			for cn in [[r.position, Vector2(1, 1)], [Vector2(r.end.x, r.position.y), Vector2(-1, 1)], [Vector2(r.position.x, r.end.y), Vector2(1, -1)], [r.end, Vector2(-1, -1)]]:
				var p: Vector2 = cn[0]; var s: Vector2 = cn[1]
				marks.draw_rect(Rect2(p.x - (1.0 if s.x > 0 else 0.0), p.y - (1.0 if s.y > 0 else 0.0), L * s.x, 2.0 * s.y).abs(), c); marks.draw_rect(Rect2(p.x - (1.0 if s.x > 0 else 0.0), p.y - (1.0 if s.y > 0 else 0.0), 2.0 * s.x, L * s.y).abs(), c)
	if tab == "rooms" and town.placing == "":
		var rr: Rect2i = {"front": world.shop_rect(), "back": world.back_rect(), "up": world.up_rect()}.get(room_id, world.loft_rect() if world.has_loft() else world.back_rect())
		var px := Rect2(Vector2(rr.position) * DB.TILE, Vector2(rr.size) * DB.TILE).grow_individual(0, ShopRoom.WALL_H + 2.0, 0, 0)
		marks.draw_rect(px, Color(1.0, 0.9, 0.5, 0.8), false, 2.0 / zoom)

# ------------------------------------------------------------------ input (from the HUD)
func over_ui() -> bool:
	var c := get_viewport().gui_get_hovered_control()
	return c != null and c != self and is_ancestor_of(c)
func handle(e: InputEvent) -> void:
	if e.is_action_pressed("pause") or (e is InputEventKey and e.pressed and not e.echo and e.physical_keycode == KEY_ESCAPE):
		if not fitting.is_empty(): fitting = []; marks.queue_redraw(); _redraw_tiles()
		elif town.placing != "": town.stop_placing(); picked = ""; _redraw_tiles(); _show_info()
		elif not sel.is_empty(): deselect()
		else: close()
		get_viewport().set_input_as_handled(); return
	if e.is_action_pressed("build"): close(); get_viewport().set_input_as_handled(); return
	if e is InputEventKey and e.pressed and not e.echo:
		var k: int = e.physical_keycode
		if k == KEY_Z and (e.ctrl_pressed or e.meta_pressed): undo()
		elif k in [KEY_DELETE, KEY_BACKSPACE] and not sel.is_empty() and String(sel.type) != "town_hall": _store(sel)
		elif k == KEY_R:
			if town.placing != "": town.turn_placing()
			elif not sel.is_empty() and town.can_turn(String(sel.type)): _turn(sel)
		elif k == KEY_F and not sel.is_empty() and town.can_flip(sel) and String(sel.type) != "town_hall": town.flip_piece(sel)
		elif k in [KEY_EQUAL, KEY_KP_ADD]: step_zoom(1)
		elif k in [KEY_MINUS, KEY_KP_SUBTRACT]: step_zoom(-1)
		get_viewport().set_input_as_handled(); return
	if e is InputEventMouseButton:
		if e.button_index == MOUSE_BUTTON_MIDDLE: pan_from = e.position if e.pressed else Vector2.INF; get_viewport().set_input_as_handled(); return
		if not e.pressed:
			if e.button_index == MOUSE_BUTTON_LEFT:
				if dragging and town.placing != "" and not town.moving.is_empty(): town.try_place()
				dragging = false; press_at = Vector2.INF
			return
		match e.button_index:
			MOUSE_BUTTON_LEFT:
				if not fitting.is_empty(): _fit_click()
				elif town.placing != "": town.try_place(); _after_place()
				else:
					var b: Dictionary = town.piece_at(town.get_global_mouse_position())
					if b.is_empty(): deselect()
					else:
						if sel.is_empty() or int(sel.uid) != int(b.uid): select(b)
						press_at = e.position
			MOUSE_BUTTON_RIGHT:
				if not fitting.is_empty(): fitting = []; marks.queue_redraw(); _redraw_tiles()
				elif town.placing != "": town.stop_placing(); picked = ""; _redraw_tiles(); _show_info()
				else: deselect()
			MOUSE_BUTTON_WHEEL_UP:
				if town.placing != "" and town.can_turn(town.placing): town.turn_placing(-1)
				else: step_zoom(1)
			MOUSE_BUTTON_WHEEL_DOWN:
				if town.placing != "" and town.can_turn(town.placing): town.turn_placing(1)
				else: step_zoom(-1)
		get_viewport().set_input_as_handled()
	elif e is InputEventMouseMotion and pan_from != Vector2.INF:
		world.cam.position -= e.relative / zoom; _clamp_view(); get_viewport().set_input_as_handled()
func _after_place() -> void:
	if town.placing == "": picked = ""
	_redraw_tiles(); _show_info()

func _process(dt: float) -> void:
	if not is_instance_valid(world) or world.player == null: return
	if not world.in_shop(): close(); return
	var v := Vector2.ZERO
	if Input.is_physical_key_pressed(KEY_A) or Input.is_physical_key_pressed(KEY_LEFT): v.x -= 1
	if Input.is_physical_key_pressed(KEY_D) or Input.is_physical_key_pressed(KEY_RIGHT): v.x += 1
	if Input.is_physical_key_pressed(KEY_W) or Input.is_physical_key_pressed(KEY_UP): v.y -= 1
	if Input.is_physical_key_pressed(KEY_S) or Input.is_physical_key_pressed(KEY_DOWN): v.y += 1
	if v != Vector2.ZERO: world.cam.position += v.normalized() * PAN * dt / zoom; _clamp_view()
	# a press on the picked-out piece that moves a few pixels picks it up and carries it
	if press_at != Vector2.INF and not sel.is_empty() and Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT) and get_viewport().get_mouse_position().distance_to(press_at) > 5.0 and town.placing == "":
		var b := sel; press_at = Vector2.INF; dragging = true; _move(b)
	var hp: Dictionary = {} if (over_ui() or town.placing != "") else town.piece_at(town.get_global_mouse_position())
	if (hp.is_empty() and not hover_piece.is_empty()) or (not hp.is_empty() and (hover_piece.is_empty() or int(hp.uid) != int(hover_piece.uid))): hover_piece = hp; marks.queue_redraw()
	if not sel.is_empty():
		if town.by_uid(int(sel.uid)).is_empty(): deselect()
		else: _place_sel(); marks.queue_redraw()
	var t := String(hud.hint.text)
	if town.placing == "":
		t = {"decor": "Pick a piece below to place it, or click one in the shop to change it.",
			"stations": "Click a station in the list to place it, or one in the shop to move or remove it.",
			"outside": "Window pieces go in the panes of the front window; the rest stand on the pavement.",
			"rooms": "Pick new walls or a new floor for the %s." % String(Decor.ROOMS[room_id]).to_lower()}[tab]
		if not fitting.is_empty(): t = "Click the %s it should replace.  Right click to keep it for later." % String(DB.BUILDINGS[fitting[0]].name)
		if not sel.is_empty(): t = "Drag it to move it.  R turns it, F flips it, Delete puts it away.  Right click to let go."
	elif not town.is_paving(): t = t.replace("Right click to cancel.", "Right click to stop placing.")
	if hint.text != t: hint.text = t; hint_bg.reset_size()
	if stations != null: hint_bg.position = Vector2(roundf((StationShelf.W + 640.0) / 2.0 - hint_bg.size.x / 2.0), 357.0 - hint_bg.size.y)
	else: hint_bg.position = Vector2(roundf(320.0 - hint_bg.size.x / 2.0), 360.0 - TRAY_H - hint_bg.size.y - 3.0)
	_refresh_meter()

func _acted(rec: Dictionary) -> void:
	undo_stack.append(rec)
	if undo_stack.size() > 40: undo_stack.pop_front()
	_refresh_meter()
func undo() -> void:
	if town.placing != "": town.stop_placing()
	if undo_stack.is_empty(): Sfx.play("error"); return
	deselect(); var rec: Dictionary = undo_stack.pop_back(); var why: String = town.undo(rec)
	if why != "": G.toast.emit(why + ".", "house"); Sfx.play("error")
	_refresh_meter(); _redraw_tiles(); _show_info()
func _changed() -> void:
	if meter != null: meter.queue_redraw()
	_redraw_tiles()


# ------------------------------------------------------------------ one tile of the tray
class Tile extends Button:
	## A piece, a paint or a finish in the tray: a sunk slot of the kit with the thing in it at its own size (halved if it is big),
	## what it adds to appeal in one corner and how many you have put away in the other. One you cannot place yet is dimmed.
	var screen
	var kind := "piece"                  # "piece", "paint", "frame", "wall" or "floor"
	var id := ""
	func setup(s, k: String, i: String) -> void:
		screen = s; kind = k; id = i; custom_minimum_size = DecorScreen.TILE; flat = true; focus_mode = Control.FOCUS_NONE
		for st in ["normal", "hover", "pressed", "focus", "disabled"]: add_theme_stylebox_override(st, StyleBoxEmpty.new())
		mouse_entered.connect(func(): screen.hover_tile = key(); screen._show_info(); queue_redraw())
		mouse_exited.connect(func():
			if screen.hover_tile == key(): screen.hover_tile = ""; screen._show_info()
			queue_redraw())
		if kind == "piece": tooltip_text = String(DB.BUILDINGS[id].name)
	func key() -> String: return id if kind == "piece" else "%s:%s" % [kind, id]
	func on() -> bool:
		match kind:
			"piece": return screen.picked == id and screen.town.placing == id
			"paint", "frame", "awning": return Decor.facade(kind) == id
			_: return ShopRoom.finish_of(screen.room_id, kind) == id
	func _draw() -> void:
		var W := DecorScreen.TILE.x; var H := DecorScreen.TILE.y; var well := Rect2(1, 1, W - 2, H - 2)
		var lit := on(); var hov := is_hovered()
		draw_style_box(UIKit.piece("sunk_slot_hover" if hov and not lit else "sunk_slot", 4, 4, 4, 4, 0, 0, 0, 0), well)
		var view := Rect2(4, 4, W - 8, H - 8)
		match kind:
			"piece": _piece(view)
			"paint", "frame", "awning": _paint(view)
			_: _finish(view)
		if lit:
			draw_rect(well.grow(-1), UIKit.GOLD, false, 2.0); draw_rect(well.grow(-3), Color(1, 0.9, 0.5, 0.35), false, 1.0)
	func _piece(view: Rect2) -> void:
		var d: Dictionary = DB.BUILDINGS[id]; var locked: bool = G.build_lock(id) != ""; var st := G.stored(id)
		var ok := not locked and (st > 0 or G.can_pay(d.cost))
		var tex: Texture2D = DB.fixture_tex(id, 0, 1); var sz := tex.get_size(); var k := 1.0
		if sz.x > view.size.x + 6.0 or sz.y > view.size.y + 4.0: k = 0.5
		var dst := Rect2(floorf(view.get_center().x - sz.x * k / 2.0), floorf(view.end.y - 3.0 - sz.y * k), sz.x * k, sz.y * k)
		if dst.position.y < view.position.y: dst.position.y = view.position.y
		var vis := dst.intersection(view)
		if vis.size.x > 0.0 and vis.size.y > 0.0:
			draw_texture_rect_region(tex, vis, Rect2((vis.position - dst.position) / k, vis.size / k), Color.WHITE if ok else Color(0.55, 0.5, 0.5, 0.85))
		var th := String(d.get("theme", ""))
		if Decor.is_decor(id) and th != "": draw_rect(Rect2(5, DecorScreen.TILE.y - 5, DecorScreen.TILE.x - 10, 2), UIKit.snap(Color(Decor.THEMES[th][1])))
		if locked: draw_texture_rect(DB.icon("lock"), Rect2(DecorScreen.TILE.x - 18, 3, 16, 16), false)
		elif st > 0: _chip(str(st), UIKit.SLATE, Vector2(DecorScreen.TILE.x - 3, 3), true)
		if Decor.is_decor(id) and int(d.get("appeal", 0)) > 0: _chip("+%d" % int(d.appeal), UIKit.GREEN if ok else UIKit.SLATE, Vector2(3, 3), false)
		if not ok and not locked: draw_rect(Rect2(5, DecorScreen.TILE.y - 5, DecorScreen.TILE.x - 10, 2), UIKit.RED)
	func _paint(view: Rect2) -> void:
		var t: Array = Decor.front_table(kind)[id]; var c := Decor.awning_col(id) if kind == "awning" else Color(String(t[1]))
		var r := Rect2(view.position + Vector2(5, 6), view.size - Vector2(10, 12))
		draw_rect(r.grow(1), UIKit.NIGHT)
		if kind == "awning":                                           # a short run of the awning: stripes of the colour and cream, with a scalloped hem
			draw_rect(r, Color("efe9dd"))
			for i in range(0, int(r.size.x), 8): draw_rect(Rect2(r.position.x + i, r.position.y, minf(4.0, r.size.x - i), r.size.y - 5), c)
			for i in range(0, int(r.size.x), 6): draw_rect(Rect2(r.position.x + i + 1, r.end.y - 5, 4, 3), c.darkened(0.25))
			draw_rect(Rect2(r.position, Vector2(r.size.x, 2)), c.darkened(0.35))
		elif kind == "paint":                                          # a panel of the front: the colour, a lit edge and a sunk inner panel
			draw_rect(r, c); draw_rect(Rect2(r.position, Vector2(r.size.x, 1)), c.lightened(0.25)); draw_rect(r.grow(-4), c.darkened(0.3), false, 1.0)
		else:                                                          # a window frame: posts and a sill around a pane of sky
			draw_rect(r, Color("a6cde6")); draw_rect(Rect2(r.position, Vector2(r.size.x, r.size.y / 2.0)), Color("cfedfb"))
			for fr in [Rect2(r.position, Vector2(r.size.x, 3)), Rect2(r.position.x, r.end.y - 4, r.size.x, 4), Rect2(r.position, Vector2(3, r.size.y)), Rect2(r.end.x - 3, r.position.y, 3, r.size.y), Rect2(r.get_center().x - 1, r.position.y, 2, r.size.y)]:
				draw_rect(fr, c); draw_rect(Rect2(fr.position, Vector2(fr.size.x, 1)), c.lightened(0.2))
		if int(t[2]) > 0: _chip("+%d" % int(t[2]), UIKit.GREEN, Vector2(3, 3), false)
	func _finish(view: Rect2) -> void:
		ShopRoom.load_pieces(); var at: Dictionary = ShopRoom.fin_at; var r := view.grow(-1)
		draw_rect(r.grow(1), UIKit.NIGHT)
		if kind == "wall":
			var a: Array = at.walls[id]
			for x in range(int(r.position.x), int(r.end.x), 16):
				var cw := minf(16.0, r.end.x - x); draw_texture_rect_region(ShopRoom.fin_tex, Rect2(x, r.position.y, cw, r.size.y), Rect2(float(a[0]), float(a[1]) + 0.0, cw, r.size.y))
		elif id == "":
			draw_rect(r, Color("875933"))
			for y in range(int(r.position.y) + 4, int(r.end.y), 6): draw_rect(Rect2(r.position.x, y, r.size.x, 1), Color("693e1f"))
		else:
			var a: Array = at.floors[id]; draw_texture_rect_region(ShopRoom.fin_tex, r, Rect2(float(a[0]), float(a[1]), r.size.x, r.size.y))
		var pts := int((Decor.WALL_FINISHES if kind == "wall" else Decor.FLOOR_FINISHES)[id][1])
		if pts > 0: _chip("+%d" % pts, UIKit.GREEN, Vector2(3, 3), false)
	func _chip(text: String, body: Color, at: Vector2, right: bool) -> void:
		var f: Font = DB.fonts["Jersey10-Regular"]; var tw := ceilf(f.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, 12).x)
		var r := Rect2(at.x - (tw + 6.0 if right else 0.0), at.y, tw + 6.0, 12)
		draw_style_box(UIKit.chip_box(body), r); draw_string(f, Vector2(r.position.x + 3, r.position.y + 9), text, HORIZONTAL_ALIGNMENT_LEFT, -1, 12, UIKit.CREAM)
