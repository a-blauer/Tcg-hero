class_name DecorScreen
extends Control
## 0.93.0: the Decorate screen, on B in the shop. The shop stays in view, with a band along the top (what you are dressing, the shop's
## appeal as you go, Undo and Done) and a tray along the bottom (the pieces, a row of kinds to pick from, and a card about the one under
## the mouse). Pick a piece to place it, as many as you like; click one in the shop to move, turn, paint, flip or put it away; drag one to
## move it. The view pans with WASD, the arrow keys, the middle mouse button or by dragging the floor, and the mouse wheel steps it in and out.

const TOP_H := 26.0
const FOLD_W := 0.0                      # 1.21.0: what is left of the list when it is folded away: only its tab
static var folded := false
const PAN := 240.0                       # pixels a second, at zoom 1

static var tab := "stations"             # "stations", "decor", "outside" or "rooms"
static var kind := ""                    # Decor: the kind of piece shown ("" for every kind)
static var theme_set := ""               # Decor: the set shown ("" for every set)
static var stored_only := false          # Decor and Outside: only what you have put away
static var out_part := "street"          # Outside: "street", "window" or "front"
static var room_id := "front"            # Rooms: whose walls and floor

const DECOR_KINDS := [["", "All"], ["furniture", "Furniture"], ["wall", "On walls"], ["rug", "Rugs"], ["plant", "Plants"], ["light", "Lights"], ["showpiece", "Showpieces"], ["part", "Walls and pillars"], ["over", "Ceiling"]]
const TABS := [["stations", "Stations"], ["decor", "Decor"], ["outside", "Outside"], ["rooms", "Rooms"]]

var hud
var world
var town
var top: PanelContainer
var stations: StationShelf              # 1.7.0: the Stations page: a list down the side
var shelf: DecorShelf                   # 1.10.1: and the same for Decor, Outside and Rooms
var try_bar: PanelContainer             # 1.10.1: a finish being tried on: what it is, what it costs, Confirm and Cancel
var hint: Label
var hint_bg: PanelContainer
var meter: Control
var undo_btn: Button
var fold_btn: Button                    # the tab at the edge of the list that folds it away and brings it back
var tab_btns := {}
var sel_bar: PanelContainer
var sel_swatches: HBoxContainer
var marks: Node2D
var sel := {}                            # the placed piece you clicked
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
	_build_top(); _build_sel()
	hint_bg = PanelContainer.new(); hint_bg.theme_type_variation = "Dark"; hint_bg.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_child(hint_bg)
	hint = UIKit.label("", "Light"); hint.add_theme_font_size_override("font_size", 12); hint.mouse_filter = Control.MOUSE_FILTER_IGNORE; hint_bg.add_child(hint)
	fold_btn = UIKit.button("", func(): fold(not folded), "Small"); fold_btn.name = "Fold"; fold_btn.custom_minimum_size = Vector2(16, 40); fold_btn.size = Vector2(16, 40); add_child(fold_btn)
	refresh_tray(); _refresh_meter(); _fold_look()
	world.cam.position.x -= side_w() / 2.0 / zoom; _clamp_view()      # 1.21.0: what was in the middle of the screen is in the middle of what the list leaves open
	modulate.a = 0.0; create_tween().tween_property(self, "modulate:a", 1.0, 0.15)
	Sfx.play("ui_open", 0.8)

func close() -> void:
	drop_try()
	if town.placing != "": town.stop_placing()
	if town.acted.is_connected(_acted): town.acted.disconnect(_acted)
	if G.changed.is_connected(_changed): G.changed.disconnect(_changed)
	if is_instance_valid(marks): marks.queue_free()
	_camera_close(); Sfx.play("ui_close", 0.8)
	hud.decor = null; queue_free()

# ------------------------------------------------------------------ the view
func _camera_open() -> void:
	var cam: Camera2D = world.cam; keep_zoom = cam.zoom; keep_limits = [cam.limit_left, cam.limit_top, cam.limit_right, cam.limit_bottom]
	_measure(); zoom = cam.zoom.x; _apply_zoom(zoom); has_view = true
func _measure() -> void:
	## How far the view may go: the shop, and the street in front of it.
	var r: Rect2i = world.up_bounds() if floor_up else world.shop_bounds()
	var px := Rect2(Vector2(r.position) * DB.TILE, Vector2(r.size) * DB.TILE)
	if not floor_up:
		var sr: Rect2i = town.street_rect(); px = px.merge(Rect2(Vector2(sr.position) * DB.TILE, Vector2(sr.size) * DB.TILE)).grow_individual(0, 0, 0, 10)
		px = px.merge(Rect2(px.position.x, float(world.shop_top() * DB.TILE), 1, 1))
	bounds = px.grow_individual(24, 30, 24, 18)
var has_view := false                    # this screen moves the camera just now
func hold_view() -> void:
	## 2.0.1: The shop is drawn again while this screen has the view (a color tried on, the window resized): the view stays where you have it, and moves as freely as before.
	## (World._limits held it to the walls of the shop from the first preview on: "im not able to freely move the camera when previewing", and the front you were painting was out of sight.)
	_measure(); var st := zoom_steps(); var z := float(st[0])
	for s in st: if absf(float(s) - zoom) < absf(z - zoom): z = float(s)
	_apply_zoom(z)
func _camera_close() -> void:
	has_view = false; var cam: Camera2D = world.cam; cam.position = Vector2.ZERO; cam.zoom = keep_zoom
	if keep_limits.size() == 4: cam.limit_left = keep_limits[0]; cam.limit_top = keep_limits[1]; cam.limit_right = keep_limits[2]; cam.limit_bottom = keep_limits[3]
	world._limits()
func side_w() -> float: return FOLD_W if folded else StationShelf.W
func fold(on: bool) -> void:
	## 1.21.0: the list folds away, so the whole shop can be seen and reached (Tab, or the tab at its edge).
	if folded == on: return
	var was := side_w(); folded = on; Sfx.play("ui_click", 0.8 if on else 1.0); _fold_look(); world.cam.position.x += (was - side_w()) / 2.0 / zoom; _apply_zoom(zoom)
func _fold_look() -> void:
	for s in [stations, shelf]: if s != null: s.visible = not folded
	move_child(fold_btn, 0)                                          # under the card beside the list
	fold_btn.text = ">" if folded else "<"; fold_btn.position = Vector2(side_w() + (2.0 if folded else 1.0), 172); fold_btn.tooltip_text = "Show the list (Tab)" if folded else "Hide the list (Tab)"
func zoom_steps() -> Array: return G.scale_steps(0.5, 2.0)
func _apply_zoom(z: float) -> void:
	## The view stops at the shop's edges, with room under the tray and over the band, so every corner can be brought into the open.
	var cam: Camera2D = world.cam; zoom = z; cam.zoom = Vector2(z, z)
	var half := Vector2(320.0, 180.0) / z; var extra_top := TOP_H / z; var extra_bot := 14.0 / z
	var b := bounds.grow_individual((side_w() + 130.0) / z, extra_top + 90.0 / z, 130.0 / z, extra_bot + 80.0 / z)      # 1.21.0: and a good way past them: anything in the shop can be brought well clear of the list and the bands (it stopped right at the list, under the card)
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
	var o := open_part(); world.cam.position = p - (o.get_center() - Vector2(320, 180)) / zoom - world.player.position; _clamp_view()      # in the middle of what the list, the band and the card leave open
func open_part() -> Rect2:
	## What is left of the screen to see the shop in.
	var low := 338.0 if try_bar == null else try_bar.position.y - 2.0; return Rect2(side_w(), TOP_H, 640.0 - side_w(), low - TOP_H)
func show_px(r: Rect2) -> void:
	## 2.0.1: Moves the view to a part of the shop, unless a good part of it is in sight already: wherever you have moved the view yourself, it stays.
	var o := open_part(); var at: Vector2 = world.player.position + world.cam.position; var seen := Rect2(at + (o.position - Vector2(320, 180)) / zoom, o.size / zoom)
	if seen.intersection(r).get_area() < 0.5 * minf(r.size.x, seen.size.x) * minf(r.size.y, seen.size.y): look_at_px(Vector2(clampf(at.x, r.position.x, r.end.x) if r.size.x > seen.size.x else r.get_center().x, r.get_center().y))

# ------------------------------------------------------------------ the band along the top
func _build_top() -> void:
	top = PanelContainer.new(); top.theme_type_variation = "HeroSlim"; top.position = Vector2(0, 0); top.size = Vector2(640, TOP_H); top.custom_minimum_size = top.size; top.mouse_filter = Control.MOUSE_FILTER_STOP; top.mouse_force_pass_scroll_events = false; add_child(top)
	var row := UIKit.hbox(2); top.add_child(row)
	var ttl := UIKit.label("Build", "LightStrong"); ttl.add_theme_font_size_override("font_size", 16); ttl.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(ttl); row.add_child(UIKit.spacer(8))
	for t in TABS:
		var b := Button.new(); b.text = String(t[1]); b.theme_type_variation = "Tab"; b.toggle_mode = true; b.focus_mode = Control.FOCUS_NONE
		b.set_pressed_no_signal(tab == t[0]); b.pressed.connect(set_tab.bind(String(t[0]))); b.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(b); tab_btns[String(t[0])] = b
	row.add_child(UIKit.spacer()); row.get_child(row.get_child_count() - 1).size_flags_horizontal = Control.SIZE_EXPAND_FILL
	meter = Control.new(); meter.custom_minimum_size = Vector2(212, 22); meter.size_flags_vertical = Control.SIZE_SHRINK_CENTER; meter.mouse_filter = Control.MOUSE_FILTER_STOP; meter.draw.connect(_draw_meter); row.add_child(meter)
	row.add_child(UIKit.spacer(6))
	undo_btn = UIKit.button("Undo", undo, "Ghost"); undo_btn.size_flags_vertical = Control.SIZE_SHRINK_CENTER; undo_btn.tooltip_text = "Undo the last change (Ctrl+Z)"; row.add_child(undo_btn)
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
	meter.tooltip_text = "\n".join(["Inside: the shop itself. It keeps customers browsing and spending.", "Street: the windows, the sidewalk and the paint. It brings far more people in.", "%s +%d%% customers from appeal."]) % [("Next level: %s at %d." % [Decor.level_name(float(span[1])), int(span[1])]) if float(span[1]) > 0.0 else "This is the highest level.", int(round(G.appeal_traffic() * 100.0))]
func _refresh_meter() -> void:
	if meter != null: meter.queue_redraw()
	if undo_btn != null: undo_btn.disabled = undo_stack.is_empty()

# ------------------------------------------------------------------ the list down the side
func set_tab(t: String) -> void:
	if town.placing != "": town.stop_placing()
	drop_try(); tab = t; picked = ""; deselect()
	for k in tab_btns: tab_btns[k].set_pressed_no_signal(k == t)
	if t == "outside" and not floor_up: look_at_px(Vector2(float(town.street_rect().get_center().x) * DB.TILE, float(world.shop_rect().end.y) * DB.TILE))
	if t == "rooms": _look_room()
	_apply_zoom(zoom)
	Sfx.play("ui_click", 0.7); refresh_tray(); marks.queue_redraw()

func _pill(text: String, on: bool, cb: Callable, tip := "") -> Button:
	var b := Button.new(); b.text = text; b.theme_type_variation = "Pill"; b.toggle_mode = true; b.focus_mode = Control.FOCUS_NONE; b.set_pressed_no_signal(on)
	b.add_theme_font_size_override("font_size", 12); b.pressed.connect(cb); b.size_flags_vertical = Control.SIZE_SHRINK_CENTER; b.tooltip_text = tip; return b

func refresh_tray() -> void:
	## The list for the page you are on, made again.
	var was := stations.shown if stations != null else ""; var was2 := shelf.shown if shelf != null else ""
	if stations != null: stations.queue_free(); remove_child(stations); stations = null
	if shelf != null: shelf.queue_free(); remove_child(shelf); shelf = null
	if tab == "stations": stations = StationShelf.new(self); stations.shown = was; add_child(stations); move_child(stations, 0); _show_info()
	else: shelf = DecorShelf.new(self); shelf.shown = was2; add_child(shelf); move_child(shelf, 0)
	if fold_btn != null: _fold_look()

# ------------------------------------------------------------------ 1.10.1: trying a finish on
func try_on(part: String, id: String) -> void:
	## The shop as it would look, before anything is paid. part: "wall" or "floor" of the room chosen, or the front's "paint", "frame" or "awning".
	deselect()
	if DecorShelf.real(part) == id: drop_try(); return                 # what is there already: back to it
	Decor.trying = {"part": part, "id": id, "room": room_id if part in ["wall", "floor"] else ""}; Sfx.play("ui_click", 1.1); _repaint(); _fill_try(); _redraw_tiles()
	if part in ["wall", "floor"]: _look_room()
	else: _look_front()
func drop_try() -> void:
	if Decor.trying.is_empty(): return
	Decor.trying = {}; _repaint(); _fill_try(); _redraw_tiles()
func confirm_try() -> bool:
	var t := Decor.trying.duplicate()
	if t.is_empty(): return false
	Decor.trying = {}; var ok: bool = town.set_finish(String(t.room), String(t.part), String(t.id)) if t.part in ["wall", "floor"] else town.set_facade(String(t.part), String(t.id))
	if not ok: G.toast.emit("You need %s gold." % Coin.s(int(DecorShelf.price(String(t.part)).gold)), "gold"); Decor.trying = t
	_repaint(); _fill_try(); if ok: refresh_tray()
	return ok
func _repaint() -> void: town.net_look(); town.refresh_facade()
func _fill_try() -> void:
	if try_bar != null: try_bar.queue_free(); try_bar = null
	if Decor.trying.is_empty(): return
	var part := String(Decor.trying.part); var id := String(Decor.trying.id); var free_ := DecorShelf.is_free(part, id); var cost: Dictionary = {} if free_ else DecorShelf.price(part); var gain := DecorShelf.points(part, id) - DecorShelf.points(part, DecorShelf.real(part))
	try_bar = PanelContainer.new(); try_bar.theme_type_variation = "Card"; try_bar.mouse_filter = Control.MOUSE_FILTER_STOP; try_bar.mouse_force_pass_scroll_events = false; add_child(try_bar); var v := UIKit.vbox(3); try_bar.add_child(v)
	var h := UIKit.hbox(6); v.add_child(h); var sw := DecorShelf.Swatch.new(); sw.part = part; sw.id = id; sw.custom_minimum_size = Vector2(44, 30); h.add_child(sw); var tv := UIKit.vbox(-2); tv.size_flags_horizontal = Control.SIZE_EXPAND_FILL; h.add_child(tv)
	tv.add_child(UIKit.label("Preview: %s" % String(DecorShelf._table(part)[id][0]), "Strong"))
	var where: String = {"wall": "%s walls", "floor": "%s floor", "paint": "Shop front paint", "frame": "Window frames", "awning": "Awning"}[part]; if where.contains("%s"): where = where % String(Decor.ROOMS[room_id])
	var cl := UIKit.label("%s  ·  %s appeal" % [where, "no change in" if is_zero_approx(gain) else ("+" if gain > 0 else "-") + DecorShelf.num(absf(gain))], "Caption"); tv.add_child(cl)
	var b := UIKit.hbox(6); b.alignment = BoxContainer.ALIGNMENT_CENTER; v.add_child(b); var no := UIKit.button("Cancel", drop_try, "Small"); no.name = "TryCancel"; no.custom_minimum_size.x = 76; no.tooltip_text = "Keep what you have (Esc)"; b.add_child(no)
	var yes := UIKit.button("Confirm: %s" % ("free" if free_ else "%s gold" % Coin.s(int(cost.gold))), confirm_try, "GoldButton"); yes.name = "TryConfirm"; yes.custom_minimum_size.x = 118; yes.disabled = not G.can_pay(cost); yes.tooltip_text = "You need %s gold." % Coin.s(int(cost.gold)) if yes.disabled else "Pay for it and keep it"; b.add_child(yes)
	try_bar.reset_size(); try_bar.position = Vector2(roundf((side_w() + 640.0) / 2.0 - try_bar.get_combined_minimum_size().x / 2.0), 332.0 - try_bar.get_combined_minimum_size().y)

func _rooms() -> Array:
	if floor_up: return ["up"]
	return ["front", "back", "loft"] if world.has_loft() else ["front", "back"]
func _look_room() -> void:
	var r: Rect2i = {"front": world.shop_rect(), "back": world.back_rect(), "up": world.up_rect()}.get(room_id, world.loft_rect() if world.has_loft() else world.back_rect())
	if (room_id == "up") == floor_up: show_px(Rect2(Vector2(r.position) * DB.TILE, Vector2(r.size) * DB.TILE))
func _look_front() -> void:
	## The front wall, its windows and awning, and the sidewalk before it.
	if floor_up: return
	var r: Rect2i = world.shop_rect(); show_px(Rect2(Vector2(r.position.x, r.end.y - 2) * DB.TILE, Vector2(r.size.x, 4) * DB.TILE))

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
	if not fits(b): Sfx.play("error", 0.6); G.toast.emit("Click %s with an older model." % (("the " + String(DB.BUILDINGS[fitting[0]].name)) if DB.many(String(DB.BUILDINGS[fitting[0]].name)) else DB.an(String(DB.BUILDINGS[fitting[0]].name))), "house"); return
	var r := _piece_rect(b); var t := String(fitting[0]); var n := int(fitting[1])
	if Plans.fit(b, n):
		Sfx.play("build"); FxSheet.play(world.floor_fx, "dust_big", Vector2(r.get_center().x, r.end.y - 2.0), "sand"); G.toast.emit("The %s %s in." % [Plans.title(t, n), "are" if DB.many(Plans.title(t, n)) else "is"], "hammer")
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
	if shelf != null: for r in shelf.rows: r.queue_redraw()

# ------------------------------------------------------------------ the card about a piece
func _show_info() -> void:
	if stations != null and not sel.is_empty() and StationGuide.INFO.has(String(sel.type)): stations.explain(String(sel.type))
func _where(id: String) -> String:
	var at: Dictionary = DB.fix(id, 0)
	if Decor.is_decor(id):
		match Decor.spot(id):
			"wall": return "On a wall, %s, %d wide" % ["both rows" if Decor.is_tall(id) else "high or eye level", int(at.tw)]
			"rug": return "On the floor, under things"
			"over": return "Hangs from the ceiling"
			"window": return "In the window box" if Decor.slot(id) == "box" else "In the front window"
			"street": return "On the sidewalk outside"
			"part": return "A freestanding wall. Hang wall pieces on it."
		if DB.BUILDINGS[id].get("drag", false): return "Placed tile by tile. Hold to keep placing."
		return "Stands on the floor, %d by %d" % [int(at.tw), int(at.th)]
	return "%s, %d by %d" % [{"front": "Shop floor", "back": "Back room", "any": "Either room"}[DB.side_of(id)], int(at.tw), int(at.th)]
# ------------------------------------------------------------------ a piece in the shop, picked out
func _build_sel() -> void:
	sel_bar = PanelContainer.new(); sel_bar.theme_type_variation = "HeroSlim"; sel_bar.visible = false; sel_bar.mouse_filter = Control.MOUSE_FILTER_STOP; sel_bar.mouse_force_pass_scroll_events = false; add_child(sel_bar)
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
	add.call("Move", func(): _move(b), "Move it somewhere else. You can also drag it.")
	if town.can_turn(type): add.call("Turn", func(): _turn(b), "Rotate it (R)")
	if town.can_flip(b) and not counter: add.call("Flip", func(): town.flip_piece(b), "Flip it (F)")
	if not counter and Decor.spot(type) not in ["window"]:
		var pb: Button = add.call("Paint", func(): sel_swatches.visible = not sel_swatches.visible; sel_bar.reset_size(); _place_sel(), "Change its color")
		pb.toggle_mode = true
	if deco: add.call("Store", func(): _store(b), "Put it away in storage, free to place again (Delete)")
	elif not counter: add.call("Remove", func(): _store(b), "Remove it. You get back half of what it cost (Delete)", "Small")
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
	sel_bar.position = Vector2(clampf(x, side_w() + 4.0, 636.0 - sz.x), clampf(y, TOP_H + 18.0, 340.0 - sz.y))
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
		elif not Decor.trying.is_empty(): drop_try()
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
		elif k == KEY_TAB: fold(not folded)
		elif k in [KEY_EQUAL, KEY_KP_ADD]: step_zoom(1)
		elif k in [KEY_MINUS, KEY_KP_SUBTRACT]: step_zoom(-1)
		get_viewport().set_input_as_handled(); return
	if e is InputEventMouseButton:
		if e.button_index == MOUSE_BUTTON_MIDDLE: pan_from = e.position if e.pressed else Vector2.INF; get_viewport().set_input_as_handled(); return
		if e.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN] and over_ui(): get_viewport().set_input_as_handled(); return      # 1.25.1: a turn of the wheel over a list, a band or a button is not for the shop
		if not e.pressed:
			if e.button_index == MOUSE_BUTTON_LEFT:
				if dragging and town.placing != "" and not town.moving.is_empty(): town.try_place()
				dragging = false; press_at = Vector2.INF; pan_from = Vector2.INF
			return
		match e.button_index:
			MOUSE_BUTTON_LEFT:
				if not fitting.is_empty(): _fit_click()
				elif town.placing != "": town.try_place(); _after_place()
				else:
					var b: Dictionary = town.piece_at(town.get_global_mouse_position())
					if b.is_empty(): deselect(); pan_from = e.position      # 2.0.1: the floor can be dragged too, to move the view
					else:
						if sel.is_empty() or int(sel.uid) != int(b.uid): select(b)
						press_at = e.position
			MOUSE_BUTTON_RIGHT:
				if not fitting.is_empty(): fitting = []; marks.queue_redraw(); _redraw_tiles()
				elif not Decor.trying.is_empty(): drop_try()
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
		t = {"decor": "Click a piece in the list to place it, or one in the shop to move or store it.",
			"stations": "Click a station in the list to place it, or one in the shop to move or remove it.",
			"outside": "Click a piece in the list to place it in front of your shop." if out_part != "front" else "Click a color to preview it. You only pay when you confirm.",
			"rooms": "Click a finish to preview it. You only pay when you confirm."}[tab]
		if not Decor.trying.is_empty(): t = "This is only a preview. Confirm to keep it, or press Esc to go back."
		if not fitting.is_empty(): t = "Click the %s it should replace.  Right-click to keep it for later." % String(DB.BUILDINGS[fitting[0]].name)
		if not sel.is_empty(): t = "Drag it to move it.  R turns it, F flips it, Delete puts it away.  Right-click to let go."
	elif not town.is_paving(): t = t.replace("Right-click to cancel.", "Right-click to stop placing.")
	say_hint(t)
	_refresh_meter()

var hint_said := ["", -1.0]              # what the line at the foot says, and how wide the list was when it was laid out
func say_hint(t: String) -> void:
	## The line at the foot of the screen, in the middle of what the list leaves open. One that is too long for that (a reason why a piece cannot
	## stand there, and all the keys after it) is broken after its first sentence: it used to run off the edge of the screen.
	if hint_said == [t, side_w()]: return
	hint_said = [t, side_w()]; hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; hint.text = t; hint_bg.reset_size(); var i := t.find(".  ")
	if hint_bg.size.x > 640.0 - side_w() - 8.0 and i >= 0: hint.text = t.left(i + 1) + "\n" + t.substr(i + 1).strip_edges(); hint_bg.reset_size()
	hint_bg.position = Vector2(roundf((side_w() + 640.0) / 2.0 - hint_bg.size.x / 2.0), 357.0 - hint_bg.size.y)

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
	if shelf != null and is_inside_tree() and not refill: refill = true; _refill.call_deferred()
	else: _redraw_tiles()
var refill := false
func _refill() -> void:
	## What each piece would add, and what you can place, as things now stand.
	refill = false
	if shelf != null and is_instance_valid(shelf): var at := shelf.sc.scroll_vertical if shelf.sc != null else 0; shelf.fill(); if shelf.sc != null: shelf.sc.set_deferred("scroll_vertical", at)
