extends Node
## Game state, saving, and the rules that do not need the scene tree.

signal changed
signal toast(text: String, icon: String)
signal news(text: String, icon: String)     # the same, for things that can wait their turn: reports, ranks, the clock. Shown one at a time, a few seconds apart
signal journal_changed
signal level_up(level: int)
signal settings_changed

const SAVE_VERSION := 14      # 14 (0.67.0): each zone a quarter smaller again; as at 13      # 12 (0.49.0): the zones are half the size they were; what was found out there is forgotten, as at 11
var state := {}
var settings := {"master": 0.8, "music": 0.6, "sfx": 0.8, "amb": 0.8, "fullscreen": false, "mode": 0, "res": [1280, 720], "sharp": true, "fps": 0, "zoom": 1.0, "ui": 1.0, "shake": true, "shake_k": 1.0, "numbers": true, "grade": true, "dash": 1.0, "swing": 1.0, "parry": 0.24, "challenge": 1, "keys": {}, "flash122": true}
var slot := 0
var bonus := {}
var biome_level := {}
var zone_order: Array = []   # the zones from the city north, as the world laid them (World.generate)
var biome_center := {}      # biome -> Vector2 (tiles)
var staffed := {}           # building uid -> bool
var at_shop := false        # the owner is behind the counter: customers come in, and the clerks leave the selling to them
var hungry := false
var rng := RandomNumberGenerator.new()
var offline_report := {}

func _ready() -> void:
	if "--bake-roads" in OS.get_cmdline_user_args(): pass      # 1.8.0: the roads are baked for the game as it is played, without the tests' extra dungeon (Greenmeadow's were out of date in every build since 1.7.0)
	elif "--smoke" in OS.get_cmdline_user_args() or "--nethost" in OS.get_cmdline_user_args() or "--netjoin" in OS.get_cmdline_user_args(): test_dungeon = String(DB.ZONE_ORDER[0])
	rng.randomize(); adopt_old_saves(); load_settings(); _input_map()
	get_window().size_changed.connect(_window_resized)

const OLD_NAMES := ["TCG Tamer"]                                  # what the game used to be called: saves made under these names are brought across
func adopt_old_saves(here := "", base := "") -> int:
	## Copies saves and settings from the folder an earlier name of the game kept them in. Nothing already here is replaced, and the old folder is left alone. Returns how many files came across.
	if here == "": here = OS.get_user_data_dir()
	if base == "": base = here.get_base_dir()
	var n := 0
	for nm in OLD_NAMES:
		var old: String = base.path_join(String(nm))
		if old == here or not DirAccess.dir_exists_absolute(old): continue
		for f in DirAccess.get_files_at(old):
			if f.ends_with(".json") and not FileAccess.file_exists(here.path_join(f)) and DirAccess.copy_absolute(old.path_join(f), here.path_join(f)) == OK: n += 1
	return n

func _input_map() -> void:
	var keys := {"move_left": [KEY_A, KEY_LEFT], "move_right": [KEY_D, KEY_RIGHT], "move_up": [KEY_W, KEY_UP], "move_down": [KEY_S, KEY_DOWN], "dash": [KEY_SPACE, KEY_SHIFT],
		"interact": [KEY_E], "potion": [KEY_Q], "skill1": [KEY_1], "skill2": [KEY_2], "skill3": [KEY_3], "skill4": [KEY_4], "skill5": [KEY_5], "skills": [KEY_K], "bag": [KEY_TAB, KEY_I], "cards": [KEY_C], "map": [KEY_M], "journal": [KEY_J], "shop": [KEY_H], "profs": [KEY_P], "build": [KEY_B], "tools": [KEY_R], "swap": [KEY_T], "work": [KEY_F], "pause": [KEY_ESCAPE]}
	for a in keys:
		if not InputMap.has_action(a): InputMap.add_action(a)
		for k in keys[a]:
			var e := InputEventKey.new(); e.physical_keycode = k; InputMap.action_add_event(a, e)
	for a in [["attack", MOUSE_BUTTON_LEFT], ["special", MOUSE_BUTTON_RIGHT]]:
		if not InputMap.has_action(a[0]): InputMap.add_action(a[0])
		var m := InputEventMouseButton.new(); m.button_index = a[1]; InputMap.action_add_event(a[0], m)
	for a in settings.keys:
		if InputMap.has_action(a): rebind(a, int(settings.keys[a]), false)
	for jb in [["attack", JOY_BUTTON_X], ["special", JOY_BUTTON_B], ["dash", JOY_BUTTON_A], ["interact", JOY_BUTTON_Y], ["potion", JOY_BUTTON_LEFT_SHOULDER], ["bag", JOY_BUTTON_BACK], ["pause", JOY_BUTTON_START], ["tools", JOY_BUTTON_DPAD_UP], ["swap", JOY_BUTTON_LEFT_STICK], ["skill1", JOY_BUTTON_RIGHT_SHOULDER], ["skill2", JOY_BUTTON_DPAD_DOWN], ["skill3", JOY_BUTTON_RIGHT_STICK], ["skill4", JOY_BUTTON_DPAD_LEFT], ["skill5", JOY_BUTTON_DPAD_RIGHT]]:
		var je := InputEventJoypadButton.new(); je.button_index = jb[1]; InputMap.action_add_event(jb[0], je)
	for ja in [["move_left", JOY_AXIS_LEFT_X, -1.0], ["move_right", JOY_AXIS_LEFT_X, 1.0], ["move_up", JOY_AXIS_LEFT_Y, -1.0], ["move_down", JOY_AXIS_LEFT_Y, 1.0], ["attack", JOY_AXIS_TRIGGER_RIGHT, 1.0], ["special", JOY_AXIS_TRIGGER_LEFT, 1.0]]:
		var jm := InputEventJoypadMotion.new(); jm.axis = ja[1]; jm.axis_value = ja[2]; InputMap.action_add_event(ja[0], jm)

# ------------------------------------------------------------------ settings
func load_settings() -> void:
	if FileAccess.file_exists("user://settings.json"):
		var d = JSON.parse_string(FileAccess.open("user://settings.json", FileAccess.READ).get_as_text())
		if d is Dictionary:
			for k in d: settings[k] = d[k]
			if not d.has("flash122") and is_equal_approx(float(settings.get("parry", 0.2)), 0.2): settings["parry"] = 0.24      # 1.22.0: whoever never moved it gets the new one: raise your shield at the flash and it is a parry
			settings["flash122"] = true
			if not d.has("amb"): settings["amb"] = float(settings.get("sfx", 0.8))      # 1.29.1: background sounds have a slider of their own; they went by the one for effects
			if not bool(settings.get("shake", true)): settings["shake"] = true; settings["shake_k"] = 0.0      # 1.13.1: how much the screen shakes is a slider now; off was off
			if not d.has("mode") and bool(d.get("fullscreen", false)): settings.mode = 1          # a settings file from before there were three screen modes
	apply_settings()

func save_settings() -> void:
	FileAccess.open("user://settings.json", FileAccess.WRITE).store_string(JSON.stringify(settings)); apply_settings()

const SCREEN_MODES := ["Windowed", "Borderless", "Full screen"]
const WINDOW_SIZES := [[640, 360], [960, 540], [1280, 720], [1366, 768], [1600, 900], [1920, 1080], [2560, 1440], [3200, 1800], [3840, 2160]]
const FRAME_RATES := [0, 30, 60, 120, 144, 240, -1]           # 0 follows the monitor; -1 is no limit
var pixel_test := 0.0            # tests set this to stand in for a window of a given size
var _shown := [-1, Vector2i.ZERO]  # the screen mode and window size last asked for, so nothing is set twice

func headless() -> bool: return DisplayServer.get_name() == "headless"

func screen_mode() -> int: return clampi(int(settings.get("mode", 0)), 0, 2)

func monitor_size() -> Vector2i:
	return Vector2i(1920, 1080) if headless() else DisplayServer.screen_get_size(DisplayServer.window_get_current_screen())

func window_size() -> Vector2i:
	var r: Array = settings.get("res", [1280, 720])
	return Vector2i(maxi(640, int(r[0])), maxi(360, int(r[1]))) if r.size() >= 2 else Vector2i(1280, 720)

func window_sizes() -> Array:
	## The window sizes on offer: the usual ones that fit this monitor, and the size the window has now if it was dragged to something else.
	var out := []; var m := monitor_size(); var cur := window_size(); var seen := false
	for r in WINDOW_SIZES:
		if int(r[0]) <= m.x and int(r[1]) <= m.y:
			out.append(Vector2i(int(r[0]), int(r[1])))
			if out[-1] == cur: seen = true
	if not seen: out.append(cur); out.sort_custom(func(a, b): return a.x * a.y < b.x * b.y)
	return out

func picture_size() -> Vector2i:
	## The size the game is drawn at: the window, or the whole monitor in either full screen mode.
	return window_size() if screen_mode() == 0 else monitor_size()

func pixel_scale() -> float:
	## How many screen pixels one game pixel covers at this size.
	if pixel_test > 0.0: return pixel_test
	var ws := Vector2(picture_size()) if headless() else Vector2(get_window().size)
	var s := minf(ws.x / 640.0, ws.y / 360.0)
	return maxf(1.0, floorf(s + 0.001)) if bool(settings.get("sharp", true)) else maxf(0.5, s)

func scale_steps(lo: float, hi: float) -> Array:
	## The sizes a slider may stop at. With sharp pixels on, only sizes that land on whole screen pixels; otherwise every 5%.
	var out := []
	if bool(settings.get("sharp", true)):
		var s := pixel_scale()
		for n in range(int(ceil(lo * s - 0.02)), int(floor(hi * s + 0.02)) + 1):
			if n >= 1: out.append(n / s)
	else:
		for n in range(int(round(lo * 20.0)), int(round(hi * 20.0)) + 1): out.append(n / 20.0)
	if out.is_empty(): out.append(1.0)
	return out

func snap_scale(v: float, lo: float, hi: float) -> float:
	var best := 1.0; var gap := 99.0
	for x in scale_steps(lo, hi):
		if absf(x - v) < gap - 0.0001: gap = absf(x - v); best = x
	return best

const UI_RANGE := [0.5, 1.5]       # 1.9.0: larger than normal too (Slide sees to the windows that would not fit)
const ZOOM_RANGE := [0.66, 2.0]
func ui_scale() -> float: return snap_scale(float(settings.get("ui", 1.0)), UI_RANGE[0], UI_RANGE[1])
func view_zoom() -> float: return snap_scale(float(settings.get("zoom", 1.0)), ZOOM_RANGE[0], ZOOM_RANGE[1])

func frame_rate_name(i: int) -> String:
	var f: int = FRAME_RATES[clampi(i, 0, FRAME_RATES.size() - 1)]
	return "Match the monitor" if f == 0 else ("No limit" if f < 0 else "%d per second" % f)

func apply_settings() -> void:
	AudioServer.set_bus_volume_db(0, linear_to_db(max(0.0001, settings.master)))
	settings.fullscreen = screen_mode() != 0
	var win := get_window()
	if win != null:
		win.content_scale_stretch = Window.CONTENT_SCALE_STRETCH_INTEGER if bool(settings.get("sharp", true)) and not OS.has_feature("web") else Window.CONTENT_SCALE_STRETCH_FRACTIONAL
		if OS.has_feature("web"): return                                # in a browser the page sets the size: fill whatever it gives, at any scale
		if not headless():
			win.min_size = Vector2i(640, 360)
			var mode := screen_mode(); var want: int = [DisplayServer.WINDOW_MODE_WINDOWED, DisplayServer.WINDOW_MODE_FULLSCREEN, DisplayServer.WINDOW_MODE_EXCLUSIVE_FULLSCREEN][mode]
			if int(_shown[0]) != mode:
				if DisplayServer.window_get_mode() != want: DisplayServer.window_set_mode(want)
				_shown = [mode, Vector2i.ZERO]
			if mode == 0 and _shown[1] != window_size():
				var sz := window_size(); _shown[1] = sz
				if win.size != sz:
					var scr := DisplayServer.screen_get_usable_rect(DisplayServer.window_get_current_screen())
					win.size = sz; win.position = scr.position + (scr.size - sz) / 2
			var f: int = FRAME_RATES[clampi(int(settings.get("fps", 0)), 0, FRAME_RATES.size() - 1)]
			DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_ENABLED if f == 0 else DisplayServer.VSYNC_DISABLED); Engine.max_fps = maxi(0, f)
	settings_changed.emit()

func _window_resized() -> void:
	## The window changed size. If the player dragged it, remember the size, so it is the same next time.
	if not headless() and screen_mode() == 0 and DisplayServer.window_get_mode() == DisplayServer.WINDOW_MODE_WINDOWED:
		var sz := get_window().size
		if sz != window_size() and sz.x >= 640 and sz.y >= 360:
			settings.res = [sz.x, sz.y]; _shown[1] = sz
			FileAccess.open("user://settings.json", FileAccess.WRITE).store_string(JSON.stringify(settings))
	settings_changed.emit()

func set_screen_mode(m: int) -> void:
	settings.mode = clampi(m, 0, 2)
	if m != 0: settings.last_full = m
	save_settings()

func toggle_fullscreen() -> void:
	set_screen_mode(0 if screen_mode() != 0 else clampi(int(settings.get("last_full", 1)), 1, 2))

# ------------------------------------------------------------------ new / save / load
func fresh_player() -> Dictionary:
	## A tamer who has just walked in: what a joiner starts with in someone else's game.
	return {"x": 0.0, "y": 0.0, "hp": BASE_HP, "level": 1, "xp": 0, "weapon": "sword", "owned": ["sword"], "wlv": {"sword": 1}, "perks": [], "deck": [0, 0, 0, 0, 0, 0, 0, 0], "bag": {"items": {"potion": 2}, "packs": []}, "abil": 1}

const OLD_KIT := {"wood": 40, "stone": 25, "fiber": 12, "berries": 8, "woad": 6, "marigold": 8, "soot": 6, "potion": 2, "food": 20}      # what a new shop used to be handed; the tests still start from it
func new_game(town_name: String, biome: String, seed_: int, slot_: int) -> void:
	slot = slot_
	state = {"version": SAVE_VERSION, "seed": seed_, "town_name": town_name, "start_biome": biome, "time": DB.DAY_LEN * DB.DAY_START / 24.0 + 1.0, "day": 1, "gold": 60,
		"items": {}, "line": [], "q": {},      # nothing to build or print with: wood, stone, fiber and pigments all come from the islands
		"player": {"x": 0.0, "y": 0.0, "hp": BASE_HP, "level": 1, "xp": 0, "weapon": "sword", "owned": ["sword"], "wlv": {"sword": 1}, "perks": [], "deck": [0, 0, 0, 0, 0, 0, 0, 0], "bag": {"items": {"potion": 2}, "packs": []}, "abil": 1},
		"essences": [], "packs": [], "creatures": [], "cards": [], "codex": {}, "buildings": [], "crew": [], "away": [], "wages290": true, "shop380": true, "deck25": true, "shop_open": false, "hall_level": 1, "hall": [0, 0], "towns": {}, "seen": {},
		"journal": 0, "loads250": true, "plans17": true, "unlocks": [], "beat": {}, "plans360": true, "ranks260": true, "goals260": true, "goals360": true, "goals380": true, "goals390": true, "reps330": true, "next_uid": 1, "stats": {"kills": 0, "tamed": 0, "pressed": 0, "sold": 0, "earned": 0, "bred": 0, "duels": 0, "duel_wins": 0, "raids": 0, "caves": 0, "dungeons": 0, "bounties": 0, "chests": 0, "bosses": 0}, "saved_at": 0, "play_time": 0.0, "goals180": true, "goals240": true, "hall_fund": {}, "travel": {}, "scenes": {}, "starter": true,
		"relics": [], "studies": [], "ngplus": 0, "renown": 0, "tips": [], "raid_day": 0, "folk": [], "duel_day": {}, "ended": false, "boons": {"hp": 0, "mana": 0, "crit": 0, "atk": 0}, "poi": {}, "bounties": [], "bounty_day": 0, "mount": 0, "roads": [], "decor_store": {}, "decor93": true, "facade": {}, "finish": {}}
	offline_report = {}; recalc()

func new_game_plus() -> void:
	## Start the island over on a new seed. The tamer keeps everything they carry; the town, the map and the relics start again.
	var keep := state.duplicate(true); var b: String = keep.start_biome
	new_game(keep.town_name, b, hash([int(keep.seed), "plus", int(keep.ngplus)]) & 0x7fffffff, slot)
	for k in ["player", "cards", "essences", "codex", "seen", "studies", "boons", "stats", "renown", "gold", "next_uid", "play_time", "tips", "journal", "day", "folk"]: state[k] = keep[k]
	for k in ["wood", "stone", "fiber", "food", "potion", "paper"]: state.items[k] = max(int(state.items.get(k, 0)), int(keep.items.get(k, 0)))
	for c in state.cards: c.stall = false; c.show = false
	state.player["travel"] = []                                        # 1.14.0: the way north is bought again, as the town is built again
	state.ngplus = int(keep.ngplus) + 1; state.player.hp = 9999.0; recalc()

func uid() -> int:
	if Net.client(): Net.my_uid += 1; return Net.seat * 10000000 + Net.my_uid      # playing together, each joiner numbers what they make from a range of their own: no two games give the same number
	state.next_uid += 1; return int(state.next_uid)

# ------------------------------------------------------------------ 0.93.0: decorations put away
## A decoration you pick up goes into storage, by kind, and comes out again for nothing the next time you place one of that kind.
func stored(type: String) -> int: return int(state.get("decor_store", {}).get(type, 0))
func unstore(type: String, n := 1) -> void:
	## Take n of a kind out of storage (a negative n puts them back).
	if not state.has("decor_store"): state["decor_store"] = {}
	var left: int = stored(type) - n
	if left > 0: state.decor_store[type] = left
	else: state.decor_store.erase(type)
func store_add(type: String, n := 1) -> void: unstore(type, -n)
func stored_total() -> int:
	var c := 0
	for k in state.get("decor_store", {}): c += int(state.decor_store[k])
	return c

const SLOTS := 6                      # 2.0.0: six shops can be kept (three until then)
func save_path(s: int) -> String: return "user://save_%d.json" % s

func save_game() -> void:
	if state.is_empty(): return
	if Net.client(): Net.record_.rpc_id(1, Net.uid, state.player); return      # the save is the host's: a joiner's own tamer is kept in it
	state.saved_at = Time.get_unix_time_from_system()
	if get_tree().root.has_node("Main") and get_tree().root.get_node("Main").world != null and get_tree().root.get_node("Main").world.dig != null: get_tree().root.get_node("Main").world.dig.keep()
	var f := FileAccess.open(save_path(slot) + ".new", FileAccess.WRITE)      # 1.9.0: written aside and then put in place, so a crash or a full disk cannot leave half a save
	if f == null or not f.store_string(JSON.stringify(state)): return
	f.close(); DirAccess.rename_absolute(save_path(slot) + ".new", save_path(slot))
func backup_path(s: int) -> String: return "user://save_%d_before_friends.json" % s
func backup_save() -> void:
	## 1.9.0: the shop as it was before friends were let in, kept beside the save. The Load screen can go back to it.
	if slot < 0 or state.is_empty() or has_meta("bot"): return
	save_game(); DirAccess.copy_absolute(save_path(slot), backup_path(slot))
func restore_backup(s: int) -> bool:
	## Puts it back, and keeps what it replaces in its place: so this can be undone the same way.
	if not FileAccess.file_exists(backup_path(s)): return false
	var spare := "user://save_%d_swap.json" % s; DirAccess.rename_absolute(save_path(s), spare); DirAccess.rename_absolute(backup_path(s), save_path(s)); DirAccess.rename_absolute(spare, backup_path(s)); return true

func save_info(s: int) -> Dictionary:
	if not FileAccess.file_exists(save_path(s)): return {}
	var d = JSON.parse_string(FileAccess.open(save_path(s), FileAccess.READ).get_as_text())
	if not (d is Dictionary) or not d.has("town_name") or not (int(d.get("version", 1)) in [2, 3, 7, 8, 9, 10, 11, 12, 13, SAVE_VERSION]): return {}
	return {"town": d.town_name, "day": int(d.day), "gold": int(d.gold), "level": int(d.player.level), "biome": d.start_biome, "cards": d.cards.size(), "time": float(d.get("play_time", 0)), "at": float(d.get("saved_at", 0)), "above": not d.has("dig")}
func bring_tests(from := "") -> int:
	## 2.0.0: the digging version was tried out under a name of its own, with a folder of its own for its saves. They come over into the free slots, once. Says how many did.
	if from == "":
		if settings.get("tests_in", false): return 0
		settings["tests_in"] = true; save_settings(); from = OS.get_user_data_dir().get_base_dir().path_join("TCG Hero Dig Test")
	var n := 0
	for s in 3:
		var p := from.path_join("save_%d.json" % s); if not FileAccess.file_exists(p): continue
		for k in SLOTS:
			if FileAccess.file_exists(save_path(k)): continue
			if DirAccess.copy_absolute(p, ProjectSettings.globalize_path(save_path(k))) == OK: n += 1
			break
	return n

func load_game(s: int) -> bool:
	if not FileAccess.file_exists(save_path(s)): return false
	var d = JSON.parse_string(FileAccess.open(save_path(s), FileAccess.READ).get_as_text())
	if not (d is Dictionary) or not (int(d.get("version", 1)) in [2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, SAVE_VERSION]): return false
	var above: bool = not d.has("dig")
	if above and d.has("town_name") and not FileAccess.file_exists(above_path(s)): DirAccess.copy_absolute(save_path(s), above_path(s))      # 2.0.0: as it was, in case somebody wants it back
	tips_wait = []; _migrate(d); _below(d); state = d; slot = s; _fix_types(); _old_staff(); _retire_fixtures(); retired_spells(); Loads.older(); Crew.older(); _shop380(); offline_report = {}
	for r in regulars(): r.erase("in")                                 # nobody is in the shop when a save is opened
	if weekend(): state["shop_open"] = false; Crew.pay_day()          # 2.1.0: a save from before there were weekends may open on one
	gear_fit(); recalc(); _deck25(); return true

func _deck25() -> void:
	## 2.1.0: a deck has 25 cards now, not 20. One that was full is filled up again from the cards its owner is not using.
	if state.get("deck25", false): return
	state["deck25"] = true; var n := deck_size() - deck_total()
	if deck_total() < 20 or n <= 0: return
	var sp := {}; for id in spells(): sp[id] = spell_free(String(id)) - spell_in_deck(String(id))
	var more := Ring.more_for(ring_deck(), state.cards.filter(func(c): return not c.has("spell") and not _busy(c) and String(c.get("decked", "")) == ""), n, sp)
	for c in more:
		if c.has("spell"): spell_deck().append(String(c.spell))
		else: state.player.deck[state.player.deck.find(0)] = int(c.uid)
	deck_sync(); tip("deck25", ("Decks are %d cards now. We added %s to yours. You can change them on the Cards page (%s)." % [deck_size(), DB.n(more.size(), "spare card"), key_name("cards")]) if more.size() == n else "Decks are %d cards now. Yours has room for %d more (%s)." % [deck_size(), deck_size() - deck_total(), key_name("cards")])

func above_path(s: int) -> String: return "user://save_%d_before_2.0.json" % s
const GOALS_ABOVE := ["print", "card", "store", "case", "foe", "learn", "sell", "duel", "press", "blank", "five", "cave", "worker", "deck", "tool", "hall2", "hall1", "dungeon", "travel", "study", "bounty", "cup", "mythic", "relics", "city", "vault", "grand"]      # the goals of 1.29, in their order
func _below(d: Dictionary) -> void:
	## 2.0.0: there is no land past the town any more: all of it lies under the shop. A save from before keeps what is its own (the shop and all that stands in it, the cards, gold, gear, staff, the Hall, who
	## has been beaten and what they taught, the tools that were won), and the lift goes as deep as its hero had come north. What was found and felled out there is forgotten; the hero is at home; and the
	## goals go on with the first one that has not been done: what the old list had ticked off is passed over in silence (goals_had).
	if d.get("dig") is Dictionary or not (d.get("player") is Dictionary): return
	d["dig"] = Dig.fresh(); var far := 0; var got: Dictionary = d.get("travel", {}) if d.get("travel") is Dictionary else {}
	while far + 1 < DB.ZONE_ORDER.size() and got.has(String(DB.ZONE_ORDER[far + 1])): far += 1
	d["lift"] = far; d["lookbelow"] = true; d["news2000"] = {"far": far}
	for k in ["poi", "cut", "chips", "scenes"]: d[k] = {}
	d["bounties"] = []; d["bounty_day"] = 0; if d.get("today") is Dictionary: d.today["day"] = -1      # the guild's jobs and the day's goals are asked for anew: the old ones may have been about the land
	d["was_ended"] = d.get("ended", false); d["ended"] = false
	for who in [d.player] + (d.get("guests", {}) as Dictionary).values():      # indoors, and in no room of the shop: World.setup puts them by its door
		if who is Dictionary: who["x"] = 8.0; who["y"] = float(World.OH * 16) + 8.0; who.erase("pin")
	var un: Array = (d.get("unlocks", []) as Array).duplicate()
	for id in d.get("beat", {}): for p in (BossBook.ALL[id].gives if BossBook.ALL.has(id) else []): if not String(p).begins_with("essence:") and not un.has(p): un.append(p)
	d["unlocks"] = un; var had: Array = GOALS_ABOVE.slice(0, int(d.get("journal", 0))); var at := 0
	while at < DB.JOURNAL.size() and had.has(String(DB.JOURNAL[at][0])): at += 1
	d["goals_had"] = had; d["goalsdig"] = true; d["goalsdeep"] = true; d["journal"] = at

func _retire_signs() -> void:
	## 0.67.0: the Sandwich Board and the LED Sign are gone (one sign, over the door). What one cost in gold comes back.
	if not market().has("front"): return      # 0.90.0: _retire_market90 has already given back everything that stood outside
	var front: Array = market().front
	for id in ["board", "led"]:
		if not front.has(id): continue
		front.erase(id); state.gold += Coin.q(int(DB.STOREFRONT[id].cost.gold))      # 0.79.0: what it cost, not ten times that
		tip("sign_refund", "Your %s was taken down and refunded." % String(DB.STOREFRONT[id].name))
func _retire_market90() -> void:
	## 0.90.0: the shop front's banners, awning and lights now come with the sign (see front_has), and the town crier is gone.
	## Whatever a save paid for any of them comes back in full: gold and materials alike.
	var mk: Dictionary = market(); var back := []
	for id in (mk.get("front", []) as Array):
		if not DB.STOREFRONT.has(id): continue
		var cost: Dictionary = DB.STOREFRONT[id].cost
		for k in cost:
			if k == "gold": state.gold += Coin.q(int(cost[k]))
			else: state.items[k] = count(k) + int(cost[k])
		back.append(String(DB.STOREFRONT[id].name))
	if int(mk.get("crier", -1)) == int(state.get("day", 0)): state.gold += Coin.q(60 + 40 * rep_rank()); back.append("today's town crier")
	for k in ["front", "crier", "happy"]: mk.erase(k)
	if not back.is_empty(): tip("market90", "Refunded: %s. Your sign now adds banners and lights." % ", ".join(back))
const FINISH_STATIONS := {"foil_stamp": {"wood": 40, "ingot": 10, "gilt_leaf": 6, "gold": 300}, "holo_printer": {"wood": 60, "steel": 12, "prism_glass": 8, "gold": 1500}}
func _retire_finish() -> void:
	## 1.5.0: the Foil Stamp and the Holo Printer are gone: a card comes out of the altar holographic by chance. One in a save is
	## taken out and what it cost comes back in full; whoever worked at it is free.
	var gone: Array = state.buildings.filter(func(b): return FINISH_STATIONS.has(String(b.type)))
	if gone.is_empty(): return
	for b in gone:
		var cost: Dictionary = FINISH_STATIONS[String(b.type)]
		for k in cost:
			if k == "gold": state.gold = int(state.gold) + Coin.q(int(cost[k]))
			else: state.items[k] = int(state.items.get(k, 0)) + int(cost[k])
		for h in state.get("crew", []):
			if String(h.get("post", "")) == str(int(b.uid)): h["post"] = ""
	state.buildings = state.buildings.filter(func(b): return not FINISH_STATIONS.has(String(b.type)))
	tip("finish150", "Cards now have a chance to come out holographic. Your finishing stations were refunded.")
const TRAIT_WORTH := {"swift": 1.15, "stout": 1.15, "fierce": 1.2, "keen": 1.15, "giant": 1.5, "runt": 1.1, "elder": 1.4, "hardy": 1.15, "feral": 1.25, "gentle": 1.1, "radiant": 1.6}
func _no_traits() -> void:
	## 1.27.0: some copies of a card had traits (Stout, Hardy, Giant, Elder and seven more) that changed their numbers. They are gone: a card is its creature and its
	## rarity, and every copy of it plays the same. What they added to the price of your own cards comes back in gold, once: there are none left to find the next time.
	var back := 0.0
	for c in state.get("cards", []):
		var k := 1.0; for m in c.get("mods", []): k *= float(TRAIT_WORTH.get(m, 1.0))
		if k > 1.0: back += card_value(c) * (k - 1.0)
	_plain(state)
	if Coin.q(back) > 0: state.gold = int(state.gold) + Coin.q(back); tip("plain390", "Cards no longer have traits like Stout or Giant. You got %s gold for yours." % Coin.s(back))
func _plain(x) -> void:
	## Every card there is anywhere in the save: yours, a customer's, one on a rival's shelf or half printed.
	if x is Dictionary:
		if x.has("sp") and x.get("mods") is Array: x["mods"] = []
		for k in x: if x[k] is Dictionary or x[k] is Array: _plain(x[k])
	elif x is Array: for q in x: if q is Dictionary or q is Array: _plain(q)
func _retire_fixtures() -> void:
	if state.has("decor_gone"): tip("decor211", "Crates, barrels and brooms are no longer decorations. Yours were refunded."); state.erase("decor_gone")
	_retire_market90(); _retire_signs(); _old_charts(); _old_unlocks(); _own_chests(); _no_gatherers()
	_retire_finish(); _no_traits()
	_no_offers()                                                       # 0.90.0
	## 0.63.0: the Workbench is no longer part of the game (a Sleeve Cutter makes sleeves, and soot is gathered). One in a save is taken out
	## and what it cost is given back in full; whoever worked at it is free.
	## 0.73.0: the Crate Bench, the Ballast Bin and the Grow Racks go the same way: staff gather those things now. Whoever worked one is sent gathering.
	var old := ["workshop", "lumber_camp", "quarry", "farm"]
	var gone: Array = state.buildings.filter(func(b): return old.has(String(b.type)))
	if gone.is_empty(): return
	var sent := 0
	for b in gone:
		var cost: Dictionary = DB.BUILDINGS[String(b.type)].cost
		for k in cost:
			if k == "gold": state.gold = int(state.gold) + Coin.q(int(cost[k]))
			else: state.items[k] = int(state.items.get(k, 0)) + int(cost[k])
		for l in range(1, int(b.get("lvl", 1))): state.gold = int(state.gold) + Coin.q(300 * l * l)      # 0.79.0: and the gold its better models cost, and its fittings
		for f in b.get("fit", []):
			if not DB.FITTINGS.has(f): continue
			for k in DB.FITTINGS[f][2]:
				if k == "gold": state.gold = int(state.gold) + Coin.q(int(DB.FITTINGS[f][2][k]))
				else: state.items[k] = int(state.items.get(k, 0)) + int(DB.FITTINGS[f][2][k])
		for h in state.get("crew", []):
			if String(h.get("post", "")) != str(int(b.uid)): continue
			h["post"] = ""
	state.buildings = state.buildings.filter(func(b): return not old.has(String(b.type)))
	if false: tip("gather_new", "Your old gathering stations were removed and refunded.")
func _shop380() -> void:
	## 1.26.0: a save from before the shop had its hours, three on the staff at most, and essence that only teaches. WhatsNew tells the player (state.news380).
	Packs.older(state)
	if state.get("shop380", false): return
	state["shop380"] = true; state.erase("reopen"); state["shop_open"] = shop_hours(); var was := Crew.away().size(); Crew.fewer()
	if (state.get("printed", {}) as Dictionary).is_empty(): Learn.start()      # nothing made yet: your grandmother's cards, as in a new shop
	state["news380"] = {"leave": Crew.away().slice(was).map(func(h): return String(h.name)), "rooms": not Crew.one_room().is_empty()}
func _old_staff() -> void:
	## A save from before staff were people has a head count and no names: they are given names and posts as the save is opened, not later when
	## the first essence happens to be picked up (until 0.26.0 the shop floor asked for the crew before that and stopped with an error).
	if state.has("crew"): return
	var had: int = int(state["staff"]) if state.has("staff") else pop_cap()
	if not state.has("staff"): state["shop_open"] = true
	state["crew"] = []; state.erase("staff"); add_hands(min(had, pop_cap()))

func _fix_150(d: Dictionary) -> void:
	## 1.5.0: no more magic logs or magic paper, and paper and ink are no longer kept by grade. Whatever a save holds of them becomes the plain
	## thing (a magic log is pulp for a sheet, so a sheet), and a card printed on magic paper is simply a card. Run on every load: it does nothing twice.
	var stores: Array = [d.get("items", {})]
	if d.has("player") and d.player is Dictionary:
		stores.append((d.player as Dictionary).get("bag", {}).get("items", {}))
		for c in (d.player as Dictionary).get("chests", []): stores.append((c as Dictionary).get("items", {}))
	for st in stores:
		if not (st is Dictionary): continue
		for t in range(1, 5):
			for k in ["mlog%d" % t, "mpaper%d" % t]:
				if st.has(k): st["paper"] = int(st.get("paper", 0)) + int(st[k]); st.erase(k)
	d.erase("grades"); d.erase("use"); d.erase("magic_paper")
	if not (d.get("maps", []) as Array).is_empty():                    # a region map not yet handed in: the region is simply open
		var ch: Array = (d.get("charts", []) as Array).duplicate()
		for r in d.maps:
			if not ch.has(int(r)): ch.append(int(r))
		d["charts"] = ch; d["maps"] = []
	for b in d.get("buildings", []):
		if b is Dictionary and DB.MODEL_FIRST.has(String(b.get("type", ""))): b["lvl"] = maxi(int(b.get("lvl", 1)), int(DB.MODEL_FIRST[String(b.type)]))
	if d.has("player") and d.player is Dictionary:                     # the grades the bag and the chests kept of what they held
		if (d.player as Dictionary).get("bag", null) is Dictionary: (d.player.bag as Dictionary).erase("grades")
		for ch in (d.player as Dictionary).get("chests", []):
			if ch is Dictionary: (ch as Dictionary).erase("grades")
	for c in d.get("cards", []):
		if c is Dictionary: (c as Dictionary).erase("magic")
	for e in d.get("line", []):
		if e is Dictionary and (e as Dictionary).has("c"): (e.c as Dictionary).erase("magic")
func _fix_151(x) -> void:
	## 1.5.1: stamped cards are gone; a card that came out stamped is a plain card now (holographic is the one finish). Walks the whole save:
	## a card can be in the stock, a case, a binder, a deck, a rival's stock, a trade or the mail.
	if x is Dictionary:
		if (x as Dictionary).get("finish") is String and String(x["finish"]) == "foil": (x as Dictionary).erase("finish")      # (the shop's own "finish" is a table: its walls and floors)
		if (x as Dictionary).get("want") is String and String(x["want"]) == "foil": (x as Dictionary)["want"] = "holo"      # a customer who came in asking for one
		for k in x: _fix_151(x[k])
	elif x is Array:
		for v in x: _fix_151(v)
static func deck_trim(cards: Array, deck: Array) -> int:
	## 1.6.0: two of any creature in a deck, whatever its rarity (it was one of each rarity): the weakest past two come out and go back to
	## the binder. Returns how many came out.
	var by := {}; var n := 0
	for i in deck.size():
		for c in cards:
			if int(deck[i]) != 0 and int(c.get("uid", 0)) == int(deck[i]) and c.has("sp"): by[c.sp] = (by.get(c.sp, []) as Array) + [[i, int(c.v)]]; break
	for sp in by:
		var l: Array = by[sp]; l.sort_custom(func(x, y): return int(x[1]) > int(y[1]))
		for k in range(Ring.COPIES, l.size()): deck[int(l[k][0])] = 0; n += 1
	return n
func _migrate(d: Dictionary) -> void:
	## 1.24.0: a game started since 1.8.0 (its save has "goals180" from the first day) was never marked as one that knows of plans, so the first time it was opened
	## again it was taken for a save from before them, and was given gear by its hero's level and stations by its shop's size, with no boss beaten.
	if d.get("goals180", false) and not d.has("plans17"):
		d["plans17"] = true
		if not d.has("unlocks"): d["unlocks"] = []
	d["gold"] = Coin.down(int(d.get("gold", 0)) + 5)                  # 0.49.1: the purse holds whole gold (tens underneath): an older save's is rounded to the nearest
	if d.has("profs") and d.has("player") and not (d.player as Dictionary).has("profs"): d.player["profs"] = d.profs; d.player["prof_perks"] = d.get("prof_perks", [])      # 0.48.0: a profession is each tamer's own
	d.erase("profs"); d.erase("prof_perks")
	_fix_150(d); _fix_151(d)
	if d.has("player") and d.player is Dictionary: _soles(d.player)
	for gu in d.get("guests", {}): if d.guests[gu] is Dictionary: _soles(d.guests[gu]); Abil.bring(d.guests[gu])
	if d.has("player") and d.has("cards"): deck_trim(d.cards, (d.player as Dictionary).get("deck", []))
	## Brings a save from the previous release up to date: everything that did not exist yet starts empty.
	decor_retire(d); _been_under(d); Travel.older(d); GrandHall.older(d)
	if not d.has("scenes"): d["scenes"] = {}                         # 1.18.0: the small places found
	normal_names(d); _reps330(d)
	if int(d.get("version", 1)) >= SAVE_VERSION: _goals_moved(d); return
	var from_v := int(d.get("version", 1))
	if from_v >= 9:                                                  # 9 to 10 only moved some goals in the journal; 10 to 11 is the new world, and nothing else
		if from_v == 9: d["journal"] = int(DB.JOURNAL_MOVED.get(int(d.get("journal", 0)), int(d.get("journal", 0))))
		_goals_moved(d); _new_world(d); d["version"] = SAVE_VERSION; return
	for kv in [["ngplus", 0], ["renown", 0], ["tips", []], ["raid_day", 0], ["folk", []], ["duel_day", {}], ["ended", false]]:
		if not d.has(kv[0]): d[kv[0]] = kv[1]
	if not d.player.has("perks"): d.player["perks"] = []
	for k in ["duels", "duel_wins", "raids"]:
		if not d.stats.has(k): d.stats[k] = 0
	for r in d.get("roads", []):
		if r.size() < 3: r.append(0)
	if int(d.get("version", 1)) < 4:      # version 4: every region became its own island, and cards come only from living creatures
		var back := 0
		for e in d.get("essences", []): back += int(float(DB.species[e.sp].value) * float(DB.RARITY_VALUE[int(e.v)])) if DB.species.has(e.sp) else 0      # old essences are bought back at card value
		d["gold"] = int(d.gold) + back; d["essences"] = []; d["poi"] = {}; d["journal"] = min(int(d.get("journal", 0)), 5)
	if int(d.get("version", 1)) < 7:      # version 7: cards come from essence. Nothing is caught any more, so pens and their guests go
		for c in d.get("creatures", []):
			if DB.species.has(c.sp):
				d["next_uid"] = int(d.next_uid) + 1
				d["cards"].append({"uid": int(d.next_uid), "sp": c.sp, "v": int(c.v), "mods": c.get("mods", []), "lvl": int(c.get("lvl", 1)), "grade": "living", "gen": int(c.get("gen", 0)), "stall": false, "show": false, "bond": int(c.get("bond", 0)), "bonus": 1.0, "mint": false})
		d["creatures"] = []; d["mount"] = 0; d["packs"] = d.get("packs", []); mix_essence(d.packs)
		d["items"]["fiber"] = int(d.items.get("fiber", 0)) + 4 * int(d.items.get("tether", 0)); d["items"].erase("tether")
		d["journal"] = 0                    # the journal is walked forward again from what has already been done
	d["journal"] = int(DB.JOURNAL_MOVED.get(int(d.get("journal", 0)), int(d.get("journal", 0)))); _goals_moved(d)
	if int(d.get("version", 1)) < 7: d["relocate"] = true      # version 5: the town became a shop; version 6: the shop has a front and a back room. Either way, everything is set out afresh
	_new_world(d)
	d["version"] = SAVE_VERSION

func _new_world(d: Dictionary) -> void:
	## The land is not what it was (version 8: smaller islands, one dungeon each; 9: islands full size again; 11: one continent in place of the islands).
	## Everything that was found, opened or felled out there is forgotten, since none of it stands where it did. What was won is kept: leaders and bosses
	## beaten, relics, zones cleared, so the passes those bosses guarded stand open. Wherever the blimp had already taken you, it still will: those
	## zones' stations count as found. You start the day at home.
	var keep := {}
	for k in (d.get("poi", {}) as Dictionary):
		if String(k).begins_with("lead_") or String(k).begins_with("isle_") or String(k).begins_with("ward") or String(k) == "vault": keep[k] = d.poi[k]
	d["poi"] = keep; d["cut"] = {}; d["rehome"] = true; d["start_biome"] = "meadow"      # everyone's country now begins at Greenmeadow
	for b in (d.get("towns", {}) as Dictionary):
		if d.towns[b] is Dictionary and d.towns[b].get("found", false): d.towns[b]["station"] = true

func delete_save(s: int) -> void:
	if FileAccess.file_exists(save_path(s)): DirAccess.remove_absolute(ProjectSettings.globalize_path(save_path(s)))

func _fix_types() -> void:
	# JSON gives floats everywhere; normalise the fields used as ints or keys.
	for k in ["seed", "day", "gold", "hall_level", "journal", "next_uid"]: state[k] = int(state[k])
	for k in state.items: state.items[k] = int(state.items[k])
	if not state.player.has("bag"):                                                        # a save from before each player had a bag: everything is the shop's stock, and the potions come with you
		var pots: int = mini(count("potion"), int(DB.STACK)); bag()
		if pots > 0: state.player.bag.items["potion"] = pots; state.items["potion"] = count("potion") - pots
	for k in bag().items: state.player.bag.items[k] = int(state.player.bag.items[k])
	for e in bag().packs: e["g"] = int(e.g)
	for bb in state.get("buildings", []):                                  # the Better tools fitting is gone (0.33.0): each model is its own machine now. What was paid for it comes back
		if (bb.get("fit", []) as Array).has("tools"): (bb.fit as Array).erase("tools"); state.gold = int(state.gold) + 400; state.items["ore"] = int(state.items.get("ore", 0)) + 10
	if state.items.has("tether"): state.gold += 10 * int(state.items.tether); state.items.erase("tether")      # trust bands went with taming: bought back
	if not state.has("owned"):                                                             # a save from before sets were counted in cards: what its codex knew, it keeps
		state["owned"] = {}
		for sp_ in state.get("codex", {}):
			if (state.codex[sp_] as Array).any(func(x): return x): state.owned[sp_] = true
	if int(state.items.get("ink", 0)) > 0: state.items["ink_k"] = int(state.items.get("ink_k", 0)) + int(state.items.ink)      # the one ink became four: what there was is black
	if int(state.items.get("blank_card", 0)) > 0: state.items["paper"] = int(state.items.get("paper", 0)) + int(state.items.blank_card)   # blanks are sheets again: the creature is imbued into paper now
	state.items.erase("ink"); state.items.erase("blank_card")
	if not state.has("line"): state["line"] = []
	if not state.has("q"): state["q"] = {}
	for e in state.line:
		e.st = int(e.st); e.c.uid = int(e.c.uid); e.c.v = int(e.c.v); e.c.lvl = int(e.c.lvl)
	if state.has("logo"):
		state.logo.back = int(state.logo.get("back", 0))
		for i in (state.logo.px as Array).size(): state.logo.px[i] = int(state.logo.px[i])
	var keep_b := []                                                   # fixtures the game no longer has (pens, the ranger, the tack stall, the courier desk) are bought back
	for b in state.buildings:
		if DB.BUILDINGS.has(b.type): keep_b.append(b)
		else: state.gold += 150
	state.buildings = keep_b; state.erase("creatures"); state.erase("mount")
	var p = state.player
	p.level = int(p.level); p.xp = int(p.xp)
	_arms112(p); Abil.bring(p)
	for i in p.deck.size(): p.deck[i] = int(p.deck[i])
	for k in p.wlv: p.wlv[k] = int(p.wlv[k])
	for arr in [state.essences, state.cards]:
		for c in arr:
			c.v = int(c.v); c.lvl = int(c.get("lvl", 1))
			if c.has("uid"): c.uid = int(c.uid)
			if c.has("gen"): c.gen = int(c.gen)
	for b in state.buildings:
		b.uid = int(b.uid); b.tx = int(b.tx); b.ty = int(b.ty); b.lvl = int(b.lvl)
		for k in ["a", "b"]:
			if b.has(k): b[k] = int(b[k])
	state.hall = [int(state.hall[0]), int(state.hall[1])]; state.ngplus = int(state.ngplus); state.renown = int(state.renown); state.raid_day = int(state.raid_day); state.bounty_day = int(state.bounty_day)
	for k in state.boons: state.boons[k] = int(state.boons[k])
	for k in state.poi: state.poi[k] = int(state.poi[k])
	for r in state.roads: r[0] = int(r[0]); r[1] = int(r[1]); r[2] = int(r[2])
	for k in state.duel_day: state.duel_day[k] = int(state.duel_day[k])
	for b in state.buildings: b.tint = int(b.get("tint", 0))
	for bo in state.bounties:
		for k in ["v", "n", "prog", "reward"]: bo[k] = int(bo[k])
	for b in state.buildings: b.recipe = int(b.get("recipe", 0))
	for k in state.stats: state.stats[k] = int(state.stats[k])

func _arms112(p: Dictionary) -> void:
	## 1.12.0, once for each hero: gear found before keeps what it did, as its own modifier (Mods.keep); and a Sage, who had to make do with a sword,
	## gets a staff as good as the best weapon they own.
	if p.get("arms112", false): return
	p["arms112"] = true; Mods.keep_all(p)
	if String(p.get("class", "")) == "sage" and not (p.owned as Array).has("staff"):
		var best := 1
		for id in p.get("wgot", []): best = maxi(best, clampi(int(String(id).get_slice("_", 1)), 1, 6))
		p.owned.append("staff"); p.wlv["staff"] = 1
		for l in ["sword", "dagger"]: p.wlv["staff"] = maxi(int(p.wlv.staff), int(p.wlv.get(l, 1)))      # and what the smith did for the old one
		if not p.has("wgot"): p["wgot"] = []
		p.wgot.append("staff_%d" % best); p["arms112_staff"] = best
		for d in ["wbest", "wgrade"]:
			if not p.has(d): p[d] = {}
			p[d]["staff"] = best

func apply_offline() -> void:
	offline_report = {}; return                                        # 0.55.0: nothing is gathered, made or sold while the game is shut. The shop stands as you left it
	@warning_ignore("unreachable_code")
	if Net.client(): return
	var now := Time.get_unix_time_from_system()
	var away := clampf(now - float(state.get("saved_at", now)), 0.0, 8.0 * 3600.0)
	if away < 120.0: return
	var before_gold: int = state.gold; var before: Dictionary = state.items.duplicate(); var cards0: int = state.cards.size()
	var t := away * 0.5; var step := 5.0
	while t > 0.0:
		sim_buildings(min(step, t), 0); t -= step
	var rep := {"away": away, "gold": state.gold - before_gold, "cards": state.cards.size() - cards0, "items": {}}
	for k in state.items:
		var d: int = state.items[k] - int(before.get(k, 0))
		if d > 0: rep.items[k] = d
	offline_report = rep

# ------------------------------------------------------------------ items
func count(id: String) -> int: return int(state.items.get(id, 0))
const SHELF_ROOM := 150      # what one set of Stock Shelves adds
func item_cap() -> int:
	var n := 0
	for b in state.buildings:
		if b.type == "storehouse": n += 1
	return 200 + SHELF_ROOM * n + (200 if has_study("pockets") else 0)

func add(id: String, n: int, quiet := true) -> int:
	if id == "gold":
		n = Coin.q(n); state.gold += n; changed.emit(); return n
	var have := count(id); var room: int = max(0, item_cap() - have) if n > 0 else 99999
	var got: int = min(n, room) if n > 0 else n
	state.items[id] = max(0, have + got)
	if not quiet and got > 0: toast.emit("+%d %s" % [got, DB.ITEMS[id][0]], id)
	changed.emit(); return got

## 1.7.0: how much of each thing staff leave alone in the shop's stock. You can always use all of it yourself.
## 1.15.0: only for what they still take from the stock: paper and ink for printing, and meals. Everything else is loaded into a machine (src/loads.gd).
const KEEP_ALL := 999999
const KEEP_STEPS := [0, 10, 20, 30, 50, 75, 100, 150, 200, 300, 500, KEEP_ALL]
var by_staff := false            # set while staff are the ones taking from the stock (sim_buildings)
func kept(id: String) -> int: return int((state.get("keep", {}) as Dictionary).get(id, 0)) if staff_uses(id) else 0
func set_kept(id: String, n: int) -> void:
	if not state.has("keep"): state["keep"] = {}
	state.keep[id] = clampi(n, 0, KEEP_ALL); changed.emit()
func step_kept(id: String, by: int) -> void:
	var i := 0
	for k in KEEP_STEPS.size():
		if KEEP_STEPS[k] <= kept(id): i = k
	set_kept(id, KEEP_STEPS[clampi(i + by, 0, KEEP_STEPS.size() - 1)])
func kept_words(id: String) -> String: var n := kept(id); return "Can use any" if n <= 0 else ("Can't use" if n >= KEEP_ALL else "Leave %d" % n)
func usable(id: String) -> int: return maxi(0, count(id) - kept(id)) if by_staff else count(id)      # what whoever is working may take
func staff_uses(id: String) -> bool: return id == "paper" or DB.INKS.has(id) or DB.MEALS.has(id)      # what staff take straight from the stock

func can_pay(cost: Dictionary, own := false) -> bool:
	## Whether the shop's stock (and its gold) covers a cost. With own, what you carry counts too: for things you buy for yourself.
	for k in cost:
		if k == "gold":
			if funds() < Coin.q(cost[k]): return false
		elif (have(k) if own else usable(k)) < cost[k]: return false
	return true

func pay(cost: Dictionary, own := false) -> bool:
	## Pays from the shop's stock. With own, from your bag first and the stock for the rest.
	if not can_pay(cost, own): return false
	for k in cost:
		if k == "gold": _take(Coin.q(cost[k]))
		else:
			var from_bag: int = mini(carried(k), int(cost[k])) if own else 0
			if from_bag > 0: bag_add(k, -from_bag)
			state.items[k] = count(k) - (int(cost[k]) - from_bag)
	changed.emit(); return true

# ------------------------------------------------------------------ your bag, and the shop's stock
## What you pick up, buy or are handed goes in your own bag. The shop works from its stock (state.items and state.packs): stations, staff, building and
## upgrades draw only on that. You put things away at the stock shelves in the back room, or from any station's window.
func bag() -> Dictionary:
	if not state.player.has("bag"): state.player["bag"] = {"items": {}, "packs": []}
	var b: Dictionary = state.player.bag
	if not b.has("items"): b["items"] = {}
	if not b.has("packs"): b["packs"] = []
	if not b.packs.is_empty() and String(b.packs[0].get("b", ESS)) != ESS: mix_essence(b.packs)
	return b
func carried(id: String) -> int: return int(bag().items.get(id, 0))
func have(id: String) -> int: return count(id) + carried(id)      # in the stock and in your bag together
func bag_slots() -> int: return int(DB.BAG_SLOTS) + (int(DB.BAG_SLOTS_MORE) if has_study("pockets") else 0)
func slots_used() -> int:
	var n := 0
	for k in bag().items: n += int(ceil(float(int(bag().items[k])) / float(DB.STACK)))
	return n + gear_carried().size()                                  # 1.1.1: every weapon and piece of armor you carry and do not have on takes a slot

# ---- 1.1.1: weapons and armor are things in your bag. What you have on is on you; everything else you own is either in the bag (a slot
# each) or put away in the shop's stock. You equip from the bag, and what comes off goes into it.
func gear_all() -> Array:
	var ids: Array = []
	for w in DB.WEAPON_ORDER:
		for g in range(6, 0, -1):
			if owns_w(w, g): ids.append("%s_%d" % [w, g])
	ids.append_array(zw_owned()); ids.append_array(state.player.get("gear", [])); return ids
func gear_on(id: String) -> bool:
	if ":" in id: return zw_hand() == id
	var parts := id.split("_")
	if DB.WEAPONS.has(parts[0]): return zw_hand() == "" and String(state.player.weapon) == parts[0] and wgrade(parts[0]) == int(parts[1])
	return worn(parts[0]) == id
func gear_stored() -> Array: return state.player.get("stored", [])
func gear_carried() -> Array:
	if state.is_empty() or not state.has("player"): return []
	var st: Array = gear_stored(); return gear_all().filter(func(id): return not st.has(id) and not gear_on(String(id)))
func gear_free() -> int: return bag_slots() - slots_used()
func gear_lv(id: String) -> int:
	return int(DB.zone_weapon(id).level) if ":" in id else (int(DB.weapon(id.split("_")[0], int(id.split("_")[1])).level) if DB.WEAPONS.has(id.split("_")[0]) else int(DB.gear(id).level))
func gear_store(id: String) -> bool:
	## Put a carried piece away in the shop's stock.
	if not gear_carried().has(id): return false
	if not state.player.has("stored"): state.player["stored"] = []
	state.player.stored.append(id); changed.emit(); return true
func gear_take(id: String) -> bool:
	## Take a piece out of the shop's stock into the bag, if there is a slot for it.
	if not gear_stored().has(id) or gear_free() <= 0: return false
	state.player.stored.erase(id); changed.emit(); return true
func gear_fit() -> int:
	## More carried than the bag has slots for (an older save, or something made or bought with a full bag): the least of it goes to the shop's stock.
	var moved := 0
	while slots_used() > bag_slots():
		var c: Array = gear_carried()
		if c.is_empty(): break
		c.sort_custom(func(a, b): return gear_lv(String(a)) < gear_lv(String(b)))
		if not state.player.has("stored"): state.player["stored"] = []
		state.player.stored.append(c[0]); moved += 1
	return moved
func can_sell(id: String) -> bool: return DB.item_zone(id) != "" or Abil.is_armor(id)
func gear_sell(id: String) -> int:
	## Sell a piece of gear you carry. The gold it fetched, or 0 if it cannot be sold: what was found can, and any armor (2.2.0: you may make the same helm twice, for another ability).
	if not can_sell(id) or not gear_carried().has(id): return 0
	var g := gear_scrap(id)
	if ":" in id: state.player.zw.erase(id)
	else: state.player.gear.erase(id)
	gain(g); changed.emit(); return g
func bag_room(id: String) -> int:
	## How many more of a thing your bag will take: what is left of its last stack, and a full stack for every empty slot.
	var n := carried(id); return (int(DB.STACK) - n % int(DB.STACK)) % int(DB.STACK) + maxi(0, bag_slots() - slots_used()) * int(DB.STACK)
func bag_list() -> Array:
	## What you carry, slot by slot: [{id, n}], in the order things are always listed.
	var out := []
	for id in DB.ITEM_ORDER:
		var n := carried(id)
		while n > 0: out.append({"id": id, "n": mini(n, int(DB.STACK))}); n -= int(DB.STACK)
	return out
func bag_cap() -> int: return int(DB.STACK) * bag_slots()            # everything the bag could hold of one kind, were it empty
# ------------------------------------------------------------------ 0.75.0: the gold you carry. What you pick up, win or are paid in person goes in your
# purse; what the shop takes over its counter goes in the shop's gold. Anything you pay for is paid from the purse first and the shop's gold after.
# The purse is yours alone and is at risk when you are knocked out; the shop's gold is safe. You move gold between the two at the Stock hatch.
func purse() -> int: return int(state.player.get("purse", 0)) if state.has("player") else 0
func funds() -> int: return int(state.gold) + purse()
func gain(n) -> int:
	var v := Coin.q(n); state.player["purse"] = purse() + v; state.stats.earned += v; changed.emit(); return v
func _take(v: int) -> void:
	## Takes an amount already in whole gold: from the purse first.
	var p := mini(purse(), v); state.player["purse"] = purse() - p; state.gold -= v - p
func spend(n) -> bool:
	var v := Coin.q(n)
	if funds() < v: return false
	_take(v); changed.emit(); return true
func deposit_gold(n := -1) -> int:
	var v: int = purse() if n < 0 else mini(Coin.q(n), purse())
	if v <= 0: return 0
	state.player["purse"] = purse() - v; state.gold += v; Net.record_now(); changed.emit(); return v
func withdraw_gold(n: int) -> int:
	var v: int = mini(Coin.q(n), Coin.down(int(state.gold)))
	if v <= 0: return 0
	state.gold -= v; state.player["purse"] = purse() + v; Net.record_now(); changed.emit(); return v
func bag_add(id: String, n: int, quiet := true) -> int:
	## Into your bag (or out of it, with a negative number). Returns how many there was room for.
	if id == "gold": return add(id, n)
	var had := carried(id); var got: int = mini(n, bag_room(id)) if n > 0 else maxi(n, -had)
	if got == 0: return 0
	bag().items[id] = had + got
	if int(bag().items[id]) <= 0: bag().items.erase(id)
	if not quiet and got > 0: toast.emit("+%d %s" % [got, DB.ITEMS[id][0]], id)
	if got > 0 and not DB.KEEP.has(id): tip("stock", "Store materials at the Stock hatch in your shop.")
	changed.emit(); return got
func discard(id: String) -> int:
	## 0.87.0: throws away one slot's worth of a thing you carry (the last, part-full stack first), to make room. What is thrown away is gone.
	var n := carried(id)
	if n <= 0: return 0
	var k: int = n % int(DB.STACK); if k == 0: k = mini(n, int(DB.STACK))
	bag_add(id, -k); Net.record_now(); return k
func bag_loose() -> int:
	## How many things you carry that belong in the stock: materials and sealed essence, not the potions you keep on you.
	var n: int = bag().packs.size()
	for k in bag().items:
		if not DB.KEEP.has(k): n += int(bag().items[k])
	return n
func deposit(id: String, n := -1) -> int:
	## From your bag into the shop's stock: all you carry of it, or n. Returns how many went in (the stock may be full).
	var want: int = carried(id) if n < 0 else mini(n, carried(id)); var moved: int = mini(want, maxi(0, item_cap() - count(id)))
	if moved <= 0: return 0
	state.items[id] = count(id) + moved; bag().items[id] = carried(id) - moved
	if int(bag().items[id]) <= 0: bag().items.erase(id)
	Net.record_now(); changed.emit(); return moved
func withdraw(id: String, n: int) -> int:
	## From the shop's stock into your bag. Returns how many came out.
	var moved: int = mini(mini(n, count(id)), bag_room(id))
	if moved <= 0: return 0
	state.items[id] = count(id) - moved; bag().items[id] = carried(id) + moved
	Net.record_now(); changed.emit(); return moved
# ------------------------------------------------------------------ 0.74.0: the chests upstairs: one in each bedroom, for whatever you want kept out of the shop's stock
func _own_chests() -> void:
	## Chests a 0.74 to 0.78 save kept for the whole shop become the host's own; everybody else starts theirs empty.
	if state.has("chests"):
		if not state.player.has("chests") and not Net.client(): state.player["chests"] = (state.chests as Array).duplicate(true)
		state.erase("chests")
	if not state.player.has("chests"): state.player["chests"] = []
func chest(i: int) -> Dictionary:
	## 0.79.0: a chest's contents are each player's own (kept with the player): playing together, two people at the same chest see their own things, and nothing can be taken twice.
	_own_chests()
	while (state.player.chests as Array).size() <= i: state.player.chests.append({"items": {}})
	return state.player.chests[i]
func chest_count(i: int, id: String) -> int: return int(chest(i).items.get(id, 0))
func chest_put(i: int, id: String, n := -1) -> int:
	## From your bag into a chest: all you carry of it, or n. Returns how many went in.
	var want: int = carried(id) if n < 0 else mini(n, carried(id)); var moved: int = mini(want, maxi(0, int(DB.CHEST_CAP) - chest_count(i, id)))
	if moved <= 0: return 0
	chest(i).items[id] = chest_count(i, id) + moved; bag().items[id] = carried(id) - moved
	if int(bag().items[id]) <= 0: bag().items.erase(id)
	Net.record_now(); changed.emit(); return moved
func chest_take(i: int, id: String, n := -1) -> int:
	## From a chest into your bag, as far as the bag has room.
	var want: int = chest_count(i, id) if n < 0 else mini(n, chest_count(i, id)); var moved: int = mini(want, bag_room(id))
	if moved <= 0: return 0
	chest(i).items[id] = chest_count(i, id) - moved; bag().items[id] = carried(id) + moved
	if int(chest(i).items[id]) <= 0: chest(i).items.erase(id)
	Net.record_now(); changed.emit(); return moved
func essence_room() -> int: return maxi(0, int(DB.ESSENCE_STOCK) - (state.get("packs", []) as Array).size())
func deposit_essence() -> int:
	## Every sealed essence you carry goes into the shop's stock, as far as there is room.
	if not state.has("packs"): state["packs"] = []
	var moved := 0
	while not bag().packs.is_empty() and essence_room() > 0: state.packs.append(bag().packs.pop_front()); moved += 1
	if moved > 0: changed.emit()
	return moved
func put_away() -> Dictionary:
	## Everything you carry that the shop can use goes into its stock. Returns {items: {id: n}, essence: n, left: how many would not fit}.
	var out := {"items": {}, "essence": deposit_essence(), "left": 0}
	for k in bag().items.keys():
		if DB.KEEP.has(k): continue
		var m := deposit(String(k))
		if m > 0: out.items[k] = m
	out.left = bag_loose(); return out
func put_away_words(res: Dictionary) -> String:
	var parts := []
	if int(res.essence) > 0: parts.append("%d essence" % int(res.essence))
	for k in DB.ITEM_ORDER:
		if (res.items as Dictionary).has(k): parts.append("%d %s" % [int(res.items[k]), Jobs.plural(String(DB.ITEMS[k][0]).to_lower(), int(res.items[k]))])
	if parts.is_empty(): return "The stock is full. Nothing was stored." if int(res.left) > 0 else "You have nothing to store."
	var shown: Array = parts.slice(0, 4); var more: int = parts.size() - shown.size()
	return "Stored: %s%s.%s" % [", ".join(shown), (" and %s" % DB.n(more, "more kind")) if more > 0 else "", (" No room in stock for %d more." % int(res.left)) if int(res.left) > 0 else ""]
func no_essence_words() -> String:
	## What a station says when the stock holds no essence: where it comes from, or that yours is still in your satchel.
	var n: int = bag().packs.size()
	return "No essence in stock (carrying %d). Store it at the Stock hatch." % n if n > 0 else "No essence in stock. Dig some up."
func bag_stacks() -> Array:
	## The sealed essence you carry, grouped: [{b, g, n}], strongest first.
	return _stacks(bag().packs)

func earn(n: int) -> void:
	n = Coin.q(n); state.gold += n; state.stats.earned += n; changed.emit()

# ------------------------------------------------------------------ creatures
func roll_variant(luck := 1.0) -> int:
	var w: Array = DB.RARITY_WEIGHT.duplicate()
	for i in range(1, 5): w[i] *= pow(luck, float(i))
	var total := 0.0
	for x in w: total += x
	var r := rng.randf() * total
	for i in 5:
		r -= w[i]
		if r <= 0.0: return i
	return 0

func roll_mods(luck := 1.0) -> Array:
	var out := []; var r := rng.randf()
	var n := 2 if r < 0.05 * luck else (1 if r < 0.30 * luck else 0)
	var total := 0
	for w in DB.MOD_WEIGHT: total += w
	while out.size() < n:
		var x := rng.randi_range(0, total - 1)
		for i in DB.MOD_ROLL.size():
			x -= DB.MOD_WEIGHT[i]
			if x < 0:
				var m: String = DB.MOD_ROLL[i]
				if not out.has(m) and not (m == "giant" and out.has("runt")) and not (m == "runt" and out.has("giant")) and not (m == "feral" and out.has("gentle")) and not (m == "gentle" and out.has("feral")): out.append(m)
				break
	return out

func roll_species(biome: String, only := []) -> String:
	## One of a zone's creatures, the common kinds more often. only: from these of them.
	var ids: Array = DB.by_biome[biome] if only.is_empty() else only; var w := []; var total := 0.0
	for id in ids:
		var x: float = [0, 5.0, 4.0, 2.4, 1.1, 0.45][int(DB.species[id].tier)]; w.append(x); total += x
	var r := rng.randf() * total
	for i in ids.size():
		r -= w[i]
		if r <= 0.0: return ids[i]
	return ids[0]

func rare_split(roll: float, luck := 1.0) -> int:
	## Which rarity something already known to be rarer than Common is (1 Uncommon to 4 Mythic), from a roll of 0 to 1: the usual weights, 150 : 52 : 15 : 3,
	## so about 68 in 100 Uncommon, 24 Rare, 7 Epic and 1 Mythic. Luck leans it upward as it does everywhere else.
	var w := []; var total := 0.0
	for i in range(1, 5): w.append(float(DB.RARITY_WEIGHT[i]) * pow(luck, float(i))); total += float(w[-1])
	var r := roll * total
	for i in 4:
		r -= float(w[i])
		if r <= 0.0: return i + 1
	return 1
func wild_inst(sp: String, lvl: int, luck := 1.0) -> Dictionary:
	## A creature met in the wild. 0.66.4: one in 20 is a rarer form, and that one then rolls which rarity (cards and everything else roll as before).
	var inst := make_inst(sp, lvl, luck)
	## 1.27.0: and only out there can it be a giant, a runt or the like (roll_mods).
	inst.v = rare_split(randf(), luck) if randf() < float(DB.WILD_RARE) else 0; inst.mods = roll_mods(luck)
	return inst
func make_inst(sp: String, lvl: int, luck := 1.0) -> Dictionary:
	return {"sp": sp, "v": roll_variant(luck), "mods": [], "lvl": lvl}

func mod_mult(inst: Dictionary, key: String) -> float:
	var m := 1.0
	for id in inst.mods: m *= float(DB.MODS[id].get(key, 1.0))
	return m

## Set from bot playtests: at 1.0 an at-level creature died in under a second and never got to attack.
const TOUGH := 2.0
const HIT_ALPHA := 1.3      # 0.88.0: an alpha or a named beast keeps the old figure: its blows already cost a tenth to a fifth of a hero's health
const HIT := 2.0      # 0.88.0: was 1.3. A hero's health has grown half again or more past gear alone (set, meal, deck, skills, studies): a blow cost 4 to 7% of it, not a tenth
func c_hp(inst: Dictionary) -> float:
	var s = DB.species[inst.sp]
	return float(s.hp) * (1.0 if s.boss else TOUGH) * (1.0 + 0.22 * inst.v) * (1.0 + 0.45 * (inst.lvl - 1)) * mod_mult(inst, "hp")
func c_atk(inst: Dictionary) -> float:
	var s = DB.species[inst.sp]
	return float(s.atk) * (1.0 if s.boss else (HIT_ALPHA if inst.get("boss", false) else HIT)) * (1.0 + 0.12 * inst.v) * (1.0 + 0.32 * (inst.lvl - 1)) * mod_mult(inst, "atk")
## The Challenge setting scales wild creatures only. Cards keep their printed numbers.
func depth_hp(sp_id: String) -> float:
	## What a wild thing's health is multiplied by for the zone it comes from (DB.DEPTH_HP). 1 for anything that belongs to no zone.
	return float(DB.DEPTH_HP.get(String(DB.species[sp_id].biome), 1.0))
func challenge_hp() -> float: return [0.75, 1.0, 1.3][clampi(int(settings.get("challenge", 1)), 0, 2)]
func challenge_atk() -> float: return [0.6, 1.0, 1.5][clampi(int(settings.get("challenge", 1)), 0, 2)]
func c_spd(inst: Dictionary) -> float: return float(DB.species[inst.sp].spd) * mod_mult(inst, "spd")
func c_scale(inst: Dictionary) -> float: return mod_mult(inst, "scale")

func inst_name(inst: Dictionary) -> String:
	if inst.has("spell"): return String(Ring.SPELLS[inst.spell].name)
	if inst.has("title"): return String(inst.title)                    # a named beast
	var n := DB.form_name(inst.sp, inst.v)
	if inst.get("boss", false): return n if DB.species[inst.sp].boss else "Alpha " + n
	if n.begins_with("The "):
		var ms := []
		for id in inst.mods: ms.append(DB.MODS[id].name)
		return n if ms.is_empty() else "%s (%s)" % [n, ", ".join(ms)]
	for id in inst.mods: n = DB.MODS[id].name + " " + n
	return n

func value_of(inst: Dictionary, grade := "echo") -> int:
	if inst.has("spell"): return spell_value(String(inst.spell))
	var s = DB.species[inst.sp]
	var v: float = float(s.value) * DB.RARITY_VALUE[inst.v] * (1.0 + DB.LEVEL_VALUE * (inst.lvl - 1)) * float(DB.GRADE[grade][1]) * float(DB.ZONE_PRICE.get(String(s.biome), 1.0))
	if grade == "pedigree": v *= 1.0 + 0.08 * min(5, int(inst.get("gen", 1)))
	v *= (1.0 + 0.04 * int(inst.get("bond", 0))) * (1.0 + 0.01 * int(state.get("renown", 0))) * (1.1 if GrandHall.has("gallery") else 1.0)
	return int(round(v))

func card_value(card: Dictionary) -> int:
	if card.has("spell"): return int(round(float(spell_value(String(card.spell)))))        # a spell or utility proof: what the finished card sells for
	var v := value_of(card, String(card.get("grade", "living"))) * float(card.get("bonus", 1.0))
	if String(card.get("finish", "")) != "": v *= float(DB.FINISH[card.finish][1])       # foil or holographic
	if int(card.get("slab", 0)) > 0: v *= float(DB.SLAB[int(card.slab)])                 # graded and sealed
	v *= 1.0 + vintage(card)                                                           # laid down in the cellar
	if card.has("q"): v *= float(DB.QUALITY_VALUE[clampi(int(card.q), 1, 5)])                # how well it was made: rough work sells for less, fine work for more
	if card.get("worn", false): v *= WORN                                               # bought in worn: under half price until it is restored
	if is_promo(card): v = float(promo_price(String(card.promo)))                      # 1.1.0: a promo found out in the world is priced by its zone alone, whatever creature is on it
	if card.has("trophy"): v *= 2.0                                                    # 1.6.0: a Regional Championship's card: there is no other
	return int(round(v))

func worn(slot: String) -> String: return String(state.player.get("equip", {}).get(slot, ""))

# ---- the four stats (2.2.0: no classes; every point in them was put there by you)
func stat_total(s: String) -> int: return int(state.player.get("stats", {}).get(s, 0)) if not state.is_empty() else 0
func stat_points() -> int:
	## Points still to spend: eight to begin with and three for every level after the first.
	var spent := 0
	for s in DB.STATS: spent += stat_total(s)
	return maxi(0, int(DB.STAT_START) + int(DB.STAT_POINTS) * (int(state.player.level) - 1) - spent)
func stat_hit(s: String) -> float: return float(DB.STAT_HIT) * stat_total(s)      # how many percent more its own weapons and abilities do
func stat_add(s: String, n := 1) -> bool:
	n = mini(n, stat_points())
	if n <= 0 or not DB.STATS.has(s): return false
	if not state.player.has("stats"): state.player["stats"] = {}
	state.player.stats[s] = stat_total(s) + n; var was := max_hp(); recalc(); state.player.hp = float(state.player.hp) + maxf(0.0, max_hp() - was); changed.emit(); return true
func stat_reset_cost() -> int: return 0 if int(state.player.get("free_reset", 0)) > 0 else 50 * int(state.player.level)      # (free once for a hero from before 2.2.0)
func stat_reset() -> bool:
	## Every point back in your hand. What you have on stays on, and sleeps until you have the stat for it again.
	if DB.STATS.all(func(k): return stat_total(k) == 0) or not pay({"gold": stat_reset_cost()}): return false
	state.player["stats"] = {}; state.player.erase("free_reset"); recalc(); state.player.hp = minf(float(state.player.hp), max_hp()); changed.emit(); return true
func first_weapon(type: String) -> void:
	## What a new hero picks in place of a class: the weapon in their hand, a piece of leather with an ability that goes with it, and their first points where both want them.
	if not DB.WEAPONS.has(type) or String(state.player.get("first", "")) != "": return
	state.player["first"] = type
	if int(state.player.level) <= 1 and state.player.owned == ["sword"] and type != "sword":
		state.player.owned = [type]; state.player.wlv = {type: 1}; state.player["wgot"] = ["%s_1" % type]; state.player["wbest"] = {type: 1}; state.player["wgrade"] = {type: 1}; state.player.weapon = type
	var a: String = DB.FIRST_WITH[type]; var id := Abil.put("%s_1" % Abil.place_of(a), a)
	if not has_gear(id): state.player["gear"] = (state.player.get("gear", []) as Array) + [id]
	if stat_points() >= int(DB.STAT_START): state.player["stats"] = {String(DB.WEAPON_STAT[type]): 5, "vigor": 3}
	equip(id); gear_fit(); recalc(); state.player.hp = max_hp(); state.player.erase("ask_first"); changed.emit()

# ---- 1.1.0: zone gear. Armor is kept with the rest of your armor (its number says which zone and set); weapons in a list of their own.
func zw_owned() -> Array: return state.player.get("zw", [])
func zw_hand() -> String: return String(state.player.get("zhand", ""))
func take_zw(id: String) -> void:
	if not zw_owned().has(id) or equip_why(id) != "" or gear_stored().has(id): return
	var d := DB.zone_weapon(id); state.player["zhand"] = id; state.player.weapon = String(d.type)
	if not state.player.wlv.has(String(d.type)): state.player.wlv[String(d.type)] = 1
	recalc(); changed.emit()
func gain_gear(id: String) -> bool:
	## A piece of zone gear picked up. True if it is new; one you have already is not kept (the caller pays you for it instead).
	if ":" in id:
		if zw_owned().has(id): return false
		if not state.player.has("zw"): state.player["zw"] = []
		state.player.zw.append(id)
	else:
		id = Abil.drawn(id)                                            # (one that lay there since before 2.2.0 has none yet)
		if has_gear(id): return false
		if not state.player.has("gear"): state.player["gear"] = []
		state.player.gear.append(id)
	state.stats["gear_found"] = int(state.stats.get("gear_found", 0)) + 1; gear_fit(); changed.emit(); return true
func gear_name(id: String) -> String: return String(DB.zone_weapon(id).name) if ":" in id else String(DB.gear(id).name)
const GEAR_DROP := {"foe": 0.015, "lead": 0.08, "boss": 0.5, "chest": 0.08, "cache": 0.15}      # the chance of a piece of the zone's gear: an enemy, a leader or elder, a boss; a chest in the open, a hidden one. Each hero there has a chance of their own (World.crowd)
const GEAR_DRY := 0.0006           # 1.21.0: and this much more for every enemy since the last piece: one in about 33 on average (it was one in 83), and seldom more than a hundred without any
func roll_gear(zone: String, what: String) -> String:
	## "" or the id of a piece of the zone's gear that drops: armor more often than a weapon, and kinds you lack a little before ones you have.
	if not DB.ZONE_SETS.has(zone): return ""
	var foe: bool = what in ["foe", "lead"]; var dry := int(state.get("gear_dry", 0)) if foe else 0
	if randf() >= (float(GEAR_DROP[what]) + GEAR_DRY * dry) * gear_luck:
		if foe: state["gear_dry"] = dry + 1
		return ""
	state["gear_dry"] = 0; return _armor_drop(zone, what) if randf() < 0.62 else _weapon_drop(zone, what)
const SUITS := 0.75                # 2.2.0: three drops in four are of a stat you put your points in
func stat_suits(stat: String, n: int) -> bool:
	## Whether something that asks for so much of a stat is for you: you have it, or the stat is one of the two you have the most of.
	if stat_total(stat) >= n: return true
	var more := 0
	for s in ["might", "finesse", "spirit"]: more += int(s != stat and stat_total(s) > stat_total(stat))
	return stat_total(stat) > 0 and more < 2
func _weapon_drop(zone: String, what: String) -> String:
	var pool: Array = DB.zone_weapon_ids(zone); var mine: Array = pool.filter(func(id): var q := Abil.need(String(id)); var st_ := String(DB.WEAPON_STAT[DB.zone_weapon(String(id)).type]); return stat_suits(st_, int(q.get("n", 0))) and (not q.is_empty() or stat_total(st_) > 0))
	if not mine.is_empty() and randf() < SUITS: pool = mine
	var have_: Array = zw_owned().map(func(id): return DB.bare(String(id))); var lack: Array = pool.filter(func(id): return not have_.has(id)); var from: Array = lack if not lack.is_empty() and randf() < 0.5 else pool
	return Mods.roll(String(from[randi() % from.size()]), what)      # 1.12.0: each one as it falls, with modifiers and a level of its own
func _armor_drop(zone: String, what: String) -> String:
	## 2.2.0: a place on the body, an ability of that place, and the piece that carries it: heavy armor for Strength and Vitality, light for the rest. A charm is one of the grade beside the zone.
	var slot: String = Abil.PLACES[randi() % Abil.PLACES.size()]; var zi := DB.ZONE_ORDER.find(zone); var as_id := func(a: String) -> String: return "charm_%d" % clampi(int(floor(float(DB.ZONE_GRADE[zi]))), 1, 6) if slot == "charm" else DB.zone_armor_id(zone, int(String(DB.SKILLS[a].stat) in ["finesse", "spirit"]), slot)
	var pool: Array = Abil.SLOTS[slot]; var mine: Array = pool.filter(func(a): return stat_total(String(DB.SKILLS[a].stat)) > 0 and stat_suits(String(DB.SKILLS[a].stat), int(Abil.need(Abil.put(as_id.call(a), String(a))).get("n", 0))))
	if not mine.is_empty() and randf() < SUITS: pool = mine
	var have_: Array = (state.player.get("gear", []) as Array).map(func(id): return DB.bare(String(id)) + Abil.of(String(id))); var lack: Array = pool.filter(func(a): return not have_.has(String(as_id.call(a)) + String(a))); var from: Array = lack if not lack.is_empty() and randf() < 0.5 else pool
	var got := String(from[randi() % from.size()]); var base: String = as_id.call(got); return Abil.put(base if slot == "charm" else Mods.roll(base, what), got)
var gear_luck := 1.0               # for the tests
func gear_scrap(id: String) -> int:
	## What a piece is worth in gold. (Another exactly like one you have is sold off on the spot.) 1.13.0: about a tenth of what it was: found gear was
	## the best trade in the game, far ahead of cards.
	var lv: int = int(DB.zone_weapon(id).level) if ":" in id else int(DB.gear(id).level); return int(round((3.0 + 0.9 * lv) * Mods.worth(id))) * 10      # 1.21.0: and less again, for about twice as much is found now
var wmod := {}                      # 1.12.0: what the modifiers of the weapon in hand do in a fight (Mods.fights)
func wm(k: String) -> float: return float(wmod.get(k, 0.0))
func magic_hand() -> bool: return Arsenal.MAGIC.has(String(state.player.weapon))
func swap_weapon() -> void:
	## The next weapon you own: each kind you have bought or forged, then each zone weapon.
	var hand: Array = []; var st: Array = gear_stored()
	for w in state.player.owned:
		if wbest(String(w)) > 0 and equip_why("%s_%d" % [String(w), wgrade(String(w))]) == "" and not st.has("%s_%d" % [String(w), wgrade(String(w))]): hand.append(String(w))
	for z in zw_owned():
		if not st.has(z) and equip_why(String(z)) == "": hand.append(String(z))
	if hand.size() < 2: return
	var cur := zw_hand() if zw_hand() != "" else String(state.player.weapon); var nx: String = hand[(hand.find(cur) + 1) % hand.size()]
	if ":" in nx: take_zw(nx)
	else: take_up(nx, wgrade(nx))
func has_gear(id: String) -> bool: return state.player.get("gear", []).has(id)

const SET_HP := 8.0            # what a set adds for each grade: health,
const SET_ATK := 2.0           # and attack in percent. 0.88.0: 2 (was 3): with gloves, charm, blade and set, attack came to +60% at the last grade
func set_tier() -> int:
	## The lowest grade among helm, body, gloves and boots: all four of Iron or better is an Iron set, and so on.
	var m := 9
	for slot in ["head", "body", "hands", "feet"]:
		var gid := worn(slot); m = min(m, gear_grade(gid) if gid != "" else 0)
	return m
func gear_grade(id: String) -> int:
	## The grade a piece counts as: its own, or for a zone's piece the crafted grade it stands beside.
	var tr := DB.gear_no(id); return tr if tr < 100 else int(DB.gear(id).grade)
var needs_on := true               # the tests turn this off, and on where they mean to: most of them take up whatever they try out
func equip_why(id: String) -> String:
	## "" if you can use this weapon or piece of armor; otherwise what it asks for. 2.2.0: so much of one stat, in place of a class and a hero level.
	if not needs_on: return ""
	var q := Abil.need(id); return "" if q.is_empty() or stat_total(String(q.stat)) >= int(q.n) else "Needs %d %s. You have %d." % [int(q.n), String(DB.STAT_NAME[q.stat]), stat_total(String(q.stat))]

func craft_gear(id: String) -> bool:
	var g := DB.gear(id)
	if has_gear(id) or Plans.lock("gear:%d" % int(g.tier)) != "" or not pay(g.cost, true): return false
	if not state.player.has("gear"): state.player["gear"] = []
	state.player.gear.append(id); state.stats["crafted"] = int(state.stats.get("crafted", 0)) + 1
	var cur := worn(g.slot)
	if cur == "" or gear_grade(cur) <= int(g.tier): equip(id)           # (the same grade too: you made it for what it can do)
	gear_fit(); changed.emit(); return true

func equip(id: String) -> void:
	if not has_gear(id) or equip_why(id) != "" or gear_stored().has(id): return
	if not state.player.has("equip"): state.player["equip"] = {}
	state.player.equip[DB.gear(id).slot] = id; recalc(); changed.emit()

func unequip(slot: String) -> void:
	if worn(slot) != "" and gear_free() <= 0: toast.emit("Your bag is full. Make room first.", "bag"); return      # 1.1.1: what comes off goes into the bag
	if state.player.has("equip"): state.player.equip.erase(slot); recalc(); changed.emit()

func rare_hint(cost: Dictionary) -> String:
	## Where to go for whatever material of a later region a price asks for and you have not got.
	for k in DB.RARE:
		if cost.has(k) and have(k) < int(cost[k]): return "%s is mined from glowing veins in %s." % [DB.ITEMS[k][0], String(DB.REGION[int(DB.RARE[k])]).replace("The ", "the ")]
	for fam in [DB.METAL, DB.LEATHERS, DB.CLOTHS]:
		for t in range(2, 5):
			var k: String = fam[t]
			if cost.has(k) and have(k) < int(cost[k]): return "%s comes from %s: %s" % [DB.ITEMS[k][0], String(DB.REGION[t - 1]).replace("The ", "the "), mat_source(k)]
	return ""
func mat_source(k: String) -> String:
	## How a later tier of material is made, in a few words.
	for t in range(1, 5):
		if DB.METAL[t] == k: return ["", "smelt iron ore", "smelt iron ore with coal", "smelt mithril ore from its blue-veined rocks with coal", "smelt adamant ore from its green crystal rocks with coal"][t] + " at your Smelter."      # 0.91.0: named for the nodes they come from
		if DB.LEATHERS[t] == k: return "tan hides from its animals, or from Hesper's Stall, at your Tannery."
		if DB.CLOTHS[t] == k: return "weave thread from its plants at your Loom."
	return ""

func roll_finish(card: Dictionary, strength: int) -> void:
	## 1.5.0: a card can come out of the altar holographic, by chance: the rarer the essence, the likelier. It is worth more for good. (1.5.1: no stamped cards.)
	var g := maxi(0, strength - 1)
	var holo := float(DB.FINISH_ODDS.holo[0]) + float(DB.FINISH_ODDS.holo[1]) * g
	if finish_force != "": card["finish"] = finish_force
	else:
		var r := rng.randf()
		if r < holo: card["finish"] = "holo"
	if card.has("finish"): state.stats["finished"] = int(state.stats.get("finished", 0)) + 1
var finish_force := ""          # for tests and pictures: every card imbued comes out holographic ("holo"), or "" for chance

func grade_card(card: Dictionary) -> int:
	## Send a card for grading: it comes back sealed, with a number on it. A mint card never grades below 8.
	if int(card.get("slab", 0)) > 0 or not pay({"moonsilver": 1}): return 0
	var r := randf(); var g := 6
	for o in DB.SLAB_ODDS:
		r -= float(o[1])
		if r <= 0.0: g = int(o[0]); break
	if card.get("mint", false): g = max(g, 8)
	var was := card_value(card); card["slab"] = g; state.stats["graded"] = int(state.stats.get("graded", 0)) + 1
	var past: Array = state.get("graded_log", []); past.push_front({"uid": uid(), "sp": String(card.get("sp", "")), "v": int(card.get("v", 0)), "g": g, "was": was, "now": card_value(card)}); state["graded_log"] = past.slice(0, 8); changed.emit(); return g      # 1.18.0: the last few, for the desk's page

func slab_odds(card: Dictionary) -> Dictionary:
	## 1.18.0: how likely each grade is for this card. A mint card never grades below 8.
	var out := {}
	for o in DB.SLAB_ODDS: var g := maxi(int(o[0]), 8) if card.get("mint", false) else int(o[0]); out[g] = float(out.get(g, 0.0)) + float(o[1])
	return out
func slab_worth(card: Dictionary, g: int) -> int:
	## What this card would be worth with that grade on it.
	var c := card.duplicate(); c["slab"] = g; return card_value(c)
func card_is(card: Dictionary, want: String) -> bool:
	return int(card.get("slab", 0)) > 0 if want == "graded" else String(card.get("finish", "")) == want

const ARCHIVE_KEEP := 0.2       # the Hall's Archive: one card in five is learned without using up the essence

# ------------------------------------------------------------------ 1.0.2: discovered cards, reprints, and the card market
## A card is known once essence has taught it to you (Learn): a creature in one rarity, or a spell or utility card. Until then it is hidden in the Cards pages
## and the Codex. 1.26.0: any card you know can be printed at the Card Press as often as you like: a sheet of paper as it joins the queue, ink as it is printed.
var just_found := {}             # the uids of cards just learned, for the reveal to call out. Not saved.
func mark_printed(sp: String, v: int) -> void:
	var pr: Dictionary = state.get("printed", {})
	if not pr.has(sp): pr[sp] = [false, false, false, false, false]
	pr[sp][v] = true; state["printed"] = pr
func printed(sp: String, v: int) -> bool:
	## Whether this creature in this form has been discovered. For shops opened before the record was kept, a card in the binder that came
	## from essence counts, read once into the record; so does a boss's card, which no essence makes, once you have it (see make_card).
	if not state.has("printed_read"):
		state["printed_read"] = true
		for c in state.cards:
			if c.has("spell") or not DB.species.has(String(c.sp)): continue
			if String(c.get("grade", "")) == "essence" or String(DB.species[c.sp].biome) == "boss": mark_printed(String(c.sp), int(c.v))
	var pr: Dictionary = state.get("printed", {})
	return pr.has(sp) and bool(pr[sp][v])
func discovered(sp: String, v: int) -> bool: return printed(sp, v)
func spell_found(id: String) -> bool:
	## Whether this spell or utility card has been discovered: imbued once, or one of it is yours (the starting cards, and saves from before 1.0.2).
	if not state.has("found_spells"): state["found_spells"] = {}
	if not state.has("spells_read"):                                  # read once from what you own: the starting cards, and saves from before 1.0.2
		state["spells_read"] = true; _spells_moved()
		for c in state.cards:
			if c.has("spell"): state.found_spells[String(c.spell)] = true
	return bool(state.found_spells.get(id, false))
func mark_spell_found(id: String) -> void:
	if not state.has("found_spells"): state["found_spells"] = {}
	state.found_spells[id] = true
# ---- 1.1.0: cards in chests. Any chest may hold one of its zone's own cards: never certain, and as rare as the zone's essence (Common 88 in 100 down to Mythic 1 in 1000).
const CHEST_CARD := [0.18, 0.30, 0.45, 0.60]      # the chance of a card: a chest in the open; and one hidden on purpose, by how well (1 to 3)
func chest_card_odds(open: bool, cache: int) -> float: return float(CHEST_CARD[clampi(cache, 0, 3)]) if (open or cache > 0) else 0.3
func chest_card(b: String, lv: int) -> Dictionary:
	## A card found in a chest: a creature of the zone (its caves' if the zone has none of its own), at the zone's level, its rarity rolled as essence is.
	var pool: String = b if DB.by_biome.has(b) else "cave"
	var inst := make_inst(roll_species(pool), maxi(1, lv), 1.0); inst.v = clampi(essence_strength(lv, 1) - 1, 0, 4); return inst
# ---- 1.1.0: card treasures. Each zone hides three: a supply blimp that came down with its crates, a collector's binder lost in a hollow log, and a
# promo card in a sealed tin on a cairn. Each is found once. What is in them is the zone's own cards, rarer than its essence makes them, and the promo
# is a card that exists nowhere else: one of the zone's creatures in its Rare form, specially printed, worth a good deal more than the same card off
# your press. All of it is priced as any of the zone's cards is, by the zone's danger, so a find in Greenmeadow is a few dozen gold and one in the
# far north a few hundred.
const FIND_KINDS := ["wreck", "binder", "promo"]
const PROMO_WORTH := 1.6        # (no longer used: a promo is priced by its zone)
func promo_price(zone: String) -> int:
	## What a zone's promo card is worth, in tenths of a gold: 40 gold in the first zone, about 33 more for each zone north, 400 in the last.
	return (40 + 33 * maxi(0, DB.ZONE_ORDER.find(zone))) * 10
func find_cards(kind: String, b: String, lv: int) -> Array:
	## The cards in one find: three from a wreck's crates, four from a binder (one at least Rare), one promo.
	var pool: String = b if DB.by_biome.has(b) else "cave"; var out := []
	match kind:
		"wreck", "binder":
			for i in (3 if kind == "wreck" else 4):
				var inst := make_inst(roll_species(pool), maxi(1, lv), 1.0); inst.v = clampi(essence_strength(lv, 3) - 1, 0, 4); out.append(inst)
			if kind == "binder" and not out.any(func(c): return int(c.v) >= 2): out[-1].v = 2
		"promo": out.append(promo_card(b, lv))
	return out
func promo_card(b: String, lv: int) -> Dictionary:
	## The zone's promo: always the same creature for a zone in a given world, in its Rare form, marked as a promo.
	var pool: Array = DB.by_biome.get(b, DB.by_biome["cave"]); var sp := String(pool[absi(hash([int(state.seed), b, "promo"])) % pool.size()])
	var inst := make_inst(sp, maxi(1, lv), 1.0); inst.v = 2; inst["promo"] = b; return inst
func is_promo(card: Dictionary) -> bool: return String(card.get("promo", "")) != ""
func log_found(key: String) -> void:
	## 1.0.3: the discoveries, newest last, for the altar to show: [{k: market key, d: day}], the last thirty.
	var l: Array = state.get("found_log", []); l.append({"k": key, "d": int(state.day)})
	while l.size() > 30: l.pop_front()
	state["found_log"] = l
func key_found(key: String) -> bool:
	if key.begins_with("s:"): return Ring.SPELLS.has(key.substr(2)) and spell_found(key.substr(2))
	var p := key.split(":"); return p.size() == 2 and DB.species.has(String(p[0])) and printed(String(p[0]), int(p[1]))
func found_count() -> Array:
	## [forms discovered, forms there are] over every creature essence can make, and spells: [found, of].
	var n := 0; var of := 0
	for sp in DB.species_list:
		if String(DB.species[sp].biome) == "boss" or not DB.by_biome.has(String(DB.species[sp].biome)): continue
		for v in 5:
			of += 1
			if printed(String(sp), v): n += 1
	var sn := 0
	for id in Ring.shown_order():
		if spell_found(String(id)): sn += 1
	return [n, of, sn, Ring.shown_order().size()]

func reprint_forms() -> Array:
	## Every card that can be reprinted, as keys ("sp:v" for a creature in a form, "s:id" for a spell or utility card), zone by zone.
	var out := []
	for b in DB.BIOMES + ["cave", "ruin"]:
		for sp in DB.by_biome.get(b, []):
			for v in 5:
				if printed(String(sp), v): out.append("%s:%d" % [sp, v])
	for id in Ring.shown_order():
		if spell_found(String(id)): out.append("s:" + String(id))
	return out
func key_card(key: String) -> Dictionary:
	## A plain card for a market key: what a reprint of it would be, for pricing and showing.
	if key.begins_with("s:"):
		var id := key.substr(2); return {"spell": id, "sp": String(DB.species.keys()[0]), "v": spell_rarity(id), "mods": [], "lvl": 1, "grade": "essence", "gen": 0, "bond": 0, "bonus": 1.0}
	var p := key.split(":"); var sp := String(p[0]); var bio := String(DB.species[sp].biome)
	return {"sp": sp, "v": int(p[1]), "mods": [], "lvl": max(1, level_of(bio if DB.BIOMES.has(bio) else state.start_biome)), "grade": "essence", "gen": 0, "bond": 0, "bonus": 1.0}
func common_worth(zone: String) -> int:
	## 1.18.0: what a Common card from a zone is worth, over all its creatures: for the travel shop's page.
	var sum := 0; var ids: Array = DB.by_biome[zone]
	for sp in ids: sum += card_value(key_card("%s:0" % sp))
	return Coin.q(float(sum) / maxf(1.0, ids.size()))
func reprint_why(key: String) -> String:
	## Why this card cannot be printed now, or "".
	if not key_found(key): return "You have not learned this card."
	return "" if paper_ready() >= 1 else "You need paper. Make some at the Paper Vat."
func reprint(key: String, n := 1) -> Array:
	## Up to n copies of a card you know join the print queue, a sheet of paper each. Returns the cards-to-be.
	var out := []
	for i in n:
		if reprint_why(key) != "": break
		take_paper(); var card := key_card(key); var bonus := (1.1 if has_study("press") else 1.0) * (1.15 if has_relic("volcanic") else 1.0)
		card.merge({"uid": uid(), "stall": false, "show": false, "bonus": snappedf(bonus if not card.has("spell") else 1.0, 0.01), "mint": false, "art": rng.randi() % 10000, "reprint": true}, true)
		card.erase("finish"); roll_finish(card, int(card.v) + 1)
		line().append({"c": card, "st": 0, "qs": [PLAIN_Q, PLAIN_Q, 0.0, 0.0]}); state.stats.pressed += 1; state.stats["reprints"] = int(state.stats.get("reprints", 0)) + 1
		out.append(card)
	if not out.is_empty(): tip("proof", "It's in the print queue. Print it at the Card Press, then cut it."); changed.emit()
	return out
func unqueue(e: Dictionary) -> bool:
	## 1.26.0: a card taken out of the print queue again. Its sheet of paper goes back into stock.
	if not line().has(e) or int(e.st) != 0: return false
	line().erase(e); state.items["paper"] = count("paper") + 1; changed.emit(); return true

const ASSORTED_SPELLS := 0.25  # 1.0.3: at most this share of an assorted run is spell and utility cards
func unsold() -> Dictionary:
	## 1.7.0: how many copies of each card are made and not sold yet, by market key: on the line, in the bin, on the shelves and in the
	## binder, less one of each for your own collection.
	var out := {}
	for e in line(): var k := mkey(e.c); out[k] = int(out.get(k, 0)) + 1
	var mine := {}
	for c in state.get("cards", []):
		if c.get("worn", false) or not (c.has("spell") or c.has("sp")): continue
		var k := mkey(c)
		if not c.get("stall", false) and not mine.has(k): mine[k] = true; continue
		out[k] = int(out.get(k, 0)) + 1
	return out
const STAFF_KEEP := 3             # how many copies of a card staff keep on hand
const OVERSOLD := 0.65            # a card that fetches less than this share of its worth is oversold
func staff_enough(key: String, have_n: int) -> bool:
	## Whether staff should leave a card alone for now: there are three of it not sold yet, or too many have been sold already and its price is down.
	return have_n >= STAFF_KEEP or demand(key) < OVERSOLD

func assorted_plan(n: int, top := 5, spell_room := -1, staff := false) -> Array:
	## "Mix of best sellers": up to n cards chosen for you by what customers can pay for and what is waiting to be sold already (Buyers.plan), as far as the paper goes.
	return Buyers.plan(mini(n, paper_ready()), top, spell_room, staff)
func reprint_assorted(n: int) -> Array:
	## Queues the assorted plan. Returns the cards-to-be, least valuable first.
	var out := []
	for k in assorted_plan(n): out.append_array(reprint(String(k), 1))
	out.sort_custom(func(a, c): return card_value(a) < card_value(c)); return out

# ---- the card market. Every card has its own demand. Selling copies of one card fills the market for it: its price falls, and customers
# pass it over more often, so it sells slower. The market drains day by day. Each card's demand also drifts on its own over a week or two,
# and a few cards each week are sought after by collectors.
const SAT_DRAIN := 0.72          # each morning, how much of a card's glut is left
const DEMAND_FLOOR := 0.3        # a flooded card still fetches this share of its worth
const HOT_ODDS := 4              # out of 100: the chance a card is sought after in a given week
const HOT_BOOST := 0.35
func mkey(card: Dictionary) -> String: return ("s:" + String(card.spell)) if card.has("spell") else "%s:%d" % [String(card.sp), int(card.v)]
func card_market() -> Dictionary:
	## {market key: {"sat": glut, "n": sold today, "h": glut each of the last days, "w": sold each of the last days}}
	if not state.has("card_market"): state["card_market"] = {}
	return state.card_market
func sale_weight(card: Dictionary) -> float:
	## How much one sale fills the market for that card: the rarer and dearer the card, the fewer buyers there are for it, so the more each sale counts.
	var v := clampi(int(card.v), 0, 4); var worth: float = float(spell_value(String(card.spell))) if card.has("spell") else float(card_value(card))
	return 0.05 + 0.06 * v + 0.025 * log(1.0 + maxf(worth, 0.0) / 50.0) / log(2.0)
func glut_of(key: String) -> float: return float(card_market().get(key, {}).get("sat", 0.0))
func hot(key: String, day := -1) -> bool:
	if day < 0: day = int(state.day)
	return absi(hash([int(state.seed), key, int(day / 7), "hot"])) % 100 < HOT_ODDS
func trend(key: String, day := -1) -> float:
	## How keen buyers are on this card on a given day, before any glut: a slow swell and ebb of up to 15% either way, and the weeks it is sought after.
	if day < 0: day = int(state.day)
	var h := absi(hash([int(state.seed), key, "trend"])); var period := 6.0 + float(h % 9); var phase := float((h / 9) % 628) / 100.0
	return (1.0 + 0.15 * sin(phase + float(day) * TAU / period)) * ((1.0 + HOT_BOOST) if hot(key, day) else 1.0)
func demand(key: String) -> float:
	## The share of its worth a card fetches today: its trend, pulled down by how much of it has been sold lately.
	return maxf(DEMAND_FLOOR, trend(key) / (1.0 + glut_of(key)))
func demand_of(card: Dictionary) -> float: return demand(mkey(card))
func worth(card: Dictionary) -> int:
	## 2.1.4: what a card is worth, wherever the game says it: what it sells for in your shop today ("Lets just put the daily market price as their worth- showing both is too much info"). It is
	## the same number on the card's face, on its tag in the case and at the counter. (card_value is what it would be on an ordinary day: sums and rules go by that, and nothing shows it.)
	return ticket(card)
func worth_whole(card: Dictionary) -> int: var q := card.duplicate(); q.erase("worn"); return ticket(q)      # what a worn card would be worth restored
func worth_if(card: Dictionary, value: float) -> int: return Coin.q(float(ticket(card)) * value / maxf(1.0, float(card_value(card))))      # what it would be worth today if its value were this
func market_price(card: Dictionary) -> int:
	## What a card fetches on the market today: its worth times its demand. Its suggested retail price.
	return Coin.q(float(card_value(card)) * demand_of(card))
func pass_odds(card: Dictionary) -> float:
	## The chance a customer who could take this card passes it over, because they have seen plenty of it lately.
	return clampf(glut_of(mkey(card)) * 0.45, 0.0, 0.8)
func passes(card: Dictionary) -> bool:
	var o := pass_odds(card); return o > 0.0 and not sure_sale and rng.randf() < o
func market_sold(card: Dictionary, share := 1.0) -> void:
	## A copy of this card has been sold: the market for it fills. share is less than 1 for sales far away (by blimp, to other towns' shops).
	if not card.has("spell") and not (card.has("sp") and card.has("lvl") and card.has("v")): return      # not a whole card: nothing to count
	_count_sold(mkey(card), sale_weight(card) * share)
func key_sold(key: String, share := 1.0) -> void: _count_sold(key, sale_weight(key_card(key)) * share)      # 1.26.0: a card that went in a pack
func _count_sold(k: String, w: float) -> void:
	var m := card_market(); var e: Dictionary = m.get(k, {"sat": 0.0, "n": 0, "h": []})
	e.sat = float(e.sat) + w; e.n = int(e.get("n", 0)) + 1; e["day"] = int(state.day); m[k] = e
func market_day() -> void:
	## A new morning: each card's glut drains, and yesterday's is kept for the price history (the last seven days).
	var m := card_market()
	for k in m.keys():
		var e: Dictionary = m[k]; var h: Array = e.get("h", [])
		h.append(snappedf(float(e.sat), 0.001))
		while h.size() > 7: h.pop_front()
		e.h = h; e.sat = float(e.sat) * SAT_DRAIN
		var wk: Array = e.get("w", []); wk.append(int(e.get("n", 0)))
		while wk.size() > 7: wk.pop_front()
		e["w"] = wk; e.n = 0
		if float(e.sat) < 0.005 and h.all(func(x): return float(x) < 0.005) and wk.all(func(x): return int(x) == 0): m.erase(k)
	var hots := []                                                   # the cards collectors are after this week, among those you have discovered
	if int(state.day) % 7 == 0 or not state.has("hot_told"):
		for k in reprint_forms():
			if hot(String(k)): hots.append(String(k))
		state["hot_told"] = int(state.day)
		if not hots.is_empty():
			var names := hots.slice(0, 3).map(func(k): return card_name_of(String(k)))
			news.emit("Collectors are looking for %s this week." % and_list(names), "star")
func sold_week(key: String) -> int:
	## How many copies of this card were sold in the last seven days, today's included.
	var e: Dictionary = card_market().get(key, {}); var n := int(e.get("n", 0))
	for x in e.get("w", []).slice(-6): n += int(x)
	return n
func price_history(key: String) -> Array:
	## What a plain copy of this card fetched in your shop each of the last seven days, today last (and today's is what it says it is worth).
	var base := float(ticket(key_card(key))) / maxf(0.01, demand(key)); var e: Dictionary = card_market().get(key, {}); var h: Array = e.get("h", []); var out := []
	for i in 7:
		var d := int(state.day) - 6 + i; var s := 0.0
		if i == 6: s = glut_of(key)
		else:
			var j := h.size() - (6 - i)
			s = float(h[j]) if j >= 0 and j < h.size() else 0.0
		out.append(int(round(base * maxf(DEMAND_FLOOR, trend(key, d) / (1.0 + s)))))
	return out
func demand_word(key: String) -> Array:
	## [a word for how the market stands for this card, the theme colour for it].
	var r := demand(key)
	if hot(key) and glut_of(key) < 0.3: return ["In demand", "Gold"]
	if r >= 1.08: return ["Strong", "Good"]
	if r >= 0.9: return ["Steady", ""]
	if r >= OVERSOLD: return ["Soft", "Warn"]
	return ["Oversold", "Bad"]
func card_name_of(key: String) -> String:
	if key.begins_with("s:"): return String(Ring.SPELLS[key.substr(2)].name)
	var c := key_card(key); return "%s %s" % [String(DB.RARITY[int(c.v)]), String(DB.species[String(c.sp)].name)]

func mark_seen(sp: String, v: int) -> void:
	if not state.codex.has(sp): state.codex[sp] = [false, false, false, false, false]
	if not state.codex[sp][v]: state.codex[sp][v] = true
func mark_owned(sp: String) -> void:
	## A card of this creature has been yours. An island's set is its creatures' cards, not the sight of them.
	if not state.has("owned"): state["owned"] = {}
	if not state.owned.has(sp): state.owned[sp] = true; _check_set(String(DB.species[sp].biome))
func isle_order() -> Array:
	## The islands in the order they open: your home run first, then by how dangerous they are.
	if zone_order.size() == DB.BIOMES.size(): return zone_order.duplicate()      # as they lie, south to north
	var bl: Array = DB.ZONE_ORDER.duplicate(); var st := String(state.start_biome)
	if bl.has(st) and bl[0] != st: var at := bl.find(st); bl[at] = bl[0]; bl[0] = st
	return bl
func isle_gate(b: String) -> String:
	## Why the blimp will not fly to a zone, or "" if it will: it flies only to a station you have found on foot.
	if not DB.BIOMES.has(b): return ""
	if not Travel.mine(b): return "tool"                               # 1.14.0: and whose travel tool has been won
	return "" if station_found(b) else "station"                       # 1.5.0: one land: any zone whose station you have walked up to

func codex_count() -> int:
	var n := 0
	for sp in state.codex:
		for x in state.codex[sp]:
			if x: n += 1
	return n

func find(arr: Array, id: int):
	for x in arr:
		if int(x.uid) == id: return x
	return null

# ------------------------------------------------------------------ essence
func essence_cap() -> int: return DB.ESSENCE_CAP + (30 if has_study("pens") else 0)
const ESS := "any"                # 1.8.0: what an essence's "b" says now. There are five kinds, one for each rarity, whatever zone it came from
func essence_name(_biome: String, strength: int) -> String: return "%s essence" % String(DB.ESSENCE[clampi(strength, 1, 5)])
func essence_zones() -> Array:
	## 1.8.0: where the creatures an essence can become are from: every zone you have set foot in, and the caves once you have been underground.
	var out: Array = DB.BIOMES.filter(func(b): return bool(town(b).found) or b == String(state.start_biome))
	if int(state.stats.get("caves", 0)) > 0: out.append_array(["cave", "ruin"])
	return out
func mix_essence(packs: Array) -> void:
	## Essence from a game saved before 1.8.0 was kept by zone: it is all one now.
	for e in packs: e["b"] = ESS
func earlier_zones(biome: String) -> Array:
	## The zones gentler than this one, gentlest first.
	var out: Array = DB.BIOMES.filter(func(b): return int(biome_level.get(b, 1)) < int(biome_level.get(biome, 1)))
	out.sort_custom(func(a, b): return int(biome_level.get(a, 1)) < int(biome_level.get(b, 1))); return out
const ESSENCE_BONUS := 0.05      # 0.61.1: the bonus chance, for each gentler zone behind you. 1.8.0: 5% in the second zone, 10% in the third, 55% in the twelfth (it was 3, 6 and 33): now that essence is all of one kind, this is what a harder zone is worth
func bonus_essence_odds(biome: String) -> float: return ESSENCE_BONUS * float(earlier_zones(biome).size())
func extra_essence(biome: String, _odds: float, tier: int) -> Array:
	## 0.61.0: what a kill in this zone gives on top of its own essence: [{b, g}, ...]. One more chance, at the same odds, for each gentler zone
	## behind you (three at most), each for an essence of one of those zones at the strength its own enemies would give. So the further north
	## you fight, the more essence comes home, and a press that prints many cards at once has something to print.
	## 0.61.1: ONE bonus roll a kill, whatever was killed. Its chance grows the deeper you are; what it gives is drawn from all the zones before this one.
	var out := []; var back := earlier_zones(biome)
	if not back.is_empty() and randf() < bonus_essence_odds(biome):
		out.append({"b": ESS, "g": essence_strength(1, tier)})
	return out
func essence_strength(_lvl: int, tier: int) -> int:
	## 0.62.0: what an essence drops as. Rolled on the drop, the same in every zone: Common 88 in 100, Uncommon 9, Rare 2.4, Epic 0.5, Mythic 0.1.
	## A leader's (tier 3 and up) is one step better. The essence makes a card of that rarity or better; which creature is still not known.
	var r := randf() * 100.0; var g := 1
	for i in 5:
		r -= float(DB.ESSENCE_ODDS[i])
		if r <= 0.0: g = i + 1; break
	return clampi(g + (1 if tier >= 3 else 0), 1, 5)
func form_essence(strength: int, v: int) -> int:
	## 0.64.0: what a rarer wild creature (v 1 Uncommon to 4 Mythic) does to its essence. On top of the usual roll there is a second chance, by its form,
	## that the essence is of the creature's own rarity: Uncommon 15 in 100, Rare 10, Epic 8, Mythic 5. It never makes an essence worse.
	if v >= 1 and randf() < float(DB.FORM_ESSENCE[clampi(v, 0, 4)]): return maxi(strength, v + 1)
	return strength

func boss_essence(biome: String, zone := {}) -> int:
	## How strong the essence a boss carries is: set by how dangerous its island is, so the first island's boss never gives the best there is.
	var danger: int = level_of(biome) if DB.BIOMES.has(biome) else int(zone.get("level", 1))
	if not zone.is_empty() and zone.get("vault", false): return 5
	return int(DB.BOSS_ESSENCE[clampi(danger - 1, 0, DB.BOSS_ESSENCE.size() - 1)])

func add_essence(_biome: String, strength: int) -> bool:
	## A sealed essence goes in your own satchel. False if the satchel is full.
	if not state.has("packs"): state["packs"] = []
	if not state.has("crew"):                                                              # saves from before staff were people: the hands they had, given names and posts
		var had: int = int(state["staff"]) if state.has("staff") else pop_cap()
		if not state.has("staff"): state["shop_open"] = true
		state["crew"] = []; state.erase("staff"); add_hands(min(had, pop_cap()))
	for c_ in state.cards: c_.erase("held")
	if bag().packs.size() >= essence_cap(): return false
	if has_study("lines") and strength < 5 and randf() < 0.2: strength += 1
	bag().packs.append({"b": ESS, "g": strength}); state.stats["essence"] = int(state.stats.get("essence", 0)) + 1
	flag("foe"); tip("essence", "Essence. Store it at the Stock hatch in your shop."); changed.emit(); return true

func essence_stacks() -> Array:
	## The sealed essence in the shop's stock, grouped: [{b, g, n}], strongest first.
	return _stacks(state.get("packs", []))
func _stacks(packs: Array) -> Array:
	var m := {}
	for e in packs:
		var k := int(e.g)
		if not m.has(k): m[k] = {"b": ESS, "g": int(e.g), "n": 0}
		m[k].n += 1
	var out: Array = m.values(); out.sort_custom(func(a, c): return a.g > c.g if a.g != c.g else a.b < c.b); return out


var imbue_only := ""            # for tests: "creature" or "spell": what essence teaches
const SPELL_SHARE := 0.25       # 0.60.0: one card in four that essence teaches is a spell or utility card; you do not choose

# ------------------------------------------------------------------ the production line: paper and ink, proof, print, cut
func line() -> Array:
	## Every card on its way through the back room: {"c": the card, "st": 0 a proof waiting to be printed or 1 printed and waiting to be cut, "qs": how well each step was done}.
	if not state.has("line"): state["line"] = []
	return state.line
func line_at(st: int) -> Array: return line().filter(func(e): return int(e.st) == st)
func paper_ready() -> int: return usable("paper")
func take_paper() -> void:
	## 1.5.0: one sheet for the press. Paper is paper: how well it was made decides how many sheets came of the work, not how good they are.
	state.items["paper"] = count("paper") - 1
func take_lot(id: String, n: int) -> void:
	## Uses n of a material from the shop's stock.
	state.items[id] = maxi(0, count(id) - n)
func add_made(id: String, n: int) -> int:
	## Adds what a station made. Returns how many there was room for.
	var have := count(id); var got: int = mini(n, maxi(0, item_cap() - have))
	if got > 0:
		state.items[id] = have + got
		if id == "paper": state.stats["sheets"] = int(state.stats.get("sheets", 0)) + got; flag("press")
		elif DB.INKS.has(id): state.stats["ground"] = int(state.stats.get("ground", 0)) + got; flag("blank")
	return got
func tier(b: Dictionary) -> int: return clampi(int(b.get("lvl", 1)), first_model(String(b.get("type", ""))), 5)
func first_model(type: String) -> int: return int(DB.MODEL_FIRST.get(type, 1))      # 1.5.0: the Card Cutter starts at its second model (the knife and rule is gone)
func model_no(b: Dictionary) -> int: return tier(b) - first_model(String(b.type)) + 1      # which model this is, as the player counts them
func model_count(b: Dictionary) -> int: return model_max(b) - first_model(String(b.type)) + 1
func best_tier(type: String) -> int:
	var t := 0
	for b in state.buildings:
		if b.type == type: t = maxi(t, tier(b))
	return t
func model_name(b: Dictionary) -> String:
	## What machine stands here: the stations of the line have named models, the rest are plain, sturdy or a master's.
	if DB.MODELS.has(b.type): return String(DB.MODELS[b.type][tier(b) - 1])
	return ("%s %s" % [DB.MODEL_WORDS[clampi(int(b.lvl), 1, 3)], String(DB.BUILDINGS[b.type].name)]) if int(b.lvl) > 1 else String(DB.BUILDINGS[b.type].name)
const LEVELLED := ["prod", "press", "recipe", "seal", "restore", "mail", "paper", "ink", "cut", "stall", "rack", "appraise", "auction", "cellar", "bin", "snacks", "decks", "tradein", "preorder", "vending"]
func levels(b: Dictionary) -> bool: return DB.BUILDINGS.has(b.type) and String(DB.BUILDINGS[b.type].kind) in LEVELLED      # 1.7.0: whether there is a better version of this station at all
func model_max(b: Dictionary) -> int: return 5 if DB.MODELS.has(b.type) else 3
func next_model(b: Dictionary) -> String:
	if int(b.lvl) >= model_max(b): return ""
	return String(DB.MODELS[b.type][tier(b)]) if DB.MODELS.has(b.type) else "%s %s" % [DB.MODEL_WORDS[int(b.lvl) + 1], String(DB.BUILDINGS[b.type].name)]
func model_cost(b: Dictionary) -> Dictionary:
	## What the next model costs: parts you make, and gold (DB.MODEL_GOLD).
	## 0.80.0: the parts are the kind that machine is made of (a press is mostly metal, a loom mostly cloth), of the next tier: iron, steel, mithril, adamant.
	var c: Dictionary = DB.model_parts(String(b.type), tier(b) if DB.MODELS.has(b.type) else int(b.lvl))
	c["gold"] = DB.model_gold(String(b.type), (tier(b) if DB.MODELS.has(b.type) else int(b.lvl)) + 1); return c
func batches(b: Dictionary, cost: Dictionary) -> int:
	## How many of this station's batches there is stuff for right now: at least one, so the ticket always shows what a batch takes.
	var n := 0
	while n < batch(b) and Loads.can(b, times(cost, n + 1)): n += 1
	return maxi(1, n)
static func times(cost: Dictionary, n: int) -> Dictionary:
	var out := {}
	for k in cost: out[k] = int(cost[k]) * n
	return out
func batch(b: Dictionary) -> int:
	## How many runs' worth one piece of hand work turns out at this station: its model's own measure.
	var a: Array = DB.MODEL_BATCH.get(String(b.get("type", "")), [1]); return int(a[clampi(tier(b), 1, a.size()) - 1])
func model_why(b: Dictionary) -> String:
	## Why the next model cannot be fitted yet, or "".
	var need := Plans.lock(Plans.model_plan(String(b.type), int(b.lvl) + 1))
	if need != "": return need                                       # 1.7.0: a better machine is made from plans, and a boss has them (it used to wait on the size of the shop)
	if int(Plans.kits().get(Plans.kit_key(String(b.type), int(b.lvl) + 1), 0)) > 0: return ""      # made already, and waiting to be put in
	var c := model_cost(b)
	if can_pay(c): return ""
	if funds() < Coin.q(int(c.gold)): return "You can't afford it yet."
	c.erase("gold"); var far := rare_hint(c)
	return far if far != "" else "Needs %s (Smelter, Tannery or Loom)." % cost_words(c)
func fit_model(b: Dictionary) -> bool:
	## Made and put in the old one's place in one go, from the station's own window. (The build menu does the two separately: Plans.make, Plans.fit.)
	if next_model(b) == "" or model_why(b) != "": return false
	var n := int(b.lvl) + 1
	if int(Plans.kits().get(Plans.kit_key(String(b.type), n), 0)) <= 0 and not Plans.make(String(b.type), n): return false
	return Plans.fit(b, n)
func paper_use(b: Dictionary) -> Dictionary: return {"fiber": maxi(1, int(ceil(3.0 * float(DB.TIER_USE[tier(b)]))) - int(perk("pulp_saver")))}
func ink_yield(pig: String, b: Dictionary) -> int:
	## How much ink one unit of a pigment gives at this mill: the richer the pigment the more, the finer the mill the less.
	return maxi(1, int(round(float(DB.PIGMENT[pig][1]) / float(DB.TIER_USE[tier(b)])))) + int(perk("rich_grind")) + int(perk("rich_stone"))
func pigments_for(ink: String) -> Array:
	## The pigments in stock that grind to this ink, poorest first, so the rich ones are kept for when they are needed.
	var out := []
	for p in DB.PIGMENT:
		if String(DB.PIGMENT[p][0]) == ink and count(p) > 0: out.append(p)
	out.sort_custom(func(a, c): return int(DB.PIGMENT[a][1]) + (100 if _wanted_elsewhere(a) else 0) < int(DB.PIGMENT[c][1]) + (100 if _wanted_elsewhere(c) else 0)); return out      # 1.7.0: what is only good for ink goes first; coal last
var _elsewhere := {}
func _wanted_elsewhere(pig: String) -> bool:
	if not _elsewhere.has(pig): _elsewhere[pig] = goes_into(pig).any(func(o): return not String(o).begins_with("ink_"))
	return _elsewhere[pig]
func mill_pick(b: Dictionary) -> String:
	## Which pigment the mill takes next: of what is loaded in it, the one for the ink you are shortest of. Working by hand, the stock's once that is gone.
	var best := Loads.pig(b); var low := 999999
	if best != "" or by_staff: return best
	for k in DB.INKS:
		var ps := pigments_for(String(k))
		if not ps.is_empty() and count(k) < low: low = count(k); best = String(ps[0])
	return best
func grind(b: Dictionary, pig: String, _unused := 0.0, mult := 1, more := 0) -> int:
	## Grinds one unit of a pigment into its ink: its usual yield, mult times over, and more besides. Returns how much ink came of it.
	if pig == "" or not Loads.can(b, {pig: 1}): return 0
	var ink := String(DB.PIGMENT[pig][0])
	if count(ink) >= item_cap(): return 0
	Loads.pay(b, {pig: 1}); return add_made(ink, ink_yield(pig, b) * mult + more)
func logo_ink() -> Dictionary:
	## What printing your mark on the back of a card takes: by how big you drew it and in what colours.
	return Logo.ink(Logo.of(state))
func set_logo(l: Dictionary) -> void:
	state["logo"] = {"px": (l.px as Array).duplicate(), "back": int(l.get("back", 0))}; changed.emit()
# ---- 0.58.0: spell and utility cards are made on the line like any other card: a sheet is imbued with essence, the proof is printed, the print is cut
func is_spell(card: Dictionary) -> bool: return card.has("spell")
func spell_rarity(id: String) -> int: return Ring.rarity_of(id)
func card_art(card: Dictionary) -> Array:
	## What is printed on a card, for the press to show: [picture, its size, the part of it, {biome}].
	if is_spell(card):
		var ic: Texture2D = DB.icon(String(Ring.SPELL_ICON[card.spell])); return [ic, ic.get_width(), Rect2(Vector2.ZERO, ic.get_size()), {"biome": ""}]
	var cp := Clay.pic(String(card.sp), int(card.v)); return [cp, int(maxf(cp.get_width(), cp.get_height())), Rect2(Vector2.ZERO, cp.get_size()), DB.species[card.sp]]

func ink_cost(card: Dictionary, b: Dictionary) -> Dictionary:
	## The ink one card takes to print at this press: its creature's own colours, more for a rarer form, more again on a finer press, and the mark on its back.
	var base: Array = ([0, 1, 0, 1] if String(Ring.SPELLS[card.spell].kind) == "spell" else [1, 0, 0, 1]) if is_spell(card) else DB.species[card.sp].get("cmyk", [1, 1, 1, 1]); var out := {}; var f := (1.0 + 0.25 * int(card.v)) * float(DB.TIER_USE[tier(b)]) * (1.0 - perk("thin_coat") - perk("lean_ink"))
	for i in 4:
		if float(base[i]) <= 0.0: continue
		out[DB.INKS[i]] = maxi(1, roundi(float(base[i]) * f * DB.INK_PER_CARD))      # the mark on the back is free: only the creature's own colours are paid for, and each colour used takes at least one
	return out
func proofs() -> Array:
	## The proofs waiting to be printed, in the order they will be: the ones you marked to go first, then the rest as they came.
	var first := []; var rest := []
	for e in line():
		if int(e.st) != 0: continue
		if e.get("first", false): first.append(e)
		else: rest.append(e)
	first.sort_custom(func(a, c): return float(a.first) > float(c.first))      # the one you clicked last goes on the sheet first
	return first + rest
func proof_first(e: Dictionary) -> void:
	## Mark a proof to be printed before the others, or take the mark off.
	if e.get("first", false): e.erase("first")
	else: state["first_n"] = int(state.get("first_n", 0)) + 1; e["first"] = int(state.first_n)      # a rising number, not just a mark: several can be moved up, and they keep the order you chose
	changed.emit()
func next_proof(b: Dictionary) -> Dictionary:
	## The first proof in the queue this press has the ink for, or {}.
	for e in proofs():
		if can_pay(ink_cost(e.c, b)): return e
	return {}
func run_inks(b: Dictionary) -> Array:
	## The inks the next run at this press will use, in the order cyan, magenta, yellow, black.
	var want := {}; var n := 0
	for e in proofs():
		if n >= DB.RUN: break
		var c := ink_cost(e.c, b)
		if not can_pay(c): continue
		for k in c: want[k] = true
		n += 1
	return DB.INKS.filter(func(k): return want.has(k))
func short_words(b: Dictionary) -> String:
	## In plain words, why the press cannot print: what the first waiting proof still needs, and what it is ground from.
	for e in proofs():
		var c := ink_cost(e.c, b); var parts := PackedStringArray()
		for k in c:
			if count(k) < int(c[k]): parts.append("%d %s (you have %d; grind %s)" % [int(c[k]), String(DB.ITEMS[k][0]).to_lower(), count(k), String(DB.ITEMS[DB.PIGMENT_TIER[0][DB.INKS.find(k)]][0]).to_lower()])
		return "The next card, %s, needs %s." % [inst_name(e.c), ", ".join(parts)] if not parts.is_empty() else ""
	return "Nothing in the queue. Choose cards to print."
func and_list(words: Array) -> String:
	## "a", "a and b", "a, b and c".
	if words.size() <= 1: return String(words[0]) if words.size() == 1 else ""
	return ", ".join(words.slice(0, words.size() - 1)) + " and " + String(words[-1])
func short_ink(b: Dictionary) -> Array:
	## The inks the first waiting proof is short of, as their names.
	for e in proofs():
		var out := []; var c := ink_cost(e.c, b)
		for k in c:
			if count(k) < int(c[k]): out.append(String(DB.INK_WORD[k]))
		return out
	return []
func print_next(b: Dictionary, q_bonus := 0.0) -> Dictionary:
	## Prints the next proof this press has ink for. Returns its line entry, or {}.
	var e := next_proof(b)
	if e.is_empty(): return {}
	var c := ink_cost(e.c, b)
	if not thrift(b):
		for k in c: take_lot(k, int(c[k]))
	e.qs[1] = PLAIN_Q; e.qs[2] = minf(5.0, float(tier(b)) + q_bonus); e.st = 1; e.erase("first"); flag("print")
	state.stats["printed"] = int(state.stats.get("printed", 0)) + 1; changed.emit(); return e
func cut_next(b: Dictionary, q_bonus := 0.0, staff := false) -> Dictionary:
	## Cuts the next printed sheet down into a card, and it is yours. Returns the card, or {}.
	if staff or q_bonus <= 0.0: q_bonus += perk("clean_edge")         # staff at the table
	for e in line():
		if int(e.st) != 1: continue
		e.qs[3] = minf(5.0, float(tier(b)) + q_bonus); line().erase(e); return _finish(e)
	return {}
const PLAIN_Q := 3.0              # 1.5.0: paper and ink are sound: how well they were made decides how much came of the work, not how good it is
func card_quality(qs: Array) -> int:
	## A card is as good as its printing and its cutting, taken together. (Paper and ink count for nothing since 1.5.0.)
	if qs.size() < 4: return 3
	return clampi(int(floor((float(qs[2]) + float(qs[3])) / 2.0 + 0.5)), 1, 5)
# ---- 0.61.1: the Finished Cards bin. A card fresh off the Card Cutter waits in the bin in the back room: nothing puts it in a case, a pack
# or the bargain bin until you send it to storage, and from the bin it can go straight into your deck instead.
# ---- 0.61.2: playing together. The cards are everyone's (they are part of the shop), but a deck is each player's own, so a card's place in
# somebody's deck is written on the card itself ("decked": whose). Without that, the host's staff could put on sale a card that a joiner had
# just taken from the bin for their deck, since the host's game knows nothing of the joiner's deck.
func who() -> String: return "s%d" % (int(Net.seat) if (Net.on and not Net.is_host) else 0)
func deck_sync() -> void:
	## Makes the marks on the cards agree with this player's own deck: marks what is in it, clears this player's mark from what is not.
	if state.is_empty() or not state.has("player"): return
	var mine := who(); var deck: Array = state.player.get("deck", []); var sd: Array = state.player.get("spell_deck", []); var have := {}      # have: spell -> copies marked (1.6.0: up to two)
	for c in state.cards:
		var d := String(c.get("decked", ""))
		if c.has("spell"):
			if d == mine:
				if int(have.get(String(c.spell), 0)) < sd.count(String(c.spell)) and not _busy(c): have[String(c.spell)] = int(have.get(String(c.spell), 0)) + 1
				else: c.erase("decked")
		elif deck.has(int(c.uid)) or deck.has(float(c.uid)):
			if d != mine: c["decked"] = mine
		elif d == mine: c.erase("decked")
	for id in sd:
		if int(have.get(String(id), 0)) >= sd.count(String(id)): continue
		for c in state.cards:
			if c.has("spell") and String(c.spell) == String(id) and not _busy(c) and String(c.get("decked", "")) == "": c["decked"] = mine; have[String(id)] = int(have.get(String(id), 0)) + 1; break
func fresh_cards() -> Array: return state.cards.filter(func(c): return c.get("fresh", false))
func tray_store(c: Dictionary) -> void: c.erase("fresh"); case_refill(); tip("case", "Next, put the card in a Display Case so customers can buy it."); flag("store"); changed.emit()
func tray_store_all() -> int:
	var n := 0
	for c in fresh_cards(): c.erase("fresh"); n += 1
	if n > 0: case_refill(); tip("case", "Next, put the card in a Display Case so customers can buy it."); flag("store"); changed.emit()
	return n
func tray_deck_why(c: Dictionary) -> String:
	## Why this card cannot go from the bin into your deck, or "" if it can.
	if deck_total() >= deck_size(): return "Your deck is full: %d cards." % deck_size()
	if c.has("spell"): return "You already have two of these in your deck." if spell_in_deck(String(c.spell)) >= Ring.COPIES else ""
	if deck_copies(String(c.sp)) >= Ring.COPIES: return "You already have two of these in your deck."
	return "" if state.player.deck.find(0) >= 0 else "There is no empty spot in your deck."
func tray_deck(c: Dictionary) -> bool:
	if tray_deck_why(c) != "": return false
	c.erase("fresh")
	if c.has("spell"):
		if deck_spell(String(c.spell), true) != "": c["fresh"] = true; return false
	else: state.player.deck[state.player.deck.find(0)] = int(c.uid); recalc(); flag("deck")
	deck_sync(); changed.emit(); return true
func _finish(e: Dictionary, tray := true) -> Dictionary:
	var card: Dictionary = e.c; card["q"] = card_quality(e.qs); card["qs"] = e.qs
	if tray: card["fresh"] = true
	state.cards.append(card); state.stats["made"] = int(state.stats.get("made", 0)) + 1; note("made"); flag("card")
	if tray: tip("bin", "Your card is in the Finished Cards bin. Send it to storage, or add it to your deck.")
	else: tip("case", "Put cards in a Display Case to sell them.")
	changed.emit(); return card
func line_flush() -> int:
	## Prints and cuts everything on the line at once, at the standard of the machines you have. For tests, and for a save from before there was a line.
	var n := 0
	for e in line().duplicate():
		var qs: Array = e.qs
		if int(e.st) == 0: qs[1] = PLAIN_Q; qs[2] = float(maxi(1, best_tier("card_press")))
		qs[3] = float(maxi(1, best_tier("card_cutter"))); line().erase(e); _finish(e, false); n += 1
	return n
func quality_word(card: Dictionary) -> String: return String(DB.QUALITY[int(card.q)]) if card.has("q") else ""

func press_card(src: Dictionary, _unused := false, quality := 1.0) -> Dictionary:
	## Consumes one sheet of paper and presses what the essence held onto it.
	if count("paper") < 1: return {}
	state.items["paper"] = count("paper") - 1
	var grade := "echo"
	var bonus := quality * (1.1 if has_study("press") else 1.0) * (1.15 if has_relic("volcanic") else 1.0)
	var card := {"uid": uid(), "sp": src.sp, "v": int(src.v), "mods": [], "lvl": int(src.lvl), "grade": grade, "gen": int(src.get("gen", 0)), "stall": false, "show": false,
		"bond": int(src.get("bond", 0)), "bonus": snappedf(bonus, 0.01), "mint": quality > 1.0}
	state.cards.append(card); state.stats.pressed += 1; mark_seen(card.sp, card.v); mark_owned(card.sp); flag("card")
	tip("case", "Put cards in a Display Case to sell them.")
	if card.v == 4: flag("mythic")
	changed.emit(); return card

func make_card(inst: Dictionary, grade := "living") -> Dictionary:
	## A finished card that did not come off your own press: found in a chest, or won.
	var card := {"uid": uid(), "sp": inst.sp, "v": int(inst.v), "mods": [], "lvl": int(inst.lvl), "grade": grade, "gen": 0, "stall": false, "show": false, "bond": 0, "bonus": 1.0, "mint": false}
	if inst.has("promo"): card["promo"] = String(inst.promo); card["mint"] = true      # 1.1.0: a promo found in the world comes out of its tin mint
	if inst.has("finish"): card["finish"] = String(inst.finish)
	if inst.has("trophy"): card["trophy"] = int(inst.trophy); card["mint"] = true      # 1.6.0: the Regional Championship's card
	if inst.has("no") and inst.has("art"): card["art"] = int(inst.art)      # 2.0.1: a damaged card keeps the picture it was found to have
	state.cards.append(card); mark_seen(card.sp, card.v); mark_owned(card.sp)
	if String(DB.species[card.sp].biome) == "boss": mark_printed(String(card.sp), int(card.v))      # 1.0.2: no essence makes a boss's card: having it is discovering it
	changed.emit(); return card

func remove_card(card: Dictionary) -> void:
	state.cards.erase(card)
	for i in state.player.deck.size():
		if int(state.player.deck[i]) == int(card.uid): state.player.deck[i] = 0
	recalc(); changed.emit()

# ------------------------------------------------------------------ player numbers
var knacks := {}                # 1.9.0: the powers of the gear that is on (Knacks.awake), by name
func recalc() -> void:
	knacks = Knacks.awake()
	bonus = {"hp": 0.0, "def": 0.0, "atk": 0.0, "mana": 0.0, "regen": 0.0, "mend": 0.0, "speed": 0.0, "crit": 0.0, "steal": 0.0, "luck": 0.0, "essence": 0.0, "spell": 0.0}
	if state.is_empty(): return
	deck_sync()
	while state.player.deck.size() < deck_size(): state.player.deck.append(0)      # an older deck has more places now (eight until 0.56.0, twenty until 2.1.0)
	spells()
	abil = Abil.worn(state.player); abil_lv = {}                       # 2.2.0: what you can do is what you have on
	if state.player.has("yard"): abil = (state.player.yard as Array).duplicate(); for a in abil: if String(a) != "": abil_lv[String(a)] = int(state.player.get("yard_lv", 1))      # (in the practice yard: whatever is picked there)
	for slot in DB.GEAR_SLOTS:                                     # what is worn
		var gid := worn(slot)
		if gid != "" and equip_why(gid) == "":                          # (a piece you have not got the stat for any more sleeps)
			if Abil.of(gid) != "" and not state.player.has("yard"): abil_lv[Abil.of(gid)] = Abil.level(gid)
			var gs: Dictionary = DB.gear(gid).stats
			for k in gs: bonus[k] += float(gs[k])
	if player_fed():                                                 # 0.76.0: a meal today. 0.82.0: anything in the food bar, and the dish's own bonus
		for k in DB.FED: bonus[k] += float(DB.FED[k])
		var dish_b: Dictionary = DB.MEALS.get(String(state.player.get("dish", "")), {}).get("buff", {})
		for k in dish_b: bonus[k] = float(bonus.get(k, 0.0)) + float(dish_b[k])
	var wnow := weapon_now(); wmod = Mods.fights(Mods.read(zw_hand()), float(wnow.get("eq", 1.0))) if zw_hand() != "" else {}
	var wt: Dictionary = wnow.stats                           # what the weapon in hand brings, beyond its edge (1.1.0: a zone weapon has its own)
	for k in wt: bonus[k] += float(wt[k])
	for s in DB.STATS:                                                 # the points put into the four stats
		for k in DB.STAT_GIVE[s]: bonus[k] += float(DB.STAT_GIVE[s][k]) * stat_total(s)
	var m := set_tier()
	if m > 0: bonus.hp += SET_HP * m; bonus.atk += SET_ATK * m       # a matched set is worth more than its pieces
	bonus.hp += float(state.boons.hp) + (25.0 if has_study("hide") else 0.0) + (40.0 if has_relic("tundra") else 0.0)
	bonus.mana += float(state.boons.mana); bonus.crit += float(state.boons.crit) + (6.0 if has_relic("barrens") else 0.0)
	bonus.atk += float(state.boons.atk) + (10.0 if has_study("edge") else 0.0) + (12.0 if has_relic("desert") else 0.0)
	bonus.speed += (8.0 if has_study("feet") else 0.0) + (10.0 if has_relic("coast") else 0.0)
	bonus.def = min(bonus.def, 45.0); bonus.luck = minf(bonus.luck, 30.0)

func deck_size() -> int: return Ring.DECK      # creatures and spells together
# ---- 0.60.0: a spell or utility card is a card like any other. It is kept with your creature cards (state.cards, marked with "spell"), goes
# in a Display Case or a Singles Binder to be sold, and is bought by customers there. Nobody starts with any: they are made, bought or won.
func spell_item(id: String) -> Dictionary:
	return {"uid": uid(), "spell": id, "sp": String(DB.species.keys()[0]), "v": Ring.rarity_of(id), "mods": [], "lvl": 1, "grade": "essence", "gen": 0, "stall": false, "show": false, "bond": 0, "bonus": 1.0, "mint": false, "art": 0, "q": 3}
func _spells_moved() -> void:
	## A save from 0.56 to 0.59 kept spell cards as a count of each: they become cards.
	var old = state.player.get("spells", {})
	if old is Dictionary and not (old as Dictionary).is_empty():
		state.player["spells"] = {}
		for id in old:
			if Ring.fix_id(String(id)) != "":                              # 0.91.0: a retired card comes back as the one that replaced it
				for i in int(old[id]): state.cards.append(spell_item(Ring.fix_id(String(id))))
func retired_spells() -> void:
	## 0.91.0: a spell or utility card that is no longer made becomes the one that took its place (Stash became Spirit Tap), wherever it lies:
	## among your cards, on the line, and in your deck for the Ring.
	var cards: Array = state.get("cards", []).duplicate()
	for e in state.get("line", []):
		if e is Dictionary and e.has("c"): cards.append(e.c)
	for c in cards:
		if c is Dictionary and c.has("spell") and not Ring.SPELLS.has(String(c.spell)) and Ring.fix_id(String(c.spell)) != "": c["spell"] = Ring.fix_id(String(c.spell))
	var sd: Array = state.get("player", {}).get("spell_deck", [])
	for i in sd.size():
		if not Ring.SPELLS.has(String(sd[i])) and Ring.fix_id(String(sd[i])) != "": sd[i] = Ring.fix_id(String(sd[i]))
func spell_cards(id := "") -> Array:
	_spells_moved(); return state.cards.filter(func(c): return c.has("spell") and (id == "" or String(c.spell) == id))
func spells() -> Dictionary:
	## The spell and utility cards this player owns: {id: how many}, counted from the cards themselves.
	var out := {}
	for c in spell_cards(): out[String(c.spell)] = int(out.get(String(c.spell), 0)) + 1
	return out
func _busy(c: Dictionary) -> bool: return c.get("fresh", false) or c.get("stall", false) or c.get("show", false) or c.get("held", false) or c.get("lot", false) or c.get("win", false) or c.get("cellar", false) or c.get("bin", false)
func spell_free(id: String) -> int: return spell_cards(id).filter(func(c): return not _busy(c) and String(c.get("decked", "")) in ["", who()]).size()      # copies in hand: not in a case, the window or anywhere else
func spell_deck() -> Array:
	_spells_moved()
	if not state.player.has("spell_deck"): state.player["spell_deck"] = []
	var d: Array = state.player.spell_deck
	for id in d.duplicate():
		if spell_free(String(id)) < 1: d.erase(id)                     # the copy that was in the deck has been sold or put on show
	return d
func spell_count(id: String) -> int: return spell_cards(id).size()
func spell_in_deck(id: String) -> int: return spell_deck().count(id)
func deck_copies(sp: String) -> int:
	## 1.6.0: how many of this creature are in your deck, of any rarity: two at most (Ring.COPIES).
	return deck_cards().filter(func(o): return String(o.sp) == sp).size()
func deck_total() -> int: return deck_count() + spell_deck().size()
func grant_spell(id: String, n := 1) -> void:
	for i in n: state.cards.append(spell_item(id))
	changed.emit()
const SPELL_RARITY_WORTH := [1.3, 1.8, 2.4, 3.5, 6.0]
func spell_value(id: String) -> int: return Coin.q(float(30 + 20 * int(Ring.SPELLS[id].cost)) * float(SPELL_RARITY_WORTH[Ring.rarity_of(id)]))      # 0.59.0: by rarity and cost: 3 gold for a free Common, about 100 for a Mythic
func tavern_spells() -> Array:
	## What the Gilded Hand has for sale today: ten cards, different each day, mostly common ones. The rest you make at the press or win.
	var r := RandomNumberGenerator.new(); r.seed = int(state.get("seed", 1)) * 31 + int(state.day) * 7919 + 5; var pool: Array = Ring.SPELL_ORDER.duplicate(); var out := []
	while out.size() < 10 and not pool.is_empty():
		var total := 0.0
		for id in pool: total += float([6.0, 4.0, 2.0, 0.6, 0.15][Ring.rarity_of(id)])
		var x := r.randf() * total
		for id in pool:
			x -= float([6.0, 4.0, 2.0, 0.6, 0.15][Ring.rarity_of(id)])
			if x <= 0.0: out.append(id); pool.erase(id); break
	var ord: Array = Ring.shown_order(); out.sort_custom(func(a, b): return ord.find(a) < ord.find(b)); return out      # what a customer pays for one, in tenths: 4 gold for a free card, 25 for the dearest. In line with what creature cards fetch
func spell_price(id: String) -> int: return Coin.q(spell_value(id) * 1.5)                      # what the Gilded Hand asks: half as much again
func spell_spares(id: String) -> int: return maxi(0, spell_free(id) - spell_in_deck(id))                      # you keep one of each for your own deck: the rest can go on the Goods Rack
func spare_spell_ids() -> Array:
	var out := []
	if out.is_empty(): return out                                       # 0.60.0: spell cards are not rack goods any more: they sell from cases and binders
	return out
func buy_spell(id: String) -> bool:
	if not Ring.SPELLS.has(id) or not tavern_spells().has(id) or not pay({"gold": spell_price(id)}): return false
	grant_spell(id); return true
func deck_spell(id: String, add: bool) -> String:
	## Puts one copy of a spell or utility card into the deck, or takes one out. "" if done, else why not.
	var d := spell_deck()
	if not add:
		if d.has(id): d.erase(id); deck_sync(); changed.emit()
		return ""
	if deck_total() >= deck_size(): return "Your deck is full: %d cards." % deck_size()
	if spell_in_deck(id) >= Ring.COPIES: return "You can only have %d of the same card in a deck." % Ring.COPIES
	if spell_in_deck(id) >= spell_free(id): return "You do not have a copy of that card." if spell_count(id) > 0 else "You have no more of that card."
	d.append(id); d.sort_custom(func(a, b): return Ring.SPELL_ORDER.find(a) < Ring.SPELL_ORDER.find(b)); deck_sync(); changed.emit(); return ""
func ring_deck() -> Array:
	## The deck as it is played: the creature cards, then the spell and utility cards.
	var out := deck_cards()
	for id in spell_deck(): out.append(Ring.spell_card(String(id)))
	return out
func play_deck() -> Array:
	## 1.8.0: the deck as it is played for fun or for a stake: your own cards, and in every empty place a plain card lent by the house. None are lent
	## in a tournament (ring_deck). They are not yours: they cannot be sold, and add nothing to your hero.
	var own := ring_deck()
	if own.size() < 4: own = Ring.auto_deck(state.cards.filter(func(c): return not c.has("spell")), Ring.DECK, spells())      # next to nothing in your deck: the best of what you own is played for you
	return own + house_cards(Ring.DECK - own.size(), own)
func house_cards(n: int, own := []) -> Array:
	## n plain cards for a deck that lacks them: small creatures first, from the first two zones, and a few of the simplest spells. Never a third copy of anything.
	var out := []; var have := {}
	if n <= 0: return out
	for c in own: var k0 := ("s:" + String(c.spell)) if c.has("spell") else String(c.sp); have[k0] = int(have.get(k0, 0)) + 1
	var creatures: int = own.filter(func(c): return not c.has("spell")).size(); var want: int = clampi(16 - creatures, 0, n)
	var pool: Array = (DB.by_biome[String(state.start_biome)] as Array) + (DB.by_biome["forest" if String(state.start_biome) != "forest" else "meadow"] as Array)
	pool.sort_custom(func(a, b): return [int(Ring.stats({"sp": a, "v": 0, "mods": [], "lvl": 1}).cost), String(a)] < [int(Ring.stats({"sp": b, "v": 0, "mods": [], "lvl": 1}).cost), String(b)])
	var picks := []; var at := 0
	for turn in 2:                                                     # the cheap and the dear by turns, so the hand can always be played
		for i in pool.size():
			at = i / 2 if i % 2 == 0 else pool.size() / 2 + i / 2
			picks.append(["c", String(pool[mini(at, pool.size() - 1)])])
	var spells_h: Array = Ring.SPELL_ORDER.filter(func(id): return Ring.rarity_of(String(id)) == 0)
	for turn in 2:
		for id in spells_h.slice(0, 6): picks.append(["s", String(id)])
	for q in picks:
		if out.size() >= n: break
		var spell: bool = q[0] == "s"; var k := ("s:" + String(q[1])) if spell else String(q[1])
		if int(have.get(k, 0)) >= Ring.COPIES or (not spell and want <= 0): continue
		have[k] = int(have.get(k, 0)) + 1; want -= 0 if spell else 1
		var c: Dictionary = Ring.spell_card(String(q[1])) if spell else {"sp": String(q[1]), "v": 0, "mods": [], "lvl": 1, "grade": "essence", "gen": 0, "bond": 0, "bonus": 1.0}
		c["uid"] = -9000 - out.size(); c["house"] = true; out.append(c)
	for q in picks:                                                    # still short (you own much of what the house has): more of its creatures
		if out.size() >= n: break
		if q[0] == "c" and int(have.get(String(q[1]), 0)) < Ring.COPIES: have[String(q[1])] = int(have.get(String(q[1]), 0)) + 1; out.append({"sp": String(q[1]), "v": 0, "mods": [], "lvl": 1, "grade": "essence", "gen": 0, "bond": 0, "bonus": 1.0, "uid": -9000 - out.size(), "house": true})
	return out
func house_lends() -> int: return maxi(0, Ring.DECK - ring_deck().size())
func first_game() -> bool: return int(state.stats.get("tav_games", 0)) == 0 and int(state.stats.get("duels", 0)) == 0      # 1.8.0: the first game at the tables is free, and taught
func random_spell(top := 6) -> String:
	var pool: Array = Ring.SPELL_ORDER.filter(func(id): return int(Ring.SPELLS[id].cost) <= top and Ring.rarity_of(id) <= maxi(1, top - 2)); return String(pool[randi() % pool.size()])      # what a win gives: rarer cards only from the stronger players
func ring_health() -> int: return Ring.HEALTH + (2 if has_study("slot") else 0) + (2 if has_relic("crystal") else 0)
func has_study(id: String) -> bool: return not state.is_empty() and state.studies.has(id)
func zone_index(biome: String) -> int: return (DB.ZONE_ORDER as Array).find(biome)
func region_of(biome: String) -> int: return clampi(zone_index(biome) / 3, 0, 3)      # 0.67.0: which of the four regions a zone is in (0 to 3)
func is_gate(biome: String) -> bool: return zone_index(biome) % 3 == 2              # the last zone of its region: its boss bars the way to the next
var ask_first := OS.get_cmdline_user_args().is_empty()              # 2.2.0: a new hero is asked for a first weapon (the tests turn this off, and choose when they mean to)
var test_dungeon := ""          # the tests keep a dungeon in the first zone as well, so everything that was written against it still runs there
func has_dungeon(biome: String) -> bool: return is_gate(biome) or biome == test_dungeon      # 0.68.0: only a region's last zone has a dungeon with its boss at the bottom
func gate_zones() -> Array:
	var out := []
	for b in DB.ZONE_ORDER:
		if is_gate(b): out.append(b)
	return out
func gates_down() -> int:
	var n := 0
	for b in gate_zones():
		if (state.get("routes", []) as Array).has(b): n += 1
	return n
func gate_relics() -> int:
	var n := 0
	for b in gate_zones():
		if state.relics.has(b): n += 1
	return n
func build_lock(id: String) -> String:
	## Why a thing cannot be built yet, in a few words, or "". 1.16.0: a station waits on the shop's rank or on nothing; a decoration may wait on the
	## shop's size, its rank, or a region's map.
	var d: Dictionary = DB.BUILDINGS[id]; var r := maxi(Ranks.of(id), int(d.get("rank", 0)))
	if Ranks.of(id) > 0 and (Plans.known(id) or has_building(id)): return ""
	if int(d.hall) > int(state.hall_level): return "Shop level %d" % int(d.hall)
	if Ranks.top() < r: return "Rank %d" % r
	if int(d.get("region", 0)) > 0 and not region_open(int(d.region)): return String(DB.REGION[int(d.region)]).trim_prefix("The ")
	return ""
func build_lock_long(id: String) -> String:
	var why := build_lock(id); var d: Dictionary = DB.BUILDINGS[id]
	if why.begins_with("Rank"): var r := maxi(Ranks.of(id), int(d.get("rank", 0))); return "Unlocks at shop rank %d, %s. You are rank %d." % [r, Ranks.title(r).to_lower(), rep_rank()]
	if why.begins_with("Shop level"): return "Needs shop level %d (yours: %d)." % [int(d.hall), int(state.hall_level)]
	return "Needs %s opened." % String(DB.REGION[int(d.get("region", 0))]).replace("The ", "the ")
func _no_gatherers() -> void:
	## 0.81.0: staff no longer go gathering (a Gathering Company does it): anyone a save had out gathering comes back and takes a free post.
	var back := 0
	for h in state.get("crew", []):
		if String(h.get("post", "")).begins_with("gather"): h["post"] = ""; back += 1
	if back > 0: assign_workers(); tip("gather_biz", "Staff no longer gather. Set up a Gathering Company under Operations.")
func _old_unlocks() -> void:
	## A save from before 0.71.0 keeps everything its shop level had opened, and gets the plans of every boss it has beaten.
	if not state.has("unlocks"):
		var un := []
		for bk in Ranks.WAS_TAUGHT:
			for id in Ranks.WAS_TAUGHT[bk]:
				if not DB.BUILDINGS.has(id): continue
				if (int(Ranks.WAS_SIZE.get(id, 1)) <= int(state.hall_level) and int(state.get("day", 1)) > 1) or (state.get("routes", []) as Array).has(String(bk).get_slice("_", 0)): un.append(id)
		state["unlocks"] = un
	Plans.carry_over(); Ranks.older(); Plans.take_back()
	for b in state.get("routes", []): Plans.learn(String(b) + "_3")      # 0.79.0: and any save gets what a beaten lord has come to give since
# ---- 1.14.0: the way from one zone to the next is a tool bought in town (Travel). Three of them build a way over the ground nobody can walk on, between
# one region and the next; what is built stays, for everyone.
func station_found(b: String, si := -1) -> bool:
	## Whether you have found one of a zone's blimp stations on foot (si -1: any of them). The first station's old flag counts for it.
	if not DB.BIOMES.has(b): return true
	var tw := town(b); var l: Array = tw.get("stations", [])
	if si < 0: return bool(tw.get("station", false)) or l.has(true)
	if si == 0 and bool(tw.get("station", false)): return true
	return si < l.size() and bool(l[si])
func find_station(b: String, si: int) -> bool:
	## Marks one of a zone's stations found. Returns true if it was new.
	if station_found(b, si): return false
	var tw := town(b); var l: Array = (tw.get("stations", []) as Array).duplicate()
	while l.size() < 3: l.append(false)
	l[si] = true; tw["stations"] = l
	if si == 0: tw["station"] = true
	changed.emit(); return true
func stations_found(b: String) -> Array:
	var out := []
	for si in 3:
		if station_found(b, si): out.append(si)
	return out
func crossings() -> Array: return state.get("crossings", [])
func build_crossing(k: int, x: int) -> bool:
	## Builds a way over barrier k at column x with the tool for it, which is not used up. Returns false if you have none.
	if not Travel.BUILDS.has(k) or not Travel.mine(String(Travel.BUILDS[k])): return false
	var l: Array = crossings().duplicate(); l.append({"k": k, "x": x}); state["crossings"] = l
	state.stats["crossings"] = int(state.stats.get("crossings", 0)) + 1; changed.emit(); return true
func charts() -> Array: return state.get("charts", [])                                 # 0.69.0: the regions whose map a blimp pilot has been given (1 to 3)
func maps_held() -> Array: return state.get("maps", [])                               # maps dropped by region bosses and not yet handed to a pilot
func region_open(r: int) -> bool:
	## The first region is home ground; each other is open once you have set foot in it (1.5.0: on foot, over the barrier, not by a pilot's map).
	if r <= 0 or charts().has(r): return true
	for i in range(r * 3, mini(r * 3 + 3, DB.ZONE_ORDER.size())):
		if town(String(DB.ZONE_ORDER[i])).get("found", false): return true
	return false
func give_maps() -> Array:
	## Hand every map you carry to the pilot. Returns the regions it opened.
	var got := []; var ch: Array = charts().duplicate()
	for r in maps_held():
		if not ch.has(int(r)): ch.append(int(r)); got.append(int(r))
	state["charts"] = ch; state["maps"] = []
	for r in got:
		var first := String(DB.ZONE_ORDER[int(r) * 3]); town(first)["station"] = true      # the pilot knows the way to the region's first station now
	if not got.is_empty(): changed.emit()
	return got
func _old_charts() -> void:
	## A save from before 0.69.0: every region boss already beaten has had its map handed in.
	for b in gate_zones():
		if (state.get("routes", []) as Array).has(b):
			var r := region_of(b) + 1
			if r <= 3 and not charts().has(r): var ch: Array = charts().duplicate(); ch.append(r); state["charts"] = ch; town(String(DB.ZONE_ORDER[r * 3]))["station"] = true
func has_relic(biome: String) -> bool: return not state.is_empty() and state.relics.has(biome)
func luck_bonus() -> float: return (1.25 if has_study("eyes") else 1.0) * (1.2 if has_relic("forest") else 1.0)

func deck_count() -> int:
	var n := 0
	for i in deck_size():
		if int(state.player.deck[i]) != 0: n += 1
	return n

const BASE_HP := 150.0           # 1.28.1: was 100. The first eight creatures of a deck used to lend their owner health, attack and more; they give nothing now. What a usual deck gave belongs to the hero, so fights are as hard as they were (tests/balance88.gd)
func max_hp() -> float: return BASE_HP + 8.0 * (state.player.level - 1) + bonus.hp + skill_v("vigor")
func max_mana() -> float: return 50.0 + bonus.mana + skill_v("focus")
const MANA_REGEN := 1.5           # 1.1.0: mana a second standing still (it was 4: a full bar every twelve seconds, whatever you did)
const MANA_HIT := 1.0             # and what a blow that lands gives back (it was 1.5); a dagger's, half
func mana_regen() -> float: return (MANA_REGEN + bonus.regen) * (1.0 + skill_v("flow") / 100.0)

# ---- 2.2.0: an ability comes with what you wear (Abil): how strong it is goes by the level of the piece. A passive takes the point each level brings, has three ranks and is always on.
var abil: Array = ["", "", "", "", ""]      # the abilities on you, in the order of their keys (recalc)
var abil_lv := {}                  # and the level of the piece each is on
func skill_rank(id: String) -> int:
	## A passive's rank; of an ability, 0 if you have it not, and 1 to 3 for how it looks (Abil.look_at).
	if state.is_empty() or not DB.SKILLS.has(id): return 0
	if not bool(DB.SKILLS[id].active): return int(state.player.get("skills", {}).get(id, 0))
	return Abil.look_at(int(abil_lv[id])) if abil_lv.has(id) else 0
func skill_v(id: String) -> float:
	## What it is worth now, or 0 if you have it not.
	if bool(DB.SKILLS[id].active): return Abil.at(id, int(abil_lv[id])) if abil_lv.has(id) else 0.0
	var r := skill_rank(id); return float(DB.SKILLS[id].v[r - 1]) if r > 0 else 0.0
func skill_points() -> int:
	var spent := 0; var sk: Dictionary = state.player.get("skills", {})
	for k in sk: if DB.SKILLS.has(k) and not bool(DB.SKILLS[k].active): spent += int(sk[k])
	return maxi(0, int(state.player.level) / int(DB.PASSIVE_EVERY) - spent)      # none to begin with
func can_learn(id: String) -> String:
	## "" if a point can go into this passive now; otherwise why not.
	var d: Dictionary = DB.SKILLS[id]; var r := skill_rank(id)
	if bool(d.active): return "This comes with armor."
	if r >= 3: return "Maximum rank."
	if int(state.player.level) < int(d.lvl) + 2 * r: return "Needs hero level %d." % (int(d.lvl) + 2 * r)
	if skill_points() <= 0: return "You get one every other level."
	return ""
func learn(id: String) -> bool:
	if can_learn(id) != "": return false
	if not state.player.has("skills"): state.player["skills"] = {}
	state.player.skills[id] = skill_rank(id) + 1; recalc(); changed.emit(); return true
func soles() -> int: return clampi(int(state.player.get("soles", 0)), 0, DB.SOLES.size()) if not state.is_empty() else 0      # which pair you have on: 0 none, 1 the first
func run_pace() -> float: return 1.0 + (float(DB.SOLES[soles() - 1].speed) if soles() > 0 else DB.RUN_PACE)      # how much faster than a walk you run
func buy_soles(n: int) -> bool:
	## Pair n (1 the first), out of the shop's purse. A better pair takes the place of the one you had.
	if n <= soles() or n > DB.SOLES.size() or not pay({"gold": int(DB.SOLES[n - 1].price)}): return false
	state.player["soles"] = n; changed.emit(); return true
func _soles(pl: Dictionary) -> void:
	## A hero from before 1.10.0: the dearest mount they had bought becomes the pair of soles of the same standing.
	if not pl.has("mounts"): return
	for k in 6: if (pl.mounts as Array).has(["woolly_yak", "plains_bison", "elder_bear", "maple_stag", "dune_strider", "winter_elk"][k]): pl["soles"] = maxi(int(pl.get("soles", 0)), k + 1)
	pl.erase("mounts"); pl.erase("mount")
func tool_grade() -> int: return clampi(int(state.player.get("tools", 0)), 0, DB.TOOLS.size() - 1) if not state.is_empty() else 0
func tool_words(g: int) -> String: return ["dig slowly", "break slate, and dig almost twice as fast", "break reef rock and coal shale, and dig faster still", "break the black stone of the dry layers", "break everything but bedrock"][clampi(g, 0, 4)]
func buy_tools() -> bool:
	## The next grade of axe and pick, bought from the smith out of your own bag and the shop's stock.
	var g := tool_grade()
	if g >= DB.TOOLS.size() - 1 or Plans.lock("tools:%d" % (g + 1)) != "" or not pay(DB.TOOLS[g + 1].cost, true): return false
	state.player["tools"] = g + 1; changed.emit(); return true
func lantern() -> int: return clampi(int(state.player.get("lantern", 0)), 0, DB.LANTERNS.size() - 1) if not state.is_empty() else 0
func craft_lantern() -> bool:
	## The next lantern, made at your own Crafting Table: it lights more of the dark round you.
	var g := lantern()
	if g >= DB.LANTERNS.size() - 1 or not pay(DB.LANTERNS[g + 1].cost, true): return false
	state.player["lantern"] = g + 1; state.stats["crafted"] = int(state.stats.get("crafted", 0)) + 1; changed.emit(); return true
func craft_tools() -> bool:
	## 0.73.0: the next grade made at your own Crafting Table, from metal and wood.
	var g := tool_grade()
	if g >= DB.TOOLS.size() - 1 or Plans.lock("tools:%d" % (g + 1)) != "" or not pay(DB.tool_craft(g + 1), true): return false
	state.player["tools"] = g + 1; state.stats["crafted"] = int(state.stats.get("crafted", 0)) + 1; changed.emit(); return true
# ------------------------------------------------------------------ 0.73.0: what the smith and the outfitter have in today
func wares(shop: String) -> Array:
	## Five pieces, chosen afresh each morning from what your level can use: [{id, price, sold}]. Weapons at the smith, armor at the outfitter.
	## 0.79.0: each player has their own (kept with the player), since each is offered what they do not own and buys for themselves.
	if not state.player.has("wares") or int(state.player.wares.get("day", -1)) != int(state.day): state.player["wares"] = {"day": int(state.day)}
	if (state.player.wares as Dictionary).has(shop) and (shop == "smith" or state.player.wares.has("each")): return state.player.wares[shop]
	var r := RandomNumberGenerator.new(); r.seed = int(state.get("seed", 1)) * 131 + int(state.day) * 6007 + (17 if shop == "smith" else 91); var pool := []; var lvl := int(state.player.level)
	for g in range(1, 7):
		if int(DB.GEAR_LEVEL[g]) > lvl + 1 or not region_open(int(DB.GEAR_REGION[g])) or Plans.lock("gear:%d" % g) != "": continue      # 1.7.0: nor a grade nobody here has the plans for      # 0.80.0: nobody sells steel before you have been where it comes from
		if shop == "smith":
			for w in DB.WEAPON_ORDER:
				if not stat_suits(String(DB.WEAPON_STAT[w]), int(Abil.need("%s_%d" % [w, g]).get("n", 0))) and stat_points() < 5: continue      # 1.12.0: with nine kinds, he sets out the ones you can use (2.2.0: those of the stats you have)
				if not owns_w(w, g): pool.append({"id": "%s_%d" % [w, g], "g": g, "price": int(DB.WARE_WEAPON[g]), "sold": false})
		else:
			for sl in DB.GEAR_SLOTS:
				if g < (gear_grade(worn(sl)) if worn(sl) != "" else 0): continue
				var l: Array = (Abil.SLOTS[sl] as Array).filter(func(a): return not has_gear(Abil.put("%s_%d" % [sl, g], String(a)))); var mine: Array = l.filter(func(a): return stat_suits(String(DB.SKILLS[a].stat), int(Abil.need(Abil.put("%s_%d" % [sl, g], String(a))).get("n", 0)))); if not mine.is_empty() and r.randf() < SUITS: l = mine
				if not l.is_empty(): pool.append({"id": Abil.put("%s_%d" % [sl, g], String(l[r.randi() % l.size()])), "g": g, "price": Coin.q(float(DB.WARE_GEAR[g]) * float(DB.GEAR_WEIGHT[sl])), "sold": false})
	var out := []
	if shop != "smith":                                                # 1.29.0: the outfitter has one piece for each part of the body
		for sl in DB.GEAR_SLOTS:
			var of: Array = pool.filter(func(p): return String(p.id).begins_with(String(sl) + "_")); of = of.slice(maxi(0, of.size() - 3))      # (from the best three grades you can use)
			if not of.is_empty(): out.append(of[r.randi() % of.size()])
		state.player.wares["each"] = 1; state.player.wares[shop] = out; return out
	while out.size() < DB.WARE_N and not pool.is_empty():
		var best_g := 0
		for p in pool: best_g = maxi(best_g, int(p.g))
		var top: Array = pool.filter(func(p): return int(p.g) >= best_g - 2)                              # from the best three grades you can use
		var it: Dictionary = top[r.randi() % top.size()]; pool.erase(it); out.append(it)
	out.sort_custom(func(a, b): return int(a.price) < int(b.price)); state.player.wares[shop] = out; return out
func ware_why(shop: String, i: int) -> String:
	var ws := wares(shop)
	if i < 0 or i >= ws.size(): return "Not for sale."
	var it: Dictionary = ws[i]
	if it.sold: return "Sold."
	if shop == "smith":
		var w := String(it.id).rsplit("_", true, 1)
		if owns_w(String(w[0]), int(w[1])): return "You already own this one."
	elif has_gear(String(it.id)): return "You already own this."
	return "" if funds() >= Coin.q(int(it.price)) else "You need %s gold." % Coin.s(int(it.price))
func buy_ware(shop: String, i: int) -> bool:
	if ware_why(shop, i) != "" or not pay({"gold": int(wares(shop)[i].price)}): return false
	var it: Dictionary = wares(shop)[i]; it.sold = true
	if shop == "smith":
		var w := String(it.id).rsplit("_", true, 1); var type := String(w[0]); var g := int(w[1])
		add_weapon(type, g)
	else:
		if not state.player.has("gear"): state.player["gear"] = []
		state.player.gear.append(String(it.id)); var g2 := DB.gear(String(it.id)); var cur := worn(g2.slot)
		if cur == "" or gear_grade(cur) <= int(g2.tier): equip(String(it.id))
	recalc(); changed.emit(); return true
const BAR := 5                      # ability keys: 1 to 5, one for each piece of armor that can have one
func skill_bar() -> Array: return abil
func lend(ids: Array, lv := 22) -> void:
	## For the practice yard and the tests: these abilities on the keys, as on armor of this level, whatever is worn. With none: what is worn counts again.
	state.player.erase("yard"); state.player.erase("yard_lv")
	if not ids.is_empty(): state.player["yard"] = range(BAR).map(func(i): return String(ids[i]) if i < ids.size() else ""); state.player["yard_lv"] = lv
	recalc()
func respec_cost() -> int: return 100 * int(state.player.level)
func respec() -> bool:
	if state.player.get("skills", {}).is_empty() or not pay({"gold": respec_cost()}): return false
	state.player["skills"] = {}; recalc(); changed.emit(); return true
func owns_w(type: String, g: int) -> bool:
	## 0.87.0: every grade of a weapon is its own item. You own the ones you bought or forged; an Iron Longsword does not need a Militia Sword first.
	## (A save from before kept only the best grade of each kind and gave you all the grades under it: those still count as yours.)
	if not state.player.owned.has(type) or g < 1 or g > 6: return false
	var got: Array = state.player.get("wgot", [])
	for k in got:
		if String(k).begins_with(type + "_"): return got.has("%s_%d" % [type, g])
	return g <= clampi(int(state.player.get("wbest", {}).get(type, 1)), 1, 6)
func wgot(type: String) -> Array:
	var out := []
	for g in range(1, 7):
		if owns_w(type, g): out.append(g)
	return out
func add_weapon(type: String, g: int) -> void:
	## A weapon is yours: bought at the square, or forged at your table.
	if not state.player.has("wgot"): state.player["wgot"] = []
	var mine := wgot(type)                                              # write out what an older save gave you before adding to it
	for g0 in mine:
		if not state.player.wgot.has("%s_%d" % [type, g0]): state.player.wgot.append("%s_%d" % [type, g0])
	if not state.player.owned.has(type): state.player.owned.append(type); state.player.wlv[type] = 1
	if not state.player.wgot.has("%s_%d" % [type, g]): state.player.wgot.append("%s_%d" % [type, g])
	if not state.player.has("wbest"): state.player["wbest"] = {}
	if not state.player.has("wgrade"): state.player["wgrade"] = {}
	state.player.wbest[type] = wbest(type); var was_g := int(state.player.wgrade.get(type, 0))
	if was_g == 0 or equip_why("%s_%d" % [type, g]) == "": state.player.wgrade[type] = g      # (one you have not got the stat for waits in your bag)
	gear_fit()
func wbest(type: String) -> int:
	## The best grade of a kind of weapon you own: 0 if you have none of that kind.
	var m := 0
	for g in range(1, 7):
		if owns_w(type, g): m = g
	return m
func wgrade(type := "") -> int:
	## The grade of that kind you carry (the one in hand if no kind is named).
	if type == "": type = String(state.player.weapon)
	var g := int(state.player.get("wgrade", {}).get(type, 0))
	return g if owns_w(type, g) else max(1, wbest(type))
func weapon_now() -> Dictionary: return DB.zone_weapon(zw_hand()) if zw_hand() != "" else DB.weapon(String(state.player.weapon), wgrade())
func weapon_label(type: String) -> String:
	if zw_hand() != "" and String(DB.zone_weapon(zw_hand()).type) == type:
		return String(DB.zone_weapon(zw_hand()).name)      # 1.12.0: a +2 in a name is the level it was found with (Mods); the smith's upgrades are listed apart
	return String(DB.weapon(type, wgrade(type)).name)
func forge_why(type: String, g := 0) -> String:
	## "" if that grade of this kind can be forged now; otherwise why not. With no grade named: the next one above your best.
	if g == 0: g = wbest(type) + 1
	if g > 6: return "This is the best grade."
	if g <= 1: return "Bram sells this one at Hammer & Tongs on the square."
	if owns_w(type, g): return "You already own this one."
	var nx := DB.weapon(type, g)
	if Plans.lock("gear:%d" % g) != "": return Plans.lock("gear:%d" % g)
	if not can_pay(nx.cost, true): return rare_hint(nx.cost) if rare_hint(nx.cost) != "" else "Needs " + cost_words(nx.cost) + "."
	return ""
func forge_weapon(type: String, g := 0) -> bool:
	if g == 0: g = wbest(type) + 1
	if forge_why(type, g) != "": return false
	var nx := DB.weapon(type, g)
	if not pay(nx.cost, true): return false
	add_weapon(type, g); state.stats["crafted"] = int(state.stats.get("crafted", 0)) + 1
	recalc(); changed.emit(); return true
func take_up(type: String, grade := 0) -> void:
	## Puts a weapon you own in your hand: the kind, and which grade of it.
	if wbest(type) == 0: return
	if grade <= 0 or not owns_w(type, grade): grade = wbest(type)
	while grade > 1 and equip_why("%s_%d" % [type, grade]) != "" and owns_w(type, grade - 1): grade -= 1      # 2.2.0: the best one of the kind that you have the stat for
	if equip_why("%s_%d" % [type, grade]) != "": return
	if not state.player.has("wgrade"): state.player["wgrade"] = {}
	state.player.wgrade[type] = grade; state.player.weapon = type; state.player["zhand"] = ""; recalc(); changed.emit()
func level_damage() -> float: return 1.05 + 0.07 * (int(state.player.level) - 1)      # 1.28.1: was 1 and 0.06: see BASE_HP
func weapon_id() -> String: return zw_hand() if zw_hand() != "" else "%s_%d" % [String(state.player.weapon), wgrade()]      # the weapon in hand, as its id
func weapon_damage(for_ability := false, by := "") -> float:
	## What one plain blow of the weapon in hand does. 1.12.0: a staff or a wand grows with ability damage as well as attack, as other weapons do with
	## attack alone; an ability counts ability damage itself, so it asks for the weapon without it. 2.2.0: a weapon hits harder for every point in its own stat, an ability for every point in
	## its own (`by`). A weapon you have not got the stat for any more does half.
	var w: String = state.player.weapon; var more: float = bonus.atk + (0.8 * float(bonus.get("spell", 0.0)) if magic_hand() and not for_ability else 0.0) + stat_hit(by if for_ability else String(DB.WEAPON_STAT[w]))
	return float(DB.WEAPONS[w].dmg) * (float(DB.zone_weapon(zw_hand()).power) if zw_hand() != "" else float(DB.WEAPON_POWER[wgrade(w)])) * (1.0 + 0.18 * (int(state.player.wlv.get(w, 1)) - 1)) * level_damage() * (1.0 + more / 100.0) * (1.0 + skill_v("edge") / 100.0) * (1.0 + wm("sharp") / 100.0) * (1.0 if equip_why(weapon_id()) == "" else 0.5)
func xp_need(l: int) -> int: return int(30 + 22 * l + 6 * l * l)

func teach(share: float) -> int:
	## 1.8.0: experience for something other than a fight: a share of what your next level needs. Small shares are kept until they make a whole point.
	if share <= 0.0 or state.is_empty(): return 0
	var bits := float(state.player.get("xp_bits", 0.0)) + share * float(xp_need(int(state.player.level))); var n := int(floor(bits)); state.player["xp_bits"] = bits - n
	if n > 0: add_xp(n)
	return n
func add_xp(n: int) -> void:
	var p = state.player; p.xp += n
	while p.xp >= xp_need(p.level):
		p.xp -= xp_need(p.level); p.level += 1; recalc()
		p.hp = min(max_hp(), p.hp + max_hp() * 0.35); level_up.emit(p.level)
	changed.emit()

# ------------------------------------------------------------------ journal
func flag(key: String) -> void:
	if state.is_empty(): return
	if Net.client():                                                  # the journal is the host's to turn
		if key != "": Net.flag_.rpc_id(1, key)
		return
	var changed_any := false
	while state.journal < DB.JOURNAL.size() and ((DB.JOURNAL[state.journal][0] == key and key != "deck") or _already(DB.JOURNAL[state.journal][0])):      # (a deck is built with its last card, not its first)
		if (state.get("goals_had", []) as Array).has(String(DB.JOURNAL[state.journal][0])): state.journal += 1; changed_any = true; continue      # (done, and paid for, before 2.0.0)
		var reward := goal_reward(int(state.journal))
		Net.air_on(Net.SHOP); toast.emit("Done: %s. You get %s." % [DB.JOURNAL[state.journal][1], reward_words(reward)], "check"); Net.air_off()
		give_reward(reward); state.journal += 1; changed_any = true; key = ""
	if changed_any: journal_changed.emit(); changed.emit()

func decor_retire(d: Dictionary) -> void:
	## 1.10.1: crates, bales, barrels and brooms are no decorations any more. Any set out or in storage are taken down, and everything each cost is back in the shop.
	if d.get("decor211", false): return
	d["decor211"] = true; var n := 0; var got := {}
	for b in (d.get("buildings", []) as Array).duplicate():
		if Decor.RETIRED.has(String(b.type)):
			(d.buildings as Array).erase(b); n += 1
			for k in Decor.RETIRED[String(b.type)]: got[k] = int(got.get(k, 0)) + int(Decor.RETIRED[String(b.type)][k])
	for id in (d.get("decor_store", {}) as Dictionary).keys():
		if Decor.RETIRED.has(String(id)):
			var m := int(d.decor_store[id]); d.decor_store.erase(id); n += m
			for k in Decor.RETIRED[String(id)]: got[k] = int(got.get(k, 0)) + m * int(Decor.RETIRED[String(id)][k])
	if n == 0: return
	for k in got:
		if k == "gold": d["gold"] = int(d.get("gold", 0)) + int(got[k])
		else: d["items"][k] = int((d.get("items", {}) as Dictionary).get(k, 0)) + int(got[k])
	d["decor_gone"] = n
func _make_next() -> String:
	## The next step in making a card, as things stand on the press.
	var l := line()
	if l.any(func(e): return int(e.st) == 1): return "Cut your printed card at the Card Cutter"
	if l.any(func(e): return int(e.st) == 0): return "Print your card at the Card Press"
	return "Choose a card to print at the Card Press" if paper_ready() > 0 else "Make paper at the Paper Vat"
func goal_now(at_counter := 0) -> String:
	## 1.10.1: the one thing to do next for the goal in hand, worked out from how things stand, so the line on the left never goes stale:
	## a card's way from essence to the cutter, and from the bin to the customer's hands. at_counter: how many customers wait to be served.
	var i := int(state.journal)
	if i >= DB.JOURNAL.size(): return ""
	var said := String(DB.JOURNAL_NOW[i])
	match String(DB.JOURNAL[i][0]):
		"print", "card", "five": return _make_next()
		"store":
			if not fresh_cards().is_empty(): return said
			return _make_next()
		"case":
			if binder().any(func(c): return not state.player.deck.has(int(c.uid))): return said if not cases().is_empty() else "Build a Display Case (%s)" % key_name("build")
			return "Store your cards at the Finished Cards bin" if not fresh_cards().is_empty() else _make_next()
		"learn":
			if Learn.ready() >= 0: return "Learn a new card at the Essence Altar"
			if not bag().packs.is_empty(): return "Store your essence at the Stock hatch in your shop"
			return "Dig up %d more Common essence" % maxi(1, Learn.need(0) - Learn.have(0))
		"dig": return "Dig up %d more essence under the shop" % maxi(1, 4 - int(state.stats.get("dug_ess", 0)))
		"restore":
			if not has_building("restoration_table"): return "Build a Restoration Table in your shop (%s)" % key_name("build")
			return "Find a damaged card under the shop" if have("old_card") <= 0 else ("Store your damaged card at the Stock hatch" if count("old_card") <= 0 else "Restore a card at the Restoration Table")
		"seeds":
			var kinds_ := DeskSeeds.kinds(); return "Buy seeds at Hesper's stall on the square (%d of 3)" % kinds_
		"bed":                                                          # test 2: a step at a time: down, a bed (the basement has a floor and light already), the seeds
			if have("seed_fiber") + have("seed_woad") + have("seed_berries") + have("seed_marigold") <= 0 and (state.dig.beds as Dictionary).is_empty(): return "Buy seeds at Hesper's stall on the square"
			if not Dig.below: return "Go down to the Basement, by the counter"
			return "Build a garden bed on the wood floor (%s)" % key_name("build") if (state.dig.beds as Dictionary).is_empty() else "Plant seeds in your garden bed (%s)" % key_name("build")
		"tools":
			var bars: int = int(DB.TOOLS[1].cost.ingot) - have("ingot")
			if bars <= 0: return "Make iron tools at a Crafting Table"
			return "Smelt %d more iron bar%s" % [bars, "" if bars == 1 else "s"] if has_building("smelter") else "Build a Smelter (%s)" % key_name("build")
		"sell":
			if at_counter > 0: return "Serve the customer at the counter (%s)" % key_name("interact")
			if state.cards.any(func(c): return c.get("stall", false)):
				if state.get("shop_open", false): return "Wait for a customer to bring your card to the counter"
				if shop_hours() or shut_today(): return "Open the shop again with the sign by the front door"
				if weekend(): return "Be in your shop on %s, when it opens" % opens_at()
				return "Be in your shop at %s, when it opens" % clock_text(DB.SHOP_OPEN) if before_open() else "The shop is closed for the night. Go upstairs to bed"
			if binder().any(func(c): return not state.player.deck.has(int(c.uid))): return "Put your card in a Display Case"
			if not fresh_cards().is_empty(): return "Store your cards at the Finished Cards bin"
			return _make_next()
		"press":
			if not has_building("paper_mill"): return "Build a Paper Vat in the back room (%s)" % key_name("build")
			return "Make paper at the Paper Vat (%s)" % key_name("work") if count("fiber") > 0 else ("Store your fiber at the Stock hatch" if carried("fiber") > 0 else "Get fiber from flax or from tall grass in the caverns")
		"blank":                                                        # 1.29.0: step by step, as the card under it says (InkCard)
			if not has_building("ink_vat"): return "Build an Ink Mill in the back room (%s)" % key_name("build")
			if DB.PIGMENT.keys().any(func(p): return count(String(p)) > 0): return "Grind ink at the Ink Mill (%s)" % key_name("work")
			if DB.PIGMENT.keys().any(func(p): return carried(String(p)) > 0): return "Store your plants at the Stock hatch"
			var sown: Array = (state.dig.beds as Dictionary).values().filter(func(b): return String(b.k) in ["woad", "berries", "marigold"])
			if sown.is_empty(): return "Plant ink seeds in your garden, or find plants in the caverns"
			return "Pick the plants in your garden (%s)" % key_name("interact") if sown.any(func(b): return DigBuild.grown(b) >= 1.0) else "Your plants will be ready tomorrow. Get a good night's sleep"
		"tool":
			var z := Travel.next()
			if z == "": return said
			if ToolDuel.own_cards() < Ring.DECK: return ToolDuel.deck_line()
			if ToolDuel.left(z) > 0 or ToolDuel.why(z) == "": return "Beat %s at the Gilded Hand" % ToolDuel.who(z)
			return "Sell cards for the %s gold buy-in at the Gilded Hand" % Coin.s(Travel.price(z))
		"down": return "Take the lift down to the Rootwood" if Dig.below else "Go down to the Basement and take the lift"
		"machine":
			if DigBuild.shut("digger") != "": return "Beat Chief Nettlegrin for the plans"
			var mc: Dictionary = DigBuild.kind_of("digger").cost
			for k in mc: if String(k) != "gold" and have(String(k)) < int(mc[k]): return "Get %d %s for a digging machine" % [int(mc[k]) - have(String(k)), Jobs.plural(String(DB.ITEMS[k][0]).to_lower(), int(mc[k]) - have(String(k)))]
			return "Build a digging machine underground (%s)" % key_name("build") if funds() >= Coin.q(int(mc.gold)) else "Save %s gold for a digging machine" % Coin.s(int(mc.gold))
		"fourth", "eighth", "bottom": return DigLift.next_step()
		"deck": return ToolDuel.deck_line() if ToolDuel.own_cards() < Ring.DECK else said
		"hall1", "grand":
			if GrandHall.finished(): return said
			if GrandHall.next().cost.keys().any(func(id): return GrandHall.can_give(String(id)) > 0 and String(id) != "gold"): return "Take what you have to the Grand Card Hall"
			if not GrandHall.trophy(): return "Beat %s for the Grand Card Hall" % Trophy.lord(String(GrandHall.next().zone))
			for id in GrandHall.next().cost: if String(id) != "gold" and GrandHall.left(String(id)) > 0: return "Get %d %s for the Grand Card Hall" % [GrandHall.left(String(id)), String(DB.ITEMS[id][0]).to_lower()]
			return "Bring gold to the Grand Card Hall"
	return said

func _been_under(d: Dictionary) -> void:
	## 1.13.2: before this only a dungeon counted as going underground. A save that has cleared a band or opened a chest in a small cave has been in one.
	var st = d.get("stats"); if not (st is Dictionary) or int(st.get("caves", 0)) > 0: return
	for k in d.get("poi", {}):
		var s := String(k); var chest: bool = s.begins_with("c") and s.contains(":") and int(s.substr(1).get_slice(":", 0)) >= Grotto.FIRST_SLOT
		if chest or (s.begins_with("r_") and int(s.get_slice("_", s.get_slice_count("_") - 1)) >= 9000 + Grotto.FIRST_SLOT * 10): st["caves"] = 1; return

func _goals180(d: Dictionary) -> void:
	## 1.8.0: the goals' new order. A save from before keeps its place in them.
	if d.get("goals180", false): return
	d["goals180"] = true; d["journal"] = int(DB.JOURNAL_180.get(int(d.get("journal", 0)), int(d.get("journal", 0))))
func _goals240(d: Dictionary) -> void:
	## 1.14.0: two goals more in the middle and one at the end. A save from before keeps its place.
	if d.get("goals240", false): return
	d["goals240"] = true; d["journal"] = int(DB.JOURNAL_240.get(int(d.get("journal", 0)), int(d.get("journal", 0))))
func _goals260(d: Dictionary) -> void:
	if d.get("goals260", false): return
	d["goals260"] = true; d["journal"] = int(DB.JOURNAL_260.get(int(d.get("journal", 0)), int(d.get("journal", 0))))
func _goals380(d: Dictionary) -> void:
	if d.get("goals380", false): return
	d["goals380"] = true; d["journal"] = int(DB.JOURNAL_380.get(int(d.get("journal", 0)), int(d.get("journal", 0))))
func _goals_moved(d: Dictionary) -> void:
	## Every time the goals were put in another order, oldest first. A save goes through all of them, whichever version it is from (1.27.0: two of the three ways through _migrate had missed the newest).
	_goals180(d); _goals240(d); _goals260(d); _goals360(d); _goals380(d); _goals390(d); _goals_dig(d); _goals_deep(d)
func _goals_deep(d: Dictionary) -> void:
	## The full game: goals for the layers under the first one. A save from the three tests goes on with the first goal it had not done.
	if d.get("goalsdeep", false) or not (d.get("dig") is Dictionary): return
	d["goalsdeep"] = true; var done: Array = DB.JOURNAL_DIG3.slice(0, int(d.get("journal", 0))); var at := 0
	while at < DB.JOURNAL.size() and done.has(String(DB.JOURNAL[at][0])): at += 1
	d["journal"] = at
func _goals_dig(d: Dictionary) -> void:
	## Test 2: buying seeds is a goal, and the garden and ink come earlier. A save from the first test goes on with the first goal it had not done.
	if not (d.get("dig") is Dictionary) or int(d.dig.get("v", 1)) >= 2 or d.get("goalsdig", false): return
	d["goalsdig"] = true; var done: Array = DB.JOURNAL_DIG1.slice(0, int(d.get("journal", 0))); var at := 0
	while at < DB.JOURNAL_DIG3.size() and done.has(String(DB.JOURNAL_DIG3[at])): at += 1
	d["journal"] = at
func _goals390(d: Dictionary) -> void:
	if d.get("goals390", false): return
	d["goals390"] = true; d["journal"] = int(DB.JOURNAL_390.get(int(d.get("journal", 0)), int(d.get("journal", 0))))
func goal_at(key: String) -> int:
	## The place of a goal in the list, by its name. 1.27.0: ask this, never a number: goals have moved in six updates.
	for i in DB.JOURNAL.size():
		if String(DB.JOURNAL[i][0]) == key: return i
	return -1
func goal_past(key: String) -> bool: return int(state.journal) > goal_at(key)      # whether the shop is past that goal
func _goals360(d: Dictionary) -> void:
	if d.get("goals360", false): return
	d["goals360"] = true; d["journal"] = int(DB.JOURNAL_360.get(int(d.get("journal", 0)), int(d.get("journal", 0))))
func goal_reward(i: int) -> Dictionary:
	## What finishing goal number i gives.
	return DB.JOURNAL_REWARD[i] if i >= 0 and i < DB.JOURNAL_REWARD.size() else {"gold": 50}
func reward_words(r: Dictionary) -> String:
	## A reward in words: "10 wood and 5 stone".
	var parts := []
	for k in (r.get("items", {}) as Dictionary): parts.append("%d %s" % [int(r.items[k]), Jobs.plural(String(DB.ITEMS[k][0]).to_lower(), int(r.items[k])) if DB.ITEMS.has(k) else String(k)])
	if r.has("essence"): parts.append("%d %s essence" % [int(r.essence[0]), String(DB.ESSENCE[int(r.essence[1])]).to_lower()])
	if r.has("gold"): parts.append("%s gold" % Coin.s(int(r.gold)))
	if r.has("rep"): parts.append("%d reputation" % int(r.rep))
	if r.has("xp"): parts.append("%d experience" % int(r.xp))
	if parts.size() <= 1: return String(parts[0]) if parts.size() == 1 else "nothing"
	return ", ".join(parts.slice(0, parts.size() - 1)) + " and " + String(parts[-1])
func give_reward(r: Dictionary) -> void:
	for k in (r.get("items", {}) as Dictionary): add(String(k), int(r.items[k]))
	if r.has("essence"):
		for i in int(r.essence[0]):
			if not state.has("packs"): state["packs"] = []
			state.packs.append({"b": ESS, "g": int(r.essence[1])})      # a reward is never lost to a full satchel
	if r.has("gold"): earn(r.gold)                                   # the journal is the shop's: its gold goes to the shop, which every player shares
	if r.has("rep"): add_rep(int(r.rep))
	if r.has("xp"): add_xp(int(r.xp))

func _already(key: String) -> bool:
	match key:
		"below": return int(state.stats.caves) > 0 and not state.has("lookbelow")
		"dig": return int(state.stats.get("dug_ess", 0)) >= 4
		"restore": return int(state.stats.get("restored", 0)) > 0
		"seeds": return DeskSeeds.kinds() >= 3 or _already("bed")
		"bed": return (state.get("dig", {}).get("beds", {}) as Dictionary).values().any(func(b): return String(b.k) != "")
		"tools": return tool_grade() >= 1
		"camp": return (state.poi as Dictionary).keys().any(func(k): return String(k).begins_with("camp:"))
		"pack": return int(state.stats.get("packs_opened", 0)) > 0
		"king": return Plans.beaten("meadow_3")
		"learn": return int(state.stats.get("opened", 0)) > 0
		"five": return int(state.stats.get("made", state.stats.get("opened", 0))) >= 8
		"print": return line().any(func(e): return int(e.st) == 1) or _already("card")
		"card": return int(state.stats.get("made", 0)) > 0 or (state.stats.pressed > 0 and not state.has("line"))
		"store": return state.stats.sold > 0 or state.cards.any(func(c): return c.has("qs") and not c.get("fresh", false))      # 1.27.0: a card off your own press that is out of the bin
		"case": return state.stats.sold > 0 or state.cards.any(func(c): return c.get("stall", false))
		"blank": return int(state.stats.get("ground", 0)) > 0 or (state.stats.pressed > 0 and not state.has("line"))      # ink ground at your own mill, by you or by a hand: picking some up does not count
		"press": return int(state.stats.get("sheets", 0)) > 0 or (state.stats.pressed > 0 and not state.has("line"))      # paper pulled at your own vat
		"hall2": return state.hall_level >= 2
		"cave": return state.stats.caves > 0
		"tool": return not Travel.won().is_empty()
		"down": return DigLift.been(1)
		"chief": return Plans.beaten("meadow_1")
		"machine": return int(state.stats.get("machines", 0)) > 0
		"fourth": return DigLift.been(3)
		"eighth": return DigLift.been(7)
		"bottom": return DigLift.been(DigThemes.LAST)
		"keeper": return bool(state.get("ended", false))
		"hall1": return GrandHall.stage() >= 1
		"grand": return GrandHall.finished()
		"study": return state.studies.size() > 0
		"bounty": return state.stats.bounties > 0
		"dungeon": return state.stats.dungeons > 0
		"relics": return state.relics.size() >= 6
		"city": return state.hall_level >= 5
		"mythic": return state.cards.any(func(c): return int(c.v) == 4)
		"duel": return state.stats.duels > 0
		"cup": return int(state.stats.get("cups", 0)) > 0
		"vault": return state.ended
		"worker": return hands() > 0
		"deck": return deck_total() >= Ring.DECK
		"travel": return discovered_count() >= 4
		"sell": return state.stats.sold > 0
	return false

func has_building(type: String) -> bool:
	for b in state.buildings:
		if b.type == type: return true
	return false

func discovered_count() -> int:
	var n := 0
	for k in state.towns:
		if state.towns[k].get("found", false): n += 1
	return n

# ------------------------------------------------------------------ town simulation
func pop_cap() -> int: return Crew.MOST      # 1.26.0: three at a time, however large the shop

func prosperity() -> float: return appeal()      # 0.90.0: the shop's appeal (Decor.breakdown) is what this always meant

# ------------------------------------------------------------------ 0.90.0: appeal: what decorating the shop adds up to (src/decor.gd has the rules)
var _ap := {}; var _ap_frame := -1
func appeal_info(fresh := false) -> Dictionary:
	## {total, rows, sets, pieces, cats}: worked out at most once a frame.
	if state.is_empty(): return {"total": 0.0, "shop": 0.0, "curb": 0.0, "rows": [], "sets": {}, "pieces": {}, "cats": []}
	var f := Engine.get_process_frames()
	if not changed.is_connected(_ap_dirty): changed.connect(_ap_dirty)      # anything that changes the shop says so: work it out again
	if fresh or _ap.is_empty() or f != _ap_frame: _ap = Decor.breakdown(state); _ap_frame = f
	return _ap
func _ap_dirty() -> void: _ap = {}
func appeal(fresh := false) -> float: return float(appeal_info(fresh).total)
func appeal_if(type: String, tx: int, ty: int, rot := 0) -> float:
	## What the shop's appeal would be with one more of this piece here.
	var at: Dictionary = DB.fix(type, rot)
	return float(Decor.breakdown(state, {"type": type, "tx": tx, "ty": ty, "tw": int(at.tw), "th": int(at.th)}).total)
func shop_appeal() -> float: return float(appeal_info().get("shop", 0.0))      # 0.93.0: the inside of the shop
func curb_appeal() -> float: return float(appeal_info().get("curb", 0.0))      # 0.93.0: what the street sees: the windows, the pavement, the paint
func appeal_traffic() -> float: return Decor.traffic_mix(shop_appeal(), curb_appeal())      # 0.93.0: the street's view brings far more people in than the inside does
func appeal_patience() -> float: return 1.0 + minf(0.3, shop_appeal() / 1000.0)      # customers wait a little longer in a shop they like being in (0.93.0: the inside alone)

func tier_name() -> String: return DB.TIERS[clampi(int(state.hall_level), 1, 6)]

# ------------------------------------------------------------------ staff
## Every hand is a person: a name, a face, a knack, and the post you have given them. state.crew is who is on the staff; their wages, promotions and
## leave are in src/crew.gd (1.19.0). Someone who was not paid this morning keeps their post but is not in the shop: Crew.paid(h).
## A post is "counter", the uid of a back-room station as text, or "" for someone with nothing to do.
func hands() -> int: return state.crew.size()

func hand_at(post: String) -> Variant:
	for h in state.crew:
		if String(h.post) == post: return h
	return null

func clerk() -> bool:
	## Whoever you put on the counter serves customers without you, in the shop or out of it.
	return Crew.clerk() != null

func station_of(post: String) -> Variant:
	if post == "" or post == "counter": return null
	for b in state.buildings:
		if str(int(b.uid)) == post: return b
	return null

func needs_hand(b: Dictionary) -> bool: return DB.BUILDINGS[b.type].kind in ["prod", "press", "recipe", "seal", "restore", "mail", "paper", "ink", "cut"] and not on_line(b)      # 0.88.0: the four machines of the line are one post, Card Production

func posts() -> Array:
	## Every place a hand can be put, the counter first: [{id, name, kind, icon, b}].
	var out := [{"id": "counter", "name": "Checkout Counter", "kind": "counter", "b": null}]
	out.append({"id": "line", "name": "Card Production", "kind": "line", "b": null})      # 0.88.0: listed even with no machine yet, to say what it needs
	for b in state.buildings:
		if needs_hand(b): out.append({"id": str(int(b.uid)), "name": String(DB.BUILDINGS[b.type].name), "kind": String(DB.BUILDINGS[b.type].kind), "b": b})
	if lots_owned() > 0: out.append({"id": "dock", "name": "Deliveries", "kind": "dock", "b": null})      # someone to unload the crates your properties send
	return out
func gatherers() -> Array: return state.get("crew", []).filter(func(h): return String(h.get("post", "")).begins_with("gather"))
var _gather_rng := RandomNumberGenerator.new()
func gather_pick() -> String:
	## What a gatherer comes back with: the scarcer a thing, the more seldom.
	var sum := 0.0
	for g in DB.GATHER: sum += float(g[1])
	var r := _gather_rng.randf() * sum
	for g in DB.GATHER:
		r -= float(g[1])
		if r <= 0.0: return String(g[0])
	return String(DB.GATHER[0][0])
func gather_step(dt: float) -> void:
	## Everyone on the Gathering task brings one thing back every so often. A hungry gatherer is half as quick, like anyone else.
	for h in gatherers():
		h["gt"] = float(h.get("gt", 0.0)) + dt * hand_speed(h) * mood() * (1.0 if fed(h) else DB.HUNGRY_PACE) / (DB.GATHER_TIME * float(DB.PACE.station))
		while float(h.gt) >= 1.0:
			h.gt = float(h.gt) - 1.0; var k := gather_pick()
			if count(k) < item_cap(): state.items[k] = count(k) + 1

func post_name(post: String) -> String:
	if post == "counter": return "Checkout"
	if post == "dock": return "Deliveries"
	if post == "line": return "Card Production"
	if post.begins_with("gather"): return "Gathering"
	var b = station_of(post); return "Resting" if b == null else String(DB.BUILDINGS[b.type].name)

func knack_fits(h: Dictionary, kind: String) -> bool:
	var at := String(DB.KNACKS[h.knack].at); var k: String = {"paper": "prod", "ink": "prod", "cut": "prod"}.get(kind, kind)      # the vat, the mill and the card cutter are makers' work
	if kind == "line": return at in ["prod", "press", "any"]          # 0.88.0: Card Production is a maker's and a printer's work
	return at == k or (at == "any" and kind != "counter")

func worker_of(b: Dictionary) -> Variant:
	## Whoever is working this station right now: the hand posted to it, or (0.88.0) the one on Card Production who is at this machine.
	var h = hand_at(str(int(b.uid)))
	if h != null: return h
	for x in state.get("crew", []):
		if String(x.get("post", "")) == "line" and int(x.get("at", 0)) == int(b.uid): return x
	return null

func knack_speed(b: Dictionary) -> float:
	## How much faster a station runs for the knack of whoever works it.
	var h = worker_of(b)
	if h == null or not knack_fits(h, String(DB.BUILDINGS[b.type].kind)): return 1.0
	return 1.0 + float(DB.KNACKS[h.knack].gain)

func skill_speed(b: Dictionary) -> float:
	## How much faster a station runs for the experience of whoever works it.
	var h = worker_of(b); return hand_speed(h) if h != null else 1.0

func counter_gain(card := {}) -> float: return Crew.gain(card)      # a clerk who is good with people gets a better price out of every customer they serve

func set_post(h: Dictionary, post: String) -> void:
	## Put a hand on a post. Whoever was there takes the post this hand came from, so two people swap and nobody is dropped.
	var old := String(h.post)
	if post == old: return
	if post == "line" and line_room() <= 0: return                      # 0.88.0: Card Production takes several people, one for each machine, and nobody is swapped off it
	if post != "" and post != "line":
		var there: Variant = hand_at(post)
		if there != null: there["post"] = old; there.erase("at"); there.erase("job")
	h["post"] = post; h.erase("at"); h.erase("job"); assign_workers(); changed.emit()
func set_post_for_good(h: Dictionary, post: String) -> void:
	## The Staff screen: this is their post from now on, not an errand.
	set_post(h, post); h.erase("home"); h.erase("idle_t")

# ---- 1.5.0: sending someone to a station for now. From a station's window you send any of your staff to work it; they keep their own post
# ("home") in mind and go back to it by themselves once the station has nothing left for them to do. Whoever was at the station takes their
# place meanwhile (as on the Staff screen), and goes back to the station when they come home.
const TASK_IDLE := 4.0                                               # seconds a sent hand waits with nothing to do before going home
func send_to(h: Dictionary, post: String) -> bool:
	## Sends a hand to a post for now. Returns false if they cannot go there (Card Production has no room).
	var old := String(h.post)
	if post == old: return false
	if post == "line" and line_room() <= 0: return false
	if not h.has("home"): h["home"] = old
	var there: Variant = hand_at(post) if post != "line" else null
	if there != null and not (there as Dictionary).has("home"): there["home"] = post
	set_post(h, post); h["idle_t"] = 0.0; _settle_homes(); return String(h.post) == post
func _settle_homes() -> void:
	## Anyone back on their own post has no other to go back to.
	for x in state.get("crew", []):
		if x.has("home") and String(x.post) == String(x.home): x.erase("home"); x.erase("idle_t"); x.erase("lent")
func task_done(h: Dictionary) -> bool:
	## Whether the post a sent hand is on has nothing more for them to do.
	var p := String(h.post)
	if p == "line": return line_machines().all(func(m): return not m.get("on", true) or station_blocked(m) != "")
	var b = station_of(p)
	return b == null or not b.get("on", true) or station_blocked(b) != ""
func task_step(dt: float) -> void:
	Crew.helpers(dt)
	for h in state.get("crew", []):
		if not h.has("home"): continue
		if h.has("lent") and Crew.wanted_back(h): go_home(h); continue      # 1.19.0: a Helping hand whose own station has work again
		if String(h.post) == String(h.home): h.erase("home"); h.erase("idle_t"); continue
		if String(h.home) != "" and String(h.home) != "counter" and String(h.home) != "line" and String(h.home) != "dock" and not String(h.home).begins_with("gather") and station_of(String(h.home)) == null: h.erase("home"); continue      # their own post is gone: they stay
		h["idle_t"] = float(h.get("idle_t", 0.0)) + dt if task_done(h) else 0.0
		if float(h.idle_t) >= TASK_IDLE: go_home(h)
func go_home(h: Dictionary) -> void:
	var was := post_name(String(h.post)); var home := String(h.get("home", "")); var lent: bool = h.has("lent")
	h.erase("home"); h.erase("idle_t"); h.erase("lent")
	if home == "line" and line_room() <= 0 and String(h.post) != "line": home = ""
	set_post(h, home); _settle_homes()
	if lent: return
	toast.emit("%s is done at the %s and has gone back to %s." % [String(h.name), was, post_name(home) if home != "" else "resting"], "house")
func task_words(h: Dictionary) -> String:
	## What a hand is doing, for a list: their post, and where they go back to if they were sent.
	if not Crew.paid(h): return "Not paid today, at home"               # 1.19.0
	if not Crew.here(h): return Crew.off_words(true)                    # 2.0.1
	var p := String(h.get("post", "")); var s := post_name(p) if p != "" else "Resting"
	if p == "line": s = "Card Production (%s)" % line_doing(h) if line_machine(h) != null else "Card Production"
	if h.has("home"): s += ", then back to %s" % (post_name(String(h.home)) if String(h.home) != "" else "resting")
	return s
func batch_secs(b: Dictionary) -> float: return float(DB.BUILDINGS[b.type].get("rate", 30.0)) * float(DB.PACE.station) / maxf(0.01, shift_pace() * lvl_speed(b) * knack_speed(b) * skill_speed(b) * mood())      # 1.18.0: how long staff take over one batch
func station_blocked(b: Dictionary) -> String:
	## Why a station has nothing coming out, in plain words, or "" if it can work.
	var d: Dictionary = DB.BUILDINGS[b.type]; var r := Jobs.makes(b); var cap := item_cap()
	if d.kind == "restore":
		if to_restore().is_empty() and count("old_card") <= 0: return "Nothing to restore. Dig up damaged cards in the basement."
		return Loads.empty_words(b) if Loads.empty(b) else ""
	if d.kind == "mail":
		if not repairs_ready().is_empty(): return ""
		for o in mail_orders():
			if mail_match(o, true).size() >= int(o.n): return ""
		return "You do not have spare copies for any of these orders. Fill the rest yourself below."
	if d.kind == "seal": return Packs.why(true)
	if d.kind == "press":
		if line_at(0).is_empty(): return "Nothing in the queue. Choose cards to print."
		return "" if not next_proof(b).is_empty() else "The next card needs more %s ink. Grind some at the Ink Mill." % " and ".join(short_ink(b))
	if d.kind == "cut": return "" if not line_at(1).is_empty() else "No printed cards waiting to be cut."
	if Loads.loads(b) and Loads.empty(b): return Loads.empty_words(b)      # 1.15.0
	if d.kind == "ink" and Loads.pig(b) == "": return "You have all the ink you can store. Build Stock Shelves."
	for k in r[1]:
		if count(k) >= cap: return "Storage full (%d of %d %s). Build Stock Shelves." % [count(k), cap, String(DB.ITEMS[k][0]).to_lower()]
	return ""

func best_post(h: Dictionary) -> String:
	## Where a hand with nothing to do is most use: the counter if nobody minds it, then a station that suits their knack, then any empty station.
	if hand_at("counter") == null: return "counter"
	var any := ""
	for p in posts():
		if p.id == "line":                                             # 0.88.0: Card Production, while it has a machine with nobody for it
			if line_room() <= 0 or not line_machines().any(func(m): return m.get("on", true)): continue
			if knack_fits(h, "line") and String(DB.KNACKS[h.knack].at) != "any": return "line"
			if any == "": any = "line"
			continue
		if p.id == "counter" or p.b == null or hand_at(String(p.id)) != null or not p.b.get("on", true): continue
		if knack_fits(h, String(p.kind)) and String(DB.KNACKS[h.knack].at) != "any": return String(p.id)
		if any == "": any = String(p.id)
	return any

func fill_posts() -> int:
	var n := 0; var free: Array = state.crew.filter(func(h): return String(h.post) == "")
	if hand_at("counter") == null: free.sort_custom(func(a, b): return Crew.fits(a, "counter").size() > Crew.fits(b, "counter").size())      # 1.19.0: whoever is best with customers gets the counter
	for h in free:
		if String(h.post) == "":
			var p := best_post(h)
			if p != "": h["post"] = p; n += 1
	if n > 0: assign_workers(); changed.emit()
	return n

# ------------------------------------------------------------------ 0.88.0: Card Production
## The Paper Vat, the Ink Mill, the Card Press and the Card Cutter are no longer posts of their own. Whoever is on Card Production ("line")
## works the whole of it alone: pulls paper from fiber, grinds inks, prints what is in the queue (or, with nothing in it, what sells), cuts it, and the
## card goes into the Finished Cards bin. Each hand is at one machine at a time ("at", the machine's uid, and "job", the step), and no two are
## at the same machine at once, so several on it work in parallel. The machine they are at is counted as staffed, and its progress is its own
## "prog", so a machine being worked moves and one being waited on stands still, as before.
const LINE_KINDS := ["paper", "ink", "press", "cut"]
const LINE_AHEAD := 2           # staff choose cards of their own only while fewer than this wait
const LINE_IMBUE := 3.0         # and choosing one takes a third of the time printing it does
func on_line(b: Dictionary) -> bool: return DB.BUILDINGS.has(String(b.get("type", ""))) and String(DB.BUILDINGS[b.type].kind) in LINE_KINDS
func line_hands() -> Array: return state.get("crew", []).filter(func(h): return String(h.get("post", "")) == "line")
func line_machines(kind := "") -> Array:
	## The machines of the line, or of one step of it, the best model first.
	var out: Array = state.get("buildings", []).filter(func(b): return on_line(b) and (kind == "" or String(DB.BUILDINGS[b.type].kind) == kind))
	out.sort_custom(func(a, c): return tier(a) > tier(c)); return out
func line_cap() -> int: return line_machines().size()      # one pair of hands for each machine: a second at the same machine would only wait
func line_room() -> int: return line_cap() - line_hands().size()
func line_bare() -> bool: return line_hands().is_empty() and line_machines().any(func(m): return m.get("on", true))
func line_needs() -> String:
	## "needs a Card Press and Card Cutter": the machines the line still lacks, or "" with all four.
	var miss := []
	for t in DB.LINE:
		if not has_building(String(t)): miss.append(String(DB.BUILDINGS[t].name))
	return "" if miss.is_empty() else ("needs an " if String(miss[0]).left(1) in ["A", "E", "I", "O", "U"] else "needs a ") + and_list(miss)
func line_top() -> int: return clampi(int(state.get("line_top", 5)), 0, 5)      # the rarest card staff choose to print themselves: 0 none (they only print what is queued), 1 Common to 5 Mythic
var _srp_sig := []
var _srp := ""
func staff_reprint() -> String:
	## What staff print when the queue is empty: the card the shop is shortest of (Buyers.plan), up to line_top, a spell at most one time in four. "" if there is
	## enough of everything customers could buy. 2.1.4: never a third of one creature running, whatever its rarity, while something else sells.
	if line_top() <= 0 or paper_ready() < 1: return ""
	var tally: Array = state.get("staff_rp", [0, 0]); var room := 1 if int(tally[1]) * 3 < int(tally[0]) else 0; var was: Array = state.get("staff_was", ["", 0]); var bored: bool = int(was[1]) >= 2
	var sig := [line().size(), state.cards.size(), int(state.stats.get("sold", 0)), line_top(), room, state.get("printed", {}).size(), int(state.stats.get("opened", 0)), int(state.day), boosters().size(), str(was)]
	if sig == _srp_sig: return _srp                                    # asked several times a tick: worked out once, and again when something has been sold or made
	var pick := assorted_plan(12 if bored else 1, line_top(), room, true); var other := pick.filter(func(k): return not bored or Buyers.kin(String(k)) != String(was[0]))
	_srp_sig = sig; _srp = String(other[0]) if not other.is_empty() else (String(pick[0]) if not pick.is_empty() else ""); return _srp
func _line_free(kind: String, taken: Dictionary) -> Array:
	return line_machines(kind).filter(func(m): return m.get("on", true) and not taken.has(int(m.uid)))
func _line_short_pig(mill: Dictionary) -> String:
	## A pigment loaded in this mill that grinds to an ink a waiting proof is short of, or "".
	var presses := line_machines("press")
	if presses.is_empty(): return ""
	for e in proofs():
		var c := ink_cost(e.c, presses[0])
		for k in c:
			if count(k) < int(c[k]):
				var p := Loads.pig(mill, String(k))
				if p != "": return p
	return ""
func _line_paper_ok(b: Dictionary) -> bool: return Loads.batches(b) > 0 and count("paper") < item_cap()
func _line_spoken(job: String) -> int:
	## How many cards others are printing or cutting already.
	var n := 0
	for h in line_hands():
		if String(h.get("job", "")) == job and int(h.get("at", 0)) != 0: n += int(h.get("run", 1))
	return n
func _line_run(job: String, b: Dictionary) -> int:
	## 2.3.0: how many cards staff take on at once: as many as you do by hand (DB.RUN), if that many are waiting and there is ink for them. It takes as much longer.
	## ("staff prints one card at a time instead of 3": a card always took one paper, but one card on a sheet for three looked like waste.)
	match job:
		"cut": return clampi(line_at(1).size() - _line_spoken("cut"), 1, DB.RUN)
		"reprint": return clampi(mini(DB.RUN - line_at(0).size(), paper_ready()), 1, DB.RUN)
		"print":
			var left := {}; var n := 0
			for e in proofs():
				var c := ink_cost(e.c, b)
				if c.keys().any(func(k): return int(left.get(k, usable(k))) < int(c[k])): continue
				for k in c: left[k] = int(left.get(k, usable(k))) - int(c[k])
				n += 1
			return clampi(n - _line_spoken("print"), 1, DB.RUN)
	return 1
func _line_pick(taken: Dictionary) -> Array:
	## The most pressing step with a free machine for it, as [step, machine, pigment]: finish what is furthest along first, so cards go through
	## from start to end before the next are begun; then stock up on paper and ink. [] if there is nothing to do.
	if line_at(1).size() > _line_spoken("cut"):
		for m in _line_free("cut", taken): return ["cut", m, ""]
	if line_at(0).size() > _line_spoken("print"):
		for m in _line_free("press", taken):
			if not next_proof(m).is_empty(): return ["print", m, ""]
	for m in _line_free("ink", taken):
		var pig := _line_short_pig(m)
		if pig != "": return ["ink", m, pig]
	if line_at(0).size() < LINE_AHEAD and staff_reprint() != "":
		for m in _line_free("press", taken): return ["reprint", m, ""]
	if paper_ready() < 1:
		for m in _line_free("paper", taken):
			if _line_paper_ok(m): return ["paper", m, ""]
	for m in _line_free("ink", taken):
		var pg := Loads.pig(m)
		if pg != "": return ["ink", m, pg]
	for m in _line_free("paper", taken):
		if _line_paper_ok(m): return ["paper", m, ""]
	return []
func _line_can(h: Dictionary, b: Dictionary) -> bool:
	## Whether the step a hand is at can still be done there.
	if not b.get("on", true) or not on_line(b): return false
	match String(h.get("job", "")):
		"cut": return not line_at(1).is_empty()
		"print": return not next_proof(b).is_empty()
		"reprint": return line_at(0).size() < LINE_AHEAD and staff_reprint() != ""
		"ink": var pg := String(h.get("pig", "")); return pg != "" and Loads.n(b, pg) > 0 and count(String(DB.PIGMENT[pg][0])) < item_cap()
		"paper": return _line_paper_ok(b)
	return false
func line_machine(h: Dictionary) -> Variant:
	## The machine a hand on Card Production is at, or null.
	var u := int(h.get("at", 0))
	if u == 0: return null
	for b in state.buildings:
		if int(b.uid) == u: return b
	return null
func line_speed(h: Dictionary, b: Dictionary) -> float:
	var kind := String(DB.BUILDINGS[b.type].kind)
	return shift_pace() * (1.25 if project("line_shaft") else 1.0) * lvl_speed(b) * ((1.0 + float(DB.KNACKS[h.knack].gain)) if knack_fits(h, kind) else 1.0) * hand_speed(h) * mood() * (1.0 if fed(h) else DB.HUNGRY_PACE) * (1.2 if has_relic("fungal") else 1.0) * (2.0 if kind == "press" and has_study("printer") else 1.0)
func line_step(dt: float) -> void:
	## A tick of Card Production. A hand keeps at the step they began while it can still be done there; anyone free (or just done) takes the
	## most pressing step there is a free machine for.
	var hands := line_hands().filter(func(h): return Crew.here(h))
	if hands.is_empty(): return
	var taken := {}; var free := []
	for h in hands:
		var b = line_machine(h)
		if b != null and not h.get("done", false) and _line_can(h, b): taken[int(b.uid)] = true
		else: free.append(h)
	for h in free: h.erase("at"); h.erase("job")
	for h in free:
		h.erase("done"); var pk := _line_pick(taken)
		if pk.is_empty(): h.erase("pig"); h.erase("what"); h.erase("run"); continue
		var m: Dictionary = pk[1]; taken[int(m.uid)] = true; h["run"] = _line_run(String(pk[0]), m)
		h["at"] = int(m.uid); h["job"] = String(pk[0]); h["pig"] = String(pk[2])
		var e: Dictionary = next_proof(m) if pk[0] == "print" else (line_at(1)[0] if pk[0] == "cut" else {})
		h["what"] = inst_name(e.c) if not e.is_empty() else ""
	for h in hands:
		var b = line_machine(h)
		if b == null: continue
		staffed[int(b.uid)] = true
		var job := String(h.job)
		b["prog"] = float(b.get("prog", 0.0)) + dt * line_speed(h, b) * (LINE_IMBUE if job == "reprint" else 1.0) / (float(DB.BUILDINGS[b.type].rate) * float(DB.PACE.station) * float(h.get("run", 1)))
		if float(b.prog) < 1.0: continue
		b.prog = float(b.prog) - 1.0; h["done"] = true                     # one piece of work done: next tick they choose again, and may stay
		match job:
			"cut":
				for i in int(h.get("run", 1)): cut_next(b, Crew.finer(h), true)
			"print":
				for i in int(h.get("run", 1)):
					var pe := print_next(b, Crew.finer(h))
					if not pe.is_empty() and Crew.doubles(h): var tw := pe.duplicate(true); tw.c["uid"] = uid(); line().append(tw)      # 1.19.0: one more off the same plate
			"reprint":
				for i in int(h.get("run", 1)):
					var k := staff_reprint()
					if k == "" or reprint(k, 1).is_empty(): break
					var tl: Array = state.get("staff_rp", [0, 0]); tl[1 if k.begins_with("s:") else 0] = int(tl[1 if k.begins_with("s:") else 0]) + 1; state["staff_rp"] = tl; var wk: Array = state.get("staff_was", ["", 0]); var kn := Buyers.kin(k); state["staff_was"] = [kn, int(wk[1]) + 1 if String(wk[0]) == kn else 1]
			"ink": grind(b, String(h.get("pig", "")), 0.0, twice(b))
			"paper":
				if _line_paper_ok(b):
					if not thrift(b): Loads.pay(b, paper_use(b))
					add_made("paper", twice(b))
func line_doing(h: Dictionary) -> String:
	## What a hand on Card Production is doing, in a few words: "printing Leafling". "" if nothing.
	match String(h.get("job", "")):
		"paper": return "making paper"
		"ink": var pg := String(h.get("pig", "")); return "grinding %s ink" % String(DB.INK_WORD[DB.PIGMENT[pg][0]]) if DB.PIGMENT.has(pg) else "grinding ink"
		"reprint": return "picking what to print"
		"print": return "printing %d cards" % int(h.run) if int(h.get("run", 1)) > 1 else ("printing " + String(h.get("what", ""))).strip_edges()
		"cut": return "cutting %d cards" % int(h.run) if int(h.get("run", 1)) > 1 else ("cutting " + String(h.get("what", ""))).strip_edges()
	return ""
func line_why() -> String:
	## Why Card Production has nothing to do, in a few words: "out of fiber". "" when someone is at work.
	if line_hands().any(func(h): return line_doing(h) != ""): return ""
	if not line_hands().is_empty() and not line_hands().any(func(h): return Crew.paid(h)): return "not paid today"      # 1.19.0
	if not line_hands().is_empty() and not work_hours(): var off_w := Crew.off_words(true); return off_w.left(1).to_lower() + off_w.substr(1)      # 2.0.1
	var was := by_staff; by_staff = true; var why := _line_why(); by_staff = was; return why
func _line_why() -> String:
	if line_cap() == 0: return line_needs()
	if not line_machines().any(func(m): return m.get("on", true)): return "switched off"
	var presses := line_machines("press"); var mills := line_machines("ink")
	if not presses.is_empty() and not line_at(0).is_empty() and next_proof(presses[0]).is_empty():      # cards wait for an ink, and nothing loaded in a mill makes it
		var short := short_ink(presses[0])
		return "leaving the ink alone, as you asked" if short.is_empty() else "out of %s ink%s" % [String(short[0]), "" if mills.is_empty() else ". Load the Ink Mill"]
	if line_top() > 0 and line_at(0).is_empty() and paper_ready() >= 1 and staff_reprint() == "":      # nothing in the queue, so staff would choose for themselves: what stops them
		return "no card to print. Learn one at the Essence Altar" if reprint_forms().is_empty() else "enough of every card that sells"
	if paper_ready() < 1:
		if count("paper") > 0: return "leaving the paper alone, as you asked"
		var vats := line_machines("paper")
		if vats.is_empty(): return "needs a Paper Vat"
		return "out of paper. Load the Paper Vat" if vats.all(func(m): return Loads.empty(m)) else "waiting"
	if line_machines("press").is_empty(): return "needs a Card Press"
	return "waiting"
func line_status() -> String:
	## What Card Production is doing now, for the Staff screen: what the first at work is doing, or why nobody is.
	for h in line_hands():
		if line_doing(h) != "": return line_doing(h)
	return line_why()
func _line_posts() -> void:
	## A save from before 0.88.0: whoever was posted to the vat, the mill, the press or the card cutter is on Card Production now.
	for h in state.get("crew", []):
		var b = station_of(String(h.get("post", "")))
		if b != null and on_line(b): h["post"] = "line"

# ------------------------------------------------------------------ 0.88.0: restocking from the Finished Cards bin
## Whoever is at the counter can put cards from the bin on sale as they come off the line: into a Display Case or Singles Binder with room,
## or else the Bargain Bin, a card at a time. Only cards that match the filter go (rarity, and a price range on their ticket, in whole gold:
## 0 is no limit); the rest wait in the bin for you. Kept with the shop in state.restock, so whoever is playing sees and sets the same.
const RESTOCK_TIME := 2.0       # x PACE.station: seconds the clerk takes to carry one card out
const RESTOCK_PRICES := [0, 2, 5, 10, 20, 50, 100, 200, 500, 1000, 2000, 5000]
var _restock_t := 0.0
func restock() -> Dictionary:
	var r: Dictionary = state.get("restock", {})
	return {"on": bool(r.get("on", false)), "lo": int(r.get("lo", 0)), "hi": int(r.get("hi", 0)), "r": (r.get("r", [true, true, true, true, true]) as Array).duplicate()}
func set_restock(key: String, v) -> void:
	if not state.has("restock"): state["restock"] = restock()
	state.restock[key] = v
	var r := restock()
	if key == "lo" and r.hi > 0 and r.lo > r.hi: state.restock["hi"] = r.lo      # the range never turns inside out
	if key == "hi" and r.hi > 0 and r.lo > r.hi: state.restock["lo"] = r.hi
	changed.emit()
func restock_fits(c: Dictionary) -> bool:
	var r := restock(); var t := ticket(c)
	if not bool((r.r as Array)[clampi(int(c.v), 0, 4)]): return false
	return t >= int(r.lo) * 10 and (int(r.hi) <= 0 or t <= int(r.hi) * 10)
func restock_put(c: Dictionary) -> bool:
	## One card from the bin onto sale: the first case or binder with room for it (a Common or Uncommon to a Singles Binder first), or the
	## Bargain Bin if it is a spare copy. False, and it stays in the bin, if there is no room anywhere.
	if not c.get("fresh", false): return false
	c.erase("fresh")
	var cs: Array = cases().filter(func(b): return case_room(b) > 0 and case_takes(b, c))
	cs.sort_custom(func(a, b): return a.type == "singles_binder" and b.type != "singles_binder")
	for b in cs:
		if case_put(b, c): return true
	if bin_cards().size() < bin_cap() and not c.has("spell") and int(c.v) <= 1 and not c.get("worn", false) and is_spare_copy(c): c["bin"] = true; return true
	c["fresh"] = true; return false
func restock_waiting() -> Array: return fresh_cards().filter(func(c): return restock_fits(c))
func restock_step(dt: float) -> void:
	## The clerk carries matching cards out of the bin, dearest first, one at a time.
	var ck = Crew.clerk()
	if not restock().on or ck == null: _restock_t = 0.0; return
	_restock_t += dt * hand_speed(ck) * mood() * (1.0 if fed(ck) else DB.HUNGRY_PACE)
	var each := RESTOCK_TIME * float(DB.PACE.station)
	while _restock_t >= each:
		_restock_t -= each
		var pool := restock_waiting(); pool.sort_custom(func(a, b): return card_value(a) > card_value(b)); var moved := false
		for c in pool:
			if restock_put(c): moved = true; state.stats["restocked"] = int(state.stats.get("restocked", 0)) + 1; break
		if not moved: _restock_t = 0.0; break
		changed.emit()

# ------------------------------------------------------------------ staff learn their trade
func hand_level(h: Dictionary) -> int:
	## 1 to 5, by days worked at a post: the rank they have earned. The rank they hold, their title and their speed go by the promotions given (Crew.rank).
	var xp := float(h.get("xp", 0.0)); var lv := 1
	for i in range(1, DB.HAND_STEPS.size()):
		if xp >= float(DB.HAND_STEPS[i]): lv = i + 1
	return lv
func hand_title(h: Dictionary) -> String: return Crew.title(h)
func hand_speed(h: Dictionary) -> float: return Crew.speed(h)
func learn_rate() -> float:
	## Days of experience a day's work is worth. A Staff Room, where the old hands show the new ones how, adds half as much again.
	return (1.5 if has_building("townhouse") else 1.0) * (2.0 if GrandHall.has("school") else 1.0)
func thrift(b: Dictionary) -> bool: return Crew.thrift(worker_of(b))      # whether this batch costs nothing, because someone thrifty is at the bench
func twice(b: Dictionary) -> int: return 2 if (has_fit(b, "double") and rng.randf() < 0.2) or Crew.doubles(worker_of(b)) else 1      # what comes of a batch: a wider bench or Big batches make it double now and then
func staff_night() -> void:
	## A day's work is a day's learning, for everyone who had a post and was there to work it.
	var up := []
	for h in state.crew:
		if String(h.post) == "" or int(h.get("paid", 0)) < int(state.day) - 1: continue
		var before := Crew.ready(h); h["xp"] = float(h.get("xp", 0.0)) + Crew.learns(h)
		if Crew.ready(h) and not before: up.append(String(h.name))
	if up.size() == 1: news.emit("%s is ready for a promotion. Choose their upgrade on the Staff page." % up[0], "promote")
	elif not up.is_empty(): news.emit("%s are ready for a promotion. See the Staff page." % (and_list(up) if up.size() < 4 else "%d of your staff" % up.size()), "promote")

func new_hand() -> Dictionary:
	var used := []
	for h in Crew.everyone(): used.append(String(h.name))
	var look := randi() % DB.VILLAGERS.size(); var names: Array = DB.names(Looks.fem("villager_" + String(DB.VILLAGERS[look])), true).filter(func(n): return not used.has(n))
	var nm: String = String(names[randi() % names.size()]) if not names.is_empty() else "Give %d" % (state.crew.size() + 1)
	var ks: Array = DB.KNACKS.keys()
	return {"uid": uid(), "name": nm, "look": look, "hue": snappedf(randf(), 0.01), "knack": String(ks[randi() % ks.size()]), "post": "", "day": int(state.day), "ups": [], "paid": int(state.day)}

func add_hands(n: int) -> void:
	## Hands taken on for nothing: old saves that had staff before staff were people, and the tests.
	for i in n:
		var h := new_hand(); state.crew.append(h); h["post"] = best_post(h)
	assign_workers()

func hire_cost() -> int: return int(Crew.WAGES[0])      # 1.19.0: no fee, only the first day's wage

func hire() -> bool:
	if hands() >= pop_cap() or funds() < hire_cost(): return false
	Crew._pay(hire_cost()); var h := new_hand(); state.crew.append(h); h["post"] = best_post(h); assign_workers(); flag("hire"); changed.emit(); return true

func dismiss(h: Dictionary) -> void:
	state.crew.erase(h); assign_workers(); changed.emit()

var too_dear := false               # whether the last customer to look saw something they liked and could not pay for
func customer_pick(want := "", kind := "browser", isle := "", purse := -1, came := -1, who := {}) -> Dictionary:
	## The card a customer takes from the cases up to the counter, and what they offer for it: {card, price, exact, fond}, or {} if nothing suits.
	## Each kind of customer has a taste. A youngster takes a Common; a collector a Rare form or better, or a finished card; a traveler a card from one zone; a patron
	## nothing under Epic. 1.26.0: and nobody takes a card with a ticket over what they have to spend (purse, Buyers.roll; -1 for no limit).
	## 2.1.0: and they came in for a card of one rarity (came, Buyers.came; -1: whatever is dearest). Among those they take the best they can pay for, and a kind of card they
	## are fond of (who, People.fond) before the rest. With none of it in the cases, some take something else (Buyers.ELSE) and the others leave.
	## One who came in asking for a finish takes the best card that has it. "exact" means they got just what they were after, and are keener on it.
	var by := {}; var worth := {}; var exact = null; too_dear = false; var dear_v := {}
	for c in state.cards:
		if not c.get("stall", false) or c.get("held", false) or not suits(c, kind, isle): continue
		var r := Buyers.rarity(c, kind) if came >= 0 else 0; var fond: bool = not who.is_empty() and People.fond(who, c); var v := int(card_value(c) * (Buyers.FOND if fond else 1.0))
		if by.has(r) and v <= int(worth[r]) and (want == "" or not card_is(c, want)): continue      # (not as good as what they have in hand: no need to look at its ticket)
		if purse >= 0 and ticket(c) > purse: dear_v[r] = true; continue
		if passes(c): continue                                         # 1.0.2: they have seen plenty of this one lately
		if not by.has(r) or v > int(worth[r]): by[r] = c; worth[r] = v
		if want != "" and card_is(c, want) and (exact == null or v > card_value(exact)): exact = c
	var at := (0 if by.has(0) else -1) if came < 0 else Buyers.choose(by, came)
	if at < 0 and exact == null: too_dear = dear_v.has(came if came >= 0 else 0); return {}
	var pick = exact if exact != null else by[at]; pick["held"] = true; var is_fond: bool = not who.is_empty() and People.fond(who, pick)
	var liked: bool = exact != null or is_fond or kind in ["collector", "tourist", "patron", "player"]
	return {"card": pick, "price": ticket(pick), "exact": liked, "fond": is_fond}      # 2.3.0: the same price for everybody: what it is worth today (collectors and patrons used to pay up to half as much again)

func customer_also(main: Dictionary, kind := "browser", isle := "", k := 1.0, left := -1, came := -1) -> Array:
	## What else a customer takes to the counter with the card they chose: more cards from the cases that suit them, none dearer than the first, for what they have
	## left to spend (-1 for no limit). Each is at its ticket price; at the counter there is one price for all of them (lot_price).
	## 2.1.0: how many by the rarity of the first (Buyers.MORE): Commons go several at once.
	var out := []
	for chance in Buyers.MORE[Buyers.rarity(main, kind) if came >= 0 else 0]:
		if randf() > float(chance) * k and not sure_sale: break      # 0.90.0: k: 1.2 for someone who had a snack
		var one := also_one(main, kind, isle, left, came)
		if one.is_empty(): break
		out.append(one)
		if left >= 0: left -= int(one.price)
	return out
func also_one(main: Dictionary, kind := "browser", isle := "", left := -1, came := -1) -> Dictionary:
	## The dearest other card on show that suits a customer, costs no more than the one they came for and no more than they have left: {card, price}, held for them.
	## 2.1.0: no rarer than the first, and with a Rare or better in hand something smaller.
	var top := card_value(main); var best = null; var best_v := -1; var r0 := Buyers.rarity(main, kind)
	for c in state.cards:
		if not c.get("stall", false) or c.get("held", false) or not suits(c, kind, isle): continue
		var v := card_value(c); var r := Buyers.rarity(c, kind)
		if came >= 0 and (r > r0 or (r0 >= 2 and r >= r0)): continue
		if v > top or v <= best_v or (left >= 0 and ticket(c) > left) or passes(c): continue
		best = c; best_v = v
	if best == null: return {}
	best["held"] = true
	return {"card": best, "price": ticket(best)}
func note_ask(came: int, got: int) -> void:
	## 2.1.0: what people came in for today, by rarity, and how often they found it (came and got: a rarity, -1 for none).
	if came < 0: return
	var t := today()
	for k in ["asked", "found"]: if not t.has(k): t[k] = [0, 0, 0, 0, 0]
	t.asked[came] = int(t.asked[came]) + 1
	if got == came: t.found[came] = int(t.found[came]) + 1
func also_total(c: Dictionary) -> int:
	var n := 0
	for a in c.get("also", []): n += Coin.q(a.price)
	return n
func also_words(c: Dictionary) -> String:
	var names := []
	for a in c.get("also", []): names.append(String(DB.species[a.card.sp].name))
	return ", ".join(names)

var selling := false                # 0.88.0: true while a sale is rung up, so open windows that do not show sales only update the gold they show
func ring_up(card: Dictionary, price: int, kind := "browser", exact := false, by_player := false) -> void:
	## A sale over the counter. Besides the gold, it earns reputation: more for a rarer card, more for the customer who got what they came for.
	var rare: bool = int(card.v) >= 2; var rp: int = int(DB.PATRONS[kind].rep) + int(card.v) + (2 if exact else 0)
	selling = true; market_sold(card); remove_card(card); earn(price); state.stats.sold += 1; flag("sell")
	var t := today(); t.sold = int(t.sold) + 1; t.gold = int(t.gold) + price; t.best = max(int(t.best), price)
	if String(card.get("grade", "living")) == "living": rp = 1; tip("found_card", "Cards you found sell for gold. Cards your own shop made also earn it a name.")      # 1.21.0: not off your press: it says little about the shop. (Found cards had a new shop at rank 2 before it had made one)
	add_rep(int(round(rp * (1.5 if price_tier() == 0 else 1.0))))
	note("sold"); note("gold", price)
	if rare: note("rare")
	if exact: note("exact")
	if by_player: note("served")
	teach(float(DB.LEARN.serve if by_player else DB.LEARN.staff)); selling = false

# ------------------------------------------------------------------ goods: sleeves, binders, mats and sealed packs
func boosters() -> Array:
	## Sealed booster packs waiting to be sold (Packs).
	if not state.has("boosters"): state["boosters"] = []
	return state.boosters
func rack_level() -> int:
	var best := 0
	for b in state.buildings:
		if b.type == "goods_rack": best = max(best, int(b.lvl))
	return best
func goods_held(item: String) -> bool: return state.get("hold", {}).get(item, false)
func hold_goods(item: String, on: bool) -> void:
	if not state.has("hold"): state["hold"] = {}
	state.hold[item] = on; changed.emit()
func goods_count(item: String) -> int: return boosters().size() if item == "booster" else (spare_spell_ids().size() if item == "spellcard" else count(item))
func goods_stock() -> Dictionary:
	## What is on the rack to be bought: everything you hold of each kind, less the kinds you are keeping back.
	var out := {}
	for k in DB.GOODS_ORDER:
		if not goods_held(k) and goods_count(k) > 0: out[k] = goods_count(k)
	return out
func good_price(item: String, spell := 0) -> int:
	## The ticket on a sleeve, a binder, a mat (a pack's is Packs.price), or on a spare spell card, by its place in the list.
	var base: float = float(spell_value(String(Ring.SPELL_ORDER[clampi(spell, 0, Ring.SPELL_ORDER.size() - 1)]))) if item == "spellcard" else float(DB.GOODS[item].price)
	return Coin.q(base * float(DB.PRICE_TIERS[price_tier()][1]) * rank_price())
func basket_goods(kind: String, cards: int, k := 1.0) -> int:
	## How many things a customer carrying cards also takes off the Goods Rack on the way to the counter: none for most, one for some, now and then
	## two or three. Players and collectors add on most often, a better rack tempts more, and someone with a handful of cards is likelier to want sleeves.
	if rack_level() < 1 or goods_stock().is_empty(): return 0
	if rng.randf() >= (float(DB.ADD_ON.get(kind, 0.3)) * (1.0 + 0.25 * (rack_level() - 1)) + 0.08 * maxi(0, cards - 1)) * basket_k * k: return 0
	return 1 + int(rng.randf() < 0.35) + int(rng.randf() < 0.12)
var basket_k := 1.0                 # the tests turn the trip to the Goods Rack off, or make it certain
const ALSO_CARD := {"browser": 0.3, "kid": 0.2, "player": 0.35, "collector": 0.45, "tourist": 0.3, "patron": 0.4}      # of those who came in for goods, how many look in the cases too
func pick_goods(kind: String, only := false, count := -1, purse := -1) -> Array:
	## What a customer takes off the Goods Rack: [[item, price, which pack or spell], ...]. Buying a card, they may add one thing; one who came in only for goods
	## (`only`) takes one to three. Nothing they cannot pay for out of purse (-1 for no limit); for a pack they go a good deal higher.
	if rack_level() < 1: return []
	var stock := goods_stock(); var packs: Array = boosters().duplicate(); var out := []; var n := 0
	if count >= 0: n = count
	elif only: n = 1 + int(rng.randf() < 0.5) + int(rng.randf() < 0.2)
	elif rng.randf() < float(DB.ADD_ON.get(kind, 0.3)) * (1.0 + 0.25 * (rack_level() - 1)): n = 1
	if purse >= 0 and stock.has("booster"): packs = packs.filter(func(p): return Packs.price(p) <= purse / rank_worth() * Buyers.PACK_MORE); stock["booster"] = packs.size()
	for i in n:
		var pool := []
		for k in stock:
			if int(stock[k]) > 0 and (purse < 0 or k == "booster" or good_price(String(k)) <= maxi(purse, Buyers.LEAST)):
				for w in int(DB.GOODS[k].like.get(kind, 2)): pool.append(k)
		if pool.is_empty(): break
		var it: String = pool[rng.randi() % pool.size()]; stock[it] = int(stock[it]) - 1
		if it == "booster": var p: Dictionary = packs.pop_at(rng.randi() % packs.size()); out.append([it, Packs.price(p), int(p.uid)]); continue
		var pv := 0
		if it == "spellcard":                                              # one of your spare spell or utility cards: which one, by its place in the list
			var spare: Array = spare_spell_ids().filter(func(q): return not out.any(func(o): return String(o[0]) == "spellcard" and int(o[2]) == Ring.SPELL_ORDER.find(q)))
			if spare.is_empty(): continue
			pv = Ring.SPELL_ORDER.find(spare[rng.randi() % spare.size()])
		out.append([it, good_price(it, pv), pv])
	return out
func goods_total(list: Array) -> int:
	var n := 0
	for g in list: n += Coin.q(g[1])
	return n
func goods_words(list: Array) -> String:
	var parts := []
	for g in list: parts.append(String(Ring.SPELLS[Ring.SPELL_ORDER[int(g[2])]].name) + " card" if String(g[0]) == "spellcard" else String(DB.GOODS_NAME[g[0]]))
	return ", ".join(parts)
func sell_goods(list: Array, by_player := false, k := 1.0) -> int:
	## Rings goods through. Anything that has gone since they picked it up is left off the bill. Returns the gold taken. k: what the clerk makes of the prices.
	var total := 0; var n := 0
	for g in list:
		var it := String(g[0])
		if it == "booster":
			var p := Packs.by_uid(int(g[2]))
			if p.is_empty(): continue
			Packs.sold(p)
		elif it == "spellcard":
			var sid: String = Ring.SPELL_ORDER[int(g[2])]
			if spell_spares(sid) < 1: continue
			spells()[sid] = spell_count(sid) - 1
		elif count(it) < 1: continue
		else: state.items[it] = count(it) - 1
		total += Coin.q(float(g[1]) * k); n += 1
	if n == 0: return 0
	earn(total); state.stats["goods"] = int(state.stats.get("goods", 0)) + n
	var t := today(); t.gold = int(t.gold) + total; t["goods"] = int(t.get("goods", 0)) + n; t.best = max(int(t.best), total)
	add_rep(n); note("goods", n); note("gold", total)
	if by_player: note("served")
	teach(float(DB.LEARN.serve if by_player else DB.LEARN.staff) * 0.5)
	return total
func in_deck(card: Dictionary) -> bool:
	if card.has("spell"):                                              # the deck holds a spell by its name: the copy that is "the one in the deck" carries this player's mark
		if not (state.player.get("spell_deck", []) as Array).has(String(card.spell)) or _busy(card): return false
		return String(card.get("decked", "")) == who()
	return state.player.deck.any(func(u): return int(u) == int(card.uid))

# ------------------------------------------------------------------ services: buying in, restoring, mail order, auctions
const WORN := 0.45
# ------------------------------------------------------------------ the road across each island
func route_steps(b: String) -> Array:
	## The three things an island asks of you, in order, as [what, done]: land, beat the folk's leader in the last hall of their dungeon, beat the boss behind the gate.
	if not DB.ISLE_BOSS.has(b): return []
	if not has_dungeon(b): return [["Reach %s" % String(DB.BIOME[b].name), bool(town(b).found)], ["Beat %s in its arena (optional)" % String(DB.ISLE_BOSS_NAME[b]), (state.get("routes", []) as Array).has(b)]]      # 0.68.0
	return [["Reach %s" % String(DB.BIOME[b].name), bool(town(b).found)], ["Beat %s in %s" % [String(DB.species[zone_foe(b, "f3")].name), String(DB.DUNGEON[b].name)], state.poi.has("lead_" + b)], ["Beat %s behind the gate" % String(DB.ISLE_BOSS_NAME[b]), (state.get("routes", []) as Array).has(b)]]
func route_done(b: String) -> int:
	var n := 0
	for s in route_steps(b):
		if s[1]: n += 1
	return n

# ------------------------------------------------------------------ fittings and grand projects
func has_fit(b: Dictionary, id: String) -> bool: return (b.get("fit", []) as Array).has(id)
func can_fit(b: Dictionary) -> bool: return String(DB.BUILDINGS[b.type].kind) in DB.FIT_KINDS
func buy_fit(b: Dictionary, id: String) -> bool:
	if not DB.FITTINGS.has(id) or not can_fit(b) or has_fit(b, id) or not pay(DB.FITTINGS[id][2]): return false
	var f: Array = b.get("fit", []); f.append(id); b["fit"] = f; changed.emit(); return true
func buy_case_lights(b: Dictionary) -> bool:
	if b.type != "market_stall" or b.get("lights", false) or not pay(DB.CASE_LIGHTS): return false
	b["lights"] = true; changed.emit(); return true
func project(id: String) -> bool: return (state.get("projects", []) as Array).has(id)
func next_project() -> Array:
	## The grand project you are saving for now, or [] when all are built.
	for p in DB.PROJECTS:
		if not project(String(p[0])): return p
	return []
func buy_project() -> bool:
	var p := next_project()
	if p.is_empty() or not pay({"gold": int(p[2])}): return false
	var done: Array = state.get("projects", []); done.append(String(p[0])); state["projects"] = done; add_rep(40); state.stats["projects"] = done.size(); changed.emit(); return true
func card_premium(c: Dictionary) -> float:
	## What the shop itself adds to a card's ticket: the charter, the strongroom for the rarer cards, and the lights in its case.
	var m := (1.12 if project("charter") else 1.0) * (1.10 if project("vault") and int(c.v) >= 2 else 1.0)
	if c.get("stall", false) and c.has("case"):
		for b in state.buildings:
			if int(b.uid) == int(c.case) and b.get("lights", false): m *= 1.08; break
	return m

# ------------------------------------------------------------------ display cases
func cases() -> Array: return state.buildings.filter(func(b): return b.type in ["market_stall", "singles_binder"])
func case_cap_at(b: Dictionary, lvl: int) -> int: return int((DB.BINDER_CAP if b.type == "singles_binder" else DB.CASE_CAP)[clampi(lvl, 1, 3) - 1])
func case_cap(b: Dictionary) -> int: return case_cap_at(b, int(b.get("lvl", 1)))
func case_takes(b: Dictionary, c: Dictionary) -> bool:
	## A Display Case takes any card. A Singles Binder takes Commons and Uncommons.
	return b.type != "singles_binder" or int(c.v) <= 1
func case_cards(b: Dictionary) -> Array:
	## What is in one case, dearest first.
	var out: Array = state.cards.filter(func(c): return c.get("stall", false) and int(c.get("case", 0)) == int(b.uid))
	out.sort_custom(func(x, y): return card_value(x) > card_value(y)); return out
func case_room(b: Dictionary) -> int: return max(0, case_cap(b) - case_cards(b).size())
func ticket(c: Dictionary) -> int:
	## The price on a card's ticket in the case: what an ordinary customer pays today.
	return Coin.q(float(card_value(c)) * demand_of(c) * shop_mult() * float(DB.PRICE_TIERS[price_tier()][1]) * rank_price() * set_bonus(c) * card_premium(c) * feature_bonus(c))
func binder() -> Array:
	## Every card with no job, that could go in a case.
	return state.cards.filter(func(c): return card_free(c))
func busy_cards() -> int: return state.cards.size() - binder().size() - state.cards.filter(func(c): return c.get("stall", false)).size()
func case_put(b: Dictionary, c: Dictionary) -> bool:
	if not card_free(c) or case_room(b) <= 0 or not case_takes(b, c): return false
	c["stall"] = true; c["case"] = int(b.uid); flag("case")
	if not state.get("shop_open", false) and not shut_today(): tip("sign", "Your card is for sale. The shop opens at %s." % clock_text(DB.SHOP_OPEN))      # 1.10.1: what comes next
	return true
func case_take(c: Dictionary) -> void:
	if c.get("held", false): return                                    # a customer is carrying it to the counter
	c["stall"] = false; c.erase("case")
func is_spare_copy(c: Dictionary) -> bool:
	## True if you would still hold another copy, off sale, after this one went in a case.
	if c.has("spell"): return spell_free(String(c.spell)) >= 2
	return state.cards.filter(func(o): return not o.has("spell") and o.sp == c.sp and int(o.v) == int(c.v) and not o.get("stall", false)).size() >= 2
func case_fill(b: Dictionary, how: String) -> int:
	## Fills the empty places of a case: "mix" with cards for every budget (Buyers.mix); "dupes" with spare copies only, cheapest first; "cheap" with the cheapest
	## cards; "best" with the dearest.
	var n := 0
	if how == "mix":
		for c in Buyers.mix(binder().filter(func(c): return case_takes(b, c) and not c.get("worn", false)), case_room(b)): n += int(case_put(b, c))
		return n
	while case_room(b) > 0:
		var pool: Array = binder().filter(func(c): return case_takes(b, c) and not c.get("worn", false))      # 0.89.0: a worn card waits for the restoration bench; a case kept full used to take it first, being the cheapest
		if how == "dupes": pool = pool.filter(func(c): return is_spare_copy(c))
		if pool.is_empty(): break
		pool.sort_custom(func(x, y): return card_value(x) > card_value(y) if how == "best" else card_value(x) < card_value(y))
		if not case_put(b, pool[0]): break
		n += 1
	return n
func case_refill() -> void:
	## After a sale: every case with a standing order to stay full takes what it may from the binder.
	for b in cases():
		var how := String(b.get("refill", "off"))
		if how != "off": case_fill(b, how)
func cases_tidy() -> void:
	## Every card on sale sits in a case that exists and has room for it. Cards put out the old way are shared round; what does not fit goes back in the binder.
	var cs: Array = cases(); var ids := {}; var held := {}
	for b in cs: ids[int(b.uid)] = b; held[int(b.uid)] = 0
	var loose := []
	for c in state.cards:
		if c.get("worn", false) and c.get("stall", false) and not c.get("held", false): c["stall"] = false      # 0.89.0: worn cards a full case took are given back to the bench
		if not c.get("stall", false): c.erase("case"); continue
		var id := int(c.get("case", 0))
		if ids.has(id) and int(held[id]) < case_cap(ids[id]) and case_takes(ids[id], c): held[id] = int(held[id]) + 1
		else: loose.append(c)
	loose.sort_custom(func(x, y): return card_value(x) > card_value(y))
	for c in loose:
		var put := false
		for b in cs:
			if int(held[int(b.uid)]) < case_cap(b) and case_takes(b, c): c["case"] = int(b.uid); held[int(b.uid)] = int(held[int(b.uid)]) + 1; put = true; break
		if not put and not c.get("held", false): c["stall"] = false; c.erase("case")

# ------------------------------------------------------------------ more of the shop floor: the bin, snacks, the featured element, trade-ins, the vending machine
func bin_cap() -> int:
	var n := 0
	for b in state.buildings:
		if b.type == "bargain_bin": n += int(DB.BIN_CAP[clampi(int(b.get("lvl", 1)), 1, 3) - 1])
	return n
func bin_cards() -> Array:
	var out: Array = state.cards.filter(func(c): return c.get("bin", false))
	out.sort_custom(func(x, y): return card_value(x) < card_value(y)); return out
func bin_price(c: Dictionary) -> int: return Coin.q(float(ticket(c)) * float(DB.BIN_PRICE))
func bin_tidy() -> void:
	## No more in the bin than it holds: if a bin was taken away, the dearest cards go back to the collection.
	var inside := bin_cards()
	while inside.size() > bin_cap(): inside.pop_back().erase("bin")
func bin_fill() -> int:
	## Fills the bin with spare Commons and Uncommons, cheapest first. You keep one of each.
	var n := 0
	while bin_cards().size() < bin_cap():
		var pool: Array = binder().filter(func(c): return not c.has("spell") and int(c.v) <= 1 and not c.get("worn", false) and state.cards.filter(func(o): return o.sp == c.sp and int(o.v) == int(c.v) and card_free(o)).size() >= 2)
		if pool.is_empty(): break
		pool.sort_custom(func(x, y): return card_value(x) < card_value(y)); pool[0]["bin"] = true; n += 1
	if n > 0: changed.emit()
	return n
func bin_empty() -> void:
	for c in bin_cards(): c.erase("bin")
	changed.emit()
func bin_sale(kind: String) -> int:
	## A customer who found nothing in the cases takes a card from the bin and leaves the money. Returns the gold, or 0 if they would not.
	if bin_cap() <= 0 or not DB.BIN_BUYERS.has(kind): return 0
	var inside := bin_cards()
	if inside.is_empty(): return 0
	var c: Dictionary = inside[rng.randi() % inside.size()]; var price := bin_price(c)
	selling = true; market_sold(c); remove_card(c); earn(price); state.stats.sold += 1; state.stats["bin"] = int(state.stats.get("bin", 0)) + 1; flag("sell")
	var t := today(); t.sold = int(t.sold) + 1; t.gold = int(t.gold) + price; t["bin"] = int(t.get("bin", 0)) + 1
	add_rep(1); note("sold"); note("gold", price); selling = false; return price

func snack_level() -> int: return best_level("snack_bar")
func snack_price() -> int: return int(DB.SNACK_PRICE[clampi(snack_level(), 1, 3) - 1]) if snack_level() > 0 else 0
func snack_keep() -> int: return clampi(int(state.get("snack_keep", 10)), 0, 60)
func snacks_on() -> bool: return snack_level() > 0 and not bool(state.get("snacks_off", false))
func snack_ready() -> bool: return snacks_on() and count("food") > snack_keep()
func bin_ready(kind: String) -> bool: return bin_cap() > 0 and DB.BIN_BUYERS.has(kind) and not bin_cards().is_empty()
func snack_sale() -> int:
	## A customer joining the line buys a snack, if there is food to spare beyond what is kept back for the staff. Returns the gold, or 0.
	if not snacks_on() or count("food") <= snack_keep(): return 0
	state.items["food"] = count("food") - 1; var price := snack_price(); earn(price)
	var t := today(); t.gold = int(t.gold) + price; t["snacks"] = int(t.get("snacks", 0)) + 1; state.stats["snacks"] = int(state.stats.get("snacks", 0)) + 1; note("gold", price); return price

func feature() -> String:
	## The element the Deck Table features, or "" with no table.
	if best_level("deck_table") < 1: return ""
	var e := String(state.get("feature", "")); return e if DB.ELEMENT.has(e) else ""
func feature_gain() -> float: return float(DB.FEATURE_GAIN[clampi(best_level("deck_table"), 1, 3) - 1]) if best_level("deck_table") > 0 else 0.0
func feature_bonus(c: Dictionary) -> float:
	var e := feature(); return 1.0 + feature_gain() if e != "" and String(DB.species[c.sp].element) == e else 1.0
func feature_extra(e: String) -> int:
	## 1.18.0: how much more the cards of an element now on sale fetch together while it is featured.
	var t := 0.0
	for c in state.cards: if c.get("stall", false) and c.has("sp") and String(DB.species[c.sp].element) == e: t += float(ticket(c)) / feature_bonus(c)
	return Coin.q(t * feature_gain())
func feature_why() -> String:
	if best_level("deck_table") < 1: return "Needs a Deck Table."
	return "Already changed today." if int(state.get("feature_day", -1)) == int(state.day) and feature() != "" else ""
func set_feature(e: String) -> bool:
	if not DB.ELEMENT.has(e) or e == feature() or feature_why() != "": return false
	state["feature"] = e; state["feature_day"] = int(state.day); changed.emit(); return true
func feature_count(e: String) -> int: return state.cards.filter(func(c): return c.get("stall", false) and String(DB.species[c.sp].element) == e).size()

func trade_ins() -> Array:
	## Cards customers want to sell at the Trade-in Counter today: [{uid, card, ask, isle}]. In good condition, and some from the next island along.
	if best_level("trade_counter") < 1: return []
	if int(state.get("tradein_day", -1)) != int(state.day) and not weekend():
		state["tradein_day"] = int(state.day); state["tradeins"] = []
		var r := RandomNumberGenerator.new(); r.seed = hash([state.seed, state.day, "tradeins"]); var keep := rng; rng = r; var isles: Array = isles_seen().duplicate()
		for b in isle_order():
			if not isles.has(b): isles.append(b); break                    # one island further than you have been
		for i in 1 + best_level("trade_counter"):
			var isle: String = isles[r.randi() % isles.size()]; var inst := make_inst(roll_species(isle), max(1, level_of(isle)), 1.4)
			var card := {"uid": uid(), "sp": inst.sp, "v": int(inst.v), "mods": [], "lvl": int(inst.lvl), "grade": "essence", "gen": 0, "stall": false, "show": false, "bond": 0, "bonus": 1.0, "mint": false, "art": r.randi() % 100000}
			state.tradeins.append({"uid": uid(), "card": card, "ask": Coin.q(card_value(card) * r.randf_range(float(DB.TRADE_IN[0]), float(DB.TRADE_IN[1]))), "isle": isle})
		rng = keep
	return state.tradeins
func buy_trade_in(o: Dictionary) -> bool:
	if not state.get("tradeins", []).has(o) or funds() < Coin.q(int(o.ask)): return false
	_take(Coin.q(o.ask)); state.cards.append(o.card); state.tradeins.erase(o); mark_seen(o.card.sp, int(o.card.v)); mark_owned(o.card.sp)
	state.stats["bought"] = int(state.stats.get("bought", 0)) + 1; changed.emit(); return true

func vend_cap() -> int:
	var n := 0
	for b in state.buildings:
		if b.type == "vending_machine" and not b.get("off", false): n += int(DB.VEND_NIGHT) * int(b.get("lvl", 1))
	return n
func vending_night() -> Array:
	## What the Vending Machines sold while the shop was shut: [packs, gold]. The dearest packs go first.
	var n := 0; var gold := 0
	while n < vend_cap() and not boosters().is_empty():
		var p: Dictionary = Packs.dearest()[0]; gold += Packs.price(p); Packs.sold(p); n += 1
	state["vend_last"] = [n, gold]
	if n > 0: earn(gold); state.stats["goods"] = int(state.stats.get("goods", 0)) + n; state.stats["vended"] = int(state.stats.get("vended", 0)) + n
	return [n, gold]

func card_free(c: Dictionary) -> bool:
	## A card with no job: not in a case, the gallery, the window or the cellar, not up for auction, not in your deck or a customer's hands.
	return not (String(c.get("decked", "")) != "" or c.get("fresh", false) or c.get("stall", false) or c.get("show", false) or c.get("held", false) or c.get("lot", false) or c.get("win", false) or c.get("cellar", false) or c.get("bin", false) or in_deck(c))
func best_level(type: String) -> int:
	var best := 0
	for b in state.buildings:
		if b.type == type: best = max(best, int(b.lvl))
	return best
func isles_seen() -> Array:
	var seen: Array = DB.BIOMES.filter(func(b): return town(b).found)
	return seen if not seen.is_empty() else [String(state.start_biome)]
# ------------------------------------------------------------------ 0.90.0: repairs. Customers bring a worn card to the counter and leave it with you. You
# restore it, mail it back, and a day after it is mailed they come in and pay the fee agreed. The card is never yours: it is kept in its order,
# not with your cards, so no case, bin, deck, binder, parcel or auction can ever take it.
const REPAIR_SHARE := 0.35                  # the fee: this share of what the card is worth restored, agreed when it is left
const REPAIR_GRADE := [0.8, 1.0, 1.25]      # rough, good and great (mint) work
const REPAIR_DAYS := 3                      # days to have it in the mail before it is late
const REPAIR_LATE := 0.2                    # the fee loses this share for each day late
const REPAIR_FLOOR := 0.4                   # but never more than this much of it
func repairs() -> Array:
	## Open repair orders: [{uid, who, name, kind, look, hue, card, fee, day, due, stage, grade, sent, back}]. stage: "in" (to restore), "done" (to mail back), "sent".
	if not state.has("repairs"): state["repairs"] = []
	return state.repairs
func repair_of(card: Dictionary) -> Dictionary:
	## The order a card was left in, or {} for a card of your own.
	for o in repairs():
		if int(o.card.uid) == int(card.get("uid", -1)): return o
	return {}
func repair_by(id: int) -> Dictionary:
	for o in repairs():
		if int(o.uid) == id: return o
	return {}
func repair_cap() -> int: return 2 + best_level("restoration_table") + 2 * best_level("appraisal_desk")      # open orders at once
func drop_quota() -> int: return 1 + rep_rank() / 4 + best_level("appraisal_desk")                            # drop-offs a day: more for a better-known shop
func drop_ready() -> bool:
	## Whether a customer may come in today with a card to leave: there must be a Restoration Table, and room for the order.
	return best_level("restoration_table") >= 1 and repairs().size() < repair_cap() and int(today().get("drops", 0)) < drop_quota()
func drop_chance() -> float: return clampf(1.5 * float(drop_quota()) / maxf(1.0, customers_per_day()), 0.05, 0.5)      # of those who come in: spread over the day
func drop_offer() -> Dictionary:
	## The card a customer brings in, worn, with the fee and the day it is due: {card, fee, due}.
	## Nobody brings in a card not worth the bother: the best of three, and never a common.
	var isles := isles_seen(); var card := {}
	for i in 3:
		var isle: String = isles[randi() % isles.size()]; var inst := make_inst(roll_species(isle), max(1, level_of(isle)), 1.8)
		var c := {"uid": 0, "sp": inst.sp, "v": maxi(1, int(inst.v)), "mods": [], "lvl": int(inst.lvl), "grade": "essence", "gen": 0, "stall": false, "show": false, "bond": 0, "bonus": 1.0, "mint": false, "art": randi() % 100000, "worn": true}
		if card.is_empty() or card_value(c) > card_value(card): card = c
	card["uid"] = uid()
	return {"card": card, "fee": maxi(20, Coin.q(full_value(card) * REPAIR_SHARE)), "due": due_in(REPAIR_DAYS)}
func take_repair(who: Dictionary, kind: String, offer: Dictionary) -> Dictionary:
	## The card is handed over at the counter: it becomes an order.
	var o := {"uid": uid(), "who": int(who.get("id", 0)), "name": String(who.get("name", "A customer")), "kind": kind, "look": int(who.get("look", 0)), "hue": float(who.get("hue", 0.0)),
		"card": offer.card, "fee": int(offer.fee), "day": int(state.day), "due": int(offer.due), "stage": "in"}
	repairs().append(o); changed.emit(); return o
func repair_late(o: Dictionary) -> int: return open_days(int(o.due), int(o.sent) if o.has("sent") else int(state.day))      # working days past the due day it went in the mail (or, unsent, today)
func repair_fee(o: Dictionary) -> int:
	## What they pay: the fee agreed, more for great work and less for rough, and less again for every day it was late.
	var g := clampi(int(o.get("grade", 1)), 0, 2)
	return Coin.q(float(o.fee) * float(REPAIR_GRADE[g]) * maxf(REPAIR_FLOOR, 1.0 - REPAIR_LATE * float(repair_late(o))))
func to_restore() -> Array:
	## The cards waiting at the Restoration Table, in the order a worker takes them: customers' cards first, soonest due, then your own worn cards.
	var mine: Array = repairs().filter(func(o): return String(o.stage) == "in"); mine.sort_custom(func(a, b): return int(a.due) < int(b.due))
	return mine.map(func(o): return o.card) + worn_cards()
func card_any(id: int) -> Dictionary:
	## A card by its number: one of yours, or one left for repair.
	for c in state.cards:
		if int(c.uid) == id: return c
	for o in repairs():
		if int(o.card.uid) == id: return o.card
	return {}
func mail_repair(o: Dictionary) -> bool:
	## A restored card goes back to its owner in the post. They come in to pay a day later.
	if not repairs().has(o) or String(o.stage) != "done": return false
	o["stage"] = "sent"; o["sent"] = int(state.day); o["back"] = int(state.day) + 1; changed.emit(); return true
func repairs_ready() -> Array: return repairs().filter(func(o): return String(o.stage) == "done")
func pickups_due() -> Array: return repairs().filter(func(o): return String(o.stage) == "sent" and int(state.day) >= int(o.get("back", 0)))
func pay_repair(o: Dictionary, by_player: bool) -> int:
	## They pay at the counter, and the order is closed. Late work costs you some of their goodwill as well as the fee.
	if not repairs().has(o) or String(o.stage) != "sent": return 0
	var fee := repair_fee(o); var late := repair_late(o); var who := regular_by(int(o.who))
	earn(fee); repairs().erase(o); state.stats["repairs"] = int(state.stats.get("repairs", 0)) + 1
	var t := today(); t.gold = int(t.gold) + fee; note("gold", fee)
	if late > 0: loyal_add(who, "left"); add_rep(-mini(6, 2 * late))
	else: loyal_add(who, "sale" if by_player else "clerk"); add_rep(2 + clampi(int(o.get("grade", 1)), 0, 2))
	changed.emit(); return fee
func repair_step() -> void:
	## While nobody is in the shop, the clerk takes the money from owners who come in to pay for their repairs.
	if at_shop or Net.client() or not clerk() or not state.get("shop_open", false) or not shop_hours(): return
	for o in pickups_due().duplicate(): pay_repair(o, false)
func regular_by(id: int) -> Dictionary:
	for r in regulars():
		if int(r.get("id", -1)) == id: return r
	return {}
func _no_offers() -> void:
	## 0.90.0: nobody sells worn cards at the Appraisal Desk any more. Worn cards already bought stay yours, to restore and sell as before.
	state.erase("offers"); state.erase("offer_day")
func full_value(card: Dictionary) -> int:
	## What a worn card will be worth once it is restored.
	if not card.get("worn", false): return card_value(card)
	return int(round(card_value(card) / WORN))
var restoring := -1             # 0.88.0: the card on your own restoration bench just now, which a worker leaves alone (2.0.1: -20 and under: a damaged one out of the ground)
func restore_cost() -> Dictionary: return {"gel": 1, "paper": 1}
func worn_cards() -> Array:
	var out: Array = state.cards.filter(func(c): return c.get("worn", false) and card_free(c))
	out.sort_custom(func(a, b): return card_value(a) > card_value(b)); return out
func restore_card(c: Dictionary, grade := 1, table := {}) -> bool:
	## Restores a card at a Restoration Table, with the gel and paper loaded in it. grade: how well it was done (0 rough, 1 good, 2 great). A customer's card is then ready to mail back; one of yours goes to the Finished Cards bin.
	if not c.get("worn", false) or not Loads.can(table, restore_cost()): return false
	var o := repair_of(c)
	Loads.pay(table, restore_cost()); c.erase("worn"); c.erase("half"); note("restore"); state.stats["restored"] = int(state.stats.get("restored", 0)) + 1
	if o.is_empty(): c["fresh"] = true
	else: o["stage"] = "done"; o["grade"] = clampi(grade, 0, 2); c["mint"] = grade >= 2      # 0.90.0
	changed.emit(); return true

func restore_old(table: Dictionary, grade := 1, real := {}) -> Dictionary:
	## A damaged card is restored: it is whatever card it was, and yours. (real: the one on your bench; without it a worker does the next one, or another while you have that in hand.)
	## It does not teach you to print it.
	if count("old_card") < 1 or not Loads.can(table, restore_cost()): return {}
	if real.is_empty(): real = Foil.old() if Foil.old_in_hand() else Foil.next_old()
	real = real.duplicate(); real.erase("half")
	var nx = state.player.get("old_next"); if nx is Dictionary and int(nx.get("no", -1)) == int(real.get("no", -2)): state.player.erase("old_next")
	Loads.pay(table, restore_cost()); state.items["old_card"] = count("old_card") - 1; note("restore"); state.stats["restored"] = int(state.stats.get("restored", 0)) + 1
	var c := make_card(real, "essence"); c["mint"] = grade >= 2; flag("restore"); changed.emit(); return c

func mail_orders() -> Array:
	## Bulk orders that came by blimp: [{uid, who, kind, key, n, due}]. kind "isle" wants cards from one island, "rarity" cards of one rarity.
	## New ones arrive each morning, and each stands for three days.
	if best_level("mail_desk") < 1: return []
	if not state.has("mail"): state["mail"] = []
	if int(state.get("mail_day", -1)) != int(state.day) and not weekend():      # 2.1.0: no mail on a weekend
		state["mail_day"] = int(state.day); state.mail = state.mail.filter(func(o): return int(o.due) >= int(state.day))
		var r := RandomNumberGenerator.new(); r.seed = hash([state.seed, state.day, "mail"]); var isles := isles_seen()
		while state.mail.size() < 2 + best_level("mail_desk"):
			var by_isle := r.randf() < 0.5; var rar = [0, 0, 0, 1, 1, 2][r.randi() % 6]
			state.mail.append({"uid": uid(), "who": DB.ORDER_NAMES[r.randi() % DB.ORDER_NAMES.size()], "kind": "isle" if by_isle else "rarity", "key": String(isles[r.randi() % isles.size()]) if by_isle else str(rar),
				"n": r.randi_range(3, 6) if (by_isle or rar < 2) else r.randi_range(2, 3), "due": due_in(2), "tip": snappedf(r.randf_range(float(ORDER_TIP[0]), float(ORDER_TIP[1])), 0.01)})
	return state.mail
func mail_words(o: Dictionary) -> String:
	return "%s from %s" % [DB.n(int(o.n), "card"), String(DB.BIOME[o.key].name)] if o.kind == "isle" else DB.n(int(o.n), String(DB.RARITY[int(o.key)]) + " card")
func mail_match(o: Dictionary, dupes_only := false) -> Array:
	## The cards that could go in this parcel, cheapest first: spare, sound, and of the kind asked for.
	var all: Array = state.cards.duplicate(); all.sort_custom(func(a, b): return card_value(a) > card_value(b)); var out := []; var seen := {}
	for c in all:
		if not card_free(c) or c.get("worn", false): continue
		if (o.kind == "isle" and String(DB.species[c.sp].biome) != String(o.key)) or (o.kind == "rarity" and int(c.v) != int(o.key)): continue
		var key := "%s:%d" % [c.sp, int(c.v)]
		if dupes_only and not seen.has(key): seen[key] = true; continue
		out.append(c)
	out.reverse(); return out
func mail_split(o: Dictionary, cards: Array) -> Array:
	## 1.0.2: a blimp order pays the market price of every card in the parcel, and a tip on top: [market, tip]. The Blimp Berth adds a quarter to the tip.
	var v := 0
	for c in cards.slice(0, int(o.n)): v += market_price(c)
	var t := tip_share(o) + (0.25 if project("berth") else 0.0)
	return [v, maxi(Coin.q(5 * int(o.n)), Coin.q(float(v) * t))]
func mail_pay(o: Dictionary, cards: Array) -> int: var sp := mail_split(o, cards); return int(sp[0]) + int(sp[1])
func send_mail(o: Dictionary, dupes_only := false) -> int:
	## Parcels the cheapest cards that fit and sends them. Returns the gold paid, or 0 if you cannot spare enough.
	var m := mail_match(o, dupes_only)
	if not state.get("mail", []).has(o) or m.size() < int(o.n): return 0
	var pay_out := mail_pay(o, m)
	for c in m.slice(0, int(o.n)): market_sold(c, 0.5); remove_card(c)
	state.mail.erase(o); _wrote(String(o.who)); earn(pay_out); add_rep(2 * int(o.n)); state.stats["mail"] = int(state.stats.get("mail", 0)) + 1; state.stats.sold += int(o.n)
	toast.emit("Sent by blimp to %s: %s, for %s gold." % [String(o.who), mail_words(o), Coin.s(pay_out)], "gold"); changed.emit(); return pay_out

func lots() -> Array: return state.cards.filter(func(c): return c.get("lot", false))
func lot_cap() -> int:
	var n := 0
	for b in state.buildings:
		if b.type == "auction_block": n += int(b.lvl)
	return n
const LOT_PAYS := [0.9, 1.5]       # what the bidders give for a lot, as a share of its market price
const LOT_WAR := [0.12, 1.6]       # how often two of them refuse to give way, and what that does to the price
func lot_keen() -> float: return minf(0.4, prosperity() / 500.0) + 0.03 * rep_rank()      # a better-known, better-furnished shop draws keener bidding: added to the share
func lot_range(c: Dictionary) -> Array:
	## 1.18.0: what a card can sell for at tonight's auction: [the least, the most, the most after a bidding war]. It is settled in the morning, at that day's demand.
	var k := mkey(c); var base := float(card_value(c)) * maxf(DEMAND_FLOOR, trend(k, int(state.day) + 1) / (1.0 + glut_of(k))); var hi: float = base * (float(LOT_PAYS[1]) + lot_keen()); var most := float(lot_most(c))
	return [int(minf(base * (float(LOT_PAYS[0]) + lot_keen()), most * 0.8)), int(minf(hi, most)), int(minf(hi * float(LOT_WAR[1]), most * 1.15))]
func lot_most(c: Dictionary) -> int:
	## 1.26.0: what the person who will bid highest on a lot has to spend: the richest is after tonight's best lot, the next after the second.
	return Buyers.bidder(lots().filter(func(o): return not is_same(o, c) and card_value(o) > card_value(c)).size())
func lot_hour(h := -1.0) -> float: return fposmod((hour() if h < 0.0 else h) - DB.DAY_START, 24.0)      # hours since 6 am: the auction's day runs from morning to morning
func lot_bids(c: Dictionary) -> Array:
	## 1.18.0: the bids made on a lot so far today: [[hours since 6 am, gold, who bid (one of your regulars, or {})]]. They climb through the shop's hours toward the least it
	## can sell for, so they never give the night's price away. Worked out from the day and the card: everyone who looks sees the same.
	if not c.get("lot", false): return []
	var r := RandomNumberGenerator.new(); r.seed = hash([state.seed, state.day, int(c.uid), "bids"]); var from := float(c.get("lot_h", 0.0)); var shut := maxf(DB.NIGHT - DB.DAY_START - 0.4, from + 1.0); var floor_: int = lot_range(c)[0]; var now := lot_hour(); var out := []
	var keen: Array = regulars().filter(func(q): return String(q.kind) in ["collector", "patron", "player"])
	for i in 8:
		var at := lerpf(from + 0.2, shut, (float(i) + r.randf()) / 8.0); var gold := Coin.down(float(floor_) * lerpf(0.4, 1.0, pow(float(i + 1) / 8.0, 0.7))); var who: Dictionary = keen[r.randi() % keen.size()] if not keen.is_empty() else {}
		if at <= now and gold > 0: out.append([at, gold, who])
	return out
func auction_night() -> void:
	## Overnight the bidders settle every lot. A lot usually goes for a little over its worth; a better-known, better-furnished shop
	## draws keener bidding, and now and then two bidders refuse to give way.
	var res := []; var r := RandomNumberGenerator.new(); r.seed = hash([state.seed, state.day, "auction"]); var past: Array = state.get("auction_log", []); var most := {}
	for c in lots(): most[int(c.uid)] = lot_most(c)
	for c in lots():
		var mult := r.randf_range(float(LOT_PAYS[0]), float(LOT_PAYS[1])) + lot_keen(); var war := r.randf() < float(LOT_WAR[0])
		if war: mult *= float(LOT_WAR[1])
		var price := int(minf(card_value(c) * demand_of(c) * mult, float(most[int(c.uid)]) * (1.15 if war else r.randf_range(0.8, 1.0)))); var nm := "%s %s" % [String(DB.RARITY[int(c.v)]), inst_name(c) if c.has("spell") else String(DB.species[c.sp].name)]
		past.push_front({"uid": uid(), "nm": nm, "gold": price, "x": snappedf(mult, 0.1), "war": war, "day": int(state.day) - 1, "sp": String(c.get("sp", "")), "v": int(c.v)})      # 1.18.0: the last few, for the Auction Block's page
		market_sold(c); remove_card(c); earn(price); add_rep(3 + int(c.v)); state.stats["auctions"] = int(state.stats.get("auctions", 0)) + 1; state.stats.sold += 1
		res.append([nm, price, snappedf(mult, 0.1), war])
		toast.emit("Auction: %s sold for %s gold%s." % [nm, Coin.s(price), ", after a bidding war" if war else ""], "gold")
	if not res.is_empty(): state["auction_last"] = res; state["auction_log"] = past.slice(0, 6)

func event_on() -> bool: return int(state.get("event_day", -99)) == int(state.day)
func _patron_w(k: String) -> float: return float(DB.PATRONS[k].w) * (4.0 if (k == "player" and event_on()) else 1.0)
# ------------------------------------------------------------------ 1.6.0: tournaments at your shop
## You announce one at the Play Tables, for tonight (up to HOST_NOTICE hours before 5 pm) or tomorrow night; then not again for HOST_GAP
## days. Through the day its players come in, buy in at the counter (someone has to be there to take the money: you, or whoever you put on
## the counter), now and then buy something on the way, and take a seat at the Play Tables. At 5 pm the doors close on the bracket and play
## begins: a round at a time, every match played out at the tables; a loser goes home. How many come is the shop's name and how good it is
## to be in (host_expect); the buy-ins are the shop's, less what the top three win (HOST_CUT). You can play in it yourself, free.
## state.host: {day, tier, seed, phase ("reg" registering, "play", "over", "off" called off), you (your place in people, or -1),
##   people: [{name, rate (how well they play, 0..1), look, hue, arrive (hour), st, seat, paid, place}], with st one of "due" (not here
##   yet), "in" (in the shop, on the way to the counter), "seated" (bought in, in the bracket), "out" (beaten: going home), "gone", "left"
##   (went home without buying in),
##   size (the bracket: 4, 8 or 16 places), draws (for each round, who stands in each place, -1 a bye), wins (each round's winners, match
##   by match), matches (this round's: {a, b, end (when it is over), win, third}), semis (the two beaten semi-finalists), fees, sales,
##   prizes, log (what happened, newest last)}
func host() -> Dictionary: return state.get("host", {})
func host_live() -> bool: var h := host(); return not h.is_empty() and int(h.day) == int(state.day) and String(h.phase) in ["reg", "play"]
func host_seats() -> int: return mini(16, DB.HOST_SEATS * count_of("tavern"))      # sixteen at most: the biggest bracket
func host_fee(i: int) -> int: return Coin.q(int(DB.TOURNEYS[i].fee)) * (3 if GrandHall.has("arena") else 1)      # the Grand Card Hall's Tournament Arena: players pay three times as much to play here
func host_day() -> int: return open_day(int(state.day) if hour() < DB.TOUR_HOUR - DB.HOST_NOTICE and not shut_today() else int(state.day) + 1)      # 2.1.0: never on a weekend; 2.2.2: nor on a day the shop stays closed
func host_when(d: int, on := "") -> String: return "tonight" if d == int(state.day) else ("tomorrow" if d == int(state.day) + 1 else on + day_name(d))      # 2.2.2: announced on a Friday night it is on Monday, and it said tomorrow
func host_tier_why(i: int) -> String:
	## Why the shop cannot put on tournament i, or "" if it can.
	if i < 0 or i >= 3: return "Played at the Champions' Hall."
	var hz: Array = DB.TOURNEYS[i].host
	if count_of("tavern") < int(hz[0]): return "Needs Play Tables." if int(hz[0]) == 1 else "Needs %d sets of Play Tables." % int(hz[0])
	if rep_rank() < int(hz[1]): return "Needs the rank %s." % String(DB.REP_RANKS[int(hz[1]) - 1][1])
	return ""
func host_why(i := 0) -> String:
	## Why tournament i cannot be announced now, or "" if it can.
	if count_of("tavern") == 0: return "You need Play Tables."
	var h := host()
	if not h.is_empty() and String(h.phase) in ["reg", "play"] and int(h.day) >= int(state.day): return "The %s is %s." % [String(DB.TOURNEYS[int(h.tier)].name), host_when(int(h.day), "on ")]
	if int(state.get("host_next", 0)) > host_day(): return "The next one can be on day %d." % int(state.host_next)
	return host_tier_why(i)
func host_expect(i: int) -> int:
	## How many players a tournament of tier i would draw: more for a better-known shop and a finer one to sit in; fewer, the dearer the
	## buy-in. Never more than there are seats.
	var n := 2.0 + 0.9 * rep_rank() + appeal() / 25.0 - 2.5 * i + (1.0 if has_building("snack_bar") else 0.0)
	return clampi(int(round(n)), 0, host_seats())
func host_announce(i: int) -> bool:
	if host_why(i) != "": return false
	var d := host_day(); var sd := hash([int(state.seed), d, i, 6101]); var r := RandomNumberGenerator.new(); r.seed = sd
	var n := clampi(int(round(float(host_expect(i)) * r.randf_range(0.85, 1.15))), 0, mini(host_seats(), DB.TOUR_W.size() + DB.TOUR_M.size()))
	var pool: Array = (DB.TOUR_W + DB.TOUR_M).duplicate(); var people := []
	var t0: float = DB.SHOP_OPEN + 0.2 if d > int(state.day) else maxf(hour() + 0.4, DB.SHOP_OPEN + 0.2)      # 1.26.0: they come once the shop is open
	for k in n:
		var j := r.randi() % pool.size(); var nm := String(pool[j]); pool.remove_at(j)
		people.append({"name": nm, "rate": r.randf() * 0.8, "look": Looks.someone(DB.TOUR_W.has(nm), r.randi() % 997, DB.TOWNSFOLK), "hue": r.randf(), "arrive": r.randf_range(t0, DB.TOUR_HOUR - 0.3), "st": "due", "seat": -1, "paid": 0, "place": 0})
	if i == 2 and n >= 6:                                                   # a master of the Ring comes to the Masters Cup
		var mp: Dictionary = people[r.randi() % n]; mp["name"] = String(DB.TOUR_MASTERS[r.randi() % DB.TOUR_MASTERS.size()]); mp["rate"] = 0.9 + 0.1 * r.randf(); mp["master"] = true
	people.sort_custom(func(a, b): return float(a.arrive) < float(b.arrive))
	state["host"] = {"day": d, "tier": i, "seed": sd, "phase": "reg", "you": -1, "people": people, "fees": 0, "sales": 0, "prizes": 0, "size": 0, "draws": [], "wins": [], "matches": [], "semis": [], "log": []}
	state["host_next"] = d + DB.HOST_GAP; state["event_day"] = d
	toast.emit("%s announced for %s at 5 pm. About %d players are coming." % [String(DB.TOURNEYS[i].name), host_when(d), n], "star")
	changed.emit(); return true

func host_seated() -> Array:
	## Who has bought in (and you, if you play), as places in people.
	var h := host(); var out := []
	for k in (h.get("people", []) as Array).size():
		if String(h.people[k].st) == "seated": out.append(k)
	return out
func _host_free_seat() -> int:
	var used := {}
	for k in host_seated(): used[int(host().people[k].seat)] = true
	for s in host_seats():
		if not used.has(s): return s
	return -1
func host_enter_why() -> String:
	## Why you cannot play in the tournament you are hosting, or "" if you can.
	var h := host()
	if h.is_empty() or String(h.phase) != "reg" or int(h.day) < int(state.day): return "No tournament is accepting players."
	if int(h.you) >= 0: return "You are entered in it."
	if ring_deck().size() < Ring.DECK: return "Needs a full deck of %d cards." % Ring.DECK
	if _host_free_seat() < 0: return "Every seat is taken."
	return ""
func host_enter() -> bool:
	## You put your own name down: free (it is your own till), and your seat is kept.
	if host_enter_why() != "": return false
	var h: Dictionary = state.host
	h.people.append({"name": "You", "you": true, "rate": 0.0, "look": 0, "hue": 0.0, "arrive": hour(), "st": "seated", "seat": _host_free_seat(), "paid": 0, "place": 0})
	h["you"] = h.people.size() - 1; flag("cup"); changed.emit(); return true
func host_withdraw() -> void:
	var h := host()
	if h.is_empty() or String(h.phase) != "reg" or int(h.you) < 0: return
	h.people[int(h.you)]["st"] = "gone"; h["you"] = -1; changed.emit()
func host_register(k: int, extra := 0) -> int:
	## Player k buys in at the counter: the buy-in goes in the till (and whatever else they bought on the way, `extra`, counts toward the
	## night), and they take a free seat. Returns the buy-in, or 0 if there was no seat or no tournament taking players.
	var h := host()
	if h.is_empty() or String(h.phase) != "reg" or k < 0 or k >= (h.people as Array).size(): return 0
	var p: Dictionary = h.people[k]; var s := _host_free_seat()
	if s < 0 or String(p.st) in ["seated", "out", "gone"]:
		p["st"] = "left"; return 0
	var fee := host_fee(int(h.tier)); state.gold += fee; state.stats.earned += fee; p["st"] = "seated"; p["seat"] = s; p["paid"] = fee
	h["fees"] = int(h.fees) + fee; h["sales"] = int(h.sales) + extra; add_rep(1); changed.emit(); return fee
func host_left(k: int) -> void:
	var h := host()
	if not h.is_empty() and k >= 0 and k < (h.people as Array).size() and String(h.people[k].st) in ["due", "in"]: h.people[k]["st"] = "left"

func host_tick() -> void:
	## Runs the tournament you are hosting, whether you are in the shop or not. In the shop the players are people you can watch (Town);
	## out of it the counter takes the buy-ins if someone is on it, and the matches are played all the same.
	var h := host()
	if h.is_empty() or not String(h.phase) in ["reg", "play"]: return
	if int(h.day) > int(state.day): return
	var hr := hour(); var late: bool = int(h.day) < int(state.day) or hr >= DB.NIGHT
	if String(h.phase) == "reg":
		for k in (h.people as Array).size():
			var p: Dictionary = h.people[k]
			if not String(p.st) in ["due", "in"]: continue
			if hr >= float(p.arrive) + DB.HOST_WAIT or late: p["st"] = "left"; continue      # nobody let them in, or nobody took their money: they go home
			if at_shop or hr < float(p.arrive): continue                        # in the shop they walk in and queue (Town); not here yet
			if state.get("shop_open", false) and clerk():                       # whoever is on the counter takes the buy-in
				var extra := 0
				if randf() < 0.35: extra += snack_sale()
				host_register(k, extra)
		if hr >= DB.TOUR_HOUR or late: _host_start()
		return
	for m in h.matches:
		if int(m.win) >= 0: continue
		var you_in: bool = int(m.a) == int(h.you) or int(m.b) == int(h.you)
		if you_in and not late and float(state.time) < float(m.end): continue
		if you_in: _host_settle(m, int(m.b) if int(m.a) == int(h.you) else int(m.a), "%s waited, but you never came to the table, so they win." % String(h.people[int(m.b) if int(m.a) == int(h.you) else int(m.a)].name))
		elif float(state.time) >= float(m.end) or late: _host_settle(m, _host_npc_win(m), "")
	if (h.matches as Array).all(func(m): return int(m.win) >= 0): _host_next()

func _host_hours(n: float) -> float: return n * DB.DAY_LEN / 24.0
func _host_start() -> void:
	## 5 pm: the doors close on the bracket. Too few (under four) and it is called off, every buy-in handed back.
	var h: Dictionary = state.host; var c: Dictionary = DB.TOURNEYS[int(h.tier)]
	for p in h.people:
		if String(p.st) in ["due", "in"]: p["st"] = "left"                   # too late: the bracket is drawn
	var pl := host_seated()
	if pl.size() < 4:
		var back := 0
		for k in pl: back += int(h.people[k].paid); h.people[k]["st"] = "out"
		if back > 0: state.gold = maxi(0, int(state.gold) - back)
		h["phase"] = "off"; h["fees"] = 0; h.log.append("Canceled: only %d players came." % pl.size())
		toast.emit("Only %d players came to the %s. It was canceled, and the buy-ins were refunded." % [pl.size(), String(c.name)], "house"); changed.emit(); return
	var r := RandomNumberGenerator.new(); r.seed = hash([int(h.seed), 17])
	for k in range(pl.size() - 1, 0, -1): var j := r.randi() % (k + 1); var tmp = pl[k]; pl[k] = pl[j]; pl[j] = tmp
	var size := 4
	while size < pl.size(): size *= 2
	var draw := []; var byes := size - pl.size(); var q := 0
	for m in size / 2:                                                  # the byes go one to a match, so nobody gets a walkover against nobody
		if m < byes: draw.append(pl[q]); draw.append(-1); q += 1
		else: draw.append(pl[q]); draw.append(pl[q + 1]); q += 2
	h["size"] = size; h["draws"] = [draw]; h["wins"] = []; h["phase"] = "play"
	state.stats["nights"] = int(state.stats.get("nights", 0)) + 1
	h.log.append("%d players. %s." % [pl.size(), host_round_name(size)])
	toast.emit("The %s begins: %d players. Buy-ins: %s gold." % [String(c.name), pl.size(), Coin.s(int(h.fees))], "star")
	_host_round(); changed.emit()
func host_round_name(standing: int) -> String:
	return {2: "Final", 4: "Semi-finals", 8: "Quarter-finals", 16: "Round of 16"}.get(standing, "Round")
func host_round_of(standing: int) -> String:
	## The round one match is in, singular: "the semi-final".
	return {2: "final", 4: "semi-final", 8: "quarter-final", 16: "first-round match"}.get(standing, "match")
func _host_round() -> void:
	## The matches of the round now beginning: the pairs as drawn, with the two beaten semi-finalists playing for third beside the final.
	## Each pair sits down at its own two facing seats.
	var h: Dictionary = state.host; var draw: Array = h.draws[-1]; var ms := []; var r := RandomNumberGenerator.new(); r.seed = hash([int(h.seed), draw.size(), 3])
	for m in draw.size() / 2:
		var a := int(draw[m * 2]); var b := int(draw[m * 2 + 1])
		var mm := {"a": a, "b": b, "win": -1, "third": false, "end": float(state.time) + _host_hours(r.randf_range(float(DB.HOST_MATCH[0]), float(DB.HOST_MATCH[1])))}
		if a == int(h.you) or b == int(h.you): mm["end"] = float(state.time) + _host_hours(DB.HOST_LATE)      # yours waits for you, so long
		if b < 0: mm["win"] = a; mm["end"] = float(state.time)
		ms.append(mm)
	if draw.size() == 2 and (h.semis as Array).size() == 2:
		var a3 := int(h.semis[0]); var b3 := int(h.semis[1])
		var m3 := {"a": a3, "b": b3, "win": -1, "third": true, "end": float(state.time) + _host_hours(r.randf_range(float(DB.HOST_MATCH[0]), float(DB.HOST_MATCH[1])))}
		if a3 == int(h.you) or b3 == int(h.you): m3["end"] = float(state.time) + _host_hours(DB.HOST_LATE)
		ms.append(m3)
	for m in ms.size():
		for side in 2:
			var who := int(ms[m].a) if side == 0 else int(ms[m].b)
			if who >= 0: h.people[who]["seat"] = m * 2 + side
	h["matches"] = ms; h["rstart"] = float(state.time)
	for m in ms:                                                        # yours: told where and against whom, and how long they will wait
		if int(m.win) < 0 and (int(m.a) == int(h.you) or int(m.b) == int(h.you)):
			var rv := int(m.b) if int(m.a) == int(h.you) else int(m.a)
			toast.emit("Your %s against %s is ready at your Play Tables. They will wait until %s." % ["match for third place" if bool(m.third) else host_round_of(draw.size()), String(h.people[rv].name), clock_text(fmod(hour() + DB.HOST_LATE, 24.0))], "star")
func _host_npc_win(m: Dictionary) -> int:
	## Two players at the table: the better one wins more often, never always.
	var h := host(); var a := int(m.a); var b := int(m.b); var r := RandomNumberGenerator.new(); r.seed = hash([int(h.seed), a, b, (h.draws as Array).size()])
	var pa := clampf(0.5 + (float(h.people[a].rate) - float(h.people[b].rate)) * 0.7, 0.12, 0.88)
	return a if r.randf() < pa else b
func _host_settle(m: Dictionary, win: int, line: String) -> void:
	## One match is over: the loser stands up and goes home (now and then by way of the Snack Bar), unless they still play for third.
	var h: Dictionary = state.host; m["win"] = win; var lose := int(m.b) if win == int(m.a) else int(m.a)
	var semi: bool = not bool(m.third) and (h.draws[-1] as Array).size() == 4
	if lose >= 0 and lose != int(h.you) and not semi:
		h.people[lose]["st"] = "out"
		if randf() < 0.2 and not at_shop: h["sales"] = int(h.sales) + snack_sale()
	if lose >= 0 and not semi: h.people[lose]["place"] = (4 if bool(m.third) else ((h.draws[-1] as Array).size() / 2 + 1))
	h.log.append(line if line != "" else "%s beat %s." % [String(h.people[win].name), String(h.people[lose].name) if lose >= 0 else "nobody"])
	changed.emit()
func _host_next() -> void:
	## Every match of the round is over: the winners go on, or the night is done.
	var h: Dictionary = state.host; var wins := []
	for m in h.matches:
		if bool(m.third): h.people[int(m.win)]["place"] = 3; continue
		wins.append(int(m.win))
	h.wins.append(wins)
	if (h.draws[-1] as Array).size() == 4:                               # the two beaten semi-finalists stay for the match for third
		var s := []
		for m in h.matches: s.append(int(m.b) if int(m.win) == int(m.a) else int(m.a))
		h["semis"] = s
	if wins.size() == 1:
		var fin: Dictionary = h.matches[0]; h.people[int(fin.win)]["place"] = 1; h.people[int(fin.b) if int(fin.win) == int(fin.a) else int(fin.a)]["place"] = 2
		_host_finish(); return
	h.draws.append(wins); _host_round(); changed.emit()
func _host_finish() -> void:
	## The night is over. The top three are paid from the buy-ins (what you would have won stays in the till), everyone goes home, and the
	## shop's name goes up for having held it.
	var h: Dictionary = state.host; var c: Dictionary = DB.TOURNEYS[int(h.tier)]; var paid := 0; var champ := ""
	for k in (h.people as Array).size():
		var p: Dictionary = h.people[k]; var pl := int(p.place)
		if pl == 1: champ = String(p.name)
		if pl >= 1 and pl <= 3 and k != int(h.you):
			var prize := host_prize(pl); paid += prize; p["won"] = prize
		if String(p.st) == "seated" and k != int(h.you): p["st"] = "out"
	state.gold = maxi(0, int(state.gold) - paid); h["prizes"] = paid; h["phase"] = "over"
	var n := 0
	for p in h.people:
		if int(p.place) > 0: n += 1
	add_rep(6 + 4 * int(h.tier) + n / 2)
	h.log.append("%s won the %s." % [champ, String(c.name)])
	if int(h.you) >= 0: _host_your_place(int(h.people[int(h.you)].place))
	toast.emit("%s won the %s. Buy-ins were %s and prizes were %s, so the shop keeps %s gold." % ["You" if champ == "You" else champ, String(c.name), Coin.s(int(h.fees)), Coin.s(paid), Coin.s(int(h.fees) - paid)], "gold")
	changed.emit()
func host_prize(place: int) -> int:
	## What place 1, 2 or 3 wins: a share of tonight's buy-ins.
	return host_cut(float(host().get("fees", 0)), place)
func host_cut(fees: float, place: int) -> int: return int(round(fees * float(DB.HOST_CUT[place - 1]))) if place >= 1 and place <= 3 else 0      # the same of any sum
func _host_your_place(pl: int) -> void:
	## How you did in your own tournament: the champion's card for winning, fame for placing, and the way into the Regional Championship.
	var h: Dictionary = state.host; var i := int(h.tier); var c: Dictionary = DB.TOURNEYS[i]
	var b: Dictionary = state.get("tour_best", {}); var old := tour_best(i)
	if pl >= 1 and pl <= 3 and (old == 0 or pl < old): b[str(i)] = pl
	state["tour_best"] = b
	if pl == 1:
		var pool := tour_zones(i); var bz: String = pool[absi(hash([int(h.seed), 5])) % pool.size()]
		var inst := make_inst(roll_species(bz), 1, 3.0); inst.v = maxi(int(inst.v), int(c.v)); var card := make_card(inst); h["card"] = inst_name(card)
		add_rep(15 + 10 * i); flag("cup")
	elif pl <= 3: add_rep(6 + 4 * i)
func host_rival() -> int:
	## Your opponent in the match you have still to play, as a place in people (-1 if none).
	var h := host()
	if h.is_empty() or String(h.phase) != "play" or int(h.you) < 0: return -1
	for m in h.matches:
		if int(m.win) >= 0: continue
		if int(m.a) == int(h.you): return int(m.b)
		if int(m.b) == int(h.you): return int(m.a)
	return -1
func host_your_match() -> Dictionary:
	for m in host().get("matches", []):
		if int(m.win) < 0 and (int(m.a) == int(host().you) or int(m.b) == int(host().you)): return m
	return {}
func host_match() -> Dictionary:
	## The match you are about to play at your own tables, for RingWindow.
	var h := host(); var m := host_your_match(); var rv := host_rival()
	if m.is_empty() or rv < 0: return {}
	m["end"] = maxf(float(m.end), float(state.time) + _host_hours(6.0))  # sat down to play: your opponent does not walk off while you do
	var standing: int = (h.draws[-1] as Array).size(); var rnd: int = 1 if bool(m.third) else clampi(2 - int(round(log(float(standing)) / log(2.0))) + 1, 0, 2)
	var p: Dictionary = h.people[rv]
	var cfg := tour_cfg(int(h.tier), rnd, String(p.name), hash([int(h.seed), standing, rv, 7]), float(p.rate), bool(m.third), int(p.look) if not p.get("master", false) else -1)
	if not p.get("master", false): cfg["hue"] = float(p.hue)
	cfg["again_win"] = "Back to the tables"; cfg["title"] = "%s: %s" % [String(DB.TOURNEYS[int(h.tier)].name), "match for third place" if bool(m.third) else host_round_of(standing)]
	cfg["on_again"] = func(w): var hh = w.hud; hh.close_window(false); hh.open(HostWindow.new(hh))
	cfg["on_end"] = func(w: int) -> Array: return host_result(w == 0)
	return cfg
func host_result(won: bool) -> Array:
	## Your match at your own tables is over.
	var h := host(); var m := host_your_match(); var rv := host_rival()
	if m.is_empty() or rv < 0: return ["The match is over."]
	var standing: int = (h.draws[-1] as Array).size(); var third: bool = bool(m.third)
	_host_settle(m, int(h.you) if won else rv, "%s %s." % ["You beat" if won else "%s beat you" % String(h.people[rv].name), String(h.people[rv].name) if won else "in the %s" % ("match for third place" if third else host_round_of(standing))])
	if (h.matches as Array).all(func(mm): return int(mm.win) >= 0): _host_next()
	var pl := int(h.people[int(h.you)].place)
	if String(h.phase) == "over" or pl > 0:
		if pl == 1: return ["Champion of your own %s!" % String(DB.TOURNEYS[int(h.tier)].name), "A new card: %s. The shop keeps the prize money." % String(h.get("card", ""))]
		if pl == 2: return ["You came second in the %s." % String(DB.TOURNEYS[int(h.tier)].name), "The shop keeps your share of the buy-ins."]
		if pl == 3: return ["You came third in the %s." % String(DB.TOURNEYS[int(h.tier)].name), "A good night for your shop's reputation."]
		if pl > 0: return ["You are out of the %s." % ("match for third place" if third else host_round_of(standing)), "The other players keep playing."]
	if won: return ["You won your %s." % ("match for third place" if third else host_round_of(standing)), "The next round starts when every table is finished."]
	return ["You lost in the semi-final.", "You will play for third place when the final starts."]

# ------------------------------------------------------------------ premises: the window, the sign, the cellar, the loft
func count_of(type: String) -> int: return state.buildings.filter(func(b): return b.type == type).size()
func window_cap() -> int: return 3 * count_of("window_display")
func window_cards() -> Array: return state.cards.filter(func(c): return c.get("win", false))
func window_pull() -> float:
	## 0.90.0: what the window adds to the shop's appeal: three for each card in it, times one more than its rarity.
	var p := 0.0
	for c in window_cards(): p += Decor.WINDOW_CARD * (1 + int(c.v))
	return p if window_cap() > 0 else 0.0
func sign_tier() -> int: return clampi(int(state.get("sign", 0)), 0, DB.SIGNS.size() - 1)
func buy_sign() -> bool:
	if sign_tier() + 1 >= DB.SIGNS.size() or not pay(DB.SIGNS[sign_tier() + 1].cost): return false
	state["sign"] = sign_tier() + 1; changed.emit(); return true
func footfall() -> float:
	## How many more people come through the door for what the street can see: the shop's appeal and the sign.
	return 1.0 + appeal_traffic() + float(DB.SIGNS[sign_tier()].traffic) + Crew.crowd()
# ------------------------------------------------------------------ 1.2.0: tournaments at the Champions' Hall
## 1.6.0: the Regional Championship, every tenth day, from 5 pm: eight players, one bracket. state.tour is the one you are in (or were in, today):
## {day, tier, names (eight: you are 0), rate (how good each is), round (0 quarter-final, 1 semi-final, 2 final), res (who won each
## match, round by round, as places in `names`), third (you lost your semi-final and play for third), over, place (1..8, 0 while it runs)}.
## state.tour_best: {tier: the best place you have finished in it}. The next tournament up opens when you finish first or second.
func tour_day(d := -1) -> bool: return (int(state.day) if d < 0 else d) % DB.TOUR_EVERY == 0
func tour_in() -> int:
	## Days until the next Regional Championship: 0 tonight (if it is not over for you).
	var d := int(state.day)
	if tour_day(d) and not bool(tour().get("over", false)): return 0
	return DB.TOUR_EVERY - d % DB.TOUR_EVERY
func tour_open() -> bool: return tour_day() and hour() >= DB.TOUR_HOUR
func tour() -> Dictionary:
	var tr: Dictionary = state.get("tour", {})
	return tr if int(tr.get("day", -1)) == int(state.day) else {}
func tour_best(i: int) -> int:
	## The best place you have finished in tournament i: 0 if you never placed. (A cup won on the old isle counts as a first place.)
	var b: Dictionary = state.get("tour_best", {})
	if b.has(str(i)): return int(b[str(i)])
	return 1 if i < 3 and int(state.get("cup_best", -1)) >= i else 0
func tour_unlocked(i: int) -> bool:
	## 1.6.0: the Regional Championship takes a first or second place in a Town Cup or a Masters Cup (played at your own shop).
	if i < 3: return i == 0 or (tour_best(i - 1) >= 1 and tour_best(i - 1) <= 2)
	return (tour_best(1) >= 1 and tour_best(1) <= 2) or (tour_best(2) >= 1 and tour_best(2) <= 2)
func tour_why(i: int) -> String:
	## Why you cannot enter tournament i now, or "" if you can.
	var c: Dictionary = DB.TOURNEYS[i]
	if i < 3: return "These are played at card shops now. Host one at your Play Tables."      # 1.6.0
	if not tour().is_empty(): return "You have already played tonight. The next one is in %d days." % DB.TOUR_EVERY if bool(tour().get("over", false)) else "You are already in tonight's bracket."
	if not tour_unlocked(i): return "Finish first or second in a Town Cup or a Masters Cup to qualify."
	if ring_deck().size() < Ring.DECK: return "Needs a full deck of %d cards." % Ring.DECK
	if not tour_day(): return "The next one is in %d day%s." % [tour_in(), "" if tour_in() == 1 else "s"]
	if hour() < DB.TOUR_HOUR: return "Doors open at 5 pm."
	if funds() < Coin.q(int(c.fee)): return "You need %s more gold for the buy-in." % Coin.s(Coin.q(int(c.fee)) - funds())
	return ""
func tour_enter(i: int) -> bool:
	if tour_why(i) != "" or not pay({"gold": int(DB.TOURNEYS[i].fee)}): return false
	_tour_draw(i); return true
func _tour_draw(i: int) -> void:
	## Tonight's bracket of eight at the Champions' Hall, you in the first place.
	var sd := hash([state.seed, state.day, i, 4107]); var r := RandomNumberGenerator.new(); r.seed = sd
	var pool: Array = (DB.TOUR_W + DB.TOUR_M).duplicate(); var names := ["You"]; var rate := [0.0]
	for k in 7:
		var j := r.randi() % pool.size(); names.append(String(pool[j])); pool.remove_at(j); rate.append(r.randf() * 0.8)
	if i >= 2:                                                          # the masters play in the top two, in different quarters of the draw, and seldom go out early
		for k in (3 if i == 3 else 2): var at: int = [7, 3, 5][k]; names[at] = String(DB.TOUR_MASTERS[2 - k] if i == 3 else DB.TOUR_MASTERS[k]); rate[at] = 0.9 + 0.1 * r.randf()
	state["tour"] = {"day": int(state.day), "tier": i, "names": names, "rate": rate, "seed": sd, "round": 0, "res": [[], [], [], []], "third": false, "over": false, "place": 0}
	state.stats["cups"] = int(state.stats.get("cups", 0)) + 1; flag("cup"); teach(float(DB.LEARN.cup)); add_rep(20 + 15 * i); changed.emit()
func tour_slots(rnd: int) -> Array:
	## Who stands in each place of a round, as places in `names` (-1: not known yet). Round 0 is the eight as drawn; 3 is the champion.
	var tr := tour()
	if tr.is_empty(): return []
	if rnd == 0: return [0, 1, 2, 3, 4, 5, 6, 7]
	var out: Array = (tr.res[rnd - 1] as Array).duplicate()
	while out.size() < (8 >> rnd): out.append(-1)
	return out
func tour_rival() -> int:
	## Your opponent in the match you are about to play, as a place in `names` (-1 if the tournament is over for you).
	var tr := tour()
	if tr.is_empty() or bool(tr.over): return -1
	if bool(tr.third): return int(tr.get("third_rival", -1))
	var sl := tour_slots(int(tr.round)); var me := sl.find(0)
	return int(sl[me ^ 1]) if me >= 0 else -1
func _tour_npc_round(rnd: int, you_won: bool) -> void:
	## Plays the rest of a round: the better player wins each match, with a little luck in it.
	var tr: Dictionary = state.tour; var sl := tour_slots(rnd); var win := []; var r := RandomNumberGenerator.new(); r.seed = hash([int(tr.seed), rnd, 88])
	for m in sl.size() / 2:
		var a := int(sl[m * 2]); var b := int(sl[m * 2 + 1])
		if a == 0 or b == 0: win.append(0 if you_won else (b if a == 0 else a))
		else: win.append(a if float(tr.rate[a]) + r.randf() * 0.35 >= float(tr.rate[b]) + r.randf() * 0.35 else b)
	tr.res[rnd] = win
func tour_result(won: bool) -> Array:
	## The match you just played is over: moves the bracket on and pays what was won. Returns the lines to show.
	var tr: Dictionary = state.tour; var c: Dictionary = DB.TOURNEYS[int(tr.tier)]; var rnd := int(tr.round); var i := int(tr.tier)
	var place_of := func(pl: int) -> void:
		tr["over"] = true; tr["place"] = pl
		var b: Dictionary = state.get("tour_best", {}); var old := tour_best(i)
		if pl <= 3 and (old == 0 or pl < old): b[str(i)] = pl
		state["tour_best"] = b
		if pl == 1: state["cup_best"] = maxi(int(state.get("cup_best", -1)), mini(i, 2))
	if bool(tr.third):
		tr.res[3] = [0 if won else int(tr.third_rival)]
		if won:
			place_of.call(3); gain(int(c.prize[2])); toast.emit("Third place in the %s!" % String(c.name), "star")
			return ["Third place in the %s." % String(c.name), "%s gold." % Coin.s(int(c.prize[2]))]
		place_of.call(4); return ["You came fourth in the %s." % String(c.name), "No prize this time."]
	var rival := tour_rival(); _tour_npc_round(rnd, won)
	if won:
		if rnd < 2:
			tr["round"] = rnd + 1; changed.emit()
			return ["%s won." % String(DB.TOUR_ROUNDS[rnd]), "Next: the %s against %s." % [String(DB.TOUR_ROUNDS[rnd + 1]).to_lower(), String(tr.names[tour_rival()])]]
		place_of.call(1); gain(int(c.prize[0]))
		var pool := tour_zones(i); var bz: String = pool[hash([int(tr.seed), 5]) % pool.size()]
		var inst := make_inst(roll_species(bz), 1, 3.0); inst.v = max(int(inst.v), int(c.v))
		if i == 3: inst["finish"] = "holo"; inst["trophy"] = int(state.day)      # 1.6.0: the Regional Championship's own card: Mythic, holographic, marked with the day it was won. There is no other.
		var card := make_card(inst)
		toast.emit("You won the %s!" % String(c.name), "star"); changed.emit()
		return ["Champion of the %s!" % String(c.name), "%s gold and a new card: %s." % [Coin.s(int(c.prize[0])), inst_name(card)]]
	if rnd == 0: place_of.call(5); changed.emit(); return ["You lost in the quarter-final.", "The buy-in is not refunded."]
	if rnd == 1:                                                        # the two who lose their semi-finals play for third
		_tour_npc_round(1, false); var fin: Array = tr.res[1]; var sl := tour_slots(1); var other := -1
		for k in sl.size():
			if int(sl[k]) != 0 and int(sl[k]) != rival and not fin.has(int(sl[k])): other = int(sl[k])
		tr["third"] = true; tr["third_rival"] = other; _tour_npc_round(2, false); changed.emit()
		return ["You lost in the semi-final.", "You play %s for third place." % String(tr.names[other])]
	place_of.call(2); gain(int(c.prize[1])); toast.emit("Second place in the %s!" % String(c.name), "star"); changed.emit()
	return ["Second place in the %s." % String(c.name), "%s gold." % Coin.s(int(c.prize[1]))]
func tour_zones(i: int) -> Array:
	var c: Dictionary = DB.TOURNEYS[i]; var pool := []
	for b in DB.BIOMES:
		if int(biome_level.get(b, 1)) >= int(c.lo) and int(biome_level.get(b, 1)) <= int(c.hi): pool.append(b)
	return pool if not pool.is_empty() else DB.BIOMES.duplicate()
func tour_match() -> Dictionary:
	## The match you are about to play, for RingWindow: the opponent's deck and play get better every round up the bracket.
	var tr := tour(); var rnd := 1 if bool(tr.third) else int(tr.round); var rv := tour_rival()
	return tour_cfg(int(tr.tier), rnd, String(tr.names[rv]), hash([int(tr.seed), rnd, rv, 7]), float(tr.rate[rv]), bool(tr.third))
func tour_face(who: String) -> String:
	## 1.21.0: a tournament player's sheet, by their name: a woman for a woman's name, the same person each time, and a face of their own for each master.
	if DB.TOUR_LOOKS.has(who): return "actors/" + String(DB.TOUR_LOOKS[who])
	return "actors/villager_" + String(DB.TOWNSFOLK[Looks.someone(DB.TOUR_W.has(who), absi(hash(who)) % 997, DB.TOWNSFOLK)])
func tour_hue(who: String) -> float: return -1.0 if DB.TOUR_LOOKS.has(who) else float(absi(hash(who)) % 97) / 97.0
func tour_cfg(i: int, rnd: int, who: String, sd: int, rate: float, third := false, look := -1) -> Dictionary:
	## A match of tournament i in round rnd against `who`. A master of the Ring brings their own deck and way of playing.
	var c: Dictionary = DB.TOURNEYS[i]; var pool := tour_zones(i); var bz: String = pool[absi(sd) % pool.size()]
	var luck := float(c.luck) + float(DB.TOUR_STEP[1]) * rnd + rate * 0.5; var skill := minf(1.0, float(c.skill) + float(DB.TOUR_STEP[0]) * rnd + rate * 0.06)
	var stage: String = "Match for third place" if third else String(DB.TOUR_ROUNDS[rnd])
	var cfg := Ring.master({"name": who, "deck": Ring.deck_by(who, near_zones(bz), sd, luck, int(c.get("made", 0))), "skill": skill, "actor": tour_face(who) if look < 0 else "actors/villager_" + String(DB.TOWNSFOLK[look % DB.TOWNSFOLK.size()]), "hue": tour_hue(who), "can_again": false,
		"again_win": "Back to the bracket", "title": "%s: %s" % [String(c.name), stage.to_lower()], "tour": true,
		"on_again": func(w): var hh = w.hud; hh.close_window(false); hh.open_tournament(),
		"on_end": func(w: int) -> Array: return tour_result(w == 0)}, who, sd, luck)
	if int(c.get("deep", 0)) > int(cfg.get("deep", 0)): cfg["deep"] = int(c.deep)
	return cfg

# ------------------------------------------------------------------ the Grand Card Hall (GrandHall)
func exhibition_income() -> int:
	## What the Exhibition Hall takes at the door in a day: a fiftieth of the worth of your ten best cards, no two alike.
	if not GrandHall.has("exhibit"): return 0
	var best := {}
	for c in state.cards: var k := mkey(c); best[k] = maxi(int(best.get(k, 0)), card_value(c))
	var vals: Array = best.values(); vals.sort(); vals.reverse(); var sum := 0
	for v in vals.slice(0, 10): sum += int(v)
	return int(round(sum * 0.02))

# ------------------------------------------------------------------ operations: properties that make things, the crates they send, and bulk orders
func ops() -> Dictionary:
	if not state.has("ops"): state["ops"] = {"lots": {}, "crates": [], "orders": {}, "standing": {}, "week": -1, "log": []}
	return state.ops
func lot_def(id: String) -> Dictionary:
	for l in DB.LOTS:
		if String(l.id) == id: return l
	return DB.LOTS[0]
func lot_owned(id: String) -> bool: return (ops().lots as Dictionary).has(id)
func lot(id: String) -> Dictionary: return ops().lots.get(id, {})
func lots_owned() -> int: return (ops().lots as Dictionary).size()
func lot_why(id: String) -> String:
	var l := lot_def(id)
	if lot_owned(id): return "You already own it."
	if int(state.hall_level) < int(l.hall): return "Needs shop level %d. Expand your shop first." % int(l.hall)
	if funds() < Coin.q(int(l.price)): return "Needs %s gold." % Coin.s(int(l.price))
	return ""
func buy_lot(id: String) -> bool:
	if lot_why(id) != "" or not pay({"gold": int(lot_def(id).price)}): return false
	ops().lots[id] = {"kind": "", "lvl": 1, "on": true, "design": []}; state.stats["lots"] = lots_owned(); changed.emit(); return true
func works_why(kind: String) -> String:
	## Why a workshop of this kind cannot be set up yet, or "".
	if int(state.hall_level) < int(DB.WORKS[kind].get("hall", 1)): return "Needs shop level %d." % int(DB.WORKS[kind].get("hall", 1))
	if funds() < Coin.q(int(DB.WORKS[kind].setup)): return "Needs %s gold." % Coin.s(int(DB.WORKS[kind].setup))
	return ""
func set_works(id: String, kind: String) -> bool:
	if not lot_owned(id) or not DB.WORKS.has(kind) or works_why(kind) != "" or not pay({"gold": int(DB.WORKS[kind].setup)}): return false
	lot(id)["kind"] = kind; lot(id)["on"] = true
	if kind == "gather": lot(id)["region"] = best_region()
	changed.emit(); return true
func best_region() -> int:
	var r := 0
	for i in 4:
		if region_open(i): r = i
	return r
func gather_region(id: String) -> int:
	## The region a Gathering Company works: the one chosen, if it is open.
	var r := clampi(int(lot(id).get("region", 0)), 0, 3); return r if region_open(r) else 0
func gather_haul(r: int, n: int, rng_g: RandomNumberGenerator) -> Dictionary:
	## n things from region r, by their weights: {item: count}.
	var table: Array = DB.GATHER_REGION[r]; var sum := 0.0; var out := {}
	for g in table: sum += float(g[1])
	for i in n:
		var x := rng_g.randf() * sum
		for g in table:
			x -= float(g[1])
			if x <= 0.0: out[String(g[0])] = int(out.get(String(g[0]), 0)) + 1; break
	return out
func lot_up_cost(id: String) -> int: return Coin.q(float(lot_def(id).price) * 0.4 * int(lot(id).get("lvl", 1)))
func upgrade_lot(id: String) -> bool:
	if not lot_owned(id) or int(lot(id).lvl) >= 5 or not pay({"gold": lot_up_cost(id)}): return false
	lot(id)["lvl"] = int(lot(id).lvl) + 1; changed.emit(); return true
func works_unit(kind: String) -> String: return {"gather": "items per day", "paper": "paper per day", "ink": "of each ink per day", "print": "essence per day", "pack": "packs per day"}.get(kind, "a day")
func works_note(id: String) -> String:
	## What a workshop needs from you, in a line.
	match String(lot(id).get("kind", "")):
		"paper", "ink": return "Buys its own materials. Crates arrive each morning."
		"gather": return "Gathers raw materials from the layers you choose. Crates arrive each morning."
		"print": return "Brings essence each morning from layers whose lord you've beaten. Free if it finds none."
		"pack": return "Packs your spare cards for the Goods Rack. Always keeps one of each."
	return ""
func ops_running() -> int:
	var n := 0
	for id in ops().lots:
		var st: Dictionary = ops().lots[id]
		if String(st.kind) != "" and st.get("on", true): n += int(DB.WORKS[st.kind].run[int(st.lvl) - 1])
	return n
func crates() -> Array: return ops().crates
func ops_tick() -> Array:
	## A day's work at every property: the running cost is paid, and what was made is crated and sent. Returns a line for each, for the morning's news.
	var news := []
	for l in DB.LOTS:
		var id := String(l.id)
		if not lot_owned(id): continue
		var st: Dictionary = lot(id); var kind := String(st.get("kind", ""))
		if kind == "" or not st.get("on", true): continue
		var w: Dictionary = DB.WORKS[kind]; var lvl := int(st.lvl); var per := int(w.per[lvl - 1]); var run := int(w.run[lvl - 1])
		if state.gold < Coin.q(run): news.append("%s did no work because you couldn't pay its %s running cost." % [String(l.name), Coin.s(run)]); continue
		match kind:
			"gather":
				state.gold -= Coin.q(run); var rg := gather_region(id); var haul := gather_haul(rg, per, rng); var ks: Array = haul.keys(); ks.sort_custom(func(a, b): return int(haul[a]) > int(haul[b]))
				for k in ks: crates().append({"what": k, "n": int(haul[k]), "from": String(l.name)})
				news.append("%s brought in %s from %s." % [String(l.name), DB.n(per, "item"), String(DB.REGION[rg]).replace("The ", "the ")])
			"paper": state.gold -= Coin.q(run); crates().append({"what": "paper", "n": per, "from": String(l.name)}); news.append("%s sent %d paper." % [String(l.name), per])
			"ink":
				state.gold -= Coin.q(run)
				for ink in ["ink_c", "ink_m", "ink_y", "ink_k"]: crates().append({"what": ink, "n": per, "from": String(l.name)})
				news.append("%s sent %d of each ink." % [String(l.name), per])
			"print":
				# 0.61.1: the Essence Cultivator (it was the Print Works, which reprinted cards without essence). Its people go out to the zones
				# whose boss you have beaten and bring essence home: so many a day, of those zones, at the strength their ordinary enemies give.
				var zones: Array = DB.BIOMES.filter(func(b): return has_relic(b))
				if zones.is_empty(): news.append("%s gathered nothing. Beat the lord of a layer first." % String(l.name)); continue
				var got := 0
				for i in per:
					if essence_room() <= 0: break
					state.packs.append({"b": ESS, "g": essence_strength(1, 1)}); got += 1
				if got == 0: news.append("%s gathered nothing. Your essence stock is full." % String(l.name)); continue
				state.gold -= Coin.q(run); news.append("%s brought in %d essence." % [String(l.name), got])
			"pack":
				var n := 0
				for i in per:
					if Packs.seal(true).is_empty(): break
					n += 1
				if n > 0: state.gold -= Coin.q(run); news.append("%s sealed %s." % [String(l.name), DB.n(n, "pack")])
				else: news.append("%s sealed nothing. %s" % [String(l.name), Packs.why(true)])
	ops()["log"] = news
	return news
func dock_hand() -> Variant: var h = hand_at("dock"); return h if Crew.here(h) else null
func crate_fits(c: Dictionary) -> bool:
	## Whether any of what is in a crate would go into stock now. Cards always do.
	return String(c.what) == "cards" or count(String(c.what)) < item_cap()
func next_crate() -> Dictionary:
	## The next crate to carry in: the first that nobody has in their hands and that there is room for. {} if there is none.
	for c in crates():
		if not c.get("held", false) and crate_fits(c): return c
	return {}
func crates_waiting() -> int: return crates().filter(func(c): return not c.get("held", false)).size()
func crate_words(c: Dictionary) -> String:
	if String(c.what) == "cards": return "%d printed cards" % (c.cards as Array).size()
	return "%d %s" % [int(c.n), Jobs.plural(String(DB.ITEMS[String(c.what)][0]).to_lower(), int(c.n))]
func unload_crate(c: Dictionary) -> int:
	## One crate into stock. Returns how much of what was in it went in. What does not fit stays in the crate, on the stack.
	if not crates().has(c): return 0
	c.erase("held")
	if String(c.what) == "cards":
		for card in c.cards: state.cards.append(card); state.stats["made"] = int(state.stats.get("made", 0)) + 1
		crates().erase(c); changed.emit(); return (c.cards as Array).size()
	var got := add_made(String(c.what), int(c.n))
	if got >= int(c.n): crates().erase(c)
	elif got > 0: c["n"] = int(c.n) - got
	if got > 0: changed.emit()
	return got
func dock_time() -> float:
	var h = dock_hand(); return float(DB.DOCK_TIME) / (hand_speed(h) if h != null else 1.0)
func dock_phase() -> float:
	## How far whoever is on Deliveries is through carrying the next crate in, 0 to 1: out to the stack for the first half, back with the crate for the second. -1 with nobody on the post or nothing to carry.
	return clampf(_dock_t / dock_time(), 0.0, 0.999) if dock_hand() != null and not next_crate().is_empty() else -1.0
func dock_step(dt: float) -> int:
	## Whoever is on Deliveries carries the crates in one at a time. Returns how many went in during this step.
	var h = dock_hand(); var done := 0
	if h == null or next_crate().is_empty(): _dock_t = 0.0; return 0
	_dock_t += dt
	while _dock_t >= dock_time():
		var c := next_crate()
		if c.is_empty(): _dock_t = 0.0; break
		_dock_t -= dock_time(); unload_crate(c); done += 1
		if Crew.doubles(h) and not next_crate().is_empty(): unload_crate(next_crate()); done += 1      # 1.19.0: two at a time
	if done > 0 and crates().is_empty(): toast.emit("%s has carried in the last of the crates." % String(h.name), "house")
	return done
func unload_crates() -> int:
	## Opens every crate there is room for. Materials go into stock at the quality they were made at; cards go into the binder. Returns how many crates were emptied.
	var done := 0; var keep := []
	for c in crates():
		if String(c.what) == "cards":
			for card in c.cards: state.cards.append(card); state.stats["made"] = int(state.stats.get("made", 0)) + 1
			done += 1; continue
		var got := add_made(String(c.what), int(c.n))
		if got >= int(c.n): done += 1
		else:
			if got > 0: c["n"] = int(c.n) - got
			keep.append(c)
	ops()["crates"] = keep
	if done > 0: changed.emit()
	return done
# ---- distributors
func dist_def(id: String) -> Dictionary:
	for d in DB.DISTRIBUTORS:
		if String(d.id) == id: return d
	return DB.DISTRIBUTORS[0]
func dist_wants(id: String) -> String: return {"common": "Common cards", "uncommon": "Uncommon cards", "pack": "booster packs"}[String(dist_def(id).wants)]
func dist_why(id: String) -> String: return "" if rep_rank() >= int(dist_def(id).rank) else "Needs reputation rank %d." % int(dist_def(id).rank)
func order(id: String) -> Dictionary:
	## This week's order from a distributor. A new week brings a new one, bigger for every order filled before, and an unfilled order costs a point of standing.
	var o: Dictionary = ops().orders.get(id, {})
	if o.is_empty() or int(o.week) != week():
		var st := int(ops().standing.get(id, 0))
		if not o.is_empty() and int(o.sent) < int(o.n) and int(o.week) == week() - 1 and dist_why(id) == "": st = maxi(0, st - 1); ops().standing[id] = st
		o = {"week": week(), "n": order_size(id, st), "sent": 0, "paid": 0}; ops().orders[id] = o
	return o
func order_size(id: String, st: int) -> int: return int(round(float(dist_def(id).base) * (1.0 + 0.6 * st) * (2.0 if GrandHall.has("trade") else 1.0)))      # what it orders in a week, by your standing with it
func _ship_pool(id: String) -> Array:
	## What could go to this distributor right now: spare cards of the kind it buys (never your last copy), or packs, cheapest first.
	var wants := String(dist_def(id).wants)
	if wants == "pack": var bs := Packs.dearest(); bs.reverse(); return bs
	var pool := binder().filter(func(c): return int(c.v) == (0 if wants == "common" else 1) and not c.has("spell") and is_spare_copy(c) and not c.get("worn", false))      # 1.26.0: Uncommons and nothing rarer: they are printed by the dozen now
	pool.sort_custom(func(a, b): return card_value(a) < card_value(b)); var out := []; var left := {}
	for c in pool:                                                      # keep one of each: a card is spare only while another copy stays behind
		var k := "%s:%d" % [String(c.sp), int(c.v)]
		if not left.has(k): left[k] = state.cards.filter(func(o): return o.sp == c.sp and int(o.v) == int(c.v)).size()
		if int(left[k]) > 1: out.append(c); left[k] = int(left[k]) - 1
	return out
func can_ship(id: String) -> int:
	if dist_why(id) != "": return 0
	var o := order(id); return mini(int(o.n) - int(o.sent), _ship_pool(id).size())
func ship(id: String) -> int:
	## Sends everything that can go toward this week's order. Returns the gold paid for it. Filling the order pays a tenth over and raises your standing.
	var n := can_ship(id)
	if n <= 0: return 0
	var o := order(id); var d := dist_def(id); var pool := _ship_pool(id); var gold := 0.0
	for i in n:                                                         # 1.26.0: at today's price, and what they take counts on the market, though less than a sale in town
		if String(d.wants) == "pack": gold += float(Packs.price(pool[i])) * float(d.pay); Packs.sold(pool[i], 0.25)
		else: gold += float(market_price(pool[i])) * float(d.pay); market_sold(pool[i], 0.25); remove_card(pool[i])
	o["sent"] = int(o.sent) + n
	if int(o.sent) >= int(o.n): gold *= 1.1; ops().standing[id] = mini(5, int(ops().standing.get(id, 0)) + 1); add_rep(10)
	if GrandHall.has("trade"): gold *= 1.1
	var paid := Coin.q(gold); o["paid"] = int(o.paid) + paid; earn(paid); state.stats["wholesale"] = int(state.stats.get("wholesale", 0)) + n; changed.emit(); return paid

# ------------------------------------------------------------------ bringing customers in: appeal, the sign, fliers, reputation and the day's events
## 0.90.0: trimmed. The shop front's banners, awning and lights come with the sign over the door (one upgrade, not two); the town crier
## and word of mouth are gone; the Window Display and the Skylight add appeal. See _retire_market90 for what an older save gets back.
func market() -> Dictionary:
	if not state.has("market"): state["market"] = {"fliers": 0, "boards": {}}
	return state.market
const FRONT_SIGN := {"banner": 1, "awning": 2, "lights": 3}      # 0.90.0: what goes up outside with each sign
func front_has(id: String) -> bool: return sign_tier() >= int(FRONT_SIGN.get(id, 99))
func fliers() -> int: return int(market().get("fliers", 0))
func print_fliers() -> bool:
	if not pay(DB.FLIER_COST): return false
	market()["fliers"] = fliers() + int(DB.TRAFFIC.flier_batch); changed.emit(); return true
func board_days(id: String) -> int: return maxi(0, int((market().boards as Dictionary).get(id, -1)) - int(state.day))      # days a flier on this board has left
func boards_up() -> int:
	var n := 0
	for id in DB.BOARDS:
		if board_days(id) > 0: n += 1
	return n
func post_flier(id: String) -> bool:
	if fliers() <= 0 or board_days(id) >= int(DB.TRAFFIC.flier_days): return false
	market()["fliers"] = fliers() - 1; market().boards[id] = int(state.day) + int(DB.TRAFFIC.flier_days); changed.emit(); return true
func traffic_sources() -> Array:
	## Everything that brings people to the door, for the Marketing page: [what, "add" or "mul", how much, a note]. Added shares are summed; multipliers apply to the total.
	var out := []; var t: Dictionary = DB.TRAFFIC; var ap := prosperity()
	var sa := shop_appeal(); var ca := curb_appeal(); var mix := appeal_traffic(); var w_c := ca * Decor.CURB_TRAFFIC; var w_s := sa * Decor.SHOP_TRAFFIC      # 0.93.0: shared between the inside and the street by what each puts in
	out.append(["Appeal", "add", mix * (w_s / (w_s + w_c)) if w_s + w_c > 0.0 else 0.0, "%d inside, %s" % [int(sa), Decor.level_name(ap).to_lower()]])
	if ca > 0.0: out.append(["Storefront", "add", mix * w_c / (w_s + w_c), "%d from your windows, sidewalk and paint" % int(ca)])
	out.append(["Reputation", "add", float(t.rank) * rep_rank(), "rank %d" % rep_rank()])
	if GrandHall.has("ground"): out.append(["Grand Card Hall", "add", 0.15 if GrandHall.has("base") else 0.05, "the talk of the town"])
	if GrandHall.has("bell"): out.append(["The Hall's bell", "add", 0.2, "heard all over town"])
	if float(DB.SIGNS[sign_tier()].traffic) > 0.0: out.append([String(DB.SIGNS[sign_tier()].name), "add", float(DB.SIGNS[sign_tier()].traffic), "the sign over your door"])
	if boards_up() > 0: out.append(["Fliers", "add", float(t.board) * boards_up(), "on %d of %d notice boards" % [boards_up(), DB.BOARDS.size()]])
	if Crew.crowd() > 0.0: out.append(["Showman at the counter", "add", Crew.crowd(), String(Crew.clerk().name)])
	if rank_traffic() > 1.0: out.append(["Reputation perk", "mul", rank_traffic(), "rank %d" % rep_rank()])
	if float(DB.PRICE_TIERS[price_tier()][2]) != 1.0: out.append(["%s prices" % String(DB.PRICE_TIERS[price_tier()][0]), "mul", 1.0 / float(DB.PRICE_TIERS[price_tier()][2]), ""])
	if GrandHall.has("dome"): out.append(["The Hall's dome", "mul", 1.5, "seen from every street"])
	if event_on(): out.append(["Tournament at your Play Tables", "mul", 1.8, "today only"])
	if launch_on(): out.append(["Set launch day", "mul", 2.0, "today only"])
	if rival_slow(): out.append(["Lost to your rival last week", "mul", 1.0 / 1.08, "this week"])
	return out
func traffic() -> float:
	## How many times busier the shop is than a new shop nobody has heard of.
	var add := 1.0; var mul := 1.0
	for src in traffic_sources():
		if String(src[1]) == "add": add += float(src[2])
		else: mul *= float(src[2])
	return add * mul
func customers_per_day() -> float: return DB.DAY_LEN * (DB.SHOP_CLOSE - DB.SHOP_OPEN) / 24.0 / customer_gap()      # over the hours the shop is open

func cellar_cap() -> int:
	var n := 0
	for b in state.buildings:
		if b.type == "cellar_hatch": n += 4 + 4 * int(b.lvl)
	return n
func cellar_cards() -> Array: return state.cards.filter(func(c): return c.get("cellar", false))
func vintage(card: Dictionary) -> float:
	## What a card has gained from its nights in the cellar. It keeps this when it is brought back up.
	return minf(1.0 if GrandHall.has("vault") else 0.5, 0.02 * int(card.get("laid", 0)))
func cellar_night() -> void:
	for c in cellar_cards(): c["laid"] = mini(cellar_most(), int(c.get("laid", 0)) + 1)
func cellar_most() -> int: return 50 if GrandHall.has("vault") else 25                    # how many nights a card goes on gaining
func has_loft() -> bool: return state.get("loft", false)
func buy_loft() -> bool:
	if has_loft() or int(state.hall_level) < 4 or not pay(DB.LOFT_COST): return false
	state["loft"] = true; changed.emit(); return true

# ------------------------------------------------------------------ the rival: Vellum & Vane, across the square
func week() -> int: return (int(state.day) - 1) / 7
# ---- 2.1.0: the week. The shop is closed on Saturday and Sunday: no customers, no staff, no wages, and nothing falls due. ("There should be weekends where the shop isnt open, and
# players have time to do other things.") Only the frame of it: what there might be to do on a weekend comes later.
var all_week := false           # the tests of everything else: every day is a working day
func weekday(d := -1) -> int: return posmod((int(state.day) if d < 0 else d) - 1, 7)      # 0 is Monday, 5 and 6 the weekend
func weekend(d := -1) -> bool: return not all_week and weekday(d) >= 5
func day_name(d := -1, short := false) -> String: var n := String(DB.WEEK[weekday(d)]); return n.left(3) if short else n
func open_day(d: int) -> int:
	## That day, or the Monday after it if the shop is closed then.
	while weekend(d): d += 1
	return d
func open_days(from: int, to: int) -> int:
	## How many working days there are after one day, up to and with another.
	var n := 0
	for d in range(from + 1, to + 1): if not weekend(d): n += 1
	return n
func due_in(n: int) -> int:
	## The day that is n working days from now.
	var d := int(state.day)
	for i in n: d = open_day(d + 1)
	return open_day(d)
func trade_week() -> int: return week() if all_week else (int(state.day) + 1) / 7      # the week as the shops count it: it is over on Friday night
# ---- 2.2.2: a day with the shop closed to customers ("have the option to have the shop be closed to the public for the day (workers can still work)"). The staff come in, are paid and work
# as always; nobody comes in off the street. Chosen in the window at the start of the day (MorningWindow), at the sign by the door or on the Today page (Town.set_shut), and over by the next morning.
func _shut_on(d: int) -> bool: var c = state.get("closed_day", 0); return (c is int or c is float) and int(c) == d
func shut_today() -> bool: return _shut_on(int(state.day)) and not weekend()
func shut_why() -> String: var h := host(); return "Your tournament is today. Players buy in at the counter." if not h.is_empty() and int(h.day) == int(state.day) and String(h.phase) == "reg" else ""      # why it cannot be closed today, or ""
func keep_shut(on: bool) -> bool:
	## Closed to customers for the rest of the day, or open after all. Before 2 it is only noted down; between 2 and 8 the sign turns at once.
	if weekend() or not (before_open() or shop_hours()) or (on and shut_why() != ""): return false
	if on == shut_today() and bool(state.get("shop_open", false)) == (shop_hours() and not on): return true
	if on and before_open() and not shut_today(): _quiet_goals()
	state["closed_day"] = int(state.day) if on else 0; state["closed_all"] = on and before_open(); state["shop_open"] = shop_hours() and not on; changed.emit(); return true
func rival() -> Dictionary:
	## The race for the week's takings: {week, from (your takings when it began), target (what they will take), wins, losses, last, slow, owned}.
	if not state.has("rival"): state["rival"] = {"week": trade_week(), "from": int(state.stats.earned), "target": int(350.0 * int(state.hall_level) * (1.0 + 0.15 * rep_rank())), "wins": 0, "losses": 0, "last": "", "slow": -1, "owned": false}
	return state.rival
func rival_mine() -> int: return int(state.stats.earned) - int(rival().from)
func rival_days_left() -> int: return 7 - weekday() if all_week else (5 - weekday() if not weekend() else 5)      # 2.1.0: working days
func rival_theirs() -> int:
	## What they have taken so far this week: it comes in steadily, a fifth of their week each working day.
	if weekend(): return 0
	var into: float = float(weekday()) + clampf(fmod(float(state.time), DB.DAY_LEN) / DB.DAY_LEN, 0.0, 1.0)
	return int(float(rival().target) * into / (7.0 if all_week else 5.0))
func rival_slow() -> bool: return not rival().owned and int(rival().slow) == trade_week()
func rival_tick() -> void:
	## Each morning: the branch pays in if it is yours; and when a week is over (2.1.0: on Saturday morning), the race is settled and a new one begins.
	var r := rival()
	if r.owned:
		var inc := Coin.q(branch_income()); state.gold += inc; toast.emit("Your second branch earned %s gold." % Coin.s(inc), "gold"); r.week = trade_week(); return
	if trade_week() == int(r.week): return
	var mine := rival_mine(); var theirs := int(r.target)
	if mine >= theirs:
		r.wins = int(r.wins) + 1; r.last = "won"; add_rep(40); r.target = int(maxf(theirs * 1.25, mine * 0.85))
		news.emit("You outsold Vellum & Vane, %s gold to %s." % [Coin.s(mine), Coin.s(theirs)], "gold")
	else:
		r.losses = int(r.losses) + 1; r.last = "lost"; r.slow = trade_week(); r.target = int(theirs * 1.08)
		news.emit("Vellum & Vane outsold you, %s gold to %s." % [Coin.s(theirs), Coin.s(mine)], "house")
	r.week = trade_week(); r.from = int(state.stats.earned)
func can_buy_rival() -> String:
	## Why you cannot buy them out yet, or "" if you can.
	var r := rival()
	if r.owned: return "It is yours."
	if int(r.wins) < 4: return "Outsell them in %d more week%s first." % [4 - int(r.wins), "" if 4 - int(r.wins) == 1 else "s"]
	if int(state.hall_level) < 5: return "Expand your own shop to level 5 first."
	return "" if funds() >= Coin.q(DB.RIVAL_PRICE) else "Needs %s gold." % Coin.s(DB.RIVAL_PRICE)
func buy_rival() -> bool:
	if can_buy_rival() != "": return false
	_take(int(DB.RIVAL_PRICE)); rival()["owned"] = true; add_rep(200); toast.emit("Vellum & Vane is now your second branch.", "house"); changed.emit(); return true
func branch_income() -> int: return 200 + 40 * rep_rank()
func rival_stock() -> Array:
	## What is on their shelves today: three good cards, at their prices. [{uid, card, price}]
	if int(state.get("rival_day", -1)) != int(state.day):
		state["rival_day"] = int(state.day); state["rival_stock"] = []
		var r := RandomNumberGenerator.new(); r.seed = hash([state.seed, state.day, "rival"]); var keep := rng; rng = r; var isles := isles_seen()
		for i in 3:
			var isle: String = isles[r.randi() % isles.size()]; var inst := make_inst(roll_species(isle), max(1, level_of(isle)), 3.0)
			var card := {"uid": uid(), "sp": inst.sp, "v": int(inst.v), "mods": [], "lvl": int(inst.lvl), "grade": "essence", "gen": 0, "stall": false, "show": false, "bond": 0, "bonus": 1.0, "mint": false, "art": r.randi() % 100000}
			state.rival_stock.append({"uid": uid(), "card": card, "price": Coin.q(int(card_value(card) * 1.35) + 5)})
		rng = keep
	return state.rival_stock
func buy_rival_card(o: Dictionary) -> bool:
	if not state.get("rival_stock", []).has(o) or funds() < Coin.q(int(o.price)): return false
	_take(Coin.q(o.price)); state.cards.append(o.card); state.rival_stock.erase(o); mark_seen(o.card.sp, int(o.card.v)); mark_owned(o.card.sp); changed.emit(); return true

# ------------------------------------------------------------------ sets of your own
func my_sets() -> Array: return state.get("my_sets", [])
func set_run() -> Dictionary: return state.get("set_run", {})
func set_species() -> Array:
	## The best sound card you hold of each kind of creature, dearest first: what a set can be drawn from.
	var best := {}
	for c in state.cards:
		if c.get("worn", false): continue
		if not best.has(c.sp) or card_value(c) > card_value(best[c.sp]): best[c.sp] = c
	var out: Array = best.values(); out.sort_custom(func(a, b): return card_value(a) > card_value(b)); return out
func set_worth(species: Array) -> int:
	## What one pack of the set is worth: five Common cards at the going rate for its creatures. The rack adds its usual margin.
	var total := 0.0
	for sp in species: total += float(value_of({"sp": sp, "v": 0, "mods": [], "lvl": max(1, level_of(String(DB.species[sp].biome)))}, "essence"))
	return maxi(40, int(total / maxf(1.0, float(species.size())) * 5))      # a set's pack is five Commons
func set_packs() -> int: return 12 + 2 * rep_rank()
func set_cost(species: Array) -> Dictionary: return {"paper": 60, "ink_k": 30, "ink_c": 10, "ink_m": 10, "ink_y": 10, "gold": 600 + int(set_worth(species) * set_packs() * 0.6)}
func set_why(nm: String, species: Array) -> String:
	if not has_building("type_desk"): return "You need a Typesetter's Desk."
	if not set_run().is_empty(): return "A set is already at the printer."
	if nm.strip_edges().length() < 3: return "Give the set a name."
	if species.size() != DB.SET_SIZE: return "Choose %d creatures (%d chosen)." % [DB.SET_SIZE, species.size()]
	return "" if can_pay(set_cost(species)) else "You can't afford the printer yet."
func commission_set(nm: String, species: Array) -> bool:
	if set_why(nm, species) != "": return false
	pay(set_cost(species)); state["set_run"] = {"name": nm.strip_edges(), "species": species.duplicate(), "due": due_in(2), "packs": set_packs(), "worth": set_worth(species)}
	changed.emit(); return true
func launch_on() -> bool: return int(state.get("launch_day", -99)) == int(state.day)
func launch_tick() -> void:
	## The morning the print run comes back: the packs go on the rack, and the town turns up for launch day.
	var run := set_run()
	if run.is_empty() or int(state.day) < int(run.due): return
	for i in int(run.packs): boosters().append({"uid": uid(), "v": int(run.worth) + rng.randi_range(-6, 6)})
	if not state.has("my_sets"): state["my_sets"] = []
	state.my_sets.append({"name": run.name, "species": run.species, "day": int(state.day), "packs": int(run.packs)}); state.erase("set_run"); state["launch_day"] = int(state.day); add_rep(30)
	news.emit("Launch day for %s! %d packs arrived.%s" % [String(run.name), int(run.packs), "" if rack_level() > 0 else " Sell them from a Goods Rack."], "gold"); changed.emit()

func jobs() -> int:
	var n := line_cap()                                              # 0.88.0: Card Production takes one for each machine of the line
	for b in state.buildings:
		if needs_hand(b) and b.get("on", true): n += 1
	return n

func assign_workers() -> void:
	## Which stations have someone at them. A hand whose station has been sold is left with nothing to do until you post them again.
	staffed.clear(); var live := {}; var has_line := false
	for b in state.buildings:
		if needs_hand(b): live[str(int(b.uid))] = b
		if on_line(b): has_line = true
	_line_posts()                                                    # 0.88.0: anyone still posted to one machine of the line is on Card Production
	for h in state.crew:
		var p := String(h.post); var in_shop := Crew.here(h)            # 1.19.0: whoever was not paid today keeps their post and is not at it; 2.0.1: nor out of hours
		if p == "line":                                              # 0.88.0: the machine they are at right now is the one being worked
			if not has_line: h["post"] = ""; h.erase("at"); h.erase("job"); continue
			var m = line_machine(h)
			if in_shop and m != null and m.get("on", true) and on_line(m): staffed[int(m.uid)] = true
			else: h.erase("at"); h.erase("job")
			continue
		if p == "" or p == "counter" or p.begins_with("gather"): continue
		if p == "dock":
			if lots_owned() == 0: h["post"] = ""
			continue
		if not live.has(p): h["post"] = ""
		elif in_shop and live[p].get("on", true): staffed[int(live[p].uid)] = true

func lvl_speed(b: Dictionary) -> float: return float(DB.TIER_SPEED[clampi(int(b.lvl), 1, 5)])      # a better machine is a faster one

func upgrade_cost(b: Dictionary) -> Dictionary:
	## 0.80.0: a Display Case or Singles Binder is made bigger the way a machine is made better: from the next tier of what it is built of.
	return model_cost(b)

var _food_t := 0.0
# ------------------------------------------------------------------ 0.76.0: meals. Everyone eats one a day: each of the staff from the stock, as soon as
# there is one, and you when you choose to. A member of staff who has not eaten works at half speed until they do. Having eaten, you are a little
# hardier and quicker until tomorrow. Meals are cooked in the Staff Kitchen (or bought from the bakery, at a price).
func bare_stations() -> int:
	## Stations switched on with nobody posted at them. Worked out from the staff list itself, so it is right for a joiner and at night too.
	return state.buildings.filter(func(b): return needs_hand(b) and b.get("on", true) and hand_at(str(int(b.uid))) == null).size() + (1 if line_bare() else 0)      # 0.88.0: Card Production with nobody on it counts as one
func eaters() -> Array: return [] if weekend() else state.crew.filter(func(h): return String(h.get("post", "")) != "" and Crew.paid(h) and not Crew.has(h, "frugal"))      # 1.19.0: who needs a meal today
func any_unfed() -> bool: return meals_in_stock() <= 0 and eaters().any(func(h): return not fed(h))      # with a meal in stock they are fed at once, so this is only ever true with none
func attention() -> Array:
	## 0.77.0: what in the shop is waiting for you, most pressing first: [{icon, text, btn, act}]. act is "open", "fill", "load:<uid>" or "tab:<page>" ("" for nothing to press).
	var out := []; var idle: int = state.crew.filter(func(h): return String(h.get("post", "")) == "").size()
	var bare: int = bare_stations()
	var unfed: int = eaters().filter(func(h): return not fed(h)).size()
	if shop_hours() and not state.get("shop_open", false) and not shut_today(): out.append({"icon": "house", "text": "You closed the shop for today", "btn": "Open", "act": "open"})
	if not Crew.unpaid().is_empty(): out.append({"icon": "wages", "text": "%d staff not paid today. They stayed home." % Crew.unpaid().size(), "btn": "Pay %s" % Coin.s(Crew.owed()), "act": "wages"})      # 1.19.0
	if Crew.waiting() > 0: out.append({"icon": "promote", "text": "%s ready for a promotion" % ("1 of your staff is" if Crew.waiting() == 1 else "%d of your staff are" % Crew.waiting()), "btn": "Staff", "act": "tab:Staff"})
	if idle > 0 and bare > 0: out.append({"icon": "hammer", "text": "%d staff without a job, %d station%s empty" % [idle, bare, "" if bare == 1 else "s"], "btn": "Fill jobs", "act": "fill"})
	elif idle > 0: out.append({"icon": "hammer", "text": "%d staff have no job" % idle, "btn": "Staff", "act": "tab:Staff"})
	var dry := Loads.waiting()                                         # 1.15.0: machines somebody is at with nothing in them, and stock to load them with
	if not dry.is_empty(): out.append({"icon": "hammer", "text": "The %s is empty" % String(DB.BUILDINGS[dry[0].type].name) if dry.size() == 1 else "%d machines are empty" % dry.size(), "btn": "Load", "act": "load:%d" % int(dry[0].uid)})
	if unfed > 0 and meals_in_stock() <= 0: out.append({"icon": "food", "text": "%d staff not fed: no meals in stock" % unfed, "btn": "", "act": ""})
	if not crates().is_empty(): out.append({"icon": "booster", "text": "%d crate%s waiting to be unloaded" % [crates().size(), "" if crates().size() == 1 else "s"], "btn": "Operations", "act": "tab:Operations"})
	if not repairs_ready().is_empty(): out.append({"icon": "paper", "text": "%d repair%s to mail back" % [repairs_ready().size(), "" if repairs_ready().size() == 1 else "s"], "btn": "Mail", "act": "mail"})      # 0.90.0
	var rl: Array = repairs().filter(func(o): return String(o.stage) == "in")
	if not rl.is_empty(): out.append({"icon": "hammer", "text": "%d repair%s to restore%s" % [rl.size(), "" if rl.size() == 1 else "s", ", %d late" % rl.filter(func(o): return int(o.due) < int(state.day)).size() if rl.any(func(o): return int(o.due) < int(state.day)) else ""], "btn": "", "act": ""})
	if not fresh_cards().is_empty(): out.append({"icon": "paper", "text": "%d finished card%s in the bin" % [fresh_cards().size(), "" if fresh_cards().size() == 1 else "s"], "btn": "", "act": ""})
	var lv := int(state.hall_level)
	if lv + 1 < DB.HALL_UPGRADES.size() and can_pay(DB.HALL_UPGRADES[lv + 1].cost): out.append({"icon": "star", "text": "You can afford a bigger shop", "btn": "Grow", "act": "tab:Grow"})
	return out
func meals_in_stock() -> int:
	var n := 0
	for m in DB.MEAL_ORDER: n += count(m)
	return n
func fed(h: Dictionary) -> bool: return int(h.get("fed", -1)) == int(state.day) or Crew.has(h, "frugal")
func fed_at(b: Dictionary) -> bool:
	var h = worker_of(b); return h == null or fed(h)
func staff_fed() -> int: return eaters().filter(func(h): return fed(h)).size()
func feed_staff() -> int:
	var n := 0
	for h in eaters():                                              # whoever has no work today eats at home
		if fed(h): continue
		var m := ""                                                   # 0.82.0: the plainest meal there is; the good dishes are saved for you
		for mo in DB.MEAL_ORDER:
			if m == "" and usable(mo) > 0: m = mo
		if m == "": break
		h["fed"] = int(state.day); n += 1
		state["meal_n"] = int(state.get("meal_n", 0)) + 1
		if not (has_study("rations") and int(state.meal_n) % 2 == 0): state.items[m] = count(m) - 1
	return n
func full() -> float: return clampf(float(state.player.get("full", 0.0)), 0.0, 100.0)      # 0.82.0: the food bar, 0 to 100
func player_fed() -> bool: return full() > 0.0
func full_step(dt_clock: float) -> void:
	## The bar empties as the clock runs (not while you sleep). When it runs out, the dish's bonus goes with it.
	if full() <= 0.0: return
	state.player["full"] = maxf(0.0, full() - 100.0 * dt_clock / DB.FULL_DAY)
	if full() <= 0.0: state.player["dish"] = ""; recalc(); changed.emit()
func best_meal(at_home := true) -> String:
	## The best dish you could eat now: what you carry, or in your shop the stock too. "" for none.
	var best := ""
	for m in DB.MEAL_ORDER:
		if (have(m) if at_home else carried(m)) > 0: best = m
	return best
func eat_why(at_home := true, id := "") -> String:
	## at_home: in your shop, where a meal can come from the stock; anywhere else it has to be one you carry.
	if id == "": id = best_meal(at_home)
	if id == "" or not DB.MEALS.has(id): return "No meals. Cook some in the Staff Kitchen." if at_home else "You are not carrying a meal."
	if full() >= 90.0: return "You are already full."
	if (have(id) if at_home else carried(id)) <= 0: return "You have none." if at_home else "You are not carrying one."
	return ""
func eat(at_home := true, id := "") -> bool:
	if id == "": id = best_meal(at_home)
	if eat_why(at_home, id) != "": return false
	if carried(id) > 0: bag_add(id, -1)
	elif not pay({id: 1}): return false
	state.player["full"] = minf(100.0, full() + float(DB.MEALS[id].fill))
	if int(DB.MEALS[id].tier) >= int(DB.MEALS.get(String(state.player.get("dish", "")), {"tier": -1}).tier): state.player["dish"] = id
	state.player["fed"] = int(state.day); recalc(); changed.emit(); return true
var _dock_t := 0.0
func sim_buildings(dt: float, boost_uid: int) -> void:
	dock_step(dt)                                                    # the crates by the door are carried in one at a time by whoever is on Deliveries
	task_step(dt)                                                    # 1.5.0: someone sent to a station goes back to their own work once it has none
	# (0.81.0: no gathering by staff: see the Gathering Company)
	Crew.late_pay()                                                  # 1.19.0: whoever stayed home unpaid comes in once there is gold for them
	assign_workers(); by_staff = true
	if work_hours(): feed_staff()                                    # 0.76.0: a meal a day each, taken from the stock as soon as there is one
	hungry = eaters().any(func(h): return not fed(h))
	line_step(dt)                                                    # 0.88.0: Card Production works the vat, the mill, the press and the table itself
	restock_step(dt)                                                 # 0.88.0: and the clerk puts finished cards out, if you have said to
	repair_step()                                                    # 0.90.0: and takes the money for repairs while you are out
	var cap := item_cap()
	for b in state.buildings:
		var d: Dictionary = DB.BUILDINGS[b.type]; var id := int(b.uid)
		var boosted := id == boost_uid
		var alone: bool = not staffed.has(id) and not boosted and has_fit(b, "hopper")      # a feed hopper keeps it going with nobody there
		var works: bool = staffed.has(id) or boosted or alone; by_staff = not boosted
		if b.has("topup"): Loads.top_up(b)                              # 1.15.0: kept loaded from the stock, if you said to
		if on_line(b): works = alone or boosted                          # 0.88.0: a line machine with someone at it was worked in line_step
		var speed := (0.4 if alone else (1.0 if boosted else shift_pace())) * (1.25 if project("line_shaft") else 1.0) * lvl_speed(b) * knack_speed(b) * skill_speed(b) * mood() * (DB.HUNGRY_PACE if (not boosted and not fed_at(b)) else 1.0) * (4.0 if boosted else 1.0) * (1.2 if has_relic("fungal") else 1.0)
		if d.kind == "press" and has_study("printer"): speed *= 2.0
		match d.kind:
			"prod":
				if not works: continue
				b.prog = float(b.get("prog", 0.0)) + dt * speed / (float(d.rate) * float(DB.PACE.station))
				while b.prog >= 1.0:
					var out_ok := true
					for k in d.out:
						if count(k) >= cap: out_ok = false
					var pay_with := {}
					if d.has("in"): pay_with = d["in"]
					elif d.has("in_any"):
						pay_with = {"_": 1}
						for opt in d.in_any:
							if can_pay(opt): pay_with = opt; break
					if not out_ok or pay_with.has("_") or not can_pay(pay_with): b.prog = 1.0; break
					if not thrift(b): pay(pay_with)
					for k in d.out: state.items[k] = min(cap, count(k) + int(d.out[k]) * twice(b))
					if d.has("bonus") and rng.randf() < float(d.bonus[1]): state.items[d.bonus[0]] = min(cap, count(d.bonus[0]) + 1)
					if d.has("bonus2"):
						for bb in d.bonus2:
							if rng.randf() < float(bb[1]): state.items[bb[0]] = min(cap, count(bb[0]) + 1)
					b.prog -= 1.0
			"recipe":
				if not works: continue
				var rc: Dictionary = d.recipes[clampi(int(b.get("recipe", 0)), 0, d.recipes.size() - 1)]
				if not Loads.can(b, rc["in"]): b.prog = 0.0; continue        # 1.15.0: with nothing loaded it stands still
				b.prog = float(b.get("prog", 0.0)) + dt * speed / (float(d.rate) * float(DB.PACE.station))
				while b.prog >= 1.0:
					var okk := Loads.can(b, rc["in"])
					for k in rc.out:
						if count(k) >= cap: okk = false
					if not okk: b.prog = 1.0 if Loads.can(b, rc["in"]) else 0.0; break
					if not thrift(b): Loads.pay(b, rc["in"])
					for k in rc.out: state.items[k] = min(cap, count(k) + int(rc.out[k]) * twice(b))
					b.prog -= 1.0
			"paper":
				if not works: continue
				var pu := paper_use(b)
				if not Loads.can(b, pu) or count("paper") >= cap: b.prog = min(float(b.get("prog", 0.0)), 0.0); continue
				b.prog = float(b.get("prog", 0.0)) + dt * speed / (float(d.rate) * float(DB.PACE.station))
				while b.prog >= 1.0:
					b.prog -= 1.0
					if not Loads.can(b, pu) or count("paper") >= cap: b.prog = 0.0; break
					if not thrift(b): Loads.pay(b, pu)
					add_made("paper", twice(b))
			"ink":
				if not works: continue
				if mill_pick(b) == "": b.prog = min(float(b.get("prog", 0.0)), 0.0); continue
				b.prog = float(b.get("prog", 0.0)) + dt * speed / (float(d.rate) * float(DB.PACE.station))
				while b.prog >= 1.0:
					b.prog -= 1.0
					if grind(b, mill_pick(b), 0.0, twice(b)) <= 0: b.prog = 0.0; break
			"press":
				if not works: continue
				if next_proof(b).is_empty(): b.prog = min(float(b.get("prog", 0.0)), 0.0); continue
				b.prog = float(b.get("prog", 0.0)) + dt * speed / (float(d.rate) * float(DB.PACE.station))
				while b.prog >= 1.0:
					b.prog -= 1.0
					if print_next(b).is_empty(): b.prog = 0.0; break
			"cut":
				if not works: continue
				if line_at(1).is_empty(): b.prog = min(float(b.get("prog", 0.0)), 0.0); continue
				b.prog = float(b.get("prog", 0.0)) + dt * speed / (float(d.rate) * float(DB.PACE.station))
				while b.prog >= 1.0:
					b.prog -= 1.0
					if cut_next(b).is_empty(): b.prog = 0.0; break
			"restore":
				if works: HalfDone.work(b, dt * speed / (float(d.rate) * float(DB.PACE.station)))      # 2.0.1: how far a card has come stays with the card, whoever leaves it
				else: HalfDone.rest(b)
			"mail":
				if not works: continue
				b.prog = float(b.get("prog", 0.0)) + dt * speed / (float(d.rate) * float(DB.PACE.station))
				if b.prog >= 1.0:
					b.prog = 0.99 if Crew.doubles(worker_of(b)) else 0.0
					if not repairs_ready().is_empty(): mail_repair(repairs_ready()[0]); continue      # 0.90.0: restored repairs go back to their owners first
					for o in mail_orders().duplicate():
						if send_mail(o, true) > 0: break
			"seal":
				if not works or not Packs.ready() or Packs.next(true).is_empty(): b.prog = min(float(b.get("prog", 0.0)), 0.0); continue      # a hand seals only spare duplicates: your one copy of anything is left alone
				b.prog = float(b.get("prog", 0.0)) + dt * speed / (float(d.rate) * float(DB.PACE.station))
				if b.prog >= 1.0:
					b.prog = 0.0
					var pk := Packs.seal(true)
					if not pk.is_empty() and Crew.doubles(worker_of(b)): Packs.again(pk)
	by_staff = false
	Buyers.away(dt)                                                  # 1.26.0: while you are out, the clerk serves the same customers you would

# ------------------------------------------------------------------ npc towns and prices
func town(biome: String) -> Dictionary:
	if not state.towns.has(biome): state.towns[biome] = {"found": false, "day": -1, "stock": [], "wanted": [], "rep": 0, "goods": {}}
	var t: Dictionary = state.towns[biome]
	if int(t.day) != int(state.day): _restock(biome, t)
	return t

func _restock(biome: String, t: Dictionary) -> void:
	t.day = int(state.day); t.stock = []
	var r := RandomNumberGenerator.new(); r.seed = hash([state.seed, biome, state.day])
	var keep := rng; rng = r
	for i in 6:
		var inst := make_inst(roll_species(biome), int(biome_level.get(biome, 1)), 2.2)
		t.stock.append({"uid": -(i + 1), "sp": inst.sp, "v": inst.v, "mods": [], "lvl": inst.lvl, "grade": "living", "gen": 0, "stall": false})
	t.wanted = []
	var others := []
	for b in DB.BIOMES:
		if b != biome: others.append(b)
	for i in 3:
		var ob: String = others[r.randi_range(0, others.size() - 1)]
		var wsp := roll_species(ob)
		if not t.wanted.has(wsp): t.wanted.append(wsp)
	t.goods = {"paper": 8, "potion": 4, "hide": 6}                   # 0.79.0: no meals: they are cooked, or bought dear at the bakery. 2.1.3: and hides
	for r3 in [3, 2, 1]:                                             # (the kind from the farthest region you have been to, too)
		if range(12).any(func(l): return region_of(DigThemes.zone(l)) == r3 and DigLift.been(l)): t.goods[String(DB.REGION_RAW.hide[r3])] = 4; break
	var gl: Dictionary = t.get("glut", {})
	for k in gl.keys():
		gl[k] = float(gl[k]) * 0.5
		if float(gl[k]) < 0.03: gl.erase(k)
	t.glut = gl
	rng = keep

func biome_dist(a: String, b: String) -> float:
	## How foreign one island's creatures are on another: 0 at home, up to about 1 between the tamest and the wildest.
	if a == b: return 0.0
	return 0.2 + abs(int(biome_level.get(a, 1)) - int(biome_level.get(b, 1))) / 10.0

func _jitter(biome: String, sp: String) -> float:
	var h := hash([state.seed, state.day, biome, sp])
	return 0.88 + float(abs(h) % 1000) / 1000.0 * 0.24

func sell_price(card: Dictionary, biome: String, fee := 0.0) -> int:
	var t := town(biome); var s = DB.species[card.sp]
	var m: float = 0.7 if s.biome == biome else 1.0 + 1.1 * biome_dist(s.biome, biome)
	if t.wanted.has(card.sp): m *= 1.8
	m /= 1.0 + float(t.get("glut", {}).get(card.sp, 0.0))
	m *= _jitter(biome, card.sp) * (1.0 + min(0.15, float(t.rep) / 4000.0)) * (1.0 - fee) * (1.08 if has_study("bargain") else 1.0)
	return Coin.q(card_value(card) * m)

func buy_price(card: Dictionary, biome: String, fee := 0.0) -> int:
	return max(2, int(round(card_value(card) * 1.4 * _jitter(biome, card.sp) * (1.0 + fee))))

func _station_recipes(type: String) -> Array:
	## Every [uses, makes] a station can run.
	var d: Dictionary = DB.BUILDINGS[type]; var out := []
	match String(d.kind):
		"prod":
			if d.has("in_any"):
				for o in d.in_any: out.append([o, d.out])
			else: out.append([d.get("in", {}), d.out])
		"recipe":
			for rc in d.recipes: out.append([rc["in"], rc.out])
		"paper": out.append([{"fiber": 3}, {"paper": 1}])
		"ink":
			for p in DB.PIGMENT: out.append([{p: 1}, {String(DB.PIGMENT[p][0]): int(DB.PIGMENT[p][1])}])
	return out
func made_at(id: String) -> Array:
	## The stations that make a thing, as [station type, what it is made from], cheapest station first.
	var out := []
	for type in DB.BUILD_ORDER:
		if not DB.BUILDINGS.has(type): continue
		for rc in _station_recipes(type):
			if (rc[1] as Dictionary).has(id): out.append([type, rc[0]])
	return out
func goes_into(id: String) -> Array:
	## What a thing is used to make, at any station.
	var out := []
	for type in DB.BUILD_ORDER:
		if not DB.BUILDINGS.has(type): continue
		for rc in _station_recipes(type):
			if (rc[0] as Dictionary).has(id):
				for k in rc[1]:
					if DB.ITEMS.has(k) and not out.has(k): out.append(k)
	return out
func cost_words(cost: Dictionary) -> String:
	var parts := []
	for k in cost: parts.append("%s %s" % [Coin.s(cost[k]) if String(k) == "gold" else str(int(cost[k])), Jobs.plural(String(DB.ITEMS[k][0]).to_lower(), int(cost[k])) if DB.ITEMS.has(k) else String(k)])
	return ", ".join(parts)

func goods_price(id: String) -> int: return Coin.q(int(DB.HIDES[id]) if DB.HIDES.has(id) else int(DB.SELL_PRICE[id] * 2.2) + 2)

func sell_card(card: Dictionary, biome: String, fee := 0.0) -> int:
	var p := sell_price(card, biome, fee); market_sold(card, 0.25); remove_card(card); earn(p)
	var t := town(biome); var gl: Dictionary = t.get("glut", {}); gl[card.sp] = float(gl.get(card.sp, 0.0)) + 0.14 * (1.0 + 0.5 * int(card.v)); t.glut = gl
	town(biome).rep = int(town(biome).rep) + p; state.stats.sold += 1; flag("sell"); return p

func buy_card(card: Dictionary, biome: String, fee := 0.0) -> bool:
	var p := buy_price(card, biome, fee)
	if funds() < Coin.q(p): return false
	_take(Coin.q(p)); town(biome).stock.erase(card)
	var c := card.duplicate(true); c.uid = uid(); state.cards.append(c); mark_seen(c.sp, c.v); mark_owned(c.sp); changed.emit(); return true

# ------------------------------------------------------------------ clock
## A day runs from 6 in the morning, when you wake, to 10 at night, when the blimp dock shuts: about twenty minutes. 1.26.0: customers come from 2 to 8, so the
## morning is for printing, building and going out, and the evening for the tavern and the zones. 0.89.0: nobody falls asleep where they stand any more.
signal opened_up                      # 2 pm: the shop has opened
signal night_fell                     # 8 pm: the shop has shut
signal fell_asleep(late: bool)        # kept for the tests and older code; nothing in the clock sends it since 0.89.0
func hour() -> float: return fmod(state.time, DB.DAY_LEN) / DB.DAY_LEN * 24.0
func is_night() -> bool: return hour() < 5.5 or hour() > 20.5
func clock_text(h := -1.0) -> String:
	## The time as people say it: "9:40 pm".
	if h < 0.0: h = hour()
	var hh := int(h) % 24; var mm := int(fmod(h, 1.0) * 60.0) / 10 * 10
	return "%d:%02d %s" % [12 if hh % 12 == 0 else hh % 12, mm, "am" if hh < 12 else "pm"]
func day_of(t: float) -> int: return int(floor((t - DB.DAY_LEN * DB.DAY_START / 24.0) / DB.DAY_LEN)) + 1      # a day begins at 6 am, not at midnight
func shop_hours() -> bool: var h := hour(); return h >= DB.SHOP_OPEN and h < DB.SHOP_CLOSE and not weekend()      # 1.26.0: customers come in from 2 to 8
var all_hours := false          # the tests of what staff do: they work round the clock, at the pace of old
func shift_pace() -> float: return 1.0 if all_hours else float(DB.SHIFT_PACE)
func work_hours() -> bool: var h := hour(); return all_hours or (h >= DB.SHIFT_FROM and h < DB.SHIFT_TO and not weekend())      # 2.0.1: the staff are at work: one shift, noon to 8 (they came in at 6 and stayed until the shop closed)
func run_hours() -> bool: var h := hour(); return h >= DB.DAY_START and h < DB.SHOP_CLOSE       # a machine that needs nobody (a feed hopper) runs from 6 until the shop closes
var closing := false             # 8 o'clock has struck and somebody is still in the shop: the clerk sees them out (Town)
func dock_hours() -> bool: var h := hour(); return h >= DB.DAY_START and h < DB.NIGHT           # the blimp flies
func before_open() -> bool: var h := hour(); return h >= DB.DAY_START and h < DB.SHOP_OPEN and not weekend()      # today's customers are still to come
func after_midnight() -> bool: return hour() < DB.DAY_START
func can_sleep() -> bool: var h := hour(); return h >= DB.BED_FROM or h < DB.DAY_START or weekend()      # 2.1.0: on a weekend at any hour
func opens_at() -> String:
	## When the shop opens next: "2:00 pm", "Monday at 2:00 pm".
	var d := open_day(int(state.day) + (0 if hour() >= DB.DAY_START and hour() < DB.SHOP_CLOSE else 1)); return clock_text(DB.SHOP_OPEN) if d - int(state.day) <= 1 and not weekend() else "%s at %s" % [day_name(d), clock_text(DB.SHOP_OPEN)]
func late_fare() -> int: return int(DB.LATE_FARE) if after_midnight() else 0
func tick(dt: float) -> void:
	full_step(dt)                                                    # 0.82.0: each player's own food bar, a joiner's too
	if Net.client(): return                                           # the clock is the host's
	Net.air_on(Net.SHOP); _host_tick(dt); Net.air_off()               # 1.9.0: what the clock brings (the shop shutting, a new day, a tournament) is told to everyone playing
func _host_tick(dt: float) -> void:
	var h0 := hour(); state.time += dt; state.play_time = float(state.get("play_time", 0.0)) + dt; var h1 := hour()
	host_tick()                                                       # 1.6.0: the tournament you are hosting
	if not weekend() and not shut_today() and h0 < DB.SHOP_OPEN - 1.0 and h1 >= DB.SHOP_OPEN - 1.0: news.emit("The shop opens in an hour.", "house")
	if h0 < DB.SHOP_OPEN and h1 >= DB.SHOP_OPEN: _open_up()
	if state.get("shop_open", false) and h0 < DB.SHOP_CLOSE - 1.0 and h1 >= DB.SHOP_CLOSE - 1.0: news.emit("The shop closes in an hour.", "house")
	if h0 < DB.SHOP_CLOSE and h1 >= DB.SHOP_CLOSE: _night()
	if h0 > 12.0 and h1 < 12.0: news.emit("It's past midnight. A new day starts at %s." % clock_text(DB.DAY_START), "map")      # (the dig test: no blimp to miss)
	var d := day_of(state.time)                                       # 0.89.0: no more falling asleep at 2 am: stay up as long as you like, and the day turns at 6
	if d != int(state.day):
		state.day = d; _new_day(); changed.emit()

func _open_up() -> void:
	## 2 pm: the shop opens by itself, Monday to Friday, unless it stays closed today.
	if weekend(): return
	if shut_today(): news.emit("The shop stays closed today.", "house"); return
	state["shop_open"] = true; news.emit("The shop is open until %s." % clock_text(DB.SHOP_CLOSE), "house"); opened_up.emit(); changed.emit()
func _night() -> void:
	## 8 pm. The sign is turned, whoever is in the shop is served and leaves, the staff go home.
	state["shop_open"] = false; var t := today()
	if weekend(): night_fell.emit(); changed.emit(); return
	if int(t.gold) > 0: news.emit("The shop is closed. Today: %d card%s, %s gold." % [int(t.sold), "" if int(t.sold) == 1 else "s", Coin.s(int(t.gold))], "house")
	elif not shut_today(): news.emit("The shop is closed for the night.", "house")
	elif not state.crew.is_empty(): news.emit("Your staff have gone home.", "house")      # 2.2.2: the door was shut all day, and somebody has been at work behind it
	night_fell.emit(); changed.emit()
func skip_to(h: float) -> void:
	## 1.26.0: waiting for the shop to open: the clock runs on to an hour later today, and the staff go on working meanwhile.
	if Net.client() or hour() >= h: return
	var left := (h - hour()) * DB.DAY_LEN / 24.0; at_shop = false
	while left > 0.0:
		var s := minf(1.0, left); left -= s; _host_tick(s + (0.01 if left <= 0.0 else 0.0))
		if run_hours(): sim_buildings(s, 0)

func sleep(late := false) -> Dictionary:
	## To bed. (See sleep_through for the rest of a weekend at once.) The clock jumps to 6 the next morning and the new day begins. Returns what the night cost: {"fare": gold paid to be brought home}.
	var fare := 0
	if late: fare = mini(funds(), Coin.q(DB.LATE_FARE)); _take(fare)
	var day_now := floorf((float(state.time) - DB.DAY_LEN * DB.DAY_START / 24.0) / DB.DAY_LEN)      # the day that is ending, counted from 6 am
	state.time = (day_now + 1.0) * DB.DAY_LEN + DB.DAY_LEN * DB.DAY_START / 24.0 + 0.5
	state.player.hp = 99999.0; state["slept"] = int(state.get("slept", 0)) + 1
	var d := day_of(state.time)
	if d != int(state.day): state.day = d; _new_day()
	state["shop_open"] = false; recalc(); changed.emit(); return {"fare": fare}

func sleep_through() -> Dictionary:
	## 2.1.0: straight to Monday morning. Each day passes as it would: machines that need nobody go on working.
	var out := {}
	while weekend(): skip_to(DB.SHOP_CLOSE); out = sleep()
	return out

func gallery_cap() -> int: return 4 + 2 * int(state.hall_level)
func gallery_pay(c: Dictionary) -> float: return card_value(c) * 0.03 * (1.0 + prosperity() / 200.0)      # what a day's visitors pay to see one card
func gallery_income() -> float:
	var t := 0.0; var seen := {}                                       # 1.26.0: nobody pays to see the same card twice
	for c in state.cards:
		if c.get("show", false) and not seen.has(mkey(c)): seen[mkey(c)] = true; t += gallery_pay(c)
	return t
func _new_day() -> void:
	Net.air_on(Net.SHOP); _day_turns(); Net.air_off()
func _day_turns() -> void:
	var ops_news := ops_tick()                                         # the properties did a day's work overnight
	var door := exhibition_income()
	if door > 0: earn(door); news.emit("Exhibition Hall: %s gold." % Coin.s(door), "coin")
	if not ops_news.is_empty(): news.emit("Your deliveries are outside your shop door." if not crates().is_empty() else "Deliveries: " + String(ops_news[0]), "house")
	for dd in DB.DISTRIBUTORS: order(String(dd.id))
	var gone := {}                                                    # trees and rocks are back, all but the ones that never grow again (World.once)
	for k in state.get("cut", {}): if int(state.cut[k]) >= World.NEVER: gone[k] = state.cut[k]
	state["cut"] = gone; state["chips"] = {}
	var off := weekend(int(state.day) - 1)                             # 2.1.0: yesterday the shop was closed
	if weekend(): tip("weekend", "The shop is closed on Saturday and Sunday. Nobody works, and nobody is paid."); news.emit("It's %s. The shop is closed until Monday." % day_name(), "house")
	if tour_day(): news.emit("The Regional Championship is tonight at the Champions' Hall. Doors open at 5 pm.", "star")      # 1.2.0, 1.6.0
	var hn := host()
	if not hn.is_empty() and int(hn.day) == int(state.day) and String(hn.phase) == "reg": news.emit("Tonight at 5 pm: your %s. Players buy in at the counter." % String(DB.TOURNEYS[int(hn.tier)].name), "star")
	var income := gallery_income()
	if income >= 1.0 and has_building("museum") and not off and not (_shut_on(int(state.day) - 1) and state.get("closed_all", false)): earn(int(income)); news.emit("Gallery: %s gold." % Coin.s(int(income)), "gold")
	if not off: auction_night(); staff_night()
	market_day(); cellar_night(); rival_tick(); launch_tick(); bounties(); orders(); mail_orders(); trade_ins()
	var vend := vending_night()
	if int(vend[0]) > 0: news.emit("Vending Machine: %d pack%s, %s gold." % [int(vend[0]), "" if int(vend[0]) == 1 else "s", Coin.s(int(vend[1]))], "gold")
	var y: Dictionary = state.get("today", {})
	if int(y.get("sold", 0)) > 0: news.emit("Yesterday: %s sold for %s gold." % [DB.n(int(y.sold), "card"), Coin.s(int(y.gold))], "gold")
	Crew.pay_day(); today()                                            # 1.19.0: out of what has come in

# ------------------------------------------------------------------ the trade: reputation, customers, prices, orders and goals
signal ranked_up(rank: int)

func rep() -> int: return int(state.get("rep", 0))
func rep_rank() -> int:
	## 1 to 12: how well the shop is thought of.
	var r := 1
	for i in DB.REP_RANKS.size():
		if rep() >= int(DB.REP_RANKS[i][0]): r = i + 1
	return r
func rep_span() -> Array:
	## [reputation into this rank, reputation this rank takes]; [1, 1] at the top.
	var r := rep_rank()
	if r >= DB.REP_RANKS.size(): return [1, 1]
	return [rep() - int(DB.REP_RANKS[r - 1][0]), int(DB.REP_RANKS[r][0]) - int(DB.REP_RANKS[r - 1][0])]

func add_rep(n: int) -> void:
	if n == 0 or state.is_empty(): return
	var before := rep_rank(); state["rep"] = max(0, rep() + n); today()["rep"] = int(today().get("rep", 0)) + n
	if rep_rank() > before:
		if rep_rank() > int(state.get("rank_top", 1)): Ranks.rose(rep_rank())
		var r := rep_rank(); Net.air_on(Net.SHOP); var ttl := String(DB.REP_RANKS[r - 1][1]).to_lower(); news.emit("%s is now %s." % [state.town_name, ttl if ttl.begins_with("known across") else DB.an(ttl)], "star"); Net.air_off()
	changed.emit()

func order_slots() -> int: return order_room(rep_rank()) + best_level("preorder_desk")
func order_room(r: int) -> int: return 0 if r < 2 else (1 if r < 4 else (2 if r < 6 else (3 if r < 10 else 4)))      # 1.18.0: what the shop's rank alone gives
func order_rank_next() -> int:
	## 1.18.0: the next rank that gives room for one more special order, or 0.
	for r in range(rep_rank() + 1, DB.REP_RANKS.size() + 1): if order_room(r) > order_room(rep_rank()): return r
	return 0
func wrote(who: String) -> int: return int((state.get("wrote", {}) as Dictionary).get(who, 0))      # 1.18.0: how many orders you have filled for one of the people who write
func _wrote(who: String) -> void:
	if not state.has("wrote"): state["wrote"] = {}
	state.wrote[who] = wrote(who) + 1
func price_tier() -> int: return clampi(int(state.get("price_tier", 1)), 0, 2) if rep_rank() >= 3 else 1
func rank_price() -> float: var r := rep_rank(); return 1.1 if r >= 12 else (1.05 if r >= 9 else 1.0)
func rank_traffic() -> float: var r := rep_rank(); return 1.25 if r >= 11 else (1.2 if r >= 7 else 1.0)
func rank_patience() -> float: return 1.5 if rep_rank() >= 5 else 1.0

var sure_sale := false           # tests: every customer who finds something buys it
func buy_chance(kind: String, exact := false, who := {}) -> float:
	## How likely a customer is to buy what they have picked out, from 0 to 1. A browser often only looks; someone who found exactly what they asked for,
	## and a regular who knows you, buy far more often.
	if sure_sale: return 1.0
	var p: float = float(DB.BUY_CHANCE.get(kind, 0.6)) + (float(DB.BUY_EXACT) if exact else 0.0) + 0.01 * rep_rank() + loyal_buy(who) + perk("warm_welcome") + perk("house_favorite")
	return clampf(p * snack_k(who), 0.2, 0.97)
func snack_k(c: Dictionary) -> float: return float(DB.SNACK_BUY) if c.get("fed", false) else 1.0      # 0.90.0: a customer the Snack Bar served buys 20% more readily
func loyal_buy(c: Dictionary) -> float: return 0.04 * float(hearts(c.get("who", {})))      # a regular who likes the shop buys more often: up to 20% more

# ------------------------------------------------------------------ professions: what you get better at by doing it yourself
signal prof_up(id: String, level: int)
func prof(id: String) -> Dictionary:
	## Each tamer's own (0.48.0): it is kept with the rest of their character, so playing together everyone learns their own trade.
	var pl: Dictionary = state.player
	if not pl.has("profs"): pl["profs"] = {}
	if not pl.profs.has(id): pl.profs[id] = {"xp": 0, "lvl": 1}
	return pl.profs[id]
func prof_level(id: String) -> int: return clampi(int(prof(id).lvl), 1, DB.PROF_MAX)
func prof_need(lvl: int) -> int: return 150 + 120 * lvl      # 0.48.0: about four times what it was (40 + 25 a level)
#                # experience from this level to the next
func prof_span(id: String) -> Array: return [int(prof(id).xp), prof_need(prof_level(id))]
func prof_gain(id: String, n: int) -> void:
	## Experience in a profession, from doing its work yourself.
	if state.is_empty() or not DB.PROFS.has(id) or n <= 0: return
	var pr := prof(id)
	if int(pr.lvl) >= DB.PROF_MAX: return
	pr.xp = int(pr.xp) + n
	while int(pr.lvl) < DB.PROF_MAX and int(pr.xp) >= prof_need(int(pr.lvl)):
		pr.xp = int(pr.xp) - prof_need(int(pr.lvl)); pr.lvl = int(pr.lvl) + 1
		news.emit(("%s level %d. Press %s to choose a perk." % [String(DB.PROFS[id][0]), int(pr.lvl), key_name("profs")]) if DB.PROF_TIERS.has(int(pr.lvl)) else "%s is now level %d." % [String(DB.PROFS[id][0]), int(pr.lvl)], "star"); prof_up.emit(id, int(pr.lvl))
	if int(pr.lvl) >= DB.PROF_MAX: pr.xp = 0
	changed.emit()
func perks_of(id: String, tier_i: int) -> Array:
	var out := []
	for k in DB.PROF_PERKS:
		if String(DB.PROF_PERKS[k][0]) == id and int(DB.PROF_PERKS[k][1]) == tier_i: out.append(k)
	return out
func has_prof_perk(id: String) -> bool: return not state.is_empty() and ((state.player as Dictionary).get("prof_perks", []) as Array).has(id)
func perk(id: String) -> float:
	## How much a profession perk is worth to you: its figure if you picked it, otherwise nothing.
	return float(DB.PROF_PERKS[id][4]) if (not state.is_empty() and DB.PROF_PERKS.has(id) and has_prof_perk(id)) else 0.0
func perk_why(id: String) -> String:
	## Why a perk cannot be picked, or "".
	var pk: Array = DB.PROF_PERKS[id]; var need: int = int(DB.PROF_TIERS[int(pk[1])])
	if has_prof_perk(id): return "Yours"
	for other in perks_of(String(pk[0]), int(pk[1])):
		if has_prof_perk(other): return "You chose %s" % String(DB.PROF_PERKS[other][2])
	return "" if prof_level(String(pk[0])) >= need else "Needs %s level %d" % [String(DB.PROFS[pk[0]][0]), need]
func pick_perk(id: String) -> bool:
	if not DB.PROF_PERKS.has(id) or perk_why(id) != "": return false
	if not state.player.has("prof_perks"): state.player["prof_perks"] = []
	state.player.prof_perks.append(id); changed.emit(); return true
func perks_ready() -> int:
	## How many perks are waiting to be picked.
	var n := 0
	for id in DB.PROF_ORDER:
		for ti in DB.PROF_TIERS.size():
			if prof_level(id) >= int(DB.PROF_TIERS[ti]) and not perks_of(id, ti).any(func(k): return has_prof_perk(k)): n += 1
	return n
func bench_ease(game: String) -> float:
	## How wide the green zones of a bench are for you: a little wider for every level of its profession, and wider again with the perk for it.
	var id := String(DB.BENCH_PROF.get(game, ""))
	if id == "": return 1.0
	return 1.0 + 0.02 * float(prof_level(id) - 1) + perk({"paper": "steady_frame", "ink": "steady_pestle", "print": "light_touch", "cut": "steady_knife"}[id])

# ------------------------------------------------------------------ regulars: the people who come in have names, and remember you
func regulars() -> Array:
	if not state.has("regulars"): state["regulars"] = []
	return state.regulars
func hearts(who: Dictionary) -> int: return clampi(int(who.get("loyal", 0)) / int(DB.LOYAL.heart), 0, 5) if not who.is_empty() else 0
func visitor(kind: String, isle := "") -> Dictionary:
	## Who the next customer of this kind is: someone who has been in before, or a new face, who is then remembered.
	## 1.21.0: nobody comes in again until a few days have gone by (DB.RETURN_DAYS), and while few people know the shop nearly everyone is new. In a new game the
	## same two or three used to come back several times a day.
	var back: Array = regulars().filter(func(r): return String(r.kind) == kind and int(r.get("in", 0)) == 0 and int(state.day) - int(r.get("day", 0)) >= int(DB.RETURN_DAYS[1 if hearts(r) >= 3 else 0]))
	if not back.is_empty() and randf() < (float(DB.RETURN_CHANCE) + 0.02 * rep_rank()) * minf(1.0, float(back.size()) / 10.0):
		var total := 0.0
		for r in back: total += return_weight(r)
		var x := randf() * total
		for r in back:
			x -= return_weight(r)
			if x <= 0.0: return r
		return back[0]
	var used := {}
	for r in regulars(): used[String(r.name)] = true
	var look := _new_look(kind); var names: Array = DB.names(Looks.fem(Looks.visitor(kind, look))).filter(func(n): return not used.has(n))
	var fresh_id := uid()
	var fresh := {"id": fresh_id, "uid": fresh_id, "name": String(names[randi() % names.size()]) if not names.is_empty() else "Visitor %d" % (regulars().size() + 1), "kind": kind, "look": look, "hue": snappedf(randf(), 0.01),
		"isle": isle, "visits": 0, "loyal": 0, "known": false, "talked": 0, "day": int(state.day)}
	regulars().append(fresh)
	if regulars().size() > DB.REGULAR_CAP:                             # the town only keeps track of so many: the stranger you know least is forgotten
		var drop: Dictionary = {}
		for r in regulars():
			if is_same(r, fresh) or int(r.get("in", 0)) != 0: continue
			if drop.is_empty() or int(r.loyal) < int(drop.loyal) or (int(r.loyal) == int(drop.loyal) and int(r.day) < int(drop.day)): drop = r
		if not drop.is_empty(): regulars().erase(drop)
	return fresh
func _new_look(kind: String) -> int:
	## 1.21.0: how a new face looks: like nobody who has been in lately, as far as there are looks enough.
	var n: int = {"kid": Looks.d().get("children", ["child_a"]).size(), "collector": DB.COLLECTORS.size(), "patron": DB.FINE_FOLK.size()}.get(kind, DB.TOWNSFOLK.size()); var lately := {}
	var rs := regulars(); var plain: bool = not kind in ["kid", "collector", "patron"]
	for i in range(rs.size() - 1, maxi(-1, rs.size() - 1 - n * (1 if plain else 4)), -1):
		var k := String(rs[i].kind)
		if k == kind or (plain and not k in ["kid", "collector", "patron"]): lately[posmod(int(rs[i].look), n)] = true
		if lately.size() >= n - maxi(2, n / 6): break
	var free: Array = range(n).filter(func(q): return not lately.has(q)); return int(free[randi() % free.size()]) if not free.is_empty() else randi() % n
func _reps330(d: Dictionary) -> void:
	## 1.21.0: the ranks ask for more reputation. A save from before keeps its rank and its way to the next one.
	if d.get("reps330", false): return
	d["reps330"] = true; var rep_ := int(d.get("rep", 0)); var last: int = DB.REP_WAS.size() - 1
	for i in range(last, -1, -1):
		if rep_ < int(DB.REP_WAS[i]): continue
		var into := float(rep_ - int(DB.REP_WAS[i])); var lo := int(DB.REP_RANKS[i][0])
		d["rep"] = lo + (int(into) if i == last else int(into / float(int(DB.REP_WAS[i + 1]) - int(DB.REP_WAS[i])) * float(int(DB.REP_RANKS[i + 1][0]) - lo))); return
func normal_names(d: Dictionary) -> void:
	## 1.21.0: everyday names for the people an older save remembers. Each keeps the first letter of the one they had; whoever writes for a card has the name that took the old one's place.
	var ok := {}; var used := {}
	for n in DB.CUSTOMER_W + DB.CUSTOMER_M: ok[n] = true
	for r in d.get("regulars", []): if ok.has(String(r.name)): used[String(r.name)] = true
	for r in d.get("regulars", []):
		if ok.has(String(r.name)): continue
		var was := String(r.name); var pool: Array = DB.names(Looks.fem(Looks.visitor(String(r.kind), int(r.get("look", 0))))).filter(func(n): return not used.has(n))
		if pool.is_empty(): continue
		var same: Array = pool.filter(func(n): return String(n)[0] == was[0]); r["name"] = String(same[0] if not same.is_empty() else pool[int(r.get("id", 0)) % pool.size()]); used[String(r.name)] = true
		for o in d.get("repairs", []): if int(o.get("who", 0)) == int(r.get("id", -1)): o["name"] = String(r.name)
	for key in ["orders", "mail"]:
		for o in d.get(key, []): if typeof(o) == TYPE_DICTIONARY and DB.ORDER_WAS.has(String(o.get("who", ""))): o["who"] = String(DB.ORDER_NAMES[DB.ORDER_WAS.find(String(o.who))])
	var wrote_: Dictionary = d.get("wrote", {}) if d.get("wrote") is Dictionary else {}
	for i in DB.ORDER_WAS.size(): if wrote_.has(DB.ORDER_WAS[i]): wrote_[DB.ORDER_NAMES[i]] = int(wrote_.get(DB.ORDER_NAMES[i], 0)) + int(wrote_[DB.ORDER_WAS[i]]); wrote_.erase(DB.ORDER_WAS[i])
func return_weight(r: Dictionary) -> float:
	## How likely someone who has been in before is to be the next one back: the ones who like the shop most, far more than a stranger you never spoke to.
	return 1.0 + float(r.get("loyal", 0)) / 20.0 if (r.get("known", false) or int(r.get("loyal", 0)) > 0) else float(DB.STRANGER_WEIGHT)
func people_met() -> int: return regulars().filter(func(r): return r.get("known", false)).size()
func loyal_add(who: Dictionary, why: String) -> int:
	## A regular thinks better, or worse, of the shop. Returns the change.
	if who.is_empty(): return 0
	var n: int = int(DB.LOYAL.get(why, 0)); var before := hearts(who); who["loyal"] = clampi(int(who.get("loyal", 0)) + n, 0, 100)
	if hearts(who) > before and who.get("known", false): toast.emit("%s likes your shop more now: %d of 5 hearts." % [String(who.name), hearts(who)], "star")
	return n
func who_name(who: Dictionary, kind := "browser") -> String:
	return String(who.name) if (not who.is_empty() and who.get("known", false)) else "A %s" % String(DB.PATRONS[kind].name).to_lower()
# ------------------------------------------------------------------ 1.27.0: one price for everything somebody carries up to the counter
# The player was sold two cards and thought it was one: only the first lay on the counter, and only that was haggled over. Now there is one offer, for all of it.
#   c.card, c.price       what they came for, and its ticket      c.also [{card, price}]   the other cards, each at its ticket      c.goods   off the rack
#   c.lot                 what they offer for all of it together (haggle_setup), and what it goes up from
func lot_cards(c: Dictionary) -> Array: return ([c.card] if c.has("card") else []) + (c.get("also", []) as Array).map(func(a): return a.card)
func lot_ticket(c: Dictionary) -> int: return Coin.q(c.get("price", 0)) + also_total(c) + goods_total(c.get("goods", []))      # every ticket added up
func lot_price(c: Dictionary) -> int: return int(c.lot) if c.has("lot") else lot_ticket(c)
func lot_worth(c: Dictionary) -> int: return int(c.worth) if c.has("worth") else int(c.full) if c.has("full") else lot_cards(c).reduce(func(n, k): return n + worth(k), 0) + goods_total(c.get("goods", []))      # what it is all worth today (2.1.4: there is no other price; a friend's game is told it by the host's)
func lot_words(c: Dictionary) -> String:
	## What the price is for, said after it: "" for one card.
	var n := lot_cards(c).size()
	if not (c.get("goods", []) as Array).is_empty(): return " for everything"
	return "" if n <= 1 else (" for both" if n == 2 else " for all %d" % n)
static func shares(tickets: Array, total: int) -> Array:
	## A price for several things, shared out among them by what each has on its ticket: whole gold, at least one each, and never a coin more or less than the total.
	var sum := 0; var out := []; var over := []
	for t in tickets: sum += int(t)
	for i in tickets.size(): var s := float(tickets[i]) * total / maxf(1.0, float(sum)); out.append(maxi(10, Coin.down(s))); over.append([s - Coin.down(s), i])
	over.sort_custom(func(a, b): return a[0] > b[0] or (a[0] == b[0] and a[1] < b[1])); var left := total; for s in out: left -= int(s)
	var k := 0
	while left >= 10: out[over[k % over.size()][1]] += 10; left -= 10; k += 1
	while left <= -10:
		var most := 0
		for i in out.size(): if int(out[i]) > int(out[most]): most = i
		if int(out[most]) <= 10: break
		out[most] = int(out[most]) - 10; left += 10
	return out

# ------------------------------------------------------------------ haggling: back and forth, nobody storms out over one question
## 2.3.0: nobody pays more than a card is worth today ("Customers shouldnt pay over market price- if theyre keen that just means theyll be more willing to buy at higher price").
## They open with an offer under it, and you can ask for more, up to the whole of it. How keen they are (c.keen, 0 to 1) is how near to the full price they would go: somebody keen
## all the way or nearly, somebody lukewarm hardly past their offer.
const KEEN := {"collector": 0.12, "patron": 0.15, "tourist": 0.08, "player": 0.06}
func keen_goes(k: float) -> float: return minf(1.0, 0.72 + 0.34 * pow(clampf(k, 0.0, 1.0), 0.8))      # the share of the full price somebody this keen would pay
func haggle_setup(c: Dictionary) -> void:
	## What this customer would pay for the lot at most (their limit) and how many counter-offers they will sit through. Set once, when you start serving them.
	if c.has("limit"): return
	var who: Dictionary = c.get("who", {}); var kind := String(c.get("kind", "browser")); var hs := hearts(who); var full := maxi(10, lot_worth(c) if c.has("card") else lot_ticket(c)); c["full"] = full
	var likes: bool = c.has("card") and (c.get("fond", false) or People.fond(who, c.card))
	var k := clampf(randf() * 0.75 + (0.2 if c.get("exact", false) else 0.0) + (0.15 if likes else 0.0) + 0.04 * float(hs) + float(KEEN.get(kind, 0.0)) + minf(0.05, prosperity() / 1200.0) + perk("silver_tongue") + 0.01 * float(prof_level("charisma") - 1), 0.0, 1.0)
	c["keen"] = k; c["looks"] = k + randf_range(-0.12, 0.12); var goes := keen_goes(k)
	c["open"] = clampi(Coin.q(float(full) * (goes - randf_range(0.03, 0.15))), 10, full); c["lot"] = int(c.open); c["limit"] = clampi(Coin.down(float(full) * goes + 5.0), int(c.open), full)
	c["pat"] = maxi(1, 2 + (1 if hs >= 3 else 0) + int(perk("patient_ear")) + (1 if kind in ["collector", "patron"] else 0) - (1 if kind == "kid" else 0)); c["pat0"] = int(c.pat)
func haggle_asks(c: Dictionary) -> Array:
	## The prices you can name: a third of the way from their offer to what it is worth, two thirds, and the full price itself, in whole gold. None if they offer all of it already.
	var p := lot_price(c); var full := lot_worth(c); var out := []
	for q in [0.35, 0.7, 1.0]:
		var v := mini(full, Coin.q(float(p) + float(full - p) * q))
		if v > p and not out.has(v): out.append(v)
	return out
func haggle_mood(c: Dictionary) -> String:
	## How keen they look: the one clue to how far they would go. 2.1.2: it is only how they look, and a little off either way.
	var k := float(c.get("looks", c.get("keen", 0.5))); return "keen" if k >= 0.66 else ("interested" if k >= 0.36 else "lukewarm")
func haggle_range(c: Dictionary) -> Array:
	## With Read the room: the limit, to within a twentieth either way.
	var l := float(c.limit); return [maxi(int(c.lot), Coin.down(l * 0.96)), mini(lot_worth(c), Coin.q(l * 1.04))]
func haggle_ask(c: Dictionary, ask: int) -> Dictionary:
	## You name a price. At or under their limit, they take it. A little over it, they come half the way up; well over it, they stay where they are and are a little less willing than they
	## were. Every no costs patience, and out of patience their last offer stands. Returns {"res": deal | close | mid | final, "price"}.
	haggle_setup(c)
	if c.get("settled", false): return {"res": "final", "price": int(c.lot)}
	ask = mini(ask, lot_worth(c))
	if ask <= int(c.limit):
		c["lot"] = maxi(int(c.lot), ask); c["settled"] = true; c["deal"] = true
		prof_gain("charisma", 4 + int(100.0 * (float(ask) / maxf(1.0, float(c.open)) - 1.0) / 3.0)); return {"res": "deal", "price": int(c.lot)}
	var more := ask - int(c.limit); var res := "close" if float(more) / float(c.limit) <= 0.04 or more <= 10 else "mid"; var before := int(c.lot); c["pat"] = int(c.pat) - 1
	if res == "close": c["lot"] = maxi(before, Coin.down(lerpf(float(before), float(c.limit), 0.5) + 5.0))
	else: c["limit"] = maxi(before, int(c.limit) - Coin.q(float(lot_worth(c)) * 0.03))
	if int(c.lot) > before: prof_gain("charisma", 2)
	if int(c.pat) <= 0: c["settled"] = true; res = "final"
	return {"res": res, "price": int(c.lot)}
func lot_more(c: Dictionary, card: Dictionary) -> void:
	## 2.3.0: one more card goes with the rest, at the same share of its price as they were paying already.
	haggle_setup(c); var was := float(lot_worth(c)); var t := ticket(card); var k := (was + t) / maxf(1.0, was); card["held"] = true
	if not c.has("also"): c["also"] = []
	(c.also as Array).append({"card": card, "price": t}); c["full"] = int(was) + t
	for q in ["open", "lot", "limit"]: c[q] = mini(int(c.full), Coin.q(float(c[q]) * k))
	c["also_gold"] = also_total(c); c["also_words"] = also_words(c)

const NEEDS_BUYERS := ["sold", "gold", "served", "rare", "exact", "goods"]      # what a goal of the day counts that takes a customer
func _goal_pool(r: RandomNumberGenerator) -> Array:
	var pool: Array = DB.DAILY.duplicate()
	if order_slots() == 0: pool = pool.filter(func(g): return g[0] != "order")
	if hands() > 0 and r.randf() < 0.5: pool = pool.filter(func(g): return g[0] != "served")
	if not _already("bed"): pool = pool.filter(func(g): return g[0] != "harvest")      # (nothing grows yet)
	if not has_building("restoration_table"): pool = pool.filter(func(g): return g[0] != "restore")
	return pool
func _goal(g: Array, r: RandomNumberGenerator) -> Dictionary:
	var scale := clampf(0.05 + 0.07 * rep_rank() + 0.04 * int(state.hall_level), 0.0, 1.0); var n := int(round(lerpf(float(g[2]), float(g[3]), scale * r.randf_range(0.6, 1.0))))
	if g[0] == "gold": n = int(round(n / 50.0)) * 50
	return {"id": g[0], "ev": g[1], "n": max(1, n), "prog": 0, "done": false, "text": (String(g[4]) % Coin.s(max(1, n))) if String(g[0]) == "gold" else (String(g[6]) if n <= 1 and g.size() > 6 else String(g[4]) % max(1, n)), "gold": int(max(10.0, float(g[5]) * max(1, n) * 0.5)), "rep": 5 + 2 * rep_rank()}
func _quiet_goals() -> void:
	## 2.2.2: the shop stays closed all day: a goal that needs a customer makes way for one that doesn't.
	var t := today(); var r := RandomNumberGenerator.new(); r.seed = hash([state.seed, state.day, "shut"]); var had: Array = t.goals.map(func(g): return String(g.id)); var pool := _goal_pool(r).filter(func(g): return not String(g[1]) in NEEDS_BUYERS and not had.has(String(g[0])))
	for i in t.goals.size():
		if not pool.is_empty() and not t.goals[i].done and String(t.goals[i].ev) in NEEDS_BUYERS: t.goals[i] = _goal(pool.pop_at(r.randi() % pool.size()), r)
func today() -> Dictionary:
	## The day's tally: what was sold, taken and lost, and how the day's goals stand.
	if not state.has("today") or int(state.today.get("day", -1)) != int(state.day):
		if state.has("today") and int(state.today.get("sold", 0)) + int(state.today.get("lost", 0)) > 0: state["yesterday"] = state.today
		var r := RandomNumberGenerator.new(); r.seed = hash([state.seed, state.day, "daily"]); var pool := _goal_pool(r); var goals := []
		if weekend(): pool = pool.filter(func(g): return not String(g[1]) in NEEDS_BUYERS)      # 2.1.0: nothing that needs a customer
		for i in 3: goals.append(_goal(pool.pop_at(r.randi() % pool.size()), r))
		state["today"] = {"day": int(state.day), "sold": 0, "gold": 0, "lost": 0, "rep": 0, "best": 0, "goals": goals}
	return state.today

func note(ev: String, n := 1) -> void:
	## Something happened that the day's goals count: a sale, gold taken, a card imbued, an enemy beaten.
	if state.is_empty(): return
	var t := today()
	for g in t.goals:
		if String(g.ev) == ev and not g.done:
			g.prog = int(g.prog) + n
			if int(g.prog) >= int(g.n): g.done = true; earn(int(g.gold)); add_rep(int(g.rep)); Net.air_on(Net.SHOP); toast.emit("Goal completed: %s  (+%s gold, +%d reputation)" % [String(g.text), Coin.s(int(g.gold)), int(g.rep)], "check"); Net.air_off()

func set_bonus(card: Dictionary) -> float:
	## A card from an island whose set you have completed is worth a twentieth more: you are known for them.
	return 1.05 if state.get("sets", []).has(String(DB.species[card.sp].biome)) else 1.0

func set_progress(biome: String) -> Array:
	## 0.56.0: a zone's set no longer asks for every creature in it. Its creatures are of several kinds (four-legged, birds, slimes and so on):
	## print two different creatures of each kind (or the one, where the zone has only one of that kind) and the set is complete.
	var have := 0; var need := 0; var kinds := {}
	for sp in DB.by_biome.get(biome, []):
		var k := String(DB.species[sp].plan)
		if not kinds.has(k): kinds[k] = [0, 0]
		kinds[k][1] = int(kinds[k][1]) + 1
		if state.get("owned", {}).has(sp): kinds[k][0] = int(kinds[k][0]) + 1
	for k in kinds: need += mini(2, int(kinds[k][1])); have += mini(mini(2, int(kinds[k][1])), int(kinds[k][0]))
	return [have, need]
func set_missing(biome: String) -> String:
	## What a zone's set still wants, in words: "1 more four-legged creature, 1 bird".
	var kinds := {}; var out: PackedStringArray = []
	for sp in DB.by_biome.get(biome, []):
		var k := String(DB.species[sp].plan)
		if not kinds.has(k): kinds[k] = [0, 0]
		kinds[k][1] = int(kinds[k][1]) + 1
		if state.get("owned", {}).has(sp): kinds[k][0] = int(kinds[k][0]) + 1
	for k in kinds:
		var left := mini(2, int(kinds[k][1])) - int(kinds[k][0])
		if left > 0: out.append("%d more %s" % [left, String(DB.KIND_WORDS.get(k, k))])
	return ", ".join(out)

func _check_set(biome: String) -> void:
	if not DB.BIOMES.has(biome) or state.get("sets", []).has(biome): return
	var pr := set_progress(biome)
	if pr[1] > 0 and pr[0] >= pr[1]:
		var done: Array = state.get("sets", []); done.append(biome); state["sets"] = done; add_rep(60); earn(200 * level_of(biome))
		news.emit("Set complete: %s. Its cards sell for 5%% more." % DB.BIOME[biome].name, "book")

func roll_patron() -> Dictionary:
	## Who walks in. Returns {kind, isle}: the kind of customer, and for a traveller the island they are fond of.
	var r := rep_rank(); var pool := []; var total := 0.0
	for k in DB.PATRONS:
		if r >= int(DB.PATRONS[k].rank) or (k == "player" and event_on()): pool.append(k); total += _patron_w(k)
	var x := randf() * total; var kind := "browser"
	for k in pool:
		x -= _patron_w(k)
		if x <= 0.0: kind = k; break
	var seen: Array = DB.BIOMES.filter(func(b): return town(b).found)
	return {"kind": kind, "isle": String(seen[randi() % seen.size()]) if (kind == "tourist" and not seen.is_empty()) else String(state.start_biome)}

func suits(card: Dictionary, kind: String, isle: String) -> bool:
	match kind:
		"kid": return int(card.v) == 0 and String(card.get("finish", "")) == "" and int(card.get("slab", 0)) == 0
		"collector": return int(card.v) >= 2 or String(card.get("finish", "")) != "" or int(card.get("slab", 0)) > 0
		"tourist": return String(DB.species[card.sp].biome) == isle
		"patron": return int(card.v) >= 3
	return true

# ---- special orders: named customers who want one particular card, and pay well for it
func orders_new() -> int:
	## Letters in the Letter Box that nobody has looked at yet.
	var read: Array = state.get("orders_read", [])
	return orders().filter(func(o): return not read.has(int(o.uid))).size()
func orders_look() -> void:
	## The Letter Box has been opened: everything in it now has been seen.
	var now := []
	for o in orders(): now.append(int(o.uid))
	if now != state.get("orders_read", []): state["orders_read"] = now; changed.emit()
func asked_for(r: RandomNumberGenerator, top := 2) -> Array:
	## 1.26.0: a card somebody asks for by name: [creature, rarity]. It is always one you know how to print; a shop that knows none yet gets a Common from a zone it has seen.
	var l := reprint_forms().filter(func(k): return not String(k).begins_with("s:") and int(String(k).get_slice(":", 1)) <= top)
	if l.is_empty(): var ids: Array = DB.by_biome[String(isles_seen()[r.randi() % isles_seen().size()])]; return [String(ids[r.randi() % ids.size()]), 0]
	var k := String(l[r.randi() % l.size()]); return [k.get_slice(":", 0), int(k.get_slice(":", 1))]
func orders() -> Array:
	## The orders on the book. Old ones lapse after three days; empty lines fill each morning.
	if not state.has("orders"): state["orders"] = []
	state.orders = state.orders.filter(func(o): return not o.done and int(o.due) >= int(state.day))
	if (int(state.get("order_day", -1)) != int(state.day) or int(state.get("order_cap", 0)) < order_slots()) and not weekend():      # each morning, and the moment a better name earns another line in the book
		state["order_day"] = int(state.day); state["order_cap"] = order_slots(); var r := RandomNumberGenerator.new(); r.seed = hash([state.seed, state.day, "orders", state.orders.size()])
		while state.orders.size() < order_slots():
			var ask := asked_for(r); var sp := String(ask[0]); var v := int(ask[1]); var s: Dictionary = DB.species[sp]; var b := String(s.biome)
			var worth := float(s.value) * float(DB.RARITY_VALUE[v])
			state.orders.append({"uid": uid(), "who": DB.ORDER_NAMES[r.randi() % DB.ORDER_NAMES.size()], "sp": sp, "v": v, "tip": snappedf(r.randf_range(float(ORDER_TIP[0]), float(ORDER_TIP[1])), 0.01), "pay": Coin.q((worth * 2.4 + 40.0) * (float(DB.PREORDER_PAY) if best_level("preorder_desk") > 0 else 1.0)), "rep": 14 + 10 * v + 2 * level_of(b), "due": due_in(5 if best_level("preorder_desk") > 0 else 3), "done": false})
	return state.orders

func order_card(o: Dictionary) -> Variant:
	## The cheapest card you own that would do for this order, or null.
	var best = null
	for c in state.cards:
		if order_does(o, c) and (best == null or card_value(c) < card_value(best)): best = c
	return best
func order_does(o: Dictionary, c: Dictionary) -> bool: return not c.has("spell") and c.sp == o.sp and int(c.v) >= int(o.v) and not state.player.deck.has(int(c.uid)) and not c.get("show", false) and not c.get("held", false)
func order_cards(o: Dictionary) -> Array:
	## 1.18.0: every card of yours that would do for it, the one that would go first.
	var out: Array = state.cards.filter(func(c): return order_does(o, c)); out.sort_custom(func(a, b): return card_value(a) < card_value(b)); var first = order_card(o)
	if first != null: out.erase(first); out.push_front(first)
	return out
const ORDER_TIP := [0.15, 0.35]      # the tip on an order, as a share of the market price

func tip_share(o: Dictionary) -> float:
	## The tip on an order, as a share of the market price: set when the letter came (15% to 35%), and a fifth of the price more with a Preorder Desk.
	var t: float = float(o.get("tip", 0.15 + float(absi(hash([int(o.get("uid", 0)), "tip"])) % 21) / 100.0))
	return t + ((float(DB.PREORDER_PAY) - 1.0) if best_level("preorder_desk") > 0 else 0.0)
func order_pay(o: Dictionary, c = null) -> Array:
	## 1.0.2: what a letter pays: [the market price of the card handed over, the tip on top]. Before a card is chosen, a plain card of the form asked for.
	if c == null: c = order_card(o)
	var mp := market_price(c if c != null else key_card("%s:%d" % [String(o.sp), int(o.v)]))
	return [mp, maxi(Coin.q(5), Coin.q(float(mp) * tip_share(o)))]
func fill_order(o: Dictionary) -> bool:
	var c = order_card(o)
	if c == null or o.done: return false
	var pay_o := order_pay(o, c); o["paid"] = int(pay_o[0]) + int(pay_o[1]); market_sold(c, 0.5)
	remove_card(c); o.done = true; earn(int(o.paid)); state.stats["orders"] = int(state.stats.get("orders", 0)) + 1; _wrote(String(o.who)); add_rep(int(o.rep)); note("order"); changed.emit(); return true

# ---- milestones: the long goals
func milestone_value(id: String) -> int:
	match id:
		"sold": return int(state.stats.sold)
		"earned": return int(state.stats.earned)
		"opened": return int(state.stats.get("opened", 0))
		"orders": return int(state.stats.get("orders", 0))
		"goods": return int(state.stats.get("goods", 0))
		"restored": return int(state.stats.get("restored", 0))
		"mail": return int(state.stats.get("mail", 0))
		"auctions": return int(state.stats.get("auctions", 0))
		"forms": return codex_count()
		"sets": return state.get("sets", []).size()
		"isles": return discovered_count()
		"staff": return Crew.everyone().size()
		"rival": return int(rival().wins)
		"mysets": return my_sets().size()
		"masters": return Crew.everyone().filter(func(h): return Crew.rank(h) >= 3).size()
		"ladder": return ladder()
		"size": return int(state.hall_level)
		"finish": return int(state.stats.get("graded", 0)) + int(state.stats.get("finished", 0))
		"relics": return state.relics.size()
		"dug", "caverns", "sites", "harvests", "machines": return int(state.stats.get(id, 0))
	return 0

func milestones() -> Array:
	## Every milestone as it stands: {id, name, what, value, step (how many steps claimed), steps, next (the figure to reach, or -1), ready, rep, gold}.
	var out := []; var got: Dictionary = state.get("miles", {})
	for m in DB.MILESTONES:
		var step := int(got.get(m[0], 0)); var steps: Array = m[3]; var val := milestone_value(String(m[0]))
		var nxt := int(steps[step]) if step < steps.size() else -1
		out.append({"id": m[0], "name": m[1], "what": m[2], "value": val, "step": step, "steps": steps.size(), "next": nxt, "ready": nxt >= 0 and val >= nxt, "rep": roundi(float(m[4]) * (step + 1) * 0.6 / 5.0) * 5, "gold": 60 * (step + 1) * (step + 1)})
	return out

func claim_milestone(id: String) -> bool:
	for m in milestones():
		if String(m.id) == id and m.ready:
			var got: Dictionary = state.get("miles", {}); got[id] = int(m.step) + 1; state["miles"] = got; earn(int(m.gold)); add_rep(int(m.rep)); changed.emit(); return true
	return false

func claim_all_milestones() -> Dictionary:
	## Every milestone the shop has reached, claimed in one go, each as many steps as it has earned. The reward is the shop's: it goes in the one
	## purse and on the one reputation, whoever presses the button, and everyone playing is told. Returns {n, gold, rep}.
	var out := {"n": 0, "gold": 0, "rep": 0}
	for pass_i in 8:
		var any := false
		for m in milestones():
			if m.ready and claim_milestone(String(m.id)): out.n = int(out.n) + 1; out.gold = int(out.gold) + Coin.q(m.gold); out.rep = int(out.rep) + int(m.rep); any = true
		if not any: break
	if int(out.n) > 0:
		var text := "%d milestone%s claimed: +%s gold, +%d reputation." % [int(out.n), "" if int(out.n) == 1 else "s", Coin.s(out.gold), int(out.rep)]
		toast.emit(text, "star"); Net.tell("toast", [text, "star"])
	return out
func claimable() -> int: return milestones().filter(func(m): return m.ready).size() + orders().filter(func(o): return order_card(o) != null).size()

# ------------------------------------------------------------------ the shops of the city
func counter_left(shop: String, item: String) -> int:
	## How many of something the apothecary or the bakery still has on the counter today.
	if int(state.get("counter_day", -1)) != int(state.day): state["counter_day"] = int(state.day); state["counter_sold"] = {}
	for g in DB.COUNTER_GOODS.get(shop, []):
		if g[0] == item: return int(g[2]) - int(state.counter_sold.get(shop + ":" + item, 0))
	return 0

func counter_buy(shop: String, item: String, n: int) -> bool:
	for g in DB.COUNTER_GOODS.get(shop, []):
		if g[0] == item and counter_left(shop, item) >= n and n <= bag_room(item) and pay({"gold": Coin.q(g[1]) * n}):      # bought over a counter in town: it goes in your bag
			state.counter_sold[shop + ":" + item] = int(state.counter_sold.get(shop + ":" + item, 0)) + n; bag_add(item, n); return true
	return false

func ladder() -> int:
	## How many of the tavern's six named regulars you have beaten at least once (the Card sharp goal). 0.88.0: they no longer wait in a
	## line to be beaten in turn: each sits at a table on some days, and a win against one counts whenever it comes.
	var n := 0
	for rg in DB.REGULARS:
		if tavern_beaten().has(String(rg[0])): n += 1
	return n
func tavern_beaten() -> Dictionary:
	## 0.88.0: who you have beaten at the tables, by name. A save from before keeps its ladder: the first so many regulars count as beaten.
	if not state.has("tav_beat"):
		state["tav_beat"] = {}
		for i in clampi(int(state.get("ladder", 0)), 0, DB.REGULARS.size()): state.tav_beat[String(DB.REGULARS[i][0])] = true
	return state.tav_beat

# ------------------------------------------------------------------ 0.88.0: the Gilded Hand's tables
func tavern_player(who: String) -> Dictionary:
	## One of the tavern's players, as the tables show them: name, deck zone, skill, tier, buy-in and how they look.
	for row in DB.TAVERN_PLAYERS:
		if String(row[0]) != who: continue
		var t := int(row[3])
		return {"name": who, "island": String(row[1]), "skill": float(row[2]), "tier": t, "level": String(DB.TAVERN_TIERS[t][0]), "stake": 0 if t == 0 and first_game() else int(DB.TAVERN_TIERS[t][1]),
			"pack": t if t >= 1 else 0, "actor": "actors/" + String(DB.TAVERN_FACES[who][0]), "hue": -1.0}      # 1.25.0: a face of their own (they were townspeople in other clothes)
	return {}

func tavern_tables(day := -1) -> Array:
	## Who sits at the five tables today, one player at each: two Easy, a Fair, a Tough, and on every other day a Master at the last
	## (a second Fair on the others), seated in a different order each day. The day and the save's seed choose, so everyone playing
	## together sees the same faces, and they change every morning.
	var d := int(state.day) if day < 0 else day; var r := RandomNumberGenerator.new(); r.seed = hash([int(state.get("seed", 1)), d, "tables"])
	var tiers := [0, 0, 1, 2, 3 if r.randi() % 2 == 0 else 1]; var by := [[], [], [], []]
	for row in DB.TAVERN_PLAYERS: (by[int(row[3])] as Array).append(String(row[0]))
	var out := []
	for t in tiers:
		var pool: Array = by[t]; var who := String(pool.pop_at(r.randi() % pool.size())); out.append(tavern_player(who))
	for i in range(out.size() - 1, 0, -1):                              # and they sit where they like
		var j := r.randi() % (i + 1); var k = out[i]; out[i] = out[j]; out[j] = k
	for i in out.size(): out[i]["seat"] = i
	return out

func tavern_out(who: String) -> bool:
	## Whether you have already won the pack this player had to play for today.
	var q: Dictionary = state.get("tav_packs", {}); return int(q.get("day", -1)) == int(state.day) and (q.get("who", []) as Array).has(who)
func tavern_match(p: Dictionary) -> Dictionary:
	## The Ring against a player at the tables. Each side has put the buy-in on the table; the winner takes both, a draw hands them back.
	## The first win against each of the six regulars also earns a card from their deck, and counts toward Card sharp.
	var who := String(p.name); var stake := int(p.get("stake", 0)); var seed_m := hash([state.seed, "table", who]); var luck_m := 1.0 + 0.4 * int(biome_level.get(String(p.island), 1))
	var deck: Array = Ring.master({}, who, seed_m, luck_m).get("deck", [])       # a master's deck is built, not dealt
	if deck.is_empty(): deck = tavern_deck(p)
	var pack := int(p.get("pack", 0)) if stake > 0 else 0      # a Fair player or better plays for a booster pack, not for the pot
	var regular := DB.REGULARS.any(func(rg): return String(rg[0]) == who)
	return Ring.master({"title": "The Gilded Hand", "name": who, "deck": deck, "skill": float(p.skill), "play": DB.EASY_PLAY if int(p.get("tier", 1)) == 0 else float(p.skill), "actor": String(p.get("actor", "actors/villager_a")), "hue": float(p.get("hue", -1.0)), "stake": stake, "pack": pack, "can_again": false, "on_end": func(w: int) -> Array:
		var lines := []
		if w < 0:
			if stake > 0: gain(stake); lines.append("It's a draw. You get your %s gold back." % Coin.s(stake))
			return lines
		if w != 0: return (["%s keeps your %s gold." % [who, Coin.s(stake)]] if pack > 0 else (["%s wins the pot: %s gold." % [who, Coin.s(stake * 2)]] if stake > 0 else ["%s wins this one." % who]))
		if pack > 0:
			if int((state.get("tav_packs", {}) as Dictionary).get("day", -1)) != int(state.day): state["tav_packs"] = {"day": int(state.day), "who": []}
			(state.tav_packs.who as Array).append(who); Foil.add(pack); lines.append("You win a %s." % Foil.name_of(pack))
		elif stake > 0: gain(stake * 2); lines.append("You win the pot: %s gold." % Coin.s(stake * 2))
		tavern_beaten()[who] = true; state["ladder"] = ladder()
		changed.emit(); return lines}, who, seed_m, luck_m)

func near_zones(b: String) -> Array:
	## A zone and the ones beside it on the way north: where somebody from there gets their cards.
	var i := DB.ZONE_ORDER.find(b); return [b] if i < 0 else [b] + DB.ZONE_ORDER.slice(maxi(0, i - 1), i) + DB.ZONE_ORDER.slice(i + 1, i + 2)
func tavern_deck(p: Dictionary) -> Array:
	## What a player at the tables carries. The same deck every time for the same player in the same save.
	var tier: Array = DB.TAVERN_TIERS[int(p.tier)]; return Ring.deck_by(String(p.name), near_zones(String(p.island)), hash([state.seed, "table", String(p.name)]), float(tier[3]), int(tier[4]))

func tavern_sit(p: Dictionary) -> Dictionary:
	## Sit down at a table: the buy-in goes on the table, from your purse first. {} if you cannot cover it.
	if p.is_empty() or (int(p.get("pack", 0)) > 0 and tavern_out(String(p.name))) or funds() < Coin.q(int(p.stake)) or not pay({"gold": int(p.stake)}): return {}
	var taught := first_game(); state.stats["tav_games"] = int(state.stats.get("tav_games", 0)) + 1; var cfg := tavern_match(p)
	if taught: cfg["teach"] = true; cfg["skill"] = 0.35; cfg["play"] = DB.FIRST_PLAY
	return cfg

func regular_match(i: int) -> Dictionary:
	## One of the six regulars, for nothing on the table (the tests and the screenshots use it).
	var p := tavern_player(String(DB.REGULARS[i][0])); p["stake"] = 0; return tavern_match(p)

# ------------------------------------------------------------------ bounties
func bounties() -> Array:
	if int(state.bounty_day) != int(state.day):
		state.bounty_day = int(state.day); state.bounties = []
		var r := RandomNumberGenerator.new(); r.seed = hash([state.seed, state.day, "bounty"])
		for i in 4:
			var b: String = DB.BIOMES[r.randi_range(0, DB.BIOMES.size() - 1)]; var keep := rng; rng = r; var sp := roll_species(b); rng = keep
			var s = DB.species[sp]; var lv: int = level_of(b)
			if i % 2 == 0:                      # 1.26.0: a card you can print, for a good deal more than it sells for in the shop
				var ask := asked_for(r); sp = String(ask[0]); var v := int(ask[1])
				state.bounties.append({"kind": "deliver", "sp": sp, "v": v, "n": 1, "prog": 0, "reward": Coin.q(int(float(DB.species[sp].value) * DB.RARITY_VALUE[v] * 2.6) + 40), "done": false})
			else:                               # a bounty on the things that do the hunting
				var n := r.randi_range(3, 6); var far := 0
				for q in DigThemes.LAST: if DigLift.been(q): far = q
				var l: int = maxi(0, far - [0, 0, 1, 2][r.randi() % 4]); var crawl: Array = DigThemes.of(l).crawl; var foe := String(crawl[r.randi() % crawl.size()]); lv = level_of(DigThemes.zone(l))      # what goes about in the layers you have been to: those keep coming, camps do not
				state.bounties.append({"kind": "hunt", "sp": foe, "l": l, "v": 0, "n": n, "prog": 0, "reward": Coin.q(hunt_pay(int(DB.species[foe].tier), n, lv)), "done": false})
	return state.bounties

func note_kill(sp: String) -> void:
	if DB.species[sp].get("enemy", false):
		note("kills")
		if not state.has("foes"): state["foes"] = {}
		state.foes[sp] = int(state.foes.get(sp, 0)) + 1
	for bo in state.bounties:
		if bo.kind == "hunt" and bo.sp == sp and not bo.done and int(bo.prog) < int(bo.n): bo.prog = int(bo.prog) + 1

func bounty_card(bo: Dictionary):
	for c in state.cards:
		if not c.has("spell") and c.sp == bo.sp and int(c.v) >= int(bo.v) and not state.player.deck.has(int(c.uid)): return c
	return null

func claim_bounty(bo: Dictionary) -> bool:
	if bo.done: return false
	if bo.kind == "deliver":
		var c = bounty_card(bo)
		if c == null: return false
		remove_card(c)
	elif int(bo.prog) < int(bo.n): return false
	bo.done = true; gain(int(bo.reward)); state.stats.bounties += 1; flag("bounty"); changed.emit(); return true

func shop_mult() -> float:
	## What a card is worth in your shop, against its value: more in a well-furnished shop, and more the better known the shop is.
	return (1.0 + min(0.2, prosperity() / 600.0)) * (1.08 if has_study("bargain") else 1.0) * rank_worth()
## 2.3.0: collectors, travelers and patrons used to pay a fifth to a half more than a card was worth. Nobody does now, so the card itself is worth more where they come in: by the shop's
## rank, as much as it takes for a day to bring in what it did (dev_tools/selling.gd: a card haggled over brings about nine tenths of its worth now; it was 1.05 to 1.35 times that).
const RANK_WORTH := [1.10, 1.10, 1.15, 1.24, 1.28, 1.33, 1.33, 1.36, 1.38, 1.40, 1.41, 1.42]
func rank_worth() -> float: return float(RANK_WORTH[clampi(rep_rank(), 1, RANK_WORTH.size()) - 1])

var gap_scale := 1.0             # the tests shorten the wait between customers; the game never changes it
func customer_gap() -> float:
	## Seconds between customers coming through the door: a slow trickle for a shop nobody knows, faster for everything done to bring people in.
	return maxf(_least_gap(), float(DB.PACE.customer_base) * gap_scale / traffic())
func _least_gap() -> float: return float(DB.PACE.customer_floor) * (0.5 if (event_on() or launch_on()) else 1.0)      # the shop holds only so many; on an event's or a set's day they squeeze in
func crowded() -> float:
	## 1.26.0: how much more the shop is known than it has room for: from 1 up. What more fame cannot bring in people, it brings in what they have to spend (Buyers.mean).
	return maxf(1.0, _least_gap() * traffic() / float(DB.PACE.customer_base))

var sale_exact := false          # whether the last customer found exactly what they came in for

func stall_sale(mult: float, want := "") -> int:
	## Sell the most valuable stocked card right now. A customer who came in asking for a finish takes the best card that has it,
	## and pays a quarter over the odds for it; if there is none, they settle for the best of what is there.
	var best = null; var exact = null
	for c in state.cards:
		if not c.get("stall", false): continue
		if best == null or card_value(c) > card_value(best): best = c
		if want != "" and card_is(c, want) and (exact == null or card_value(c) > card_value(exact)): exact = c
	sale_exact = exact != null
	if best == null: return 0
	var sold = exact if exact != null else best
	var price := Coin.q(card_value(sold) * demand_of(sold) * mult * (1.25 if exact != null else 1.0)); market_sold(sold); remove_card(sold); earn(price); state.stats.sold += 1; flag("sell"); return price

func rumour(world) -> String:
	## What a round at the tavern buys: the nearest landmark you have not found yet.
	if world.dig != null: return world.dig.rumour()
	var best = null; var bd := 1e12; var here: Vector2 = world.player.position / DB.TILE
	for p in world.pois:
		if p.kind in ["den", "spring", "statue"] and not state.poi.has("f%d" % p.id):
			var d := here.distance_to(Vector2(p.tx, p.ty))
			if d < bd: bd = d; best = p
	if best == null: return "The regulars have no news for you."
	state.poi["f%d" % best.id] = 1
	var dir: Vector2 = Vector2(best.tx, best.ty) - here
	var compass = ["east", "south-east", "south", "south-west", "west", "north-west", "north", "north-east"][int(round(dir.angle() / (PI / 4.0))) & 7]
	return "A traveler marks a place on your map: %s, %d steps to the %s, in %s." % [World.POI_NAME[best.kind].to_lower(), int(bd), compass, DB.BIOME[best.biome].name]


# ------------------------------------------------------------------ townsfolk, elements, endgame
func glut(biome: String, sp: String) -> float: return float(town(biome).get("glut", {}).get(sp, 0.0))

func mood() -> float:
	## How content the town is, as a speed multiplier for every station: 0.8 to 1.2.
	if state.is_empty(): return 1.0
	var m := 1.0 + clampf(prosperity() / 400.0, 0.0, 0.15)
	return clampf(m, 0.8, 1.2)                                       # 0.79.0: an unfed worker is slow at their own station and nobody else's

func mood_text() -> String:
	var m := mood(); return "thriving" if m >= 1.12 else ("content" if m >= 1.0 else ("uneasy" if m >= 0.9 else "miserable"))

const EL_BEATS := {"fire": "nature", "nature": "earth", "earth": "storm", "storm": "water", "water": "fire", "frost": "shadow", "shadow": "crystal", "crystal": "frost"}      # out in the zones only (1.25.0: the card game has no such rule any more), and only for what has an element of its own: abilities, some armor powers
func elem_mult(attacker: String, target: String) -> float:
	if attacker == "": return 1.0
	if EL_BEATS.get(attacker, "") == target: return 1.3
	return 0.8 if attacker == target else 1.0

func has_perk(id: String) -> bool: return not state.is_empty() and state.player.perks.has(id)
func renown_cost() -> int: return int(5000.0 * pow(1.22, int(state.renown)))
func deck_cards() -> Array:
	## The cards slotted into the deck, in slot order.
	var out := []
	for id in state.player.deck:
		var c = find(state.cards, int(id)) if int(id) != 0 else null
		if c != null: out.append(c)
	return out
func zone_foe(b: String, what: String) -> String:
	## One of a zone's five enemies, by its place among them: "f1" its common folk, "f2" their second rank, "f3" their leader,
	## "mA" the lesser of its two monsters (the one kind that roams the overland), "mB" the greater. "" if the zone has none.
	var ids: Array = DB.foes_by_biome.get(b, []); var folk := []; var mon := []
	for i in ids.size():
		var sp: Dictionary = DB.species[ids[i]]
		(folk if String(sp.plan) == "humanoid" else mon).append([int(sp.tier) * 100 + i, String(ids[i])])
	folk.sort(); mon.sort()
	match what:
		"f1": return "" if folk.is_empty() else String(folk[0][1])
		"f2": return "" if folk.is_empty() else String(folk[mini(1, folk.size() - 1)][1])
		"f3": return "" if folk.is_empty() else String(folk[-1][1])
		"mA": return "" if mon.is_empty() else String(mon[0][1])
		"mB": return "" if mon.is_empty() else String(mon[-1][1])
	return ""
func wild_foe(b: String) -> String: return zone_foe(b, "mA")

func rec_level(danger: int) -> int: return 1 + 3 * (danger - 1)      # the tamer level a danger number is about right for
static func hunt_pay(tier: int, n: int, lv: int) -> float: return 8.0 * tier * n * (0.9 + 0.25 * lv) + 20.0      # what a hunting bounty pays (tenths of a gold piece)
func level_of(biome: String) -> int: return int(biome_level.get(biome, 1)) + 4 * int(state.get("ngplus", 0))

signal tip_shown(text: String)
func tips_seen() -> Array:
	## The hints this player has had. 1.9.0: a joiner has their own list, kept with their hero: what the host has read, they have not.
	if not Net.client(): return state.tips
	if not state.player.has("tips"): state.player["tips"] = []
	return state.player.tips
func tip(id: String, text: String) -> void:
	## A short hint, shown once. Every one seen so far is kept in the journal.
	if state.is_empty(): return
	if Net.air == Net.WORLD: Net.show("tip", Sfx.src, [id, text])
	var had := tips_seen()
	if had.has(id): return
	had.append(id); var log: Array = state.get("tip_log", []); log.append(text); state["tip_log"] = log
	if tip_shown.get_connections().is_empty(): tips_wait.append(text)       # 1.24.0: said while a save was being opened, before there was anything to show it on: it was never seen
	tip_shown.emit(text)
var tips_wait := []


func rebind(action: String, keycode: int, save := true) -> void:
	for e in InputMap.action_get_events(action):
		if e is InputEventKey: InputMap.action_erase_event(action, e)
	var k := InputEventKey.new(); k.physical_keycode = keycode as Key; InputMap.action_add_event(action, k)
	if save: settings.keys[action] = keycode; save_settings()

func key_name(action: String) -> String:
	for e in InputMap.action_get_events(action):
		if e is InputEventKey: return OS.get_keycode_string(e.physical_keycode)
		if e is InputEventMouseButton: return "Left mouse" if e.button_index == MOUSE_BUTTON_LEFT else "Right mouse"
	return "unbound"
